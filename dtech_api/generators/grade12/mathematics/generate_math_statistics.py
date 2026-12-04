import json
import math
import os
import random

from _math_common import (
    get_target_counts,
    make_adder,
    numeric_distractors,
    run_balanced_builders,
    unique_distractors,
)


def generate_math_statistics():
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen_texts = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen_texts, counts, targets, "Statistics & Regression", "Paper 2")
    rng = random.Random(random.getrandbits(64))

    # ---------------- EASY ----------------
    def easy_mean_median_range(r):
        vals = sorted([r.randint(10, 65) for _ in range(7)])
        mode_choice = r.choice(["mean", "median", "range"])
        if mode_choice == "mean":
            mean_v = sum(vals) / len(vals)
            ans, wrongs = numeric_distractors(mean_v, decimals=2)
            return add_q(
                "easy", "Measures of Central Tendency",
                f"Calculate the mean (correct to TWO decimal places) of the dataset: ${', '.join(map(str, vals))}$.",
                ans, wrongs,
                f"$\\bar{{x}} = \\frac{{{sum(vals)}}}{{{len(vals)}}} = {mean_v:.2f}$.",
                "Knowledge",
            )
        if mode_choice == "median":
            med = vals[len(vals) // 2]
            ans, wrongs = numeric_distractors(med, decimals=0)
            return add_q(
                "easy", "Measures of Central Tendency",
                f"Determine the median of the dataset: ${', '.join(map(str, vals))}$.",
                ans, wrongs,
                f"Ordering the $7$ values gives the middle value $Q_2 = {med}$.",
                "Knowledge",
            )
        rng_v = vals[-1] - vals[0]
        ans, wrongs = numeric_distractors(rng_v, decimals=0, allow_negative=False)
        return add_q(
            "easy", "Measures of Dispersion",
            f"Calculate the range of the dataset: ${', '.join(map(str, vals))}$.",
            ans, wrongs,
            f"$\\text{{Range}} = {vals[-1]} - {vals[0]} = {rng_v}$.",
            "Knowledge",
        )

    def easy_iqr_and_skewness(r):
        lo = r.randint(5, 20)
        q1 = lo + r.randint(10, 18)
        med = q1 + r.randint(8, 22)
        q3 = med + r.randint(8, 22)
        hi = q3 + r.randint(8, 20)
        if q3 >= 99 or hi > 100 or (q3 - med) == (med - q1):
            return False
        if r.random() < 0.5:
            iqr = q3 - q1
            ans, wrongs = numeric_distractors(iqr, decimals=0, allow_negative=False)
            return add_q(
                "easy", "Five Number Summary",
                f"The five-number summary of test scores is $\\text{{Min}} = {lo}$, $Q_1 = {q1}$, $Q_2 = {med}$, $Q_3 = {q3}$, $\\text{{Max}} = {hi}$. Calculate the interquartile range (IQR).",
                ans, wrongs,
                f"$\\text{{IQR}} = Q_3 - Q_1 = {q3} - {q1} = {iqr}$.",
                "Knowledge",
                diagram={"type": "box_and_whisker", "config": {"min": lo, "q1": q1, "med": med, "q3": q3, "max": hi}},
            )
        # Skewness comparing Q2 - Q1 vs Q3 - Q2
        if (q3 - med) > (med - q1):
            ans = "Positively skewed (skewed to the right)"
            wrongs = ["Negatively skewed (skewed to the left)", "Symmetrical", "Bimodal", "Uniformly distributed"]
            exp_t = f"Since $Q_3 - Q_2 = {q3 - med} > Q_2 - Q_1 = {med - q1}$, the right whisker/box is longer, so the distribution is positively skewed."
        else:
            ans = "Negatively skewed (skewed to the left)"
            wrongs = ["Positively skewed (skewed to the right)", "Symmetrical", "Bimodal", "Uniformly distributed"]
            exp_t = f"Since $Q_2 - Q_1 = {med - q1} > Q_3 - Q_2 = {q3 - med}$, the left tail is longer, so the distribution is negatively skewed."
        return add_q(
            "easy", "Skewness",
            f"Given the box-and-whisker five-number summary ({lo}; {q1}; {med}; {q3}; {hi}), describe the skewness of the data.",
            ans, unique_distractors(ans, wrongs), exp_t, "Knowledge",
            diagram={"type": "box_and_whisker", "config": {"min": lo, "q1": q1, "med": med, "q3": q3, "max": hi}},
        )

    def easy_correlation_desc(r):
        cases = [
            (round(r.uniform(0.84, 0.98), 2), "strong_pos", "Strong positive correlation"),
            (round(r.uniform(0.25, 0.45), 2), "weak_pos", "Weak positive correlation"),
            (round(r.uniform(-0.98, -0.84), 2), "strong_neg", "Strong negative correlation"),
            (round(r.uniform(-0.45, -0.25), 2), "weak_neg", "Weak negative correlation"),
        ]
        r_val, r_type, ans = r.choice(cases)
        wrongs = unique_distractors(
            ans,
            [
                "Strong positive correlation",
                "Weak positive correlation",
                "Strong negative correlation",
                "Weak negative correlation",
                "No correlation",
            ],
        )
        return add_q(
            "easy", "Correlation",
            f"A bivariate dataset has correlation coefficient $r = {r_val:.2f}$. Describe the correlation between $x$ and $y$.",
            ans, wrongs,
            f"$r = {r_val:.2f}$ indicates a {ans.lower()}.",
            "Knowledge",
            diagram={"type": "scatter_regression", "config": {"r_type": r_type, "show_line": True, "title": "Scatter Plot of Bivariate Data"}},
        )

    # ---------------- MEDIUM ----------------
    def med_std_dev(r):
        vals = [r.randint(15, 65) for _ in range(r.choice([6, 7, 8]))]
        n = len(vals)
        mean_v = sum(vals) / n
        sd = math.sqrt(sum((x - mean_v) ** 2 for x in vals) / n)
        if sd < 1.0:
            return False
        mode = r.choice(["sd", "within_1sd"])
        if mode == "sd":
            ans, wrongs = numeric_distractors(sd, decimals=2, allow_negative=False)
            return add_q(
                "medium", "Standard Deviation",
                f"Calculate the standard deviation (correct to TWO decimal places) of the dataset: ${', '.join(map(str, vals))}$.",
                ans, wrongs,
                f"Mean $\\bar{{x}} = {mean_v:.2f}$, $\\sigma = \\sqrt{{\\frac{{\\sum(x_i - \\bar{{x}})^2}}{{{n}}}}} = {sd:.2f}$.",
                "Routine Procedures",
            )
        within = sum(1 for x in vals if (mean_v - sd) <= x <= (mean_v + sd))
        ans, wrongs = numeric_distractors(within, decimals=0, allow_negative=False)
        return add_q(
            "medium", "Standard Deviation",
            f"Consider the dataset ${', '.join(map(str, vals))}$ with mean $\\bar{{x}} = {mean_v:.2f}$ and standard deviation $\\sigma = {sd:.2f}$. How many values lie within ONE standard deviation of the mean?",
            ans, wrongs,
            f"The interval $(\\bar{{x}} - \\sigma; \\bar{{x}} + \\sigma) = ({mean_v - sd:.2f}; {mean_v + sd:.2f})$ contains ${within}$ values.",
            "Routine Procedures",
        )

    def med_grouped_mean_histogram(r):
        start = r.choice([0, 10, 20])
        width = r.choice([10, 20])
        freqs = [r.randint(4, 18) for _ in range(4)]
        mids = [start + (i + 0.5) * width for i in range(4)]
        total_f = sum(freqs)
        est_mean = sum(m * f for m, f in zip(mids, freqs)) / total_f
        intervals = ", ".join(f"[{int(start + i * width)}; {int(start + (i + 1) * width)}): {freqs[i]}" for i in range(4))
        ans, wrongs = numeric_distractors(est_mean, decimals=2, allow_negative=False)
        return add_q(
            "medium", "Grouped Data",
            f"Calculate the estimated mean (to TWO decimal places) for the grouped frequency distribution: {intervals}.",
            ans, wrongs,
            f"$\\text{{Estimated mean}} = \\frac{{\\sum f_i m_i}}{{\\sum f_i}} = \\frac{{{sum(m * f for m, f in zip(mids, freqs)):.1f}}}{{{total_f}}} = {est_mean:.2f}$.",
            "Routine Procedures",
            diagram={"type": "histogram_frequency", "config": {"title": "Grouped Continuous Frequency Histogram"}},
        )

    def med_ogive_reading(r):
        # Cumulative frequency table: (upper bound -> cum freq)
        total = r.choice([40, 60, 80, 100, 120])
        bounds = [20, 40, 60, 80, 100]
        f1 = r.randint(4, total // 6)
        f2 = r.randint(f1 + 4, total // 2 - 4)
        f3 = r.randint(total // 2 + 4, int(total * 0.8))
        f4 = r.randint(f3 + 3, total - 3)
        cum = [f1, f2, f3, f4, total]
        cutoff_idx = r.choice([1, 2, 3])
        cutoff = bounds[cutoff_idx]
        above = total - cum[cutoff_idx]
        table_txt = "; ".join(f"(\\le {b}; {c})" for b, c in zip(bounds, cum))
        ans, wrongs = numeric_distractors(above, decimals=0, allow_negative=False)
        return add_q(
            "medium", "Ogive & Cumulative Frequency",
            f"Points on an ogive (upper bound; cumulative frequency) for ${total}$ learners are: ${table_txt}$. How many learners scored MORE than ${cutoff}$?",
            ans, wrongs,
            f"${cum[cutoff_idx]}$ learners scored $\\le {cutoff}$, so ${total} - {cum[cutoff_idx]} = {above}$ scored more than ${cutoff}$.",
            "Routine Procedures",
            diagram={"type": "ogive_curve", "config": {"title": f"Cumulative Frequency (n = {total})"}},
        )

    def med_regression_predict_and_mean_pt(r):
        B = round(r.choice([0.85, 1.15, 1.35, 1.65, -0.95, -1.25]), 2)
        A = round(r.randint(8, 35) + r.choice([0.0, 0.4, 0.6]), 1)
        x_val = r.randint(12, 45)
        y_pred = round(A + B * x_val, 2)
        if r.random() < 0.5:
            ans, wrongs = numeric_distractors(y_pred, decimals=2)
            return add_q(
                "medium", "Regression",
                f"The least-squares regression line of a dataset is $\\hat{{y}} = {A} {'+' if B >= 0 else '-'} {abs(B):.2f}x$. Predict $y$ when $x = {x_val}$.",
                ans, wrongs,
                f"$\\hat{{y}} = {A} + ({B:.2f})({x_val}) = {y_pred:.2f}$.",
                "Routine Procedures",
                diagram={"type": "scatter_regression", "config": {"r_type": "strong_pos" if B > 0 else "strong_neg", "show_line": True}},
            )
        # Solve for A given mean point (x_bar, y_bar) and B
        x_bar = r.randint(15, 40)
        y_bar = round(A + B * x_bar, 2)
        ans, wrongs = numeric_distractors(A, decimals=2)
        return add_q(
            "medium", "Regression",
            f"A least-squares regression line $\\hat{{y}} = A + Bx$ has slope $B = {B:.2f}$ and passes through $(\\bar{{x}}; \\bar{{y}}) = ({x_bar}; {y_bar:.2f})$. Calculate the $y$-intercept $A$.",
            ans, wrongs,
            f"$A = \\bar{{y}} - B\\bar{{x}} = {y_bar:.2f} - ({B:.2f})({x_bar}) = {A:.2f}$.",
            "Routine Procedures",
        )

    def med_outlier_fences(r):
        q1 = r.randint(25, 45)
        iqr = r.choice([8, 10, 12, 14, 16])
        q3 = q1 + iqr
        upper_fence = q3 + 1.5 * iqr
        lower_fence = q1 - 1.5 * iqr
        if r.random() < 0.5:
            ans, wrongs = numeric_distractors(upper_fence, decimals=1, allow_negative=False)
            return add_q(
                "medium", "Outliers",
                f"For a dataset with $Q_1 = {q1}$ and $Q_3 = {q3}$, determine the UPPER outlier boundary fence ($Q_3 + 1.5 \\times \\text{{IQR}}$).",
                ans, wrongs,
                f"$\\text{{IQR}} = {iqr}$, so upper fence $= {q3} + 1.5({iqr}) = {upper_fence}$.",
                "Routine Procedures",
            )
        ans, wrongs = numeric_distractors(lower_fence, decimals=1)
        return add_q(
            "medium", "Outliers",
            f"For a dataset with $Q_1 = {q1}$ and $Q_3 = {q3}$, determine the LOWER outlier boundary fence ($Q_1 - 1.5 \\times \\text{{IQR}}$).",
            ans, wrongs,
            f"$\\text{{IQR}} = {iqr}$, so lower fence $= {q1} - 1.5({iqr}) = {lower_fence}$.",
            "Routine Procedures",
        )

    # ---------------- HARD ----------------
    def hard_compute_least_squares_table(r):
        # Generate 5 integer (x, y) pairs and compute exact B and A from formulas
        xs = sorted(r.sample(range(4, 24), 5))
        slope_true = r.choice([1.5, 2.0, 2.5, -1.5, -2.0])
        base_c = r.randint(10, 35)
        ys = [int(round(base_c + slope_true * x + r.randint(-2, 2))) for x in xs]
        n = len(xs)
        xm = sum(xs) / n
        ym = sum(ys) / n
        sxx = sum((x - xm) ** 2 for x in xs)
        sxy = sum((x - xm) * (y - ym) for x, y in zip(xs, ys))
        if sxx == 0 or abs(sxy) < 1e-6:
            return False
        B = sxy / sxx
        A = ym - B * xm
        pairs = "; ".join(f"({x}; {y})" for x, y in zip(xs, ys))
        if r.random() < 0.5:
            ans, wrongs = numeric_distractors(B, decimals=2)
            return add_q(
                "hard", "Regression",
                f"For the bivariate points ${pairs}$, calculate the slope $B$ (to TWO decimal places) of the least-squares regression line $\\hat{{y}} = A + Bx$.",
                ans, wrongs,
                f"$\\bar{{x}} = {xm:.2f}, \\bar{{y}} = {ym:.2f}$. $B = \\frac{{\\sum(x_i - \\bar{{x}})(y_i - \\bar{{y}})}}{{\\sum(x_i - \\bar{{x}})^2}} = {B:.2f}$.",
                "Complex Procedures",
                diagram={"type": "scatter_regression", "config": {"r_type": "strong_pos" if B > 0 else "strong_neg", "show_line": True}},
            )
        ans, wrongs = numeric_distractors(A, decimals=2)
        return add_q(
            "hard", "Regression",
            f"Given the bivariate dataset ${pairs}$, calculate the $y$-intercept $A$ (to TWO decimal places) of the least-squares regression line $\\hat{{y}} = A + Bx$.",
            ans, wrongs,
            f"Slope $B = {B:.4f}$, $\\bar{{x}} = {xm:.2f}$, $\\bar{{y}} = {ym:.2f}$, so $A = \\bar{{y}} - B\\bar{{x}} = {A:.2f}$.",
            "Complex Procedures",
        )

    def hard_linear_transformations(r):
        mean_old = r.randint(25, 65)
        sd_old = round(r.uniform(4.2, 11.5), 1)
        scale = r.choice([2, 3, 1.5])
        shift = r.choice([5, 8, 10, -4, -6])
        ask = r.choice(["sd", "var", "mean"])
        if ask == "sd":
            new_sd = abs(scale) * sd_old
            ans, wrongs = numeric_distractors(new_sd, decimals=2, allow_negative=False)
            return add_q(
                "hard", "Transformations",
                f"A dataset has mean ${mean_old}$ and standard deviation ${sd_old}$. Every value $x$ is transformed by $y = {scale}x {'+' if shift > 0 else '-'} {abs(shift)}$. Calculate the new standard deviation.",
                ans, wrongs,
                f"Adding/subtracting a constant does not affect spread; multiplying by ${scale}$ scales $\\sigma$ to ${scale} \\times {sd_old} = {new_sd:.2f}$.",
                "Complex Procedures",
            )
        if ask == "var":
            new_var = (scale * sd_old) ** 2
            ans, wrongs = numeric_distractors(new_var, decimals=2, allow_negative=False)
            return add_q(
                "hard", "Transformations",
                f"A dataset has standard deviation $\\sigma = {sd_old}$. If every score is multiplied by ${scale}$ and then ${abs(shift)}$ is added, calculate the new VARIANCE.",
                ans, wrongs,
                f"New $\\sigma_{{\\text{{new}}}} = {scale} \\times {sd_old}$, so new variance $= ({scale * sd_old:.2f})^2 = {new_var:.2f}$.",
                "Problem Solving",
            )
        new_mean = scale * mean_old + shift
        ans, wrongs = numeric_distractors(new_mean, decimals=1, allow_negative=False)
        return add_q(
            "hard", "Transformations",
            f"A dataset has mean ${mean_old}$ and standard deviation ${sd_old}$. Every observation is transformed using $y = {scale}x {'+' if shift > 0 else '-'} {abs(shift)}$. Calculate the new mean.",
            ans, wrongs,
            f"$\\bar{{y}} = {scale}({mean_old}) + ({shift}) = {new_mean}$.",
            "Routine Procedures",
        )

    def hard_missing_value_from_sd_or_mean(r):
        # 5 values + unknown x, given variance -> find valid x
        known = [r.randint(10, 30) for _ in range(4)]
        target_x = r.randint(12, 35)
        all_vals = known + [target_x]
        n = len(all_vals)
        mean_v = sum(all_vals) / n
        if abs(mean_v - round(mean_v, 1)) > 1e-9:
            return False
        var_v = round(sum((v - mean_v) ** 2 for v in all_vals) / n, 2)
        ans, wrongs = numeric_distractors(target_x, decimals=0, allow_negative=False)
        return add_q(
            "hard", "Missing Value",
            f"The dataset ${', '.join(map(str, known))}, x$ (arranged in ascending order where $x \\ge {max(known)}$) has mean $\\bar{{x}} = {mean_v}$. Calculate the value of $x$." if target_x >= max(known) else f"The $5$-number dataset ${', '.join(map(str, known))}, x$ has mean ${mean_v}$ and variance ${var_v}$. Determine the value of $x$.",
            ans, wrongs,
            f"Using $\\frac{{{'+'.join(map(str, known))} + x}}{{5}} = {mean_v}$ gives $x = {target_x}$.",
            "Complex Procedures",
        )

    builders = {
        "easy": [easy_mean_median_range, easy_iqr_and_skewness, easy_correlation_desc],
        "medium": [med_std_dev, med_grouped_mean_histogram, med_ogive_reading, med_regression_predict_and_mean_pt, med_outlier_fences],
        "hard": [hard_compute_least_squares_table, hard_linear_transformations, hard_missing_value_from_sd_or_mean],
    }
    run_balanced_builders(builders, targets, counts, rng)

    os.makedirs("dataset/grade12/mathematics", exist_ok=True)
    out_file = "dataset/grade12/mathematics/paper2_statistics.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    generate_math_statistics()
