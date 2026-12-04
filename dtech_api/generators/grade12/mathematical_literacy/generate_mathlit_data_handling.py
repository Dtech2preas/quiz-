"""Grade 12 Mathematical Literacy (Paper 1) — Data Handling generator."""

from __future__ import annotations

import json
import os
import random
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _mathlit_common import (
    SA_NAMES,
    SA_TOWNS,
    get_target_counts,
    make_adder,
    ml_numeric_distractors,
    run_balanced_builders,
)

TOPIC_LABEL = "Data Handling"
PAPER = "Paper 1"


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper=PAPER)

    def b_easy_central_tendency_and_range(r: random.Random) -> bool:
        n = r.choice([7, 8, 9])
        vals = sorted([r.randint(32, 96) for _ in range(n)])
        # Ensure unique mode when asking for mode
        stat_type = r.choice(["mean", "median", "range", "mode"])
        if stat_type == "mode":
            dup = r.choice(vals[1:-1])
            vals = sorted(vals[:-1] + [dup])
            # Re-verify single mode strictly
            freq = {}
            for v in vals:
                freq[v] = freq.get(v, 0) + 1
            max_f = max(freq.values())
            modes = [k for k, f in freq.items() if f == max_f]
            if len(modes) != 1:
                vals = sorted(vals[:-1] + [vals[2]])
                mode_v = vals[2]
            else:
                mode_v = modes[0]
            stat_val = float(mode_v)
            unit = "points"
        elif stat_type == "mean":
            stat_val = round(sum(vals) / len(vals), 1)
            unit = "%"
        elif stat_type == "median":
            stat_val = float(statistics.median(vals))
            unit = "%"
        else:
            stat_val = float(vals[-1] - vals[0])
            unit = "%"

        disp = list(vals)
        r.shuffle(disp)
        ctx = r.choice(["Accounting test marks (%)", "daily bakery sales", "rainfall readings (mm)", "weekly runner distances (km)"])
        if stat_type in ("mode", "mean"):
            unit_q = "" if "bakery" in ctx or "test" in ctx else ""
        q = f"A teacher in {r.choice(SA_TOWNS)} records the following data set ({ctx}): {', '.join(map(str, disp))}. Calculate the {stat_type} of the data."
        dec = 1 if (stat_type == "mean" or (stat_type == "median" and n % 2 == 0)) else 0
        ans, wrs = ml_numeric_distractors(
            stat_val, unit="", decimals=dec,
            custom_vals=[round(sum(vals) / len(vals), dec), float(statistics.median(vals)), float(vals[-1] - vals[0]), float(vals[-1]), float(vals[0])],
        )
        exp = f"Ordered data: {', '.join(map(str, vals))}. The {stat_type} is {ans}."
        return add_q("easy", "Mean, Median, Mode & Range", q, ans, wrs, exp, "Routine Procedures")

    def b_easy_freq_table_pct(r: random.Random) -> bool:
        cats = ["Taxi", "Walk", "Bus", "Private Car"]
        cnts = [r.randint(45, 210), r.randint(35, 160), r.randint(20, 95), r.randint(25, 110)]
        tot = sum(cnts)
        idx = r.randrange(len(cats))
        pct = round((cnts[idx] / tot) * 100.0, 1)
        q = (
            f"A school transport survey in {r.choice(SA_TOWNS)} counts learners using: "
            f"Taxi ({cnts[0]}), Walk ({cnts[1]}), Bus ({cnts[2]}), and Private Car ({cnts[3]}). "
            f"What percentage of learners travel by {cats[idx]}?"
        )
        ans, wrs = ml_numeric_distractors(pct, unit="%", decimals=1, custom_vals=[round((tot - cnts[idx]) / tot * 100.0, 1), round(cnts[idx] / (tot - cnts[idx]) * 100.0, 1), pct * 0.5, pct * 1.5])
        exp = f"Total = {tot}. Percentage for {cats[idx]} = ({cnts[idx]}/{tot}) × 100 = {pct:.1f}%."
        return add_q("easy", "Frequency Table Percentages", q, ans, wrs, exp, "Routine Procedures")

    # ── MEDIUM POOL ───────────────────────────────────────────────────────────
    def b_med_box_whisker_iqr(r: random.Random) -> bool:
        town = r.choice(SA_TOWNS)
        mn = r.randint(14, 28)
        q1 = mn + r.randint(10, 22)
        med = q1 + r.randint(10, 20)
        q3 = med + r.randint(10, 20)
        mx = min(98, q3 + r.randint(10, 18))
        iqr = q3 - q1
        rng_v = mx - mn
        diag = {"type": "box_and_whisker", "config": {"min": mn, "q1": q1, "med": med, "q3": q3, "max": mx}} if r.random() < 0.45 else None

        ask_pct = r.random() < 0.45
        if not ask_pct:
            q = (
                f"Test scores (%) in a {town} Matric class give the five-number summary: Minimum = {mn}%, Q1 = {q1}%, Median = {med}%, Q3 = {q3}%, Maximum = {mx}%. "
                f"Calculate the Interquartile Range (IQR)."
            )
            ans, wrs = ml_numeric_distractors(iqr, unit="%", decimals=0, custom_vals=[rng_v, q3 - med, med - q1, mx - q1, q3 - mn])
            exp = f"IQR = Q3 - Q1 = {q3}% - {q1}% = {iqr}%."
        else:
            n_learners = r.randint(80, 420) * 4
            middle50 = n_learners // 2
            top25 = n_learners // 4
            q = (
                f"A survey of {n_learners} runners records Q1 = {q1} min, Median = {med} min, Q3 = {q3} min (Max = {mx} min). "
                f"How many runners finished between Q1 ({q1} min) and Q3 ({q3} min)?"
            )
            ans, wrs = ml_numeric_distractors(middle50, unit="runners", decimals=0, custom_vals=[top25, int(n_learners * 0.75), n_learners, middle50 + 20])
            exp = f"The interquartile box (Q1 to Q3) always contains the middle 50% of observations: 50% × {n_learners} = {middle50} runners."
        return add_q("medium", "Box-and-Whisker & IQR", q, ans, wrs, exp, "Application", diag)

    def b_med_grouped_histogram_and_scatter(r: random.Random) -> bool:
        if r.random() < 0.5:
            # Scatter plot trend identification + numerical r or point question
            r_type, corr_txt = r.choice([
                ("strong_pos", "Strong positive linear correlation (as x increases, y increases closely along the line)"),
                ("strong_neg", "Strong negative linear correlation (as x increases, y decreases closely along the line)"),
                ("none", "No clear correlation (points scattered randomly)"),
            ])
            diag = {"type": "scatter_regression", "config": {"r_type": r_type, "show_line": r_type != "none", "x_label": "Study Hours", "y_label": "Exam Mark (%)"}}
            n_pts = r.randint(15, 65)
            q = f"A scatter plot displays Exam Mark (%) against Study Hours for {n_pts} learners in {r.choice(SA_TOWNS)}. Which statistical description best matches the pattern?"
            wrs = [
                "Strong positive linear correlation (as x increases, y increases closely along the line)",
                "Strong negative linear correlation (as x increases, y decreases closely along the line)",
                "No clear correlation (points scattered randomly)",
                "Perfect constant horizontal line with zero variation",
                "U-shaped quadratic symmetry where marks equal 100% at zero hours",
            ]
            return add_q("medium", "Scatter Plots & Correlation", q, corr_txt, wrs, f"The plotted coordinates match {corr_txt.lower()}.", "Comprehension", diag)

        # Frequency histogram class counts & mean estimate
        c1, c2, c3, c4 = r.randint(4, 14), r.randint(10, 26), r.randint(14, 30), r.randint(5, 16)
        # Class intervals: 0-19 (mid 10), 20-39 (mid 30), 40-59 (mid 50), 60-79 (mid 70)
        tot = c1 + c2 + c3 + c4
        est_mean = round((c1 * 10 + c2 * 30 + c3 * 50 + c4 * 70) / tot, 1)
        diag = {"type": "histogram_frequency", "config": {"title": "Score Distribution Histogram"}} if r.random() < 0.4 else None
        q = (
            f"Grouped test marks have class midpoints and frequencies: midpoint 10 (f = {c1}), midpoint 30 (f = {c2}), midpoint 50 (f = {c3}), and midpoint 70 (f = {c4}). "
            f"Calculate the estimated mean mark (to 1 decimal place)."
        )
        ans, wrs = ml_numeric_distractors(est_mean, unit="%", decimals=1, custom_vals=[40.0, round(tot / 4.0, 1), round(est_mean * 0.5, 1), round(est_mean + 8.5, 1)])
        exp = f"Estimated mean = Σ(f × midpoint) / Σf = ({c1}×10 + {c2}×30 + {c3}×50 + {c4}×70) / {tot} = {est_mean:.1f}%."
        return add_q("medium", "Grouped Data Mean Estimate", q, ans, wrs, exp, "Application", diag)

    # ── HARD POOL ─────────────────────────────────────────────────────────────
    def b_hard_missing_value_from_mean(r: random.Random) -> bool:
        name = r.choice(SA_NAMES)
        k = r.choice([5, 6, 7])
        known = [r.randint(48, 92) for _ in range(k - 1)]
        target_mean = r.randint(58, 86)
        missing = target_mean * k - sum(known)
        if missing < 10 or missing > 100:
            target_mean = round(sum(known) / (k - 1))
            missing = target_mean * k - sum(known)
        q = (
            f"{name} wants an average score of exactly {target_mean}% across {k} Mathematical Literacy assessments. "
            f"The first {k - 1} scores were: {', '.join(map(str, known))}. "
            f"What score must {name} achieve on the final assessment?"
        )
        ans, wrs = ml_numeric_distractors(
            missing, unit="%", decimals=0,
            custom_vals=[target_mean, round(sum(known) / (k - 1)), missing + 5, max(0, missing - 8), target_mean * (k - 1) - sum(known)],
        )
        exp = f"Required total for {k} tests = {k} × {target_mean} = {k * target_mean}. Final score = {k * target_mean} - {sum(known)} = {missing}%."
        return add_q("hard", "Back-Solving Missing Value from Mean", q, ans, wrs, exp, "Analysis")

    def b_hard_combined_weighted_mean(r: random.Random) -> bool:
        n_a = r.randint(22, 48)
        m_a = round(r.uniform(54.0, 74.0), 1)
        n_b = r.randint(25, 52)
        m_b = round(r.uniform(62.0, 84.0), 1)
        comb = round((n_a * m_a + n_b * m_b) / (n_a + n_b), 2)
        simple_avg = round((m_a + m_b) / 2.0, 2)
        q = (
            f"Class A ({n_a} learners) achieves a mean score of {m_a:.1f}%, while Class B ({n_b} learners) achieves a mean of {m_b:.1f}% "
            f"in {r.choice(SA_TOWNS)}. Calculate the combined weighted mean percentage for all {n_a + n_b} learners (to 2 decimal places)."
        )
        ans, wrs = ml_numeric_distractors(comb, unit="%", decimals=2, custom_vals=[simple_avg, round((n_a * m_b + n_b * m_a) / (n_a + n_b), 2), round(comb + 3.5, 2), round(comb * 0.5, 2)])
        exp = f"Total sum = ({n_a} × {m_a:.1f}) + ({n_b} × {m_b:.1f}) = {n_a * m_a + n_b * m_b:.1f}. Combined mean ÷ {n_a + n_b} = {comb:.2f}%."
        return add_q("hard", "Combined Weighted Mean", q, ans, wrs, exp, "Analysis")

    def b_hard_iqr_outlier_and_stats_growth(r: random.Random) -> bool:
        if r.random() < 0.55:
            q1 = r.randint(28, 48)
            q3 = q1 + r.randint(16, 34)
            iqr = q3 - q1
            upper_fence = round(q3 + 1.5 * iqr, 1)
            q = (
                f"National municipal electricity usage records Q1 = {q1} kWh/day and Q3 = {q3} kWh/day. "
                f"Using the standard IQR outlier rule (Upper Fence = Q3 + 1.5 × IQR), above what daily usage is a household classified as a high outlier?"
            )
            ans, wrs = ml_numeric_distractors(upper_fence, unit="kWh/day", decimals=1, custom_vals=[round(q3 + iqr, 1), round(q1 - 1.5 * iqr, 1), round(1.5 * iqr, 1), round(q3 + 2.0 * iqr, 1)])
            exp = f"IQR = {q3} - {q1} = {iqr}. Upper outlier threshold = {q3} + 1.5 × {iqr} = {upper_fence:.1f} kWh/day."
            return add_q("hard", "Outlier Boundaries (IQR Rule)", q, ans, wrs, exp, "Evaluation")

        v1 = r.randint(120, 480)
        pct_inc = round(r.uniform(12.5, 42.5), 1)
        v2 = round(v1 * (1.0 + pct_inc / 100.0), 1)
        q = (
            f"Tourism arrivals in {r.choice(SA_TOWNS)} rose from {v1} thousand visitors in Year 1 to {v2:.1f} thousand in Year 2. "
            f"Calculate the percentage increase (to 1 decimal place)."
        )
        ans, wrs = ml_numeric_distractors(pct_inc, unit="%", decimals=1, custom_vals=[round((v2 - v1) / v2 * 100.0, 1), round(v2 - v1, 1), round(v2 / v1 * 100.0, 1), pct_inc * 0.5])
        exp = f"Increase = ({v2:.1f} - {v1}) / {v1} × 100 = {pct_inc:.1f}%."
        return add_q("hard", "Percentage Growth in National Data", q, ans, wrs, exp, "Analysis")

    builders = {
        "easy": [b_easy_central_tendency_and_range, b_easy_central_tendency_and_range, b_easy_freq_table_pct, b_easy_freq_table_pct],
        "medium": [b_med_box_whisker_iqr, b_med_box_whisker_iqr, b_med_grouped_histogram_and_scatter, b_med_grouped_histogram_and_scatter],
        "hard": [b_hard_missing_value_from_mean, b_hard_combined_weighted_mean, b_hard_iqr_outlier_and_stats_growth],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/mathematical_literacy/paper1_mathlit12_data_handling.json"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {out_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
