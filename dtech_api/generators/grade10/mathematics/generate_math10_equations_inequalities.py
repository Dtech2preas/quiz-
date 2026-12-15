"""Grade 10 Mathematics — Equations and Inequalities (Paper 1, CAPS Term 1).

DBE scope: linear equations (with brackets/fractions), factorable quadratic
equations (DOTS, HCF, monic & non-monic trinomials), simultaneous linear
equations, literal equations (changing the subject), linear & compound
inequalities (with number-line SVGs), and contextual word problems.
EXCLUDED: quadratic formula, completing the square, nature of roots,
quadratic inequalities.
"""

import os
import sys
from fractions import Fraction

cur_dir = os.path.dirname(os.path.abspath(__file__))
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import (  # noqa: E402
    CP, K, PS, RP, Math10Bank, fmt_bin, fmt_coeff, fmt_frac, fmt_linear, fmt_num, fmt_quad, m, memo, nonzero, numeric_wrongs,
)

bank = Math10Bank(
    "paper1_math10_equations_inequalities.json",
    "MATH10_P1_EQ",
    "Equations and Inequalities",
    "paper1",
    term=1,
    default_seed=10103,
)


# ===========================================================================
# EASY (300) — Knowledge & Routine Procedures
# ===========================================================================

@bank.archetype("easy", "Linear Equations", K)
def e_linear_eq(rng):
    a = nonzero(rng, 2, 7)
    x_ans = nonzero(rng, -8, 9)
    b = nonzero(rng, -12, 12)
    c = nonzero(rng, -5, 5, exclude=[a])
    d = a * x_ans + b - c * x_ans
    lhs = fmt_linear(a, b)
    rhs = fmt_linear(c, d)
    ans = m(f"x = {x_ans}")
    wrongs = [m(f"x = {v}") for v in [x_ans + 1, x_ans - 1, -x_ans, x_ans + 2, x_ans - 2, x_ans + 3, 0] if v != x_ans]
    return {
        "q": f"Solve for $x$: {m(f'{lhs} = {rhs}')}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Collect $x$-terms on the left and constants on the right: ${fmt_coeff(a - c, 'x', first=True)} = {d - b}$.",
            f"Divide by ${a - c}$ to get $x = {x_ans}$.",
            answer=ans,
        ),
    }


@bank.archetype("easy", "Factorable Quadratic Equation (Monic)", RP)
def e_quad_monic(rng):
    r1 = nonzero(rng, -7, 7)
    r2 = nonzero(rng, -7, 7, exclude=[r1, -r1])
    if r1 > r2:
        r1, r2 = r2, r1
    b = -(r1 + r2)
    c = r1 * r2
    expr = fmt_quad(1, b, c)
    ans = m(f"x = {r1} \\text{{ or }} x = {r2}")
    wrongs = [
        m(f"x = {-r1} \\text{{ or }} x = {-r2}"),
        m(f"x = {r1} \\text{{ or }} x = {-r2}"),
        m(f"x = {-r1} \\text{{ or }} x = {r2}"),
        m(f"x = {r1 + 1} \\text{{ or }} x = {r2}"),
        m(f"x = {r1} \\text{{ or }} x = {r2 + 1}"),
        m(f"x = {b} \\text{{ or }} x = {c}"),
    ]
    f1 = fmt_bin("x", -r1)
    f2 = fmt_bin("x", -r2)
    return {
        "q": f"Solve for $x$: {m(f'{expr} = 0')}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Factorise the quadratic trinomial: ${f1}{f2} = 0$.",
            f"Set each factor equal to zero: $x = {r1}$ or $x = {r2}$.",
            answer=ans,
        ),
    }


