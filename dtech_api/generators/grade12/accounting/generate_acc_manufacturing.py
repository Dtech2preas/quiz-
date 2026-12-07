"""Grade 12 Accounting (Paper 2) — Cost Accounting (Manufacturing) generator."""

from __future__ import annotations

import json
import math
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

TOPIC_LABEL = "Cost Accounting (Manufacturing)"
PAPER = "Paper 2"


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper=PAPER)

    MANUFACTURING_PAIRS = [
        ("Gauteng Solar Ltd", "solar panels"),
        ("Algoa Footwear Ltd", "leather boots"),
        ("Table Bay Builders Ltd", "aluminium window frames"),
        ("Blyde Furniture Ltd", "wooden desks"),
        ("Mzansi Textiles Ltd", "cotton blankets"),
        ("Ekurhuleni Steel Ltd", "steel lockers"),
        ("Winelands Glass Ltd", "tempered glass panels"),
        ("Polokwane Plastics Ltd", "industrial crates"),
        ("Cederberg Cycles Ltd", "bicycle frames"),
        ("Tsitsikamma Timber Ltd", "pine doors"),
    ]

    def b_easy_cost_classification(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        amt = r.randint(18, 220) * 1000
        cases = [
            (f"Wages paid to machine operators directly assembling products ({fmt_rand(amt)})", "Direct Labour Cost",
             ["Factory Overhead Cost", "Direct Material Cost", "Administration Cost", "Selling and Distribution Cost", "Fixed Factory Rent"]),
            (f"Depreciation on factory assembly-line machinery ({fmt_rand(amt)})", "Factory Overhead Cost",
             ["Direct Material Cost", "Direct Labour Cost", "Administration Cost", "Selling and Distribution Cost", "Raw Materials Stock"]),
            (f"Commission and delivery fuel for sales representatives ({fmt_rand(amt)})", "Selling and Distribution Cost",
             ["Factory Overhead Cost", "Direct Material Cost", "Direct Labour Cost", "Administration Cost", "Work-in-Process Cost"]),
            (f"Salary of the factory supervisor/foreman and indirect cleaning materials ({fmt_rand(amt)})", "Factory Overhead Cost",
             ["Direct Labour Cost", "Direct Material Cost", "Administration Cost", "Selling and Distribution Cost", "Prime Cost"]),
            (f"Audit fees and head-office receptionist salaries ({fmt_rand(amt)})", "Administration Cost",
             ["Factory Overhead Cost", "Selling and Distribution Cost", "Direct Labour Cost", "Direct Material Cost", "Variable Manufacturing Cost"]),
        ]
        desc, corr, wrs = r.choice(cases)
        q = f"In the manufacturing accounts of {comp}, how is {desc} classified?"
        exp = f"{desc} is classified under {corr}."
        return add_q("easy", "Manufacturing Cost Classification", q, corr, wrs, exp, "Comprehension")

    def b_easy_prime_cost_and_unit(r: random.Random) -> bool:
        comp, prod = r.choice(MANUFACTURING_PAIRS)
        dmc = r.randint(240, 880) * 1000
        dlc = r.randint(180, 650) * 1000
        fohc = r.randint(95, 340) * 1000
        prime = dmc + dlc
        tot_mfg = prime + fohc
        if r.random() < 0.55:
            q = (
                f"{comp} manufactures {prod}: Direct Material Cost = {fmt_rand(dmc)}, Direct Labour Cost = {fmt_rand(dlc)}, "
                f"and Factory Overhead Cost = {fmt_rand(fohc)}. Calculate Prime Cost."
            )
            ans, wrs = acc_rand_distractors(prime, 0, custom_vals=[tot_mfg, dmc + fohc, dlc + fohc, prime * 0.5])
            exp = f"Prime Cost = DMC ({fmt_rand(dmc)}) + DLC ({fmt_rand(dlc)}) = {ans}."
        else:
            units = r.randint(1500, 12000)
            unit_c = round(tot_mfg / units, 2)
            q = (
                f"{comp} produced {fmt_int(units)} {prod} at a Total Cost of Production of {fmt_rand(tot_mfg)}. "
                f"Calculate the unit cost of production (to 2 decimal places)."
            )
            ans, wrs = acc_rand_distractors(unit_c, 2, custom_vals=[round(dmc / units, 2), round(prime / units, 2), round(unit_c * 1.5, 2), round(unit_c * 0.5, 2)])
            exp = f"Unit cost = {fmt_rand(tot_mfg)} / {fmt_int(units)} = {ans}."
        return add_q("easy", "Prime Cost & Unit Cost", q, ans, wrs, exp, "Routine Procedures")

    # ── MEDIUM POOL ───────────────────────────────────────────────────────────
    def b_med_raw_materials_note(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        open_rm = r.randint(65, 220) * 1000
        purch = r.randint(320, 950) * 1000
        carr = r.randint(14, 65) * 1000
        ret = r.randint(12, 48) * 1000
        close_rm = r.randint(55, 195) * 1000
        dmc = open_rm + purch + carr - ret - close_rm
        q = (
            f"From {comp}'s Raw Materials Stock records: Opening stock {fmt_rand(open_rm)}, Cash & Credit purchases {fmt_rand(purch)}, "
            f"Carriage on raw material purchases {fmt_rand(carr)}, Raw materials returned to suppliers {fmt_rand(ret)}, "
            f"and Closing stock {fmt_rand(close_rm)}. Calculate Direct Material Cost issued to production."
        )
        ans, wrs = acc_rand_distractors(
            dmc, 0,
            custom_vals=[dmc + 2 * close_rm, dmc + 2 * ret, purch + carr - ret, dmc - carr],
        )
        exp = f"DMC = {fmt_rand(open_rm)} + {fmt_rand(purch)} + {fmt_rand(carr)} - {fmt_rand(ret)} - {fmt_rand(close_rm)} = {ans}."
        return add_q("medium", "Direct Material Cost Note", q, ans, wrs, exp, "Routine Procedures")

    def b_med_direct_labour_and_cop(r: random.Random) -> bool:
        comp, prod = r.choice(MANUFACTURING_PAIRS)
        if r.random() < 0.45:
            gross_normal = r.randint(240, 680) * 1000
            overtime = r.randint(25, 95) * 1000
            uif_med = r.randint(18, 68) * 1000
            dlc = gross_normal + overtime + uif_med
            q = (
                f"Direct factory workers at {comp} earned basic wages of {fmt_rand(gross_normal)} plus overtime of {fmt_rand(overtime)}. "
                f"Employer contributions to Pension and UIF for direct factory staff totalled {fmt_rand(uif_med)}. "
                f"Calculate the total Direct Labour Cost."
            )
            ans, wrs = acc_rand_distractors(dlc, 0, custom_vals=[gross_normal + overtime, gross_normal + uif_med, dlc - 2 * uif_med, gross_normal])
            exp = f"Direct Labour Cost includes basic wages + overtime + employer contributions = {ans}."
            return add_q("medium", "Direct Labour Cost Note", q, ans, wrs, exp, "Routine Procedures")

        dmc = r.randint(320, 880) * 1000
        dlc = r.randint(220, 620) * 1000
        fohc = r.randint(140, 420) * 1000
        open_wip = r.randint(45, 160) * 1000
        close_wip = r.randint(35, 145) * 1000
        cop = dmc + dlc + fohc + open_wip - close_wip
        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": f"{comp}: Production Cost Extract",
                "headers": ["Cost Component", "Amount"],
                "rows": [
                    ["Direct Material Cost", fmt_rand(dmc)],
                    ["Direct Labour Cost", fmt_rand(dlc)],
                    ["Factory Overhead Cost", fmt_rand(fohc)],
                    ["Work-in-Process (Start / End)", f"{fmt_rand(open_wip)} / {fmt_rand(close_wip)}"],
                ],
            },
        } if r.random() < 0.4 else None
        q = (
            f"For {comp} manufacturing {prod}: Direct Material Cost is {fmt_rand(dmc)}, Direct Labour Cost is {fmt_rand(dlc)}, "
            f"Factory Overhead Cost is {fmt_rand(fohc)}, Opening Work-in-Process is {fmt_rand(open_wip)}, and Closing Work-in-Process is {fmt_rand(close_wip)}. "
            f"Calculate the Total Cost of Production of Finished Goods."
        )
        ans, wrs = acc_rand_distractors(
            cop, 0,
            custom_vals=[dmc + dlc + fohc, dmc + dlc + fohc - open_wip + close_wip, cop + 2 * close_wip, dmc + dlc],
        )
        exp = f"Total Mfg Cost = {fmt_rand(dmc + dlc + fohc)}. COP = {fmt_rand(dmc + dlc + fohc)} + {fmt_rand(open_wip)} - {fmt_rand(close_wip)} = {ans}."
        return add_q("medium", "Production Cost Statement", q, ans, wrs, exp, "Application", diag)

    def b_med_break_even_units(r: random.Random) -> bool:
        comp, prod = r.choice(MANUFACTURING_PAIRS)
        fc = r.randint(180, 950) * 1000
        vc_u = r.randint(85, 240)
        contrib = r.randint(45, 165)
        sp_u = vc_u + contrib
        bep = math.ceil(fc / contrib)
        diag = {"type": "tariff_break_even", "config": {"title": f"{comp}: Break-Even Analysis", "x_label": "Units Produced", "y_label": "Rand (R)"}} if r.random() < 0.4 else None
        q = (
            f"{comp} manufactures {prod} with Total Fixed Costs of {fmt_rand(fc)}. "
            f"The selling price is {fmt_rand(sp_u)} per unit and Variable Cost is {fmt_rand(vc_u)} per unit. "
            f"Calculate the Break-Even Point in units (round UP to the next whole unit if fractional)."
        )
        ans, wrs = acc_numeric_distractors(
            bep, unit="units", decimals=0,
            custom_vals=[math.ceil(fc / sp_u), math.ceil(fc / vc_u), bep + 250, max(1, bep - 300), bep * 2],
        )
        exp = f"Contribution per unit = {fmt_rand(sp_u)} - {fmt_rand(vc_u)} = {fmt_rand(contrib)}. BEP = {fmt_rand(fc)} / {fmt_rand(contrib)} = {bep} units."
        return add_q("medium", "Break-Even Point (Units)", q, ans, wrs, exp, "Application", diag)

    # ── HARD POOL ─────────────────────────────────────────────────────────────
    def b_hard_margin_of_safety_profit(r: random.Random) -> bool:
        comp, prod = r.choice(MANUFACTURING_PAIRS)
        fc = r.randint(240, 880) * 1000
        vc_u = r.randint(90, 210)
        contrib = r.randint(55, 150)
        sp_u = vc_u + contrib
        bep = math.ceil(fc / contrib)
        actual_units = bep + r.randint(600, 4500)
        profit = (actual_units * contrib) - fc
        q = (
            f"{comp} produces {prod} at a selling price of {fmt_rand(sp_u)}/unit, variable cost of {fmt_rand(vc_u)}/unit, "
            f"and fixed costs of {fmt_rand(fc)}. During the year, {fmt_int(actual_units)} units were manufactured and sold. "
            f"Calculate the net profit earned."
        )
        ans, wrs = acc_rand_distractors(
            profit, 0,
            custom_vals=[actual_units * contrib, actual_units * sp_u - fc, profit + fc, profit * 0.5],
        )
        exp = f"Total contribution = {fmt_int(actual_units)} × {fmt_rand(contrib)} = {fmt_rand(actual_units * contrib)}. Net Profit = Contribution - Fixed Costs ({fmt_rand(fc)}) = {ans}."
        return add_q("hard", "Margin of Safety & Net Profit", q, ans, wrs, exp, "Analysis")

    def b_hard_bep_after_cost_change(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        fc = r.randint(250, 780) * 1000
        vc_u = r.randint(100, 220)
        sp_u = vc_u + r.randint(70, 160)
        fc_inc_pct = r.choice([10, 12, 15, 20])
        vc_inc_pct = r.choice([10, 15, 20])
        sp_inc_pct = r.choice([5, 8, 10])
        new_fc = fc * (1.0 + fc_inc_pct / 100.0)
        new_vc = vc_u * (1.0 + vc_inc_pct / 100.0)
        new_sp = sp_u * (1.0 + sp_inc_pct / 100.0)
        if new_sp <= new_vc + 15:
            new_sp = new_vc + 45
            sp_inc_pct = round(((new_sp / sp_u) - 1.0) * 100.0, 1)
        new_bep = math.ceil(new_fc / (new_sp - new_vc))
        diag = {"type": "tariff_break_even", "config": {"title": f"{comp}: Revised Break-Even Forecast", "x_label": "Units", "y_label": "Rand"}} if r.random() < 0.35 else None
        q = (
            f"Currently, {comp} has Fixed Costs of {fmt_rand(fc)}, Variable Cost of {fmt_rand(vc_u)}/unit, and Selling Price of {fmt_rand(sp_u)}/unit. "
            f"Next year Fixed Costs rise by {fc_inc_pct}%, Variable Cost rises by {vc_inc_pct}%, and Selling Price is raised by {sp_inc_pct}%. "
            f"Calculate the new Break-Even Point in units (rounded UP)."
        )
        ans, wrs = acc_numeric_distractors(
            new_bep, unit="units", decimals=0,
            custom_vals=[math.ceil(fc / (sp_u - vc_u)), math.ceil(new_fc / new_sp), new_bep + 200, max(1, new_bep - 250)],
        )
        exp = f"New FC = {fmt_rand(new_fc)}; new VC = R{new_vc:.2f}; new SP = R{new_sp:.2f}. New contribution = R{new_sp - new_vc:.2f} -> BEP = {new_bep} units."
        return add_q("hard", "Break-Even Sensitivity Forecasting", q, ans, wrs, exp, "Evaluation", diag)

    def b_hard_finished_goods_cos_and_solve_wip(r: random.Random) -> bool:
        comp = r.choice(SA_COMPANIES)
        if r.random() < 0.55:
            open_fg = r.randint(60, 180) * 1000
            cop = r.randint(650, 1850) * 1000
            close_fg = r.randint(55, 175) * 1000
            cos = open_fg + cop - close_fg
            markup = r.choice([40, 50, 60, 75])
            gp = round(cos * markup / 100.0)
            q = (
                f"{comp} holds Opening Finished Goods of {fmt_rand(open_fg)} and Closing Finished Goods of {fmt_rand(close_fg)}. "
                f"Total Cost of Production of Finished Goods was {fmt_rand(cop)}, and goods sell at a mark-up of {markup}% on cost. "
                f"Calculate the Gross Profit on Finished Goods sold."
            )
            ans, wrs = acc_rand_distractors(gp, 0, custom_vals=[cos, round(cop * markup / 100.0), cos + gp, gp + close_fg])
            exp = f"Cost of Sales = {fmt_rand(open_fg)} + {fmt_rand(cop)} - {fmt_rand(close_fg)} = {fmt_rand(cos)}. Gross Profit = {markup}% × {fmt_rand(cos)} = {ans}."
            return add_q("hard", "Finished Goods COS & Gross Profit", q, ans, wrs, exp, "Analysis")

        # Floor-area Factory Overhead allocation
        tot_rent = r.randint(180, 540) * 1000
        fac_m2 = r.randint(450, 900)
        off_m2 = r.randint(100, 220)
        sal_m2 = r.randint(120, 260)
        tot_m2 = fac_m2 + off_m2 + sal_m2
        # Make tot_rent cleanly divisible by tot_m2 for clean exact Rand!
        tot_rent = tot_m2 * r.randint(150, 420)
        fac_rent = fac_m2 * (tot_rent // tot_m2)
        q = (
            f"{comp}'s total annual building rent of {fmt_rand(tot_rent)} must be allocated by floor area: "
            f"Factory {fac_m2} m², Administration office {off_m2} m², and Sales department {sal_m2} m². "
            f"How much rent is charged to Factory Overhead Cost?"
        )
        ans, wrs = acc_rand_distractors(
            fac_rent, 0,
            custom_vals=[round(tot_rent / 3.0), off_m2 * (tot_rent // tot_m2), sal_m2 * (tot_rent // tot_m2), tot_rent - fac_rent],
        )
        exp = f"Total area = {tot_m2} m². Factory share = ({fac_m2}/{tot_m2}) × {fmt_rand(tot_rent)} = {ans}."
        return add_q("hard", "Floor-Area Overhead Allocation", q, ans, wrs, exp, "Analysis")

    builders = {
        "easy": [b_easy_cost_classification, b_easy_prime_cost_and_unit, b_easy_prime_cost_and_unit, b_easy_prime_cost_and_unit],
        "medium": [b_med_raw_materials_note, b_med_raw_materials_note, b_med_direct_labour_and_cop, b_med_direct_labour_and_cop, b_med_break_even_units, b_med_break_even_units],
        "hard": [b_hard_margin_of_safety_profit, b_hard_bep_after_cost_change, b_hard_finished_goods_cos_and_solve_wip],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/accounting/paper2_acc_manufacturing.json"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {out_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
