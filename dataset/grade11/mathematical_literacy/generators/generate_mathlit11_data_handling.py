import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from mathlit11_common import MathLit11BankBuilder


def generate_mathlit11_data_handling():
    random.seed(11302)
    b = MathLit11BankBuilder(
        "paper1_mathlit11_data_handling.json",
        "ML11_P1_DATA",
        "Data Handling",
        "paper1",
    )

    # 1. EASY (300): Range, Mode, Mean, Median on SA contexts (rainfall, fuel, test scores)
    for base in range(12, 55, 4):
        for step in [2, 3, 4, 5]:
            for ctx in ["daily temperatures (°C)", "test marks (%)", "weekly sales (units)", "rainfall readings (mm)"]:
                if b.done("easy"):
                    break
                vals = [base, base + step, base + 2 * step, base + 2 * step, base + 4 * step]
                mean_v = round(sum(vals) / 5, 1)
                rng = vals[-1] - vals[0]
                med = vals[2]
                mode = vals[2]
                s_vals = ", ".join(str(x) for x in vals)
                b.add_q("easy", "Measures of Spread",
                        f"A learner records the following {ctx}: {s_vals}. Calculate the **range** of the dataset.",
                        str(rng), [str(x) for x in [rng + 4, max(1, rng - 4), vals[-1], mean_v, med, rng * 2] if str(x) != str(rng)],
                        f"Range = Highest − Lowest = {vals[-1]} − {vals[0]} = {rng}.")
                b.add_q("easy", "Measures of Central Tendency",
                        f"For the {ctx} dataset ({s_vals}), identify the **mode**.",
                        str(mode), [str(x) for x in [vals[0], vals[1], vals[4], rng, round(mean_v), mode + 3, max(1, mode - 3)] if str(x) != str(mode)],
                        f"The value appearing most frequently (twice) is {mode}.")
                b.add_q("easy", "Measures of Central Tendency",
                        f"Calculate the **mean** of these {ctx}: {s_vals}.",
                        f"{mean_v:.1f}", [f"{v:.1f}" for v in [med, rng, mean_v + 2.5, max(1.0, mean_v - 2.5), mean_v + 4.0, mean_v - 1.5, vals[-1]] if abs(v - mean_v) > 0.2],
                        f"Mean = ({' + '.join(str(x) for x in vals)}) ÷ 5 = {sum(vals)} ÷ 5 = {mean_v:.1f}.")

    # 2. MEDIUM (500): Five-Number Summary, IQR, Box-and-Whisker, Histograms, Percentiles
    med_iqr = 0
    for mn in range(10, 26, 4):
        for q1 in range(mn + 10, 45, 5):
            for med in range(q1 + 5, 65, 5):
                for q3 in range(med + 5, 85, 5):
                    for mx in range(q3 + 5, 98, 5):
                        if med_iqr >= 220 or b.done("medium"):
                            break
                        iqr = q3 - q1
                        rng = mx - mn
                        diag = {"type": "box_and_whisker", "min": mn, "q1": q1, "med": med, "q3": q3, "max": mx}
                        q = (f"A school's Grade 11 Maths Lit test marks (%) have Min = {mn}%, Q₁ = {q1}%, Median = {med}%, Q₃ = {q3}%, and Max = {mx}%. "
                             f"Calculate the interquartile range (IQR).")
                        w = [f"{v}%" for v in [rng, med - q1, q3 - med, iqr + 5, max(1, iqr - 5), q3 + q1, mx - q1] if v != iqr]
                        if b.add_q("medium", "Quartiles and IQR", q, f"{iqr}%", w,
                                   f"IQR = Q₃ − Q₁ = {q3}% − {q1}% = {iqr}%.", diagram=diag):
                            med_iqr += 1

    # Percentage of data lying between quartiles / above Q3 / below Q1
    pct_facts = [
        ("between the minimum and $Q_1$", "25%", "Each quartile interval holds 25% of the ordered dataset."),
        ("between $Q_1$ and $Q_3$ (the central box)", "50%", "The interquartile range spans from the 25th to the 75th percentile (50% of data)."),
        ("below the median ($Q_2$)", "50%", "The median divides the dataset into two equal halves (50% below, 50% above)."),
        ("above $Q_3$ (the upper quartile)", "25%", "75% of data lies at or below Q₃, leaving 25% above Q₃."),
        ("between the minimum and $Q_3$", "75%", "Three quartile sections span 3 × 25% = 75% of the data."),
    ]
    for total_n in [40, 60, 80, 120, 160, 200, 240, 320, 400]:
        for phrase, pct_s, expl in pct_facts:
            if b.done("medium"):
                break
            pct_v = int(pct_s.strip("%"))
            count_ans = (total_n * pct_v) // 100
            q = f"In a survey of {total_n} learners represented on a box-and-whisker diagram, approximately how many learners lie {phrase}?"
            w = [str(x) for x in [total_n // 4, total_n // 2, (3 * total_n) // 4, total_n // 5, total_n, count_ans + 12, max(2, count_ans - 8)] if x != count_ans]
            b.add_q("medium", "Box-and-Whisker Interpretation", q, str(count_ans), w,
                    f"{pct_s} of {total_n} = {count_ans} learners. {expl}",
                    diagram={"type": "box_and_whisker", "min": 15, "q1": 35, "med": 55, "q3": 75, "max": 95})

    # Grouped frequency / histogram percentage calculations (remaining medium)
    for f1 in range(4, 14, 2):
        for f2 in range(8, 20, 2):
            for f3 in range(6, 16, 2):
                for f4 in range(2, 10, 2):
                    if b.done("medium"):
                        break
                    tot = f1 + f2 + f3 + f4
                    pass_n = f3 + f4
                    pct = round((pass_n / tot) * 100, 1)
                    q = (f"A histogram shows learner marks grouped as: 0–29% ({f1}), 30–49% ({f2}), 50–69% ({f3}), and 70–100% ({f4}). "
                         f"What percentage of learners scored 50% or higher (to 1 d.p.)?")
                    w = [f"{v:.1f}%" for v in [100 - pct, round((f4 / tot) * 100, 1), round((f3 / tot) * 100, 1), pct + 7.5, max(1.0, pct - 7.5), pct + 14.0] if abs(v - pct) > 0.2]
                    b.add_q("medium", "Histograms and Frequency Tables", q, f"{pct:.1f}%", w,
                            f"Learners ≥ 50% = {f3} + {f4} = {pass_n} out of {tot}. ({pass_n}/{tot}) × 100 = {pct:.1f}%.",
                            diagram={"type": "histogram_frequency", "title": "Grouped Mark Distribution"})

    # 3. HARD (200): Reverse Mean (find missing value), Comparing Two Datasets (Mean + IQR), Weighted Averages & Outliers
    # 3a. Reverse mean: find missing value x (100)
    hard_rev = 0
    for n_cnt in [5, 6, 7, 8]:
        for target_m in range(55, 86, 3):
            for x_ans in range(40, 96, 5):
                if hard_rev >= 100 or b.done("hard"):
                    break
                tot_needed = n_cnt * target_m
                known_sum = tot_needed - x_ans
                if known_sum <= 0:
                    continue
                q = (f"A learner wants a mean of {target_m}% across {n_cnt} assignments. "
                     f"The sum of her first {n_cnt - 1} assignment marks is {known_sum}%. What mark must she score on the final assignment?")
                w = [f"{x_ans + o}%" for o in [-12, -8, -4, 4, 8, 12, 16] if 0 < x_ans + o <= 120]
                if b.add_q("hard", "Reverse Mean Calculations", q, f"{x_ans}%", w,
                           f"Total needed = {n_cnt} × {target_m}% = {tot_needed}%. Missing mark = {tot_needed} − {known_sum} = {x_ans}%."):
                    hard_rev += 1

    # 3b. Comparing two classes using Median + IQR consistency (remaining hard)
    for med_a in [58, 62, 65, 68]:
        for iqr_a in [10, 12, 14, 16]:
            for med_b in [60, 64, 67, 70]:
                for iqr_b in [24, 28, 32, 36]:
                    if b.done("hard"):
                        break
                    q = (f"Class A has Median = {med_a}% and IQR = {iqr_a}%. Class B has Median = {med_b}% and IQR = {iqr_b}%. "
                         f"Which class had more **consistent** results and why?")
                    corr = f"Class A, because its smaller IQR ({iqr_a}% vs {iqr_b}%) shows less spread in the middle 50% of marks"
                    w = [
                        f"Class B, because its larger IQR ({iqr_b}%) shows greater consistency",
                        f"Class B, because its median ({med_b}%) is higher",
                        f"Class A, because its median ({med_a}%) is lower",
                        f"Both classes are equally consistent because IQR only measures extremes",
                        f"Class B, because a wider box-and-whisker always means better teaching",
                        f"Cannot compare without knowing the minimum and maximum",
                    ]
                    b.add_q("hard", "Comparing Datasets", q, corr, w,
                            f"Consistency is measured by spread (IQR or SD): Class A has IQR = {iqr_a}% < {iqr_b}%, so its middle 50% of scores are more tightly clustered.")

    b.save()


if __name__ == "__main__":
    generate_mathlit11_data_handling()
