"""Grade 10 Mathematical Literacy — Numbers, Ratios, Percentages and Tariffs (Paper 1, Terms 1–2)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathlit10_common import (  # noqa: E402
    KNOW,
    MULTI,
    REAS,
    ROUT,
    MathLit10Bank,
    fmt_num,
    fmt_qty,
    fmt_rand,
    memo,
    numeric_distractors,
    rand_distractors,
    round_half_up,
)

bank = MathLit10Bank(
    filename="paper1_mathlit10_numbers_tariffs_finance.json",
    prefix="mathlit10_num",
    topic_name="Numbers, Tariffs and Finance",
    paper="Paper 1",
    term=1,
    default_seed=401,
)

# ---------------------------------------------------------------------------
# EASY (Knowing / Applying Routine Procedures)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Ratios and Rates", KNOW, weight=3.0)
def easy_unit_rate_price(rng):
    item = rng.choice(["pens", "apples", "notebooks", "juice boxes", "eggs", "bottles of water"])
    if item == "eggs":
        qty = rng.choice([6, 12, 18, 30])
        unit_p = round(rng.uniform(2.5, 5.5), 2)
    else:
        qty = rng.choice([2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 24])
        unit_p = round(rng.uniform(4.5, 35.0), 2)
    tot = round(qty * unit_p, 2)
    return {
        "q": f"A pack of ${qty}$ {item} costs {fmt_rand(tot)}. Calculate the unit price per item.",
        "a": fmt_rand(unit_p),
        "wrongs": rand_distractors(unit_p, rng, extras=[tot, tot * qty, unit_p * 2, unit_p / 2.0]),
        "memo": memo(
            f"Given: Total cost $= {fmt_rand(tot)}$ for ${qty}$ {item}.",
            "Formula: $\\text{Unit price} = \\frac{\\text{Total cost}}{\\text{Quantity}}$.",
            f"Substitute: $\\frac{{{fmt_num(tot, 2)}}}{{{qty}}}$.",
            f"Answer: {fmt_rand(unit_p)}.",
        ),
    }


@bank.archetype("easy", "Percentages and Discounts", ROUT, weight=3.0)
def easy_percentage_discount(rng):
    orig = rng.randrange(120, 2500, 20)
    disc_pct = rng.choice([10, 15, 20, 25, 30, 40])
    disc_amt = orig * (disc_pct / 100.0)
    sale_p = orig - disc_amt
    item = rng.choice(["jacket", "pair of takkies", "backpack", "microwave", "kettle", "bicycle"])
    return {
        "q": f"A {item} priced at {fmt_rand(orig)} is on sale with a ${disc_pct}\\%$ discount. Calculate the sale price.",
        "a": fmt_rand(sale_p),
        "wrongs": rand_distractors(sale_p, rng, extras=[disc_amt, orig + disc_amt, orig, sale_p * 2]),
        "memo": memo(
            f"Given: Original $= {fmt_rand(orig)}$, discount $= {disc_pct}\\%$.",
            "Method: $\\text{Sale price} = \\text{Original} - (\\text{Discount}\\% \\times \\text{Original})$.",
            f"Calculate: Discount $= {fmt_rand(disc_amt)}$, Sale $= {fmt_rand(orig)} - {fmt_rand(disc_amt)}$.",
            f"Answer: {fmt_rand(sale_p)}.",
        ),
    }


@bank.archetype("easy", "Ratios and Rates", KNOW, weight=2.5)
def easy_share_in_ratio(rng):
    a = rng.randint(2, 7)
    b = rng.randint(2, 9)
    if a == b:
        b += 1
    part_val = rng.randrange(50, 400, 25)
    tot = (a + b) * part_val
    share_a = a * part_val
    return {
        "q": f"Two siblings share {fmt_rand(tot)} in the ratio ${a} : {b}$. Calculate the first sibling's share.",
        "a": fmt_rand(share_a),
        "wrongs": rand_distractors(share_a, rng, extras=[b * part_val, tot / 2.0, tot / (a + b), share_a * 2]),
        "memo": memo(
            f"Given: Total $= {fmt_rand(tot)}$, ratio ${a} : {b}$ (total parts $= {a + b}$).",
            "Method: One part $= \\frac{\\text{Total}}{a + b}$; first share $= a \\times \\text{part}$.",
            f"Calculate: One part $= {fmt_rand(part_val)}$, first share $= {a} \\times {fmt_rand(part_val)}$.",
            f"Answer: {fmt_rand(share_a)}.",
        ),
    }


@bank.archetype("easy", "Tariffs and Bills", ROUT, term=2, weight=2.5)
def easy_flat_tariff_bill(rng):
    fixed = rng.randrange(40, 180, 10)
    rate = round(rng.uniform(1.20, 3.80), 2)
    units = rng.randint(25, 220)
    cost = fixed + rate * units
    service = rng.choice(["cellphone", "prepaid electricity", "water", "Wi-Fi"])
    unit_name = "minutes" if service == "cellphone" else ("kWh" if "electricity" in service else ("kL" if service == "water" else "GB"))
    return {
        "q": f"A {service} plan charges a fixed monthly fee of {fmt_rand(fixed)} plus {fmt_rand(rate)} per {unit_name}. Calculate the total bill if ${units}$ {unit_name} are used.",
        "a": fmt_rand(cost),
        "wrongs": rand_distractors(cost, rng, extras=[rate * units, fixed + units, cost - fixed, cost * 2]),
        "memo": memo(
            f"Given: Fixed $= {fmt_rand(fixed)}$, rate $= {fmt_rand(rate)}$/{unit_name}, usage $= {units}$.",
            "Formula: $\\text{Total} = \\text{Fixed fee} + (\\text{Rate} \\times \\text{Units})$.",
            f"Calculate: ${fmt_rand(fixed)} + ({fmt_num(rate, 2)} \\times {units})$.",
            f"Answer: {fmt_rand(cost)}.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Applying Routine Procedures / Applying Multi-step Procedures)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Tariffs and Bills", MULTI, term=2, weight=3.5)
def med_stepped_water_or_elec_tariff(rng):
    # Two-tier stepped municipal water tariff: first 6 kL at r1, above 6 kL at r2
    r1 = round(rng.uniform(12.0, 20.0), 2)
    r2 = round(r1 + rng.uniform(8.0, 16.0), 2)
    used = rng.randint(9, 28)
    tier1_cost = 6 * r1
    tier2_kl = used - 6
    tier2_cost = tier2_kl * r2
    tot = tier1_cost + tier2_cost
    return {
        "q": f"A municipality charges water on a stepped tariff: $0\\text{{–}}6\\text{{ kL}}$ at {fmt_rand(r1)} per kL, and above $6\\text{{ kL}}$ at {fmt_rand(r2)} per kL. Calculate the cost for ${used}\\text{{ kL}}$ of water.",
        "a": fmt_rand(tot),
        "wrongs": rand_distractors(tot, rng, extras=[used * r2, used * r1, tier2_cost, tot + r1]),
        "memo": memo(
            f"Given: Usage $= {used}\\text{{ kL}}$ ($6\\text{{ kL}}$ in Block 1, ${tier2_kl}\\text{{ kL}}$ in Block 2).",
            "Method: Sum the cost of each tariff block separately.",
            f"Calculate: Block 1 $= 6 \\times {fmt_num(r1, 2)} = {fmt_rand(tier1_cost)}$; Block 2 $= {tier2_kl} \\times {fmt_num(r2, 2)} = {fmt_rand(tier2_cost)}$.",
            f"Answer: {fmt_rand(tot)}.",
        ),
    }


@bank.archetype("medium", "Percentages and Discounts", MULTI, weight=3.0)
def med_percentage_increase_payslip(rng):
    old_sal = rng.randrange(6500, 24000, 250)
    inc_pct = rng.choice([5, 6, 7, 8, 9, 10, 12])
    new_sal = old_sal * (1.0 + inc_pct / 100.0)
    return {
        "q": f"A worker's monthly gross salary increases by ${inc_pct}\\%$ from {fmt_rand(old_sal)}. Calculate the new monthly salary.",
        "a": fmt_rand(new_sal),
        "wrongs": rand_distractors(new_sal, rng, extras=[old_sal * (inc_pct / 100.0), old_sal * (1.0 - inc_pct / 100.0), old_sal + inc_pct]),
        "memo": memo(
            f"Given: Old salary $= {fmt_rand(old_sal)}$, increase $= {inc_pct}\\%$.",
            "Formula: $\\text{New} = \\text{Old} \\times \\left(1 + \\frac{\\text{inc}\\%}{100}\\right)$.",
            f"Substitute: ${fmt_num(old_sal, 0)} \\times {fmt_num(1 + inc_pct / 100.0, 2)}$.",
            f"Answer: {fmt_rand(new_sal)}.",
        ),
    }


@bank.archetype("medium", "Tariffs and Bills", MULTI, term=2, visual=True, weight=3.0)
def med_break_even_two_plans(rng):
    # Plan A: R0 fixed + r1/unit; Plan B: fixed2 + r2/unit (r1 > r2)
    r2 = round(rng.uniform(0.80, 1.80), 2)
    diff_r = rng.choice([0.50, 0.80, 1.00, 1.20, 1.50])
    r1 = round(r2 + diff_r, 2)
    units_be = rng.randint(40, 200)
    fixed2 = round(diff_r * units_be, 2)
    return {
        "q": f"Prepaid Plan A costs {fmt_rand(r1)} per minute with no monthly fee. Contract Plan B costs {fmt_rand(fixed2)} per month plus {fmt_rand(r2)} per minute. At how many minutes per month do the two plans cost the exact same (break-even)?",
        "a": fmt_qty(units_be, "minutes", dp=0),
        "wrongs": numeric_distractors(units_be, "minutes", rng, extras=[round(fixed2 / r1), round(fixed2 / r2), units_be * 2, units_be / 2.0], dp=0),
        "memo": memo(
            f"Given: Plan A $= {fmt_num(r1, 2)}n$; Plan B $= {fmt_num(fixed2, 2)} + {fmt_num(r2, 2)}n$.",
            "Break-even: Set $C_A = C_B \\Rightarrow n = \\frac{\\text{Fixed}_B}{r_1 - r_2}$.",
            f"Calculate: $n = \\frac{{{fmt_num(fixed2, 2)}}}{{{fmt_num(diff_r, 2)}}}$.",
            f"Answer: ${units_be}\\text{{ minutes}}$.",
        ),
        "diagram": {"type": "tariff_break_even", "title": "Plan A vs Plan B Break-Even", "fixed1": 0, "rate1": r1, "fixed2": fixed2, "rate2": r2},
    }


@bank.archetype("medium", "Till Slips and Payslips", ROUT, term=2, weight=2.5)
def med_payslip_net_salary(rng):
    gross = rng.randrange(8000, 28000, 500)
    uif = round(gross * 0.01, 2)
    med = rng.randrange(900, 2800, 100)
    pension = round(gross * 0.075, 2)
    net = gross - (uif + med + pension)
    return {
        "q": f"An employee earns a gross monthly salary of {fmt_rand(gross)}. Deductions are: UIF (1%) of {fmt_rand(uif)}, medical aid of {fmt_rand(med)}, and pension of {fmt_rand(pension)}. Calculate the net (take-home) salary.",
        "a": fmt_rand(net),
        "wrongs": rand_distractors(net, rng, extras=[gross + uif + med + pension, uif + med + pension, gross - med, net - med]),
        "memo": memo(
            f"Given: Gross $= {fmt_rand(gross)}$, Deductions $= {fmt_rand(uif)} + {fmt_rand(med)} + {fmt_rand(pension)}$.",
            "Formula: $\\text{Net salary} = \\text{Gross salary} - \\text{Total deductions}$.",
            f"Calculate: Total deductions $= {fmt_rand(uif + med + pension)}$, Net $= {fmt_rand(gross)} - {fmt_rand(uif + med + pension)}$.",
            f"Answer: {fmt_rand(net)}.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Applying Multi-step Procedures / Reasoning and Reflecting)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Tariffs and Bills", REAS, term=2, visual=True, weight=3.0)
def hard_choose_cheaper_plan_above_breakeven(rng):
    r2 = round(rng.uniform(0.90, 1.60), 2)
    diff_r = rng.choice([0.60, 0.80, 1.00, 1.20])
    r1 = round(r2 + diff_r, 2)
    be = rng.randint(50, 150)
    fixed2 = round(diff_r * be, 2)
    usage = be + rng.randint(30, 100)
    cost_a = r1 * usage
    cost_b = fixed2 + r2 * usage
    saving = cost_a - cost_b
    return {
        "q": f"Prepaid Plan A charges {fmt_rand(r1)}/min (no fixed fee), while Contract Plan B charges {fmt_rand(fixed2)}/month plus {fmt_rand(r2)}/min. A user talks for ${usage}$ minutes in a month. Which plan is cheaper and by how much?",
        "a": f"Plan B is cheaper by {fmt_rand(saving)}",
        "wrongs": [
            f"Plan A is cheaper by {fmt_rand(saving)}",
            f"Plan B is cheaper by {fmt_rand(cost_b)}",
            f"Plan A is cheaper by {fmt_rand(cost_a)}",
            f"Plan B is cheaper by {fmt_rand(saving * 2)}",
            f"Plan A is cheaper by {fmt_rand(fixed2)}",
            "Both plans cost the exact same amount",
        ],
        "memo": memo(
            f"Given: Usage $= {usage}\\text{{ min}}$, Plan A $= {fmt_rand(cost_a)}$, Plan B $= {fmt_rand(cost_b)}$.",
            "Compare: Calculate both monthly totals and take the difference.",
            f"Calculate: Saving $= {fmt_rand(cost_a)} - {fmt_rand(cost_b)} = {fmt_rand(saving)}$.",
            f"Answer: Plan B is cheaper by {fmt_rand(saving)}.",
        ),
        "diagram": {"type": "tariff_break_even", "title": "Plan A vs Plan B Comparison", "fixed1": 0, "rate1": r1, "fixed2": fixed2, "rate2": r2},
    }


@bank.archetype("hard", "Percentages and Discounts", MULTI, weight=3.0)
def hard_reverse_percentage_original_price(rng):
    orig = rng.randrange(200, 3000, 50)
    disc = rng.choice([15, 20, 25, 30])
    sale = orig * (1.0 - disc / 100.0)
    return {
        "q": f"After a ${disc}\\%$ discount, a jacket sells for {fmt_rand(sale)}. Calculate the original price before the discount.",
        "a": fmt_rand(orig),
        "wrongs": rand_distractors(orig, rng, extras=[sale * (1.0 + disc / 100.0), sale * (disc / 100.0), sale, orig * 0.85]),
        "memo": memo(
            f"Given: Sale price $= {fmt_rand(sale)}$ represents ${100 - disc}\\%$ of the original price.",
            "Reverse percentage: $\\text{Original} = \\frac{\\text{Sale price}}{1 - \\text{disc}\\%/100}$.",
            f"Substitute: $\\frac{{{fmt_num(sale, 2)}}}{{{fmt_num(1 - disc / 100.0, 2)}}}$.",
            f"Answer: {fmt_rand(orig)}.",
        ),
    }


@bank.archetype("hard", "Tariffs and Bills", MULTI, term=2, weight=2.5)
def hard_reverse_water_bill_kl(rng):
    r1 = round(rng.uniform(10.0, 16.0), 2)
    r2 = round(r1 + rng.uniform(6.0, 12.0), 2)
    used = rng.randint(10, 25)
    bill = 6 * r1 + (used - 6) * r2
    return {
        "q": f"A municipal water tariff charges {fmt_rand(r1)}/kL for the first $6\\text{{ kL}}$ and {fmt_rand(r2)}/kL for any usage above $6\\text{{ kL}}$. If a household's water bill is {fmt_rand(bill)}, how many kilolitres (kL) of water did they use?",
        "a": fmt_qty(used, "kL", dp=0),
        "wrongs": numeric_distractors(used, "kL", rng, extras=[used - 6, round(bill / r2), round(bill / r1), used + 3], dp=0),
        "memo": memo(
            f"Given: Total bill $= {fmt_rand(bill)}$, Block 1 ($6\\text{{ kL}}$) $= {fmt_rand(6 * r1)}$.",
            "Steps: Subtract Block 1 cost, divide remainder by Block 2 rate, then add $6\\text{{ kL}}$.",
            f"Calculate: Remainder $= {fmt_rand(bill - 6 * r1)}$, Block 2 kL $= {used - 6}$, Total $= 6 + {used - 6}$.",
            f"Answer: ${used}\\text{{ kL}}$.",
        ),
    }


@bank.archetype("hard", "Ratios and Rates", REAS, weight=2.5)
def hard_bulk_vs_small_pack_value(rng):
    # Compare 750 g vs 2 kg (2000 g) pack
    p_small = round(rng.uniform(24.0, 42.0), 2)
    p_large = round(rng.uniform(52.0, 88.0), 2)
    rate_small = p_small / 0.75  # per kg
    rate_large = p_large / 2.0   # per kg
    if abs(rate_small - rate_large) < 1.5:
        return None
    cheaper = "2 kg pack" if rate_large < rate_small else "750 g pack"
    diff_kg = round_half_up(abs(rate_small - rate_large), 2)
    return {
        "q": f"A supermarket sells washing powder in a $750\\text{{ g}}$ box for {fmt_rand(p_small)} and a $2\\text{{ kg}}$ box for {fmt_rand(p_large)}. Which size gives better value per kilogram, and by how much per kg?",
        "a": f"{cheaper} is cheaper by {fmt_rand(diff_kg)}/kg",
        "wrongs": [
            f"{'750 g pack' if cheaper == '2 kg pack' else '2 kg pack'} is cheaper by {fmt_rand(diff_kg)}/kg",
            f"{cheaper} is cheaper by {fmt_rand(abs(p_large - p_small))}/kg",
            f"{cheaper} is cheaper by {fmt_rand(diff_kg * 2)}/kg",
            f"{cheaper} is cheaper by {fmt_rand(diff_kg / 2.0)}/kg",
            "Both packs have the exact same price per kilogram",
            f"{cheaper} is more expensive per kilogram",
        ],
        "memo": memo(
            f"Given: $750\\text{{ g}} = 0.75\\text{{ kg}}$ at {fmt_rand(p_small)}; $2\\text{{ kg}}$ at {fmt_rand(p_large)}.",
            "Unit price per kg: $\\frac{\\text{Price}}{\\text{Mass in kg}}$.",
            f"Calculate: $750\\text{{ g}} \\to {fmt_rand(rate_small, 3).rstrip('0').rstrip('.')}/\\text{{kg}}$ ($\\approx {fmt_rand(rate_small)}/\\text{{kg}}$); $2\\text{{ kg}} \\to {fmt_rand(rate_large, 3).rstrip('0').rstrip('.')}/\\text{{kg}}$ ($\\approx {fmt_rand(rate_large)}/\\text{{kg}}$).",
            f"Answer: {cheaper} is cheaper by {fmt_rand(diff_kg)}/kg.",
        ),
    }


if __name__ == "__main__":
    bank.save()
