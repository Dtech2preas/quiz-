"""Grade 10 Mathematics — Finance and Growth (Paper 1, CAPS Term 3).

DBE scope: simple interest A = P(1 + in), compound interest A = P(1 + i)^n
(finding A, P, or rate i via n-th root), hire purchase agreements, inflation
and population growth, and ZAR foreign exchange conversions.
EXCLUDED: depreciation (straight-line / reducing-balance), nominal vs effective
interest rates, logarithms to find n, and annuities (Fv / Pv).
"""

import math
import os
import sys

cur_dir = os.path.dirname(os.path.abspath(__file__))
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import (  # noqa: E402
    CP, K, PS, RP, Math10Bank, fmt_fixed, fmt_money, fmt_num, m, memo, numeric_wrongs,
)

bank = Math10Bank(
    "paper1_math10_finance.json",
    "MATH10_P1_FIN",
    "Finance and Growth",
    "paper1",
    term=3,
    default_seed=10105,
)


# ===========================================================================
# EASY (300) — Knowledge & Routine Procedures
# ===========================================================================

@bank.archetype("easy", "Simple Interest Final Amount", K)
def e_simple_amount(rng):
    P = rng.randrange(2000, 18000, 500)
    r = rng.randint(5, 14)
    n = rng.randint(2, 8)
    A = round(P * (1 + (r / 100) * n), 2)
    ans = fmt_money(A)
    cands = [
        round(P * ((1 + r / 100) ** n), 2),
        round(P * (r / 100) * n, 2),
        round(A + P * 0.05, 2),
        round(A - P * 0.05, 2),
        round(P * (1 + r * n / 10), 2),
        round(A + 250, 2),
    ]
    wrongs = numeric_wrongs(A, fmt_money, extra=cands, positive_only=True)
    return {
        "q": (
            f"Sipho invests {fmt_money(P, 0)} in a savings account paying ${r}\\%$ p.a. simple interest. "
            f"Calculate the accumulated amount after ${n}$ years, correct to TWO decimal places."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Use the simple interest formula $A = P(1 + in)$ with $P = {P}$, $i = {r / 100:.2f}$, and $n = {n}$.",
            f"Substitute: $A = {P}(1 + {r / 100:.2f} \\times {n}) = {ans}$.",
            answer=ans,
        ),
    }


@bank.archetype("easy", "Simple Interest Earned", K)
def e_simple_interest_only(rng):
    P = rng.randrange(1500, 15000, 500)
    r = rng.randint(4, 12)
    n = rng.randint(2, 7)
    I = round(P * (r / 100) * n, 2)
    ans = fmt_money(I)
    cands = [
        round(P + I, 2),
        round(P * ((1 + r / 100) ** n) - P, 2),
        round(P * (r / 100), 2),
        round(I + 150, 2),
        round(max(50, I - 150), 2),
        round(I * 2, 2),
    ]
    wrongs = numeric_wrongs(I, fmt_money, extra=cands, positive_only=True)
    return {
        "q": (
            f"Calculate the simple interest earned on an investment of {fmt_money(P, 0)} "
            f"at ${r}\\%$ per annum for ${n}$ years, correct to TWO decimal places."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Use $I = P \\cdot i \\cdot n$ with $P = {P}$, $i = {r / 100:.2f}$, and $n = {n}$.",
            f"Calculate $I = {P} \\times {r / 100:.2f} \\times {n} = {ans}$.",
            answer=ans,
        ),
    }


@bank.archetype("easy", "Compound Interest Final Amount", RP)
def e_compound_amount(rng):
    P = rng.randrange(3000, 20000, 500)
    r = rng.randint(5, 13)
    n = rng.randint(2, 7)
    A = round(P * ((1 + r / 100) ** n), 2)
    ans = fmt_money(A)
    cands = [
        round(P * (1 + (r / 100) * n), 2),
        round(A - P, 2),
        round(P * ((1 + r / 100) ** (n - 1)), 2),
        round(P * ((1 + r / 100) ** (n + 1)), 2),
        round(A + 300, 2),
        round(max(100, A - 300), 2),
    ]
    wrongs = numeric_wrongs(A, fmt_money, extra=cands, positive_only=True)
    return {
        "q": (
            f"Thabo invests {fmt_money(P, 0)} at ${r}\\%$ p.a. compound interest for ${n}$ years. "
            f"Calculate the final amount, correct to TWO decimal places."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Use the compound growth formula $A = P(1 + i)^n$ with $P = {P}$, $i = {r / 100:.2f}$, and $n = {n}$.",
            f"Evaluate $A = {P}(1 + {r / 100:.2f})^{{{n}}} = {ans}$.",
            answer=ans,
        ),
    }


