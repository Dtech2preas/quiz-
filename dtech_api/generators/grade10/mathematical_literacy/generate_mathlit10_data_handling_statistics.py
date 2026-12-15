"""Grade 10 Mathematical Literacy — Data Handling and Statistics (Paper 1, Term 3)."""

import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathlit10_common import (  # noqa: E402
    KNOW,
    MULTI,
    REAS,
    ROUT,
    MathLit10Bank,
    fmt_fixed,
    fmt_num,
    memo,
    numeric_distractors,
)

bank = MathLit10Bank(
    filename="paper1_mathlit10_data_handling_statistics.json",
    prefix="mathlit10_data",
    topic_name="Data Handling and Statistics",
    paper="Paper 1",
    term=3,
    default_seed=403,
)

# ---------------------------------------------------------------------------
# EASY (Knowing / Applying Routine Procedures)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Measures of Central Tendency", KNOW, weight=3.5)
def easy_mean_small_dataset(rng):
    n = rng.choice([5, 6, 7])
    vals = [rng.randint(10, 45) for _ in range(n - 1)]
    # Make sum divisible by n
    rem = sum(vals) % n
    last = rng.randint(10, 45)
    last = last - (last % n) + ((n - rem) % n)
    if last < 5:
        last += n
    vals.append(last)
    mean_v = sum(vals) / n
    ctx = rng.choice(["test scores", "daily temperatures (°C)", "absent learners per day", "kilometres jogged"])
    return {
        "q": f"Calculate the mean (average) of the following {ctx}: ${', '.join(str(v) for v in vals)}$.",
        "a": f"${fmt_num(mean_v, 1)}$",
        "wrongs": numeric_distractors(mean_v, "", rng, extras=[statistics.median(vals), max(vals) - min(vals), sum(vals), mean_v * 2], dp=1),
        "memo": memo(
            f"Given: ${n}$ values summing to ${sum(vals)}$.",
            "Formula: $\\text{Mean} = \\frac{\\text{Sum of values}}{\\text{Number of values}}$.",
            f"Substitute: $\\frac{{{sum(vals)}}}{{{n}}}$.",
            f"Answer: ${fmt_num(mean_v, 1)}$.",
        ),
    }


