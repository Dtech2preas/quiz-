"""Grade 10 Mathematics — Probability (Paper 1, CAPS Term 3).

DBE scope: sample space & theoretical probability, relative frequency vs
expected counts, complementary events P(A') = 1 - P(A), mutually exclusive
and exhaustive events, addition rule P(A or B) = P(A) + P(B) - P(A and B),
and two-circle Venn diagrams (with exact-data venn_diagram SVGs).
EXCLUDED: tree diagrams, independent/dependent multiplication rule,
contingency tables, permutations/factorials.
"""

import os
import sys
from fractions import Fraction

cur_dir = os.path.dirname(os.path.abspath(__file__))
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import (  # noqa: E402
    CP, K, PS, RP, Math10Bank, fmt_coeff, fmt_fixed, fmt_frac, m, memo, numeric_wrongs,
)

bank = Math10Bank(
    "paper1_math10_probability.json",
    "MATH10_P1_PRB",
    "Probability",
    "paper1",
    term=3,
    default_seed=10107,
)


def _prob_wrongs(val: Fraction, extras=()):
    cands = list(extras) + [
        1 - val,
        val + Fraction(1, max(3, val.denominator)),
        max(Fraction(1, 20), val - Fraction(1, max(3, val.denominator))),
        Fraction(val.numerator + 1, val.denominator + 1),
        Fraction(max(1, val.numerator), val.denominator + 2),
        Fraction(val.numerator + 1, val.denominator + 2),
        Fraction(max(1, val.numerator - 1), max(2, val.denominator)),
    ]
    out = []
    for c in cands:
        if 0 < c <= 1 and c != val:
            out.append(m(fmt_frac(c.numerator, c.denominator)))
    return out


# ===========================================================================
# EASY (300) — Knowledge & Routine Procedures
# ===========================================================================

@bank.archetype("easy", "Theoretical Probability (Marbles / Bag)", K)
def e_marbles_prob(rng):
    r = rng.randint(2, 9)
    b = rng.randint(2, 9)
    g = rng.randint(2, 9)
    tot = r + b + g
    color, cnt = rng.choice([("red", r), ("blue", b), ("green", g), ("not red", b + g)])
    p = Fraction(cnt, tot)
    ans = m(fmt_frac(p.numerator, p.denominator))
    wrongs = _prob_wrongs(p, [Fraction(r, tot), Fraction(b, tot), Fraction(g, tot), Fraction(1, cnt)])
    simp_p = fmt_frac(p.numerator, p.denominator)
    prob_eq = (
        f"\\frac{{{cnt}}}{{{tot}}} = {simp_p}"
        if (p.numerator != cnt or p.denominator != tot)
        else simp_p
    )
    return {
        "q": (
            f"A bag contains ${r}$ red, ${b}$ blue, and ${g}$ green marbles. "
            f"One marble is drawn at random. What is the probability that it is {color}?"
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Total number of marbles in the sample space: $n(S) = {r} + {b} + {g} = {tot}$.",
            f"Number of favourable outcomes is ${cnt}$, so $P(\\text{{{color}}}) = {prob_eq}$.",
            answer=ans,
        ),
    }


@bank.archetype("easy", "Complementary Events P(A') = 1 - P(A)", K)
def e_complement(rng):
    den = rng.choice([5, 8, 10, 12, 20, 25])
    num = rng.randint(1, den - 1)
    p = Fraction(num, den)
    comp = 1 - p
    if rng.choice([True, False]):
        ans = m(fmt_frac(comp.numerator, comp.denominator))
        wrongs = _prob_wrongs(comp, [p, Fraction(num, den + 1)])
        return {
            "q": f"If $P(A) = {fmt_frac(p.numerator, p.denominator)}$, determine $P(A')$.",
            "a": ans,
            "wrongs": wrongs,
            "memo": memo(
                "Use the complement rule $P(A') = 1 - P(A)$.",
                f"Subtract: $P(A') = 1 - {fmt_frac(p.numerator, p.denominator)} = {fmt_frac(comp.numerator, comp.denominator)}$.",
                answer=ans,
            ),
        }
    p_dec = round(rng.randint(12, 88) / 100, 2)
    c_dec = round(1 - p_dec, 2)
    ans = fmt_fixed(c_dec, 2)
    wrongs = numeric_wrongs(
        c_dec,
        lambda v: fmt_fixed(v, 2),
        extra=[p_dec, round(c_dec + 0.1, 2), round(max(0.01, c_dec - 0.1), 2), round(max(0.01, p_dec - 0.1), 2)],
        positive_only=True,
        max_val=1.0,
    )
    return {
        "q": f"The probability that it rains in Durban tomorrow is ${p_dec:.2f}$. What is the probability that it does NOT rain?",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            "Use the complement rule $P(\\text{not rain}) = 1 - P(\\text{rain})$.",
            f"Compute $1 - {p_dec:.2f} = {ans}$.",
            answer=ans,
        ),
    }