@bank.archetype("easy", "ZAR Foreign Exchange Conversion", K)
def e_forex_convert(rng):
    curr, rate = rng.choice([("USD", 18.45), ("EUR", 19.90), ("GBP", 23.25), ("USD", 17.80), ("EUR", 20.40)])
    amt_foreign = rng.randrange(50, 950, 25)
    zar = round(amt_foreign * rate, 2)
    if rng.choice([True, False]):
        ans = fmt_money(zar)
        wrongs = numeric_wrongs(zar, fmt_money, extra=[round(amt_foreign / rate, 2), round(zar + 100, 2), round(zar - 100, 2)], positive_only=True)
        return {
            "q": (
                f"If the exchange rate is $1\\text{{ {curr}}} = \\text{{R}}{rate:.2f}$, "
                f"convert ${amt_foreign}\\text{{ {curr}}}$ into South African Rand, correct to TWO decimal places."
            ),
            "a": ans,
            "wrongs": wrongs,
            "memo": memo(
                f"Multiply the foreign amount by the Rand exchange rate: ${amt_foreign} \\times {rate:.2f}$.",
                f"This gives {ans}.",
                answer=ans,
            ),
        }
    zar_in = rng.randrange(2000, 25000, 500)
    f_val = round(zar_in / rate, 2)
    ans = f"{curr} {fmt_fixed(f_val, 2)}"
    wrongs = numeric_wrongs(f_val, lambda v: f"{curr} {fmt_fixed(v, 2)}", extra=[round(zar_in * rate, 2)], positive_only=True)
    return {
        "q": (
            f"If the exchange rate is $1\\text{{ {curr}}} = \\text{{R}}{rate:.2f}$, "
            f"convert {fmt_money(zar_in, 0)} into {curr}, correct to TWO decimal places."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Divide the Rand amount by the exchange rate: $\\frac{{{zar_in}}}{{{rate:.2f}}}$.",
            f"Round to two decimal places: {ans}.",
            answer=ans,
        ),
    }


# ===========================================================================
# MEDIUM (500) — Routine & Complex Procedures
# ===========================================================================

