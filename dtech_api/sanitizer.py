"""Global post-processing sanitizer for generated D-TECH CAPS questions.

Eliminates three universal parametric generation failure patterns across all
subjects and grades:
  1. Wrong-answer collisions (distractor matching correct_answer)
  2. Duplicate wrong answers within wrong_answers_pool
  3. Spoiler/mistake notes appended inside choice strings
"""

from __future__ import annotations

import random
import re
from typing import Any, Dict, List, Optional, Set


MIN_WRONGS = 6
MAX_WRONGS = 8

_BARE_VALUE_RE = re.compile(
    r"^(?:[A-Za-z][A-Za-z0-9 &/\-]*=\s*)?"
    r"[+\-−±]?\s*(?:R\s*)?\d[\d,\s]*(?:\.\d+)?"
    r"(?:\s*(?:%|units?|kg|g|mg|t|m|km|cm|mm|m²|m³|cm³|dm³|L|mL|N|kN|J|kJ|MJ|W|kW|V|kV|mV|A|mA|Ω|Hz|kHz|MHz|s|min|h|hrs?|yr|yrs?|years?|months?|days?|mol|M|Pa|kPa|MPa|°C|°|K|eV|C|μC|nC))?"
    r"\.?$",
    re.IGNORECASE,
)

# Explicit teaching / mistake-explanation phrases sometimes left in distractors.
_SPOILER_KW_RE = re.compile(
    r"\b(?:"
    r"omitted|forgot|forgetting|confused|instead|wrong|ignored|ignoring|"
    r"without|mistake|unadjusted|reversed|missing|subtracted|added|divided|"
    r"multiplied|calculated\s+.+\s+instead|used\s+.+\s+only|"
    r"opening\s+price\s+only|latest\s+batch\s+price|latest\s+purchase\s+price|"
    r"total\s+available\s+cost|sales\s+revenue\s+only|allocated\s+\d+%|"
    r"wrote\s+off|net\s+realizable\s+value\s+as|actual\s+production\s+volume|"
    r"opposing\s+the\s+push|kinetic\s+friction|no\s+bending\s+occurs|"
    r"simple\s+average\s+of\s+unit\s+prices|double\s+counted|double-counted|"
    r"wrong\s+sign|inverted\s+ratio|gross\s+margin\s+instead"
    r")\b",
    re.IGNORECASE,
)

_TRAILING_PAREN_RE = re.compile(r"\s*\(([^()]+)\)\s*\.?$")

# Matches optional label/currency prefix, numeric value, and optional suffix.
_NUMERIC_CHOICE_RE = re.compile(
    r"^(\$?(?:[A-Za-z][A-Za-z0-9 &/\-]*=\s*)?[+\-−]?\s*(?:R\s*)?)"
    r"(\d[\d,]*(?:\.\d+)?)"
    r"(\s*(?:\\pi\s*)?(?:square units|units?|kg|g|mg|t|m|km|cm|mm|m²|m³|cm³|dm³|L|mL|N·m⁻¹|N|kN|J|kJ|MJ|W|kW|V|kV|mV|A|mA|Ω|Hz|kHz|MHz|rpm|m\^3/min|m/s²|m/s\^2|m/s|s|min|h|hrs?|yr|yrs?|years?|months?|days?|mol|M|Pa|kPa|MPa|\^\\circ|°C|°|K|%|eV|C|μC|nC)?\$?\.?)$",
    re.IGNORECASE,
)

_COORD_CHOICE_RE = re.compile(
    r"^(\$?\(\s*)(-?\d+(?:\.\d+)?)\s*(;\s*)(-?\d+(?:\.\d+)?)(\s*\)\$?)$"
)


def is_bare_value(text: str) -> bool:
    s = str(text or "").strip()
    return bool(s) and "(" not in s and bool(_BARE_VALUE_RE.match(s))


def strip_spoiler_note(
    text: str, *, is_wrong: bool = True, correct_is_bare: bool = False
) -> str:
    """Remove parenthetical spoiler/teaching notes without breaking formulas."""
    s = str(text or "").strip()
    if not s:
        return s

    m = _TRAILING_PAREN_RE.search(s)
    if not m:
        return s

    inner = m.group(1).strip()
    prefix = s[: m.start()].strip()

    # Never strip LaTeX expressions, algebraic expressions, or empty/prefixless parens.
    if not prefix or "\\" in inner or "=" in inner and len(inner) < 12:
        return s

    has_latex_or_chem = "$" in s[: m.start()] or "\\" in s
    if is_wrong:
        # 1. Explicit mistake/debug explanation phrase inside parens.
        if _SPOILER_KW_RE.search(inner) and "$" not in inner:
            return prefix
        # 2. Asymmetric trailing prose note when correct_answer is a clean bare value.
        if (
            correct_is_bare
            and is_bare_value(prefix)
            and re.search(r"[a-z]{3,}\s+[a-z]{2,}", inner)
            and not has_latex_or_chem
        ):
            return prefix
    else:
        # On correct_answer itself, only strip obvious debug/mistake hints.
        if _SPOILER_KW_RE.search(inner) and "$" not in inner:
            return prefix

    return s


def canonical_choice_key(text: str) -> str:
    """Normalize equivalent number/currency formatting for collision & dup detection."""
    s = str(text or "").strip().rstrip(".")
    s = s.replace("−", "-").replace("–", "-")
    # Strip spaces around '=' and currency 'R ' normalization
    s = re.sub(r"\s*=\s*", "=", s)
    # Remove thousands commas inside digits (e.g. 1,600,000.00 -> 1600000.00)
    s = re.sub(r"(?<=\d),(?=\d{3}\b)", "", s)
    # Normalize trailing decimal zeros: 2.50 -> 2.5, 1600000.00 -> 1600000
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
        deltas = [(1, 0), (-1, 0), (0, 1), (0, -1), (2, -1), (-2, 1), (1, 1), (-1, -1)]
        for dx, dy in deltas:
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

    added: List[str] = []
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
            added.append(formatted)
            if len(added) >= needed:
                break

    return added


def sanitize_question(
    raw_q: Dict[str, Any], rng: Optional[random.Random] = None
) -> Dict[str, Any]:
    """Sanitize a single question dict in place and return it."""
    q = dict(raw_q)
    orig_corr = str(q.get("correct_answer", "")).strip()
    corr = strip_spoiler_note(orig_corr, is_wrong=False, correct_is_bare=False)
    q["correct_answer"] = corr
    corr_bare = is_bare_value(corr)
    corr_key = canonical_choice_key(corr)

    raw_wrongs = q.get("wrong_answers_pool")
    if not isinstance(raw_wrongs, list):
        return q

    seen_keys: Set[str] = {corr_key} if corr_key else set()
    clean_wrongs: List[str] = []

    for w in raw_wrongs:
        w_clean = strip_spoiler_note(str(w), is_wrong=True, correct_is_bare=corr_bare)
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
