"""Grade 10 Accounting — General Ledger and Trial Balance (Paper 1, Terms 1–2)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from acc10_common import (  # noqa: E402
    HIGH,
    LOW,
    MID,
    Acc10Bank,
    fmt_num,
    fmt_rand,
    memo,
    rand_distractors,
)

bank = Acc10Bank(
    filename="paper1_acc10_general_ledger_trial_balance.json",
    prefix="acc10_gl",
    topic_name="General Ledger and Trial Balance",
    paper="Paper 1",
    term=1,
    default_seed=503,
)

# ---------------------------------------------------------------------------
# EASY (Lower Order)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Debit and Credit Rules", LOW)
def easy_normal_balance_dead_clic(rng):
    accounts = [
        ("Vehicles (Asset)", "Debit", "Assets increase on the Debit side (DEAD)."),
        ("Trading Stock (Asset)", "Debit", "Assets increase on the Debit side (DEAD)."),
        ("Debtors Control (Asset)", "Debit", "Assets increase on the Debit side (DEAD)."),
        ("Drawings (reduces Equity)", "Debit", "Drawings increase on the Debit side (DEAD)."),
        ("Electricity Expense", "Debit", "Expenses increase on the Debit side (DEAD)."),
        ("Capital (Owner's Equity)", "Credit", "Capital/Equity increases on the Credit side (CLIC)."),
        ("Creditors Control (Liability)", "Credit", "Liabilities increase on the Credit side (CLIC)."),
        ("Sales (Income)", "Credit", "Income increases on the Credit side (CLIC)."),
        ("Rent Income", "Credit", "Income increases on the Credit side (CLIC)."),
    ]
    acct, side, why = rng.choice(accounts)
    opp = "Credit" if side == "Debit" else "Debit"
    return {
        "q": f"In the General Ledger and Trial Balance, on which side does {acct} normally have a balance / increase?",
        "a": f"{side} side",
        "wrongs": [
            f"{opp} side",
            "Neither side (always R0)",
            "Both Debit and Credit equally",
            "Only in the Debtors Journal",
            "Only in the Balance Sheet section after closing",
            "Alternates every month",
        ],
        "memo": memo(f"Given: Account = {acct}.", "DEAD CLIC rule: Debits = Expenses, Assets, Drawings; Credits = Liabilities, Income, Capital.", why, f"Answer: {side} side."),
    }


@bank.archetype("easy", "General Ledger Accounts", LOW, visual=True, weight=3.5)
def easy_balance_simple_t_account(rng):
    open_b = rng.randrange(5000, 30000, 500)
    crj_tot = rng.randrange(4000, 25000, 500)
    cpj_tot = rng.randrange(3000, open_b + crj_tot - 1000, 500)
    close_b = open_b + crj_tot - cpj_tot
    return {
        "q": f"The Bank T-account has an opening Debit balance of {fmt_rand(open_b, 0)}, CRJ total receipts of {fmt_rand(crj_tot, 0)}, and CPJ total payments of {fmt_rand(cpj_tot, 0)}. Calculate the closing balance carried down.",
        "a": fmt_rand(close_b, 0),
        "wrongs": rand_distractors(close_b, rng, extras=[open_b + crj_tot + cpj_tot, open_b + crj_tot, cpj_tot, close_b * 2], dp=0),
        "memo": memo(
            f"Given: Dr $= {fmt_rand(open_b, 0)} + {fmt_rand(crj_tot, 0)}$, Cr $= {fmt_rand(cpj_tot, 0)}$.",
            "Balancing: $\\text{Closing balance} = \\text{Total Debits} - \\text{Total Credits}$.",
            f"Calculate: ${fmt_num(open_b + crj_tot, 0)} - {fmt_num(cpj_tot, 0)}$.",
            f"Answer: {fmt_rand(close_b, 0)}.",
        ),
        "diagram": {
            "type": "accounting_t_account",
            "account": "Bank",
            "debits": [["Balance b/d", fmt_rand(open_b, 0)], ["Total Receipts (CRJ)", fmt_rand(crj_tot, 0)]],
            "credits": [["Total Payments (CPJ)", fmt_rand(cpj_tot, 0)]],
        },
    }


@bank.archetype("easy", "Account Classification", LOW)
def easy_balance_sheet_vs_nominal(rng):
    bs = ["Land and Buildings", "Vehicles", "Equipment", "Trading Stock", "Bank", "Capital", "Loan: Nedbank", "Creditors Control"]
    nom = ["Sales", "Cost of Sales", "Salaries and Wages", "Rent Income", "Water and Electricity", "Discount Allowed", "Stationery"]
    is_bs = rng.choice([True, False])
    acct = rng.choice(bs if is_bs else nom)
    ans = "Balance Sheet Accounts section" if is_bs else "Nominal Accounts section"
    wrong_sec = "Nominal Accounts section" if is_bs else "Balance Sheet Accounts section"
    return {
        "q": f"In the General Ledger and Trial Balance, in which section is the account '{acct}' classified?",
        "a": ans,
        "wrongs": [
            wrong_sec,
            "Cash Receipts Journal only",
            "Bank Reconciliation Statement",
            "Petty Cash section",
            "Debtors Allowances section",
            "Post-closing section only",
        ],
        "memo": memo(
            f"Given: Account = {acct}.",
            "Classification: Balance Sheet = Assets, Owner's Equity, Liabilities; Nominal = Income and Expenses.",
            f"Identify: {acct} belongs in the {ans}.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("easy", "Trial Balance", LOW, term=2, weight=3.0)
def easy_trial_balance_missing_entry(rng):
    bank_b = rng.randrange(15000, 60000, 1000)
    stock_b = rng.randrange(20000, 80000, 1000)
    equip_b = rng.randrange(10000, 50000, 1000)
    cred_b = rng.randrange(8000, 30000, 1000)
    tot_dr = bank_b + stock_b + equip_b
    cap_b = tot_dr - cred_b
    return {
        "q": f"A simplified Trial Balance lists Debit balances: Equipment {fmt_rand(equip_b, 0)}, Trading Stock {fmt_rand(stock_b, 0)}, Bank {fmt_rand(bank_b, 0)}; and Credit balance: Creditors Control {fmt_rand(cred_b, 0)}. Calculate the missing Capital credit balance.",
        "a": fmt_rand(cap_b, 0),
        "wrongs": rand_distractors(cap_b, rng, extras=[tot_dr, tot_dr + cred_b, cap_b * 2, cap_b - cred_b], dp=0),
        "memo": memo(
            f"Given: Total Debits $= {fmt_rand(tot_dr, 0)}$, Creditors $= {fmt_rand(cred_b, 0)}$.",
            "Trial Balance rule: Total Debits $=$ Total Credits.",
            f"Calculate: $\\text{{Capital}} = {fmt_num(tot_dr, 0)} - {fmt_num(cred_b, 0)}$.",
            f"Answer: {fmt_rand(cap_b, 0)}.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Middle Order)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "General Ledger Accounts", MID, term=2, visual=True, weight=3.5)
def med_trading_stock_closing_balance(rng):
    open_s = rng.randrange(15000, 50000, 1000)
    cj_p = rng.randrange(10000, 40000, 500)
    cpj_p = rng.randrange(5000, 20000, 500)
    cos_sold = rng.randrange(12000, open_s + cj_p + cpj_p - 5000, 500)
    caj_ret = rng.randrange(500, 3000, 100)
    daj_cos = rng.randrange(400, 2500, 100)
    close_s = open_s + cj_p + cpj_p + daj_cos - cos_sold - caj_ret
    return {
        "q": f"Trading Stock opened at {fmt_rand(open_s, 0)}. Month entries: Cash purchases (CPJ) {fmt_rand(cpj_p, 0)}, Credit purchases (CJ) {fmt_rand(cj_p, 0)}, Cost of Sales (CRJ/DJ) {fmt_rand(cos_sold, 0)}, Returns to creditors (CAJ) {fmt_rand(caj_ret, 0)}, and Cost of goods returned by debtors (DAJ) {fmt_rand(daj_cos, 0)}. Calculate the closing Trading Stock balance.",
        "a": fmt_rand(close_s, 0),
        "wrongs": rand_distractors(close_s, rng, extras=[close_s - daj_cos, close_s + caj_ret, open_s + cj_p + cpj_p - cos_sold, close_s * 1.2], dp=0),
        "memo": memo(
            f"Given: Dr $= {fmt_rand(open_s + cj_p + cpj_p + daj_cos, 0)}$; Cr $= {fmt_rand(cos_sold + caj_ret, 0)}$.",
            "Trading Stock T-account: Debits = Opening balance + CPJ + CJ + Cost of Sales on returns (DAJ); Credits = Cost of Sales (CRJ/DJ) + CAJ.",
            f"Calculate: ${fmt_num(open_s + cj_p + cpj_p + daj_cos, 0)} - {fmt_num(cos_sold + caj_ret, 0)}$.",
            f"Answer: {fmt_rand(close_s, 0)}.",
        ),
        "diagram": {
            "type": "accounting_t_account",
            "account": "Trading Stock",
            "debits": [["Balance b/d", fmt_rand(open_s, 0)], ["Bank/Creditors", fmt_rand(cpj_p + cj_p, 0)], ["Cost of Sales (DAJ)", fmt_rand(daj_cos, 0)]],
            "credits": [["Cost of Sales", fmt_rand(cos_sold, 0)], ["Creditors (CAJ)", fmt_rand(caj_ret, 0)]],
        },
    }


@bank.archetype("medium", "Debit and Credit Rules", MID, weight=3.0)
def med_double_entry_dr_cr_pair(rng):
    amt = rng.randrange(1500, 20000, 500)
    cases = [
        (f"Bought stationery on credit for {fmt_rand(amt, 0)}.", "Dr Stationery; Cr Creditors Control", ["Dr Creditors Control; Cr Stationery", "Dr Stationery; Cr Bank", "Dr Trading Stock; Cr Creditors Control", "Dr Bank; Cr Stationery", "Dr Equipment; Cr Creditors Control", "Dr Stationery; Cr Debtors Control"]),
        (f"Owner withdrew {fmt_rand(amt, 0)} cash from the business bank account for personal use.", "Dr Drawings; Cr Bank", ["Dr Bank; Cr Drawings", "Dr Capital; Cr Bank", "Dr Salaries; Cr Bank", "Dr Drawings; Cr Capital", "Dr Bank; Cr Capital", "Dr Drawings; Cr Cash Sales"]),
        (f"Received {fmt_rand(amt, 0)} via EFT from a tenant for rent.", "Dr Bank; Cr Rent Income", ["Dr Rent Income; Cr Bank", "Dr Bank; Cr Rent Expense", "Dr Debtors Control; Cr Rent Income", "Dr Bank; Cr Capital", "Dr Rent Income; Cr Capital", "Dr Bank; Cr Sales"]),
    ]
    tx, ans, wrongs = rng.choice(cases)
    return {
        "q": f"State the correct General Ledger double-entry (Debit and Credit) for: {tx}",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(f"Given: {tx}", "Double-entry principle: Every transaction has an equal Debit and Credit.", f"Apply: {ans}.", f"Answer: {ans}."),
    }


@bank.archetype("medium", "Trial Balance", MID, term=2)
def med_errors_not_revealed_by_trial_balance(rng):
    errors = [
        ("Error of omission (a credit invoice of R2 500 was completely left out of the journals)", "Yes, the Trial Balance will still balance because both Debit and Credit were omitted.", "R2 500"),
        ("Error of commission (R1 200 paid for Stationery was posted to Advertising instead)", "Yes, the Trial Balance will still balance because a Debit was still posted for R1 200.", "R1 200"),
        ("Single-entry posting error (CRJ Bank total of R18 000 was posted, but Sales credit of R18 000 was omitted)", "No, the Trial Balance will NOT balance; Debits will exceed Credits by R18 000.", "R18 000"),
    ]
    err_desc, ans, amt_lbl = rng.choice(errors)
    wrongs = [
        f"No, the Trial Balance will NOT balance; Credits will exceed Debits by {amt_lbl}.",
        "Yes, the Trial Balance will still balance because both Debit and Credit were omitted." if ans.startswith("No") else f"No, the Trial Balance will NOT balance; Debits will exceed Credits by {amt_lbl}.",
        "The Trial Balance totals will both become R0.",
        "Bank balance will automatically double.",
        "Only Nominal Accounts are affected.",
        f"Assets will exceed Equity + Liabilities by {amt_lbl}.",
    ]
    return {
        "q": f"An error occurred in the books: {err_desc}. Will the Trial Balance still balance?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(f"Given: {err_desc}.", "Trial Balance limitations: Errors affecting both Dr and Cr equally do not break Trial Balance equality.", f"Evaluate: {ans}", f"Answer: {ans}"),
    }


@bank.archetype("medium", "General Ledger Accounts", MID, term=2, weight=2.5)
def med_bank_overdraft_closing(rng):
    # Opening credit (overdraft) + CPJ payments - CRJ receipts
    over_open = rng.randrange(4000, 15000, 500)
    crj = rng.randrange(12000, 40000, 500)
    cpj = rng.randrange(5000, 22000, 500)
    net = crj - over_open - cpj
    if net <= 0:
        return None
    return {
        "q": f"The Bank account began the month with a Credit (overdraft) balance of {fmt_rand(over_open, 0)}. During the month, CRJ receipts were {fmt_rand(crj, 0)} and CPJ payments were {fmt_rand(cpj, 0)}. What is the closing favourable Debit balance?",
        "a": fmt_rand(net, 0),
        "wrongs": rand_distractors(net, rng, extras=[crj + over_open - cpj, crj - cpj, net + over_open, net * 2], dp=0),
        "memo": memo(
            f"Given: Opening Cr $= {fmt_rand(over_open, 0)}$, Dr receipts $= {fmt_rand(crj, 0)}$, Cr payments $= {fmt_rand(cpj, 0)}$.",
            "Formula: $\\text{Closing Dr} = \\text{CRJ} - \\text{Opening Overdraft} - \\text{CPJ}$.",
            f"Calculate: ${fmt_num(crj, 0)} - {fmt_num(over_open, 0)} - {fmt_num(cpj, 0)}$.",
            f"Answer: {fmt_rand(net, 0)}.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Higher Order)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Trial Balance", HIGH, term=2, weight=3.5)
def hard_trial_balance_transposition_correction(rng):
    # Correct Debit balance vs transposed Credit/Debit entry -> find difference
    d1 = rng.randint(2, 8)
    d2 = rng.randint(1, 9)
    if d1 == d2:
        d2 = (d2 % 9) + 1
    correct = (d1 * 10 + d2) * 100
    transposed = (d2 * 10 + d1) * 100
    diff = abs(correct - transposed)
    return {
        "q": f"When preparing the Trial Balance, an expense of {fmt_rand(correct, 0)} was accidentally entered in the Debit column as {fmt_rand(transposed, 0)}. By how much will the Debit and Credit column totals differ?",
        "a": fmt_rand(diff, 0),
        "wrongs": rand_distractors(diff, rng, extras=[diff * 2, correct, transposed, correct + transposed], dp=0),
        "memo": memo(
            f"Given: Correct Dr $= {fmt_rand(correct, 0)}$, Entered Dr $= {fmt_rand(transposed, 0)}$.",
            "Transposition error: Difference equals $|\\text{Correct} - \\text{Entered}|$ (always divisible by 9!).",
            f"Calculate: $|{fmt_num(correct, 0)} - {fmt_num(transposed, 0)}|$.",
            f"Answer: {fmt_rand(diff, 0)}.",
        ),
    }


@bank.archetype("hard", "Trial Balance", HIGH, term=2, weight=3.0)
def hard_wrong_side_trial_balance_difference(rng):
    amt = rng.randrange(1500, 15000, 250)
    acct = rng.choice(["Rent Income", "Discount Received", "Creditors Control", "Loan: FNB"])
    diff = 2 * amt
    return {
        "q": f"In the Trial Balance, {acct} with a Credit balance of {fmt_rand(amt, 0)} was accidentally placed in the Debit column. By how much will the Debit column total exceed the Credit column total?",
        "a": fmt_rand(diff, 0),
        "wrongs": rand_distractors(diff, rng, extras=[amt, amt / 2.0, diff * 2, diff + 500], dp=0),
        "memo": memo(
            f"Given: Credit item {fmt_rand(amt, 0)} placed in Debit column.",
            "Wrong-column rule: Placing a Credit item on the Debit side creates a $2 \\times \\text{amount}$ discrepancy.",
            f"Calculate: $2 \\times {fmt_num(amt, 0)}$.",
            f"Answer: {fmt_rand(diff, 0)}.",
        ),
    }


@bank.archetype("hard", "General Ledger Accounts", HIGH, term=2, weight=3.0)
def hard_trading_account_gross_profit(rng):
    sales = rng.randrange(180000, 450000, 10000)
    da = rng.randrange(4000, 18000, 500)
    net_sales = sales - da
    cos = rng.randrange(90000, net_sales - 25000, 5000)
    gp = net_sales - cos
    return {
        "q": f"At year-end, Sales totalled {fmt_rand(sales, 0)}, Debtors Allowances totalled {fmt_rand(da, 0)}, and Cost of Sales totalled {fmt_rand(cos, 0)}. Calculate the Gross Profit transferred from the Trading Account to Profit & Loss.",
        "a": fmt_rand(gp, 0),
        "wrongs": rand_distractors(gp, rng, extras=[sales - cos, gp + da, net_sales, gp * 2], dp=0),
        "memo": memo(
            f"Given: Sales $= {fmt_rand(sales, 0)}$, Debtors Allowances $= {fmt_rand(da, 0)}$, $COS = {fmt_rand(cos, 0)}$.",
            "Trading Account: $\\text{Net Sales} = \\text{Sales} - \\text{Debtors Allowances}$; $\\text{Gross Profit} = \\text{Net Sales} - \\text{COS}$.",
            f"Calculate: ${fmt_num(net_sales, 0)} - {fmt_num(cos, 0)}$.",
            f"Answer: {fmt_rand(gp, 0)}.",
        ),
    }


@bank.archetype("hard", "Account Classification", HIGH, term=2)
def hard_closing_transfers_profit_loss(rng):
    sal = rng.randrange(40000, 120000, 2000)
    rent_exp = rng.randrange(18000, 48000, 2000)
    gp = rng.randrange(90000, 220000, 5000)
    comm_inc = rng.randrange(5000, 25000, 1000)
    np = gp + comm_inc - sal - rent_exp
    return {
        "q": f"In the Profit & Loss closing account: Gross Profit {fmt_rand(gp, 0)}, Commission Income {fmt_rand(comm_inc, 0)}, Salaries {fmt_rand(sal, 0)}, and Rent Expense {fmt_rand(rent_exp, 0)}. Calculate the Net Profit transferred to Capital.",
        "a": fmt_rand(np, 0),
        "wrongs": rand_distractors(np, rng, extras=[gp - sal - rent_exp, gp + comm_inc, np + comm_inc, np * 2], dp=0),
        "memo": memo(
            f"Given: Income $= {fmt_rand(gp + comm_inc, 0)}$, Expenses $= {fmt_rand(sal + rent_exp, 0)}$.",
            "Profit & Loss: $\\text{Net Profit} = (\\text{Gross Profit} + \\text{Other Income}) - \\text{Operating Expenses}$.",
            f"Calculate: ${fmt_num(gp + comm_inc, 0)} - {fmt_num(sal + rent_exp, 0)}$.",
            f"Answer: {fmt_rand(np, 0)}.",
        ),
    }


if __name__ == "__main__":
    bank.save()
