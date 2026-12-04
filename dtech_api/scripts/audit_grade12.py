#!/usr/bin/env python3
"""Automated Grade 12 quality, seed-uniqueness, lazy-speed & SVG audit harness."""

from __future__ import annotations

import argparse
import os
import re
import sys
import time

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from engine import _run_topic_pool, generate_questions, resolve_topics
from registry import get_catalog
from sanitizer import _has_strippable_trailing_note, canonical_choice_key


DEBUG_TAG_RE = re.compile(
    r"^\s*\[[^\]]+\]\s*|\(\s*variant\s+\d+\s*\)|(?:Diagnostic|Problem|Case|Batch|Version|Template)\s*\d+\s*:",
    re.I,
)
SIGN_GLITCH_RE = re.compile(r"\+\s*-|-\s*-")
RAW_SCI_RE = re.compile(r"(?<![A-Za-z0-9_])\d+(?:\.\d+)?[eE][+\-]\d+\b")
PLAIN_CHEM_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?:CaCO3|Na2CO3|NaHCO3|H2SO4|H2O2|H2O|H3PO4|HNO3|H2CO3|H2S|NH3|NH4|CO2|SO2|SO3|NO2|N2O4|N2O|Cl2|Br2|CH4|C\d+H\d+)(?![A-Za-z0-9_])"
    r"|\\text\{(?:CaCO3|Na2CO3|NaHCO3|H2SO4|H2O2|H2O|H3PO4|HNO3|H2CO3|H2S|NH3|NH4|CO2|SO2|SO3|NO2|N2O4|N2O|Cl2|Br2|I2|H2|O2|N2|CH4|C\d+H\d+[A-Za-z0-9]*)\}"
    r"|/(?:I2|H2|Cl2|Br2|O2)\b"
)


