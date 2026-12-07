"""Grade 12 Accounting (Paper 2) — Inventory Valuation & Asset Control generator."""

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

TOPIC_LABEL = "Inventory & Asset Control"
PAPER = "Paper 2"


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper=PAPER)

    INVENTORY_PAIRS = [
        ("Gauteng Solar Ltd", "inverter batteries"),
        ("Protea Retail Ltd", "microwave ovens"),
        ("Highveld Logistics Ltd", "LED floodlights"),
        ("Cape Office Supply Ltd", "office printers"),
        ("Table Bay Builders Ltd", "cordless drills"),
        ("Sandton Tech Ltd", "smart watches"),
        ("KZN Appliances Ltd", "ceramic heaters"),
        ("Durban Electronics Ltd", "backup UPS units"),
    ]

    def b_easy_missing_units(r: random.Random) -> bool:
        comp, item = r.choice(INVENTORY_PAIRS)
        open_u = r.randint(40, 140)
        purch_u = r.randint(180, 520)
        ret_u = r.randint(5, 25)
        sold_u = r.randint(160, open_u + purch_u - ret_u - 45)
        expected_u = open_u + purch_u - ret_u - sold_u
        stolen_u = r.randint(4, min(22, expected_u - 8))
        counted_u = expected_u - stolen_u
        q = (
            f"{comp} trades in {item}. Opening stock was {open_u} units, {purch_u} units were bought, {ret_u} defective units were returned to suppliers, "
            f"and {sold_u} units were sold. Physical stock-take counted {counted_u} units on hand. How many units are missing or stolen?"
        )
        ans, wrs = acc_numeric_distractors(
            stolen_u, unit="units", decimals=0,
            custom_vals=[stolen_u + ret_u, expected_u, counted_u, stolen_u + 2 * ret_u, stolen_u * 2],
        )
        exp = f"Expected closing = {open_u} + {purch_u} - {ret_u} - {sold_u} = {expected_u} units. Missing = {expected_u} - {counted_u} = {stolen_u} units."
        return add_q("easy", "Physical Stock Count & Shrinkage", q, ans, wrs, exp, "Routine Procedures")

    def b_easy_specific_identification(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        models = [("Model X1", r.randint(2, 6), r.randint(3200, 6800)), ("Model Z9", r.randint(3, 8), r.randint(7200, 11500))]
        tot_val = sum(u * p for _, u, p in models)
        q = (
            f"{comp} applies Specific Identification to luxury stock on hand at year-end: {models[0][1]} units of {models[0][0]} costing {fmt_rand(models[0][2])} each "
            f"and {models[1][1]} units of {models[1][0]} costing {fmt_rand(models[1][2])} each. Calculate total closing inventory value."
        )
        ans, wrs = acc_rand_distractors(
            tot_val, 0,
            custom_vals=[models[0][1] * models[0][2], models[1][1] * models[1][2], round(((models[0][2] + models[1][2]) / 2.0) * (models[0][1] + models[1][1])), tot_val * 0.5],
        )
        exp = f"Specific ID value = ({models[0][1]} × {fmt_rand(models[0][2])}) + ({models[1][1]} × {fmt_rand(models[1][2])}) = {ans}."
        return add_q("easy", "Specific Identification Method", q, ans, wrs, exp, "Routine Procedures")

    # ── MEDIUM POOL ───────────────────────────────────────────────────────────
    def b_med_weighted_average_periodic(r: random.Random) -> bool:
        comp, item = r.choice(INVENTORY_PAIRS)
        u0 = r.randint(40, 110)
        p0 = r.randint(180, 420)
        u1 = r.randint(140, 320)
        p1 = p0 + r.randint(20, 75)
        u2 = r.randint(100, 260)
        p2 = p1 + r.randint(25, 85)
        carriage = r.randint(24, 95) * 100
        ret_u = r.randint(5, 18)
        ret_price = p1

        tot_units_avail = u0 + u1 + u2 - ret_u
        tot_cost_avail = u0 * p0 + u1 * p1 + u2 * p2 + carriage - ret_u * ret_price
        wa_unit = tot_cost_avail / tot_units_avail
        close_u = r.randint(55, min(140, tot_units_avail - 60))
        close_val = round(close_u * wa_unit)
        cos_val = round(tot_cost_avail - close_val)

        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": f"{comp}: Stock Card ({item.title()})",
                "headers": ["Batch", "Units", "Total Cost"],
                "rows": [
                    ["Opening stock", str(u0), fmt_rand(u0 * p0)],
                    ["Batch 1 Purchases", str(u1), fmt_rand(u1 * p1)],
                    ["Batch 2 Purchases", str(u2), fmt_rand(u2 * p2)],
                    ["Carriage & Returns net", f"-{ret_u}", fmt_rand(carriage - ret_u * ret_price)],
                ],
            },
        } if r.random() < 0.4 else None

        ask_cos = r.random() < 0.45
        q = (
            f"{comp} uses the periodic Weighted Average method for {item}. Opening stock: {u0} units @ {fmt_rand(p0)}. "
            f"Purchases: {u1} units @ {fmt_rand(p1)} and {u2} units @ {fmt_rand(p2)}. Carriage on purchases totalled {fmt_rand(carriage)}, "
            f"and {ret_u} units from the first purchase were returned (@ {fmt_rand(ret_price)}). Closing stock counted is {close_u} units. "
            f"Calculate the {'Cost of Sales' if ask_cos else 'value of Closing Stock'} (to the nearest Rand)."
        )
        target_v = cos_val if ask_cos else close_val
        other_v = close_val if ask_cos else cos_val
        ans, wrs = acc_rand_distractors(
            target_v, 0,
            custom_vals=[other_v, tot_cost_avail, round(close_u * p2), round(target_v * 0.5), round(close_u * (p0 + p1 + p2) / 3.0)],
        )
        exp = f"Available = {tot_units_avail} units costing {fmt_rand(tot_cost_avail)}, so WA unit cost = R{wa_unit:.2f}. Closing Stock = {fmt_rand(close_val)}; Cost of Sales = {fmt_rand(cos_val)}."
        return add_q("medium", "Weighted Average Valuation", q, ans, wrs, exp, "Application", diag)

    def b_med_fifo_closing_and_cos(r: random.Random) -> bool:
        comp, item = r.choice(INVENTORY_PAIRS)
        u0, p0 = r.randint(35, 90), r.randint(200, 450)
        u1, p1 = r.randint(120, 240), r.randint(230, 490)
        if p1 == p0:
            p1 += 35
        u2, p2 = r.randint(90, 200), r.randint(260, 560)
        if p2 == p1:
            p2 += 40
        close_u = r.randint(u2 + 10, u2 + min(75, u1 - 15))
        rem_from_u1 = close_u - u2
        close_val = u2 * p2 + rem_from_u1 * p1
        tot_avail_cost = u0 * p0 + u1 * p1 + u2 * p2
        cos_val = tot_avail_cost - close_val

        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": f"{comp}: FIFO Inventory Batches",
                "headers": ["Batch", "Units", "Unit Cost"],
                "rows": [
                    ["Opening stock", str(u0), fmt_rand(p0)],
                    ["April Purchases", str(u1), fmt_rand(p1)],
                    ["August Purchases", str(u2), fmt_rand(p2)],
                ],
            },
        } if r.random() < 0.4 else None

        ask_cos = r.random() < 0.45
        q = (
            f"{comp} uses FIFO for {item}: Opening stock {u0} units @ {fmt_rand(p0)}; April purchases {u1} units @ {fmt_rand(p1)}; "
            f"August purchases {u2} units @ {fmt_rand(p2)}. At year-end, {close_u} units remain unsold. "
            f"Calculate {'Cost of Sales' if ask_cos else 'Closing Stock value'}."
        )
        tgt = cos_val if ask_cos else close_val
        ans, wrs = acc_rand_distractors(
            tgt, 0,
            custom_vals=[close_val if ask_cos else cos_val, close_u * p2, close_u * p0, tot_avail_cost, round(close_u * ((u0 * p0 + u1 * p1 + u2 * p2) / (u0 + u1 + u2)))],
        )
        exp = f"Under FIFO, closing {close_u} units come from newest stock: {u2} × {fmt_rand(p2)} + {rem_from_u1} × {fmt_rand(p1)} = {fmt_rand(close_val)}. COS = {fmt_rand(tot_avail_cost)} - {fmt_rand(close_val)} = {fmt_rand(cos_val)}."
        return add_q("medium", "FIFO Inventory Valuation", q, ans, wrs, exp, "Application", diag)

    # ── HARD POOL ─────────────────────────────────────────────────────────────
    def b_hard_fifo_vs_wa_gp_diff(r: random.Random) -> bool:
        comp, item = r.choice(INVENTORY_PAIRS)
        u0, p0 = r.randint(40, 80), r.randint(240, 380)
        u1, p1 = r.randint(110, 220), p0 + r.randint(35, 70)
        u2, p2 = r.randint(100, 200), p1 + r.randint(45, 95)
        tot_u = u0 + u1 + u2
        tot_c = u0 * p0 + u1 * p1 + u2 * p2
        close_u = r.randint(45, min(u2 - 5, 110))
        fifo_close = close_u * p2
        wa_unit = tot_c / tot_u
        wa_close = round(close_u * wa_unit)
        diff = fifo_close - wa_close
        q = (
            f"{comp} compares FIFO vs Weighted Average for {item}: Opening stock {u0} @ {fmt_rand(p0)}; May purchase of {u1} @ {fmt_rand(p1)}; "
            f"October purchase of {u2} @ {fmt_rand(p2)}. Closing stock at year-end is {close_u} units (all sales identical). "
            f"By how much does FIFO Gross Profit exceed Weighted Average Gross Profit (nearest Rand)?"
        )
        ans, wrs = acc_rand_distractors(
            diff, 0, allow_negative=True,
            custom_vals=[fifo_close, wa_close, diff * 2.0, -diff, round(abs(fifo_close - close_u * p0))],
        )
        exp = f"FIFO Closing Stock = {close_u} × {fmt_rand(p2)} = {fmt_rand(fifo_close)}; WA unit cost = R{wa_unit:.2f}, so WA Closing Stock = {fmt_rand(wa_close)}. Higher closing stock yields higher GP by {ans}."
        return add_q("hard", "FIFO vs Weighted Average Profit Impact", q, ans, wrs, exp, "Evaluation")

    def b_hard_stolen_loss_valuation(r: random.Random) -> bool:
        comp, item = r.choice(INVENTORY_PAIRS)
        u0, p0 = r.randint(30, 80), r.randint(300, 600)
        u1, p1 = r.randint(150, 320), p0 + r.randint(40, 120)
        sold = r.randint(110, u0 + u1 - 55)
        phys = u0 + u1 - sold - r.randint(6, 24)
        missing = (u0 + u1 - sold) - phys
        wa_unit = (u0 * p0 + u1 * p1) / (u0 + u1)
        loss_wa = round(missing * wa_unit)
        q = (
            f"{comp} stocks {item} valued by Weighted Average: Opening {u0} units @ {fmt_rand(p0)}; Purchases {u1} units @ {fmt_rand(p1)}. "
            f"During the year {sold} units were sold and physical stock-take counted {phys} units. "
            f"Calculate the Rand value of missing/stolen stock (nearest Rand)."
        )
        ans, wrs = acc_rand_distractors(
            loss_wa, 0,
            custom_vals=[missing * p1, missing * p0, round(phys * wa_unit), loss_wa * 2.0, loss_wa * 0.5],
        )
        exp = f"Missing units = ({u0} + {u1} - {sold}) - {phys} = {missing} units. WA cost = R{wa_unit:.2f}/unit -> Stolen value = {ans}."
        return add_q("hard", "Stock Shrinkage Rand Loss", q, ans, wrs, exp, "Analysis")

    def b_hard_stock_holding_and_control(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        open_s = r.randint(240, 620) * 1000
        close_s = open_s + r.randint(60, 240) * 1000
        cos = r.randint(1600, 4200) * 1000
        avg_s = (open_s + close_s) / 2.0
        turnover = round(cos / avg_s, 2)
        q = (
            f"{comp} held opening inventory of {fmt_rand(open_s)} and closing inventory of {fmt_rand(close_s)}, "
            f"recording Cost of Sales of {fmt_rand(cos)}. Calculate the Stock Turnover Rate in times per year (to 2 decimal places)."
        )
        ans, wrs = acc_numeric_distractors(
            turnover, unit="times", decimals=2,
            custom_vals=[round(cos / close_s, 2), round((avg_s / cos) * 365.0, 2), round(turnover * 0.5, 2), round(turnover * 1.5, 2)],
        )
        exp = f"Average Inventory = {fmt_rand(avg_s)}. Stock Turnover Rate = Cost of Sales / Average Inventory = {turnover:.2f} times."
        return add_q("hard", "Inventory Turnover & Control", q, ans, wrs, exp, "Analysis")

    builders = {
        "easy": [b_easy_missing_units, b_easy_missing_units, b_easy_specific_identification, b_easy_specific_identification],
        "medium": [b_med_weighted_average_periodic, b_med_weighted_average_periodic, b_med_fifo_closing_and_cos, b_med_fifo_closing_and_cos],
        "hard": [b_hard_fifo_vs_wa_gp_diff, b_hard_stolen_loss_valuation, b_hard_stock_holding_and_control],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/accounting/paper2_acc_inventory.json"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {out_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
