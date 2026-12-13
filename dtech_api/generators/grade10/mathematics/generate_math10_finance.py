import math
import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import Math10BankBuilder, fmt_num


def generate_math10_finance():
    random.seed(10106)
    b = Math10BankBuilder(
        "paper1_math10_finance.json",
        "MATH10_P1_FIN",
        "Finance and Growth",
        "paper1",
    )

    # ==========================================================
    # 1. EASY (300): Simple Interest A = P(1 + in), Basic Forex ZAR Conversions
    # ==========================================================
    # 1a. Simple interest final amount (150)
    easy_si = 0
    for P in [2000, 3500, 5000, 7500, 10000, 12000, 15000, 20000]:
        for rate_pct in [6, 7, 8, 9, 10, 12]:
            for n in [2, 3, 4, 5, 6]:
                if easy_si >= 150 or b.done("easy"):
                    break
                r = rate_pct / 100.0
                A = round(P * (1 + r * n), 2)
                q = (
                    f"Calculate the final value of R{P} invested for {n} years at {rate_pct}% p.a. simple interest."
                )
                corr = f"R{fmt_num(A)}"
                comp_a = round(P * ((1 + r) ** n), 2)
                interest_only = round(P * r * n, 2)
                wrongs = [
                    f"R{fmt_num(comp_a)}",
                    f"R{fmt_num(interest_only)}",
                    f"R{fmt_num(A + P * r)}",
                    f"R{fmt_num(A - P * r)}",
                    f"R{fmt_num(P * (1 + rate_pct * n / 1000.0))}",
                    f"R{fmt_num(A + 500)}",
                ]
                if b.add_q("easy", "Simple Interest", q, corr, wrongs,
                           f"$A = P(1 + in) = {P}(1 + {r} \\times {n}) = {corr}$."):
                    easy_si += 1

    # 1b. South African Foreign Exchange conversions ZAR <-> USD/EUR/GBP (remaining easy -> 300)
    currencies = [
        ("USD", "US dollars", "$", [17.8, 18.2, 18.5, 19.0]),
        ("EUR", "euros", "EUR ", [19.4, 19.8, 20.2, 20.5]),
        ("GBP", "British pounds", "GBP ", [22.8, 23.2, 23.6, 24.0]),
        ("AUD", "Australian dollars", "A$", [11.6, 12.0, 12.4, 12.8]),
    ]
    for code, name_p, sym, rates in currencies:
        for rate in rates:
            for foreign_amt in [80, 120, 250, 400, 550, 750, 1000, 1500, 2200, 3500]:
                if b.done("easy"):
                    break
                zar = round(foreign_amt * rate, 2)
                q = (
                    f"If $1\\text{{ {code}}} = \\text{{R}}{fmt_num(rate)}$, convert ${foreign_amt}\\text{{ {code}}}$ into South African rand."
                )
                corr = f"R{fmt_num(zar)}"
                div_v = round(foreign_amt / rate, 2)
                wrongs = [
                    f"R{fmt_num(div_v)}",
                    f"R{fmt_num(zar * 1.1)}",
                    f"R{fmt_num(zar * 0.9)}",
                    f"R{fmt_num(zar + rate * 10)}",
                    f"R{fmt_num(max(10, zar - rate * 10))}",
                    f"R{fmt_num(round(foreign_amt * (rate + 1), 2))}",
                ]
                b.add_q("easy", "Foreign Exchange", q, corr, wrongs,
                        f"Multiply by the exchange rate: ${foreign_amt} \\times {fmt_num(rate)} = {corr}$.")

    # ==========================================================
    # 2. MEDIUM (500): Compound Interest, Inflation/Population Growth, Hire Purchase Instalments
    # ==========================================================
    # 2a. Compound interest A = P(1+i)^n (180)
    med_ci = 0
    for P in [4000, 6000, 8000, 10000, 15000, 25000, 40000]:
        for rate_pct in [6.5, 7, 8, 9, 10, 11, 12]:
            for n in [3, 4, 5, 6, 8]:
                if med_ci >= 180 or b.done("medium"):
                    break
                r = rate_pct / 100.0
                A = round(P * ((1 + r) ** n), 2)
                si_a = round(P * (1 + r * n), 2)
                q = (
                    f"R{P} is invested for {n} years at {fmt_num(rate_pct)}% p.a. compounded annually. "
                    f"Calculate the final amount, rounded to 2 decimal places."
                )
                corr = f"R{fmt_num(A)}"
                wrongs = [
                    f"R{fmt_num(si_a)}",
                    f"R{fmt_num(A - P)}",
                    f"R{fmt_num(round(P * ((1 + r) ** (n - 1)), 2))}",
                    f"R{fmt_num(round(P * ((1 + r) ** (n + 1)), 2))}",
                    f"R{fmt_num(round(A * 1.05, 2))}",
                    f"R{fmt_num(round(A * 0.95, 2))}",
                ]
                if b.add_q("medium", "Compound Interest", q, corr, wrongs,
                           f"$A = P(1 + i)^n = {P}(1 + {r})^{{{n}}} = {corr}$."):
                    med_ci += 1

    # 2b. Hire Purchase monthly instalments (deposit + simple interest) (160)
    med_hp = 0
    for item_n, cash_p in [("laptop", 12000), ("fridge", 16000), ("couch", 18000), ("washing machine", 9000), ("TV", 15000)]:
        for dep_pct in [10, 15, 20]:
            for rate_pct in [12, 14, 15, 18]:
                for years in [2, 3]:
                    if med_hp >= 160 or b.done("medium"):
                        break
                    dep = cash_p * dep_pct / 100.0
                    P_loan = cash_p - dep
                    A_tot = P_loan * (1 + (rate_pct / 100.0) * years)
                    months = years * 12
                    inst = round(A_tot / months, 2)
                    q = (
                        f"A {item_n} costs R{cash_p} cash. Thabo buys it on hire purchase with a {dep_pct}% deposit, "
                        f"paying the balance over {years} years at {rate_pct}% p.a. simple interest. "
                        f"Calculate the monthly instalment (rounded to 2 decimal places)."
                    )
                    corr = f"R{fmt_num(inst)}"
                    no_dep_inst = round(cash_p * (1 + (rate_pct / 100.0) * years) / months, 2)
                    no_int_inst = round(P_loan / months, 2)
                    comp_inst = round(P_loan * ((1 + rate_pct / 100.0) ** years) / months, 2)
                    wrongs = [
                        f"R{fmt_num(no_dep_inst)}",
                        f"R{fmt_num(no_int_inst)}",
                        f"R{fmt_num(comp_inst)}",
                        f"R{fmt_num(round(A_tot / years, 2))}",
                        f"R{fmt_num(round(inst * 1.12, 2))}",
                        f"R{fmt_num(round(inst * 0.88, 2))}",
                    ]
                    if b.add_q("medium", "Hire Purchase", q, corr, wrongs,
                               f"Deposit = R{fmt_num(dep)}, loan $P = \\text{{R}}{fmt_num(P_loan)}$. Total balance $A = {fmt_num(P_loan)}(1 + {rate_pct / 100.0} \\times {years}) = \\text{{R}}{fmt_num(A_tot)}$. Divide by {months} months: {corr}."):
                        med_hp += 1

    # 2c. Inflation and Population Growth (remaining medium -> 500)
    for item_lbl, base_p in [("basket of groceries", 1200), ("school uniform", 2400), ("monthly rent", 6500), ("car tyre set", 5600), ("textbook bundle", 3200), ("laptop repair plan", 4100), ("solar inverter", 18500)]:
        for inf_pct in [4, 5, 5.5, 6, 7, 8]:
            for yrs in [3, 4, 5, 6, 7, 10]:
                if b.done("medium"):
                    break
                r = inf_pct / 100.0
                fut = round(base_p * ((1 + r) ** yrs), 2)
                q = (
                    f"A {item_lbl} costs R{base_p} today. If inflation averages {fmt_num(inf_pct)}% p.a., "
                    f"what will it cost in {yrs} years (to 2 decimal places)?"
                )
                corr = f"R{fmt_num(fut)}"
                si_f = round(base_p * (1 + r * yrs), 2)
                wrongs = [
                    f"R{fmt_num(si_f)}",
                    f"R{fmt_num(round(base_p * ((1 + r) ** (yrs - 1)), 2))}",
                    f"R{fmt_num(round(base_p * ((1 + r) ** (yrs + 1)), 2))}",
                    f"R{fmt_num(round(fut * 0.9, 2))}",
                    f"R{fmt_num(round(fut * 1.1, 2))}",
                    f"R{fmt_num(round(fut - base_p, 2))}",
                ]
                b.add_q("medium", "Inflation and Growth", q, corr, wrongs,
                        f"Inflation compounds annually: $A = {base_p}(1 + {r})^{{{yrs}}} = {corr}$.")

    # ==========================================================
    # 3. HARD (200): Solving for Original Principal P, Finding Compound/Simple Rate i, Forex Round Trips
    # ==========================================================
    # 3a. Find original principal P given compound future amount A, rate i, and n (100)
    hard_p = 0
    for P_orig in range(5000, 52000, 2500):
        for r_pct in [6, 7.5, 8, 9, 10, 12]:
            for n in [3, 4, 5, 6]:
                if hard_p >= 100 or b.done("hard"):
                    break
                r = r_pct / 100.0
                A = round(P_orig * ((1 + r) ** n), 2)
                q = (
                    f"After {n} years at {fmt_num(r_pct)}% p.a. compounded annually, an investment grows to R{fmt_num(A)}. "
                    f"Calculate the original amount invested (rounded to the nearest rand)."
                )
                p_ans = round(A / ((1 + r) ** n))
                corr = f"R{p_ans}"
                si_p = round(A / (1 + r * n))
                wrongs = [
                    f"R{si_p}",
                    f"R{round(A * ((1 - r) ** n))}",
                    f"R{p_ans + 500}",
                    f"R{max(100, p_ans - 500)}",
                    f"R{round(A / ((1 + r) ** (n - 1)))}",
                    f"R{round(A / ((1 + r) ** (n + 1)))}",
                ]
                if b.add_q("hard", "Solving for Principal and Rate", q, corr, wrongs,
                           f"$P = \\frac{{A}}{{(1 + i)^n}} = \\frac{{{fmt_num(A)}}}{{(1 + {r})^{{{n}}}}} \\approx {corr}$."):
                    hard_p += 1

    # 3b. Solving for annual compound interest rate i (remaining hard -> 200)
    for P in [8000, 10000, 12000, 15000, 20000, 25000]:
        for r_ans in [5, 6, 7, 8, 9, 10, 11, 12, 14]:
            for n in [3, 4, 5]:
                if b.done("hard"):
                    break
                r = r_ans / 100.0
                A = round(P * ((1 + r) ** n), 2)
                q = (
                    f"An investment of R{P} grows to R{fmt_num(A)} in {n} years with interest compounded annually. "
                    f"Calculate the annual interest rate (rounded to 1 decimal place)."
                )
                rate_calc = round((((A / P) ** (1.0 / n)) - 1) * 100, 1)
                corr = f"{fmt_num(rate_calc, 1)}%"
                si_rate = round(((A / P - 1) / n) * 100, 1)
                wrongs = [
                    f"{fmt_num(si_rate, 1)}%",
                    f"{fmt_num(rate_calc + 1.0, 1)}%",
                    f"{fmt_num(max(0.5, rate_calc - 1.0), 1)}%",
                    f"{fmt_num(rate_calc + 2.0, 1)}%",
                    f"{fmt_num(max(0.5, rate_calc - 2.0), 1)}%",
                    f"{fmt_num(round(rate_calc * n, 1), 1)}%",
                ]
                b.add_q("hard", "Solving for Principal and Rate", q, corr, wrongs,
                        f"Solve ${fmt_num(A)} = {P}(1 + i)^{{{n}}}$: $i = \\sqrt[{n}]{{\\frac{{{fmt_num(A)}}}{{{P}}}}} - 1 \\approx {corr}$.")

    b.save()


if __name__ == "__main__":
    generate_math10_finance()
