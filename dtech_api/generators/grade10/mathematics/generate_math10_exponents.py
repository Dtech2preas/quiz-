"""Grade 10 Mathematics — Exponents (Paper 1, CAPS Term 1).

DBE scope: integer exponent laws, algebraic exponential simplification,
prime-base numerical simplification, common-power factorisation, and
exponential equations (matching bases & common-factor equations).
EXCLUDED: logarithms, Grade 11 surd equations.
"""

import math
import os
import sys
from fractions import Fraction

cur_dir = os.path.dirname(os.path.abspath(__file__))
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import (  # noqa: E402
    CP, K, PS, RP, Math10Bank, fmt_frac, fmt_num, m, memo, numeric_wrongs,
)

bank = Math10Bank(
    "paper1_math10_exponents.json",
    "MATH10_P1_EXP",
    "Exponents",
    "paper1",
    term=1,
    default_seed=10102,
)


def _pow_str(base: str, exp: int) -> str:
    if exp == 0:
        return "1"
    if exp == 1:
        return base
    return f"{base}^{{{exp}}}" if (exp < 0 or exp > 9) else f"{base}^{exp}"


def _lin_exp(k: int, shift: int, var: str = "x") -> str:
    v = var if k == 1 else f"{k}{var}"
    if shift == 0:
        return v
    return f"{v} + {shift}" if shift > 0 else f"{v} - {abs(shift)}"


# ===========================================================================
# EASY (300) — Knowledge & Routine Procedures
# ===========================================================================

@bank.archetype("easy", "Exponent Laws (Product & Quotient)", K)
def e_prod_quot_law(rng):
    var = rng.choice(["x", "a", "m", "p"])
    b1 = rng.randint(2, 9)
    b2 = rng.randint(2, 9)
    e1 = rng.randint(2, 7)
    e2 = rng.randint(2, 7)
    e3 = rng.randint(1, e1 + e2 - 1)
    coeff = b1 * b2
    ans_e = e1 + e2 - e3
    ans = m(f"{coeff}{_pow_str(var, ans_e)}")
    wrongs = [
        m(f"{coeff}{_pow_str(var, e1 + e2 + e3)}"),
        m(f"{b1 + b2}{_pow_str(var, ans_e)}"),
        m(f"{coeff}{_pow_str(var, e1 * e2 - e3)}"),
        m(f"{coeff}{_pow_str(var, max(1, abs(e1 - e2) + e3))}"),
        m(f"{b1 * b2 + 1}{_pow_str(var, ans_e)}"),
        m(f"{coeff}{_pow_str(var, ans_e + 1)}"),
        m(f"{coeff}{_pow_str(var, ans_e + 2)}"),
    ]
    expr = f"\\frac{{{b1}{var}^{{{e1}}} \\cdot {b2}{var}^{{{e2}}}}}{{{var}^{{{e3}}}}}"
    return {
        "q": f"Simplify without leaving negative exponents: {m(expr)}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Multiply coefficients and add exponents in the numerator: ${coeff}{var}^{{{e1 + e2}}}$.",
            f"Subtract the denominator exponent: ${coeff}{var}^{{{e1 + e2} - {e3}}} = {coeff}{_pow_str(var, ans_e)}$.",
            answer=ans,
        ),
    }


