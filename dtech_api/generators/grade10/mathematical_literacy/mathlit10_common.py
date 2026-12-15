"""Shared Grade 10 DBE CAPS Mathematical Literacy archetype framework (SOP Stage 1)."""

from __future__ import annotations

import json
import math
import os
import random
import re
import time
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Callable, Dict, Iterable, List, Optional

# ---------------------------------------------------------------------------
# Official DBE CAPS Mathematical Literacy taxonomy levels (30 / 30 / 20 / 20)
# ---------------------------------------------------------------------------
KNOW = "Knowing"
ROUT = "Applying Routine Procedures"
MULTI = "Applying Multi-step Procedures"
REAS = "Reasoning and Reflecting"
DBE_LEVELS = (KNOW, ROUT, MULTI, REAS)

DIFFS = ("easy", "medium", "hard")
ALLOWED_LEVELS = {
    "easy": (KNOW, ROUT),
    "medium": (ROUT, MULTI),
    "hard": (MULTI, REAS),
}

STRICT = os.environ.get("DTECH_STRICT_GEN", "").strip() == "1"


def get_target_counts(easy: int = 300, medium: int = 500, hard: int = 200) -> Dict[str, int]:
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
    e = max(6, round(n * 0.20))
    m = max(6, round(n * 0.62))
    h = max(6, n - e - m)
    return {"easy": min(e, easy), "medium": min(m, medium), "hard": min(h, hard)}


_WS_RE = re.compile(r"\s+")
_NUM_PARSE_RE = re.compile(r"^\$?\s*(?:R\s*)?([+\-]?\d[\d\s]*(?:\.\d+)?)\s*\$?$")

_BAD_PATTERNS = {
    "double_sign": re.compile(r"\+\s*-\s*\d|(?<![a-zA-Z\\])-\s*-\s*\d|\+\s*\+|-\s*\+\s*\d"),
    "sci_notation": re.compile(r"\d[eE][+-]?\d"),
    "nan": re.compile(r"\bnan\b|\binf\b|\bNone\b|\bundefined\b"),
    "which_of": re.compile(r"which of the following", re.I),
    "bold": re.compile(r"\*\*"),
    "neg_zero": re.compile(r"(?<![\d.])-0(?![.\d])"),
}


def canonical_key(text: Any) -> str:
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
    s = str(text or "")
    probs: List[str] = []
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


def round_half_up(val: float, dp: int = 2) -> float:
    q = Decimal(10) ** (-dp) if dp > 0 else Decimal(1)
    d = Decimal(str(float(val))).quantize(q, rounding=ROUND_HALF_UP)
    return float(d)


def fmt_fixed(val: float, dp: int = 2) -> str:
    if abs(val) < 10 ** (-(dp + 2)):
        val = 0.0
    rounded = round_half_up(float(val), dp)
    if abs(rounded) < 10 ** (-(dp + 1)):
        rounded = 0.0
    out = f"{rounded:.{dp}f}"
    if out.startswith("-0") and float(out) == 0.0:
        out = out[1:]
    return out


def fmt_num(val: float, dp: int = 2) -> str:
    if abs(val) < 10 ** (-(dp + 2)):
        val = 0.0
    rounded = round_half_up(float(val), dp)
    if abs(rounded) < 10 ** (-(dp + 1)):
        rounded = 0.0
    if rounded.is_integer():
        return str(int(rounded))
    s = f"{rounded:.{dp}f}".rstrip("0").rstrip(".")
    if s == "-0":
        return "0"
    return s


def fmt_rand(val: float, dp: int = 2) -> str:
    """Format South African Rand cleanly without $$ or scientific notation."""
    if abs(val) < 0.005:
        val = 0.0
    sign = "-" if val < 0 else ""
    av = abs(float(val))
    if dp == 0:
        num = f"{int(round(av)):,}".replace(",", " ")
    else:
        num = f"{av:,.{dp}f}".replace(",", " ")
    return f"{sign}R{num}"


_UNIT_TEX_MAP = {
    "cm^{2}": "\\text{ cm}^{2}",
    "m^{2}": "\\text{ m}^{2}",
    "mm^{2}": "\\text{ mm}^{2}",
    "cm^{3}": "\\text{ cm}^{3}",
    "m^{3}": "\\text{ m}^{3}",
    "km\\cdot h^{-1}": "\\text{ km}\\cdot\\text{h}^{-1}",
}


def _format_unit(unit: str) -> str:
    if not unit:
        return ""
    if unit in _UNIT_TEX_MAP:
        return _UNIT_TEX_MAP[unit]
    if "\\" in unit or "^" in unit or "_" in unit:
        return "\\text{ }" + unit
    return f"\\text{{ {unit}}}"


def fmt_qty(val: float, unit: str = "", dp: int = 2, fixed: bool = False) -> str:
    num_s = fmt_fixed(val, dp=dp) if fixed else fmt_num(val, dp=dp)
    if not unit:
        return f"${num_s}$"
    unit_tex = _format_unit(unit)
    return f"${num_s}{unit_tex}$"


