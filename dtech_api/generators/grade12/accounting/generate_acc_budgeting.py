"""Grade 12 Accounting (Paper 2) — Budgeting (Cash Budget & Projected IS) generator."""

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
    fmt_rand,
    get_target_counts,
    make_adder,
    run_balanced_builders,
)

TOPIC_LABEL = "Budgeting"
PAPER = "Paper 2"


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper=PAPER)

    def b_easy_cash_vs_projected_is(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        amt = r.randint(15, 190) * 1000
        items = [
            (f"Depreciation on delivery vehicles of {fmt_rand(amt)}", "Projected Income Statement ONLY (non-cash item excluded from Cash Budget)",
             ["Cash Budget ONLY", "Both Cash Budget and Projected Income Statement", "Neither statement", "Debtors Collection Schedule", "Bank Reconciliation Statement"]),
            (f"Provision for bad debts adjustment of {fmt_rand(amt)}", "Projected Income Statement ONLY (non-cash item)",
             ["Cash Budget ONLY", "Both Cash Budget and Projected Income Statement", "Creditors Payment Schedule", "Cash Receipts section", "Capital Budget"]),
            (f"Purchase of a new delivery van for {fmt_rand(amt)} cash", "Cash Budget ONLY (Capital expenditure outflow, not an income statement expense)",
             ["Projected Income Statement ONLY", "Both Cash Budget and Projected Income Statement", "Debtors Collection Schedule", "Non-cash operating adjustment", "Discount allowed"]),
            (f"Cash loan capital repayment of {fmt_rand(amt)}", "Cash Budget ONLY (Financing cash outflow)",
             ["Projected Income Statement ONLY", "Both Cash Budget and Projected Income Statement", "Non-cash adjustment", "Discount received", "Bad debts expense"]),
            (f"Monthly salaries expense of {fmt_rand(amt)} paid via EFT at month-end", "Both Cash Budget and Projected Income Statement",
             ["Cash Budget ONLY", "Projected Income Statement ONLY", "Neither statement", "Asset Disposal account only", "Creditors Allowances only"]),
        ]
        desc, corr, wrs = r.choice(items)
        q = f"When preparing budgets for {comp}, where is {desc} recorded?"
        exp = f"Cash Budget tracks actual cash flows while Projected Income Statement follows accrual principles: {corr}."
        return add_q("easy", "Cash Budget vs Projected IS", q, corr, wrs, exp, "Comprehension")

    def b_easy_salary_and_cash_sales(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        if r.random() < 0.5:
            tot_sales = r.randint(240, 880) * 1000
            cash_pct = r.choice([25, 30, 35, 40, 45])
            cash_s = round(tot_sales * cash_pct / 100.0)
            q = f"{comp} projects total sales of {fmt_rand(tot_sales)} for July, of which {cash_pct}% are cash sales and the remainder are on credit. Calculate budgeted Cash Sales."
            ans, wrs = acc_rand_distractors(cash_s, 0, custom_vals=[tot_sales - cash_s, tot_sales, cash_s * 0.5, cash_s * 1.5])
            exp = f"Cash sales = {cash_pct}% × {fmt_rand(tot_sales)} = {ans}."
        else:
            old_sal = r.randint(45, 220) * 1000
            inc_pct = r.choice([6, 7, 8, 9, 10, 12])
            new_sal = round(old_sal * (1.0 + inc_pct / 100.0))
            q = f"{comp}'s monthly salaries budget for October is {fmt_rand(old_sal)}. An annual wage increase of {inc_pct}% takes effect on 1 November. Calculate budgeted salaries for November."
            ans, wrs = acc_rand_distractors(new_sal, 0, custom_vals=[new_sal - old_sal, old_sal, round(old_sal * (1.0 - inc_pct / 100.0)), new_sal + 2000])
            exp = f"November salaries = {fmt_rand(old_sal)} × (1 + {inc_pct / 100:.2f}) = {ans}."
        return add_q("easy", "Budget Line Projections", q, ans, wrs, exp, "Routine Procedures")

    # ── MEDIUM POOL ───────────────────────────────────────────────────────────
    def b_med_debtors_collection_schedule(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        tot_may = r.randint(300, 680) * 1000
        tot_jun = r.randint(320, 740) * 1000
        tot_jul = r.randint(360, 820) * 1000
        cred_pct = r.choice([60, 70, 75, 80])
        c_may = round(tot_may * cred_pct / 100.0)
        c_jun = round(tot_jun * cred_pct / 100.0)
        c_jul = round(tot_jul * cred_pct / 100.0)

        p0 = r.choice([20, 25, 30])
        disc_pct = r.choice([4, 5])
        p1 = r.choice([45, 50])
        p2 = r.choice([18, 20, 22])

        coll_jul = round(c_jul * (p0 / 100.0) * (1.0 - disc_pct / 100.0) + c_jun * (p1 / 100.0) + c_may * (p2 / 100.0))
        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": f"{comp}: Total Budgeted Sales",
                "headers": ["Month", "Total Sales", "Credit Portion"],
                "rows": [
                    ["May", fmt_rand(tot_may), fmt_rand(c_may)],
                    ["June", fmt_rand(tot_jun), fmt_rand(c_jun)],
                    ["July", fmt_rand(tot_jul), fmt_rand(c_jul)],
                ],
            },
        } if r.random() < 0.45 else None
        q = (
            f"{comp}'s Total Sales are {fmt_rand(tot_may)} (May), {fmt_rand(tot_jun)} (June), and {fmt_rand(tot_jul)} (July), "
            f"with {cred_pct}% on credit. Credit sales are collected: {p0}% in the month of sale (subject to a {disc_pct}% settlement discount), "
            f"{p1}% in the following month (30 days), and {p2}% two months later (60 days). "
            f"Calculate total cash collected from debtors in July (nearest Rand)."
        )
        ans, wrs = acc_rand_distractors(
            coll_jul, 0,
            custom_vals=[
                round(c_jul * (p0 / 100.0) + c_jun * (p1 / 100.0) + c_may * (p2 / 100.0)),
                round(tot_jul * (p0 / 100.0) * (1.0 - disc_pct / 100.0) + tot_jun * (p1 / 100.0) + tot_may * (p2 / 100.0)),
                coll_jul + round(tot_jul * (100 - cred_pct) / 100.0),
                coll_jul * 0.5,
            ],
        )
        exp = f"July credit collections = ({fmt_rand(c_jul)}×{p0}%×{1 - disc_pct / 100:.2f}) + ({fmt_rand(c_jun)}×{p1}%) + ({fmt_rand(c_may)}×{p2}%) = {ans}."
        return add_q("medium", "Debtors Collection Schedule", q, ans, wrs, exp, "Application", diag)

    def b_med_creditors_payments_from_sales(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        markup = r.choice([25, 50, 60])
        cos_base = r.randint(180, 480) * 1000
        sales_prev = round(cos_base * (1.0 + markup / 100.0))
        cred_purch_pct = r.choice([70, 75, 80, 100])
        # Stock bought to replace sales (base stock constant), paid 30 days later after 5% discount OR full
        pay_next = round(cos_base * (cred_purch_pct / 100.0))
        q = (
            f"{comp} maintains a constant trading stock base (purchases each month equal Cost of Sales) using a {markup}% mark-up on cost. "
            f"{cred_purch_pct}% of stock purchases are on credit and paid 1 month later. If August Total Sales are {fmt_rand(sales_prev)}, "
            f"calculate the cash payment to creditors in September for August stock purchases."
        )
        ans, wrs = acc_rand_distractors(
            pay_next, 0,
            custom_vals=[cos_base, round(sales_prev * cred_purch_pct / 100.0), round(sales_prev * (1.0 - markup / 100.0)), pay_next * 0.5],
        )
        exp = f"August COS (= Total Purchases) = {fmt_rand(sales_prev)} × 100/{100 + markup} = {fmt_rand(cos_base)}. Credit portion ({cred_purch_pct}%) paid in September = {ans}."
        return add_q("medium", "Payments to Creditors Budget", q, ans, wrs, exp, "Application")

    def b_med_cash_surplus_and_closing_bank(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        open_bank = r.randint(-65, 140) * 1000
        receipts = r.randint(280, 720) * 1000
        payments = r.randint(240, 690) * 1000
        surplus = receipts - payments
        close_bank = open_bank + surplus
        q = (
            f"For April, {comp} budgets total cash receipts of {fmt_rand(receipts)}, total cash payments of {fmt_rand(payments)}, "
            f"and an opening Bank balance of {fmt_rand(open_bank)}. Calculate the budgeted closing Bank balance at 30 April."
        )
        ans, wrs = acc_rand_distractors(close_bank, 0, allow_negative=True, custom_vals=[surplus, open_bank - surplus, receipts + open_bank, -close_bank])
        exp = f"Net surplus/deficit = {fmt_rand(surplus)}. Closing Bank = Opening ({fmt_rand(open_bank)}) + Net ({fmt_rand(surplus)}) = {ans}."
        return add_q("medium", "Cash Surplus & Closing Bank", q, ans, wrs, exp, "Routine Procedures")

    # ── HARD POOL ─────────────────────────────────────────────────────────────
    def b_hard_variance_analysis(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        bud = r.randint(45, 220) * 1000
        over_pct = r.choice([18, 22, 25, 30, 35])
        act = round(bud * (1.0 + over_pct / 100.0))
        item = r.choice(["Delivery vehicle fuel", "Overtime factory wages", "Water and electricity", "Telephone and data", "Advertising"])
        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": f"{comp}: Budget vs Actual Report",
                "headers": ["Expense Item", "Budgeted", "Actual"],
                "rows": [[item, fmt_rand(bud), fmt_rand(act)]],
            },
        }
        q = (
            f"Reviewing {comp}'s control report: '{item}' was budgeted at {fmt_rand(bud)}, but actual cash spent reached {fmt_rand(act)}. "
            f"Calculate the percentage overspending variance relative to budget."
        )
        ans, wrs = acc_numeric_distractors(
            over_pct, unit="%", decimals=1,
            custom_vals=[round(((act - bud) / act) * 100.0, 1), round((act / bud) * 100.0, 1), over_pct * 0.5, over_pct * 2.0],
        )
        exp = f"Variance = ({fmt_rand(act)} - {fmt_rand(bud)}) / {fmt_rand(bud)} × 100 = {over_pct:.1f}% overspent."
        return add_q("hard", "Budget Variance & Control", q, ans, wrs, exp, "Analysis", diag)

    def b_hard_backsolve_sales_from_receipts(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        cred_pct = r.choice([60, 70, 75, 80])
        col_pct = r.choice([25, 40, 50])
        tot_sales = r.randint(250, 800) * 1000
        receipt = round(tot_sales * (cred_pct / 100.0) * (col_pct / 100.0))
        q = (
            f"{comp}'s cash budget shows that {col_pct}% of April's CREDIT sales were collected one month later in May, "
            f"bringing in exactly {fmt_rand(receipt)}. Credit sales represent {cred_pct}% of Total Sales. "
            f"Deduce April's Total Budgeted Sales (nearest Rand)."
        )
        ans, wrs = acc_rand_distractors(
            tot_sales, 0,
            custom_vals=[round(tot_sales * cred_pct / 100.0), round(receipt / (col_pct / 100.0)), round(receipt / (cred_pct / 100.0)), tot_sales * 0.5],
        )
        exp = f"April Credit Sales = {fmt_rand(receipt)} / {col_pct / 100:.2f} = {fmt_rand(tot_sales * cred_pct / 100.0)}. Total Sales = Credit Sales / {cred_pct / 100:.2f} = {ans}."
        return add_q("hard", "Back-Solving Budgeted Sales", q, ans, wrs, exp, "Analysis")

    def b_hard_loan_repayment_and_interest_budget(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        loan_bal = r.randint(360, 1200) * 1000
        repay = r.randint(60, 240) * 1000
        rate = r.choice([10, 12, 14])
        new_bal = loan_bal - repay
        mo_int_before = round(loan_bal * (rate / 100.0) / 12.0)
        mo_int_after = round(new_bal * (rate / 100.0) / 12.0)
        saving = mo_int_before - mo_int_after
        if r.random() < 0.5:
            q = (
                f"{comp} owes {fmt_rand(loan_bal)} at {rate}% p.a. simple monthly interest (paid monthly). "
                f"On 1 June, {comp} budgets to repay {fmt_rand(repay)} of the loan capital. "
                f"Calculate the budgeted monthly interest payment for June."
            )
            ans, wrs = acc_rand_distractors(mo_int_after, 0, custom_vals=[mo_int_before, saving, round(new_bal * rate / 100.0), mo_int_after * 0.5])
            exp = f"Remaining loan capital = {fmt_rand(loan_bal)} - {fmt_rand(repay)} = {fmt_rand(new_bal)}. June interest = {fmt_rand(new_bal)} × {rate}% / 12 = {ans}."
        else:
            q = (
                f"{comp} has a loan of {fmt_rand(loan_bal)} at {rate}% p.a. and budgets a capital repayment of {fmt_rand(repay)} on 1 June. "
                f"How much monthly interest expense does {comp} save in June compared to May?"
            )
            ans, wrs = acc_rand_distractors(saving, 0, custom_vals=[mo_int_after, mo_int_before, round(repay * rate / 100.0), saving * 2.0])
            exp = f"Interest saved = repaid capital ({fmt_rand(repay)}) × {rate}% / 12 = {ans} per month."
        return add_q("hard", "Loan Interest Budget Changes", q, ans, wrs, exp, "Analysis")

    builders = {
        "easy": [b_easy_cash_vs_projected_is, b_easy_salary_and_cash_sales, b_easy_salary_and_cash_sales, b_easy_salary_and_cash_sales],
        "medium": [b_med_debtors_collection_schedule, b_med_debtors_collection_schedule, b_med_creditors_payments_from_sales, b_med_cash_surplus_and_closing_bank],
        "hard": [b_hard_variance_analysis, b_hard_backsolve_sales_from_receipts, b_hard_loan_repayment_and_interest_budget],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/accounting/paper2_acc_budgeting.json"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {out_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
