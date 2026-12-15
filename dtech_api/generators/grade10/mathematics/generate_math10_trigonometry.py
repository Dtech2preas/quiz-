"""Grade 10 Mathematics — Trigonometry (Paper 2, CAPS Terms 1, 2 & 3).

DBE scope: right-triangle SOHCAHTOA + reciprocals (csc, sec, cot), exact
special angles (0, 30, 45, 60, 90 deg), solving right triangles, Cartesian
plane (x; y) & CAST signs, acute trig equations in [0; 90], trig graphs
y = a sin x + q, y = a cos x + q, y = a tan x + q, and 2D elevation/depression.
EXCLUDED: Sine/Cosine/Area rules, reduction identities (180 +- theta),
sin^2 + cos^2 = 1 proofs, general solutions, double/compound angles, kx or (x-p).
"""

import math
import os
import sys
from fractions import Fraction

cur_dir = os.path.dirname(os.path.abspath(__file__))
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import (  # noqa: E402
    CP, K, PS, RP, Math10Bank, coord, fmt_fixed, fmt_frac, fmt_signed_const, m, memo, nonzero, numeric_wrongs, round_half_up,
)

bank = Math10Bank(
    "paper2_math10_trigonometry.json",
    "MATH10_P2_TRG",
    "Trigonometry",
    "paper2",
    term=1,
    default_seed=10201,
)

TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (6, 8, 10), (9, 12, 15), (10, 24, 26)]


# ===========================================================================
# EASY (300) — Knowledge & Routine Procedures
# ===========================================================================

@bank.archetype("easy", "Right-Triangle SOHCAHTOA Ratios", K, term=1, visual=True)
def e_sohcahtoa_ratio(rng):
    a, b, c = rng.choice(TRIPLES)
    scale = rng.randint(1, 3)
    opp, adj, hyp = a * scale, b * scale, c * scale
    if rng.choice([True, False]):
        opp, adj = adj, opp
    fn = rng.choice(["sin", "cos", "tan"])
    num, den = {"sin": (opp, hyp), "cos": (adj, hyp), "tan": (opp, adj)}[fn]
    f_ans = Fraction(num, den)
    ans = m(fmt_frac(f_ans.numerator, f_ans.denominator))
    cands = [
        Fraction(den, num),
        Fraction(opp, adj),
        Fraction(adj, opp),
        Fraction(opp, hyp),
        Fraction(adj, hyp),
        Fraction(num + 1, den),
        Fraction(num, den + 1),
    ]
    wrongs = [m(fmt_frac(x.numerator, x.denominator)) for x in cands if x != f_ans]
    simp_r = fmt_frac(f_ans.numerator, f_ans.denominator)
    ratio_step = f"\\frac{{{num}}}{{{den}}} = {simp_r}" if (num != f_ans.numerator or den != f_ans.denominator) else simp_r
    return {
        "q": (
            f"In right-angled $\\triangle ABC$ with $\\hat{{B}} = 90^\\circ$, $BC = {opp}$, $AB = {adj}$, and $AC = {hyp}$. "
            f"Write down the value of $\\{fn}\\, A$ in simplest fraction form."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Relative to angle $A$, opposite $= BC = {opp}$, adjacent $= AB = {adj}$, and hypotenuse $= AC = {hyp}$.",
            f"Apply $\\{fn}\\, A$: ${ratio_step}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "right_triangle_trig",
            "labels": ["A", "B", "C"],
            "opp": str(opp),
            "adj": str(adj),
            "hyp": str(hyp),
            "angle_label": "A",
            "angle_at": "A",
            "title": "Right Triangle ABC",
        },
    }


