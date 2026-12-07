"""Grade 12 Accounting (Paper 1) — Financial Statements & Year-End Adjustments generator."""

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
    acc_rand_distractors,
    fmt_rand,
    get_target_counts,
    make_adder,
    run_balanced_builders,
)

TOPIC_LABEL = "Financial Statements & Adjustments"
PAPER = "Paper 1"


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper=PAPER)

    def b_easy_markup_gp(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        cos = r.randint(180, 1450) * 1000
        markup = r.choice([25, 40, 50, 60, 75, 80, 100])
        gp = round(cos * markup / 100.0)
        sales = cos + gp
        if r.random() < 0.55:
            q = f"{comp} sells goods at a constant mark-up of {markup}% on cost. If Cost of Sales is {fmt_rand(cos)}, calculate Sales."
            ans, wrs = acc_rand_distractors(sales, 0, custom_vals=[gp, cos - gp, round(cos / (1 - markup / 100.0)) if markup < 100 else cos * 3, sales * 0.5])
            exp = f"Gross Profit = {markup}% × {fmt_rand(cos)} = {fmt_rand(gp)}; Sales = {fmt_rand(cos)} + {fmt_rand(gp)} = {ans}."
        else:
            q = f"{comp} recorded Sales of {fmt_rand(sales)} using a uniform {markup}% mark-up on cost of sales. Calculate Cost of Sales."
            ans, wrs = acc_rand_distractors(cos, 0, custom_vals=[round(sales * (1 - markup / 100.0)), gp, sales + gp, round(sales * (markup / 100.0))])
            exp = f"Cost of Sales = {fmt_rand(sales)} × 100 / {100 + markup} = {ans}."
        return add_q("easy", "Gross Profit & Mark-up", q, ans, wrs, exp, "Routine Procedures")

    def b_easy_op_profit_and_npat(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        gp = r.randint(850, 2600) * 1000
        other_inc = r.randint(40, 180) * 1000
        op_exp = r.randint(420, 1400) * 1000
        int_exp = r.randint(35, 160) * 1000
        op_prof = gp + other_inc - op_exp
        npbt = op_prof - int_exp
        if r.random() < 0.5:
            q = (
                f"In the Statement of Comprehensive Income of {comp}, Gross Profit is {fmt_rand(gp)}, Other Operating Income is {fmt_rand(other_inc)}, "
                f"Operating Expenses total {fmt_rand(op_exp)}, and Interest Expense is {fmt_rand(int_exp)}. Calculate Operating Profit."
            )
            ans, wrs = acc_rand_distractors(op_prof, 0, custom_vals=[npbt, gp - op_exp, gp + op_exp - other_inc, op_prof + int_exp])
            exp = f"Operating Profit = GP ({fmt_rand(gp)}) + Other Income ({fmt_rand(other_inc)}) - Operating Expenses ({fmt_rand(op_exp)}) = {ans} (before interest)."
        else:
            q = (
                f"{comp} achieved Operating Profit of {fmt_rand(op_prof)}, earned Interest Income of {fmt_rand(int_exp // 2)}, "
                f"and incurred Interest Expense of {fmt_rand(int_exp)}. Calculate Net Profit Before Tax."
            )
            int_inc = int_exp // 2
            npbt_val = op_prof + int_inc - int_exp
            ans, wrs = acc_rand_distractors(npbt_val, 0, custom_vals=[op_prof - int_exp, op_prof + int_inc + int_exp, op_prof - int_inc + int_exp, op_prof])
            exp = f"NPBT = Operating Profit ({fmt_rand(op_prof)}) + Interest Income ({fmt_rand(int_inc)}) - Interest Expense ({fmt_rand(int_exp)}) = {ans}."
        return add_q("easy", "Income Statement Totals", q, ans, wrs, exp, "Routine Procedures")

    def b_easy_bs_classification(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        amt = r.randint(15, 250) * 1000
        cases = [
            (f"Prepaid insurance of {fmt_rand(amt)} paid in advance for the next financial year", "Trade and other receivables",
             ["Trade and other payables", "Non-current liabilities", "Property, plant and equipment", "Cash and cash equivalents", "Retained income"]),
            (f"Accrued expenses (water and electricity owing at year-end) of {fmt_rand(amt)}", "Trade and other payables",
             ["Trade and other receivables", "Non-current assets", "Cash and cash equivalents", "Other operating income", "Current portion of receivables"]),
            (f"Fixed deposit of {fmt_rand(amt)} maturing within 4 months after the Statement of Financial Position date", "Cash and cash equivalents",
             ["Financial assets (non-current)", "Inventories", "Trade and other payables", "Shareholders' equity", "Intangible assets"]),
            (f"Income received in advance (deferred rental income) of {fmt_rand(amt)}", "Trade and other payables",
             ["Trade and other receivables", "Cash and cash equivalents", "Non-current liabilities", "Other financial assets", "Inventories"]),
            (f"Capital repayment portion of a mortgage loan due within the next 12 months ({fmt_rand(amt)})", "Short-term portion of loan (Current liabilities)",
             ["Non-current liabilities", "Trade and other receivables", "Cash and cash equivalents", "Other financial assets", "Ordinary share capital"]),
        ]
        desc, corr, wrs = r.choice(cases)
        q = f"In the Statement of Financial Position of {comp}, under which line item is {desc} disclosed?"
        exp = f"Under IFRS and CAPS Grade 12 formatting, {desc} is presented under {corr}."
        return add_q("easy", "Balance Sheet Classification", q, corr, wrs, exp, "Comprehension")

    # ── MEDIUM POOL ───────────────────────────────────────────────────────────
    def b_med_yearend_adjustments(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        mode = r.choice(["prepaid_exp", "accrued_exp", "prov_bad_debts", "accrued_inc"])
        if mode == "prepaid_exp":
            tb_val = r.randint(24, 96) * 1000
            months_prepaid = r.choice([2, 3, 4])
            monthly = r.randint(15, 65) * 100
            prepaid = monthly * months_prepaid
            tb_val = monthly * (12 + months_prepaid)
            is_val = tb_val - prepaid
            q = (
                f"{comp}'s Pre-adjustment Trial Balance shows Insurance of {fmt_rand(tb_val)}. "
                f"Insurance is paid monthly at {fmt_rand(monthly)} per month, and covers {12 + months_prepaid} months including {months_prepaid} months of the new year. "
                f"Calculate the Insurance expense recognised in the Income Statement."
            )
            ans, wrs = acc_rand_distractors(is_val, 0, custom_vals=[tb_val + prepaid, prepaid, tb_val, is_val - prepaid])
            exp = f"Prepaid expense = {months_prepaid} × {fmt_rand(monthly)} = {fmt_rand(prepaid)}. Income Statement Insurance = {fmt_rand(tb_val)} - {fmt_rand(prepaid)} = {ans}."
        elif mode == "accrued_exp":
            paid_m = r.choice([10, 11])
            monthly = r.randint(25, 110) * 100
            tb_val = monthly * paid_m
            accrued = monthly * (12 - paid_m)
            is_val = tb_val + accrued
            rem_m = 12 - paid_m
            rem_lbl = "month" if rem_m == 1 else "months"
            q = (
                f"{comp}'s Pre-adjustment Trial Balance lists Telephone at {fmt_rand(tb_val)}, representing only {paid_m} months' accounts paid. "
                f"The remaining {rem_m} {rem_lbl} at {fmt_rand(monthly)} per month remain owing. Calculate the final Telephone expense in the Income Statement."
            )
            ans, wrs = acc_rand_distractors(is_val, 0, custom_vals=[tb_val - accrued, accrued, tb_val, is_val + accrued])
            exp = f"Accrued expense = {fmt_rand(accrued)}. Income Statement = {fmt_rand(tb_val)} + {fmt_rand(accrued)} = {ans}."
        elif mode == "prov_bad_debts":
            debtors = r.randint(180, 650) * 1000
            rate = r.choice([4, 5, 6])
            new_prov = round(debtors * rate / 100.0)
            old_prov = new_prov + r.randint(-9, 9) * 1000
            if old_prov == new_prov:
                old_prov += 3000
            diff = new_prov - old_prov
            q = (
                f"{comp} has Net Debtors Control of {fmt_rand(debtors)} at year-end, with an existing Provision for Bad Debts of {fmt_rand(old_prov)}. "
                f"The provision must be adjusted to {rate}% of debtors. "
                f"Calculate the Provision for Bad Debts adjustment (positive = Operating Expense; negative = Operating Income)."
            )
            ans, wrs = acc_rand_distractors(diff, 0, allow_negative=True, custom_vals=[-diff, new_prov, old_prov, diff * 2.0])
            exp = f"New provision = {rate}% × {fmt_rand(debtors)} = {fmt_rand(new_prov)}. Adjustment = {fmt_rand(new_prov)} - {fmt_rand(old_prov)} = {ans}."
        else:
            tb_inc = r.randint(60, 180) * 1000
            accrued = r.randint(8, 36) * 1000
            is_val = tb_inc + accrued
            q = (
                f"{comp}'s Trial Balance records Commission Income of {fmt_rand(tb_inc)}. "
                f"At year-end, commission earned but not yet received totals {fmt_rand(accrued)}. "
                f"Calculate the total Commission Income in the Income Statement."
            )
            ans, wrs = acc_rand_distractors(is_val, 0, custom_vals=[tb_inc - accrued, accrued, tb_inc, is_val + accrued])
            exp = f"Accrued income is added under the matching principle: {fmt_rand(tb_inc)} + {fmt_rand(accrued)} = {ans}."
        return add_q("medium", "Year-End Adjustments", q, ans, wrs, exp, "Application")

    def b_med_depreciation_schedule(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        method = r.choice(["straight_line", "dim_bal"])
        rate = r.choice([10, 15, 20, 25])
        old_cost = r.randint(300, 900) * 1000
        old_acc = round(old_cost * r.uniform(0.25, 0.55) / 1000) * 1000
        new_cost = r.randint(120, 420) * 1000
        months_new = r.choice([3, 4, 6, 8, 9])

        if method == "straight_line":
            dep_old = round(old_cost * rate / 100.0)
            dep_new = round(new_cost * (rate / 100.0) * (months_new / 12.0))
            m_txt = f"{rate}% p.a. on cost"
        else:
            cv_old = old_cost - old_acc
            dep_old = round(cv_old * rate / 100.0)
            dep_new = round(new_cost * (rate / 100.0) * (months_new / 12.0))
            m_txt = f"{rate}% p.a. on diminishing carrying value"

        tot_dep = dep_old + dep_new
        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": f"{comp}: Equipment Schedule",
                "headers": ["Asset Component", "Cost", "Acc. Dep (Start)"],
                "rows": [
                    ["Existing equipment (12 mo)", fmt_rand(old_cost), fmt_rand(old_acc)],
                    [f"New addition ({months_new} mo)", fmt_rand(new_cost), "R0"],
                ],
            },
        } if r.random() < 0.4 else None
        q = (
            f"{comp} owns existing equipment costing {fmt_rand(old_cost)} (accumulated depreciation at start: {fmt_rand(old_acc)}) "
            f"and purchased additional equipment costing {fmt_rand(new_cost)} with {months_new} months remaining in the financial year. "
            f"Depreciation is written off at {m_txt}. Calculate total depreciation for the year (to the nearest Rand)."
        )
        ans, wrs = acc_rand_distractors(
            tot_dep, 0,
            custom_vals=[dep_old + round(new_cost * rate / 100.0), dep_old, round((old_cost + new_cost) * rate / 100.0), tot_dep - dep_new],
        )
        exp = f"Old equipment dep = {fmt_rand(dep_old)}; new addition ({months_new}/12 year) = {fmt_rand(dep_new)}. Total = {ans}."
        return add_q("medium", "Depreciation with Mid-Year Additions", q, ans, wrs, exp, "Application", diag)

    # ── HARD POOL ─────────────────────────────────────────────────────────────
    def b_hard_asset_disposal(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        cost = r.randint(180, 620) * 1000
        acc_start = round(cost * r.uniform(0.35, 0.65) / 1000) * 1000
        cv_start = cost - acc_start
        rate = r.choice([10, 15, 20])
        months_used = r.choice([3, 4, 6, 8, 9])
        dim_bal = r.random() < 0.5
        if dim_bal:
            dep_curr = round(cv_start * (rate / 100.0) * (months_used / 12.0))
            m_desc = f"{rate}% p.a. on diminishing balance"
        else:
            dep_curr = round(cost * (rate / 100.0) * (months_used / 12.0))
            m_desc = f"{rate}% p.a. on cost price"
        cv_sale = cv_start - dep_curr
        delta = r.randint(-28, 32) * 1000
        if abs(delta) < 3000:
            delta = 9000
        proceeds = max(10000, cv_sale + delta)
        pnl = proceeds - cv_sale  # positive = Profit, negative = Loss

        diag = {
            "type": "accounting_t_account",
            "config": {
                "title": "Asset Disposal",
                "debit": [["Vehicles (Cost)", fmt_rand(cost)]],
                "credit": [
                    ["Acc. Dep (Start)", fmt_rand(acc_start)],
                    [f"Dep ({months_used} mo)", "?"],
                    ["Bank (Proceeds)", fmt_rand(proceeds)],
                ],
            },
        } if r.random() < 0.45 else None

        q = (
            f"{comp} sold a delivery vehicle after {months_used} months of the financial year for {fmt_rand(proceeds)} cash. "
            f"The vehicle originally cost {fmt_rand(cost)} and had accumulated depreciation of {fmt_rand(acc_start)} at the start of the year. "
            f"Depreciation is written off at {m_desc}. Calculate the Profit or Loss on disposal (positive = profit; negative = loss)."
        )
        ans, wrs = acc_rand_distractors(
            pnl, 0, allow_negative=True,
            custom_vals=[-pnl, proceeds - cv_start, round(proceeds - (cv_start - dep_curr * 12 / months_used)), pnl + dep_curr, pnl - dep_curr],
        )
        exp = f"Current year dep = {fmt_rand(dep_curr)}; carrying value at sale = {fmt_rand(cv_start)} - {fmt_rand(dep_curr)} = {fmt_rand(cv_sale)}. Proceeds ({fmt_rand(proceeds)}) - CV ({fmt_rand(cv_sale)}) = {ans}."
        return add_q("hard", "Asset Disposal Profit / Loss", q, ans, wrs, exp, "Analysis", diag)

    def b_hard_rent_escalation_and_prepaid(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        base_rent = r.randint(35, 140) * 200
        esc_pct = r.choice([10, 15, 20])
        esc_rent = round(base_rent * (1.0 + esc_pct / 100.0))
        # Financial year: 6 months old rent, 6 months escalated rent; tenant paid 1 month IN ADVANCE (13 months total)
        m_pre = r.choice([1, 2])
        m_old = r.choice([5, 6, 7])
        m_new_in_yr = 12 - m_old
        total_received_tb = m_old * base_rent + (m_new_in_yr + m_pre) * esc_rent
        true_is_rent = m_old * base_rent + m_new_in_yr * esc_rent
        pre_lbl = "month" if m_pre == 1 else "months"
        q = (
            f"{comp}'s Trial Balance records Rent Income received of {fmt_rand(total_received_tb)}, which includes rent received "
            f"for {m_pre} {pre_lbl} of the NEXT financial year. Rent increased by {esc_pct}% after the first {m_old} months of the financial year. "
            f"Calculate the exact Rent Income to be recognised in the current year's Income Statement."
        )
        ans, wrs = acc_rand_distractors(
            true_is_rent, 0,
            custom_vals=[total_received_tb, total_received_tb - m_pre * base_rent, round(total_received_tb * 12 / (12 + m_pre)), m_pre * esc_rent],
        )
        exp = f"Let initial monthly rent = x. {m_old}x + {m_new_in_yr + m_pre}({1 + esc_pct / 100:.2f}x) = {fmt_rand(total_received_tb)} -> x = {fmt_rand(base_rent)}, new rent = {fmt_rand(esc_rent)}. IS Rent = {fmt_rand(total_received_tb)} - {m_pre}×{fmt_rand(esc_rent)} = {ans}."
        return add_q("hard", "Rent Escalation & Deferred Adjustment", q, ans, wrs, exp, "Analysis")

    def b_hard_loan_capitalised_interest(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        open_bal = r.randint(450, 1600) * 1000
        repay_mo = r.randint(12, 36) * 1000
        repay_yr = repay_mo * 12
        cap_int = r.randint(48, 165) * 1000
        close_bal = open_bal + cap_int - repay_yr
        if close_bal <= 100000:
            open_bal += 300000
            close_bal = open_bal + cap_int - repay_yr
        next_yr_cap_red = r.randint(80, 180) * 1000
        q = (
            f"{comp}'s mortgage loan statement shows an opening balance of {fmt_rand(open_bal)}, total monthly instalments paid "
            f"during the year of {fmt_rand(repay_yr)} (including capitalised interest), and a closing balance of {fmt_rand(close_bal)}. "
            f"Calculate the interest expense capitalised onto the loan for the year."
        )
        ans, wrs = acc_rand_distractors(
            cap_int, 0,
            custom_vals=[repay_yr - (open_bal - close_bal) + 20000, open_bal - close_bal, repay_yr + close_bal - open_bal - 20000, abs(close_bal - open_bal)],
        )
        exp = f"Loan reduction = {fmt_rand(open_bal)} - {fmt_rand(close_bal)} = {fmt_rand(open_bal - close_bal)}. Capitalised interest = Total paid ({fmt_rand(repay_yr)}) - Principal reduction = {ans}."
        return add_q("hard", "Loan Statement Interest Capitalised", q, ans, wrs, exp, "Analysis")

    def b_hard_fixed_asset_cv_recon(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        open_cost = r.randint(800, 2400) * 1000
        open_acc = r.randint(250, 750) * 1000
        open_cv = open_cost - open_acc
        additions = r.randint(150, 480) * 1000
        disp_cv = r.randint(60, 180) * 1000
        dep_yr = r.randint(95, 240) * 1000
        close_cv = open_cv + additions - disp_cv - dep_yr
        q = (
            f"From {comp}'s Tangible Assets Note for Vehicles: Opening Cost is {fmt_rand(open_cost)}, Opening Accumulated Depreciation is {fmt_rand(open_acc)}, "
            f"Additions at cost are {fmt_rand(additions)}, Disposals at carrying value are {fmt_rand(disp_cv)}, and Depreciation for the year is {fmt_rand(dep_yr)}. "
            f"Calculate the Closing Carrying Value at year-end."
        )
        ans, wrs = acc_rand_distractors(
            close_cv, 0,
            custom_vals=[close_cv + disp_cv, close_cv + dep_yr, open_cost + additions - disp_cv - dep_yr, close_cv - additions],
        )
        exp = f"Opening CV = {fmt_rand(open_cv)}. Closing CV = {fmt_rand(open_cv)} + {fmt_rand(additions)} - {fmt_rand(disp_cv)} - {fmt_rand(dep_yr)} = {ans}."
        return add_q("hard", "Fixed Assets Note Reconciliation", q, ans, wrs, exp, "Analysis")

    builders = {
        "easy": [b_easy_markup_gp, b_easy_markup_gp, b_easy_markup_gp, b_easy_op_profit_and_npat, b_easy_op_profit_and_npat, b_easy_bs_classification],
        "medium": [b_med_yearend_adjustments, b_med_yearend_adjustments, b_med_yearend_adjustments, b_med_depreciation_schedule, b_med_depreciation_schedule],
        "hard": [b_hard_asset_disposal, b_hard_rent_escalation_and_prepaid, b_hard_loan_capitalised_interest, b_hard_fixed_asset_cv_recon],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/accounting/paper1_acc_financial_statements.json"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {out_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
