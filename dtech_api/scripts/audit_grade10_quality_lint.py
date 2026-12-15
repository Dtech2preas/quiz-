"""Cross-subject Grade 10 quality linter (all 6 subjects, post-audit regression guard)."""
from __future__ import annotations

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import engine
import registry
from sanitizer import canonical_choice_key

SUBJECTS = [
    "mathematics",
    "physical_sciences",
    "life_sciences",
    "mathematical_literacy",
    "accounting",
    "agricultural_sciences",
]

UNRESOLVED_BRACE_RE = re.compile(r"\{(?:ans|val)\}")
ARTICLE_ERR_RE = re.compile(r"\ba\s+(?:apple|oak|insect|amphibian|indigenous|animal)\b", re.IGNORECASE)
PLURAL_ONE_RE = re.compile(r"(?<![.\d])(?:\$?1\$?\s+(?:units|hours|camps|bags|minutes|tins|valence electrons)\b)")
PHANTOM_DIAG_RE = re.compile(
    r"(?:shown on the soil texture triangle|see diagram style|(?:Study|Refer to) the [^.]*diagram\b|inspecting the soil profile diagram)",
    re.IGNORECASE,
)
DOUBLE_BRACE_TEX_RE = re.compile(r"(?:\\[A-Za-z]+|[_^])\{\{[^{}]+\}\}|[_^]\{\{\\[A-Za-z]+\{[^{}]+\}\}\}")
SUBSCRIPT_IN_TEXT_RE = re.compile(r"\\text\{[^{}]*_[^{}]*\}")
BARE_UNIT_CARET_RE = re.compile(r"\b(?:cm|dm|mm|km|m|g/cm)\^[23]\b")


def check_math_spans(text: str) -> list[str]:
    errs = []
    if " -> " in text:
        errs.append("plain_arrow")
    if SUBSCRIPT_IN_TEXT_RE.search(text):
        errs.append("subscript_inside_text")
    if text.count("$") % 2 == 1:
        errs.append("odd_dollars")
        return errs
    parts = text.split("$")
    for idx, part in enumerate(parts):
        if idx % 2 == 1:
            if re.search(r"(?<!\\)%", part):
                errs.append("unescaped_percent_in_math")
        else:
            if BARE_UNIT_CARET_RE.search(part):
                errs.append("bare_unit_caret_outside_math")
    return errs


def main() -> int:
    cat = registry.get_catalog(include_indev=True)["grades"]["10"]["subjects"]
    failures = []
    total_checked = 0

    for subj in SUBJECTS:
        topics = [t["id"] if isinstance(t, dict) else t for t in cat[subj]["topics"]]
        for topic in topics:
            for diag_mode in ("none", "svg"):
                payload, err = engine.generate_questions(
                    grade="10",
                    subject=subj,
                    topic=topic,
                    count=40,
                    diagrams=diag_mode,
                    seed=20261215,
                    include_indev=True,
                )
                if err:
                    failures.append(f"{subj}/{topic} ({diag_mode}): engine error {err}")
                    continue
                for q in payload["questions"]:
                    total_checked += 1
                    qid = q.get("id", "?")
                    qt = str(q.get("question", ""))
                    ans = str(q.get("correct_answer", ""))
                    exp = str(q.get("explanation", ""))
                    wrongs = [str(w) for w in q.get("wrong_answers_pool", [])]

                    for field_name, txt in [("q", qt), ("a", ans), ("memo", exp)] + [(f"w{i}", w) for i, w in enumerate(wrongs)]:
                        if UNRESOLVED_BRACE_RE.search(txt):
                            failures.append(f"{subj}/{topic} {qid} {field_name}: unresolved placeholder in {txt[:80]}")
                        if ARTICLE_ERR_RE.search(txt):
                            failures.append(f"{subj}/{topic} {qid} {field_name}: article error in {txt[:80]}")
                        if PLURAL_ONE_RE.search(txt):
                            failures.append(f"{subj}/{topic} {qid} {field_name}: plural 1 error in {txt[:80]}")
                        if DOUBLE_BRACE_TEX_RE.search(txt):
                            failures.append(f"{subj}/{topic} {qid} {field_name}: double-brace TeX in {txt[:80]}")
                        for m_err in check_math_spans(txt):
                            failures.append(f"{subj}/{topic} {qid} {field_name}: {m_err} in {txt[:80]}")

                    if diag_mode == "none" and PHANTOM_DIAG_RE.search(qt):
                        failures.append(f"{subj}/{topic} {qid}: phantom diagram ref when diagrams=none: {qt[:90]}")

                    seen = {canonical_choice_key(ans)}
                    for w in wrongs:
                        wk = canonical_choice_key(w)
                        if wk in seen:
                            failures.append(f"{subj}/{topic} {qid}: duplicate/equivalent choice '{w}' vs '{ans}'")
                        seen.add(wk)

    print(f"Checked {total_checked} questions across {len(SUBJECTS)} subjects.")
    if failures:
        print(f"FAILURES ({len(failures)}):")
        for f in failures[:30]:
            print("  -", f)
        return 1
    print("QUALITY_LINT_6SUBJECTS_100%_PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
