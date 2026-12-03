"""Global post-processing sanitizer for generated D-TECH CAPS questions.

Eliminates universal generation failure patterns across all subjects & grades:
  1. Answer & distractor formatting: strips parenthetical notes, alternate
     forms, status labels, and teaching hints; enforces symmetric visual weight.
  2. Collisions & duplicates: removes any wrong answer matching correct_answer
     or repeating another wrong answer (canonical-value check) + numeric backfill.
  3. Question text cleanliness: strips internal debug tags, case numbers, and
     variant/problem counters; cleans double signs ((x - -4), + -) & spaces.
"""

from __future__ import annotations

import random
import re
from typing import Any, Dict, List, Optional, Set, Tuple


MIN_WRONGS = 6
MAX_WRONGS = 8

_BARE_VALUE_RE = re.compile(
    r"^(?:[A-Za-z][A-Za-z0-9 &/\-]*=\s*)?"
    r"[+\-−±]?\s*(?:R\s*)?\d[\d,\s]*(?:\.\d+)?"
    r"(?:\s*(?:×\s*10[⁻⁰¹²³⁴⁵⁶⁷⁸⁹\-0-9]+|:\s*\d+(?:\.\d+)?))?"
    r"(?:\s*(?:\\pi\s*)?(?:square units|units?|kg|g|mg|t|m|km|cm|mm|m²|m³|cm³|cm\^3|m\^3|dm³|L|mL|N·m⁻¹|N|kN|F|J|kJ|MJ|W|kW|V|kV|mV|A|mA|Ω|Hz|kHz|MHz|rpm|m\^3/min|m/s²|m/s\^2|m/s|s|min|h|hrs?|yr|yrs?|years?|months?|days?|mol|M|Pa|kPa|MPa|\^\\circ|°C|°|K|%|eV|C|μC|nC))?"
    r"\$?\.?$",
    re.IGNORECASE,
)

# Explicit teaching / mistake / alternate-form / status-label phrases inside parens.
_SPOILER_OR_HINT_KW_RE = re.compile(
    r"(?:"
    r"\b(?:omitted|forgot|forgetting|confused|instead|wrong|ignored|ignoring|"
    r"without|mistake|unadjusted|reversed|missing|subtracted|added|divided|"
    r"multiplied|calculated|used\s+.+\s+only|"
    r"opening\s+price|latest\s+batch|latest\s+purchase|"
    r"total\s+available|sales\s+revenue|allocated\s+\d+%|"
    r"wrote\s+off|net\s+realizable|actual\s+production|"
    r"opposing\s+the\s+push|kinetic\s+friction|no\s+bending|no\s+energy|"
    r"simple\s+average|double\s+counted|double-counted|wrong\s+sign|inverted\s+ratio|"
    r"inverted\s*:|gross\s+margin|operating\s+expense|failed\s+to|"
    r"total\s+direct|excess\s+hours|true\s+weight|apparent\s+weightlessness|"
    r"opposite\s+to\s+initial|"
    r"alkaline|acidic|neutral|treat\s+with|remains\s+stationary|under\s+fifo|"
    r"under\s+weighted\s+average|weighted\s+average\s+method|"
    r"apply\s+agricultural\s+lime|micropropagation|skewed\s+to\s+the|"
    r"energised\s+hydrogen|plus\s+central|cytotoxic|prevents\s+desiccation|"
    r"regulated\s+gas|support\s+and\s+long-distance|pressure\s+directly)\b"
    r"|^or\s+\d+"
    r"|^(?:pH|ESP|EC)\s*[=<>≤≥]"
    r")",
    re.IGNORECASE,
)

_TRAILING_PAREN_RE = re.compile(r"\s*\(([^()]+)\)\s*\.?$")

# Scientific binomial like (*Eichhornia crassipes*) or (*Vibrio cholerae*)
_BINOMIAL_PAREN_RE = re.compile(r"^\*[A-Z][a-z]+ [a-z]+\*$")