def rand_distractors(
    ans: float,
    rng: random.Random,
    extras: Iterable[float] = (),
    dp: int = 2,
) -> List[str]:
    ans_str = fmt_rand(ans, dp=dp)
    seen = {canonical_key(ans_str)}
    out: List[str] = []

    def try_add(v: float) -> None:
        if v <= 0 and ans > 0:
            return
        if not math.isfinite(v):
            return
        s = fmt_rand(v, dp=dp)
        k = canonical_key(s)
        if k not in seen:
            seen.add(k)
            out.append(s)

    for ex in extras:
        try_add(float(ex))
    factors = [0.5, 2.0, 0.85, 1.15, 0.9, 1.1, 1.25, 0.75, 10.0, 0.1]
    rng.shuffle(factors)
    for fac in factors:
        try_add(ans * fac)
        if len(out) >= 8:
            break
    attempts = 0
    while len(out) < 6 and attempts < 40:
        attempts += 1
        delta = rng.choice([-20, -10, -5, 5, 10, 20, 50, 100])
        try_add(ans + delta)
    return out[:8]


def numeric_distractors(
    ans: float,
    unit: str,
    rng: random.Random,
    extras: Iterable[float] = (),
    dp: int = 2,
    allow_negative: bool = False,
    max_val: Optional[float] = None,
    fixed: bool = False,
) -> List[str]:
    formatter = lambda v: fmt_qty(v, unit, dp=dp, fixed=fixed)
    ans_str = formatter(ans)
    seen = {canonical_key(ans_str)}
    out: List[str] = []

    def try_add(v: float) -> None:
        if not allow_negative and v <= 0 and ans > 0:
            return
        if max_val is not None and v > max_val:
            return
        if not math.isfinite(v):
            return
        s = formatter(v)
        k = canonical_key(s)
        if k not in seen:
            seen.add(k)
            out.append(s)

    for ex in extras:
        try_add(float(ex))
    if ans != 0:
        factors = [0.5, 2.0, 0.1, 10.0, 0.25, 4.0, 1.5, 0.75, 1.25, 0.8, 1.2]
        rng.shuffle(factors)
        for fac in factors:
            try_add(ans * fac)
            if len(out) >= 8:
                break
        if allow_negative and ans > 0:
            try_add(-ans)
    step = max(10 ** (-dp), abs(ans) * 0.15)
    if step == 0:
        step = 1.0
    for mult in (1, -1, 2, -2, 3, -3, 4, -4, 5, 6):
        if len(out) >= 8:
            break
        try_add(ans + mult * step)
    attempts = 0
    while len(out) < 6 and attempts < 40:
        attempts += 1
        delta = rng.choice([-3, -2, -1, 1, 2, 3, 5]) * max(step, 1.0)
        try_add(ans + delta)
    return out[:8]


def memo(given: str, method: str, subs: str, result: str) -> str:
    parts = [p.strip() for p in (given, method, subs, result) if p and p.strip()]
    return " ".join(parts)


class _Archetype:
    def __init__(
        self,
        fn: Callable[[random.Random], Optional[Dict[str, Any]]],
        diff: str,
        subtopic: str,
        cognitive: str,
        term: int,
        weight: float = 1.0,
        visual: bool = False,
    ) -> None:
        self.fn = fn
        self.name = fn.__name__
        self.diff = diff
        self.subtopic = subtopic
        self.cognitive = cognitive
        self.term = term
        self.weight = weight
        self.visual = visual
        self.made = 0
        self.fails = 0
        self.consec_fails = 0
        self.exhausted = False


class MathLit10Bank:
    """Grade 10 DBE CAPS Mathematical Literacy archetype bank (300 / 500 / 200)."""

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
        random.seed(default_seed)
        self.rng = random.Random(random.getrandbits(63))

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
                "subject": "Mathematical Literacy",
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
            n = self._visual_toggle.get(arc.name, 0)
            self._visual_toggle[arc.name] = n + 1
            if n % 2 == 0:
                q_obj["diagram"] = diagram
        self.questions.append(q_obj)
        return True

    def _pick(self, pool: List[_Archetype]) -> Optional[_Archetype]:
        live = [a for a in pool if not a.exhausted]
        if not live:
            return None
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

    def report(self) -> str:
        lines = [f"{self.topic_name}: {self.counts} (targets {self.targets})"]
        for a in self.archetypes:
            flag = " EXHAUSTED" if a.exhausted else ""
            lines.append(f"  {a.diff:6s} {a.cognitive:32s} {a.name:40s} made={a.made:4d} fails={a.fails}{flag}")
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
            f"Generated {len(self.questions)} Qs for Grade 10 Mathematical Literacy: "
            f"{self.topic_name} ({self.counts}) -> {self.filename} in {time.time() - self.t0:.2f}s"
        )
        return fpath
