"""Grade 10 Accounting — VAT, Basic Cost Accounting, Cash Budgets and Ethics (Paper 2, Term 4)."""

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
    rand_distractors,
)

bank = Acc10Bank(
    filename="paper2_acc10_vat_cost_budgeting_ethics.json",
    prefix="acc10_vat",
    topic_name="VAT, Cost Accounting, Budgeting and Ethics",
    paper="Paper 2",
    term=4,
    default_seed=506,
)

# ---------------------------------------------------------------------------
# EASY (Lower Order)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Value Added Tax (VAT)", LOW, weight=3.5)
def easy_vat_input_vs_output_payable(rng):
    out_vat = rng.randrange(18000, 85000, 1000)
    in_vat = rng.randrange(8000, out_vat - 2000, 1000)
    payable = out_vat - in_vat
    return {
        "q": f"For a two-month VAT period, a business recorded Output VAT of {fmt_rand(out_vat, 0)} and Input VAT of {fmt_rand(in_vat, 0)}. Calculate the net VAT payable to SARS.",
        "a": fmt_rand(payable, 0),
        "wrongs": rand_distractors(payable, rng, extras=[out_vat + in_vat, out_vat, in_vat, payable * 2], dp=0),
        "memo": memo(
            f"Given: Output VAT $= {fmt_rand(out_vat, 0)}$, Input VAT $= {fmt_rand(in_vat, 0)}$.",
            "Formula: $\\text{VAT Payable} = \\text{Output VAT} - \\text{Input VAT}$.",
            f"Calculate: ${fmt_num(out_vat, 0)} - {fmt_num(in_vat, 0)}$.",
            f"Answer: {fmt_rand(payable, 0)}.",
        ),
    }


@bank.archetype("easy", "Basic Cost Accounting", LOW, weight=3.5)
def easy_prime_cost_and_total_cost(rng):
    dm = rng.randrange(20000, 80000, 2000)
    dl = rng.randrange(15000, 60000, 2000)
    fo = rng.randrange(10000, 40000, 2000)
    ask_prime = rng.choice([True, False])
    if ask_prime:
        prime = dm + dl
        return {
            "q": f"A small furniture workshop incurs Direct Material Cost of {fmt_rand(dm, 0)}, Direct Labour Cost of {fmt_rand(dl, 0)}, and Factory Overheads of {fmt_rand(fo, 0)}. Calculate the Prime Cost.",
            "a": fmt_rand(prime, 0),
            "wrongs": rand_distractors(prime, rng, extras=[dm + dl + fo, dm + fo, dl + fo, prime * 2], dp=0),
            "memo": memo(
                f"Given: $DM = {fmt_rand(dm, 0)}$, $DL = {fmt_rand(dl, 0)}$, $FO = {fmt_rand(fo, 0)}$.",
                "Formula: $\\text{Prime Cost} = \\text{Direct Materials} + \\text{Direct Labour}$.",
                f"Calculate: ${fmt_num(dm, 0)} + {fmt_num(dl, 0)}$.",
                f"Answer: {fmt_rand(prime, 0)}.",
            ),
        }
    tot = dm + dl + fo
    return {
        "q": f"A manufacturer records Direct Materials {fmt_rand(dm, 0)}, Direct Labour {fmt_rand(dl, 0)}, and Factory Overheads {fmt_rand(fo, 0)}. Calculate the Total Cost of Production.",
        "a": fmt_rand(tot, 0),
        "wrongs": rand_distractors(tot, rng, extras=[dm + dl, dm + fo, dl + fo, tot * 2], dp=0),
        "memo": memo(
            f"Given: $DM = {fmt_rand(dm, 0)}$, $DL = {fmt_rand(dl, 0)}$, $FO = {fmt_rand(fo, 0)}$.",
            "Formula: $\\text{Total Production Cost} = DM + DL + FO$.",
            f"Calculate: ${fmt_num(dm, 0)} + {fmt_num(dl, 0)} + {fmt_num(fo, 0)}$.",
            f"Answer: {fmt_rand(tot, 0)}.",
        ),
    }


