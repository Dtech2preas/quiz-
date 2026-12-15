"""Global post-processing sanitizer for generated D-TECH CAPS questions.

Eliminates universal generation failure patterns across all subjects & grades:
  1. Answer & distractor formatting: strips parenthetical notes, alternate
     forms, status labels, and teaching hints; enforces symmetric visual weight.
  2. Collisions & duplicates: removes any wrong answer matching correct_answer
     or repeating another wrong answer (canonical-value check) + numeric backfill.
  3. Question text cleanliness: strips internal debug tags, case numbers, and
     variant/problem counters; cleans double signs ((x - -4), + -) & spaces.
"""

from __future__ import annotations

import random
import re
from typing import Any, Dict, List, Optional, Set, Tuple


MIN_WRONGS = 6
MAX_WRONGS = 8

_BARE_VALUE_RE = re.compile(
    r"^(?:[A-Za-z][A-Za-z0-9 &/\-]*=\s*)?"
    r"[+\-−±]?\s*(?:R\s*)?\d[\d,\s]*(?:\.\d+)?"
    r"(?:\s*(?:×\s*10[⁻⁰¹²³⁴⁵⁶⁷⁸⁹\-0-9]+|:\s*\d+(?:\.\d+)?))?"
    r"(?:\s*(?:\\pi\s*)?(?:square units|units?|kg|g|mg|t|m|km|cm|mm|m²|m³|cm³|cm\^3|m\^3|dm³|L|mL|N·m⁻¹|N|kN|F|J|kJ|MJ|W|kW|V|kV|mV|A|mA|Ω|Hz|kHz|MHz|rpm|m\^3/min|m/s²|m/s\^2|m/s|s|min|h|hrs?|yr|yrs?|years?|months?|days?|mol|M|Pa|kPa|MPa|\^\\circ|°C|°|K|%|eV|C|μC|nC))?"
    r"\$?\.?$",
    re.IGNORECASE,
)

# Explicit teaching / mistake / alternate-form / status-label phrases inside parens.
_SPOILER_OR_HINT_KW_RE = re.compile(
    r"(?:"
    r"\b(?:omitted|forgot|forgetting|confused|instead|wrong|ignored|ignoring|"
    r"without|mistake|unadjusted|reversed|missing|subtracted|added|divided|"
    r"multiplied|calculated|used\s+.+\s+only|"
    r"opening\s+price|latest\s+batch|latest\s+purchase|"
    r"total\s+available|sales\s+revenue|allocated\s+\d+%|"
    r"wrote\s+off|net\s+realizable|actual\s+production|"
    r"opposing\s+the\s+push|kinetic\s+friction|no\s+bending|no\s+energy|"
    r"simple\s+average|double\s+counted|double-counted|wrong\s+sign|inverted\s+ratio|"
    r"inverted\s*:|gross\s+margin|operating\s+expense|failed\s+to|"
    r"total\s+direct|excess\s+hours|true\s+weight|apparent\s+weightlessness|"
    r"opposite\s+to\s+initial|"
    r"alkaline|acidic|neutral|treat\s+with|remains\s+stationary|under\s+fifo|"
    r"under\s+weighted\s+average|weighted\s+average\s+method|"
    r"apply\s+agricultural\s+lime|micropropagation|skewed\s+to\s+the|"
    r"energised\s+hydrogen|plus\s+central|cytotoxic|prevents\s+desiccation|"
    r"regulated\s+gas|support\s+and\s+long-distance|pressure\s+directly)\b"
    r"|^or\s+\d+"
    r"|^(?:pH|ESP|EC)\s*[=<>≤≥]"
    r")",
    re.IGNORECASE,
)

_TRAILING_PAREN_RE = re.compile(r"\s*\(([^()]+)\)\s*\.?$")

# Scientific binomial like (*Eichhornia crassipes*) or (*Vibrio cholerae*)
_BINOMIAL_PAREN_RE = re.compile(r"^\*[A-Z][a-z]+ [a-z]+\*$")

# Numeric choice extractor (currency, optional label=, ratios, powers of 10, units)
_NUMERIC_CHOICE_RE = re.compile(
    r"^(\$?(?:[A-Za-z][A-Za-z0-9 &/\-]*=\s*)?[+\-−]?\s*(?:R\s*)?)"
    r"(\d[\d,\s]*(?:\.\d+)?)"
    r"(\s*(?:×\s*10[⁻⁰¹²³⁴⁵⁶⁷⁸⁹\-0-9]+)?"
    r"(?:\s*:\s*\d+(?:\.\d+)?)?"
    r"(?:\s*(?:\\pi\s*)?(?:square units|units?|kg|g|mg|t|m|km|cm|mm|m²|m³|cm³|cm\^3|m\^3|dm³|L|mL|N·m⁻¹|N|kN|F|J|kJ|MJ|W|kW|V|kV|mV|A|mA|Ω|Hz|kHz|MHz|rpm|m\^3/min|m/s²|m/s\^2|m/s|s|min|h|hrs?|yr|yrs?|years?|months?|days?|mol|M|Pa|kPa|MPa|\^\\circ|°C|°|K|%|eV|C|μC|nC))?\$?\.?)$",
    re.IGNORECASE,
)

