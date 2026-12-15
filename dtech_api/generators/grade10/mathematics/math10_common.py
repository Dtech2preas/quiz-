"""Shared Grade 10 DBE CAPS Mathematics archetype framework (SOP Stage 1).

Every Grade 10 topic generator registers *archetypes*: small functions that take a
``random.Random`` instance and return one fully-worked question dict (or ``None`` to
reject the sampled parameters).  ``Math10Bank`` then:

* honours the engine's lazy ``DTECH_TARGET_COUNT`` / ``DTECH_TARGET_DIFFICULTY`` hints,
* fills the DBE 300 / 500 / 200 easy / medium / hard bank with an even spread across
  archetypes (least-used archetype first, so no archetype dominates),
* tags every item with the CAPS ATP ``term`` and one of the 4 official DBE cognitive
  levels,
* enforces >= 6 canonically unique distractors, balanced ``$...$`` LaTeX, SA
  ``(x; y)`` notation and zero double-sign / ``1x`` / scientific-notation artefacts,
* attaches optional exact-data diagrams to ~50% of visual items (dual-mode balance).

Randomness: the engine seeds the *global* ``random`` module (and neuters
``random.seed``) for fresh pools, so the bank derives its private RNG from the global
module after calling ``random.seed(default_seed)``.  Standalone runs are therefore
reproducible, while API ``fresh=true`` pools differ on every call.
"""

from __future__ import annotations

import json
import math
from decimal import Decimal, ROUND_HALF_UP
import os
import random
import re
import time
from fractions import Fraction
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence

# ---------------------------------------------------------------------------
# Official DBE CAPS cognitive levels (FET Mathematics 20 / 35 / 30 / 15)
# ---------------------------------------------------------------------------
K = "Knowledge"
RP = "Routine Procedures"
CP = "Complex Procedures"
PS = "Problem-Solving"
DBE_LEVELS = (K, RP, CP, PS)

DIFFS = ("easy", "medium", "hard")
# Allowed DBE level per API difficulty (curriculum_standards/grade10_mathematics_dbe.md §3)
ALLOWED_LEVELS = {
    "easy": (K, RP),
    "medium": (RP, CP),
    "hard": (CP, PS),
}

STRICT = os.environ.get("DTECH_STRICT_GEN", "").strip() == "1"

# ---------------------------------------------------------------------------
# Target counts (lazy engine generation support)
# ---------------------------------------------------------------------------


def get_target_counts(easy: int = 300, medium: int = 500, hard: int = 200) -> Dict[str, int]:
    """Return per-difficulty targets, honouring the engine's lazy DTECH_TARGET_COUNT hint."""
    raw = os.environ.get("DTECH_TARGET_COUNT", "").strip()
    defaults = {"easy": easy, "medium": medium, "hard": hard}
    if not raw:
        return defaults
    try:
        n = int(raw)
    except ValueError:
        return defaults
    if n <= 0:
        return defaults
    diff = os.environ.get("DTECH_TARGET_DIFFICULTY", "mixed").strip().lower()
    if diff in DIFFS:
        return {d: (min(n, defaults[d]) if d == diff else 0) for d in DIFFS}
    e = max(6, round(n * 0.30))
    m = max(6, round(n * 0.50))
    h = max(6, n - e - m)
    return {"easy": min(e, easy), "medium": min(m, medium), "hard": min(h, hard)}


# ---------------------------------------------------------------------------
# Canonical keys & validation
# ---------------------------------------------------------------------------
_WS_RE = re.compile(r"\s+")
_NUM_PARSE_RE = re.compile(r"^\$?\s*(?:R\s*)?([+\-]?\d[\d\s]*(?:\.\d+)?)\s*\$?$")

