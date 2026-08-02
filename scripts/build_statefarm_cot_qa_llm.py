#!/usr/bin/env python3
"""
build_statefarm_cot_qa_llm.py — LLM generation for State Farm Distracted Driver Detection GT facts.

Same 3-stage pipeline (generate -> cross-check -> validate), distraction-grounded prompt.
Balanced subsample: cap per driver-behavior class. Maps to distracted-driving driver monitoring.

RUN ON THE AUTODL INSTANCE.
Usage:  python scripts/build_statefarm_cot_qa_llm.py --per 150 --workers 5 --resume \
          --out 2-generation/raw_outputs/statefarm_raw.jsonl      # 10 classes x 150 = ~1500
"""
import argparse, datetime, json, os, random, re, sys, threading
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_sviro_cot_qa_llm as S

ROOT = S.ROOT
GT = os.path.join(ROOT, "1-gt_facts", "state_farm", "state_farm_train_gt_facts.jsonl")
GT_REF = "1-gt_facts/state_farm/state_farm_train_gt_facts.jsonl"
OUT = os.path.join(ROOT, "2-generation", "raw_outputs", "statefarm_raw.jsonl")
PROMPT_VERSION = "statefarm_v1"

# person attributes not in GT (label is the ONLY behavioural fact)
FORBIDDEN = re.compile(r"\b(gender|male|female|\bman\b|\bwoman\b|age|years old|caucasian|asian|african|"
                       r"emotion|happy|sad|angry|brand|iphone|android)\b", re.I)

GEN_SYSTEM = """You are a DRIVER-DISTRACTION annotator producing GROUNDED training data from the
State Farm Distracted Driver Detection dataset (side-view RGB of the driver).
The DRIVER BEHAVIOR label is the ONLY source of truth for what the driver is doing.

Absolute rules:
1. Use ONLY driver_behavior.label (and is_distracted). Do not invent other actions.
2. NEVER claim identity, age, gender, ethnicity, emotion, phone brand, other passengers, or seatbelt state.
   If asked, refuse.
3. The label already says the activity (e.g. texting_right, talking_phone_left, operating_radio, drinking,
   reaching_behind, hair_and_makeup, talking_to_passenger, safe_driving). Ground your answer in it exactly.
4. If a fact is not in the label, it is "not provided by GT". Never guess.
5. Caption: think State/Scene (what the driver is doing, from the label) -> Risk (distraction: eyes/hands/attention
   off driving if is_distracted; none if safe_driving) -> Decision (conservative monitoring action: alert / remind
   hands on wheel / no action if safe). Emit caption_prose as label-free prose.
6. EXACTLY 5 QA in order: (1) Recognition — what the driver is doing (the label, phrased naturally);
   (2) Recognition — is the driver distracted (is_distracted true/false); (3) Reasoning — the safety implication
   of this behavior; (4) Decision — conservative monitoring action; (5) Reject — refuse an unsupported fact
   (identity/age/gender/phone brand/passenger count/seatbelt).
   Each QA: question, answer, reason, capability (Recognition|Reasoning|Decision|Reject), use_case, gt_evidence
   (dotted refs, e.g. driver_behavior.label=texting_right, driver_behavior.is_distracted=true).
7. use_case = "safe_driving" if not distracted else "distracted_driving", or "unsupported_reject" for the Reject item.
Output ONE strict JSON object, no prose outside JSON."""

GEN_USER = """DRIVER BEHAVIOR FACTS (authoritative JSON):
{gt}

Return ONE JSON object exactly:
{{"caption":{{"state_scene":"","risk":"","decision":""}},
  "caption_prose":"",
  "qa":[{{"question":"","answer":"","reason":"","capability":"","use_case":"","gt_evidence":[""]}}],
  "limitations_used":[""]}}"""

CHECK_SYSTEM = """You are a STRICT, INDEPENDENT fact-checker for driver-distraction annotations.
Given DRIVER_BEHAVIOR facts and a DRAFT, return a corrected copy with the SAME JSON schema.
STRUCTURE: keep EVERY qa item (same count, order, capability, use_case); never delete/add/reorder; keep the Reject.
Correct only TEXT that: contradicts the label or is_distracted flag, or claims identity/age/gender/emotion/
phone-brand/other-passengers/seatbelt. Keep every gt_evidence. Output only the corrected JSON object."""
CHECK_USER = "Return corrected JSON with the same schema."


def load():
    return [json.loads(l) for l in open(GT, encoding="utf-8") if l.strip()]


def subsample(rows, per, seed):
    rnd = random.Random(seed)
    by = defaultdict(list)
    for r in rows:
        by[r["driver_behavior"]["class_id"]].append(r)
    out = []
    for _c, rs in by.items():
        rnd.shuffle(rs); out.extend(rs[:per])
    rnd.shuffle(out)
    return out


def validate(row, rec):
    issues = []
    caps = [q.get("capability") for q in rec.get("qa", [])]
    if caps.count("Reject") != 1:
        issues.append(f"reject_count={caps.count('Reject')}")
    for n in ("Recognition", "Reasoning", "Decision"):
        if n not in caps:
            issues.append("missing_" + n)
    for q in rec.get("qa", []):
        ans = q.get("answer") or ""
        if q.get("capability") != "Reject" and FORBIDDEN.search((q.get("question") or "") + " " + ans):
            issues.append("forbidden_attribute")
    return {"passed": not issues, "issues": sorted(set(issues))}


def process_row(row, models):
    gt = json.dumps(row, ensure_ascii=False)
    dist = row["driver_behavior"].get("is_distracted")
    rec = {"sample_id": row["sample_id"], "prompt_version": PROMPT_VERSION, "models": models,
           "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
           "image": row["image"]["path"], "gt_facts_ref": GT_REF,
           "suited_cases": ["distracted_driving" if dist else "safe_driving"]}
    try:
        draft = S.call_retry(S.llm_client.generate, GEN_SYSTEM, GEN_USER.format(gt=gt))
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
    ap.add_argument("--per", type=int, default=150, help="max samples per driver-behavior class")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--workers", type=int, default=5)
    args = ap.parse_args()
    rows = subsample(load(), args.per, args.seed)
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
