"""Automated cross-subject Grade 10 invariant test suite (pytest & CLI)."""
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
ARTICLE_ERR_RE = re.compile(
    r"\b(?:a|A)\s+(?:\$?(?:8\d?|11|18)\b|(?:apple|oak|insect|amphibian|indigenous|animal|oscillating|early|isotonic|alkaline|acidic|aqueous|electrode|electron|atom|ion|enzyme|organelle|equation|isosceles|equilateral|obtuse|acute)\b)"
)
PLURAL_ONE_RE = re.compile(
    r"(?<![.\d])(?:\$?1\$?(?:\\text\{\s*|\s+)(?:units|hours|camps|bags|minutes|tins|half-lives|valence electrons)\b)"
)
BROKEN_ORDINAL_RE = re.compile(r"(?<!\d)(?:\d*[02-9]1th|\d*[02-9]?[23]th)\b")
PHANTOM_DIAG_RE = re.compile(
    r"(?:shown on the soil texture triangle|see diagram style|(?:Study|Refer to) the [^.]*diagram\b|inspecting the soil profile diagram)",
    re.IGNORECASE,
)
DOUBLE_BRACE_TEX_RE = re.compile(r"(?:\\[A-Za-z]+|[_^])\{\{[^{}]+\}\}|[_^]\{\{\\[A-Za-z]+\{[^{}]+\}\}\}")
SUBSCRIPT_IN_TEXT_RE = re.compile(r"\\text\{[^{}]*_[^{}]*\}")
NESTED_TEXT_R_RE = re.compile(r"\\text\{[^{}]*\\text\{R\}[^{}]*\}")
BARE_UNIT_CARET_RE = re.compile(r"\b(?:cm|dm|mm|km|m|g/cm)\^[23]\b")
SVG_RAW_SUB_RE = re.compile(r"<text\b[^>]*>[^<]*[A-Za-z\)]_\{?\d+\}?[^<]*</text>")


def _check_math_spans(text: str) -> list[str]:
    errs = []
    if " -> " in text:
        errs.append("plain_arrow")
    if SUBSCRIPT_IN_TEXT_RE.search(text):
        errs.append("subscript_inside_text")
    if NESTED_TEXT_R_RE.search(text):
        errs.append("nested_text_R")
    if text.count("$") % 2 == 1:
        errs.append("odd_dollars")
        return errs
    parts = text.split("$")
    for idx, part in enumerate(parts):
        if idx % 2 == 1:
            if re.search(r"(?<!\\)%", part):
                errs.append("unescaped_percent_in_math")
            if re.search(r"\^\d{2,}", part):
                errs.append("unbraced_multidigit_exponent")
        else:
            if BARE_UNIT_CARET_RE.search(part):
                errs.append("bare_unit_caret_outside_math")
    return errs