@bank.archetype("easy", "Cash Budgets", LOW, weight=3.0)
def easy_cash_budget_closing_bank(rng):
    open_b = rng.randrange(5000, 35000, 1000)
    receipts = rng.randrange(25000, 90000, 2000)
    payments = rng.randrange(20000, open_b + receipts - 2000, 2000)
    close_b = open_b + receipts - payments
    return {
        "q": f"A Cash Budget projects an opening bank balance of {fmt_rand(open_b, 0)}, total cash receipts of {fmt_rand(receipts, 0)}, and total cash payments of {fmt_rand(payments, 0)}. Calculate the projected closing bank balance.",
        "a": fmt_rand(close_b, 0),
        "wrongs": rand_distractors(close_b, rng, extras=[receipts - payments, open_b + receipts, close_b + payments, close_b * 2], dp=0),
        "memo": memo(
            f"Given: Open $= {fmt_rand(open_b, 0)}$, Receipts $= {fmt_rand(receipts, 0)}$, Payments $= {fmt_rand(payments, 0)}$.",
            "Formula: $\\text{Closing Bank} = \\text{Opening} + \\text{Receipts} - \\text{Payments}$.",
            f"Calculate: ${fmt_num(open_b, 0)} + {fmt_num(receipts, 0)} - {fmt_num(payments, 0)}$.",
            f"Answer: {fmt_rand(close_b, 0)}.",
        ),
    }


@bank.archetype("easy", "Internal Control and Ethics", LOW)
def easy_internal_control_principles(rng):
    controls = [
        ("Division (segregation) of duties", "splitting cash handling, recording, and authorisation among different employees so no single person can commit and hide fraud"),
        ("Pre-numbered source documents", "ensuring every invoice or receipt is accounted for in sequence so missing transactions are detected"),
        ("Daily banking of cash receipts", "depositing cash into the bank every day to minimise theft risk on the premises"),
        ("Monthly bank reconciliation", "comparing business cash records independently against the Bank Statement"),
    ]
    ans, desc = rng.choice(controls)
    wrongs = [c[0] for c in controls if c[0] != ans] + ["Paying all suppliers in loose cash", "Ignoring minor stock deficits", "Allowing one clerk to approve and pay all invoices"]
    return {
        "q": f"Which internal control measure is described by: {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(f"Given: Control description = {desc}.", "Internal control protects business assets and ensures reliable records.", f"Match: {ans}.", f"Answer: {ans}."),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Middle Order)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Basic Cost Accounting", MID, weight=3.5)
def med_unit_cost_of_production(rng):
    units = rng.choice([200, 250, 400, 500, 800, 1000, 1200, 2000])
    dm = rng.randrange(15000, 60000, 2000)
    dl = rng.randrange(10000, 40000, 2000)
    fo = rng.randrange(8000, 30000, 2000)
    tot_cost = dm + dl + fo
    unit_cost = tot_cost / units
    return {
        "q": f"A factory produces ${units}$ school desks with Direct Materials {fmt_rand(dm, 0)}, Direct Labour {fmt_rand(dl, 0)}, and Factory Overheads {fmt_rand(fo, 0)}. Calculate the production cost per desk.",
        "a": fmt_rand(unit_cost),
        "wrongs": rand_distractors(unit_cost, rng, extras=[(dm + dl) / units, tot_cost, unit_cost * 2, unit_cost / 2.0]),
        "memo": memo(
            f"Given: Total Cost $= {fmt_rand(tot_cost, 0)}$, Units $= {units}$.",
            "Formula: $\\text{Unit Cost} = \\frac{DM + DL + FO}{\\text{Units produced}}$.",
            f"Substitute: $\\frac{{{tot_cost}}}{{{units}}}$.",
            f"Answer: {fmt_rand(unit_cost)}.",
        ),
    }