@bank.archetype("easy", "Exact Special Angles (30°, 45°, 60°)", K, term=1)
def e_special_angles(rng):
    items = [
        ("\\sin 30^\\circ", Fraction(1, 2), "\\frac{1}{2}"),
        ("\\cos 60^\\circ", Fraction(1, 2), "\\frac{1}{2}"),
        ("\\tan 45^\\circ", Fraction(1, 1), "1"),
        ("\\sin 90^\\circ", Fraction(1, 1), "1"),
        ("\\cos 0^\\circ", Fraction(1, 1), "1"),
        ("\\sin 60^\\circ", None, "\\frac{\\sqrt{3}}{2}"),
        ("\\cos 30^\\circ", None, "\\frac{\\sqrt{3}}{2}"),
        ("\\sin 45^\\circ", None, "\\frac{\\sqrt{2}}{2}"),
        ("\\cos 45^\\circ", None, "\\frac{\\sqrt{2}}{2}"),
        ("\\tan 60^\\circ", None, "\\sqrt{3}"),
        ("\\tan 30^\\circ", None, "\\frac{1}{\\sqrt{3}}"),
    ]
    expr1, frac1, tex1 = rng.choice(items)
    k = rng.randint(2, 6)
    if frac1 is not None:
        val = k * frac1
        ans = m(fmt_frac(val.numerator, val.denominator))
        s3 = f"{k // 2}\\sqrt{{3}}" if k % 2 == 0 else f"\\frac{{{k}\\sqrt{{3}}}}{{2}}"
        if k == 2:
            s3 = "\\sqrt{3}"
        s2 = f"{k // 2}\\sqrt{{2}}" if k % 2 == 0 else f"\\frac{{{k}\\sqrt{{2}}}}{{2}}"
        if k == 2:
            s2 = "\\sqrt{2}"
        wrongs = [
            m(fmt_frac((val + 1).numerator, (val + 1).denominator)),
            m(fmt_frac((val + Fraction(1, 2)).numerator, (val + Fraction(1, 2)).denominator)),
            m(f"{k}\\sqrt{{3}}"),
            m(s3),
            m(s2),
            m("0"),
            m(str(k + 2)),
        ]
        return {
            "q": f"Evaluate without using a calculator: {m(f'{k}{expr1}')}.",
            "a": ans,
            "wrongs": wrongs,
            "memo": memo(
                f"Recall the special angle value: ${expr1} = {tex1}$.",
                f"Multiply by ${k}$: ${k} \\times {tex1} = {fmt_frac(val.numerator, val.denominator)}$.",
                answer=ans,
            ),
        }
    s3 = f"{k // 2}\\sqrt{{3}}" if k % 2 == 0 else f"\\frac{{{k}\\sqrt{{3}}}}{{2}}"
    if k == 2:
        s3 = "\\sqrt{3}"
    s2 = f"{k // 2}\\sqrt{{2}}" if k % 2 == 0 else f"\\frac{{{k}\\sqrt{{2}}}}{{2}}"
    if k == 2:
        s2 = "\\sqrt{2}"
    r3 = f"{k // 3}\\sqrt{{3}}" if k % 3 == 0 else f"\\frac{{{k}}}{{\\sqrt{{3}}}}"
    if k == 3:
        r3 = "\\sqrt{3}"
    if tex1 == "\\sqrt{3}":
        ans = m(f"{k}\\sqrt{{3}}")
    elif tex1 == "\\frac{1}{\\sqrt{3}}":
        ans = m(r3)
    elif tex1 == "\\frac{\\sqrt{3}}{2}":
        ans = m(s3)
    elif tex1 == "\\frac{\\sqrt{2}}{2}":
        ans = m(s2)
    else:
        ans = m(tex1.replace("\\frac{", f"\\frac{{{k}"))
    wrongs = [
        m(str(k)),
        m(fmt_frac(k, 2)),
        m(s2),
        m(s3),
        m(f"{k}\\sqrt{{3}}"),
        m(f"{k}\\sqrt{{2}}"),
        m(r3),
        m(f"\\frac{{{k + 1}}}{{\\sqrt{{3}}}}"),
    ]
    wrongs = [w for w in dict.fromkeys(wrongs) if w != ans]
    return {
        "q": f"Evaluate without using a calculator: {m(f'{k}{expr1}')}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Recall the special angle value: ${expr1} = {tex1}$.",
            f"Multiply by ${k}$ to obtain ${ans.strip('$')}$.",
            answer=ans,
        ),
    }


