import json
import math
import os
import random

from _math_common import (
    fmt_frac,
    fmt_lin,
    fmt_quad,
    fmt_shift,
    get_target_counts,
    make_adder,
    numeric_distractors,
    run_balanced_builders,
    unique_distractors,
)


def generate_math_functions():
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen_texts = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen_texts, counts, targets, "Functions & Graphs", "Paper 1")
    rng = random.Random(random.getrandbits(64))

    # ---------------- EASY ----------------
    def easy_parabola_vertex(r):
        a = r.choice([-3, -2, -1, 1, 2, 3])
        p = r.randint(-7, 7)
        q = r.randint(-9, 9)
        if p == 0:
            return False
        tp_x = -p
        ans = f"$({tp_x}; {q})$"
        wrongs = unique_distractors(
            ans,
            [
                f"$({p}; {q})$",
                f"$({tp_x}; {-q})$",
                f"$({q}; {tp_x})$",
                f"$({p}; {-q})$",
                f"$({tp_x + 1}; {q})$",
            ],
        )
        coeff = "" if a == 1 else "-" if a == -1 else str(a)
        q_part = f" + {q}" if q > 0 else f" - {abs(q)}" if q < 0 else ""
        return add_q(
            "easy", "Parabola Turning Point",
            f"Determine the coordinates of the turning point of $f(x) = {coeff}{fmt_shift('x', p)}^2{q_part}$.",
            ans, wrongs,
            f"For $f(x) = a(x + p)^2 + q$, the turning point is $(-p; q) = ({tp_x}; {q})$.",
            "Knowledge",
            diagram={"type": "cartesian_graph", "config": {"graph_type": "parabola", "a_sign": 1 if a > 0 else -1, "vertex_x": tp_x, "vertex_y": q, "show_coords": False, "title": "Quadratic Function f(x)"}},
        )

    def easy_hyperbola_asymptotes(r):
        a = r.choice([-6, -4, -3, -2, 2, 3, 4, 5, 6])
        p = r.choice([i for i in range(-6, 7) if i != 0])
        q = r.choice([i for i in range(-6, 7) if i != 0])
        ans = f"$x = {-p}$ and $y = {q}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$x = {p}$ and $y = {q}$",
                f"$x = {-p}$ and $y = {-q}$",
                f"$x = {q}$ and $y = {-p}$",
                f"$x = {p}$ and $y = {-q}$",
                f"$x = {-p + 1}$ and $y = {q}$",
                f"$x = {-p}$ and $y = {q + 1}$",
                f"$x = 0$ and $y = {q}$",
            ],
        )
        return add_q(
            "easy", "Hyperbola Asymptotes",
            f"Write down the equations of the asymptotes of $f(x) = \\frac{{{a}}}{{{fmt_lin(1, p)}}} {'+' if q > 0 else '-'} {abs(q)}$.",
            ans, wrongs,
            f"The vertical asymptote occurs where ${fmt_lin(1, p)} = 0 \\implies x = {-p}$; the horizontal asymptote is $y = {q}$.",
            "Knowledge",
            diagram={"type": "hyperbola_graph", "config": {"p": -p, "q": q, "show_asymptote_values": False, "title": "Hyperbolic Function f(x)"}},
        )

    def easy_exp_range_intercept(r):
        a = r.choice([1, 2, 3, -1, -2])
        b = r.choice([2, 3, 4, 5])
        q = r.choice([i for i in range(-7, 8) if i != 0])
        if r.random() < 0.5:
            y_int = a + q
            ans = f"$(0; {y_int})$"
            wrongs = unique_distractors(ans, [f"$(0; {q})$", f"$(0; {a * b + q})$", f"$({y_int}; 0)$", f"$(0; {y_int + 1})$", f"$(0; {-y_int})$"])
            return add_q(
                "easy", "Exponential Functions",
                f"Determine the $y$-intercept of $g(x) = {'' if a == 1 else '-' if a == -1 else str(a) + ' \\cdot '}{b}^x {'+' if q > 0 else '-'} {abs(q)}$.",
                ans, wrongs,
                f"At $x = 0$, $g(0) = {a}({b})^0 + ({q}) = {y_int}$, so $(0; {y_int})$.",
                "Knowledge",
                diagram={"type": "exponential_log_graph", "config": {"base": b, "only_exp": True, "hide_inverse": True, "title": "Exponential Function g(x)"}},
            )
        ans = f"$y > {q}$" if a > 0 else f"$y < {q}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$y < {q}$" if a > 0 else f"$y > {q}$",
                f"$y \\ge {q}$",
                f"$y > {-q}$",
                f"$x > {q}$",
                "$y \\in \\mathbb{R}$",
            ],
        )
        return add_q(
            "easy", "Function Range",
            f"State the range of $g(x) = {'' if a == 1 else '-' if a == -1 else str(a) + ' \\cdot '}{b}^x {'+' if q > 0 else '-'} {abs(q)}$.",
            ans, wrongs,
            f"Since ${b}^x > 0$ and $a = {a}$, the curve stays strictly {'above' if a > 0 else 'below'} its asymptote $y = {q}$.",
            "Knowledge",
            diagram={"type": "exponential_log_graph", "config": {"base": b, "only_exp": True, "hide_inverse": True, "title": "Exponential Function g(x)"}},
        )

    def easy_inverse_linear(r):
        m = r.choice([2, 3, 4, 5, -2, -3])
        c = r.randint(-9, 9)
        if c == 0:
            return False
        ans = f"$f^{{-1}}(x) = \\frac{{{fmt_lin(1, -c)}}}{{{m}}}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$f^{{-1}}(x) = \\frac{{{fmt_lin(1, c)}}}{{{m}}}$",
                f"$f^{{-1}}(x) = {fmt_lin(m, -c)}$",
                f"$f^{{-1}}(x) = \\frac{{{fmt_lin(1, -c)}}}{{{-m}}}$",
                f"$f^{{-1}}(x) = {fmt_lin(-m, c)}$",
                f"$f^{{-1}}(x) = \\frac{{{fmt_lin(1, c)}}}{{{-m}}}$",
                f"$f^{{-1}}(x) = {fmt_lin(m, c)}$",
            ],
        )
        return add_q(
            "easy", "Inverse Functions",
            f"Determine the equation of the inverse function $f^{{-1}}(x)$ for $f(x) = {fmt_lin(m, c)}$.",
            ans, wrongs,
            f"Swap $x$ and $y$: $x = {fmt_lin(m, c, 'y')} \\implies y = \\frac{{{fmt_lin(1, -c)}}}{{{m}}}$.",
            "Routine Procedures",
        )

    # ---------------- MEDIUM ----------------
    def med_parabola_tp_expanded(r):
        a = r.choice([1, 2, -1, -2])
        h = r.randint(-6, 6)
        k = r.randint(-12, 12)
        if h == 0:
            return False
        b = -2 * a * h
        c = a * h * h + k
        ans = f"$({h}; {k})$"
        wrongs = unique_distractors(
            ans,
            [
                f"$(-{h}; {k})$" if h > 0 else f"$({abs(h)}; {k})$",
                f"$({h}; {-k})$",
                f"$({2 * h}; {k})$",
                f"$({h}; {k + 2})$",
                f"$({k}; {h})$",
            ],
        )
        return add_q(
            "medium", "Parabola Turning Point",
            f"Calculate the coordinates of the turning point of $f(x) = {fmt_quad(a, b, c)}$.",
            ans, wrongs,
            f"$x = -\\frac{{b}}{{2a}} = -\\frac{{{b}}}{{{2 * a}}} = {h}$, and $f({h}) = {k}$, so $({h}; {k})$.",
            "Routine Procedures",
            diagram={"type": "cartesian_graph", "config": {"graph_type": "parabola", "a_sign": 1 if a > 0 else -1, "vertex_x": h, "vertex_y": k, "show_coords": False, "title": "Quadratic Function f(x)"}},
        )

    def med_hyperbola_symmetry(r):
        a = r.choice([-4, -3, -2, 2, 3, 4, 6])
        p = r.choice([i for i in range(-5, 6) if i != 0])
        q = r.choice([i for i in range(-5, 6) if i != 0])
        sign_g = r.choice([1, -1])
        c_val = q + sign_g * p
        ans = f"$y = {fmt_lin(sign_g, c_val)}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$y = {fmt_lin(sign_g, q - sign_g * p)}$",
                f"$y = {fmt_lin(sign_g, -c_val)}$",
                f"$y = {fmt_lin(sign_g, c_val + 2)}$",
                f"$y = {fmt_lin(sign_g, c_val - 2)}$",
                f"$y = {fmt_lin(sign_g, c_val + 4)}$",
                f"$y = {fmt_lin(-sign_g, q + (-sign_g) * (-p))}$",
                f"$y = {fmt_lin(-sign_g, c_val)}$",
            ],
        )
        grad_word = "positive" if sign_g > 0 else "negative"
        return add_q(
            "medium", "Hyperbola Symmetry",
            f"Determine the equation of the axis of symmetry with a {grad_word} gradient for $f(x) = \\frac{{{a}}}{{{fmt_lin(1, p)}}} {'+' if q > 0 else '-'} {abs(q)}$.",
            ans, wrongs,
            f"Using $y = {'' if sign_g > 0 else '-'}({fmt_lin(1, p)}) + ({q}) = {fmt_lin(sign_g, c_val)}$.",
            "Routine Procedures",
            diagram={"type": "hyperbola_graph", "config": {"p": -p, "q": q, "show_asymptote_values": False, "title": "Axis of Symmetry of Hyperbola"}},
        )

    def med_log_inverse_eval(r):
        b = r.choice([2, 3, 4, 5])
        ans = f"$f^{{-1}}(x) = \\log_{{{b}}}(x)$"
        wrongs = unique_distractors(
            ans,
            [
                f"$f^{{-1}}(x) = {b}^{{-x}}$",
                f"$f^{{-1}}(x) = \\log_{{x}}({b})$",
                f"$f^{{-1}}(x) = -\\log_{{{b}}}(x)$",
                f"$f^{{-1}}(x) = \\frac{{1}}{{{b}^x}}$",
            ],
        )
        return add_q(
            "medium", "Inverse Functions",
            f"Given $f(x) = {b}^x$, write down the equation of its inverse $f^{{-1}}(x)$.",
            ans, wrongs,
            f"Swapping $x$ and $y$ in $y = {b}^x$ gives $x = {b}^y \\iff y = \\log_{{{b}}}(x)$.",
            "Knowledge",
            diagram={"type": "exponential_log_graph", "config": {"base": b, "hide_inverse": True, "title": f"f(x) = {b}^x and Reflection in y = x"}},
        )

    def med_average_gradient(r):
        a = r.choice([1, 2, -1, -2])
        b = r.randint(-5, 5)
        c = r.randint(-6, 6)
        x1 = r.randint(-3, 2)
        x2 = x1 + r.randint(2, 5)
        y1 = a * x1 * x1 + b * x1 + c
        y2 = a * x2 * x2 + b * x2 + c
        avg = fmt_frac(y2 - y1, x2 - x1)
        ans = f"${avg}$"
        wrongs = unique_distractors(
            ans,
            [
                f"${fmt_frac(y1 - y2, x2 - x1)}$",
                f"${fmt_frac(x2 - x1, y2 - y1)}$" if y2 != y1 else "$1$",
                f"${2 * a * x1 + b}$",
                f"${y2 - y1}$",
                f"${fmt_frac(y2 + y1, x2 - x1)}$",
            ],
        )
        return add_q(
            "medium", "Average Gradient",
            f"Calculate the average gradient of $f(x) = {fmt_quad(a, b, c)}$ between $x = {x1}$ and $x = {x2}$.",
            ans, wrongs,
            f"$\\frac{{f({x2}) - f({x1})}}{{{x2} - ({x1})}} = \\frac{{{y2} - ({y1})}}{{{x2 - x1}}} = {avg}$.",
            "Routine Procedures",
        )

    def med_transformations(r):
        a = r.choice([1, 2, -1, -2])
        p = r.choice([i for i in range(-5, 6) if i != 0])
        q = r.choice([i for i in range(-6, 7) if i != 0])
        dx = r.choice([-3, -2, 2, 3]) # right if +dx -> (x - dx)
        dy = r.choice([-4, -3, 3, 4])
        new_p = p - dx
        new_q = q + dy
        dir_x = f"{abs(dx)} units to the {'right' if dx > 0 else 'left'}"
        dir_y = f"{abs(dy)} units {'upwards' if dy > 0 else 'downwards'}"
        coeff = "" if a == 1 else "-" if a == -1 else str(a)
        ans = f"$g(x) = {coeff}{fmt_shift('x', new_p)}^2 {'+' if new_q >= 0 else '-'} {abs(new_q)}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$g(x) = {coeff}{fmt_shift('x', p + dx)}^2 {'+' if new_q >= 0 else '-'} {abs(new_q)}$",
                f"$g(x) = {coeff}{fmt_shift('x', new_p)}^2 {'+' if q - dy >= 0 else '-'} {abs(q - dy)}$",
                f"$g(x) = {coeff}{fmt_shift('x', p + dx)}^2 {'+' if q - dy >= 0 else '-'} {abs(q - dy)}$",
                f"$g(x) = {coeff}{fmt_shift('x', new_p)}^2 {'+' if q >= 0 else '-'} {abs(q)}$",
                f"$g(x) = {coeff}{fmt_shift('x', new_p + 1)}^2 {'+' if new_q >= 0 else '-'} {abs(new_q)}$",
                f"$g(x) = {coeff}{fmt_shift('x', new_p)}^2 {'+' if new_q + 2 >= 0 else '-'} {abs(new_q + 2)}$",
            ],
        )
        return add_q(
            "medium", "Function Transformations",
            f"The graph of $f(x) = {coeff}{fmt_shift('x', p)}^2 {'+' if q >= 0 else '-'} {abs(q)}$ is shifted {dir_x} and {dir_y} to form $g$. Determine the equation of $g(x)$.",
            ans, wrongs,
            f"Replace $x$ with ${fmt_shift('x', -dx)}$ and add $({dy})$ to obtain {ans}.",
            "Routine Procedures",
        )

    # ---------------- HARD ----------------
    def hard_determine_parabola_from_tp(r):
        h = r.randint(-5, 5)
        k = r.randint(-8, 8)
        a = r.choice([-3, -2, -1, 2, 3])
        if h == 0 or k == 0:
            return False
        dx = r.choice([-3, -2, 2, 3])
        px = h + dx
        py = a * (dx ** 2) + k
        b = -2 * a * h
        c = a * h * h + k
        ans = f"$f(x) = {fmt_quad(a, b, c)}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$f(x) = {fmt_quad(-a, b, c)}$",
                f"$f(x) = {fmt_quad(a, -b, c)}$",
                f"$f(x) = {fmt_quad(a, b, c + a)}$",
                f"$f(x) = {fmt_quad(a, b, c - 2)}$",
                f"$f(x) = {fmt_quad(a, b + 2, c)}$",
                f"$f(x) = {fmt_quad(a + (1 if a > 0 else -1), -2 * (a + 1) * h, (a + 1) * h * h + k)}$",
            ],
        )
        return add_q(
            "hard", "Parabola Equation",
            f"A parabola $f$ has its turning point at $({h}; {k})$ and passes through $({px}; {py})$. Determine the equation of $f(x)$ in the form $ax^2 + bx + c$.",
            ans, wrongs,
            f"Substitute $({px}; {py})$ into $y = a(x {'-' if h > 0 else '+'} {abs(h)})^2 + ({k}) \\implies {py} = a({dx})^2 + ({k}) \\implies a = {a}$, expanding to $f(x) = {fmt_quad(a, b, c)}$.",
            "Complex Procedures",
            diagram={"type": "cartesian_graph", "config": {"graph_type": "parabola", "show_coords": False, "title": f"Parabola passing through ({px}; {py})"}},
        )

    def hard_restricted_parabola_inverse(r):
        a = r.choice([2, 3, 4, -2, -3])
        branch = r.choice(["x \\ge 0", "x \\le 0"])
        if branch == "x \\ge 0":
            ans = f"$f^{{-1}}(x) = \\sqrt{{\\frac{{x}}{{{a}}}}}$" if a > 0 else f"$f^{{-1}}(x) = \\sqrt{{-\\frac{{x}}{{{abs(a)}}}}}$"
        else:
            ans = f"$f^{{-1}}(x) = -\\sqrt{{\\frac{{x}}{{{a}}}}}$" if a > 0 else f"$f^{{-1}}(x) = -\\sqrt{{-\\frac{{x}}{{{abs(a)}}}}}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$f^{{-1}}(x) = -\\sqrt{{\\frac{{x}}{{{a}}}}}$" if a > 0 else f"$f^{{-1}}(x) = -\\sqrt{{-\\frac{{x}}{{{abs(a)}}}}}$",
                f"$f^{{-1}}(x) = \\sqrt{{\\frac{{x}}{{{a}}}}}$" if a > 0 else f"$f^{{-1}}(x) = \\sqrt{{-\\frac{{x}}{{{abs(a)}}}}}$",
                f"$f^{{-1}}(x) = \\pm\\sqrt{{\\frac{{x}}{{{a}}}}}$" if a > 0 else f"$f^{{-1}}(x) = \\pm\\sqrt{{-\\frac{{x}}{{{abs(a)}}}}}$",
                f"$f^{{-1}}(x) = \\sqrt{{{abs(a)}x}}$",
                f"$f^{{-1}}(x) = -\\sqrt{{{abs(a)}x}}$",
            ],
        )
        return add_q(
            "hard", "Inverse Functions",
            f"Consider $f(x) = {a}x^2$ for ${branch}$. Determine the equation of $f^{{-1}}(x)$.",
            ans, wrongs,
            f"Swap $x$ and $y$: $x = {a}y^2 \\implies y^2 = \\frac{{x}}{{{a}}}$. Since the domain of $f$ is ${branch}$, the range of $f^{{-1}}$ is $y {branch[1:]}$, giving {ans}.",
            "Complex Procedures",
        )

    def hard_log_ineq(r):
        b = r.choice([2, 3, 4])
        exp_k = r.choice([1, 2, 3])
        # f(x) = log_b(x) vs g(x) = (1/b)^x
        use_decay = r.random() < 0.5
        if not use_decay:
            bound = b ** exp_k
            ans = f"$0 < x \\le {bound}$"
            wrongs = unique_distractors(
                ans,
                [
                    f"$x \\le {bound}$",
                    f"$x \\ge {bound}$",
                    f"$0 \\le x \\le {bound}$",
                    f"$0 < x < {bound}$",
                    f"$x > {bound}$",
                    f"$0 < x \\le {bound * b}$",
                ],
            )
            q_txt = f"Given $f(x) = \\log_{{{b}}}(x)$, solve for $x$ where $f(x) \\le {exp_k}$."
            ex = f"Domain $x > 0$ and $\\log_{{{b}}}(x) \\le {exp_k} \\implies 0 < x \\le {b}^{{{exp_k}}} = {bound}$."
        else:
            # f(x) = log_{1/b}(x) >= -exp_k => 0 < x <= b^{exp_k}
            bound = b ** exp_k
            ans = f"$0 < x \\le {bound}$"
            wrongs = unique_distractors(
                ans,
                [
                    f"$x \\ge {bound}$",
                    f"$x \\le {bound}$",
                    f"$0 < x \\le \\frac{{1}}{{{bound}}}$",
                    f"$x \\ge \\frac{{1}}{{{bound}}}$",
                    f"$0 < x < {bound}$",
                    f"$x > {bound}$",
                ],
            )
            q_txt = f"Given $f(x) = \\log_{{\\frac{{1}}{{{b}}}}}(x)$, determine the values of $x$ for which $f(x) \\ge -{exp_k}$."
            ex = f"Since the base $\\frac{{1}}{{{b}}} < 1$, the inequality flips: $0 < x \\le \\left(\\frac{{1}}{{{b}}}\\right)^{{-{exp_k}}} = {bound}$."
        return add_q(
            "hard", "Graphical Inequalities",
            q_txt, ans, wrongs, ex, "Problem Solving",
            diagram={"type": "exponential_log_graph", "config": {"base": b, "hide_inverse": True, "title": "Logarithmic & Exponential Curves"}},
        )

    def hard_graphical_product_ineq(r):
        # f(x) = a(x - r1)(x - r2) and g(x) = mx + c intersecting or sharing a root
        r1 = r.randint(-7, -1)
        r2 = r.randint(2, 8)
        x_int_g = r.randint(r1 + 1, r2 - 1)
        # f(x) has roots r1, r2 and opens upward => f(x) >= 0 for x <= r1 or x >= r2; f(x) <= 0 for r1 <= x <= r2
        # g(x) = x - x_int_g => g(x) >= 0 for x >= x_int_g
        # f(x) * g(x) >= 0 when (f>=0 and g>=0) or (f<=0 and g<=0):
        # g<=0 on (-inf, x_int_g], f<=0 on [r1, r2] -> [r1, x_int_g]
        # g>=0 on [x_int_g, inf), f>=0 on [r2, inf) -> [r2, inf)
        ans = f"${r1} \\le x \\le {x_int_g}$ or $x \\ge {r2}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$x \\le {r1}$ or ${x_int_g} \\le x \\le {r2}$",
                f"${r1} \\le x \\le {r2}$",
                f"$x \\ge {r2}$",
                f"$x \\le {x_int_g}$ or $x \\ge {r2}$",
                f"${r1} < x < {x_int_g}$ or $x > {r2}$",
                f"$x \\le {r1}$ or $x \\ge {r2}$",
            ],
        )
        b = -(r1 + r2)
        c = r1 * r2
        return add_q(
            "hard", "Graphical Inequalities",
            f"Given $f(x) = {fmt_quad(1, b, c)}$ and $g(x) = {fmt_lin(1, -x_int_g)}$, determine all values of $x$ for which $f(x) \\cdot g(x) \\ge 0$.",
            ans, wrongs,
            f"$f(x)$ has roots $x = {r1}$ and $x = {r2}$; $g(x) \\ge 0$ for $x \\ge {x_int_g}$. Testing signs across intervals gives ${r1} \\le x \\le {x_int_g}$ or $x \\ge {r2}$.",
            "Problem Solving",
        )

    def hard_hyperbola_line_intersection(r):
        # Determine hyperbola equation y = a/(x - h) + k given asymptotes (h, k) and point
        h = r.choice([i for i in range(-5, 6) if i != 0])
        k = r.choice([i for i in range(-5, 6) if i != 0])
        dx = r.choice([-3, -2, -1, 1, 2, 3])
        a = r.choice([-6, -4, -3, 3, 4, 6, 8])
        if a % dx != 0:
            a = dx * r.choice([-3, -2, 2, 3])
        px = h + dx
        py = a // dx + k
        ans = f"$f(x) = \\frac{{{a}}}{{{fmt_shift('x', -h)}}} {'+' if k > 0 else '-'} {abs(k)}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$f(x) = \\frac{{{a}}}{{{fmt_shift('x', h)}}} {'+' if k > 0 else '-'} {abs(k)}$",
                f"$f(x) = \\frac{{{-a}}}{{{fmt_shift('x', -h)}}} {'+' if k > 0 else '-'} {abs(k)}$",
                f"$f(x) = \\frac{{{a}}}{{{fmt_shift('x', -h)}}} {'+' if -k > 0 else '-'} {abs(k)}$",
                f"$f(x) = \\frac{{{a + 2}}}{{{fmt_shift('x', -h)}}} {'+' if k > 0 else '-'} {abs(k)}$",
                f"$f(x) = \\frac{{{a - 2 if a != 2 else 5}}}{{{fmt_shift('x', -h)}}} {'+' if k > 0 else '-'} {abs(k)}$",
                f"$f(x) = \\frac{{{py if py != a else a + 1}}}{{{fmt_shift('x', -h)}}} {'+' if k > 0 else '-'} {abs(k)}$",
            ],
        )
        return add_q(
            "hard", "Hyperbola Equation",
            f"A hyperbola $f(x) = \\frac{{a}}{{x + p}} + q$ has asymptotes $x = {h}$ and $y = {k}$, and passes through $({px}; {py})$. Determine the equation of $f$.",
            ans, wrongs,
            f"Asymptotes give $p = {-h}$ and $q = {k}$. Substituting $({px}; {py})$ yields ${py} = \\frac{{a}}{{{dx}}} + ({k}) \\implies a = {a}$.",
            "Complex Procedures",
            diagram={"type": "hyperbola_graph", "config": {"p": h, "q": k, "show_asymptote_values": True, "title": f"Hyperbola passing through ({px}; {py})"}},
        )

    builders = {
        "easy": [easy_parabola_vertex, easy_hyperbola_asymptotes, easy_exp_range_intercept, easy_inverse_linear],
        "medium": [med_parabola_tp_expanded, med_hyperbola_symmetry, med_log_inverse_eval, med_average_gradient, med_transformations],
        "hard": [hard_determine_parabola_from_tp, hard_restricted_parabola_inverse, hard_log_ineq, hard_graphical_product_ineq, hard_hyperbola_line_intersection],
    }
    run_balanced_builders(builders, targets, counts, rng)

    os.makedirs("dataset/grade12/mathematics", exist_ok=True)
    output_path = "dataset/grade12/mathematics/paper1_functions.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    generate_math_functions()
