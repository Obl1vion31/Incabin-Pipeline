#!/usr/bin/env python3
"""
build_leftincar_cot_qa_llm.py — LLM generation for LeftInCAR (left-object detection) GT facts.

Same 3-stage pipeline as SVIRO/DriveAct (generate -> cross-check -> validate), object-grounded prompt.
Maps to target use case #12 (Left Objects: detect leftover items to suppress false seatbelt-reminder chimes).

RUN ON THE AUTODL INSTANCE.
Usage:  python scripts/build_leftincar_cot_qa_llm.py --limit 485 --workers 5 --resume \
          --out 2-generation/raw_outputs/leftincar_raw.jsonl
"""
import argparse, datetime, json, os, random, re, sys, threading
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_sviro_cot_qa_llm as S  # reuse parse_json, call_retry, _norm_caps, llm_client

ROOT = S.ROOT
GT = os.path.join(ROOT, "1-gt_facts", "leftincar", "leftincar_gt_facts.jsonl")
GT_REF = "1-gt_facts/leftincar/leftincar_gt_facts.jsonl"
OUT = os.path.join(ROOT, "2-generation", "raw_outputs", "leftincar_raw.jsonl")
PROMPT_VERSION = "leftincar_v1"

# person ATTRIBUTES / occupant-presence claims are hallucinations (no person GT); but incidental
# references like "remind the driver" or "mistaken for a passenger by the weight sensor" are fine.
FORBIDDEN = re.compile(r"\b(gender|male|female|\bwoman\b|\bman\b|age\b|years old|caucasian|asian|"
                       r"child|infant|toddler|a person is seated|someone is sitting|is occupied by)\b", re.I)

GEN_SYSTEM = """You are an in-cabin LEFT-OBJECT annotator producing GROUNDED training data from the LeftInCAR dataset.
The OBJECT FACTS (object classes + counts + bounding boxes) are the ONLY source of truth.

Absolute rules:
1. Use ONLY the provided objects / object_counts. Do not invent objects, and do not claim any object that is not listed.
2. This dataset labels LEFT-BEHIND OBJECTS only — there is NO person/occupant GT. NEVER mention or infer a driver,
   passenger, occupant, owner, their identity, age or gender. If asked, refuse.
3. If object_counts is empty, state that no left-behind objects are detected.
4. If a fact is not in OBJECT FACTS, it is "not provided by GT". Never guess.
5. Caption: think State/Scene (which everyday objects are left and how many) -> Risk (a left object on a seat can
   trigger a false weight-based seatbelt-reminder chime, or be a forgotten valuable) -> Decision (flag for
   reminder suppression / remind to collect the item / no action if none). Emit caption_prose as label-free prose.
6. EXACTLY 5 QA in order: (1) Recognition — which objects are present; (2) Recognition — how many / which types
   (use object_counts); (3) Reasoning — why the left object is safety/UX relevant (false belt chime, forgotten item);
   (4) Decision — conservative action; (5) Reject — refuse an unsupported fact (who owns it / is anyone seated).
   Each QA: question, answer, reason, capability (Recognition|Reasoning|Decision|Reject), use_case, gt_evidence
   (dotted refs, e.g. object_counts.keys=1, objects[].class_name=handbag).
7. use_case = the row's suited_case, or "unsupported_reject" for the Reject item.
Output ONE strict JSON object, no prose outside JSON."""

GEN_USER = """OBJECT FACTS (authoritative JSON):
{gt}

suited_cases: {sc}

Return ONE JSON object exactly:
{{"caption":{{"state_scene":"","risk":"","decision":""}},
  "caption_prose":"",
  "qa":[{{"question":"","answer":"","reason":"","capability":"","use_case":"","gt_evidence":[""]}}],
  "limitations_used":[""]}}"""

CHECK_SYSTEM = """You are a STRICT, INDEPENDENT fact-checker for left-object annotations.
Given OBJECT_FACTS and a DRAFT, return a corrected copy with the SAME JSON schema.
STRUCTURE: keep EVERY qa item (same count, order, capability, use_case); never delete/add/reorder; keep the Reject.
Correct only TEXT that: names an object not in object_counts, states a wrong count, or mentions/infers any
person/occupant/owner/identity/age/gender (this dataset has no person GT). Keep every gt_evidence.
Output only the corrected JSON object."""
CHECK_USER = "Return corrected JSON with the same schema."


def load():
    return [json.loads(l) for l in open(GT, encoding="utf-8") if l.strip()]


def case_ids(row):
    out = []
    for c in row.get("suited_cases", []):
        out.append(c["case_id"] if isinstance(c, dict) else c)
    return out or ["left_objects"]


