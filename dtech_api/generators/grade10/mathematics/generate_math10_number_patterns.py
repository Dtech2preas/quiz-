"""Grade 10 Mathematics — Number Patterns (Paper 1, CAPS Term 4).

DBE scope: linear number patterns only (T_n = dn + c), constant first
difference, finding T_n, finding T_k, finding position n, finding unknown x
in three consecutive linear terms, and contextual/visual linear patterns.
EXCLUDED: quadratic sequences, second difference, geometric sequences, S_n.
"""

import os
import sys

cur_dir = os.path.dirname(os.path.abspath(__file__))
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import (  # noqa: E402
    CP, K, PS, RP, Math10Bank, fmt_coeff, fmt_linear, m, memo, nonzero, numeric_wrongs, par,
)

bank = Math10Bank(
    "paper1_math10_number_patterns.json",
    "MATH10_P1_PAT",
    "Number Patterns",
    "paper1",
    term=4,
    default_seed=10104,
)


# ===========================================================================
# EASY (300) — Knowledge & Routine Procedures
# ===========================================================================

@bank.archetype("easy", "Next Term of a Linear Pattern", K)
def e_next_term(rng):
    d = nonzero(rng, -9, 12)
    a1 = rng.randint(-15, 35)
    t = [a1 + i * d for i in range(5)]
    seq = ", ".join(str(v) for v in t[:4])
    ans = str(t[4])
    wrongs = numeric_wrongs(t[4], lambda v: str(int(round(v))), extra=[t[3] + d * 2, t[3] - d, t[4] + d, t[4] - d, t[3] + abs(d), a1 + 5 * d], integer=True)
    return {
        "q": f"Consider the linear number pattern: ${seq}; \\ldots$ Write down the next term.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Find the constant first difference: $d = {t[1]} - {f'({t[0]})' if t[0] < 0 else t[0]} = {d}$.",
            f"Add $d = {d}$ to the fourth term: ${t[3]} + ({d}) = {t[4]}$.",
            answer=ans,
        ),
    }


@bank.archetype("easy", "Constant First Difference", K)
def e_first_diff(rng):
    d = nonzero(rng, -11, 14)
    a1 = rng.randint(-10, 40)
    t = [a1 + i * d for i in range(4)]
    seq = ", ".join(str(v) for v in t)
    ans = str(d)
    wrongs = numeric_wrongs(d, lambda v: str(int(round(v))), extra=[-d, a1, d * 2, t[2] - t[0], t[1] + t[0]], integer=True)
    return {
        "q": f"Determine the constant difference of the linear pattern: ${seq}; \\ldots$",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Subtract consecutive terms: $T_2 - T_1 = {t[1]} - {f'({t[0]})' if t[0] < 0 else t[0]} = {d}$.",
            f"Check $T_3 - T_2 = {t[2]} - {f'({t[1]})' if t[1] < 0 else t[1]} = {d}$, confirming $d = {d}$.",
            answer=ans,
        ),
    }


@bank.archetype("easy", "Evaluate T_k from Given General Term", RP)
def e_eval_from_tn(rng):
    d = nonzero(rng, -6, 9)
    c = nonzero(rng, -12, 15)
    k = rng.randint(8, 25)
    val = d * k + c
    expr = fmt_linear(d, c, var="n")
    ans = str(val)
    wrongs = numeric_wrongs(val, lambda v: str(int(round(v))), extra=[d * (k - 1) + c, d * (k + 1) + c, d * k - c, -d * k + c, c * k + d], integer=True)
    return {
        "q": f"The general term of a number pattern is $T_n = {expr}$. Calculate the value of $T_{{{k}}}$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Substitute $n = {k}$ into $T_n = {expr}$.",
            f"Evaluate: $T_{{{k}}} = {d}({k}) {'+' if c >= 0 else '-'} {abs(c)} = {val}$.",
            answer=ans,
        ),
    }


