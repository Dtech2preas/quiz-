"""Shared helpers for Grade 12 CAPS Technical Mathematics parametric generators."""

from __future__ import annotations

import math
import os
import random
import re
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple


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
    """Create a validated question appender shared by Grade 12 Technical Mathematics."""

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
                "subject": "Technical Mathematics",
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
    """Format float cleanly without negative zero or redundant decimals."""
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


def fmt_rand(val: float, decimals: int = 2) -> str:
    """Format Rand amount cleanly with space thousands separator."""
    if decimals == 0:
        iv = int(round(val))
        if iv == 0:
            return "R0"
        sign = "-" if iv < 0 else ""
        return f"{sign}R{abs(iv):,}".replace(",", " ")
    rv = round(float(val), decimals)
    if abs(rv) < (10 ** (-decimals)) / 2:
        rv = 0.0
    sign = "-" if rv < 0 else ""
    return f"{sign}R{abs(rv):,.{decimals}f}".replace(",", " ")


def fmt_complex(re_v: float, im_v: float, decimals: Optional[int] = None) -> str:
    """Format a + bi cleanly with no double signs or 1i artifacts."""
    re_r = 0.0 if abs(re_v) < 1e-9 else re_v
    im_r = 0.0 if abs(im_v) < 1e-9 else im_v
    if abs(im_r) < 1e-9:
        return fmt_num(re_r, decimals)
    im_abs = abs(im_r)
    im_part = "i" if abs(im_abs - 1.0) < 1e-9 else f"{fmt_num(im_abs, decimals)}i"
    if abs(re_r) < 1e-9:
        return f"-{im_part}" if im_r < 0 else im_part
    sign = "-" if im_r < 0 else "+"
    return f"{fmt_num(re_r, decimals)} {sign} {im_part}"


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
    decimals: Optional[int] = None,
    unit: str = "",
    prefix: str = "",
    math_wrap: bool = False,
    allow_negative: bool = True,
    custom_vals: Sequence[float] = (),
) -> Tuple[str, List[str]]:
    """Build cleanly formatted correct answer and realistic numeric distractors."""

    def fmt(v: float) -> str:
        core = fmt_num(v, decimals)
        if unit and not unit.startswith(" ") and unit not in ("°", "%", "°C"):
            u_str = f" {unit}"
        else:
            u_str = unit
        s = f"{prefix}{core}{u_str}"
        return f"${s}$" if math_wrap else s

    c_str = fmt(val)
    cands: List[str] = []
    for cv in custom_vals:
        fv = float(cv)
        if not allow_negative and fv < 0:
            continue
        cands.append(fmt(fv))

    if allow_negative and abs(val) > 1e-9:
        cands.append(fmt(-val))
    cands.append(fmt(val * 2 if abs(val) > 1e-9 else 2))
    cands.append(fmt(val / 2 if abs(val) > 1e-9 else 0.5))

    scale = max(1.0, abs(val))
    if scale >= 100:
        steps = [-10, 10, -25, 25, -50, 50, -5, 5, -15, 15, -1, 1]
    elif scale >= 10:
        steps = [-1, 1, -2, 2, -3, 3, -5, 5, -0.5, 0.5, -10, 10]
    else:
        steps = [-1, 1, -2, 2, -0.5, 0.5, -0.25, 0.25, -3, 3, -4, 4]

    for st in steps:
        nv = val + st
        if not allow_negative and nv <= 0:
            continue
        cands.append(fmt(nv))
    return c_str, unique_distractors(c_str, cands)