@bank.archetype("medium", "Value Added Tax (VAT)", MID, weight=3.5)
def med_vat_15_from_inclusive_and_exclusive(rng):
    excl = rng.randrange(1000, 18000, 200)
    incl = round(excl * 1.15, 2)
    vat = round(incl - excl, 2)
    return {
        "q": f"A VAT-registered trader purchases equipment for {fmt_rand(incl)} (including $15\\%$ VAT). How much Input VAT can the trader claim from SARS?",
        "a": fmt_rand(vat),
        "wrongs": rand_distractors(vat, rng, extras=[round(incl * 0.15, 2), excl, vat * 2, vat / 2.0]),
        "memo": memo(
            f"Given: VAT-inclusive $= {fmt_rand(incl)}$ ($115\\%$).",
            "Formula: $\\text{Input VAT} = \\text{Incl.} \\times \\frac{15}{115}$.",
            f"Calculate: ${fmt_num(incl, 2)} \\times \\frac{{15}}{{115}}$.",
            f"Answer: {fmt_rand(vat)}.",
        ),
    }


@bank.archetype("medium", "Cash Budgets", MID, weight=3.0)
def med_cash_budget_credit_sales_collection(rng):
    # 40% cash sales, 60% credit sales collected 1 month later
    sales_jan = rng.randrange(40000, 120000, 5000)
    sales_feb = rng.randrange(40000, 120000, 5000)
    cash_pct = rng.choice([30, 40, 50])
    cred_pct = 100 - cash_pct
    feb_cash_sales = sales_feb * (cash_pct / 100.0)
    feb_debtor_coll = sales_jan * (cred_pct / 100.0)
    tot_feb_inflow = feb_cash_sales + feb_debtor_coll
    return {
        "q": f"Total sales are budgeted as {fmt_rand(sales_jan, 0)} in January and {fmt_rand(sales_feb, 0)} in February. ${cash_pct}\\%$ of sales are for cash, and the remaining ${cred_pct}\\%$ are on credit, collected in full the following month. Calculate total cash inflow from sales in February.",
        "a": fmt_rand(tot_feb_inflow, 0),
        "wrongs": rand_distractors(tot_feb_inflow, rng, extras=[sales_feb, feb_cash_sales, feb_debtor_coll, sales_jan * (cash_pct / 100.0) + sales_feb * (cred_pct / 100.0)], dp=0),
        "memo": memo(
            f"Given: Feb cash sales (${cash_pct}\\%$ of Feb) $= {fmt_rand(feb_cash_sales, 0)}$; Jan credit collected in Feb (${cred_pct}\\%$ of Jan) $= {fmt_rand(feb_debtor_coll, 0)}$.",
            "Collection schedule: Sum Feb cash sales and Jan credit collections.",
            f"Calculate: ${fmt_num(feb_cash_sales, 0)} + {fmt_num(feb_debtor_coll, 0)}$.",
            f"Answer: {fmt_rand(tot_feb_inflow, 0)}.",
        ),
    }


@bank.archetype("medium", "Internal Control and Ethics", MID)
def med_non_cash_items_excluded_from_cash_budget(rng):
    item = rng.choice(["Depreciation on vehicles", "Bad debts written off", "Discount allowed to debtors", "Trading stock deficit"])
    return {
        "q": f"Why is '{item}' excluded from a business's monthly Cash Budget?",
        "a": "It is a non-cash accounting item/entry that involves no actual inflow or outflow of cash.",
        "wrongs": [
            "Because it only occurs once every ten years.",
            "Because it is recorded in the Bank Reconciliation Statement instead.",
            "Because SARS prohibits budgeting for expenses.",
            "Because it increases the bank balance directly.",
            "Because non-cash items are illegal under GAAP.",
            "Because only cash sales are excluded from Cash Budgets.",
        ],
        "memo": memo(f"Given: Item = {item}.", "Cash Budget rule: Only actual cash receipts and cash payments are budgeted.", "Reason: Non-cash items do not move money in or out of Bank.", "Answer: It is a non-cash item with no cash inflow or outflow."),
    }