_BAD_PATTERNS = {
    "double_sign": re.compile(r"\+\s*-\s*\d|(?<![a-zA-Z\\])-\s*-\s*\d|\+\s*\+|-\s*\+\s*\d"),
    "one_coeff": re.compile(r"(?<![\d.\w^{])1[a-z](?![a-z])|(?<![\d.\w^{])0[a-z](?![a-z])"),
    "sci_notation": re.compile(r"\d[eE][+-]?\d"),
    "comma_coord": re.compile(r"\(\s*-?\d+(?:\.\d+)?\s*,\s*-?\d+(?:\.\d+)?\s*\)"),
    "nan": re.compile(r"\bnan\b|\binf\b|\bNone\b|\bundefined\b"),
    "which_of": re.compile(r"which of the following", re.I),
    "bold": re.compile(r"\*\*"),
    "neg_zero": re.compile(r"(?<![\d.])-0(?![.\d])"),
}


def canonical_key(text: Any) -> str:
    """Canonical form used to deduplicate distractors (mirrors sanitizer behaviour)."""
    s = str(text or "").strip().lower()
    m = _NUM_PARSE_RE.match(s)
    if m:
        raw_num = m.group(1).replace(" ", "")
        try:
            v = float(raw_num)
            return f"num:{int(v)}" if v.is_integer() else f"num:{round(v, 6):g}"
        except ValueError:
            pass
    s = s.replace("$", "").replace("\\left", "").replace("\\right", "")
    s = _WS_RE.sub("", s)
    return s


def latex_problems(text: str) -> List[str]:
    """Return a list of formatting problems found in a rendered string."""
    s = str(text or "")
    probs = []
    if "$$" in s:
        probs.append("nested_dollars")
    if s.count("$") % 2 == 1:
        probs.append("odd_dollars")
    if s.count("{") != s.count("}"):
        probs.append("unbalanced_braces")
    for name, rx in _BAD_PATTERNS.items():
        if rx.search(s):
            probs.append(name)
    return probs


# ---------------------------------------------------------------------------
# Formatting helpers (never emit "+ -3", "- -2", "1x", "0x", "1e-5")
# ---------------------------------------------------------------------------


def fmt_num(val: Any, decimals: int = 2) -> str:
    """Format an int/float/Fraction without trailing zeros or scientific notation."""
    if isinstance(val, Fraction):
        if val.denominator == 1:
            return str(val.numerator)
        val = float(val)
    if isinstance(val, int):
        return str(val)
    v = float(val)
    if abs(v - round(v)) < 1e-9:
        r = int(round(v))
        return "0" if r == 0 else str(r)
    rounded = round(v, decimals)
    if abs(rounded - round(rounded)) < 1e-9:
        return str(int(round(rounded)))
    out = f"{rounded:.{decimals}f}".rstrip("0").rstrip(".")
    return "0" if out in ("-0", "") else out


def round_half_up(val: float, decimals: int = 2) -> float:
    q = Decimal(10) ** (-decimals) if decimals > 0 else Decimal(1)
    d = Decimal(str(float(val))).quantize(q, rounding=ROUND_HALF_UP)
    return float(d)


def fmt_fixed(val: float, decimals: int = 2) -> str:
    """Fixed decimals (DBE 'correct to TWO decimal places'), never '-0.00'."""
    out = f"{round_half_up(float(val), decimals):.{decimals}f}"
    if re.fullmatch(r"-0\.?0*", out):
        out = out[1:]
    return out


def fmt_money(val: float, decimals: int = 2) -> str:
    """South African currency style: R12 345.67 (space thousands separator)."""
    v = round(float(val), decimals)
    neg = v < 0
    whole, _, frac = f"{abs(v):.{decimals}f}".partition(".")
    groups = []
    while len(whole) > 3:
        groups.insert(0, whole[-3:])
        whole = whole[:-3]
    groups.insert(0, whole)
    s = " ".join(groups)
    if decimals:
        s += "." + frac
    return f"{'-' if neg else ''}R{s}"


def fmt_frac(num: int, den: int) -> str:
    """Reduced LaTeX fraction or integer string (no $ wrapping)."""
    if den == 0:
        raise ZeroDivisionError("zero denominator")
    f = Fraction(num, den)
    if f.denominator == 1:
        return str(f.numerator)
    sign = "-" if f < 0 else ""
    return f"{sign}\\frac{{{abs(f.numerator)}}}{{{f.denominator}}}"


