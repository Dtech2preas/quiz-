"""Grade 10 Mathematics — Functions and Graphs (Paper 1, CAPS Term 2).

DBE scope: linear y = mx + c, parabola y = ax^2 + q, hyperbola y = a/x + q,
exponential y = a*b^x + q (VERTICAL SHIFT q ONLY), reflections in the
x- and y-axes, intersections f(x) = g(x), and DBE exam staples:
f(x) >= 0 and vertical length AB between graphs.
EXCLUDED: horizontal shift p (even in distractors!), inverse f^{-1}, log graphs.
"""

import os
import sys
from fractions import Fraction

cur_dir = os.path.dirname(os.path.abspath(__file__))
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import (  # noqa: E402
    CP, K, PS, RP, Math10Bank, coord, fmt_coeff, fmt_frac, fmt_linear, fmt_num, fmt_signed_const, m, memo, nonzero, numeric_wrongs,
)

bank = Math10Bank(
    "paper1_math10_functions.json",
    "MATH10_P1_FUN",
    "Functions and Graphs",
    "paper1",
    term=2,
    default_seed=10106,
)


def _fmt_parab(a: int, q: int) -> str:
    lead = "x^2" if a == 1 else ("-x^2" if a == -1 else f"{a}x^2")
    return f"{lead}{fmt_signed_const(q)}"


def _fmt_hyp(a: int, q: int) -> str:
    frac = f"\\frac{{{a}}}{{x}}" if a > 0 else f"-\\frac{{{abs(a)}}}{{x}}"
    return f"{frac}{fmt_signed_const(q)}"


def _fmt_exp(a: int, b: int, q: int) -> str:
    if a == 1:
        lead = f"{b}^x"
    elif a == -1:
        lead = f"-{b}^x"
    else:
        lead = f"{a} \\cdot {b}^x"
    return f"{lead}{fmt_signed_const(q)}"


# ===========================================================================
# EASY (300) — Knowledge & Routine Procedures
# ===========================================================================

@bank.archetype("easy", "Parabola Turning Point & Range", K, visual=True)
def e_parabola_tp_range(rng):
    a = nonzero(rng, -4, 4)
    q = nonzero(rng, -9, 9)
    eq = _fmt_parab(a, q)
    if rng.choice([True, False]):
        ans = m(coord(0, q))
        wrongs = [
            m(coord(q, 0)),
            m(coord(0, -q)),
            m(coord(a, q)),
            m(coord(0, q + 1)),
            m(coord(0, q - 1)),
            m(coord(1, a + q)),
        ]
        return {
            "q": f"Write down the coordinates of the turning point of $f(x) = {eq}$.",
            "a": ans,
            "wrongs": wrongs,
            "memo": memo(
                f"For a Grade 10 parabola $f(x) = ax^2 + q$, the axis of symmetry is $x = 0$.",
                f"Substitute $x = 0$: $f(0) = {q}$, so the turning point is ${coord(0, q)}$.",
                answer=ans,
            ),
            "diagram": {
                "type": "cartesian_graph",
                "graph_type": "parabola",
                "turning_point": coord(0, q),
                "y_intercept": str(q),
                "title": f"f(x) = {eq}",
            },
        }
    op = "\\ge" if a > 0 else "\\le"
    wrong_op = "\\le" if a > 0 else "\\ge"
    ans = m(f"y {op} {q}")
    wrongs = [
        m(f"y {wrong_op} {q}"),
        m(f"y {op} {-q}"),
        m(f"y {op} {q + 1}"),
        m(f"y {op} {q - 1}"),
        m("y \\in \\mathbb{R}"),
        m(f"y {wrong_op} {-q}"),
    ]
    return {
        "q": f"Determine the range of the parabola $f(x) = {eq}$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Since $a = {a} {'> 0' if a > 0 else '< 0'}$, the parabola has a {'minimum' if a > 0 else 'maximum'} value at its turning point ${coord(0, q)}$.",
            f"Therefore the range is $y {op} {q}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "cartesian_graph",
            "graph_type": "parabola",
            "turning_point": coord(0, q),
            "y_intercept": str(q),
            "title": f"f(x) = {eq}",
        },
    }


