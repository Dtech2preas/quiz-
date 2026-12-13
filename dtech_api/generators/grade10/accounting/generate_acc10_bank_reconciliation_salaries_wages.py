"""Grade 10 Accounting — Bank Reconciliation and Salaries & Wages (Paper 2, Term 2)."""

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
    filename="paper2_acc10_bank_reconciliation_salaries_wages.json",
    prefix="acc10_brs",
    topic_name="Bank Reconciliation and Salaries",
    paper="Paper 2",
    term=2,
    default_seed=505,
)

# ---------------------------------------------------------------------------
# EASY (Lower Order)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Bank Reconciliation Concepts", LOW)
def easy_crj_cpj_vs_brs(rng):
    items = [
        ("Monthly bank service fees and debit-order charges appearing on the Bank Statement", "Record in the Cash Payments Journal (CPJ)"),
        ("Interest earned on a favourable Bank Statement balance", "Record in the Cash Receipts Journal (CRJ)"),
        ("A deposit recorded in the CRJ on 30 June that has not yet appeared on the Bank Statement", "Credit on the Bank Reconciliation Statement (Outstanding Deposit)"),
        ("An EFT/cheque payment issued in the CPJ that has not yet cleared on the Bank Statement", "Debit on the Bank Reconciliation Statement (Outstanding Payment)"),
        ("A direct deposit by a debtor onto the Bank Statement not yet in the books", "Record in the Cash Receipts Journal (CRJ)"),
    ]
    desc, ans = rng.choice(items)
    wrongs = [
        "Record in the Cash Payments Journal (CPJ)",
        "Record in the Cash Receipts Journal (CRJ)",
        "Credit on the Bank Reconciliation Statement (Outstanding Deposit)",
        "Debit on the Bank Reconciliation Statement (Outstanding Payment)",
        "Record in the Creditors Journal (CJ)",
        "Ignore until next year",
        "Record in the Petty Cash Journal",
    ]
    wrongs = [w for w in wrongs if w != ans]
    return {
        "q": f"How should the following item be treated during the monthly bank reconciliation? {desc}.",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(f"Given: {desc}.", "Reconciliation rule: Missing Bank Statement items go to CRJ/CPJ; timing differences go to the BRS.", f"Apply: {ans}.", f"Answer: {ans}."),
    }


@bank.archetype("easy", "Salaries and Wages", LOW, weight=3.5)
def easy_wages_normal_plus_overtime(rng):
    hrs = rng.randint(35, 45)
    rate = rng.randrange(45, 120, 5)
    ot_hrs = rng.randint(2, 10)
    ot_mult = rng.choice([1.5, 2.0])
    normal_pay = hrs * rate
    ot_pay = ot_hrs * rate * ot_mult
    gross = normal_pay + ot_pay
    return {
        "q": f"An employee works ${hrs}$ normal hours at {fmt_rand(rate)}/hour plus ${ot_hrs}$ overtime hours at ${fmt_num(ot_mult, 1)}\\times$ the normal rate. Calculate the gross wage.",
        "a": fmt_rand(gross),
        "wrongs": rand_distractors(gross, rng, extras=[normal_pay + ot_hrs * rate, normal_pay, ot_pay, gross * 2]),
        "memo": memo(
            f"Given: Normal $= {hrs} \\times {fmt_rand(rate)} = {fmt_rand(normal_pay)}$; Overtime $= {ot_hrs} \\times {fmt_num(rate * ot_mult, 2)} = {fmt_rand(ot_pay)}$.",
            "Formula: $\\text{Gross Wage} = \\text{Normal Pay} + \\text{Overtime Pay}$.",
            f"Calculate: ${fmt_num(normal_pay, 2)} + {fmt_num(ot_pay, 2)}$.",
            f"Answer: {fmt_rand(gross)}.",
        ),
    }


