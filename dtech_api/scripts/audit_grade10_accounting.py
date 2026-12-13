#!/usr/bin/env python3
"""Grade 10 Accounting quality-gate audit (SOP Stage 3)."""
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

GRADE, SUBJECT = "10", "accounting"
DBE_LEVELS = {"Lower Order", "Middle Order", "Higher Order"}
EXPECTED_TERMS = {
    "accounting_concepts_equation": {1},
    "cash_credit_journals": {1, 2},
    "general_ledger_trial_balance": {1, 2},
    "year_end_adjustments_financial_statements": {3},
    "bank_reconciliation_salaries_wages": {2},
    "vat_cost_budgeting_ethics": {4},
}
LEAKAGE = {
    "accounting_concepts_equation": [r"partnership", r"share capital", r"cash flow statement", r"weighted average"],
    "cash_credit_journals": [r"partnership", r"share capital", r"dividends", r"\bFIFO\b"],
    "general_ledger_trial_balance": [r"appropriation account", r"shareholders", r"retained income"],
    "year_end_adjustments_financial_statements": [r"appropriation account", r"share capital", r"dividends", r"cash flow statement", r"\bFIFO\b"],
    "bank_reconciliation_salaries_wages": [r"share capital", r"dividends", r"audit report"],
    "vat_cost_budgeting_ethics": [r"break[- ]even units", r"direct material cost per unit.*work-in-progress.*finished goods.*statement of comprehensive", r"share capital"],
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