_COORD_CHOICE_RE = re.compile(
    r"^(\$?\(\s*)(-?\d+(?:\.\d+)?)\s*(;\s*)(-?\d+(?:\.\d+)?)(\s*\)\$?)$"
)

# Prompt debug tags & case/variant counters to strip cleanly
_LEADING_DEBUG_PREFIX_RE = re.compile(
    r"^(?:"
    r"(?:CAPS\s+[A-Za-z &\-]+(?:Problem|Analysis|Synthesis|Investigation|Evaluation)\s*:)"
    r"|(?:(?:[A-Z][A-Za-z &/\-]{2,45}?\s+)?(?:Diagnostic|Diagnostic\s+Case|Case\s+Investigation|Problem|Case|Scenario|Sample|Trial|Variant)\s*(?:#|No\.?\s*)?\d+\s*:)"
    r"|(?:Cytogenetic\s+case\s+investigation\s+\d+\s*:)"
    r"|(?:Advanced\s+(?:calculus|financial|sequence|probability|algebra|functions?|chemistry|physics|newtonian)\s+(?:case|problem)\s+\d+\s*:)"
    r"|(?:Optimization\s*&\s*Curve\s*Analysis\s*:)"
    r"|(?:Advanced\s+(?:Calculus|Annuity)\s+(?:Application|Investigation)\s*:)"
    r"|(?:Amortization\s*&\s*Capital\s*Sinking\s*Fund\s*:)"
    r"|(?:\[[A-Za-z][A-Za-z0-9 \-#&'/₂]{2,45}\])"
    r")\s*",
    re.IGNORECASE,
)

_INLINE_DEBUG_COUNTER_RE = re.compile(
    r"(?:"
    r"\s*\((?:variant|problem|case|item|trial|sample|set)\s*(?:#|no\.?\s*)?\d+\)"
    r"|\s*\[[A-Z]{2,6}-\d+\]"
    r")",
    re.IGNORECASE,
)


def is_bare_value(text: str) -> bool:
    s = str(text or "").strip()
    return bool(s) and "(" not in s and bool(_BARE_VALUE_RE.match(s))


def _is_preserved_paren(prefix: str, inner: str) -> bool:
    """Return True if trailing ``(inner)`` is genuine math/science notation, not a note."""
    if not prefix or "\\" in inner or "$" in inner:
        return True
    if _BINOMIAL_PAREN_RE.match(inner):
        return True
    # Math function/factor like cos(78°), log_5(x + 1), (x - 2)(x + 3)
    if prefix.endswith((")", "^", "_")) or re.search(r"(?:sin|cos|tan|log|ln|f|g)$", prefix):
        return True
    return False


def _has_strippable_trailing_note(text: str) -> bool:
    m = _TRAILING_PAREN_RE.search(text)
    if not m:
        return False
    prefix = text[: m.start()].strip()
    inner = m.group(1).strip()
    if _is_preserved_paren(prefix, inner):
        return False
    return bool(_SPOILER_OR_HINT_KW_RE.search(inner) or re.search(r"[a-z]{3,}\s+[a-z]{2,}", inner))


_SUP_MAP = str.maketrans("0123456789+-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻")
_SUB_MAP = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")

_RAW_SCI_RE = re.compile(r"(?<![A-Za-z0-9_])(-?\d+(?:\.\d+)?)[eE]([+\-])0*(\d+)\b")