@bank.archetype("easy", "General Term T_n (Positive Difference)", RP)
def e_general_term_pos(rng):
    d = rng.randint(2, 9)
    c = rng.randint(-10, 12)
    t = [d * n + c for n in range(1, 5)]
    seq = ", ".join(str(v) for v in t)
    expr = fmt_linear(d, c, var="n")
    ans = m(f"T_n = {expr}")
    wrongs = [
        m(f"T_n = {fmt_linear(d, -c, var='n')}") if c != 0 else m(f"T_n = {fmt_linear(d, 1, var='n')}"),
        m(f"T_n = {fmt_linear(d, t[0], var='n')}"),
        m(f"T_n = {fmt_linear(d + 1, c, var='n')}"),
        m(f"T_n = {fmt_linear(max(1, d - 1), c, var='n')}"),
        m(f"T_n = {fmt_linear(d, c + d, var='n')}"),
        m(f"T_n = {fmt_linear(c if c != 0 else 2, d, var='n')}"),
        m(f"T_n = {fmt_linear(d, c - 1, var='n')}"),
    ]
    return {
        "q": f"Determine the general term $T_n$ of the linear number pattern: ${seq}; \\ldots$",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"The constant difference is $d = {t[1]} - {f'({t[0]})' if t[0] < 0 else t[0]} = {d}$, so $T_n = {d}n + c$.",
            f"Using $T_1 = {t[0]}$: ${d}(1) + c = {t[0]} \\implies c = {c}$, giving $T_n = {expr}$.",
            answer=ans,
        ),
    }


# ===========================================================================
# MEDIUM (500) — Routine & Complex Procedures
# ===========================================================================