@bank.archetype("easy", "Reciprocal Ratios (cosec, sec, cot)", K, term=1)
def e_reciprocal_ratios(rng):
    a, b, c = rng.choice(TRIPLES[:5])
    opp, adj, hyp = a, b, c
    fn = rng.choice(["\\csc", "\\sec", "\\cot"])
    num, den = {"\\csc": (hyp, opp), "\\sec": (hyp, adj), "\\cot": (adj, opp)}[fn]
    f_ans = Fraction(num, den)
    ans = m(fmt_frac(f_ans.numerator, f_ans.denominator))
    cands = [
        Fraction(den, num),
        Fraction(opp, hyp),
        Fraction(adj, hyp),
        Fraction(opp, adj),
        Fraction(num + 1, den),
        Fraction(num, den + 1),
    ]
    wrongs = [m(fmt_frac(x.numerator, x.denominator)) for x in cands if x != f_ans]
    simp_r = fmt_frac(f_ans.numerator, f_ans.denominator)
    ratio_step = f"\\frac{{{num}}}{{{den}}} = {simp_r}" if (num != f_ans.numerator or den != f_ans.denominator) else simp_r
    return {
        "q": (
            f"In right-angled $\\triangle ABC$ with $\\hat{{B}} = 90^\\circ$, $BC = {opp}$, $AB = {adj}$, and $AC = {hyp}$. "
            f"Determine ${fn}\\, A$ in simplest fraction form."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Use the reciprocal definitions ($\\csc = \\frac{{\\text{{hyp}}}}{{\\text{{opp}}}}$, $\\sec = \\frac{{\\text{{hyp}}}}{{\\text{{adj}}}}$, $\\cot = \\frac{{\\text{{adj}}}}{{\\text{{opp}}}}$).",
            f"Substitute the sides: ${fn}\\, A = {ratio_step}$.",
            answer=ans,
        ),
    }


@bank.archetype("easy", "Acute Trigonometric Equation", RP, term=1)
def e_acute_trig_eq(rng):
    fn = rng.choice(["sin", "cos", "tan"])
    k = rng.randint(2, 6)
    ang = rng.randint(18, 72)
    rhs = round(k * {"sin": math.sin, "cos": math.cos, "tan": math.tan}[fn](math.radians(ang)), 3)
    # Recompute exact angle from rounded rhs
    val = rhs / k
    if fn == "sin" and not (0 < val < 1):
        return None
    if fn == "cos" and not (0 < val < 1):
        return None
    theta = round(math.degrees({"sin": math.asin, "cos": math.acos, "tan": math.atan}[fn](val)), 2)
    ans = m(f"{fmt_fixed(theta, 2)}^\\circ")
    wrongs = numeric_wrongs(theta, lambda v: m(f"{fmt_fixed(v, 2)}^\\circ"), extra=[90 - theta, theta + 5, max(1, theta - 5)], positive_only=True)
    eq_str = f"{k}\\{fn}\\,\\theta = {rhs:.3f}"
    return {
        "q": (
            f"Solve for $\\theta$ where $\\theta \\in [0^\\circ; 90^\\circ]$: "
            f"{m(eq_str)}, correct to TWO decimal places."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Isolate $\\{fn}\\,\\theta$: $\\{fn}\\,\\theta = \\frac{{{rhs:.3f}}}{{{k}}} = {val:.4f}$.",
            f"Apply the inverse function on your calculator: $\\theta = {fmt_fixed(theta, 2)}^\\circ$.",
            answer=ans,
        ),
    }


# ===========================================================================
# MEDIUM (500) — Routine & Complex Procedures
# ===========================================================================

