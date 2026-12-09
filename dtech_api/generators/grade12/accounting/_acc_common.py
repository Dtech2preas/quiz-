"""Shared CAPS Grade 12 Accounting helpers, authentic SA company data, Rand formatting, and distractor builders."""

from __future__ import annotations

import os
import random
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

SA_COMPANIES: Tuple[str, ...] = (
    "Ubuntu Holdings Ltd",
    "Karoo Foods Ltd",
    "Highveld Logistics Ltd",
    "Protea Retail Ltd",
    "Mzansi Textiles Ltd",
    "Limpopo Mining Ltd",
    "Kalahari Motors Ltd",
    "Table Bay Builders Ltd",
    "Drakensberg Beverages Ltd",
    "Blyde Furniture Ltd",
    "Vaal Packaging Ltd",
    "Algoa Footwear Ltd",
    "Lowveld Citrus Ltd",
    "Tsitsikamma Timber Ltd",
    "Bo-Kaap Coffee Ltd",
    "Swartland Grain Ltd",
    "Zululand Sugar Ltd",
    "Cederberg Cycles Ltd",
    "Gauteng Solar Ltd",
    "Ekurhuleni Steel Ltd",
    "Winelands Glass Ltd",
    "Polokwane Plastics Ltd",
    "Umgeni Paper Ltd",
    "Gqeberha Tyres Ltd",
    "Maritzburg Milling Ltd",
    "Cape Office Supply Ltd",
    "Sandton Tech Ltd",
    "KZN Appliances Ltd",
    "Durban Electronics Ltd",
    "Bloemfontein Dairy Ltd",
    "Nelspruit Ceramics Ltd",
    "Stellenbosch Hardware Ltd",
    "Kimberley Metals Ltd",
    "Mossel Bay Fisheries Ltd",
    "Tshwane Telecom Ltd",
    "Rustenburg Chrome Ltd",
    "George Engineering Ltd",
    "Pietermaritzburg Brick Ltd",
    "Soweto Catering Ltd",
    "Midrand Pharma Ltd",
)


def fmt_rand(val: float, decimals: int = 0) -> str:
    """Format a South African Rand amount cleanly with spaces for thousands."""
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


def acc_rand_distractors(
    val: float,
    decimals: int = 0,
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

    base = abs(val) if abs(val) >= 1 else 1000.0
    step = 100.0 if base < 5000 else (500.0 if base < 25000 else (2000.0 if base < 150000 else 10000.0))
    for mult in (1.15, 0.85, 1.25, 0.75, 0.5, 2.0):
        _add(val * mult)
    for k in (1, -1, 2, -2, 3, -3, 4, -4):
        if len(wrongs) >= 7:
            break
        _add(val + k * step)
    while len(wrongs) < 6:
        _add(val + (len(wrongs) + 1) * max(100.0, step * 0.5))

    return corr, wrongs[:7]


def acc_numeric_distractors(
    val: float,
    unit: str = "",
    decimals: int = 2,
    custom_vals: Sequence[float] = (),
    allow_negative: bool = False,
) -> Tuple[str, List[str]]:
    """Build correct formatted numeric string and >= 6 distinct plausible distractors."""

    def _fmt(v: float) -> str:
        if decimals == 0:
            iv = int(round(v))
            if iv == 0:
                iv = 0
            s = f"{iv:,}".replace(",", " ") if abs(iv) >= 1000 else str(iv)
        else:
            rv = round(float(v), decimals)
            if abs(rv) < (10 ** (-decimals)) / 2:
                rv = 0.0
            s = f"{rv:.{decimals}f}"
        if not unit:
            return s
        if unit in ("%", "°"):
            return f"{s}{unit}"
        if unit == ": 1":
            return f"{s} : 1"
        return f"{s} {unit}"

    corr = _fmt(val)
    wrongs: List[str] = []
    seen = {corr}

    def _add(cand: float) -> None:
        if not allow_negative and cand < 0:
            return
        s = _fmt(cand)
        if s not in seen:
            seen.add(s)
            wrongs.append(s)

    for cv in custom_vals:
        _add(float(cv))

    for factor in (1.2, 0.8, 1.5, 0.5, 2.0, 0.75, 1.35):
        _add(val * factor)

    step = 1.0 if decimals == 0 else (0.25 if decimals >= 2 else 0.5)
    for k in (1, -1, 2, -2, 3, -3, 5, -5, 8, -8, 12):
        if len(wrongs) >= 7:
            break
        _add(val + k * step)

    idx = 1
    while len(wrongs) < 6:
        _add(val + idx * max(1.0, step * 4))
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
    """Create standardized Accounting question adder enforcing deduplication and >= 5 wrongs."""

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
                "subject": "Accounting",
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
