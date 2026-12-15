"""Grade 10 Accounting — GAAP Concepts, Accounting Equation and Mark-Up (Paper 1, Term 1)."""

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
    filename="paper1_acc10_accounting_concepts_equation.json",
    prefix="acc10_eq",
    topic_name="Accounting Concepts and Equation",
    paper="Paper 1",
    term=1,
    default_seed=501,
)

# ---------------------------------------------------------------------------
# EASY (Lower Order)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "GAAP Principles", LOW)
def easy_gaap_principles(rng):
    principles = [
        ("Historical Cost concept", "assets such as land and buildings are recorded at their original purchase price rather than current market value"),
        ("Business Entity rule", "the personal finances of the owner must be kept strictly separate from the financial records of the business"),
        ("Prudence concept", "losses and expenses should be recognised as soon as they are probable, whereas uncertain future profits are not anticipated"),
        ("Matching concept", "expenses incurred in generating revenue must be recorded in the same accounting period as the related income"),
        ("Going Concern concept", "financial statements are prepared on the assumption that the business will continue operating for the foreseeable future"),
        ("Materiality concept", "only significant items that could influence users' decisions need separate disclosure"),
    ]
    ans, desc = rng.choice(principles)
    wrongs = [p[0] for p in principles if p[0] != ans] + ["Double-entry rule"]
    ctx = rng.choice(["Which GAAP principle states that", "Which accounting concept explains why", "According to which GAAP principle is it required that"])
    return {
        "q": f"{ctx} {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(f"Given: Description = {desc}.", "GAAP Principles (CAPS Grade 10).", f"Match: {ans}.", f"Answer: {ans}."),
    }


@bank.archetype("easy", "Accounting Equation", LOW, weight=3.5)
def easy_solve_a_oe_l(rng):
    L = rng.randrange(25000, 180000, 5000)
    OE = rng.randrange(40000, 320000, 5000)
    A = OE + L
    ask = rng.choice(["assets", "equity", "liabilities"])
    if ask == "assets":
        return {
            "q": f"A sole trader has Owner's Equity of {fmt_rand(OE, 0)} and Liabilities of {fmt_rand(L, 0)}. Calculate total Assets.",
            "a": fmt_rand(A, 0),
            "wrongs": rand_distractors(A, rng, extras=[abs(OE - L), OE, L, A * 2], dp=0),
            "memo": memo(f"Given: $OE = {fmt_rand(OE, 0)}$, $L = {fmt_rand(L, 0)}$.", "Equation: $A = OE + L$.", f"Substitute: ${fmt_num(OE, 0)} + {fmt_num(L, 0)}$.", f"Answer: {fmt_rand(A, 0)}."),
        }
    if ask == "equity":
        return {
            "q": f"A business has total Assets of {fmt_rand(A, 0)} and total Liabilities of {fmt_rand(L, 0)}. Calculate Owner's Equity.",
            "a": fmt_rand(OE, 0),
            "wrongs": rand_distractors(OE, rng, extras=[A + L, A, L, OE * 2], dp=0),
            "memo": memo(f"Given: $A = {fmt_rand(A, 0)}$, $L = {fmt_rand(L, 0)}$.", "Equation: $OE = A - L$.", f"Substitute: ${fmt_num(A, 0)} - {fmt_num(L, 0)}$.", f"Answer: {fmt_rand(OE, 0)}."),
        }
    return {
        "q": f"A business has total Assets of {fmt_rand(A, 0)} and Owner's Equity of {fmt_rand(OE, 0)}. Calculate total Liabilities.",
        "a": fmt_rand(L, 0),
        "wrongs": rand_distractors(L, rng, extras=[A + OE, A, OE, L * 2], dp=0),
        "memo": memo(f"Given: $A = {fmt_rand(A, 0)}$, $OE = {fmt_rand(OE, 0)}$.", "Equation: $L = A - OE$.", f"Substitute: ${fmt_num(A, 0)} - {fmt_num(OE, 0)}$.", f"Answer: {fmt_rand(L, 0)}."),
    }


@bank.archetype("easy", "Source Documents", LOW)
def easy_source_documents(rng):
    docs = [
        ("Receipt", "cash received from a debtor or capital contribution by the owner"),
        ("Cash Register Roll / Till Slip", "daily cash sales recorded on a cash register"),
        ("EFT Proof of Payment / Bank Statement", "electronic payment made to a creditor or for expenses"),
        ("Original Credit Invoice", "goods purchased on credit from a supplier"),
        ("Duplicate Credit Invoice", "goods sold on credit to a customer (debtor)"),
        ("Credit Note", "goods returned by a debtor or allowance granted on a credit sale"),
        ("Petty Cash Voucher", "small cash payment made out of the petty cash box"),
    ]
    ans, desc = rng.choice(docs)
    wrongs = [d[0] for d in docs if d[0] != ans]
    return {
        "q": f"Which source document is used as evidence for {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(f"Given: Transaction = {desc}.", "Source documents link transactions to subsidiary journals.", f"Match: {ans}.", f"Answer: {ans}."),
    }