def fmt_fraction(f: Fraction) -> str:
    return fmt_frac(f.numerator, f.denominator)


def fmt_coeff(c: int, var: str = "x", first: bool = False) -> str:
    """Format one polynomial term with a clean leading sign: 3x, -x, ' + 2x', ' - 5'."""
    if c == 0:
        return ""
    if first:
        sign = "-" if c < 0 else ""
    else:
        sign = " + " if c > 0 else " - "
    mag = abs(c)
    if var:
        return f"{sign}{'' if mag == 1 else mag}{var}"
    return f"{sign}{mag}"


def fmt_poly(coeffs: Sequence[Any], var: str = "x") -> str:
    """Format a polynomial from highest power down, e.g. [2, -3, 0, 1] -> 2x^3 - 3x^2 + 1."""
    n = len(coeffs) - 1
    parts: List[str] = []
    for i, c in enumerate(coeffs):
        if c == 0:
            continue
        p = n - i
        v = "" if p == 0 else (var if p == 1 else f"{var}^{{{p}}}" if p > 9 else f"{var}^{p}")
        first = not parts
        if isinstance(c, Fraction) and c.denominator != 1:
            mag = fmt_fraction(abs(c))
            sign = ("-" if c < 0 else "") if first else (" - " if c < 0 else " + ")
            parts.append(f"{sign}{mag}{v}")
        else:
            parts.append(fmt_coeff(int(c), v, first=first))
    return "".join(parts) if parts else "0"


def fmt_linear(m: int, c: int, var: str = "x") -> str:
    return fmt_poly([m, c], var)


def fmt_quad(a: int, b: int, c: int, var: str = "x") -> str:
    return fmt_poly([a, b, c], var)


def fmt_signed_const(c: Any) -> str:
    """' + c' / ' - |c|' / '' for appending a constant term."""
    if c == 0:
        return ""
    return f" + {fmt_num(c)}" if c > 0 else f" - {fmt_num(abs(c))}"


def fmt_bin(var: str, k: int, coef: int = 1) -> str:
    """(x + k), (2x - 3); bare var if k == 0 and coef == 1."""
    lead = var if coef == 1 else ("-" + var if coef == -1 else f"{coef}{var}")
    if k == 0:
        return lead if coef == 1 else f"({lead})"
    return f"({lead} + {k})" if k > 0 else f"({lead} - {abs(k)})"


def par(v: Any) -> str:
    """Wrap negatives in brackets for substitution steps: 3 -> 3, -3 -> (-3)."""
    s = fmt_num(v) if not isinstance(v, str) else v
    return f"({s})" if s.startswith("-") else s


def coord(x: Any, y: Any) -> str:
    """SA coordinate notation (x; y) without $ wrapping."""
    xs = x if isinstance(x, str) else fmt_num(x)
    ys = y if isinstance(y, str) else fmt_num(y)
    return f"({xs}; {ys})"


def m(s: Any) -> str:
    """Wrap an expression in inline math $...$."""
    return f"${s}$"


def memo(*steps: str, answer: Optional[str] = None) -> str:
    """DBE marking-guideline style memo: 'Step 1: ... Step 2: ... Answer: ...'."""
    parts = [f"Step {i}: {s.strip()}" for i, s in enumerate(steps, 1) if s and s.strip()]
    if answer:
        parts.append(f"Answer: {answer.strip()}")
    return " ".join(parts)


# ---------------------------------------------------------------------------
# Distractor helpers
# ---------------------------------------------------------------------------