@bank.archetype("easy", "Relative Frequency & Expected Count", RP)
def e_rel_freq(rng):
    trials = rng.choice([40, 50, 60, 80, 100, 120, 200])
    hits = rng.randint(int(trials * 0.15), int(trials * 0.75))
    if rng.choice([True, False]):
        p = Fraction(hits, trials)
        ans = m(fmt_frac(p.numerator, p.denominator))
        wrongs = _prob_wrongs(p, [Fraction(trials - hits, trials)])
        return {
            "q": f"A biased spinner lands on yellow ${hits}$ times out of ${trials}$ spins. Calculate the relative frequency of landing on yellow.",
            "a": ans,
            "wrongs": wrongs,
            "memo": memo(
                f"Relative frequency is $\\frac{{\\text{{observed frequency}}}}{{\\text{{total trials}}}} = \\frac{{{hits}}}{{{trials}}}$.",
                f"Simplify the fraction to ${fmt_frac(p.numerator, p.denominator)}$.",
                answer=ans,
            ),
        }
    den = rng.choice([4, 5, 6, 8, 10])
    num = rng.randint(1, den - 1)
    n_rep = den * rng.randint(15, 45)
    exp_cnt = (num * n_rep) // den
    ans = str(exp_cnt)
    wrongs = numeric_wrongs(exp_cnt, lambda v: str(int(round(v))), extra=[n_rep - exp_cnt, exp_cnt + 5, max(1, exp_cnt - 5)], positive_only=True, integer=True)
    return {
        "q": f"The probability of winning a lucky draw is {m(fmt_frac(num, den))}. Out of ${n_rep}$ entries, how many winners are expected?",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Expected count $= n \\times P(\\text{{win}}) = {n_rep} \\times {fmt_frac(num, den)}$.",
            f"Evaluate: ${exp_cnt}$ expected winners.",
            answer=ans,
        ),
    }


