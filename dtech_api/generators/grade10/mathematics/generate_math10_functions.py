import os
import random
import sys
from fractions import Fraction

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import Math10BankBuilder, fmt_coeff, fmt_linear, fmt_num, fmt_signed_const


def _fmt_frac_or_int(fr: Fraction) -> str:
    if fr.denominator == 1:
        return str(fr.numerator)
    if fr.numerator < 0:
        return f"-\\frac{{{abs(fr.numerator)}}}{{{fr.denominator}}}"
    return f"\\frac{{{fr.numerator}}}{{{fr.denominator}}}"


def generate_math10_functions():
    random.seed(10105)
    b = Math10BankBuilder(
        "paper1_math10_functions.json",
        "MATH10_P1_FUNC",
        "Functions and Graphs",
        "paper1",
    )

    # ==========================================================
    # 1. EASY (300): Straight Lines, Parabola y=ax^2+q TP & Range, Hyperbola/Exponential Asymptotes (NO p-shift!)
    # ==========================================================
    # 1a. Parabola y = ax^2 + q turning point & range (100)
    easy_par = 0
    for a in [-4, -3, -2, -1, 1, 2, 3, 4]:
        for q_v in range(-12, 13):
            if easy_par >= 100 or b.done("easy"):
                break
            if q_v == 0:
                continue
            a_str = "" if a == 1 else ("-" if a == -1 else str(a))
            eq = f"f(x) = {a_str}x^2{fmt_signed_const(q_v)}"
            if easy_par % 2 == 0:
                q_txt = f"State the turning point of the parabola ${eq}$."
                corr = f"$(0; {q_v})$"
                wrongs = [f"$({q_v}; 0)$", f"$(0; {-q_v})$", f"$({a}; {q_v})$", f"$(0; {q_v + 1})$", f"$(0; {q_v - 1})$", f"$({-a}; {q_v})$"]
                expl = f"For $y = ax^2 + q$, the axis of symmetry is $x = 0$, so the turning point is $(0; {q_v})$."
            else:
                q_txt = f"State the range of the quadratic function ${eq}$."
                corr = f"$y \\ge {q_v}$" if a > 0 else f"$y \\le {q_v}$"
                wrongs = [
                    f"$y \\le {q_v}$" if a > 0 else f"$y \\ge {q_v}$",
                    f"$y > {q_v}$" if a > 0 else f"$y < {q_v}$",
                    f"$y \\ge {-q_v}$",
                    f"$y \\le {-q_v}$",
                    f"$y \\in \\mathbb{{R}}$",
                    f"$y \\ge {q_v + 1}$" if a > 0 else f"$y \\le {q_v - 1}$",
                ]
                expl = f"Since $a = {a}$ ({'minimum' if a > 0 else 'maximum'} at $y = {q_v}$), the range is {corr}."
            diag = (
                {"type": "cartesian_graph", "a_sign": 1 if a > 0 else -1, "vertex_x": 0, "vertex_y": q_v, "show_coords": False, "title": "Grade 10 Parabola"}
                if (easy_par // 2) % 2 == 0 else None
            )
            if b.add_q("easy", "Parabola y = ax^2 + q", q_txt, corr, wrongs, expl, diagram=diag):
                easy_par += 1

    # 1b. Hyperbola y = a/x + q asymptotes (100)
    easy_hyp = 0
    for a in [-8, -6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 8]:
        for q_v in range(-7, 8):
            if easy_hyp >= 100 or b.done("easy"):
                break
            if q_v == 0:
                continue
            eq = f"g(x) = \\frac{{{a}}}{{x}}{fmt_signed_const(q_v)}"
            q_txt = f"Write down the equations of the asymptotes of the hyperbola ${eq}$."
            corr = f"$x = 0$ and $y = {q_v}$"
            wrongs = [
                f"$x = {q_v}$ and $y = 0$",
                f"$x = 0$ and $y = {-q_v}$",
                f"$x = {a}$ and $y = {q_v}$",
                f"$x = {-a}$ and $y = {q_v}$",
                f"$x = 0$ and $y = {q_v + 1}$",
                f"$x = {q_v}$ and $y = {a}$",
            ]
            diag = (
                {"type": "hyperbola_graph", "a": a, "p": 0, "q": q_v, "show_asymptote_values": False, "title": "Grade 10 Hyperbola"}
                if easy_hyp % 2 == 0 else None
            )
            if b.add_q("easy", "Hyperbola y = a/x + q", q_txt, corr, wrongs,
                       f"Denominator $x = 0$ gives vertical asymptote $x = 0$; constant shift gives horizontal asymptote $y = {q_v}$.",
                       diagram=diag):
                easy_hyp += 1

    # 1c. Exponential y = a * b^x + q range & asymptote (remaining easy -> 300)
    easy_exp = 0
    for a in [-3, -2, -1, 1, 2, 3, 4]:
        for base in [2, 3, 4, 5]:
            for q_v in range(-6, 7):
                if b.done("easy"):
                    break
                if q_v == 0:
                    continue
                a_lead = "" if a == 1 else ("-" if a == -1 else f"{a} \\cdot ")
                eq = f"h(x) = {a_lead}{base}^x{fmt_signed_const(q_v)}"
                q_txt = f"State the range of the exponential function ${eq}$."
                corr = f"$y > {q_v}$" if a > 0 else f"$y < {q_v}$"
                wrongs = [
                    f"$y \\ge {q_v}$" if a > 0 else f"$y \\le {q_v}$",
                    f"$y < {q_v}$" if a > 0 else f"$y > {q_v}$",
                    f"$y > {-q_v}$",
                    f"$y < {-q_v}$",
                    f"$y \\in \\mathbb{{R}}$",
                    f"$y > 0$",
                ]
                diag = (
                    {"type": "exponential_log_graph", "only_exp": True, "title": "Grade 10 Exponential Function"}
                    if easy_exp % 2 == 0 else None
                )
                if b.add_q("easy", "Exponential y = a b^x + q", q_txt, corr, wrongs,
                           f"Horizontal asymptote is $y = {q_v}$. Because $a = {a}$, the curve lies {'above' if a > 0 else 'below'} $y = {q_v}$, so {corr}.",
                           diagram=diag):
                    easy_exp += 1

    # ==========================================================
    # 2. MEDIUM (500): Intercepts, Finding Coefficients (a, q), Reflections & Vertical Shifts
    # ==========================================================
    # 2a. Straight line x- and y-intercepts + gradient (120)
    med_lin = 0
    for m in [-4, -3, -2, 2, 3, 4, 5]:
        for x_int in range(-6, 7):
            if med_lin >= 120 or b.done("medium"):
                break
            if x_int == 0:
                continue
            c = -m * x_int
            eq = f"y = {fmt_linear(m, c)}"
            q_txt = f"Determine the $x$-intercept and $y$-intercept of the straight line ${eq}$."
            corr = f"$x$-int $({x_int}; 0)$ and $y$-int $(0; {c})$"
            wrongs = [
                f"$x$-int $({-x_int}; 0)$ and $y$-int $(0; {c})$",
                f"$x$-int $({c}; 0)$ and $y$-int $(0; {x_int})$",
                f"$x$-int $({x_int}; 0)$ and $y$-int $(0; {-c})$",
                f"$x$-int $(0; {x_int})$ and $y$-int $({c}; 0)$",
                f"$x$-int $({m}; 0)$ and $y$-int $(0; {c})$",
                f"$x$-int $({x_int + 1}; 0)$ and $y$-int $(0; {c})$",
            ]
            if b.add_q("medium", "Straight Line Functions", q_txt, corr, wrongs,
                       f"For $x$-int set $y = 0$: ${fmt_linear(m, c)} = 0 \\Rightarrow x = {x_int}$. For $y$-int set $x = 0$: $y = {c}$."):
                med_lin += 1

    # 2b. Parabola y = ax^2 + q: find x-intercepts when -q/a is a perfect square (130)
    med_px = 0
    for a in [-3, -2, -1, 1, 2, 3]:
        for root in range(1, 9):
            if med_px >= 130 or b.done("medium"):
                break
            q_v = -a * (root * root)
            a_str = "" if a == 1 else ("-" if a == -1 else str(a))
            eq = f"f(x) = {a_str}x^2{fmt_signed_const(q_v)}"
            q_txt = f"Calculate the $x$-intercepts of the parabola ${eq}$."
            corr = f"$(-{root}; 0)$ and $({root}; 0)$"
            wrongs = [
                f"$(0; -{root})$ and $(0; {root})$",
                f"$(-{root * root}; 0)$ and $({root * root}; 0)$",
                f"$(0; {q_v})$ and $({root}; 0)$",
                f"$(-{root + 1}; 0)$ and $({root + 1}; 0)$",
                f"$(-{max(1, root - 1)}; 0)$ and $({max(1, root - 1)}; 0)$" if root > 1 else "$(-9; 0)$ and $(9; 0)$",
                f"$({root}; 0)$ only",
            ]
            diag = (
                {"type": "cartesian_graph", "a_sign": 1 if a > 0 else -1, "vertex_x": 0, "vertex_y": q_v, "show_coords": False, "title": "Parabola Intercepts"}
                if med_px % 2 == 0 else None
            )
            if b.add_q("medium", "Parabola y = ax^2 + q", q_txt, corr, wrongs,
                       f"Set $f(x) = 0$: ${a}x^2 = {-q_v} \\Rightarrow x^2 = {root * root} \\Rightarrow x = \\pm {root}$.",
                       diagram=diag):
                med_px += 1

    # Also add vertical shifts of y = ax^2 + q so 2a/2b/2c comfortably hit 500
    for a in [-3, -2, -1, 1, 2, 3]:
        for q_v in range(-6, 7):
            for shift in [-5, -4, -3, -2, 2, 3, 4, 5]:
                if med_px >= 130 or b.done("medium"):
                    break
                if q_v == 0:
                    continue
                q_new = q_v + shift
                a_str = "" if a == 1 else ("-" if a == -1 else str(a))
                dir_w = "upwards" if shift > 0 else "downwards"
                eq = f"f(x) = {a_str}x^2{fmt_signed_const(q_v)}"
                eq_new = f"g(x) = {a_str}x^2{fmt_signed_const(q_new)}"
                q_txt = f"The graph of ${eq}$ is shifted ${abs(shift)}$ units {dir_w} to form $g(x)$. Write down the equation of $g(x)$."
                corr = f"${eq_new}$"
                wrongs = [
                    f"$g(x) = {a_str}x^2{fmt_signed_const(q_v - shift)}$",
                    f"$g(x) = {-a if a != -1 else ''}x^2{fmt_signed_const(q_new)}$",
                    f"$g(x) = {a_str}x^2{fmt_signed_const(-q_new)}$" if q_new != 0 else f"$g(x) = {a_str}x^2 + {abs(shift) + 1}$",
                    f"$g(x) = {a_str}x^2{fmt_signed_const(q_new + 1)}$",
                    f"$g(x) = {a_str}x^2{fmt_signed_const(q_new - 1)}$",
                    f"$g(x) = {a_str}(x{'-' if shift > 0 else '+'}{abs(shift)})^2{fmt_signed_const(q_v)}$",
                ]
                if b.add_q("medium", "Vertical Shifts and Reflections", q_txt, corr, wrongs,
                           f"Shifting vertically by ${shift}$ changes the constant term: $q_{{new}} = {q_v}{fmt_signed_const(shift)} = {q_new}$, so ${eq_new}$."):
                    med_px += 1

    # 2c. Exponential y-intercepts (120)
    med_exp = 0
    for a in [-3, -2, -1, 1, 2, 3, 4, 5]:
        for base in [2, 3, 4, 5]:
            for q_v in range(-8, 9):
                if med_exp >= 120 or b.done("medium"):
                    break
                if q_v == 0:
                    continue
                y_int = a + q_v
                a_lead = "" if a == 1 else ("-" if a == -1 else f"{a} \\cdot ")
                eq = f"h(x) = {a_lead}{base}^x{fmt_signed_const(q_v)}"
                q_txt = f"Calculate the $y$-intercept of the exponential function ${eq}$."
                corr = f"$(0; {y_int})$"
                wrongs = [
                    f"$(0; {q_v})$",
                    f"$(0; {a})$",
                    f"$(0; {a * base + q_v})$",
                    f"$({y_int}; 0)$",
                    f"$(0; {y_int + 1})$",
                    f"$(0; {y_int - 1})$",
                    f"$(0; {-y_int})$",
                ]
                diag = (
                    {"type": "exponential_log_graph", "only_exp": True, "title": "Exponential y-intercept"}
                    if med_exp % 2 == 0 else None
                )
                if b.add_q("medium", "Exponential y = a b^x + q", q_txt, corr, wrongs,
                           f"At the $y$-intercept, $x = 0$: $y = {a} \\cdot {base}^0{fmt_signed_const(q_v)} = {a}{fmt_signed_const(q_v)} = {y_int}$, giving $(0; {y_int})$.",
                           diagram=diag):
                    med_exp += 1

    # 2d. Hyperbola x-intercepts & reflections across x-axis / y-axis (remaining medium -> 500)
    med_hyp = 0
    for a in [-8, -6, -4, -3, -2, 2, 3, 4, 6, 8]:
        for q_v in [-4, -3, -2, -1, 1, 2, 3, 4]:
            if b.done("medium"):
                break
            x_int = Fraction(-a, q_v)
            eq = f"g(x) = \\frac{{{a}}}{{x}}{fmt_signed_const(q_v)}"
            q_txt = f"Calculate the $x$-intercept of the hyperbola ${eq}$."
            corr = f"$({_fmt_frac_or_int(x_int)}; 0)$"
            wrongs = [
                f"$({_fmt_frac_or_int(-x_int)}; 0)$",
                f"$(0; {_fmt_frac_or_int(x_int)})$",
                f"$({q_v}; 0)$",
                f"$({a}; 0)$",
                f"$({_fmt_frac_or_int(x_int + 1)}; 0)$",
                f"$({_fmt_frac_or_int(x_int - 1)}; 0)$",
            ]
            diag = (
                {"type": "hyperbola_graph", "a": a, "p": 0, "q": q_v, "show_asymptote_values": False, "title": "Hyperbola x-intercept"}
                if med_hyp % 2 == 0 else None
            )
            if b.add_q("medium", "Hyperbola y = a/x + q", q_txt, corr, wrongs,
                       f"Set $g(x) = 0$: $\\frac{{{a}}}{{x}} = {-q_v} \\Rightarrow x = {_fmt_frac_or_int(x_int)}$.",
                       diagram=diag):
                med_hyp += 1

    # Fill remainder of medium with reflections in the x-axis: y = -f(x)
    for a in [-5, -4, -3, -2, 2, 3, 4, 5, 6]:
        for q_v in range(-10, 11):
            if b.done("medium"):
                break
            if q_v == 0:
                continue
            a_str = str(a)
            na_str = str(-a)
            eq = f"f(x) = {a_str}x^2{fmt_signed_const(q_v)}"
            eq_ref = f"g(x) = {na_str}x^2{fmt_signed_const(-q_v)}"
            q_txt = f"Write down the equation of $g(x)$, the reflection of ${eq}$ across the $x$-axis."
            corr = f"${eq_ref}$"
            wrongs = [
                f"$g(x) = {na_str}x^2{fmt_signed_const(q_v)}$",
                f"$g(x) = {a_str}x^2{fmt_signed_const(-q_v)}$",
                f"$g(x) = {na_str}x^2{fmt_signed_const(-q_v + 1)}$",
                f"$g(x) = {na_str}x^2{fmt_signed_const(-q_v - 1)}$",
                f"$g(x) = {a_str}x^2{fmt_signed_const(q_v + 1)}$",
                f"$g(x) = {na_str}x{fmt_signed_const(-q_v)}$",
            ]
            b.add_q("medium", "Vertical Shifts and Reflections", q_txt, corr, wrongs,
                    f"Reflection across the $x$-axis maps $y \\mapsto -y$: $g(x) = -f(x) = -({a_str}x^2{fmt_signed_const(q_v)}) = {na_str}x^2{fmt_signed_const(-q_v)}$.")

    # ==========================================================
    # 3. HARD (200): Determining Equations from Points & Parabola-Line Intersections
    # ==========================================================
    # 3a. Determine a and q of y = ax^2 + q given turning point (0; q) and point (x0; y0) (100)
    hard_eq = 0
    for q_v in range(-6, 7):
        for a in [-4, -3, -2, -1, 1, 2, 3, 4]:
            for x0 in [1, 2, 3, 4]:
                if hard_eq >= 100 or b.done("hard"):
                    break
                if q_v == 0:
                    continue
                y0 = a * x0 * x0 + q_v
                q_txt = (
                    f"A parabola $f(x) = ax^2 + q$ has turning point $(0; {q_v})$ and passes through $({x0}; {y0})$. "
                    f"Calculate the value of $a$."
                )
                corr = f"$a = {a}$"
                wrongs = [f"$a = {-a}$"] + [f"$a = {a + o}$" for o in [-3, -2, -1, 1, 2, 3] if a + o != 0 and a + o != a and a + o != -a]
                diag = (
                    {"type": "cartesian_graph", "a_sign": 1 if a > 0 else -1, "vertex_x": 0, "vertex_y": q_v, "show_coords": False, "title": "Determine Parabola a"}
                    if hard_eq % 2 == 0 else None
                )
                if b.add_q("hard", "Determining Equations", q_txt, corr, wrongs,
                           f"Since the turning point is $(0; {q_v})$, $q = {q_v}$. Substitute $({x0}; {y0})$: ${y0} = a({x0})^2{fmt_signed_const(q_v)} \\Rightarrow {a * x0 * x0} = {x0 * x0}a \\Rightarrow a = {a}$.",
                           diagram=diag):
                    hard_eq += 1

    # 3b. Points of intersection between parabola f(x) = ax^2 + q and line g(x) = mx + c (remaining hard -> 200)
    # Choose roots r1 != r2 with a(x - r1)(x - r2) = 0 => ax^2 - a(r1+r2)x + a*r1*r2 = 0
    # So f(x) = a*x^2 + q_v and g(x) = a*(r1+r2)*x + (q_v - a*r1*r2)
    for a in [1, 2]:
        for r1 in range(-4, 3):
            for r2 in range(r1 + 1, 5):
                for q_v in [-3, -1, 2, 4]:
                    if b.done("hard"):
                        break
                    if r1 == 0 or r2 == 0:
                        continue
                    m = a * (r1 + r2)
                    c = q_v - a * r1 * r2
                    if m == 0 or c == 0:
                        continue
                    a_str = "" if a == 1 else str(a)
                    f_eq = f"{a_str}x^2{fmt_signed_const(q_v)}"
                    g_eq = fmt_linear(m, c)
                    q_txt = f"Determine the $x$-coordinates where $f(x) = {f_eq}$ and $g(x) = {g_eq}$ intersect."
                    corr = f"$x = {r1}$ or $x = {r2}$"
                    wrongs = [
                        f"$x = {-r1}$ or $x = {-r2}$",
                        f"$x = {-r1}$ or $x = {r2}$",
                        f"$x = {r1}$ or $x = {-r2}$",
                        f"$x = {r1 + 1}$ or $x = {r2 - 1}$",
                        f"$x = {r1 - 1}$ or $x = {r2 + 1}$",
                        f"$x = {r1}$ or $x = {r2 + 2}$",
                    ]
                    b.add_q("hard", "Graph Intersections", q_txt, corr, wrongs,
                            f"Equate $f(x) = g(x)$: ${f_eq} = {g_eq} \\Rightarrow {a_str}x^2{fmt_coeff(-m, 'x', False)}{fmt_signed_const(q_v - c)} = 0 \\Rightarrow x = {r1}$ or $x = {r2}$.")

    b.save()


if __name__ == "__main__":
    generate_math10_functions()
