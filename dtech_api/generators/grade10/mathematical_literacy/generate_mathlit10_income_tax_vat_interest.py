"""Grade 10 Mathematical Literacy — VAT, Budgets, Simple Interest and Exchange Rates (Paper 1, Terms 2–3)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathlit10_common import (  # noqa: E402
    KNOW,
    MULTI,
    REAS,
    ROUT,
    MathLit10Bank,
    fmt_fixed,
    fmt_num,
    fmt_rand,
    memo,
    rand_distractors,
)

bank = MathLit10Bank(
    filename="paper1_mathlit10_income_tax_vat_interest.json",
    prefix="mathlit10_fin",
    topic_name="VAT, Budgets and Simple Interest",
    paper="Paper 1",
    term=2,
    default_seed=402,
)

# ---------------------------------------------------------------------------
# EASY (Knowing / Applying Routine Procedures)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Value Added Tax (VAT)", ROUT, weight=3.5)
def easy_add_vat_15_percent(rng):
    excl = rng.randrange(100, 4000, 20)
    vat = excl * 0.15
    incl = excl + vat
    item = rng.choice(["fridge", "study desk", "cellphone", "tyre", "bicycle", "printer"])
    return {
        "q": f"A {item} has a price of {fmt_rand(excl)} excluding $15\\%$ VAT. Calculate the VAT-inclusive selling price.",
        "a": fmt_rand(incl),
        "wrongs": rand_distractors(incl, rng, extras=[vat, excl - vat, excl * 1.14, excl, incl * 1.15]),
        "memo": memo(
            f"Given: Price excluding VAT $= {fmt_rand(excl)}$, VAT rate $= 15\\%$.",
            "Formula: $\\text{VAT-inclusive} = \\text{Excl.} \\times 1.15$.",
            f"Substitute: ${fmt_num(excl, 0)} \\times 1.15$.",
            f"Answer: {fmt_rand(incl)}.",
        ),
    }


@bank.archetype("easy", "Simple Interest", KNOW, term=3, weight=3.5)
def easy_simple_interest_amount(rng):
    P = rng.randrange(1000, 20000, 500)
    r = rng.choice([5, 6, 7, 8, 9, 10, 12])
    t = rng.randint(2, 6)
    interest = P * (r / 100.0) * t
    total = P + interest
    ask_tot = rng.choice([True, False])
    if ask_tot:
        return {
            "q": f"Thabo invests {fmt_rand(P)} in a savings account earning ${r}\\%$ simple interest per annum for ${t}$ years. Calculate the final accumulated amount.",
            "a": fmt_rand(total),
            "wrongs": rand_distractors(total, rng, extras=[interest, P + P * (r / 100.0), total + interest, P]),
            "memo": memo(
                f"Given: $P = {fmt_rand(P)}$, $r = {r}\\%$, $t = {t}$ years (simple interest).",
                "Formula: $I = P \\times \\frac{r}{100} \\times t$, $A = P + I$.",
                f"Calculate: $I = {fmt_rand(interest)}$, $A = {fmt_rand(P)} + {fmt_rand(interest)}$.",
                f"Answer: {fmt_rand(total)}.",
            ),
        }
    return {
        "q": f"Calculate the simple interest earned on {fmt_rand(P)} invested at ${r}\\%$ per annum for ${t}$ years.",
        "a": fmt_rand(interest),
        "wrongs": rand_distractors(interest, rng, extras=[total, P * (r / 100.0), interest * 2, interest / 2.0]),
        "memo": memo(
            f"Given: $P = {fmt_rand(P)}$, $r = {r}\\%$, $t = {t}$ years.",
            "Formula: $I = P \\times \\frac{r}{100} \\times t$.",
            f"Substitute: ${fmt_num(P, 0)} \\times {fmt_num(r / 100.0, 2)} \\times {t}$.",
            f"Answer: {fmt_rand(interest)}.",
        ),
    }


@bank.archetype("easy", "Budgets and Bank Fees", KNOW, weight=2.5)
def easy_budget_surplus_or_deficit(rng):
    inc = rng.randrange(7000, 25000, 500)
    exp = rng.randrange(5500, 24000, 250)
    if inc == exp:
        exp -= 500
    diff = abs(inc - exp)
    kind = "surplus" if inc > exp else "deficit"
    return {
        "q": f"A household has a monthly income of {fmt_rand(inc)} and total monthly expenses of {fmt_rand(exp)}. Does the household have a surplus or deficit, and by how much?",
        "a": f"{kind.capitalize()} of {fmt_rand(diff)}",
        "wrongs": [
            f"{'Deficit' if kind == 'surplus' else 'Surplus'} of {fmt_rand(diff)}",
            f"{kind.capitalize()} of {fmt_rand(inc + exp)}",
            f"{kind.capitalize()} of {fmt_rand(diff * 2)}",
            f"{kind.capitalize()} of {fmt_rand(diff / 2.0)}",
            f"{'Deficit' if kind == 'surplus' else 'Surplus'} of {fmt_rand(exp)}",
            "Balanced budget (R0)",
        ],
        "memo": memo(
            f"Given: Income $= {fmt_rand(inc)}$, Expenses $= {fmt_rand(exp)}$.",
            "Rule: Income > Expenses = Surplus; Expenses > Income = Deficit.",
            f"Calculate: $|{fmt_num(inc, 0)} - {fmt_num(exp, 0)}| = {fmt_rand(diff)}$.",
            f"Answer: {kind.capitalize()} of {fmt_rand(diff)}.",
        ),
    }


@bank.archetype("easy", "Exchange Rates", ROUT, term=3, weight=2.5)
def easy_zar_exchange_rate(rng):
    currencies = [("USD", "$", 18.20), ("EUR", "€", 19.60), ("GBP", "£", 23.10), ("BWP", "P", 1.35)]
    code, sym, base_rate = rng.choice(currencies)
    rate = round(base_rate + rng.uniform(-0.8, 0.8), 2)
    foreign_amt = rng.randrange(20, 500, 10)
    zar_amt = foreign_amt * rate
    return {
        "q": f"If $1\\text{{ {code}}} = {fmt_rand(rate)}$, convert ${foreign_amt}\\text{{ {code}}}$ into South African Rand (ZAR).",
        "a": fmt_rand(zar_amt),
        "wrongs": rand_distractors(zar_amt, rng, extras=[foreign_amt / rate, zar_amt * 2, zar_amt / 2.0, zar_amt + rate]),
        "memo": memo(
            f"Given: $1\\text{{ {code}}} = {fmt_rand(rate)}$, amount $= {foreign_amt}\\text{{ {code}}}$.",
            "Method: Multiply foreign currency by the ZAR exchange rate.",
            f"Calculate: ${foreign_amt} \\times {fmt_num(rate, 2)}$.",
            f"Answer: {fmt_rand(zar_amt)}.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Applying Routine Procedures / Applying Multi-step Procedures)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Value Added Tax (VAT)", MULTI, weight=3.5)
def med_extract_vat_from_inclusive(rng):
    excl = rng.randrange(200, 5000, 20)
    incl = round(excl * 1.15, 2)
    vat_amt = round(incl - excl, 2)
    ask_vat = rng.choice([True, False])
    if ask_tot := (not ask_vat):
        return {
            "q": f"A washing machine sells for {fmt_rand(incl)} including $15\\%$ VAT. Calculate the price excluding VAT.",
            "a": fmt_rand(excl),
            "wrongs": rand_distractors(excl, rng, extras=[incl * 0.85, vat_amt, incl * 1.15, incl]),
            "memo": memo(
                f"Given: VAT-inclusive price $= {fmt_rand(incl)}$ ($115\\%$).",
                "Formula: $\\text{Excl.} = \\frac{\\text{Incl.}}{1.15}$.",
                f"Substitute: $\\frac{{{fmt_num(incl, 2)}}}{{1.15}}$.",
                f"Answer: {fmt_rand(excl)}.",
            ),
        }
    return {
        "q": f"A customer pays {fmt_rand(incl)} (including $15\\%$ VAT) for a laptop. Calculate the exact VAT amount included in this price.",
        "a": fmt_rand(vat_amt),
        "wrongs": rand_distractors(vat_amt, rng, extras=[incl * 0.15, excl, incl * 0.85, vat_amt * 2]),
        "memo": memo(
            f"Given: VAT-inclusive $= {fmt_rand(incl)}$.",
            "Formula: $\\text{VAT} = \\text{Incl.} - \\frac{\\text{Incl.}}{1.15}$ (or $\\text{Incl.} \\times \\frac{15}{115}$).",
            f"Calculate: $\\text{{Excl.}} = {fmt_rand(excl)}$, $\\text{{VAT}} = {fmt_rand(incl)} - {fmt_rand(excl)}$.",
            f"Answer: {fmt_rand(vat_amt)}.",
        ),
    }


@bank.archetype("medium", "Simple Interest", MULTI, term=3, weight=3.5)
def med_hire_purchase_instalment(rng):
    cash_p = rng.randrange(3000, 18000, 500)
    dep_pct = rng.choice([10, 15, 20])
    dep = cash_p * (dep_pct / 100.0)
    balance = cash_p - dep
    r = rng.choice([10, 12, 14, 15, 18])
    years = rng.choice([2, 3])
    months = years * 12
    total_owed = balance * (1.0 + (r / 100.0) * years)
    instalment = total_owed / months
    return {
        "q": f"A lounge suite costs {fmt_rand(cash_p)} cash. On hire purchase, a ${dep_pct}\\%$ deposit is paid and the remaining balance is financed over ${years}$ years at ${r}\\%$ simple interest per annum. Calculate the monthly instalment.",
        "a": fmt_rand(instalment),
        "wrongs": rand_distractors(instalment, rng, extras=[total_owed, balance / months, cash_p / months, instalment * 2]),
        "memo": memo(
            f"Given: Cash $= {fmt_rand(cash_p)}$, deposit $= {fmt_rand(dep)}$, balance $= {fmt_rand(balance)}$, ${r}\\%$ p.a. for ${years}$ years.",
            "Steps: $A = \\text{Balance}(1 + rt)$, then $\\text{Instalment} = \\frac{A}{\\text{months}}$.",
            f"Calculate: $A = {fmt_rand(total_owed)}$ over ${months}$ months.",
            f"Answer: {fmt_rand(instalment)}.",
        ),
    }


@bank.archetype("medium", "Budgets and Bank Fees", ROUT, weight=2.5)
def med_bank_withdrawal_fee(rng):
    fixed_fee = round(rng.uniform(4.0, 9.0), 2)
    per_100 = round(rng.uniform(1.20, 2.50), 2)
    hundreds = rng.randint(2, 25)
    amount = hundreds * 100
    fee = fixed_fee + hundreds * per_100
    return {
        "q": f"A bank charges a withdrawal fee of {fmt_rand(fixed_fee)} plus {fmt_rand(per_100)} per R100 (or part thereof) withdrawn at another bank's ATM. Calculate the fee for withdrawing {fmt_rand(amount)}.",
        "a": fmt_rand(fee),
        "wrongs": rand_distractors(fee, rng, extras=[hundreds * per_100, fixed_fee + per_100, fee * 2, fee / 2.0]),
        "memo": memo(
            f"Given: Withdrawal $= {fmt_rand(amount)}$ (${hundreds} \\times \\text{{R}}100$), fixed $= {fmt_rand(fixed_fee)}$, variable $= {fmt_rand(per_100)}$/R100.",
            "Formula: $\\text{Fee} = \\text{Fixed} + (\\text{number of R100s} \\times \\text{rate})$.",
            f"Calculate: ${fmt_rand(fixed_fee)} + ({hundreds} \\times {fmt_num(per_100, 2)})$.",
            f"Answer: {fmt_rand(fee)}.",
        ),
    }


@bank.archetype("medium", "Exchange Rates", MULTI, term=3, weight=2.5)
def med_zar_to_foreign_with_commission(rng):
    rate = round(rng.uniform(17.5, 20.5), 2)
    zar_budget = rng.randrange(5000, 25000, 1000)
    comm_pct = rng.choice([2, 3, 4])
    net_zar = zar_budget * (1.0 - comm_pct / 100.0)
    usd = net_zar / rate
    return {
        "q": f"A traveller exchanges {fmt_rand(zar_budget)} for US Dollars at $1\\text{{ USD}} = {fmt_rand(rate)}$, after the bureau deducts a ${comm_pct}\\%$ commission from the Rand amount. How many USD does the traveller receive?",
        "a": f"${fmt_fixed(usd, 2)}\\text{{ USD}}$",
        "wrongs": [
            f"${fmt_fixed(zar_budget / rate, 2)}\\text{{ USD}}$",
            f"${fmt_fixed(net_zar * rate, 2)}\\text{{ USD}}$",
            f"${fmt_fixed(usd * 2, 2)}\\text{{ USD}}$",
            f"${fmt_fixed(usd / 2.0, 2)}\\text{{ USD}}$",
            f"${fmt_fixed(usd + 50, 2)}\\text{{ USD}}$",
            f"${fmt_fixed(max(1.0, usd - 40), 2)}\\text{{ USD}}$",
        ],
        "memo": memo(
            f"Given: ZAR $= {fmt_rand(zar_budget)}$, commission $= {comm_pct}\\%$, rate $= {fmt_rand(rate)}$/USD.",
            "Steps: Subtract commission first, then divide by the ZAR/USD rate.",
            f"Calculate: Net ZAR $= {fmt_rand(net_zar)}$, $\\text{{USD}} = \\frac{{{fmt_num(net_zar, 2)}}}{{{fmt_num(rate, 2)}}}$.",
            f"Answer: ${fmt_num(usd, 2)}\\text{{ USD}}$.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Applying Multi-step Procedures / Reasoning and Reflecting)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Simple Interest", REAS, term=3, weight=3.0)
def hard_hire_purchase_extra_cost(rng):
    cash_p = rng.randrange(4000, 20000, 500)
    dep = round(cash_p * 0.15, 2)
    bal = cash_p - dep
    r = rng.choice([12, 15, 18, 20])
    yrs = rng.choice([2, 3])
    hp_total = dep + bal * (1.0 + (r / 100.0) * yrs)
    extra = hp_total - cash_p
    return {
        "q": f"A television has a cash price of {fmt_rand(cash_p)}. On hire purchase, a $15\\%$ deposit is required and the balance is paid over ${yrs}$ years at ${r}\\%$ p.a. simple interest. How much MORE does the buyer pay in total on hire purchase compared to paying cash?",
        "a": fmt_rand(extra),
        "wrongs": rand_distractors(extra, rng, extras=[hp_total, dep, bal, extra * 2, cash_p * (r / 100.0) * yrs]),
        "memo": memo(
            f"Given: Cash $= {fmt_rand(cash_p)}$, Deposit $= {fmt_rand(dep)}$, Balance $= {fmt_rand(bal)}$.",
            "Method: Extra paid equals the simple interest charged on the financed balance.",
            f"Calculate: $\\text{{Extra}} = {fmt_num(bal, 2)} \\times {fmt_num(r / 100.0, 2)} \\times {yrs}$.",
            f"Answer: {fmt_rand(extra)}.",
        ),
    }


@bank.archetype("hard", "Value Added Tax (VAT)", REAS, weight=3.0)
def hard_mixed_vat_and_exempt_till_slip(rng):
    # Bread (exempt), milk (exempt), biscuits (15% VAT), cool drink (15% VAT)
    exempt_tot = round(rng.uniform(25.0, 80.0), 2)
    vat_excl = round(rng.uniform(60.0, 220.0), 2)
    vat_amt = round(vat_excl * 0.15, 2)
    grand_tot = round(exempt_tot + vat_excl + vat_amt, 2)
    return {
        "q": f"A grocery till slip shows zero-rated (VAT-exempt) items totalling {fmt_rand(exempt_tot)} and taxable items totalling {fmt_rand(vat_excl)} before VAT. Calculate the total amount payable at the till (with $15\\%$ VAT on taxable items only).",
        "a": fmt_rand(grand_tot),
        "wrongs": rand_distractors(grand_tot, rng, extras=[round((exempt_tot + vat_excl) * 1.15, 2), exempt_tot + vat_excl, vat_amt, grand_tot + 15]),
        "memo": memo(
            f"Given: Exempt $= {fmt_rand(exempt_tot)}$, Taxable excl. $= {fmt_rand(vat_excl)}$.",
            "Rule: Apply $15\\%$ VAT only to taxable items, then add exempt items.",
            f"Calculate: $\\text{{VAT}} = {fmt_rand(vat_amt)}$, Total $= {fmt_rand(exempt_tot)} + {fmt_rand(vat_excl)} + {fmt_rand(vat_amt)}$.",
            f"Answer: {fmt_rand(grand_tot)}.",
        ),
    }


@bank.archetype("hard", "Simple Interest", MULTI, term=3, weight=2.5)
def hard_find_simple_interest_rate(rng):
    P = rng.randrange(2000, 12000, 500)
    r = rng.randint(5, 16)
    t = rng.randint(2, 5)
    I = P * (r / 100.0) * t
    A = P + I
    return {
        "q": f"An investment of {fmt_rand(P)} grows to {fmt_rand(A)} after ${t}$ years under simple interest. Calculate the annual simple interest rate ($r$).",
        "a": f"${r}\\%$",
        "wrongs": [
            f"${r + 2}\\%$",
            f"${max(1, r - 2)}\\%$",
            f"${r * t}\\%$",
            f"${fmt_num(r / t, 1)}\\%$",
            f"${r * 2}\\%$",
            f"${fmt_num(r / 2.0, 1)}\\%$",
        ],
        "memo": memo(
            f"Given: $P = {fmt_rand(P)}$, $A = {fmt_rand(A)}$, $I = {fmt_rand(I)}$, $t = {t}$ years.",
            "Formula: $r = \\frac{I}{P \\times t} \\times 100\\%$.",
            f"Substitute: $\\frac{{{fmt_num(I, 2)}}}{{{P} \\times {t}}} \\times 100\\%$.",
            f"Answer: ${r}\\%$.",
        ),
    }


@bank.archetype("hard", "Budgets and Bank Fees", REAS, weight=2.5)
def hard_year_by_year_inflation_budget(rng):
    # Grade 10 CAPS: year-by-year percentage increase (not compound formula)
    cost0 = rng.randrange(2000, 8000, 200)
    inf1 = rng.choice([5, 6, 7, 8])
    inf2 = rng.choice([5, 6, 7, 8])
    cost1 = round(cost0 * (1.0 + inf1 / 100.0), 2)
    cost2 = round(cost1 * (1.0 + inf2 / 100.0), 2)
    return {
        "q": f"A family's monthly food budget is {fmt_rand(cost0)} in Year 1. Food inflation is ${inf1}\\%$ in Year 2 and ${inf2}\\%$ in Year 3. Calculate the projected monthly food budget in Year 3 (working year by year).",
        "a": fmt_rand(cost2),
        "wrongs": rand_distractors(cost2, rng, extras=[cost0 * (1 + (inf1 + inf2) / 100.0), cost1, cost0, cost2 * 1.1]),
        "memo": memo(
            f"Given: Year 1 $= {fmt_rand(cost0)}$, Year 2 inflation $= {inf1}\\%$, Year 3 inflation $= {inf2}\\%$.",
            "Year-by-year method: Apply each year's inflation to the previous year's total.",
            f"Calculate: Year 2 $= {fmt_rand(cost1)}$; Year 3 $= {fmt_num(cost1, 2)} \\times {fmt_num(1 + inf2 / 100.0, 2)}$.",
            f"Answer: {fmt_rand(cost2)}.",
        ),
    }


if __name__ == "__main__":
    bank.save()