@bank.archetype("medium", "Hire Purchase Monthly Instalment", RP)
def m_hire_purchase(rng):
    cash = rng.randrange(6000, 24000, 500)
    dep_pct = rng.choice([10, 15, 20, 25])
    r = rng.randint(10, 18)
    years = rng.choice([2, 3, 4])
    deposit = cash * dep_pct / 100
    balance = cash - deposit
    A = balance * (1 + (r / 100) * years)
    months = years * 12
    inst = round(A / months, 2)
    ans = fmt_money(inst)
    cands = [
        round(cash * (1 + (r / 100) * years) / months, 2),
        round((deposit + A) / months, 2),
        round(balance / months, 2),
        round(inst + 45, 2),
        round(max(20, inst - 45), 2),
        round(A / years, 2),
    ]
    wrongs = numeric_wrongs(inst, fmt_money, extra=cands, positive_only=True)
    return {
        "q": (
            f"A laptop with a cash price of {fmt_money(cash, 0)} is bought on hire purchase. "
            f"A ${dep_pct}\\%$ deposit is paid and the remaining balance is financed over ${years}$ years "
            f"at ${r}\\%$ p.a. simple interest. Calculate the monthly instalment, correct to TWO decimal places."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Calculate deposit: ${dep_pct}\\% \\times {cash} = {fmt_money(deposit)}$, leaving balance $P = {fmt_money(balance)}$.",
            f"Apply simple interest over ${years}$ years: $A = {balance:.0f}(1 + {r / 100:.2f} \\times {years}) = {fmt_money(A)}$.",
            f"Divide by ${months}$ months: $\\frac{{{A:.2f}}}{{{months}}} = {ans}$.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "Find Principal P Under Compound Interest", RP)
def m_compound_principal(rng):
    A = rng.randrange(12000, 45000, 1000)
    r = rng.randint(6, 12)
    n = rng.randint(3, 7)
    P = round(A / ((1 + r / 100) ** n), 2)
    ans = fmt_money(P)
    cands = [
        round(A / (1 + (r / 100) * n), 2),
        round(A * ((1 + r / 100) ** n), 2),
        round(P + 500, 2),
        round(max(500, P - 500), 2),
        round(A / ((1 + r / 100) ** (n - 1)), 2),
    ]
    wrongs = numeric_wrongs(P, fmt_money, extra=cands, positive_only=True)
    return {
        "q": (
            f"Nomsa wants to have {fmt_money(A, 0)} in her account after ${n}$ years. "
            f"How much must she invest now at ${r}\\%$ p.a. compound interest, correct to TWO decimal places?"
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Use $A = P(1 + i)^n$ with $A = {A}$, $i = {r / 100:.2f}$, and $n = {n}$.",
            f"Solve for $P$: $P = \\frac{{{A}}}{{(1 + {r / 100:.2f})^{{{n}}}}} = {ans}$.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "Inflation & Cost-of-Living Growth", RP)
def m_inflation(rng):
    P = rng.randrange(25, 180, 5)
    r = rng.choice([5, 6, 7, 8, 9])
    n = rng.randint(3, 8)
    A = round(P * ((1 + r / 100) ** n), 2)
    ans = fmt_money(A)
    cands = [
        round(P * (1 + (r / 100) * n), 2),
        round(P * ((1 + r / 100) ** (n - 1)), 2),
        round(A + 5, 2),
        round(max(5, A - 5), 2),
        round(A - P, 2),
    ]
    wrongs = numeric_wrongs(A, fmt_money, extra=cands, positive_only=True)
    return {
        "q": (
            f"A loaf of bread and milk combo currently costs {fmt_money(P, 0)}. "
            f"If the average inflation rate is ${r}\\%$ p.a., what will it cost in ${n}$ years' time, "
            f"correct to TWO decimal places?"
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Inflation follows compound growth $A = P(1 + i)^n$ with $P = {P}$, $i = {r / 100:.2f}$, and $n = {n}$.",
            f"Calculate $A = {P}(1 + {r / 100:.2f})^{{{n}}} = {ans}$.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "Population Growth", CP)
def m_population(rng):
    P = rng.randrange(40000, 200000, 10000)
    r = rng.choice([2, 3, 4, 5])
    n = rng.randint(3, 7)
    A = round(P * ((1 + r / 100) ** n))
    ans = f"{A:,}".replace(",", " ")
    cands = [
        round(P * (1 + (r / 100) * n)),
        round(P * ((1 + r / 100) ** (n - 1))),
        A + 1000,
        max(1000, A - 1000),
        A - P,
    ]
    wrongs = numeric_wrongs(A, lambda v: f"{int(round(v)):,}".replace(",", " "), extra=cands, positive_only=True, integer=True)
    P_str = f"{P:,}".replace(",", " ")
    return {
        "q": (
            f"A town has a population of ${P_str}$ people. If the population grows at ${r}\\%$ p.a. compounded annually, "
            f"estimate the population after ${n}$ years to the nearest whole number."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Use $A = P(1 + i)^n$ with $P = {P}$, $i = {r / 100:.2f}$, and $n = {n}$.",
            f"Compute $A = {P}(1 + {r / 100:.2f})^{{{n}}} \\approx {ans}$.",
            answer=ans,
        ),
    }


# ===========================================================================
# HARD (200) — Complex Procedures & Problem-Solving
# ===========================================================================

@bank.archetype("hard", "Solve for Compound Interest Rate r", CP)
def h_find_compound_rate(rng):
    P = rng.randrange(4000, 15000, 1000)
    n = rng.randint(3, 6)
    r_true = rng.randint(5, 14) + rng.choice([0.0, 0.5])
    A = round(P * ((1 + r_true / 100) ** n), 2)
    r_calc = round((((A / P) ** (1 / n)) - 1) * 100, 2)
    ans = f"{fmt_fixed(r_calc, 2)}%"
    simple_r = round(((A / P - 1) / n) * 100, 2)
    cands = [simple_r, r_calc + 1.0, max(0.5, r_calc - 1.0), r_calc + 2.0, r_calc * 2, round(r_calc / 2, 2)]
    wrongs = numeric_wrongs(r_calc, lambda v: f"{fmt_fixed(v, 2)}%", extra=cands, positive_only=True)
    return {
        "q": (
            f"An investment of {fmt_money(P, 0)} grows to {fmt_money(A)} in ${n}$ years with annual compound interest. "
            f"Calculate the annual interest rate $r$, correct to TWO decimal places."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Substitute into $A = P(1 + i)^n$: ${A:.2f} = {P}(1 + i)^{{{n}}}$.",
            f"Take the ${n}$th root: $1 + i = \\left(\\frac{{{A:.2f}}}{{{P}}}\\right)^{{\\frac{{1}}{{{n}}}}} \\implies i = {r_calc / 100:.4f}$.",
            f"Multiply by $100$ to get $r = {ans}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Compare Simple vs Compound Interest", CP)
def h_compare_simple_compound(rng):
    P = rng.randrange(5000, 25000, 1000)
    r = rng.randint(6, 12)
    n = rng.randint(3, 6)
    A_s = P * (1 + (r / 100) * n)
    A_c = P * ((1 + r / 100) ** n)
    diff = round(A_c - A_s, 2)
    ans = fmt_money(diff)
    wrongs = numeric_wrongs(diff, fmt_money, extra=[round(A_c, 2), round(A_s, 2), round(diff + 100, 2), round(max(10, diff - 100), 2)], positive_only=True)
    return {
        "q": (
            f"How much more interest does {fmt_money(P, 0)} earn over ${n}$ years at ${r}\\%$ p.a. compound interest "
            f"compared to ${r}\\%$ p.a. simple interest? Give your answer correct to TWO decimal places."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Compound amount: $A_c = {P}(1 + {r / 100:.2f})^{{{n}}} = {fmt_money(A_c)}$.",
            f"Simple amount: $A_s = {P}(1 + {r / 100:.2f} \\times {n}) = {fmt_money(A_s)}$.",
            f"Difference: ${fmt_money(A_c)} - {fmt_money(A_s)} = {ans}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Two-Stage Interest Rate Change", PS)
def h_two_stage_compound(rng):
    P = rng.randrange(5000, 18000, 1000)
    r1 = rng.randint(5, 9)
    r2 = rng.randint(r1 + 1, 13)
    n1 = rng.randint(2, 4)
    n2 = rng.randint(2, 4)
    A1 = P * ((1 + r1 / 100) ** n1)
    A2 = round(A1 * ((1 + r2 / 100) ** n2), 2)
    ans = fmt_money(A2)
    cands = [
        round(P * ((1 + r1 / 100) ** (n1 + n2)), 2),
        round(P * ((1 + r2 / 100) ** (n1 + n2)), 2),
        round(P * (1 + (r1 / 100) * n1 + (r2 / 100) * n2), 2),
        round(A2 + 400, 2),
        round(max(500, A2 - 400), 2),
    ]
    wrongs = numeric_wrongs(A2, fmt_money, extra=cands, positive_only=True)
    return {
        "q": (
            f"Lindiwe invests {fmt_money(P, 0)} for ${n1 + n2}$ years. For the first ${n1}$ years the rate is ${r1}\\%$ p.a. "
            f"compounded annually, and for the remaining ${n2}$ years it increases to ${r2}\\%$ p.a. compounded annually. "
            f"Calculate the final value, correct to TWO decimal places."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Apply both growth stages sequentially: $A = {P}(1 + {r1 / 100:.2f})^{{{n1}}}(1 + {r2 / 100:.2f})^{{{n2}}}$.",
            f"Evaluate: $A = {A1:.2f}(1 + {r2 / 100:.2f})^{{{n2}}} = {ans}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Hire Purchase Total Cost & Effective Interest Paid", PS)
def h_hp_total_interest(rng):
    cash = rng.randrange(8000, 26000, 500)
    dep_pct = rng.choice([10, 15, 20])
    r = rng.randint(11, 18)
    years = rng.choice([2, 3, 4])
    deposit = cash * dep_pct / 100
    balance = cash - deposit
    interest = round(balance * (r / 100) * years, 2)
    ans = fmt_money(interest)
    cands = [
        round(cash * (r / 100) * years, 2),
        round(deposit + balance + interest, 2),
        round(balance + interest, 2),
        round(interest + 250, 2),
        round(max(100, interest - 250), 2),
    ]
    wrongs = numeric_wrongs(interest, fmt_money, extra=cands, positive_only=True)
    return {
        "q": (
            f"A fridge priced at {fmt_money(cash, 0)} is bought on hire purchase with a ${dep_pct}\\%$ cash deposit "
            f"and the balance paid over ${years}$ years at ${r}\\%$ p.a. simple interest. "
            f"How much total interest is paid over the ${years}$ years, correct to TWO decimal places?"
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Deposit $= {dep_pct}\\% \\times {cash} = {fmt_money(deposit)}$, so financed balance $P = {fmt_money(balance)}$.",
            f"Simple interest on the balance: $I = P \\cdot i \\cdot n = {balance:.0f} \\times {r / 100:.2f} \\times {years} = {ans}$.",
            answer=ans,
        ),
    }


if __name__ == "__main__":
    bank.save()