@bank.archetype("easy", "Linear Inequality", RP, visual=True)
def e_linear_ineq(rng):
    a = rng.randint(2, 6)
    x_bound = rng.randint(-4, 4)
    b = nonzero(rng, -9, 9)
    rhs = a * x_bound + b
    op_tex, op_txt, closed, direction = rng.choice([
        ("\\ge", "\\ge", True, "right"),
        (">", ">", False, "right"),
        ("\\le", "\\le", True, "left"),
        ("<", "<", False, "left"),
    ])
    ans = m(f"x {op_tex} {x_bound}")
    flip = {"\\ge": "\\le", "\\le": "\\ge", ">": "<", "<": ">"}[op_tex]
    wrongs = [
        m(f"x {flip} {x_bound}"),
        m(f"x {op_tex} {-x_bound}"),
        m(f"x {op_tex} {x_bound + 1}"),
        m(f"x {op_tex} {x_bound - 1}"),
        m(f"x {flip} {-x_bound}"),
        m(f"x {op_tex} {x_bound + 2}"),
    ]
    lhs = fmt_linear(a, b)
    return {
        "q": f"Solve for $x$: {m(f'{lhs} {op_tex} {rhs}')}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Isolate ${a}x$: ${a}x {op_tex} {rhs - b}$.",
            f"Divide both sides by ${a}$ (positive, so the inequality sign stays the same): $x {op_tex} {x_bound}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "number_line_inequality",
            "min": x_bound - 4,
            "max": x_bound + 4,
            "mode": "ray",
            "a": x_bound,
            "a_closed": closed,
            "dir": direction,
            "title": "Solution on Number Line",
        },
    }


@bank.archetype("easy", "Literal Equation (Subject of Formula)", K)
def e_literal_eq(rng):
    kind = rng.choice(["linear_y", "rect_perim", "motion", "simple_int"])
    if kind == "linear_y":
        a = rng.randint(2, 5)
        b = rng.randint(2, 5)
        ans = m(f"x = \\frac{{y - {b}}}{{{a}}}")
        wrongs = [
            m(f"x = \\frac{{y + {b}}}{{{a}}}"),
            m(f"x = {a}y - {b}"),
            m(f"x = \\frac{{y}}{{{a}}} - {b}"),
            m(f"x = \\frac{{{b} - y}}{{{a}}}"),
            m(f"x = \\frac{{y - {a}}}{{{b}}}"),
            m(f"x = {a}(y - {b})"),
        ]
        return {
            "q": f"Make $x$ the subject of the formula: {m(f'y = {a}x + {b}')}.",
            "a": ans,
            "wrongs": wrongs,
            "memo": memo(
                f"Subtract ${b}$ from both sides: $y - {b} = {a}x$.",
                f"Divide both sides by ${a}$: $x = \\frac{{y - {b}}}{{{a}}}$.",
                answer=ans,
            ),
        }
    if kind == "rect_perim":
        k = rng.choice(["l", "w"])
        other = "w" if k == "l" else "l"
        ans = m(f"{k} = \\frac{{P - 2{other}}}{{2}}")
        wrongs = [
            m(f"{k} = \\frac{{P + 2{other}}}{{2}}"),
            m(f"{k} = P - 2{other}"),
            m(f"{k} = \\frac{{P}}{{2}} - 2{other}"),
            m(f"{k} = 2P - {other}"),
            m(f"{k} = \\frac{{2{other} - P}}{{2}}"),
            m(f"{k} = \\frac{{P - {other}}}{{2}}"),
        ]
        return {
            "q": f"Make ${k}$ the subject of the perimeter formula {m('P = 2l + 2w')}.",
            "a": ans,
            "wrongs": wrongs,
            "memo": memo(
                f"Subtract $2{other}$ from both sides: $P - 2{other} = 2{k}$.",
                f"Divide both sides by $2$: ${k} = \\frac{{P - 2{other}}}{{2}}$.",
                answer=ans,
            ),
        }
    if kind == "motion":
        ans = m("a = \\frac{v - u}{t}")
        wrongs = [
            m("a = \\frac{v + u}{t}"),
            m("a = \\frac{u - v}{t}"),
            m("a = t(v - u)"),
            m("a = \\frac{v}{t} - u"),
            m("a = \\frac{t}{v - u}"),
            m("a = v - u - t"),
        ]
        return {
            "q": f"Make $a$ the subject of the kinematics formula {m('v = u + at')}.",
            "a": ans,
            "wrongs": wrongs,
            "memo": memo(
                "Subtract $u$ from both sides: $v - u = at$.",
                "Divide both sides by $t$: $a = \\frac{v - u}{t}$.",
                answer=ans,
            ),
        }
    ans = m("r = \\frac{A - P}{Pn}")
    wrongs = [
        m("r = \\frac{A + P}{Pn}"),
        m("r = \\frac{A}{Pn} - P"),
        m("r = \\frac{P - A}{Pn}"),
        m("r = \\frac{A - P}{n}"),
        m("r = Pn(A - P)"),
        m("r = \\frac{A - n}{P}"),
    ]
    return {
        "q": f"Make $r$ the subject of the formula {m('A = P + Pnr')}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            "Subtract $P$ from both sides: $A - P = Pnr$.",
            "Divide both sides by $Pn$: $r = \\frac{A - P}{Pn}$.",
            answer=ans,
        ),
    }


