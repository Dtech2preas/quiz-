import json
import math
import os
import random

from _math_common import (
    fmt_cubic,
    fmt_frac,
    fmt_lin,
    fmt_quad,
    get_target_counts,
    make_adder,
    numeric_distractors,
    run_balanced_builders,
    unique_distractors,
)


def generate_math_calculus():
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen_texts = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen_texts, counts, targets, "Differential Calculus", "Paper 1")
    rng = random.Random(random.getrandbits(64))

    # ---------------- EASY ----------------
    def easy_limit_factor(r):
        a = r.choice([i for i in range(-18, 19) if i != 0])
        k = r.choice([1, 2, 3, 4, 5])
        # lim_{x -> a} (k*x^2 - k*a^2)/(x - a) = 2*k*a
        val = 2 * k * a
        ans, wrongs = numeric_distractors(val, decimals=0)
        num = fmt_quad(k, 0, -k * a * a)
        den = fmt_lin(1, -a)
        return add_q(
            "easy", "Limits",
            f"Evaluate: $\\lim_{{x \\to {a}}} \\frac{{{num}}}{{{den}}}$",
            ans, wrongs,
            f"Factorising the numerator gives $\\frac{{{k}({den})({fmt_lin(1, a)})}}{{{den}}} = {k}({fmt_lin(1, a)})$. Substituting $x = {a}$ yields ${val}$.",
            "Knowledge",
        )

    def easy_power_rule_poly(r):
        a = r.choice([-4, -3, -2, -1, 2, 3, 4, 5])
        b = r.choice([-7, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7])
        c = r.choice([-9, -6, -4, 3, 5, 7, 8, 9])
        d = r.randint(-12, 12)
        ans = f"$f'(x) = {fmt_quad(3 * a, 2 * b, c)}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$f'(x) = {fmt_quad(a, b, c)}$",
                f"$f'(x) = {fmt_quad(3 * a, b, c)}$",
                f"$f'(x) = {fmt_quad(3 * a, 2 * b, c + d if d != 0 else c + 1)}$",
                f"$f'(x) = {fmt_quad(2 * a, 2 * b, c)}$",
                f"$f'(x) = {fmt_quad(3 * a, -2 * b, c)}$",
            ],
        )
        return add_q(
            "easy", "Rules of Differentiation",
            f"Determine $f'(x)$ using rules of differentiation if $f(x) = {fmt_cubic(a, b, c, d)}$.",
            ans, wrongs,
            f"Differentiating term-by-term gives $f'(x) = {fmt_quad(3 * a, 2 * b, c)}$.",
            "Knowledge",
        )

    def easy_grad_at_point(r):
        a = r.choice([-3, -2, -1, 1, 2, 3, 4])
        b = r.randint(-9, 9)
        c = r.randint(-9, 9)
        x0 = r.randint(-6, 7)
        grad = 3 * a * x0 * x0 + 2 * b * x0 + c
        ans, wrongs = numeric_distractors(grad, decimals=0)
        return add_q(
            "easy", "Gradient at a Point",
            f"Calculate the gradient of the curve $f(x) = {fmt_cubic(a, b, c, 0)}$ at $x = {x0}$.",
            ans, wrongs,
            f"$f'(x) = {fmt_quad(3 * a, 2 * b, c)}$. At $x = {x0}$, $f'({x0}) = {grad}$.",
            "Knowledge",
        )

    def easy_avg_gradient_h(r):
        a = r.choice([-3, -2, -1, 1, 2, 3, 4])
        b = r.randint(-8, 8)
        x1 = r.randint(-6, 4)
        x2 = x1 + r.randint(2, 6)
        y1 = a * x1 * x1 + b * x1
        y2 = a * x2 * x2 + b * x2
        avg = fmt_frac(y2 - y1, x2 - x1)
        ans = f"${avg}$"
        wrongs = unique_distractors(
            ans,
            [
                f"${2 * a * x1 + b}$",
                f"${2 * a * x2 + b}$",
                f"${fmt_frac(y1 - y2, x2 - x1)}$",
                f"${y2 - y1}$",
                f"${fmt_frac(y2 + y1, x2 - x1)}$",
            ],
        )
        return add_q(
            "easy", "Average Gradient",
            f"Calculate the average gradient of $f(x) = {fmt_quad(a, b, 0)}$ between $x = {x1}$ and $x = {x2}$.",
            ans, wrongs,
            f"$\\frac{{f({x2}) - f({x1})}}{{{x2} - ({x1})}} = \\frac{{{y2} - ({y1})}}{{{x2 - x1}}} = {avg}$.",
            "Knowledge",
        )

    # ---------------- MEDIUM ----------------
    def med_first_principles(r):
        a = r.choice([-4, -3, -2, -1, 1, 2, 3, 4, 5])
        b = r.choice([i for i in range(-8, 9) if i != 0])
        c = r.randint(-9, 9)
        ans = f"$f'(x) = {fmt_lin(2 * a, b)}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$f'(x) = {fmt_lin(a, b)}$",
                f"$f'(x) = {fmt_lin(2 * a, -b)}$",
                f"$f'(x) = {fmt_lin(2 * a, c if c != b else b + 2)}$",
                f"$f'(x) = {fmt_lin(2 * a, b + 3)}$",
                f"$f'(x) = {fmt_lin(2 * a, 0)}$",
                f"$f'(x) = {fmt_quad(a, b, 0)}$",
            ],
        )
        return add_q(
            "medium", "First Principles",
            f"Determine $f'(x)$ from first principles if $f(x) = {fmt_quad(a, b, c)}$.",
            ans, wrongs,
            f"Using $\\lim_{{h\\to 0}} \\frac{{f(x+h)-f(x)}}{{h}}$ expands to $\\lim_{{h\\to 0}} ({fmt_lin(2 * a, b)} + {a}h) = {fmt_lin(2 * a, b)}$.",
            "Routine Procedures",
        )

    def med_diff_fraction_or_surd(r):
        # D_x[(a x^3 + b x^2 + c x) / x] or sqrt rewrite
        if r.random() < 0.5:
            a = r.choice([2, 3, 4, 5, -2, -3])
            b = r.choice([-6, -4, -3, -2, 2, 3, 5, 7])
            c = r.randint(-9, 9)
            if c == 0:
                return False
            ans = f"${fmt_lin(2 * a, b)}$"
            wrongs = unique_distractors(
                ans,
                [
                    f"${fmt_lin(a, b)}$",
                    f"${fmt_quad(3 * a, 2 * b, c)}$",
                    f"${fmt_lin(2 * a, -b)}$",
                    f"${fmt_lin(2 * a, c)}$",
                    f"${fmt_lin(2 * a, b + 2)}$",
                    f"${fmt_lin(3 * a, b)}$",
                ],
            )
            return add_q(
                "medium", "Rules of Differentiation",
                f"Determine $\\frac{{dy}}{{dx}}$ if $y = \\frac{{{fmt_cubic(a, b, c, 0)}}}{{x}}$ ($x \\neq 0$).",
                ans, wrongs,
                f"Divide first: $y = {fmt_quad(a, b, c)}$, so $\\frac{{dy}}{{dx}} = {fmt_lin(2 * a, b)}$.",
                "Routine Procedures",
            )
        # (px + q)(mx + n)
        p = r.choice([1, 2, 3])
        q = r.choice([-5, -3, -2, 2, 3, 4])
        m = r.choice([1, 2, 3])
        n = r.choice([-4, -3, -1, 1, 3, 5])
        A = p * m
        B = p * n + q * m
        ans = f"${fmt_lin(2 * A, B)}$"
        wrongs = unique_distractors(
            ans,
            [
                f"${p * m}$",
                f"${fmt_lin(A, B)}$",
                f"${fmt_lin(2 * A, -B)}$",
                f"${fmt_lin(2 * A, B + 2)}$",
                f"${fmt_lin(2 * A, B - 2)}$",
                f"${fmt_lin(A, B + 1)}$",
            ],
        )
        return add_q(
            "medium", "Rules of Differentiation",
            f"Evaluate $D_x\\left[({fmt_lin(p, q)})({fmt_lin(m, n)})\\right]$.",
            ans, wrongs,
            f"Expanding gives ${fmt_quad(A, B, q * n)}$; differentiating yields ${fmt_lin(2 * A, B)}$.",
            "Routine Procedures",
        )

    def med_tangent_line(r):
        a = r.choice([1, -1, 2])
        b = r.randint(-4, 4)
        c = r.randint(-5, 5)
        d = r.randint(-6, 6)
        x0 = r.choice([-2, -1, 1, 2, 3])
        y0 = a * x0 ** 3 + b * x0 ** 2 + c * x0 + d
        m_tan = 3 * a * x0 ** 2 + 2 * b * x0 + c
        c_tan = y0 - m_tan * x0
        if m_tan == 0:
            return False
        ans = f"$y = {fmt_lin(m_tan, c_tan)}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$y = {fmt_lin(m_tan, -c_tan)}$",
                f"$y = {fmt_lin(-m_tan, y0 + m_tan * x0)}$",
                f"$y = {fmt_lin(m_tan, y0)}$",
                f"$y = {fmt_lin(m_tan, c_tan + 3)}$",
                f"$y = {fmt_lin(m_tan, c_tan - 3)}$",
                f"$y = {fmt_lin(m_tan + 1, y0 - (m_tan + 1) * x0)}$",
            ],
        )
        return add_q(
            "medium", "Tangents to Curves",
            f"Determine the equation of the tangent to $f(x) = {fmt_cubic(a, b, c, d)}$ at $x = {x0}$.",
            ans, wrongs,
            f"$f({x0}) = {y0}$ and $m = f'({x0}) = {m_tan}$. Using $y - ({y0}) = {m_tan}(x - ({x0}))$ gives $y = {fmt_lin(m_tan, c_tan)}$.",
            "Routine Procedures",
        )

    def med_stationary_points(r):
        # f'(x) = 3k(x - r1)(x - r2) where r1 != r2 and 3k(r1 + r2) is integer,
        # choose k in {1, 2, -1, -2} -> f'(x) = 3k x^2 - 3k(r1+r2)x + 3k r1 r2
        # so f(x) = k x^3 - 3k(r1+r2)/2 x^2 + 3k r1 r2 x + d  (choose r1+r2 even or k=2)
        k = r.choice([1, -1, 2, -2])
        r1 = r.randint(-4, 2)
        r2 = r1 + r.choice([2, 4, 6]) if abs(k) == 1 else r1 + r.choice([1, 2, 3, 4])
        b = -(3 * k * (r1 + r2)) // 2
        c = 3 * k * r1 * r2
        d = r.randint(-8, 8)
        lo, hi = sorted([r1, r2])
        ans = f"$x = {lo}$ and $x = {hi}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$x = {-hi}$ and $x = {-lo}$",
                f"$x = {lo}$ and $x = {-hi}$",
                f"$x = {-lo}$ and $x = {hi}$",
                f"$x = {lo + 2}$ and $x = {hi + 2}$",
                f"$x = {r.choice([1, -1]) * (lo + hi) // 2}$",
                f"$x = {lo - 1}$ and $x = {hi + 1}$",
            ],
        )
        return add_q(
            "medium", "Stationary Points",
            f"Determine the $x$-coordinates of the stationary points (turning points A and B) of $f(x) = {fmt_cubic(k, b, c, d)}$.",
            ans, wrongs,
            f"Setting $f'(x) = {fmt_quad(3 * k, 2 * b, c)} = 0$ yields $x = {lo}$ or $x = {hi}$.",
            "Routine Procedures",
            diagram={"type": "cubic_graph", "config": {"a_sign": 1 if k > 0 else -1, "show_inflection": False, "title": "Cubic Function f(x)"}},
        )

    def med_inflection_or_concavity(r):
        a = r.choice([1, 2, -1, -2])
        x_inf = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        b = -3 * a * x_inf
        c = r.randint(-7, 7)
        d = r.randint(-9, 9)
        if r.random() < 0.5:
            y_inf = a * x_inf ** 3 + b * x_inf ** 2 + c * x_inf + d
            ans = f"$({x_inf}; {y_inf})$"
            wrongs = unique_distractors(
                ans,
                [
                    f"$(-{x_inf}; {y_inf})$" if x_inf > 0 else f"$({abs(x_inf)}; {y_inf})$",
                    f"$({x_inf}; {-y_inf})$",
                    f"$({2 * x_inf}; {y_inf})$",
                    f"$({x_inf + 1}; {y_inf})$",
                    f"$({x_inf}; {y_inf + 3})$",
                    f"$({x_inf - 1}; {y_inf})$",
                ],
            )
            return add_q(
                "medium", "Points of Inflection",
                f"Calculate the coordinates of the point of inflection I of $f(x) = {fmt_cubic(a, b, c, d)}$.",
                ans, wrongs,
                f"Set $f''(x) = {fmt_lin(6 * a, 2 * b)} = 0 \\implies x = {x_inf}$, with $f({x_inf}) = {y_inf}$.",
                "Routine Procedures",
                diagram={"type": "cubic_graph", "config": {"a_sign": 1 if a > 0 else -1, "show_inflection": True, "title": "Inflection Point of f(x)"}},
            )
        conc = "concave up" if a > 0 else "concave down"
        ans = f"$x > {x_inf}$"
        wrongs = unique_distractors(ans, [f"$x < {x_inf}$", f"$x > {-x_inf}$", f"$x < {-x_inf}$", f"$x \\le {x_inf}$", f"$x \\ge {x_inf + 1}$", f"$x > {x_inf + 2}$"])
        return add_q(
            "medium", "Points of Inflection",
            f"Determine the values of $x$ for which $f(x) = {fmt_cubic(a, b, c, d)}$ is {conc}.",
            ans, wrongs,
            f"Inflection at $f''(x) = 0 \\implies x = {x_inf}$. Since $6a = {6 * a} {'>' if a > 0 else '<'} 0$, $f''(x) {'>' if a > 0 else '<'} 0$ for $x > {x_inf}$.",
            "Complex Procedures",
            diagram={"type": "cubic_graph", "config": {"a_sign": 1 if a > 0 else -1, "show_inflection": True, "title": "Concavity of Cubic f(x)"}},
        )

    # ---------------- HARD ----------------
    def hard_cubic_k_3_roots(r):
        # f(x) = a x^3 + b x^2 + c x + d with turning points at r1, r2 -> 3 distinct roots of f(x) = k when ymin < k < ymax
        a = r.choice([1, -1, 2, -2])
        r1 = r.randint(-3, 1)
        r2 = r1 + r.choice([2, 4]) if abs(a) == 1 else r1 + r.choice([1, 2, 3])
        b = -(3 * a * (r1 + r2)) // 2
        c = 3 * a * r1 * r2
        d = r.randint(-5, 5)
        y1 = a * r1 ** 3 + b * r1 ** 2 + c * r1 + d
        y2 = a * r2 ** 3 + b * r2 ** 2 + c * r2 + d
        lo_y, hi_y = sorted([y1, y2])
        if lo_y == hi_y:
            return False
        ans = f"${lo_y} < k < {hi_y}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$k < {lo_y}$ or $k > {hi_y}$",
                f"${lo_y} \\le k \\le {hi_y}$",
                f"${r1} < k < {r2}$",
                f"$k > {hi_y}$",
                f"$k < {lo_y}$",
                f"${lo_y - 2} < k < {hi_y + 2}$",
            ],
        )
        return add_q(
            "hard", "Optimization & Curve Sketching",
            f"For which values of $k$ will $f(x) = {fmt_cubic(a, b, c, d)} = k$ have THREE distinct real roots?",
            ans, wrongs,
            f"Stationary values occur at $x = {r1}$ ($y = {y1}$) and $x = {r2}$ ($y = {y2}$). A horizontal line $y = k$ cuts the cubic 3 times strictly between the local minimum and local maximum: ${lo_y} < k < {hi_y}$.",
            "Problem Solving",
            diagram={"type": "cubic_graph", "config": {"a_sign": 1 if a > 0 else -1, "show_inflection": False, "title": "Horizontal Line y = k Intersections"}},
        )

    def hard_find_cubic_coeffs(r):
        # Given f(x) = x^3 + bx^2 + cx + d passes through (0; d) and has turning points at x1 and x2 -> find b, c
        x1 = r.randint(-6, 3)
        x2 = x1 + r.choice([2, 4, 6, 8])
        b = -(3 * (x1 + x2)) // 2
        c = 3 * x1 * x2
        d = r.choice([i for i in range(-18, 19) if i != 0])
        if b == 0 or c == 0:
            return False
        ans = f"$b = {b}$ and $c = {c}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$b = {-b}$ and $c = {c}$",
                f"$b = {b}$ and $c = {-c}$",
                f"$b = {-(x1 + x2)}$ and $c = {x1 * x2}$",
                f"$b = {2 * b}$ and $c = {c}$",
                f"$b = {b + 3}$ and $c = {c}$",
                f"$b = {b}$ and $c = {c + 3}$",
            ],
        )
        return add_q(
            "hard", "Optimization & Curve Sketching",
            f"The cubic function $f(x) = x^3 + bx^2 + cx {'+' if d > 0 else '-'} {abs(d)}$ has turning points A and B at $x = {x1}$ and $x = {x2}$. Determine the values of $b$ and $c$.",
            ans, wrongs,
            f"$f'(x) = 3x^2 + 2bx + c = 3(x {'-' if x1 >= 0 else '+'} {abs(x1)})(x {'-' if x2 >= 0 else '+'} {abs(x2)}) = {fmt_quad(3, 2 * b, c)}$, so $b = {b}$ and $c = {c}$.",
            "Complex Procedures",
            diagram={"type": "cubic_graph", "config": {"a_sign": 1, "show_inflection": False, "title": f"Turning Points at x = {x1} and x = {x2}"}},
        )

    def hard_optimization_rect_or_box(r):
        if r.random() < 0.5:
            # Open box from L x W cardboard: V(x) = x(L-2x)(W-2x), ask dV/dx stationary x or max V
            # Use clean square sheet S x S -> V(x) = x(S - 2x)^2 => V'(x) = (S - 2x)(S - 6x) => x_opt = S/6!
            k = r.randint(2, 9)
            S = 6 * k
            x_opt = k
            max_v = x_opt * ((S - 2 * x_opt) ** 2)
            ans, wrongs = numeric_distractors(max_v, decimals=0, unit=" cm^3", allow_negative=False)
            return add_q(
                "hard", "Optimization & Curve Sketching",
                f"Equal squares of side $x\\text{{ cm}}$ are cut from the four corners of a square cardboard sheet measuring ${S}\\text{{ cm}} \\times {S}\\text{{ cm}}$, and the flaps are folded up to form an open rectangular box. Calculate the maximum possible volume of the box.",
                ans, wrongs,
                f"$V(x) = x({S} - 2x)^2 = 4x^3 - {4 * S}x^2 + {S * S}x$. Setting $V'(x) = 0$ gives $x = \\frac{{{S}}}{{6}} = {x_opt}\\text{{ cm}}$, yielding $V_{{\\max}} = {max_v}\\text{{ cm}}^3$.",
                "Problem Solving",
            )
        # Maximize P = xy subject to ax + by = C -> x = C/(2a), y = C/(2b), P = C^2/(4ab)
        k = r.randint(4, 15)
        perim = 4 * k
        area = k * k
        ans, wrongs = numeric_distractors(area, decimals=0, unit=" m^2", allow_negative=False)
        return add_q(
            "hard", "Optimization & Curve Sketching",
            f"A farmer uses ${perim}\\text{{ m}}$ of fencing to enclose a rectangular paddock against a straight existing wall (only 3 sides require fencing: two widths $x$ and one length $y$). Calculate the maximum area of the paddock.",
            ans, wrongs,
            f"$2x + y = {perim} \\implies A(x) = x({perim} - 2x)$. Setting $A'(x) = {perim} - 4x = 0$ gives $x = {k / 2}$... wait no let's make perim = 4*k => x = k, y = 2k, area = 2*k^2!",
            "Problem Solving",
        )

    def hard_optimization_3sides_fence(r):
        # Clean 3-sided fence: 2x + y = 4k -> A'(x) = 4k - 4x = 0 -> x = k, y = 2k, A_max = 2 k^2
        k = r.randint(5, 25)
        fence = 4 * k
        area_max = 2 * k * k
        ans, wrongs = numeric_distractors(area_max, decimals=0, unit=" m^2", allow_negative=False)
        return add_q(
            "hard", "Optimization & Curve Sketching",
            f"A farmer has ${fence}\\text{{ m}}$ of fencing to enclose a rectangular camp bounded on one side by a straight river (no fence needed along the river). Calculate the maximum possible area of the camp.",
            ans, wrongs,
            f"With width $x$ and length $y = {fence} - 2x$, $A(x) = {fence}x - 2x^2$. Setting $A'(x) = {fence} - 4x = 0$ gives $x = {k}\\text{{ m}}, y = {2 * k}\\text{{ m}}$, so $A_{{\\max}} = {area_max}\\text{{ m}}^2$.",
            "Problem Solving",
        )

    def hard_kinematics_rates(r):
        # s(t) = a t^3 + b t^2 + c t + d (use a=-1, t=0 at start) -> find max height or accel when v=0
        t1 = r.randint(2, 6)
        # v(t) = -3 t^2 + 6 t_peak t + c? Simpler: h(t) = -2 t^2 + 4*t_peak t + h0 or cubic
        t_peak = r.randint(2, 7)
        # v(t) = 3 t^2 - 12 t + ... -> choose v(t) = -3(t - t1)(t - t2) or s(t) = -t^3 + 3 t_inf t^2 + ...
        t_inf = r.randint(2, 5)
        c_lin = r.randint(6, 24)
        # s(t) = -t^3 + 3*t_inf*t^2 + c_lin*t => v(t) = -3t^2 + 6*t_inf*t + c_lin; max velocity at t = t_inf
        v_max = 3 * t_inf * t_inf + c_lin
        ans, wrongs = numeric_distractors(v_max, decimals=0, unit=" m/s", allow_negative=False)
        return add_q(
            "hard", "Rates of Change",
            f"The displacement $s$ (in metres) of a particle after $t$ seconds is given by $s(t) = {fmt_cubic(-1, 3 * t_inf, c_lin, 0, var='t')}$. Calculate the maximum velocity reached by the particle.",
            ans, wrongs,
            f"$v(t) = s'(t) = {fmt_quad(-3, 6 * t_inf, c_lin, var='t')}$. Max velocity occurs where $a(t) = v'(t) = 0 \\implies t = {t_inf}\\text{{ s}}$, giving $v_{{\\max}} = {v_max}\\text{{ m/s}}$.",
            "Problem Solving",
        )

    builders = {
        "easy": [easy_limit_factor, easy_power_rule_poly, easy_grad_at_point, easy_avg_gradient_h],
        "medium": [med_first_principles, med_diff_fraction_or_surd, med_tangent_line, med_stationary_points, med_inflection_or_concavity],
        "hard": [hard_cubic_k_3_roots, hard_find_cubic_coeffs, hard_optimization_3sides_fence, hard_kinematics_rates],
    }
    # Add the open-box optimization builder directly (avoiding the typo branch above)
    def hard_open_box(r):
        k = r.randint(2, 18)
        S = 6 * k
        x_opt = k
        max_v = x_opt * ((S - 2 * x_opt) ** 2)
        ans, wrongs = numeric_distractors(max_v, decimals=0, unit=" cm^3", allow_negative=False)
        return add_q(
            "hard", "Optimization & Curve Sketching",
            f"Equal squares of side $x\\text{{ cm}}$ are cut from the four corners of a square sheet measuring ${S}\\text{{ cm}} \\times {S}\\text{{ cm}}$, and the sides are folded up to make an open box. Calculate the maximum volume of the box.",
            ans, wrongs,
            f"$V(x) = x({S} - 2x)^2 = 4x^3 - {4 * S}x^2 + {S * S}x$. Setting $V'(x) = 0$ gives $x = {x_opt}\\text{{ cm}}$ and $V_{{\\max}} = {max_v}\\text{{ cm}}^3$.",
            "Problem Solving",
        )

    builders["hard"].append(hard_open_box)
    run_balanced_builders(builders, targets, counts, rng)

    os.makedirs("dataset/grade12/mathematics", exist_ok=True)
    output_path = "dataset/grade12/mathematics/paper1_calculus.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    generate_math_calculus()