@bank.archetype("easy", "Mutually Exclusive Events P(A or B)", RP)
def e_mutually_exclusive(rng):
    den = rng.choice([10, 12, 15, 20, 25])
    a = rng.randint(2, den // 2 - 1)
    b = rng.randint(2, den // 2 - 1)
    pa = Fraction(a, den)
    pb = Fraction(b, den)
    p_or = pa + pb
    ans = m(fmt_frac(p_or.numerator, p_or.denominator))
    wrongs = _prob_wrongs(p_or, [pa, pb, abs(pa - pb), 1 - p_or])
    return {
        "q": (
            f"Events $A$ and $B$ are mutually exclusive. If $P(A) = {fmt_frac(pa.numerator, pa.denominator)}$ "
            f"and $P(B) = {fmt_frac(pb.numerator, pb.denominator)}$, find $P(A \\text{{ or }} B)$."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            "For mutually exclusive events, $P(A \\cap B) = 0$, so $P(A \\cup B) = P(A) + P(B)$.",
            f"Add: ${fmt_frac(pa.numerator, pa.denominator)} + {fmt_frac(pb.numerator, pb.denominator)} = {fmt_frac(p_or.numerator, p_or.denominator)}$.",
            answer=ans,
        ),
    }


# ===========================================================================
# MEDIUM (500) — Routine & Complex Procedures
# ===========================================================================

@bank.archetype("medium", "Addition Rule P(A or B) = P(A) + P(B) - P(A and B)", RP)
def m_addition_rule(rng):
    # Use decimals (exact to 2 d.p.) for rich combinations
    pa = round(rng.randint(25, 65) / 100, 2)
    pb = round(rng.randint(25, 60) / 100, 2)
    p_both = round(rng.randint(8, min(int(pa * 100), int(pb * 100)) - 2) / 100, 2)
    p_or = round(pa + pb - p_both, 2)
    if p_or > 0.99 or p_or <= max(pa, pb):
        return None
    if rng.choice([True, False]):
        ans = fmt_fixed(p_or, 2)
        cands = [
            v for v in (
                round(pa + pb, 2),
                round(1 - p_or, 2),
                round(1 - pa, 2),
                round(1 - pb, 2),
                round(abs(pa - pb), 2),
                round(p_or - 0.1, 2),
                round(min(0.99, p_or + 0.1), 2),
            )
            if 0.0 < v <= 1.0
        ]
        wrongs = numeric_wrongs(p_or, lambda v: fmt_fixed(v, 2), extra=cands, positive_only=True, max_val=1.0)
        return {
            "q": f"Given $P(A) = {pa:.2f}$, $P(B) = {pb:.2f}$, and $P(A \\text{{ and }} B) = {p_both:.2f}$, calculate $P(A \\text{{ or }} B)$.",
            "a": ans,
            "wrongs": wrongs,
            "memo": memo(
                "Apply the addition rule: $P(A \\cup B) = P(A) + P(B) - P(A \\cap B)$.",
                f"Substitute: ${pa:.2f} + {pb:.2f} - {p_both:.2f} = {ans}$.",
                answer=ans,
            ),
        }
    ans = fmt_fixed(p_both, 2)
    cands = [
        v for v in (
            round(pa + pb - (1 - p_or), 2),
            round(p_or - pa, 2),
            round(p_or - pb, 2),
            round(p_both + 0.05, 2),
            round(max(0.01, p_both - 0.05), 2),
            round(1 - p_or, 2),
        )
        if 0.0 < v <= 1.0
    ]
    wrongs = numeric_wrongs(p_both, lambda v: fmt_fixed(v, 2), extra=cands, positive_only=True, max_val=1.0)
    return {
        "q": f"Given $P(A) = {pa:.2f}$, $P(B) = {pb:.2f}$, and $P(A \\text{{ or }} B) = {p_or:.2f}$, calculate $P(A \\text{{ and }} B)$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            "Rearrange the addition rule: $P(A \\cap B) = P(A) + P(B) - P(A \\cup B)$.",
            f"Substitute: ${pa:.2f} + {pb:.2f} - {p_or:.2f} = {ans}$.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "Two-Circle Venn Diagram (Counts & Probabilities)", RP, visual=True)
def m_venn_counts(rng):
    only_a = rng.randint(6, 20)
    both = rng.randint(3, 14)
    only_b = rng.randint(6, 20)
    neither = rng.randint(2, 12)
    tot = only_a + both + only_b + neither
    ask = rng.choice(["A_or_B", "neither", "only_A", "not_B"])
    if ask == "A_or_B":
        num = only_a + both + only_b
        desc = "$A$ or $B$"
    elif ask == "neither":
        num = neither
        desc = "neither $A$ nor $B$"
    elif ask == "only_A":
        num = only_a
        desc = "$A$ only"
    else:
        num = only_a + neither
        desc = "not $B$"
    p = Fraction(num, tot)
    ans = m(fmt_frac(p.numerator, p.denominator))
    wrongs = _prob_wrongs(p, [Fraction(only_a + both, tot), Fraction(both, tot), Fraction(only_b + both, tot)])
    return {
        "q": (
            f"In a survey of ${tot}$ Grade 10 learners, ${only_a + both}$ take Geography ($A$), "
            f"${only_b + both}$ take History ($B$), ${both}$ take both subjects, and ${neither}$ take neither. "
            f"If one learner is chosen at random, what is the probability that they take {desc}?"
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Find the Venn regions: only $A = {only_a + both} - {both} = {only_a}$, only $B = {only_b + both} - {both} = {only_b}$, both $= {both}$, neither $= {neither}$.",
            f"Favourable count for {desc} is ${num}$ out of ${tot}$, giving $P = {fmt_frac(p.numerator, p.denominator)}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "venn_diagram",
            "label_a": "A",
            "label_b": "B",
            "only_a": str(only_a),
            "both": str(both),
            "only_b": str(only_b),
            "neither": str(neither),
            "title": f"Survey (n = {tot})",
        },
    }


@bank.archetype("medium", "Playing Cards / Dice Sample Space", RP)
def m_cards_dice(rng):
    kind = rng.choice(["two_dice_sum", "deck_card"])
    if kind == "two_dice_sum":
        target = rng.randint(4, 10)
        ways = sum(1 for i in range(1, 7) for j in range(1, 7) if i + j == target)
        p = Fraction(ways, 36)
        ans = m(fmt_frac(p.numerator, p.denominator))
        wrongs = _prob_wrongs(p, [Fraction(ways + 1, 36), Fraction(max(1, ways - 1), 36), Fraction(1, 6)])
        simp_p = fmt_frac(p.numerator, p.denominator)
        prob_eq = f"\\frac{{{ways}}}{{36}} = {simp_p}" if (p.numerator != ways or p.denominator != 36) else simp_p
        return {
            "q": f"Two fair six-sided dice are rolled simultaneously. What is the probability that the sum of the two numbers is ${target}$?",
            "a": ans,
            "wrongs": wrongs,
            "memo": memo(
                "There are $6 \\times 6 = 36$ equally likely outcomes in the sample space.",
                f"There are ${ways}$ pairs that sum to ${target}$, so $P(\\text{{sum}} = {target}) = {prob_eq}$.",
                answer=ans,
            ),
        }
    desc, cnt = rng.choice([
        ("a heart or a king", 16),
        ("a red face card", 6),
        ("an ace or a black card", 28),
        ("a diamond or a queen", 16),
        ("a club that is not a face card", 10),
    ])
    p = Fraction(cnt, 52)
    ans = m(fmt_frac(p.numerator, p.denominator))
    wrongs = _prob_wrongs(p, [Fraction(cnt + 1, 52), Fraction(cnt - 1, 52), Fraction(1, 4), Fraction(1, 13)])
    return {
        "q": f"One card is drawn at random from a standard $52$-card deck. Find the probability of drawing {desc}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Count the favourable cards out of $52$ (remembering not to double-count any overlap): ${cnt}$ cards.",
            f"Simplify $\\frac{{{cnt}}}{{52}} = {fmt_frac(p.numerator, p.denominator)}$.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "Exhaustive & Complementary Events Synthesis", CP)
def m_exhaustive_events(rng):
    # P(A) = 2x, P(B) = 3x, mutually exclusive & exhaustive -> sum = 1
    k1 = rng.randint(1, 4)
    k2 = rng.randint(2, 5)
    k3 = rng.randint(1, 4)
    tot_k = k1 + k2 + k3
    p_ask = Fraction(k2, tot_k)
    ans = m(fmt_frac(p_ask.numerator, p_ask.denominator))
    wrongs = _prob_wrongs(p_ask, [Fraction(k1, tot_k), Fraction(k3, tot_k), Fraction(1, tot_k)])
    return {
        "q": (
            f"Three mutually exclusive and exhaustive events $A$, $B$, and $C$ satisfy "
            f"$P(A) : P(B) : P(C) = {k1} : {k2} : {k3}$. Determine $P(B)$."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Because the events are mutually exclusive and exhaustive, $P(A) + P(B) + P(C) = 1$.",
            f"Let the probabilities be ${fmt_coeff(k1, 'k', first=True)}$, ${fmt_coeff(k2, 'k', first=True)}$, ${fmt_coeff(k3, 'k', first=True)}$: ${tot_k}k = 1 \\implies k = \\frac{{1}}{{{tot_k}}}$, so $P(B) = {fmt_frac(p_ask.numerator, p_ask.denominator)}$.",
            answer=ans,
        ),
    }


# ===========================================================================
# HARD (200) — Complex Procedures & Problem-Solving
# ===========================================================================

@bank.archetype("hard", "Solve for Unknown x in Venn Diagram (Counts)", CP, visual=True)
def h_venn_unknown_x(rng):
    x_ans = rng.randint(4, 15)
    only_a = rng.randint(6, 18)
    only_b = rng.randint(6, 18)
    neither = rng.randint(2, 10)
    tot = only_a + x_ans + only_b + neither
    p_or = Fraction(only_a + x_ans + only_b, tot)
    ans = m(f"x = {x_ans}")
    wrongs = [m(f"x = {v}") for v in [x_ans + 1, x_ans - 1, x_ans + 2, max(1, x_ans - 2), only_a, neither, x_ans + 3] if v != x_ans]
    return {
        "q": (
            f"In a Venn diagram for a group of ${tot}$ learners, $n(A\\text{{ only}}) = {only_a}$, "
            f"$n(B\\text{{ only}}) = {only_b}$, $n(A \\cap B) = x$, and $n((A \\cup B)') = {neither}$. "
            f"Solve for $x$."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"The sum of all four disjoint regions in the Venn diagram equals the total ${tot}$: ${only_a} + x + {only_b} + {neither} = {tot}$.",
            f"Simplify: ${only_a + only_b + neither} + x = {tot} \\implies x = {x_ans}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "venn_diagram",
            "label_a": "A",
            "label_b": "B",
            "only_a": str(only_a),
            "both": "x",
            "only_b": str(only_b),
            "neither": str(neither),
            "title": f"Total = {tot}",
        },
    }


@bank.archetype("hard", "Solve for Unknown Probability x in Decimal Venn Diagram", CP, visual=True)
def h_venn_prob_x(rng):
    x_val = round(rng.randint(8, 25) / 100, 2)
    only_a = round(rng.randint(15, 35) / 100, 2)
    only_b = round(rng.randint(15, 35) / 100, 2)
    neither = round(1 - (only_a + x_val + only_b), 2)
    if neither < 0.05:
        return None
    ans = fmt_fixed(x_val, 2)
    cands = [
        v for v in (
            round(neither + x_val, 2),
            round(only_a + x_val, 2),
            round(only_b + x_val, 2),
            round(x_val + 0.05, 2),
            round(max(0.01, x_val - 0.05), 2),
            round(1 - only_a - only_b, 2),
        )
        if 0.0 < v <= 1.0
    ]
    wrongs = numeric_wrongs(x_val, lambda v: fmt_fixed(v, 2), extra=cands, positive_only=True, max_val=1.0)
    return {
        "q": (
            f"In a probability Venn diagram, $P(A \\text{{ only}}) = {only_a:.2f}$, $P(B \\text{{ only}}) = {only_b:.2f}$, "
            f"$P(A \\cap B) = x$, and $P(\\text{{neither }} A \\text{{ nor }} B) = {neither:.2f}$. Find $x$."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"All regions in the sample space must sum to $1$: ${only_a:.2f} + x + {only_b:.2f} + {neither:.2f} = 1$.",
            f"Solve for $x$: $x = 1 - {only_a + only_b + neither:.2f} = {ans}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "venn_diagram",
            "label_a": "A",
            "label_b": "B",
            "only_a": f"{only_a:.2f}",
            "both": "x",
            "only_b": f"{only_b:.2f}",
            "neither": f"{neither:.2f}",
            "title": "Sample Space S",
        },
    }


@bank.archetype("hard", "Venn Diagram Overlap via Inclusion-Exclusion", PS)
def h_venn_inclusion_exclusion(rng):
    tot = rng.randint(40, 120)
    neither = rng.randint(4, 15)
    both = rng.randint(5, 22)
    only_a = rng.randint(8, 30)
    only_b = tot - neither - both - only_a
    if only_b < 5:
        return None
    n_a = only_a + both
    n_b = only_b + both
    p = Fraction(both, tot)
    ans = m(fmt_frac(p.numerator, p.denominator))
    wrongs = _prob_wrongs(p, [Fraction(neither, tot), Fraction(only_a, tot), Fraction(only_b, tot)])
    simp_p = fmt_frac(p.numerator, p.denominator)
    prob_eq = f"\\frac{{{both}}}{{{tot}}} = {simp_p}" if (p.numerator != both or p.denominator != tot) else simp_p
    return {
        "q": (
            f"Out of ${tot}$ learners at a high school, ${n_a}$ play netball, ${n_b}$ play hockey, "
            f"and ${neither}$ play neither sport. A learner is selected at random. "
            f"What is the probability that the learner plays BOTH netball and hockey?"
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Number who play at least one sport: ${tot} - {neither} = {tot - neither}$.",
            f"By inclusion-exclusion, $n(N \\cap H) = {n_a} + {n_b} - {tot - neither} = {both}$.",
            f"Therefore $P(N \\cap H) = {prob_eq}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Algebraic Addition Rule Word Problem", PS)
def h_algebraic_addition(rng):
    # P(A) = 2p, P(B) = 3p, P(A and B) = p, P(A or B) = given -> find P(A)
    den = rng.choice([10, 12, 15, 20])
    k = rng.randint(1, den // 5)
    # P(A) = 2k/den, P(B) = 3k/den, P(A and B) = k/den -> P(A or B) = 4k/den
    p_or = Fraction(4 * k, den)
    p_a = Fraction(2 * k, den)
    ans = m(fmt_frac(p_a.numerator, p_a.denominator))
    wrongs = _prob_wrongs(p_a, [Fraction(k, den), Fraction(3 * k, den), p_or, 1 - p_a])
    return {
        "q": (
            f"For two events $A$ and $B$, $P(A) = 2x$, $P(B) = 3x$, $P(A \\cap B) = x$, "
            f"and $P(A \\cup B) = {fmt_frac(p_or.numerator, p_or.denominator)}$. Determine $P(A)$."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Substitute into $P(A \\cup B) = P(A) + P(B) - P(A \\cap B)$: $2x + 3x - x = {fmt_frac(p_or.numerator, p_or.denominator)}$.",
            f"Simplify: $4x = {fmt_frac(p_or.numerator, p_or.denominator)} \\implies x = {fmt_frac(k, den)}$, so $P(A) = 2x = {fmt_frac(p_a.numerator, p_a.denominator)}$.",
            answer=ans,
        ),
    }


if __name__ == "__main__":
    bank.save()