# Numeric choice extractor (currency, optional label=, ratios, powers of 10, units)
_NUMERIC_CHOICE_RE = re.compile(
    r"^(\$?(?:[A-Za-z][A-Za-z0-9 &/\-]*=\s*)?[+\-−]?\s*(?:R\s*)?)"
    r"(\d[\d,]*(?:\.\d+)?)"
    r"(\s*(?:×\s*10[⁻⁰¹²³⁴⁵⁶⁷⁸⁹\-0-9]+)?"
    r"(?:\s*:\s*\d+(?:\.\d+)?)?"
    r"(?:\s*(?:\\pi\s*)?(?:square units|units?|kg|g|mg|t|m|km|cm|mm|m²|m³|cm³|cm\^3|m\^3|dm³|L|mL|N·m⁻¹|N|kN|F|J|kJ|MJ|W|kW|V|kV|mV|A|mA|Ω|Hz|kHz|MHz|rpm|m\^3/min|m/s²|m/s\^2|m/s|s|min|h|hrs?|yr|yrs?|years?|months?|days?|mol|M|Pa|kPa|MPa|\^\\circ|°C|°|K|%|eV|C|μC|nC))?\$?\.?)$",
    re.IGNORECASE,
)

_COORD_CHOICE_RE = re.compile(
    r"^(\$?\(\s*)(-?\d+(?:\.\d+)?)\s*(;\s*)(-?\d+(?:\.\d+)?)(\s*\)\$?)$"
)

# Prompt debug tags & case/variant counters to strip cleanly
_LEADING_DEBUG_PREFIX_RE = re.compile(
    r"^(?:"
    r"(?:CAPS\s+[A-Za-z &\-]+(?:Problem|Analysis|Synthesis|Investigation|Evaluation)\s*:)"
    r"|(?:(?:[A-Z][A-Za-z &/\-]{2,45}?\s+)?(?:Diagnostic|Diagnostic\s+Case|Case\s+Investigation|Problem|Case|Scenario|Sample|Trial|Variant)\s*(?:#|No\.?\s*)?\d+\s*:)"
    r"|(?:Cytogenetic\s+case\s+investigation\s+\d+\s*:)"
    r"|(?:Advanced\s+(?:calculus|financial|sequence|probability|algebra|functions?|chemistry|physics|newtonian)\s+(?:case|problem)\s+\d+\s*:)"
    r"|(?:Optimization\s*&\s*Curve\s*Analysis\s*:)"
    r"|(?:Advanced\s+(?:Calculus|Annuity)\s+(?:Application|Investigation)\s*:)"
    r"|(?:Amortization\s*&\s*Capital\s*Sinking\s*Fund\s*:)"
    r"|(?:\[[A-Za-z][A-Za-z0-9 \-#]{2,26}\])"
    r")\s*",
    re.IGNORECASE,
)

_INLINE_DEBUG_COUNTER_RE = re.compile(
    r"(?:"
    r"\s*\((?:variant|problem|case|item|trial|sample|set)\s*(?:#|no\.?\s*)?\d+\)"
    r"|\s*\[[A-Z]{2,6}-\d+\]"
    r")",
    re.IGNORECASE,
)


def is_bare_value(text: str) -> bool:
    s = str(text or "").strip()
    return bool(s) and "(" not in s and bool(_BARE_VALUE_RE.match(s))


def _is_preserved_paren(prefix: str, inner: str) -> bool:
    """Return True if trailing ``(inner)`` is genuine math/science notation, not a note."""
    if not prefix or "\\" in inner or "$" in inner:
        return True
    if _BINOMIAL_PAREN_RE.match(inner):
        return True
    # Math function/factor like cos(78°), log_5(x + 1), (x - 2)(x + 3)
    if prefix.endswith((")", "^", "_")) or re.search(r"(?:sin|cos|tan|log|ln|f|g)$", prefix):
        return True
    return False


def _has_strippable_trailing_note(text: str) -> bool:
    m = _TRAILING_PAREN_RE.search(text)
    if not m:
        return False
    prefix = text[: m.start()].strip()
    inner = m.group(1).strip()
    if _is_preserved_paren(prefix, inner):
        return False
    return bool(_SPOILER_OR_HINT_KW_RE.search(inner) or re.search(r"[a-z]{3,}\s+[a-z]{2,}", inner))


def clean_math_and_text(text: str) -> str:
    """Clean double signs, zero terms in circle eqs, and redundant whitespace."""
    s = str(text or "")
    if not s:
        return s

    # Circle/quadratic double-minus and zero-offset cleanup: (x - -4) -> (x + 4), (x - 0)^2 -> x^2
    s = re.sub(r"\(([xy])\s*-\s*-(\d+(?:\.\d+)?)\)", r"(\1 + \2)", s)
    s = re.sub(r"\(([xy])\s*-\s*0(?:\.0+)?\)\^2", r"\1^2", s)
    s = re.sub(r"\(([xy])\s*\+\s*0(?:\.0+)?\)\^2", r"\1^2", s)

    # Algebraic double signs with spaces (preserve things like 10^-3 or scientific notation)
    s = re.sub(r"(?<=\s)\+\s+-\s*(\d)", r"- \1", s)
    s = re.sub(r"(?<=\s)-\s+-\s*(\d)", r"+ \1", s)

    # Collapse multi-spaces inside each line (preserve intentional newlines)
    lines = [re.sub(r"[ \t]{2,}", " ", line).strip() for line in s.splitlines()]
    s = "\n".join(lines).strip()
    s = re.sub(r" +([.,;?!:])", r"\1", s)
    return s


