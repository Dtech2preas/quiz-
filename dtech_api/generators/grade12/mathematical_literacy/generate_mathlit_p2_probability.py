"""Grade 12 Mathematical Literacy (Paper 2) — Probability (Maps, Routes, Seating & QC Contexts) generator."""

from __future__ import annotations

import json
import os
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _mathlit_common import (
    SA_TOWNS,
    get_target_counts,
    make_adder,
    ml_numeric_distractors,
    run_balanced_builders,
)

TOPIC_LABEL = "Probability"
PAPER = "Paper 2"


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper=PAPER)

    def b_easy_venue_and_qc_prob(r: random.Random) -> bool:
        venue, ctx = r.choice([
            ("A sports arena", "stadium seats in the shaded pavilion"),
            ("A hardware depot", "factory-tested JoJo tanks"),
            ("A municipal parking facility", "paved parking bays"),
            ("A civic theatre", "wheelchair-accessible seats"),
            ("A commuter bus depot", "scheduled bus departures"),
        ])
        tot = r.randint(120, 650)
        target = r.randint(18, tot - 24)
        if r.random() < 0.55:
            pct = round((target / tot) * 100.0, 1)
            q = f"{venue} in {r.choice(SA_TOWNS)} inspects {tot} {ctx}; {target} pass compliance checks. What is the percentage probability that one randomly selected unit passes?"
            ans, wrs = ml_numeric_distractors(pct, unit="%", decimals=1, max_val=100.0, custom_vals=[round(100.0 - pct, 1), pct * 0.5, round(max(1.0, pct - 12.5), 1), round(min(99.5, pct + 12.5), 1)])
            exp = f"P(pass) = ({target}/{tot}) × 100 = {pct:.1f}%."
        else:
            rate_def = round(r.uniform(1.5, 6.5), 1)
            batch = r.randint(300, 2400)
            exp_def = round(batch * rate_def / 100.0)
            q = f"Historical quality control shows a {rate_def:.1f}% defect rate on bottled jars. Out of a batch of {batch} jars, how many defective jars are expected (nearest whole jar)?"
            ans, wrs = ml_numeric_distractors(exp_def, unit="jars", decimals=0, custom_vals=[batch - exp_def, round(exp_def * 2.0), round(exp_def * 0.5), round(batch / rate_def)])
            exp = f"Expected defective = {rate_def / 100:.3f} × {batch} = {exp_def} jars."
        return add_q("easy", "Practical Event Probability & Expected Counts", q, ans, wrs, exp, "Routine Procedures")

    def b_easy_spinner_route_outcomes(r: random.Random) -> bool:
        n1 = r.randint(3, 7)
        n2 = r.randint(2, 6)
        n3 = r.randint(2, 5)
        tot_combos = n1 * n2 * n3
        q = (
            f"A commuter in {r.choice(SA_TOWNS)} can choose {n1} bus routes to town, {n2} taxi stops, and {n3} train lines to reach campus. "
            f"How many distinct 3-stage travel combinations are possible?"
        )
        ans, wrs = ml_numeric_distractors(
            tot_combos, unit="combinations", decimals=0,
            custom_vals=[n1 + n2 + n3, n1 * n2, n2 * n3, tot_combos * 2, max(1, tot_combos // 2)],
        )
        exp = f"Total combinations = {n1} × {n2} × {n3} = {tot_combos}."
        return add_q("easy", "Counting Possible Combinations", q, ans, wrs, exp, "Routine Procedures")

    # ── MEDIUM POOL ───────────────────────────────────────────────────────────
    def b_med_seating_and_qc_table(r: random.Random) -> bool:
        front_vip = r.randint(25, 65)
        front_std = r.randint(45, 110)
        back_vip = r.randint(15, 45)
        back_std = r.randint(60, 145)
        tot = front_vip + front_std + back_vip + back_std

        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": "Theatre Seating Map Capacity",
                "headers": ["Section", "VIP Tier", "Standard Tier"],
                "rows": [
                    ["Front Stalls", str(front_vip), str(front_std)],
                    ["Upper Balcony", str(back_vip), str(back_std)],
                ],
            },
        } if r.random() < 0.45 else None

        if r.random() < 0.55:
            tot_front = front_vip + front_std
            pct = round((front_vip / tot_front) * 100.0, 1)
            q = (
                f"A theatre seating plan in {r.choice(SA_TOWNS)} shows: Front Stalls ({front_vip} VIP, {front_std} Standard); "
                f"Upper Balcony ({back_vip} VIP, {back_std} Standard). "
                f"Given a seat is in the Front Stalls, what is the percentage probability that it is a VIP seat (1 d.p.)?"
            )
            ans, wrs = ml_numeric_distractors(pct, unit="%", decimals=1, max_val=100.0, custom_vals=[round((front_vip / tot) * 100.0, 1), round((front_vip / (front_vip + back_vip)) * 100.0, 1), round((front_std / tot_front) * 100.0, 1)])
            exp = f"Total Front Stalls = {tot_front}. P(VIP | Front) = {front_vip}/{tot_front} × 100 = {pct:.1f}%."
        else:
            prob = round(back_std / tot, 3)
            q = (
                f"A venue seating chart lists {tot} seats total: Front Stalls ({front_vip} VIP, {front_std} Standard) and "
                f"Upper Balcony ({back_vip} VIP, {back_std} Standard). What is the probability (3 d.p.) that a randomly allocated ticket is Upper Balcony Standard?"
            )
            ans, wrs = ml_numeric_distractors(prob, unit="", decimals=3, max_val=1.0, custom_vals=[round(back_std / (back_vip + back_std), 3), round(back_std / (front_std + back_std), 3), round((back_vip + back_std) / tot, 3)])
            exp = f"P(Upper Balcony Standard) = {back_std}/{tot} = {prob:.3f}."
        return add_q("medium", "Venue Seating Contingency Tables", q, ans, wrs, exp, "Application", diag)

    def b_med_venn_weather_commute(r: random.Random) -> bool:
        n_tot = r.randint(90, 240)
        both = r.randint(12, 42)
        only_a = r.randint(18, 65)
        only_b = r.randint(15, 58)
        if only_a + both + only_b >= n_tot - 4:
            n_tot = only_a + both + only_b + r.randint(10, 35)
        neither = n_tot - (only_a + both + only_b)
        diag = {
            "type": "venn_diagram",
            "config": {"label_a": "Bus", "label_b": "Train", "only_a": str(only_a), "both": str(both), "only_b": str(only_b), "neither": "?", "title": f"Commuter Routes (n={n_tot})"},
        }
        pct_neither = round((neither / n_tot) * 100.0, 1)
        q = (
            f"Of {n_tot} commuters mapped in {r.choice(SA_TOWNS)}, {only_a + both} use Bus, {only_b + both} use Train, "
            f"and {both} transfer between BOTH Bus and Train. What percentage use NEITHER Bus nor Train (to 1 d.p.)?"
        )
        ans, wrs = ml_numeric_distractors(pct_neither, unit="%", decimals=1, max_val=100.0, custom_vals=[round((both / n_tot) * 100.0, 1), round((only_a + only_b) / n_tot * 100.0, 1), round(100.0 - pct_neither, 1)])
        exp = f"Using Bus or Train = ({only_a + both}) + ({only_b + both}) - {both} = {only_a + both + only_b}. Neither = {neither}/{n_tot} × 100 = {pct_neither:.1f}%."
        return add_q("medium", "Venn Diagrams (Transport & Weather)", q, ans, wrs, exp, "Application", diag)

    def b_med_tree_route_probability(r: random.Random) -> bool:
        n_roads = r.randint(3, 6)
        n_bridges = r.randint(2, 5)
        n_gates = r.randint(2, 4)
        tot = n_roads * n_bridges * n_gates
        prob = round((1.0 / tot) * 100.0, 2)
        q = (
            f"A courier map shows {n_roads} highways into {r.choice(SA_TOWNS)}, each leading to {n_bridges} river bridges, "
            f"followed by {n_gates} warehouse delivery gates. If one route is chosen uniformly at random, calculate the percentage probability of choosing one specific path (2 d.p.)."
        )
        ans, wrs = ml_numeric_distractors(prob, unit="%", decimals=2, max_val=100.0, custom_vals=[round(100.0 / (n_roads + n_bridges + n_gates), 2), round(100.0 / n_roads, 2), round(prob * 2.0, 2), round(prob * 0.5, 2)])
        exp = f"Total paths = {n_roads} × {n_bridges} × {n_gates} = {tot}. Probability = (1/{tot}) × 100 = {prob:.2f}%."
        return add_q("medium", "Tree Diagrams & Route Pathways", q, ans, wrs, exp, "Application")

    # ── HARD POOL ─────────────────────────────────────────────────────────────
    def b_hard_compound_rain_and_traffic(r: random.Random) -> bool:
        if r.random() < 0.55:
            p_rain = round(r.uniform(0.22, 0.55), 2)
            n_days = r.choice([2, 3])
            p_dry = 1.0 - p_rain
            p_at_least_one = round((1.0 - (p_dry ** n_days)) * 100.0, 2)
            q = (
                f"A weather map forecasts a {int(round(p_rain * 100))}% daily chance of rain independently on each of the next {n_days} days in {r.choice(SA_TOWNS)}. "
                f"Calculate the percentage probability that it rains on AT LEAST ONE of those {n_days} days (2 d.p.)."
            )
            ans, wrs = ml_numeric_distractors(
                p_at_least_one, unit="%", decimals=2, max_val=100.0,
                custom_vals=[round((p_rain ** n_days) * 100.0, 2), round((p_dry ** n_days) * 100.0, 2), round(min(99.0, p_rain * n_days * 100.0), 2)],
            )
            exp = f"P(dry all {n_days} days) = ({p_dry:.2f})^{n_days} = {p_dry ** n_days:.4f}. P(at least 1 rainy day) = (1 - {p_dry ** n_days:.4f}) × 100 = {p_at_least_one:.2f}%."
        else:
            p_green1 = round(r.uniform(0.45, 0.72), 2)
            p_green2 = round(r.uniform(0.42, 0.70), 2)
            p_both = round((p_green1 * p_green2) * 100.0, 2)
            q = (
                f"Along an arterial route, two independent traffic intersections show green with probabilities {int(round(p_green1 * 100))}% and {int(round(p_green2 * 100))}% respectively. "
                f"What is the percentage probability that a motorist hits BOTH green lights (2 d.p.)?"
            )
            ans, wrs = ml_numeric_distractors(p_both, unit="%", decimals=2, max_val=100.0, custom_vals=[round((1 - p_green1) * (1 - p_green2) * 100.0, 2), round(((p_green1 + p_green2) / 2.0) * 100.0, 2), round(p_both * 0.5, 2)])
            exp = f"For independent events: P(both green) = {p_green1:.2f} × {p_green2:.2f} × 100 = {p_both:.2f}%."
        return add_q("hard", "Compound Independent Weather & Route Probabilities", q, ans, wrs, exp, "Higher-Order Reasoning")

    def b_hard_qc_without_replacement(r: random.Random) -> bool:
        n_ok = r.randint(16, 38)
        n_def = r.randint(3, 12)
        tot = n_ok + n_def
        p_both_ok = round(((n_ok / tot) * ((n_ok - 1) / (tot - 1))) * 100.0, 2)
        q = (
            f"A packaging crate holds {tot} tiles: {n_ok} are undamaged and {n_def} are cracked. "
            f"An inspector picks 2 tiles at random WITHOUT replacement. "
            f"Calculate the percentage probability that BOTH selected tiles are undamaged (2 d.p.)."
        )
        ans, wrs = ml_numeric_distractors(
            p_both_ok, unit="%", decimals=2, max_val=100.0,
            custom_vals=[round(((n_ok / tot) ** 2) * 100.0, 2), round(100.0 - p_both_ok, 2), round((n_def / tot) * ((n_def - 1) / (tot - 1)) * 100.0, 2)],
        )
        exp = f"Without replacement: P(both intact) = ({n_ok}/{tot}) × ({n_ok - 1}/{tot - 1}) × 100 = {p_both_ok:.2f}%."
        return add_q("hard", "Quality Control Without Replacement", q, ans, wrs, exp, "Higher-Order Reasoning")

    builders = {
        "easy": [b_easy_venue_and_qc_prob, b_easy_venue_and_qc_prob, b_easy_spinner_route_outcomes, b_easy_spinner_route_outcomes],
        "medium": [b_med_seating_and_qc_table, b_med_seating_and_qc_table, b_med_venn_weather_commute, b_med_tree_route_probability],
        "hard": [b_hard_compound_rain_and_traffic, b_hard_compound_rain_and_traffic, b_hard_qc_without_replacement],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/mathematical_literacy/paper2_mathlit12_probability.json"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {out_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