@bank.archetype("medium", "Solve Right Triangle for Unknown Side", RP, term=1, visual=True)
def m_solve_right_triangle_side(rng):
    ang = rng.randint(22, 68)
    given_side = rng.randint(8, 35)
    find_what = rng.choice(["opp_from_hyp", "opp_from_adj", "hyp_from_opp"])
    rad = math.radians(ang)
    if find_what == "opp_from_hyp":
        val = round(given_side * math.sin(rad), 2)
        q_txt = f"In right-angled $\\triangle ABC$ with $\\hat{{B}} = 90^\\circ$, $\\hat{{A}} = {ang}^\\circ$ and hypotenuse $AC = {given_side}\\text{{ cm}}$. Calculate $BC$, correct to TWO decimal places."
        step1 = f"Use $\\sin {ang}^\\circ = \\frac{{BC}}{{{given_side}}}$."
        diag = {"type": "right_triangle_trig", "labels": ["A", "B", "C"], "opp": "x", "adj": "", "hyp": f"{given_side} cm", "angle_label": f"{ang}°", "angle_at": "A", "title": "Find BC (x)"}
    elif find_what == "opp_from_adj":
        val = round(given_side * math.tan(rad), 2)
        q_txt = f"In right-angled $\\triangle ABC$ with $\\hat{{B}} = 90^\\circ$, $\\hat{{A}} = {ang}^\\circ$ and $AB = {given_side}\\text{{ cm}}$. Calculate $BC$, correct to TWO decimal places."
        step1 = f"Use $\\tan {ang}^\\circ = \\frac{{BC}}{{{given_side}}}$."
        diag = {"type": "right_triangle_trig", "labels": ["A", "B", "C"], "opp": "x", "adj": f"{given_side} cm", "hyp": "", "angle_label": f"{ang}°", "angle_at": "A", "title": "Find BC (x)"}
    else:
        val = round(given_side / math.sin(rad), 2)
        q_txt = f"In right-angled $\\triangle ABC$ with $\\hat{{B}} = 90^\\circ$, $\\hat{{A}} = {ang}^\\circ$ and $BC = {given_side}\\text{{ cm}}$. Calculate $AC$, correct to TWO decimal places."
        step1 = f"Use $\\sin {ang}^\\circ = \\frac{{{given_side}}}{{AC}}$, so $AC = \\frac{{{given_side}}}{{\\sin {ang}^\\circ}}$."
        diag = {"type": "right_triangle_trig", "labels": ["A", "B", "C"], "opp": f"{given_side} cm", "adj": "", "hyp": "x", "angle_label": f"{ang}°", "angle_at": "A", "title": "Find AC (x)"}
    ans = f"{fmt_fixed(val, 2)} cm"
    wrongs = numeric_wrongs(val, lambda v: f"{fmt_fixed(v, 2)} cm", extra=[round(given_side * math.cos(rad), 2), round(given_side / math.cos(rad), 2), round(val + 2, 2)], positive_only=True)
    return {
        "q": q_txt,
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(step1, f"Evaluate on your calculator to obtain {ans}.", answer=ans),
        "diagram": diag,
    }


