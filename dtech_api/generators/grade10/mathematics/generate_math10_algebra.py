"""Grade 10 Mathematics — Algebraic Expressions (Paper 1, CAPS Term 1).

DBE scope (curriculum_standards/grade10_mathematics_dbe.md §4): number systems,
rounding & surd bounds, recurring decimals, products (binomial x binomial,
binomial x trinomial), factorisation (HCF, DOTS, trinomials, grouping, sum &
difference of cubes) and algebraic fractions (incl. sign-change a - b = -(b - a)).
EXCLUDED: quadratic formula, completing the square, nature of roots.
"""

import math
import os
import sys
from functools import reduce

cur_dir = os.path.dirname(os.path.abspath(__file__))
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import (  # noqa: E402
    CP, K, PS, RP, Math10Bank, fmt_coeff, fmt_frac, fmt_num, fmt_poly, fmt_quad, m, memo, numeric_wrongs, par,
)

bank = Math10Bank("paper1_math10_algebra.json", "MATH10_P1_ALG", "Algebraic Expressions", "paper1",
                  term=1, default_seed=10101)


# ---------------------------------------------------------------------------
# Polynomial helpers (coefficient lists, highest power first)
# ---------------------------------------------------------------------------
def pmul(p, q):
    out = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            out[i + j] += a * b
    return out


def expand(const, factors):
    return reduce(pmul, factors, [const])


def strip0(p):
    i = 0
    while i < len(p) - 1 and p[i] == 0:
        i += 1
    return tuple(p[i:])


def fmt_factor(f, var="x"):
    if len(f) == 2:
        a, b = f
        lead = var if a == 1 else ("-" + var if a == -1 else f"{a}{var}")
        if b == 0:
            return lead
        return f"({lead} + {b})" if b > 0 else f"({lead} - {abs(b)})"
    return f"({fmt_poly(list(f), var)})"


def fmt_factored(const, factors, var="x"):
    groups = []
    for f in factors:
        t = tuple(f)
        for g in groups:
            if g[0] == t:
                g[1] += 1
                break
        else:
            groups.append([t, 1])
    body = ""
    for t, p in groups:
        s = fmt_factor(t, var)
        if p > 1:
            s = (s if s.startswith("(") else f"({s})") + f"^{p}"
        body += s
    if const == 1:
        return body
    if const == -1:
        return "-" + body
    return f"{const}{body}"


def factored_wrongs(const, factors, cands, var="x"):
    """Format distractor factorisations, dropping any that expand to the correct polynomial."""
    target = strip0(expand(const, factors))
    out = []
    for c, fs in cands:
        if c == 0 or any(all(v == 0 for v in f) for f in fs):
            continue
        if strip0(expand(c, fs)) == target:
            continue
        out.append(m(fmt_factored(c, fs, var)))
    return out


def poly_wrongs(correct, cands, var="x"):
    target = strip0(correct)
    out = []
    for p in cands:
        if strip0(p) == target:
            continue
        out.append(m(fmt_poly(list(p), var)))
    return out


def nz(rng, lo, hi, exclude=()):
    return rng.choice([v for v in range(lo, hi + 1) if v != 0 and v not in exclude])


# ===========================================================================
# EASY (300) — DBE Level 1 Knowledge / foundational Level 2 Routine Procedures
# ===========================================================================
CATEGORIES = ["Natural number", "Whole number", "Integer", "Rational number",
              "Irrational number", "Non-real number", "Undefined"]


def _number_sample(rng):
    kind = rng.randrange(14)
    if kind == 0:
        k = rng.randint(2, 15)
        return f"\\sqrt{{{k * k}}}", "Natural number", f"$\\sqrt{{{k * k}}} = {k}$, a counting number"
    if kind == 1:
        k, d = rng.randint(2, 12), rng.randint(2, 9)
        return f"\\frac{{{k * d}}}{{{d}}}", "Natural number", f"$\\frac{{{k * d}}}{{{d}}} = {k}$, a counting number"
    if kind == 2:
        k = rng.randint(2, 15)
        return f"\\frac{{0}}{{{k}}}", "Whole number", f"$\\frac{{0}}{{{k}}} = 0$; $0$ is a whole number but not a natural number"
    if kind == 3:
        k = rng.randint(2, 12)
        return f"-\\sqrt{{{k * k}}}", "Integer", f"$-\\sqrt{{{k * k}}} = -{k}$, a negative integer"
    if kind == 4:
        k = rng.randint(2, 6)
        return f"\\sqrt[3]{{-{k ** 3}}}", "Integer", f"$\\sqrt[3]{{-{k ** 3}}} = -{k}$ because $(-{k})^3 = -{k ** 3}$"
    if kind == 5:
        p, q = rng.randint(1, 19), rng.randint(2, 13)
        if math.gcd(p, q) != 1:
            return None
        sign = rng.choice(["", "-"])
        return f"{sign}\\frac{{{p}}}{{{q}}}", "Rational number", f"${sign}\\frac{{{p}}}{{{q}}}$ is a ratio of integers that is not an integer"
    if kind == 6:
        a, d = rng.randint(0, 9), rng.randint(1, 9)
        return f"{a}.\\dot{{{d}}}", "Rational number", f"a recurring decimal such as ${a}.\\dot{{{d}}}$ can be written as a common fraction"
    if kind == 7:
        v = rng.randint(11, 999) / 100
        if abs(v - round(v)) < 1e-9:
            return None
        s = fmt_num(v)
        return f"-{s}", "Rational number", f"a terminating decimal such as $-{s}$ is a ratio of integers"
    if kind == 8:
        n = rng.randint(2, 99)
        if math.isqrt(n) ** 2 == n:
            return None
        return f"\\sqrt{{{n}}}", "Irrational number", f"${n}$ is not a perfect square, so $\\sqrt{{{n}}}$ is a non-recurring, non-terminating decimal"
    if kind == 9:
        k = rng.randint(2, 9)
        return f"{k}\\pi", "Irrational number", f"$\\pi$ is irrational, so ${k}\\pi$ is irrational"
    if kind == 10:
        n = rng.randint(2, 60)
        if round(n ** (1 / 3)) ** 3 == n:
            return None
        return f"\\sqrt[3]{{{n}}}", "Irrational number", f"${n}$ is not a perfect cube, so $\\sqrt[3]{{{n}}}$ is irrational"
    if kind == 11:
        n = rng.randint(2, 50)
        return f"\\sqrt{{-{n}}}", "Non-real number", f"no real number squared gives a negative value, so $\\sqrt{{-{n}}}$ is non-real"
    if kind == 12:
        k = rng.randint(1, 20)
        return f"\\frac{{{k}}}{{0}}", "Undefined", "division by zero is undefined"
    k = rng.randint(1, 9)
    return f"\\sqrt{{\\frac{{1}}{{{k * k if k > 1 else 4}}}}}", "Rational number", "the square root of a perfect-square fraction is a ratio of integers"