# Unambiguous multi-atom/chemistry formulas (never match F2, Table 4B, R2, etc.)
_CHEM_LATEX_MAP: Dict[str, str] = {
    "CaCO3": r"\text{CaCO}_3",
    "Na2CO3": r"\text{Na}_2\text{CO}_3",
    "NaHCO3": r"\text{NaHCO}_3",
    "H2SO4": r"\text{H}_2\text{SO}_4",
    "H2O2": r"\text{H}_2\text{O}_2",
    "H2O": r"\text{H}_2\text{O}",
    "H3PO4": r"\text{H}_3\text{PO}_4",
    "HNO3": r"\text{HNO}_3",
    "H2CO3": r"\text{H}_2\text{CO}_3",
    "H2S": r"\text{H}_2\text{S}",
    "CH3COOH": r"\text{CH}_3\text{COOH}",
    "CH3COONa": r"\text{CH}_3\text{COONa}",
    "NH3": r"\text{NH}_3",
    "NH4": r"\text{NH}_4",
    "CO2": r"\text{CO}_2",
    "SO2": r"\text{SO}_2",
    "SO3": r"\text{SO}_3",
    "NO2": r"\text{NO}_2",
    "N2O4": r"\text{N}_2\text{O}_4",
    "N2O": r"\text{N}_2\text{O}",
    "Cl2": r"\text{Cl}_2",
    "Br2": r"\text{Br}_2",
    "Fe2O3": r"\text{Fe}_2\text{O}_3",
    "Fe3O4": r"\text{Fe}_3\text{O}_4",
    "Al2O3": r"\text{Al}_2\text{O}_3",
    "CuSO4": r"\text{CuSO}_4",
    "ZnSO4": r"\text{ZnSO}_4",
    "MgSO4": r"\text{MgSO}_4",
    "Na2SO4": r"\text{Na}_2\text{SO}_4",
    "CaCl2": r"\text{CaCl}_2",
    "MgCl2": r"\text{MgCl}_2",
    "ZnCl2": r"\text{ZnCl}_2",
    "CuCl2": r"\text{CuCl}_2",
    "Na2S2O3": r"\text{Na}_2\text{S}_2\text{O}_3",
    "KMnO4": r"\text{KMnO}_4",
    "K2Cr2O7": r"\text{K}_2\text{Cr}_2\text{O}_7",
    "CH4": r"\text{CH}_4",
    "C2H4": r"\text{C}_2\text{H}_4",
    "C2H2": r"\text{C}_2\text{H}_2",
    "C2H6": r"\text{C}_2\text{H}_6",
    "C3H8": r"\text{C}_3\text{H}_8",
    "C4H10": r"\text{C}_4\text{H}_{10}",
}

_CHEM_UNICODE_MAP: Dict[str, str] = {
    k: re.sub(r"(\d+)", lambda m: m.group(1).translate(_SUB_MAP), k)
    for k in _CHEM_LATEX_MAP
}

_CHEM_TOKENS_ALT = "|".join(sorted(_CHEM_LATEX_MAP.keys(), key=len, reverse=True))
_CHEM_TOKEN_RE = re.compile(rf"(?<![A-Za-z0-9_\\])(?:{_CHEM_TOKENS_ALT})(?![A-Za-z0-9_])")
_CHEM_IN_TEXT_RE = re.compile(
    rf"\\text\{{({_CHEM_TOKENS_ALT}|H2|O2|N2|I2)\}}"
)
_CHEM_HALFCELL_RE = re.compile(r"(?<=/)(I2|H2|Cl2|Br2|O2)(?![A-Za-z0-9_])|(?<![A-Za-z0-9_\\])(I2|H2|Cl2|Br2|O2)(?=/)")
_CHEM_HC_RE = re.compile(r"(?<![A-Za-z0-9_\\])C(\d+)H(\d+)(?:O(\d*))?(?![A-Za-z0-9_])")
_CHEM_HC_IN_TEXT_RE = re.compile(r"\\text\{C(\d+)H(\d+)(?:O(\d*))?\}")
_CHEM_PROSE_PAREN_DIAT_RE = re.compile(r"\((O2|N2|H2|Cl2|Br2|I2)\)")
_CHEM_PROSE_GAS_DIAT_RE = re.compile(
    r"\b(O2|H2|N2|Cl2|Br2|I2)(?=\s+(?:gas|molecules?|is\s+a|anode|cathode|half-cell|electrode)\b)|(?<=than\s)(I2|H2|Cl2|Br2|O2)\b"
)


def _fmt_hc_latex(c: str, h: str, o: Optional[str]) -> str:
    c_p = r"\text{C}" if c == "1" else rf"\text{{C}}_{{{c}}}"
    h_p = r"\text{H}" if h == "1" else rf"\text{{H}}_{{{h}}}"
    if o is None:
        return f"{c_p}{h_p}"
    o_p = r"\text{O}" if o in ("", "1") else rf"\text{{O}}_{{{o}}}"
    return f"{c_p}{h_p}{o_p}"


def _fmt_hc_unicode(c: str, h: str, o: Optional[str]) -> str:
    c_p = "C" if c == "1" else f"C{c.translate(_SUB_MAP)}"
    h_p = "H" if h == "1" else f"H{h.translate(_SUB_MAP)}"
    if o is None:
        return f"{c_p}{h_p}"
    o_p = "O" if o in ("", "1") else f"O{o.translate(_SUB_MAP)}"
    return f"{c_p}{h_p}{o_p}"