def clean_prompt_text(text: str) -> str:
    """Strip internal debug tags, case numbers, and variant counters from prompts."""
    s = str(text or "").strip()
    if not s:
        return s

    # Iteratively strip stacked leading prefixes if present
    for _ in range(3):
        updated = _LEADING_DEBUG_PREFIX_RE.sub("", s, count=1).strip()
        if updated == s or not updated:
            break
        s = updated

    s = _INLINE_DEBUG_COUNTER_RE.sub("", s)
    s = clean_math_and_text(s)

    if s and s[0].islower():
        s = s[0].upper() + s[1:]
    return s


def strip_choice_note(
    text: str,
    *,
    is_wrong: bool = True,
    correct_is_bare: bool = False,
    force_strip_prose: bool = False,
) -> str:
    """Remove parenthetical hints, alternate forms, and status labels cleanly."""
    s = clean_math_and_text(str(text or "").strip())
    if not s:
        return s

    # Handle up to 2 trailing parentheticals if stacked
    for _ in range(2):
        m = _TRAILING_PAREN_RE.search(s)
        if not m:
            break
        prefix = s[: m.start()].strip()
        inner = m.group(1).strip()
        if _is_preserved_paren(prefix, inner):
            break

        should_strip = False
        if _SPOILER_OR_HINT_KW_RE.search(inner):
            should_strip = True
        elif is_bare_value(prefix) and re.search(r"[a-z]{3,}", inner):
            should_strip = True
        elif force_strip_prose and re.search(r"[a-zA-Z]{2,}", inner):
            should_strip = True
        elif is_wrong and correct_is_bare and is_bare_value(prefix) and re.search(r"[a-z]{3,}", inner):
            should_strip = True

        if not should_strip:
            break
        s = prefix.rstrip(" ,;:-")
    return s


def canonical_choice_key(text: str) -> str:
    """Normalize equivalent number/currency formatting for collision & dup detection."""
    s = str(text or "").strip().rstrip(".")
    s = s.replace("−", "-").replace("–", "-")
    s = re.sub(r"\s*=\s*", "=", s)
    s = re.sub(r"(?<=\d),(?=\d{3}\b)", "", s)
    s = re.sub(r"\.(\d*?[1-9])0+\b", r".\1", s)
    s = re.sub(r"\.0+\b", "", s)
    s = re.sub(r"\s+", " ", s)
    return s.lower().strip()


def _format_like(val: float, use_commas: bool, decimals: int) -> str:
    if decimals > 0:
        return f"{val:,.{decimals}f}" if use_commas else f"{val:.{decimals}f}"
    rounded = int(round(val))
    return f"{rounded:,}" if use_commas else str(rounded)