@bank.archetype("easy", "Salaries and Wages", LOW, weight=3.0)
def easy_uif_deduction_one_percent(rng):
    gross = rng.randrange(6000, 17500, 250)
    uif = gross * 0.01
    ask_total_contrib = rng.choice([True, False])
    if not ask_total_contrib:
        return {
            "q": f"An employee earns a gross monthly salary of {fmt_rand(gross, 0)}. Calculate the employee's $1\\%$ UIF deduction.",
            "a": fmt_rand(uif),
            "wrongs": rand_distractors(uif, rng, extras=[uif * 2, uif * 10, uif / 2.0, gross * 0.02]),
            "memo": memo(f"Given: Gross $= {fmt_rand(gross, 0)}$, UIF $= 1\\%$.", "Formula: $\\text{UIF} = \\text{Gross} \\times 0.01$.", f"Substitute: ${fmt_num(gross, 0)} \\times 0.01$.", f"Answer: {fmt_rand(uif)}."),
        }
    tot_uif = uif * 2
    return {
        "q": f"An employee earns {fmt_rand(gross, 0)} per month. Both the employee and the employer contribute $1\\%$ each to UIF. Calculate the total UIF contribution payable to UIF/SARS for this employee.",
        "a": fmt_rand(tot_uif),
        "wrongs": rand_distractors(tot_uif, rng, extras=[uif, tot_uif * 2, tot_uif * 10, gross * 0.05]),
        "memo": memo(
            f"Given: Employee $1\\% = {fmt_rand(uif)}$, Employer $1\\% = {fmt_rand(uif)}$.",
            "Rule: Total UIF $= \\text{Employee } 1\\% + \\text{Employer } 1\\% = 2\\%$.",
            f"Calculate: ${fmt_num(uif, 2)} + {fmt_num(uif, 2)}$.",
            f"Answer: {fmt_rand(tot_uif)}.",
        ),
    }


@bank.archetype("easy", "Bank Reconciliation Statement", LOW, visual=True, weight=3.0)
def easy_brs_favourable_balance_calc(rng):
    bs_bal = rng.randrange(12000, 45000, 500)
    out_dep = rng.randrange(2000, 9000, 500)
    out_eft = rng.randrange(1500, 8000, 500)
    bank_ledger = bs_bal + out_dep - out_eft
    return {
        "q": f"The Bank Statement shows a favourable balance of {fmt_rand(bs_bal, 0)}. There is an outstanding deposit of {fmt_rand(out_dep, 0)} and an outstanding EFT payment of {fmt_rand(out_eft, 0)}. Calculate the reconciled Bank balance per the General Ledger.",
        "a": fmt_rand(bank_ledger, 0),
        "wrongs": rand_distractors(bank_ledger, rng, extras=[bs_bal - out_dep + out_eft, bs_bal + out_dep + out_eft, bs_bal - out_eft, bank_ledger * 2], dp=0),
        "memo": memo(
            f"Given: Bank Statement (Cr) $= {fmt_rand(bs_bal, 0)}$, $+$ Outstanding deposit ${fmt_rand(out_dep, 0)}$, $-$ Outstanding EFT ${fmt_rand(out_eft, 0)}$.",
            "BRS Formula: $\\text{Bank Ledger} = \\text{Statement Bal} + \\text{Out. Deposits} - \\text{Out. Payments}$.",
            f"Calculate: ${fmt_num(bs_bal, 0)} + {fmt_num(out_dep, 0)} - {fmt_num(out_eft, 0)}$.",
            f"Answer: {fmt_rand(bank_ledger, 0)}.",
        ),
        "diagram": {
            "type": "accounting_schedule",
            "title": "Bank Reconciliation Statement",
            "rows": [
                ["Balance per Bank Statement", fmt_rand(bs_bal, 0)],
                ["Add: Outstanding deposit", fmt_rand(out_dep, 0)],
                ["Less: Outstanding EFT", f"({fmt_rand(out_eft, 0)})"],
            ],
        },
    }


