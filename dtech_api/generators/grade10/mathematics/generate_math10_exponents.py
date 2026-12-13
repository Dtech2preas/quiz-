import os
import random
import sys
from fractions import Fraction

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import Math10BankBuilder, fmt_linear


def _fmt_frac_or_int(fr: Fraction) -> str:
    if fr.denominator == 1:
        return str(fr.numerator)
    if fr.numerator < 0:
        return f"-\\frac{{{abs(fr.numerator)}}}{{{fr.denominator}}}"
    return f"\\frac{{{fr.numerator}}}{{{fr.denominator}}}"


def generate_math10_exponents():
    random.seed(10102)
    b = Math10BankBuilder(
        "paper1_math10_exponents.json",
        "MATH10_P1_EXP",
        "Exponents",
        "paper1",
    )

    # ==========================================================
    # 1. EASY (300): Exponent Laws, Negative Exponents & Simple Equations b^x = b^k
    # ==========================================================
    # 1a. Product & quotient law: x^m * x^n / x^k (110)
    easy_law = 0
    for m in range(2, 9):
        for n in range(1, 8):
            for k in range(1, 7):
                if easy_law >= 110 or b.done("easy"):
                    break
                ans_exp = m + n - k
                if ans_exp <= 1:
                    continue
                q = f"Simplify using exponent laws ($x \\neq 0$): $\\frac{{x^{{{m}}} \\cdot x^{{{n}}}}}{{x^{{{k}}}}}$."
                corr = f"$x^{{{ans_exp}}}$"
                wrongs = [f"$x^{{{o}}}$" for o in [m * n - k, m + n + k, m - n + k, ans_exp + 1, ans_exp - 1, abs(m - n) + k, ans_exp + 2] if o != ans_exp and o > 0]
                if b.add_q("easy", "Laws of Exponents", q, corr, wrongs,
                           f"Apply $x^a \\cdot x^b = x^{{a+b}}$ and $\\frac{{x^p}}{{x^q}} = x^{{p-q}}$: $x^{{{m} + {n} - {k}}} = x^{{{ans_exp}}}$."):
                    easy_law += 1

    # 1b. Zero and negative integer powers: c * a^(-n) or (p/q)^(-n) (100)
    easy_neg = 0
    for base in [2, 3, 4, 5, 6]:
        for exp in [1, 2, 3]:
            for mult in [1, 2, 3, 4, 5, 6]:
                if easy_neg >= 100 or b.done("easy"):
                    break
                if base ** exp > 250:
                    continue
                fr = Fraction(mult, base ** exp)
                q = f"Evaluate and simplify without negative exponents: ${mult} \\cdot {base}^{{-{exp}}}$." if mult > 1 else f"Evaluate as a fraction: ${base}^{{-{exp}}}$."
                corr = f"${_fmt_frac_or_int(fr)}$"
                wrongs = [
                    f"${-fr.numerator * (base ** exp) if fr.denominator == 1 else '-' + _fmt_frac_or_int(fr)}$",
                    f"${mult * (base ** exp)}$",
                    f"${_fmt_frac_or_int(Fraction(mult, base * exp))}$",
                    f"${_fmt_frac_or_int(Fraction(mult, base ** (exp + 1)))}$",
                    f"${_fmt_frac_or_int(Fraction(mult + 1, base ** exp))}$",
                    f"${-mult * base * exp}$",
                    f"$0$",
                ]
                if b.add_q("easy", "Negative and Zero Exponents", q, corr, wrongs,
                           f"${base}^{{-{exp}}} = \\frac{{1}}{{{base ** exp}}}$, so the value is ${_fmt_frac_or_int(fr)}$."):
                    easy_neg += 1

    # 1c. Simple exponential equations: b^(ax + c) = b^k (remaining easy -> 300)
    for base in [2, 3, 5]:
        for a in [1, 2, 3]:
            for sol in range(-4, 6):
                for c in range(-5, 6):
                    if b.done("easy"):
                        break
                    rhs_exp = a * sol + c
                    if rhs_exp < 1 or rhs_exp > 5 or (base == 5 and rhs_exp > 3):
                        continue
                    rhs_val = base ** rhs_exp
                    lhs_exp = fmt_linear(a, c)
                    q = f"Solve for $x$: ${base}^{{{lhs_exp}}} = {rhs_val}$."
                    corr = f"$x = {sol}$"
                    wrongs = [f"$x = {sol + o}$" for o in [-3, -2, -1, 1, 2, 3, 4] if sol + o != sol]
                    b.add_q("easy", "Exponential Equations", q, corr, wrongs,
                            f"Write ${rhs_val} = {base}^{{{rhs_exp}}}$, equate exponents: ${lhs_exp} = {rhs_exp} \\Rightarrow x = {sol}$.")

    # ==========================================================
    # 2. MEDIUM (500): Prime-Base Simplification, Power-of-Power with Variables, Exponential Equations
    # ==========================================================
    # 2a. Numerical prime-base simplification: (p^a * q^b) / (pq)^c with p, q primes (180)
    med_prime = 0
    for p, q_p in [(2, 3), (2, 5), (3, 5)]:
        for x_exp in range(1, 6):
            for c1 in range(1, 4):
                for c2 in range(1, 4):
                    if med_prime >= 180 or b.done("medium"):
                        break
                    # Evaluate (p^(x+c1) * q^(x+c2)) / ((p*q)^x) = p^c1 * q^c2
                    val = (p ** c1) * (q_p ** c2)
                    pq = p * q_p
                    q = f"Simplify without a calculator: $\\frac{{{p}^{{x + {c1}}} \\cdot {q_p}^{{x + {c2}}}}}{{{pq}^x}}$."
                    corr = f"${val}$"
                    wrongs = [
                        f"${(p ** c2) * (q_p ** c1)}$",
                        f"${val * p}$",
                        f"${val * q_p}$",
                        f"${p * c1 + q_p * c2}$",
                        f"${pq ** (c1 + c2)}$",
                        f"${val + pq}$",
                        f"${max(1, val - p)}$",
                    ]
                    if b.add_q("medium", "Prime-Base Simplification", q, corr, wrongs,
                               f"Write ${pq}^x = {p}^x \\cdot {q_p}^x$. Cancelling ${p}^x$ and ${q_p}^x$ leaves ${p}^{{{c1}}} \\cdot {q_p}^{{{c2}}} = {val}$."):
                        med_prime += 1

    # 2b. Algebraic power-of-a-power & quotient simplification (160)
    med_alg = 0
    for m in range(2, 6):
        for n in range(2, 6):
            for p_e in range(1, 5):
                for k_e in range(1, 4):
                    if med_alg >= 160 or b.done("medium"):
                        break
                    # (a^m * b^n)^k_e / (a^p_e * b^m)
                    net_a = m * k_e - p_e
                    net_b = n * k_e - m
                    if net_a <= 0 or net_b <= 0:
                        continue
                    q = f"Simplify: $\\frac{{(a^{{{m}}} b^{{{n}}})^{{{k_e}}}}}{{a^{{{p_e}}} b^{{{m}}}}}$."
                    corr = f"$a^{{{net_a}}}b^{{{net_b}}}$"
                    wrongs = [
                        f"$a^{{{m + k_e - p_e}}}b^{{{n + k_e - m}}}$",
                        f"$a^{{{net_a + p_e}}}b^{{{net_b}}}$",
                        f"$a^{{{net_b}}}b^{{{net_a}}}$" if net_a != net_b else f"$a^{{{net_a + 1}}}b^{{{net_b + 1}}}$",
                        f"$a^{{{net_a + 1}}}b^{{{net_b}}}$",
                        f"$a^{{{net_a}}}b^{{{net_b + 1}}}$",
                        f"$a^{{{m * k_e + p_e}}}b^{{{n * k_e + m}}}$",
                        f"$a^{{{net_a - 1 if net_a > 1 else net_a + 2}}}b^{{{net_b}}}$",
                    ]
                    if b.add_q("medium", "Laws of Exponents", q, corr, wrongs,
                               f"Numerator becomes $a^{{{m * k_e}}}b^{{{n * k_e}}}$. Subtracting denominator exponents gives $a^{{{net_a}}}b^{{{net_b}}}$."):
                        med_alg += 1

    # 2c. Exponential equations requiring prime-base rewrite & fractional answer: c_b^(ax+d) = target^k (remaining medium -> 500)
    for base, pow_lhs, pow_rhs in [(2, 2, 3), (2, 3, 2), (3, 2, 1), (2, 1, 3), (5, 2, 1), (3, 1, 2)]:
        b_lhs = base ** pow_lhs
        b_rhs = base ** pow_rhs
        for a in [1, 2, 3]:
            for d in range(-4, 5):
                for k_rhs in [-2, -1, 1, 2, 3]:
                    if b.done("medium"):
                        break
                    # pow_lhs * (a*x + d) = pow_rhs * k_rhs
                    sol = Fraction(pow_rhs * k_rhs - pow_lhs * d, pow_lhs * a)
                    rhs_str = f"\\frac{{1}}{{{b_rhs ** abs(k_rhs)}}}" if k_rhs < 0 else str(b_rhs ** k_rhs)
                    lhs_exp = fmt_linear(a, d)
                    q = f"Solve for $x$: ${b_lhs}^{{{lhs_exp}}} = {rhs_str}$."
                    corr = f"$x = {_fmt_frac_or_int(sol)}$"
                    w_cands = [sol + o for o in [-2, -1, Fraction(1, 2), Fraction(-1, 2), 1, 2, 3]] + [-sol]
                    wrongs = [f"$x = {_fmt_frac_or_int(w)}$" for w in w_cands if w != sol]
                    b.add_q("medium", "Exponential Equations", q, corr, wrongs,
                            f"Express both sides with base ${base}$: ${base}^{{{pow_lhs}({lhs_exp})}} = {base}^{{{pow_rhs * k_rhs}}} \\Rightarrow x = {_fmt_frac_or_int(sol)}$.")

    # ==========================================================
    # 3. HARD (200): Factorising Common Exponential Powers & Multi-term Exponential Equations
    # ==========================================================
    # 3a. Factorising common power in sums: (b^(x+r) +- c*b^(x+s)) / (b^(x+t) +- b^x) (110)
    hard_fac = 0
    for base in [2, 3, 5]:
        for r in [1, 2, 3]:
            for s in [0, 1, 2]:
                for t in [1, 2]:
                    for c_coef in [1, 2, 3]:
                        if hard_fac >= 110 or b.done("hard"):
                            break
                        if r == s:
                            continue
                        num = (base ** r) + c_coef * (base ** s)
                        den = (base ** t) + 1
                        val = Fraction(num, den)
                        if val.denominator == 1 and val.numerator > 1:
                            c_str = "" if c_coef == 1 else f"{c_coef} \\cdot "
                            s_str = "x" if s == 0 else f"x + {s}"
                            q = (
                                f"Simplify completely without a calculator: "
                                f"$\\frac{{{base}^{{x + {r}}} + {c_str}{base}^{{{s_str}}}}}{{{base}^{{x + {t}}} + {base}^x}}$."
                            )
                            corr = f"${val.numerator}$"
                            wrongs = [
                                f"${val.numerator + 1}$",
                                f"${max(1, val.numerator - 1)}$",
                                f"${val.numerator * base}$",
                                f"${num}$",
                                f"${base}^{{{r + s - t}}}$",
                                f"${val.numerator + base}$",
                                f"$\\frac{{{num}}}{{{den + 1}}}$",
                            ]
                            if b.add_q("hard", "Factorising Exponentials", q, corr, wrongs,
                                       f"Factor out ${base}^x$ from numerator and denominator: $\\frac{{{base}^x({base}^{{{r}}} + {c_coef * (base ** s)})}}{{{base}^x({base}^{{{t}}} + 1)}} = \\frac{{{num}}}{{{den}}} = {val.numerator}$."):
                                hard_fac += 1

    # 3b. Exponential equations via factorisation: b^(x+r) + k*b^x = RHS (remaining hard -> 200)
    for base in [2, 3, 5, 7]:
        for r in [1, 2, 3]:
            for k_c in [1, -1, 2, 3]:
                for x_sol in range(-2, 5):
                    if b.done("hard"):
                        break
                    coef_sum = (base ** r) + k_c
                    if coef_sum <= 1:
                        continue
                    if x_sol >= 0:
                        rhs_val = coef_sum * (base ** x_sol)
                        rhs_tex = str(rhs_val)
                    else:
                        fr = Fraction(coef_sum, base ** abs(x_sol))
                        if fr.denominator == 1:
                            rhs_tex = str(fr.numerator)
                        else:
                            rhs_tex = f"\\frac{{{fr.numerator}}}{{{fr.denominator}}}"
                    op = "+" if k_c > 0 else "-"
                    k_lead = "" if abs(k_c) == 1 else f"{abs(k_c)} \\cdot "
                    q = f"Solve for $x$: ${base}^{{x + {r}}} {op} {k_lead}{base}^x = {rhs_tex}$."
                    corr = f"$x = {x_sol}$"
                    wrongs = [f"$x = {x_sol + o}$" for o in [-3, -2, -1, 1, 2, 3, 4] if x_sol + o != x_sol]
                    b.add_q("hard", "Exponential Equations", q, corr, wrongs,
                            f"Factor out ${base}^x$: ${base}^x({base}^{{{r}}} {op} {abs(k_c)}) = {rhs_tex} \\Rightarrow {coef_sum} \\cdot {base}^x = {rhs_tex} \\Rightarrow {base}^x = {base}^{{{x_sol}}} \\Rightarrow x = {x_sol}$.")

    b.save()


if __name__ == "__main__":
    generate_math10_exponents()