# ---------------------------------------------------------------------------
# HARD (Higher Order)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Basic Cost Accounting", HIGH, weight=3.5)
def hard_cost_classification_and_unit_selling_price(rng):
    # Separate manufacturing costs from selling/admin costs, then add markup
    dm = rng.randrange(20000, 60000, 2000)
    dl = rng.randrange(15000, 45000, 2000)
    fo = rng.randrange(10000, 30000, 2000)
    admin_exp = rng.randrange(8000, 25000, 1000)
    units = rng.choice([500, 1000, 2000])
    prod_cost = dm + dl + fo
    unit_prod = prod_cost / units
    markup = rng.choice([25, 40, 50, 60])
    sp_unit = unit_prod * (1.0 + markup / 100.0)
    return {
        "q": f"To make ${units}$ jackets, a factory incurs Direct Materials {fmt_rand(dm, 0)}, Direct Labour {fmt_rand(dl, 0)}, Factory Overheads {fmt_rand(fo, 0)}, and Office Admin Expenses {fmt_rand(admin_exp, 0)}. If the selling price is set at ${markup}\\%$ mark-up on production cost per unit (excluding office admin), calculate the selling price per jacket.",
        "a": fmt_rand(sp_unit),
        "wrongs": rand_distractors(sp_unit, rng, extras=[((prod_cost + admin_exp) / units) * (1.0 + markup / 100.0), unit_prod, sp_unit * 1.15, sp_unit / 2.0]),
        "memo": memo(
            f"Given: Production cost $= {fmt_rand(dm, 0)} + {fmt_rand(dl, 0)} + {fmt_rand(fo, 0)} = {fmt_rand(prod_cost, 0)}$ (exclude office admin).",
            "Steps: $\\text{Unit cost} = \\frac{\\text{Production cost}}{\\text{Units}}$; $SP = \\text{Unit cost} \\times (1 + m\\%)$.",
            f"Calculate: Unit cost $= {fmt_rand(unit_prod)}$, $SP = {fmt_num(unit_prod, 2)} \\times {fmt_num(1 + markup / 100.0, 2)}$.",
            f"Answer: {fmt_rand(sp_unit)}.",
        ),
    }


@bank.archetype("hard", "Value Added Tax (VAT)", HIGH, weight=3.0)
def hard_vat_net_from_inclusive_sales_and_purchases(rng):
    sales_excl = rng.randrange(40000, 120000, 5000)
    purch_excl = rng.randrange(20000, sales_excl - 5000, 5000)
    sales_incl = round(sales_excl * 1.15, 2)
    purch_incl = round(purch_excl * 1.15, 2)
    net_vat = round((sales_incl - sales_excl) - (purch_incl - purch_excl), 2)
    return {
        "q": f"A VAT-registered business had VAT-inclusive sales of {fmt_rand(sales_incl)} and VAT-inclusive taxable purchases of {fmt_rand(purch_incl)} (all at $15\\%$ VAT). Calculate the net VAT payable to SARS.",
        "a": fmt_rand(net_vat),
        "wrongs": rand_distractors(net_vat, rng, extras=[round((sales_incl - purch_incl) * 0.15, 2), round(sales_incl - sales_excl, 2), round(purch_incl - purch_excl, 2), net_vat * 2]),
        "memo": memo(
            f"Given: Output VAT $= {fmt_rand(sales_incl)} \\times \\frac{{15}}{{115}} = {fmt_rand(sales_incl - sales_excl)}$; Input VAT $= {fmt_rand(purch_incl)} \\times \\frac{{15}}{{115}} = {fmt_rand(purch_incl - purch_excl)}$.",
            "Formula: $\\text{Net VAT} = \\text{Output VAT} - \\text{Input VAT}$.",
            f"Calculate: ${fmt_num(sales_incl - sales_excl, 2)} - {fmt_num(purch_incl - purch_excl, 2)}$.",
            f"Answer: {fmt_rand(net_vat)}.",
        ),
    }