def numeric_wrongs(
    val: float,
    fmt: Callable[[float], str],
    extra: Iterable[float] = (),
    positive_only: bool = False,
    integer: bool = False,
    spread: Sequence[float] = (),
    max_val: Optional[float] = None,
) -> List[str]:
    """Plausible numeric distractors around ``val`` (formatted with ``fmt``)."""
    cands: List[float] = list(extra)
    if val:
        cands += [-val, val * 2, val / 2]
    scale = max(1.0, abs(val))
    if not spread:
        if integer:
            spread = (2, -2, 3, -3, 5, -5, 4, -4, 10, -10, 1, -1)
        else:
            base = 10 ** math.floor(math.log10(scale)) if scale >= 1 else 1
            spread = tuple(k * base * 0.1 for k in (2, -2, 5, -5, 10, -10, 1, -1))
    cands += [val + d for d in spread]
    out: List[str] = []
    seen = {canonical_key(fmt(val))}
    for c in cands:
        if positive_only and c <= 0:
            continue
        if max_val is not None and c > max_val:
            continue
        if integer and abs(c - round(c)) > 1e-9:
            continue
        s = fmt(c)
        k = canonical_key(s)
        if k not in seen:
            seen.add(k)
            out.append(s)
    return out


def pick_distinct(rng: random.Random, pool: Sequence[Any], k: int) -> List[Any]:
    return rng.sample(list(pool), k)


def nonzero(rng: random.Random, lo: int, hi: int, exclude: Iterable[int] = ()) -> int:
    ex = set(exclude) | {0}
    choices = [v for v in range(lo, hi + 1) if v not in ex]
    return rng.choice(choices)


# ---------------------------------------------------------------------------
# Archetype bank
# ---------------------------------------------------------------------------


class _Archetype:
    __slots__ = ("fn", "diff", "subtopic", "cognitive", "term", "weight", "visual",
                 "made", "fails", "consec_fails", "exhausted", "name")

    def __init__(self, fn, diff, subtopic, cognitive, term, weight, visual):
        self.fn = fn
        self.name = fn.__name__
        self.diff = diff
        self.subtopic = subtopic
        self.cognitive = cognitive
        self.term = term
        self.weight = max(0.1, float(weight))
        self.visual = visual
        self.made = 0
        self.fails = 0
        self.consec_fails = 0
        self.exhausted = False


