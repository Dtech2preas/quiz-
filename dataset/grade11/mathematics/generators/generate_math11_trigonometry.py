import math
import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math11_common import Math11BankBuilder


def _deg_wrongs(val, extras=()):
    pool = [val + o for o in [-90, -60, -45, -30, -15, 15, 30, 45, 60, 90]] + list(extras)
    return [f"${v}^\\circ$" for v in pool if v != val]


def generate_math11_trigonometry():
    random.seed(11203)
    b = Math11BankBuilder(
        "paper2_math11_trigonometry.json",
        "MATH11_P2_TRIG",
        "Trigonometry",
        "paper2",
    )

    # ==========================================================
    # 1. EASY (300): Special Angles, CAST Quadrant Signs, Trig Graph Amplitude & Period, Basic Reduction
    # ==========================================================
    # 1a. Trig graph amplitude & range (90)
    easy_gr = 0
    for func in ["sin", "cos"]:
        for amp in [1, 2, 3, 4, 5, -2, -3]:
            for q_shift in range(-4, 5):
                if easy_gr >= 90 or b.done("easy"):
                    break
                if q_shift == 0:
                    continue
                q_str = f"+ {q_shift}" if q_shift > 0 else f"- {abs(q_shift)}"
                a_str = "" if amp == 1 else ("-" if amp == -1 else str(amp))
                y_max = abs(amp) + q_shift
                y_min = -abs(amp) + q_shift
                q = f"Determine the range of $f(x) = {a_str}\\{func} x {q_str}$ for $x \\in [0^\\circ; 360^\\circ]$."
                corr = f"$[{y_min}; {y_max}]$"
                wrongs = [
                    f"$[{-abs(amp)}; {abs(amp)}]$",
                    f"$[{y_min - 1}; {y_max + 1}]$",
                    f"$[{y_min + 1}; {y_max - 1}]$",
                    f"$[0; {y_max}]$",
                    f"$[{q_shift}; {y_max}]$",
                    f"$[{-y_max}; {y_max}]$",
                ]
                diag = {"type": "trig_graph", "func": func, "a": abs(amp), "title": f"Graph of y = \\{func}(x) family"}
                if b.add_q("easy", "Trigonometric Graphs", q, corr, wrongs,
                           f"Since $-1 \\le \\{func} x \\le 1$, $-{abs(amp)} + ({q_shift}) \\le f(x) \\le {abs(amp)} + ({q_shift})$, giving $[{y_min}; {y_max}]$.",
                           diagram=diag):
                    easy_gr += 1

    # 1b. Special angles & CAST quadrant reduction to exact value (110)
    special_refs = {
        30: ("\\frac{1}{2}", "\\frac{\\sqrt{3}}{2}", "\\frac{1}{\\sqrt{3}}"),
        45: ("\\frac{\\sqrt{2}}{2}", "\\frac{\\sqrt{2}}{2}", "1"),
        60: ("\\frac{\\sqrt{3}}{2}", "\\frac{1}{2}", "\\sqrt{3}"),
    }
    all_spec_vals = ["\\frac{1}{2}", "-\\frac{1}{2}", "\\frac{\\sqrt{2}}{2}", "-\\frac{\\sqrt{2}}{2}",
                     "\\frac{\\sqrt{3}}{2}", "-\\frac{\\sqrt{3}}{2}", "1", "-1", "\\sqrt{3}", "-\\sqrt{3}", "\\frac{1}{\\sqrt{3}}", "-\\frac{1}{\\sqrt{3}}"]
    for ref, (s_v, c_v, t_v) in special_refs.items():
        for mult_expr, ang, quad in [
            (f"180^\\circ - {ref}^\\circ", 180 - ref, 2),
            (f"180^\\circ + {ref}^\\circ", 180 + ref, 3),
            (f"360^\\circ - {ref}^\\circ", 360 - ref, 4),
            (f"-{ref}^\\circ", -ref, 4),
            (f"360^\\circ + {ref}^\\circ", 360 + ref, 1),
        ]:
            for fn in ["sin", "cos", "tan"]:
                if b.done("easy"):
                    break
                base = s_v if fn == "sin" else (c_v if fn == "cos" else t_v)
                pos = (quad == 1) or (quad == 2 and fn == "sin") or (quad == 3 and fn == "tan") or (quad == 4 and fn == "cos")
                corr_raw = base if pos else f"-{base}"
                q = f"Without using a calculator, determine the exact value of $\\{fn}({ang}^\\circ)$."
                wrongs = [f"${v}$" for v in all_spec_vals if v != corr_raw][:7]
                b.add_q("easy", "Reduction Formulae", q, f"${corr_raw}$", wrongs,
                        f"${ang}^\\circ$ lies in Quadrant {quad} (reference angle ${ref}^\\circ$), where $\\{fn}$ is {'positive' if pos else 'negative'}: ${corr_raw}$.")

    # 1c. CAST Diagram & Reduction expressions (remaining easy)
    red_cases = [
        ("\\sin(180^\\circ - \\theta)", "\\sin\\theta", "Quadrant II, sine is positive"),
        ("\\sin(180^\\circ + \\theta)", "-\\sin\\theta", "Quadrant III, sine is negative"),
        ("\\sin(360^\\circ - \\theta)", "-\\sin\\theta", "Quadrant IV, sine is negative"),
        ("\\cos(180^\\circ - \\theta)", "-\\cos\\theta", "Quadrant II, cosine is negative"),
        ("\\cos(180^\\circ + \\theta)", "-\\cos\\theta", "Quadrant III, cosine is negative"),
        ("\\cos(360^\\circ - \\theta)", "\\cos\\theta", "Quadrant IV, cosine is positive"),
        ("\\tan(180^\\circ - \\theta)", "-\\tan\\theta", "Quadrant II, tangent is negative"),
        ("\\tan(180^\\circ + \\theta)", "\\tan\\theta", "Quadrant III, tangent is positive"),
        ("\\tan(360^\\circ - \\theta)", "-\\tan\\theta", "Quadrant IV, tangent is negative"),
        ("\\sin(90^\\circ - \\theta)", "\\cos\\theta", "co-function in Quadrant I"),
        ("\\sin(90^\\circ + \\theta)", "\\cos\\theta", "co-function in Quadrant II (sine positive)"),
        ("\\cos(90^\\circ - \\theta)", "\\sin\\theta", "co-function in Quadrant I"),
        ("\\cos(90^\\circ + \\theta)", "-\\sin\\theta", "co-function in Quadrant II (cosine negative)"),
        ("\\cos(-\\theta)", "\\cos\\theta", "Quadrant IV, cosine is positive"),
        ("\\sin(-\\theta)", "-\\sin\\theta", "Quadrant IV, sine is negative"),
    ]
    all_red_ans = ["\\sin\\theta", "-\\sin\\theta", "\\cos\\theta", "-\\cos\\theta", "\\tan\\theta", "-\\tan\\theta", "\\frac{1}{\\cos\\theta}"]
    for expr, corr_r, reason in red_cases:
        for k in [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]:
            if b.done("easy"):
                break
            coef = "" if k == 1 else str(k)
            q = f"Simplify the trigonometric expression: ${coef}{expr}$."
            corr_full = f"${coef}{corr_r}$" if not corr_r.startswith("-") else f"$-{coef}{corr_r[1:]}$"
            wrongs = []
            for cand in all_red_ans:
                c_full = f"${coef}{cand}$" if not cand.startswith("-") else f"$-{coef}{cand[1:]}$"
                if c_full != corr_full:
                    wrongs.append(c_full)
            b.add_q("easy", "Reduction Formulae", q, corr_full, wrongs, f"By reduction rules ({reason}), ${coef}{expr} = {corr_full.strip('$')}$.")

    # ==========================================================
    # 2. MEDIUM (500): Trig Equations, Identities, Sine Rule, Cosine Rule, Area Rule, Trig Periods
    # ==========================================================
    # 2a. Area Rule: Area = 1/2 * a * b * sin(C) (100)
    med_area = 0
    for s1 in range(5, 19):
        for s2 in range(6, 20):
            for ang in [30, 45, 60, 120, 135, 150]:
                if med_area >= 100 or b.done("medium"):
                    break
                area = round(0.5 * s1 * s2 * math.sin(math.radians(ang)), 2)
                q = f"In $\\triangle ABC$, $a = {s1}$ cm, $b = {s2}$ cm and $\\hat{{C}} = {ang}^\\circ$. Calculate the area of $\\triangle ABC$ (to 2 d.p.)."
                corr = f"${area:.2f}$ cm$^2$"
                wrongs = [
                    f"${round(s1 * s2 * math.sin(math.radians(ang)), 2):.2f}$ cm$^2$",
                    f"${round(0.5 * s1 * s2 * abs(math.cos(math.radians(ang))), 2):.2f}$ cm$^2$",
                    f"${round(0.5 * s1 * s2, 2):.2f}$ cm$^2$",
                    f"${round(area + 6.5, 2):.2f}$ cm$^2$",
                    f"${round(max(1.0, area - 5.2), 2):.2f}$ cm$^2$",
                    f"${round(area * 1.5, 2):.2f}$ cm$^2$",
                ]
                if b.add_q("medium", "Area Rule", q, corr, wrongs,
                           f"$\\text{{Area}} = \\frac{{1}}{{2}}ab\\sin C = \\frac{{1}}{{2}}({s1})({s2})\\sin {ang}^\\circ = {area:.2f}$ cm$^2$."):
                    med_area += 1

    # 2b. Cosine Rule: c^2 = a^2 + b^2 - 2ab cos C (110)
    med_cos = 0
    for s1 in range(4, 16):
        for s2 in range(5, 17):
            for ang in [35, 42, 60, 75, 105, 120]:
                if med_cos >= 110 or b.done("medium"):
                    break
                c_val = round(math.sqrt(s1*s1 + s2*s2 - 2*s1*s2*math.cos(math.radians(ang))), 2)
                wrong_plus = round(math.sqrt(s1*s1 + s2*s2 + 2*s1*s2*math.cos(math.radians(ang))), 2)
                q = f"In $\\triangle PQR$, $p = {s1}$ m, $q = {s2}$ m and $\\hat{{R}} = {ang}^\\circ$. Use the cosine rule to find side $r$ (to 2 d.p.)."
                corr = f"${c_val:.2f}$ m"
                wrongs = [
                    f"${wrong_plus:.2f}$ m",
                    f"${round(math.sqrt(s1*s1 + s2*s2), 2):.2f}$ m",
                    f"${round(c_val * c_val, 2):.2f}$ m",
                    f"${round(c_val + 2.4, 2):.2f}$ m",
                    f"${round(max(0.5, c_val - 2.1), 2):.2f}$ m",
                    f"${round(abs(s1 - s2) + 1.5, 2):.2f}$ m",
                ]
                if b.add_q("medium", "Cosine Rule", q, corr, wrongs,
                           f"$r^2 = {s1}^2 + {s2}^2 - 2({s1})({s2})\\cos {ang}^\\circ \\Rightarrow r = {c_val:.2f}$ m."):
                    med_cos += 1

    # 2c. Sine Rule: find side a given b, A, B (100)
    med_sin = 0
    for s_b in range(6, 22, 2):
        for ang_a in [32, 38, 45, 52, 64, 70]:
            for ang_b in [40, 48, 55, 68, 75]:
                if med_sin >= 100 or b.done("medium"):
                    break
                if ang_a == ang_b or ang_a + ang_b >= 170:
                    continue
                s_a = round(s_b * math.sin(math.radians(ang_a)) / math.sin(math.radians(ang_b)), 2)
                inv_sa = round(s_b * math.sin(math.radians(ang_b)) / math.sin(math.radians(ang_a)), 2)
                q = f"In $\\triangle ABC$, $b = {s_b}$ cm, $\\hat{{A}} = {ang_a}^\\circ$ and $\\hat{{B}} = {ang_b}^\\circ$. Calculate side $a$ using the sine rule (to 2 d.p.)."
                corr = f"${s_a:.2f}$ cm"
                wrongs = [
                    f"${inv_sa:.2f}$ cm",
                    f"${round(s_a + 1.8, 2):.2f}$ cm",
                    f"${round(max(1.0, s_a - 1.7), 2):.2f}$ cm",
                    f"${round(s_b * math.cos(math.radians(ang_a)) / math.cos(math.radians(ang_b)), 2):.2f}$ cm",
                    f"${round(s_a * 2, 2):.2f}$ cm",
                    f"${round(s_a * 0.5, 2):.2f}$ cm",
                ]
                if b.add_q("medium", "Sine Rule", q, corr, wrongs,
                           f"$\\frac{{a}}{{\\sin {ang_a}^\\circ}} = \\frac{{{s_b}}}{{\\sin {ang_b}^\\circ}} \\Rightarrow a = {s_a:.2f}$ cm."):
                    med_sin += 1

    # 2d. Trig Equations in [0°, 360°] (100)
    med_eq = 0
    for a_coef in [1, 2, 3]:
        for ref in [30, 45, 60]:
            if med_eq >= 100 or b.done("medium"):
                break
            sin_vals = {30: "0.5", 45: "0.7071", 60: "0.866"}
            cos_vals = {30: "0.866", 45: "0.7071", 60: "0.5"}
            for sign in [1, -1]:
                # sin(x) = sign * sin(ref)
                s1, s2 = (ref, 180 - ref) if sign == 1 else (180 + ref, 360 - ref)
                q = f"Solve for $x \\in [0^\\circ; 360^\\circ]$: $\\sin x = {'-' if sign < 0 else ''}{sin_vals[ref]}$ (to nearest degree)."
                corr = f"$x = {s1}^\\circ$ or $x = {s2}^\\circ$"
                wrongs = [
                    f"$x = {ref}^\\circ$ or $x = {360 - ref}^\\circ$",
                    f"$x = {180 - ref}^\\circ$ or $x = {180 + ref}^\\circ$",
                    f"$x = {s1}^\\circ$ only",
                    f"$x = {90 - ref}^\\circ$ or $x = {270 + ref}^\\circ$",
                    f"$x = {s1 + 15}^\\circ$ or $x = {s2 - 15}^\\circ$",
                    f"$x = {ref}^\\circ$ or $x = {180 + ref}^\\circ$",
                ]
                if b.add_q("medium", "Trigonometric Equations", q, corr, wrongs,
                           f"Reference angle is ${ref}^\\circ$. Sine is {'positive (Q1, Q2)' if sign > 0 else 'negative (Q3, Q4)'}: $x = {s1}^\\circ$ or $x = {s2}^\\circ$."):
                    med_eq += 1
                # cos(x) = sign * cos(ref)
                c1, c2 = (ref, 360 - ref) if sign == 1 else (180 - ref, 180 + ref)
                q2 = f"Solve for $x \\in [0^\\circ; 360^\\circ]$: $\\cos x = {'-' if sign < 0 else ''}{cos_vals[ref]}$ (to nearest degree)."
                corr2 = f"$x = {c1}^\\circ$ or $x = {c2}^\\circ$"
                wrongs2 = [
                    f"$x = {ref}^\\circ$ or $x = {180 - ref}^\\circ$",
                    f"$x = {180 + ref}^\\circ$ or $x = {360 - ref}^\\circ$",
                    f"$x = {c1}^\\circ$ only",
                    f"$x = {90 - ref}^\\circ$ or $x = {270 - ref}^\\circ$",
                    f"$x = {c1 + 10}^\\circ$ or $x = {c2 - 10}^\\circ$",
                    f"$x = {ref}^\\circ$ or $x = {180 + ref}^\\circ$",
                ]
                if b.add_q("medium", "Trigonometric Equations", q2, corr2, wrongs2,
                           f"Reference angle is ${ref}^\\circ$. Cosine is {'positive (Q1, Q4)' if sign > 0 else 'negative (Q2, Q3)'}: $x = {c1}^\\circ$ or $x = {c2}^\\circ$."):
                    med_eq += 1

    # 2e. Period & Identities (remaining medium)
    for k in [2, 3, 4, 5, 6]:
        for func in ["sin", "cos", "tan"]:
            if b.done("medium"):
                break
            base_p = 180 if func == "tan" else 360
            per = base_p // k
            q = f"What is the period of the trigonometric function $y = \\{func}({k}x)$?"
            corr = f"${per}^\\circ$"
            wrongs = _deg_wrongs(per, [base_p, base_p * k, 180 // k if func != "tan" else 360 // k, 90, 720])
            b.add_q("medium", "Trigonometric Graphs", q, corr, wrongs,
                    f"For $y = \\{func}(kx)$, period $= \\frac{{{base_p}^\\circ}}{{k}} = \\frac{{{base_p}^\\circ}}{{{k}}} = {per}^\\circ$.",
                    diagram={"type": "trig_graph", "func": "sin" if func == "sin" else "cos", "a": 1, "title": f"Period of y = \\{func}({k}x)"})

    ident_bank = [
        ("\\frac{\\sin^2\\theta + \\cos^2\\theta}{\\cos\\theta}", "\\frac{1}{\\cos\\theta}"),
        ("1 - \\sin^2\\theta", "\\cos^2\\theta"),
        ("1 - \\cos^2\\theta", "\\sin^2\\theta"),
        ("\\tan\\theta \\cdot \\cos\\theta", "\\sin\\theta"),
        ("\\frac{\\sin\\theta}{\\tan\\theta}", "\\cos\\theta"),
        ("\\sin^2\\theta + \\cos^2\\theta + \\tan^2\\theta", "\\frac{1}{\\cos^2\\theta}"),
        ("(\\sin\\theta + \\cos\\theta)^2 - 2\\sin\\theta\\cos\\theta", "1"),
        ("\\frac{1 - \\cos^2\\theta}{\\sin\\theta}", "\\sin\\theta"),
        ("\\frac{1 - \\sin^2\\theta}{\\cos\\theta}", "\\cos\\theta"),
        ("\\frac{\\sin^2\\theta}{1 - \\sin^2\\theta}", "\\tan^2\\theta"),
    ]
    all_id_ans = ["1", "\\sin\\theta", "\\cos\\theta", "\\tan\\theta", "\\sin^2\\theta", "\\cos^2\\theta", "\\tan^2\\theta", "\\frac{1}{\\cos\\theta}", "\\frac{1}{\\cos^2\\theta}", "-1"]
    for expr, ans in ident_bank:
        for mult in range(1, 20):
            if b.done("medium"):
                break
            m_str = "" if mult == 1 else str(mult)
            q = f"Simplify using fundamental trigonometric identities: ${m_str}\\left({expr}\\right)$."
            corr = f"${m_str}{ans}$" if ans != "1" else f"${mult}$"
            wrongs = [f"${m_str}{w}$" if w not in ("1", "-1") else f"${mult if w == '1' else -mult}$" for w in all_id_ans if w != ans][:7]
            b.add_q("medium", "Trigonometric Identities", q, corr, wrongs,
                    f"Using $\\sin^2\\theta + \\cos^2\\theta = 1$ and $\\tan\\theta = \\frac{{\\sin\\theta}}{{\\cos\\theta}}$ simplifies the expression to {corr}.")

    # 2f. Finding acute/obtuse angle in triangle using Cosine Rule given 3 sides (if medium still needed)
    for a in range(5, 16):
        if b.done("medium"):
            break
        for b_s in range(6, 17):
            for c_s in range(abs(a - b_s) + 2, a + b_s - 1):
                if b.done("medium"):
                    break
                cos_c = (a*a + b_s*b_s - c_s*c_s) / (2 * a * b_s)
                if not (-0.98 < cos_c < 0.98):
                    continue
                ang_c = round(math.degrees(math.acos(cos_c)), 1)
                q = f"In $\\triangle ABC$, $a = {a}$ cm, $b = {b_s}$ cm and $c = {c_s}$ cm. Calculate the size of angle $\\hat{{C}}$ (to 1 d.p.)."
                wrongs = [f"${round(ang_c + o, 1):.1f}^\\circ$" for o in [-18.0, -10.5, -5.0, 5.0, 10.5, 18.0, 25.0] if 1.0 < ang_c + o < 179.0]
                b.add_q("medium", "Cosine Rule", q, f"${ang_c:.1f}^\\circ$", wrongs,
                        f"$\\cos C = \\frac{{{a}^2 + {b_s}^2 - {c_s}^2}}{{2({a})({b_s})}} = {cos_c:.4f} \\Rightarrow \\hat{{C}} = {ang_c:.1f}^\\circ$.")

    # ==========================================================
    # 3. HARD (200): General Solutions, Quadrant-Restricted Exact Values, 2D Sine/Cosine Word Problems
    # ==========================================================
    # 3a. General solution of sin(ax + b) = c or cos(ax + b) = c (80)
    hard_gen = 0
    for a_k in [1, 2, 3]:
        for b_sh in [-30, -15, 0, 15, 30, 45]:
            for ref in [30, 45, 60]:
                if hard_gen >= 80 or b.done("hard"):
                    break
                # Solve cos(a_k*x + b_sh) = cos(ref) -> x = (+-ref - b_sh)/a_k + k*(360/a_k)
                per = 360 // a_k
                x_pos = (ref - b_sh) / a_k
                x_neg = (-ref - b_sh) / a_k
                if x_pos != int(x_pos) or x_neg != int(x_neg):
                    continue
                x_pos, x_neg = int(x_pos), int(x_neg)
                b_str = f"+ {b_sh}^\\circ" if b_sh > 0 else (f"- {abs(b_sh)}^\\circ" if b_sh < 0 else "")
                rhs = {30: "\\frac{\\sqrt{3}}{2}", 45: "\\frac{\\sqrt{2}}{2}", 60: "\\frac{1}{2}"}[ref]
                q = f"Determine the general solution for $x$: $\\cos({a_k if a_k > 1 else ''}x {b_str}) = {rhs}$ ($k \\in \\mathbb{{Z}}$)."
                corr = f"$x = {x_pos}^\\circ + k\\cdot {per}^\\circ$ or $x = {x_neg}^\\circ + k\\cdot {per}^\\circ$"
                wrongs = [
                    f"$x = {x_pos}^\\circ + k\\cdot 360^\\circ$ or $x = {180 - ref}^\\circ + k\\cdot 360^\\circ$",
                    f"$x = {x_pos}^\\circ + k\\cdot 180^\\circ$",
                    f"$x = {ref}^\\circ + k\\cdot {per}^\\circ$ or $x = {180 - ref}^\\circ + k\\cdot {per}^\\circ$",
                    f"$x = {-x_pos}^\\circ + k\\cdot {per}^\\circ$ or $x = {-x_neg}^\\circ + k\\cdot {per}^\\circ$",
                    f"$x = {x_pos + 15}^\\circ + k\\cdot {per}^\\circ$ or $x = {x_neg - 15}^\\circ + k\\cdot {per}^\\circ$",
                    f"$x = {x_pos}^\\circ + k\\cdot {per * 2}^\\circ$",
                ]
                if b.add_q("hard", "General Solutions", q, corr, wrongs,
                           f"${a_k if a_k > 1 else ''}x {b_str} = \\pm {ref}^\\circ + k\\cdot 360^\\circ$, dividing by ${a_k}$ gives $x = {x_pos}^\\circ + k\\cdot {per}^\\circ$ or $x = {x_neg}^\\circ + k\\cdot {per}^\\circ$."):
                    hard_gen += 1

    # 3b. Quadrant-restricted ratio (given a*sin(theta) + b = 0 in Q2/Q3/Q4, find cos or tan) (60)
    triples_trig = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25)]
    hard_quad = 0
    for opp, adj, hyp in triples_trig:
        for q_num, s_sign, c_sign, t_sign, q_desc in [
            (2, 1, -1, -1, "90^\\circ < \\theta < 180^\\circ"),
            (3, -1, -1, 1, "180^\\circ < \\theta < 270^\\circ"),
            (4, -1, 1, -1, "270^\\circ < \\theta < 360^\\circ"),
        ]:
            for ask in ["cos", "tan"]:
                if hard_quad >= 60 or b.done("hard"):
                    break
                # Given hyp*sin(theta) - s_sign*opp = 0
                c_rhs = s_sign * opp
                rhs_str = f"- {opp}" if c_rhs > 0 else f"+ {opp}"
                q = f"If ${hyp}\\sin\\theta {rhs_str} = 0$ and ${q_desc}$, determine the exact value of $\\{ask}\\theta$ without a calculator."
                if ask == "cos":
                    ans = f"{'-' if c_sign < 0 else ''}\\frac{{{adj}}}{{{hyp}}}"
                    wrongs = [f"{'' if c_sign < 0 else '-'}\\frac{{{adj}}}{{{hyp}}}", f"\\frac{{{opp}}}{{{hyp}}}", f"-\\frac{{{opp}}}{{{hyp}}}", f"\\frac{{{opp}}}{{{adj}}}", f"-\\frac{{{opp}}}{{{adj}}}", f"\\frac{{{hyp}}}{{{adj}}}"]
                else:
                    ans = f"{'-' if t_sign < 0 else ''}\\frac{{{opp}}}{{{adj}}}"
                    wrongs = [f"{'' if t_sign < 0 else '-'}\\frac{{{opp}}}{{{adj}}}", f"\\frac{{{adj}}}{{{opp}}}", f"-\\frac{{{adj}}}{{{opp}}}", f"\\frac{{{adj}}}{{{hyp}}}", f"-\\frac{{{opp}}}{{{hyp}}}", f"\\frac{{{opp}}}{{{hyp}}}"]
                if b.add_q("hard", "CAST Diagram & Ratios", q, f"${ans}$", [f"${w}$" for w in wrongs],
                           f"$\\sin\\theta = \\frac{{{c_rhs}}}{{{hyp}}}$. Using Pythagoras, $x = {'-' if c_sign < 0 else ''}{adj}$ in Quadrant {q_num}, so $\\{ask}\\theta = {ans}$."):
                    hard_quad += 1

    # 3c. 2D height/elevation/bearing triangle problem (remaining hard)
    for d_ab in range(40, 140, 10):
        for elev in [25, 30, 35, 40]:
            for ang_b in [45, 55, 65, 75]:
                if b.done("hard"):
                    break
                # Tower TC of height h at C; from A and B on horizontal plane, AB = d_ab, CAB = 40, CBA = ang_b -> ACB = 180-40-ang_b
                cab = 40
                acb = 180 - cab - ang_b
                if acb <= 20:
                    continue
                ac = d_ab * math.sin(math.radians(ang_b)) / math.sin(math.radians(acb))
                h = round(ac * math.tan(math.radians(elev)), 1)
                q = (f"A vertical cellphone tower $TC$ stands at $C$. Points $A$ and $B$ lie in the same horizontal plane as $C$ with $AB = {d_ab}$ m. "
                     f"In $\\triangle ABC$, $C\\hat{{A}}B = {cab}^\\circ$ and $C\\hat{{B}}A = {ang_b}^\\circ$. The angle of elevation of $T$ from $A$ is ${elev}^\\circ$. Calculate the height $TC$ (to 1 d.p.).")
                corr = f"${h:.1f}$ m"
                wrongs = [
                    f"${round(d_ab * math.tan(math.radians(elev)), 1):.1f}$ m",
                    f"${round(ac * math.sin(math.radians(elev)), 1):.1f}$ m",
                    f"${round(ac, 1):.1f}$ m",
                    f"${round(h + 8.4, 1):.1f}$ m",
                    f"${round(max(2.0, h - 7.5), 1):.1f}$ m",
                    f"${round(h * 1.35, 1):.1f}$ m",
                ]
                b.add_q("hard", "2D Sine and Cosine Applications", q, corr, wrongs,
                        f"$A\\hat{{C}}B = {acb}^\\circ$. By sine rule, $AC = \\frac{{{d_ab}\\sin {ang_b}^\\circ}}{{\\sin {acb}^\\circ}} \\approx {ac:.2f}$ m. Then $TC = AC\\tan {elev}^\\circ = {h:.1f}$ m.")

    b.save()


if __name__ == "__main__":
    generate_math11_trigonometry()
