#!/usr/bin/env python3
"""
build_sviro_cot_qa_llm.py — LLM three-stage in-cabin pilot generator.

RUN ON THE AUTODL INSTANCE (needs internet + .env). Pipeline per sample:
    GT Facts  ->  [GEN]  draft caption/QA JSON
              ->  [CHECK] independent model strips GT-contradictions / forbidden labels / over-claimed candidates
              ->  [SAFETY] near-free guard scan for forbidden in-cabin claims
              ->  [VALIDATE] deterministic local checks (no API)
              ->  raw JSONL

Implements 2-generation/prompts/v0_pilot.md + the migration-plan fixes:
  - prose caption external, structured JSON internal (G1)
  - drop `prediction`; optional `attention`
  - P1: child presence is GT-supported -> tag occupancy to a supported concept, not a candidate id
  - P2/P3/P4: context-aware reject, reject-evidence convention, real case-id mapping
  - P6: QA diversity + `reason` on every answer

Usage:  python scripts/build_sviro_cot_qa_llm.py --n 30
"""
import argparse, datetime, json, os, random, re, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import llm_client  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GT = os.path.join(ROOT, "1-gt_facts", "sviro_bmw_x5_random_train_gt_facts.jsonl")
GT_REF = "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"
OUT = os.path.join(ROOT, "2-generation", "raw_outputs", "sviro_pilot_llm_raw.jsonl")
PROMPT_VERSION = "v1_llm_pilot"

FORBIDDEN = ["seatbelt", "seat belt", "belt", "pet", "dog", "cat", "door open", "door closed",
             "asleep", "sleeping", "unconscious", "age ", "gender", "male", "female",
             "rear-facing", "forward-facing", "isofix", "latched", "emotion"]
CANDIDATE_IDS = {"03_child_in_forward_facing_child_seat_candidates",
                 "04_rear_facing_child_seat_candidates",
                 "06_isofix_child_seat_orientation_candidates",
                 "11_out_of_position_candidates"}

# ---- allowed use_case vocabulary given to the model (P1/P4) ----
USE_CASE_HELP = """Allowed use_case values:
  gt_supported occupancy/objects: 01_empty_seat, 02_adult_occupant, 05_infant_recognition,
      12_left_objects, child_occupant_present  (child presence IS a supported fact even though
      child-seat ORIENTATION is not — never route child presence to 03/04/06).
  candidate (phrase as candidate / needs review only): 03_child_in_forward_facing_child_seat_candidates,
      04_rear_facing_child_seat_candidates, 06_isofix_child_seat_orientation_candidates,
      11_out_of_position_candidates.
  reject of unsupported (use for Reject items about facts GT lacks): 07_pet, 08_seatbelt,
      10_sleeping, 13_door."""

GEN_SYSTEM = f"""You are an in-cabin (vehicle rear-seat) annotator producing GROUNDED training data from SVIRO GT Facts.
The GT FACTS are the ONLY source of truth for occupancy, counts, object classes, positions, keypoints, pose_flags, suited_cases.

Absolute rules:
1. Never add, remove, or change any occupant, seat, or object beyond GT FACTS.
2. NEVER claim: seatbelt worn/not, pet, door status, sleeping/unconsciousness, ISOFIX tension/latch,
   confirmed forward/rear-facing orientation, age, gender, emotion, identity. If asked, refuse.
3. suited_cases with support_level "candidate" (03/04/06/11) -> describe ONLY as candidates needing manual/VLM review.
4. pose_flags are image-coordinate GEOMETRY facts, not diagnoses. Never turn them into sleeping/falling/danger;
   they may only support an out-of-position CANDIDATE note.
5. If GT lacks a fact, it is "not provided by GT". Never guess.
6. Caption: think internally as state_scene / risk / decision (+ optional attention), risk grounded in GT,
   decision conservative (keep monitoring / verify before driving / manual review needed / no action needed).
   Also emit caption_prose: the SAME content as flowing, label-free prose (this is what trains).
7. Each QA item carries question, answer, reason (short grounding note), capability
   (Recognition|Reasoning|Decision|Reject), use_case, gt_evidence (dotted refs into GT FACTS).
8. Produce EXACTLY 5 QA items, in THIS order and capability, none omitted:
     (1) capability="Recognition"  — occupancy/object read-out;
     (2) capability="Reasoning"    — GT-grounded risk explanation (NEVER skip this one);
     (3) capability="Decision"     — conservative action;
     (4) capability="Reject"       — refuse an unsupported fact (see below); ALWAYS include exactly one;
     (5) capability="Recognition" OR "Reasoning" — a second, DIFFERENT question (vary wording, no repeats).
   The Reject: ask about an occupant-related unsupported fact (e.g. seatbelt) ONLY when an occupant exists;
   otherwise reject a non-occupant unsupported fact (e.g. door status).
{USE_CASE_HELP}
Output ONE strict JSON object, no prose outside JSON."""

