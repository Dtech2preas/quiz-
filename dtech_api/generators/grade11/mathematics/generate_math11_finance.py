import math
import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math11_common import Math11BankBuilder


def _money_wrongs(val):
    return [
        f"R{val * 1.12:,.2f}",
        f"R{val * 0.88:,.2f}",
        f"R{val * 1.25:,.2f}",
        f"R{val * 0.75:,.2f}",
        f"R{val + 500:,.2f}",
        f"R{max(100, val - 500):,.2f}",
        f"R{val * 1.5:,.2f}",
    ]


def generate_math11_finance():
    random.seed(11104)
    b = Math11BankBuilder(
        "paper1_math11_finance.json",
        "MATH11_P1_FIN",
        "Finance, Growth and Decay",
        "paper1",
    )

    principals = [4000, 5000, 8000, 10000, 12000, 15000, 20000, 25000, 30000, 50000]
    rates = [6, 7, 8, 9, 10, 11, 12, 14, 15]
    years = [2, 3, 4, 5, 6, 7]

    # ==========================================================
    # 1. EASY (300): Simple Interest, Compound Interest, Simple Decay
    # ==========================================================
    easy_si = 0
    for P in principals:
        for r in rates:
            for n in [2, 3, 4, 5]:
                if easy_si >= 120 or b.done("easy"):
                    break
                A_si = round(P * (1 + (r / 100) * n), 2)
                q = f"R{P:,} is invested for {n} years at {r}% p.a. simple interest. Calculate the final amount."
                if b.add_q("easy", "Simple Interest", q, f"R{A_si:,.2f}", _money_wrongs(A_si),
                           f"$A = P(1 + in) = {P}(1 + {r/100} \\times {n}) = \\text{{R}}{A_si:,.2f}$."):
                    easy_si += 1

    for P in principals:
        for r in rates:
            for n in years:
                if b.done("easy"):
                    break
                A_ci = round(P * ((1 + r / 100) ** n), 2)
                q = f"R{P:,} is invested for {n} years at {r}% p.a. compounded annually. Calculate the accumulated amount."
                b.add_q("easy", "Compound Interest", q, f"R{A_ci:,.2f}", _money_wrongs(A_ci),
                        f"$A = P(1 + i)^n = {P}(1 + {r/100})^{{{n}}} = \\text{{R}}{A_ci:,.2f}$.")

    # ==========================================================
    # 2. MEDIUM (500): Reducing-Balance & Straight-Line Depreciation, Compounding Frequencies, Solving for P
    # ==========================================================
    # 2a. Reducing balance depreciation (130)
    med_dep = 0
    for P in [20000, 40000, 60000, 80000, 120000, 150000, 200000]:
        for r in [8, 10, 12, 15, 18, 20]:
            for n in [2, 3, 4, 5, 6]:
                if med_dep >= 130 or b.done("medium"):
                    break
                A = round(P * ((1 - r / 100) ** n), 2)
                q = f"Equipment worth R{P:,} depreciates at {r}% p.a. on the reducing-balance method. What is its book value after {n} years?"
                if b.add_q("medium", "Reducing-Balance Depreciation", q, f"R{A:,.2f}", _money_wrongs(A),
                           f"$A = P(1 - i)^n = {P}(1 - {r/100})^{{{n}}} = \\text{{R}}{A:,.2f}$."):
                    med_dep += 1

    # 2b. Straight-line depreciation (120)
    med_sl = 0
    for P in [25000, 45000, 75000, 100000, 140000, 180000]:
        for r in [8, 10, 12, 15]:
            for n in [2, 3, 4, 5]:
                if med_sl >= 120 or b.done("medium"):
                    break
                A = round(P * (1 - (r / 100) * n), 2)
                if A <= 0:
                    continue
                q = f"A machine costing R{P:,} depreciates at {r}% p.a. on the straight-line method. Calculate its value after {n} years."
                if b.add_q("medium", "Straight-Line Depreciation", q, f"R{A:,.2f}", _money_wrongs(A),
                           f"$A = P(1 - in) = {P}(1 - {r/100} \\times {n}) = \\text{{R}}{A:,.2f}$."):
                    med_sl += 1

    # 2c. Compounded monthly / quarterly / half-yearly (130)
    med_freq = 0
    for P in principals:
        for r in [6, 8, 9, 10, 12]:
            for n in [2, 3, 4, 5]:
                for fname, m in [("monthly", 12), ("quarterly", 4), ("half-yearly", 2)]:
                    if med_freq >= 130 or b.done("medium"):
                        break
                    A = round(P * ((1 + (r / 100) / m) ** (n * m)), 2)
                    q = f"R{P:,} is invested for {n} years at {r}% p.a. compounded {fname}. Calculate the final balance."
                    if b.add_q("medium", "Compounding Periods", q, f"R{A:,.2f}", _money_wrongs(A),
                               f"$A = {P}\\left(1 + \\frac{{{r/100}}}{{{m}}}\\right)^{{{n*m}}} = \\text{{R}}{A:,.2f}$."):
                        med_freq += 1

    # 2d. Solving for initial principal P given A, r, n (remaining medium)
    for A_target in [25000, 40000, 60000, 80000, 100000, 150000]:
        for r in [7, 8, 9, 10, 12]:
            for n in [3, 4, 5, 6]:
                for fname, m in [("monthly", 12), ("annually", 1)]:
                    if b.done("medium"):
                        break
                    P_ans = round(A_target / ((1 + (r / 100) / m) ** (n * m)), 2)
                    q = f"How much must be invested now at {r}% p.a. compounded {fname} to accumulate to R{A_target:,} after {n} years?"
                    b.add_q("medium", "Present Value Lump Sum", q, f"R{P_ans:,.2f}", _money_wrongs(P_ans),
                            f"$P = \\frac{{{A_target}}}{{\\left(1 + \\frac{{{r/100}}}{{{m}}}\\right)^{{{n*m}}}}} = \\text{{R}}{P_ans:,.2f}$.")

    # ==========================================================
    # 3. HARD (200): Nominal vs Effective Rates, Unknown Rate r, Multi-Stage Timelines
    # ==========================================================
    # 3a. Nominal -> Effective annual rate (70)
    hard_eff = 0
    for r in [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18]:
        for fname, m in [("monthly", 12), ("quarterly", 4), ("half-yearly", 2), ("daily", 365)]:
            for ctx in ["investment", "savings account", "fixed deposit", "loan"]:
                if hard_eff >= 70 or b.done("hard"):
                    break
                i_eff = (((1 + (r / 100) / m) ** m) - 1) * 100
                corr = f"{i_eff:.2f}%"
                wrongs = [f"{round(i_eff + o, 2):.2f}%" for o in [-1.2, -0.6, -0.25, 0.25, 0.6, 1.1, 1.8] if round(i_eff + o, 2) > 0]
                q = f"Calculate the effective annual interest rate for a {ctx} offering {r}% p.a. compounded {fname}."
                if b.add_q("hard", "Nominal and Effective Rates", q, corr, wrongs,
                           f"$1 + i_{{\\text{{eff}}}} = \\left(1 + \\frac{{{r/100}}}{{{m}}}\\right)^{{{m}}} \\Rightarrow i_{{\\text{{eff}}}} = {i_eff:.2f}\\%$."):
                    hard_eff += 1

    # 3b. Multi-stage timelines: interest rate change + additional deposit or withdrawal (70)
    hard_time = 0
    for P in [15000, 20000, 30000, 50000]:
        for r1 in [8, 9, 10]:
            for r2 in [11, 12, 14]:
                for dep in [5000, 8000, 10000]:
                    if hard_time >= 70 or b.done("hard"):
                        break
                    # 2 years at r1% monthly, then deposit `dep`, then 3 years at r2% quarterly
                    b1 = P * ((1 + (r1 / 100) / 12) ** 24)
                    b2 = (b1 + dep) * ((1 + (r2 / 100) / 4) ** 12)
                    ans = round(b2, 2)
                    q = (f"Thabo invests R{P:,} in an account paying {r1}% p.a. compounded monthly for the first 2 years. "
                         f"At the end of year 2, he deposits a further R{dep:,} and the interest rate changes to {r2}% p.a. compounded quarterly for the next 3 years. "
                         f"Calculate the total amount in the account at the end of 5 years.")
                    if b.add_q("hard", "Timelines and Rate Changes", q, f"R{ans:,.2f}", _money_wrongs(ans),
                               f"After 2 years: $A_2 = {P}(1 + \\frac{{{r1/100}}}{{12}})^{{24}} \\approx \\text{{R}}{b1:,.2f}$. Adding R{dep:,} and compounding 3 yrs quarterly at {r2}% gives $\\text{{R}}{ans:,.2f}$."):
                        hard_time += 1

    # 3c. Find annual depreciation rate r given P, A, n (remaining hard)
    for P in [20000, 30000, 50000, 80000, 100000]:
        for r_true in [8, 10, 12, 15, 18, 20]:
            for n in [3, 4, 5, 6]:
                if b.done("hard"):
                    break
                A = round(P * ((1 - r_true / 100) ** n), 2)
                q = f"A vehicle purchased for R{P:,} depreciates on a reducing-balance basis to R{A:,.2f} after {n} years. Calculate the annual rate of depreciation."
                corr = f"{r_true:.1f}%"
                wrongs = [f"{r_true + o:.1f}%" for o in [-4.0, -2.5, -1.5, 1.5, 2.5, 4.0, 6.0] if r_true + o > 0]
                b.add_q("hard", "Reducing-Balance Depreciation", q, corr, wrongs,
                        f"$i = 1 - \\left(\\frac{{{A}}}{{{P}}}\\right)^{{1/{n}}} \\approx {r_true:.1f}\\%$.")

    b.save()


if __name__ == "__main__":
    generate_math11_finance()