class Math10Bank:
    """Grade 10 DBE CAPS Mathematics archetype bank (300 / 500 / 200)."""

    MAX_CONSEC_FAILS = 250

    def __init__(
        self,
        filename: str,
        prefix: str,
        topic_name: str,
        paper: str,
        term: int,
        default_seed: int = 10,
    ) -> None:
        self.filename = filename
        self.prefix = prefix
        self.topic_name = topic_name
        self.paper = paper
        self.default_term = term
        self.t0 = time.time()
        self.lazy = bool(os.environ.get("DTECH_TARGET_COUNT", "").strip())
        self.targets = get_target_counts()
        self.counts = {d: 0 for d in DIFFS}
        self.seen_texts: set = set()
        self.questions: List[Dict[str, Any]] = []
        self.archetypes: List[_Archetype] = []
        self.rejections: Dict[str, int] = {}
        self._visual_toggle: Dict[str, int] = {}
        # Engine overrides the global seed and neuters random.seed for fresh pools.
        random.seed(default_seed)
        self.rng = random.Random(random.getrandbits(63))

    # -- registration -----------------------------------------------------
    def archetype(
        self,
        diff: str,
        subtopic: str,
        cognitive: str,
        term: Optional[int] = None,
        weight: float = 1.0,
        visual: bool = False,
    ) -> Callable:
        diff = diff.lower()
        if diff not in DIFFS:
            raise ValueError(f"bad difficulty {diff}")
        if cognitive not in ALLOWED_LEVELS[diff]:
            raise ValueError(
                f"{cognitive!r} not an allowed DBE level for {diff} (allowed {ALLOWED_LEVELS[diff]})"
            )

        def deco(fn: Callable[[random.Random], Optional[Dict[str, Any]]]):
            self.archetypes.append(
                _Archetype(fn, diff, subtopic, cognitive, term or self.default_term, weight, visual)
            )
            return fn

        return deco

    # -- validation -------------------------------------------------------
    def _reject(self, reason: str, detail: str = "") -> bool:
        self.rejections[reason] = self.rejections.get(reason, 0) + 1
        if STRICT and reason.startswith("format"):
            raise ValueError(f"{self.filename}: {reason}: {detail[:300]}")
        return False

    def _add(self, arc: _Archetype, item: Dict[str, Any]) -> bool:
        q_text = _WS_RE.sub(" ", str(item.get("q", "")).strip())
        correct = str(item.get("a", "")).strip()
        explanation = str(item.get("memo", "")).strip()
        if not q_text or not correct or not explanation:
            return self._reject("empty_field")
        if q_text in self.seen_texts:
            return self._reject("duplicate_question")

        for label, txt in (("question", q_text), ("answer", correct), ("memo", explanation)):
            probs = latex_problems(txt)
            if probs:
                return self._reject(f"format:{label}:{','.join(probs)}", f"[{arc.name}] {txt}")

        corr_key = canonical_key(correct)
        wrongs: List[str] = []
        seen = {corr_key}
        for w in item.get("wrongs", []):
            ws = str(w).strip()
            if not ws:
                continue
            probs = latex_problems(ws)
            if probs:
                return self._reject(f"format:distractor:{','.join(probs)}", f"[{arc.name}] {ws}")
            k = canonical_key(ws)
            if k in seen:
                continue
            seen.add(k)
            wrongs.append(ws)
        if len(wrongs) < 6:
            return self._reject("too_few_distractors", f"[{arc.name}] {len(wrongs)}")

        diff = arc.diff
        self.seen_texts.add(q_text)
        self.counts[diff] += 1
        subtopic = item.get("subtopic") or arc.subtopic
        q_obj: Dict[str, Any] = {
            "id": f"{self.prefix}_{len(self.questions) + 1:04d}",
            "topic": self.topic_name,
            "subtopic": subtopic,
            "paper": self.paper,
            "difficulty": diff,
            "question": q_text,
            "correct_answer": correct,
            "wrong_answers_pool": wrongs[:8],
            "explanation": explanation,
            "tags": {
                "grade": "10",
                "subject": "Mathematics",
                "paper": self.paper,
                "term": item.get("term") or arc.term,
                "topic": self.topic_name,
                "subtopic": subtopic,
                "cognitive_level": arc.cognitive,
                "difficulty": diff,
                "archetype": arc.name,
            },
        }
        diagram = item.get("diagram")
        if arc.visual and isinstance(diagram, dict) and diagram.get("type"):
            # Dual-mode balance: attach exact-data diagram to every second visual item.
            n = self._visual_toggle.get(arc.name, 0)
            self._visual_toggle[arc.name] = n + 1
            if n % 2 == 0:
                q_obj["diagram"] = diagram
        self.questions.append(q_obj)
        return True

    # -- generation loop --------------------------------------------------
    def _pick(self, pool: List[_Archetype]) -> Optional[_Archetype]:
        live = [a for a in pool if not a.exhausted]
        if not live:
            return None
        # Least-used (weight-normalised) archetype first; random tie-break.
        best = min(a.made / a.weight for a in live)
        cands = [a for a in live if a.made / a.weight <= best + 1e-9]
        return self.rng.choice(cands)

    def run(self) -> None:
        for diff in DIFFS:
            pool = [a for a in self.archetypes if a.diff == diff]
            target = self.targets[diff]
            if target <= 0:
                continue
            if not pool:
                raise RuntimeError(f"{self.filename}: no archetypes registered for {diff}")
            while self.counts[diff] < target:
                arc = self._pick(pool)
                if arc is None:
                    break
                try:
                    item = arc.fn(self.rng)
                except (ZeroDivisionError, ValueError, OverflowError) as exc:
                    if STRICT and isinstance(exc, ValueError) and "format" in str(exc):
                        raise
                    item = None
                ok = bool(item) and self._add(arc, item)
                if ok:
                    arc.made += 1
                    arc.consec_fails = 0
                else:
                    arc.fails += 1
                    arc.consec_fails += 1
                    if arc.consec_fails >= self.MAX_CONSEC_FAILS:
                        arc.exhausted = True

    # -- persistence ------------------------------------------------------
    def report(self) -> str:
        lines = [f"{self.topic_name}: {self.counts} (targets {self.targets})"]
        for a in self.archetypes:
            flag = " EXHAUSTED" if a.exhausted else ""
            lines.append(f"  {a.diff:6s} {a.cognitive:20s} {a.name:40s} made={a.made:4d} fails={a.fails}{flag}")
        if self.rejections:
            lines.append(f"  rejections: {self.rejections}")
        return "\n".join(lines)

    def save(self) -> str:
        self.run()
        if not self.lazy:
            assert self.counts == self.targets, (
                f"Target mismatch for {self.filename}: {self.counts} vs {self.targets}\n{self.report()}"
            )
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        fpath = os.path.join(base_dir, self.filename)
        with open(fpath, "w", encoding="utf-8") as f:
            json.dump(self.questions, f, indent=2, ensure_ascii=False)
        if os.environ.get("DTECH_GEN_REPORT") == "1":
            print(self.report())
        print(
            f"Generated {len(self.questions)} Qs for Grade 10 Mathematics: "
            f"{self.topic_name} ({self.counts}) -> {self.filename} in {time.time() - self.t0:.2f}s"
        )
        return fpath


