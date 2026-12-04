"""Grade 12 Accounting (Paper 2) — Reconciliations & Internal Control generator."""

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

TOPIC_LABEL = "Reconciliations & Internal Control"
PAPER = "Paper 2"


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper=PAPER)

    def b_easy_recon_entry_placement(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        amt = r.randint(12, 185) * 100
        cases = [
            (f"monthly bank service fees and EFT transaction charges of {fmt_rand(amt)} on the Bank Statement", "Cash Payments Journal (CPJ)",
             ["Cash Receipts Journal (CRJ)", "Bank Reconciliation Statement — Credit", "Bank Reconciliation Statement — Debit", "Debtors Journal", "Creditors Journal"]),
            (f"direct EFT deposit of {fmt_rand(amt)} received from a tenant on the Bank Statement", "Cash Receipts Journal (CRJ)",
             ["Cash Payments Journal (CPJ)", "Bank Reconciliation Statement — Credit", "Bank Reconciliation Statement — Debit", "Creditors Journal", "Petty Cash Journal"]),
            (f"outstanding deposit of {fmt_rand(amt)} recorded in CRJ on the 30th but not yet on Bank Statement", "Bank Reconciliation Statement — Credit",
             ["Cash Receipts Journal (CRJ)", "Cash Payments Journal (CPJ)", "Bank Reconciliation Statement — Debit", "Debtors Allowances Journal", "General Journal"]),
            (f"EFT payment issued to a supplier for {fmt_rand(amt)} recorded in CPJ that clears the bank next month", "Bank Reconciliation Statement — Debit",
             ["Bank Reconciliation Statement — Credit", "Cash Payments Journal (CPJ)", "Cash Receipts Journal (CRJ)", "Creditors Allowances Journal", "Petty Cash Journal"]),
            (f"debit order of {fmt_rand(amt)} for business insurance appearing on the Bank Statement", "Cash Payments Journal (CPJ)",
             ["Cash Receipts Journal (CRJ)", "Bank Reconciliation Statement — Credit", "Bank Reconciliation Statement — Debit", "Creditors Journal", "Sales Journal"]),
        ]
        desc, corr, wrs = r.choice(cases)
        q = f"During {comp}'s month-end bank reconciliation, how should {desc} be treated?"
        exp = f"Items missing from business books go to CRJ/CPJ; timing differences already in the books go to the Bank Reconciliation Statement ({corr})."
        return add_q("easy", "Bank Reconciliation Principles", q, corr, wrs, exp, "Comprehension")

    def b_easy_crj_cpj_bank_update(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        open_bank = r.randint(15, 95) * 1000
        crj_tot = r.randint(45, 190) * 1000
        cpj_tot = r.randint(35, 175) * 1000
        bank_chg = r.randint(4, 24) * 100
        direct_dep = r.randint(15, 65) * 100
        new_bank = open_bank + crj_tot + direct_dep - cpj_tot - bank_chg
        q = (
            f"{comp}'s Bank account had an opening debit balance of {fmt_rand(open_bank)}. "
            f"Provisional CRJ and CPJ totals were {fmt_rand(crj_tot)} and {fmt_rand(cpj_tot)} respectively. "
            f"Before closing off, a direct tenant deposit of {fmt_rand(direct_dep)} and bank charges of {fmt_rand(bank_chg)} must be entered. "
            f"Calculate the final adjusted Bank balance."
        )
        ans, wrs = acc_rand_distractors(
            new_bank, 0, allow_negative=True,
            custom_vals=[open_bank + crj_tot - cpj_tot, new_bank - 2 * direct_dep, new_bank + 2 * bank_chg, new_bank - bank_chg],
        )
        exp = f"Adjusted Bank = {fmt_rand(open_bank)} + {fmt_rand(crj_tot)} + {fmt_rand(direct_dep)} - {fmt_rand(cpj_tot)} - {fmt_rand(bank_chg)} = {ans}."
        return add_q("easy", "Bank Account Adjustments", q, ans, wrs, exp, "Routine Procedures")

    def b_easy_debtor_creditor_bal(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        is_deb = r.random() < 0.5
        open_b = r.randint(45, 220) * 1000
        cred_tr = r.randint(90, 380) * 1000
        ret = r.randint(8, 35) * 1000
        cash = r.randint(70, 310) * 1000
        disc = r.randint(3, 18) * 1000
        close_b = open_b + cred_tr - ret - cash - disc
        if is_deb:
            q = (
                f"{comp}'s Debtors Control opening balance was {fmt_rand(open_b)}. Credit sales totalled {fmt_rand(cred_tr)}, "
                f"sales returns {fmt_rand(ret)}, receipts from debtors {fmt_rand(cash)}, and discount allowed {fmt_rand(disc)}. "
                f"Calculate the closing Debtors Control balance."
            )
            exp = f"Closing Debtors = {fmt_rand(open_b)} + {fmt_rand(cred_tr)} - {fmt_rand(ret)} - {fmt_rand(cash)} - {fmt_rand(disc)} = {fmt_rand(close_b)}."
        else:
            q = (
                f"{comp}'s Creditors Control opening balance was {fmt_rand(open_b)}. Credit purchases totalled {fmt_rand(cred_tr)}, "
                f"purchases returns {fmt_rand(ret)}, payments to creditors {fmt_rand(cash)}, and discount received {fmt_rand(disc)}. "
                f"Calculate the closing Creditors Control balance."
            )
            exp = f"Closing Creditors = {fmt_rand(open_b)} + {fmt_rand(cred_tr)} - {fmt_rand(ret)} - {fmt_rand(cash)} - {fmt_rand(disc)} = {fmt_rand(close_b)}."
        ans, wrs = acc_rand_distractors(close_b, 0, custom_vals=[close_b + 2 * disc, close_b + 2 * ret, cred_tr - cash, close_b - open_b])
        return add_q("easy", "Control Account Balances", q, ans, wrs, exp, "Routine Procedures")

    # ── MEDIUM POOL ───────────────────────────────────────────────────────────
    def b_med_bank_recon_balance(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        stmt_cr = r.randint(25, 145) * 1000
        out_dep = r.randint(12, 48) * 1000
        out_eft1 = r.randint(8, 32) * 1000
        out_eft2 = r.randint(6, 26) * 1000
        bank_err_dr = r.randint(2, 14) * 1000  # Bank erroneously debited another company's fee -> must CREDIT (+) on recon
        recon_bal = stmt_cr + out_dep - out_eft1 - out_eft2 + bank_err_dr
        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": f"{comp}: Bank Recon Statement Data",
                "headers": ["Reconciling Item", "Amount"],
                "rows": [
                    ["Credit balance per Bank Statement", fmt_rand(stmt_cr)],
                    ["Outstanding deposit (30th)", fmt_rand(out_dep)],
                    ["Outstanding EFT No. 412 & 415", fmt_rand(out_eft1 + out_eft2)],
                    ["Erroneous bank debit on statement", fmt_rand(bank_err_dr)],
                ],
            },
        } if r.random() < 0.4 else None
        q = (
            f"At month-end, {comp}'s Bank Statement shows a favourable credit balance of {fmt_rand(stmt_cr)}. "
            f"An outstanding deposit of {fmt_rand(out_dep)}, two outstanding EFT payments of {fmt_rand(out_eft1)} and {fmt_rand(out_eft2)}, "
            f"and an erroneous bank debit of {fmt_rand(bank_err_dr)} (charged by the bank in error to {comp}) appear on reconciliation. "
            f"Calculate the reconciled Bank Account balance in {comp}'s General Ledger."
        )
        ans, wrs = acc_rand_distractors(
            recon_bal, 0, allow_negative=True,
            custom_vals=[recon_bal - 2 * bank_err_dr, stmt_cr - out_dep + out_eft1 + out_eft2, recon_bal + out_eft1, stmt_cr + out_dep - out_eft1],
        )
        exp = f"Reconciled Bank = {fmt_rand(stmt_cr)} + {fmt_rand(out_dep)} - {fmt_rand(out_eft1)} - {fmt_rand(out_eft2)} + {fmt_rand(bank_err_dr)} = {ans}."
        return add_q("medium", "Bank Reconciliation Statement", q, ans, wrs, exp, "Application", diag)

    def b_med_debtors_control_vs_list(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        true_bal = r.randint(110, 380) * 1000
        ctrl_err_overcast = r.randint(4, 18) * 1000
        inv_omitted_both = r.randint(5, 22) * 1000
        ctrl_prov = true_bal + ctrl_err_overcast - inv_omitted_both
        list_err_under = r.randint(3, 15) * 1000
        list_prov = true_bal - inv_omitted_both - list_err_under
        diag = {
            "type": "accounting_t_account",
            "config": {
                "title": f"{comp}: Debtors Control",
                "debit": [["Provisional Balance", fmt_rand(ctrl_prov)], ["Omitted invoice", fmt_rand(inv_omitted_both)]],
                "credit": [["DJ overcast error", fmt_rand(ctrl_err_overcast)], ["Correct Balance c/d", "?"]],
            },
        } if r.random() < 0.4 else None
        q = (
            f"{comp}'s Debtors Control provisional balance is {fmt_rand(ctrl_prov)}, while the Debtors List totals {fmt_rand(list_prov)}. "
            f"Investigation reveals: (1) The Debtors Journal was overcast by {fmt_rand(ctrl_err_overcast)}; "
            f"(2) A credit invoice of {fmt_rand(inv_omitted_both)} was completely omitted from both the DJ and the debtor's personal account; "
            f"(3) A receipt from a debtor of {fmt_rand(list_err_under)} was posted to Debtors Control but omitted from the debtor's individual account? "
            f"Wait — if instead a debtor's individual balance was undercast by {fmt_rand(list_err_under)}, calculate the corrected reconciled Debtors balance."
        )
        # Clean non-ambiguous wording without "Wait —":
        q = (
            f"{comp}'s Debtors Control provisional balance is {fmt_rand(ctrl_prov)}, while the Debtors List totals {fmt_rand(list_prov)}. "
            f"Errors found: (1) Debtors Journal total was overcast by {fmt_rand(ctrl_err_overcast)}; "
            f"(2) An invoice of {fmt_rand(inv_omitted_both)} was omitted completely from all journals and ledgers; "
            f"(3) One debtor's balance in the list was added short (undercast) by {fmt_rand(list_err_under)}. "
            f"Calculate the corrected reconciled Debtors Control and Debtors List balance."
        )
        ans, wrs = acc_rand_distractors(
            true_bal, 0,
            custom_vals=[ctrl_prov + inv_omitted_both, list_prov + inv_omitted_both, true_bal + list_err_under, true_bal - ctrl_err_overcast],
        )
        exp = f"Control: {fmt_rand(ctrl_prov)} - {fmt_rand(ctrl_err_overcast)} + {fmt_rand(inv_omitted_both)} = {ans}. List: {fmt_rand(list_prov)} + {fmt_rand(inv_omitted_both)} + {fmt_rand(list_err_under)} = {ans}."
        return add_q("medium", "Debtors Control & List Reconciliation", q, ans, wrs, exp, "Application", diag)

    def b_med_creditors_recon(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        stmt_bal = r.randint(42, 165) * 1000
        # Difference: invoice omitted on statement OR discount omitted OR goods returned
        ret_not_on_stmt = r.randint(4, 16) * 1000
        inv_wrong_sign_stmt = r.randint(3, 12) * 1000  # supplier omitted invoice or recorded payment twice? Let's make statement omit a payment made by business on 29th
        pmt_29 = r.randint(8, 28) * 1000
        true_cred = stmt_bal - ret_not_on_stmt - pmt_29 + inv_wrong_sign_stmt
        q = (
            f"A supplier's monthly statement sent to {comp} reflects {fmt_rand(stmt_bal)} owing. "
            f"Reconciliation shows: (1) Payment of {fmt_rand(pmt_29)} made on the 29th does not yet appear on the statement; "
            f"(2) Goods returned costing {fmt_rand(ret_not_on_stmt)} were omitted from the statement; "
            f"(3) An invoice of {fmt_rand(inv_wrong_sign_stmt)} charged after statement cut-off belongs to this month's purchases. "
            f"Calculate the reconciled amount owed to the supplier."
        )
        ans, wrs = acc_rand_distractors(
            true_cred, 0,
            custom_vals=[stmt_bal - pmt_29 + ret_not_on_stmt, stmt_bal + pmt_29 - ret_not_on_stmt, true_cred - 2 * inv_wrong_sign_stmt, stmt_bal - ret_not_on_stmt],
        )
        exp = f"Statement ({fmt_rand(stmt_bal)}) - Payment in transit ({fmt_rand(pmt_29)}) - Unrecorded return ({fmt_rand(ret_not_on_stmt)}) + Unrecorded invoice ({fmt_rand(inv_wrong_sign_stmt)}) = {ans}."
        return add_q("medium", "Creditors Ledger vs Statement", q, ans, wrs, exp, "Application")

    # ── HARD POOL ─────────────────────────────────────────────────────────────
    def b_hard_debtors_age_analysis(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        cur = r.randint(45, 160) * 1000
        d30 = r.randint(25, 95) * 1000
        d60 = r.randint(15, 65) * 1000
        d90 = r.randint(12, 55) * 1000
        tot = cur + d30 + d60 + d90
        overdue_beyond_30 = d60 + d90
        pct_over = round((overdue_beyond_30 / tot) * 100.0, 1)
        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": f"{comp}: Debtors Age Analysis (30-Day Terms)",
                "headers": ["Age Bracket", "Amount"],
                "rows": [
                    ["Current", fmt_rand(cur)],
                    ["30 days", fmt_rand(d30)],
                    ["60 days", fmt_rand(d60)],
                    ["90+ days", fmt_rand(d90)],
                ],
            },
        }
        q = (
            f"{comp} grants strict 30-day credit terms. From the Debtors Age Analysis (Current: {fmt_rand(cur)}; 30 days: {fmt_rand(d30)}; "
            f"60 days: {fmt_rand(d60)}; 90+ days: {fmt_rand(d90)}), calculate the percentage of total debtors that is OVERDUE (exceeding the 30-day credit limit)."
        )
        ans, wrs = acc_numeric_distractors(
            pct_over, unit="%", decimals=1,
            custom_vals=[round(((d30 + d60 + d90) / tot) * 100.0, 1), round((d90 / tot) * 100.0, 1), round((cur / tot) * 100.0, 1), pct_over * 0.5],
        )
        exp = f"Total debtors = {fmt_rand(tot)}. Amounts strictly exceeding 30-day terms = 60d + 90+d = {fmt_rand(overdue_beyond_30)}. Percentage overdue = ({fmt_rand(overdue_beyond_30)} / {fmt_rand(tot)}) × 100 = {pct_over:.1f}%."
        return add_q("hard", "Debtors Age Analysis Control", q, ans, wrs, exp, "Analysis", diag)

    def b_hard_bank_overdraft_recon(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        stmt_od = -r.randint(25, 110) * 1000  # Unfavourable Dr balance on bank statement
        out_dep = r.randint(18, 55) * 1000
        out_eft = r.randint(15, 48) * 1000
        # Wrong EFT error: bank debited R18 000 instead of R8 000 -> bank over-debited by R10 000 -> credit back +10 000
        wrong_amt = r.randint(18, 42) * 1000
        right_amt = r.randint(6, 16) * 1000
        err_adj = wrong_amt - right_amt
        ledger_bal = stmt_od + out_dep - out_eft + err_adj
        q = (
            f"{comp}'s Bank Statement shows an unfavourable debit (overdraft) balance of {fmt_rand(abs(stmt_od))}. "
            f"Reconciling items: (1) Outstanding deposit of {fmt_rand(out_dep)}; "
            f"(2) Outstanding EFT payment of {fmt_rand(out_eft)}; "
            f"(3) An EFT of {fmt_rand(right_amt)} was erroneously debited by the bank on the statement as {fmt_rand(wrong_amt)}. "
            f"Calculate the reconciled Bank Account balance in the General Ledger (negative = Overdraft / Cr)."
        )
        ans, wrs = acc_rand_distractors(
            ledger_bal, 0, allow_negative=True,
            custom_vals=[abs(stmt_od) + out_dep - out_eft + err_adj, stmt_od - out_dep + out_eft + err_adj, stmt_od + out_dep - out_eft - err_adj, ledger_bal - err_adj],
        )
        exp = f"Start = {fmt_rand(stmt_od)}. Add outstanding deposit (+{fmt_rand(out_dep)}), subtract outstanding EFT (-{fmt_rand(out_eft)}), and reverse bank over-debit (+{fmt_rand(err_adj)}). Reconciled balance = {ans}."
        return add_q("hard", "Overdraft & Bank Error Reconciliation", q, ans, wrs, exp, "Analysis")

    def b_hard_creditors_statement_full(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        ledger_prov = r.randint(58, 180) * 1000
        inv_missing_in_ledger = r.randint(9, 28) * 1000
        wrong_posting_to_other = r.randint(5, 19) * 1000  # invoice for this creditor posted to wrong creditor -> must add here
        dn_reversed = r.randint(4, 15) * 1000  # debit note deducted twice? no, credit note/return omitted -> subtract here
        true_bal = ledger_prov + inv_missing_in_ledger + wrong_posting_to_other - dn_reversed
        q = (
            f"In {comp}'s Creditors Ledger, account C04 shows a provisional balance of {fmt_rand(ledger_prov)}. "
            f"Audit checks uncover: (1) An invoice of {fmt_rand(inv_missing_in_ledger)} from C04 was completely unrecorded in the CJ; "
            f"(2) Credit purchases of {fmt_rand(wrong_posting_to_other)} from C04 were wrongly posted to creditor C09; "
            f"(3) A debit note of {fmt_rand(dn_reversed)} issued for goods returned to C04 was omitted from C04's account. "
            f"Calculate the true balance owed to C04."
        )
        ans, wrs = acc_rand_distractors(
            true_bal, 0,
            custom_vals=[true_bal + 2 * dn_reversed, ledger_prov + inv_missing_in_ledger - wrong_posting_to_other - dn_reversed, true_bal - 2 * wrong_posting_to_other, ledger_prov + inv_missing_in_ledger],
        )
        exp = f"True balance = {fmt_rand(ledger_prov)} + {fmt_rand(inv_missing_in_ledger)} + {fmt_rand(wrong_posting_to_other)} - {fmt_rand(dn_reversed)} = {ans}."
        return add_q("hard", "Creditors Individual Ledger Correction", q, ans, wrs, exp, "Analysis")

    builders = {
        "easy": [b_easy_recon_entry_placement, b_easy_crj_cpj_bank_update, b_easy_crj_cpj_bank_update, b_easy_crj_cpj_bank_update, b_easy_debtor_creditor_bal, b_easy_debtor_creditor_bal, b_easy_debtor_creditor_bal],
        "medium": [b_med_bank_recon_balance, b_med_bank_recon_balance, b_med_debtors_control_vs_list, b_med_creditors_recon],
        "hard": [b_hard_debtors_age_analysis, b_hard_bank_overdraft_recon, b_hard_creditors_statement_full],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/accounting/paper2_acc_reconciliations.json"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {out_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