# ---------------------------------------------------------------------------
# MEDIUM (Middle Order)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Bank Reconciliation Statement", MID, weight=3.5)
def med_update_bank_ledger_from_statement(rng):
    pre_bank = rng.randrange(15000, 50000, 500)
    charges = rng.randrange(180, 650, 20)
    int_inc = rng.randrange(120, 480, 20)
    direct_dep = rng.randrange(1500, 6000, 250)
    debit_order = rng.randrange(800, 3500, 100)
    new_bank = pre_bank + int_inc + direct_dep - charges - debit_order
    return {
        "q": f"Before reconciliation, the Bank Ledger Debit balance is {fmt_rand(pre_bank, 0)}. The Bank Statement reveals unrecorded items: bank charges {fmt_rand(charges, 0)}, interest income {fmt_rand(int_inc, 0)}, a debtor's direct deposit {fmt_rand(direct_dep, 0)}, and an insurance debit order {fmt_rand(debit_order, 0)}. Calculate the updated Bank Ledger balance.",
        "a": fmt_rand(new_bank, 0),
        "wrongs": rand_distractors(new_bank, rng, extras=[pre_bank - charges - debit_order, pre_bank + direct_dep - charges, new_bank + 2 * charges, new_bank * 1.15], dp=0),
        "memo": memo(
            f"Given: Pre-bal ${fmt_rand(pre_bank, 0)}$; CRJ $+{fmt_rand(int_inc + direct_dep, 0)}$; CPJ $-{fmt_rand(charges + debit_order, 0)}$.",
            "Method: Add unrecorded CRJ receipts and subtract unrecorded CPJ payments.",
            f"Calculate: ${fmt_num(pre_bank, 0)} + {fmt_num(int_inc + direct_dep, 0)} - {fmt_num(charges + debit_order, 0)}$.",
            f"Answer: {fmt_rand(new_bank, 0)}.",
        ),
    }


@bank.archetype("medium", "Salaries and Wages", MID, weight=3.5)
def med_net_salary_and_employer_cost(rng):
    gross = rng.randrange(10000, 32000, 500)
    paye = round(gross * rng.choice([0.14, 0.16, 0.18]), 2)
    uif = round(gross * 0.01, 2)
    pension_emp = round(gross * 0.075, 2)
    med_emp = rng.randrange(1000, 2800, 100)
    tot_ded = paye + uif + pension_emp + med_emp
    net = gross - tot_ded
    return {
        "q": f"An employee's gross salary is {fmt_rand(gross, 0)}. Deductions are PAYE {fmt_rand(paye)}, UIF {fmt_rand(uif)}, Pension {fmt_rand(pension_emp)}, and Medical Aid {fmt_rand(med_emp, 0)}. Calculate the net salary.",
        "a": fmt_rand(net),
        "wrongs": rand_distractors(net, rng, extras=[tot_ded, gross - paye, net + med_emp, gross + tot_ded]),
        "memo": memo(
            f"Given: Gross $= {fmt_rand(gross, 0)}$, Deductions $= {fmt_rand(tot_ded)}$.",
            "Formula: $\\text{Net Salary} = \\text{Gross Salary} - \\text{Total Deductions}$.",
            f"Calculate: ${fmt_num(gross, 2)} - {fmt_num(tot_ded, 2)}$.",
            f"Answer: {fmt_rand(net)}.",
        ),
    }


@bank.archetype("medium", "Employer Contributions and Deductions", MID, weight=2.5)
def med_total_cost_to_company(rng):
    gross = rng.randrange(12000, 30000, 1000)
    uif_er = round(gross * 0.01, 2)
    sdl = round(gross * 0.01, 2)
    pension_er = round(gross * 0.10, 2)
    med_er = rng.randrange(1000, 2500, 250)
    ctc = gross + uif_er + sdl + pension_er + med_er
    return {
        "q": f"An employee's gross salary is {fmt_rand(gross, 0)}. The employer also contributes: UIF {fmt_rand(uif_er)}, Skills Development Levy (SDL) {fmt_rand(sdl)}, Pension {fmt_rand(pension_er)}, and Medical Aid {fmt_rand(med_er, 0)}. Calculate the total Salary Expense (cost to company) for the business.",
        "a": fmt_rand(ctc),
        "wrongs": rand_distractors(ctc, rng, extras=[gross, uif_er + sdl + pension_er + med_er, gross - (uif_er + sdl + pension_er + med_er), ctc + gross * 0.1]),
        "memo": memo(
            f"Given: Gross $= {fmt_rand(gross, 0)}$, Employer contributions $= {fmt_rand(uif_er + sdl + pension_er + med_er)}$.",
            "Cost to company: $\\text{Total Expense} = \\text{Gross Salary} + \\text{Employer Contributions}$.",
            f"Calculate: ${fmt_num(gross, 2)} + {fmt_num(uif_er + sdl + pension_er + med_er, 2)}$.",
            f"Answer: {fmt_rand(ctc)}.",
        ),
    }