@bank.archetype("easy", "Zero & Negative Exponents", K)
def e_zero_neg_exp(rng):
    base = rng.randint(2, 6)
    e_neg = rng.randint(1, 3)
    c = rng.randint(2, 7)
    kind = rng.choice(["zero", "neg"])
    if kind == "zero":
        inner = f"{c}x^{{{rng.randint(2, 5)}}}"
        ans_val = 1 + base ** e_neg
        ans = str(ans_val)
        wrongs = numeric_wrongs(ans_val, lambda v: str(int(round(v))), extra=[0, c + base ** e_neg, base ** e_neg], integer=True)
        return {
            "q": f"Evaluate without using a calculator: {m(f'({inner})^0 + {base}^{{{e_neg}}}')}.",
            "a": ans,
            "wrongs": wrongs,
            "memo": memo(
                f"Any non-zero expression to the power $0$ equals $1$, so $({inner})^0 = 1$.",
                f"Compute ${base}^{{{e_neg}}} = {base ** e_neg}$ and add $1 + {base ** e_neg} = {ans_val}$.",
                answer=ans,
            ),
        }
    den = base ** e_neg
    ans = m(fmt_frac(c, den))
    wrongs = [
        m(f"-{c * den}"),
        m(fmt_frac(-c, den)),
        m(fmt_frac(1, c * den)),
        m(str(c * den)),
        m(fmt_frac(c, base * e_neg)),
        m(fmt_frac(c + 1, den)),
        m(fmt_frac(c, den + base)),
    ]
    expr = f"{c} \\cdot {base}^{{-{e_neg}}}"
    return {
        "q": f"Simplify with positive exponents only: {m(expr)}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Rewrite the negative exponent using $a^{{-n}} = \\frac{{1}}{{a^n}}$: ${c} \\cdot \\frac{{1}}{{{base}^{e_neg}}}$.",
            f"Evaluate ${base}^{e_neg} = {den}$ to obtain ${fmt_frac(c, den)}$.",
            answer=ans,
        ),
    }


@bank.archetype("easy", "Power of a Product Law", RP)
def e_power_of_product(rng):
    var1, var2 = rng.choice([("x", "y"), ("a", "b"), ("p", "q")])
    c = rng.randint(2, 5)
    p1 = rng.randint(2, 4)
    p2 = rng.randint(1, 3)
    outer = rng.randint(2, 3)
    c_out = c ** outer
    e1 = p1 * outer
    e2 = p2 * outer
    ans = m(f"{c_out}{_pow_str(var1, e1)}{_pow_str(var2, e2)}")
    wrongs = [
        m(f"{c * outer}{_pow_str(var1, e1)}{_pow_str(var2, e2)}"),
        m(f"{c_out}{_pow_str(var1, p1 + outer)}{_pow_str(var2, p2 + outer)}"),
        m(f"{c}{_pow_str(var1, e1)}{_pow_str(var2, e2)}"),
        m(f"{c_out}{_pow_str(var1, e1)}{_pow_str(var2, p2)}"),
        m(f"{c_out + 1}{_pow_str(var1, e1)}{_pow_str(var2, e2)}"),
        m(f"{c_out}{_pow_str(var1, e1 + 1)}{_pow_str(var2, e2)}"),
        m(f"{c_out}{_pow_str(var1, e1)}{_pow_str(var2, e2 + 1)}"),
    ]
    return {
        "q": f"Simplify: {m(f'({c}{_pow_str(var1, p1)}{_pow_str(var2, p2)})^{outer}')}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Apply the power ${outer}$ to the coefficient and each variable: ${c}^{outer} \\cdot ({_pow_str(var1, p1)})^{outer} \\cdot ({_pow_str(var2, p2)})^{outer}$.",
            f"Multiply exponents: ${c}^{outer} = {c_out}$, giving ${c_out}{_pow_str(var1, e1)}{_pow_str(var2, e2)}$.",
            answer=ans,
        ),
    }


@bank.archetype("easy", "Basic Exponential Equation (Matching Base)", RP)
def e_basic_exp_eq(rng):
    base = rng.choice([2, 3, 5])
    x_ans = rng.randint(2, 6) if base == 2 else rng.randint(2, 4)
    shift = rng.choice([-2, -1, 0, 1, 2])
    rhs_exp = x_ans + shift
    if rhs_exp < 1 or rhs_exp > 6:
        return None
    rhs = base ** rhs_exp
    lhs = f"{base}^{{{_lin_exp(1, shift)}}}" if shift != 0 else f"{base}^x"
    ans = m(f"x = {x_ans}")
    wrongs = [m(f"x = {v}") for v in [x_ans + 1, x_ans - 1, rhs_exp, -x_ans, x_ans + 2, x_ans + 3, shift] if v != x_ans]
    return {
        "q": f"Solve for $x$: {m(f'{lhs} = {rhs}')}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Write ${rhs}$ as a power of ${base}$: ${rhs} = {base}^{rhs_exp}$.",
            f"Equate the exponents: $x = {x_ans}$." if shift == 0 else f"Equate the exponents: ${_lin_exp(1, shift)} = {rhs_exp}$, so $x = {x_ans}$.",
            answer=ans,
        ),
    }