def validate(row, rec):
    issues = []
    caps = [q.get("capability") for q in rec.get("qa", [])]
    if caps.count("Reject") != 1:
        issues.append(f"reject_count={caps.count('Reject')}")
    for n in ("Recognition", "Reasoning", "Decision"):
        if n not in caps:
            issues.append("missing_" + n)
    counts = row.get("object_counts", {})
    for q in rec.get("qa", []):
        ans = q.get("answer") or ""
        if q.get("capability") != "Reject" and FORBIDDEN.search((q.get("question") or "") + " " + ans):
            issues.append("forbidden_person")
        for ev in q.get("gt_evidence", []):
            m = re.match(r"object_counts\.(\w+)=(\d+)", ev)
            if m and counts.get(m.group(1)) != int(m.group(2)):
                issues.append("bad_evidence")
    return {"passed": not issues, "issues": sorted(set(issues))}


def process_row(row, models):
    gt = json.dumps(row, ensure_ascii=False)
    rec = {"sample_id": row["sample_id"], "prompt_version": PROMPT_VERSION, "models": models,
           "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
           "image": row["image"]["path"], "gt_facts_ref": GT_REF, "suited_cases": case_ids(row)}
    try:
        draft = S.call_retry(S.llm_client.generate, GEN_SYSTEM, GEN_USER.format(gt=gt, sc=case_ids(row)))
        final = S.call_retry(S.llm_client.crosscheck, gt, json.dumps(draft, ensure_ascii=False),
                             CHECK_SYSTEM, CHECK_USER)
    except Exception as e:  # noqa: BLE001
        rec["error"] = f"{type(e).__name__}: {str(e)[:200]}"
        return rec
    S._norm_caps(draft); S._norm_caps(final)
    fcaps = [q.get("capability") for q in final.get("qa", [])]
    if (len(final.get("qa", [])) < len(draft.get("qa", []))
            or not (all(x in fcaps for x in ("Recognition", "Reasoning", "Decision")) and fcaps.count("Reject") == 1)):
        final["qa"] = draft.get("qa", [])
        rec["crosscheck_qa_fallback"] = True
    for k in ("caption", "caption_prose", "limitations_used"):
        if not final.get(k):
            final[k] = draft.get(k)
    rec.update({k: final.get(k) for k in ("caption", "caption_prose", "qa", "limitations_used")})
    rec["_draft"] = draft
    rec["qc"] = validate(row, rec)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="random subsample size (0=all)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--workers", type=int, default=5)
    args = ap.parse_args()
    rows = load()
    if args.limit and args.limit < len(rows):
        rnd = random.Random(args.seed); rows = rnd.sample(rows, args.limit)
    out_path = args.out
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    done_ids = set()
    if args.resume and os.path.exists(out_path):
        good = {}
        for line in open(out_path, encoding="utf-8"):
            try:
                o = json.loads(line); sid = o.get("sample_id")
            except Exception:  # noqa: BLE001
                continue
            if sid and not o.get("error"):
                good[sid] = json.dumps(o, ensure_ascii=False)
        done_ids = set(good)
        rows = [r for r in rows if r["sample_id"] not in done_ids]
        with open(out_path, "w", encoding="utf-8") as fh0:
            for l in good.values():
                fh0.write(l + "\n")
        print(f"resume: {len(done_ids)} good kept, {len(rows)} to (re)generate")
    models = {"gen": os.environ["GEN_MODEL"], "check": os.environ["CHECK_MODEL"]}
    n_total = len(rows); done = [0]; wlock = threading.Lock()
    fh = open(out_path, "a" if args.resume else "w", encoding="utf-8")
    try:
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = [ex.submit(process_row, r, models) for r in rows]
            for fut in as_completed(futs):
                rec = fut.result()
                with wlock:
                    fh.write(json.dumps(rec, ensure_ascii=False) + "\n"); fh.flush()
                    done[0] += 1
                    tag = rec.get("error") or ("PASS" if rec.get("qc", {}).get("passed") else rec.get("qc", {}).get("issues"))
                    print(f"[{done[0]}/{n_total}] {rec['sample_id']} qc={tag}")
    finally:
        fh.close()
    recs = [json.loads(l) for l in open(out_path, encoding="utf-8") if l.strip()]
    print(f"\ntotal in {out_path}: {len(recs)}  "
          f"qc_passed={sum(1 for r in recs if r.get('qc', {}).get('passed'))}  "
          f"errors={sum(1 for r in recs if r.get('error'))}")


if __name__ == "__main__":
    main()