def synthesize_fallback_distractors(
    correct_answer: str,
    existing_keys: Set[str],
    needed: int,
    rng: Optional[random.Random] = None,
) -> List[str]:
    """Generate clean, non-colliding numeric distractors matching correct format."""
    if needed <= 0:
        return []

    m = _NUMERIC_CHOICE_RE.match(correct_answer.strip())
    if not m:
        cm = _COORD_CHOICE_RE.match(correct_answer.strip())
        if not cm:
            return []
        pre, x_raw, sep, y_raw, suf = cm.groups()
        x_dec = len(x_raw.split(".")[1]) if "." in x_raw else 0
        y_dec = len(y_raw.split(".")[1]) if "." in y_raw else 0
        try:
            xv, yv = float(x_raw), float(y_raw)
        except ValueError:
            return []
        added: List[str] = []
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1), (2, -1), (-2, 1), (1, 1), (-1, -1)]:
            nx = _format_like(xv + dx, False, x_dec)
            ny = _format_like(yv + dy, False, y_dec)
            formatted = f"{pre}{nx}{sep}{ny}{suf}"
            ck = canonical_choice_key(formatted)
            if ck not in existing_keys:
                existing_keys.add(ck)
                added.append(formatted)
                if len(added) >= needed:
                    break
        return added

    prefix, num_raw, suffix = m.group(1), m.group(2), m.group(3)
    use_commas = "," in num_raw
    decimals = len(num_raw.split(".")[1]) if "." in num_raw else 0
    try:
        base_val = float(num_raw.replace(",", ""))
    except ValueError:
        return []

    is_pct = suffix.strip().startswith("%")
    gen_rng = rng or random.Random(2026)

    factors = [0.85, 1.15, 0.75, 1.25, 0.90, 1.10, 0.65, 1.35, 1.50, 0.50]
    gen_rng.shuffle(factors)

    candidates: List[float] = []
    if abs(base_val) < 1e-9:
        candidates.extend([1.0, 2.0, 4.0, 5.0, 8.0, 10.0, 12.0, 15.0])
    else:
        for f in factors:
            candidates.append(base_val * f)
        if decimals == 0 and abs(base_val) <= 25:
            for d in (-4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 8):
                candidates.append(base_val + d)
        else:
            step = max(1.0, round(abs(base_val) * 0.08, decimals))
            for mult in (-2, -1, 1, 2, 3, -3):
                candidates.append(base_val + mult * step)

    added_num: List[str] = []
    for cand in candidates:
        cand_r = round(cand, decimals) if decimals > 0 else float(int(round(cand)))
        if base_val >= 0 and cand_r < 0:
            continue
        if is_pct and (cand_r < 0 or cand_r > 100):
            continue
        if abs(cand_r - base_val) < (10 ** (-decimals - 1) if decimals > 0 else 0.5):
            continue

        formatted = f"{prefix}{_format_like(cand_r, use_commas, decimals)}{suffix}"
        ck = canonical_choice_key(formatted)
        if ck not in existing_keys:
            existing_keys.add(ck)
            added_num.append(formatted)
            if len(added_num) >= needed:
                break

    return added_num


def sanitize_question(
    raw_q: Dict[str, Any], rng: Optional[random.Random] = None
) -> Dict[str, Any]:
    """Sanitize prompt text, explanation, correct_answer, and wrong_answers_pool."""
    q = dict(raw_q)
    if "question" in q:
        q["question"] = clean_prompt_text(str(q["question"]))
    if "explanation" in q and q["explanation"]:
        q["explanation"] = clean_math_and_text(str(q["explanation"]))

    orig_corr = str(q.get("correct_answer", "")).strip()
    raw_wrongs = q.get("wrong_answers_pool")

    # Enforce symmetry: if correct has a trailing note while wrongs mostly don't, strip it!
    wrongs_list = [str(w).strip() for w in raw_wrongs] if isinstance(raw_wrongs, list) else []
    wrongs_with_notes = sum(1 for w in wrongs_list if _has_strippable_trailing_note(w))
    corr_force_strip = _has_strippable_trailing_note(orig_corr) and (
        not wrongs_list or wrongs_with_notes < max(1, len(wrongs_list) // 2)
    )

    corr = strip_choice_note(
        orig_corr, is_wrong=False, correct_is_bare=False, force_strip_prose=corr_force_strip
    )
    q["correct_answer"] = corr

    if not isinstance(raw_wrongs, list):
        return q

    corr_bare = is_bare_value(corr)
    corr_has_note = _has_strippable_trailing_note(corr)
    corr_key = canonical_choice_key(corr)

    seen_keys: Set[str] = {corr_key} if corr_key else set()
    clean_wrongs: List[str] = []

    for w in wrongs_list:
        w_clean = strip_choice_note(
            w,
            is_wrong=True,
            correct_is_bare=corr_bare,
            force_strip_prose=(not corr_has_note and _has_strippable_trailing_note(w)),
        )
        if not w_clean:
            continue
        wk = canonical_choice_key(w_clean)
        if not wk or wk in seen_keys:
            continue
        seen_keys.add(wk)
        clean_wrongs.append(w_clean)

    if len(clean_wrongs) < MIN_WRONGS:
        need = MIN_WRONGS - len(clean_wrongs)
        clean_wrongs.extend(
            synthesize_fallback_distractors(corr, seen_keys, need, rng=rng)
        )

    q["wrong_answers_pool"] = clean_wrongs[:MAX_WRONGS]
    return q


def sanitize_pool(
    questions: List[Dict[str, Any]], seed: int = 2026
) -> List[Dict[str, Any]]:
    """Sanitize every question in a generated pool deterministically."""
    rng = random.Random(seed)
    return [sanitize_question(q, rng=rng) for q in questions]