@bank.archetype("easy", "Hyperbola Asymptotes", K, visual=True)
def e_hyperbola_asymp(rng):
    a = nonzero(rng, -8, 8)
    q = nonzero(rng, -7, 7)
    eq = _fmt_hyp(a, q)
    ans = m(f"x = 0 \\text{{ and }} y = {q}")
    wrongs = [
        m(f"x = 0 \\text{{ and }} y = {-q}"),
        m(f"x = {q} \\text{{ and }} y = 0"),
        m(f"x = {a} \\text{{ and }} y = {q}"),
        m(f"x = 0 \\text{{ and }} y = {a}"),
        m(f"x = 0 \\text{{ and }} y = {q + 1}"),
        m(f"x = 0 \\text{{ and }} y = {q - 1}"),
    ]
    return {
        "q": f"Write down the equations of the asymptotes of $g(x) = {eq}$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"For $g(x) = \\frac{{a}}{{x}} + q$, division by zero is not permitted when $x = 0$ (vertical asymptote).",
            f"As $|x| \\to \\infty$, $\\frac{{{a}}}{{x}} \\to 0$, so the horizontal asymptote is $y = {q}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "hyperbola_graph",
            "a": a,
            "p": 0,
            "q": q,
            "show_asymptote_values": False,
            "title": f"g(x) = {a}/x {'+' if q > 0 else '-'} {abs(q)}",
        },
    }


@bank.archetype("easy", "Exponential Asymptote & y-Intercept", K, visual=True)
def e_exp_asymp_yint(rng):
    b = rng.choice([2, 3, 4])
    a = nonzero(rng, -4, 4)
    q = nonzero(rng, -6, 6)
    if a + q == 0:
        return None
    eq = _fmt_exp(a, b, q)
    y_int = a + q
    ans = m(coord(0, y_int))
    wrongs = [
        m(coord(0, q)),
        m(coord(0, a)),
        m(coord(0, a * b + q)),
        m(coord(0, -y_int)),
        m(coord(0, y_int + 1)),
        m(coord(y_int, 0)),
    ]
    return {
        "q": f"Determine the coordinates of the $y$-intercept of $h(x) = {eq}$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Set $x = 0$: $h(0) = {a} \\cdot {b}^0 {fmt_signed_const(q)}$.",
            f"Since ${b}^0 = 1$, $h(0) = {a} {fmt_signed_const(q)} = {y_int}$, giving ${coord(0, y_int)}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "exponential_log_graph",
            "a": a,
            "q": q,
            "base": b,
            "func_label": "y = h(x)",
            "show_asymptote_value": True,
            "only_exp": True,
            "hide_inverse": True,
            "title": f"h(x) = {a}·{b}^x {'+' if q > 0 else '-'} {abs(q)}",
        },
    }


@bank.archetype("easy", "Linear Function Intercepts", RP)
def e_linear_intercepts(rng):
    m_val = nonzero(rng, -5, 5)
    x_int = nonzero(rng, -6, 6)
    c_val = -m_val * x_int
    eq = fmt_linear(m_val, c_val)
    ans = m(coord(x_int, 0))
    wrongs = [
        m(coord(-x_int, 0)),
        m(coord(0, c_val)),
        m(coord(0, x_int)),
        m(coord(x_int + 1, 0)),
        m(coord(x_int - 1, 0)),
        m(coord(m_val, 0)),
    ]
    return {
        "q": f"Determine the $x$-intercept of the straight line $f(x) = {eq}$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"At the $x$-intercept, $f(x) = 0$: ${eq} = 0$.",
            f"Solve for $x$: ${fmt_coeff(m_val, 'x', first=True)} = {-c_val} \\implies x = {x_int}$, giving ${coord(x_int, 0)}$.",
            answer=ans,
        ),
    }


