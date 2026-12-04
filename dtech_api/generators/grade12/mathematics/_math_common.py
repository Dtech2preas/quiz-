"""Shared helpers for Grade 12 CAPS Mathematics parametric generators."""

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
    """Create a validated question appender shared by Grade 12 Math modules."""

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
            "question": clean_q,
            "correct_answer": c_str,
            "wrong_answers_pool": clean_wrongs,
            "explanation": str(explanation).strip(),
            "difficulty": d_key,
            "tags": {
                "subject": "Mathematics",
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
) -> Tuple[str, List[str]]:
    """Build cleanly formatted correct answer and realistic numeric distractors."""

    def fmt(v: float) -> str:
        if decimals is None:
            if abs(v - round(v)) < 1e-9:
                core = str(int(round(v)))
            else:
                core = f"{round(v, 2):.2f}".rstrip("0").rstrip(".")
        elif decimals == 0:
            core = str(int(round(v)))
        else:
            core = f"{round(v, decimals):.{decimals}f}"
        if core == "-0" or core.startswith("-0.") and float(core) == 0.0:
            core = core[1:]
        s = f"{prefix}{core}{unit}"
        return f"${s}$" if math_wrap else s

    c_str = fmt(val)
    scale = max(1.0, abs(val))
    steps = (
        [-1, 1, -2, 2, -3, 3, -5, 5, -0.5, 0.5, -10, 10]
        if scale >= 10
        else [-1, 1, -2, 2, -0.5, 0.5, -0.25, 0.25, -3, 3, -4, 4]
    )
    cands: List[str] = []
    if allow_negative and abs(val) > 1e-9:
        cands.append(fmt(-val))
    cands.append(fmt(val * 2 if abs(val) > 1e-9 else 2))
    cands.append(fmt(val / 2 if abs(val) > 1e-9 else 0.5))
    for st in steps:
        nv = val + st
        if not allow_negative and nv <= 0:
            continue
        cands.append(fmt(nv))
    return c_str, unique_distractors(c_str, cands)


def fmt_lin(m: int, c: int, var: str = "x") -> str:
    """Format m*x + c cleanly without '1x' or '+ -'."""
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
    """Format ax^2 + bx + c cleanly."""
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
    """Format ax^3 + bx^2 + cx + d cleanly."""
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
    """Format (x + p) where negative p renders cleanly as (x - |p|)."""
    if shift == 0:
        return var
    if shift > 0:
        return f"({var} + {shift})"
    return f"({var} - {abs(shift)})"


def fmt_frac(num: int, den: int) -> str:
    """Format reduced rational fraction as LaTeX \\frac{a}{b} or integer string."""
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

        # Pass 1: hit every distinct builder once in random order before any weighted repeats.
        unique_fns = list(dict.fromkeys(fns))
        rng.shuffle(unique_fns)
        for fn in unique_fns:
            if counts.get(diff, 0) >= target or stalls >= max_stalls:
                break
            if fn(rng):
                stalls = 0
            else:
                stalls += 1

        # Pass 2+: weighted shuffle-bag cycles (reshuffled each cycle) until target fills.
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
