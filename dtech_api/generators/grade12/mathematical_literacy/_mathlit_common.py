"""Shared CAPS Grade 12 Mathematical Literacy helpers, SARS tax tables, formatting, and distractor builders."""

from __future__ import annotations

import os
import random
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

SA_TOWNS: Tuple[str, ...] = (
    "Polokwane",
    "Bloemfontein",
    "Gqeberha",
    "Pietermaritzburg",
    "Mbombela",
    "Kimberley",
    "Rustenburg",
    "Mahikeng",
    "George",
    "Stellenbosch",
    "East London",
    "Paarl",
    "Mthatha",
    "Tzaneen",
    "Ladysmith",
    "Upington",
)

SA_NAMES: Tuple[str, ...] = (
    "Thabo",
    "Nomsa",
    "Sipho",
    "Lerato",
    "Bongani",
    "Zanele",
    "Kagiso",
    "Annelize",
    "Pieter",
    "Fatima",
    "Tshepo",
    "Karabo",
    "Mpho",
    "Naledi",
    "Johan",
    "Precious",
)

# Authentic SARS annual tax brackets (2024/2025 CAPS exam standard structure)
# (lower_excl, upper_incl, base_tax, marginal_rate)
SARS_BRACKETS_2025: Tuple[Tuple[int, int, int, float], ...] = (
    (0, 237100, 0, 0.18),
    (237100, 370500, 42678, 0.26),
    (370500, 512800, 77362, 0.31),
    (512800, 673000, 121475, 0.36),
    (673000, 857900, 179147, 0.39),
    (857900, 1817000, 251258, 0.41),
    (1817000, 10**9, 644489, 0.45),
)

SARS_REBATES_2025: Dict[str, int] = {
    "primary": 17235,
    "secondary": 9444,
    "tertiary": 3145,
}

SARS_MEDICAL_2025: Dict[str, int] = {
    "main": 364,
    "first_dep": 364,
    "extra_dep": 246,
}


def compute_sars_annual_tax(
    taxable_income: float,
    age: int = 40,
    num_dependents: int = 0,
    include_medical: bool = True,
) -> Tuple[float, float, int]:
    """Compute annual SARS tax payable after age rebates and optional medical credits.

    Returns (annual_tax_payable, monthly_medical_credit, total_rebates).
    """
    gross_tax = 0.0
    for low, high, base, rate in SARS_BRACKETS_2025:
        if taxable_income <= high:
            gross_tax = base + max(0.0, taxable_income - low) * rate
            break

    rebates = SARS_REBATES_2025["primary"]
    if age >= 65:
        rebates += SARS_REBATES_2025["secondary"]
    if age >= 75:
        rebates += SARS_REBATES_2025["tertiary"]

    monthly_med = 0.0
    if include_medical:
        if num_dependents == 0:
            monthly_med = float(SARS_MEDICAL_2025["main"])
        elif num_dependents == 1:
            monthly_med = float(SARS_MEDICAL_2025["main"] + SARS_MEDICAL_2025["first_dep"])
        else:
            monthly_med = float(
                SARS_MEDICAL_2025["main"]
                + SARS_MEDICAL_2025["first_dep"]
                + (num_dependents - 1) * SARS_MEDICAL_2025["extra_dep"]
            )
    annual_med = monthly_med * 12.0
    net_tax = max(0.0, gross_tax - rebates - annual_med)
    return round(net_tax, 2), monthly_med, rebates


def fmt_rand(val: float, decimals: int = 2) -> str:
    """Format a South African Rand amount cleanly with space thousands separators."""
    if decimals == 0:
        iv = int(round(val))
        if iv == 0:
            return "R0"
        sign = "-" if iv < 0 else ""
        s = f"{abs(iv):,}".replace(",", " ")
        return f"{sign}R{s}"
    rv = round(float(val), decimals)
    if abs(rv) < (10 ** (-decimals)) / 2:
        rv = 0.0
    sign = "-" if rv < 0 else ""
    s = f"{abs(rv):,.{decimals}f}".replace(",", " ")
    return f"{sign}R{s}"


def fmt_int(val: float) -> str:
    """Format an integer count with space separators."""
    iv = int(round(val))
    return f"{iv:,}".replace(",", " ")


def get_target_counts(default_easy: int = 300, default_medium: int = 500, default_hard: int = 200) -> Dict[str, int]:
    """Return balanced per-difficulty target counts, respecting DTECH_TARGET_COUNT / DTECH_TARGET_DIFFICULTY."""
    targets = {"easy": default_easy, "medium": default_medium, "hard": default_hard}
    env_count = os.environ.get("DTECH_TARGET_COUNT")
    if not env_count:
        return targets
    try:
        n = max(1, int(env_count))
    except ValueError:
        return targets
    diff = (os.environ.get("DTECH_TARGET_DIFFICULTY") or "mixed").strip().lower()
    if diff in ("easy", "medium", "hard"):
        return {d: (n + 2 if d == diff else 0) for d in ("easy", "medium", "hard")}
    e_n = max(1, int(round(n * 0.30)) + 1)
    m_n = max(1, int(round(n * 0.50)) + 1)
    h_n = max(1, int(round(n * 0.20)) + 1)
    return {"easy": e_n, "medium": m_n, "hard": h_n}


