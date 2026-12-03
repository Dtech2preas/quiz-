import math
import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math11_common import Math11BankBuilder


def _num_wrongs(val, unit="", dp=2):
    offsets = [-5.0, -3.0, -1.5, -0.5, 0.5, 1.5, 3.0, 5.0]
    res = []
    for o in offsets:
        v = round(val + o, dp)
        if v >= 0 and abs(v - val) > 1e-4:
            s = f"{v:.{dp}f}".rstrip("0").rstrip(".") if dp > 0 else str(int(round(v)))
            res.append(f"{s}{unit}")
    return res


def _fmt(val, dp=2):
    s = f"{val:.{dp}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


def generate_math11_statistics():
    random.seed(11204)
    b = Math11BankBuilder(
        "paper2_math11_statistics.json",
        "MATH11_P2_STAT",
        "Statistics",
        "paper2",
    )

    # ==========================================================
    # 1. EASY (300): Mean, Median, Mode, Range, IQR, Five-Number Summary concepts
    # ==========================================================
    # 1a. Mean of ungrouped dataset (100)
    easy_mean = 0
    for base in range(10, 45, 3):
        for step in [2, 3, 4, 5, 6]:
            for shift in range(0, 8):
                if easy_mean >= 100 or b.done("easy"):
                    break
                vals = [base + shift, base + step + shift, base + 2 * step + shift, base + 3 * step + shift, base + 4 * step + shift]
                mean_v = sum(vals) / len(vals)
                data_str = "; ".join(str(x) for x in vals)
                q = f"Calculate the mean of the following test scores: ${data_str}$."
                corr = f"${_fmt(mean_v, 1)}$"
                wrongs = [f"${_fmt(mean_v + o, 1)}$" for o in [-4, -3, -2, -1, 1, 2, 3, 4] if mean_v + o > 0]
                if b.add_q("easy", "Central Tendency", q, corr, wrongs,
                           f"$\\bar{{x}} = \\frac{{{sum(vals)}}}{{5}} = {_fmt(mean_v, 1)}$."):
                    easy_mean += 1

    # 1b. IQR & Range from Five-Number Summary with Box-and-Whisker diagram (100)
    easy_iqr = 0
    for mn in range(5, 25, 5):
        for q1 in range(mn + 10, 45, 5):
            for med in range(q1 + 5, 65, 5):
                for q3 in range(med + 5, 85, 5):
                    for mx in range(q3 + 5, 100, 5):
                        if easy_iqr >= 100 or b.done("easy"):
                            break
                        iqr = q3 - q1
                        rng = mx - mn
                        if (mn + q1 + med + q3 + mx) % 2 == 0:
                            q = f"A dataset has a five-number summary of Min $= {mn}$, $Q_1 = {q1}$, Median $= {med}$, $Q_3 = {q3}$ and Max $= {mx}$. Calculate the interquartile range (IQR)."
                            corr = f"${iqr}$"
                            wrongs = [f"${rng}$", f"${med - q1}$", f"${q3 - med}$", f"${iqr + 5}$", f"${max(1, iqr - 5)}$", f"${q3 + q1}$", f"${mx - q1}$"]
                            expl = f"$\\text{{IQR}} = Q_3 - Q_1 = {q3} - {q1} = {iqr}$."
                        else:
                            q = f"For the box-and-whisker distribution with Min $= {mn}$, $Q_1 = {q1}$, Median $= {med}$, $Q_3 = {q3}$ and Max $= {mx}$, calculate the range."
                            corr = f"${rng}$"
                            wrongs = [f"${iqr}$", f"${mx - q1}$", f"${q3 - mn}$", f"${rng + 5}$", f"${max(1, rng - 5)}$", f"${med}$", f"${mx + mn}$"]
                            expl = f"$\\text{{Range}} = \\text{{Max}} - \\text{{Min}} = {mx} - {mn} = {rng}$."
                        diag = {"type": "box_and_whisker", "min": mn, "q1": q1, "med": med, "q3": q3, "max": mx}
                        if b.add_q("easy", "Five-Number Summary and IQR", q, corr, wrongs, expl, diagram=diag):
                            easy_iqr += 1

    # 1c. Median of unsorted dataset (100)
    for k in range(1, 110):
        if b.done("easy"):
            break
        nums = sorted([random.randint(12, 85) for _ in range(7)])
        # Ensure unique middle values for clear distractors
        while len(set(nums)) < 6:
            nums = sorted([random.randint(12, 85) for _ in range(7)])
        med_v = nums[3]
        unsorted = list(nums)
        random.shuffle(unsorted)
        q = f"Determine the median of the following data values: ${'; '.join(str(x) for x in unsorted)}$."
        corr = f"${med_v}$"
        wrongs = [f"${v}$" for v in [unsorted[3], nums[2], nums[4], round(sum(nums)/7, 1), nums[0], nums[6], med_v + 3, med_v - 3] if str(v) != str(med_v)]
        b.add_q("easy", "Central Tendency", q, corr, wrongs,
                f"Ordered data: ${'; '.join(str(x) for x in nums)}$. The middle (4th) value is ${med_v}$.")

    # ==========================================================
    # 2. MEDIUM (500): Grouped Estimated Mean, Modal Class, Ogives, Variance & Std Dev, Skewness
    # ==========================================================
    # 2a. Estimated mean of grouped frequency table (120)
    med_grp = 0
    for f1 in range(3, 10):
        for f2 in range(6, 16):
            for f3 in range(4, 12):
                for f4 in range(2, 8):
                    if med_grp >= 120 or b.done("medium"):
                        break
                    # Intervals: [0;10), [10;20), [20;30), [30;40) -> midpoints 5, 15, 25, 35
                    tot_f = f1 + f2 + f3 + f4
                    est_mean = round((5*f1 + 15*f2 + 25*f3 + 35*f4) / tot_f, 2)
                    q = (f"A grouped dataset of {tot_f} learners' marks has frequencies: "
                         f"$0 \\le x < 10$ ({f1}), $10 \\le x < 20$ ({f2}), $20 \\le x < 30$ ({f3}), and $30 \\le x < 40$ ({f4}). "
                         f"Calculate the estimated mean mark (to 2 d.p.).")
                    corr = f"${est_mean:.2f}$"
                    wrongs = [
                        f"${round((10*f1 + 20*f2 + 30*f3 + 40*f4) / tot_f, 2):.2f}$",
                        f"${round((0*f1 + 10*f2 + 20*f3 + 30*f4) / tot_f, 2):.2f}$",
                        f"${round(tot_f / 4, 2):.2f}$",
                        f"${round(est_mean + 2.5, 2):.2f}$",
                        f"${round(max(1.0, est_mean - 2.3), 2):.2f}$",
                        f"${round(est_mean + 4.1, 2):.2f}$",
                    ]
                    diag = {"type": "histogram_frequency", "title": "Grouped Mark Distribution"}
                    if b.add_q("medium", "Grouped Data and Histograms", q, corr, wrongs,
                               f"Use class midpoints $5, 15, 25, 35$: $\\bar{{x}} \\approx \\frac{{5({f1})+15({f2})+25({f3})+35({f4})}}{{{tot_f}}} = {est_mean:.2f}$.",
                               diagram=diag):
                        med_grp += 1

    # 2b. Sample/Population Standard Deviation of 5 values (130)
    med_sd = 0
    for m in range(10, 40, 3):
        for d1 in range(1, 7):
            for d2 in range(2, 10):
                if med_sd >= 130 or b.done("medium"):
                    break
                if d1 == d2:
                    continue
                # Symmetric around m: [m-d2, m-d1, m, m+d1, m+d2] -> mean = m exactly!
                vals = [m - d2, m - d1, m, m + d1, m + d2]
                var_pop = (2 * d1 * d1 + 2 * d2 * d2) / 5.0
                sd_pop = round(math.sqrt(var_pop), 2)
                q = f"Calculate the population standard deviation ($\\sigma$) of the dataset: ${'; '.join(str(v) for v in vals)}$ (to 2 d.p.)."
                corr = f"${sd_pop:.2f}$"
                wrongs = [
                    f"${var_pop:.2f}$",
                    f"${round(math.sqrt((2*d1*d1 + 2*d2*d2) / 4.0), 2):.2f}$",
                    f"${round(sd_pop + 1.4, 2):.2f}$",
                    f"${round(max(0.2, sd_pop - 1.2), 2):.2f}$",
                    f"${round((2*d1 + 2*d2) / 5.0, 2):.2f}$",
                    f"${round(sd_pop * 2, 2):.2f}$",
                ]
                if b.add_q("medium", "Variance and Standard Deviation", q, corr, wrongs,
                           f"Mean $\\bar{{x}} = {m}$. Variance $\\sigma^2 = \\frac{{\\sum(x - \\bar{{x}})^2}}{{5}} = {var_pop:.2f}$, so $\\sigma = \\sqrt{{{var_pop:.2f}}} = {sd_pop:.2f}$."):
                    med_sd += 1

    # 2c. Skewness from Box-and-Whisker / Mean vs Median (100)
    med_skew = 0
    for mn in range(10, 30, 4):
        for q1 in range(mn + 6, 45, 4):
            for q3 in range(q1 + 14, 85, 5):
                for mx in range(q3 + 6, 98, 5):
                    if med_skew >= 100 or b.done("medium"):
                        break
                    # Create clearly right-skewed, left-skewed, or symmetric
                    mode_skew = med_skew % 3
                    if mode_skew == 0:
                        med = q1 + max(2, (q3 - q1) // 5)
                        ans_skew = "Positively skewed (skewed to the right)"
                        expl_s = f"Median (${med}$) is closer to $Q_1$ (${q1}$) than to $Q_3$ (${q3}$), with a longer upper tail/box section — positively skewed."
                    elif mode_skew == 1:
                        med = q3 - max(2, (q3 - q1) // 5)
                        ans_skew = "Negatively skewed (skewed to the left)"
                        expl_s = f"Median (${med}$) is closer to $Q_3$ (${q3}$) than to $Q_1$ (${q1}$), with a longer lower section — negatively skewed."
                    else:
                        med = (q1 + q3) // 2
                        if (med - q1) != (q3 - med):
                            continue
                        ans_skew = "Symmetric"
                        expl_s = f"Median (${med}$) lies midway between $Q_1$ (${q1}$) and $Q_3$ (${q3}$), indicating symmetry."
                    q = f"A box-and-whisker plot has $Q_1 = {q1}$, Median $= {med}$, and $Q_3 = {q3}$. Describe the skewness of the data."
                    all_skews = [
                        "Positively skewed (skewed to the right)",
                        "Negatively skewed (skewed to the left)",
                        "Symmetric",
                        "Uniformly bimodal",
                        "Zero variance",
                        "Exponentially decaying",
                        "Undefined skewness",
                    ]
                    wrongs = [s for s in all_skews if s != ans_skew]
                    diag = {"type": "box_and_whisker", "min": mn, "q1": q1, "med": med, "q3": q3, "max": mx}
                    if b.add_q("medium", "Skewness and Distribution Shape", q, ans_skew, wrongs, expl_s, diagram=diag):
                        med_skew += 1

    # 2d. Ogive & Cumulative Frequency positions (remaining medium)
    for n_tot in range(40, 320, 4):
        if b.done("medium"):
            break
        for pct, label in [(25, "lower quartile ($Q_1$)"), (50, "median ($Q_2$)"), (75, "upper quartile ($Q_3$)"), (90, "90th percentile")]:
            if b.done("medium"):
                break
            pos = (pct / 100) * n_tot
            pos_str = _fmt(pos, 1)
            q = f"An ogive (cumulative frequency curve) represents $n = {n_tot}$ data values. At which cumulative frequency value on the vertical axis do you read off the {label}?"
            corr = f"${pos_str}$"
            wrongs = [
                f"${_fmt(n_tot - pos, 1)}$",
                f"${_fmt(pos / 2, 1)}$",
                f"${_fmt(pos + 10, 1)}$",
                f"${_fmt(max(1, pos - 10), 1)}$",
                f"${_fmt(0.5 * n_tot if pct != 50 else 0.25 * n_tot, 1)}$",
                f"${n_tot}$",
            ]
            b.add_q("medium", "Cumulative Frequency and Ogives", q, corr, wrongs,
                    f"${pct}\\%$ of ${n_tot} = \\frac{{{pct}}}{{100}} \\times {n_tot} = {pos_str}$.",
                    diagram={"type": "ogive_curve", "title": f"Cumulative Frequency Curve (n = {n_tot})"})

    # ==========================================================
    # 3. HARD (200): Outliers (1.5*IQR), Linear Data Transformations, Values within 1 SD of Mean
    # ==========================================================
    # 3a. Outlier fences Q1 - 1.5*IQR and Q3 + 1.5*IQR (70)
    hard_out = 0
    for q1 in range(20, 50, 4):
        for iqr in range(10, 32, 2):
            if hard_out >= 70 or b.done("hard"):
                break
            q3 = q1 + iqr
            upper_fence = q3 + 1.5 * iqr
            lower_fence = q1 - 1.5 * iqr
            q = (f"For a dataset with $Q_1 = {q1}$ and $Q_3 = {q3}$, determine the upper fence threshold above which "
                 f"a data value is classified as an outlier ($Q_3 + 1.5 \\times \\text{{IQR}}$).")
            corr = f"${_fmt(upper_fence, 1)}$"
            wrongs = [
                f"${_fmt(q3 + iqr, 1)}$",
                f"${_fmt(q3 + 2 * iqr, 1)}$",
                f"${_fmt(lower_fence, 1)}$",
                f"${_fmt(q1 + 1.5 * iqr, 1)}$",
                f"${_fmt(upper_fence + 5, 1)}$",
                f"${_fmt(upper_fence - 5, 1)}$",
            ]
            if b.add_q("hard", "Outliers", q, corr, wrongs,
                       f"$\\text{{IQR}} = {q3} - {q1} = {iqr}$. Upper fence $= {q3} + 1.5({iqr}) = {_fmt(upper_fence, 1)}$."):
                hard_out += 1

    # 3b. Effect of linear transformation y = a*x + b on Mean & Standard Deviation (70)
    hard_trans = 0
    for mean_old in range(40, 75, 5):
        for sd_old in range(4, 15, 2):
            for mult in [2, 3]:
                for add_c in [-10, -5, 5, 10, 15]:
                    if hard_trans >= 70 or b.done("hard"):
                        break
                    new_mean = mult * mean_old + add_c
                    new_sd = mult * sd_old
                    q = (f"A class test has a mean of ${mean_old}$ and a standard deviation of ${sd_old}$. "
                         f"Each learner's mark is multiplied by ${mult}$ and then ${abs(add_c)}$ is {'added' if add_c > 0 else 'subtracted'}. "
                         f"What are the new mean and new standard deviation?")
                    corr = f"Mean $= {new_mean}$, $\\sigma = {new_sd}$"
                    wrongs = [
                        f"Mean $= {new_mean}$, $\\sigma = {new_sd + add_c}$",
                        f"Mean $= {mean_old + add_c}$, $\\sigma = {sd_old}$",
                        f"Mean $= {new_mean}$, $\\sigma = {sd_old}$",
                        f"Mean $= {mult * mean_old}$, $\\sigma = {new_sd}$",
                        f"Mean $= {new_mean + 2}$, $\\sigma = {mult * mult * sd_old}$",
                        f"Mean $= {mean_old}$, $\\sigma = {new_sd}$",
                    ]
                    if b.add_q("hard", "Linear Transformations", q, corr, wrongs,
                               f"Scaling by ${mult}$ multiplies both mean and $\\sigma$ by ${mult}$; adding/subtracting a constant shifts the mean only, leaving $\\sigma = {new_sd}$."):
                        hard_trans += 1

    # 3c. Interval (mean - sigma, mean + sigma) & counting elements within 1 SD (remaining hard)
    for mean_v in range(25, 65, 5):
        for sd_v in range(4, 14):
            if b.done("hard"):
                break
            lo, hi = mean_v - sd_v, mean_v + sd_v
            # Construct 6 observations where 4 lie strictly inside [lo, hi] and 2 outside
            vals = [lo - 3, lo + 1, mean_v - 1, mean_v + 2, hi - 1, hi + 4]
            q = (f"A dataset of 6 measurements is ${'; '.join(str(x) for x in vals)}$, with mean $\\bar{{x}} = {mean_v}$ and standard deviation $\\sigma = {sd_v}$. "
                 f"How many of these measurements lie within one standard deviation of the mean ($\\bar{{x}} - \\sigma \\le x \\le \\bar{{x}} + \\sigma$)?")
            corr = "4"
            wrongs = ["1", "2", "3", "5", "6", "0"]
            b.add_q("hard", "Variance and Standard Deviation", q, corr, wrongs,
                    f"The interval is $[{lo}; {hi}]$. The values ${vals[1]}, {vals[2]}, {vals[3]}, {vals[4]}$ (4 values) fall inside $[{lo}; {hi}]$.")

    b.save()


if __name__ == "__main__":
    generate_math11_statistics()