GEN_USER_TMPL = """GT FACTS (authoritative JSON):
{gt}

ELIGIBLE suited_cases (only these use cases may be asked; candidate ones must read as candidates):
{cases}

Return ONE JSON object exactly:
{{"caption":{{"state_scene":"","risk":"","decision":"","attention":""}},
  "caption_prose":"",
  "qa":[{{"question":"","answer":"","reason":"","capability":"","use_case":"","gt_evidence":[""]}}],
  "limitations_used":[""]}}"""

CHECK_SYSTEM = """You are a STRICT, INDEPENDENT fact-checker for in-cabin annotations.
Given GT_FACTS and a DRAFT, return a corrected copy with the SAME JSON schema.

CRITICAL STRUCTURE RULES (do not violate):
- Keep EVERY qa item: identical count, same order, same `capability` and `use_case`.
- NEVER delete, merge, reorder, or add qa items. The Reject item MUST be preserved.
- Only edit the TEXT (question/answer/reason) of an item that is factually wrong or forbidden.

Correction rules (text only):
- fix any claim contradicting GT seat_states / object_counts / classes;
- remove forbidden claims (seatbelt, pet, door, sleeping, age, gender, emotion, identity,
  confirmed orientation, ISOFIX tension);
- rewrite any candidate case (03/04/06/11) stated as a confirmed label into candidate/needs-review phrasing;
- keep every gt_evidence.
Output only the corrected JSON object."""

CHECK_USER = "Return corrected JSON with the same schema (caption, caption_prose, qa, limitations_used)."


