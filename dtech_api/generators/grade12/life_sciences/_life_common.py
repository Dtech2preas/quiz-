"""Shared helpers and official DBE CAPS reference tables for Grade 12 Life Sciences."""

from __future__ import annotations

import os
import random
import re
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

# Official standard 64-codon mRNA Genetic Code Table (DBE Grade 12 Paper 2)
CODON_TABLE: Dict[str, str] = {
    "UUU": "Phe", "UUC": "Phe", "UUA": "Leu", "UUG": "Leu",
    "CUU": "Leu", "CUC": "Leu", "CUA": "Leu", "CUG": "Leu",
    "AUU": "Ile", "AUC": "Ile", "AUA": "Ile", "AUG": "Met",
    "GUU": "Val", "GUC": "Val", "GUA": "Val", "GUG": "Val",
    "UCU": "Ser", "UCC": "Ser", "UCA": "Ser", "UCG": "Ser",
    "CCU": "Pro", "CCC": "Pro", "CCA": "Pro", "CCG": "Pro",
    "ACU": "Thr", "ACC": "Thr", "ACA": "Thr", "ACG": "Thr",
    "GCU": "Ala", "GCC": "Ala", "GCA": "Ala", "GCG": "Ala",
    "UAU": "Tyr", "UAC": "Tyr", "UAA": "STOP", "UAG": "STOP",
    "CAU": "His", "CAC": "His", "CAA": "Gln", "CAG": "Gln",
    "AAU": "Asn", "AAC": "Asn", "AAA": "Lys", "AAG": "Lys",
    "GAU": "Asp", "GAC": "Asp", "GAA": "Glu", "GAG": "Glu",
    "UGU": "Cys", "UGC": "Cys", "UGA": "STOP", "UGG": "Trp",
    "CGU": "Arg", "CGC": "Arg", "CGA": "Arg", "CGG": "Arg",
    "AGU": "Ser", "AGC": "Ser", "AGA": "Arg", "AGG": "Arg",
    "GGU": "Gly", "GGC": "Gly", "GGA": "Gly", "GGG": "Gly",
}

NON_STOP_CODONS: List[str] = [k for k, v in CODON_TABLE.items() if v != "STOP"]

# Authentic diploid chromosome numbers (common_name, scientific_name, 2n)
SPECIES_CHROMOSOMES: List[Tuple[str, str, int]] = [
    ("Mosquito", "Culex pipiens", 6),
    ("Fruit fly", "Drosophila melanogaster", 8),
    ("Australian ant", "Myrmecia pilosula", 10),
    ("House fly", "Musca domestica", 12),
    ("Garden pea", "Pisum sativum", 14),
    ("Rye", "Secale cereale", 14),
    ("Onion", "Allium cepa", 16),
    ("Garlic", "Allium sativum", 16),
    ("Radish", "Raphanus sativus", 18),
    ("Cabbage", "Brassica oleracea", 18),
    ("Maize", "Zea mays", 20),
    ("Bean", "Phaseolus vulgaris", 22),
    ("Tomato", "Solanum lycopersicum", 24),
    ("Rice", "Oryza sativa", 24),
    ("Edible frog", "Pelophylax esculentus", 26),
    ("Honeybee female", "Apis mellifera", 32),
    ("Earthworm", "Lumbricus terrestris", 36),
    ("Domestic cat", "Felis catus", 38),
    ("Pig", "Sus scrofa", 38),
    ("Lion", "Panthera leo", 38),
    ("House mouse", "Mus musculus", 40),
    ("Mango", "Mangifera indica", 40),
    ("Wheat", "Triticum aestivum", 42),
    ("Rhesus monkey", "Macaca mulatta", 42),
    ("Rabbit", "Oryctolagus cuniculus", 44),
    ("Human", "Homo sapiens", 46),
    ("Chimpanzee", "Pan troglodytes", 48),
    ("Potato", "Solanum tuberosum", 48),
    ("Tobacco", "Nicotiana tabacum", 48),
    ("Sheep", "Ovis aries", 54),
    ("Silkworm", "Bombyx mori", 56),
    ("Elephant", "Loxodonta africana", 56),
    ("Domestic cattle", "Bos taurus", 60),
    ("Goat", "Capra hircus", 60),
    ("Donkey", "Equus asinus", 62),
    ("Horse", "Equus caballus", 64),
    ("Domestic dog", "Canis lupus familiaris", 78),
    ("Chicken", "Gallus gallus", 78),
    ("Pigeon", "Columba livia", 80),
    ("Goldfish", "Carassius auratus", 94),
    ("Carp", "Cyprinus carpio", 100),
]