def _format_raw_sci_in_span(text: str, in_math: bool) -> str:
    def _repl(m: re.Match[str]) -> str:
        mant, sign, exp = m.group(1), m.group(2), m.group(3)
        exp_signed = f"-{exp}" if sign == "-" else exp
        if in_math:
            return f"{mant} \\times 10^{{{exp_signed}}}"
        return f"{mant} × 10{exp_signed.translate(_SUP_MAP)}"

    return _RAW_SCI_RE.sub(_repl, text)


def _format_chem_in_span(text: str, in_math: bool) -> str:
    if in_math:
        extra_diat = {"H2": r"\text{H}_2", "O2": r"\text{O}_2", "N2": r"\text{N}_2", "I2": r"\text{I}_2"}
        s = _CHEM_IN_TEXT_RE.sub(
            lambda m: _CHEM_LATEX_MAP.get(m.group(1), extra_diat.get(m.group(1), m.group(0))),
            text,
        )
        s = _CHEM_HC_IN_TEXT_RE.sub(
            lambda m: _fmt_hc_latex(m.group(1), m.group(2), m.group(3)),
            s,
        )
        s = _CHEM_HALFCELL_RE.sub(
            lambda m: {
                "I2": r"\text{I}_2",
                "H2": r"\text{H}_2",
                "Cl2": r"\text{Cl}_2",
                "Br2": r"\text{Br}_2",
                "O2": r"\text{O}_2",
            }[m.group(1) or m.group(2)],
            s,
        )
        s = _CHEM_TOKEN_RE.sub(lambda m: _CHEM_LATEX_MAP[m.group(0)], s)
        s = _CHEM_HC_RE.sub(lambda m: _fmt_hc_latex(m.group(1), m.group(2), m.group(3)), s)
        return s

    s = _CHEM_TOKEN_RE.sub(lambda m: _CHEM_UNICODE_MAP[m.group(0)], text)
    s = _CHEM_HC_RE.sub(lambda m: _fmt_hc_unicode(m.group(1), m.group(2), m.group(3)), s)
    s = _CHEM_PROSE_PAREN_DIAT_RE.sub(lambda m: f"({m.group(1).translate(_SUB_MAP)})", s)
    s = _CHEM_PROSE_GAS_DIAT_RE.sub(lambda m: (m.group(1) or m.group(2)).translate(_SUB_MAP), s)
    return s


def _format_sci_and_chem(s: str) -> str:
    """Format raw e-notation and unsubscripted chemistry formulas consistently by $/$$ math span."""
    if not s:
        return s
    display_blocks: List[str] = []

    def _stash_display(m: re.Match[str]) -> str:
        inner = _format_raw_sci_in_span(m.group(1), in_math=True)
        inner = _format_chem_in_span(inner, in_math=True)
        token = f"__DTECH_D_MATH_{len(display_blocks)}__"
        display_blocks.append(f"$${inner}$$")
        return token

    work = re.sub(r"\$\$(.*?)\$\$", _stash_display, s, flags=re.DOTALL)
    if work.count("$") >= 2 and work.count("$") % 2 == 0:
        parts = work.split("$")
        out_parts: List[str] = []
        for idx, part in enumerate(parts):
            in_math = (idx % 2 == 1)
            part = _format_raw_sci_in_span(part, in_math=in_math)
            part = _format_chem_in_span(part, in_math=in_math)
            out_parts.append(part)
        work = "$".join(out_parts)
    else:
        work = _format_raw_sci_in_span(work, in_math=False)
        work = _format_chem_in_span(work, in_math=False)

    for idx, block in enumerate(display_blocks):
        work = work.replace(f"__DTECH_D_MATH_{idx}__", block)
    return work


def _fix_text_subscripts(m: re.Match[str]) -> str:
    """Move subscripts outside \\text{...} so KaTeX renders chemical formulas cleanly."""
    body = m.group(1)
    if "_" not in body:
        return m.group(0)
    # Tokenize into letters/parens, _{num} or _digit, and ^{...}
    out: List[str] = []
    i = 0
    n = len(body)
    while i < n:
        if body[i].isalpha():
            j = i
            while j < n and body[j].isalpha():
                j += 1
            out.append("\\text{" + body[i:j] + "}")
            i = j
        elif body[i] == "_":
            if i + 1 < n and body[i + 1] == "{":
                end = body.find("}", i + 2)
                if end != -1:
                    sub = body[i + 2 : end]
                    out.append("_{" + sub + "}" if len(sub) > 1 else "_" + sub)
                    i = end + 1
                    continue
            if i + 1 < n:
                out.append("_" + body[i + 1])
                i += 2
            else:
                i += 1
        elif body[i] == "^":
            if i + 1 < n and body[i + 1] == "{":
                end = body.find("}", i + 2)
                if end != -1:
                    sup = body[i + 2 : end]
                    out.append("^{" + sup + "}" if len(sup) > 1 else "^" + sup)
                    i = end + 1
                    continue
            if i + 1 < n:
                out.append("^" + body[i + 1])
                i += 2
            else:
                i += 1
        else:
            out.append(body[i])
            i += 1
    return "".join(out)