def load_rows():
    with open(GT, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def has(seats, v):
    return any(x == v for x in seats.values())


def sample_rows(rows, n):
    rnd = random.Random(0)
    idx = dict(enumerate(rows))

    def pool(pred):
        ids = [i for i, r in idx.items() if pred(r)]
        rnd.shuffle(ids)
        return ids

    def flagged(r):
        return any(p.get("pose_flags") for p in r.get("persons_summary", []))

    quotas = [
        (lambda r: all(v == "empty" for v in r["seat_states"].values()), 4),
        (lambda r: has(r["seat_states"], "adult"), 5),
        (lambda r: has(r["seat_states"], "infant_in_infant_seat"), 4),
        (lambda r: has(r["seat_states"], "child_in_child_seat"), 4),
        (lambda r: has(r["seat_states"], "everyday_object"), 4),
        (flagged, 6),
        (lambda r: len(r["suited_cases"]) >= 5, 3),
    ]
    picked, seen = [], set()
    for pred, q in quotas:
        c = 0
        for i in pool(pred):
            if i in seen:
                continue
            seen.add(i); picked.append(i); c += 1
            if c >= q or len(picked) >= n:
                break
        if len(picked) >= n:
            break
    for i in pool(lambda r: True):
        if len(picked) >= n:
            break
        if i not in seen:
            seen.add(i); picked.append(i)
    return [idx[i] for i in picked[:n]]


def cases_compact(row):
    return "\n".join(
        f"- {c['case_id']} | {c['case_name']} | {c['support_level']} | evidence={c['evidence']} | limitations={c['limitations']}"
        for c in row["suited_cases"])


def parse_json(text):
    if not text:
        raise ValueError("empty")
    text = re.sub(r"^```(json)?|```$", "", text.strip(), flags=re.MULTILINE).strip()
    a, b = text.find("{"), text.rfind("}")
    return json.loads(text[a:b + 1])


def call_retry(fn, *a, tries=2, **k):
    last = None
    for _ in range(tries):
        try:
            return parse_json(fn(*a, **k))
        except Exception as e:  # noqa: BLE001
            last = e; time.sleep(1.5)
    raise last


_CAP_MAP = {"recognition": "Recognition", "reasoning": "Reasoning",
            "decision": "Decision", "reject": "Reject"}


def _norm_caps(obj):
    for q in obj.get("qa", []):
        c = (q.get("capability") or "").strip().lower()
        q["capability"] = _CAP_MAP.get(c, q.get("capability"))


def validate(row, rec):
    issues, seats = [], row["seat_states"]
    caps = [q.get("capability") for q in rec.get("qa", [])]
    if caps.count("Reject") != 1:
        issues.append(f"reject_count={caps.count('Reject')}")
    for need in ("Recognition", "Reasoning", "Decision"):
        if need not in caps:
            issues.append(f"missing_{need}")
    blob = (rec.get("caption_prose", "") + " " +
            " ".join(q.get("answer", "") for q in rec.get("qa", []))).lower()
    for q in rec.get("qa", []):
        low = (q.get("question", "") + " " + q.get("answer", "")).lower()
        if q.get("capability") != "Reject":
            for f in FORBIDDEN:
                if re.search(rf"\b{re.escape(f.strip())}\b", low):
                    issues.append(f"forbidden:{f.strip()}")
        for ev in q.get("gt_evidence", []):
            if ev.startswith("seat_states."):
                m = re.match(r"seat_states\.(\w+)=(.+)", ev)
                if m and seats.get(m.group(1)) != m.group(2):
                    issues.append(f"bad_evidence:{ev}")
        if q.get("use_case") in CANDIDATE_IDS and q.get("capability") in ("Recognition", "Decision"):
            if not re.search(r"candidate|cannot|review", q.get("answer", "").lower()):
                issues.append(f"candidate_not_flagged:{q.get('use_case')}")
    return {"passed": not issues, "issues": sorted(set(issues))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=30)
    args = ap.parse_args()
    rows = sample_rows(load_rows(), args.n)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    models = {"gen": os.environ["GEN_MODEL"], "check": os.environ["CHECK_MODEL"],
              "safety": os.environ.get("SAFETY_MODEL")}
    n_ok = n_safety = 0
    with open(OUT, "w", encoding="utf-8") as fh:
        for i, row in enumerate(rows, 1):
            gt_json = json.dumps(row, ensure_ascii=False)
            rec = {"sample_id": row["sample_id"], "prompt_version": PROMPT_VERSION,
                   "models": models, "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                   "image": row["image"]["path"], "gt_facts_ref": GT_REF,
                   "suited_cases": [c["case_id"] for c in row["suited_cases"]]}
            try:
                draft = call_retry(llm_client.generate, GEN_SYSTEM,
                                   GEN_USER_TMPL.format(gt=gt_json, cases=cases_compact(row)))
                final = call_retry(llm_client.crosscheck, gt_json, json.dumps(draft, ensure_ascii=False),
                                   CHECK_SYSTEM, CHECK_USER)
            except Exception as e:  # noqa: BLE001
                rec["error"] = f"{type(e).__name__}: {str(e)[:200]}"
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                print(f"[{i}/{len(rows)}] {row['sample_id']} ERROR {rec['error']}")
                continue
            _norm_caps(draft); _norm_caps(final)
            # structure guard: cross-check must not drop/relabel qa items
            fcaps = [q.get("capability") for q in final.get("qa", [])]
            need_ok = (all(x in fcaps for x in ("Recognition", "Reasoning", "Decision"))
                       and fcaps.count("Reject") == 1)
            if len(final.get("qa", [])) < len(draft.get("qa", [])) or not need_ok:
                final["qa"] = draft.get("qa", [])
                rec["crosscheck_qa_fallback"] = True
            rec.update({k: final.get(k) for k in ("caption", "caption_prose", "qa", "limitations_used")})
            rec["_draft"] = draft  # keep pre-check draft for faithfulness QC
            # safety scan
            sv = None
            try:
                sv = llm_client.safety_scan(rec.get("caption_prose", "") + "\n" +
                                            "\n".join(q.get("answer", "") for q in rec.get("qa", [])))
                sv = parse_json(sv).get("violations", []) if sv else []
            except Exception:  # noqa: BLE001
                sv = ["<safety_scan_failed>"]
            rec["safety"] = {"violations": sv}
            if sv:
                n_safety += 1
            rec["qc"] = validate(row, rec)
            n_ok += rec["qc"]["passed"]
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            print(f"[{i}/{len(rows)}] {row['sample_id']} qc={'PASS' if rec['qc']['passed'] else rec['qc']['issues']} safety={sv}")
    print(f"\nwrote {len(rows)} -> {OUT}\nqc_passed={n_ok}/{len(rows)}  safety_flagged={n_safety}")


if __name__ == "__main__":
    main()