@bank.archetype("easy", "Mark-up and Cost of Sales", LOW, weight=3.5)
def easy_selling_price_from_markup(rng):
    cp = rng.randrange(200, 4000, 50)
    markup = rng.choice([25, 40, 50, 60, 75, 80, 100])
    sp = cp * (1.0 + markup / 100.0)
    return {
        "q": f"A trader buys trading stock at a cost price of {fmt_rand(cp)} and applies a mark-up of ${markup}\\%$ on cost. Calculate the selling price.",
        "a": fmt_rand(sp),
        "wrongs": rand_distractors(sp, rng, extras=[cp * (markup / 100.0), cp, sp + cp, cp / (1.0 + markup / 100.0)]),
        "memo": memo(
            f"Given: $CP = {fmt_rand(cp)}$, Mark-up $= {markup}\\%$.",
            "Formula: $SP = CP \\times \\left(1 + \\frac{m}{100}\\right)$.",
            f"Substitute: ${fmt_num(cp, 0)} \\times {fmt_num(1 + markup / 100.0, 2)}$.",
            f"Answer: {fmt_rand(sp)}.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Middle Order)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Mark-up and Cost of Sales", MID, weight=3.5)
def med_cost_of_sales_from_selling_price(rng):
    cp = rng.randrange(400, 6000, 100)
    markup = rng.choice([25, 40, 50, 60, 75, 80, 100])
    sp = round(cp * (1.0 + markup / 100.0), 2)
    return {
        "q": f"Goods are sold for {fmt_rand(sp)} at a mark-up of ${markup}\\%$ on cost price. Calculate the cost of sales.",
        "a": fmt_rand(cp),
        "wrongs": rand_distractors(cp, rng, extras=[sp * (1.0 - markup / 100.0), sp * (markup / 100.0), sp, cp * 1.5]),
        "memo": memo(
            f"Given: $SP = {fmt_rand(sp)}$, Mark-up $= {markup}\\%$.",
            "Formula: $CP = SP \\times \\frac{100}{100 + m}$.",
            f"Substitute: ${fmt_num(sp, 2)} \\times \\frac{{100}}{{{100 + markup}}}$.",
            f"Answer: {fmt_rand(cp)}.",
        ),
    }


@bank.archetype("medium", "Accounting Equation", MID, weight=3.5)
def med_transaction_effect_on_aeol(rng):
    amt = rng.randrange(1500, 25000, 500)
    txs = [
        (f"Purchased equipment on credit from Mega Suppliers for {fmt_rand(amt)}.", f"Assets $+{fmt_rand(amt, 0)}$; Equity $0$; Liabilities $+{fmt_rand(amt, 0)}$"),
        (f"Paid a creditor {fmt_rand(amt)} via EFT in settlement of account.", f"Assets $-{fmt_rand(amt, 0)}$; Equity $0$; Liabilities $-{fmt_rand(amt, 0)}$"),
        (f"The owner deposited {fmt_rand(amt)} into the business bank account as additional capital.", f"Assets $+{fmt_rand(amt, 0)}$; Equity $+{fmt_rand(amt, 0)}$; Liabilities $0$"),
        (f"Received {fmt_rand(amt)} from a debtor in settlement of their account.", f"Assets $+{fmt_rand(amt, 0)}$ and $-{fmt_rand(amt, 0)}$ (net $0$); Equity $0$; Liabilities $0$"),
        (f"Paid monthly electricity expense of {fmt_rand(amt)} via EFT.", f"Assets $-{fmt_rand(amt, 0)}$; Equity $-{fmt_rand(amt, 0)}$; Liabilities $0$"),
    ]
    tx, ans = rng.choice(txs)
    a_s = fmt_rand(amt, 0)
    cand = [
        f"Assets $+{a_s}$; Equity $0$; Liabilities $+{a_s}$",
        f"Assets $-{a_s}$; Equity $0$; Liabilities $-{a_s}$",
        f"Assets $+{a_s}$; Equity $+{a_s}$; Liabilities $0$",
        f"Assets $+{a_s}$ and $-{a_s}$ (net $0$); Equity $0$; Liabilities $0$",
        f"Assets $-{a_s}$; Equity $-{a_s}$; Liabilities $0$",
        f"Assets $0$; Equity $+{a_s}$; Liabilities $-{a_s}$",
        f"Assets $+{a_s}$; Equity $-{a_s}$; Liabilities $+{a_s}$",
    ]
    wrongs = [c for c in cand if c != ans]
    return {
        "q": f"Analyse the effect of this transaction on the Accounting Equation ($A = OE + L$): {tx}",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: {tx}",
            "Accounting Equation: Every transaction keeps $A = OE + L$ in balance.",
            f"Analyse: {ans}.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("medium", "Accounting Equation", MID, weight=2.5)
def med_credit_sale_double_effect(rng):
    cp = rng.randrange(1200, 12000, 200)
    markup = rng.choice([25, 50, 60, 75])
    sp = round(cp * (1.0 + markup / 100.0), 2)
    profit = sp - cp
    return {
        "q": f"A business sells trading stock on credit for {fmt_rand(sp)} (cost price {fmt_rand(cp)}). What is the net effect on Owner's Equity?",
        "a": f"+{fmt_rand(profit)} (increase)",
        "wrongs": [
            f"+{fmt_rand(sp)} (increase)",
            f"-{fmt_rand(cp)} (decrease)",
            f"-{fmt_rand(profit)} (decrease)",
            f"+{fmt_rand(cp)} (increase)",
            "R0 (no net effect)",
            f"+{fmt_rand(sp + cp)} (increase)",
        ],
        "memo": memo(
            f"Given: Credit sale $SP = {fmt_rand(sp)}$, $CP = {fmt_rand(cp)}$.",
            "Dual effect: Sales income increases $OE$ by $SP$; Cost of sales decreases $OE$ by $CP$.",
            f"Net effect on $OE$: $+{fmt_rand(sp)} - {fmt_rand(cp)} = +{fmt_rand(profit)}$.",
            f"Answer: +{fmt_rand(profit)} (increase).",
        ),
    }


@bank.archetype("medium", "GAAP Principles", MID)
def med_gaap_scenario_violation(rng):
    scenarios = [
        ("The owner pays his daughter's school fees using the business bank account and records it as 'School Fees Expense' instead of Drawings.", "Business Entity rule"),
        ("A shop records its land at R1 200 000 (current market value) instead of the R450 000 originally paid for it.", "Historical Cost concept"),
        ("December's water bill is unpaid at year-end (31 December) and the bookkeeper ignores it until paid in January.", "Matching concept"),
    ]
    scen, ans = rng.choice(scenarios)
    all_p = ["Business Entity rule", "Historical Cost concept", "Matching concept", "Prudence concept", "Going Concern concept", "Materiality concept", "Consistency concept"]
    wrongs = [p for p in all_p if p != ans]
    return {
        "q": f"Which GAAP principle is violated in the following scenario? {scen}",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(f"Given: {scen}", "GAAP compliance check.", f"Identify violation: {ans}.", f"Answer: {ans}."),
    }


# ---------------------------------------------------------------------------
# HARD (Higher Order)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Accounting Equation", HIGH, weight=3.5)
def hard_net_worth_and_drawings(rng):
    oe_start = rng.randrange(120000, 350000, 10000)
    add_cap = rng.randrange(20000, 80000, 5000)
    drawings = rng.randrange(10000, 50000, 5000)
    net_profit = rng.randrange(30000, 140000, 5000)
    oe_end = oe_start + add_cap + net_profit - drawings
    return {
        "q": f"At the start of the year, Owner's Equity was {fmt_rand(oe_start, 0)}. During the year, the owner contributed {fmt_rand(add_cap, 0)} extra capital, withdrew {fmt_rand(drawings, 0)} for personal use, and the business earned a Net Profit of {fmt_rand(net_profit, 0)}. Calculate Owner's Equity at year-end.",
        "a": fmt_rand(oe_end, 0),
        "wrongs": rand_distractors(oe_end, rng, extras=[oe_start + add_cap + net_profit + drawings, oe_start + net_profit - drawings, oe_end - add_cap, oe_end * 1.1], dp=0),
        "memo": memo(
            f"Given: Opening $OE = {fmt_rand(oe_start, 0)}$, Capital $= +{fmt_rand(add_cap, 0)}$, Profit $= +{fmt_rand(net_profit, 0)}$, Drawings $= -{fmt_rand(drawings, 0)}$.",
            "Formula: $\\text{Closing } OE = \\text{Opening } OE + \\text{Capital} + \\text{Net Profit} - \\text{Drawings}$.",
            f"Calculate: ${fmt_num(oe_start, 0)} + {fmt_num(add_cap, 0)} + {fmt_num(net_profit, 0)} - {fmt_num(drawings, 0)}$.",
            f"Answer: {fmt_rand(oe_end, 0)}.",
        ),
    }


@bank.archetype("hard", "Accounting Equation", HIGH, weight=3.0)
def hard_find_missing_profit_from_aeol(rng):
    a_start = rng.randrange(180000, 400000, 10000)
    l_start = rng.randrange(40000, 120000, 5000)
    oe_start = a_start - l_start
    a_end = a_start + rng.randrange(30000, 150000, 5000)
    l_end = l_start + rng.randrange(-15000, 40000, 5000)
    oe_end = a_end - l_end
    drawings = rng.randrange(10000, 35000, 5000)
    profit = oe_end - oe_start + drawings
    return {
        "q": f"On 1 March, Assets were {fmt_rand(a_start, 0)} and Liabilities were {fmt_rand(l_start, 0)}. On 28 February, Assets were {fmt_rand(a_end, 0)} and Liabilities were {fmt_rand(l_end, 0)}. If the owner withdrew {fmt_rand(drawings, 0)} during the year (no new capital), calculate the Net Profit for the year.",
        "a": fmt_rand(profit, 0),
        "wrongs": rand_distractors(profit, rng, extras=[oe_end - oe_start, oe_end - oe_start - drawings, oe_end, profit * 2], dp=0),
        "memo": memo(
            f"Given: Opening $OE = {fmt_rand(oe_start, 0)}$, Closing $OE = {fmt_rand(oe_end, 0)}$, Drawings $= {fmt_rand(drawings, 0)}$.",
            "Formula: $\\text{Net Profit} = \\text{Closing } OE - \\text{Opening } OE + \\text{Drawings}$.",
            f"Calculate: ${fmt_num(oe_end, 0)} - {fmt_num(oe_start, 0)} + {fmt_num(drawings, 0)}$.",
            f"Answer: {fmt_rand(profit, 0)}.",
        ),
    }


@bank.archetype("hard", "Mark-up and Cost of Sales", HIGH, weight=3.0)
def hard_find_markup_percentage_achieved(rng):
    cp = rng.randrange(2000, 15000, 200)
    m_pct = rng.choice([25, 30, 35, 40, 45, 50, 60, 75, 80])
    sp = round(cp * (1.0 + m_pct / 100.0), 2)
    return {
        "q": f"A store bought inventory for {fmt_rand(cp)} and sold it all for {fmt_rand(sp)}. Calculate the percentage mark-up achieved on cost price.",
        "a": f"${m_pct}\\%$",
        "wrongs": [
            f"${fmt_num(((sp - cp) / sp) * 100.0, 1)}\\%$",
            f"${m_pct + 10}\\%$",
            f"${max(5, m_pct - 10)}\\%$",
            f"${m_pct * 2}\\%$",
            f"${fmt_num(m_pct / 2.0, 1)}\\%$",
            f"${100 + m_pct}\\%$",
        ],
        "memo": memo(
            f"Given: $CP = {fmt_rand(cp)}$, $SP = {fmt_rand(sp)}$, Gross Profit $= {fmt_rand(sp - cp)}$.",
            "Formula: $\\text{Mark-up}\\% = \\frac{\\text{Gross Profit}}{\\text{Cost Price}} \\times 100\\%$.",
            f"Substitute: $\\frac{{{fmt_num(sp - cp, 2)}}}{{{cp}}} \\times 100\\%$.",
            f"Answer: ${m_pct}\\%$.",
        ),
    }


@bank.archetype("hard", "Mark-up and Cost of Sales", HIGH, weight=2.5)
def hard_trade_discount_plus_markup(rng):
    list_p = rng.randrange(1000, 8000, 200)
    trade_disc = rng.choice([10, 15, 20])
    cp = list_p * (1.0 - trade_disc / 100.0)
    markup = rng.choice([25, 40, 50, 60])
    sp = cp * (1.0 + markup / 100.0)
    return {
        "q": f"A retailer buys stock with a catalogue list price of {fmt_rand(list_p)} less a ${trade_disc}\\%$ trade discount, and then marks up the actual cost price by ${markup}\\%$ to set the selling price. Calculate the final selling price.",
        "a": fmt_rand(sp),
        "wrongs": rand_distractors(sp, rng, extras=[list_p * (1.0 + markup / 100.0), cp, sp * 1.15, list_p]),
        "memo": memo(
            f"Given: List price $= {fmt_rand(list_p)}$, trade discount $= {trade_disc}\\%$, mark-up $= {markup}\\%$.",
            "Steps: $CP = \\text{List} \\times (1 - d\\%)$, then $SP = CP \\times (1 + m\\%)$.",
            f"Calculate: $CP = {fmt_rand(cp)}$, $SP = {fmt_num(cp, 2)} \\times {fmt_num(1 + markup / 100.0, 2)}$.",
            f"Answer: {fmt_rand(sp)}.",
        ),
    }


if __name__ == "__main__":
    bank.save()