# ===========================================================================
# MEDIUM (500) — Routine & Complex Procedures
# ===========================================================================

@bank.archetype("medium", "Parabola x-Intercepts & DBE Sign Interval f(x) >= 0", CP, visual=True)
def m_parabola_sign_interval(rng):
    k = rng.randint(1, 6)
    a = rng.choice([1, -1, 2, -2])
    q = -a * (k * k)
    eq = _fmt_parab(a, q)
    if a < 0:
        ans = m(f"-{k} \\le x \\le {k}")
        wrongs = [
            m(f"x \\le -{k} \\text{{ or }} x \\ge {k}"),
            m(f"-{k} < x < {k}"),
            m(f"0 \\le x \\le {k}"),
            m(f"x \\ge -{k}"),
            m(f"x \\le {k}"),
            m(f"-{k + 1} \\le x \\le {k + 1}"),
        ]
    else:
        ans = m(f"x \\le -{k} \\text{{ or }} x \\ge {k}")
        wrongs = [
            m(f"-{k} \\le x \\le {k}"),
            m(f"x < -{k} \\text{{ or }} x > {k}"),
            m(f"x \\ge {k}"),
            m(f"x \\le -{k}"),
            m(f"x \\le -{k + 1} \\text{{ or }} x \\ge {k + 1}"),
            m(f"-{k} \\le x \\le 0"),
        ]
    return {
        "q": f"Given $f(x) = {eq}$, for which values of $x$ is $f(x) \\ge 0$?",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Find the $x$-intercepts by setting $f(x) = 0$: ${eq} = 0 \\implies x^2 = {k * k} \\implies x = \\pm {k}$.",
            f"Since $a = {a} < 0$ (concave down)" if a < 0 else f"Since $a = {a} > 0$ (concave up)" + f", the graph is on or above the $x$-axis for ${ans.strip('$')}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "cartesian_graph",
            "graph_type": "parabola",
            "turning_point": coord(0, q),
            "y_intercept": str(q),
            "title": f"f(x) = {eq}",
        },
    }


@bank.archetype("medium", "Find Equation of Parabola from Turning Point & Point", RP)
def m_find_parabola_eq(rng):
    q = nonzero(rng, -7, 7)
    a = nonzero(rng, -4, 4)
    x1 = rng.randint(1, 3)
    y1 = a * (x1 ** 2) + q
    ans = m(f"f(x) = {_fmt_parab(a, q)}")
    wrongs = [
        m(f"f(x) = {_fmt_parab(-a, q)}"),
        m(f"f(x) = {_fmt_parab(a, -q)}"),
        m(f"f(x) = {_fmt_parab(a + 1 if a != -1 else 2, q)}"),
        m(f"f(x) = {_fmt_parab(a - 1 if a != 1 else -2, q)}"),
        m(f"f(x) = {_fmt_parab(a, q + 1)}"),
        m(f"f(x) = {_fmt_parab(a, q - 1)}"),
    ]
    return {
        "q": f"A parabola $f(x) = ax^2 + q$ has turning point ${coord(0, q)}$ and passes through ${coord(x1, y1)}$. Determine the equation of $f$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"From the turning point ${coord(0, q)}$, we have $q = {q}$, so $f(x) = ax^2 {fmt_signed_const(q)}$.",
            f"Substitute ${coord(x1, y1)}$: ${y1} = a({x1})^2 {fmt_signed_const(q)} \\implies {fmt_coeff(x1 * x1, 'a', first=True)} = {y1 - q} \\implies a = {a}$.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "Hyperbola Axes of Symmetry", CP, visual=True)
def m_hyperbola_sym(rng):
    a = nonzero(rng, -6, 6)
    q = nonzero(rng, -8, 8)
    pos = rng.choice([True, False])
    ans = m(f"y = x{fmt_signed_const(q)}") if pos else m(f"y = -x{fmt_signed_const(q)}")
    wrongs = [
        m(f"y = -x{fmt_signed_const(q)}") if pos else m(f"y = x{fmt_signed_const(q)}"),
        m(f"y = x{fmt_signed_const(-q)}"),
        m(f"y = -x{fmt_signed_const(-q)}"),
        m(f"y = x{fmt_signed_const(q + 1)}"),
        m(f"y = x{fmt_signed_const(q - 1)}"),
        m(f"y = {fmt_linear(a if abs(a) > 1 else 2, q)}"),
    ]
    kind_txt = "positive" if pos else "negative"
    eq = _fmt_hyp(a, q)
    return {
        "q": f"Determine the equation of the axis of symmetry of $f(x) = {eq}$ that has a {kind_txt} gradient.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"The axes of symmetry of $f(x) = \\frac{{a}}{{x}} + q$ have gradients $\\pm 1$ and pass through the intersection of the asymptotes ${coord(0, q)}$.",
            f"Using $m = {'1' if pos else '-1'}$ and $c = {q}$, the equation is ${ans.strip('$')}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "hyperbola_graph",
            "a": a,
            "p": 0,
            "q": q,
            "title": f"f(x) = {a}/x {'+' if q > 0 else '-'} {abs(q)}",
        },
    }