@bank.archetype("medium", "Cartesian Plane (x; y) & Pythagoras", CP, term=1)
def m_cartesian_trig(rng):
    a, b, c = rng.choice(TRIPLES[:4])
    quad = rng.choice([2, 3, 4])
    if quad == 2:
        x, y = -a, b
        q_desc = "Quadrant II ($90^\\circ < \\theta < 180^\\circ$)"
    elif quad == 3:
        x, y = -a, -b
        q_desc = "Quadrant III ($180^\\circ < \\theta < 270^\\circ$)"
    else:
        x, y = a, -b
        q_desc = "Quadrant IV ($270^\\circ < \\theta < 360^\\circ$)"
    r = c
    ask = rng.choice(["sin", "cos", "tan"])
    num, den = {"sin": (y, r), "cos": (x, r), "tan": (y, x)}[ask]
    f_ans = Fraction(num, den)
    ans = m(fmt_frac(f_ans.numerator, f_ans.denominator))
    cands = [-f_ans, Fraction(x, r), Fraction(y, r), Fraction(y, x), Fraction(r, abs(x)), f_ans + Fraction(1, r), f_ans - Fraction(1, r)]
    wrongs = [m(fmt_frac(v.numerator, v.denominator)) for v in cands if v != f_ans]
    return {
        "q": (
            f"The terminal arm of angle $\\theta$ in standard position passes through $P{coord(x, y)}$ in {q_desc}. "
            f"Determine the exact value of $\\{ask}\\,\\theta$ without using a calculator."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Find $r = \\sqrt{{x^2 + y^2}} = \\sqrt{{({x})^2 + ({y})^2}} = {r}$.",
            f"Use $\\sin\\theta = \\frac{{y}}{{r}}$, $\\cos\\theta = \\frac{{x}}{{r}}$, $\\tan\\theta = \\frac{{y}}{{x}}$: $\\{ask}\\,\\theta = {fmt_frac(f_ans.numerator, f_ans.denominator)}$.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "Trigonometric Graphs (Amplitude & Range)", RP, term=2, visual=True)
def m_trig_graph_range(rng):
    fn = rng.choice(["sin", "cos"])
    a = nonzero(rng, -5, 5)
    q = nonzero(rng, -6, 6)
    lo = q - abs(a)
    hi = q + abs(a)
    ans = m(f"[{lo}; {hi}]")
    wrongs = [
        m(f"[{-abs(a)}; {abs(a)}]"),
        m(f"[{lo - 1}; {hi}]"),
        m(f"[{lo}; {hi + 1}]"),
        m(f"[{-hi}; {-lo}]"),
        m(f"[{q - 1}; {q + 1}]"),
        m(f"[{lo}; {abs(a)}]"),
    ]
    lead = f"\\{fn}\\, x" if a == 1 else (f"-\\{fn}\\, x" if a == -1 else f"{a}\\{fn}\\, x")
    eq = f"y = {lead}{fmt_signed_const(q)}"
    return {
        "q": f"Determine the range of the trigonometric function {m(eq)} for $x \\in [0^\\circ; 360^\\circ]$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Since $-1 \\le \\{fn}\\, x \\le 1$, the amplitude is $|{a}| = {abs(a)}$ and the vertical shift is $q = {q}$.",
            f"Minimum $= {q} - {abs(a)} = {lo}$ and maximum $= {q} + {abs(a)} = {hi}$, giving range $[{lo}; {hi}]$.",
            answer=ans,
        ),
        "diagram": {
            "type": "trig_graph",
            "func": fn,
            "a": a,
            "k": 1,
            "title": f"y = {'' if a == 1 else ('-' if a == -1 else a)}{fn}(x) {'+' if q > 0 else '-'} {abs(q)}",
        },
    }


@bank.archetype("medium", "Non-Calculator Special-Angle Expression", CP, term=1)
def m_special_angle_expr(rng):
    # (k1 * sin 30 + k2 * cos 60) * tan 45 or sin^0 etc (no sin^2!)
    k1 = rng.randint(2, 9)
    k2 = rng.randint(2, 9)
    op = rng.choice(["+", "-"])
    c1, c2 = rng.choice([("\\sin 30^\\circ", "\\cos 60^\\circ"), ("\\cos 60^\\circ", "\\tan 45^\\circ"), ("\\sin 30^\\circ", "\\sin 90^\\circ")])
    v1 = Fraction(1, 2)
    v2 = Fraction(1, 2) if c2 == "\\cos 60^\\circ" else Fraction(1, 1)
    res = k1 * v1 + k2 * v2 if op == "+" else k1 * v1 - k2 * v2
    ans = m(fmt_frac(res.numerator, res.denominator))
    cands = [res + 1, res - 1, res + Fraction(1, 2), res - Fraction(1, 2), Fraction(k1 + k2, 2), Fraction(k1 - k2, 2), res * 2]
    wrongs = [m(fmt_frac(c.numerator, c.denominator)) for c in cands if c != res]
    expr = f"{k1}{c1} {op} {k2}{c2}"
    return {
        "q": f"Simplify without using a calculator: {m(expr)}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Substitute special angle values: ${c1} = {fmt_frac(v1.numerator, v1.denominator)}$ and ${c2} = {fmt_frac(v2.numerator, v2.denominator)}$.",
            f"Evaluate: ${k1}\\left({fmt_frac(v1.numerator, v1.denominator)}\\right) {op} {k2}\\left({fmt_frac(v2.numerator, v2.denominator)}\\right) = {fmt_frac(res.numerator, res.denominator)}$.",
            answer=ans,
        ),
    }


# ===========================================================================
# HARD (200) — Complex Procedures & Problem-Solving
# ===========================================================================