# ===========================================================================
# MEDIUM (500) — Routine & Complex Procedures
# ===========================================================================

@bank.archetype("medium", "Linear Equation with Fractions", RP)
def m_linear_fractions(rng):
    d1, d2 = rng.choice([(2, 3), (3, 4), (2, 5), (3, 5), (4, 5)])
    lcm = d1 * d2
    x_ans = nonzero(rng, -6, 6)
    a = nonzero(rng, -4, 4)
    b = nonzero(rng, -4, 4)
    # (x + a)/d1 + (x + b)/d2 = rhs
    num = d2 * (x_ans + a) + d1 * (x_ans + b)
    if num % lcm != 0:
        return None
    rhs = num // lcm
    t1 = f"\\frac{{{fmt_linear(1, a)}}}{{{d1}}}"
    t2 = f"\\frac{{{fmt_linear(1, b)}}}{{{d2}}}"
    ans = m(f"x = {x_ans}")
    wrongs = [m(f"x = {v}") for v in [x_ans + 1, x_ans - 1, -x_ans, x_ans + 2, x_ans - 2, x_ans + 3, rhs] if v != x_ans]
    return {
        "q": f"Solve for $x$: {m(f'{t1} + {t2} = {rhs}')}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Multiply every term by the LCD ${lcm}$: ${d2}({fmt_linear(1, a)}) + {d1}({fmt_linear(1, b)}) = {lcm * rhs}$.",
            f"Expand and collect like terms: ${fmt_linear(d1 + d2, d2 * a + d1 * b)} = {lcm * rhs}$.",
            f"Solve for $x$ to obtain $x = {x_ans}$.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "Non-Monic Quadratic Equation by Factorisation", CP)
def m_quad_nonmonic(rng):
    a1 = rng.choice([2, 3])
    b1 = nonzero(rng, -5, 5)
    b2 = nonzero(rng, -5, 5)
    if abs(b1) == abs(b2) and a1 == 1:
        return None
    # (a1 x - b1)(x - b2) = 0 -> roots b1/a1 and b2
    r1 = Fraction(b1, a1)
    r2 = Fraction(b2, 1)
    if r1 == r2:
        return None
    A = a1
    B = -(a1 * b2 + b1)
    C = b1 * b2
    r1_s = fmt_frac(r1.numerator, r1.denominator)
    r2_s = fmt_frac(r2.numerator, r2.denominator)
    ans = m(f"x = {r1_s} \\text{{ or }} x = {r2_s}")
    wrongs = [
        m(f"x = {fmt_frac(-r1.numerator, r1.denominator)} \\text{{ or }} x = {-b2}"),
        m(f"x = {r1_s} \\text{{ or }} x = {-b2}"),
        m(f"x = {fmt_frac(-r1.numerator, r1.denominator)} \\text{{ or }} x = {r2_s}"),
        m(f"x = {b1} \\text{{ or }} x = {b2}"),
        m(f"x = {fmt_frac(a1, b1)} \\text{{ or }} x = {b2}"),
        m(f"x = {r1_s} \\text{{ or }} x = {b2 + 1}"),
    ]
    expr = fmt_quad(A, B, C)
    f1 = fmt_bin("x", -b1, coef=a1)
    f2 = fmt_bin("x", -b2)
    return {
        "q": f"Solve for $x$: {m(f'{expr} = 0')}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Factorise the quadratic trinomial: ${f1}{f2} = 0$.",
            f"Set each factor to zero: ${fmt_linear(a1, -b1)} = 0$ or ${fmt_linear(1, -b2)} = 0$.",
            f"Thus $x = {r1_s}$ or $x = {r2_s}$.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "Simultaneous Linear Equations", RP)
def m_simultaneous_linear(rng):
    x0 = nonzero(rng, -5, 6)
    y0 = nonzero(rng, -5, 6)
    a1 = nonzero(rng, 1, 4)
    b1 = nonzero(rng, -4, 4)
    a2 = nonzero(rng, 1, 4)
    b2 = nonzero(rng, -4, 4)
    if a1 * b2 - a2 * b1 == 0:
        return None
    c1 = a1 * x0 + b1 * y0
    c2 = a2 * x0 + b2 * y0
    eq1 = f"{fmt_coeff(a1, 'x', first=True)}{fmt_coeff(b1, 'y')} = {c1}"
    eq2 = f"{fmt_coeff(a2, 'x', first=True)}{fmt_coeff(b2, 'y')} = {c2}"
    ans = m(f"x = {x0},\\; y = {y0}")
    wrongs = [
        m(f"x = {y0},\\; y = {x0}") if x0 != y0 else m(f"x = {x0 + 1},\\; y = {y0 - 1}"),
        m(f"x = {-x0},\\; y = {y0}"),
        m(f"x = {x0},\\; y = {-y0}"),
        m(f"x = {x0 + 1},\\; y = {y0}"),
        m(f"x = {x0},\\; y = {y0 + 1}"),
        m(f"x = {x0 - 1},\\; y = {y0 + 1}"),
        m(f"x = {-x0},\\; y = {-y0}"),
    ]
    return {
        "q": f"Solve simultaneously for $x$ and $y$: {m(eq1)} and {m(eq2)}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Eliminate one variable between ${eq1}$ and ${eq2}$ (multiply and add/subtract).",
            f"Solve for the remaining variable to get $x = {x0}$ and substitute back for $y = {y0}$.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "Negative-Coefficient Linear Inequality", RP, visual=True)
def m_neg_coeff_ineq(rng):
    a = rng.randint(2, 6)
    x_bound = rng.randint(-4, 4)
    c = rng.randint(3, 15)
    rhs = c - a * x_bound
    op_tex, flip_tex, closed, direction = rng.choice([
        ("\\le", "\\ge", True, "right"),
        ("<", ">", False, "right"),
        ("\\ge", "\\le", True, "left"),
        (">", "<", False, "left"),
    ])
    ans = m(f"x {flip_tex} {x_bound}")
    wrongs = [
        m(f"x {op_tex} {x_bound}"),
        m(f"x {flip_tex} {-x_bound}"),
        m(f"x {op_tex} {-x_bound}"),
        m(f"x {flip_tex} {x_bound + 1}"),
        m(f"x {flip_tex} {x_bound - 1}"),
        m(f"x {op_tex} {x_bound + 2}"),
    ]
    return {
        "q": f"Solve for $x$: {m(f'{c} - {a}x {op_tex} {rhs}')}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Subtract ${c}$ from both sides: $-{a}x {op_tex} {rhs - c}$.",
            f"Divide both sides by $-{a}$ and reverse the inequality sign: $x {flip_tex} {x_bound}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "number_line_inequality",
            "min": x_bound - 4,
            "max": x_bound + 4,
            "mode": "ray",
            "a": x_bound,
            "a_closed": closed,
            "dir": direction,
            "title": "Solution on Number Line",
        },
    }


# ===========================================================================
# HARD (200) — Complex Procedures & Problem-Solving
# ===========================================================================

@bank.archetype("hard", "Compound Linear Inequality", CP, visual=True)
def h_compound_ineq(rng):
    lo = rng.randint(-4, 1)
    hi = rng.randint(lo + 2, lo + 5)
    m_c = rng.randint(2, 4)
    b = nonzero(rng, -5, 5)
    L = m_c * lo + b
    R = m_c * hi + b
    op1, c1 = rng.choice([("<", False), ("\\le", True)])
    op2, c2 = rng.choice([("<", False), ("\\le", True)])
    ans = m(f"{lo} {op1} x {op2} {hi}")
    wrongs = [
        m(f"{lo - 1} {op1} x {op2} {hi}"),
        m(f"{lo} {op1} x {op2} {hi + 1}"),
        m(f"{-hi} {op1} x {op2} {-lo}"),
        m(f"{L} {op1} x {op2} {R}"),
        m(f"{lo + 1} {op1} x {op2} {hi - 1}") if hi - lo > 2 else m(f"{lo} {op1} x {op2} {hi + 2}"),
        m(f"x {op1} {lo} \\text{{ or }} x {op2} {hi}"),
    ]
    mid = fmt_linear(m_c, b)
    return {
        "q": f"Solve for $x$ and represent the solution interval: {m(f'{L} {op1} {mid} {op2} {R}')}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"{'Add ' + str(abs(b)) if b < 0 else 'Subtract ' + str(b)} across all three parts: ${L - b} {op1} {m_c}x {op2} {R - b}$.",
            f"Divide all three parts by ${m_c}$: ${lo} {op1} x {op2} {hi}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "number_line_inequality",
            "min": lo - 2,
            "max": hi + 2,
            "mode": "interval",
            "a": lo,
            "b": hi,
            "a_closed": c1,
            "b_closed": c2,
            "title": "Interval Solution",
        },
    }


@bank.archetype("hard", "Quadratic Equation Requiring Expansion & Rearrangement", CP)
def h_quad_rearrange(rng):
    # x(ax + b) = c(x + d) -> solvable by factorisation
    a = rng.choice([1, 2])
    r1 = nonzero(rng, -5, 5)
    r2 = nonzero(rng, -5, 5, exclude=[r1])
    if r1 > r2:
        r1, r2 = r2, r1
    # a(x - r1)(x - r2) = a x^2 - a(r1+r2)x + a r1 r2 = 0
    B = -a * (r1 + r2)
    C = a * r1 * r2
    k = nonzero(rng, -4, 4, exclude=[B])
    rhs_x = k - B
    rhs_c = -C
    lhs = f"x({fmt_linear(a, k)})"
    rhs = fmt_linear(rhs_x, rhs_c)
    def _fmt_roots(u: int, v: int) -> str:
        lo_r, hi_r = (u, v) if u <= v else (v, u)
        return m(f"x = {lo_r} \\text{{ or }} x = {hi_r}")

    ans = _fmt_roots(r1, r2)
    cand_pairs = [
        (-r1, -r2),
        (r1, -r2),
        (-r1, r2),
        (r1 + 1, r2),
        (r1, r2 + 1),
        (r1 - 1, r2 + 1),
        (r1 - 1, r2 - 1),
        (r1 + 2, r2 - 1),
    ]
    wrongs = []
    for u, v in cand_pairs:
        if u == v:
            continue
        s = _fmt_roots(u, v)
        if s != ans and s not in wrongs:
            wrongs.append(s)
    return {
        "q": f"Solve for $x$: {m(f'{lhs} = {rhs}')}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Expand the left-hand side and move all terms to one side: ${fmt_quad(a, B, C)} = 0$.",
            f"Factorise into ${fmt_coeff(a, '', first=True) if a > 1 else ''}{fmt_bin('x', -r1)}{fmt_bin('x', -r2)} = 0$.",
            f"Hence $x = {r1}$ or $x = {r2}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Contextual Simultaneous Equations (Word Problem)", PS)
def h_word_simultaneous(rng):
    adult_p = rng.randrange(40, 95, 5)
    child_p = rng.randrange(20, adult_p - 5, 5)
    n_adult = rng.randint(4, 15)
    n_child = rng.randint(5, 18)
    total_ppl = n_adult + n_child
    total_cost = n_adult * adult_p + n_child * child_p
    ans = f"{n_adult} adults"
    wrongs = [f"{v} adults" for v in [n_child, n_adult + 2, max(1, n_adult - 2), n_adult + 1, max(1, n_adult - 1), n_adult + 3, n_adult + 4] if v != n_adult]
    return {
        "q": (
            f"Tickets for a school concert cost R{adult_p} per adult and R{child_p} per learner. "
            f"A group of ${total_ppl}$ people paid a total of R{total_cost}. How many adults were in the group?"
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Let $a$ be adults and $c$ be learners: $a + c = {total_ppl}$ and ${adult_p}a + {child_p}c = {total_cost}$.",
            f"Substitute $c = {total_ppl} - a$: ${adult_p}a + {child_p}({total_ppl} - a) = {total_cost}$, so ${adult_p - child_p}a = {total_cost - child_p * total_ppl}$.",
            f"Divide by ${adult_p - child_p}$ to get $a = {n_adult}$ adults.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Rectangle Area Word Problem (Quadratic)", PS)
def h_rect_area_quad(rng):
    w = rng.randint(4, 14)
    diff = rng.randint(3, 9)
    l = w + diff
    area = l * w
    ans = f"{w} cm"
    wrongs = [f"{v} cm" for v in [l, w + 1, max(1, w - 1), w + 2, max(1, w - 2), w + 3, w + 4] if v != w]
    return {
        "q": f"The length of a rectangle is ${diff}\\text{{ cm}}$ more than its width $w$. If its area is ${area}\\text{{ cm}}^2$, find the width $w$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Write the area equation: $w(w + {diff}) = {area}$, so $w^2 + {diff}w - {area} = 0$.",
            f"Factorise: $(w + {l})(w - {w}) = 0$, giving $w = -{l}$ or $w = {w}$.",
            f"Since width must be positive, $w = {w}$ cm.",
            answer=ans,
        ),
    }


if __name__ == "__main__":
    bank.save()