def _norm_math_units(m: re.Match[str]) -> str:
    u = m.group(1)
    if "^" in u:
        base, exp = u.split("^", 1)
        return "\\text{ " + base + "}^{" + exp + "}"
    return "\\text{ " + u + "}"


_ARTICLE_VOWEL_RE = re.compile(
    r"\b(A|a)\s+(\$?(?:8\d?|11|18)\b|(?:apple|oak|insect|amphibian|indigenous|animal|oscillating|early|isotonic|alkaline|acidic|aqueous|electrode|electron|atom|ion|enzyme|organelle|equation|isosceles|equilateral|obtuse|acute)\b)",
    re.IGNORECASE,
)
_UNIT_SINGULAR_MAP = {
    "minutes": "minute",
    "hours": "hour",
    "tins": "tin",
    "half-lives": "half-life",
    "units": "unit",
    "bags": "bag",
    "camps": "camp",
    "valence electrons": "valence electron",
}
_PLURAL_ONE_UNIT_RE = re.compile(
    r"(?<![.\d])(\$?1\$?(?:\\text\{\s*|\s+))(minutes|hours|tins|half-lives|units|bags|camps|valence electrons)\b"
)
_ORDINAL_TH_RE = re.compile(r"(?<!\d)(\d+)th\b")
_IMPERATIVE_START_RE = re.compile(r"^(?:Identify|Name|State|Classify|Calculate|Determine)\b")
_INTERROGATIVE_RE = re.compile(r"\b(?:which|what|how|why|when|where|who|will|does|do|is|are|can|could|would|should)\b", re.IGNORECASE)
_PART_OF_WHOLE_PCT_RE = re.compile(
    r"\b(?:probability|relative frequency|laying percentage|porosity|percentage of clay|percentage share|chance that)\b",
    re.IGNORECASE,
)
_GROWTH_OR_MARKUP_RE = re.compile(
    r"\b(?:increase|growth|markup|mark-up|profit|variance|overspend|appreciate|inflation)\b",
    re.IGNORECASE,
)


def _fix_article(m: re.Match[str]) -> str:
    art, nxt = m.group(1), m.group(2)
    rep = "An" if art == "A" else "an"
    return f"{rep} {nxt}"


def _fix_plural_one(m: re.Match[str]) -> str:
    lead, unit = m.group(1), m.group(2)
    return lead + _UNIT_SINGULAR_MAP.get(unit, unit)


def _fix_ordinal_th(m: re.Match[str]) -> str:
    n = int(m.group(1))
    if 11 <= (n % 100) <= 13:
        return m.group(0)
    suf = {1: "st", 2: "nd", 3: "rd"}.get(n % 10)
    return f"{n}{suf}" if suf else m.group(0)


def _clean_prose_span(text: str) -> str:
    text = re.sub(r"\b(g/cm|cm|dm|mm|km|m)\^([23])\b", lambda m: f"$\\text{{{m.group(1)}}}^{m.group(2)}$", text)
    text = re.sub(r"(\d)->(\d)", r"\1→\2", text)
    text = text.replace(" -> ", " → ")
    text = _ORDINAL_TH_RE.sub(_fix_ordinal_th, text)
    return text