def run_invariants() -> list[str]:
    cat = registry.get_catalog(include_indev=True)["grades"]["10"]["subjects"]
    failures: list[str] = []
    total_checked = 0

    for subj in SUBJECTS:
        topics = [t["id"] if isinstance(t, dict) else t for t in cat[subj]["topics"]]
        for topic in topics:
            for diag_mode in ("none", "svg"):
                payload, err = engine.generate_questions(
                    grade="10",
                    subject=subj,
                    topic=topic,
                    count=25,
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
                            failures.append(f"{subj}/{topic} {qid} {field_name}: unresolved placeholder")
                        if ARTICLE_ERR_RE.search(txt):
                            failures.append(f"{subj}/{topic} {qid} {field_name}: article error in {txt[:80]}")
                        if PLURAL_ONE_RE.search(txt):
                            failures.append(f"{subj}/{topic} {qid} {field_name}: plural 1 error in {txt[:80]}")
                        if BROKEN_ORDINAL_RE.search(txt):
                            failures.append(f"{subj}/{topic} {qid} {field_name}: broken ordinal in {txt[:80]}")
                        if DOUBLE_BRACE_TEX_RE.search(txt):
                            failures.append(f"{subj}/{topic} {qid} {field_name}: double-brace TeX in {txt[:80]}")
                        for m_err in _check_math_spans(txt):
                            failures.append(f"{subj}/{topic} {qid} {field_name}: {m_err} in {txt[:80]}")

                    if diag_mode == "none" and PHANTOM_DIAG_RE.search(qt):
                        failures.append(f"{subj}/{topic} {qid}: phantom diagram ref when diagrams=none")

                    if diag_mode == "svg" and q.get("diagram_svg"):
                        svg = str(q["diagram_svg"])
                        if SVG_RAW_SUB_RE.search(svg):
                            failures.append(f"{subj}/{topic} {qid}: raw _digit subscript in diagram_svg")
                        if "How is this cell classified?" in qt and ("Animal Cell Diagram" in svg or "Plant Cell Diagram" in svg):
                            failures.append(f"{subj}/{topic} {qid}: cell classification spoiler in diagram_svg")
                        if "In a cell diagram, which organelle" in qt and ("Cell wall" in svg or "Chloroplast" in svg):
                            failures.append(f"{subj}/{topic} {qid}: organelle label spoiler in diagram_svg")

                    seen = {canonical_choice_key(ans)}
                    for w in wrongs:
                        wk = canonical_choice_key(w)
                        if wk in seen:
                            failures.append(f"{subj}/{topic} {qid}: duplicate/equivalent choice '{w}' vs '{ans}'")
                        seen.add(wk)

                    # Regression check: isotonic interval must match positive->negative crossing in table
                    if "isotonic point of the potato cell sap" in qt:
                        pairs = re.findall(r"\$([0-9.]+)\\text\{\s*mol\}[^$]*\\to\s*([+\-0-9.]+)\\%\$", qt)
                        for idx in range(len(pairs) - 1):
                            c1, v1 = pairs[idx]
                            c2, v2 = pairs[idx + 1]
                            if float(v1) > 0 and float(v2) < 0:
                                expected_span = f"Between ${c1}$ and ${c2}"
                                if expected_span not in ans:
                                    failures.append(f"{subj}/{topic} {qid}: isotonic mismatch {ans} vs {expected_span}")

                    # Regression check: 3*tan(30) must rationalize to sqrt(3)
                    if "\\tan 30^\\circ" in qt and "\\frac{3}{\\sqrt{3}}" in ans:
                        failures.append(f"{subj}/{topic} {qid}: unrationalized 3/sqrt(3) in {ans}")

                    # Grade 10 Math regression checks
                    if subj == "mathematics":
                        if re.search(r"\\frac\{([^}]+)\}\{([^}]+)\}\s*=\s*\\frac\{\1\}\{\2\}", exp):
                            failures.append(f"{subj}/{topic} {qid}: redundant fraction identity in memo")
                        if topic == "probability":
                            for w in wrongs:
                                mw = re.fullmatch(r"\$?(\d+\.\d+)\$?", w.strip())
                                if mw and (float(mw.group(1)) < 0.0 or float(mw.group(1)) > 1.0):
                                    failures.append(f"{subj}/{topic} {qid}: out-of-range probability distractor '{w}'")
                        if diag_mode == "svg" and isinstance(q.get("diagram"), dict):
                            d_cfg = q["diagram"]
                            svg = str(q.get("diagram_svg") or "")
                            if d_cfg.get("type") == "histogram_frequency":
                                if not d_cfg.get("bins") or not d_cfg.get("freqs"):
                                    failures.append(f"{subj}/{topic} {qid}: histogram_frequency missing bins/freqs")
                                else:
                                    for freq_val in d_cfg["freqs"]:
                                        if f">{freq_val}<" not in svg:
                                            failures.append(f"{subj}/{topic} {qid}: histogram SVG missing freq {freq_val}")
                            if d_cfg.get("type") == "hyperbola_graph" and "Write down the equations of the asymptotes" in qt:
                                q_param = d_cfg.get("q")
                                if q_param is not None and f">y = {q_param}<" in svg:
                                    failures.append(f"{subj}/{topic} {qid}: hyperbola SVG leaks asymptote y = {q_param}")

    # Cross-seed ID stability check (no colliding IDs for different questions)
    p111, _ = engine.generate_questions("10", "mathematics", topic="algebra", count=30, seed=111, include_indev=True)
    p222, _ = engine.generate_questions("10", "mathematics", topic="algebra", count=30, seed=222, include_indev=True)
    id_map_111 = {q["id"]: q["question"] for q in p111["questions"]}
    for q in p222["questions"]:
        if q["id"] in id_map_111 and id_map_111[q["id"]] != q["question"]:
            failures.append(f"id_collision: {q['id']} reused for different questions across seeds")

    # Public catalog & selective Grade 10 Math promotion check
    pub_cat = registry.get_catalog(include_indev=False)
    if pub_cat["total_topics"] != 120:
        failures.append(f"public catalog total_topics={pub_cat['total_topics']} (expected 120)")
    if "10" not in pub_cat["grades"]:
        failures.append("public catalog missing Grade 10")
    else:
        g10_subjs = list(pub_cat["grades"]["10"]["subjects"].keys())
        if g10_subjs != ["mathematics"]:
            failures.append(f"public Grade 10 subjects={g10_subjs} (expected ['mathematics'])")
    _, acc_err = engine.generate_questions("10", "accounting", count=5, include_indev=False)
    if not acc_err or acc_err[0] != 404:
        failures.append(f"expected 404 for public grade=10 accounting, got {acc_err}")

    print(f"Invariant suite checked {total_checked} questions across {len(SUBJECTS)} subjects.")
    return failures


def test_grade10_invariants() -> None:
    failures = run_invariants()
    assert not failures, "Invariant failures:\n" + "\n".join(failures[:30])


if __name__ == "__main__":
    errs = run_invariants()
    if errs:
        print(f"FAILURES ({len(errs)}):")
        for e in errs[:30]:
            print("  -", e)
        raise SystemExit(1)
    print("TEST_QUESTION_INVARIANTS_100%_PASS")
