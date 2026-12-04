"""Grade 12 Accounting (Paper 1) — Cash Flow Statement generator."""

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

TOPIC_LABEL = "Cash Flow Statement"
PAPER = "Paper 1"


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper=PAPER)

    def b_easy_activity_classification(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        amt = r.randint(25, 450) * 1000
        items = [
            (f"Proceeds from issue of new ordinary shares of {fmt_rand(amt)}", "Financing Activities — Inflow",
             ["Financing Activities — Outflow", "Investing Activities — Inflow", "Operating Activities — Inflow", "Investing Activities — Outflow", "Non-cash item excluded"]),
            (f"Share buy-back (repurchase of ordinary shares) costing {fmt_rand(amt)}", "Financing Activities — Outflow",
             ["Financing Activities — Inflow", "Investing Activities — Outflow", "Operating Activities — Outflow", "Investing Activities — Inflow", "Non-cash item excluded"]),
            (f"Purchase of new delivery vehicles for cash costing {fmt_rand(amt)}", "Investing Activities — Outflow",
             ["Investing Activities — Inflow", "Financing Activities — Outflow", "Operating Activities — Outflow", "Operating Activities — Inflow", "Non-cash item excluded"]),
            (f"Proceeds from disposal of equipment at carrying value of {fmt_rand(amt)}", "Investing Activities — Inflow",
             ["Investing Activities — Outflow", "Operating Activities — Inflow", "Financing Activities — Inflow", "Financing Activities — Outflow", "Non-cash item excluded"]),
            (f"Depreciation written off on machinery of {fmt_rand(amt)}", "Non-cash item added back to NPBT in Operations",
             ["Investing Activities — Outflow", "Financing Activities — Outflow", "Operating Activities — Cash Outflow", "Investing Activities — Inflow", "Cash and cash equivalents"]),
        ]
        desc, corr, wrs = r.choice(items)
        q = f"In the Cash Flow Statement of {comp}, how is {desc} treated?"
        exp = f"Per IFRS IAS 7 and CAPS Grade 12, {desc} is classified as {corr}."
        return add_q("easy", "Cash Flow Classification", q, corr, wrs, exp, "Comprehension")

    def b_easy_net_change_cash(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        use_od = r.random() < 0.45
        open_bank = -r.randint(25, 160) * 1000 if use_od else r.randint(35, 250) * 1000
        close_bank = r.randint(45, 340) * 1000
        net_chg = close_bank - open_bank
        open_txt = f"Bank Overdraft of {fmt_rand(abs(open_bank))}" if open_bank < 0 else f"positive Bank balance of {fmt_rand(open_bank)}"
        q = (
            f"{comp} started the year with a {open_txt} and closed with a positive Bank balance of {fmt_rand(close_bank)} (no petty cash). "
            f"Calculate the Net Change in Cash and Cash Equivalents for the year."
        )
        ans, wrs = acc_rand_distractors(
            net_chg, 0, allow_negative=True,
            custom_vals=[close_bank + open_bank, abs(close_bank) - abs(open_bank), open_bank - close_bank, net_chg * 0.5],
        )
        exp = f"Net change = Closing ({fmt_rand(close_bank)}) - Opening ({fmt_rand(open_bank)}) = {ans}."
        return add_q("easy", "Cash & Cash Equivalents Change", q, ans, wrs, exp, "Routine Procedures")

    def b_easy_financing_net(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        issue = r.randint(250, 950) * 1000
        bb = r.randint(80, 320) * 1000
        loan_repay = r.randint(60, 280) * 1000
        net_fin = issue - bb - loan_repay
        q = (
            f"During the year, {comp} raised {fmt_rand(issue)} from issuing ordinary shares, spent {fmt_rand(bb)} on a share buy-back, "
            f"and repaid {fmt_rand(loan_repay)} of long-term loan capital. Calculate Net Cash Flows from Financing Activities."
        )
        ans, wrs = acc_rand_distractors(
            net_fin, 0, allow_negative=True,
            custom_vals=[issue + bb - loan_repay, issue - bb + loan_repay, -net_fin, issue - loan_repay],
        )
        exp = f"Financing cash flow = +{fmt_rand(issue)} - {fmt_rand(bb)} - {fmt_rand(loan_repay)} = {ans}."
        return add_q("easy", "Financing Activities Net Cash", q, ans, wrs, exp, "Routine Procedures")

    # ── MEDIUM POOL ───────────────────────────────────────────────────────────
    def b_med_cash_generated_from_operations(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        npbt = r.randint(420, 1850) * 1000
        dep = r.randint(75, 260) * 1000
        int_exp = r.randint(35, 140) * 1000
        inv_inc = r.randint(-55, 65) * 1000  # positive change = inventory increased -> cash OUTFLOW (-)
        deb_chg = r.randint(-45, 55) * 1000  # positive change = debtors increased -> cash OUTFLOW (-)
        cred_chg = r.randint(-40, 50) * 1000  # positive change = creditors increased -> cash INFLOW (+)

        inv_open = r.randint(150, 400) * 1000
        inv_close = inv_open + inv_inc
        deb_open = r.randint(120, 350) * 1000
        deb_close = deb_open + deb_chg
        cred_open = r.randint(100, 320) * 1000
        cred_close = cred_open + cred_chg

        wc_effect = -inv_chg_val(inv_close - inv_open) - (deb_close - deb_open) + (cred_close - cred_open)
        cfo_gen = npbt + dep + int_exp + wc_effect

        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": f"{comp}: Working Capital Extract",
                "headers": ["Item", "Year 1", "Year 2"],
                "rows": [
                    ["Inventories", fmt_rand(inv_open), fmt_rand(inv_close)],
                    ["Debtors", fmt_rand(deb_open), fmt_rand(deb_close)],
                    ["Creditors", fmt_rand(cred_open), fmt_rand(cred_close)],
                ],
            },
        } if r.random() < 0.4 else None

        q = (
            f"{comp} reports Net Profit Before Tax of {fmt_rand(npbt)}, Depreciation of {fmt_rand(dep)}, and Interest Expense of {fmt_rand(int_exp)}. "
            f"Inventories moved from {fmt_rand(inv_open)} to {fmt_rand(inv_close)}, Debtors from {fmt_rand(deb_open)} to {fmt_rand(deb_close)}, "
            f"and Creditors from {fmt_rand(cred_open)} to {fmt_rand(cred_close)}. "
            f"Calculate Cash Generated from Operations."
        )
        ans, wrs = acc_rand_distractors(
            cfo_gen, 0,
            custom_vals=[npbt + dep + int_exp - wc_effect, npbt + dep - int_exp + wc_effect, npbt + dep + int_exp, cfo_gen + 2 * (cred_close - cred_open)],
        )
        exp = f"Ops before WC = {fmt_rand(npbt + dep + int_exp)}. WC changes: Inv ({fmt_rand(-(inv_close - inv_open))}), Deb ({fmt_rand(-(deb_close - deb_open))}), Cred ({fmt_rand(cred_close - cred_open)}). Cash generated = {ans}."
        return add_q("medium", "Cash Generated from Operations", q, ans, wrs, exp, "Application", diag)

    def b_med_tax_and_dividends_paid(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        is_tax = r.random() < 0.5
        open_bal = r.randint(25, 110) * 1000
        expense = r.randint(140, 480) * 1000
        close_bal = r.randint(20, 95) * 1000
        paid = open_bal + expense - close_bal
        label = "SARS (Income Tax)" if is_tax else "Shareholders for Dividends"
        exp_lbl = "Income tax for the year" if is_tax else "Total dividends declared (interim + final)"
        diag = {
            "type": "accounting_t_account",
            "config": {
                "title": label,
                "debit": [["Bank (Paid)", "?"], ["Balance c/d", fmt_rand(close_bal)]],
                "credit": [["Balance b/d", fmt_rand(open_bal)], [exp_lbl, fmt_rand(expense)]],
            },
        } if r.random() < 0.4 else None
        q = (
            f"From the books of {comp}, {label} had an opening credit balance of {fmt_rand(open_bal)} and a closing credit balance of {fmt_rand(close_bal)}. "
            f"{exp_lbl} was {fmt_rand(expense)}. Calculate the cash paid during the year."
        )
        ans, wrs = acc_rand_distractors(
            paid, 0,
            custom_vals=[expense - open_bal + close_bal, expense, open_bal + close_bal + expense, paid + close_bal],
        )
        exp = f"Cash paid = Opening ({fmt_rand(open_bal)}) + {exp_lbl} ({fmt_rand(expense)}) - Closing ({fmt_rand(close_bal)}) = {ans}."
        return add_q("medium", "Taxation / Dividends Paid", q, ans, wrs, exp, "Routine Procedures", diag)

    def b_med_fixed_assets_purchased(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        open_cv = r.randint(900, 2800) * 1000
        close_cv = open_cv + r.randint(150, 750) * 1000
        dep = r.randint(110, 320) * 1000
        disp_cv = r.randint(45, 190) * 1000
        purchases = close_cv - open_cv + dep + disp_cv
        q = (
            f"{comp}'s Fixed Assets carrying value rose from {fmt_rand(open_cv)} to {fmt_rand(close_cv)}. "
            f"During the year, depreciation was {fmt_rand(dep)} and assets with a carrying value of {fmt_rand(disp_cv)} were sold. "
            f"Calculate the cash outflow for Fixed Assets Purchased."
        )
        ans, wrs = acc_rand_distractors(
            purchases, 0,
            custom_vals=[close_cv - open_cv, close_cv - open_cv - dep + disp_cv, close_cv - open_cv + dep - disp_cv, purchases - dep],
        )
        exp = f"Purchases = Closing CV ({fmt_rand(close_cv)}) - Opening CV ({fmt_rand(open_cv)}) + Dep ({fmt_rand(dep)}) + Disposals at CV ({fmt_rand(disp_cv)}) = {ans}."
        return add_q("medium", "Fixed Assets Purchased", q, ans, wrs, exp, "Application")

    # ── HARD POOL ─────────────────────────────────────────────────────────────
    def b_hard_operating_activities_net(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        cfo_gen = r.randint(520, 1950) * 1000
        int_paid = r.randint(45, 155) * 1000
        tax_open = r.randint(20, 75) * 1000
        tax_is = r.randint(140, 420) * 1000
        tax_close = r.randint(18, 80) * 1000
        tax_paid = tax_open + tax_is - tax_close

        div_open = r.randint(60, 180) * 1000
        div_interim = r.randint(50, 160) * 1000
        div_final = r.randint(70, 210) * 1000
        div_paid = div_open + div_interim

        net_ops = cfo_gen - int_paid - tax_paid - div_paid
        q = (
            f"{comp} recorded Cash Generated from Operations of {fmt_rand(cfo_gen)} and paid Interest of {fmt_rand(int_paid)}. "
            f"SARS (Income Tax) moved from {fmt_rand(tax_open)} (Cr) to {fmt_rand(tax_close)} (Cr) with an Income Statement tax charge of {fmt_rand(tax_is)}. "
            f"Shareholders for Dividends moved from {fmt_rand(div_open)} (Cr) to {fmt_rand(div_final)} (Cr) after interim dividends of {fmt_rand(div_interim)} were paid and final dividends of {fmt_rand(div_final)} were declared. "
            f"Calculate Net Cash Flow from Operating Activities."
        )
        ans, wrs = acc_rand_distractors(
            net_ops, 0, allow_negative=True,
            custom_vals=[cfo_gen - int_paid - tax_is - (div_interim + div_final), net_ops + div_final, net_ops + int_paid, cfo_gen - tax_paid - div_paid],
        )
        exp = f"Tax paid = {fmt_rand(tax_paid)}; Dividends paid = {fmt_rand(div_paid)}. Net Ops = {fmt_rand(cfo_gen)} - {fmt_rand(int_paid)} - {fmt_rand(tax_paid)} - {fmt_rand(div_paid)} = {ans}."
        return add_q("hard", "Full Operating Cash Flow", q, ans, wrs, exp, "Analysis")

    def b_hard_investing_activities_net(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        open_cv = r.randint(1200, 3200) * 1000
        close_cv = open_cv + r.randint(200, 850) * 1000
        dep = r.randint(150, 380) * 1000
        disp_cv = r.randint(80, 240) * 1000
        purch = close_cv - open_cv + dep + disp_cv
        fd_open = r.randint(150, 500) * 1000
        fd_close = fd_open + r.randint(-90, 140) * 1000
        fd_cash_effect = fd_open - fd_close  # decrease = cash inflow (+); increase = cash outflow (-)
        net_inv = -purch + disp_cv + fd_cash_effect
        q = (
            f"From {comp}'s statements: Fixed Assets CV rose from {fmt_rand(open_cv)} to {fmt_rand(close_cv)} "
            f"(depreciation {fmt_rand(dep)}, disposals at carrying value {fmt_rand(disp_cv)} sold at carrying value). "
            f"Fixed Deposit changed from {fmt_rand(fd_open)} to {fmt_rand(fd_close)}. "
            f"Calculate Net Cash Flow from Investing Activities (negative = net outflow)."
        )
        ans, wrs = acc_rand_distractors(
            net_inv, 0, allow_negative=True,
            custom_vals=[-purch + disp_cv - fd_cash_effect, -purch + fd_cash_effect, -(close_cv - open_cv) + fd_cash_effect, net_inv + disp_cv],
        )
        exp = f"Purchases = -{fmt_rand(purch)}, disposal proceeds = +{fmt_rand(disp_cv)}, Fixed Deposit change = {fmt_rand(fd_cash_effect)}. Net Investing = {ans}."
        return add_q("hard", "Full Investing Cash Flow", q, ans, wrs, exp, "Analysis")

    def b_hard_solve_missing_cash_section(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        ops = r.randint(350, 1200) * 1000
        inv = -r.randint(280, 950) * 1000
        fin = r.randint(-200, 650) * 1000
        open_cash = r.randint(-120, 220) * 1000
        close_cash = open_cash + ops + inv + fin
        q = (
            f"In {comp}'s Cash Flow Statement, Net Cash from Operating Activities is {fmt_rand(ops)}, "
            f"Cash Flows from Investing Activities is {fmt_rand(inv)}, opening Cash and Cash Equivalents was {fmt_rand(open_cash)}, "
            f"and closing Cash and Cash Equivalents is {fmt_rand(close_cash)}. "
            f"Deduce the Net Cash Flows from Financing Activities."
        )
        ans, wrs = acc_rand_distractors(
            fin, 0, allow_negative=True,
            custom_vals=[close_cash - open_cash, ops + inv, fin + open_cash, -fin],
        )
        exp = f"Net change = {fmt_rand(close_cash - open_cash)} = Ops + Inv + Fin. Fin = {fmt_rand(close_cash - open_cash)} - ({fmt_rand(ops)} + {fmt_rand(inv)}) = {ans}."
        return add_q("hard", "Reconciling Cash Flow Sections", q, ans, wrs, exp, "Analysis")

    def inv_chg_val(x: int) -> int:
        return x

    builders = {
        "easy": [b_easy_activity_classification, b_easy_net_change_cash, b_easy_net_change_cash, b_easy_net_change_cash, b_easy_financing_net, b_easy_financing_net, b_easy_financing_net],
        "medium": [b_med_cash_generated_from_operations, b_med_cash_generated_from_operations, b_med_tax_and_dividends_paid, b_med_tax_and_dividends_paid, b_med_fixed_assets_purchased, b_med_fixed_assets_purchased],
        "hard": [b_hard_operating_activities_net, b_hard_investing_activities_net, b_hard_solve_missing_cash_section],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/accounting/paper1_acc_cash_flow.json"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {out_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
