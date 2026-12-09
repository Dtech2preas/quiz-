import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math11_common import Math11BankBuilder


def generate_math11_functions():
    random.seed(11103)
    b = Math11BankBuilder(
        "paper1_math11_functions.json",
        "MATH11_P1_FUNC",
        "Functions and Graphs",
        "paper1",
    )

    # ==========================================================
    # 1. EASY (300): Hyperbola Asymptotes, Parabola Turning Point & Range, Exponential Asymptotes
    # ==========================================================
    # 1a. Hyperbola asymptotes (100)
    easy_hyp = 0
    for a in [2, -2, 3, -3, 4, -4, 6]:
        for p in range(-5, 6):
            for q_val in range(-5, 6):
                if easy_hyp >= 100 or b.done("easy"):
                    break
                if p == 0 or q_val == 0:
                    continue
                p_str = f"- {p}" if p > 0 else f"+ {abs(p)}"
                q_str = f"+ {q_val}" if q_val > 0 else f"- {abs(q_val)}"
                q = f"State the equations of the asymptotes of $f(x) = \\frac{{{a}}}{{x {p_str}}} {q_str}$."
                corr = f"$x = {p}$ and $y = {q_val}$"
                wrongs = [
                    f"$x = {-p}$ and $y = {q_val}$",
                    f"$x = {p}$ and $y = {-q_val}$",
                    f"$x = {-p}$ and $y = {-q_val}$",
                    f"$x = {q_val}$ and $y = {p}$",
                    f"$x = {a}$ and $y = {q_val}$",
                    f"$x = {p + 1}$ and $y = {q_val}$",
                ]
                diag = (
                    {"type": "hyperbola_graph", "a": a, "p": p, "q": q_val, "show_asymptote_values": False, "title": "Hyperbolic Function Sketch"}
                    if easy_hyp % 2 == 0 else None
                )
                if b.add_q("easy", "Hyperbolic Functions", q, corr, wrongs, f"Vertical asymptote: $x = {p}$. Horizontal asymptote: $y = {q_val}$.", diagram=diag):
                    easy_hyp += 1

    # 1b. Turning point of vertex-form parabola (100)
    easy_tp = 0
    for a in [1, -1, 2, -2, 3]:
        for p in range(-6, 7):
            for q_val in range(-6, 7):
                if easy_tp >= 100 or b.done("easy"):
                    break
                p_str = f"- {p}" if p > 0 else (f"+ {abs(p)}" if p < 0 else "")
                q_str = f"+ {q_val}" if q_val > 0 else (f"- {abs(q_val)}" if q_val < 0 else "")
                a_str = "" if a == 1 else ("-" if a == -1 else str(a))
                x_part = f"(x {p_str})^2" if p != 0 else "x^2"
                q = f"What are the coordinates of the turning point of $f(x) = {a_str}{x_part} {q_str}$?"
                corr = f"$({p}; {q_val})$"
                wrongs = [
                    f"$({-p}; {q_val})$",
                    f"$({p}; {-q_val})$",
                    f"$({-p}; {-q_val})$",
                    f"$({q_val}; {p})$",
                    f"$({p + 1}; {q_val})$",
                    f"$({p}; {q_val + 1})$",
                ]
                diag_tp = (
                    {"type": "cartesian_graph", "a_sign": 1 if a > 0 else -1, "vertex_x": p, "vertex_y": q_val, "show_coords": False, "title": "Parabola Sketch"}
                    if easy_tp % 2 == 0 else None
                )
                if b.add_q("easy", "Quadratic Functions", q, corr, wrongs,
                           f"In vertex form $a(x - p)^2 + q$, the turning point is $({p}; {q_val})$.",
                           diagram=diag_tp):
                    easy_tp += 1

    # 1c. Exponential asymptote & range (remaining easy)
    easy_exp = 0
    for a in [1, 2, 3, -1, -2]:
        for base in [2, 3, 5]:
            for q_val in range(-8, 9):
                if b.done("easy"):
                    break
                if q_val == 0:
                    continue
                q_str = f"+ {q_val}" if q_val > 0 else f"- {abs(q_val)}"
                q = f"State the range of the exponential function $f(x) = {a} \\cdot {base}^x {q_str}$."
                if a > 0:
                    corr = f"$y > {q_val}$"
                    wrongs = [f"$y \\ge {q_val}$", f"$y < {q_val}$", f"$y > {-q_val}$", f"$y \\in \\mathbb{{R}}$", f"$y > 0$", f"$y > {q_val + a}$"]
                else:
                    corr = f"$y < {q_val}$"
                    wrongs = [f"$y \\le {q_val}$", f"$y > {q_val}$", f"$y < {-q_val}$", f"$y \\in \\mathbb{{R}}$", f"$y < 0$", f"$y < {q_val - a}$"]
                diag_exp = (
                    {"type": "exponential_log_graph", "only_exp": True, "title": "Exponential Graph Sketch"}
                    if easy_exp % 2 == 0 else None
                )
                if b.add_q("easy", "Exponential Functions", q, corr, wrongs,
                           f"Horizontal asymptote is $y = {q_val}$ and since $a = {a}$, the graph lies {'above' if a > 0 else 'below'} $y = {q_val}$: {corr}.",
                           diagram=diag_exp):
                    easy_exp += 1

    # ==========================================================
    # 2. MEDIUM (500): Standard-form TP, Parabola Range, Exp Intercepts, Hyperbola x-Intercepts, Graph Shifts
    # ==========================================================
    # 2a. Turning point from standard form ax^2 + bx + c (130)
    med_quad = 0
    for a in [1, 2, -1, -2]:
        for p in range(-5, 6):
            for q_val in range(-6, 7):
                if med_quad >= 130 or b.done("medium"):
                    break
                B = -2 * a * p
                C = a * p * p + q_val
                b_str = f"+ {B}x" if B > 0 else (f"- {abs(B)}x" if B < 0 else "")
                c_str = f"+ {C}" if C > 0 else (f"- {abs(C)}" if C < 0 else "")
                a_str = "" if a == 1 else ("-" if a == -1 else str(a))
                q = f"Determine the turning point of $f(x) = {a_str}x^2 {b_str} {c_str}$."
                corr = f"$({p}; {q_val})$"
                wrongs = [f"$({-p}; {q_val})$", f"$({p}; {-q_val})$", f"$({p}; {C})$", f"$({2 * p}; {q_val})$", f"$({p + 1}; {q_val - 1})$", f"$({-p}; {C})$"]
                diag_mq = (
                    {"type": "cartesian_graph", "a_sign": 1 if a > 0 else -1, "vertex_x": p, "vertex_y": q_val, "show_coords": False, "title": "Parabola Turning Point"}
                    if med_quad % 2 == 0 else None
                )
                if b.add_q("medium", "Quadratic Functions", q, corr, wrongs, f"$x = -\\frac{{b}}{{2a}} = {p}$, and $f({p}) = {q_val}$.",
                           diagram=diag_mq):
                    med_quad += 1

    # 2b. Exponential y-intercepts (120)
    from fractions import Fraction
    med_exp = 0
    for a in [1, 2, 3, -1]:
        for base in [2, 3, 4]:
            for p in range(-2, 4):
                for q_val in range(-5, 6):
                    if med_exp >= 120 or b.done("medium"):
                        break
                    if p == 0:
                        continue
                    exact_f = Fraction(a) * (Fraction(base) ** (-p)) + q_val
                    is_exact = (exact_f * 100).denominator == 1
                    y_int = round(float(exact_f), 2)
                    if y_int == int(y_int):
                        y_int = int(y_int)
                    p_str = f"x - {p}" if p > 0 else f"x + {abs(p)}"
                    q_str = f"+ {q_val}" if q_val > 0 else (f"- {abs(q_val)}" if q_val < 0 else "")
                    a_lead = "" if a == 1 else ("-" if a == -1 else f"{a} \\cdot ")
                    q_tail = f" {q_str}" if q_str else ""
                    round_note = "" if is_exact else " (correct to 2 decimal places)"
                    q = f"Find the $y$-intercept of the exponential function $f(x) = {a_lead}{base}^{{{p_str}}}{q_tail}${round_note}."
                    corr = f"$(0; {y_int})$"
                    wrongs = [f"$(0; {q_val})$", f"$(0; {a + q_val})$", f"$(0; {round(y_int + 1, 2) if isinstance(y_int, float) else y_int + 1})$", f"$(0; {round(y_int - 1, 2) if isinstance(y_int, float) else y_int - 1})$", f"$({y_int}; 0)$", f"$(0; {a * base + q_val})$"]
                    eq_sym = "=" if is_exact else "\\approx"
                    q_expl = f" {q_str}" if q_val != 0 else ""
                    diag_me = (
                        {"type": "exponential_log_graph", "only_exp": True, "title": "Exponential Graph Sketch"}
                        if med_exp % 2 == 0 else None
                    )
                    if b.add_q("medium", "Exponential Functions", q, corr, wrongs,
                               f"Substitute $x = 0$: $y = {a_lead}{base}^{{{-p}}}{q_expl} {eq_sym} {y_int}$.",
                               diagram=diag_me):
                        med_exp += 1

    # 2c. Hyperbola x-intercepts (125)
    med_hyp = 0
    for a in [2, 4, 6, 8, -2, -4, -6]:
        for p in range(-4, 5):
            for q_val in range(-4, 5):
                if med_hyp >= 125 or b.done("medium"):
                    break
                if q_val == 0:
                    continue
                x_int = round(p - a / q_val, 2)
                if x_int == int(x_int):
                    x_int = int(x_int)
                p_str = f"- {p}" if p > 0 else (f"+ {abs(p)}" if p < 0 else "")
                q_str = f"+ {q_val}" if q_val > 0 else f"- {abs(q_val)}"
                q = f"Calculate the $x$-intercept of $g(x) = \\frac{{{a}}}{{x {p_str}}} {q_str}$."
                corr = f"$({x_int}; 0)$"
                wrongs = [f"$({p}; 0)$", f"$({q_val}; 0)$", f"$(0; {x_int})$", f"$({round(x_int + 1, 2)}; 0)$", f"$({round(x_int - 1, 2)}; 0)$", f"$({round(-x_int, 2)}; 0)$"]
                diag_mh = (
                    {"type": "hyperbola_graph", "a": a, "p": p, "q": q_val, "show_asymptote_values": False, "title": "Hyperbola Sketch"}
                    if med_hyp % 2 == 0 else None
                )
                if b.add_q("medium", "Hyperbolic Functions", q, corr, wrongs,
                           f"Set $g(x) = 0$: $\\frac{{{a}}}{{x {p_str}}} = {-q_val} \\Rightarrow x = {x_int}$.",
                           diagram=diag_mh):
                    med_hyp += 1

    # 2d. Graph transformations: horizontal/vertical shifts & reflections (remaining medium)
    for p0 in range(-4, 5):
        for q0 in range(-4, 5):
            for dx in [-3, -2, 2, 3]:
                for dy in [-3, -2, 2, 3]:
                    if b.done("medium"):
                        break
                    p_new = p0 + dx
                    q_new = q0 + dy
                    h_dir = "right" if dx > 0 else "left"
                    v_dir = "upwards" if dy > 0 else "downwards"
                    q = (f"A parabola $f(x)$ has turning point $({p0}; {q0})$. If $g(x)$ is formed by shifting $f(x)$ "
                         f"{abs(dx)} units to the {h_dir} and {abs(dy)} units {v_dir}, state the turning point of $g(x)$.")
                    corr = f"$({p_new}; {q_new})$"
                    wrongs = [
                        f"$({p0 - dx}; {q_new})$",
                        f"$({p_new}; {q0 - dy})$",
                        f"$({p0 - dx}; {q0 - dy})$",
                        f"$({q_new}; {p_new})$",
                        f"$({p_new + 1}; {q_new})$",
                        f"$({p_new}; {q_new + 1})$",
                    ]
                    b.add_q("medium", "Transformations and Shifts", q, corr, wrongs,
                            f"Shifting {abs(dx)} units {h_dir} changes $x$ by {dx:+d}; shifting {abs(dy)} units {v_dir} changes $y$ by {dy:+d}, giving $({p_new}; {q_new})$.")

    # ==========================================================
    # 3. HARD (200): Average Gradient, Hyperbola Symmetry Axes, Parabola-Line Intersections, Finding a/p/q
    # ==========================================================
    # 3a. Average gradient (70)
    hard_grad = 0
    for a in [1, 2, -1]:
        for b_coef in range(-3, 4):
            for x1 in range(-3, 3):
                for x2 in range(x1 + 1, 6):
                    if hard_grad >= 70 or b.done("hard"):
                        break
                    y1 = a * x1 * x1 + b_coef * x1
                    y2 = a * x2 * x2 + b_coef * x2
                    avg = (y2 - y1) / (x2 - x1)
                    if avg == int(avg):
                        avg = int(avg)
                    a_str = "" if a == 1 else ("-" if a == -1 else str(a))
                    b_str = " + x" if b_coef == 1 else (" - x" if b_coef == -1 else (f" + {b_coef}x" if b_coef > 0 else (f" - {abs(b_coef)}x" if b_coef < 0 else "")))
                    q = f"Calculate the average gradient of $f(x) = {a_str}x^2{b_str}$ between $x = {x1}$ and $x = {x2}$."
                    corr = f"${avg}$"
                    wrongs = [f"${avg + o}$" for o in [-4, -2, -1, 1, 2, 3, 5] if avg + o != avg]
                    x1_den = f"({x1})" if x1 < 0 else str(x1)
                    if b.add_q("hard", "Average Gradient", q, corr, wrongs, f"Average gradient $= \\frac{{f({x2}) - f({x1})}}{{{x2} - {x1_den}}} = {avg}$."):
                        hard_grad += 1

    # 3b. Axes of symmetry of hyperbola (70)
    hard_sym = 0
    for a in [2, 3, 4, 5, -2, -3, -4]:
        for p in range(-5, 6):
            for q_val in range(-5, 6):
                if hard_sym >= 70 or b.done("hard"):
                    break
                c_pos = q_val - p
                c_neg = q_val + p
                c_pos_str = f"+ {c_pos}" if c_pos > 0 else (f"- {abs(c_pos)}" if c_pos < 0 else "")
                p_str = f"- {p}" if p > 0 else (f"+ {abs(p)}" if p < 0 else "")
                q_str = f"+ {q_val}" if q_val > 0 else (f"- {abs(q_val)}" if q_val < 0 else "")
                q = f"Find the equation of the axis of symmetry with a positive gradient for $h(x) = \\frac{{{a}}}{{x {p_str}}} {q_str}$."
                corr = f"$y = x {c_pos_str}$".strip()
                wrongs = [f"$y = -x + {c_neg}$", f"$y = x + {c_neg + 1}$", f"$y = x - {p + q_val + 2}$", f"$y = -x + {c_pos}$", f"$y = x + {p + q_val + 1}$", f"$y = {p}x + {q_val}$"]
                diag_hs = (
                    {"type": "hyperbola_graph", "a": a, "p": p, "q": q_val, "show_asymptote_values": False, "title": "Hyperbola Symmetry"}
                    if hard_sym % 2 == 0 else None
                )
                if b.add_q("hard", "Hyperbolic Functions", q, corr, wrongs,
                           f"Passes through $({p}; {q_val})$ with $m = 1$: $y - {q_val} = 1(x - {p}) \\Rightarrow y = x {c_pos_str}$.",
                           diagram=diag_hs):
                    hard_sym += 1

    # 3c. Finding a parabola equation from turning point & point (remaining hard)
    hard_eq = 0
    for p in range(-4, 5):
        for q_val in range(-5, 6):
            for a in [-3, -2, -1, 1, 2, 3, 4]:
                for dx in [1, 2, 3]:
                    if b.done("hard"):
                        break
                    x_pt = p + dx
                    y_pt = a * dx * dx + q_val
                    q = f"A parabola $f(x) = a(x - p)^2 + q$ has turning point $({p}; {q_val})$ and passes through $({x_pt}; {y_pt})$. Calculate the value of $a$."
                    corr = f"$a = {a}$"
                    wrongs = [f"$a = {-a}$"] + [f"$a = {a + o}$" for o in [-3, -2, -1, 1, 2, 3] if a + o != 0 and a + o != a and a + o != -a]
                    diag_heq = (
                        {"type": "cartesian_graph", "show_coords": False, "title": "Parabola Equation"}
                        if hard_eq % 2 == 0 else None
                    )
                    if b.add_q("hard", "Determining Function Equations", q, corr, wrongs,
                               f"Substitute $({x_pt}; {y_pt})$ into $y = a(x - ({p}))^2 + ({q_val})$: ${y_pt} = a({dx})^2 + ({q_val}) \\Rightarrow a = {a}$.",
                               diagram=diag_heq):
                        hard_eq += 1

    b.save()


if __name__ == "__main__":
    generate_math11_functions()
