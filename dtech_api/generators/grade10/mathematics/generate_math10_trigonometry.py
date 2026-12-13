import math
import os
import random
import sys
from fractions import Fraction

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import Math10BankBuilder, fmt_num, fmt_signed_const


def _fmt_frac(num: int, den: int) -> str:
    fr = Fraction(num, den)
    if fr.denominator == 1:
        return str(fr.numerator)
    if fr.numerator < 0:
        return f"-\\frac{{{abs(fr.numerator)}}}{{{fr.denominator}}}"
    return f"\\frac{{{fr.numerator}}}{{{fr.denominator}}}"


def generate_math10_trigonometry():
    random.seed(10201)
    b = Math10BankBuilder(
        "paper2_math10_trigonometry.json",
        "MATH10_P2_TRIG",
        "Trigonometry",
        "paper2",
    )

    # ==========================================================
    # 1. EASY (300): Right-Triangle SOHCAHTOA, Reciprocal Ratios, Trig Graph Amplitude & Range
    # ==========================================================
    # 1a. Pythagorean triples right-triangle SOHCAHTOA & reciprocal ratios (160)
    triples = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (9, 40, 41), (6, 8, 10), (9, 12, 15), (10, 24, 26)]
    easy_tri = 0
    for k_mult in [1, 2, 3]:
        for a, o, h in triples[:5]:
            for ratio_name, num_fn, den_fn, formula_txt in [
                ("\\sin\\theta", o, h, "\\frac{\\text{opp}}{\\text{hyp}}"),
                ("\\cos\\theta", a, h, "\\frac{\\text{adj}}{\\text{hyp}}"),
                ("\\tan\\theta", o, a, "\\frac{\\text{opp}}{\\text{adj}}"),
                ("\\csc\\theta", h, o, "\\frac{\\text{hyp}}{\\text{opp}}"),
                ("\\sec\\theta", h, a, "\\frac{\\text{hyp}}{\\text{adj}}"),
                ("\\cot\\theta", a, o, "\\frac{\\text{adj}}{\\text{opp}}"),
            ]:
                for angle_lbl in ["\\theta", "\\alpha", "\\beta"]:
                    if easy_tri >= 160 or b.done("easy"):
                        break
                    adj, opp, hyp = a * k_mult, o * k_mult, h * k_mult
                    r_sym = ratio_name.replace("\\theta", angle_lbl)
                    fr = Fraction(num_fn, den_fn)
                    q = (
                        f"In right-angled $\\triangle ABC$, relative to acute angle ${angle_lbl}$, "
                        f"the opposite side is ${opp}$, the adjacent side is ${adj}$, and the hypotenuse is ${hyp}$. "
                        f"Write down the value of ${r_sym}$ in simplest form."
                    )
                    corr = f"${_fmt_frac(fr.numerator, fr.denominator)}$"
                    cand_fr = [
                        Fraction(den_fn, num_fn),
                        Fraction(o, h),
                        Fraction(a, h),
                        Fraction(o, a),
                        Fraction(h, o),
                        Fraction(h, a),
                        Fraction(a, o),
                        Fraction(num_fn + 1, den_fn),
                    ]
                    wrongs = [f"${_fmt_frac(w.numerator, w.denominator)}$" for w in cand_fr if w != fr]
                    if b.add_q("easy", "Trigonometric Ratios", q, corr, wrongs,
                               f"${r_sym} = {formula_txt} = \\frac{{{num_fn * k_mult}}}{{{den_fn * k_mult}}} = {_fmt_frac(fr.numerator, fr.denominator)}$."):
                        easy_tri += 1

    # 1b. Grade 10 Trig Graphs: amplitude & range of y = a sin(x) + q or a cos(x) + q (remaining easy -> 300)
    easy_gr = 0
    for fn in ["sin", "cos"]:
        for amp in [1, 2, 3, 4, 5, 6]:
            for q_v in range(-5, 6):
                if b.done("easy"):
                    break
                if q_v == 0 and amp == 1:
                    continue
                amp_str = "" if amp == 1 else str(amp)
                eq = f"f(x) = {amp_str}\\{fn} x{fmt_signed_const(q_v)}"
                lo = q_v - amp
                hi = q_v + amp
                q = f"State the range of the trigonometric graph ${eq}$."
                corr = f"$[{lo}; {hi}]$"
                wrongs = [
                    f"$[{-amp}; {amp}]$",
                    f"$[{lo - 1}; {hi + 1}]$",
                    f"$[{-hi}; {-lo}]$" if (-hi != lo or -lo != hi) else f"$[{lo}; {hi + 2}]$",
                    f"$[{q_v}; {hi}]$",
                    f"$[{lo}; {q_v}]$",
                    f"$[-1; 1]$",
                    f"$[{lo - amp}; {hi}]$",
                ]
                diag = (
                    {"type": "trig_graph", "func": fn, "a": amp, "title": f"Graph of y = {amp_str}{fn}(x)"}
                    if easy_gr % 2 == 0 else None
                )
                if b.add_q("easy", "Trigonometric Graphs", q, corr, wrongs,
                           f"Base $\\{fn} x \\in [-1; 1]$ scales by ${amp}$ to $[-{amp}; {amp}]$ and shifts by ${q_v}$ to $[{lo}; {hi}]$.",
                           diagram=diag):
                    easy_gr += 1

    # ==========================================================
    # 2. MEDIUM (500): Special Angles, Basic Acute Trig Equations, Right Triangle Side/Angle Calc, CAST Quadrant
    # ==========================================================
    # 2a. Solving acute trig equations: a*sin(x) + c = d or tan/cos for x in [0; 90] (180)
    med_eqn = 0
    special_targets = [
        ("sin", 30, Fraction(1, 2), "\\frac{1}{2}"),
        ("cos", 60, Fraction(1, 2), "\\frac{1}{2}"),
        ("tan", 45, Fraction(1, 1), "1"),
    ]
    for fn, deg, frac_v, frac_tex in special_targets:
        for a in [2, 4, 6, 8, 10, 12]:
            for c_v in range(-10, 15):
                if med_eqn >= 180 or b.done("medium"):
                    break
                if c_v == 0:
                    continue
                rhs = Fraction(a) * frac_v + c_v
                if rhs.denominator != 1:
                    continue
                q = f"Solve for $\\theta$ without a calculator, where $0^\\circ \\le \\theta \\le 90^\\circ$: ${a}\\{fn}\\theta{fmt_signed_const(c_v)} = {rhs.numerator}$."
                corr = f"$\\theta = {deg}^\\circ$"
                wrongs = [f"$\\theta = {d_w}^\\circ$" for d_w in [0, 15, 30, 45, 60, 75, 90] if d_w != deg]
                if b.add_q("medium", "Trigonometric Equations", q, corr, wrongs,
                           f"Isolate $\\{fn}\\theta$: ${a}\\{fn}\\theta = {rhs.numerator - c_v} \\Rightarrow \\{fn}\\theta = {frac_tex} \\Rightarrow \\theta = {deg}^\\circ$."):
                    med_eqn += 1

    # Numeric decimal trig equations round to 1 decimal place (reach 180 easily)
    for fn_name, trig_fn, inv_fn in [
        ("sin", math.sin, math.asin),
        ("cos", math.cos, math.acos),
        ("tan", math.tan, math.atan),
    ]:
        for opp_or_adj in range(4, 15):
            for hyp_or_base in range(opp_or_adj + 2, opp_or_adj + 12):
                if med_eqn >= 180 or b.done("medium"):
                    break
                if fn_name in ("sin", "cos"):
                    ratio = opp_or_adj / hyp_or_base
                else:
                    ratio = opp_or_adj / hyp_or_base
                deg_ans = round(math.degrees(inv_fn(ratio)), 1)
                if deg_ans <= 5 or deg_ans >= 85:
                    continue
                q = (
                    f"Solve for acute angle $\\theta \\in (0^\\circ; 90^\\circ)$ correct to 1 decimal place: "
                    f"${hyp_or_base}\\{fn_name}\\theta = {opp_or_adj}$."
                )
                corr = f"${fmt_num(deg_ans, 1)}^\\circ$"
                comp = round(90.0 - deg_ans, 1)
                wrongs = [
                    f"${fmt_num(comp, 1)}^\\circ$",
                    f"${fmt_num(deg_ans + 1.5, 1)}^\\circ$",
                    f"${fmt_num(max(1.0, deg_ans - 1.5), 1)}^\\circ$",
                    f"${fmt_num(deg_ans + 5.0, 1)}^\\circ$",
                    f"${fmt_num(max(1.0, deg_ans - 5.0), 1)}^\\circ$",
                    f"${fmt_num(round(math.degrees(ratio), 1), 1)}^\\circ$" if round(math.degrees(ratio), 1) != deg_ans else f"${fmt_num(deg_ans + 10.0, 1)}^\\circ$",
                ]
                if b.add_q("medium", "Trigonometric Equations", q, corr, wrongs,
                           f"$\\{fn_name}\\theta = \\frac{{{opp_or_adj}}}{{{hyp_or_base}}} \\Rightarrow \\theta = {corr}$."):
                    med_eqn += 1

    # 2b. Special angle expressions (sin^2 60 + cos^2 30, etc.) & 2D elevation problems (160)
    med_2d = 0
    for angle_deg in [28, 32, 35, 38, 42, 48, 52, 55, 58, 62]:
        for dist_m in [15, 20, 25, 30, 35, 40, 50, 60, 75]:
            if med_2d >= 160 or b.done("medium"):
                break
            height_m = round(dist_m * math.tan(math.radians(angle_deg)), 2)
            q = (
                f"From a point ${dist_m}\\text{{ m}}$ horizontally away from the base of a vertical flagpole on level ground, "
                f"the angle of elevation to the top is ${angle_deg}^\\circ$. Calculate the height of the flagpole (to 2 decimal places)."
            )
            corr = f"${fmt_num(height_m)}\\text{{ m}}$"
            wrongs = [
                f"${fmt_num(round(dist_m / math.tan(math.radians(angle_deg)), 2))}\\text{{ m}}$",
                f"${fmt_num(round(dist_m * math.sin(math.radians(angle_deg)), 2))}\\text{{ m}}$",
                f"${fmt_num(round(dist_m * math.cos(math.radians(angle_deg)), 2))}\\text{{ m}}$",
                f"${fmt_num(round(height_m + 3.5, 2))}\\text{{ m}}$",
                f"${fmt_num(max(1.0, round(height_m - 3.5, 2)))}\\text{{ m}}$",
                f"${fmt_num(round(dist_m / math.cos(math.radians(angle_deg)), 2))}\\text{{ m}}$",
            ]
            if b.add_q("medium", "2D Angles of Elevation and Depression", q, corr, wrongs,
                       f"$\\tan {angle_deg}^\\circ = \\frac{{h}}{{{dist_m}}} \\Rightarrow h = {dist_m} \\tan {angle_deg}^\\circ \\approx {corr}$."):
                med_2d += 1

    # 2c. CAST Cartesian coordinates P(x; y) find r and trig ratio (remaining medium -> 500)
    cast_quads = [
        (3, 4, 5, "I"), (-3, 4, 5, "II"), (-3, -4, 5, "III"), (3, -4, 5, "IV"),
        (5, 12, 13, "I"), (-5, 12, 13, "II"), (-5, -12, 13, "III"), (5, -12, 13, "IV"),
        (8, 15, 17, "I"), (-8, 15, 17, "II"), (-8, -15, 17, "III"), (8, -15, 17, "IV"),
        (7, 24, 25, "I"), (-7, 24, 25, "II"), (-7, -24, 25, "III"), (7, -24, 25, "IV"),
    ]
    for scale in [1, 2]:
        for xb, yb, rb, quad in cast_quads:
            for ratio_key in ["sin", "cos", "tan", "sin_plus_cos", "r_val"]:
                if b.done("medium"):
                    break
                x, y, r = xb * scale, yb * scale, rb * scale
                if ratio_key == "sin":
                    fr = Fraction(y, r)
                    ask = "$\\sin\\theta$"
                elif ratio_key == "cos":
                    fr = Fraction(x, r)
                    ask = "$\\cos\\theta$"
                elif ratio_key == "tan":
                    fr = Fraction(y, x)
                    ask = "$\\tan\\theta$"
                elif ratio_key == "sin_plus_cos":
                    fr = Fraction(x + y, r)
                    ask = "$\\sin\\theta + \\cos\\theta$"
                else:
                    fr = Fraction(r, 1)
                    ask = "the radius $r = OP$"
                q = (
                    f"Point $P({x}; {y})$ lies in Quadrant {quad} on the Cartesian plane, and $\\theta$ is the angle "
                    f"measured anticlockwise from the positive $x$-axis to $OP$. Determine {ask}."
                )
                corr = f"${_fmt_frac(fr.numerator, fr.denominator)}$"
                cands = [
                    -fr,
                    Fraction(x, r),
                    Fraction(y, r),
                    Fraction(y, x),
                    Fraction(-x, r),
                    Fraction(-y, r),
                    Fraction(x - y, r),
                    Fraction(r, abs(x)),
                    fr + 1,
                ]
                wrongs = [f"${_fmt_frac(w.numerator, w.denominator)}$" for w in cands if w != fr]
                b.add_q("medium", "Trigonometric Ratios in Cartesian Plane", q, corr, wrongs,
                        f"$r = \\sqrt{{({x})^2 + ({y})^2}} = {r}$. Using $\\sin\\theta = \\frac{{y}}{{r}}$, $\\cos\\theta = \\frac{{x}}{{r}}$, $\\tan\\theta = \\frac{{y}}{{x}}$ gives {corr}.")

    # ==========================================================
    # 3. HARD (200): Multi-step CAST Problems & Special Angle Exact Evaluations
    # ==========================================================
    # 3a. CAST given a*cos(theta) + b = 0 and quadrant / sin condition -> evaluate P*sin(theta) + Q*tan(theta) (120)
    hard_cast = 0
    for x_p, y_p, r_p, q_cond, q_txt_cond in [
        (-3, 4, 5, "\\sin\\theta > 0", "II"),
        (-3, -4, 5, "\\sin\\theta < 0", "III"),
        (3, -4, 5, "\\sin\\theta < 0", "IV"),
        (-5, 12, 13, "\\tan\\theta < 0", "II"),
        (-5, -12, 13, "\\tan\\theta > 0", "III"),
        (5, -12, 13, "\\tan\\theta < 0", "IV"),
        (-8, 15, 17, "\\sin\\theta > 0", "II"),
        (-8, -15, 17, "180^\\circ < \\theta < 270^\\circ", "III"),
    ]:
        for m_sin in [1, 2, -1, 3]:
            for n_cos in [1, 2, -2, 3]:
                if hard_cast >= 120 or b.done("hard"):
                    break
                # Given k_given * cos(theta) = x_p * r_scale => cos(theta) = x_p / r_p
                val = Fraction(m_sin * y_p, r_p) + Fraction(n_cos * x_p, r_p)
                q = (
                    f"If ${r_p}\\cos\\theta = {x_p}$ and ${q_cond}$, calculate the value of "
                    f"${m_sin}\\sin\\theta {'+' if n_cos > 0 else '-'} {abs(n_cos)}\\cos\\theta$ without a calculator."
                )
                corr = f"${_fmt_frac(val.numerator, val.denominator)}$"
                w_cands = [
                    -val,
                    Fraction(-m_sin * y_p, r_p) + Fraction(n_cos * x_p, r_p),
                    Fraction(m_sin * y_p, r_p) - Fraction(n_cos * x_p, r_p),
                    val + Fraction(1, r_p),
                    val - Fraction(1, r_p),
                    val + 1,
                    val - 1,
                    Fraction(m_sin * y_p + n_cos * x_p, abs(x_p)),
                ]
                wrongs = [f"${_fmt_frac(w.numerator, w.denominator)}$" for w in w_cands if w != val]
                if b.add_q("hard", "CAST Diagram Synthesis", q, corr, wrongs,
                           f"In Quadrant {q_txt_cond}, $x = {x_p}$, $r = {r_p}$, so $y = {y_p}$ (via $x^2+y^2=r^2$). Substituting gives {corr}."):
                    hard_cast += 1

    # 3b. Trig graph equation determination from amplitude & max/min or 2D two-triangle elevation (remaining hard -> 200)
    for d_sep in [20, 25, 30, 35, 40, 50, 60]:
        for alpha in [25, 28, 30, 32, 35]:
            for beta in [45, 48, 50, 52, 55, 60]:
                if b.done("hard"):
                    break
                # Tower of height h: tan(alpha) = h / (d_sep + y), tan(beta) = h / y
                # => y * tan(beta) = (d_sep + y) * tan(alpha) => h = d_sep * tan(alpha)*tan(beta)/(tan(beta)-tan(alpha))
                ta = math.tan(math.radians(alpha))
                tb = math.tan(math.radians(beta))
                h_val = round(d_sep * ta * tb / (tb - ta), 1)
                q = (
                    f"From point $A$ on level ground, the angle of elevation to the top of a radio mast is ${alpha}^\\circ$. "
                    f"Walking ${d_sep}\\text{{ m}}$ directly towards the mast to point $B$, the angle of elevation increases to ${beta}^\\circ$. "
                    f"Calculate the height of the mast (to 1 decimal place)."
                )
                corr = f"${fmt_num(h_val, 1)}\\text{{ m}}$"
                wrongs = [
                    f"${fmt_num(round(d_sep * math.tan(math.radians(beta - alpha)), 1), 1)}\\text{{ m}}$",
                    f"${fmt_num(round(d_sep * ta, 1), 1)}\\text{{ m}}$",
                    f"${fmt_num(round(d_sep * tb, 1), 1)}\\text{{ m}}$",
                    f"${fmt_num(round(h_val + 4.2, 1), 1)}\\text{{ m}}$",
                    f"${fmt_num(max(1.0, round(h_val - 4.2, 1)), 1)}\\text{{ m}}$",
                    f"${fmt_num(round(h_val * 1.25, 1), 1)}\\text{{ m}}$",
                ]
                b.add_q("hard", "2D Two-Triangle Problems", q, corr, wrongs,
                        f"Let distance from $B$ to base be $y$. Then $h = y\\tan {beta}^\\circ = ({d_sep} + y)\\tan {alpha}^\\circ \\Rightarrow h \\approx {corr}$.")

    b.save()


if __name__ == "__main__":
    generate_math10_trigonometry()
