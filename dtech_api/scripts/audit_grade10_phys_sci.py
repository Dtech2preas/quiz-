#!/usr/bin/env python3
"""Grade 10 Physical Sciences quality-gate audit (SOP Stage 3).

Usage:
    python3 scripts/audit_grade10_phys_sci.py                # all topics
    python3 scripts/audit_grade10_phys_sci.py waves_sound electrostatics
    python3 scripts/audit_grade10_phys_sci.py --show-hits --samples 1 waves_sound
"""
import collections
import os
import re
import sys
import warnings
import xml.etree.ElementTree as ET

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
warnings.simplefilter("error", SyntaxWarning)

import engine  # noqa: E402
import registry  # noqa: E402

GRADE, SUBJECT = "10", "physical_sciences"
DBE_LEVELS = {
    "Recall",
    "Comprehension",
    "Analysis & Application",
    "Evaluation & Synthesis",
}
EXPECTED_TERMS = {
    "waves_sound": {1},
    "electromagnetic_radiation": {1},
    "electrostatics": {1},
    "electric_circuits": {1, 2},
    "mechanics_motion": {3},
    "mechanical_energy": {4},
    "matter_materials": {2},
    "atomic_structure_periodic_table": {2},
    "chemical_bonding": {2},
    "chemical_change_stoichiometry": {2, 3},
}

# Grade 11/12 leakage markers (scope guardrails, curriculum_standards §5)
LEAKAGE = {
    "waves_sound": [
        r"snell",
        r"refractive index",
        r"diffraction",
        r"interference",
        r"doppler",
    ],
    "electromagnetic_radiation": [
        r"photoelectric",
        r"work function",
        r"threshold frequency",
        r"W_0",
        r"f_0",
    ],
    "electrostatics": [
        r"coulomb",
        r"kQ_1Q_2",
        r"electric field strength",
        r"E\s*=\s*F/q",
        r"E\s*=\s*kQ/r",
    ],
    "electric_circuits": [
        r"internal resistance",
        r"lost volts",
        r"emf\s*=\s*I\(R\s*\+\s*r\)",
        r"electrical power",
        r"\bkWh\b",
        r"P\s*=\s*VI",
    ],
    "mechanics_motion": [
        r"F_\{?net\}?\s*=\s*ma",
        r"newton'?s second",
        r"newton'?s third",
        r"coefficient of.*friction",
        r"\\mu_k",
        r"momentum",
        r"impulse",
        r"vertical projectile",
    ],
    "mechanical_energy": [
        r"work[- ]energy theorem",
        r"W_\{?net\}?\s*=\s*\\Delta E_k",
        r"W_\{?nc\}?",
        r"non[- ]conservative",
        r"P\s*=\s*W/",
    ],
    "matter_materials": [
        r"pV\s*=\s*nRT",
        r"ideal gas",
        r"boyle",
        r"charles",
        r"intermolecular",
        r"dipole[- ]dipole",
        r"hydrogen bond",
        r"london force",
    ],
    "atomic_structure_periodic_table": [
        r"hybridi[sz]ation",
        r"sp\^?[23]",
        r"3d\^?\{?\d",
        r"transition metal",
    ],
    "chemical_bonding": [
        r"vsepr",
        r"tetrahedral",
        r"trigonal",
        r"pyramidal",
        r"bond energy",
        r"\\Delta H",
    ],
    "chemical_change_stoichiometry": [
        r"pV\s*=\s*nRT",
        r"K_c",
        r"equilibrium constant",
        r"titration",
        r"conjugate acid",
        r"oxidation number",
        r"\bpH\s*=",
    ],
}

BAD_PATTERNS = {
    "which_of_following": re.compile(r"which of the following", re.I),
    "markdown_bold": re.compile(r"\*\*"),
    "sci_notation": re.compile(r"\d[eE][+-]?\d"),
    "double_sign": re.compile(r"\+\s*-\s*\d|-\s*-\s*\d|\+\s*\+"),
    "nan_undef": re.compile(r"\bNaN\b|\bundefined\b|\bNone\b"),
}

SHOW_HITS = False


def text_of(q):
    parts = [q.get("question", ""), q.get("correct_answer", ""), q.get("explanation", "")]
    parts += [str(o) for o in (q.get("wrong_answers_pool") or [])]
    return "\n".join(str(p) for p in parts)


def dollar_issue(s):
    s = str(s or "")
    return "$$" in s or s.count("$") % 2 == 1


