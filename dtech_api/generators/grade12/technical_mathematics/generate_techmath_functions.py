"""CAPS Grade 12 Technical Mathematics — Paper 1: Functions (Parabola, Hyperbola, Exponential/Log, Semi-Circle)."""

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
    fmt_quad,
    fmt_shift,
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
        questions, seen_texts, counts, targets, "Functions & Graphs", "Paper 1"
    )

    # ---------------- EASY ----------------
    def b_easy_parabola_tp(r: random.Random) -> bool:
        a = r.choice([-3, -2, -1, 1, 2, 3])
        p = r.choice([i for i in range(-9, 10) if i != 0])
        q = r.choice([i for i in range(-12, 13) if i != 0])
        # f(x) = a(x - p)^2 + q -> turning point (p; q)
        a_s = "" if a == 1 else ("-" if a == -1 else str(a))
        q_s = f" + {q}" if q > 0 else f" - {abs(q)}"
        ans = f"({p}; {q})"
        cands = [
            f"({-p}; {q})",
            f"({p}; {-q})",
            f"({-p}; {-q})",
            f"({q}; {p})",
            f"({p + 1}; {q})",
            f"({p}; {q + 2})",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "easy",
            "Quadratic Functions",
            f"Write down the coordinates of the turning point of $f(x) = {a_s}{fmt_shift('x', -p)}^2{q_s}$.",
            corr,
            wrongs,
            f"In vertex form $a(x - p)^2 + q$, the turning point is $(p; q) = {corr}$.",
            "Knowledge",
        )

    def b_easy_parabola_range(r: random.Random) -> bool:
        a = r.choice([-3, -2, -1, 1, 2, 3])
        p = r.randint(-7, 7)
        q = r.randint(-12, 12)
        b = -2 * a * p
        c = a * p * p + q
        eq_s = fmt_quad(a, b, c)
        ans = f"y >= {q}" if a > 0 else f"y <= {q}"
        opp = f"y <= {q}" if a > 0 else f"y >= {q}"
        cands = [
            opp,
            f"y >= {-q}" if a > 0 else f"y <= {-q}",
            f"y >= {p}" if a > 0 else f"y <= {p}",
            f"y > {q}" if a > 0 else f"y < {q}",
            f"y >= {c}" if a > 0 else f"y <= {c}",
            f"y >= {q + 2}" if a > 0 else f"y <= {q - 2}",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        diag = {
            "type": "cartesian_graph",
            "config": {
                "graph_type": "parabola",
                "turning_point": f"({p}; {q})",
                "y_intercept": str(c),
                "title": "Parabola f(x)",
            },
        }
        return add_q(
            "easy",
            "Quadratic Functions",
            f"Determine the range of $f(x) = {eq_s}$ (turning point at $({p}; {q})$).",
            corr,
            wrongs,
            f"Since $a = {a}$ ({'opens upward' if a > 0 else 'opens downward'}) and turning y-value is {q}, range is ${corr}$.",
            "Knowledge",
            diagram=diag,
        )

    def b_easy_hyperbola_asymptotes(r: random.Random) -> bool:
        a = r.choice([-6, -4, -3, -2, 2, 3, 4, 6])
        p = r.choice([i for i in range(-8, 9) if i != 0])
        q = r.choice([i for i in range(-8, 9) if i != 0])
        # f(x) = a / (x - p) + q -> asymptotes x = p and y = q
        denom = f"(x - {p})" if p > 0 else f"(x + {abs(p)})"
        q_s = f" + {q}" if q > 0 else f" - {abs(q)}"
        ans = f"x = {p}; y = {q}"
        cands = [
            f"x = {-p}; y = {q}",
            f"x = {p}; y = {-q}",
            f"x = {-p}; y = {-q}",
            f"x = {q}; y = {p}",
            f"x = {p + 1}; y = {q}",
            f"x = {p}; y = {q + 1}",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        diag = {
            "type": "hyperbola_graph",
            "config": {
                "p": p,
                "q": q,
                "title": "Rectangular Hyperbola",
            },
        }
        return add_q(
            "easy",
            "Hyperbolic Functions",
            f"State the equations of the vertical and horizontal asymptotes of $f(x) = \\dfrac{{{a}}}{{{denom}}}{q_s}$.",
            corr,
            wrongs,
            f"Denominator zero at $x = {p}$ (vertical asymptote) and vertical shift $q = {q}$ (horizontal asymptote).",
            "Knowledge",
            diagram=diag,
        )

    def b_easy_semicircle_domain(r: random.Random) -> bool:
        rad = r.randint(2, 55)
        r2 = rad * rad
        sign = r.choice(["", "-"])
        if r.random() < 0.5:
            ans = f"[-{rad}; {rad}]"
            cands = [
                f"[0; {rad}]",
                f"[-{r2}; {r2}]",
                f"(-{rad}; {rad})",
                f"[-{rad}; 0]",
                f"[-{rad + 1}; {rad + 1}]",
                f"[0; {r2}]",
            ]
            corr, wrongs = expr_distractors(ans, cands)
            return add_q(
                "easy",
                "Semi-Circle Functions",
                f"State the domain of the semi-circle function $y = {sign}\\sqrt{{{r2} - x^2}}$.",
                corr,
                wrongs,
                f"For real $y$, ${r2} - x^2 \\ge 0 \\implies -{rad} \\le x \\le {rad}$, so domain is ${corr}$.",
                "Knowledge",
            )
        ans = f"[0; {rad}]" if sign == "" else f"[-{rad}; 0]"
        cands = [
            f"[-{rad}; 0]" if sign == "" else f"[0; {rad}]",
            f"[-{rad}; {rad}]",
            f"[0; {r2}]",
            f"(-{rad}; {rad})",
            f"[0; {rad + 1}]",
            f"[-{rad - 1}; 0]",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "easy",
            "Semi-Circle Functions",
            f"State the range of the semi-circle function $y = {sign}\\sqrt{{{r2} - x^2}}$.",
            corr,
            wrongs,
            f"A radius $r = {rad}$ {'upper' if sign == '' else 'lower'} semi-circle centered at origin has range ${corr}$.",
            "Knowledge",
        )

    def b_easy_exp_asymptote_yint(r: random.Random) -> bool:
        a = r.choice([i for i in range(-8, 9) if i != 0])
        b = r.randint(2, 12)
        q = r.choice([i for i in range(-25, 26) if i != 0])
        yint = a + q
        q_s = f" + {q}" if q > 0 else f" - {abs(q)}"
        corr, wrongs = numeric_distractors(
            float(yint),
            decimals=0,
            custom_vals=[q, a, b + q, -yint, yint + 2],
        )
        diag = {
            "type": "exponential_log_graph",
            "config": {
                "base": b,
                "title": "Exponential Function Graph",
            },
        }
        return add_q(
            "easy",
            "Exponential Functions",
            f"Calculate the y-intercept value of $f(x) = {a}({b})^x{q_s}$.",
            corr,
            wrongs,
            f"At $x = 0$, $f(0) = {a}({b})^0 + ({q}) = {a} + ({q}) = {corr}$.",
            "Routine Procedures",
            diagram=diag,
        )

    # ---------------- MEDIUM ----------------
    def b_med_log_inverse_eval(r: random.Random) -> bool:
        base = r.randint(2, 12)
        x_in = r.randint(1, 5)
        a_mult = r.choice([1, 1, 2, 3, 4, 5])
        arg = a_mult * (base ** x_in)
        if a_mult == 1 and r.random() < 0.7:
            corr, wrongs = numeric_distractors(
                float(x_in),
                decimals=0,
                custom_vals=[arg, base, -x_in, x_in + 1, x_in + 2],
            )
            diag = {
                "type": "exponential_log_graph",
                "config": {
                    "base": base,
                    "title": f"f(x) = {base}^x and Inverse g(x)",
                },
            }
            return add_q(
                "medium",
                "Inverse & Logarithmic Functions",
                f"Given $f(x) = {base}^x$, evaluate its inverse $f^{{-1}}({arg})$.",
                corr,
                wrongs,
                f"$f^{{-1}}(x) = \\log_{{{base}}}(x)$, so $f^{{-1}}({arg}) = \\log_{{{base}}}({arg}) = {corr}$.",
                "Routine Procedures",
                diagram=diag,
            )
        if a_mult > 1:
            corr, wrongs = numeric_distractors(
                float(x_in),
                decimals=0,
                custom_vals=[x_in + 1, max(1, x_in - 1), a_mult, base, x_in * 2],
            )
            return add_q(
                "medium",
                "Inverse & Logarithmic Functions",
                f"Given $f(x) = {a_mult} \\cdot {base}^x$, determine the value of $f^{{-1}}({arg})$.",
                corr,
                wrongs,
                f"Solve ${a_mult} \\cdot {base}^y = {arg} \\implies {base}^y = {base**x_in} \\implies y = {corr}$.",
                "Routine Procedures",
            )
        ans = f"y = log_{base}(x)"
        cands = [
            f"y = log_x({base})",
            f"y = {base}^(-x)",
            f"y = ({base})x",
            f"y = -log_{base}(x)",
            f"y = 1 / ({base}^x)",
            f"y = log_{base}(x + 1)",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "medium",
            "Inverse & Logarithmic Functions",
            f"Determine the equation of $f^{{-1}}(x)$ in the form $y = \\dots$ if $f(x) = {base}^x$.",
            corr,
            wrongs,
            f"Swapping $x$ and $y$ in $y = {base}^x$ gives $x = {base}^y \\implies {corr}$.",
            "Routine Procedures",
        )

    def b_med_parabola_roots(r: random.Random) -> bool:
        a = r.choice([-2, -1, 1, 2, 3])
        r1 = r.randint(-7, 2)
        r2 = r1 + r.randint(2, 7)
        b = -a * (r1 + r2)
        c = a * r1 * r2
        eq_s = fmt_quad(a, b, c)
        ans = f"({r1}; 0) and ({r2}; 0)"
        cands = [
            f"({-r1}; 0) and ({-r2}; 0)",
            f"(0; {r1}) and (0; {r2})",
            f"({r1}; 0) and ({-r2}; 0)",
            f"({-r1}; 0) and ({r2}; 0)",
            f"({r1 + 1}; 0) and ({r2}; 0)",
            f"({r1}; 0) and ({r2 - 1}; 0)",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "medium",
            "Quadratic Functions",
            f"Find the x-intercepts of $f(x) = {eq_s}$.",
            corr,
            wrongs,
            f"Setting ${eq_s} = 0$ and factoring gives roots $x = {r1}$ and $x = {r2}$, so intercepts are {corr}.",
            "Routine Procedures",
        )

    def b_med_hyperbola_intercepts(r: random.Random) -> bool:
        # y = a / (x - p) + q, choose x_int cleanly by setting a = -q * (x0 - p)
        q = r.choice([i for i in range(-8, 9) if i != 0])
        p = r.choice([i for i in range(-12, 13) if i != 0])
        dx = r.choice([-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6])
        x_int = p + dx
        a = -q * dx
        denom = fmt_shift("x", -p)
        q_s = f" + {q}" if q > 0 else f" - {abs(q)}"
        corr, wrongs = numeric_distractors(
            float(x_int),
            decimals=0,
            custom_vals=[-x_int, p, q, p - dx, x_int + 2],
        )
        return add_q(
            "medium",
            "Hyperbolic Functions",
            f"Determine the x-coordinate of the x-intercept of $f(x) = \\dfrac{{{a}}}{{{denom}}}{q_s}$.",
            corr,
            wrongs,
            f"Set $y = 0$: $\\frac{{{a}}}{{x - ({p})}} = {-q} \\implies x - ({p}) = {dx} \\implies x = {corr}$.",
            "Routine Procedures",
        )

    def b_med_hyperbola_symm_axis(r: random.Random) -> bool:
        a = r.choice([-12, -9, -8, -6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 8, 9, 12])
        p = r.randint(-15, 15)
        q = r.randint(-15, 15)
        denom = fmt_shift("x", -p) if p != 0 else "x"
        q_s = (f" + {q}" if q > 0 else f" - {abs(q)}") if q != 0 else ""
        # Positive-slope axis of symmetry: y = (x - p) + q = x + (q - p)
        c_pos = q - p
        c_neg = q + p
        if r.random() < 0.5:
            c_part = f" + {c_pos}" if c_pos > 0 else (f" - {abs(c_pos)}" if c_pos < 0 else "")
            ans = f"y = x{c_part}"
            cands = [
                f"y = -x + {c_neg}" if c_neg >= 0 else f"y = -x - {abs(c_neg)}",
                f"y = x{' + ' + str(p + q) if p + q >= 0 else ' - ' + str(abs(p + q))}",
                f"y = x{' + ' + str(c_pos + 2) if c_pos + 2 >= 0 else ' - ' + str(abs(c_pos + 2))}",
                f"y = x{' + ' + str(p) if p >= 0 else ' - ' + str(abs(p))}",
                f"y = -x{c_part}",
                f"y = x - {abs(c_pos) + 3}",
            ]
            corr, wrongs = expr_distractors(ans, cands)
            slope_txt = "positive"
        else:
            c_part = f" + {c_neg}" if c_neg > 0 else (f" - {abs(c_neg)}" if c_neg < 0 else "")
            ans = f"y = -x{c_part}"
            cands = [
                f"y = x{' + ' + str(c_pos) if c_pos >= 0 else ' - ' + str(abs(c_pos))}",
                f"y = -x{' + ' + str(c_pos) if c_pos >= 0 else ' - ' + str(abs(c_pos))}",
                f"y = -x{' + ' + str(c_neg + 2) if c_neg + 2 >= 0 else ' - ' + str(abs(c_neg + 2))}",
                f"y = -x{' + ' + str(p) if p >= 0 else ' - ' + str(abs(p))}",
                f"y = x{c_part}",
                f"y = -x - {abs(c_neg) + 3}",
            ]
            corr, wrongs = expr_distractors(ans, cands)
            slope_txt = "negative"
        return add_q(
            "medium",
            "Hyperbolic Functions",
            f"Find the equation of the axis of symmetry with a {slope_txt} gradient for $f(x) = \\dfrac{{{a}}}{{{denom}}}{q_s}$.",
            corr,
            wrongs,
            f"The axes of symmetry have $m = \\pm 1$ and pass through asymptote intersection $({p}; {q})$, giving ${corr}$.",
            "Complex Procedures",
        )

    # ---------------- HARD ----------------
    def b_hard_parabola_from_tp_and_pt(r: random.Random) -> bool:
        a = r.choice([-3, -2, 2, 3])
        p = r.randint(-5, 5)
        q = r.randint(-8, 8)
        dx = r.choice([-3, -2, 2, 3])
        x_pt = p + dx
        y_pt = a * dx * dx + q
        b = -2 * a * p
        c = a * p * p + q
        ans = f"f(x) = {fmt_quad(a, b, c)}"
        cands = [
            f"f(x) = {fmt_quad(-a, b, c)}",
            f"f(x) = {fmt_quad(a, -b, c)}",
            f"f(x) = {fmt_quad(1, -2 * p, p * p + q)}",
            f"f(x) = {fmt_quad(a, b, q)}",
            f"f(x) = {fmt_quad(a + 1 if a != -1 else 2, b, c)}",
            f"f(x) = {fmt_quad(a, b, c + 3)}",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "hard",
            "Determining Function Equations",
            f"A parabola $f(x) = ax^2 + bx + c$ has its turning point at $({p}; {q})$ and passes through $({x_pt}; {y_pt})$. Determine the equation of $f(x)$.",
            corr,
            wrongs,
            f"Using $f(x) = a(x - ({p}))^2 + ({q})$, substituting $({x_pt}; {y_pt})$ gives $a = {a}$, expanding to ${corr}$.",
            "Complex Procedures",
        )

    def b_hard_semicircle_line_intersect(r: random.Random) -> bool:
        rad = r.randint(5, 32)
        r2 = rad * rad
        px_int = r.randint(-rad + 1, rad - 1)
        y_val = round(math.sqrt(r2 - px_int * px_int), 2)
        corr, wrongs = numeric_distractors(
            y_val,
            decimals=2,
            custom_vals=[round(-y_val, 2), round(float(rad - abs(px_int)), 2), round(math.sqrt(r2 + px_int * px_int), 2), round(y_val + 1.5, 2)],
        )
        return add_q(
            "hard",
            "Semi-Circle Intersection",
            f"The upper semi-circle $f(x) = \\sqrt{{{r2} - x^2}}$ intersects the vertical line $x = {px_int}$ at point $P({px_int}; y)$. Calculate $y$ (correct to 2 d.p.).",
            corr,
            wrongs,
            f"Substitute $x = {px_int}$ into $y = \\sqrt{{{r2} - ({px_int})^2}} = \\sqrt{{{r2 - px_int*px_int}}} = {corr}$ (positive since upper semi-circle).",
            "Complex Procedures",
        )

    def b_hard_exp_solve_k_and_eval(r: random.Random) -> bool:
        b = r.choice([2, 3, 4, 5])
        q = r.choice([i for i in range(-9, 10) if i != 0])
        x1 = r.randint(1, 3)
        a = r.choice([-3, -2, 2, 3, 4])
        y1 = a * (b ** x1) + q
        x_eval = x1 + 1
        y_eval = a * (b ** x_eval) + q
        corr, wrongs = numeric_distractors(
            float(y_eval),
            decimals=0,
            custom_vals=[y1 * b, a * (b ** x_eval), y_eval + q, -y_eval, y_eval + a],
        )
        q_s = f" + {q}" if q > 0 else f" - {abs(q)}"
        return add_q(
            "hard",
            "Determining Function Equations",
            f"The exponential graph $f(x) = a \\cdot {b}^x{q_s}$ passes through $({x1}; {y1})$. Determine the value of $f({x_eval})$.",
            corr,
            wrongs,
            f"Substitute $({x1}; {y1})$: ${y1} = a({b}^{{{x1}}}) + ({q}) \\implies a = {a}$. Therefore $f({x_eval}) = {a}({b}^{{{x_eval}}}) + ({q}) = {corr}$.",
            "Problem Solving",
        )

    def b_hard_parabola_line_avg_distance(r: random.Random) -> bool:
        # Vertical distance between f(x) = x^2 + bx + c and g(x) = mx + k at x = x0, or find x where f(x) = g(x)
        x1 = r.randint(-5, 1)
        x2 = x1 + r.randint(2, 6)
        m = r.randint(-3, 4)
        k = r.randint(-5, 6)
        # f(x) - g(x) = (x - x1)(x - x2) = x^2 - (x1+x2)x + x1*x2
        b = m - (x1 + x2)
        c = k + x1 * x2
        f_str = fmt_quad(1, b, c)
        g_str = fmt_quad(0, m, k)
        ans = f"x = {x1} and x = {x2}"
        cands = [
            f"x = {-x1} and x = {-x2}",
            f"x = {x1} and x = {-x2}",
            f"x = {-x1} and x = {x2}",
            f"x = {x1 + 1} and x = {x2}",
            f"x = {x1} and x = {x2 - 1}",
            f"x = {(x1 + x2)} only",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "hard",
            "Graph Intersections",
            f"Determine the x-coordinates of the points of intersection of $f(x) = {f_str}$ and $g(x) = {g_str}$.",
            corr,
            wrongs,
            f"Equate $f(x) = g(x)$ to get $x^2 - ({x1+x2})x + {x1*x2} = 0$, which factors as $(x - ({x1}))(x - ({x2})) = 0$, giving {corr}.",
            "Complex Procedures",
        )

    builders = {
        "easy": [
            b_easy_parabola_tp,
            b_easy_parabola_range,
            b_easy_hyperbola_asymptotes,
            b_easy_semicircle_domain,
            b_easy_exp_asymptote_yint,
        ],
        "medium": [
            b_med_log_inverse_eval,
            b_med_parabola_roots,
            b_med_hyperbola_intercepts,
            b_med_hyperbola_symm_axis,
        ],
        "hard": [
            b_hard_parabola_from_tp_and_pt,
            b_hard_semicircle_line_intersect,
            b_hard_exp_solve_k_and_eval,
            b_hard_parabola_line_avg_distance,
        ],
    }

    run_balanced_builders(builders, targets, counts, rng)
    return questions


def main() -> None:
    qs = generate()
    out_file = os.path.join(_HERE, "paper1_tech_functions.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(qs)} Technical Math Functions questions -> {out_file}")


if __name__ == "__main__":
    main()