@bank.archetype("medium", "General Term T_n (Decreasing Linear Pattern)", RP)
def m_general_term_neg(rng):
    d = -rng.randint(2, 9)
    c = rng.randint(5, 45)
    t = [d * n + c for n in range(1, 5)]
    seq = ", ".join(str(v) for v in t)
    expr = fmt_linear(d, c, var="n")
    ans = m(f"T_n = {expr}")
    wrongs = [
        m(f"T_n = {fmt_linear(-d, c, var='n')}"),
        m(f"T_n = {fmt_linear(d, t[0], var='n')}"),
        m(f"T_n = {fmt_linear(d, -c, var='n')}"),
        m(f"T_n = {fmt_linear(d - 1, c, var='n')}"),
        m(f"T_n = {fmt_linear(d + 1, c, var='n')}"),
        m(f"T_n = {fmt_linear(d, c + abs(d), var='n')}"),
        m(f"T_n = {fmt_linear(d, c - abs(d), var='n')}"),
    ]
    return {
        "q": f"Find the $n$-th term $T_n$ of the decreasing linear pattern: ${seq}; \\ldots$",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Find the constant difference: $d = {t[1]} - {par(t[0])} = {d}$.",
            f"Substitute $T_1 = {t[0]}$ into $T_n = {fmt_coeff(d, 'n', first=True)} + c$: ${d}(1) + c = {t[0]} \\implies c = {c}$, so $T_n = {expr}$.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "Find Term Position n Given Value", RP)
def m_find_position_n(rng):
    d = nonzero(rng, -7, 9)
    c = rng.randint(-10, 20)
    n_ans = rng.randint(12, 45)
    val = d * n_ans + c
    t = [d * i + c for i in range(1, 5)]
    seq = ", ".join(str(v) for v in t)
    ans = m(f"n = {n_ans}")
    wrongs = [m(f"n = {v}") for v in [n_ans + 1, n_ans - 1, n_ans + 2, n_ans - 2, n_ans + 5, n_ans * 2, n_ans + 3] if v > 0 and v != n_ans]
    return {
        "q": f"Which term of the linear pattern ${seq}; \\ldots$ has a value of ${val}$?",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Determine $T_n = {fmt_linear(d, c, var='n')}$ using $d = {d}$ and $T_1 = {t[0]}$.",
            f"Set $T_n = {val}$: ${fmt_linear(d, c, var='n')} = {val} \\implies {fmt_coeff(d, 'n', first=True)} = {val - c}$.",
            f"Divide by ${d}$ to get $n = {n_ans}$.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "Find Large Term T_k from Pattern", RP)
def m_find_tk_from_seq(rng):
    d = nonzero(rng, -8, 11)
    c = rng.randint(-12, 25)
    k = rng.randint(20, 60)
    val = d * k + c
    t = [d * i + c for i in range(1, 5)]
    seq = ", ".join(str(v) for v in t)
    ans = str(val)
    wrongs = numeric_wrongs(val, lambda v: str(int(round(v))), extra=[val + d, val - d, val + abs(d) * 2, -d * k + c, d * k - c], integer=True)
    return {
        "q": f"Consider the linear number pattern: ${seq}; \\ldots$ Calculate the value of the {f'{k}th' if 11 <= k % 100 <= 13 else f'{k}' + {1: 'st', 2: 'nd', 3: 'rd'}.get(k % 10, 'th')} term ($T_{{{k}}}$).",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Find the general term: $d = {d}$ and $c = {t[0]} - {f'({d})' if d < 0 else d} = {c}$, so $T_n = {fmt_linear(d, c, var='n')}$.",
            f"Substitute $n = {k}$: $T_{{{k}}} = {d}({k}) {'+' if c >= 0 else '-'} {abs(c)} = {val}$.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "Visual Matchstick / Tile Linear Pattern", CP)
def m_visual_matchsticks(rng):
    # Stage 1 has a+d, grows by d per stage
    d = rng.randint(3, 7)
    base = rng.randint(1, 4)
    t1 = base + d
    t2 = base + 2 * d
    t3 = base + 3 * d
    k = rng.randint(10, 28)
    ans_val = base + k * d
    ans = f"{ans_val} matchsticks"
    wrongs = [f"{v} matchsticks" for v in [ans_val + d, ans_val - d, ans_val + 1, ans_val - 1, k * t1, ans_val + base, ans_val + 2 * d] if v > 0 and v != ans_val]
    return {
        "q": (
            f"A learner builds a linear pattern with matchsticks: Diagram 1 uses ${t1}$ matchsticks, "
            f"Diagram 2 uses ${t2}$ matchsticks, and Diagram 3 uses ${t3}$ matchsticks. "
            f"How many matchsticks are needed for Diagram ${k}$?"
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"The pattern has constant difference $d = {t2} - {t1} = {d}$, so $T_n = {d}n + {base}$.",
            f"Substitute $n = {k}$: $T_{{{k}}} = {d}({k}) + {base} = {ans_val}$ matchsticks.",
            answer=ans,
        ),
    }


# ===========================================================================
# HARD (200) — Complex Procedures & Problem-Solving
# ===========================================================================

@bank.archetype("hard", "Solve for Unknown x in 3 Consecutive Linear Terms", CP)
def h_unknown_x_three_terms(rng):
    x_ans = nonzero(rng, -6, 8)
    d = nonzero(rng, 2, 8)
    a1, b1 = rng.randint(1, 3), nonzero(rng, -5, 5)
    a2, b2 = rng.randint(2, 5), nonzero(rng, -6, 6)
    a3, b3 = rng.randint(3, 6), nonzero(rng, -6, 6)
    if (a2 - a1) == (a3 - a2):
        return None
    # Force T1, T2, T3 at x_ans to have difference d
    v1 = a1 * x_ans + b1
    v2 = v1 + d
    v3 = v2 + d
    b2 = v2 - a2 * x_ans
    b3 = v3 - a3 * x_ans
    t1 = fmt_linear(a1, b1)
    t2 = fmt_linear(a2, b2)
    t3 = fmt_linear(a3, b3)
    ans = m(f"x = {x_ans}")
    wrongs = [m(f"x = {v}") for v in [x_ans + 1, x_ans - 1, -x_ans, x_ans + 2, x_ans - 2, x_ans + 3, x_ans - 3] if v != x_ans]
    return {
        "q": f"The first three terms of a linear number pattern are ${t1}$; ${t2}$; ${t3}$. Solve for $x$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Use the constant first difference property $T_2 - T_1 = T_3 - T_2$: $({t2}) - ({t1}) = ({t3}) - ({t2})$.",
            f"Simplify both sides: ${fmt_linear(a2 - a1, b2 - b1)} = {fmt_linear(a3 - a2, b3 - b2)}$.",
            f"Solve the linear equation to get $x = {x_ans}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "First Negative or Threshold Term Inequality", PS)
def h_threshold_term(rng):
    d = -rng.randint(3, 8)
    n_target = rng.randint(15, 45)
    c = -d * n_target + rng.randint(1, abs(d) - 1)
    # T_n = d*n + c < 0 when n > -c/d = n_target - rem/abs(d) -> first negative is n_target
    t = [d * i + c for i in range(1, 5)]
    seq = ", ".join(str(v) for v in t)
    ans = m(f"T_{{{n_target}}} = {d * n_target + c}")
    wrongs = [
        m(f"T_{{{n_target - 1}}} = {d * (n_target - 1) + c}"),
        m(f"T_{{{n_target + 1}}} = {d * (n_target + 1) + c}"),
        m(f"T_{{{n_target + 2}}} = {d * (n_target + 2) + c}"),
        m(f"T_{{{n_target - 2}}} = {d * (n_target - 2) + c}"),
        m(f"T_{{{n_target}}} = {abs(d * n_target + c)}"),
        m(f"T_{{{n_target + 3}}} = {d * (n_target + 3) + c}"),
    ]
    return {
        "q": f"Consider the linear pattern ${seq}; \\ldots$ Which term is the first negative term, and what is its value?",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Find $T_n = {fmt_linear(d, c, var='n')}$ and set $T_n < 0$: ${fmt_linear(d, c, var='n')} < 0$.",
            f"Solve for $n$: $n > \\frac{{{c}}}{{{abs(d)}}}$, so the smallest integer is $n = {n_target}$.",
            f"Substitute $n = {n_target}$: $T_{{{n_target}}} = {d * n_target + c}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Find Pattern Given Two Non-Consecutive Terms", CP)
def h_two_terms_find_tn(rng):
    d = nonzero(rng, -6, 8)
    c = rng.randint(-10, 20)
    p = rng.randint(3, 7)
    q = rng.randint(p + 3, p + 8)
    tp = d * p + c
    tq = d * q + c
    k = rng.randint(15, 35)
    tk = d * k + c
    ans = str(tk)
    wrongs = numeric_wrongs(tk, lambda v: str(int(round(v))), extra=[tk + d, tk - d, tk + abs(d) * 2, -d * k + c, d * k - c], integer=True)
    return {
        "q": f"In a linear number pattern, $T_{{{p}}} = {tp}$ and $T_{{{q}}} = {tq}$. Calculate the value of $T_{{{k}}}$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Find the constant difference: $d = \\frac{{T_{{{q}}} - T_{{{p}}}}}{{{q} - {p}}} = \\frac{{{tq} - {f'({tp})' if tp < 0 else tp}}}{{{q - p}}} = {d}$.",
            f"Find $c$: ${tp} = {d}({p}) + c \\implies c = {c}$, so $T_n = {fmt_linear(d, c, var='n')}$.",
            f"Evaluate $T_{{{k}}} = {d}({k}) {'+' if c >= 0 else '-'} {abs(c)} = {tk}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Contextual Savings / Seating Linear Model", PS)
def h_contextual_seating(rng):
    d = rng.randint(4, 10)
    row1 = rng.randint(12, 26)
    c = row1 - d
    n_row = rng.randint(14, 30)
    target = d * n_row + c
    ans = f"Row {n_row}"
    wrongs = [f"Row {v}" for v in [n_row + 1, n_row - 1, n_row + 2, n_row - 2, n_row + 3, n_row + 4, n_row - 3] if v > 0 and v != n_row]
    return {
        "q": (
            f"A school hall has ${row1}$ seats in Row 1, ${row1 + d}$ seats in Row 2, and ${row1 + 2 * d}$ seats in Row 3, "
            f"continuing in a linear pattern. Which row has exactly ${target}$ seats?"
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"The constant difference is $d = {d}$ and $c = {row1} - {d} = {c}$, so $T_n = {fmt_linear(d, c, var='n')}$.",
            f"Set ${fmt_linear(d, c, var='n')} = {target} \\implies {d}n = {target - c} \\implies n = {n_row}$.",
            answer=ans,
        ),
    }


if __name__ == "__main__":
    bank.save()
