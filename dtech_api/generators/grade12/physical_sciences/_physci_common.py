"""Shared helpers and official DBE constants for Grade 12 CAPS Physical Sciences generators."""

from __future__ import annotations

import math
import os
import random
import re
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

# Official DBE National Senior Certificate (NSC) Grade 12 Physical Sciences Constants
G_ACC = 9.8          # Acceleration due to gravity (m·s^-2)
G_UNIV = 6.67e-11    # Universal gravitational constant (N·m^2·kg^-2)
R_EARTH = 6.38e6     # Radius of the Earth (m)
M_EARTH = 5.98e24    # Mass of the Earth (kg)
C_LIGHT = 3.0e8      # Speed of light in a vacuum (m·s^-1)
H_PLANCK = 6.63e-34  # Planck's constant (J·s)
K_COULOMB = 9.0e9    # Coulomb's constant (N·m^2·C^-2)
Q_ELECTRON = 1.6e-19 # Magnitude of charge on an electron (C)
M_ELECTRON = 9.11e-31 # Electron mass (kg)
V_SOUND_AIR = 340.0  # Standard speed of sound in air (m·s^-1)

# Official DBE Paper 2 (Chemistry) Constants, Molar Masses & Table 4B Standard Reduction Potentials
VM_STP = 22.4        # Molar gas volume at STP (dm^3·mol^-1)
N_AVOGADRO = 6.02e23 # Avogadro's constant (mol^-1)
P_STD = 1.013e5      # Standard pressure (Pa)
T_STD = 273.0        # Standard temperature (K)
FARADAY = 96500.0    # Faraday's constant (C·mol^-1)
K_WATER = 1.0e-14    # Ionisation constant of water at 298 K

MOLAR_MASSES: Dict[str, float] = {
    "H": 1.0,
    "C": 12.0,
    "N": 14.0,
    "O": 16.0,
    "Na": 23.0,
    "Mg": 24.0,
    "Al": 27.0,
    "P": 31.0,
    "S": 32.0,
    "Cl": 35.5,
    "K": 39.0,
    "Ca": 40.0,
    "Fe": 56.0,
    "Cu": 63.5,
    "Zn": 65.0,
    "Ag": 108.0,
    "Ba": 137.0,
}

# DBE Table 4B Standard Reduction Potentials: (species, ion_formula, electrons, E0_volts)
DBE_SRP_TABLE: List[Tuple[str, str, int, float]] = [
    ("Mg", "Mg^{2+}", 2, -2.36),
    ("Al", "Al^{3+}", 3, -1.66),
    ("Mn", "Mn^{2+}", 2, -1.18),
    ("Zn", "Zn^{2+}", 2, -0.76),
    ("Cr", "Cr^{3+}", 3, -0.74),
    ("Fe", "Fe^{2+}", 2, -0.44),
    ("Cd", "Cd^{2+}", 2, -0.40),
    ("Co", "Co^{2+}", 2, -0.28),
    ("Ni", "Ni^{2+}", 2, -0.27),
    ("Sn", "Sn^{2+}", 2, -0.14),
    ("Pb", "Pb^{2+}", 2, -0.13),
    ("H2", "H^+", 2, 0.00),
    ("Cu", "Cu^{2+}", 2, 0.34),
    ("I2", "I^-", 2, 0.54),
    ("Ag", "Ag^+", 1, 0.80),
    ("Br2", "Br^-", 2, 1.07),
    ("Cl2", "Cl^-", 2, 1.36),
    ("Au", "Au^{3+}", 3, 1.50),
]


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


def _canonical_key(text: str) -> str:
    s = re.sub(r"\s+", " ", str(text or "").strip()).lower()
    return s


def make_adder(
    questions: List[Dict[str, Any]],
    seen_texts: set,
    counts: Dict[str, int],
    targets: Dict[str, int],
    topic_label: str,
    paper: str = "Paper 1",
) -> Callable[..., bool]:
    """Create a validated question appender shared by Grade 12 Physical Sciences modules."""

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
        c_key = _canonical_key(c_str)

        clean_wrongs: List[str] = []
        seen_w = {c_key}
        for w in wrongs:
            w_str = str(w).strip()
            w_key = _canonical_key(w_str)
            if w_str and w_key not in seen_w:
                seen_w.add(w_key)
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
                "subject": "Physical Sciences",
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
    seen = {_canonical_key(str(correct_str))}
    for item in candidates:
        s = str(item).strip()
        k = _canonical_key(s)
        if s and k not in seen:
            seen.add(k)
            out.append(s)
            if len(out) >= max_count:
                return out
    for item in fallback_offsets:
        s = str(item).strip()
        k = _canonical_key(s)
        if s and k not in seen:
            seen.add(k)
            out.append(s)
            if len(out) >= max(min_count, max_count):
                break
    return out