def audit_topic(grade: str, subject: str, topic_id: str, min_seed_uniq: float) -> bool:
    specs, err = resolve_topics(grade, subject, topic_id)
    if err or not specs:
        print(f"FAIL {subject}/{topic_id}: resolve error {err}")
        return False
    sp = specs[0]

    t_full0 = time.perf_counter()
    p1 = _run_topic_pool(sp, seed=101)
    full_ms = (time.perf_counter() - t_full0) * 1000
    p2 = _run_topic_pool(sp, seed=202)

    q1 = {q.get("question", "") for q in p1}
    q2 = {q.get("question", "") for q in p2}
    seed_uniq = (len(q2 - q1) / max(1, len(q2))) * 100.0

    diffs = {d: sum(1 for q in p1 if q.get("difficulty") == d) for d in ("easy", "medium", "hard")}

    # Sanitizer & spoiler checks on full pool
    collisions = dup_wrongs = under_5 = hint_notes = debug_tags = sign_glitches = dup_prompts = diag_spoilers = raw_sci = plain_chem = 0
    seen_q = set()
    for q in p1:
        qt = str(q.get("question", ""))
        expl = str(q.get("explanation", ""))
        if qt in seen_q:
            dup_prompts += 1
        seen_q.add(qt)
        if DEBUG_TAG_RE.search(qt):
            debug_tags += 1
        if SIGN_GLITCH_RE.search(qt) or SIGN_GLITCH_RE.search(str(q.get("correct_answer", ""))):
            sign_glitches += 1

        ca = str(q.get("correct_answer", ""))
        ca_c = canonical_choice_key(ca)
        wrongs = q.get("wrong_answers_pool") or []
        if len(wrongs) < 5:
            under_5 += 1
        seen_w = set()
        for w in wrongs:
            wc = canonical_choice_key(str(w))
            if wc == ca_c:
                collisions += 1
            if wc in seen_w:
                dup_wrongs += 1
            seen_w.add(wc)
            if _has_strippable_trailing_note(str(w)):
                hint_notes += 1
        if _has_strippable_trailing_note(ca):
            hint_notes += 1

        for field_txt in (qt, ca, expl, *(str(w) for w in wrongs)):
            if RAW_SCI_RE.search(field_txt):
                raw_sci += 1
            if PLAIN_CHEM_RE.search(field_txt):
                plain_chem += 1

        diag = q.get("diagram")
        if isinstance(diag, dict) and len(ca) >= 4:
            cfg = diag.get("config") or {}
            title = str(cfg.get("title", ""))
            if ca in title:
                diag_spoilers += 1

    # Lazy generation + SVG check via public engine entrypoint
    t_lazy0 = time.perf_counter()
    lazy_payload, lazy_err = generate_questions(
        grade=grade,
        subject=subject,
        topic=topic_id,
        difficulty="hard",
        count=15,
        seed=303,
        diagrams="svg",
    )
    lazy_ms = (time.perf_counter() - t_lazy0) * 1000

    svg_failures = 0
    diag_count_in_pool = sum(1 for q in p1 if q.get("diagram"))
    if lazy_err or not lazy_payload:
        print(f"FAIL {subject}/{topic_id}: lazy run failed {lazy_err}")
        return False

    lazy_qs = lazy_payload["questions"]
    for lq in lazy_qs:
        if lq.get("diagram") is not None:
            svg = str(lq.get("diagram_svg") or "")
            if "<svg" not in svg or "</svg>" not in svg:
                svg_failures += 1

    # Also test full SVG batch across a mixed 25-question sample
    mix_payload, mix_err = generate_questions(
        grade=grade,
        subject=subject,
        topic=topic_id,
        difficulty="mixed",
        count=25,
        seed=404,
        diagrams="svg",
    )
    mix_diag = 0
    if not mix_err and mix_payload:
        for mq in mix_payload["questions"]:
            if mq.get("diagram") is not None:
                mix_diag += 1
                svg = str(mq.get("diagram_svg") or "")
                if "<svg" not in svg or "</svg>" not in svg:
                    svg_failures += 1

    ok = (
        len(p1) == 1000
        and diffs == {"easy": 300, "medium": 500, "hard": 200}
        and seed_uniq >= min_seed_uniq
        and collisions == 0
        and dup_wrongs == 0
        and under_5 == 0
        and hint_notes == 0
        and debug_tags == 0
        and sign_glitches == 0
        and dup_prompts == 0
        and diag_spoilers == 0
        and raw_sci == 0
        and plain_chem == 0
        and svg_failures == 0
        and len(lazy_qs) == 15
        and all(q.get("difficulty") == "hard" for q in lazy_qs)
    )
    status = "PASS" if ok else "FAIL"
    print(
        f"[{status}] {topic_id:<14} | pool={len(p1)} {diffs} | seedUniq={seed_uniq:5.1f}% "
        f"| diag={diag_count_in_pool:3d}/1000 | svgFail={svg_failures} | full={full_ms:6.1f}ms | lazy15={lazy_ms:5.1f}ms"
    )
    if not ok:
        print(
            f"   details: coll={collisions} dupW={dup_wrongs} under5={under_5} hints={hint_notes} "
            f"dbg={debug_tags} sign={sign_glitches} dupP={dup_prompts} spoil={diag_spoilers} "
            f"rawSci={raw_sci} plainChem={plain_chem} svgFail={svg_failures} lazyN={len(lazy_qs)}"
        )
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit Grade 12 CAPS generators")
    parser.add_argument("--subject", default="mathematics", help="Subject ID or 'all'")
    parser.add_argument("--paper", type=int, default=None, help="Optional paper number filter (e.g. 1 or 2)")
    parser.add_argument("--topics", default=None, help="Optional comma-separated topic IDs to audit")
    parser.add_argument("--min-seed-uniq", type=float, default=85.0)
    args = parser.parse_args()

    cat = get_catalog(grade="12")
    subjects = cat["grades"]["12"]["subjects"]
    target_subjects = list(subjects.keys()) if args.subject == "all" else [args.subject]
    topic_filter = {t.strip() for t in args.topics.split(",") if t.strip()} if args.topics else None

    all_ok = True
    for sid in target_subjects:
        if sid not in subjects:
            print(f"Unknown Grade 12 subject: {sid}")
            return 2
        topics_list = list(subjects[sid]["topics"])
        if args.paper is not None:
            topics_list = [top for top in topics_list if top.get("paper") == args.paper]
        if topic_filter is not None:
            topics_list = [top for top in topics_list if top["id"] in topic_filter]
        if not topics_list:
            print(f"No matching topics for Grade 12 {sid} (paper={args.paper}, topics={args.topics})")
            return 2
        print(f"\n=== Auditing Grade 12 {sid} ({len(topics_list)} topics) ===")
        for top in topics_list:
            if not audit_topic("12", sid, top["id"], args.min_seed_uniq):
                all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