def clean_math_and_text(text: str) -> str:
    """Clean double signs, raw e-notation, plain chem subscripts, and redundant whitespace."""
    s = str(text or "")
    if not s:
        return s

    # Circle/quadratic double-minus and zero-offset cleanup: (x - -4) -> (x + 4), (x - 0)^2 -> x^2
    s = re.sub(r"\(([xy])\s*-\s*-(\d+(?:\.\d+)?)\)", r"(\1 + \2)", s)
    s = re.sub(r"\(([xy])\s*-\s*0(?:\.0+)?\)\^2", r"\1^2", s)
    s = re.sub(r"\(([xy])\s*\+\s*0(?:\.0+)?\)\^2", r"\1^2", s)

    # Algebraic double signs with spaces (preserve things like 10^-3 or scientific notation)
    s = re.sub(r"(?<=\s)\+\s+-\s*(\d)", r"- \1", s)
    s = re.sub(r"(?<=\s)-\s+-\s*(\d)", r"+ \1", s)

    # Strip accidental f-string double braces in LaTeX commands (e.g. \hat{{B}}, t_{{1/2}}, R_{{\text{total}}})
    s = re.sub(r"(\\[A-Za-z]+|[_^])\{\{([^{}]+)\}\}", r"\1{\2}", s)
    s = re.sub(r"([_^])\{\{(\\[A-Za-z]+\{[^{}]+\})\}\}", r"\1{\2}", s)

    s = _format_sci_and_chem(s)

    # Per-span LaTeX normalization
    if s.count("$") >= 2 and s.count("$") % 2 == 0:
        parts = s.split("$")
        norm_parts: List[str] = []
        for idx, part in enumerate(parts):
            if idx % 2 == 1:
                part = re.sub(r"\^(\d{2,})", r"^{\1}", part)
                part = re.sub(r"(?<!\\)%", r"\\%", part)
                part = re.sub(r"\\text\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}", _fix_text_subscripts, part)
                part = re.sub(r"(?<![A-Za-z\\])R(?=\d)", r"\\text{R}", part)
                part = re.sub(r"(\\text\{[^{}]*)\\text\{R\}(\d)", r"\1R\2", part)
                part = re.sub(r"(\\text\{[A-Z][a-z]?(?:_\d+)?\})\^\{?([+-])1\}?", r"\1^{\2}", part)
                part = re.sub(r"(?<=\d)\s+(cm\^[23]|m|units)\b", _norm_math_units, part)
                part = part.replace(" -> ", " \\to ")
                part = part.strip()
            else:
                part = _clean_prose_span(part)
            norm_parts.append(part)
        s = "$".join(norm_parts)
    else:
        s = _clean_prose_span(s)

    s = _ARTICLE_VOWEL_RE.sub(_fix_article, s)
    s = _PLURAL_ONE_UNIT_RE.sub(_fix_plural_one, s)

    # Collapse multi-spaces inside each line (preserve intentional newlines)
    lines = [re.sub(r"[ \t]{2,}", " ", line).strip() for line in s.splitlines()]
    s = "\n".join(lines).strip()
    s = re.sub(r" +([.,;?!:])", r"\1", s)
    return s


def clean_prompt_text(text: str) -> str:
    """Strip internal debug tags, case numbers, and variant counters from prompts."""
    s = str(text or "").strip()
    if not s:
        return s

    # Iteratively strip stacked leading prefixes if present
    for _ in range(3):
        updated = _LEADING_DEBUG_PREFIX_RE.sub("", s, count=1).strip()
        if updated == s or not updated:
            break
        s = updated

    s = _INLINE_DEBUG_COUNTER_RE.sub("", s)
    # Strip stray prose Markdown bold **...** without touching algebraic multiplication.
    def _strip_prose_bold(m: re.Match) -> str:
        inner = m.group(1)
        if "**" not in inner and (" " in inner or (inner.isalpha() and len(inner) >= 3)):
            return inner
        return m.group(0)

    s = re.sub(r"\*\*([A-Za-z][^\n$+=^]{1,220}?[A-Za-z0-9).'])\*\*", _strip_prose_bold, s)
    s = clean_math_and_text(s)

    if s and s[0].islower():
        s = s[0].upper() + s[1:]
    if s.endswith("?") and _IMPERATIVE_START_RE.match(s) and not _INTERROGATIVE_RE.search(s):
        s = s[:-1] + "."
    return s


def strip_choice_note(
    text: str,
    *,
    is_wrong: bool = True,
    correct_is_bare: bool = False,
    force_strip_prose: bool = False,
) -> str:
    """Remove parenthetical hints, alternate forms, and status labels cleanly."""
    s = clean_math_and_text(str(text or "").strip())
    if not s:
        return s

    # Handle up to 2 trailing parentheticals if stacked
    for _ in range(2):
        m = _TRAILING_PAREN_RE.search(s)
        if not m:
            break
        prefix = s[: m.start()].strip()
        inner = m.group(1).strip()
        if _is_preserved_paren(prefix, inner):
            break

        should_strip = False
        if _SPOILER_OR_HINT_KW_RE.search(inner):
            should_strip = True
        elif is_bare_value(prefix) and re.search(r"[a-z]{3,}", inner):
            should_strip = True
        elif force_strip_prose and re.search(r"[a-zA-Z]{2,}", inner):
            should_strip = True

        if not should_strip:
            break
        s = prefix.rstrip(" ,;:-")
    return s