def audit_topic(topic, samples=0):
    issues = []

    def gen(**kw):
        payload, err = engine.generate_questions(GRADE, SUBJECT, topic, include_indev=True, fresh=True, **kw)
        if err:
            issues.append(f"engine error {err}")
            return {"questions": []}
        return payload

    res = gen(difficulty="mixed", mode="mcq", count=100)
    qs = res.get("questions", [])
    n = len(qs)
    uniq = len({q.get("question") for q in qs})
    diffs = collections.Counter(q.get("difficulty") for q in qs)
    subs = {q.get("subtopic") or (q.get("tags") or {}).get("subtopic") for q in qs}
    cogs = collections.Counter((q.get("tags") or {}).get("cognitive_level") for q in qs)
    terms = collections.Counter((q.get("tags") or {}).get("term") for q in qs)

    if n != 100 or uniq != 100:
        issues.append(f"mixed count/unique {n}/{uniq}")
    if diffs["easy"] < 15 or diffs["medium"] < 30 or diffs["hard"] < 10:
        issues.append(f"diff balance {dict(diffs)}")
    if len(subs) < 4:
        issues.append(f"only {len(subs)} subtopics")
    bad_cogs = [c for c in cogs if c not in DBE_LEVELS]
    if bad_cogs:
        issues.append(f"non-DBE cognitive levels {bad_cogs}")
    bad_terms = [t for t in terms if t not in EXPECTED_TERMS.get(topic, set())]
    if bad_terms:
        issues.append(f"term tags {dict(terms)}")

    pattern_hits = collections.Counter()
    hit_examples = collections.defaultdict(list)
    leak_hits = collections.Counter()
    min_opts = 99
    for q in qs:
        txt = text_of(q)
        for name, rx in BAD_PATTERNS.items():
            m = rx.search(txt)
            if m:
                pattern_hits[name] += 1
                if len(hit_examples[name]) < 3:
                    lo = max(0, m.start() - 60)
                    hit_examples[name].append(txt[lo:m.end() + 60].replace("\n", " || "))
        for lp in LEAKAGE.get(topic, []):
            m = re.search(lp, txt, re.I)
            if m:
                leak_hits[lp] += 1
                if len(hit_examples["LEAK:" + lp]) < 2:
                    lo = max(0, m.start() - 60)
                    hit_examples["LEAK:" + lp].append(txt[lo:m.end() + 60].replace("\n", " || "))
        opts = q.get("wrong_answers_pool") or []
        min_opts = min(min_opts, len(opts))
        if q.get("correct_answer") in opts:
            pattern_hits["answer_in_distractors"] += 1
        for fld in ("question", "correct_answer", "explanation"):
            if dollar_issue(q.get(fld)):
                pattern_hits[f"latex_dollar_{fld}"] += 1
                if len(hit_examples[f"latex_dollar_{fld}"]) < 2:
                    hit_examples[f"latex_dollar_{fld}"].append(str(q.get(fld))[:200])
        if any(dollar_issue(o) for o in opts):
            pattern_hits["latex_dollar_distractor"] += 1
        if len(str(q.get("explanation", ""))) < 40:
            pattern_hits["thin_memo"] += 1

    if pattern_hits:
        issues.append(f"patterns {dict(pattern_hits)}")
    if leak_hits:
        issues.append(f"LEAKAGE {dict(leak_hits)}")
    if min_opts < 5:
        issues.append(f"min distractors {min_opts}")

    for d in ("easy", "medium", "hard"):
        r = gen(difficulty=d, mode="mcq", count=20)
        dq = r.get("questions", [])
        if len(dq) != 20 or len({q["question"] for q in dq}) != 20 or any(q.get("difficulty") != d for q in dq):
            issues.append(f"{d} 20-pull failed ({len(dq)})")

    ex = gen(difficulty="mixed", mode="exam", count=20).get("questions", [])
    if len(ex) != 20 or any(BAD_PATTERNS["which_of_following"].search(q.get("question", "")) for q in ex):
        issues.append(f"exam pull {len(ex)}")

    svg_q = gen(difficulty="mixed", mode="mcq", count=40, diagrams="svg").get("questions", [])
    svg_n = 0
    for q in svg_q:
        s = q.get("diagram_svg")
        if s:
            svg_n += 1
            try:
                ET.fromstring(s)
            except ET.ParseError as e:
                issues.append(f"SVG XML error {e}")
                break
            if "NaN" in s or "undefined" in s:
                issues.append("SVG NaN/undefined")
                break

    print(f"\n=== {topic} ===  n={n} uniq={uniq} diffs={dict(diffs)} subtopics={len(subs)} svg={svg_n}/40")
    print(f"    cognitive={dict(cogs)} terms={dict(terms)}")
    print("    " + ("PASS" if not issues else "FAIL: " + " | ".join(issues)))
    if SHOW_HITS:
        for k, exs in hit_examples.items():
            for ex_item in exs:
                print(f"      - {k}: ...{ex_item}...")
    if samples:
        by_d = collections.defaultdict(list)
        for q in qs:
            by_d[q.get("difficulty")].append(q)
        for d in ("easy", "medium", "hard"):
            for q in by_d[d][:samples]:
                print(f"\n  [{d.upper()} | {q.get('subtopic')} | {(q.get('tags') or {}).get('cognitive_level')}]")
                print(f"  Q: {q.get('question')}")
                print(f"  A: {q.get('correct_answer')}")
                print(f"  Wrong: {q.get('wrong_answers_pool')}")
                print(f"  Memo: {q.get('explanation')}")
    return not issues


def main():
    global SHOW_HITS
    args = sys.argv[1:]
    if "--show-hits" in args:
        SHOW_HITS = True
        args.remove("--show-hits")
    samples = 0
    if "--samples" in args:
        i = args.index("--samples")
        samples = int(args[i + 1])
        del args[i:i + 2]
    topics = args or [t.id for t in registry.get_topics(GRADE, SUBJECT, include_indev=True)]
    results = {}
    for t in topics:
        try:
            results[t] = audit_topic(t, samples)
        except Exception as e:  # noqa: BLE001
            print(f"\n=== {t} ===\n    FAIL: generator crashed: {type(e).__name__}: {str(e)[:300]}")
            results[t] = False
    print("\nSUMMARY:", {t: ("PASS" if ok else "FAIL") for t, ok in results.items()})
    sys.exit(0 if all(results.values()) else 1)


if __name__ == "__main__":
    main()