@bank.archetype("medium", "Reflection in x-Axis or y-Axis", RP)
def m_reflection(rng):
    axis = rng.choice(["x", "y"])
    kind = rng.choice(["parabola", "exp"])
    if kind == "parabola":
        a = nonzero(rng, -4, 4)
        q = nonzero(rng, -6, 6)
        orig = _fmt_parab(a, q)
        if axis == "x":
            new_eq = _fmt_parab(-a, -q)
            ans = m(f"g(x) = {new_eq}")
            wrongs = [
                m(f"g(x) = {_fmt_parab(-a, q)}"),
                m(f"g(x) = {_fmt_parab(a, -q)}"),
                m(f"g(x) = {_fmt_parab(a, q)}"),
                m(f"g(x) = {_fmt_parab(-a, q + 1)}"),
                m(f"g(x) = {_fmt_parab(-a, -q + 1)}"),
                m(f"g(x) = {_fmt_parab(a, -q - 1)}"),
            ]
            return {
                "q": f"Write down the equation of $g(x)$ formed by reflecting $f(x) = {orig}$ across the $x$-axis.",
                "a": ans,
                "wrongs": wrongs,
                "memo": memo(
                    f"Reflecting across the $x$-axis maps $y \\mapsto -y$, so $g(x) = -f(x)$.",
                    f"Negate every term: $g(x) = -({orig}) = {new_eq}$.",
                    answer=ans,
                ),
            }
        # y-axis reflection of a*b^x + q -> a*(1/b)^x + q
    b = rng.choice([2, 3, 5])
    a = nonzero(rng, -3, 3)
    q = nonzero(rng, -5, 5)
    orig = _fmt_exp(a, b, q)
    if axis == "x":
        new_eq = _fmt_exp(-a, b, -q)
        ans = m(f"g(x) = {new_eq}")
        wrongs = [
            m(f"g(x) = {_fmt_exp(-a, b, q)}"),
            m(f"g(x) = {_fmt_exp(a, b, -q)}"),
            m(f"g(x) = {a} \\cdot \\left(\\frac{{1}}{{{b}}}\\right)^x {fmt_signed_const(q)}"),
            m(f"g(x) = {a} \\cdot {b}^{{-x}} {fmt_signed_const(-q)}"),
            m(f"g(x) = {_fmt_exp(-a, b, -q + 1)}"),
            m(f"g(x) = {_fmt_exp(a, b, q + 1)}"),
        ]
        return {
            "q": f"Determine the equation of $g(x)$ if $f(x) = {orig}$ is reflected in the $x$-axis.",
            "a": ans,
            "wrongs": wrongs,
            "memo": memo(
                f"Reflection in the $x$-axis gives $g(x) = -f(x)$.",
                f"Negate both terms: $g(x) = {new_eq}$.",
                answer=ans,
            ),
        }
    a_prefix = "" if a == 1 else ("-" if a == -1 else f"{a} \\cdot ")
    lead = f"{a_prefix}\\left(\\frac{{1}}{{{b}}}\\right)^x"
    new_eq = f"{lead}{fmt_signed_const(q)}"
    ans = m(f"g(x) = {new_eq}")
    wrongs = [
        m(f"g(x) = {_fmt_exp(-a, b, q)}"),
        m(f"g(x) = {_fmt_exp(a, b, -q)}"),
        m(f"g(x) = {_fmt_exp(-a, b, -q)}"),
        m(f"g(x) = {a_prefix}\\left(\\frac{{1}}{{{b}}}\\right)^x {fmt_signed_const(-q)}"),
        m(f"g(x) = {_fmt_exp(a, b, q + 1)}"),
        m(f"g(x) = {_fmt_exp(-a, b, q + 1)}"),
    ]
    return {
        "q": f"Determine the equation of $g(x)$ if $f(x) = {orig}$ is reflected across the $y$-axis.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Reflection across the $y$-axis replaces $x$ with $-x$: $g(x) = f(-x)$.",
            f"Using ${b}^{{-x}} = \\left(\\frac{{1}}{{{b}}}\\right)^x$, we obtain $g(x) = {new_eq}$.",
            answer=ans,
        ),
    }


