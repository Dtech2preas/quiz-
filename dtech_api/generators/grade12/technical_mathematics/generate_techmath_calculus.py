"""CAPS Grade 12 Technical Mathematics — Paper 1: Differential & Integral Calculus & Optimization."""

from __future__ import annotations

import json
import os
import random
import sys
from typing import Any, Dict, List

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from _techmath_common import (  # noqa: E402
    expr_distractors,
    fmt_cubic,
    fmt_lin,
    fmt_num,
    fmt_quad,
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
        questions, seen_texts, counts, targets, "Calculus & Integration", "Paper 1"
    )

    # ---------------- EASY ----------------
    def b_easy_power_rule(r: random.Random) -> bool:
        a = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        b = r.randint(-9, 9)
        c = r.randint(-12, 12)
        d = r.randint(-15, 15)
        f_str = fmt_cubic(a, b, c, d)
        ans = fmt_quad(3 * a, 2 * b, c)
        cands = [
            fmt_quad(a, b, c),
            fmt_quad(3 * a, b, c),
            fmt_quad(3 * a, 2 * b, d),
            fmt_quad(a * 2, 2 * b, c),
            fmt_quad(-3 * a, 2 * b, c),
            fmt_quad(3 * a, 2 * b, c + 1),
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "easy",
            "Differentiation Rules",
            f"Determine $f'(x)$ if $f(x) = {f_str}$.",
            corr,
            wrongs,
            f"Applying the power rule $\\frac{{d}}{{dx}}(x^n) = nx^{{n-1}}$ term-by-term gives $f'(x) = {corr}$.",
            "Knowledge",
        )

    def b_easy_deriv_at_point(r: random.Random) -> bool:
        a = r.choice([-3, -2, -1, 1, 2, 3])
        b = r.randint(-8, 8)
        c = r.randint(-10, 10)
        x0 = r.randint(-4, 4)
        val = 3 * a * x0 * x0 + 2 * b * x0 + c
        f_str = fmt_cubic(a, b, c, r.randint(-5, 5))
        corr, wrongs = numeric_distractors(
            float(val),
            decimals=0,
            custom_vals=[a * x0 ** 3 + b * x0 ** 2 + c * x0, 6 * a * x0 + 2 * b, -val, val + 3, val - 3],
        )
        return add_q(
            "easy",
            "Gradient at a Point",
            f"Calculate the gradient of the tangent to $f(x) = {f_str}$ at $x = {x0}$.",
            corr,
            wrongs,
            f"$f'(x) = {fmt_quad(3*a, 2*b, c)}$, so $f'({x0}) = {corr}$.",
            "Routine Procedures",
        )

    def b_easy_avg_gradient(r: random.Random) -> bool:
        a = r.choice([-2, -1, 1, 2, 3])
        b = r.randint(-6, 6)
        c = r.randint(-8, 8)
        x1 = r.randint(-4, 3)
        x2 = x1 + r.randint(2, 5)
        y1 = a * x1 * x1 + b * x1 + c
        y2 = a * x2 * x2 + b * x2 + c
        avg = (y2 - y1) / (x2 - x1)
        f_str = fmt_quad(a, b, c)
        corr, wrongs = numeric_distractors(
            avg,
            decimals=None,
            custom_vals=[y2 - y1, 2 * a * x1 + b, 2 * a * x2 + b, -avg, avg + 2],
        )
        return add_q(
            "easy",
            "Average Gradient",
            f"Calculate the average gradient of $f(x) = {f_str}$ between $x = {x1}$ and $x = {x2}$.",
            corr,
            wrongs,
            f"Average gradient $= \\dfrac{{f({x2}) - f({x1})}}{{{x2} - ({x1})}} = \\dfrac{{{y2} - ({y1})}}{{{x2 - x1}}} = {corr}$.",
            "Routine Procedures",
        )

    def b_easy_indefinite_integral(r: random.Random) -> bool:
        # Choose coefficients divisible by 3 and 2 for clean antiderivative
        a3 = r.choice([-3, -2, -1, 1, 2, 3])
        b2 = r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
        c1 = r.randint(-8, 8)
        a_in, b_in = 3 * a3, 2 * b2
        ig_str = fmt_quad(a_in, b_in, c1)
        anti = fmt_cubic(a3, b2, c1, 0) + " + C"
        cands = [
            fmt_cubic(a_in, b_in, c1, 0) + " + C",
            fmt_cubic(a3, b2, c1, 0),
            fmt_quad(2 * a_in, b_in, 0) + " + C",
            fmt_cubic(-a3, b2, c1, 0) + " + C",
            fmt_cubic(a3, -b2, c1, 0) + " + C",
            fmt_cubic(a3 + 1, b2, c1, 0) + " + C",
        ]
        corr, wrongs = expr_distractors(anti, cands)
        return add_q(
            "easy",
            "Indefinite Integration",
            f"Determine $\\int ({ig_str})\\,dx$.",
            corr,
            wrongs,
            f"Integrate term-by-term using $\\int x^n\\,dx = \\frac{{x^{{n+1}}}}{{n+1}} + C$ to get ${corr}$.",
            "Knowledge",
        )

    def b_easy_second_deriv(r: random.Random) -> bool:
        a = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        b = r.randint(-10, 10)
        c = r.randint(-12, 12)
        d = r.randint(-12, 12)
        f_str = fmt_cubic(a, b, c, d)
        ans = fmt_lin(6 * a, 2 * b)
        cands = [
            fmt_lin(3 * a, 2 * b),
            fmt_lin(6 * a, b),
            fmt_quad(3 * a, 2 * b, c),
            fmt_lin(-6 * a, 2 * b),
            fmt_lin(6 * a, -2 * b),
            fmt_lin(6 * a, 2 * b + 3),
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "easy",
            "Second Derivative",
            f"Determine $f''(x)$ if $f(x) = {f_str}$.",
            corr,
            wrongs,
            f"$f'(x) = {fmt_quad(3*a, 2*b, c)}$; differentiating again yields $f''(x) = {corr}$.",
            "Knowledge",
        )

    # ---------------- MEDIUM ----------------
    def b_med_negative_exponent_deriv(r: random.Random) -> bool:
        k = r.choice([-6, -5, -4, -3, -2, 2, 3, 4, 5, 6])
        n = r.choice([1, 2, 3])
        m = r.choice([2, 3, 4])
        c = r.randint(-7, 7)
        x0 = r.choice([1, 2])
        # f(x) = k / x^n + m*x^2 + c -> evaluate f'(x0) cleanly!
        # Wait: for integer/clean decimal, k * (-n) / x0^(n+1) + 2*m*x0
        val = round(-k * n / (x0 ** (n + 1)) + 2 * m * x0, 2)
        corr, wrongs = numeric_distractors(
            val,
            decimals=None,
            custom_vals=[
                round(k * n / (x0 ** (n + 1)) + 2 * m * x0, 2),
                round(-k * n / (x0 ** n) + 2 * m * x0, 2),
                round(-k / (x0 ** (n + 1)) + 2 * m * x0, 2),
                -val,
                val + 2,
            ],
        )
        m_part = fmt_quad(m, 0, c)
        return add_q(
            "medium",
            "Negative Indices Differentiation",
            f"Given $f(x) = \\dfrac{{{k}}}{{x^{{{n}}}}} + {m_part}$ (if terms combine, treat directly), calculate $f'({x0})$.",
            corr,
            wrongs,
            f"Rewrite $k/x^{n}$ as ${k}x^{{-{n}}}$. Then $f'(x) = {-k*n}x^{{-{n+1}}} + {2*m}x$, so $f'({x0}) = {corr}$.",
            "Routine Procedures",
        )

    def b_med_tangent_equation(r: random.Random) -> bool:
        a = r.choice([-2, -1, 1, 2])
        b = r.randint(-5, 5)
        c = r.randint(-6, 6)
        d = r.randint(-8, 8)
        x0 = r.randint(-2, 3)
        y0 = a * x0 ** 3 + b * x0 ** 2 + c * x0 + d
        m_t = 3 * a * x0 * x0 + 2 * b * x0 + c
        c_t = y0 - m_t * x0
        ans = f"y = {fmt_lin(m_t, c_t)}"
        cands = [
            f"y = {fmt_lin(m_t, -c_t)}",
            f"y = {fmt_lin(-m_t, c_t)}",
            f"y = {fmt_lin(m_t, y0)}",
            f"y = {fmt_lin(m_t + 2, c_t)}",
            f"y = {fmt_lin(m_t, c_t + 3)}",
            f"y = {fmt_lin(m_t, c_t - 3)}",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        f_str = fmt_cubic(a, b, c, d)
        return add_q(
            "medium",
            "Equation of Tangent",
            f"Find the equation of the tangent to the curve $f(x) = {f_str}$ at $x = {x0}$.",
            corr,
            wrongs,
            f"$f({x0}) = {y0}$ and $f'({x0}) = {m_t}$. Substituting into $y - {y0} = {m_t}(x - ({x0}))$ gives ${corr}$.",
            "Routine Procedures",
        )

    def b_med_definite_integral(r: random.Random) -> bool:
        a3 = r.choice([-2, -1, 1, 2])
        b2 = r.randint(-4, 4)
        c1 = r.randint(-6, 6)
        low = r.randint(-2, 1)
        high = low + r.randint(2, 4)
        F = lambda x: a3 * (x ** 3) + b2 * (x ** 2) + c1 * x
        area = F(high) - F(low)
        ig_str = fmt_quad(3 * a3, 2 * b2, c1)
        corr, wrongs = numeric_distractors(
            float(area),
            decimals=0,
            custom_vals=[F(high) + F(low), F(low) - F(high), -area, area + 4, area - 4],
        )
        return add_q(
            "medium",
            "Definite Integration",
            f"Evaluate the definite integral: $\\int_{{{low}}}^{{{high}}} ({ig_str})\\,dx$.",
            corr,
            wrongs,
            f"Antiderivative $F(x) = {fmt_cubic(a3, b2, c1, 0)}$. $F({high}) - F({low}) = {F(high)} - ({F(low)}) = {corr}$.",
            "Routine Procedures",
        )

    def b_med_cubic_turning_x(r: random.Random) -> bool:
        # Build f'(x) = 3a(x - r1)(x - r2) where r1 != r2
        a = r.choice([-1, 1])
        r1 = r.randint(-5, 3)
        r2 = r1 + r.choice([2, 4, 6])
        # (x - r1)(x - r2) = x^2 - (r1 + r2)x + r1*r2
        # f'(x) = 3a x^2 - 3a(r1+r2)x + 3a*r1*r2
        # To get integer cubic coeffs: f(x) = a x^3 + b x^2 + c x + d where 2b = -3a(r1+r2) -> require (r1+r2) even!
        b = (-3 * a * (r1 + r2)) // 2
        c = 3 * a * r1 * r2
        d = r.randint(-10, 10)
        f_str = fmt_cubic(a, b, c, d)
        ans = f"x = {r1} and x = {r2}"
        cands = [
            f"x = {-r1} and x = {-r2}",
            f"x = {r1} and x = {-r2}",
            f"x = {-r1} and x = {r2}",
            f"x = {(r1 + r2) // 2} only",
            f"x = {r1 + 1} and x = {r2 + 1}",
            f"x = {r1 - 1} and x = {r2}",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        diag = {
            "type": "cubic_graph",
            "config": {
                "a_sign": a,
                "show_coords": False,
                "show_inflection": False,
                "title": f"f(x) = {f_str}",
            },
        }
        return add_q(
            "medium",
            "Cubic Stationary Points",
            f"Find the x-coordinates of the turning points of $f(x) = {f_str}$.",
            corr,
            wrongs,
            f"Set $f'(x) = {fmt_quad(3*a, 2*b, c)} = 0$, which factors to yield {corr}.",
            "Routine Procedures",
            diagram=diag,
        )

    def b_med_kinematics(r: random.Random) -> bool:
        a = r.choice([-2, -1, 1, 2, 3])
        b = r.randint(-6, 10)
        c = r.randint(1, 12)
        d = r.randint(0, 10)
        t_val = r.randint(1, 5)
        ask_acc = r.random() < 0.5
        s_str = fmt_cubic(a, b, c, d, var="t")
        if ask_acc:
            acc = 6 * a * t_val + 2 * b
            corr, wrongs = numeric_distractors(
                float(acc),
                decimals=0,
                unit="m/s²",
                custom_vals=[3 * a * t_val * t_val + 2 * b * t_val + c, 6 * a * t_val, -acc, acc + 4],
            )
            return add_q(
                "medium",
                "Rates of Change (Kinematics)",
                f"A component moves with displacement $s(t) = {s_str}$ metres after $t$ seconds. Calculate its acceleration at $t = {t_val}$ s.",
                corr,
                wrongs,
                f"$v(t) = s'(t) = {fmt_quad(3*a, 2*b, c, 't')}$ and $a(t) = s''(t) = {fmt_lin(6*a, 2*b, 't')}$, so $a({t_val}) = {corr}$.",
                "Routine Procedures",
            )
        vel = 3 * a * t_val * t_val + 2 * b * t_val + c
        corr, wrongs = numeric_distractors(
            float(vel),
            decimals=0,
            unit="m/s",
            custom_vals=[6 * a * t_val + 2 * b, a * t_val ** 3 + b * t_val ** 2 + c * t_val + d, -vel, vel + 5],
        )
        return add_q(
            "medium",
            "Rates of Change (Kinematics)",
            f"Displacement is given by $s(t) = {s_str}$ metres. Determine the instantaneous velocity at $t = {t_val}$ s.",
            corr,
            wrongs,
            f"$v(t) = s'(t) = {fmt_quad(3*a, 2*b, c, 't')}$, so $v({t_val}) = {corr}$.",
            "Routine Procedures",
        )

    # ---------------- HARD ----------------
    def b_hard_inflection_point(r: random.Random) -> bool:
        a = r.choice([-2, -1, 1, 2])
        x_inf = r.randint(-4, 4)
        # f''(x) = 6ax + 2b = 0 -> b = -3*a*x_inf
        b = -3 * a * x_inf
        c = r.randint(-8, 8)
        d = r.randint(-8, 8)
        y_inf = a * x_inf ** 3 + b * x_inf ** 2 + c * x_inf + d
        f_str = fmt_cubic(a, b, c, d)
        ans = f"({x_inf}; {y_inf})"
        cands = [
            f"({-x_inf}; {y_inf})",
            f"({x_inf}; {-y_inf})",
            f"({y_inf}; {x_inf})",
            f"({x_inf + 1}; {y_inf})",
            f"({x_inf}; {y_inf + 2})",
            f"({x_inf - 1}; {y_inf - 2})",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        diag = {
            "type": "cubic_graph",
            "config": {
                "a_sign": a,
                "show_coords": False,
                "show_inflection": True,
                "title": f"Point of Inflection of f(x) = {f_str}",
            },
        }
        return add_q(
            "hard",
            "Inflection & Concavity",
            f"Determine the coordinates of the point of inflection of $f(x) = {f_str}$.",
            corr,
            wrongs,
            f"Setting $f''(x) = {fmt_lin(6*a, 2*b)} = 0$ gives $x = {x_inf}$ and $f({x_inf}) = {y_inf}$, so inflection point is {corr}.",
            "Complex Procedures",
            diagram=diag,
        )

    def b_hard_area_under_curve(r: random.Random) -> bool:
        # Bounded area above x-axis between roots x=0 and x=k: f(x) = a*x*(k - x) = -a*x^2 + a*k*x
        # Int_0^k (-a x^2 + a k x) dx = a*k^3 / 6
        a = r.choice([1, 2, 3, 6])
        k = r.choice([2, 3, 4, 6, 8, 9])
        if (a * k * k * k) % 6 != 0:
            k = 6
        area = (a * k * k * k) // 6
        f_str = fmt_quad(-a, a * k, 0)
        corr, wrongs = numeric_distractors(
            float(area),
            decimals=0,
            unit="units²",
            custom_vals=[area * 2, max(1, area // 2), a * k * k, area + 6, max(1, area - 3)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Area Under a Curve",
            f"Calculate the area enclosed between $f(x) = {f_str}$ and the x-axis from $x = 0$ to $x = {k}$.",
            corr,
            wrongs,
            f"$A = \\int_0^{{{k}}} ({f_str})\\,dx = \\left[{-a}x^3/3 + {a*k}x^2/2\\right]_0^{{{k}}} = {corr}$.",
            "Complex Procedures",
        )

    def b_hard_optimization_rect(r: random.Random) -> bool:
        # Three-sided fenced workshop/storage bay along a wall: L + 2W = P -> Max area = P^2 / 8
        w_opt = r.randint(5, 45)
        p = 4 * w_opt
        max_area = w_opt * (2 * w_opt)
        corr, wrongs = numeric_distractors(
            float(max_area),
            decimals=0,
            unit="m²",
            custom_vals=[round((p / 4.0) ** 2, 1), max_area * 2, w_opt * w_opt, max_area + 50, max(10, max_area - 40)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Optimization",
            f"A rectangular machine bay is enclosed using an existing factory wall on one side and ${p}$ m of safety fencing for the other three sides. Calculate the maximum possible floor area.",
            corr,
            wrongs,
            f"Perimeter $L + 2W = {p} \\implies A(W) = ({p} - 2W)W$. Setting $A'(W) = {p} - 4W = 0$ gives $W = {w_opt}$ m, $L = {2*w_opt}$ m, max $A = {corr}$.",
            "Problem Solving",
        )

    def b_hard_determine_cubic_coeffs(r: random.Random) -> bool:
        # Given f(x) = x^3 + ax^2 + bx + c passes through (0, c) and has turning point at x = tp1 and x = tp2
        tp1 = r.randint(-3, 1)
        tp2 = tp1 + r.choice([2, 4])
        # f'(x) = 3(x - tp1)(x - tp2) = 3x^2 - 3(tp1+tp2)x + 3*tp1*tp2 -> 2a = -3(tp1+tp2), b = 3*tp1*tp2
        a_val = (-3 * (tp1 + tp2)) // 2
        b_val = 3 * tp1 * tp2
        c_val = r.randint(-6, 6)
        if r.random() < 0.5:
            corr, wrongs = numeric_distractors(
                float(b_val),
                decimals=0,
                custom_vals=[-b_val, a_val, tp1 * tp2, b_val + 3, b_val - 3],
            )
            return add_q(
                "hard",
                "Curve Parameters",
                f"The cubic $f(x) = x^3 + ax^2 + bx + {c_val}$ has stationary points at $x = {tp1}$ and $x = {tp2}$. Determine the value of $b$.",
                corr,
                wrongs,
                f"Since $f'(x) = 3x^2 + 2ax + b = 3(x - ({tp1}))(x - ({tp2}))$, equating constant terms gives $b = 3({tp1})({tp2}) = {corr}$.",
                "Complex Procedures",
            )
        corr, wrongs = numeric_distractors(
            float(a_val),
            decimals=0,
            custom_vals=[-a_val, 2 * a_val, tp1 + tp2, a_val + 2, a_val - 2],
        )
        return add_q(
            "hard",
            "Curve Parameters",
            f"The cubic $f(x) = x^3 + ax^2 + bx + {c_val}$ has stationary points at $x = {tp1}$ and $x = {tp2}$. Determine the value of $a$.",
            corr,
            wrongs,
            f"$f'(x) = 3(x - ({tp1}))(x - ({tp2})) = 3x^2 - 3({tp1+tp2})x + {b_val}$. Equating $2a = {-3*(tp1+tp2)}$ gives $a = {corr}$.",
            "Complex Procedures",
        )

    builders = {
        "easy": [
            b_easy_power_rule,
            b_easy_deriv_at_point,
            b_easy_avg_gradient,
            b_easy_indefinite_integral,
            b_easy_second_deriv,
        ],
        "medium": [
            b_med_negative_exponent_deriv,
            b_med_tangent_equation,
            b_med_definite_integral,
            b_med_cubic_turning_x,
            b_med_kinematics,
        ],
        "hard": [
            b_hard_inflection_point,
            b_hard_area_under_curve,
            b_hard_optimization_rect,
            b_hard_determine_cubic_coeffs,
        ],
    }

    run_balanced_builders(builders, targets, counts, rng)
    return questions


def main() -> None:
    qs = generate()
    out_file = os.path.join(_HERE, "paper1_tech_calculus.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(qs)} Technical Math Calculus questions -> {out_file}")


if __name__ == "__main__":
    main()