def rand_distractors(
    val: float,
    decimals: int = 2,
    custom_vals: Sequence[float] = (),
    allow_negative: bool = False,
) -> Tuple[str, List[str]]:
    """Build correct Rand string and >= 6 distinct wrong Rand options."""
    corr = fmt_rand(val, decimals)
    cands: List[str] = []
    for cv in custom_vals:
        fv = float(cv)
        if not allow_negative and fv < 0:
            fv = abs(fv)
        cands.append(fmt_rand(fv, decimals))
    base = abs(val) if abs(val) >= 1 else 500.0
    step = 25.0 if base < 500 else (100.0 if base < 5000 else (500.0 if base < 50000 else 2500.0))
    for mult in (1.15, 0.85, 1.25, 0.75, 0.5, 2.0):
        nv = val * mult
        if allow_negative or nv >= 0:
            cands.append(fmt_rand(nv, decimals))
    for k in (1, -1, 2, -2, 3, -3, 4, -4):
        nv = val + k * step
        if allow_negative or nv >= 0:
            cands.append(fmt_rand(nv, decimals))
    return corr, unique_distractors(corr, cands)


def expr_distractors(
    correct: str,
    candidates: Iterable[str],
    fallbacks: Sequence[str] = (),
) -> Tuple[str, List[str]]:
    """Normalize and deduplicate algebraic/symbolic expression distractors."""
    c_str = str(correct).strip()
    return c_str, unique_distractors(c_str, candidates, fallback_offsets=fallbacks)


def fmt_lin(m: int, c: int, var: str = "x") -> str:
    parts: List[str] = []
    if m != 0:
        if m == 1:
            parts.append(var)
        elif m == -1:
            parts.append(f"-{var}")
        else:
            parts.append(f"{m}{var}")
    if c != 0:
        if not parts:
            parts.append(str(c))
        elif c > 0:
            parts.append(f"+ {c}")
        else:
            parts.append(f"- {abs(c)}")
    return " ".join(parts) if parts else "0"


def fmt_quad(a: int, b: int, c: int, var: str = "x") -> str:
    parts: List[str] = []
    if a != 0:
        if a == 1:
            parts.append(f"{var}^2")
        elif a == -1:
            parts.append(f"-{var}^2")
        else:
            parts.append(f"{a}{var}^2")
    if b != 0:
        term = var if abs(b) == 1 else f"{abs(b)}{var}"
        if not parts:
            parts.append(f"-{term}" if b < 0 else term)
        else:
            parts.append(f"- {term}" if b < 0 else f"+ {term}")
    if c != 0:
        if not parts:
            parts.append(str(c))
        else:
            parts.append(f"- {abs(c)}" if c < 0 else f"+ {c}")
    return " ".join(parts) if parts else "0"


def fmt_cubic(a: int, b: int, c: int, d: int, var: str = "x") -> str:
    parts: List[str] = []
    if a != 0:
        if a == 1:
            parts.append(f"{var}^3")
        elif a == -1:
            parts.append(f"-{var}^3")
        else:
            parts.append(f"{a}{var}^3")
    if b != 0:
        term = f"{var}^2" if abs(b) == 1 else f"{abs(b)}{var}^2"
        if not parts:
            parts.append(f"-{term}" if b < 0 else term)
        else:
            parts.append(f"- {term}" if b < 0 else f"+ {term}")
    if c != 0:
        term = var if abs(c) == 1 else f"{abs(c)}{var}"
        if not parts:
            parts.append(f"-{term}" if c < 0 else term)
        else:
            parts.append(f"- {term}" if c < 0 else f"+ {term}")
    if d != 0:
        if not parts:
            parts.append(str(d))
        else:
            parts.append(f"- {abs(d)}" if d < 0 else f"+ {d}")
    return " ".join(parts) if parts else "0"


def fmt_shift(var: str, shift: int) -> str:
    if shift == 0:
        return var
    if shift > 0:
        return f"({var} + {shift})"
    return f"({var} - {abs(shift)})"


def fmt_frac(num: int, den: int) -> str:
    if den == 0:
        raise ZeroDivisionError("Denominator cannot be zero")
    if den < 0:
        num, den = -num, -den
    g = math.gcd(abs(num), abs(den))
    num //= g
    den //= g
    if den == 1:
        return str(num)
    if num < 0:
        return f"-\\frac{{{abs(num)}}}{{{den}}}"
    return f"\\frac{{{num}}}{{{den}}}"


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
