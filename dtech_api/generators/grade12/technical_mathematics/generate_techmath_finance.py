"""CAPS Grade 12 Technical Mathematics — Paper 1: Financial Mathematics (Depreciation, Nominal/Effective Rates, Timelines)."""

from __future__ import annotations

import json
import math
import os
import random
import sys
from typing import Any, Dict, List

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from _techmath_common import (  # noqa: E402
    fmt_num,
    fmt_rand,
    get_target_counts,
    make_adder,
    numeric_distractors,
    rand_distractors,
    run_balanced_builders,
)


def generate() -> List[Dict[str, Any]]:
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions: List[Dict[str, Any]] = []
    seen_texts: set = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}

    add_q = make_adder(
        questions, seen_texts, counts, targets, "Financial Mathematics", "Paper 1"
    )

    # ---------------- EASY ----------------
    def b_easy_compound_growth(r: random.Random) -> bool:
        p = r.randrange(8000, 95000, 500)
        rate = round(r.uniform(5.5, 13.5), 1)
        years = r.randint(3, 12)
        ans = round(p * ((1 + rate / 100.0) ** years), 2)
        simple = round(p * (1 + (rate / 100.0) * years), 2)
        corr, wrongs = rand_distractors(ans, 2, custom_vals=[simple, p * ((1 + rate / 100.0) ** (years - 1)), ans - p])
        return add_q(
            "easy",
            "Compound Growth",
            f"An engineering firm invests {fmt_rand(p, 0)} at {fmt_num(rate, 1)}% p.a. compounded annually for {years} years. Calculate the final accumulated amount.",
            corr,
            wrongs,
            f"$A = P(1+i)^n = {fmt_rand(p, 0)}(1 + {rate/100:.3f})^{{{years}}} = {corr}$.",
            "Routine Procedures",
        )

    def b_easy_straight_line_dep(r: random.Random) -> bool:
        p = r.randrange(45000, 480000, 2500)
        rate = r.randint(10, 22)
        years = r.randint(2, int(min(6, 85 // rate)))
        ans = round(p * (1 - (rate / 100.0) * years), 2)
        red = round(p * ((1 - rate / 100.0) ** years), 2)
        corr, wrongs = rand_distractors(ans, 2, custom_vals=[red, p - ans, p * (1 - (rate / 100.0) * (years + 1))])
        return add_q(
            "easy",
            "Straight-Line Depreciation",
            f"A CNC lathe bought for {fmt_rand(p, 0)} depreciates on the straight-line basis at {rate}% p.a. Calculate its book value after {years} years.",
            corr,
            wrongs,
            f"$A = P(1 - in) = {fmt_rand(p, 0)}(1 - {rate/100:.2f} \\times {years}) = {corr}$.",
            "Routine Procedures",
        )

    def b_easy_reducing_dep(r: random.Random) -> bool:
        p = r.randrange(35000, 380000, 2500)
        rate = round(r.uniform(8.0, 24.0), 1)
        years = r.randint(2, 7)
        ans = round(p * ((1 - rate / 100.0) ** years), 2)
        sl = max(0.0, round(p * (1 - (rate / 100.0) * years), 2))
        corr, wrongs = rand_distractors(ans, 2, custom_vals=[sl, p - ans, round(p * ((1 + rate / 100.0) ** years), 2)])
        return add_q(
            "easy",
            "Reducing-Balance Depreciation",
            f"Workshop diagnostic equipment costs {fmt_rand(p, 0)} and depreciates on the reducing-balance method at {fmt_num(rate, 1)}% p.a. Find its value after {years} years.",
            corr,
            wrongs,
            f"$A = P(1 - i)^n = {fmt_rand(p, 0)}(1 - {rate/100:.3f})^{{{years}}} = {corr}$.",
            "Routine Procedures",
        )

    def b_easy_compounded_period(r: random.Random) -> bool:
        p = r.randrange(12000, 120000, 1000)
        rate = round(r.uniform(6.0, 12.0), 1)
        years = r.randint(2, 8)
        m, lbl = r.choice([(4, "quarterly"), (12, "monthly"), (2, "semi-annually")])
        ans = round(p * ((1 + (rate / 100.0) / m) ** (years * m)), 2)
        annual_only = round(p * ((1 + rate / 100.0) ** years), 2)
        corr, wrongs = rand_distractors(ans, 2, custom_vals=[annual_only, p * ((1 + (rate / 100.0) / m) ** years), ans - p])
        return add_q(
            "easy",
            "Nominal Compounding",
            f"Calculate the final value of {fmt_rand(p, 0)} invested for {years} years at {fmt_num(rate, 1)}% p.a. compounded {lbl}.",
            corr,
            wrongs,
            f"$A = {fmt_rand(p, 0)}\\left(1 + \\frac{{{rate/100:.3f}}}{{{m}}}\\right)^{{{years*m}}} = {corr}$.",
            "Routine Procedures",
        )

    # ---------------- MEDIUM ----------------
    def b_med_effective_rate(r: random.Random) -> bool:
        nom = round(r.uniform(6.0, 15.0), 1)
        m, lbl = r.choice([(12, "monthly"), (4, "quarterly"), (2, "semi-annually")])
        eff = round((((1 + (nom / 100.0) / m) ** m) - 1.0) * 100.0, 2)
        corr, wrongs = numeric_distractors(
            eff,
            decimals=2,
            unit="%",
            custom_vals=[nom, round(nom / m, 2), round(eff + 0.45, 2), round(eff - 0.35, 2)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Effective & Nominal Rates",
            f"Determine the effective annual interest rate equivalent to a nominal rate of {fmt_num(nom, 1)}% p.a. compounded {lbl} (correct to 2 d.p.).",
            corr,
            wrongs,
            f"$1 + i_{{\\text{{eff}}}} = \\left(1 + \\frac{{{nom/100:.3f}}}{{{m}}}\\right)^{{{m}}} \\implies i_{{\\text{{eff}}}} = {eff:.2f}\\%$.",
            "Routine Procedures",
        )

    def b_med_nominal_from_effective(r: random.Random) -> bool:
        eff = round(r.uniform(7.5, 16.5), 2)
        m, lbl = r.choice([(12, "monthly"), (4, "quarterly"), (2, "semi-annually")])
        nom = round(m * (((1 + eff / 100.0) ** (1.0 / m)) - 1.0) * 100.0, 2)
        corr, wrongs = numeric_distractors(
            nom,
            decimals=2,
            unit="%",
            custom_vals=[eff, round(eff / m, 2), round(nom + 0.4, 2), round(nom - 0.4, 2)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Effective & Nominal Rates",
            f"An account yields an effective annual interest rate of {fmt_num(eff, 2)}% p.a. Calculate the equivalent nominal annual rate compounded {lbl} (to 2 d.p.).",
            corr,
            wrongs,
            f"$i^{{({m})}} = {m}\\left[(1 + {eff/100:.4f})^{{1/{m}}} - 1\\right] = {nom:.2f}\\%$.",
            "Complex Procedures",
        )

    def b_med_find_dep_rate(r: random.Random) -> bool:
        p = r.randrange(90000, 450000, 5000)
        rate_true = round(r.uniform(9.0, 24.0), 1)
        years = r.randint(3, 6)
        a_val = round(p * ((1 - rate_true / 100.0) ** years), 2)
        rate_calc = round((1 - (a_val / p) ** (1.0 / years)) * 100.0, 1)
        sl_rate = round(((1 - a_val / p) / years) * 100.0, 1)
        corr, wrongs = numeric_distractors(
            rate_calc,
            decimals=1,
            unit="%",
            custom_vals=[sl_rate, round(rate_calc + 2.5, 1), round(max(1.0, rate_calc - 2.5), 1), round(100.0 - rate_calc, 1)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Depreciation Rate",
            f"A generator bought for {fmt_rand(p, 0)} has a book value of {fmt_rand(a_val, 2)} after {years} years on the reducing-balance method. Calculate the annual depreciation rate (to 1 d.p.).",
            corr,
            wrongs,
            f"$i = 1 - \\sqrt[{years}]{{{fmt_rand(a_val, 2)}/{fmt_rand(p, 0)}}} = {rate_calc:.1f}\\%$ p.a.",
            "Complex Procedures",
        )

    def b_med_timeline_rate_change(r: random.Random) -> bool:
        p = r.randrange(15000, 95000, 1000)
        r1 = round(r.uniform(6.0, 9.5), 1)
        r2 = round(r.uniform(9.0, 12.5), 1)
        y1 = r.randint(2, 4)
        y2 = r.randint(2, 5)
        ans = round(p * ((1 + (r1 / 100.0) / 12) ** (y1 * 12)) * ((1 + (r2 / 100.0) / 4) ** (y2 * 4)), 2)
        wrong1 = round(p * ((1 + r1 / 100.0) ** y1) * ((1 + r2 / 100.0) ** y2), 2)
        wrong2 = round(p * ((1 + (r1 / 100.0) / 4) ** (y1 * 4)) * ((1 + (r2 / 100.0) / 12) ** (y2 * 12)), 2)
        corr, wrongs = rand_distractors(ans, 2, custom_vals=[wrong1, wrong2])
        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": "Investment Rate Schedule",
                "headers": ["Period", "Rate (p.a.)", "Compounding"],
                "rows": [
                    [f"Years 0 - {y1}", f"{fmt_num(r1, 1)}%", "Monthly"],
                    [f"Years {y1} - {y1 + y2}", f"{fmt_num(r2, 1)}%", "Quarterly"],
                ],
            },
        }
        return add_q(
            "medium",
            "Financial Timelines",
            f"An engineer invests {fmt_rand(p, 0)} for {y1 + y2} years. For the first {y1} years, interest is {fmt_num(r1, 1)}% p.a. compounded monthly; for the next {y2} years it changes to {fmt_num(r2, 1)}% p.a. compounded quarterly. Calculate the final balance.",
            corr,
            wrongs,
            f"$A = {fmt_rand(p, 0)}\\left(1 + \\frac{{{r1/100:.3f}}}{{12}}\\right)^{{{y1*12}}}\\left(1 + \\frac{{{r2/100:.3f}}}{{4}}\\right)^{{{y2*4}}} = {corr}$.",
            "Complex Procedures",
            diagram=diag,
        )

    # ---------------- HARD ----------------
    def b_hard_solve_n_logs(r: random.Random) -> bool:
        p = r.randrange(15000, 75000, 1000)
        mult = round(r.uniform(1.5, 2.8), 2)
        a_val = round(p * mult, 2)
        rate = round(r.uniform(6.5, 11.5), 1)
        m, lbl = r.choice([(12, "monthly"), (4, "quarterly")])
        i_per = (rate / 100.0) / m
        n_periods = math.log(a_val / p) / math.log(1 + i_per)
        years = round(n_periods / m, 2)
        corr, wrongs = numeric_distractors(
            years,
            decimals=2,
            unit="years",
            custom_vals=[round(n_periods, 2), round(math.log(a_val / p) / math.log(1 + rate / 100.0), 2), round(years + 1.5, 2), round(max(0.5, years - 1.5), 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Solving for Time Using Logs",
            f"How many years will it take for {fmt_rand(p, 0)} to grow to {fmt_rand(a_val, 2)} if interest is {fmt_num(rate, 1)}% p.a. compounded {lbl} (answer to 2 d.p.)?",
            corr,
            wrongs,
            f"Using $n = \\frac{{\\ln(A/P)}}{{\\ln(1+i)}} = {fmt_num(n_periods, 2)}$ periods; dividing by {m} gives ${fmt_num(years, 2)}$ years.",
            "Complex Procedures",
        )

    def b_hard_timeline_deposit_withdrawal(r: random.Random) -> bool:
        p0 = r.randrange(20000, 60000, 2000)
        dep = r.randrange(8000, 25000, 1000)
        wd = r.randrange(4000, 15000, 1000)
        rate = round(r.uniform(7.0, 10.5), 1)
        i_m = (rate / 100.0) / 12.0
        # t=0: p0, t=2: +dep, t=4: -wd, end at t=6 (total 72 months)
        bal = p0 * ((1 + i_m) ** 72) + dep * ((1 + i_m) ** 48) - wd * ((1 + i_m) ** 24)
        ans = round(bal, 2)
        wrong_add = round(p0 * ((1 + i_m) ** 72) + dep * ((1 + i_m) ** 48) + wd * ((1 + i_m) ** 24), 2)
        wrong_simple = round((p0 + dep - wd) * ((1 + i_m) ** 72), 2)
        corr, wrongs = rand_distractors(ans, 2, custom_vals=[wrong_add, wrong_simple])
        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": f"Account Cash Flows ({fmt_num(rate, 1)}% p.a. Monthly)",
                "headers": ["Time", "Transaction"],
                "rows": [
                    ["t = 0", f"Deposit {fmt_rand(p0, 0)}"],
                    ["t = 2 yrs", f"Deposit {fmt_rand(dep, 0)}"],
                    ["t = 4 yrs", f"Withdraw {fmt_rand(wd, 0)}"],
                ],
            },
        }
        return add_q(
            "hard",
            "Financial Timelines",
            f"A technician opens a savings account with {fmt_rand(p0, 0)}. Exactly 2 years later she deposits {fmt_rand(dep, 0)}, and 4 years after opening she withdraws {fmt_rand(wd, 0)}. Interest is {fmt_num(rate, 1)}% p.a. compounded monthly throughout. Calculate the balance at the end of year 6.",
            corr,
            wrongs,
            f"Compound each cash flow forward to $t=6$: $P_0(1+i)^{{72}} + D(1+i)^{{48}} - W(1+i)^{{24}} = {corr}$.",
            "Problem Solving",
            diagram=diag,
        )

    def b_hard_replacement_sinking_calc(r: random.Random) -> bool:
        cost_now = r.randrange(120000, 400000, 10000)
        infl = round(r.uniform(4.5, 8.5), 1)
        dep_rate = round(r.uniform(12.0, 20.0), 1)
        yrs = r.randint(4, 7)
        new_cost = cost_now * ((1 + infl / 100.0) ** yrs)
        scrap = cost_now * ((1 - dep_rate / 100.0) ** yrs)
        net_needed = round(new_cost - scrap, 2)
        corr, wrongs = rand_distractors(
            net_needed,
            2,
            custom_vals=[round(new_cost, 2), round(new_cost + scrap, 2), round(cost_now - scrap, 2)],
        )
        return add_q(
            "hard",
            "Replacement Cost (Sinking Fund Base)",
            f"A milling machine costs {fmt_rand(cost_now, 0)} today. It depreciates at {fmt_num(dep_rate, 1)}% p.a. (reducing balance), while the price of a new machine rises by {fmt_num(infl, 1)}% p.a. Calculate the net additional cash required to replace it in {yrs} years after trading in the old machine.",
            corr,
            wrongs,
            f"Replacement cost $= {fmt_rand(new_cost, 2)}$, trade-in scrap $= {fmt_rand(scrap, 2)}$, net shortfall $= {corr}$.",
            "Problem Solving",
        )

    builders = {
        "easy": [
            b_easy_compound_growth,
            b_easy_straight_line_dep,
            b_easy_reducing_dep,
            b_easy_compounded_period,
        ],
        "medium": [
            b_med_effective_rate,
            b_med_nominal_from_effective,
            b_med_find_dep_rate,
            b_med_timeline_rate_change,
        ],
        "hard": [
            b_hard_solve_n_logs,
            b_hard_timeline_deposit_withdrawal,
            b_hard_replacement_sinking_calc,
        ],
    }

    run_balanced_builders(builders, targets, counts, rng)
    return questions


def main() -> None:
    qs = generate()
    out_file = os.path.join(_HERE, "paper1_tech_finance.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(qs)} Technical Math Finance questions -> {out_file}")


if __name__ == "__main__":
    main()
