"""Shared helpers, physical constants, formatting, and distractor builders for Grade 12 Technical Sciences."""

from __future__ import annotations

import math
import os
import random
import re
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

G = 9.8
C_LIGHT = 3.0e8
H_PLANCK = 6.63e-34
EPS0 = 8.85e-12
FARADAY = 96500.0


def get_target_counts(
    default_easy: int = 300,
    default_medium: int = 500,
    default_hard: int = 200,
) -> Dict[str, int]:
    """Return per-difficulty generation targets, honoring DTECH_TARGET_COUNT when set."""
    raw_count = os.environ.get("DTECH_TARGET_COUNT", "").strip()
    if not raw_count:
        return {"easy": default_easy, "medium": default_medium, "hard": default_hard}
    try:
        n = int(raw_count)
    except ValueError:
        return {"easy": default_easy, "medium": default_medium, "hard": default_hard}
    if n <= 0:
        return {"easy": default_easy, "medium": default_medium, "hard": default_hard}

    diff = os.environ.get("DTECH_TARGET_DIFFICULTY", "mixed").strip().lower()
    if diff in ("easy", "medium", "hard"):
        return {d: (n if d == diff else 0) for d in ("easy", "medium", "hard")}

    easy = max(6, round(n * 0.30))
    medium = max(6, round(n * 0.50))
    hard = max(6, n - easy - medium)
    return {"easy": easy, "medium": medium, "hard": hard}


def normalize_q_text(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "").strip())


def make_adder(
    questions: List[Dict[str, Any]],
    seen_texts: set,
    counts: Dict[str, int],
    targets: Dict[str, int],
    topic_label: str,
    paper: str,
) -> Callable[..., bool]:
    """Create a validated question appender shared by Grade 12 Technical Sciences."""

    def add_q(
        difficulty: str,
        subtopic: str,
        q_text: str,
        correct: Any,
        wrongs: Iterable[Any],
        explanation: str,
        cognitive: str = "Routine Procedures",
        diagram: Optional[Dict[str, Any]] = None,
    ) -> bool:
        d_key = str(difficulty).strip().lower()
        if d_key not in targets or counts.get(d_key, 0) >= targets[d_key]:
            return False

        clean_q = normalize_q_text(q_text)
        if not clean_q or clean_q in seen_texts:
            return False

        c_str = str(correct).strip()
        if not c_str:
            return False

        clean_wrongs: List[str] = []
        seen_w = {c_str}
        for w in wrongs:
            w_str = str(w).strip()
            if w_str and w_str not in seen_w:
                seen_w.add(w_str)
                clean_wrongs.append(w_str)
            if len(clean_wrongs) >= 7:
                break

        if len(clean_wrongs) < 5:
            return False

        seen_texts.add(clean_q)
        counts[d_key] = counts.get(d_key, 0) + 1
        item: Dict[str, Any] = {
            "topic": topic_label,
            "paper": paper,
            "subtopic": subtopic,
            "difficulty": d_key,
            "cognitive_level": cognitive,
            "question": clean_q,
            "correct_answer": c_str,
            "wrong_answers_pool": clean_wrongs,
            "explanation": str(explanation).strip(),
            "tags": {
                "subject": "Technical Sciences",
                "grade": "12",
                "paper": paper,
                "topic": topic_label,
                "subtopic": subtopic,
                "cognitive_level": cognitive,
            },
        }
        if isinstance(diagram, dict) and diagram.get("type"):
            item["diagram"] = diagram
        questions.append(item)
        return True

    return add_q


def fmt_num(val: float, decimals: Optional[int] = 2) -> str:
    """Format float cleanly without negative zero."""
    if decimals is None:
        if abs(val - round(val)) < 1e-9:
            return str(int(round(val)))
        s = f"{round(float(val), 2):.2f}".rstrip("0").rstrip(".")
        return "0" if s in ("-0", "-0.0") else s
    if decimals == 0:
        iv = int(round(val))
        return "0" if iv == 0 else str(iv)
    rv = round(float(val), decimals)
    if abs(rv) < (10 ** (-decimals)) / 2:
        rv = 0.0
    return f"{rv:.{decimals}f}"


def unique_distractors(
    correct_str: str,
    candidates: Iterable[Any],
    fallback_offsets: Sequence[Any] = (),
    min_count: int = 5,
    max_count: int = 7,
) -> List[str]:
    """Return deduplicated distractors distinct from ``correct_str``."""
    out: List[str] = []
    seen = {str(correct_str).strip()}
    for item in candidates:
        s = str(item).strip()
        if s and s not in seen:
            seen.add(s)
            out.append(s)
            if len(out) >= max_count:
                return out
    for item in fallback_offsets:
        s = str(item).strip()
        if s and s not in seen:
            seen.add(s)
            out.append(s)
            if len(out) >= max(min_count, max_count):
                break
    return out


