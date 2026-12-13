import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import Math10BankBuilder, fmt_num


def _fmt_data(vals) -> str:
    return "; ".join(str(v) for v in vals)


def generate_math10_statistics():
    random.seed(10204)
    b = Math10BankBuilder(
        "paper2_math10_statistics.json",
        "MATH10_P2_STAT",
        "Statistics",
        "paper2",
    )

    # ==========================================================
    # 1. EASY (300): Mean, Median, Mode & Range of Ungrouped Data + Box-and-Whisker Reading
    # ==========================================================
    # 1a. Mean, Median, Range of 7 unsorted integers (180)
    easy_rng = random.Random(102041)
    easy_ungr = 0
    for base in range(8, 70):
        for step_t in ["mean", "median", "range"]:
            if easy_ungr >= 180 or b.done("easy"):
                break
            # Build 7 integers with clean integer mean
            vals = [base + easy_rng.randint(-5, 10) for _ in range(6)]
            rem = (7 - (sum(vals) % 7)) % 7
            vals.append(base + rem + 7)
            s_vals = sorted(vals)
            mean_v = sum(vals) // 7
            med_v = s_vals[3]
            rng_v = s_vals[-1] - s_vals[0]
            data_str = _fmt_data(vals)
            if step_t == "mean":
                q = f"Calculate the mean of the dataset: ${data_str}$."
                ans = mean_v
                expl = f"Sum $= {sum(vals)}$ divided by $7$ values gives $\\bar{{x}} = {mean_v}$."
            elif step_t == "median":
                q = f"Determine the median of the dataset: ${data_str}$."
                ans = med_v
                expl = f"Arranged in ascending order (${_fmt_data(s_vals)}$), the middle (4th) value is ${med_v}$."
            else:
                q = f"Calculate the range of the dataset: ${data_str}$."
                ans = rng_v
                expl = f"Range $= \\text{{max}} - \\text{{min}} = {s_vals[-1]} - {s_vals[0]} = {rng_v}$."
            wrongs = [f"${ans + o}$" for o in [-4, -3, -2, -1, 1, 2, 3, 5] if ans + o >= 0 and ans + o != ans]
            if b.add_q("easy", "Ungrouped Data", q, f"${ans}$", wrongs, expl):
                easy_ungr += 1

    # 1b. Box-and-Whisker diagram IQR / Range / Median reading (remaining easy -> 300)
    easy_bw = 0
    for mn in range(10, 26, 3):
        for q1 in range(mn + 10, mn + 22, 3):
            for med in range(q1 + 8, q1 + 20, 3):
                for q3 in range(med + 8, med + 20, 3):
                    for mx in range(q3 + 8, min(99, q3 + 22), 4):
                        if b.done("easy"):
                            break
                        mode_bw = easy_bw % 3
                        if mode_bw == 0:
                            ans = q3 - q1
                            ask = "interquartile range (IQR)"
                            expl = f"$\\text{{IQR}} = Q_3 - Q_1 = {q3} - {q1} = {ans}$."
                        elif mode_bw == 1:
                            ans = mx - mn
                            ask = "range"
                            expl = f"$\\text{{Range}} = \\max - \\min = {mx} - {mn} = {ans}$."
                        else:
                            ans = med
                            ask = "median ($Q_2$)"
                            expl = f"The vertical line inside the box marks the median $Q_2 = {med}$."
                        q = (
                            f"A test-score dataset (out of 100) has five-number summary: "
                            f"minimum $= {mn}$, $Q_1 = {q1}$, median $= {med}$, $Q_3 = {q3}$, and maximum $= {mx}$. "
                            f"Calculate the {ask}."
                        )
                        wrongs = [f"${w}$" for w in [mx - mn, q3 - q1, med - q1, q3 - med, (q3 - q1) // 2 if (q3 - q1) % 2 == 0 else q3 - q1 + 1, ans + 4, max(1, ans - 4), ans + 2, max(1, ans - 2)] if w != ans]
                        diag = (
                            {"type": "box_and_whisker", "min": mn, "q1": q1, "med": med, "q3": q3, "max": mx}
                            if easy_bw % 2 == 0 else None
                        )
                        if b.add_q("easy", "Five-Number Summary and Box Plots", q, f"${ans}$", wrongs, expl, diagram=diag):
                            easy_bw += 1

    # ==========================================================
    # 2. MEDIUM (500): Five-Number Summary from Raw Data, Semi-IQR, Grouped Frequency Mean & Modal Class
    # ==========================================================
    # 2a. Calculate Q1, Q3, or IQR from 9 or 11 ordered numbers (180)
    med_q = 0
    for start in range(10, 50):
        for gap_mode in [(2, 3, 1), (3, 2, 2), (1, 4, 2), (2, 2, 3), (4, 1, 2)]:
            if med_q >= 180 or b.done("medium"):
                break
            g1, g2, g3 = gap_mode
            # 11 ordered values => Q1 = index 2 (3rd), Median = index 5 (6th), Q3 = index 8 (9th)
            arr = [start + i * g1 + (i // 3) * g2 + (i // 6) * g3 for i in range(11)]
            q1_v, med_v, q3_v = arr[2], arr[5], arr[8]
            iqr = q3_v - q1_v
            semi_iqr = iqr / 2.0
            mode_m = med_q % 3
            d_str = _fmt_data(arr)
            if mode_m == 0:
                q = f"For the ordered dataset ${d_str}$, calculate the interquartile range (IQR)."
                corr = f"${iqr}$"
                wrongs = [f"${w}$" for w in [arr[-1] - arr[0], q3_v - med_v, med_v - q1_v, iqr + 2, max(1, iqr - 2), iqr + 4, arr[9] - arr[1]] if w != iqr]
                expl = f"$n = 11$: median $= {med_v}$, lower half 5 values give $Q_1 = {q1_v}$, upper half 5 values give $Q_3 = {q3_v}$, so $\\text{{IQR}} = {q3_v} - {q1_v} = {iqr}$."
            elif mode_m == 1:
                q = f"For the ordered dataset ${d_str}$, calculate the semi-interquartile range."
                corr = f"${fmt_num(semi_iqr, 1)}$"
                wrongs = [f"${fmt_num(w, 1)}$" for w in [iqr, (arr[-1] - arr[0]) / 2.0, semi_iqr + 1, max(0.5, semi_iqr - 1), semi_iqr + 2, max(0.5, semi_iqr - 2), semi_iqr + 0.5] if fmt_num(w, 1) != fmt_num(semi_iqr, 1)]
                expl = f"$Q_1 = {q1_v}$, $Q_3 = {q3_v}$, $\\text{{Semi-IQR}} = \\frac{{{q3_v} - {q1_v}}}{{2}} = {fmt_num(semi_iqr, 1)}$."
            else:
                q = f"For the ordered dataset ${d_str}$, determine the upper quartile ($Q_3$)."
                corr = f"${q3_v}$"
                wrongs = [f"${w}$" for w in [q1_v, med_v, arr[7], arr[9], arr[10], q3_v + 1, q3_v - 1] if w != q3_v]
                expl = f"The upper half above median ${med_v}$ has 5 values ({_fmt_data(arr[6:])}); its middle value is $Q_3 = {q3_v}$."
            if b.add_q("medium", "Quartiles and IQR", q, corr, wrongs, expl):
                med_q += 1

    # 2b. Grouped frequency table: Estimated Mean & Modal Class / Median Interval (remaining medium -> 500)
    med_grp = 0
    for f1 in [3, 4, 5, 6]:
        for f2 in [6, 8, 9, 10, 12]:
            for f3 in [7, 10, 11, 14]:
                for f4 in [3, 4, 5, 6]:
                    if b.done("medium"):
                        break
                    # Intervals: [0;10), [10;20), [20;30), [30;40) midpoints 5, 15, 25, 35
                    tot_f = f1 + f2 + f3 + f4
                    sum_fx = f1 * 5 + f2 * 15 + f3 * 25 + f4 * 35
                    est_mean = round(sum_fx / tot_f, 2)
                    q = (
                        f"A grouped test-score distribution shows frequencies: "
                        f"${f1}$ learners in $[0; 10)$, ${f2}$ in $[10; 20)$, ${f3}$ in $[20; 30)$, and ${f4}$ in $[30; 40]$. "
                        f"Calculate the estimated mean (to 2 decimal places)."
                    )
                    corr = f"${fmt_num(est_mean)}$"
                    wrongs = [
                        f"${fmt_num(round((f1 * 10 + f2 * 20 + f3 * 30 + f4 * 40) / tot_f, 2))}$",
                        f"${fmt_num(round((f1 * 0 + f2 * 10 + f3 * 20 + f4 * 30) / tot_f, 2))}$",
                        f"${fmt_num(round(est_mean + 2.5, 2))}$",
                        f"${fmt_num(max(1.0, round(est_mean - 2.5, 2)))}$",
                        f"${fmt_num(round(est_mean + 1.25, 2))}$",
                        f"${fmt_num(max(1.0, round(est_mean - 1.25, 2)))}$",
                        f"${fmt_num(round(sum_fx / 4.0, 2))}$",
                    ]
                    diag = (
                        {"type": "histogram_frequency", "title": "Grouped Frequency Distribution"}
                        if med_grp % 2 == 0 else None
                    )
                    if b.add_q("medium", "Grouped Data", q, corr, wrongs,
                               f"Midpoints are $5, 15, 25, 35$. $\\sum fx = {sum_fx}$ and $n = {tot_f}$, so $\\bar{{x}} \\approx \\frac{{{sum_fx}}}{{{tot_f}}} = {fmt_num(est_mean)}$.",
                               diagram=diag):
                        med_grp += 1

    # ==========================================================
    # 3. HARD (200): Missing Value Given Mean, Unknowns in Ordered Five-Number/Median Problems, Combined Means
    # ==========================================================
    # 3a. Finding missing data value x given target mean (100)
    hard_rng = random.Random(102042)
    hard_m = 0
    for target_mean in range(18, 52):
        for n_count in [6, 7, 8, 9]:
            for x_ans in range(12, 48, 3):
                if hard_m >= 100 or b.done("hard"):
                    break
                others = [target_mean + hard_rng.randint(-7, 7) for _ in range(n_count - 2)]
                needed = target_mean * n_count - x_ans - sum(others)
                if needed < 2 or needed > 95:
                    continue
                vals = others + [needed]
                d_str = "; ".join(str(v) for v in vals) + "; x"
                q = f"The mean of the ${n_count}$ values ${d_str}$ is ${target_mean}$. Calculate the value of $x$."
                corr = f"$x = {x_ans}$"
                wrongs = [f"$x = {x_ans + o}$" for o in [-8, -5, -3, -2, 2, 3, 5, 8] if x_ans + o > 0 and x_ans + o != x_ans]
                if b.add_q("hard", "Algebraic Mean Problems", q, corr, wrongs,
                           f"Total sum $= {n_count} \\times {target_mean} = {n_count * target_mean}$. Known sum $= {sum(vals)}$, so $x = {n_count * target_mean} - {sum(vals)} = {x_ans}$."):
                    hard_m += 1

    # 3b. Combined weighted mean of two classes / groups + missing unknown x in ordered median & range (remaining hard -> 200)
    for n1 in [15, 20, 24, 25, 30]:
        for m1 in [52, 56, 60, 64, 68, 72]:
            for n2 in [10, 15, 20, 25]:
                for m2 in [62, 68, 74, 78, 82]:
                    if b.done("hard"):
                        break
                    if m1 == m2:
                        continue
                    comb = round((n1 * m1 + n2 * m2) / (n1 + n2), 2)
                    unweighted = round((m1 + m2) / 2.0, 2)
                    q = (
                        f"Class A has ${n1}$ learners with a mean test score of ${m1}\\%$. "
                        f"Class B has ${n2}$ learners with a mean score of ${m2}\\%$. "
                        f"Calculate the combined mean percentage across both classes (to 2 decimal places)."
                    )
                    corr = f"${fmt_num(comb)}\\%$"
                    wrongs = [
                        f"${fmt_num(unweighted)}\\%$",
                        f"${fmt_num(round(comb + 1.5, 2))}\\%$",
                        f"${fmt_num(round(comb - 1.5, 2))}\\%$",
                        f"${fmt_num(round(comb + 3.0, 2))}\\%$",
                        f"${fmt_num(round(comb - 3.0, 2))}\\%$",
                        f"${fmt_num(round((n1 * m2 + n2 * m1) / (n1 + n2), 2))}\\%$",
                    ]
                    b.add_q("hard", "Combined Mean", q, corr, wrongs,
                            f"Total marks $= ({n1} \\times {m1}) + ({n2} \\times {m2}) = {n1 * m1 + n2 * m2}$ divided by ${n1 + n2}$ learners gives ${fmt_num(comb)}\\%$.")

    b.save()


if __name__ == "__main__":
    generate_math10_statistics()