_ROOT_PAIR_RE = re.compile(
    r"^\$?\s*([a-z])\s*=\s*([-+]?\d+(?:\.\d+)?(?:/\d+)?)\s*(?:\\text\{\s*or\s*\}|\bor\b)\s*\1\s*=\s*([-+]?\d+(?:\.\d+)?(?:/\d+)?)\s*\$?$",
    re.IGNORECASE,
)
_REPEATED_BINOM_RE = re.compile(r"^\$?\(([^()]+)\)\(\1\)\$?$")


def _norm_sq_key(m: re.Match[str]) -> str:
    inner = re.sub(r"\s+", "", m.group(1).lower())
    return f"sq:({inner})^2"


def canonical_choice_key(text: str) -> str:
    """Normalize equivalent number/currency/root-set/algebra formatting for collision & dup detection."""
    s = str(text or "").strip().rstrip(".")
    s = s.replace("−", "-").replace("–", "-")
    rm = _ROOT_PAIR_RE.match(s)
    if rm:
        var, r1, r2 = rm.group(1).lower(), rm.group(2), rm.group(3)
        pair = sorted([r1, r2])
        return f"rootset:{var}={pair[0]},{pair[1]}"
    bm = _REPEATED_BINOM_RE.match(s)
    if bm:
        inner = re.sub(r"\s+", "", bm.group(1).lower())
        return f"sq:({inner})^2"
    if s.strip("$ ").lower() in ("ass", "ssa"):
        return "cong:ssa"
    if "\\text{" in s and "_" in s:
        chem = re.sub(r"\\text\{([^}]*)\}", r"\1", s)
        chem = chem.replace("$", "").replace("{", "").replace("}", "").replace(" ", "")
        return f"chem:{chem.lower()}"
    s = re.sub(r"^\$?\(([^()]+)\)\^2\$?$", _norm_sq_key, s)
    s = re.sub(r"\s*=\s*", "=", s)
    s = re.sub(r"(?<=\d)[\s,](?=\d{3}\b)", "", s)
    s = re.sub(r"\.(\d*?[1-9])0+\b", r".\1", s)
    s = re.sub(r"\.0+\b", "", s)
    s = re.sub(r"\s+", " ", s)
    return s.lower().strip()


def _format_like(val: float, use_commas: bool, decimals: int) -> str:
    if decimals > 0:
        return f"{val:,.{decimals}f}" if use_commas else f"{val:.{decimals}f}"
    rounded = int(round(val))
    return f"{rounded:,}" if use_commas else str(rounded)


_PROB_DECIMAL_Q_RE = re.compile(
    r"\b(?:probability|venn\s+diagram|addition\s+rule|mutually\s+exclusive|independent\s+events?|complement(?:ary)?\s+event)\b|P\s*\(",
    re.IGNORECASE,
)


def synthesize_fallback_distractors(
    correct_answer: str,
    existing_keys: Set[str],
    needed: int,
    rng: Optional[random.Random] = None,
    is_prob_decimal: bool = False,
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
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1), (2, -1), (-2, 1), (1, 1), (-1, -1)]:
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
    if is_prob_decimal:
        for delta in (-0.15, -0.10, -0.05, 0.05, 0.10, 0.15, -0.20, 0.20):
            candidates.append(base_val + delta)
        candidates.append(1.0 - base_val)
    if abs(base_val) < 1e-9:
        candidates.extend([1.0, 2.0, 4.0, 5.0, 8.0, 10.0, 12.0, 15.0] if not is_prob_decimal else [0.05, 0.10, 0.15, 0.20, 0.25, 0.50])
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

    added_num: List[str] = []
    for cand in candidates:
        cand_r = round(cand, decimals) if decimals > 0 else float(int(round(cand)))
        if base_val >= 0 and cand_r < 0:
            continue
        if is_pct and (cand_r < 0 or cand_r > 100):
            continue
        if is_prob_decimal and (cand_r < 0.0 or cand_r > 1.0):
            continue
        if abs(cand_r - base_val) < (10 ** (-decimals - 1) if decimals > 0 else 0.5):
            continue

        formatted = f"{prefix}{_format_like(cand_r, use_commas, decimals)}{suffix}"
        ck = canonical_choice_key(formatted)
        if ck not in existing_keys:
            existing_keys.add(ck)
            added_num.append(formatted)
            if len(added_num) >= needed:
                break

    return added_num


