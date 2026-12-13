"""Grade 10 Accounting — Cash and Credit Subsidiary Journals (Paper 1, Terms 1–2)."""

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
    filename="paper1_acc10_cash_credit_journals.json",
    prefix="acc10_jrn",
    topic_name="Cash and Credit Journals",
    paper="Paper 1",
    term=1,
    default_seed=502,
)

# ---------------------------------------------------------------------------
# EASY (Lower Order)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Subsidiary Journals Identification", LOW)
def easy_which_journal(rng):
    txs = [
        ("Cash sales of merchandise recorded on the till", "Cash Receipts Journal (CRJ)"),
        ("EFT payment to a supplier for trading stock", "Cash Payments Journal (CPJ)"),
        ("Goods sold on credit to a customer", "Debtors Journal (DJ)"),
        ("Goods returned by a credit customer", "Debtors Allowances Journal (DAJ)"),
        ("Trading stock bought on credit from a supplier", "Creditors Journal (CJ)"),
        ("Faulty trading stock returned to a supplier", "Creditors Allowances Journal (CAJ)"),
        ("Small payment of R120 for tea and milk from the petty cash box", "Petty Cash Journal (PCJ)"),
    ]
    tx, ans = rng.choice(txs)
    wrongs = [t[1] for t in txs if t[1] != ans]
    ctx = rng.choice(["In which subsidiary journal is the following transaction recorded?", "Identify the correct journal for:"])
    return {
        "q": f"{ctx} {tx}.",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(f"Given: {tx}.", "Subsidiary journals classify transactions by type.", f"Match: {ans}.", f"Answer: {ans}."),
    }


@bank.archetype("easy", "Cash Journals", LOW, weight=3.5)
def easy_crj_total_cash_sales_plus_debtors(rng):
    sales = rng.randrange(4000, 35000, 500)
    debtors = rng.randrange(2000, 20000, 500)
    rent_inc = rng.randrange(1500, 8000, 500)
    tot_bank = sales + debtors + rent_inc
    return {
        "q": f"In the Cash Receipts Journal (CRJ) for the month, Cash Sales totalled {fmt_rand(sales, 0)}, Debtors Control totalled {fmt_rand(debtors, 0)}, and Rent Income totalled {fmt_rand(rent_inc, 0)}. Calculate the total of the Bank column.",
        "a": fmt_rand(tot_bank, 0),
        "wrongs": rand_distractors(tot_bank, rng, extras=[sales + debtors, sales + rent_inc, tot_bank * 2, tot_bank - rent_inc], dp=0),
        "memo": memo(
            f"Given: Sales $= {fmt_rand(sales, 0)}$, Debtors $= {fmt_rand(debtors, 0)}$, Rent Income $= {fmt_rand(rent_inc, 0)}$.",
            "CRJ Bank total: Sum all cash receipts deposited into Bank.",
            f"Calculate: ${fmt_num(sales, 0)} + {fmt_num(debtors, 0)} + {fmt_num(rent_inc, 0)}$.",
            f"Answer: {fmt_rand(tot_bank, 0)}.",
        ),
    }


@bank.archetype("easy", "Credit Journals", LOW, term=2, weight=3.0)
def easy_dj_total_sales(rng):
    inv1 = rng.randrange(1200, 9000, 200)
    inv2 = rng.randrange(1500, 11000, 200)
    inv3 = rng.randrange(800, 6000, 200)
    tot = inv1 + inv2 + inv3
    return {
        "q": f"The Debtors Journal (DJ) lists three credit sales invoices: {fmt_rand(inv1, 0)}, {fmt_rand(inv2, 0)}, and {fmt_rand(inv3, 0)}. Calculate the total posted to Sales and Debtors Control.",
        "a": fmt_rand(tot, 0),
        "wrongs": rand_distractors(tot, rng, extras=[inv1 + inv2, inv2 + inv3, tot * 2, tot - inv3], dp=0),
        "memo": memo(
            f"Given: Invoices ${fmt_rand(inv1, 0)}$, ${fmt_rand(inv2, 0)}$, ${fmt_rand(inv3, 0)}$.",
            "DJ rule: Sum all Sales column entries.",
            f"Calculate: ${fmt_num(inv1, 0)} + {fmt_num(inv2, 0)} + {fmt_num(inv3, 0)}$.",
            f"Answer: {fmt_rand(tot, 0)}.",
        ),
    }