@bank.archetype("easy", "Measures of Central Tendency", KNOW, weight=3.0)
def easy_median_odd_or_even(rng):
    n = rng.choice([5, 7, 9])
    vals = [rng.randint(12, 65) for _ in range(n)]
    med = sorted(vals)[n // 2]
    return {
        "q": f"Find the median of the following data values: ${', '.join(str(v) for v in vals)}$.",
        "a": f"${med}$",
        "wrongs": numeric_distractors(med, "", rng, extras=[round(sum(vals) / n, 1), max(vals) - min(vals), vals[n // 2], min(vals), max(vals)], dp=1),
        "memo": memo(
            f"Given: Data values $= {vals}$.",
            "Method: Arrange in ascending order and select the middle value.",
            f"Ordered: ${', '.join(str(v) for v in sorted(vals))}$.",
            f"Answer: ${med}$.",
        ),
    }


@bank.archetype("easy", "Measures of Spread", KNOW, weight=2.5)
def easy_range_and_mode(rng):
    vals = [rng.randint(15, 75) for _ in range(7)]
    r_val = max(vals) - min(vals)
    if r_val == 0:
        return None
    return {
        "q": f"Calculate the range of the following recorded marks: ${', '.join(str(v) for v in vals)}$.",
        "a": f"${r_val}$",
        "wrongs": numeric_distractors(r_val, "", rng, extras=[max(vals), min(vals), max(vals) + min(vals), round(sum(vals) / len(vals), 1)], dp=1),
        "memo": memo(
            f"Given: Max $= {max(vals)}$, Min $= {min(vals)}$.",
            "Formula: $\\text{Range} = \\text{Maximum} - \\text{Minimum}$.",
            f"Calculate: ${max(vals)} - {min(vals)}$.",
            f"Answer: ${r_val}$.",
        ),
    }


@bank.archetype("easy", "Data Representation", ROUT, visual=True, weight=2.5)
def easy_histogram_total_count(rng):
    freqs = [rng.randint(3, 18) for _ in range(4)]
    tot = sum(freqs)
    bins = ["0-20", "20-40", "40-60", "60-80"]
    pairs = ", ".join(f"{b}: {f}" for b, f in zip(bins, freqs))
    return {
        "q": f"A frequency table (or histogram) of learner test scores shows: {pairs}. How many learners wrote the test in total?",
        "a": f"${tot}$",
        "wrongs": numeric_distractors(tot, "", rng, extras=[max(freqs), tot - min(freqs), tot * 2, round(tot / 4.0, 1)], dp=0),
        "memo": memo(
            f"Given: Frequencies $= {freqs}$.",
            "Method: Sum the frequencies across all intervals.",
            f"Calculate: ${' + '.join(str(f) for f in freqs)}$.",
            f"Answer: ${tot}$ learners.",
        ),
        "diagram": {"type": "histogram_frequency", "title": "Test Score Distribution", "bins": bins, "freqs": freqs},
    }


# ---------------------------------------------------------------------------
# MEDIUM (Applying Routine Procedures / Applying Multi-step Procedures)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Measures of Central Tendency", MULTI, weight=3.5)
def med_median_even_set(rng):
    n = rng.choice([6, 8])
    vals = [rng.randint(14, 80) for _ in range(n)]
    s = sorted(vals)
    med = (s[n // 2 - 1] + s[n // 2]) / 2.0
    return {
        "q": f"Determine the median of the following ${n}$ measurements: ${', '.join(str(v) for v in vals)}$.",
        "a": f"${fmt_num(med, 1)}$",
        "wrongs": numeric_distractors(med, "", rng, extras=[s[n // 2 - 1], s[n // 2], round(sum(vals) / n, 1), max(vals) - min(vals)], dp=1),
        "memo": memo(
            f"Given: ${n}$ values (even count).",
            "Method: Sort ascending and average the two middle values.",
            f"Middle two: ${s[n // 2 - 1]}$ and ${s[n // 2]}$ -> $\\frac{{{s[n // 2 - 1]} + {s[n // 2]}}}{{2}}$.",
            f"Answer: ${fmt_num(med, 1)}$.",
        ),
    }


@bank.archetype("medium", "Data Representation", MULTI, visual=True, weight=3.5)
def med_pie_chart_sector_angle_or_count(rng):
    tot = rng.choice([60, 90, 120, 180, 240, 360])
    part = rng.randint(10, tot // 2)
    angle = (part / tot) * 360.0
    if abs(angle - round(angle, 1)) > 1e-6:
        return None
    cat = rng.choice(["walk to school", "take a taxi", "ride a bus", "travel by car"])
    return {
        "q": f"In a survey of ${tot}$ learners, ${part}$ learners {cat}. If this data is displayed on a pie chart, calculate the sector angle for this group.",
        "a": f"${fmt_num(angle, 1)}^\\circ$",
        "wrongs": [
            f"${fmt_num((part / tot) * 100.0, 1)}^\\circ$",
            f"${fmt_num(360.0 - angle, 1)}^\\circ$",
            f"${fmt_num(angle / 2.0, 1)}^\\circ$",
            f"${fmt_num(min(359.0, angle * 2.0), 1)}^\\circ$",
            f"${fmt_num(part, 1)}^\\circ$",
            f"${fmt_num(max(1.0, angle - 15.0), 1)}^\\circ$",
        ],
        "memo": memo(
            f"Given: Part $= {part}$, Total $= {tot}$.",
            "Formula: $\\text{Angle} = \\frac{\\text{Part}}{\\text{Total}} \\times 360^\\circ$.",
            f"Substitute: $\\frac{{{part}}}{{{tot}}} \\times 360^\\circ$.",
            f"Answer: ${fmt_num(angle, 1)}^\\circ$.",
        ),
    }


@bank.archetype("medium", "Measures of Central Tendency", MULTI, weight=3.0)
def med_frequency_table_mean(rng):
    scores = [1, 2, 3, 4, 5]
    freqs = [rng.randint(2, 9) for _ in scores]
    tot_n = sum(freqs)
    tot_sum = sum(s * f for s, f in zip(scores, freqs))
    mean_v = tot_sum / tot_n
    tbl = ", ".join(f"Score ${s}$: {f}" for s, f in zip(scores, freqs))
    return {
        "q": f"A quiz scored out of $5$ gave the frequency distribution: {tbl}. Calculate the mean score (to 2 decimal places).",
        "a": f"${fmt_num(mean_v, 2)}$",
        "wrongs": numeric_distractors(mean_v, "", rng, extras=[3.0, tot_sum / 5.0, tot_n / 5.0, mean_v + 0.5, max(0.5, mean_v - 0.5)], dp=2),
        "memo": memo(
            f"Given: $\\sum (x \\cdot f) = {tot_sum}$, $\\sum f = {tot_n}$.",
            "Formula: $\\text{Mean} = \\frac{\\sum (x \\cdot f)}{\\sum f}$.",
            f"Substitute: $\\frac{{{tot_sum}}}{{{tot_n}}}$.",
            f"Answer: ${fmt_num(mean_v, 2)}$.",
        ),
    }


@bank.archetype("medium", "Data Representation", ROUT, visual=True, weight=2.5)
def med_histogram_percentage_in_interval(rng):
    freqs = [rng.randint(4, 20) for _ in range(4)]
    tot = sum(freqs)
    idx = rng.randint(0, 3)
    bins = ["0-20", "20-40", "40-60", "60-80"]
    pct = (freqs[idx] / tot) * 100.0
    pairs = ", ".join(f"{b}: {f}" for b, f in zip(bins, freqs))
    return {
        "q": f"A histogram of commute times (minutes) shows: {pairs}. What percentage of commuters fall in the ${bins[idx]}\\text{{ min}}$ interval?",
        "a": f"${fmt_num(pct, 1)}\\%$",
        "wrongs": [
            f"${fmt_num(100.0 - pct, 1)}\\%$",
            f"${fmt_num(pct / 2.0, 1)}\\%$",
            f"${fmt_num(min(99.0, pct * 2.0), 1)}\\%$",
            f"${fmt_num(freqs[idx], 1)}\\%$",
            f"${fmt_num(max(1.0, pct - 8.0), 1)}\\%$",
            f"${fmt_num(min(99.0, pct + 10.0), 1)}\\%$",
        ],
        "memo": memo(
            f"Given: Interval {bins[idx]} has ${freqs[idx]}$ out of ${tot}$ total.",
            "Formula: $\\% = \\frac{\\text{Interval frequency}}{\\text{Total}} \\times 100\\%$.",
            f"Substitute: $\\frac{{{freqs[idx]}}}{{{tot}}} \\times 100\\%$.",
            f"Answer: ${fmt_num(pct, 1)}\\%$.",
        ),
        "diagram": {"type": "histogram_frequency", "title": "Commute Time (min)", "bins": bins, "freqs": freqs},
    }


# ---------------------------------------------------------------------------
# HARD (Applying Multi-step Procedures / Reasoning and Reflecting)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Measures of Central Tendency", MULTI, weight=3.5)
def hard_find_missing_value_from_mean(rng):
    n = rng.choice([5, 6, 7])
    vals = [rng.randint(40, 85) for _ in range(n - 1)]
    target_mean = rng.randint(50, 80)
    missing = target_mean * n - sum(vals)
    if missing < 10 or missing > 100:
        return None
    return {
        "q": f"A learner's first ${n - 1}$ test marks are ${', '.join(str(v) for v in vals)}$. What mark must the learner score on the next test to achieve an overall mean of ${target_mean}$?",
        "a": f"${missing}$",
        "wrongs": numeric_distractors(missing, "", rng, extras=[target_mean, target_mean * n, round(sum(vals) / (n - 1), 1), missing + 5, max(1, missing - 5)], dp=0),
        "memo": memo(
            f"Given: ${n - 1}$ marks summing to ${sum(vals)}$, desired mean $= {target_mean}$ over ${n}$ tests.",
            "Formula: $\\text{Required sum} = \\text{Mean} \\times n$; $\\text{Missing} = \\text{Required sum} - \\text{Current sum}$.",
            f"Calculate: ${target_mean} \\times {n} - {sum(vals)} = {target_mean * n} - {sum(vals)}$.",
            f"Answer: ${missing}$.",
        ),
    }


@bank.archetype("hard", "Data Interpretation and Outliers", REAS, weight=3.0)
def hard_outlier_effect_on_mean_vs_median(rng):
    base = sorted([rng.randint(35, 55) for _ in range(5)])
    outlier = rng.randint(150, 260)
    vals = base + [outlier]
    mean_v = sum(vals) / 6.0
    med_v = (base[2] + base[3]) / 2.0
    return {
        "q": f"Six small-shop daily sales (in R100s) are: ${', '.join(str(v) for v in vals)}$. Why is the median (${fmt_num(med_v, 1)}$) a more representative average than the mean (${fmt_num(mean_v, 1)}$) for this dataset?",
        "a": f"The extreme outlier (${outlier}$) pulls the mean sharply upward, whereas the median is unaffected by extreme values.",
        "wrongs": [
            f"The mean is always smaller than the median in every dataset.",
            f"The outlier (${outlier}$) only affects the median and not the mean.",
            "The median uses every single value equally including the outlier.",
            "The range is always better than both mean and median.",
            "Mean cannot be calculated when an outlier is present.",
            f"The median (${fmt_num(med_v, 1)}$) equals the outlier (${outlier}$).",
        ],
        "memo": memo(
            f"Given: Dataset {vals} with extreme outlier ${outlier}$.",
            "Statistical reasoning: Mean is sensitive to extreme values; median depends only on middle position.",
            f"Compare: Mean $= {fmt_num(mean_v, 1)}$ vs Median $= {fmt_num(med_v, 1)}$.",
            "Answer: The extreme outlier pulls the mean upward while the median remains representative.",
        ),
    }


@bank.archetype("hard", "Measures of Central Tendency", MULTI, weight=2.5)
def hard_combined_two_groups_mean(rng):
    n1 = rng.randint(10, 25)
    n2 = rng.randint(10, 25)
    m1 = rng.randint(55, 75)
    m2 = rng.randint(60, 85)
    if m1 == m2:
        m2 += 4
    tot_sum = n1 * m1 + n2 * m2
    comb_mean = tot_sum / (n1 + n2)
    return {
        "q": f"Class A (${n1}$ learners) has a mean test score of ${m1}\\%$, and Class B (${n2}$ learners) has a mean of ${m2}\\%$. Calculate the combined mean score for both classes together (to 1 decimal place).",
        "a": f"${fmt_fixed(comb_mean, 1)}\\%$",
        "wrongs": [
            f"${fmt_fixed((m1 + m2) / 2.0, 1)}\\%$",
            f"${fmt_fixed(comb_mean + 3.5, 1)}\\%$",
            f"${fmt_fixed(max(1.0, comb_mean - 3.5), 1)}\\%$",
            f"${fmt_fixed(m1, 1)}\\%$",
            f"${fmt_fixed(m2, 1)}\\%$",
            f"${fmt_fixed(min(99.5, comb_mean * 1.25), 1)}\\%$",
        ],
        "memo": memo(
            f"Given: Class A ($n_1={n1}, \\bar{{x}}_1={m1}$); Class B ($n_2={n2}, \\bar{{x}}_2={m2}$).",
            "Formula: $\\text{Combined mean} = \\frac{n_1 \\bar{x}_1 + n_2 \\bar{x}_2}{n_1 + n_2}$.",
            f"Substitute: $\\frac{{{n1}({m1}) + {n2}({m2})}}{{{n1} + {n2}}} = \\frac{{{tot_sum}}}{{{n1 + n2}}}$.",
            f"Answer: ${fmt_num(comb_mean, 1)}\\%$.",
        ),
    }


@bank.archetype("hard", "Data Interpretation and Outliers", REAS, weight=2.0)
def hard_misleading_graph_truncated_axis(rng):
    val1 = rng.randint(48, 54)
    val2 = val1 + rng.randint(2, 5)
    return {
        "q": f"A company bar graph shows Sales A $= {val1}$ units and Sales B $= {val2}$ units, but the vertical axis starts at ${val1 - 2}$ instead of $0$, making Bar B look more than twice as tall as Bar A. Why is this graph misleading?",
        "a": "Starting the vertical axis above zero (truncated axis) exaggerates small differences visually.",
        "wrongs": [
            "Bar graphs must always have horizontal bars instead of vertical bars.",
            "The vertical axis should start at 100 instead of 0.",
            "The actual difference between A and B is larger than shown.",
            "Percentages cannot be plotted on a bar graph.",
            "Pie charts always have a truncated vertical axis too.",
            "Starting at zero would make Bar B look ten times taller.",
        ],
        "memo": memo(
            f"Given: Bar heights {val1} and {val2} with vertical axis starting at {val1 - 2}.",
            "Data literacy: Truncating the y-axis distorts visual proportions.",
            "Evaluate: Always check the axis origin before interpreting bar heights.",
            "Answer: Truncated axis exaggerates small differences visually.",
        ),
    }


if __name__ == "__main__":
    bank.save()
