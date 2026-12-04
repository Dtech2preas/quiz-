"""Grade 12 Mathematical Literacy (Paper 1) — Finance generator."""

from __future__ import annotations

import json
import math
import os
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _mathlit_common import (
    SA_NAMES,
    SA_TOWNS,
    compute_sars_annual_tax,
    fmt_int,
    fmt_rand,
    get_target_counts,
    make_adder,
    ml_numeric_distractors,
    ml_rand_distractors,
    run_balanced_builders,
)

TOPIC_LABEL = "Finance"
PAPER = "Paper 1"


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper=PAPER)

    def b_easy_vat_calculations(r: random.Random) -> bool:
        name = r.choice(SA_NAMES)
        item = r.choice(["a laptop", "a solar inverter", "grocery stock", "tyres for a bakkie", "textbooks", "a microwave oven"])
        excl = round(r.uniform(350.0, 9500.0), 2)
        vat = round(excl * 0.15, 2)
        incl = round(excl * 1.15, 2)
        mode = r.choice(["find_incl", "find_excl", "find_vat_from_incl"])
        if mode == "find_incl":
            q = f"{name} buys {item} priced at {fmt_rand(excl)} EXCLUDING 15% VAT. Calculate the VAT-inclusive price."
            ans, wrs = ml_rand_distractors(incl, 2, custom_vals=[vat, round(excl * 1.14, 2), round(excl / 1.15, 2), round(excl + vat * 0.5, 2)])
            exp = f"VAT-inclusive price = {fmt_rand(excl)} × 1.15 = {ans}."
        elif mode == "find_excl":
            q = f"A till slip shows {name} paid {fmt_rand(incl)} INCLUDING 15% VAT for {item}. Calculate the price EXCLUDING VAT."
            ans, wrs = ml_rand_distractors(excl, 2, custom_vals=[round(incl * 0.85, 2), vat, round(incl * 1.15, 2), round(incl / 1.14, 2)])
            exp = f"Price excluding VAT = {fmt_rand(incl)} ÷ 1.15 = {ans}."
        else:
            q = f"An invoice shows a VAT-inclusive total of {fmt_rand(incl)} at South Africa's 15% VAT rate. How much of this amount is VAT?"
            ans, wrs = ml_rand_distractors(vat, 2, custom_vals=[round(incl * 0.15, 2), excl, round(incl * 0.14, 2), round(vat * 2.0, 2)])
            exp = f"VAT = {fmt_rand(incl)} - ({fmt_rand(incl)} ÷ 1.15) = {ans}."
        return add_q("easy", "15% VAT Calculations", q, ans, wrs, exp, "Routine Procedures")

    def b_easy_uif_and_forex(r: random.Random) -> bool:
        name = r.choice(SA_NAMES)
        if r.random() < 0.5:
            gross = r.randint(6500, 17200)
            emp_uif = round(gross * 0.01, 2)
            net_uif = round(gross - emp_uif, 2)
            q = f"{name} earns a gross monthly salary of {fmt_rand(gross)}. Employee UIF is deducted at 1% (matched by 1% from the employer). Calculate the employee's own monthly UIF deduction."
            ans, wrs = ml_rand_distractors(emp_uif, 2, custom_vals=[round(gross * 0.02, 2), net_uif, round(gross * 0.10, 2), emp_uif + 50.0])
            exp = f"Employee UIF = 1% × {fmt_rand(gross)} = {ans}."
            return add_q("easy", "UIF & Payslips", q, ans, wrs, exp, "Routine Procedures")
        cur, code, rate = r.choice([("US Dollar", "USD", round(r.uniform(17.4, 19.6), 2)), ("Euro", "EUR", round(r.uniform(19.0, 21.8), 2)), ("British Pound", "GBP", round(r.uniform(22.2, 24.9), 2))])
        if r.random() < 0.5:
            foreign = r.randint(120, 1800)
            zar = round(foreign * rate, 2)
            q = f"{name} orders equipment costing {foreign} {code} at an exchange rate of 1 {code} = R{rate:.2f}. Calculate the cost in South African Rand."
            ans, wrs = ml_rand_distractors(zar, 2, custom_vals=[round(foreign / rate, 2), round(zar * 1.15, 2), round(zar * 0.85, 2), round(foreign * (rate + 1.5), 2)])
            exp = f"Rand amount = {foreign} × R{rate:.2f} = {ans}."
        else:
            zar = r.randint(4500, 35000)
            foreign = round(zar / rate, 2)
            q = f"{name} exchanges {fmt_rand(zar, 0)} into {cur} ({code}) at 1 {code} = R{rate:.2f} (ignoring commission). How much {code} does {name} receive?"
            ans, wrs = ml_numeric_distractors(foreign, unit=code, decimals=2, custom_vals=[round(zar * rate, 2), round(foreign * 1.15, 2), round(foreign * 0.85, 2)])
            exp = f"{code} received = {fmt_rand(zar, 0)} ÷ {rate:.2f} = {ans}."
        return add_q("easy", "Foreign Exchange Conversions", q, ans, wrs, exp, "Routine Procedures")

    def b_easy_discount_profit_pct(r: random.Random) -> bool:
        orig = r.randint(450, 4800)
        disc_pct = r.choice([12, 15, 20, 25, 30, 35])
        sale_p = round(orig * (1.0 - disc_pct / 100.0), 2)
        q = f"A winter jacket normally selling at {fmt_rand(orig, 0)} in {r.choice(SA_TOWNS)} is discounted by {disc_pct}%. Calculate the reduced sale price."
        ans, wrs = ml_rand_distractors(sale_p, 2, custom_vals=[round(orig * disc_pct / 100.0, 2), round(orig * (1.0 + disc_pct / 100.0), 2), round(orig / (1.0 + disc_pct / 100.0), 2)])
        exp = f"Sale price = {fmt_rand(orig, 0)} × (1 - {disc_pct / 100:.2f}) = {ans}."
        return add_q("easy", "Discounts & Percentages", q, ans, wrs, exp, "Routine Procedures")

    # ── MEDIUM POOL ───────────────────────────────────────────────────────────
    def b_med_sliding_tariff_water_elec(r: random.Random) -> bool:
        town = r.choice(SA_TOWNS)
        # 3-block sliding municipal water tariff (0-6 kL free or low, 7-20 kL, 21+ kL) excl VAT -> incl 15% VAT
        r1 = round(r.uniform(8.5, 13.5), 2)
        r2 = round(r1 + r.uniform(7.5, 12.0), 2)
        r3 = round(r2 + r.uniform(10.0, 16.5), 2)
        usage = r.randint(18, 38)
        b1 = 6 * r1
        b2_units = min(14, max(0, usage - 6))
        b3_units = max(0, usage - 20)
        cost_excl = round(b1 + b2_units * r2 + b3_units * r3, 2)
        cost_incl = round(cost_excl * 1.15, 2)
        add_vat = r.random() < 0.6

        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": f"{town} Municipality: Monthly Water Tariff",
                "headers": ["Consumption Bracket", "Rate (excl. VAT)"],
                "rows": [
                    ["0 – 6 kL", f"R{r1:.2f}/kL"],
                    ["7 – 20 kL (next 14 kL)", f"R{r2:.2f}/kL"],
                    ["Above 20 kL", f"R{r3:.2f}/kL"],
                ],
            },
        } if r.random() < 0.45 else None

        q = (
            f"{town} Municipality charges residential water on a stepped tariff (excl. VAT): 0–6 kL at R{r1:.2f}/kL; "
            f"7–20 kL (next 14 kL) at R{r2:.2f}/kL; above 20 kL at R{r3:.2f}/kL. "
            f"A household uses {usage} kL in one month. Calculate the total bill {'INCLUDING 15% VAT' if add_vat else 'EXCLUDING VAT'}."
        )
        tgt = cost_incl if add_vat else cost_excl
        ans, wrs = ml_rand_distractors(
            tgt, 2,
            custom_vals=[cost_excl if add_vat else cost_incl, round(usage * r3 * (1.15 if add_vat else 1.0), 2), round(usage * r2, 2), round((usage - 6) * r3, 2)],
        )
        exp = f"Block 1 (6×R{r1:.2f}) + Block 2 ({b2_units}×R{r2:.2f}) + Block 3 ({b3_units}×R{r3:.2f}) = {fmt_rand(cost_excl)} excl. VAT" + (f"; incl. 15% VAT = {ans}." if add_vat else ".")
        return add_q("medium", "Sliding-Scale Municipal Tariffs", q, ans, wrs, exp, "Application", diag)

    def b_med_break_even_business(r: random.Random) -> bool:
        name = r.choice(SA_NAMES)
        prod = r.choice(["vetkoek & mince", "boerewors rolls", "beadwork bracelets", "homemade scones", "lemonade bottles"])
        fixed = r.randint(450, 2800)
        vc = round(r.uniform(8.0, 24.0), 2)
        contrib = round(r.uniform(6.0, 18.0), 2)
        sp = round(vc + contrib, 2)
        bep = math.ceil(fixed / contrib)
        diag = {"type": "tariff_break_even", "config": {"title": f"{name}'s Stall: Break-Even", "x_label": "Units Sold", "y_label": "Rand (R)"}} if r.random() < 0.4 else None
        q = (
            f"{name} runs a weekend stall selling {prod} with fixed stall rental of {fmt_rand(fixed, 0)}. "
            f"Ingredients cost R{vc:.2f} per unit and each sells for R{sp:.2f}. "
            f"How many units must {name} sell to break even (round UP to whole units)?"
        )
        ans, wrs = ml_numeric_distractors(
            bep, unit="units", decimals=0,
            custom_vals=[math.ceil(fixed / sp), math.ceil(fixed / vc), bep + 25, max(1, bep - 15), bep * 2],
        )
        exp = f"Income equation: I = {sp:.2f}n; Cost equation: C = {fixed} + {vc:.2f}n. Break-even = {fixed} ÷ ({sp:.2f} - {vc:.2f}) = {bep} units."
        return add_q("medium", "Break-Even Analysis", q, ans, wrs, exp, "Application", diag)

    def b_med_interest_and_inflation(r: random.Random) -> bool:
        name = r.choice(SA_NAMES)
        if r.random() < 0.55:
            p = r.randint(12000, 95000)
            rate = round(r.uniform(6.5, 11.5), 1)
            yrs = r.randint(2, 5)
            is_comp = r.random() < 0.65
            if is_comp:
                amt = round(p * ((1.0 + rate / 100.0) ** yrs), 2)
                simp = round(p * (1.0 + (rate / 100.0) * yrs), 2)
                q = f"{name} invests {fmt_rand(p, 0)} for {yrs} years at {rate:.1f}% p.a. compounded annually. Calculate the final investment value."
                ans, wrs = ml_rand_distractors(amt, 2, custom_vals=[simp, round(amt - p, 2), round(p * ((1 + rate / 100.0) ** (yrs - 1)), 2)])
                exp = f"A = {fmt_rand(p, 0)}(1 + {rate / 100:.3f})^{yrs} = {ans}."
            else:
                amt = round(p * (1.0 + (rate / 100.0) * yrs), 2)
                comp = round(p * ((1.0 + rate / 100.0) ** yrs), 2)
                q = f"{name} deposits {fmt_rand(p, 0)} in a simple-interest savings plan at {rate:.1f}% p.a. for {yrs} years. Calculate the total accumulated amount."
                ans, wrs = ml_rand_distractors(amt, 2, custom_vals=[comp, round(amt - p, 2), round(p * (rate / 100.0), 2)])
                exp = f"A = {fmt_rand(p, 0)}(1 + {rate / 100:.3f} × {yrs}) = {ans}."
            return add_q("medium", "Simple & Compound Interest", q, ans, wrs, exp, "Routine Procedures")

        price0 = round(r.uniform(18.0, 145.0), 2)
        inf1 = round(r.uniform(4.8, 7.2), 1)
        inf2 = round(r.uniform(4.5, 6.8), 1)
        price2 = round(price0 * (1.0 + inf1 / 100.0) * (1.0 + inf2 / 100.0), 2)
        q = (
            f"A 2 L bottle of cooking oil in {r.choice(SA_TOWNS)} cost R{price0:.2f} two years ago. "
            f"Annual CPI inflation was {inf1:.1f}% in Year 1 and {inf2:.1f}% in Year 2. Calculate the current price."
        )
        ans, wrs = ml_rand_distractors(
            price2, 2,
            custom_vals=[round(price0 * (1.0 + (inf1 + inf2) / 100.0), 2), round(price0 * (1.0 + inf1 / 100.0), 2), round(price2 * 0.85, 2)],
        )
        exp = f"Current price = R{price0:.2f} × {1 + inf1 / 100:.3f} × {1 + inf2 / 100:.3f} = {ans}."
        return add_q("medium", "Inflation & Purchasing Power", q, ans, wrs, exp, "Routine Procedures")

    # ── HARD POOL ─────────────────────────────────────────────────────────────
    def b_hard_sars_personal_income_tax(r: random.Random) -> bool:
        name = r.choice(SA_NAMES)
        age = r.choice([34, 48, 66, 76])
        gross_mo = r.randint(24, 68) * 1000
        pension_pct = r.choice([0.0, 7.5])
        annual_gross = gross_mo * 12.0
        pension_ded = annual_gross * (pension_pct / 100.0)
        taxable_inc = annual_gross - pension_ded
        n_dep = r.randint(0, 3)
        annual_tax, monthly_med, rebates = compute_sars_annual_tax(taxable_inc, age=age, num_dependents=n_dep, include_medical=True)
        monthly_tax = round(annual_tax / 12.0, 2)

        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": "SARS Annual Tax Rebates & Credits",
                "headers": ["Category", "Amount"],
                "rows": [
                    ["Primary (<65)", "R17 235"],
                    ["Secondary (65-74)", "+R9 444"],
                    ["Tertiary (75+)", "+R3 145"],
                    ["Med Credits (Main / 1st / +)", "R364 / R364 / R246 pm"],
                ],
            },
        } if r.random() < 0.4 else None

        ask_mo = r.random() < 0.55
        med_txt = (
            "no medical aid dependents (main member only)" if n_dep == 0 else
            ("1 medical aid dependent (total 2 members)" if n_dep == 1 else f"{n_dep} dependents (main member + {n_dep} dependents)")
        )
        pen_txt = f"contributes {pension_pct}% of gross salary to a tax-deductible pension fund, " if pension_pct > 0 else "makes no pension contribution, "
        q = (
            f"{name} is {age} years old, earns a gross salary of {fmt_rand(gross_mo, 0)}/month, {pen_txt}"
            f"and is on a medical aid covering {med_txt}. "
            f"Using standard 2024/2025 SARS tax brackets (0-237100: 18%; 237101-370500: R42 678+26%; 370501-512800: R77 362+31%; "
            f"512801-673000: R121 475+36%; 673001-857900: R179 147+39%) and rebates (R17 235 / R9 444 / R3 145) plus medical credits (R364/R364/R246), "
            f"calculate {name}'s {'monthly PAYE tax payable' if ask_mo else 'annual income tax payable'}."
        )
        ans_val = monthly_tax if ask_mo else annual_tax
        # Realistic SARS mistakes: forgot medical credits or forgot secondary rebate or divided by wrong months
        no_med_ann, _, _ = compute_sars_annual_tax(taxable_inc, age=age, num_dependents=n_dep, include_medical=False)
        ans, wrs = ml_rand_distractors(
            ans_val, 2,
            custom_vals=[
                round(no_med_ann / (12.0 if ask_mo else 1.0), 2),
                annual_tax if ask_mo else monthly_tax,
                round(ans_val + rebates / (12.0 if ask_mo else 1.0), 2),
                round(ans_val * 1.15, 2),
            ],
        )
        exp = f"Taxable income = {fmt_rand(taxable_inc, 0)}; Age rebates = {fmt_rand(rebates, 0)}; Annual med credits = {fmt_rand(monthly_med * 12, 0)}. Annual tax = {fmt_rand(annual_tax)}; Monthly = {fmt_rand(monthly_tax)}."
        return add_q("hard", "SARS Income Tax & Medical Credits", q, ans, wrs, exp, "Higher-Order Reasoning", diag)

    def b_hard_home_loan_factor_table(r: random.Random) -> bool:
        name = r.choice(SA_NAMES)
        prop_p = r.randint(850, 2400) * 1000
        dep_pct = r.choice([10, 15, 20])
        loan_amt = round(prop_p * (1.0 - dep_pct / 100.0))
        term_yrs = r.choice([15, 20, 25])
        rate = round(r.uniform(10.0, 12.5), 1)
        # Authentic amortization factor per R1 000 borrowed
        rm = (rate / 100.0) / 12.0
        n_m = term_yrs * 12
        factor = round(1000.0 * (rm * ((1 + rm) ** n_m)) / (((1 + rm) ** n_m) - 1.0), 2)
        monthly_pmt = round((loan_amt / 1000.0) * factor, 2)
        tot_repaid = round(monthly_pmt * n_m, 2)
        tot_int = round(tot_repaid - loan_amt, 2)

        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": "Home Loan Repayment Factor (per R1 000)",
                "headers": ["Term", "Rate", "Monthly Factor"],
                "rows": [
                    [f"{term_yrs} years", f"{rate:.1f}%", f"R{factor:.2f}"],
                ],
            },
        } if r.random() < 0.45 else None

        ask_int = r.random() < 0.55
        q = (
            f"{name} buys a house for {fmt_rand(prop_p, 0)}, pays a {dep_pct}% cash deposit, and takes a {term_yrs}-year bond for the balance at {rate:.1f}% p.a. "
            f"The bank loan factor table specifies a monthly factor of R{factor:.2f} per R1 000 borrowed. "
            f"Calculate the {'total interest paid over the full loan term' if ask_int else 'monthly bond instalment'}."
        )
        ans_v = tot_int if ask_int else monthly_pmt
        ans, wrs = ml_rand_distractors(
            ans_v, 2,
            custom_vals=[
                tot_repaid if ask_int else round((prop_p / 1000.0) * factor, 2),
                round(tot_repaid - prop_p, 2) if ask_int else round(monthly_pmt * 1.15, 2),
                monthly_pmt if ask_int else tot_int,
            ],
        )
        exp = f"Loan = {fmt_rand(loan_amt, 0)}. Monthly instalment = ({fmt_rand(loan_amt, 0)} / 1 000) × R{factor:.2f} = {fmt_rand(monthly_pmt)}. Total repaid = {fmt_rand(tot_repaid)} -> Total interest = {fmt_rand(tot_int)}."
        return add_q("hard", "Home Loan Factor Table & Total Interest", q, ans, wrs, exp, "Higher-Order Reasoning", diag)

    def b_hard_tariff_crossover_point(r: random.Random) -> bool:
        fixed_post = r.randint(180, 480)
        rate_post = round(r.uniform(0.95, 1.55), 2)
        rate_pre = round(rate_post + r.uniform(0.45, 0.95), 2)
        cross_units = fixed_post / (rate_pre - rate_post)
        bep_min = math.ceil(cross_units)
        q = (
            f"Cellphone Plan A (Prepaid) charges R{rate_pre:.2f}/minute with R0 monthly fee. "
            f"Plan B (Contract) charges a fixed fee of {fmt_rand(fixed_post, 0)}/month plus R{rate_post:.2f}/minute. "
            f"At how many monthly call minutes do both plans cost exactly the same (to 1 decimal place)?"
        )
        ans, wrs = ml_numeric_distractors(
            round(cross_units, 1), unit="minutes", decimals=1,
            custom_vals=[round(fixed_post / rate_pre, 1), round(fixed_post / rate_post, 1), round(fixed_post / (rate_pre + rate_post), 1), round(cross_units * 0.5, 1)],
        )
        exp = f"Set {rate_pre:.2f}m = {fixed_post} + {rate_post:.2f}m -> {rate_pre - rate_post:.2f}m = {fixed_post} -> m = {round(cross_units, 1):.1f} minutes."
        return add_q("hard", "Tariff Breakeven Comparison", q, ans, wrs, exp, "Higher-Order Reasoning")

    builders = {
        "easy": [b_easy_vat_calculations, b_easy_vat_calculations, b_easy_uif_and_forex, b_easy_discount_profit_pct],
        "medium": [b_med_sliding_tariff_water_elec, b_med_sliding_tariff_water_elec, b_med_break_even_business, b_med_interest_and_inflation, b_med_interest_and_inflation],
        "hard": [b_hard_sars_personal_income_tax, b_hard_home_loan_factor_table, b_hard_tariff_crossover_point],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/mathematical_literacy/paper1_mathlit12_finance.json"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {out_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
