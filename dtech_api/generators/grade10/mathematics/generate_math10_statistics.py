"""Grade 10 Mathematics — Statistics / Data Handling (Paper 2, CAPS Term 3).

DBE scope: ungrouped mean/median/mode/range (incl. finding missing x and
combined weighted means), grouped frequency tables (estimated mean via
midpoints, modal class, median interval), five-number summary, IQR & semi-IQR,
box-and-whisker interpretation (0-100 scale), histograms, and percentiles.
EXCLUDED: ogives (cumulative frequency), variance, standard deviation,
scatter regression, correlation r, skewness formulas.
"""

import os
import sys

cur_dir = os.path.dirname(os.path.abspath(__file__))
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import (  # noqa: E402
    CP, K, PS, RP, Math10Bank, fmt_fixed, fmt_num, memo, numeric_wrongs,
)

bank = Math10Bank(
    "paper2_math10_statistics.json",
    "MATH10_P2_STA",
    "Statistics",
    "paper2",
    term=3,
    default_seed=10204,
)


# ===========================================================================
# EASY (300) — Knowledge & Routine Procedures
# ===========================================================================

@bank.archetype("easy", "Ungrouped Mean, Median & Range", K)
def e_ungrouped_stats(rng):
    n = rng.choice([7, 9])
    vals = sorted(rng.randint(10, 85) for _ in range(n))
    if len(set(vals)) < n - 1:
        return None
    ask = rng.choice(["median", "range", "mean"])
    if ask == "median":
        med = vals[n // 2]
        ans = str(med)
        wrongs = numeric_wrongs(med, lambda v: str(int(round(v))), extra=[vals[n // 2 - 1], vals[n // 2 + 1], round(sum(vals) / n), vals[-1] - vals[0], vals[0], vals[-1]], positive_only=True, integer=True)
        step = f"The ordered data has $n = {n}$ values, so the middle value is at position $\\frac{{{n} + 1}}{{2}} = {n // 2 + 1}$, which is ${med}$."
    elif ask == "range":
        r_val = vals[-1] - vals[0]
        ans = str(r_val)
        wrongs = numeric_wrongs(r_val, lambda v: str(int(round(v))), extra=[vals[-1], vals[0], vals[n // 2], round(sum(vals) / n), vals[-1] + vals[0]], positive_only=True, integer=True)
        step = f"Subtract the minimum from the maximum: $\\text{{Range}} = {vals[-1]} - {vals[0]} = {r_val}$."
    else:
        rem = sum(vals) % n
        if rem != 0:
            vals[-1] += (n - rem)
        mean_val = sum(vals) // n
        ans = str(mean_val)
        wrongs = numeric_wrongs(mean_val, lambda v: str(int(round(v))), extra=[vals[n // 2], vals[-1] - vals[0], sum(vals), vals[0], vals[-1]], positive_only=True, integer=True)
        step = f"Divide the sum ${sum(vals)}$ by $n = {n}$: $\\bar{{x}} = \\frac{{{sum(vals)}}}{{{n}}} = {mean_val}$."
    shuffled = list(vals)
    rng.shuffle(shuffled)
    data_str = "; ".join(str(v) for v in shuffled)
    return {
        "q": f"Consider the test scores: ${data_str}$. Calculate the {ask} of the data.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(f"Arrange the data in ascending order: ${'; '.join(str(v) for v in vals)}$.", step, answer=ans),
    }


@bank.archetype("easy", "Mode of Ungrouped Data", K)
def e_mode(rng):
    mode_val = rng.randint(15, 65)
    others = rng.sample([v for v in range(10, 75) if v != mode_val], 5)
    vals = others + [mode_val, mode_val, mode_val]
    rng.shuffle(vals)
    data_str = "; ".join(str(v) for v in vals)
    ans = str(mode_val)
    wrongs = numeric_wrongs(mode_val, lambda v: str(int(round(v))), extra=others[:4], positive_only=True, integer=True)
    return {
        "q": f"Identify the mode of the following dataset: ${data_str}$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            "Count the frequency of each value in the dataset.",
            f"The value ${mode_val}$ occurs $3$ times (more than any other value), so the mode is ${mode_val}$.",
            answer=ans,
        ),
    }


@bank.archetype("easy", "Interquartile Range (IQR) from Five-Number Summary", RP, visual=True)
def e_iqr_from_five_num(rng):
    mn = rng.randint(5, 20)
    q1 = rng.randint(mn + 8, mn + 22)
    med = rng.randint(q1 + 8, q1 + 20)
    q3 = rng.randint(med + 8, med + 22)
    mx = rng.randint(q3 + 6, 98)
    iqr = q3 - q1
    ans = str(iqr)
    wrongs = numeric_wrongs(iqr, lambda v: str(int(round(v))), extra=[mx - mn, q3 - med, med - q1, iqr // 2, iqr + 4], positive_only=True, integer=True)
    return {
        "q": (
            f"A box-and-whisker plot has five-number summary: minimum $= {mn}$, $Q_1 = {q1}$, "
            f"median $= {med}$, $Q_3 = {q3}$, and maximum $= {mx}$. Calculate the interquartile range (IQR)."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            "Use the interquartile range formula $\\text{IQR} = Q_3 - Q_1$.",
            f"Substitute: $\\text{{IQR}} = {q3} - {q1} = {iqr}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "box_and_whisker",
            "min": mn,
            "q1": q1,
            "med": med,
            "q3": q3,
            "max": mx,
        },
    }


@bank.archetype("easy", "Semi-Interquartile Range", RP, visual=True)
def e_semi_iqr(rng):
    mn = rng.randint(6, 18)
    q1 = rng.randint(mn + 8, mn + 20)
    med = rng.randint(q1 + 8, q1 + 18)
    iqr = rng.randrange(12, 42, 2)
    q3 = q1 + iqr
    if q3 <= med + 4:
        q3 = med + 6
        if (q3 - q1) % 2 == 1:
            q3 += 1
    mx = min(99, q3 + rng.randint(8, 18))
    semi = (q3 - q1) / 2
    ans = fmt_num(semi, 1)
    wrongs = numeric_wrongs(semi, lambda v: fmt_num(v, 1), extra=[q3 - q1, mx - mn, (mx - mn) / 2, (q3 - med) / 2, (med - q1) / 2, (q3 + q1) / 2], positive_only=True)
    return {
        "q": (
            f"A dataset has five-number summary $({mn};\\; {q1};\\; {med};\\; {q3};\\; {mx})$. "
            f"Calculate the semi-interquartile range."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"First find $\\text{{IQR}} = Q_3 - Q_1 = {q3} - {q1} = {q3 - q1}$.",
            f"Divide by $2$: $\\text{{semi-IQR}} = \\frac{{{q3 - q1}}}{{2}} = {ans}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "box_and_whisker",
            "min": mn,
            "q1": q1,
            "med": med,
            "q3": q3,
            "max": mx,
        },
    }


# ===========================================================================
# MEDIUM (500) — Routine & Complex Procedures
# ===========================================================================

@bank.archetype("medium", "Five-Number Summary Quartiles (Q1 & Q3)", RP)
def m_quartiles_ungrouped(rng):
    # 11 values -> Q2 at index 5, lower half 5 values -> Q1 at index 2, upper half 5 values -> Q3 at index 8
    vals = sorted(rng.sample(range(12, 95), 11))
    q1 = vals[2]
    q3 = vals[8]
    ask_q1 = rng.choice([True, False])
    ans_val = q1 if ask_q1 else q3
    ans = str(ans_val)
    wrongs = numeric_wrongs(ans_val, lambda v: str(int(round(v))), extra=[vals[5], vals[1], vals[3], vals[7], vals[9]], positive_only=True, integer=True)
    shuffled = list(vals)
    rng.shuffle(shuffled)
    data_str = "; ".join(str(v) for v in shuffled)
    lbl = "lower quartile ($Q_1$)" if ask_q1 else "upper quartile ($Q_3$)"
    return {
        "q": f"Determine the {lbl} of the $11$ scores: ${data_str}$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Order the $11$ values: ${'; '.join(str(v) for v in vals)}$. The median is the $6$th value (${vals[5]}$).",
            f"The {'lower' if ask_q1 else 'upper'} half has $5$ values, so its middle value is ${ans_val}$.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "Estimated Mean from Grouped Frequency Table", RP, visual=True)
def m_grouped_mean(rng):
    w = rng.choice([10, 20])
    start = rng.choice([0, 10])
    freqs = [rng.randint(2, 12) for _ in range(4)]
    tot_f = sum(freqs)
    mids = [start + w * i + w / 2 for i in range(4)]
    fx = sum(m_v * f for m_v, f in zip(mids, freqs))
    mean_est = round(fx / tot_f, 2)
    ans = fmt_fixed(mean_est, 2)
    wrongs = numeric_wrongs(mean_est, lambda v: fmt_fixed(v, 2), extra=[round(sum(mids) / 4, 2), round(mean_est + w / 2, 2), round(max(1, mean_est - w / 2), 2)], positive_only=True)
    rows_txt = "; ".join(f"$[{start + i * w}; {start + (i + 1) * w})$: $f = {freqs[i]}$" for i in range(4))
    return {
        "q": (
            f"A grouped frequency table records learner marks: {rows_txt}. "
            f"Calculate the estimated mean mark, correct to TWO decimal places."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Use interval midpoints (${'; '.join(fmt_num(x, 1) for x in mids)}$) and compute $\\sum f \\cdot x = {fx:.1f}$ with $\\sum f = {tot_f}$.",
            f"Divide: $\\bar{{x}} \\approx \\frac{{{fx:.1f}}}{{{tot_f}}} = {ans}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "histogram_frequency",
            "bins": [f"[{start + i * w}; {start + (i + 1) * w})" for i in range(4)],
            "freqs": list(freqs),
            "title": "Grouped Mark Distribution",
        },
    }


@bank.archetype("medium", "Modal Class & Median Interval", RP, visual=True)
def m_modal_median_interval(rng):
    w = 10
    freqs = [rng.randint(2, 7), rng.randint(4, 9), rng.randint(10, 18), rng.randint(3, 8)]
    if freqs.count(max(freqs)) > 1:
        freqs[2] += 3
    intervals = [f"[{i * w}; {(i + 1) * w})" for i in range(4)]
    modal_idx = freqs.index(max(freqs))
    ans = intervals[modal_idx]
    wrongs = [iv for iv in intervals if iv != ans] + ["[40; 50)", "[0; 40)", "[50; 60)"]
    rows_txt = "; ".join(f"${intervals[i]}$: $f = {freqs[i]}$" for i in range(4))
    return {
        "q": f"The grouped frequency distribution of test times (in minutes) is: {rows_txt}. Identify the modal class.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            "The modal class is the class interval with the highest frequency.",
            f"The highest frequency is ${freqs[modal_idx]}$, which corresponds to interval {ans}.",
            answer=ans,
        ),
        "diagram": {
            "type": "histogram_frequency",
            "bins": list(intervals),
            "freqs": list(freqs),
            "title": "Test Time Histogram",
        },
    }


@bank.archetype("medium", "Find Missing Data Value x Given Mean", RP)
def m_missing_x_from_mean(rng):
    n = rng.randint(5, 8)
    known = [rng.randint(12, 48) for _ in range(n - 1)]
    x_ans = rng.randint(15, 55)
    total = sum(known) + x_ans
    rem = total % n
    if rem != 0:
        x_ans += (n - rem)
        total = sum(known) + x_ans
    mean_val = total // n
    vals_txt = "; ".join([str(v) for v in known] + ["x"])
    ans = str(x_ans)
    wrongs = numeric_wrongs(x_ans, lambda v: str(int(round(v))), extra=[mean_val, total, sum(known), x_ans + n, max(1, x_ans - n), round(sum(known) / (n - 1))], positive_only=True, integer=True)
    return {
        "q": f"The mean of the ${n}$ numbers ${vals_txt}$ is ${mean_val}$. Determine the value of $x$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Total sum of all ${n}$ numbers $= {n} \\times {mean_val} = {total}$.",
            f"Sum of known values $= {sum(known)}$, so $x = {total} - {sum(known)} = {x_ans}$.",
            answer=ans,
        ),
    }


# ===========================================================================
# HARD (200) — Complex Procedures & Problem-Solving
# ===========================================================================

@bank.archetype("hard", "Combined Weighted Mean of Two Classes", CP)
def h_combined_mean(rng):
    n1 = rng.randint(18, 34)
    n2 = rng.randint(18, 34)
    m1 = rng.randint(52, 74)
    m2 = rng.randint(58, 84)
    if m1 == m2:
        m2 += 4
    comb = round((n1 * m1 + n2 * m2) / (n1 + n2), 2)
    ans = fmt_fixed(comb, 2)
    naive = round((m1 + m2) / 2, 2)
    wrongs = numeric_wrongs(comb, lambda v: fmt_fixed(v, 2), extra=[naive, round(comb + 2, 2), round(comb - 2, 2)], positive_only=True)
    return {
        "q": (
            f"Class 10A has ${n1}$ learners with a mean Maths mark of ${m1}\\%$, and Class 10B has ${n2}$ learners "
            f"with a mean mark of ${m2}\\%$. Calculate the combined mean mark for both classes together, correct to TWO decimal places."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Find total marks: $({n1} \\times {m1}) + ({n2} \\times {m2}) = {n1 * m1 + n2 * m2}$.",
            f"Divide by total learners ${n1 + n2}$: $\\bar{{x}} = \\frac{{{n1 * m1 + n2 * m2}}}{{{n1 + n2}}} = {ans}$.",
            answer=ans,
        ),
    }


def _ordinal(n: int) -> str:
    if 11 <= (n % 100) <= 13:
        return f"{n}th"
    return f"{n}" + {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")


@bank.archetype("hard", "Percentile Calculation (p-th Percentile Position)", CP)
def h_percentile(rng):
    # Choose (n, p) pairs where p * (n + 1) / 100 is an exact integer rank
    n, p_pool = rng.choice([
        (9, [20, 30, 40, 60, 70, 80, 90]),
        (15, [25, 50, 75]),
        (19, [20, 25, 30, 40, 60, 70, 75, 80, 90]),
        (24, [20, 40, 60, 80]),
    ])
    vals = sorted(rng.sample(range(20, 96), n))
    p = rng.choice(p_pool)
    pos = (p * (n + 1)) // 100
    ans_val = vals[pos - 1]
    ans = str(ans_val)
    wrongs = numeric_wrongs(ans_val, lambda v: str(int(round(v))), extra=[vals[max(0, pos - 2)], vals[min(n - 1, pos)], vals[max(0, n - pos)], pos, p, vals[n // 2]], positive_only=True, integer=True)
    data_str = "; ".join(str(v) for v in vals)
    ord_pos = _ordinal(pos)
    ord_p = _ordinal(p)
    return {
        "q": f"Consider the ordered marks of ${n}$ learners: ${data_str}$. Determine the {ord_p} percentile.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Find the rank position: $i = \\frac{{{p}}}{{100}}({n} + 1) = {pos}$.",
            f"The {ord_pos} value in the ordered list is ${ans_val}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Box-and-Whisker Percentage & Spread Interpretation", PS, visual=True)
def h_box_whisker_pct(rng):
    mn = rng.randint(12, 24)
    q1 = rng.randint(mn + 10, mn + 18)
    med = rng.randint(q1 + 10, q1 + 18)
    q3 = rng.randint(med + 10, med + 18)
    mx = rng.randint(q3 + 8, 98)
    n_learners = rng.choice([40, 60, 80, 120, 160])
    pct, desc, mult = rng.choice([
        (25, f"scored at least ${q3}\\%$", 0.25),
        (50, f"scored between ${q1}\\%$ and ${q3}\\%$", 0.50),
        (75, f"scored at least ${q1}\\%$", 0.75),
    ])
    cnt = int(round(n_learners * mult))
    ans = f"{cnt} learners"
    wrongs = [f"{v} learners" for v in [n_learners - cnt, int(round(n_learners * 0.25)), int(round(n_learners * 0.5)), int(round(n_learners * 0.75)), cnt + 5, max(1, cnt - 5), cnt + 10] if v != cnt]
    return {
        "q": (
            f"The marks of ${n_learners}$ learners are summarised by the five-number summary "
            f"$({mn};\\; {q1};\\; {med};\\; {q3};\\; {mx})$. Approximately how many learners {desc}?"
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Each quartile section of a box-and-whisker plot represents $25\\%$ of the data, so the given range covers ${pct}\\%$.",
            f"Multiply: ${pct}\\% \\times {n_learners} = {cnt}$ learners.",
            answer=ans,
        ),
        "diagram": {
            "type": "box_and_whisker",
            "min": mn,
            "q1": q1,
            "med": med,
            "q3": q3,
            "max": mx,
        },
    }


@bank.archetype("hard", "Grouped Median Class Identification", CP, visual=True)
def h_grouped_median_class(rng):
    w = 10
    freqs = [rng.randint(3, 8), rng.randint(5, 11), rng.randint(6, 12), rng.randint(4, 10)]
    tot = sum(freqs)
    half = (tot + 1) / 2
    cum = 0
    med_idx = 0
    for i, f in enumerate(freqs):
        cum += f
        if cum >= half:
            med_idx = i
            break
    intervals = [f"[{i * w}; {(i + 1) * w})" for i in range(4)]
    ans = intervals[med_idx]
    wrongs = [iv for iv in intervals if iv != ans] + ["[40; 50)", "[50; 60)", "[0; 40)"]
    rows_txt = "; ".join(f"${intervals[i]}$: $f = {freqs[i]}$" for i in range(4))
    return {
        "q": f"Given the grouped frequency table: {rows_txt}. In which class interval does the median lie?",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Total frequency $n = {tot}$, so the median lies at position $\\frac{{{tot} + 1}}{{2}} = {half:.1f}$.",
            f"Accumulating the frequencies across intervals places position ${half:.1f}$ in {ans}.",
            answer=ans,
        ),
        "diagram": {
            "type": "histogram_frequency",
            "bins": list(intervals),
            "freqs": list(freqs),
            "title": "Grouped Frequency Histogram",
        },
    }


if __name__ == "__main__":
    bank.save()