@bank.archetype("hard", "CAST Quadrant Synthesis (Given Ratio & Quadrant)", CP, term=1)
def h_cast_synthesis(rng):
    a, b, c = rng.choice(TRIPLES[:4])
    # Given k * tan(theta) = +/- a/b and cos(theta) < 0 -> Quadrant II or III
    # Let's give sin(theta) = a/c and 90 < theta < 180 (Q2) or cos(theta) = -b/c and 180 < theta < 270 (Q3)
    quad = rng.choice([2, 3, 4])
    if quad == 2:
        x, y, r = -b, a, c
        cond = f"\\sin\\theta = {fmt_frac(a, c)} \\text{{ and }} 90^\\circ < \\theta < 180^\\circ"
    elif quad == 3:
        x, y, r = -b, -a, c
        cond = f"\\tan\\theta = {fmt_frac(a, b)} \\text{{ and }} \\sin\\theta < 0"
    else:
        x, y, r = b, -a, c
        cond = f"\\cos\\theta = {fmt_frac(b, c)} \\text{{ and }} \\tan\\theta < 0"
    # Ask for m1 * cos(theta) + m2 * sin(theta)
    m1 = rng.randint(1, 3)
    m2 = rng.randint(1, 3)
    val = m1 * Fraction(x, r) + m2 * Fraction(y, r)
    ans = m(fmt_frac(val.numerator, val.denominator))
    cands = [
        -val,
        m1 * Fraction(abs(x), r) + m2 * Fraction(abs(y), r),
        m1 * Fraction(y, r) + m2 * Fraction(x, r),
        val + Fraction(1, r),
        val - Fraction(1, r),
        val + 1,
        val - 1,
    ]
    wrongs = [m(fmt_frac(v.numerator, v.denominator)) for v in cands if v != val]
    c1_s = "" if m1 == 1 else str(m1)
    c2_s = "" if m2 == 1 else str(m2)
    expr_str = f"{c1_s}\\cos\\theta + {c2_s}\\sin\\theta"
    return {
        "q": (
            f"If {m(cond)}, determine the exact value of {m(expr_str)} "
            f"without using a calculator."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"From the given condition, $\\theta$ lies in Quadrant {quad}, giving $x = {x}$, $y = {y}$, and $r = {r}$.",
            f"Substitute $\\cos\\theta = {fmt_frac(x, r)}$ and $\\sin\\theta = {fmt_frac(y, r)}$ into the expression.",
            f"Evaluate to get ${fmt_frac(val.numerator, val.denominator)}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "2D Angle of Elevation / Depression", PS, term=3, visual=True)
def h_elevation_2d(rng):
    dist = rng.randrange(20, 120, 5)
    ang = rng.randint(24, 64)
    eye = rng.choice([0, 1.5, 1.6, 1.7])
    h = round(eye + dist * math.tan(math.radians(ang)), 2)
    ans = f"{fmt_fixed(h, 2)} m"
    cands = [
        round(eye + dist / math.tan(math.radians(ang)), 2),
        round(eye + dist * math.sin(math.radians(ang)), 2),
        round(eye + dist * math.cos(math.radians(ang)), 2),
        round(h + 5, 2),
        round(max(1.0, h - 5), 2),
    ]
    wrongs = numeric_wrongs(h, lambda v: f"{fmt_fixed(v, 2)} m", extra=cands, positive_only=True)
    eye_txt = f" from a point ${eye:.1f}\\text{{ m}}$ above the ground" if eye > 0 else " from ground level"
    return {
        "q": (
            f"A surveyor standing ${dist}\\text{{ m}}$ from the base of a vertical cellphone tower measures the angle of elevation "
            f"to the top of the tower as ${ang}^\\circ${eye_txt}. Calculate the height of the tower, correct to TWO decimal places."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"In the right-angled triangle, $\\tan {ang}^\\circ = \\frac{{h_{{\\text{{above}}}}}}{{{dist}}}$, so $h_{{\\text{{above}}}} = {dist} \\tan {ang}^\\circ$.",
            f"{'Add eye height ' + str(eye) + ' m: ' if eye > 0 else ''}Total height $= {ans}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "right_triangle_trig",
            "labels": ["S", "B", "T"],
            "opp": "h",
            "adj": f"{dist} m",
            "hyp": "",
            "angle_label": f"{ang}°",
            "angle_at": "A",
            "title": "Angle of Elevation",
        },
    }


@bank.archetype("hard", "Two-Triangle 2D Height Problem", PS, term=3)
def h_two_triangle_2d(rng):
    # Right triangle ABC (B=90) with D on AB: angle at A = a1, angle at D = a2, BC = h -> find AD
    h = rng.randrange(20, 60, 5)
    a1 = rng.randint(22, 38)
    a2 = rng.randint(a1 + 12, 68)
    ab = h / math.tan(math.radians(a1))
    db = h / math.tan(math.radians(a2))
    ad = round_half_up(ab - db, 2)
    ans = f"{fmt_fixed(ad, 2)} m"
    cands = [
        round_half_up(ab + db, 2),
        round_half_up(ab, 2),
        round_half_up(db, 2),
        round_half_up(ad + 4, 2),
        round_half_up(max(1.0, ad - 4), 2),
    ]
    wrongs = numeric_wrongs(ad, lambda v: f"{fmt_fixed(v, 2)} m", extra=cands, positive_only=True)
    return {
        "q": (
            f"From the top $C$ of a vertical cliff $BC$ of height ${h}\\text{{ m}}$, the angles of depression to two boats $A$ and $D$ "
            f"in the same horizontal line as the base $B$ are ${a1}^\\circ$ and ${a2}^\\circ$ respectively. "
            f"Calculate the distance $AD$ between the boats, correct to TWO decimal places."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"In $\\triangle ABC$, $AB = \\frac{{{h}}}{{\\tan {a1}^\\circ}} = {ab:.4f}\\text{{ m}}$.",
            f"In $\\triangle DBC$, $DB = \\frac{{{h}}}{{\\tan {a2}^\\circ}} = {db:.4f}\\text{{ m}}$.",
            f"Subtract (retaining full precision): $AD = AB - DB = {ab - db:.4f}\\text{{ m}} \\approx {ans}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Trig Graph Parameter Identification a and q", CP, term=2, visual=True)
def h_trig_graph_params(rng):
    fn = rng.choice(["sin", "cos"])
    a = nonzero(rng, -4, 4)
    q = nonzero(rng, -5, 5)
    y_max = q + abs(a)
    y_min = q - abs(a)
    y0 = q if fn == "sin" else a + q
    lead = f"\\{fn}\\, x" if a == 1 else (f"-\\{fn}\\, x" if a == -1 else f"{a}\\{fn}\\, x")
    ans = m(f"y = {lead}{fmt_signed_const(q)}")
    wrongs = [
        m(f"y = {'' if -a == 1 else ('-' if -a == -1 else -a)}\\{fn}\\, x{fmt_signed_const(q)}"),
        m(f"y = {lead}{fmt_signed_const(-q)}"),
        m(f"y = {abs(a) + 1}\\{fn}\\, x{fmt_signed_const(q)}"),
        m(f"y = {lead}{fmt_signed_const(q + 1)}"),
        m(f"y = {lead}{fmt_signed_const(q - 1)}"),
        m(f"y = {y_max}\\{fn}\\, x{fmt_signed_const(y_min)}"),
    ]
    y90 = a + q if fn == "sin" else q
    extra_pt = f"and passes through $(0^\\circ; {y0})$ and $(90^\\circ; {y90})$"
    return {
        "q": (
            f"A trigonometric graph of the form $y = a\\{fn}\\, x + q$ has a maximum value of ${y_max}$, "
            f"a minimum value of ${y_min}$, {extra_pt}. Determine the equation of the graph."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Find $q = \\frac{{\\text{{max}} + \\text{{min}}}}{{2}} = \\frac{{{y_max} + ({y_min})}}{{2}} = {q}$ and $|a| = \\frac{{{y_max} - ({y_min})}}{{2}} = {abs(a)}$.",
            f"Check the sign of $a$ using the given points to obtain ${ans.strip('$')}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "trig_graph",
            "func": fn,
            "a": a,
            "q": q,
            "k": 1,
            "title": "y = a·trig(x) + q",
        },
    }


if __name__ == "__main__":
    bank.save()