# Official DBE CAPS Hominid Fossils Reference Data
HOMINID_FOSSILS: List[Dict[str, Any]] = [
    {
        "species": "Ardipithecus ramidus",
        "age_ma": 4.4,
        "cranial_cc": 350,
        "specimen": "Ardi",
        "discoverer": "Tim White",
        "site": "Middle Awash, Ethiopia",
    },
    {
        "species": "Australopithecus afarensis",
        "age_ma": 3.2,
        "cranial_cc": 430,
        "specimen": "Lucy",
        "discoverer": "Donald Johanson",
        "site": "Afar Valley, Ethiopia",
    },
    {
        "species": "Australopithecus africanus",
        "age_ma": 2.5,
        "cranial_cc": 480,
        "specimen": "Taung Child / Mrs Ples",
        "discoverer": "Raymond Dart / Robert Broom",
        "site": "Taung and Sterkfontein, South Africa",
    },
    {
        "species": "Australopithecus sediba",
        "age_ma": 1.98,
        "cranial_cc": 420,
        "specimen": "Karabo",
        "discoverer": "Lee Berger",
        "site": "Malapa, Cradle of Humankind, South Africa",
    },
    {
        "species": "Homo habilis",
        "age_ma": 2.1,
        "cranial_cc": 650,
        "specimen": "Handy Man",
        "discoverer": "Louis and Mary Leakey",
        "site": "Olduvai Gorge, Tanzania",
    },
    {
        "species": "Homo erectus",
        "age_ma": 1.5,
        "cranial_cc": 950,
        "specimen": "Turkana Boy",
        "discoverer": "Richard Leakey",
        "site": "Lake Turkana, Kenya",
    },
    {
        "species": "Homo naledi",
        "age_ma": 0.30,
        "cranial_cc": 510,
        "specimen": "Dinaledi Chamber fossils",
        "discoverer": "Lee Berger",
        "site": "Rising Star Cave, South Africa",
    },
    {
        "species": "Homo sapiens",
        "age_ma": 0.20,
        "cranial_cc": 1400,
        "specimen": "Florisbad / Klasies River specimens",
        "discoverer": "African paleoanthropology teams",
        "site": "Border Cave / Klasies River, South Africa",
    },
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
    return re.sub(r"\s+", " ", str(text or "").strip()).lower()


def make_adder(
    questions: List[Dict[str, Any]],
    seen_texts: set,
    counts: Dict[str, int],
    targets: Dict[str, int],
    topic_label: str,
    paper: str = "Paper 1",
) -> Callable[..., bool]:
    """Create a validated question appender shared by Grade 12 Life Sciences modules."""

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
                "subject": "Life Sciences",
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


def bio_numeric_distractors(
    val: float,
    unit: str = "",
    decimals: Optional[int] = 2,
    custom_vals: Sequence[float] = (),
    allow_negative: bool = False,
) -> Tuple[str, List[str]]:
    """Build cleanly formatted numeric Life Sciences answer and plausible distractors."""

    def fmt(v: float) -> str:
        core = fmt_num(v, decimals=decimals)
        if not unit:
            return core
        return f"{core}{unit}" if unit.startswith("%") else f"{core} {unit.strip()}"

    c_str = fmt(val)
    cands: List[str] = []

    for cv in custom_vals:
        if not allow_negative and cv < 0:
            continue
        cands.append(fmt(cv))

    max_ref = max((abs(float(cv)) for cv in custom_vals), default=0.0)
    if abs(val) > 1e-9:
        for factor in (2.0, 0.5, 1.25, 0.75, 1.5, 0.8, 1.2, 0.6, 1.4, 3.0):
            nv = val * factor
            if allow_negative or nv >= 0:
                cands.append(fmt(nv))
    elif max_ref >= 20.0:
        for factor in (0.125, 0.25, 0.33, 0.5, 0.67, 0.75, 0.85, 1.0):
            cands.append(fmt(max_ref * factor))
    else:
        for nv in (1, 2, 4, 5, 10, 12, 25):
            cands.append(fmt(float(nv)))

    if abs(val) <= 1e-9 and max_ref >= 20.0:
        step = max(1.0, round(max_ref * 0.05))
        base = round(max_ref * 0.25)
    else:
        step = 1.0 if (decimals == 0) else max(0.5, round(abs(val) * 0.12, decimals if decimals is not None else 2))
        base = val
    for k in (1, -1, 2, -2, 3, -3, 4, -4, 5, -5):
        nv = base + k * step
        if allow_negative or nv >= 0:
            cands.append(fmt(nv))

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
