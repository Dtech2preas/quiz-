import json
import math
import os
import random

from _math_common import (
    fmt_frac,
    get_target_counts,
    make_adder,
    numeric_distractors,
    run_balanced_builders,
    unique_distractors,
)


def generate_math_trigonometry():
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen_texts = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen_texts, counts, targets, "Trigonometry", "Paper 2")
    rng = random.Random(random.getrandbits(64))

    # ---------------- EASY ----------------
    def easy_reduction(r):
        var = r.choice(["\\theta", "\\alpha", "\\beta", "x"])
        forms = [
            (f"\\sin(180^\\circ - {var})", f"\\sin {var}", [f"-\\sin {var}", f"\\cos {var}", f"-\\cos {var}", f"\\tan {var}"]),
            (f"\\cos(180^\\circ - {var})", f"-\\cos {var}", [f"\\cos {var}", f"\\sin {var}", f"-\\sin {var}", f"-\\tan {var}"]),
            (f"\\sin(180^\\circ + {var})", f"-\\sin {var}", [f"\\sin {var}", f"\\cos {var}", f"-\\cos {var}", f"\\tan {var}"]),
            (f"\\cos(360^\\circ - {var})", f"\\cos {var}", [f"-\\cos {var}", f"\\sin {var}", f"-\\sin {var}", f"\\tan {var}"]),
            (f"\\tan(180^\\circ - {var})", f"-\\tan {var}", [f"\\tan {var}", f"\\sin {var}", f"-\\cos {var}", f"\\frac{{1}}{{\\tan {var}}}"]),
            (f"\\sin(90^\\circ - {var})", f"\\cos {var}", [f"-\\cos {var}", f"\\sin {var}", f"-\\sin {var}", f"\\tan {var}"]),
            (f"\\cos(90^\\circ + {var})", f"-\\sin {var}", [f"\\sin {var}", f"\\cos {var}", f"-\\cos {var}", f"\\tan {var}"]),
            (f"\\sin(-{var})", f"-\\sin {var}", [f"\\sin {var}", f"\\cos {var}", f"-\\cos {var}", f"\\tan {var}"]),
            (f"\\cos(-{var})", f"\\cos {var}", [f"-\\cos {var}", f"\\sin {var}", f"-\\sin {var}", f"-\\tan {var}"]),
        ]
        if r.random() < 0.55:
            expr, simp, wrongs = r.choice(forms)
            k = r.randint(2, 12)
            fmt_term = lambda s: f"-{k}{s[1:]}" if s.startswith("-") else f"{k}{s}"
            ans = f"${fmt_term(simp)}$"
            full_wrongs = [f"${fmt_term(w)}$" for w in wrongs] + [f"${fmt_term('-' + simp if not simp.startswith('-') else simp[1:])}$", f"${simp}$"]
            return add_q(
                "easy", "Reduction Formulas",
                f"Simplify to a single term: ${k}{expr}$",
                ans, unique_distractors(ans, full_wrongs),
                f"Applying the quadrant reduction rule gives {ans}.",
                "Knowledge",
            )
        # Quotient / product reduction -> constant integer!
        k = r.randint(2, 9)
        quot_cases = [
            (f"\\frac{{{k}\\sin(180^\\circ - {var})\\cos(360^\\circ - {var})}}{{\\sin(-{var})\\cos(180^\\circ - {var})}}", k),
            (f"\\frac{{{k}\\cos(90^\\circ - {var})\\tan(180^\\circ + {var})}}{{\\sin(180^\\circ + {var})\\tan({var})}}", -k),
            (f"\\frac{{{k}\\sin^2(180^\\circ + {var}) + {k}\\cos^2(360^\\circ - {var})}}{{\\cos(360^\\circ - {var})\\sec_none}}" if False else f"{k}\\sin^2(180^\\circ - {var}) + {k}\\cos^2(360^\\circ - {var})", k),
            (f"\\frac{{{k}\\sin(360^\\circ - {var})}}{{\\cos(90^\\circ + {var})}}", k),
        ]
        expr, val = r.choice(quot_cases)
        ans, wrongs = numeric_distractors(val, decimals=0)
        return add_q(
            "easy", "Reduction Formulas",
            f"Simplify completely: ${expr}$",
            ans, wrongs,
            f"Reducing each factor to acute ratios and simplifying yields ${val}$.",
            "Routine Procedures",
        )

    def easy_special_angles(r):
        # Clean rational combinations of special angles -> exact decimal/integer or fraction
        sin_rat = [(30, 0.5), (150, 0.5), (210, -0.5), (330, -0.5), (90, 1.0), (270, -1.0)]
        cos_rat = [(60, 0.5), (120, -0.5), (240, -0.5), (300, 0.5), (0, 1.0), (180, -1.0)]
        a = r.choice([2, 4, 6, 8, 10])
        b = r.choice([2, 4, 6, 8, 10])
        ang1, v1 = r.choice(sin_rat)
        ang2, v2 = r.choice(cos_rat)
        op_add = r.random() < 0.5
        val = int(round(a * v1 + (b * v2 if op_add else -b * v2)))
        ans, wrongs = numeric_distractors(val, decimals=0)
        op_s = "+" if op_add else "-"
        return add_q(
            "easy", "Special Angles",
            f"Evaluate without a calculator: ${a}\\sin {ang1}^\\circ {op_s} {b}\\cos {ang2}^\\circ$",
            ans, wrongs,
            f"${a}({v1}) {op_s} {b}({v2}) = {val}$.",
            "Knowledge",
        )

    def easy_trig_graph_props(r):
        func = r.choice(["sin", "cos"])
        amp = r.choice([-6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7])
        k = r.choice([1, 2, 3, 4, 6])
        q_shift = r.randint(-5, 5)
        if r.random() < 0.5:
            per = 360 // k
            ans, wrongs = numeric_distractors(per, decimals=0, unit="°", allow_negative=False)
            q_tail = f" {'+' if q_shift > 0 else '-'} {abs(q_shift)}" if q_shift != 0 else ""
            return add_q(
                "easy", "Trig Graphs",
                f"Write down the period of $f(x) = {amp}\\{func}({'' if k == 1 else k}x){q_tail}$.",
                ans, wrongs,
                f"Period $= \\frac{{360^\\circ}}{{{k}}} = {per}^\\circ$.",
                "Knowledge",
                diagram={"type": "trig_graph", "config": {"func": func, "a": abs(amp), "title": "Graph of f(x)"}},
            )
        lo = q_shift - abs(amp)
        hi = q_shift + abs(amp)
        ans = f"$[{lo}; {hi}]$"
        wrongs = unique_distractors(
            ans,
            [
                f"$[{-abs(amp)}; {abs(amp)}]$",
                f"$[{lo - 1}; {hi + 1}]$",
                f"$[{lo - 2}; {hi}]$",
                f"$[{lo}; {hi + 2}]$",
                f"$[{lo + 1}; {hi - 1}]$" if lo + 1 < hi - 1 else f"$[{lo}; {hi + 4}]$",
                f"$[{-hi}; {-lo}]$",
            ],
        )
        q_tail = f" {'+' if q_shift > 0 else '-'} {abs(q_shift)}" if q_shift != 0 else ""
        return add_q(
            "easy", "Trig Graphs",
            f"State the range of $f(x) = {amp}\\{func}({'' if k == 1 else k}x){q_tail}$.",
            ans, wrongs,
            f"Since $-1 \\le \\{func}({'' if k == 1 else k}x) \\le 1$, scaling by ${amp}$ and shifting by ${q_shift}$ gives $[{lo}; {hi}]$.",
            "Knowledge",
            diagram={"type": "trig_graph", "config": {"func": func, "a": abs(amp), "title": "Trigonometric Range"}},
        )

    def easy_area_rule(r):
        a = r.randint(6, 18)
        b = r.randint(6, 18)
        ang = r.choice([30, 42, 48, 55, 65, 72, 110])
        area = 0.5 * a * b * math.sin(math.radians(ang))
        ans, wrongs = numeric_distractors(area, decimals=2, unit=" cm^2", allow_negative=False)
        return add_q(
            "easy", "Area Rule",
            f"In $\\triangle ABC$, $a = {a}\\text{{ cm}}$, $b = {b}\\text{{ cm}}$, and $\\hat{{C}} = {ang}^\\circ$. Calculate the area of $\\triangle ABC$ (correct to TWO decimal places).",
            ans, wrongs,
            f"$\\text{{Area}} = \\frac{{1}}{{2}}ab\\sin C = \\frac{{1}}{{2}}({a})({b})\\sin {ang}^\\circ = {area:.2f}\\text{{ cm}}^2$.",
            "Knowledge",
        )

    # ---------------- MEDIUM ----------------
    def med_cast_diagram_given_ratio(r):
        a = r.randint(2, 14)
        b = r.randint(2, 14)
        if a == b or math.gcd(a, b) != 1:
            return False
        quad = r.choice([2, 3, 4])
        if quad == 2:
            dom = "90^\\circ < \\theta < 180^\\circ"
            tan_sign = -1
        elif quad == 3:
            dom = "180^\\circ < \\theta < 270^\\circ"
            tan_sign = 1
        else:
            dom = "270^\\circ < \\theta < 360^\\circ"
            tan_sign = -1
        # Given tan theta = sign * a/b, cos(2theta) = (b^2 - a^2) / (a^2 + b^2) and sin(2theta) = 2*a*b/(a^2+b^2) if Q3 else -2ab/(a^2+b^2)
        den = a * a + b * b
        if r.random() < 0.5:
            cos2_num = b * b - a * a
            ans = f"${fmt_frac(cos2_num, den)}$"
            wrongs = unique_distractors(
                ans,
                [
                    f"${fmt_frac(-cos2_num, den)}$",
                    f"${fmt_frac(2 * a * b, den)}$",
                    f"${fmt_frac(-2 * a * b, den)}$",
                    f"${fmt_frac(b * b + a * a - a, den)}$",
                    f"${fmt_frac(cos2_num + 2, den)}$",
                    f"${fmt_frac(cos2_num - 2, den)}$",
                ],
            )
            return add_q(
                "medium", "Double Angles",
                f"Given $\\tan\\theta = {fmt_frac(tan_sign * a, b)}$ and ${dom}$, determine the exact value of $\\cos 2\\theta$ without using a calculator.",
                ans, wrongs,
                f"From right-triangle values $r^2 = {a}^2 + {b}^2 = {den}$, $\\cos^2\\theta = \\frac{{{b*b}}}{{{den}}}$, so $\\cos 2\\theta = 2\\cos^2\\theta - 1 = {fmt_frac(cos2_num, den)}$.",
                "Routine Procedures",
            )
        sin2_sign = 1 if quad == 3 else -1
        sin2_num = sin2_sign * 2 * a * b
        ans = f"${fmt_frac(sin2_num, den)}$"
        wrongs = unique_distractors(
            ans,
            [
                f"${fmt_frac(-sin2_num, den)}$",
                f"${fmt_frac(b * b - a * a, den)}$",
                f"${fmt_frac(a * b, den)}$",
                f"${fmt_frac(-a * b, den)}$",
                f"${fmt_frac(sin2_sign * 2 * a, b)}$",
                f"${fmt_frac(sin2_num + 1, den)}$",
            ],
        )
        return add_q(
            "medium", "Double Angles",
            f"Given $\\tan\\theta = {fmt_frac(tan_sign * a, b)}$ and ${dom}$, determine the exact value of $\\sin 2\\theta$ without a calculator.",
            ans, wrongs,
            f"With $r = \\sqrt{{{den}}}$, $\\sin 2\\theta = 2\\sin\\theta\\cos\\theta = {fmt_frac(sin2_num, den)}$.",
            "Routine Procedures",
        )

    def med_compound_double_eval(r):
        # Exact evaluation using sin(A +/- B) or cos(A +/- B) across wide random angle pairs
        diff = r.choice([30, 45, 60])
        b_deg = r.randint(12, 85)
        a_deg = b_deg + diff
        mode = r.choice(["sin_diff", "cos_diff"])
        if mode == "sin_diff":
            val_map = {30: "\\frac{1}{2}", 45: "\\frac{\\sqrt{2}}{2}", 60: "\\frac{\\sqrt{3}}{2}"}
            ans_core = val_map[diff]
            expr = f"\\sin {a_deg}^\\circ \\cos {b_deg}^\\circ - \\cos {a_deg}^\\circ \\sin {b_deg}^\\circ"
            ans = f"${ans_core}$"
            ex = f"Compound angle identity $\\sin(A - B) = \\sin({a_deg}^\\circ - {b_deg}^\\circ) = \\sin {diff}^\\circ = {ans_core}$."
        else:
            cos_map = {30: "\\frac{\\sqrt{3}}{2}", 45: "\\frac{\\sqrt{2}}{2}", 60: "\\frac{1}{2}"}
            ans_core = cos_map[diff]
            ans = f"${ans_core}$"
            expr = f"\\cos {a_deg}^\\circ \\cos {b_deg}^\\circ + \\sin {a_deg}^\\circ \\sin {b_deg}^\\circ"
            ex = f"Compound angle identity $\\cos(A - B) = \\cos({a_deg}^\\circ - {b_deg}^\\circ) = \\cos {diff}^\\circ = {ans_core}$."
        wrongs = unique_distractors(ans, ["$\\frac{1}{2}$", "$\\frac{\\sqrt{3}}{2}$", "$\\frac{\\sqrt{2}}{2}$", "$1$", "$0$", "$-\\frac{1}{2}$"])
        return add_q(
            "medium", "Compound Angles",
            f"Without using a calculator, evaluate: ${expr}$",
            ans, wrongs, ex, "Routine Procedures",
        )

    def med_trig_eq_cofunction(r):
        # sin(x + p) = cos(2x - q)  or  a sin x = b cos x in [0, 360]
        if r.random() < 0.5:
            p = r.randint(5, 42)
            x_ans = r.randint(8, 38)
            q = 90 - 2 * x_ans - p
            ans = f"$x = {x_ans}^\\circ$"
            wrongs = unique_distractors(
                ans,
                [
                    f"$x = {x_ans + 15}^\\circ$",
                    f"$x = {abs(p - q)}^\\circ$" if p != q else "$x = 45^\\circ$",
                    f"$x = {90 - x_ans}^\\circ$",
                    f"$x = {x_ans + 10}^\\circ$",
                ],
            )
            return add_q(
                "medium", "Co-function Equations",
                f"Solve for acute angle $x$: $\\sin(x + {p}^\\circ) = \\cos(x {'+' if q >= 0 else '-'} {abs(q)}^\\circ)$",
                ans, wrongs,
                f"Since $\\cos\\alpha = \\sin(90^\\circ - \\alpha)$, equating angles gives $x + {p}^\\circ = 90^\\circ - (x + ({q}^\\circ)) \\implies 2x = {2 * x_ans}^\\circ \\implies x = {x_ans}^\\circ$.",
                "Routine Procedures",
            )
        # a sin x = b cos x => tan x = b/a in [0, 360)
        a = r.choice([2, 3, 4, 5])
        b = r.choice([3, 4, 5, 7, -3, -4])
        if a == abs(b):
            b += 1
        ref = math.degrees(math.atan(abs(b) / a))
        if b > 0:
            s1, s2 = ref, 180.0 + ref
        else:
            s1, s2 = 180.0 - ref, 360.0 - ref
        ans = f"$x = {s1:.2f}^\\circ$ or $x = {s2:.2f}^\\circ$"
        wrongs = unique_distractors(
            ans,
            [
                f"$x = {s1:.2f}^\\circ$ only",
                f"$x = {180 - s1:.2f}^\\circ$ or $x = {360 - s1:.2f}^\\circ$",
                f"$x = {ref:.2f}^\\circ$ or $x = {360 - ref:.2f}^\\circ$",
                f"$x = {s1 + 10:.2f}^\\circ$ or $x = {s2 + 10:.2f}^\\circ$",
                f"$x = {s1 + 5:.2f}^\\circ$ or $x = {s2 + 5:.2f}^\\circ$",
                f"$x = {s2:.2f}^\\circ$ only",
            ],
        )
        return add_q(
            "medium", "Trig Equations",
            f"Solve for $x \\in [0^\\circ; 360^\\circ)$ (to TWO decimal places): ${a}\\sin x = {b}\\cos x$",
            ans, wrongs,
            f"$\\tan x = \\frac{{{b}}}{{{a}}} \\implies x = {s1:.2f}^\\circ$ or $x = {s2:.2f}^\\circ$.",
            "Routine Procedures",
        )

    def med_cosine_rule_2d(r):
        b = r.randint(7, 16)
        c = r.randint(7, 16)
        ang = r.choice([38, 46, 54, 64, 75, 108, 118])
        a_len = math.sqrt(b * b + c * c - 2 * b * c * math.cos(math.radians(ang)))
        ans, wrongs = numeric_distractors(a_len, decimals=2, unit=" cm", allow_negative=False)
        return add_q(
            "medium", "Triangle Rules",
            f"In $\\triangle PQR$, $q = {b}\\text{{ cm}}$, $r = {c}\\text{{ cm}}$, and $\\hat{{P}} = {ang}^\\circ$. Use the Cosine Rule to calculate side $p$ (to TWO decimal places).",
            ans, wrongs,
            f"$p = \\sqrt{{{b}^2 + {c}^2 - 2({b})({c})\\cos {ang}^\\circ}} = {a_len:.2f}\\text{{ cm}}$.",
            "Routine Procedures",
        )

    def med_sine_rule_2d(r):
        A = r.randint(35, 65)
        B = r.randint(40, 75)
        if A + B >= 165:
            return False
        a = r.randint(8, 22)
        b = a * math.sin(math.radians(B)) / math.sin(math.radians(A))
        ans, wrongs = numeric_distractors(b, decimals=2, unit=" cm", allow_negative=False)
        return add_q(
            "medium", "Triangle Rules",
            f"In $\\triangle ABC$, $\\hat{{A}} = {A}^\\circ$, $\\hat{{B}} = {B}^\\circ$, and $a = {a}\\text{{ cm}}$. Calculate length $b$ (correct to TWO decimal places).",
            ans, wrongs,
            f"Using $\\frac{{b}}{{\\sin {B}^\\circ}} = \\frac{{{a}}}{{\\sin {A}^\\circ}} \\implies b = {b:.2f}\\text{{ cm}}$.",
            "Routine Procedures",
        )

    # ---------------- HARD ----------------
    def hard_3d_trig_pole_tower(r):
        # Vertical tower AB of height h stands on horizontal ground BCD.
        # Angle of elevation from C to top A is theta; horizontal triangle BCD has CD = d, angle BDC = beta, angle DBC = gamma.
        # BC / sin(beta) = d / sin(180 - beta - gamma) => BC; h = BC * tan(theta)
        d = r.randint(25, 90)
        beta = r.randint(35, 65)
        gamma = r.randint(40, 70)
        if beta + gamma >= 155:
            return False
        ang_c = 180 - beta - gamma
        theta = r.randint(22, 52)
        bc = d * math.sin(math.radians(beta)) / math.sin(math.radians(ang_c))
        h = bc * math.tan(math.radians(theta))
        ans, wrongs = numeric_distractors(h, decimals=2, unit=" m", allow_negative=False)
        return add_q(
            "hard", "3D Trigonometry",
            f"A vertical tower $AB$ stands on horizontal ground $BCD$. From point $D$, $CD = {d}\\text{{ m}}$, $\\hat{{D}} = {beta}^\\circ$, and $\\hat{{B}} = {gamma}^\\circ$. The angle of elevation of the top $A$ from $C$ is ${theta}^\\circ$. Calculate the height $AB$ (correct to TWO decimal places).",
            ans, wrongs,
            f"In $\\triangle BCD$, $\\hat{{C}} = {ang_c}^\\circ$. By Sine Rule, $BC = \\frac{{{d}\\sin {beta}^\\circ}}{{\\sin {ang_c}^\\circ}} = {bc:.2f}\\text{{ m}}$. Then $AB = BC \\tan {theta}^\\circ = {h:.2f}\\text{{ m}}$.",
            "Problem Solving",
        )

    def hard_double_angle_quad_eq(r):
        # General solution of linear sin/cos with shift OR double-angle quadratic
        if r.random() < 0.65:
            shift = r.choice([-35, -25, -15, 10, 15, 20, 25, 30, 40])
            k_mul = r.choice([1, 2])
            rhs = r.choice([0.5, -0.5])
            per = 360 // k_mul
            if rhs == 0.5:
                r1, r2 = 30 - shift, 150 - shift
            else:
                r1, r2 = 210 - shift, 330 - shift
            x1 = round(r1 / k_mul, 1)
            x2 = round(r2 / k_mul, 1)
            x1_s = str(int(x1)) if x1 == int(x1) else str(x1)
            x2_s = str(int(x2)) if x2 == int(x2) else str(x2)
            ans = f"$x = {x1_s}^\\circ + k\\cdot {per}^\\circ$ or $x = {x2_s}^\\circ + k\\cdot {per}^\\circ$"
            wrongs = unique_distractors(
                ans,
                [
                    f"$x = {x1_s}^\\circ + k\\cdot {per}^\\circ$ only",
                    f"$x = {x1_s}^\\circ + k\\cdot {180 // k_mul}^\\circ$ or $x = {x2_s}^\\circ + k\\cdot {180 // k_mul}^\\circ$",
                    f"$x = {round((r1 + 60) / k_mul, 1)}^\\circ + k\\cdot {per}^\\circ$ or $x = {round((r2 + 60) / k_mul, 1)}^\\circ + k\\cdot {per}^\\circ$",
                    f"$x = {-int(round(x1))}^\\circ + k\\cdot {per}^\\circ$ or $x = {-int(round(x2))}^\\circ + k\\cdot {per}^\\circ$",
                    f"$x = {round(x1 + 15, 1)}^\\circ + k\\cdot {per}^\\circ$ or $x = {round(x2 + 15, 1)}^\\circ + k\\cdot {per}^\\circ$",
                    f"$x = {x2_s}^\\circ + k\\cdot {per}^\\circ$ only",
                ],
            )
            inner = f"{'' if k_mul == 1 else k_mul}x {'+' if shift > 0 else '-'} {abs(shift)}^\\circ"
            rhs_str = "\\frac{1}{2}" if rhs > 0 else "-\\frac{1}{2}"
            return add_q(
                "hard", "General Solutions",
                f"Determine the general solution ($k \\in \\mathbb{{Z}}$) of $\\sin({inner}) = {rhs_str}$.",
                ans, wrongs,
                f"Reference angle $30^\\circ$ places ${inner}$ in quadrants {'I & II' if rhs > 0 else 'III & IV'}, dividing by ${k_mul}$ to give {ans}.",
                "Complex Procedures",
            )
        s_valid = r.choice([0.5, -0.5])
        s_invalid = r.choice([2.0, -2.0, 3.0, -3.0, 4.0])
        p = int(-2 * (s_valid + s_invalid))
        q = int(2 * s_valid * s_invalid)
        a_coeff = -p
        c_const = -1 - q
        if a_coeff == 0 or c_const == 0:
            return False
        if s_valid == 0.5:
            ans = "$x = 30^\\circ + k\\cdot 360^\\circ$ or $x = 150^\\circ + k\\cdot 360^\\circ$"
            ex_roots = "$\\sin x = \\frac{1}{2}$"
        else:
            ans = "$x = 210^\\circ + k\\cdot 360^\\circ$ or $x = 330^\\circ + k\\cdot 360^\\circ$"
            ex_roots = "$\\sin x = -\\frac{1}{2}$"
        wrongs = unique_distractors(
            ans,
            [
                "$x = 210^\\circ + k\\cdot 360^\\circ$ or $x = 330^\\circ + k\\cdot 360^\\circ$" if s_valid == 0.5 else "$x = 30^\\circ + k\\cdot 360^\\circ$ or $x = 150^\\circ + k\\cdot 360^\\circ$",
                "$x = 60^\\circ + k\\cdot 360^\\circ$ or $x = 120^\\circ + k\\cdot 360^\\circ$",
                "$x = 30^\\circ + k\\cdot 180^\\circ$ or $x = 150^\\circ + k\\cdot 180^\\circ$",
                "$x = 45^\\circ + k\\cdot 360^\\circ$ or $x = 135^\\circ + k\\cdot 360^\\circ$",
            ],
        )
        eq_s = f"\\cos 2x {'+' if a_coeff > 0 else '-'} {abs(a_coeff)}\\sin x {'+' if c_const > 0 else '-'} {abs(c_const)} = 0"
        return add_q(
            "hard", "General Solutions",
            f"Determine the general solution ($k \\in \\mathbb{{Z}}$) of ${eq_s}$.",
            ans, wrongs,
            f"Substitute $\\cos 2x = 1 - 2\\sin^2 x$ to factorise: only {ex_roots} is valid since $|\\sin x| \\le 1$, giving {ans}.",
            "Complex Procedures",
        )

    def hard_trig_identity_restrictions(r):
        k = r.randint(2, 14)
        if r.random() < 0.5:
            # tan(x + shift) undefined in [0, 360) when x + shift = 90 or 270
            shift = r.randint(-42, 65)
            if shift == 0:
                return False
            x1 = (90 - shift) % 360
            x2 = (270 - shift) % 360
            lo, hi = sorted([x1, x2])
            ans = f"$x \\in \\{{{lo}^\\circ; {hi}^\\circ\\}}$"
            wrongs = unique_distractors(
                ans,
                [
                    f"$x \\in \\{{{(lo + 90) % 360}^\\circ; {(hi + 90) % 360}^\\circ\\}}$",
                    f"$x \\in \\{{{lo}^\\circ\\}}$",
                    f"$x \\in \\{{{hi}^\\circ\\}}$",
                    f"$x \\in \\{{90^\\circ; 270^\\circ\\}}$",
                    f"$x \\in \\{{{(lo + 45) % 360}^\\circ; {(hi + 45) % 360}^\\circ\\}}$",
                    f"$x \\in \\{{0^\\circ; 180^\\circ\\}}$",
                ],
            )
            return add_q(
                "hard", "Identities",
                f"For $x \\in [0^\\circ; 360^\\circ)$, determine all values of $x$ for which $\\frac{{{k}\\sin(x {'+' if shift > 0 else '-'} {abs(shift)}^\\circ)}}{{\\cos(x {'+' if shift > 0 else '-'} {abs(shift)}^\\circ)}}$ is undefined.",
                ans, wrongs,
                f"Undefined where $\\cos(x {'+' if shift > 0 else '-'} {abs(shift)}^\\circ) = 0$, giving $x = {lo}^\\circ$ or $x = {hi}^\\circ$.",
                "Complex Procedures",
            )
        # Denominator sin(x - shift) = 0 in [0, 360)
        shift = r.randint(5, 85)
        x1 = shift
        x2 = 180 + shift
        ans = f"$x \\in \\{{{x1}^\\circ; {x2}^\\circ\\}}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$x \\in \\{{{90 + shift}^\\circ; {270 + shift}^\\circ\\}}$",
                f"$x \\in \\{{{x1}^\\circ\\}}$",
                f"$x \\in \\{{{x2}^\\circ\\}}$",
                f"$x \\in \\{{0^\\circ; 180^\\circ\\}}$",
                f"$x \\in \\{{{360 - shift}^\\circ; {180 - shift}^\\circ\\}}$",
                f"$x \\in \\{{90^\\circ; 270^\\circ\\}}$",
            ],
        )
        return add_q(
            "hard", "Identities",
            f"For $x \\in [0^\\circ; 360^\\circ)$, for which values of $x$ is $\\frac{{{k}\\cos x}}{{\\sin(x - {shift}^\\circ)}}$ undefined?",
            ans, wrongs,
            f"Undefined where denominator $\\sin(x - {shift}^\\circ) = 0 \\implies x = {x1}^\\circ$ or $x = {x2}^\\circ$.",
            "Complex Procedures",
        )

    def hard_max_min_trig_expression(r):
        # Maximum or minimum value of A cos^2 x + B sin^2 x + C  (notice A cos^2 + B(1 - cos^2) = B + (A-B)cos^2 x)
        A = r.randint(3, 12)
        B = r.randint(1, 10)
        C = r.randint(-5, 8)
        if A == B:
            return False
        want_max = r.random() < 0.5
        val = max(A, B) + C if want_max else min(A, B) + C
        kind = "maximum" if want_max else "minimum"
        ans, wrongs = numeric_distractors(val, decimals=0)
        c_part = f" {'+' if C > 0 else '-'} {abs(C)}" if C != 0 else ""
        return add_q(
            "hard", "Identities",
            f"Determine the {kind} value of $f(x) = {A}\\cos^2 x + {B}\\sin^2 x{c_part}$.",
            ans, wrongs,
            f"Using $\\sin^2 x = 1 - \\cos^2 x$, $f(x) = {B + C} + ({A - B})\\cos^2 x$. Since $0 \\le \\cos^2 x \\le 1$, the {kind} value is ${val}$.",
            "Problem Solving",
        )

    builders = {
        "easy": [easy_reduction, easy_special_angles, easy_trig_graph_props, easy_area_rule],
        "medium": [med_cast_diagram_given_ratio, med_compound_double_eval, med_trig_eq_cofunction, med_cosine_rule_2d, med_sine_rule_2d],
        "hard": [hard_3d_trig_pole_tower, hard_double_angle_quad_eq, hard_trig_identity_restrictions, hard_max_min_trig_expression],
    }
    run_balanced_builders(builders, targets, counts, rng)

    os.makedirs("dataset/grade12/mathematics", exist_ok=True)
    out_file = "dataset/grade12/mathematics/paper2_trigonometry.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    generate_math_trigonometry()