@bank.archetype("hard", "Cash Budgets", HIGH, weight=2.5)
def hard_cash_budget_variance_evaluation(rng):
    budget_exp = rng.randrange(15000, 45000, 1000)
    actual_exp = budget_exp + rng.randrange(4000, 15000, 1000)
    over = actual_exp - budget_exp
    pct_over = (over / budget_exp) * 100.0
    item = rng.choice(["Telephone and Data", "Fuel and Delivery", "Stationery", "Overtime Wages"])
    return {
        "q": f"A business budgeted {fmt_rand(budget_exp, 0)} for {item}, but actual cash payments were {fmt_rand(actual_exp, 0)}. Calculate the unfavourable variance as a percentage of the budgeted amount (to 1 decimal place).",
        "a": f"${fmt_fixed(pct_over, 1)}\\%$ unfavourable",
        "wrongs": [
            f"${fmt_fixed(pct_over, 1)}\\%$ favourable",
            f"${fmt_fixed((over / actual_exp) * 100.0, 1)}\\%$ unfavourable",
            f"${fmt_fixed(pct_over / 2.0, 1)}\\%$ unfavourable",
            f"${fmt_fixed(pct_over * 2.0, 1)}\\%$ unfavourable",
            f"${fmt_fixed(over, 1)}\\%$ unfavourable",
            f"${fmt_fixed(max(1.0, pct_over - 8.0), 1)}\\%$ unfavourable",
        ],
        "memo": memo(
            f"Given: Budget $= \\text{{R}}{fmt_num(budget_exp, 0)}$, Actual $= \\text{{R}}{fmt_num(actual_exp, 0)}$, Overspend $= \\text{{R}}{fmt_num(over, 0)}$.",
            "Formula: $\\%\\text{ Variance} = \\frac{\\text{Actual} - \\text{Budget}}{\\text{Budget}} \\times 100\\%$ (unfavourable when actual > budget for expenses).",
            f"Substitute: $\\frac{{{over}}}{{{budget_exp}}} \\times 100\\%$.",
            f"Answer: ${fmt_fixed(pct_over, 1)}\\%$ unfavourable.",
        ),
    }


@bank.archetype("hard", "Internal Control and Ethics", HIGH)
def hard_ethics_whistleblowing_or_vat_fraud(rng):
    cases = [
        ("A manager asks the bookkeeper to omit R45 000 of cash sales from the CRJ to reduce VAT payable to SARS.", "Refuse to omit the sales, record all cash receipts accurately, and report the unethical instruction to senior governance/SARS."),
        ("A purchasing clerk awards a R120 000 supply contract to his brother's company without obtaining competitive quotes.", "Conflict of interest and weak internal control; require three independent quotes and formal conflict disclosure."),
    ]
    scen, ans = rng.choice(cases)
    return {
        "q": f"Evaluate the ethical and internal-control issue in this scenario and state the appropriate action: {scen}",
        "a": ans,
        "wrongs": [
            "Follow the instruction quietly because managers always outrank bookkeepers.",
            "Record the transaction under Drawings to hide it from SARS.",
            "Wait until the end of the financial year and delete the source documents.",
            "Transfer the money to Petty Cash so it does not appear on the Bank Statement.",
            "No action is needed because the business is a Sole Trader.",
            "Increase Depreciation to offset the missing cash.",
        ],
        "memo": memo(f"Given: {scen}", "Professional ethics (SAICA/CAPS): Integrity, objectivity, transparency, and statutory compliance.", f"Action: {ans}", f"Answer: {ans}"),
    }


if __name__ == "__main__":
    bank.save()