@bank.archetype("medium", "Bank Reconciliation Concepts", MID)
def med_stale_or_postdated_cheque_or_eft(rng):
    amt = rng.randrange(1500, 9000, 500)
    return {
        "q": f"A stale payment/cheque of {fmt_rand(amt, 0)} issued 6 months ago to a supplier has never been presented to the bank and is now cancelled. In which journal is the cancellation recorded?",
        "a": "Cash Receipts Journal (CRJ) — debit Bank, credit Creditors Control.",
        "wrongs": [
            "Cash Payments Journal (CPJ) — credit Bank, debit Creditors Control.",
            "Bank Reconciliation Statement only — no journal entry needed.",
            "Creditors Journal (CJ) — credit Creditors Control.",
            "Debtors Journal (DJ) — debit Debtors Control.",
            "Petty Cash Journal (PCJ).",
            "Trial Balance Suspense Account.",
        ],
        "memo": memo(
            f"Given: Cancelling an unpresented prior payment of {fmt_rand(amt, 0)}.",
            "Reversal rule: Cancelling a CPJ payment requires an opposite entry in the CRJ.",
            "Effect: Bank increases (Dr) and Creditors Control is restored (Cr).",
            "Answer: Cash Receipts Journal (CRJ) — debit Bank, credit Creditors Control.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Higher Order)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Bank Reconciliation Statement", HIGH, visual=True, weight=3.5)
def hard_overdraft_brs_reconciliation(rng):
    # Bank Statement has OVERDRAFT (Debit) balance; find Bank Ledger balance
    od_stmt = rng.randrange(5000, 22000, 500)
    out_dep = rng.randrange(3000, 12000, 500)
    out_eft = rng.randrange(1500, 7000, 500)
    # Using signed logic: Statement = -od_stmt; +out_dep - out_eft
    signed_ledger = -od_stmt + out_dep - out_eft
    kind = "Favourable (Debit)" if signed_ledger >= 0 else "Overdraft (Credit)"
    return {
        "q": f"The Bank Statement reflects an OVERDRAFT (Debit) balance of {fmt_rand(od_stmt, 0)}. Outstanding deposit is {fmt_rand(out_dep, 0)} and outstanding EFT payment is {fmt_rand(out_eft, 0)}. Calculate the reconciled Bank Ledger balance and state whether it is Favourable or Overdraft.",
        "a": f"{fmt_rand(abs(signed_ledger), 0)} ({kind})",
        "wrongs": [
            f"{fmt_rand(abs(signed_ledger), 0)} ({'Overdraft (Credit)' if signed_ledger >= 0 else 'Favourable (Debit)'})",
            f"{fmt_rand(od_stmt + out_dep + out_eft, 0)} (Overdraft (Credit))",
            f"{fmt_rand(abs(od_stmt - out_dep + out_eft), 0)} (Favourable (Debit))",
            f"{fmt_rand(abs(-od_stmt + out_dep + out_eft), 0)} (Favourable (Debit))",
            f"{fmt_rand(od_stmt, 0)} (Overdraft (Credit))",
            f"{fmt_rand(abs(signed_ledger) * 2, 0)} ({kind})",
        ],
        "memo": memo(
            f"Given: Overdraft per Statement $= -{fmt_rand(od_stmt, 0)}$, $+$ Out. deposit ${fmt_rand(out_dep, 0)}$, $-$ Out. EFT ${fmt_rand(out_eft, 0)}$.",
            "Signed BRS: $\\text{Bank Ledger} = -\\text{Overdraft} + \\text{Out. Deposits} - \\text{Out. Payments}$.",
            f"Calculate: $-{od_stmt} + {out_dep} - {out_eft} = {signed_ledger}$.",
            f"Answer: {fmt_rand(abs(signed_ledger), 0)} ({kind}).",
        ),
        "diagram": {
            "type": "accounting_schedule",
            "title": "Overdraft Bank Reconciliation",
            "rows": [
                ["Overdraft per Bank Statement", f"({fmt_rand(od_stmt, 0)})"],
                ["Add: Outstanding deposit", fmt_rand(out_dep, 0)],
                ["Less: Outstanding EFT", f"({fmt_rand(out_eft, 0)})"],
            ],
        },
    }


@bank.archetype("hard", "Bank Reconciliation Statement", HIGH, weight=3.0)
def hard_find_missing_outstanding_deposit(rng):
    bs_bal = rng.randrange(12000, 35000, 500)
    out_eft = rng.randrange(2000, 9000, 500)
    out_dep = rng.randrange(3000, 12000, 500)
    ledger_bal = bs_bal + out_dep - out_eft
    return {
        "q": f"After updating CRJ and CPJ, the Bank Ledger Debit balance is {fmt_rand(ledger_bal, 0)}. The Bank Statement shows a favourable balance of {fmt_rand(bs_bal, 0)} and there is one outstanding EFT payment of {fmt_rand(out_eft, 0)}. Calculate the missing outstanding deposit amount.",
        "a": fmt_rand(out_dep, 0),
        "wrongs": rand_distractors(out_dep, rng, extras=[ledger_bal - bs_bal, abs(ledger_bal - bs_bal - out_eft), out_eft, out_dep * 2], dp=0),
        "memo": memo(
            f"Given: Ledger $= {fmt_rand(ledger_bal, 0)}$, Statement $= {fmt_rand(bs_bal, 0)}$, Out. EFT $= {fmt_rand(out_eft, 0)}$.",
            "Formula: $\\text{Out. Deposit} = \\text{Ledger Bal} - \\text{Statement Bal} + \\text{Out. EFT}$.",
            f"Calculate: ${fmt_num(ledger_bal, 0)} - {fmt_num(bs_bal, 0)} + {fmt_num(out_eft, 0)}$.",
            f"Answer: {fmt_rand(out_dep, 0)}.",
        ),
    }


@bank.archetype("hard", "Salaries and Wages", HIGH, weight=3.0)
def hard_reverse_gross_salary_from_net(rng):
    gross = rng.randrange(12000, 32000, 500)
    ded_pct = rng.choice([20, 22, 25, 28, 30])
    net = round(gross * (1.0 - ded_pct / 100.0), 2)
    return {
        "q": f"After total deductions of ${ded_pct}\\%$ of gross salary, an employee's net take-home pay is {fmt_rand(net)}. Calculate the employee's gross salary.",
        "a": fmt_rand(gross),
        "wrongs": rand_distractors(gross, rng, extras=[net * (1.0 + ded_pct / 100.0), net * (ded_pct / 100.0), net, gross * 0.8]),
        "memo": memo(
            f"Given: Net $= {fmt_rand(net)}$ represents ${100 - ded_pct}\\%$ of Gross.",
            "Reverse percentage: $\\text{Gross} = \\frac{\\text{Net}}{1 - d\\%/100}$.",
            f"Substitute: $\\frac{{{fmt_num(net, 2)}}}{{{fmt_num(1 - ded_pct / 100.0, 2)}}}$.",
            f"Answer: {fmt_rand(gross)}.",
        ),
    }


@bank.archetype("hard", "Bank Reconciliation Concepts", HIGH, weight=2.5)
def hard_bank_statement_bank_error_correction(rng):
    bs_bal = rng.randrange(15000, 40000, 500)
    wrong_debit = rng.randrange(1200, 5500, 100)
    corrected_bal = bs_bal + wrong_debit
    return {
        "q": f"The Bank Statement shows a favourable balance of {fmt_rand(bs_bal, 0)}, but the bank erroneously debited {fmt_rand(wrong_debit, 0)} belonging to another business onto our statement. Assuming no other reconciling items, what is the true Bank Ledger balance?",
        "a": fmt_rand(corrected_bal, 0),
        "wrongs": rand_distractors(corrected_bal, rng, extras=[bs_bal - wrong_debit, bs_bal, wrong_debit, corrected_bal + wrong_debit], dp=0),
        "memo": memo(
            f"Given: Statement $= {fmt_rand(bs_bal, 0)}$, bank's erroneous debit $= {fmt_rand(wrong_debit, 0)}$.",
            "Bank error rule: An erroneous bank debit reduced our statement balance, so credit (add back) on the BRS.",
            f"Calculate: ${fmt_num(bs_bal, 0)} + {fmt_num(wrong_debit, 0)}$.",
            f"Answer: {fmt_rand(corrected_bal, 0)}.",
        ),
    }


if __name__ == "__main__":
    bank.save()