@bank.archetype("easy", "Number Systems", K)
def e_classify_number(rng):
    smp = _number_sample(rng)
    if not smp:
        return None
    expr, corr, why = smp
    if corr == "Natural number" and expr.startswith("\\sqrt{1}"):
        return None
    return dict(
        q=f"Give the most specific number set to which ${expr}$ belongs.",
        a=corr,
        wrongs=[c for c in CATEGORIES if c != corr],
        memo=memo(f"Simplify or inspect the number: {why}.",
                  "Recall $\\mathbb{N} \\subset \\mathbb{N}_0 \\subset \\mathbb{Z} \\subset \\mathbb{Q} \\subset \\mathbb{R}$; choose the smallest set that contains it.",
                  answer=corr),
    )


@bank.archetype("easy", "Number Systems", K)
def e_surd_bounds(rng):
    n = rng.randint(3, 400)
    r = math.isqrt(n)
    if r * r == n:
        return None
    root = "\\sqrt{" + str(n) + "}"
    pair = lambda a: f"${a}$ and ${a + 1}$"  # noqa: E731
    wr = [pair(r - 1), pair(r + 1), pair(r + 2), pair(max(0, r - 2)), f"${r}$ and ${r + 2}$",
          f"${r - 1}$ and ${r + 1}$", pair(n // 2)]
    return dict(
        q=f"Without using a calculator, determine between which two consecutive integers ${root}$ lies.",
        a=pair(r),
        wrongs=[w for w in wr if w != pair(r)],
        memo=memo(f"Find the perfect squares on either side of ${n}$: ${r}^2 = {r * r}$ and ${r + 1}^2 = {(r + 1) ** 2}$.",
                  f"Since ${r * r} < {n} < {(r + 1) ** 2}$, taking square roots gives ${r} < {root} < {r + 1}$.",
                  answer=pair(r)),
    )


@bank.archetype("easy", "Rational Numbers and Recurring Decimals", RP)
def e_recurring_to_fraction(rng):
    kind = rng.randrange(3)
    if kind == 0:
        a = rng.randint(1, 8)
        dec, num, den = f"0.\\dot{{{a}}}", a, 9
        steps = (f"Let $x = {dec}$, then $10x = {a}.\\dot{{{a}}}$.",
                 f"Subtract: $10x - x = {a} \\Rightarrow 9x = {a}$.")
    elif kind == 1:
        a, b = rng.randint(0, 9), rng.randint(0, 9)
        if a == b:
            return None
        dec, num, den = f"0.\\dot{{{a}}}\\dot{{{b}}}", 10 * a + b, 99
        steps = (f"Let $x = {dec}$, then $100x = {10 * a + b}.\\dot{{{a}}}\\dot{{{b}}}$.",
                 f"Subtract: $100x - x = {10 * a + b} \\Rightarrow 99x = {10 * a + b}$.")
    else:
        a, b = rng.randint(1, 9), rng.randint(1, 9)
        if a == b:
            return None
        dec, num, den = f"0.{a}\\dot{{{b}}}", 10 * a + b - a, 90
        steps = (f"Let $x = {dec}$, then $10x = {a}.\\dot{{{b}}}$ and $100x = {10 * a + b}.\\dot{{{b}}}$.",
                 f"Subtract: $100x - 10x = {10 * a + b} - {a} \\Rightarrow 90x = {num}$.")
    if num == 0:
        return None
    corr = m(fmt_frac(num, den))
    cands = [m(fmt_frac(num, den * 10 // 9 if den == 9 else den + 1)), m(fmt_frac(num, 10 ** len(str(den)))),
             m(fmt_frac(num, 100)), m(fmt_frac(num + 1, den)), m(fmt_frac(den, num)), m(fmt_frac(num, 9 if den != 9 else 99)),
             m(fmt_frac(num, 90 if den != 90 else 99)), m(fmt_frac(num * 2, den))]
    simp_s = fmt_frac(num, den)
    raw_s = f"\\frac{{{num}}}{{{den}}}"
    solve_eq = f"{raw_s} = {simp_s}" if raw_s != simp_s else simp_s
    return dict(
        q=f"Write ${dec}$ as a common fraction in its simplest form.",
        a=corr,
        wrongs=[c for c in cands if c != corr],
        memo=memo(*steps, f"Solve and simplify: $x = {solve_eq}$.", answer=corr),
    )


@bank.archetype("easy", "Rounding Off", K)
def e_round_surd(rng):
    n = rng.randint(2, 300)
    if math.isqrt(n) ** 2 == n:
        return None
    dp = rng.choice([1, 2, 3])
    v = math.sqrt(n)
    word = {1: "ONE", 2: "TWO", 3: "THREE"}[dp]
    f = lambda x, d=dp: f"{x:.{d}f}"  # noqa: E731
    corr = f(round(v, dp))
    trunc = math.floor(v * 10 ** dp) / 10 ** dp
    cands = [f(trunc), f(round(v, dp) + 10 ** -dp), f(round(v, dp) - 10 ** -dp), f(round(v, dp + 1), dp + 1),
             f(round(v, max(0, dp - 1)), max(0, dp - 1)), f(n / 2), f(v * v / 10 if n > 20 else v + 1), f(round(v, dp) + 2 * 10 ** -dp)]
    raw = f"{v:.6f}"
    return dict(
        q=f"Use a calculator to write $\\sqrt{{{n}}}$ correct to {word} decimal place{'s' if dp > 1 else ''}.",
        a=m(corr),
        wrongs=[m(c) for c in cands if c != corr],
        memo=memo(f"Calculator: $\\sqrt{{{n}}} = {raw}\\ldots$",
                  f"Look at decimal digit {dp + 1}: it is {raw.split('.')[1][dp]}, so the digit in position {dp} {'rounds up' if int(raw.split('.')[1][dp]) >= 5 else 'stays the same'}.",
                  answer=m(corr)),
    )


@bank.archetype("easy", "Products of Binomials", RP)
def e_expand_binomials(rng):
    a, c = rng.choice([1, 1, 1, 2, 3]), rng.choice([1, 1, 2])
    b, d = nz(rng, -9, 9), nz(rng, -9, 9)
    p = pmul([a, b], [c, d])
    if p[1] == 0:
        return None
    A, B, C = p
    q = f"Expand and simplify: ${fmt_factor((a, b))}{fmt_factor((c, d))}$."
    cands = [[A, -B, C], [A, B, -C], [A, a * d - b * c if a * d - b * c else B + 1, C], [A, 0, C],
             [A, b + d, C], [A + 1, B, C], [A, B + 2, C], [A, B, b + d]]
    outer, inner = a * d, b * c
    return dict(
        q=q, a=m(fmt_quad(A, B, C)), wrongs=poly_wrongs([A, B, C], cands),
        memo=memo(f"First terms: ${fmt_coeff(a, 'x', True)} \\times {fmt_coeff(c, 'x', True)} = {fmt_coeff(A, 'x^2', True)}$; "
                  f"outer: ${fmt_coeff(outer, 'x', True)}$; inner: ${fmt_coeff(inner, 'x', True)}$; last: ${b * d}$.",
                  f"Collect like terms: ${fmt_coeff(outer, 'x', True)}{fmt_coeff(inner, 'x')} = {fmt_coeff(B, 'x', True)}$.",
                  answer=m(fmt_quad(A, B, C))),
    )


@bank.archetype("easy", "Products of Binomials", RP)
def e_square_binomial(rng):
    a, b = rng.choice([1, 1, 2, 3, 4]), nz(rng, -9, 9)
    A, B, C = a * a, 2 * a * b, b * b
    q = f"Expand and simplify: ${fmt_factor((a, b))}^2$."
    cands = [[A, 0, C], [A, -B, C], [A, a * b, C], [A, B, -C], [a, B, C], [A, B // 2 * 3, C], [A, 2 * b, C]]
    return dict(
        q=q, a=m(fmt_quad(A, B, C)), wrongs=poly_wrongs([A, B, C], cands),
        memo=memo(f"Write as a product: ${fmt_factor((a, b))}{fmt_factor((a, b))}$ (do NOT just square each term).",
                  f"Square of the first term ${fmt_coeff(A, 'x^2', True)}$, twice the product ${fmt_coeff(B, 'x', True)}$, square of the last term ${C}$.",
                  answer=m(fmt_quad(A, B, C))),
    )


@bank.archetype("easy", "Factorisation: Common Factor", K)
def e_common_factor(rng):
    g = rng.randint(2, 9)
    p, q_ = rng.randint(1, 7), rng.randint(1, 7)
    if math.gcd(p, q_) != 1 or p == q_:
        return None
    ex1, ey1 = rng.randint(1, 3), rng.randint(0, 2)
    ex2, ey2 = rng.randint(0, 2), rng.randint(1, 3)
    if (ex1, ey1) == (ex2, ey2):
        return None
    mx, my = min(ex1, ex2), min(ey1, ey2)
    sign = rng.choice([1, -1])

    def mono(c, ex, ey, first):
        v = ("x" if ex == 1 else f"x^{ex}" if ex else "") + ("y" if ey == 1 else f"y^{ey}" if ey else "")
        return fmt_coeff(c, v, first) if v else fmt_coeff(c, "", first)

    expr = mono(g * p, ex1, ey1, True) + mono(sign * g * q_, ex2, ey2, False)
    hcf = mono(g, mx, my, True)
    inside = mono(p, ex1 - mx, ey1 - my, True) + mono(sign * q_, ex2 - mx, ey2 - my, False)
    corr = f"{hcf}({inside})"
    alt_in = mono(p, ex1 - mx, ey1 - my, True) + mono(-sign * q_, ex2 - mx, ey2 - my, False)
    small = mono(1, mx, my, True) if (mx or my) else ""
    cands = [f"{hcf}({alt_in})",
             f"{g}({mono(p, ex1, ey1, True)}{mono(sign * q_, ex2, ey2, False)})",
             f"{small}({mono(g * p, ex1 - mx, ey1 - my, True)}{mono(sign * g * q_, ex2 - mx, ey2 - my, False)})" if small else f"{2 * g}({inside})",
             f"{mono(g, mx + 1, my, True)}({inside})",
             f"{mono(g * p, mx, my, True)}({mono(1, ex1 - mx, ey1 - my, True)}{mono(sign * q_, ex2 - mx, ey2 - my, False)})",
             f"{mono(g, mx, my + 1, True)}({inside})",
             f"{mono(g + 1, mx, my, True)}({inside})"]
    if not (mx or my):
        return None
    return dict(
        q=f"Factorise fully: ${expr}$.", a=m(corr), wrongs=[m(c) for c in cands if c != corr],
        memo=memo(f"The highest common factor of the coefficients is ${g}$ and of the variables is ${small}$, so the HCF is ${hcf}$.",
                  f"Divide each term by ${hcf}$ to get the bracket $({inside})$.", answer=m(corr)),
    )


@bank.archetype("easy", "Factorisation: Difference of Two Squares", K)
def e_dots(rng):
    a, b = rng.randint(1, 9), rng.randint(1, 12)
    if math.gcd(a, b) != 1:
        return None
    two_var = rng.random() < 0.35
    if two_var:
        expr = f"{fmt_coeff(a * a, 'x^2', True)} - {fmt_coeff(b * b, 'y^2', True)}"
        fa, fb = ("x" if a == 1 else f"{a}x"), ("y" if b == 1 else f"{b}y")
    else:
        expr = f"{fmt_coeff(a * a, 'x^2', True)} - {b * b}"
        fa, fb = ("x" if a == 1 else f"{a}x"), str(b)
    corr = f"({fa} - {fb})({fa} + {fb})"
    cands = [f"({fa} - {fb})^2", f"({fa} + {fb})^2", f"{fa}^2 - {fb}^2",
             f"({fa} - {b * b if not two_var else fb + '^2'})({fa} + 1)",
             f"({a * a}x - {fb})({a * a}x + {fb})" if a > 1 else f"(x - {fb})(x + {b + 1})" if not two_var else f"(x - {b + 1}y)(x + {b + 1}y)",
             f"({fa} - {fb})", f"({fa}^2 - {fb})({fa}^2 + {fb})"]
    return dict(
        q=f"Factorise fully: ${expr}$.", a=m(corr), wrongs=[m(c) for c in cands if c != corr],
        memo=memo(f"Recognise a difference of two squares: ${expr} = ({fa})^2 - ({fb})^2$.",
                  "Apply $a^2 - b^2 = (a - b)(a + b)$.", answer=m(corr)),
    )


@bank.archetype("easy", "Factorisation: Trinomials", RP)
def e_monic_trinomial(rng):
    r1, r2 = nz(rng, -9, 9), nz(rng, -9, 9)
    if r1 + r2 == 0:
        return None
    B, C = r1 + r2, r1 * r2
    corr_f = [(1, r1), (1, r2)]
    cands = [(1, [(1, -r1), (1, -r2)]), (1, [(1, -r1), (1, r2)]), (1, [(1, r1), (1, -r2)]),
             (1, [(1, r1 + 1), (1, r2 - 1)]), (1, [(1, C), (1, 1)]), (1, [(1, B), (1, 1)]),
             (1, [(1, r1 * 2), (1, r2)]), (1, [(1, r1), (1, r2 + 2)])]
    return dict(
        q=f"Factorise fully: ${fmt_quad(1, B, C)}$.", a=m(fmt_factored(1, corr_f)),
        wrongs=factored_wrongs(1, corr_f, cands),
        memo=memo(f"Find two numbers whose product is ${C}$ and whose sum is ${B}$: ${r1}$ and ${r2}$.",
                  f"Write the factors $(x {'+' if r1 > 0 else '-'} {abs(r1)})$ and $(x {'+' if r2 > 0 else '-'} {abs(r2)})$; check by expanding.",
                  answer=m(fmt_factored(1, corr_f))),
    )


# ===========================================================================
# MEDIUM (500) — DBE Level 2 Routine Procedures / entry Level 3 Complex Procedures
# ===========================================================================
@bank.archetype("medium", "Factorisation: Trinomials", RP, weight=1.5)
def m_nonmonic_trinomial(rng):
    p, r = rng.randint(2, 6), rng.choice([1, 1, 2, 3])
    q_, s = nz(rng, -9, 9), nz(rng, -9, 9)
    if math.gcd(p, abs(q_)) != 1 or math.gcd(r, abs(s)) != 1:
        return None
    A, B, C = pmul([p, q_], [r, s])
    if B == 0:
        return None
    f = [(p, q_), (r, s)]
    cands = [(1, [(p, -q_), (r, -s)]), (1, [(p, s), (r, q_)]), (1, [(p, -q_), (r, s)]), (1, [(p, q_), (r, -s)]),
             (1, [(p, q_ + 1), (r, s)]), (1, [(p * r, q_), (1, s)]), (1, [(p, s), (r, -q_)]), (1, [(r, q_), (p, s)])]
    return dict(
        q=f"Factorise fully: ${fmt_quad(A, B, C)}$.", a=m(fmt_factored(1, f)), wrongs=factored_wrongs(1, f, cands),
        memo=memo(f"Multiply first and last coefficients: ${A} \\times {par(C)} = {A * C}$; find two numbers with product ${A * C}$ and sum ${B}$: ${p * s}$ and ${q_ * r}$.",
                  f"Split the middle term: ${fmt_poly([A, p * s])}x$ hmm".replace(" hmm", "") if False else
                  f"Split the middle term: ${fmt_coeff(A, 'x^2', True)}{fmt_coeff(p * s, 'x')}{fmt_coeff(q_ * r, 'x')}{fmt_coeff(C, '')}$ and group in pairs.",
                  f"Take out common factors to get ${fmt_factored(1, f)}$.", answer=m(fmt_factored(1, f))),
    )


@bank.archetype("medium", "Products: Binomial and Trinomial", RP)
def m_binomial_trinomial(rng):
    a, b = rng.choice([1, 1, 2, 3]), nz(rng, -5, 5)
    c, d = nz(rng, -5, 5), nz(rng, -6, 6)
    tri = [1, c, d]
    prod = pmul([a, b], tri)
    if 0 in prod[1:3]:
        return None
    P = prod
    cands = [[P[0], -P[1], P[2], P[3]], [P[0], P[1], -P[2], P[3]], [P[0], P[1], P[2], -P[3]],
             [P[0], c + b, d + c, P[3]], [P[0], P[1] + 1, P[2], P[3]], [P[0], P[1], P[2] + b, P[3]],
             [P[0], a * c, a * d, b * d], [P[0], P[1], P[2], b + d]]
    return dict(
        q=f"Expand and simplify: ${fmt_factor((a, b))}({fmt_quad(1, c, d)})$.",
        a=m(fmt_poly(P)), wrongs=poly_wrongs(P, cands),
        memo=memo(f"Multiply ${fmt_coeff(a, 'x', True)}$ by each term: ${fmt_poly([a, a * c, a * d, 0])}$.",
                  f"Multiply ${b}$ by each term: ${fmt_poly([b, b * c, b * d])}$.",
                  f"Add and collect like terms: ${fmt_poly(P)}$.", answer=m(fmt_poly(P))),
    )


@bank.archetype("medium", "Factorisation: Trinomials", RP)
def m_hcf_trinomial(rng):
    k = rng.choice([2, 3, 4, 5, -1, -2, -3])
    r1, r2 = nz(rng, -7, 7), nz(rng, -7, 7)
    if r1 + r2 == 0:
        return None
    poly = expand(k, [(1, r1), (1, r2)])
    f = [(1, r1), (1, r2)]
    cands = [(k, [(1, -r1), (1, -r2)]), (1, [(1, r1), (1, k * r2)]), (k, [(1, -r1), (1, r2)]), (k, [(1, r1), (1, -r2)]),
             (-k, [(1, r1), (1, r2)]), (k + (1 if k > 0 else -1), [(1, r1), (1, r2)]), (k, [(1, r1 + 1), (1, r2)]), (1, [(k, r1), (1, -r2)])]
    corr = fmt_factored(k, f)
    return dict(
        q=f"Factorise fully: ${fmt_poly(poly)}$.", a=m(corr), wrongs=factored_wrongs(k, f, cands),
        memo=memo(f"Take out the common factor ${k}$: ${fmt_poly(poly)} = {k}({fmt_quad(1, r1 + r2, r1 * r2)})$." if k != -1 else
                  f"Take out the common factor $-1$: ${fmt_poly(poly)} = -({fmt_quad(1, r1 + r2, r1 * r2)})$.",
                  f"Factorise the trinomial: numbers with product ${r1 * r2}$ and sum ${r1 + r2}$ are ${r1}$ and ${r2}$.",
                  answer=m(corr)),
    )


@bank.archetype("medium", "Factorisation: Sum and Difference of Cubes", RP, weight=1.2)
def m_cubes(rng):
    a, b = rng.choice([1, 1, 2, 3, 4, 5]), rng.randint(1, 6)
    if math.gcd(a, b) != 1:
        return None
    sgn = rng.choice([1, -1])
    op, opp = ("+", "-") if sgn > 0 else ("-", "+")
    ax = "x" if a == 1 else f"{a}x"
    expr = f"{fmt_coeff(a ** 3, 'x^3', True)} {op} {b ** 3}"
    quad = f"{fmt_coeff(a * a, 'x^2', True)} {opp} {fmt_coeff(a * b, 'x', True)} + {b * b}"
    corr = f"({ax} {op} {b})({quad})"
    w = [f"({ax} {opp} {b})({fmt_coeff(a * a, 'x^2', True)} {op} {fmt_coeff(a * b, 'x', True)} + {b * b})",
         f"({ax} {op} {b})({fmt_coeff(a * a, 'x^2', True)} {op} {fmt_coeff(a * b, 'x', True)} + {b * b})",
         f"({ax} {op} {b})({fmt_coeff(a * a, 'x^2', True)} {opp} {fmt_coeff(2 * a * b, 'x', True)} + {b * b})",
         f"({ax} {op} {b})({fmt_coeff(a * a, 'x^2', True)} {opp} {fmt_coeff(a * b, 'x', True)} - {b * b})",
         f"({ax} {op} {b})^3", f"({ax} {op} {b})({ax} {opp} {b})^2" if sgn < 0 else f"({ax} {op} {b})^2({ax} {opp} {b})",
         f"({ax} {op} {b ** 3})({fmt_coeff(a * a, 'x^2', True)} + 1)"]
    return dict(
        q=f"Factorise fully: ${expr}$.", a=m(corr), wrongs=[m(x) for x in w],
        memo=memo(f"Write as cubes: ${expr} = ({ax})^3 {op} ({b})^3$.",
                  f"Use $a^3 {op} b^3 = (a {op} b)(a^2 {opp} ab + b^2)$ with $a = {ax}$ and $b = {b}$.",
                  answer=m(corr)),
    )


@bank.archetype("medium", "Factorisation: Grouping", CP)
def m_grouping_two_var(rng):
    a, b, c, d = rng.randint(1, 6), nz(rng, -7, 7), rng.randint(1, 6), nz(rng, -7, 7)
    if math.gcd(a, abs(b)) != 1 or math.gcd(c, abs(d)) != 1:
        return None
    # (a x + b)(c y + d) = ac xy + ad x + bc y + bd
    terms = [(a * c, "xy"), (a * d, "x"), (b * c, "y"), (b * d, "")]
    expr = "".join(fmt_coeff(co, v, i == 0) for i, (co, v) in enumerate(terms))
    corr = f"{fmt_factor((a, b))}{fmt_factor((c, d), 'y')}"
    w = [f"{fmt_factor((a, -b))}{fmt_factor((c, d), 'y')}", f"{fmt_factor((a, b))}{fmt_factor((c, -d), 'y')}",
         f"{fmt_factor((a, -b))}{fmt_factor((c, -d), 'y')}", f"{fmt_factor((a, d))}{fmt_factor((c, b), 'y')}",
         f"{fmt_factor((c, b))}{fmt_factor((a, d), 'y')}", f"{fmt_factor((a, b + 1))}{fmt_factor((c, d), 'y')}",
         f"{fmt_factor((a * c, b))}{fmt_factor((1, d), 'y')}"]
    return dict(
        q=f"Factorise by grouping: ${expr}$.", a=m(corr), wrongs=[m(x) for x in w if x != corr],
        memo=memo(f"Group in pairs: $({fmt_coeff(a * c, 'xy', True)}{fmt_coeff(a * d, 'x')}) + ({fmt_coeff(b * c, 'y', True)}{fmt_coeff(b * d, '')})$.",
                  f"Factor each pair: ${fmt_coeff(a, 'x', True)}{fmt_factor((c, d), 'y')}{fmt_coeff(b, '')}{fmt_factor((c, d), 'y')}$.",
                  f"Take out the common bracket ${fmt_factor((c, d), 'y')}$.", answer=m(corr)),
    )


@bank.archetype("medium", "Factorisation: Difference of Two Squares", CP)
def m_dots_hcf(rng):
    kind = rng.randrange(2)
    if kind == 0:
        k, a, b = rng.randint(2, 7), rng.randint(1, 5), rng.randint(1, 9)
        if math.gcd(a, b) != 1:
            return None
        ax = "x" if a == 1 else f"{a}x"
        expr = f"{fmt_coeff(k * a * a, 'x^2', True)} - {k * b * b}"
        corr = f"{k}({ax} - {b})({ax} + {b})"
        w = [f"({k * a}x - {b})({ax} + {b})" if k * a != a else f"({ax} - {k * b})({ax} + {b})",
             f"{k}({ax} - {b})^2", f"{k}({ax}^2 - {b * b})", f"({ax} - {b})({ax} + {b})",
             f"{k}({ax} - {b * b})({ax} + 1)", f"{k * k}({ax} - {b})({ax} + {b})", f"{k}({ax} + {b})^2"]
        steps = (f"Take out the common factor ${k}$: ${k}({fmt_coeff(a * a, 'x^2', True)} - {b * b})$.",
                 f"Factorise the difference of squares: ${fmt_coeff(a * a, 'x^2', True)} - {b * b} = ({ax} - {b})({ax} + {b})$.")
    else:
        a, b = rng.randint(1, 3), rng.randint(1, 4)
        if math.gcd(a, b) != 1:
            return None
        A2, B2 = a * a, b * b
        ax2 = "x^2" if a == 1 else f"{a}x^2"
        axs = "x" if a == 1 else f"\\sqrt{{{a}}}x"
        if a not in (1, 4, 9):
            return None
        expr = f"{fmt_coeff(A2 * A2, 'x^4', True)} - {B2 * B2}"
        corr = f"({ax2} + {B2})({'x' if a == 1 else str(int(math.isqrt(a))) + 'x'} - {b})({'x' if a == 1 else str(int(math.isqrt(a))) + 'x'} + {b})" if a == 1 else None
        if corr is None:
            return None
        w = [f"({ax2} - {B2})({ax2} + {B2})", f"(x^2 - {B2})^2", f"(x^2 + {B2})^2", f"(x - {b})^2(x + {b})^2",
             f"(x^2 + {B2})(x - {b})^2", f"(x^2 - {B2})(x - {b})(x + {b})", f"(x^2 + {B2})(x - {B2})(x + {B2})"]
        steps = (f"Treat as a difference of squares: $x^4 - {B2 * B2} = (x^2 - {B2})(x^2 + {B2})$.",
                 f"Factorise again: $x^2 - {B2} = (x - {b})(x + {b})$; $x^2 + {B2}$ does not factorise.")
        _ = axs
    return dict(q=f"Factorise fully: ${expr}$.", a=m(corr), wrongs=[m(x) for x in w if x != corr],
                memo=memo(*steps, answer=m(corr)))


@bank.archetype("medium", "Algebraic Fractions", RP, weight=1.2)
def m_simplify_fraction(rng):
    r1, r2 = nz(rng, -8, 8), nz(rng, -8, 8)
    if r1 == r2 or r1 == -r1 or r2 == -r1:
        return None
    num = expand(1, [(1, r1), (1, r2)])
    den = expand(1, [(1, r1), (1, -r1)])
    if num[1] == 0:
        return None
    corr = f"\\frac{{{fmt_poly([1, r2])}}}{{{fmt_poly([1, -r1])}}}"
    w = [f"\\frac{{{fmt_poly([1, r2])}}}{{{fmt_poly([1, r1])}}}", f"\\frac{{{fmt_poly([1, -r2])}}}{{{fmt_poly([1, -r1])}}}",
         f"\\frac{{{fmt_poly([1, r1])}}}{{{fmt_poly([1, -r1])}}}", f"\\frac{{{num[1]}x{fmt_coeff(num[2], '')}}}{{{-r1 * r1}}}" if False else f"\\frac{{{fmt_poly([num[1], num[2]])}}}{{{-r1 * r1}}}",
         f"\\frac{{{fmt_poly([1, r2])}}}{{{fmt_poly([1, r1 - 1])}}}", f"{fmt_poly([1, r2 - r1])}", f"\\frac{{{fmt_poly([1, r2])}}}{{{fmt_poly([1, -r2])}}}" if r2 != -r1 else "1"]
    return dict(
        q=f"Simplify fully: $\\frac{{{fmt_poly(num)}}}{{{fmt_poly(den)}}}$.", a=m(corr), wrongs=[m(x) for x in w if x != corr],
        memo=memo(f"Factorise the numerator: ${fmt_poly(num)} = {fmt_factored(1, [(1, r1), (1, r2)])}$.",
                  f"Factorise the denominator (difference of squares): ${fmt_poly(den)} = {fmt_factored(1, [(1, r1), (1, -r1)])}$.",
                  f"Cancel the common factor ${fmt_factor((1, r1))}$.", answer=m(corr)),
    )


@bank.archetype("medium", "Algebraic Fractions", CP)
def m_mul_div_fractions(rng):
    a, b = rng.randint(1, 7), nz(rng, -7, 7, exclude=None or ())
    k = rng.randint(2, 6)
    if a == b or a == -b:
        return None
    # ((x - a)(x + a)) / (k(x + a))  ÷  (x - a)/(x + b)  = (x + b)/k
    n1 = expand(1, [(1, -a), (1, a)])
    d1 = [k, k * a]
    corr = f"\\frac{{{fmt_poly([1, b])}}}{{{k}}}"
    w = [f"\\frac{{{fmt_poly([1, -b])}}}{{{k}}}", f"\\frac{{{k}}}{{{fmt_poly([1, b])}}}", f"\\frac{{(x - {a})^2}}{{{k}{fmt_factor((1, b))}}}",
         f"{fmt_poly([1, b])}", f"\\frac{{{fmt_poly([1, a])}}}{{{k}}}", f"\\frac{{{fmt_poly([1, b])}}}{{{k}{fmt_factor((1, a))}}}",
         f"\\frac{{{fmt_poly([1, b])}}}{{{k + 1}}}"]
    return dict(
        q=f"Simplify fully: $\\frac{{{fmt_poly(n1)}}}{{{fmt_poly(d1)}}} \\div \\frac{{x - {a}}}{{{fmt_poly([1, b])}}}$.",
        a=m(corr), wrongs=[m(x) for x in w if x != corr],
        memo=memo("Change division to multiplication by the reciprocal of the second fraction.",
                  f"Factorise: $\\frac{{(x - {a})(x + {a})}}{{{k}(x + {a})}} \\times \\frac{{{fmt_poly([1, b])}}}{{x - {a}}}$.",
                  f"Cancel $(x + {a})$ and $(x - {a})$.", answer=m(corr)),
    )


@bank.archetype("medium", "Products of Binomials", RP)
def m_expand_simplify(rng):
    a, b = rng.choice([1, 2, 3]), nz(rng, -6, 6)
    c, d = nz(rng, -6, 6), nz(rng, -6, 6)
    sq = pmul([a, b], [a, b])
    pr = pmul([1, c], [1, d])
    res = [sq[i] - pr[i] for i in range(3)]
    if res == [0, 0, 0] or all(v == 0 for v in res[:2]):
        return None
    cands = [[sq[i] + pr[i] for i in range(3)], [a * a - 1, -pr[1], b * b - pr[2]], [res[0], res[1], sq[2] + pr[2]],
             [res[0], -res[1], res[2]], [res[0], res[1] + 2 * a * b, res[2]], [a * a - 1, res[1] - 2 * a * b, res[2]],
             [res[0], res[1], -res[2]], [res[0] + 1, res[1], res[2]]]
    return dict(
        q=f"Expand and simplify: ${fmt_factor((a, b))}^2 - {fmt_factor((1, c))}{fmt_factor((1, d))}$.",
        a=m(fmt_poly(res)), wrongs=poly_wrongs(res, cands),
        memo=memo(f"Square the binomial: ${fmt_factor((a, b))}^2 = {fmt_poly(sq)}$.",
                  f"Expand the product: ${fmt_factor((1, c))}{fmt_factor((1, d))} = {fmt_poly(pr)}$.",
                  f"Subtract (change ALL signs in the second bracket): $({fmt_poly(sq)}) - ({fmt_poly(pr)}) = {fmt_poly(res)}$.",
                  answer=m(fmt_poly(res))),
    )


# ===========================================================================
# HARD (200) — DBE Level 3 Complex Procedures / Level 4 Problem-Solving
# ===========================================================================
@bank.archetype("hard", "Algebraic Fractions", CP)
def h_lcd_fractions(rng):
    a, bb, p = rng.randint(1, 7), nz(rng, -6, 6), rng.randint(1, 7)
    if a + bb == 0:
        return None
    nx, nc = a + bb, (a - bb) * p
    if nc == 0:
        return None
    op = "+" if bb > 0 else "-"
    num = fmt_poly([nx, nc])
    den = f"(x - {p})(x + {p})"
    corr = f"\\frac{{{num}}}{{{den}}}"
    w = [f"\\frac{{{fmt_poly([nx, -nc])}}}{{{den}}}", f"\\frac{{{fmt_poly([a - bb, (a + bb) * p]) if a != bb else '1'}}}{{{den}}}",
         f"\\frac{{{a + bb}}}{{2x}}", f"\\frac{{{fmt_poly([nx, a * p])}}}{{{den}}}", f"\\frac{{{a + bb}}}{{{den}}}",
         f"\\frac{{{num}}}{{x - {p}}}", f"\\frac{{{fmt_poly([nx + 1, nc])}}}{{{den}}}"]
    return dict(
        q=f"Simplify into a single fraction: $\\frac{{{a}}}{{x - {p}}} {op} \\frac{{{abs(bb)}}}{{x + {p}}}$.",
        a=m(corr), wrongs=[m(x) for x in w if x != corr],
        memo=memo(f"The LCD is ${den}$.",
                  f"Numerator: ${a}(x + {p}) {op} {abs(bb)}(x - {p}) = {fmt_poly([a, a * p])} {'+' if bb > 0 else '-'} ({fmt_poly([abs(bb), -abs(bb) * p])})$.",
                  f"Simplify the numerator: ${num}$.", answer=m(corr)),
    )


@bank.archetype("hard", "Algebraic Fractions", CP)
def h_sign_change(rng):
    a, bb, p = rng.randint(1, 9), rng.randint(1, 9), rng.randint(1, 9)
    if a == bb:
        return None
    corr = f"\\frac{{{a + bb}}}{{x - {p}}}"
    w = [f"\\frac{{{a - bb}}}{{x - {p}}}" if a > bb else f"-\\frac{{{bb - a}}}{{x - {p}}}", f"\\frac{{{a + bb}}}{{{p} - x}}",
         f"\\frac{{{a - bb}}}{{(x - {p})({p} - x)}}" if a > bb else f"\\frac{{{a + bb}}}{{(x - {p})({p} - x)}}", f"\\frac{{{a + bb}}}{{2x - {2 * p}}}",
         f"{a - bb}" if a > bb else f"-{bb - a}", f"\\frac{{{a * bb}}}{{x - {p}}}", f"-\\frac{{{a + bb}}}{{x - {p}}}"]
    return dict(
        q=f"Simplify fully: $\\frac{{{a}}}{{x - {p}}} - \\frac{{{bb}}}{{{p} - x}}$.",
        a=m(corr), wrongs=[m(x) for x in w if x != corr],
        memo=memo(f"Use $ {p} - x = -(x - {p})$, so $-\\frac{{{bb}}}{{{p} - x}} = +\\frac{{{bb}}}{{x - {p}}}$.",
                  f"Add over the common denominator: $\\frac{{{a} + {bb}}}{{x - {p}}}$.", answer=m(corr)),
    )


@bank.archetype("hard", "Factorisation: Grouping", CP)
def h_grouping_cubic(rng):
    k, mm = nz(rng, -7, 7), rng.randint(1, 6)
    if abs(k) == mm:
        return None
    f = [(1, k), (1, -mm), (1, mm)]
    poly = expand(1, f)
    cands = [(1, [(1, -k), (1, -mm), (1, mm)]), (1, [(1, k), (1, -mm), (1, -mm)]), (1, [(1, k), (1, mm), (1, mm)]),
             (1, [(1, k), (1, 0, mm * mm)]), (1, [(1, k + 1), (1, -mm), (1, mm)]), (1, [(1, k), (1, -mm * mm), (1, 1)]),
             (1, [(1, k), (1, -mm), (1, mm + 1)]), (1, [(1, -k), (1, 0, mm * mm)])]
    corr = fmt_factored(1, f)
    return dict(
        q=f"Factorise fully by grouping: ${fmt_poly(poly)}$.", a=m(corr), wrongs=factored_wrongs(1, f, cands),
        memo=memo(f"Group: $(x^3{fmt_coeff(k, 'x^2')}) - ({mm * mm}x{fmt_coeff(k * mm * mm, '')})$.",
                  f"Factor each group: $x^2{fmt_factor((1, k))} - {mm * mm}{fmt_factor((1, k))} = {fmt_factor((1, k))}(x^2 - {mm * mm})$.",
                  f"Factorise the difference of squares: $x^2 - {mm * mm} = (x - {mm})(x + {mm})$.", answer=m(corr)),
    )


@bank.archetype("hard", "Algebraic Fractions", CP)
def h_cubes_fraction(rng):
    c = rng.randint(1, 6)
    kind = rng.randrange(2)
    if kind == 0:
        k = rng.randint(1, 6)
        op, opp = rng.choice([("+", "-"), ("-", "+")])
        q = f"Simplify fully: $\\frac{{{fmt_coeff(k, 'x^3', True)} {op} {k * c ** 3}}}{{x^2 {opp} {fmt_coeff(c, 'x', True)} + {c * c}}}$."
        corr = f"{k}(x {op} {c})" if k > 1 else f"x {op} {c}"
        w = [f"{k}(x {opp} {c})" if k > 1 else f"x {opp} {c}", f"{k}(x {op} {c * c})", f"x {op} {k * c}",
             f"{k + 1}(x {op} {c})", f"{k}(x {op} {c + 1})", f"{k}x {op} {c}" if k > 1 else f"x {op} {c ** 3}", f"{k}(x {op} {c})^2"]
        steps = (f"Factorise the numerator: ${k if k > 1 else ''}(x^3 {op} {c ** 3}) = {k if k > 1 else ''}(x {op} {c})(x^2 {opp} {fmt_coeff(c, 'x', True)} + {c * c})$.",
                 "Cancel the common trinomial factor with the denominator.")
    else:
        q = f"Simplify fully: $\\frac{{x^3 - {c ** 3}}}{{x^2 - {c * c}}}$."
        corr = f"\\frac{{x^2 + {fmt_coeff(c, 'x', True)} + {c * c}}}{{x + {c}}}"
        w = [f"\\frac{{x^2 - {fmt_coeff(c, 'x', True)} + {c * c}}}{{x + {c}}}", f"\\frac{{x^2 + {fmt_coeff(c, 'x', True)} + {c * c}}}{{x - {c}}}",
             f"x - {c}", f"x + {c}", f"\\frac{{x^2 + {c * c}}}{{x + {c}}}", f"\\frac{{x^2 + {fmt_coeff(2 * c, 'x', True)} + {c * c}}}{{x + {c}}}",
             f"\\frac{{x - {c}}}{{x + {c}}}"]
        steps = (f"Numerator (difference of cubes): $(x - {c})(x^2 + {fmt_coeff(c, 'x', True)} + {c * c})$.",
                 f"Denominator (difference of squares): $(x - {c})(x + {c})$.",
                 f"Cancel the common factor $(x - {c})$.")
    return dict(q=q, a=m(corr), wrongs=[m(x) for x in w if x != corr], memo=memo(*steps, answer=m(corr)))


@bank.archetype("hard", "Algebraic Fractions", PS)
def h_fraction_minus(rng):
    a, p = rng.randint(1, 9), rng.randint(1, 9)
    num = a * p
    den = f"(x - {p})(x + {p})"
    corr = f"\\frac{{{num}}}{{{den}}}"
    ax = "x" if a == 1 else f"{a}x"
    w = [f"\\frac{{{-num}}}{{{den}}}", f"\\frac{{{fmt_poly([2 * a, -num])}}}{{{den}}}", f"\\frac{{{ax}}}{{{den}}}",
         f"\\frac{{{num}}}{{x + {p}}}", f"\\frac{{{a}}}{{x - {p}}}", f"\\frac{{{fmt_poly([2 * a, num])}}}{{{den}}}", f"\\frac{{{num + a}}}{{{den}}}"]
    return dict(
        q=f"Simplify fully: $\\frac{{{ax}}}{{x^2 - {p * p}}} - \\frac{{{a}}}{{x + {p}}}$.",
        a=m(corr), wrongs=[m(x) for x in w if x != corr],
        memo=memo(f"Factorise the first denominator: $x^2 - {p * p} = {den}$, which is the LCD.",
                  f"Rewrite: $\\frac{{{ax} - {a}(x - {p})}}{{{den}}}$.",
                  f"Numerator: ${ax} - {ax} + {num} = {num}$.", answer=m(corr)),
    )


@bank.archetype("hard", "Products and Identities", PS)
def h_identity_value(rng):
    kind = rng.randrange(3)
    if kind == 0:
        k = rng.randint(2, 12)
        sgn = rng.choice([1, -1])
        op = "+" if sgn > 0 else "-"
        val = k * k - 2 * sgn
        q = f"If $x {op} \\frac{{1}}{{x}} = {k}$, determine the value of $x^2 + \\frac{{1}}{{x^2}}$ without solving for $x$."
        corr = str(val)
        extra = [k * k, k * k + 2 * sgn, 2 * k, k * k - 1, k * k + 1, 2 * k - 2, k * k * 2]
        steps = (f"Square both sides: $\\left(x {op} \\frac{{1}}{{x}}\\right)^2 = {k}^2 = {k * k}$.",
                 f"Expand: $x^2 {op} 2 + \\frac{{1}}{{x^2}} = {k * k}$.",
                 f"Therefore $x^2 + \\frac{{1}}{{x^2}} = {k * k} {'-' if sgn > 0 else '+'} 2 = {val}$.")
    elif kind == 1:
        n = rng.choice([97, 98, 99, 101, 102, 103, 995, 998, 1002, 1005, 47, 53, 49, 51])
        base = 100 if n < 200 else 1000
        if n < 60:
            base = 50
        d = n - base
        mm = rng.randint(1, 9)
        a, b = base + mm + abs(d), base - mm - abs(d)
        q = f"Without using a calculator, evaluate ${a}^2 - {b}^2$."
        val = (a - b) * (a + b)
        corr = str(val)
        extra = [(a - b) ** 2, a + b, a - b, val + 2 * a, val // 2, val * 2, (a - b) * (a + b + 1)]
        steps = (f"Recognise a difference of two squares: ${a}^2 - {b}^2 = ({a} - {b})({a} + {b})$.",
                 f"Calculate: $({a - b})({a + b}) = {val}$.")
    else:
        p, s = rng.randint(2, 9), rng.randint(3, 15)
        q_ = p * s
        q = f"If $a - b = {p}$ and $a^2 - b^2 = {q_}$, determine the value of $a + b$."
        corr = str(s)
        extra = [q_ - p, q_ + p, p * p, s + p, s - p, q_, 2 * s]
        steps = (f"Factorise: $a^2 - b^2 = (a - b)(a + b)$.",
                 f"Substitute: ${q_} = {p}(a + b)$, so $a + b = \\frac{{{q_}}}{{{p}}} = {s}$.")
    wr = numeric_wrongs(float(corr), fmt_num, extra=extra, integer=True)
    return dict(q=q, a=m(corr), wrongs=[m(x) for x in wr], memo=memo(*steps, answer=m(corr)))


@bank.archetype("hard", "Factorisation: Mixed Strategies", CP)
def h_mixed_factorise(rng):
    k = rng.choice([2, 3, 5])
    b = rng.randint(1, 4)
    sgn = rng.choice([1, -1])
    op, opp = ("+", "-") if sgn > 0 else ("-", "+")
    expr = f"{fmt_coeff(k, 'x^3', True)} {op} {k * b ** 3}"
    corr = f"{k}(x {op} {b})(x^2 {opp} {fmt_coeff(b, 'x', True)} + {b * b})"
    w = [f"{k}(x {opp} {b})(x^2 {op} {fmt_coeff(b, 'x', True)} + {b * b})", f"(x {op} {b})(x^2 {opp} {fmt_coeff(b, 'x', True)} + {b * b})",
         f"{k}(x {op} {b})(x^2 {op} {fmt_coeff(b, 'x', True)} + {b * b})", f"{k}(x {op} {b})^3",
         f"({k}x {op} {b})(x^2 {opp} {fmt_coeff(b, 'x', True)} + {b * b})", f"{k}(x {op} {b})(x^2 {opp} {fmt_coeff(2 * b, 'x', True)} + {b * b})",
         f"{k}(x {op} {b})(x^2 + {b * b})"]
    return dict(
        q=f"Factorise fully: ${expr}$.", a=m(corr), wrongs=[m(x) for x in w if x != corr],
        memo=memo(f"Take out the common factor ${k}$: ${k}(x^3 {op} {b ** 3})$.",
                  f"Apply the {'sum' if sgn > 0 else 'difference'} of cubes: $x^3 {op} {b ** 3} = (x {op} {b})(x^2 {opp} {fmt_coeff(b, 'x', True)} + {b * b})$.",
                  answer=m(corr)),
    )


def generate_math10_algebra():
    return bank.save()


if __name__ == "__main__":
    generate_math10_algebra()