def ml_rand_distractors(
    val: float,
    decimals: int = 2,
    custom_vals: Sequence[float] = (),
    allow_negative: bool = False,
) -> Tuple[str, List[str]]:
    """Build correct Rand string and >= 6 distinct wrong Rand options."""
    corr = fmt_rand(val, decimals)
    wrongs: List[str] = []
    seen = {corr}

    def _add(cand: float) -> None:
        if not allow_negative and cand < 0:
            cand = abs(cand)
        s = fmt_rand(cand, decimals)
        if s not in seen:
            seen.add(s)
            wrongs.append(s)

    for cv in custom_vals:
        _add(float(cv))

    base = abs(val) if abs(val) >= 1 else 500.0
    step = 10.0 if base < 200 else (50.0 if base < 2000 else (250.0 if base < 25000 else 1500.0))
    for mult in (1.15, 0.85, 1.25, 0.75, 0.5, 2.0):
        _add(val * mult)
    for k in (1, -1, 2, -2, 3, -3, 4, -4):
        if len(wrongs) >= 7:
            break
        _add(val + k * step)
    while len(wrongs) < 6:
        _add(val + (len(wrongs) + 1) * max(10.0, step * 0.5))

    return corr, wrongs[:7]


def ml_numeric_distractors(
    val: float,
    unit: str = "",
    decimals: int = 2,
    custom_vals: Sequence[float] = (),
    allow_negative: bool = False,
    max_val: Optional[float] = None,
) -> Tuple[str, List[str]]:
    """Build correct formatted numeric string and >= 6 distinct plausible distractors."""

    def _fmt(v: float) -> str:
        if decimals == 0:
            iv = int(round(v))
            s = f"{iv:,}".replace(",", " ") if abs(iv) >= 1000 else str(iv)
        else:
            rv = round(float(v), decimals)
            if abs(rv) < (10 ** (-decimals)) / 2:
                rv = 0.0
            s = f"{rv:.{decimals}f}"
        if not unit:
            return s
        if unit in ("%", "°", "°C", "°F"):
            return f"{s}{unit}"
        if unit.startswith("1 :"):
            return f"1 : {s}"
        return f"{s} {unit}"

    corr = _fmt(val)
    wrongs: List[str] = []
    seen = {corr}

    def _add(cand: float) -> None:
        if not allow_negative and cand < 0:
            return
        if max_val is not None and cand > max_val:
            return
        s = _fmt(cand)
        if s not in seen:
            seen.add(s)
            wrongs.append(s)

    for cv in custom_vals:
        _add(float(cv))

    for factor in (1.2, 0.8, 1.5, 0.5, 2.0, 0.75, 1.35, 0.65, 0.4, 0.9):
        _add(val * factor)

    step = 1.0 if decimals == 0 else (0.05 if decimals >= 3 else (0.25 if decimals == 2 else 0.5))
    for k in (1, -1, 2, -2, 3, -3, 5, -5, 8, -8, 12, -12, -16):
        if len(wrongs) >= 7:
            break
        _add(val + k * step)

    idx = 1
    while len(wrongs) < 6 and idx < 40:
        delta = idx * max(1.0, step * 4)
        if max_val is not None and val + delta > max_val:
            _add(val - delta)
        else:
            _add(val + delta)
        idx += 1

    return corr, wrongs[:7]


def make_adder(
    questions: List[Dict[str, Any]],
    seen_texts: set,
    counts: Dict[str, int],
    targets: Dict[str, int],
    topic_label: str,
    paper: str = "Paper 1",
) -> Callable[..., bool]:
    """Create standardized Math Literacy question adder enforcing deduplication and >= 5 wrongs."""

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
        if counts[difficulty] >= targets[difficulty]:
            return False
        q_clean = " ".join(str(q_text).strip().split())
        if not q_clean or q_clean in seen_texts:
            return False
        c_str = str(correct).strip()
        clean_w: List[str] = []
        seen_w = {c_str}
        for w in wrongs:
            w_str = str(w).strip()
            if w_str and w_str not in seen_w:
                seen_w.add(w_str)
                clean_w.append(w_str)
        if len(clean_w) < 5:
            return False
        seen_texts.add(q_clean)
        counts[difficulty] += 1
        item: Dict[str, Any] = {
            "topic": topic_label,
            "paper": paper,
            "subtopic": subtopic,
            "difficulty": difficulty,
            "cognitive_level": cognitive,
            "question": q_clean,
            "correct_answer": c_str,
            "wrong_answers_pool": clean_w[:8],
            "explanation": str(explanation).strip(),
            "tags": {
                "subject": "Mathematical Literacy",
                "grade": "12",
                "paper": paper,
                "topic": topic_label,
                "subtopic": subtopic,
                "cognitive_level": cognitive,
            },
        }
        if diagram is not None:
            item["diagram"] = diagram
        questions.append(item)
        return True

    return add_q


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