def sanitize_question(
    raw_q: Dict[str, Any], rng: Optional[random.Random] = None
) -> Dict[str, Any]:
    """Sanitize prompt text, explanation, correct_answer, and wrong_answers_pool."""
    q = dict(raw_q)
    if "question" in q:
        q["question"] = clean_prompt_text(str(q["question"]))
    if "explanation" in q and q["explanation"]:
        q["explanation"] = clean_math_and_text(str(q["explanation"]))

    orig_corr = str(q.get("correct_answer", "")).strip()
    raw_wrongs = q.get("wrong_answers_pool")

    # Enforce symmetry: if correct has a trailing note while wrongs mostly don't, strip it!
    wrongs_list = [str(w).strip() for w in raw_wrongs] if isinstance(raw_wrongs, list) else []
    wrongs_with_notes = sum(1 for w in wrongs_list if _has_strippable_trailing_note(w))
    corr_force_strip = _has_strippable_trailing_note(orig_corr) and (
        not wrongs_list or wrongs_with_notes < max(1, len(wrongs_list) // 2)
    )

    corr = strip_choice_note(
        orig_corr, is_wrong=False, correct_is_bare=False, force_strip_prose=corr_force_strip
    )
    q["correct_answer"] = corr

    if not isinstance(raw_wrongs, list):
        return q

    corr_bare = is_bare_value(corr)
    corr_has_note = _has_strippable_trailing_note(corr)
    corr_key = canonical_choice_key(corr)
    corr_is_dollar = corr.startswith("$") and corr.endswith("$") and corr.count("$") == 2
    corr_num_m = _NUMERIC_CHOICE_RE.match(corr) if corr_bare else None
    corr_dp = len(corr_num_m.group(2).split(".")[1]) if (corr_num_m and "." in corr_num_m.group(2)) else 0
    q_text = str(q.get("question", ""))
    part_of_whole_pct = bool(_PART_OF_WHOLE_PCT_RE.search(q_text) and not _GROWTH_OR_MARKUP_RE.search(q_text))
    is_prob_decimal = False
    if corr_num_m and "%" not in corr and corr_num_m.group(3).strip("$ .") == "" and _PROB_DECIMAL_Q_RE.search(q_text):
        try:
            cval = float(corr_num_m.group(2).replace(",", "").replace(" ", ""))
            if 0.0 <= cval <= 1.0:
                is_prob_decimal = True
        except ValueError:
            pass

    seen_keys: Set[str] = {corr_key} if corr_key else set()
    clean_wrongs: List[str] = []

    for w in wrongs_list:
        w_clean = strip_choice_note(
            w,
            is_wrong=True,
            correct_is_bare=corr_bare,
            force_strip_prose=(not corr_has_note and _has_strippable_trailing_note(w)),
        )
        if not w_clean:
            continue
        if corr_is_dollar and "$" not in w_clean and is_bare_value(w_clean):
            w_clean = f"${w_clean}$"
        if corr_dp > 0 and is_bare_value(w_clean):
            wm = _NUMERIC_CHOICE_RE.match(w_clean)
            if wm and "." not in wm.group(2):
                w_pre, w_num, w_suf = wm.groups()
                w_clean = f"{w_pre}{w_num}.{'0' * corr_dp}{w_suf}"
        if part_of_whole_pct:
            pm = _NUMERIC_CHOICE_RE.match(w_clean)
            if pm and "%" in pm.group(3):
                try:
                    pval = float(pm.group(2).replace(",", "").replace(" ", ""))
                    if pval < 0 or pval > 100:
                        continue
                except ValueError:
                    pass
        if is_prob_decimal:
            pm = _NUMERIC_CHOICE_RE.match(w_clean)
            if pm and "%" not in pm.group(3) and pm.group(3).strip("$ .") == "":
                try:
                    pval = float(pm.group(2).replace(",", "").replace(" ", ""))
                    if pval < 0.0 or pval > 1.0:
                        continue
                except ValueError:
                    pass
        wk = canonical_choice_key(w_clean)
        if not wk or wk in seen_keys:
            continue
        seen_keys.add(wk)
        clean_wrongs.append(w_clean)

    if len(clean_wrongs) < MIN_WRONGS:
        need = MIN_WRONGS - len(clean_wrongs)
        clean_wrongs.extend(
            synthesize_fallback_distractors(
                corr, seen_keys, need, rng=rng, is_prob_decimal=is_prob_decimal
            )
        )

    q["wrong_answers_pool"] = clean_wrongs[:MAX_WRONGS]
    return q


def sanitize_pool(
    questions: List[Dict[str, Any]], seed: int = 2026
) -> List[Dict[str, Any]]:
    """Sanitize every question in a generated pool deterministically."""
    rng = random.Random(seed)
    return [sanitize_question(q, rng=rng) for q in questions]
