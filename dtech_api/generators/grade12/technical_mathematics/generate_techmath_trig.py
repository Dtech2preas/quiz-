"""CAPS Grade 12 Technical Mathematics — Paper 2: Trigonometry (CAST, Reciprocals, Equations, 2D/3D Rules & Graphs)."""

from __future__ import annotations

import json
import math
import os
import random
import sys
from typing import Any, Dict, List

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from _techmath_common import (  # noqa: E402
    expr_distractors,
    fmt_num,
    get_target_counts,
    make_adder,
    numeric_distractors,
    run_balanced_builders,
)


def generate() -> List[Dict[str, Any]]:
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions: List[Dict[str, Any]] = []
    seen_texts: set = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}

    add_q = make_adder(
        questions, seen_texts, counts, targets, "Trigonometry", "Paper 2"
    )

    # ---------------- EASY ----------------
    def b_easy_reciprocal_eval(r: random.Random) -> bool:
        theta = r.randint(15, 78)
        fn = r.choice(["sec", "cosec", "cot"])
        rad = math.radians(theta)
        if fn == "sec":
            val = 1.0 / math.cos(rad)
            def_s = f"1 / cos({theta}°)"
        elif fn == "cosec":
            val = 1.0 / math.sin(rad)
            def_s = f"1 / sin({theta}°)"
        else:
            val = 1.0 / math.tan(rad)
            def_s = f"1 / tan({theta}°)"
        val_r = round(val, 2)
        corr, wrongs = numeric_distractors(
            val_r,
            decimals=2,
            custom_vals=[round(math.cos(rad), 2), round(math.sin(rad), 2), round(math.tan(rad), 2), round(-val_r, 2)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Reciprocal Trigonometric Ratios",
            f"Use a calculator to evaluate $\\{fn}({theta}^\\circ)$ (correct to 2 decimal places).",
            corr,
            wrongs,
            f"$\\{fn}({theta}^\\circ) = {def_s} = {corr}$.",
            "Knowledge",
        )

    def b_easy_trig_graph_amp_period(r: random.Random) -> bool:
        func = r.choice(["sin", "cos"])
        amp = r.randint(2, 16)
        k = r.choice([1, 2, 3, 4, 5, 6, 8, 9])
        q_shift = r.randint(-12, 12)
        q_part = f" + {q_shift}" if q_shift > 0 else (f" - {abs(q_shift)}" if q_shift < 0 else "")
        k_s = "" if k == 1 else str(k)
        diag = {
            "type": "trig_graph",
            "config": {
                "func": func,
                "a": amp,
                "k": k,
                "title": "Trigonometric Wave Graph",
            },
        }
        if r.random() < 0.5:
            period = 360.0 / k
            corr, wrongs = numeric_distractors(
                period,
                decimals=0,
                unit="°",
                custom_vals=[360.0 * k, 180.0 / k, float(amp * 90), period + 90.0],
                allow_negative=False,
            )
            return add_q(
                "easy",
                "Trigonometric Graphs",
                f"Determine the period of the graph $y = {amp}\\,{func}({k_s}x){q_part}$.",
                corr,
                wrongs,
                f"For $\\{func}(kx)$, period $= \\frac{{360^\\circ}}{{k}} = \\frac{{360^\\circ}}{{{k}}} = {corr}$.",
                "Knowledge",
                diagram=diag,
            )
        corr, wrongs = numeric_distractors(
            float(amp),
            decimals=0,
            custom_vals=[float(k), float(amp * 2), float(amp + abs(q_shift) + 1), float(max(1, amp - 1))],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Trigonometric Graphs",
            f"State the amplitude of the trigonometric curve $y = -{amp}\\,{func}({k_s}x){q_part}$.",
            corr,
            wrongs,
            f"Amplitude $= |a| = |-{amp}| = {corr}$.",
            "Knowledge",
            diagram=diag,
        )

    def b_easy_pythagoras_cast(r: random.Random) -> bool:
        # Generate arbitrary Pythagorean triple via Euclid's formula scaled by s
        m = r.randint(2, 9)
        n = r.randint(1, m - 1)
        s = r.choice([1, 1, 2, 3])
        px = s * (m * m - n * n)
        py = s * (2 * m * n)
        hyp = s * (m * m + n * n)
        if r.random() < 0.5:
            px, py = py, px
        # Put terminal point in Quadrant II, III, or IV
        quad = r.choice([2, 3, 4])
        if quad == 2:
            x, y, interval = -px, py, "90° < θ < 180°"
        elif quad == 3:
            x, y, interval = -px, -py, "180° < θ < 270°"
        else:
            x, y, interval = px, -py, "270° < θ < 360°"
        sin_v = round(y / hyp, 3)
        cos_v = round(x / hyp, 3)
        if r.random() < 0.5:
            # Given sin theta = y/hyp in quad -> find cos theta
            corr, wrongs = numeric_distractors(
                cos_v,
                decimals=3,
                custom_vals=[round(-cos_v, 3), round(sin_v, 3), round(y / x, 3), round(hyp / x, 3)],
            )
            return add_q(
                "easy",
                "CAST Diagram & Ratios",
                f"If $\\sin\\theta = {fmt_num(sin_v, 3)}$ and ${interval}$, calculate $\\cos\\theta$ (to 3 d.p.).",
                corr,
                wrongs,
                f"In Quadrant {quad}, $x = {x}$, $y = {y}$, $r = {hyp}$, so $\\cos\\theta = x/r = {corr}$.",
                "Routine Procedures",
            )
        tan_v = round(y / x, 3)
        corr, wrongs = numeric_distractors(
            tan_v,
            decimals=3,
            custom_vals=[round(-tan_v, 3), round(x / y, 3), round(sin_v, 3), round(cos_v, 3)],
        )
        return add_q(
            "easy",
            "CAST Diagram & Ratios",
            f"Given $\\cos\\theta = {fmt_num(cos_v, 3)}$ with ${interval}$, calculate $\\tan\\theta$ (to 3 d.p.).",
            corr,
            wrongs,
            f"In Quadrant {quad}, $x = {x}$, $y = {y}$, so $\\tan\\theta = y/x = {corr}$.",
            "Routine Procedures",
        )

    def b_easy_basic_trig_eq(r: random.Random) -> bool:
        fn = r.choice(["sin", "cos", "tan"])
        rhs = round(r.uniform(0.25, 0.92), 2) if fn != "tan" else round(r.uniform(0.4, 2.8), 2)
        ref = math.degrees(math.asin(rhs) if fn == "sin" else (math.acos(rhs) if fn == "cos" else math.atan(rhs)))
        if fn == "sin":
            a1, a2 = round(ref, 1), round(180.0 - ref, 1)
        elif fn == "cos":
            a1, a2 = round(ref, 1), round(360.0 - ref, 1)
        else:
            a1, a2 = round(ref, 1), round(180.0 + ref, 1)
        ans = f"{fmt_num(a1, 1)}° and {fmt_num(a2, 1)}°"
        cands = [
            f"{fmt_num(a1, 1)}° only",
            f"{fmt_num(a1, 1)}° and {fmt_num(360 - a1, 1)}°",
            f"{fmt_num(a1, 1)}° and {fmt_num(180 + a1, 1)}°",
            f"{fmt_num(a1, 1)}° and {fmt_num(180 - a1, 1)}°",
            f"{fmt_num(90 - a1, 1)}° and {fmt_num(270 - a1, 1)}°",
            f"{fmt_num(a1 + 5, 1)}° and {fmt_num(a2 + 5, 1)}°",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "easy",
            "Trigonometric Equations",
            f"Solve for $\\theta \\in [0^\\circ; 360^\\circ]$ (to 1 d.p.): $\\{fn}\\theta = {fmt_num(rhs, 2)}$.",
            corr,
            wrongs,
            f"Reference angle $= {fmt_num(a1, 1)}^\\circ$. Using positive quadrants for $\\{fn}\\theta$ gives {corr}.",
            "Routine Procedures",
        )

    # ---------------- MEDIUM ----------------
    def b_med_cosine_rule_side(r: random.Random) -> bool:
        b = r.randint(10, 45)
        c = r.randint(12, 48)
        ang_a = r.randint(28, 125)
        a_side = round(math.sqrt(b * b + c * c - 2 * b * c * math.cos(math.radians(ang_a))), 2)
        wrong_plus = round(math.sqrt(b * b + c * c + 2 * b * c * math.cos(math.radians(ang_a))), 2)
        wrong_pyth = round(math.hypot(b, c), 2)
        corr, wrongs = numeric_distractors(
            a_side,
            decimals=2,
            unit="m",
            custom_vals=[wrong_plus, wrong_pyth, round(a_side * a_side, 1), round(a_side + 4.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Cosine Rule",
            f"In structural truss triangle $ABC$, $b = {b}$ m, $c = {c}$ m, and included angle $\\hat{{A}} = {ang_a}^\\circ$. Calculate side length $a$ (to 2 d.p.).",
            corr,
            wrongs,
            f"$a^2 = {b}^2 + {c}^2 - 2({b})({c})\\cos({ang_a}^\\circ) \\implies a = {corr}$.",
            "Routine Procedures",
        )

    def b_med_sine_rule_side(r: random.Random) -> bool:
        ang_a = r.randint(25, 75)
        ang_b = r.randint(30, 85)
        a_side = r.randint(12, 55)
        b_side = round(a_side * math.sin(math.radians(ang_b)) / math.sin(math.radians(ang_a)), 2)
        wrong_flip = round(a_side * math.sin(math.radians(ang_a)) / math.sin(math.radians(ang_b)), 2)
        corr, wrongs = numeric_distractors(
            b_side,
            decimals=2,
            unit="m",
            custom_vals=[wrong_flip, round(b_side * 1.5, 2), round(max(1.0, b_side - 4.0), 2), round(a_side + 5.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Sine Rule",
            f"In triangle $PQR$, $\\hat{{P}} = {ang_a}^\\circ$, $\\hat{{Q}} = {ang_b}^\\circ$, and side $p = {a_side}$ m. Calculate side $q$ (to 2 d.p.).",
            corr,
            wrongs,
            f"By the sine rule: $q = \\dfrac{{{a_side}\\sin({ang_b}^\\circ)}}{{\\sin({ang_a}^\\circ)}} = {corr}$.",
            "Routine Procedures",
        )

    def b_med_area_rule(r: random.Random) -> bool:
        b = r.randint(12, 50)
        c = r.randint(14, 55)
        ang = r.randint(25, 130)
        area = round(0.5 * b * c * math.sin(math.radians(ang)), 2)
        corr, wrongs = numeric_distractors(
            area,
            decimals=2,
            unit="m²",
            custom_vals=[round(b * c * math.sin(math.radians(ang)), 2), round(0.5 * b * c * math.cos(math.radians(ang)), 2), round(0.5 * b * c, 2), round(area + 20.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Area Rule",
            f"A triangular roof truss panel has adjacent sides ${b}$ m and ${c}$ m enclosing an angle of ${ang}^\\circ$. Calculate its area (to 2 d.p.).",
            corr,
            wrongs,
            f"Area $= \\frac{{1}}{{2}}bc\\sin A = 0.5 \\times {b} \\times {c} \\times \\sin({ang}^\\circ) = {fmt_num(area, 2)}\\text{{ m}}^2$.",
            "Routine Procedures",
        )

    def b_med_trig_identity_eval(r: random.Random) -> bool:
        a = r.randint(2, 85)
        b = r.randint(2, 45)
        variant = r.choice([1, 2, 3, 4])
        if variant == 1:
            ans = float(a)
            q_txt = f"Simplify the trigonometric expression: ${a}\\sec^2\\theta - {a}\\tan^2\\theta$."
            exp = f"Factor out {a}: ${a}(\\sec^2\\theta - \\tan^2\\theta) = {a}(1) = {a}$."
        elif variant == 2:
            ans = float(a)
            q_txt = f"Simplify completely for all valid angles $\\theta$: $\\dfrac{{{a}(1 - \\cos^2\\theta)}}{{\\sin^2\\theta}}$."
            exp = f"Since $1 - \\cos^2\\theta = \\sin^2\\theta$, the expression equals ${a}$."
        elif variant == 3:
            ans = float(-a)
            q_txt = f"Simplify completely: ${a}\\tan^2\\theta - {a}\\sec^2\\theta$."
            exp = f"Using $1 + \\tan^2\\theta = \\sec^2\\theta$, $\\tan^2\\theta - \\sec^2\\theta = -1$, so result is $-{a}$."
        else:
            ans = float(a + b)
            q_txt = f"Simplify: ${a}(\\sin^2\\theta + \\cos^2\\theta) + {b}(\\sec^2\\theta - \\tan^2\\theta)$."
            exp = f"Since $\\sin^2\\theta + \\cos^2\\theta = 1$ and $\\sec^2\\theta - \\tan^2\\theta = 1$, the value is ${a} + {b} = {a + b}$."
        corr, wrongs = numeric_distractors(ans, decimals=0, custom_vals=[0, 1, -1, a + 1, a * 2, -a - b])
        return add_q("medium", "Trigonometric Identities", q_txt, corr, wrongs, exp, "Routine Procedures")

    def b_med_reduction_special(r: random.Random) -> bool:
        deg = r.choice([d for d in range(95, 355) if d not in (180, 270)])
        fn = r.choice(["sin", "cos", "tan"])
        rad = math.radians(deg)
        val = math.sin(rad) if fn == "sin" else (math.cos(rad) if fn == "cos" else math.tan(rad))
        val_r = round(val, 3)
        corr, wrongs = numeric_distractors(
            val_r,
            decimals=3,
            custom_vals=[round(-val_r, 3), round(val_r * 0.5, 3), 0.5, -0.5, 0.866, -0.866, 0.707],
        )
        return add_q(
            "medium",
            "Reduction Formulae",
            f"Evaluate $\\{fn}({deg}^\\circ)$ (correct to 3 decimal places) and verify its CAST quadrant sign.",
            corr,
            wrongs,
            f"Reducing ${deg}^\\circ$ to its acute reference angle in the appropriate CAST quadrant yields {corr}.",
            "Knowledge",
        )

    # ---------------- HARD ----------------
    def b_hard_trig_eq_linear_inside(r: random.Random) -> bool:
        # Solve a*cos(theta) + b = 0 or tan(2*theta) = k for smallest positive root [0, 360]
        a = r.randint(2, 6)
        b = r.randint(1, a - 1)
        sign = r.choice([-1, 1])
        # a*sin(theta) = sign * b  -> if cos, handle cleanly
        fn = r.choice(["sin", "cos"])
        val = (sign * b) / a
        if fn == "cos":
            base_ang = math.degrees(math.acos(abs(val)))
            roots = (round(base_ang, 1), round(360.0 - base_ang, 1)) if sign > 0 else (round(180.0 - base_ang, 1), round(180.0 + base_ang, 1))
        else:
            base_ang = math.degrees(math.asin(abs(val)))
            roots = (round(base_ang, 1), round(180.0 - base_ang, 1)) if sign > 0 else (round(180.0 + base_ang, 1), round(360.0 - base_ang, 1))
        ans = f"{fmt_num(roots[0], 1)}° and {fmt_num(roots[1], 1)}°"
        cands = [
            f"{fmt_num(roots[0], 1)}° only",
            f"{fmt_num(base_ang, 1)}° and {fmt_num(360 - base_ang, 1)}°",
            f"{fmt_num(base_ang, 1)}° and {fmt_num(180 - base_ang, 1)}°",
            f"{fmt_num(180 - base_ang, 1)}° and {fmt_num(360 - base_ang, 1)}°",
            f"{fmt_num(roots[0] + 10, 1)}° and {fmt_num(roots[1] - 10, 1)}°",
            f"{fmt_num(90 - base_ang, 1)}° and {fmt_num(270 - base_ang, 1)}°",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        rhs_op = f"- {b}" if sign > 0 else f"+ {b}"
        return add_q(
            "hard",
            "Trigonometric Equations",
            f"Solve for $\\theta \\in [0^\\circ; 360^\\circ]$ (to 1 d.p.): ${a}\\{fn}\\theta {rhs_op} = 0$.",
            corr,
            wrongs,
            f"$\\{fn}\\theta = {fmt_num(val, 4)}$. Reference angle is ${fmt_num(base_ang, 1)}^\\circ$, giving solutions {corr}.",
            "Complex Procedures",
        )

    def b_hard_3d_tower_surveying(r: random.Random) -> bool:
        # Vertical mast PT of height h. Points Q and R on horizontal ground.
        # Angle of elevation from Q to T = elev. In ground triangle PQR, PR = dist_pr? Wait: given QR = d_qr, Q^ = ang_q, R^ = ang_r -> find PQ by sine rule, then h = PQ * tan(elev)
        d_qr = r.randint(25, 120)
        ang_q = r.randint(32, 68)
        ang_r = r.randint(35, 72)
        ang_p = 180 - ang_q - ang_r
        elev = r.randint(18, 48)
        pq = d_qr * math.sin(math.radians(ang_r)) / math.sin(math.radians(ang_p))
        h = round(pq * math.tan(math.radians(elev)), 2)
        wrong_sin = round(pq * math.sin(math.radians(elev)), 2)
        wrong_flip = round((d_qr * math.sin(math.radians(ang_q)) / math.sin(math.radians(ang_p))) * math.tan(math.radians(elev)), 2)
        corr, wrongs = numeric_distractors(
            h,
            decimals=2,
            unit="m",
            custom_vals=[wrong_sin, wrong_flip, round(pq, 2), round(h * 1.5, 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "2D & 3D Heights and Distances",
            f"A vertical radio mast $TP$ stands at $P$ on horizontal ground $PQR$. Surveyors measure base $QR = {d_qr}$ m, $\\angle PQR = {ang_q}^\\circ$, $\\angle PRQ = {ang_r}^\\circ$, and the angle of elevation of top $T$ from $Q$ as ${elev}^\\circ$. Calculate the mast height $TP$ (to 2 d.p.).",
            corr,
            wrongs,
            f"$\\angle QPR = {ang_p}^\\circ$. By the sine rule in $\\triangle PQR$, $PQ = {fmt_num(pq, 2)}$ m. Thus $TP = PQ\\tan({elev}^\\circ) = {corr}$.",
            "Problem Solving",
        )

    def b_hard_cosine_rule_angle(r: random.Random) -> bool:
        a = r.randint(12, 32)
        b = r.randint(14, 34)
        c = r.randint(abs(a - b) + 4, a + b - 4)
        cos_c = (a * a + b * b - c * c) / (2.0 * a * b)
        ang_c = round(math.degrees(math.acos(max(-0.999, min(0.999, cos_c)))), 1)
        wrong_sign = round(math.degrees(math.acos(max(-0.999, min(0.999, -cos_c)))), 1)
        corr, wrongs = numeric_distractors(
            ang_c,
            decimals=1,
            unit="°",
            custom_vals=[wrong_sign, round(180.0 - ang_c, 1), round(ang_c / 2.0, 1), round(ang_c + 12.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Cosine Rule",
            f"A triangular steel gusset plate has side lengths $a = {a}$ cm, $b = {b}$ cm, and $c = {c}$ cm. Calculate the size of angle $\\hat{{C}}$ opposite side $c$ (to 1 d.p.).",
            corr,
            wrongs,
            f"$\\cos C = \\dfrac{{{a}^2 + {b}^2 - {c}^2}}{{2({a})({b})}} = {fmt_num(cos_c, 4)} \\implies \\hat{{C}} = {corr}$.",
            "Complex Procedures",
        )

    def b_hard_trig_graph_range(r: random.Random) -> bool:
        func = r.choice(["sin", "cos"])
        amp = r.randint(2, 18) * r.choice([-1, 1])
        k = r.choice([1, 2, 3, 4, 5])
        q_shift = r.choice([i for i in range(-18, 19) if i != 0])
        lo = q_shift - abs(amp)
        hi = q_shift + abs(amp)
        ans = f"[{lo}; {hi}]"
        cands = [
            f"[{-abs(amp)}; {abs(amp)}]",
            f"[{lo - 1}; {hi + 1}]",
            f"[{min(0, q_shift)}; {hi}]",
            f"[{lo}; {abs(amp)}]",
            f"[{-hi}; {-lo}]",
            f"({lo}; {hi})",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        q_s = f" + {q_shift}" if q_shift > 0 else f" - {abs(q_shift)}"
        diag = {
            "type": "trig_graph",
            "config": {
                "func": func,
                "a": amp,
                "k": k,
                "title": "Shifted Trigonometric Graph",
            },
        }
        return add_q(
            "hard",
            "Trigonometric Graphs",
            f"Determine the range of $f(x) = {amp}\\,{func}({k}x){q_s}$.",
            corr,
            wrongs,
            f"Since $\\{func}({k}x) \\in [-1; 1]$, multiplying by ${abs(amp)}$ and shifting by ${q_shift}$ yields $[{q_shift}-{abs(amp)}; {q_shift}+{abs(amp)}] = {corr}$.",
            "Complex Procedures",
            diagram=diag,
        )

    builders = {
        "easy": [
            b_easy_reciprocal_eval,
            b_easy_trig_graph_amp_period,
            b_easy_pythagoras_cast,
            b_easy_basic_trig_eq,
        ],
        "medium": [
            b_med_cosine_rule_side,
            b_med_sine_rule_side,
            b_med_area_rule,
            b_med_trig_identity_eval,
            b_med_reduction_special,
        ],
        "hard": [
            b_hard_trig_eq_linear_inside,
            b_hard_3d_tower_surveying,
            b_hard_cosine_rule_angle,
            b_hard_trig_graph_range,
        ],
    }

    run_balanced_builders(builders, targets, counts, rng)
    return questions


def main() -> None:
    qs = generate()
    out_file = os.path.join(_HERE, "paper2_tech_trig.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(qs)} Technical Math Trigonometry questions -> {out_file}")


if __name__ == "__main__":
    main()