def numeric_distractors(
    val: float,
    decimals: Optional[int] = 2,
    unit: str = "",
    direction: str = "",
    custom_vals: Sequence[float] = (),
    allow_negative: bool = True,
) -> Tuple[str, List[str]]:
    """Build cleanly formatted physical quantity string and >= 6 realistic distractors."""

    def fmt(v: float, dir_override: Optional[str] = None) -> str:
        core = fmt_num(v, decimals=decimals)
        if unit and not unit.startswith(" ") and unit not in ("°", "%", "°C"):
            u_str = f" {unit}"
        else:
            u_str = unit
        s = f"{core}{u_str}"
        d_txt = direction if dir_override is None else dir_override
        return f"{s} {d_txt}".strip() if d_txt else s

    c_str = fmt(val)
    cands: List[str] = []
    for cv in custom_vals:
        fv = float(cv)
        if not allow_negative and fv < 0:
            continue
        cands.append(fmt(fv))

    if direction:
        opp_map = {
            "upwards": "downwards",
            "downwards": "upwards",
            "to the right": "to the left",
            "to the left": "to the right",
            "east": "west",
            "west": "east",
            "up the slope": "down the slope",
            "down the slope": "up the slope",
        }
        opp = opp_map.get(direction.lower())
        if opp:
            cands.append(fmt(val, dir_override=opp))

    if allow_negative and abs(val) > 1e-9:
        cands.append(fmt(-val))

    if abs(val) > 1e-9:
        for factor in (2.0, 0.5, 1.25, 0.75, 1.5, 0.85, 1.15, 0.6, 1.4, 3.0):
            nv = val * factor
            if allow_negative or nv > 0:
                cands.append(fmt(nv))
    else:
        for nv in (1.0, 2.0, 4.9, 9.8, 10.0, 0.5, 5.0):
            cands.append(fmt(nv))

    step = max(0.5, round(abs(val) * 0.12, decimals if decimals is not None else 2))
    for k in (1, -1, 2, -2, 3, -3, 4, -4):
        nv = val + k * step
        if allow_negative or nv > 0:
            cands.append(fmt(nv))

    return c_str, unique_distractors(c_str, cands, min_count=5, max_count=7)


def _sci_parts(val: float, decimals: int = 2) -> Tuple[str, int]:
    if abs(val) < 1e-45:
        return (fmt_num(0.0, decimals=decimals), 0)
    sign = "-" if val < 0 else ""
    av = abs(val)
    exp = int(math.floor(math.log10(av)))
    mant = av / (10.0 ** exp)
    mant_rounded = round(mant, decimals)
    if mant_rounded >= 10.0 - 10.0 ** (-(decimals + 1)):
        mant_rounded /= 10.0
        exp += 1
    if mant_rounded < 1.0 - 10.0 ** (-(decimals + 1)):
        mant_rounded *= 10.0
        exp -= 1
    return f"{sign}{mant_rounded:.{decimals}f}", exp


def fmt_sci(
    val: float,
    decimals: int = 2,
    unit: str = "",
    math_wrap: bool = True,
) -> str:
    """Format a scalar in clean LaTeX scientific notation."""
    if abs(val) < 1e-45:
        body = f"0{unit}"
        return f"${body}$" if math_wrap else body
    m_str, exp = _sci_parts(val, decimals=decimals)
    if exp == 0:
        body = f"{m_str}{unit}"
    else:
        body = f"{m_str} \\times 10^{{{exp}}}{unit}"
    return f"${body}$" if math_wrap else body


def sci_distractors(
    val: float,
    unit: str = "",
    decimals: int = 2,
    custom_vals: Sequence[float] = (),
    allow_negative: bool = False,
) -> Tuple[str, List[str]]:
    """Build clean scientific-notation correct answer and realistic distractors."""
    c_str = fmt_sci(val, decimals=decimals, unit=unit)
    cands: List[str] = []
    for cv in custom_vals:
        fv = float(cv)
        if not allow_negative and fv < 0:
            continue
        cands.append(fmt_sci(fv, decimals=decimals, unit=unit))

    if abs(val) > 1e-45:
        for factor in (10.0, 0.1, 2.0, 0.5, 1.5, 0.75, 1.25, 0.25, 100.0, 0.01, 3.0):
            nv = val * factor
            if allow_negative or nv > 0:
                cands.append(fmt_sci(nv, decimals=decimals, unit=unit))
    else:
        for nv in (1.0e-19, 2.0e-19, 3.0e-19, 4.0e-19, 5.0e-19, 6.0e-19):
            cands.append(fmt_sci(nv, decimals=decimals, unit=unit))

    return c_str, unique_distractors(c_str, cands, min_count=5, max_count=7)


def expr_distractors(
    correct: str,
    candidates: Iterable[str],
    fallbacks: Sequence[str] = (),
) -> Tuple[str, List[str]]:
    c_str = str(correct).strip()
    return c_str, unique_distractors(c_str, candidates, fallback_offsets=fallbacks)


def run_balanced_builders(
    builders: Dict[str, List[Callable[[random.Random], bool]]],
    targets: Dict[str, int],
    counts: Dict[str, int],
    rng: random.Random,
    max_stall_multiplier: int = 80,
) -> None:
    """Execute unique-first shuffle-bag builders, then weighted shuffle-bag cycles."""
    for diff in ("easy", "medium", "hard"):
        target = targets.get(diff, 0)
        fns = list(builders.get(diff, []))
        if target <= 0 or not fns:
            continue
        stalls = 0
        max_stalls = max(600, target * max_stall_multiplier)

        unique_fns = list(dict.fromkeys(fns))
        rng.shuffle(unique_fns)
        for fn in unique_fns:
            if counts.get(diff, 0) >= target or stalls >= max_stalls:
                break
            if fn(rng):
                stalls = 0
            else:
                stalls += 1

        idx = 0
        bag = list(fns)
        while counts.get(diff, 0) < target and stalls < max_stalls:
            if idx % len(bag) == 0:
                rng.shuffle(bag)
            fn = bag[idx % len(bag)]
            idx += 1
            if fn(rng):
                stalls = 0
            else:
                stalls += 1
