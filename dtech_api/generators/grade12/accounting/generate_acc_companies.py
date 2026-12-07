"""Grade 12 Accounting (Paper 1) — Companies & Corporate Governance generator."""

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

TOPIC_LABEL = "Companies & Corporate Governance"
PAPER = "Paper 1"


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper=PAPER)

    CONCEPTS = [
        ("External independent auditor", "expresses an unbiased opinion on whether the annual financial statements fairly present the company's position in terms of IFRS",
         ["Internal bookkeeper", "Chief Executive Officer", "Credit controller", "Remuneration committee clerk", "Trade union representative"]),
        ("King IV Code on Corporate Governance", "the ethical leadership and corporate governance framework requiring transparency, accountability, and triple-bottom-line reporting",
         ["International Financial Reporting Standard 9", "South African Income Tax Act", "Basic Conditions of Employment Act", "Close Corporations Act", "National Credit Act"]),
        ("Unqualified (clean) audit report", "an audit opinion stating that the financial statements fairly represent the company's financial position without material misstatements",
         ["Adverse audit report", "Qualified audit report", "Disclaimer of opinion", "Provisional tax assessment", "Insolvency notice"]),
        ("Limited liability of shareholders", "shareholders can only lose the capital invested in their shares and are not personally liable for the company's debts",
         ["Unlimited joint liability", "Director fiduciary indemnity", "Preferred dividend accumulation", "Share premium capitalisation", "Provisional tax deferral"]),
        ("Matching GAAP principle", "expenses must be recognised in the same accounting period as the income they helped generate",
         ["Historical cost principle", "Prudence principle", "Materiality principle", "Business entity rule", "Going concern assumption"]),
    ]

    def b_easy_concepts(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        term, desc, wrs = r.choice(CONCEPTS)
        q = f"In the corporate governance records of {comp}, which concept/role matches: {desc}?"
        exp = f"{term} is defined under CAPS Grade 12 Companies as {desc}."
        return add_q("easy", "Corporate Governance & GAAP", q, term, wrs, exp, "Knowledge")

    def b_easy_share_issue_proceeds(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        n_shares = r.randint(120, 950) * 100
        price_cents = r.randint(450, 1850)
        proceeds = n_shares * (price_cents / 100.0)
        q = (
            f"{comp} issues {fmt_int(n_shares)} new ordinary shares on the JSE at R{price_cents / 100:.2f} per share "
            f"for cash. Calculate the total proceeds credited to Ordinary Share Capital."
        )
        ans, wrs = acc_rand_distractors(
            proceeds, 0,
            custom_vals=[n_shares * price_cents, proceeds * 0.5, proceeds * 2.0, proceeds + n_shares, n_shares * (price_cents // 100)],
        )
        exp = f"Proceeds = {fmt_int(n_shares)} shares × R{price_cents / 100:.2f} = {ans}."
        return add_q("easy", "Issue of Ordinary Shares", q, ans, wrs, exp, "Routine Procedures")

    def b_easy_interim_dividend_payout(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        n_shares = r.randint(250, 1800) * 1000
        dps_cents = r.randint(18, 95)
        payout = n_shares * (dps_cents / 100.0)
        q = (
            f"{comp} has {fmt_int(n_shares)} issued ordinary shares and declares an interim dividend of "
            f"{dps_cents} cents per share. Calculate the total interim dividend paid out."
        )
        ans, wrs = acc_rand_distractors(
            payout, 0,
            custom_vals=[n_shares * dps_cents, payout / 10.0, payout * 2.0, payout * 0.5, payout + n_shares * 0.1],
        )
        exp = f"Interim dividend = {fmt_int(n_shares)} × R{dps_cents / 100:.2f} = {ans}."
        return add_q("easy", "Dividends on Ordinary Shares", q, ans, wrs, exp, "Routine Procedures")

    def b_easy_unissued_shares(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        auth_k = r.randint(1500, 6000)
        issued_pct = r.randint(40, 88)
        issued_k = int(round(auth_k * issued_pct / 100.0))
        unissued = (auth_k - issued_k) * 1000
        q = (
            f"{comp} has an authorised share capital of {fmt_int(auth_k * 1000)} ordinary shares, of which "
            f"{fmt_int(issued_k * 1000)} shares have been issued to date. How many unissued shares remain available?"
        )
        ans, wrs = acc_numeric_distractors(
            unissued, unit="shares", decimals=0,
            custom_vals=[issued_k * 1000, auth_k * 1000, unissued * 0.5, unissued + 100000, unissued * 1.5],
        )
        exp = f"Unissued shares = {fmt_int(auth_k * 1000)} - {fmt_int(issued_k * 1000)} = {fmt_int(unissued)} shares."
        return add_q("easy", "Authorised vs Issued Shares", q, ans, wrs, exp, "Routine Procedures")

    # ── MEDIUM POOL ───────────────────────────────────────────────────────────
    def b_med_avg_price_and_buyback(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        n_shares = r.randint(400, 2200) * 1000
        avg_cents = r.randint(500, 1450)
        osc_bal = n_shares * (avg_cents / 100.0)
        bb_shares = r.randint(40, 180) * 1000
        prem_cents = r.randint(80, 420)
        bb_cents = avg_cents + prem_cents
        total_paid = bb_shares * (bb_cents / 100.0)
        osc_portion = bb_shares * (avg_cents / 100.0)
        ret_portion = bb_shares * (prem_cents / 100.0)

        ask_ret = r.random() < 0.55
        diag = {
            "type": "accounting_t_account",
            "config": {
                "title": f"{comp}: Ordinary Share Capital",
                "debit": [[f"Bank ({fmt_int(bb_shares)} repurchased)", "?"], ["Balance c/d", fmt_rand(osc_bal - osc_portion)]],
                "credit": [["Balance b/d", fmt_rand(osc_bal)]],
            },
        } if (not ask_ret and r.random() < 0.45) else None

        if ask_ret:
            q = (
                f"{comp} has {fmt_int(n_shares)} issued shares with an Ordinary Share Capital balance of {fmt_rand(osc_bal)}. "
                f"Directors repurchase {fmt_int(bb_shares)} shares at R{bb_cents / 100:.2f} per share (total paid: {fmt_rand(total_paid)}). "
                f"How much must be debited to Retained Income for this share buy-back?"
            )
            ans, wrs = acc_rand_distractors(
                ret_portion, 0,
                custom_vals=[osc_portion, total_paid, total_paid - ret_portion, ret_portion * 2.0, ret_portion * 0.5],
            )
            exp = f"Average price = {fmt_rand(osc_bal)} / {fmt_int(n_shares)} = R{avg_cents / 100:.2f}. Premium above average = R{prem_cents / 100:.2f}/share × {fmt_int(bb_shares)} = {ans} debited to Retained Income."
        else:
            q = (
                f"{comp} holds {fmt_int(n_shares)} ordinary shares in issue with Ordinary Share Capital of {fmt_rand(osc_bal)}. "
                f"The company buys back {fmt_int(bb_shares)} shares at R{bb_cents / 100:.2f} per share. "
                f"What amount reduces Ordinary Share Capital at the average share price?"
            )
            ans, wrs = acc_rand_distractors(
                osc_portion, 0,
                custom_vals=[total_paid, ret_portion, osc_bal - osc_portion, osc_portion * 1.2, osc_portion * 0.5],
            )
            exp = f"Average issue price = R{avg_cents / 100:.2f}. Share capital portion = {fmt_int(bb_shares)} × R{avg_cents / 100:.2f} = {ans}."
        return add_q("medium", "Share Buy-Back Calculation", q, ans, wrs, exp, "Application", diag)

    def b_med_sars_income_tax_ledger(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        open_cr = r.randint(15, 65) * 1000
        prov1 = r.randint(80, 220) * 1000
        prov2 = r.randint(80, 220) * 1000
        open_paid = open_cr
        actual_tax = prov1 + prov2 + r.randint(-28, 42) * 1000
        # Dr: open settlement? Wait if opening Cr b/d, bank paid open_cr + prov1 + prov2
        total_dr_bank = open_paid + prov1 + prov2
        total_cr = open_cr + actual_tax
        # Closing balance = actual_tax - (prov1 + prov2) = Cr if positive, Dr if negative
        closing = total_cr - total_dr_bank
        diag = {
            "type": "accounting_t_account",
            "config": {
                "title": "SARS (Income Tax)",
                "debit": [["Bank (Prev balance & Prov 1)", fmt_rand(open_paid + prov1)], ["Bank (2nd Provisional)", fmt_rand(prov2)]],
                "credit": [["Balance b/d", fmt_rand(open_cr)], ["Income tax (IS)", fmt_rand(actual_tax)]],
            },
        } if r.random() < 0.4 else None
        q = (
            f"At the start of the year, {comp} owed SARS (Income Tax) {fmt_rand(open_cr)} (Cr balance). "
            f"During the year, provisional tax and prior-year tax payments totalled {fmt_rand(total_dr_bank)}. "
            f"Total income tax expense for the year in the Income Statement was {fmt_rand(actual_tax)}. "
            f"Calculate the net closing balance on the SARS (Income Tax) account (positive = payable Cr; negative = receivable Dr)."
        )
        ans, wrs = acc_rand_distractors(
            closing, 0, allow_negative=True,
            custom_vals=[-closing if closing != 0 else 12000, actual_tax - prov1 - prov2 + open_cr, total_dr_bank - actual_tax, closing + open_cr],
        )
        exp = f"Credits ({fmt_rand(open_cr)} + {fmt_rand(actual_tax)} = {fmt_rand(total_cr)}) minus Debits ({fmt_rand(total_dr_bank)}) = {ans}."
        return add_q("medium", "SARS (Income Tax) Ledger", q, ans, wrs, exp, "Routine Procedures", diag)

    def b_med_shareholders_for_dividends(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        open_cr = r.randint(45, 190) * 1000
        interim = r.randint(60, 240) * 1000
        final_decl = r.randint(75, 290) * 1000
        div_paid = open_cr + interim
        total_div_statement = interim + final_decl
        diag = {
            "type": "accounting_t_account",
            "config": {
                "title": "Shareholders for Dividends",
                "debit": [["Bank (Paid)", "?"], ["Balance c/d", fmt_rand(final_decl)]],
                "credit": [["Balance b/d", fmt_rand(open_cr)], ["Appropriation (Interim)", fmt_rand(interim)], ["Appropriation (Final)", fmt_rand(final_decl)]],
            },
        } if r.random() < 0.4 else None
        q = (
            f"{comp} had an opening credit balance of {fmt_rand(open_cr)} in Shareholders for Dividends. "
            f"Total dividends declared for the financial year (interim plus final) were {fmt_rand(total_div_statement)}, "
            f"and the closing balance payable for final dividends is {fmt_rand(final_decl)}. "
            f"Calculate the total cash dividends actually paid during the year."
        )
        ans, wrs = acc_rand_distractors(
            div_paid, 0,
            custom_vals=[total_div_statement, open_cr + final_decl, interim + final_decl - open_cr, div_paid + final_decl, open_cr + total_div_statement],
        )
        exp = f"Dividends paid = Opening Payable ({fmt_rand(open_cr)}) + Declared ({fmt_rand(total_div_statement)}) - Closing Payable ({fmt_rand(final_decl)}) = {ans}."
        return add_q("medium", "Dividends Ledger & Cash Paid", q, ans, wrs, exp, "Routine Procedures", diag)

    def b_med_npbt_tax_rate(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        tax_rate = r.choice([27, 28, 29, 30])
        npbt = r.randint(450, 2400) * 1000
        tax = round(npbt * tax_rate / 100.0)
        npat = npbt - tax
        q = (
            f"{comp} reports a Net Profit Before Tax of {fmt_rand(npbt)}. If corporate income tax is levied at "
            f"{tax_rate}% of net profit before tax, calculate Net Profit After Tax."
        )
        ans, wrs = acc_rand_distractors(
            npat, 0,
            custom_vals=[tax, npbt, npbt + tax, round(npbt / (1 + tax_rate / 100.0)), npat * 0.5],
        )
        exp = f"Income tax = {tax_rate}% × {fmt_rand(npbt)} = {fmt_rand(tax)}. NPAT = {fmt_rand(npbt)} - {fmt_rand(tax)} = {ans}."
        return add_q("medium", "Income Tax & NPAT", q, ans, wrs, exp, "Routine Procedures")

    # ── HARD POOL ─────────────────────────────────────────────────────────────
    def b_hard_share_capital_and_retained_notes(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        s_open = r.randint(500, 1500) * 1000
        p_open_cents = r.randint(400, 900)
        c_open = s_open * (p_open_cents / 100.0)

        s_new = r.randint(150, 500) * 1000
        p_new_cents = p_open_cents + r.randint(120, 480)
        c_new = s_new * (p_new_cents / 100.0)

        tot_shares_mid = s_open + s_new
        tot_cap_mid = c_open + c_new
        # Exact average share price in cents rounded to 2 decimal places or clean integer cents
        # Ensure clean exact average cents by choosing c_new nicely? Even simpler: keep exact avg_price float and round closing Share Capital
        avg_price = tot_cap_mid / tot_shares_mid
        s_bb = r.randint(50, 180) * 1000
        bb_price_cents = int(round(avg_price * 100)) + r.randint(90, 350)
        bb_osc = round(s_bb * avg_price)
        bb_ret = round(s_bb * (bb_price_cents / 100.0) - bb_osc)
        closing_osc = round(tot_cap_mid - bb_osc)

        ret_open = r.randint(320, 950) * 1000
        npat = r.randint(420, 1450) * 1000
        interim = r.randint(120, 280) * 1000
        final_div = r.randint(140, 320) * 1000
        closing_ret = ret_open + npat - bb_ret - interim - final_div

        if r.random() < 0.5:
            q = (
                f"{comp} began the year with {fmt_int(s_open)} shares (Share Capital: {fmt_rand(c_open)}). "
                f"During the year, {fmt_int(s_new)} new shares were issued for {fmt_rand(c_new)}, and immediately afterwards "
                f"{fmt_int(s_bb)} shares were repurchased at R{bb_price_cents / 100:.2f} per share. "
                f"Calculate the closing balance of Ordinary Share Capital at year-end (to the nearest Rand)."
            )
            ans, wrs = acc_rand_distractors(
                closing_osc, 0,
                custom_vals=[round(tot_cap_mid - s_bb * bb_price_cents / 100.0), tot_cap_mid, round(c_open + c_new - bb_ret), closing_osc + bb_ret],
            )
            exp = f"Weighted average price = {fmt_rand(tot_cap_mid)} / {fmt_int(tot_shares_mid)} = R{avg_price:.4f}. Buy-back share capital reduction = {fmt_int(s_bb)} × R{avg_price:.4f} = {fmt_rand(bb_osc)}. Closing Share Capital = {ans}."
            return add_q("hard", "Ordinary Share Capital Note", q, ans, wrs, exp, "Analysis")
        else:
            avg_disp_cents = int(round(avg_price * 100))
            bb_ret_disp = round(s_bb * (bb_price_cents - avg_disp_cents) / 100.0)
            closing_ret_disp = ret_open + npat - bb_ret_disp - interim - final_div
            q = (
                f"{comp} reports opening Retained Income of {fmt_rand(ret_open)} and Net Profit After Tax of {fmt_rand(npat)}. "
                f"Interim dividends paid were {fmt_rand(interim)}, final dividends declared were {fmt_rand(final_div)}, "
                f"and {fmt_int(s_bb)} shares (average issue price R{avg_disp_cents / 100:.2f}) were bought back at R{bb_price_cents / 100:.2f} per share. "
                f"Calculate the closing Retained Income balance (to the nearest Rand)."
            )
            ans, wrs = acc_rand_distractors(
                closing_ret_disp, 0,
                custom_vals=[ret_open + npat - interim - final_div, round(closing_ret_disp - bb_osc), round(ret_open + npat - bb_ret_disp - interim), closing_ret_disp + bb_ret_disp],
            )
            exp = f"Buy-back premium on Retained Income = {fmt_int(s_bb)} × (R{bb_price_cents / 100:.2f} - R{avg_disp_cents / 100:.2f}) = {fmt_rand(bb_ret_disp)}. Closing Retained Income = {fmt_rand(ret_open)} + {fmt_rand(npat)} - {fmt_rand(bb_ret_disp)} - {fmt_rand(interim)} - {fmt_rand(final_div)} = {ans}."
            return add_q("hard", "Retained Income Note", q, ans, wrs, exp, "Analysis")

    def b_hard_backsolve_npbt(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        tax_rate = r.choice([27, 28, 30])
        npbt = r.randint(650, 3200) * 1000
        npat = round(npbt * (1.0 - tax_rate / 100.0))
        tax = npbt - npat
        q = (
            f"After deducting corporate income tax at {tax_rate}%, {comp} recorded a Net Profit After Tax of {fmt_rand(npat)}. "
            f"Calculate the exact income tax expense for the year."
        )
        ans, wrs = acc_rand_distractors(
            tax, 0,
            custom_vals=[round(npat * tax_rate / 100.0), npbt, npat + round(npat * tax_rate / 100.0), round(tax * 0.5), round(tax * 1.5)],
        )
        exp = f"NPAT = {100 - tax_rate}% of NPBT, so NPBT = {fmt_rand(npat)} / 0.{100 - tax_rate} = {fmt_rand(npbt)}, giving tax = {ans}."
        return add_q("hard", "Income Tax Back-Solve", q, ans, wrs, exp, "Analysis")

    def b_hard_majority_shareholding(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        cur_tot = r.randint(800, 2400) * 1000
        pct_owner = r.randint(52, 64)
        owner_shares = int(round(cur_tot * pct_owner / 100.0))
        new_tot = cur_tot + r.randint(300, 900) * 1000
        min_needed_total = new_tot // 2 + 1
        extra_needed = max(0, min_needed_total - owner_shares)
        new_pct_if_none = round((owner_shares / new_tot) * 100.0, 2)
        if r.random() < 0.55:
            q = (
                f"Shareholder M. Khumalo owns {fmt_int(owner_shares)} of the {fmt_int(cur_tot)} issued shares in {comp} "
                f"({pct_owner:.0f}% control). The directors plan to issue an additional {fmt_int(new_tot - cur_tot)} shares. "
                f"What minimum number of these new shares must M. Khumalo purchase to retain a strict majority (> 50%)?"
            )
            ans, wrs = acc_numeric_distractors(
                extra_needed, unit="shares", decimals=0,
                custom_vals=[min_needed_total, (new_tot - cur_tot) // 2 + 1, owner_shares, extra_needed + 10000, extra_needed - 1 if extra_needed > 1 else 5000],
            )
            exp = f"New total = {fmt_int(new_tot)} shares; majority requires {fmt_int(min_needed_total)} shares. Extra needed = {fmt_int(min_needed_total)} - {fmt_int(owner_shares)} = {fmt_int(extra_needed)} shares."
        else:
            q = (
                f"A founder owns {fmt_int(owner_shares)} shares out of {fmt_int(cur_tot)} issued shares in {comp}. "
                f"If the company issues {fmt_int(new_tot - cur_tot)} new shares purely to outside institutional investors, "
                f"what will the founder's diluted shareholding percentage become?"
            )
            ans, wrs = acc_numeric_distractors(
                new_pct_if_none, unit="%", decimals=2,
                custom_vals=[round((owner_shares / cur_tot) * 100.0, 2), round((owner_shares / (new_tot - cur_tot)) * 100.0, 2), new_pct_if_none * 0.5, min(95.0, new_pct_if_none + 10.0)],
            )
            exp = f"Diluted % = {fmt_int(owner_shares)} / {fmt_int(new_tot)} × 100 = {new_pct_if_none:.2f}%."
        return add_q("hard", "Majority Shareholding & Control", q, ans, wrs, exp, "Evaluation")

    builders = {
        "easy": [b_easy_concepts, b_easy_share_issue_proceeds, b_easy_share_issue_proceeds, b_easy_share_issue_proceeds, b_easy_interim_dividend_payout, b_easy_interim_dividend_payout, b_easy_unissued_shares, b_easy_unissued_shares],
        "medium": [b_med_avg_price_and_buyback, b_med_avg_price_and_buyback, b_med_sars_income_tax_ledger, b_med_shareholders_for_dividends, b_med_npbt_tax_rate],
        "hard": [b_hard_share_capital_and_retained_notes, b_hard_share_capital_and_retained_notes, b_hard_backsolve_npbt, b_hard_majority_shareholding],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/accounting/paper1_acc_companies.json"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {out_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