# ===========================================================================
# MEDIUM (500) — Routine & Complex Procedures
# ===========================================================================

@bank.archetype("medium", "Algebraic Simplification with Negative Exponents", RP)
def m_alg_neg_exp(rng):
    var1, var2 = rng.choice([("x", "y"), ("a", "b"), ("m", "n")])
    c1 = rng.randint(2, 6)
    c2 = rng.randint(2, 5)
    p = rng.randint(2, 3)
    a1 = rng.randint(2, 4)
    b1 = rng.randint(-3, -1)
    a2 = rng.randint(-3, -1)
    b2 = rng.randint(2, 4)
    num_c = (c1 ** p) * c2
    e1 = a1 * p + a2
    e2 = b1 * p + b2
    if e1 <= 0 or e2 >= 0:
        return None
    ans = m(f"\\frac{{{num_c}{_pow_str(var1, e1)}}}{{{_pow_str(var2, -e2)}}}")
    wrongs = [
        m(f"\\frac{{{num_c}{_pow_str(var1, e1)}}}{{{_pow_str(var2, abs(e2) + 1)}}}"),
        m(f"{num_c}{_pow_str(var1, e1)}{_pow_str(var2, -e2)}"),
        m(f"\\frac{{{c1 * p * c2}{_pow_str(var1, e1)}}}{{{_pow_str(var2, -e2)}}}"),
        m(f"\\frac{{{num_c}{_pow_str(var1, e1 + 1)}}}{{{_pow_str(var2, -e2)}}}"),
        m(f"\\frac{{{num_c}{_pow_str(var1, abs(a1 * p - a2))}}}{{{_pow_str(var2, -e2)}}}"),
        m(f"\\frac{{{num_c}}}{{{_pow_str(var1, e1)}{_pow_str(var2, -e2)}}}"),
        m(f"\\frac{{{num_c}{_pow_str(var1, e1)}}}{{{_pow_str(var2, max(1, -e2 - 1))}}}"),
    ]
    expr = f"({c1}{var1}^{{{a1}}}{var2}^{{{b1}}})^{{{p}}} \\cdot {c2}{var1}^{{{a2}}}{var2}^{{{b2}}}"
    return {
        "q": f"Simplify and leave your answer with positive exponents: {m(expr)}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Expand the power: ${c1 ** p}{var1}^{{{a1 * p}}}{var2}^{{{b1 * p}}} \\cdot {c2}{var1}^{{{a2}}}{var2}^{{{b2}}}$.",
            f"Add exponents of like bases: ${num_c}{var1}^{{{e1}}}{var2}^{{{e2}}}$.",
            f"Move negative exponent to the denominator: $\\frac{{{num_c}{_pow_str(var1, e1)}}}{{{_pow_str(var2, -e2)}}}$.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "Prime-Base Numerical Simplification", CP)
def m_prime_base_frac(rng):
    # (2^a * 3^b)^n * ... / ... -> clean integer or simple fraction
    p, q = rng.choice([(2, 3), (2, 5), (3, 5)])
    pq = p * q
    p2 = p * p
    s1 = rng.choice([0, 1, -1])
    s2 = rng.choice([0, 1, -1])
    s3 = rng.choice([0, 1, -1])
    # Expression: (pq)^(n + s1) * p^(n + s2) / (p2^(n + s3) * q^n)
    # Net p exponent: (n+s1) + (n+s2) - 2(n+s3) = s1 + s2 - 2*s3 (independent of n!)
    # Net q exponent: (n+s1) - n = s1
    ep = s1 + s2 - 2 * s3
    eq = s1
    if abs(ep) > 3 or abs(eq) > 2:
        return None
    val = (Fraction(p) ** ep) * (Fraction(q) ** eq)
    ans = m(fmt_frac(val.numerator, val.denominator))
    cands = [val * p, val / p if val != 0 else Fraction(2), val * q, val + 1, val - 1, Fraction(1, max(1, val.denominator + 1)), val * pq]
    wrongs = [m(fmt_frac(c.numerator, c.denominator)) for c in cands if c != val]
    e_pq = _lin_exp(1, s1, "n")
    e_p = _lin_exp(1, s2, "n")
    e_p2 = _lin_exp(1, s3, "n")
    expr = f"\\frac{{{pq}^{{{e_pq}}} \\cdot {p}^{{{e_p}}}}}{{{p2}^{{{e_p2}}} \\cdot {q}^n}}"
    return {
        "q": f"Simplify without using a calculator: {m(expr)}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Write composite bases as products of primes: ${pq} = {p}\\cdot{q}$ and ${p2} = {p}^2$.",
            f"Collect exponents of base ${p}$: $({e_pq}) + ({e_p}) - 2({e_p2}) = {ep}$; and base ${q}$: $({e_pq}) - n = {eq}$.",
            f"Evaluate ${p}^{{{ep}}} \\cdot {q}^{{{eq}}} = {fmt_frac(val.numerator, val.denominator)}$.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "Common-Power Factorisation", CP)
def m_common_power_factor(rng):
    base = rng.choice([2, 3, 5])
    a = rng.randint(1, 3)
    b = rng.randint(1, 3)
    if a == b:
        return None
    c = rng.randint(1, 2)
    op = rng.choice(["+", "-"])
    num_val = (base ** a) + (base ** b) if op == "+" else (base ** a) - (base ** b)
    if num_val == 0:
        return None
    val = Fraction(num_val, base ** c)
    ans = m(fmt_frac(val.numerator, val.denominator))
    cands = [
        Fraction(base ** (a + b), base ** c),
        Fraction((base ** a) - (base ** b) if op == "+" else (base ** a) + (base ** b), base ** c),
        Fraction(num_val, base ** (c + 1)),
        Fraction(num_val + 1, base ** c),
        Fraction(max(1, abs(num_val) - 1), base ** c),
        val * base,
        Fraction(a + b, c),
    ]
    wrongs = [m(fmt_frac(k.numerator, k.denominator)) for k in cands if k != val]
    expr = f"\\frac{{{base}^{{x+{a}}} {op} {base}^{{x+{b}}}}}{{{base}^{{x+{c}}}}}"
    return {
        "q": f"Simplify without a calculator: {m(expr)}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Factor out ${base}^x$ from the numerator: $\\frac{{{base}^x({base}^{a} {op} {base}^{b})}}{{{base}^x \\cdot {base}^{c}}}$.",
            f"Cancel ${base}^x$ and evaluate $\\frac{{{base ** a} {op} {base ** b}}}{{{base ** c}}} = {fmt_frac(val.numerator, val.denominator)}$.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "Exponential Equation with Coefficient & Linear Exponent", RP)
def m_exp_eq_linear(rng):
    base = rng.choice([2, 3, 5])
    k = rng.choice([2, 3, 4])
    x_ans = rng.randint(1, 5)
    shift = rng.choice([-2, -1, 0, 1, 2])
    exp_val = k * x_ans + shift
    if exp_val < 1 or base ** exp_val > 2500:
        return None
    coeff = rng.randint(2, 5)
    rhs = coeff * (base ** exp_val)
    ans = m(f"x = {x_ans}")
    wrongs = [m(f"x = {v}") for v in [x_ans + 1, x_ans - 1, exp_val, -x_ans, x_ans + 2, k * x_ans, x_ans + 3] if v != x_ans]
    expr = f"{coeff} \\cdot {base}^{{{_lin_exp(k, shift)}}} = {rhs}"
    return {
        "q": f"Solve for $x$: {m(expr)}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Divide both sides by ${coeff}$: ${base}^{{{_lin_exp(k, shift)}}} = {base ** exp_val}$.",
            f"Write the right-hand side as ${base}^{{{exp_val}}}$ and equate exponents: ${_lin_exp(k, shift)} = {exp_val}$.",
            f"Solve the linear equation to get $x = {x_ans}$.",
            answer=ans,
        ),
    }


# ===========================================================================
# HARD (200) — Complex Procedures & Problem-Solving
# ===========================================================================

@bank.archetype("hard", "Exponential Equation via Common Factor", CP)
def h_exp_eq_common_factor(rng):
    base = rng.choice([2, 3, 5, 7])
    s1 = rng.randint(1, 3)
    s2 = rng.randint(0, s1 - 1)
    op = rng.choice(["+", "-"])
    factor = (base ** s1) + (base ** s2) if op == "+" else (base ** s1) - (base ** s2)
    x_ans = rng.randint(1, 5) if base == 2 else rng.randint(1, 3)
    coeff = rng.choice([1, 2, 3])
    rhs = coeff * factor * (base ** x_ans)
    c_str = "" if coeff == 1 else f"{coeff} \\cdot "
    t1 = f"{c_str}{base}^{{{_lin_exp(1, s1)}}}"
    t2 = f"{c_str}{base}^{{{_lin_exp(1, s2)}}}" if s2 > 0 else f"{c_str}{base}^x"
    ans = m(f"x = {x_ans}")
    wrongs = [m(f"x = {v}") for v in [x_ans + 1, x_ans - 1, -x_ans, x_ans + 2, s1, x_ans + s1, x_ans + 3] if v != x_ans]
    return {
        "q": f"Solve for $x$: {m(f'{t1} {op} {t2} = {rhs}')}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Factor out ${c_str}{base}^x$ on the left-hand side: ${c_str}{base}^x({base}^{{{s1}}} {op} {base}^{{{s2}}}) = {rhs}$.",
            f"Simplify the bracket to ${factor}$ and divide: ${base}^x = {base ** x_ans} = {base}^{{{x_ans}}}$.",
            f"Equate exponents to obtain $x = {x_ans}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Negative/Fractional Base Exponential Equation", CP)
def h_frac_base_exp_eq(rng):
    base = rng.choice([2, 3, 5, 7])
    a = rng.randint(1, 3)
    shift = rng.choice([-1, 0, 1, 2])
    x_ans = rng.randint(-4, -1)
    rhs_exp = a * x_ans + shift
    if rhs_exp >= 0 or base ** (-rhs_exp) > 1500:
        return None
    den = base ** (-rhs_exp)
    lhs_exp = _lin_exp(a, shift)
    ans = m(f"x = {x_ans}")
    wrongs = [m(f"x = {v}") for v in [-x_ans, x_ans - 1, x_ans + 1, -x_ans + 1, rhs_exp, -rhs_exp, x_ans - 2] if v != x_ans]
    expr = f"{base}^{{{lhs_exp}}} = \\frac{{1}}{{{den}}}"
    return {
        "q": f"Solve for $x$: {m(expr)}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Rewrite the right-hand side as a negative power of ${base}$: $\\frac{{1}}{{{den}}} = {base}^{{{rhs_exp}}}$.",
            f"Equate the exponents: ${lhs_exp} = {rhs_exp}$, giving $x = {x_ans}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Prime-Base Algebraic Fraction with Sum/Difference", PS)
def h_prime_base_split(rng):
    p = rng.choice([2, 3, 5, 7])
    a = rng.randint(1, 3)
    b = rng.randint(0, 2)
    c = rng.randint(1, 3)
    op = rng.choice(["+", "-"])
    val1 = p ** (a + c)
    val2 = p ** (b + c)
    ans_val = val1 + val2 if op == "+" else val1 - val2
    if ans_val <= 0 or ans_val > 5000:
        return None
    ans = str(ans_val)
    wrongs = numeric_wrongs(ans_val, lambda v: str(int(round(v))), extra=[p ** (a + b), p ** a + p ** b, ans_val - p, ans_val + p], positive_only=True, integer=True)
    t2 = f"{p}^{{n+{b}}}" if b > 0 else f"{p}^n"
    expr = f"\\frac{{{p}^{{n+{a}}} {op} {t2}}}{{{p}^{{n-{c}}}}}"
    return {
        "q": f"Simplify completely without a calculator: {m(expr)}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Factor out ${p}^n$ in the numerator: $\\frac{{{p}^n({p}^{a} {op} {p}^{b})}}{{{p}^n \\cdot {p}^{{-{c}}}}}$.",
            f"Cancel ${p}^n$ and multiply by ${p}^{c}$: $({p ** a} {op} {p ** b}) \\cdot {p ** c} = {ans_val}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Exponential Growth Modelling", PS)
def h_exp_modelling(rng):
    init = rng.randrange(50, 500, 50)
    factor = rng.choice([2, 3, 4])
    hrs = rng.randint(2, 4) if factor >= 3 else rng.randint(3, 6)
    target = init * (factor ** hrs)
    hr_lbl = "hour" if hrs == 1 else "hours"
    ans = f"{hrs} {hr_lbl}"
    wrongs = [f"{v} {'hour' if v == 1 else 'hours'}" for v in [hrs + 1, hrs - 1, hrs + 2, hrs * 2, factor ** hrs, hrs + 3, max(1, hrs - 2)] if v != hrs]
    return {
        "q": (
            f"A bacteria culture starts with ${init}$ cells and multiplies by a factor of ${factor}$ every hour, "
            f"according to $N(t) = {init} \\cdot {factor}^t$. After how many hours $t$ will there be ${target}$ cells?"
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Substitute $N(t) = {target}$: ${init} \\cdot {factor}^t = {target}$.",
            f"Divide by ${init}$: ${factor}^t = {factor ** hrs} = {factor}^{{{hrs}}}$, so $t = {hrs}$ {hr_lbl}.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Algebraic Quotient of Powers with Variable Exponent", CP)
def h_var_exp_quotient(rng):
    p = rng.choice([2, 3, 5])
    q = rng.choice([2, 3, 5])
    if p == q:
        return None
    pq = p * q
    a = rng.randint(1, 3)
    b = rng.randint(-2, 2)
    c = rng.randint(-2, 2)
    # (pq)^(x+a) / (p^(x+b) * q^(x+c)) = p^(a-b) * q^(a-c)
    ep = a - b
    eq = a - c
    if abs(ep) > 3 or abs(eq) > 3:
        return None
    val = (Fraction(p) ** ep) * (Fraction(q) ** eq)
    ans = m(fmt_frac(val.numerator, val.denominator))
    cands = [val * p, val / p if val != 0 else Fraction(2), val * q, val + 1, val - 1, val * pq, Fraction(1, max(1, val.denominator + 1))]
    wrongs = [m(fmt_frac(k.numerator, k.denominator)) for k in cands if k != val]
    expr = f"\\frac{{{pq}^{{{_lin_exp(1, a)}}}}}{{{p}^{{{_lin_exp(1, b)}}} \\cdot {q}^{{{_lin_exp(1, c)}}}}}"
    return {
        "q": f"Simplify without a calculator: {m(expr)}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Factorise the base ${pq} = {p} \\cdot {q}$: $\\frac{{{p}^{{{_lin_exp(1, a)}}} \\cdot {q}^{{{_lin_exp(1, a)}}}}}{{{p}^{{{_lin_exp(1, b)}}} \\cdot {q}^{{{_lin_exp(1, c)}}}}}$.",
            f"Subtract exponents for each prime base: ${p}^{{{ep}}} \\cdot {q}^{{{eq}}} = {fmt_frac(val.numerator, val.denominator)}$.",
            answer=ans,
        ),
    }


if __name__ == "__main__":
    bank.save()
