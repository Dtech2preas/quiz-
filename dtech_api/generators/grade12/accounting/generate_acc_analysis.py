"""Grade 12 Accounting (Paper 1) — Financial Indicators & Interpretation generator."""

from __future__ import annotations

import json
import os
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _acc_common import (
    SA_COMPANIES,
    acc_numeric_distractors,
    acc_rand_distractors,
    fmt_int,
    fmt_rand,
    get_target_counts,
    make_adder,
    run_balanced_builders,
)

TOPIC_LABEL = "Financial Indicators & Interpretation"
PAPER = "Paper 1"


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper=PAPER)

    def b_easy_liquidity_ratios(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        inv = r.randint(120, 480) * 1000
        rec = r.randint(140, 420) * 1000
        cash = r.randint(45, 220) * 1000
        ca = inv + rec + cash
        cl = r.randint(180, 550) * 1000
        if r.random() < 0.5:
            cr = round(ca / cl, 2)
            q = (
                f"{comp} holds Current Assets of {fmt_rand(ca)} (including Inventories of {fmt_rand(inv)}) and Current Liabilities of {fmt_rand(cl)}. "
                f"Calculate the Current Ratio (to 2 decimal places, expressed as X : 1)."
            )
            ans, wrs = acc_numeric_distractors(cr, unit=": 1", decimals=2, custom_vals=[round((ca - inv) / cl, 2), round(cl / ca, 2), round(cr * 1.5, 2), round(cr * 0.5, 2)])
            exp = f"Current Ratio = CA / CL = {fmt_rand(ca)} / {fmt_rand(cl)} = {cr:.2f} : 1."
        else:
            atr = round((ca - inv) / cl, 2)
            q = (
                f"{comp} reports Current Assets of {fmt_rand(ca)}, Trading Stock (Inventories) of {fmt_rand(inv)}, and Current Liabilities of {fmt_rand(cl)}. "
                f"Calculate the Acid-Test Ratio (to 2 decimal places, expressed as X : 1)."
            )
            ans, wrs = acc_numeric_distractors(atr, unit=": 1", decimals=2, custom_vals=[round(ca / cl, 2), round(inv / cl, 2), round(cl / (ca - inv), 2), round(atr * 1.5, 2)])
            exp = f"Acid-Test Ratio = (CA - Inventories) / CL = {fmt_rand(ca - inv)} / {fmt_rand(cl)} = {atr:.2f} : 1."
        return add_q("easy", "Liquidity Ratios", q, ans, wrs, exp, "Routine Procedures")

    def b_easy_profitability_pct(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        sales = r.randint(1800, 6500) * 1000
        cos = round(sales * r.uniform(0.55, 0.72) / 1000) * 1000
        gp = sales - cos
        op_exp = round(sales * r.uniform(0.16, 0.30) / 1000) * 1000
        mode = r.choice(["gp_sales", "op_exp_sales", "solvency"])
        if mode == "gp_sales":
            pct = round((gp / sales) * 100.0, 1)
            q = f"{comp} generated Sales of {fmt_rand(sales)} with Cost of Sales of {fmt_rand(cos)}. Calculate Gross Profit percentage on Sales (to 1 decimal place)."
            ans, wrs = acc_numeric_distractors(pct, unit="%", decimals=1, custom_vals=[round((gp / cos) * 100.0, 1), round((cos / sales) * 100.0, 1), pct * 0.5])
            exp = f"% GP on Sales = ({fmt_rand(gp)} / {fmt_rand(sales)}) × 100 = {pct:.1f}%."
        elif mode == "op_exp_sales":
            pct = round((op_exp / sales) * 100.0, 1)
            q = f"{comp} achieved Sales of {fmt_rand(sales)} while Operating Expenses totalled {fmt_rand(op_exp)}. Calculate Operating Expenses on Sales (%, to 1 decimal place)."
            ans, wrs = acc_numeric_distractors(pct, unit="%", decimals=1, custom_vals=[round((op_exp / gp) * 100.0, 1), round((gp / sales) * 100.0, 1), pct * 1.5])
            exp = f"Operating Expenses on Sales = ({fmt_rand(op_exp)} / {fmt_rand(sales)}) × 100 = {pct:.1f}%."
        else:
            ta = r.randint(2500, 7500) * 1000
            tl = r.randint(800, 2400) * 1000
            sol = round(ta / tl, 2)
            q = f"{comp} holds Total Assets of {fmt_rand(ta)} and Total Liabilities of {fmt_rand(tl)}. Calculate the Solvency Ratio (to 2 decimal places)."
            ans, wrs = acc_numeric_distractors(sol, unit=": 1", decimals=2, custom_vals=[round(tl / ta, 2), round((ta - tl) / tl, 2), round(sol * 0.5, 2)])
            exp = f"Solvency Ratio = Total Assets / Total Liabilities = {sol:.2f} : 1."
        return add_q("easy", "Profitability & Solvency Ratios", q, ans, wrs, exp, "Routine Procedures")

    # ── MEDIUM POOL ───────────────────────────────────────────────────────────
    def b_med_shareholder_indicators(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        n_shares = r.randint(400, 2000) * 1000
        npat = r.randint(320, 1900) * 1000
        divs = round(npat * r.uniform(0.45, 0.85) / 1000) * 1000
        eq = r.randint(2800, 12000) * 1000

        mode = r.choice(["eps", "dps", "nav", "payout"])
        if mode == "eps":
            val = round((npat * 100.0) / n_shares, 1)
            q = f"{comp} recorded Net Profit After Tax of {fmt_rand(npat)} with {fmt_int(n_shares)} ordinary shares in issue throughout the year. Calculate Earnings per Share (EPS in cents)."
            ans, wrs = acc_numeric_distractors(val, unit="cents", decimals=1, custom_vals=[round(npat / n_shares, 1), round((divs * 100.0) / n_shares, 1), val * 0.5])
            exp = f"EPS = ({fmt_rand(npat)} × 100) / {fmt_int(n_shares)} = {val:.1f} cents."
        elif mode == "dps":
            val = round((divs * 100.0) / n_shares, 1)
            q = f"{comp} declared total dividends of {fmt_rand(divs)} across {fmt_int(n_shares)} ordinary shares. Calculate Dividends per Share (DPS in cents)."
            ans, wrs = acc_numeric_distractors(val, unit="cents", decimals=1, custom_vals=[round((npat * 100.0) / n_shares, 1), round(divs / n_shares, 1), val * 2.0])
            exp = f"DPS = ({fmt_rand(divs)} × 100) / {fmt_int(n_shares)} = {val:.1f} cents."
        elif mode == "nav":
            val = round((eq * 100.0) / n_shares, 1)
            q = f"Total Shareholders' Equity of {comp} is {fmt_rand(eq)} with {fmt_int(n_shares)} ordinary shares in issue. Calculate Net Asset Value per share (NAV in cents)."
            ans, wrs = acc_numeric_distractors(val, unit="cents", decimals=1, custom_vals=[round(eq / n_shares, 1), round(((eq - npat) * 100.0) / n_shares, 1), val * 0.5])
            exp = f"NAV = (Shareholders' Equity × 100) / Shares = ({fmt_rand(eq)} × 100) / {fmt_int(n_shares)} = {val:.1f} cents."
        else:
            val = round((divs / npat) * 100.0, 1)
            q = f"{comp} generated Net Profit After Tax of {fmt_rand(npat)} and distributed {fmt_rand(divs)} in total dividends. Calculate the Dividend Payout Rate (%)."
            ans, wrs = acc_numeric_distractors(val, unit="%", decimals=1, custom_vals=[round(((npat - divs) / npat) * 100.0, 1), round((npat / divs) * 100.0, 1), val * 0.5])
            exp = f"Payout Rate = ({fmt_rand(divs)} / {fmt_rand(npat)}) × 100 = {val:.1f}%."
        return add_q("medium", "Shareholder Indicators", q, ans, wrs, exp, "Routine Procedures")

    def b_med_returns_roshe_rotce(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        eq1 = r.randint(2400, 6200) * 1000
        eq2 = eq1 + r.randint(250, 950) * 1000
        avg_eq = (eq1 + eq2) / 2.0
        loan1 = r.randint(600, 2200) * 1000
        loan2 = loan1 + r.randint(-200, 350) * 1000
        avg_cap_emp = ((eq1 + loan1) + (eq2 + loan2)) / 2.0
        npat = r.randint(420, 1450) * 1000
        npbt = round(npat / 0.72)
        int_exp = round(((loan1 + loan2) / 2.0) * r.uniform(0.09, 0.14))

        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": f"{comp}: Capital Employed Extract",
                "headers": ["Item", "Year 1", "Year 2"],
                "rows": [
                    ["Shareholders' Equity", fmt_rand(eq1), fmt_rand(eq2)],
                    ["Non-current Loans", fmt_rand(loan1), fmt_rand(loan2)],
                ],
            },
        } if r.random() < 0.4 else None

        if r.random() < 0.5:
            roshe = round((npat / avg_eq) * 100.0, 1)
            q = (
                f"{comp}'s Shareholders' Equity grew from {fmt_rand(eq1)} (Year 1) to {fmt_rand(eq2)} (Year 2), "
                f"and Net Profit After Tax in Year 2 was {fmt_rand(npat)}. Calculate the Return on Average Shareholders' Equity (ROSHE %, to 1 decimal place)."
            )
            ans, wrs = acc_numeric_distractors(roshe, unit="%", decimals=1, custom_vals=[round((npat / eq2) * 100.0, 1), round((npat / eq1) * 100.0, 1), round((npbt / avg_eq) * 100.0, 1)])
            exp = f"Average Equity = {fmt_rand(avg_eq)}. ROSHE = ({fmt_rand(npat)} / {fmt_rand(avg_eq)}) × 100 = {roshe:.1f}%."
        else:
            rotce = round(((npbt + int_exp) / avg_cap_emp) * 100.0, 1)
            q = (
                f"{comp} reports Equity increasing from {fmt_rand(eq1)} to {fmt_rand(eq2)}, Long-term Loans changing from {fmt_rand(loan1)} to {fmt_rand(loan2)}, "
                f"Net Profit Before Tax of {fmt_rand(npbt)}, and Interest on Loans of {fmt_rand(int_exp)}. "
                f"Calculate the Return on Total Capital Employed (ROTCE %, to 1 decimal place)."
            )
            ans, wrs = acc_numeric_distractors(rotce, unit="%", decimals=1, custom_vals=[round((npbt / avg_cap_emp) * 100.0, 1), round(((npbt + int_exp) / (eq2 + loan2)) * 100.0, 1), round(((npat + int_exp) / avg_cap_emp) * 100.0, 1)])
            exp = f"EBIT = NPBT + Interest = {fmt_rand(npbt + int_exp)}; Avg Capital Employed = {fmt_rand(avg_cap_emp)}. ROTCE = {rotce:.1f}%."
        return add_q("medium", "ROSHE & ROTCE Returns", q, ans, wrs, exp, "Application", diag)

    def b_med_debt_equity_ratio(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        eq = r.randint(2800, 9500) * 1000
        loan = r.randint(600, 4800) * 1000
        de = round(loan / eq, 2)
        q = f"{comp} has Non-current Liabilities (Loans) of {fmt_rand(loan)} and Total Shareholders' Equity of {fmt_rand(eq)}. Calculate the Debt-Equity Ratio (to 2 decimal places)."
        ans, wrs = acc_numeric_distractors(de, unit=": 1", decimals=2, custom_vals=[round(eq / loan, 2), round(loan / (loan + eq), 2), round(de * 1.5, 2), round(de * 0.5, 2)])
        exp = f"Debt-Equity Ratio = Non-current Liabilities / Shareholders' Equity = {de:.2f} : 1."
        return add_q("medium", "Financial Risk (Debt-Equity)", q, ans, wrs, exp, "Routine Procedures")

    # ── HARD POOL ─────────────────────────────────────────────────────────────
    def b_hard_gearing_decision(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        int_rate = round(r.uniform(10.5, 14.5), 1)
        positive = r.random() < 0.55
        rotce = round(int_rate + r.uniform(2.8, 8.5), 1) if positive else round(max(4.5, int_rate - r.uniform(2.5, 6.2)), 1)
        de = round(r.uniform(0.35, 0.95), 2)
        loan_amt = r.randint(1200, 4500) * 1000
        q = (
            f"{comp} currently holds a Debt-Equity Ratio of {de:.2f} : 1 (loans of {fmt_rand(loan_amt)}) at an interest rate of {int_rate:.1f}% p.a., "
            f"while achieving a Return on Total Capital Employed (ROTCE) of {rotce:.1f}%. "
            f"Assess the company's gearing and recommend whether taking an additional loan at {int_rate:.1f}% is financially advisable."
        )
        if positive:
            ans = f"Positively geared: ROTCE ({rotce:.1f}%) exceeds the {int_rate:.1f}% interest rate, so extra borrowing increases shareholder returns"
            wrs = [
                f"Negatively geared: interest rate exceeds ROTCE ({rotce:.1f}%), eroding equity returns",
                "Insolvent because Debt-Equity exceeds 0.1 : 1",
                "Liquidation required immediately because ROTCE exceeds loan interest",
                "Zero financial risk regardless of loan size",
                "Dividend payout must be set to 0% whenever ROTCE > 10%",
            ]
        else:
            ans = f"Negatively geared: ROTCE ({rotce:.1f}%) is below the {int_rate:.1f}% interest rate, so extra borrowing will reduce equity returns"
            wrs = [
                f"Positively geared: ROTCE ({rotce:.1f}%) beats the {int_rate:.1f}% borrowing cost",
                "Extra borrowing automatically lifts ROTCE above interest cost",
                "Shareholders earn higher dividends when borrowing costs exceed ROTCE",
                "Debt-Equity below 1 : 1 always proves positive gearing",
                "Income tax falls to 0% when a company is negatively geared",
            ]
        exp = f"Compare ROTCE ({rotce:.1f}%) against Cost of Debt ({int_rate:.1f}%): {'positive' if positive else 'negative'} gearing."
        return add_q("hard", "Gearing & Borrowing Strategy", q, ans, wrs, exp, "Evaluation")

    def b_hard_working_capital_cycles(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        mode = r.choice(["stock_days", "debtors_days", "creditors_days"])
        if mode == "stock_days":
            inv1 = r.randint(180, 460) * 1000
            inv2 = inv1 + r.randint(-50, 90) * 1000
            avg_inv = (inv1 + inv2) / 2.0
            cos = r.randint(1400, 3800) * 1000
            days = round((avg_inv / cos) * 365.0, 1)
            q = (
                f"{comp} held opening stock of {fmt_rand(inv1)} and closing stock of {fmt_rand(inv2)}, with annual Cost of Sales of {fmt_rand(cos)}. "
                f"Calculate the average Stock Holding Period in days (use a 365-day year, to 1 decimal place)."
            )
            ans, wrs = acc_numeric_distractors(days, unit="days", decimals=1, custom_vals=[round((inv2 / cos) * 365.0, 1), round(cos / avg_inv, 1), round(days * 1.5, 1), round(days * 0.5, 1)])
            exp = f"Avg Inventory = {fmt_rand(avg_inv)}. Days = ({fmt_rand(avg_inv)} / {fmt_rand(cos)}) × 365 = {days:.1f} days."
        elif mode == "debtors_days":
            d1 = r.randint(140, 380) * 1000
            d2 = d1 + r.randint(-30, 80) * 1000
            avg_d = (d1 + d2) / 2.0
            tot_sales = r.randint(2400, 5600) * 1000
            cred_pct = r.choice([60, 70, 75, 80])
            cred_sales = round(tot_sales * cred_pct / 100.0)
            days = round((avg_d / cred_sales) * 365.0, 1)
            q = (
                f"{comp} achieved Total Sales of {fmt_rand(tot_sales)}, of which {cred_pct}% were on credit. "
                f"Debtors rose from {fmt_rand(d1)} to {fmt_rand(d2)}. Calculate the average Debtors Collection Period in days (365-day year, to 1 decimal place)."
            )
            ans, wrs = acc_numeric_distractors(days, unit="days", decimals=1, custom_vals=[round((avg_d / tot_sales) * 365.0, 1), round((d2 / cred_sales) * 365.0, 1), round(days * 0.5, 1)])
            exp = f"Credit Sales = {fmt_rand(cred_sales)}; Avg Debtors = {fmt_rand(avg_d)}. Collection period = {days:.1f} days."
        else:
            c1 = r.randint(120, 340) * 1000
            c2 = c1 + r.randint(-25, 70) * 1000
            avg_c = (c1 + c2) / 2.0
            cred_purch = r.randint(1200, 2900) * 1000
            days = round((avg_c / cred_purch) * 365.0, 1)
            q = (
                f"{comp} made Credit Purchases of {fmt_rand(cred_purch)} while Creditors changed from {fmt_rand(c1)} to {fmt_rand(c2)}. "
                f"Calculate the Creditors Payment Period in days (365-day year, to 1 decimal place)."
            )
            ans, wrs = acc_numeric_distractors(days, unit="days", decimals=1, custom_vals=[round((c2 / cred_purch) * 365.0, 1), round(cred_purch / avg_c, 1), round(days * 1.5, 1)])
            exp = f"Avg Creditors = {fmt_rand(avg_c)}. Payment period = ({fmt_rand(avg_c)} / {fmt_rand(cred_purch)}) × 365 = {days:.1f} days."
        return add_q("hard", "Working Capital Efficiency Cycles", q, ans, wrs, exp, "Analysis")

    def b_hard_solve_missing_inventory_from_ratios(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        cl = r.randint(150, 480) * 1000
        atr = round(r.uniform(0.9, 1.5), 1)
        cr = round(atr + r.uniform(0.6, 1.4), 1)
        inv = round(cl * (cr - atr))
        q = (
            f"{comp} has Current Liabilities of {fmt_rand(cl)}, a Current Ratio of {cr:.1f} : 1, and an Acid-Test Ratio of {atr:.1f} : 1. "
            f"Calculate the value of Trading Stock (Inventories) on the Statement of Financial Position."
        )
        ans, wrs = acc_rand_distractors(inv, 0, custom_vals=[round(cl * cr), round(cl * atr), round(cl * (cr + atr)), round(inv * 0.5)])
        exp = f"CA = {cr:.1f} × {fmt_rand(cl)} = {fmt_rand(cl * cr)}; CA - Inv = {atr:.1f} × {fmt_rand(cl)} = {fmt_rand(cl * atr)}. Inventories = {fmt_rand(cl * cr)} - {fmt_rand(cl * atr)} = {ans}."
        return add_q("hard", "Back-Solving Inventories from Ratios", q, ans, wrs, exp, "Analysis")

    builders = {
        "easy": [b_easy_liquidity_ratios, b_easy_liquidity_ratios, b_easy_profitability_pct, b_easy_profitability_pct],
        "medium": [b_med_shareholder_indicators, b_med_shareholder_indicators, b_med_returns_roshe_rotce, b_med_returns_roshe_rotce, b_med_debt_equity_ratio],
        "hard": [b_hard_gearing_decision, b_hard_working_capital_cycles, b_hard_working_capital_cycles, b_hard_solve_missing_inventory_from_ratios, b_hard_solve_missing_inventory_from_ratios],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/accounting/paper1_acc_analysis.json"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {out_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