# ---------------------------------------------------------------------------
# Backwards-compatible shim for not-yet-upgraded draft generators
# ---------------------------------------------------------------------------


class Math10BankBuilder:
    """Legacy grid-style builder kept until every topic is migrated to Math10Bank."""

    _LEGACY_COG = {"easy": K, "medium": RP, "hard": CP}

    def __init__(self, filename: str, prefix: str, topic_name: str, paper: str, term: Optional[int] = None):
        self.filename = filename
        self.prefix = prefix
        self.topic_name = topic_name
        self.paper = paper
        self.term = term
        self.t0 = time.time()
        self.targets = {"easy": 300, "medium": 500, "hard": 200}
        self.diff_counts = {"easy": 0, "medium": 0, "hard": 0}
        self.seen_texts: set = set()
        self.questions: List[Dict[str, Any]] = []

    def done(self, diff: str) -> bool:
        return self.diff_counts[diff.lower()] >= self.targets[diff.lower()]

    def add_q(self, diff, subtopic, q_text, correct, wrongs, explanation, cognitive=None, diagram=None) -> bool:
        diff = diff.lower()
        if self.diff_counts[diff] >= self.targets[diff]:
            return False
        q_clean = q_text.strip()
        if q_clean in self.seen_texts:
            return False
        corr = str(correct).strip()
        w_seen = {canonical_key(corr)}
        clean_wrongs = []
        for w in wrongs:
            ws = str(w).strip()
            wk = canonical_key(ws)
            if ws and wk not in w_seen:
                w_seen.add(wk)
                clean_wrongs.append(ws)
        if len(clean_wrongs) < 6:
            return False
        self.seen_texts.add(q_clean)
        self.diff_counts[diff] += 1
        cog = cognitive if cognitive in DBE_LEVELS else self._LEGACY_COG[diff]
        q_obj = {
            "id": f"{self.prefix}_{len(self.questions) + 1:04d}",
            "topic": self.topic_name,
            "subtopic": subtopic,
            "paper": self.paper,
            "difficulty": diff,
            "question": q_clean,
            "correct_answer": corr,
            "wrong_answers_pool": clean_wrongs[:8],
            "explanation": explanation.strip(),
            "tags": {
                "grade": "10",
                "subject": "Mathematics",
                "paper": self.paper,
                "term": self.term,
                "topic": self.topic_name,
                "subtopic": subtopic,
                "cognitive_level": cog,
                "difficulty": diff,
            },
        }
        if diagram is not None:
            q_obj["diagram"] = diagram
        self.questions.append(q_obj)
        return True

    def save(self) -> str:
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        fpath = os.path.join(base_dir, self.filename)
        with open(fpath, "w", encoding="utf-8") as f:
            json.dump(self.questions, f, indent=2, ensure_ascii=False)
        print(f"Generated {len(self.questions)} Qs (legacy) for {self.topic_name} {self.diff_counts}")
        return fpath
