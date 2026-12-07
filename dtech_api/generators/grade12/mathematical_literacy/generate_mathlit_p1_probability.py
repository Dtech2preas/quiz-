"""Grade 12 Mathematical Literacy (Paper 1) — Probability (Finance & Survey Contexts) generator."""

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
    fmt_rand,
    get_target_counts,
    make_adder,
    ml_numeric_distractors,
    ml_rand_distractors,
    run_balanced_builders,
)

TOPIC_LABEL = "Probability"
PAPER = "Paper 1"


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper=PAPER)

    def b_easy_basic_survey_prob(r: random.Random) -> bool:
        tot = r.randint(80, 450)
        fav = r.randint(12, tot - 12)
        ctx = r.choice(["bursary applicants", "tax-compliant SMEs", "household solar adopters", "insured motorists", "bank loyalty clients"])
        if r.random() < 0.55:
            pct = round((fav / tot) * 100.0, 1)
            q = f"In a financial survey of {tot} {ctx} in {r.choice(SA_TOWNS)}, {fav} qualify for a fee waiver. What is the percentage probability that a randomly chosen participant qualifies?"
            ans, wrs = ml_numeric_distractors(pct, unit="%", decimals=1, custom_vals=[round(100.0 - pct, 1), round((fav / (tot - fav)) * 100.0, 1), pct * 0.5, pct * 1.5])
            exp = f"P(qualifies) = ({fav}/{tot}) × 100 = {pct:.1f}%."
        else:
            comp_dec = round((tot - fav) / tot, 3)
            q = f"Out of {tot} {ctx}, {fav} submitted claims this year. What is the probability (as a decimal to 3 decimal places) that a randomly selected participant did NOT submit a claim?"
            ans, wrs = ml_numeric_distractors(comp_dec, unit="", decimals=3, custom_vals=[round(fav / tot, 3), round((tot - fav) / fav, 3) if fav > 0 else 0.5, round(comp_dec * 0.5, 3)])
            exp = f"Non-claimants = {tot} - {fav} = {tot - fav}. P(no claim) = {tot - fav}/{tot} = {comp_dec:.3f}."
        return add_q("easy", "Basic & Complementary Probability", q, ans, wrs, exp, "Routine Procedures")

    def b_easy_expected_frequency(r: random.Random) -> bool:
        p_pct = round(r.uniform(8.0, 38.0), 1)
        n = r.randint(150, 950)
        exp_cnt = round(n * p_pct / 100.0)
        ctx = r.choice(["car insurance policyholders", "retail store voucher holders", "municipal grant applicants", "savings club members"])
        q = f"An insurer estimates that {p_pct:.1f}% of {ctx} opt into digital statements. Out of {n} clients in {r.choice(SA_TOWNS)}, how many are expected to opt in (nearest whole person)?"
        ans, wrs = ml_numeric_distractors(exp_cnt, unit="clients", decimals=0, custom_vals=[n - exp_cnt, round(exp_cnt * 0.5), round(exp_cnt * 1.5), round(n / p_pct)])
        exp = f"Expected count = {p_pct / 100:.3f} × {n} = {n * p_pct / 100:.1f} ≈ {exp_cnt} clients."
        return add_q("easy", "Expected Frequency", q, ans, wrs, exp, "Routine Procedures")

    # ── MEDIUM POOL ───────────────────────────────────────────────────────────
    def b_med_contingency_table_p1(r: random.Random) -> bool:
        a_yes = r.randint(25, 95)
        a_no = r.randint(18, 70)
        b_yes = r.randint(20, 85)
        b_no = r.randint(30, 110)
        tot = a_yes + a_no + b_yes + b_no

        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": "Household Income vs Savings Survey",
                "headers": ["Group", "Has Savings", "No Savings"],
                "rows": [
                    ["Salaried", str(a_yes), str(a_no)],
                    ["Self-Employed", str(b_yes), str(b_no)],
                ],
            },
        } if r.random() < 0.45 else None

        if r.random() < 0.55:
            # Conditional P(Salaried | Has Savings)
            tot_savings = a_yes + b_yes
            pct = round((a_yes / tot_savings) * 100.0, 1)
            q = (
                f"A household finance table records: Salaried (Has Savings = {a_yes}, No Savings = {a_no}); "
                f"Self-Employed (Has Savings = {b_yes}, No Savings = {b_no}). "
                f"Given that a randomly selected respondent HAS savings, what is the percentage probability they are Salaried (to 1 d.p.)?"
            )
            ans, wrs = ml_numeric_distractors(pct, unit="%", decimals=1, custom_vals=[round((a_yes / tot) * 100.0, 1), round((a_yes / (a_yes + a_no)) * 100.0, 1), round((b_yes / tot_savings) * 100.0, 1)])
            exp = f"Total with savings = {a_yes} + {b_yes} = {tot_savings}. P(Salaried | Savings) = {a_yes}/{tot_savings} × 100 = {pct:.1f}%."
        else:
            # Joint P(Self-Employed AND No Savings) as decimal to 3 d.p.
            prob = round(b_no / tot, 3)
            q = (
                f"From a financial survey of {tot} earners: Salaried (Savings = {a_yes}, No Savings = {a_no}); "
                f"Self-Employed (Savings = {b_yes}, No Savings = {b_no}). "
                f"Find the probability (decimal to 3 d.p.) of selecting a Self-Employed person who has NO savings."
            )
            ans, wrs = ml_numeric_distractors(prob, unit="", decimals=3, custom_vals=[round(b_no / (b_yes + b_no), 3), round(b_no / (a_no + b_no), 3), round((b_yes + b_no) / tot, 3)])
            exp = f"Total respondents = {tot}. P(Self-Employed and No Savings) = {b_no}/{tot} = {prob:.3f}."
        return add_q("medium", "Two-Way Financial Contingency Tables", q, ans, wrs, exp, "Application", diag)

    def b_med_venn_diagram_finance(r: random.Random) -> bool:
        n_tot = r.randint(120, 360)
        both = r.randint(15, 55)
        only_a = r.randint(25, 95)
        only_b = r.randint(20, 85)
        if only_a + both + only_b >= n_tot - 5:
            n_tot = only_a + both + only_b + r.randint(15, 45)
        neither = n_tot - (only_a + both + only_b)
        diag = {
            "type": "venn_diagram",
            "config": {"label_a": "Medical Aid", "label_b": "Retirement", "only_a": str(only_a), "both": str(both), "only_b": str(only_b), "neither": str(neither), "title": f"Employee Benefits (n={n_tot})"},
        }
        if r.random() < 0.5:
            prob = round((only_a + only_b) / n_tot, 3)
            q = (
                f"Among {n_tot} company employees: {only_a} hold ONLY Medical Aid, {both} hold BOTH Medical Aid and Retirement Annuity, "
                f"{only_b} hold ONLY Retirement Annuity, and {neither} hold neither. "
                f"Find the probability (3 d.p.) that a randomly selected employee has EXACTLY ONE benefit."
            )
            ans, wrs = ml_numeric_distractors(prob, unit="", decimals=3, custom_vals=[round((only_a + both + only_b) / n_tot, 3), round(both / n_tot, 3), round(neither / n_tot, 3)])
            exp = f"Exactly one = {only_a} + {only_b} = {only_a + only_b}. P = {only_a + only_b}/{n_tot} = {prob:.3f}."
        else:
            prob = round(neither / n_tot, 3)
            q = (
                f"Out of {n_tot} staff in {r.choice(SA_TOWNS)}, {only_a + both} have Medical Aid, {only_b + both} have a Retirement plan, and {both} have both. "
                f"Find the probability (3 d.p.) that a randomly chosen staff member has NEITHER benefit."
            )
            ans, wrs = ml_numeric_distractors(prob, unit="", decimals=3, custom_vals=[round(both / n_tot, 3), round((only_a + only_b) / n_tot, 3), round((only_a + both + only_b) / n_tot, 3)])
            exp = f"At least one = ({only_a + both}) + ({only_b + both}) - {both} = {only_a + both + only_b}. Neither = {neither}/{n_tot} = {prob:.3f}."
        return add_q("medium", "Venn Diagrams (Benefits & Surveys)", q, ans, wrs, exp, "Application", diag)

    # ── HARD POOL ─────────────────────────────────────────────────────────────
    def b_hard_sampling_without_replacement(r: random.Random) -> bool:
        n_comp = r.randint(14, 36)
        n_non = r.randint(4, 14)
        tot = n_comp + n_non
        if r.random() < 0.55:
            # P(at least one non-compliant out of 2) = 1 - P(both compliant)
            p_both_comp = (n_comp / tot) * ((n_comp - 1) / (tot - 1))
            p_at_least = round((1.0 - p_both_comp) * 100.0, 2)
            q = (
                f"An auditor in {r.choice(SA_TOWNS)} inspects {tot} tax invoices: {n_comp} are compliant and {n_non} have errors. "
                f"If 2 invoices are randomly drawn WITHOUT replacement, calculate the percentage probability that AT LEAST ONE has an error (2 d.p.)."
            )
            ans, wrs = ml_numeric_distractors(
                p_at_least, unit="%", decimals=2,
                custom_vals=[round((n_non / tot) * ((n_non - 1) / (tot - 1)) * 100.0, 2), round(p_both_comp * 100.0, 2), round((1.0 - (n_comp / tot) ** 2) * 100.0, 2)],
            )
            exp = f"P(both compliant) = ({n_comp}/{tot})×({n_comp - 1}/{tot - 1}) = {p_both_comp:.4f}. P(at least one error) = (1 - {p_both_comp:.4f}) × 100 = {p_at_least:.2f}%."
        else:
            # P(exactly one of each) = 2 * (n_comp/tot) * (n_non/(tot-1))
            p_mix = round(2.0 * (n_comp / tot) * (n_non / (tot - 1)) * 100.0, 2)
            q = (
                f"A bursary committee reviews {tot} applications ({n_comp} Maths Lit and {n_non} Accounting learners) and picks 2 finalists WITHOUT replacement. "
                f"Calculate the percentage probability of selecting ONE Maths Lit and ONE Accounting learner (2 d.p.)."
            )
            ans, wrs = ml_numeric_distractors(p_mix, unit="%", decimals=2, custom_vals=[round(p_mix / 2.0, 2), round(2.0 * (n_comp / tot) * (n_non / tot) * 100.0, 2), round((n_non / tot) * 100.0, 2)])
            exp = f"Order ML then Acc OR Acc then ML: P = 2 × ({n_comp}/{tot}) × ({n_non}/{tot - 1}) × 100 = {p_mix:.2f}%."
        return add_q("hard", "Sampling Without Replacement (Audit & Bursaries)", q, ans, wrs, exp, "Higher-Order Reasoning")

    def b_hard_raffle_expected_value(r: random.Random) -> bool:
        n_printed = r.randint(40, 120) * 10
        sold_pct = r.choice([65, 70, 75, 80, 85, 90])
        n_sold = (n_printed * sold_pct) // 100
        price = r.choice([25, 30, 40, 50])
        print_cost_u = r.choice([2, 3, 4])
        venue_cost = r.randint(8, 24) * 100
        prize = r.randint(3, 12) * 1000
        tot_rev = n_sold * price
        tot_print = n_printed * print_cost_u
        tot_exp = tot_print + venue_cost + prize
        net_profit = tot_rev - tot_exp
        q = (
            f"A school fundraiser prints {n_printed} raffle tickets at R{print_cost_u} per ticket to print, "
            f"hires a hall for {fmt_rand(venue_cost, 0)}, and offers a cash prize of {fmt_rand(prize, 0)}. "
            f"Only {sold_pct}% of the printed tickets are sold at {fmt_rand(price, 0)} each. "
            f"Calculate the school's net profit (or loss) after covering all costs and awarding the prize."
        )
        ans, wrs = ml_rand_distractors(
            net_profit, 0, allow_negative=True,
            custom_vals=[n_printed * price - tot_exp, tot_rev - prize, tot_rev - prize - venue_cost, tot_rev],
        )
        exp = (
            f"Sold = {sold_pct}% of {n_printed} = {n_sold} tickets; Revenue = {n_sold} × {fmt_rand(price, 0)} = {fmt_rand(tot_rev, 0)}. "
            f"Total expenses = ({n_printed} × R{print_cost_u}) + {fmt_rand(venue_cost, 0)} + {fmt_rand(prize, 0)} = {fmt_rand(tot_exp, 0)}. "
            f"Net profit = {fmt_rand(tot_rev, 0)} - {fmt_rand(tot_exp, 0)} = {ans}."
        )
        return add_q("hard", "Fundraising Cost & Net Profit Analysis", q, ans, wrs, exp, "Analysis")

    builders = {
        "easy": [b_easy_basic_survey_prob, b_easy_basic_survey_prob, b_easy_expected_frequency, b_easy_expected_frequency],
        "medium": [b_med_contingency_table_p1, b_med_contingency_table_p1, b_med_venn_diagram_finance, b_med_venn_diagram_finance],
        "hard": [b_hard_sampling_without_replacement, b_hard_sampling_without_replacement, b_hard_raffle_expected_value],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/mathematical_literacy/paper1_mathlit12_probability.json"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {out_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