def fmt_num(val: float, decimals: Optional[int] = 2) -> str:
    """Format a float cleanly without '-0' or '-0.00' sign glitches."""
    if abs(val) < 1e-12:
        val = 0.0
    if decimals is None:
        if abs(val - round(val)) < 1e-9:
            core = str(int(round(val)))
        else:
            core = f"{round(val, 2):.2f}".rstrip("0").rstrip(".")
    elif decimals == 0:
        core = str(int(round(val)))
    else:
        core = f"{round(val, decimals):.{decimals}f}"
    if core == "-0" or (core.startswith("-0.") and float(core) == 0.0):
        core = core[1:]
    return core


def phys_numeric_distractors(
    val: float,
    unit: str = "",
    decimals: Optional[int] = 2,
    custom_vals: Sequence[float] = (),
    allow_negative: bool = False,
    direction: str = "",
    math_wrap: bool = True,
    max_val: Optional[float] = None,
) -> Tuple[str, List[str]]:
    """Build cleanly formatted physical quantity answer and misconception distractors."""

    def fmt(v: float, dir_override: Optional[str] = None) -> str:
        core = fmt_num(v, decimals=decimals)
        body = f"{core}{unit}"
        s = f"${body}$" if math_wrap else body
        d_txt = direction if dir_override is None else dir_override
        return f"{s} {d_txt}".strip() if d_txt else s

    c_str = fmt(val)
    cands: List[str] = []

    def _valid(nv: float) -> bool:
        if not allow_negative and nv < 0:
            return False
        if max_val is not None and nv > max_val:
            return False
        return True

    for cv in custom_vals:
        if _valid(cv):
            cands.append(fmt(cv))

    if allow_negative and abs(val) > 1e-9 and _valid(-val):
        cands.append(fmt(-val))

    if abs(val) > 1e-9:
        for factor in (2.0, 0.5, 1.25, 0.75, 1.5, 0.85, 1.15, 0.6, 1.4, 3.0):
            nv = val * factor
            if _valid(nv) and nv > 0:
                cands.append(fmt(nv))
    else:
        for nv in (1.0, 2.0, 4.9, 9.8, 10.0, 0.5, 5.0):
            if _valid(nv):
                cands.append(fmt(nv))

    step = max(0.5, round(abs(val) * 0.12, decimals if decimals is not None else 2))
    for k in (1, -1, 2, -2, 3, -3, 4, -4):
        nv = val + k * step
        if _valid(nv) and (allow_negative or nv > 0):
            cands.append(fmt(nv))

    return c_str, unique_distractors(c_str, cands, min_count=5, max_count=7)


def _sci_parts(val: float, decimals: int = 2) -> Tuple[str, int]:
    """Return (mantissa_str, exponent) normalized to [1.0, 10.0) after rounding."""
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
    m_str = f"{sign}{mant_rounded:.{decimals}f}"
    return m_str, exp


def fmt_sci(
    val: float,
    decimals: int = 2,
    unit: str = "",
    math_wrap: bool = True,
) -> str:
    """Format a number in clean LaTeX scientific notation like $3.45 \\times 10^{-19}\\text{ J}$."""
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
    """Build clean scientific-notation correct answer and misconception distractors."""
    c_str = fmt_sci(val, decimals=decimals, unit=unit)
    cands: List[str] = []

    for cv in custom_vals:
        if not allow_negative and cv < 0:
            continue
        cands.append(fmt_sci(cv, decimals=decimals, unit=unit))

    if abs(val) > 1e-45:
        for factor in (10.0, 0.1, 2.0, 0.5, 1.5, 0.75, 1.25, 0.25, 100.0, 0.01, 3.0):
            nv = val * factor
            if allow_negative or nv > 0:
                cands.append(fmt_sci(nv, decimals=decimals, unit=unit))
    else:
        for nv in (1.0e-19, 2.0e-19, 3.0e-19, 4.0e-19, 5.0e-19, 6.0e-19):
            cands.append(fmt_sci(nv, decimals=decimals, unit=unit))

    return c_str, unique_distractors(c_str, cands, min_count=5, max_count=7)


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
