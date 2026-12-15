"""Grade 10 Accounting — Year-End Adjustments and Financial Statements (Paper 1, Term 3)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from acc10_common import (  # noqa: E402
    HIGH,
    LOW,
    MID,
    Acc10Bank,
    fmt_fixed,
    fmt_num,
    fmt_rand,
    memo,
    numeric_distractors,
    rand_distractors,
)

bank = Acc10Bank(
    filename="paper1_acc10_year_end_adjustments_financial_statements.json",
    prefix="acc10_fs",
    topic_name="Year-End Adjustments and Financial Statements",
    paper="Paper 1",
    term=3,
    default_seed=504,
)

# ---------------------------------------------------------------------------
# EASY (Lower Order)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Depreciation", LOW, weight=3.5)
def easy_straight_line_depreciation(rng):
    cost = rng.randrange(40000, 280000, 10000)
    rate = rng.choice([10, 15, 20, 25])
    dep = cost * (rate / 100.0)
    asset = rng.choice(["delivery vehicle", "computer system", "office equipment", "machine"])
    subj = "Office equipment" if asset == "office equipment" else f"A {asset}"
    return {
        "q": f"{subj} has an original cost price of {fmt_rand(cost, 0)} and is depreciated at ${rate}\\%$ per annum on cost (straight-line method). Calculate the annual depreciation.",
        "a": fmt_rand(dep, 0),
        "wrongs": rand_distractors(dep, rng, extras=[cost - dep, dep / 2.0, dep * 2, cost * 0.05], dp=0),
        "memo": memo(
            f"Given: Cost $= {fmt_rand(cost, 0)}$, rate $= {rate}\\%$ p.a. on cost.",
            "Formula: $\\text{Depreciation} = \\text{Cost} \\times \\frac{r}{100}$.",
            f"Substitute: ${fmt_num(cost, 0)} \\times {fmt_num(rate / 100.0, 2)}$.",
            f"Answer: {fmt_rand(dep, 0)}.",
        ),
    }


@bank.archetype("easy", "Year-End Adjustments", LOW, weight=3.0)
def easy_accrued_or_prepaid_expense(rng):
    monthly = rng.randrange(1200, 5000, 200)
    months_paid = rng.choice([10, 11, 13, 14])
    paid_tot = monthly * months_paid
    if months_paid < 12:
        accrued = monthly * (12 - months_paid)
        return {
            "q": f"Rent Expense in the Pre-Adjustment Trial Balance is {fmt_rand(paid_tot, 0)}, covering ${months_paid}$ months of the 12-month financial year. Calculate the Accrued Expense (rent still owed) at year-end.",
            "a": fmt_rand(accrued, 0),
            "wrongs": rand_distractors(accrued, rng, extras=[monthly * 12, paid_tot, accrued * 2, monthly / 2.0], dp=0),
            "memo": memo(
                f"Given: Paid {fmt_rand(paid_tot, 0)} for ${months_paid}$ months (${fmt_rand(monthly, 0)}$/month).",
                "Accrued Expense: Unpaid months $= 12 - " + str(months_paid) + "$.",
                f"Calculate: ${12 - months_paid} \\times {fmt_num(monthly, 0)}$.",
                f"Answer: {fmt_rand(accrued, 0)}.",
            ),
        }
    prepaid = monthly * (months_paid - 12)
    return {
        "q": f"Insurance paid during the year totals {fmt_rand(paid_tot, 0)}, which includes ${months_paid}$ months at the same monthly premium. Calculate the Prepaid Expense at year-end (for a 12-month year).",
        "a": fmt_rand(prepaid, 0),
        "wrongs": rand_distractors(prepaid, rng, extras=[monthly * 12, paid_tot, prepaid * 2, monthly / 2.0], dp=0),
        "memo": memo(
            f"Given: Paid {fmt_rand(paid_tot, 0)} for ${months_paid}$ months (${fmt_rand(monthly, 0)}$/month).",
            "Prepaid Expense: Extra months $= " + str(months_paid) + " - 12$.",
            f"Calculate: ${months_paid - 12} \\times {fmt_num(monthly, 0)}$.",
            f"Answer: {fmt_rand(prepaid, 0)}.",
        ),
    }


@bank.archetype("easy", "Trading Stock Deficit", LOW, weight=2.5)
def easy_trading_stock_deficit(rng):
    ledger_s = rng.randrange(25000, 90000, 1000)
    phys_s = ledger_s - rng.randrange(800, 6000, 200)
    deficit = ledger_s - phys_s
    return {
        "q": f"The Trading Stock account in the Pre-Adjustment Trial Balance shows {fmt_rand(ledger_s, 0)}, while a physical stocktake at year-end counts {fmt_rand(phys_s, 0)}. Calculate the Trading Stock Deficit.",
        "a": fmt_rand(deficit, 0),
        "wrongs": rand_distractors(deficit, rng, extras=[ledger_s, phys_s, deficit * 2, deficit / 2.0], dp=0),
        "memo": memo(
            f"Given: Ledger $= {fmt_rand(ledger_s, 0)}$, Physical count $= {fmt_rand(phys_s, 0)}$.",
            "Formula: $\\text{Deficit} = \\text{Ledger balance} - \\text{Physical stocktake}$.",
            f"Calculate: ${fmt_num(ledger_s, 0)} - {fmt_num(phys_s, 0)}$.",
            f"Answer: {fmt_rand(deficit, 0)}.",
        ),
    }


@bank.archetype("easy", "Financial Statement Ratios", LOW, weight=2.5)
def easy_current_ratio_calc(rng):
    ca = rng.randrange(40000, 180000, 5000)
    cl = rng.randrange(20000, 90000, 5000)
    ratio = ca / cl
    return {
        "q": f"A sole trader's Balance Sheet shows Current Assets of {fmt_rand(ca, 0)} and Current Liabilities of {fmt_rand(cl, 0)}. Calculate the Current Ratio (to 2 decimal places).",
        "a": f"${fmt_fixed(ratio, 2)} : 1$",
        "wrongs": [
            f"$1 : {fmt_fixed(ratio, 2)}$",
            f"${fmt_fixed(ratio * 2, 2)} : 1$",
            f"${fmt_fixed(ratio / 2.0, 2)} : 1$",
            f"${fmt_fixed(cl / ca, 2)} : 1$",
            f"${fmt_fixed(ratio + 0.5, 2)} : 1$",
            f"${fmt_fixed(max(0.1, ratio - 0.5), 2)} : 1$",
        ],
        "memo": memo(
            f"Given: Current Assets $= \\text{{R}}{fmt_num(ca, 0)}$, Current Liabilities $= \\text{{R}}{fmt_num(cl, 0)}$.",
            "Formula: $\\text{Current Ratio} = \\text{Current Assets} : \\text{Current Liabilities}$.",
            f"Substitute: $\\frac{{{ca}}}{{{cl}}} : 1$.",
            f"Answer: ${fmt_fixed(ratio, 2)} : 1$.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Middle Order)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Depreciation", MID, weight=3.5)
def med_diminishing_balance_depreciation(rng):
    cost = rng.randrange(80000, 300000, 10000)
    accum = rng.randrange(15000, cost // 2, 5000)
    carrying = cost - accum
    rate = rng.choice([10, 15, 20, 25])
    dep = carrying * (rate / 100.0)
    return {
        "q": f"Equipment has a cost price of {fmt_rand(cost, 0)} and accumulated depreciation of {fmt_rand(accum, 0)} at the start of the year. Depreciation is calculated at ${rate}\\%$ per annum on the diminishing-balance (carrying value) method. Calculate the depreciation for the year.",
        "a": fmt_rand(dep, 0),
        "wrongs": rand_distractors(dep, rng, extras=[cost * (rate / 100.0), carrying, accum * (rate / 100.0), dep * 2], dp=0),
        "memo": memo(
            f"Given: Cost $= {fmt_rand(cost, 0)}$, Accum. Dep. $= {fmt_rand(accum, 0)}$, Carrying Value $= {fmt_rand(carrying, 0)}$.",
            "Formula: $\\text{Depreciation} = (\\text{Cost} - \\text{Accum. Dep.}) \\times \\frac{r}{100}$.",
            f"Substitute: ${fmt_num(carrying, 0)} \\times {fmt_num(rate / 100.0, 2)}$.",
            f"Answer: {fmt_rand(dep, 0)}.",
        ),
    }


@bank.archetype("medium", "Year-End Adjustments", MID, weight=3.5)
def med_bad_debts_plus_provision_or_net_debtors(rng):
    # Bad debts written off from Debtors Control + extra adjustment
    debtors_pre = rng.randrange(25000, 95000, 1000)
    extra_bad = rng.randrange(800, 4500, 100)
    net_debtors = debtors_pre - extra_bad
    return {
        "q": f"Debtors Control in the Pre-Adjustment Trial Balance is {fmt_rand(debtors_pre, 0)}. A debtor owing {fmt_rand(extra_bad, 0)} is declared insolvent and must be written off as irrecoverable. What net Debtors Control amount appears under Trade and Other Receivables in the Balance Sheet?",
        "a": fmt_rand(net_debtors, 0),
        "wrongs": rand_distractors(net_debtors, rng, extras=[debtors_pre + extra_bad, debtors_pre, extra_bad, net_debtors - extra_bad], dp=0),
        "memo": memo(
            f"Given: Pre-adjustment Debtors $= {fmt_rand(debtors_pre, 0)}$, Bad debts written off $= {fmt_rand(extra_bad, 0)}$.",
            "Adjustment: Dr Bad Debts; Cr Debtors Control.",
            f"Calculate: ${fmt_num(debtors_pre, 0)} - {fmt_num(extra_bad, 0)}$.",
            f"Answer: {fmt_rand(net_debtors, 0)}.",
        ),
    }


@bank.archetype("medium", "Sole Trader Income Statement", MID, visual=True, weight=3.0)
def med_income_statement_operating_profit(rng):
    gp = rng.randrange(120000, 350000, 5000)
    other_inc = rng.randrange(8000, 35000, 1000)
    op_exp = rng.randrange(45000, gp - 15000, 5000)
    op_profit = gp + other_inc - op_exp
    return {
        "q": f"In a Sole Trader Income Statement, Gross Profit is {fmt_rand(gp, 0)}, Other Operating Income is {fmt_rand(other_inc, 0)}, and Operating Expenses total {fmt_rand(op_exp, 0)}. Calculate the Operating Profit.",
        "a": fmt_rand(op_profit, 0),
        "wrongs": rand_distractors(op_profit, rng, extras=[gp - op_exp, gp + other_inc + op_exp, op_profit - other_inc, op_profit * 1.2], dp=0),
        "memo": memo(
            f"Given: $GP = {fmt_rand(gp, 0)}$, Other Income $= {fmt_rand(other_inc, 0)}$, Expenses $= {fmt_rand(op_exp, 0)}$.",
            "Formula: $\\text{Operating Profit} = \\text{Gross Profit} + \\text{Other Operating Income} - \\text{Operating Expenses}$.",
            f"Calculate: ${fmt_num(gp, 0)} + {fmt_num(other_inc, 0)} - {fmt_num(op_exp, 0)}$.",
            f"Answer: {fmt_rand(op_profit, 0)}.",
        ),
        "diagram": {
            "type": "accounting_schedule",
            "title": "Income Statement Extract",
            "rows": [
                ["Gross Profit", fmt_rand(gp, 0)],
                ["Other Operating Income", fmt_rand(other_inc, 0)],
                ["Operating Expenses", f"({fmt_rand(op_exp, 0)})"],
            ],
        },
    }


@bank.archetype("medium", "Financial Statement Ratios", MID, weight=2.5)
def med_acid_test_ratio(rng):
    stock = rng.randrange(15000, 60000, 2500)
    debtors = rng.randrange(12000, 50000, 2500)
    cash = rng.randrange(8000, 40000, 2500)
    cl = rng.randrange(15000, 55000, 2500)
    quick_assets = debtors + cash
    acid = quick_assets / cl
    return {
        "q": f"Current Assets consist of Trading Stock {fmt_rand(stock, 0)}, Debtors {fmt_rand(debtors, 0)}, and Cash {fmt_rand(cash, 0)}. Current Liabilities are {fmt_rand(cl, 0)}. Calculate the Acid-Test Ratio (to 2 decimal places).",
        "a": f"${fmt_fixed(acid, 2)} : 1$",
        "wrongs": [
            f"${fmt_fixed((stock + debtors + cash) / cl, 2)} : 1$",
            f"$1 : {fmt_fixed(acid, 2)}$",
            f"${fmt_fixed(acid * 2, 2)} : 1$",
            f"${fmt_fixed(acid / 2.0, 2)} : 1$",
            f"${fmt_fixed(cash / cl, 2)} : 1$",
            f"${fmt_fixed(acid + 0.4, 2)} : 1$",
        ],
        "memo": memo(
            f"Given: Quick Assets (excl. stock) $= \\text{{R}}{fmt_num(debtors, 0)} + \\text{{R}}{fmt_num(cash, 0)} = \\text{{R}}{fmt_num(quick_assets, 0)}$; $CL = \\text{{R}}{fmt_num(cl, 0)}$.",
            "Formula: $\\text{Acid-Test Ratio} = (\\text{Current Assets} - \\text{Inventories}) : \\text{Current Liabilities}$.",
            f"Substitute: $\\frac{{{quick_assets}}}{{{cl}}} : 1$.",
            f"Answer: ${fmt_fixed(acid, 2)} : 1$.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Higher Order)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Depreciation", HIGH, weight=3.5)
def hard_pro_rata_months_depreciation(rng):
    cost = rng.randrange(60000, 240000, 10000)
    rate = rng.choice([10, 15, 20])
    months = rng.choice([3, 4, 6, 8, 9])
    dep = cost * (rate / 100.0) * (months / 12.0)
    return {
        "q": f"A new delivery van was purchased on credit for {fmt_rand(cost, 0)} exactly ${months}$ months before the financial year-end. Depreciation is written off at ${rate}\\%$ per annum on cost. Calculate the depreciation on this new van for the current financial year.",
        "a": fmt_rand(dep, 0),
        "wrongs": rand_distractors(dep, rng, extras=[cost * (rate / 100.0), dep * 2, dep / 2.0, cost * (rate / 100.0) * ((12 - months) / 12.0)], dp=0),
        "memo": memo(
            f"Given: Cost $= {fmt_rand(cost, 0)}$, rate $= {rate}\\%$ p.a., owned for ${months}/12$ months.",
            "Pro-rata rule: $\\text{Depreciation} = \\text{Cost} \\times \\frac{r}{100} \\times \\frac{\\text{months}}{12}$.",
            f"Calculate: ${fmt_num(cost, 0)} \\times {fmt_num(rate / 100.0, 2)} \\times \\frac{{{months}}}{{12}}$.",
            f"Answer: {fmt_rand(dep, 0)}.",
        ),
    }


@bank.archetype("hard", "Sole Trader Income Statement", HIGH, visual=True, weight=3.0)
def hard_net_profit_after_interest_and_adjustments(rng):
    op_prof = rng.randrange(80000, 250000, 5000)
    int_inc = rng.randrange(2000, 12000, 500)
    int_exp = rng.randrange(4000, 22000, 500)
    accrued_int = rng.randrange(1000, 5000, 500)
    tot_int_exp = int_exp + accrued_int
    np = op_prof + int_inc - tot_int_exp
    return {
        "q": f"Operating Profit is {fmt_rand(op_prof, 0)} and Interest Income is {fmt_rand(int_inc, 0)}. Interest on Loan in the Trial Balance is {fmt_rand(int_exp, 0)}, with {fmt_rand(accrued_int, 0)} interest still accrued (unpaid) at year-end. Calculate Net Profit for the year.",
        "a": fmt_rand(np, 0),
        "wrongs": rand_distractors(np, rng, extras=[op_prof + int_inc - int_exp, op_prof + int_inc - int_exp + accrued_int, np - int_inc, np * 1.15], dp=0),
        "memo": memo(
            f"Given: Operating Profit $= {fmt_rand(op_prof, 0)}$, Interest Inc. $= {fmt_rand(int_inc, 0)}$, Total Interest Exp. $= {fmt_rand(tot_int_exp, 0)}$.",
            "Formula: $\\text{Net Profit} = \\text{Operating Profit} + \\text{Interest Income} - \\text{Total Interest Expense}$.",
            f"Calculate: ${fmt_num(op_prof, 0)} + {fmt_num(int_inc, 0)} - {fmt_num(tot_int_exp, 0)}$.",
            f"Answer: {fmt_rand(np, 0)}.",
        ),
        "diagram": {
            "type": "accounting_schedule",
            "title": "Net Profit Reconciliation",
            "rows": [
                ["Operating Profit", fmt_rand(op_prof, 0)],
                ["Add: Interest Income", fmt_rand(int_inc, 0)],
                ["Less: Interest on Loan (Trial Balance)", f"({fmt_rand(int_exp, 0)})"],
                ["Less: Accrued Interest (Adjustment)", f"({fmt_rand(accrued_int, 0)})"],
            ],
        },
    }


@bank.archetype("hard", "Year-End Adjustments", HIGH, weight=2.5)
def hard_fixed_asset_carrying_value_note(rng):
    cost = rng.randrange(150000, 450000, 10000)
    accum_start = rng.randrange(30000, 120000, 5000)
    additions = rng.randrange(20000, 80000, 5000)
    dep_yr = rng.randrange(15000, 45000, 2500)
    carrying_end = (cost - accum_start) + additions - dep_yr
    return {
        "q": f"Vehicles note: Cost at start {fmt_rand(cost, 0)}, Accumulated Depreciation at start {fmt_rand(accum_start, 0)}, Additions at cost {fmt_rand(additions, 0)}, and Depreciation for the year {fmt_rand(dep_yr, 0)}. Calculate the Carrying Value at year-end.",
        "a": fmt_rand(carrying_end, 0),
        "wrongs": rand_distractors(carrying_end, rng, extras=[cost + additions - dep_yr, cost - accum_start - dep_yr, carrying_end + dep_yr, carrying_end * 1.2], dp=0),
        "memo": memo(
            f"Given: Carrying start $= {fmt_rand(cost - accum_start, 0)}$, Additions $= +{fmt_rand(additions, 0)}$, Depreciation $= -{fmt_rand(dep_yr, 0)}$.",
            "Tangible Assets Note: $\\text{Closing Carrying Value} = \\text{Opening Carrying Value} + \\text{Additions} - \\text{Depreciation}$.",
            f"Calculate: ${fmt_num(cost - accum_start, 0)} + {fmt_num(additions, 0)} - {fmt_num(dep_yr, 0)}$.",
            f"Answer: {fmt_rand(carrying_end, 0)}.",
        ),
    }


@bank.archetype("hard", "Financial Statement Ratios", HIGH, weight=2.5)
def hard_liquidity_solvency_evaluation(rng):
    cl = rng.randrange(40000, 85000, 5000)
    curr_mult = rng.choice([1.4, 1.5, 1.6, 1.8, 2.0])
    acid_mult = rng.choice([0.35, 0.45, 0.55, 0.60])
    ca = int(round(cl * curr_mult / 1000.0)) * 1000
    quick = int(round(cl * acid_mult / 1000.0)) * 1000
    stock = ca - quick
    curr_r = ca / cl
    acid_r = quick / cl
    return {
        "q": f"A business has a Current Ratio of ${fmt_fixed(curr_r, 2)} : 1$ (Current Assets {fmt_rand(ca, 0)}, including {fmt_rand(stock, 0)} Trading Stock) and an Acid-Test Ratio of ${fmt_fixed(acid_r, 2)} : 1$ (Current Liabilities {fmt_rand(cl, 0)}). What liquidity risk does this reveal?",
        "a": "Too much cash is tied up in slow-moving Trading Stock, leaving insufficient liquid assets to pay short-term debts promptly.",
        "wrongs": [
            "The business is insolvent because Total Assets are less than Total Liabilities.",
            "Current Liabilities are zero and the business has excess cash.",
            "Trading Stock is excluded from Current Assets in the Current Ratio.",
            "The business should buy more Trading Stock on credit immediately.",
            "Acid-Test Ratio is always higher than Current Ratio in healthy businesses.",
            "Liquidity is unrelated to short-term liabilities.",
        ],
        "memo": memo(
            f"Given: Current Ratio $= {fmt_num(curr_r, 2)}:1$, Acid-Test $= {fmt_num(acid_r, 2)}:1$ (below $1:1$).",
            "Ratio analysis: A sharp drop from Current Ratio to Acid-Test Ratio indicates over-reliance on inventory.",
            "Evaluate: Without selling stock, liquid assets cannot cover current liabilities.",
            "Answer: Too much working capital is tied up in Trading Stock.",
        ),
    }


if __name__ == "__main__":
    bank.save()