@bank.archetype("easy", "Petty Cash", LOW, term=2, weight=2.5)
def easy_petty_cash_imprest_restore(rng):
    imprest = rng.choice([1000, 1500, 2000, 2500, 3000])
    spent = rng.randrange(320, imprest - 100, 20)
    rem = imprest - spent
    return {
        "q": f"A business operates a Petty Cash imprest amount of {fmt_rand(imprest, 0)}. During the month, petty cash payments totalled {fmt_rand(spent, 0)}. What amount must be drawn from the bank to restore the imprest?",
        "a": fmt_rand(spent, 0),
        "wrongs": rand_distractors(spent, rng, extras=[rem, imprest, imprest + spent, spent * 2], dp=0),
        "memo": memo(
            f"Given: Imprest $= {fmt_rand(imprest, 0)}$, spent $= {fmt_rand(spent, 0)}$, cash left $= {fmt_rand(rem, 0)}$.",
            "Imprest rule: Restore the exact amount spent so the balance returns to the imprest float.",
            f"Apply: Amount to restore $= {fmt_rand(spent, 0)}$.",
            f"Answer: {fmt_rand(spent, 0)}.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Middle Order)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Settlement Discounts", MID, term=2, weight=3.5)
def med_settlement_discount_received_or_allowed(rng):
    owed = rng.randrange(2000, 18000, 200)
    disc_pct = rng.choice([5, 7.5, 10])
    disc = round(owed * (disc_pct / 100.0), 2)
    paid = round(owed - disc, 2)
    is_debtor = rng.choice([True, False])
    if is_debtor:
        return {
            "q": f"A debtor owing {fmt_rand(owed)} settles their account early and is granted a ${fmt_num(disc_pct, 1)}\\%$ settlement discount. Calculate the cash amount received in the CRJ.",
            "a": fmt_rand(paid),
            "wrongs": rand_distractors(paid, rng, extras=[disc, owed + disc, owed, paid - disc]),
            "memo": memo(
                f"Given: Debt $= {fmt_rand(owed)}$, Discount Allowed $= {fmt_num(disc_pct, 1)}\\% = {fmt_rand(disc)}$.",
                "Formula: $\\text{Cash received} = \\text{Amount owed} - \\text{Discount Allowed}$.",
                f"Calculate: ${fmt_num(owed, 2)} - {fmt_num(disc, 2)}$.",
                f"Answer: {fmt_rand(paid)}.",
            ),
        }
    return {
        "q": f"The business settles a creditor's account of {fmt_rand(owed)} early and receives a ${fmt_num(disc_pct, 1)}\\%$ settlement discount. What amount is entered in the Discount Received column of the CPJ?",
        "a": fmt_rand(disc),
        "wrongs": rand_distractors(disc, rng, extras=[paid, owed, disc * 2, disc / 2.0]),
        "memo": memo(
            f"Given: Creditor balance $= {fmt_rand(owed)}$, Discount $= {fmt_num(disc_pct, 1)}\\%$.",
            "Formula: $\\text{Discount Received} = \\text{Amount owed} \\times \\frac{d}{100}$.",
            f"Calculate: ${fmt_num(owed, 2)} \\times {fmt_num(disc_pct / 100.0, 3)}$.",
            f"Answer: {fmt_rand(disc)}.",
        ),
    }


@bank.archetype("medium", "Credit Journals", MID, term=2, weight=3.5)
def med_daj_returns_and_cost_of_sales(rng):
    cp = rng.randrange(600, 6000, 100)
    markup = rng.choice([25, 50, 60, 100])
    sp = round(cp * (1.0 + markup / 100.0), 2)
    return {
        "q": f"A credit customer returns damaged goods with a selling price of {fmt_rand(sp)} (the business uses a ${markup}\\%$ mark-up on cost). What amount is entered in the Cost of Sales column of the Debtors Allowances Journal (DAJ)?",
        "a": fmt_rand(cp),
        "wrongs": rand_distractors(cp, rng, extras=[sp, sp * (1.0 - markup / 100.0), sp - cp, cp * 2]),
        "memo": memo(
            f"Given: Returned goods $SP = {fmt_rand(sp)}$, mark-up $= {markup}\\%$.",
            "Formula: $CP = SP \\times \\frac{100}{100 + m}$.",
            f"Calculate: ${fmt_num(sp, 2)} \\times \\frac{{100}}{{{100 + markup}}}$.",
            f"Answer: {fmt_rand(cp)}.",
        ),
    }


@bank.archetype("medium", "Cash Journals", MID, weight=2.5)
def med_cpj_sundry_plus_creditors_total(rng):
    cred = rng.randrange(3000, 15000, 500)
    stock = rng.randrange(2000, 12000, 500)
    wages = rng.randrange(1500, 8000, 500)
    sundry = rng.randrange(800, 4000, 200)
    tot_bank = cred + stock + wages + sundry
    return {
        "q": f"A Cash Payments Journal (CPJ) has column totals: Creditors Control {fmt_rand(cred, 0)}, Trading Stock {fmt_rand(stock, 0)}, Wages {fmt_rand(wages, 0)}, and Sundry Accounts {fmt_rand(sundry, 0)}. Calculate the Bank column total.",
        "a": fmt_rand(tot_bank, 0),
        "wrongs": rand_distractors(tot_bank, rng, extras=[tot_bank - sundry, cred + stock, tot_bank * 2, tot_bank - wages], dp=0),
        "memo": memo(
            "Given: CPJ analysis columns.",
            "Cross-cast rule: Bank total equals the sum of all payment analysis columns.",
            f"Calculate: ${fmt_num(cred, 0)} + {fmt_num(stock, 0)} + {fmt_num(wages, 0)} + {fmt_num(sundry, 0)}$.",
            f"Answer: {fmt_rand(tot_bank, 0)}.",
        ),
    }


@bank.archetype("medium", "Credit Journals", MID, term=2, weight=2.5)
def med_cj_trade_discount_invoice(rng):
    gross = rng.randrange(2000, 16000, 400)
    td = rng.choice([5, 10, 15, 20])
    net = round(gross * (1.0 - td / 100.0), 2)
    return {
        "q": f"Trading stock with a catalogue price of {fmt_rand(gross)} is purchased on credit less a ${td}\\%$ trade discount. What net amount is recorded in the Creditors Journal (CJ)?",
        "a": fmt_rand(net),
        "wrongs": rand_distractors(net, rng, extras=[gross, gross * (td / 100.0), gross + gross * (td / 100.0), net * 2]),
        "memo": memo(
            f"Given: Catalogue $= {fmt_rand(gross)}$, trade discount $= {td}\\%$.",
            "Rule: Trade discounts are deducted BEFORE recording the invoice in the CJ.",
            f"Calculate: ${fmt_num(gross, 2)} \\times {fmt_num(1 - td / 100.0, 2)}$.",
            f"Answer: {fmt_rand(net)}.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Higher Order)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Credit Journals", HIGH, term=2, weight=3.5)
def hard_net_debtors_control_balance(rng):
    open_bal = rng.randrange(8000, 25000, 500)
    dj_sales = rng.randrange(12000, 45000, 500)
    crj_rec = rng.randrange(10000, 35000, 500)
    crj_disc = rng.randrange(300, 1800, 100)
    daj_ret = rng.randrange(500, 3000, 100)
    close_bal = open_bal + dj_sales - crj_rec - crj_disc - daj_ret
    return {
        "q": f"Debtors Control opened with {fmt_rand(open_bal, 0)}. During the month: Credit sales (DJ) {fmt_rand(dj_sales, 0)}, Receipts from debtors (CRJ) {fmt_rand(crj_rec, 0)}, Discount Allowed (CRJ) {fmt_rand(crj_disc, 0)}, and Returns (DAJ) {fmt_rand(daj_ret, 0)}. Calculate the closing Debtors Control balance.",
        "a": fmt_rand(close_bal, 0),
        "wrongs": rand_distractors(close_bal, rng, extras=[close_bal + crj_disc, close_bal + daj_ret, open_bal + dj_sales - crj_rec, close_bal * 1.2], dp=0),
        "memo": memo(
            f"Given: Open ${fmt_rand(open_bal, 0)}$, $+\\text{{DJ}}$ ${fmt_rand(dj_sales, 0)}$, $-\\text{{CRJ}}$ ${fmt_rand(crj_rec, 0)}$, $-\\text{{Disc}}$ ${fmt_rand(crj_disc, 0)}$, $-\\text{{DAJ}}$ ${fmt_rand(daj_ret, 0)}$.",
            "Debtors Control: Debits increase (+DJ); Credits decrease (-CRJ cash, -Discount Allowed, -DAJ).",
            f"Calculate: ${fmt_num(open_bal, 0)} + {fmt_num(dj_sales, 0)} - {fmt_num(crj_rec, 0)} - {fmt_num(crj_disc, 0)} - {fmt_num(daj_ret, 0)}$.",
            f"Answer: {fmt_rand(close_bal, 0)}.",
        ),
    }


@bank.archetype("hard", "Settlement Discounts", HIGH, term=2, weight=3.0)
def hard_reverse_invoice_from_discounted_payment(rng):
    owed = rng.randrange(2000, 16000, 200)
    disc_pct = rng.choice([5, 10, 20])
    paid = round(owed * (1.0 - disc_pct / 100.0), 2)
    disc_amt = round(owed - paid, 2)
    return {
        "q": f"A business pays a creditor {fmt_rand(paid)} by EFT after deducting a ${disc_pct}\\%$ settlement discount. Calculate the Discount Received amount to be entered in the CPJ.",
        "a": fmt_rand(disc_amt),
        "wrongs": rand_distractors(disc_amt, rng, extras=[paid * (disc_pct / 100.0), owed, paid, disc_amt * 2]),
        "memo": memo(
            f"Given: Net EFT paid $= {fmt_rand(paid)}$ equals ${100 - disc_pct}\\%$ of original debt.",
            "Steps: Original debt $= \\frac{\\text{Paid}}{1 - d\\%/100}$; Discount $= \\text{Original} - \\text{Paid}$.",
            f"Calculate: Original $= {fmt_rand(owed)}$, Discount $= {fmt_rand(owed)} - {fmt_rand(paid)}$.",
            f"Answer: {fmt_rand(disc_amt)}.",
        ),
    }


@bank.archetype("hard", "Credit Journals", HIGH, term=2, weight=2.5)
def hard_net_creditors_control_balance(rng):
    open_bal = rng.randrange(10000, 30000, 500)
    cj_purch = rng.randrange(15000, 40000, 500)
    cpj_paid = rng.randrange(10000, 30000, 500)
    cpj_disc = rng.randrange(400, 2000, 100)
    caj_ret = rng.randrange(500, 3500, 100)
    close_bal = open_bal + cj_purch - cpj_paid - cpj_disc - caj_ret
    return {
        "q": f"Creditors Control opened at {fmt_rand(open_bal, 0)}. Month totals: Credit purchases (CJ) {fmt_rand(cj_purch, 0)}, EFTs to creditors (CPJ) {fmt_rand(cpj_paid, 0)}, Discount Received (CPJ) {fmt_rand(cpj_disc, 0)}, and Returns (CAJ) {fmt_rand(caj_ret, 0)}. Calculate the closing Creditors Control balance.",
        "a": fmt_rand(close_bal, 0),
        "wrongs": rand_distractors(close_bal, rng, extras=[close_bal + cpj_disc, close_bal + caj_ret, open_bal + cj_purch - cpj_paid, close_bal * 1.2], dp=0),
        "memo": memo(
            f"Given: Open ${fmt_rand(open_bal, 0)}$, $+\\text{{CJ}}$ ${fmt_rand(cj_purch, 0)}$, $-\\text{{CPJ}}$ ${fmt_rand(cpj_paid, 0)}$, $-\\text{{Disc}}$ ${fmt_rand(cpj_disc, 0)}$, $-\\text{{CAJ}}$ ${fmt_rand(caj_ret, 0)}$.",
            "Creditors Control: Credits increase (+CJ); Debits decrease (-CPJ payments, -Discount Received, -CAJ).",
            f"Calculate: ${fmt_num(open_bal, 0)} + {fmt_num(cj_purch, 0)} - {fmt_num(cpj_paid, 0)} - {fmt_num(cpj_disc, 0)} - {fmt_num(caj_ret, 0)}$.",
            f"Answer: {fmt_rand(close_bal, 0)}.",
        ),
    }


@bank.archetype("hard", "Cash Journals", HIGH, weight=2.5)
def hard_dishonoured_eft_or_cheque_reversal(rng):
    inv = rng.randrange(2000, 12000, 200)
    disc = rng.randrange(100, 800, 50)
    cash_rec = inv - disc
    return {
        "q": f"A debtor owing {fmt_rand(inv, 0)} paid {fmt_rand(cash_rec, 0)} after a {fmt_rand(disc, 0)} settlement discount, but the payment was later reversed/dishonoured by the bank. By how much must the debtor's account be debited to restore the full debt?",
        "a": fmt_rand(inv, 0),
        "wrongs": rand_distractors(inv, rng, extras=[cash_rec, disc, cash_rec - disc, inv * 2], dp=0),
        "memo": memo(
            f"Given: Cash reversed $= {fmt_rand(cash_rec, 0)}$, cancelled discount $= {fmt_rand(disc, 0)}$.",
            "Reversal rule: Both the cash receipt and the settlement discount must be cancelled.",
            f"Calculate: ${fmt_num(cash_rec, 0)} + {fmt_num(disc, 0)} = {fmt_rand(inv, 0)}$.",
            f"Answer: {fmt_rand(inv, 0)}.",
        ),
    }


if __name__ == "__main__":
    bank.save()