# ===========================================================================
# HARD (200) — Complex Procedures & Problem-Solving
# ===========================================================================

@bank.archetype("hard", "Vertical Length AB Between Two Graphs", CP)
def h_vertical_length_ab(rng):
    a = nonzero(rng, -2, 2)
    q = rng.randint(-6, 6)
    m_l = nonzero(rng, -3, 3)
    c_l = rng.randint(-6, 6)
    k = nonzero(rng, -3, 3)
    yf = a * (k ** 2) + q
    yg = m_l * k + c_l
    if yf == yg:
        return None
    dist = abs(yf - yg)
    unit_lbl = "unit" if dist == 1 else "units"
    ans = f"{dist} {unit_lbl}"
    wrongs = [f"{v} {'unit' if v == 1 else 'units'}" for v in [abs(yf + yg), dist + 1, max(1, dist - 1), dist + 2, abs(yf), abs(yg), dist + 3] if v != dist]
    f_eq = _fmt_parab(a, q)
    g_eq = fmt_linear(m_l, c_l)
    yg_disp = f"({yg})" if yg < 0 else str(yg)
    return {
        "q": (
            f"Given $f(x) = {f_eq}$ and $g(x) = {g_eq}$. Points $A$ on $f$ and $B$ on $g$ both lie on the vertical line $x = {k}$. "
            f"Calculate the vertical length of $AB$."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Evaluate both functions at $x = {k}$: $f({k}) = {yf}$ and $g({k}) = {yg}$.",
            f"The vertical distance is $|f({k}) - g({k})| = |{yf} - {yg_disp}| = {dist}$ {unit_lbl}.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Intersection of Parabola and Straight Line", CP)
def h_parabola_line_intersect(rng):
    # ax^2 + q = mx + c -> ax^2 - mx + (q - c) = 0 with integer roots r1, r2
    a = rng.choice([1, -1])
    r1 = nonzero(rng, -4, 4)
    r2 = nonzero(rng, -4, 4, exclude=[r1])
    q = nonzero(rng, -6, 6)
    # a(x - r1)(x - r2) = ax^2 - a(r1+r2)x + a*r1*r2
    m_l = a * (r1 + r2)
    c_l = q - a * r1 * r2
    if m_l == 0 or c_l == 0:
        return None
    y1 = m_l * r1 + c_l
    y2 = m_l * r2 + c_l
    pick_pos = rng.choice([True, False])
    rx, ry = (r2, y2) if (r2 > r1 and pick_pos) or (r1 > r2 and not pick_pos) else (r1, y1)
    other_x, other_y = (r1, y1) if rx == r2 else (r2, y2)
    ans = m(coord(rx, ry))
    wrongs = [
        m(coord(other_x, other_y)),
        m(coord(-rx, ry)),
        m(coord(rx, -ry)) if ry != 0 else m(coord(rx, 1)),
        m(coord(ry, rx)) if rx != ry else m(coord(rx + 1, ry)),
        m(coord(rx + 1, ry + m_l)),
        m(coord(0, q)),
    ]
    which = "greater" if rx > other_x else "smaller"
    return {
        "q": (
            f"The graphs of $f(x) = {_fmt_parab(a, q)}$ and $g(x) = {fmt_linear(m_l, c_l)}$ intersect at two points. "
            f"Determine the coordinates of the intersection point with the {which} $x$-value."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Set $f(x) = g(x)$: ${_fmt_parab(a, q)} = {fmt_linear(m_l, c_l)}$.",
            f"Rearrange and factorise to find $x = {r1}$ or $x = {r2}$.",
            f"The {which} $x$-value is $x = {rx}$, with $y = {m_l}({rx}) {'+' if c_l > 0 else '-'} {abs(c_l)} = {ry}$, giving ${coord(rx, ry)}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Find Exponential Parameters a and q from Graph Info", PS)
def h_exp_find_a_q(rng):
    b = rng.choice([2, 3])
    q = nonzero(rng, -5, 5)
    a = nonzero(rng, -3, 3)
    x1 = rng.randint(1, 2)
    y0 = a + q
    y1 = a * (b ** x1) + q
    ans = m(f"f(x) = {_fmt_exp(a, b, q)}")
    wrongs = [
        m(f"f(x) = {_fmt_exp(-a, b, q)}"),
        m(f"f(x) = {_fmt_exp(a, b, -q)}"),
        m(f"f(x) = {_fmt_exp(a + 1 if a != -1 else 2, b, q)}"),
        m(f"f(x) = {_fmt_exp(a, b, q + 1)}"),
        m(f"f(x) = {_fmt_exp(y0, b, q)}"),
        m(f"f(x) = {_fmt_exp(a, b + 1, q)}"),
    ]
    return {
        "q": (
            f"An exponential function $f(x) = a \\cdot {b}^x + q$ has horizontal asymptote $y = {q}$ "
            f"and passes through ${coord(x1, y1)}$. Determine the equation of $f$."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"The horizontal asymptote gives $q = {q}$, so $f(x) = a \\cdot {b}^x {fmt_signed_const(q)}$.",
            f"Substitute ${coord(x1, y1)}$: ${y1} = a({b}^{{{x1}}}) {fmt_signed_const(q)} \\implies {b ** x1}a = {y1 - q} \\implies a = {a}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Find Hyperbola Equation & Domain/Range Synthesis", PS)
def h_hyperbola_from_asymp_pt(rng):
    q = nonzero(rng, -6, 6)
    a = nonzero(rng, -8, 8)
    x1 = nonzero(rng, -4, 4)
    if a % x1 != 0:
        return None
    y1 = a // x1 + q
    k = nonzero(rng, -4, 4, exclude=[x1])
    if a % k != 0:
        return None
    yk = a // k + q
    ans = str(yk)
    wrongs = numeric_wrongs(yk, lambda v: str(int(round(v))), extra=[yk + 1, yk - 1, -yk, q, a // k], integer=True)
    return {
        "q": (
            f"A hyperbola $f(x) = \\frac{{a}}{{x}} + q$ has horizontal asymptote $y = {q}$ and passes through ${coord(x1, y1)}$. "
            f"Calculate the value of $f({k})$."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"From the asymptote $y = {q}$, we have $q = {q}$.",
            f"Substitute ${coord(x1, y1)}$: ${y1} = \\frac{{a}}{{{x1}}} {'+' if q > 0 else '-'} {abs(q)} \\implies a = {a}$.",
            f"Evaluate $f({k}) = \\frac{{{a}}}{{{k}}} {'+' if q > 0 else '-'} {abs(q)} = {yk}$.",
            answer=ans,
        ),
    }


if __name__ == "__main__":
    bank.save()
