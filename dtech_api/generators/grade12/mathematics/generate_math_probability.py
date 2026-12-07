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


def _prob_distractors(val: float, decimals: int = 2) -> tuple:
    c_str = f"{round(val, decimals):.{decimals}f}"
    cands = [
        f"{round(1.0 - val, decimals):.{decimals}f}" if 0 < 1.0 - val < 1 else "0.50",
        f"{round(min(0.99, val + 0.08), decimals):.{decimals}f}",
        f"{round(max(0.01, val - 0.08), decimals):.{decimals}f}",
        f"{round(min(0.99, val + 0.15), decimals):.{decimals}f}",
        f"{round(max(0.01, val - 0.15), decimals):.{decimals}f}",
        f"{round(min(0.99, val * 1.5), decimals):.{decimals}f}",
        f"{round(max(0.01, val * 0.5), decimals):.{decimals}f}",
    ]
    return c_str, unique_distractors(c_str, cands)


def generate_math_probability():
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen_texts = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen_texts, counts, targets, "Probability & Counting Principles", "Paper 1")
    rng = random.Random(random.getrandbits(64))

    # ---------------- EASY ----------------
    def easy_complement(r):
        ev = r.choice(["A", "B", "E", "rain today", "passing the test", "on-time arrival"])
        p = round(r.randint(105, 895) / 1000.0, 3)
        ans, wrongs = _prob_distractors(1.0 - p, 3)
        return add_q(
            "easy", "Complementary Events",
            f"If $P(\\text{{{ev}}}) = {p:.3f}$, determine $P(\\text{{not {ev}}})$.",
            ans, wrongs,
            f"$P(\\text{{not {ev}}}) = 1 - {p:.3f} = {ans}$.",
            "Knowledge",
        )

    def easy_mutually_exclusive(r):
        pa = round(r.randint(105, 485) / 1000.0, 3)
        pb = round(r.randint(105, 485) / 1000.0, 3)
        if pa + pb >= 0.99:
            return False
        ans, wrongs = _prob_distractors(pa + pb, 3)
        return add_q(
            "easy", "Mutually Exclusive Events",
            f"Events $A$ and $B$ are mutually exclusive. If $P(A) = {pa:.3f}$ and $P(B) = {pb:.3f}$, calculate $P(A \\text{{ or }} B)$.",
            ans, wrongs,
            f"For mutually exclusive events, $P(A \\cap B) = 0$, so $P(A \\cup B) = {pa:.3f} + {pb:.3f} = {ans}$.",
            "Knowledge",
        )

    def easy_independent(r):
        pa = round(r.randint(12, 88) / 100.0, 2)
        pb = round(r.randint(12, 88) / 100.0, 2)
        p_both = round(pa * pb, 4)
        ans = f"{p_both:.4f}"
        cands = [
            f"{pa + pb - p_both:.4f}",
            f"{min(0.9999, pa + pb):.4f}",
            f"{abs(pa - pb):.4f}",
            f"{min(0.9999, p_both + 0.1):.4f}",
            f"{max(0.0001, p_both - 0.05):.4f}",
        ]
        return add_q(
            "easy", "Independent Events",
            f"Events $A$ and $B$ are independent with $P(A) = {pa:.2f}$ and $P(B) = {pb:.2f}$. Calculate $P(A \\text{{ and }} B)$ (to FOUR decimal places).",
            ans, unique_distractors(ans, cands),
            f"For independent events, $P(A \\cap B) = {pa:.2f} \\times {pb:.2f} = {ans}$.",
            "Knowledge",
        )

    def easy_counting_arrangements(r):
        if r.random() < 0.5:
            n = r.randint(4, 9)
            k = r.randint(3, min(n, 6))
            ans_v = math.perm(n, k)
            ans, wrongs = numeric_distractors(ans_v, decimals=0, allow_negative=False)
            return add_q(
                "easy", "Counting Principle",
                f"From ${n}$ distinct learners, how many ways can ${k}$ learners be seated in ${k}$ front-row chairs?",
                ans, wrongs,
                f"$P({n}; {k}) = \\frac{{{n}!}}{{({n}-{k})!}} = {ans_v}$.",
                "Knowledge",
            )
        n_shirts = r.randint(4, 15)
        n_pants = r.randint(3, 12)
        n_shoes = r.randint(2, 9)
        ans_v = n_shirts * n_pants * n_shoes
        ans, wrongs = numeric_distractors(ans_v, decimals=0, allow_negative=False)
        return add_q(
            "easy", "Counting Principle",
            f"A learner has ${n_shirts}$ shirts, ${n_pants}$ pairs of trousers, and ${n_shoes}$ pairs of shoes. How many different outfits are possible?",
            ans, wrongs,
            f"By the Fundamental Counting Principle, ${n_shirts} \\times {n_pants} \\times {n_shoes} = {ans_v}$ outfits.",
            "Knowledge",
        )

    # ---------------- MEDIUM ----------------
    def med_addition_rule(r):
        pa = r.randint(30, 65) / 100.0
        pb = r.randint(25, 60) / 100.0
        p_int = r.randint(10, int(min(pa, pb) * 100) - 5) / 100.0
        if p_int <= 0 or pa + pb - p_int > 1.0:
            return False
        if r.random() < 0.5:
            p_union = pa + pb - p_int
            ans, wrongs = _prob_distractors(p_union, 2)
            return add_q(
                "medium", "Addition Rule",
                f"Given $P(A) = {pa:.2f}$, $P(B) = {pb:.2f}$, and $P(A \\cap B) = {p_int:.2f}$, calculate $P(A \\cup B)$.",
                ans, wrongs,
                f"$P(A \\cup B) = P(A) + P(B) - P(A \\cap B) = {pa:.2f} + {pb:.2f} - {p_int:.2f} = {ans}$.",
                "Routine Procedures",
            )
        # Solve for P(A and B) given union
        p_union = round(pa + pb - p_int, 2)
        ans, wrongs = _prob_distractors(p_int, 2)
        return add_q(
            "medium", "Addition Rule",
            f"If $P(A) = {pa:.2f}$, $P(B) = {pb:.2f}$, and $P(A \\cup B) = {p_union:.2f}$, calculate $P(A \\cap B)$.",
            ans, wrongs,
            f"$P(A \\cap B) = P(A) + P(B) - P(A \\cup B) = {pa:.2f} + {pb:.2f} - {p_union:.2f} = {ans}$.",
            "Routine Procedures",
        )

    def med_venn_diagram_solve(r):
        only_a = round(r.randint(15, 35) / 100.0, 2)
        both = round(r.randint(8, 22) / 100.0, 2)
        only_b = round(r.randint(15, 35) / 100.0, 2)
        neither = round(1.0 - (only_a + both + only_b), 2)
        if neither <= 0.04:
            return False
        if r.random() < 0.5:
            # Ask for x (both)
            ans, wrongs = _prob_distractors(both, 2)
            return add_q(
                "medium", "Venn Diagrams",
                f"In the Venn diagram of sample space $S$, the region probabilities are $A \\text{{ only}} = {only_a:.2f}$, $A \\cap B = x$, $B \\text{{ only}} = {only_b:.2f}$, and neither $= {neither:.2f}$. Determine $x$.",
                ans, wrongs,
                f"Total probability $= 1 \\implies {only_a:.2f} + x + {only_b:.2f} + {neither:.2f} = 1 \\implies x = {ans}$.",
                "Routine Procedures",
                diagram={"type": "venn_diagram", "config": {"label_a": "A", "label_b": "B", "only_a": f"{only_a:.2f}", "both": "x", "only_b": f"{only_b:.2f}", "neither": f"{neither:.2f}", "title": "Sample Space S (Sum = 1)"}},
            )
        # Integer counts Venn diagram asking for P(A or B) or P(A only)
        n_a = r.randint(12, 30)
        n_both = r.randint(4, 10)
        n_b = r.randint(12, 30)
        n_neither = r.randint(3, 15)
        total = n_a + n_both + n_b + n_neither
        p_not_b = (n_a + n_neither) / total
        ans, wrongs = _prob_distractors(p_not_b, 2)
        return add_q(
            "medium", "Venn Diagrams",
            f"A survey of ${total}$ learners is represented in the Venn diagram, with $n(A\\text{{ only}}) = {n_a}$, $n(A \\cap B) = {n_both}$, $n(B\\text{{ only}}) = {n_b}$, and $n(\\text{{neither}}) = {n_neither}$. Calculate $P(\\text{{not }} B)$ correct to TWO decimal places.",
            ans, wrongs,
            f"Learners not in $B$ equal $n(A\\text{{ only}}) + n(\\text{{neither}}) = {n_a + n_neither}$, so $P(\\text{{not }} B) = \\frac{{{n_a + n_neither}}}{{{total}}} = {ans}$.",
            "Routine Procedures",
            diagram={"type": "venn_diagram", "config": {"label_a": "A", "label_b": "B", "only_a": str(n_a), "both": str(n_both), "only_b": str(n_b), "neither": str(n_neither), "title": f"Survey of {total} Learners"}},
        )

    def med_contingency_table(r):
        # Clean 2x2 independent or dependent table -> ask P(Event) or independence test
        c1 = r.randint(20, 60)
        c2 = r.randint(20, 60)
        r1_share = r.choice([0.4, 0.5, 0.6])
        a11 = int(round(c1 * r1_share))
        a21 = c1 - a11
        make_indep = r.random() < 0.5
        if make_indep:
            a12 = int(round(c2 * r1_share))
            a22 = c2 - a12
        else:
            a12 = int(round(c2 * (0.25 if r1_share >= 0.5 else 0.75)))
            a22 = c2 - a12
        row1 = a11 + a12
        row2 = a21 + a22
        total = row1 + row2
        p_int = a11 / total
        p_prod = (row1 / total) * (c1 / total)
        if not make_indep and abs(p_int - p_prod) < 0.03:
            return False
        if r.random() < 0.5:
            ans = "Independent" if make_indep else "Not independent"
            wrongs = unique_distractors(
                ans,
                [
                    "Not independent" if make_indep else "Independent",
                    "Mutually exclusive",
                    "Complementary",
                    "Conditionally certain",
                    "Exhaustive only",
                    "Cannot be determined",
                ],
            )
            return add_q(
                "medium", "Contingency Tables",
                f"A 2-way table records ${total}$ learners by Gender (Male/Female) and Sport (Yes/No): Male-Yes $= {a11}$, Male-No $= {a12}$, Female-Yes $= {a21}$, Female-No $= {a22}$. Are 'Male' and 'Plays Sport' independent events?",
                ans, wrongs,
                f"$P(\\text{{Male and Sport}}) = \\frac{{{a11}}}{{{total}}} = {p_int:.4f}$, while $P(\\text{{Male}}) \\times P(\\text{{Sport}}) = \\frac{{{row1}}}{{{total}}} \\times \\frac{{{c1}}}{{{total}}} = {p_prod:.4f}$, so they are {ans.lower()}.",
                "Complex Procedures",
            )
        # Conditional probability P(Yes | Male) = a11 / row1
        p_cond = a11 / row1
        ans, wrongs = _prob_distractors(p_cond, 2)
        return add_q(
            "medium", "Contingency Tables",
            f"In a survey of ${total}$ learners: Male-Pass $= {a11}$, Male-Fail $= {a12}$, Female-Pass $= {a21}$, Female-Fail $= {a22}$. If a randomly chosen learner is Male, what is the probability (to 2 decimal places) that he passed?",
            ans, wrongs,
            f"Out of ${row1}$ male learners, ${a11}$ passed: $P(\\text{{Pass}} \\mid \\text{{Male}}) = \\frac{{{a11}}}{{{row1}}} = {ans}$.",
            "Routine Procedures",
        )

    def med_tree_without_replacement(r):
        red = r.randint(3, 8)
        blue = r.randint(3, 8)
        tot = red + blue
        mode = r.choice(["same", "diff"])
        if mode == "same":
            prob = (red * (red - 1) + blue * (blue - 1)) / (tot * (tot - 1))
            desc = "both marbles are the SAME colour"
            ex = f"$P(\\text{{RR}}) + P(\\text{{BB}}) = \\frac{{{red}}}{{{tot}}}\\cdot\\frac{{{red-1}}}{{{tot-1}}} + \\frac{{{blue}}}{{{tot}}}\\cdot\\frac{{{blue-1}}}{{{tot-1}}} = {prob:.2f}$."
        else:
            prob = (2 * red * blue) / (tot * (tot - 1))
            desc = "the two marbles are of DIFFERENT colours"
            ex = f"$P(\\text{{RB}}) + P(\\text{{BR}}) = 2 \\times \\frac{{{red}}}{{{tot}}} \\times \\frac{{{blue}}}{{{tot-1}}} = {prob:.2f}$."
        ans, wrongs = _prob_distractors(prob, 2)
        return add_q(
            "medium", "Tree Diagrams",
            f"A bag contains ${red}$ red and ${blue}$ blue marbles. Two marbles are drawn successively WITHOUT replacement. Calculate the probability (to 2 decimal places) that {desc}.",
            ans, wrongs, ex, "Routine Procedures",
        )

    def med_pin_code_counting(r):
        n_dig = r.choice([3, 4])
        n_let = r.choice([1, 2])
        rep = r.choice([True, False])
        if rep:
            ways = (26 ** n_let) * (10 ** n_dig)
            rep_txt = "repetition is allowed"
            ways_s = f"{ways:,}".replace(",", r"\,")
            ex = f"$26^{{{n_let}}} \\times 10^{{{n_dig}}} = {ways_s}$."
        else:
            let_ways = 26 * (25 if n_let == 2 else 1)
            dig_ways = math.perm(10, n_dig)
            ways = let_ways * dig_ways
            rep_txt = "no letter or digit may be repeated"
            ways_s = f"{ways:,}".replace(",", r"\,")
            ex = f"${let_ways} \\times {dig_ways} = {ways_s}$."
        ans, wrongs = numeric_distractors(ways, decimals=0, allow_negative=False)
        return add_q(
            "medium", "Counting Principle",
            f"A security code consists of ${n_let}$ uppercase English letter(s) followed by ${n_dig}$ digits ($0$–$9$). How many distinct codes can be created if {rep_txt}?",
            ans, wrongs, ex, "Routine Procedures",
        )

    # ---------------- HARD ----------------
    def hard_word_permutations_repeated(r):
        letters = r.sample(["A", "B", "E", "L", "M", "N", "R", "S", "T", "X"], 4)
        counts_l = [r.choice([2, 3]), r.choice([2, 3]), 1, r.choice([1, 2])]
        n = sum(counts_l)
        if n > 9:
            return False
        den = 1
        for c in counts_l:
            den *= math.factorial(c)
        total_arr = math.factorial(n) // den
        desc_parts = [f"${c}$ copies of '{ch}'" if c > 1 else f"$1$ copy of '{ch}'" for ch, c in zip(letters, counts_l)]
        mode = r.choice(["total", "prob_same_ends"])
        if mode == "total":
            ans = str(total_arr)
            cands = [
                str(math.factorial(n)),
                str(total_arr * 2),
                str(max(1, total_arr // 2)),
                str(total_arr + 60),
                str(max(1, total_arr - 60)),
            ]
            return add_q(
                "hard", "Counting Principle",
                f"A ${n}$-letter code is formed using {', '.join(desc_parts)}. How many distinct arrangements are possible?",
                ans, unique_distractors(ans, cands),
                f"$\\frac{{{n}!}}{{{' \\times '.join(str(c) + '!' for c in counts_l if c > 1)}}} = {total_arr}$.",
                "Complex Procedures",
            )
        v = counts_l[0]
        ch = letters[0]
        prob = (v * (v - 1)) / (n * (n - 1))
        ans = f"{prob:.3f}"
        cands = [
            f"{(v / n):.3f}",
            f"{((v / n) ** 2):.3f}",
            f"{(1.0 / n):.3f}",
            f"{min(0.999, prob + 0.06):.3f}",
            f"{max(0.001, prob - 0.03):.3f}",
        ]
        return add_q(
            "hard", "Probability with Counting Principle",
            f"All ${n}$ tiles ({', '.join(desc_parts)}) are arranged randomly in a row. Calculate the probability (to THREE decimal places) that the row starts AND ends with letter '{ch}'.",
            ans, unique_distractors(ans, cands),
            f"$P = \\frac{{{v}}}{{{n}}} \\times \\frac{{{v - 1}}}{{{n - 1}}} = {ans}$.",
            "Problem Solving",
        )

    def hard_seating_together_or_not(r):
        n_boys = r.randint(2, 8)
        n_girls = r.randint(2, 6)
        tot = n_boys + n_girls
        grp1, grp2 = r.choice([("boys", "girls"), ("teachers", "learners"), ("seniors", "juniors"), ("violinists", "pianists")])
        together_ways = math.factorial(n_boys + 1) * math.factorial(n_girls)
        prob_together = together_ways / math.factorial(tot)
        if r.random() < 0.5:
            ans = f"{prob_together:.3f}"
            cands = [
                f"{(1.0 - prob_together):.3f}",
                f"{(math.factorial(n_boys + 1) / math.factorial(tot)):.3f}",
                f"{min(0.999, prob_together * 2):.3f}",
                f"{max(0.001, prob_together / 2):.3f}",
                f"{(n_girls / tot):.3f}",
            ]
            return add_q(
                "hard", "Probability with Counting Principle",
                f"${n_boys}$ {grp1} and ${n_girls}$ {grp2} sit at random in a straight row of ${tot}$ seats. Calculate the probability (to THREE decimal places) that ALL ${n_girls}$ {grp2} sit next to each other.",
                ans, unique_distractors(ans, cands),
                f"Treat the ${n_girls}$ {grp2} as 1 block: $\\frac{{({n_boys} + 1)! \\times {n_girls}!}}{{{tot}!}} = {ans}$.",
                "Problem Solving",
            )
        p_not_together = 1.0 - prob_together
        ans = f"{p_not_together:.3f}"
        cands = [
            f"{prob_together:.3f}",
            f"{min(0.999, p_not_together + 0.09):.3f}",
            f"{max(0.001, p_not_together - 0.12):.3f}",
            f"{(n_boys / tot):.3f}",
            f"{max(0.001, 1.0 - n_girls / tot):.3f}",
        ]
        return add_q(
            "hard", "Probability with Counting Principle",
            f"${n_boys}$ {grp1} and ${n_girls}$ {grp2} sit randomly in a row of ${tot}$ seats. Calculate the probability (to THREE decimal places) that the ${n_girls}$ {grp2} do NOT all sit together.",
            ans, unique_distractors(ans, cands),
            f"Complement of all ${n_girls}$ sitting together: $1 - \\frac{{{n_boys + 1}! \\times {n_girls}!}}{{{tot}!}} = {ans}$.",
            "Problem Solving",
        )

    def hard_algebraic_independence_quad(r):
        x1 = r.randint(15, 50) / 100.0
        d = r.randint(5, 25) / 100.0
        y1 = round(x1 + d, 2)
        if y1 >= 0.92:
            return False
        U = round(x1 + y1 - x1 * y1, 4)
        ans = f"{x1:.2f}"
        cands = [
            f"{y1:.2f}",
            f"{round(2.0 - d - x1, 2):.2f}",
            f"{round(U / 2.0, 2):.2f}",
            f"{min(0.95, round(x1 + 0.12, 2)):.2f}",
            f"{max(0.05, round(x1 - 0.08, 2)):.2f}",
        ]
        return add_q(
            "hard", "Independent Events",
            f"Two events $A$ and $B$ are independent with $P(A) = p$, $P(B) = p + {d:.2f}$, and $P(A \\cup B) = {U}$. Determine the value of $p$.",
            ans, unique_distractors(ans, cands),
            f"$p + (p + {d:.2f}) - p(p + {d:.2f}) = {U}$ gives unique valid root $0 \\le p \\le 1$: $p = {x1:.2f}$.",
            "Problem Solving",
        )

    def hard_even_digit_code(r):
        avail = sorted(r.sample([1, 2, 3, 4, 5, 6, 7, 8, 9], r.randint(6, 9)))
        k_len = r.choice([3, 4, 5])
        want_even = r.random() < 0.5
        targets_end = [d for d in avail if (d % 2 == 0) == want_even]
        if not targets_end or len(avail) <= k_len:
            return False
        ways = len(targets_end) * math.perm(len(avail) - 1, k_len - 1)
        parity_w = "EVEN" if want_even else "ODD"
        ans, wrongs = numeric_distractors(ways, decimals=0, allow_negative=False)
        return add_q(
            "hard", "Counting Principle",
            f"How many distinct ${k_len}$-digit {parity_w} numbers can be formed using the digits ${', '.join(map(str, avail))}$ if NO digit may be repeated?",
            ans, wrongs,
            f"Last digit has ${len(targets_end)}$ choices, and the first ${k_len - 1}$ positions fill in $P({len(avail) - 1}; {k_len - 1})$ ways, giving ${ways}$.",
            "Complex Procedures",
        )

    def hard_3stage_tree_prob(r):
        red = r.randint(4, 10)
        blue = r.randint(4, 10)
        tot = red + blue
        # 3 draws without replacement: P(at least 1 red) = 1 - P(all blue)
        p_all_blue = (blue / tot) * ((blue - 1) / (tot - 1)) * ((blue - 2) / (tot - 2))
        prob = 1.0 - p_all_blue
        ans = f"{prob:.3f}"
        cands = [
            f"{p_all_blue:.3f}",
            f"{(1.0 - (blue / tot) ** 3):.3f}",
            f"{((red / tot) ** 3):.3f}",
            f"{min(0.999, prob + 0.05):.3f}",
            f"{max(0.001, prob - 0.07):.3f}",
        ]
        return add_q(
            "hard", "Tree Diagrams",
            f"A container holds ${red}$ red and ${blue}$ blue counters. Three counters are drawn one after the other WITHOUT replacement. Calculate the probability (to THREE decimal places) of drawing AT LEAST ONE red counter.",
            ans, unique_distractors(ans, cands),
            f"$P(\\text{{at least 1 red}}) = 1 - P(\\text{{all 3 blue}}) = 1 - \\frac{{{blue}}}{{{tot}}}\\cdot\\frac{{{blue-1}}}{{{tot-1}}}\\cdot\\frac{{{blue-2}}}{{{tot-2}}} = {ans}$.",
            "Problem Solving",
        )

    def hard_conditional_factory_defect(r):
        w_a = r.randint(35, 75) / 100.0
        w_b = round(1.0 - w_a, 2)
        d_a = r.randint(1, 5) / 100.0
        d_b = r.randint(2, 8) / 100.0
        if abs(d_a - d_b) < 0.01:
            return False
        p_def = w_a * d_a + w_b * d_b
        p_a_given_def = (w_a * d_a) / p_def
        ans = f"{p_a_given_def:.3f}"
        cands = [
            f"{p_def:.3f}",
            f"{(1.0 - p_a_given_def):.3f}",
            f"{w_a:.3f}",
            f"{min(0.999, p_a_given_def + 0.09):.3f}",
            f"{max(0.001, p_a_given_def - 0.09):.3f}",
        ]
        return add_q(
            "hard", "Tree Diagrams",
            f"Machine A produces ${int(round(w_a * 100))}\\%$ of a factory's items (${int(round(d_a * 100))}\\%$ defective) and Machine B produces the remaining ${int(round(w_b * 100))}\\%$ (${int(round(d_b * 100))}\\%$ defective). Given that a randomly selected item is defective, calculate the probability (to THREE decimal places) that it came from Machine A.",
            ans, unique_distractors(ans, cands),
            f"$P(\\text{{Defective}}) = {w_a:.2f}({d_a:.2f}) + {w_b:.2f}({d_b:.2f}) = {p_def:.4f}$. Then $P(A \\mid \\text{{Defective}}) = \\frac{{{w_a * d_a:.4f}}}{{{p_def:.4f}}} = {ans}$.",
            "Problem Solving",
        )

    builders = {
        "easy": [easy_complement, easy_mutually_exclusive, easy_independent, easy_counting_arrangements],
        "medium": [med_addition_rule, med_venn_diagram_solve, med_contingency_table, med_tree_without_replacement, med_pin_code_counting],
        "hard": [hard_word_permutations_repeated, hard_seating_together_or_not, hard_algebraic_independence_quad, hard_even_digit_code, hard_3stage_tree_prob, hard_conditional_factory_defect],
    }
    run_balanced_builders(builders, targets, counts, rng)

    os.makedirs("dataset/grade12/mathematics", exist_ok=True)
    out_file = "dataset/grade12/mathematics/paper1_probability.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    generate_math_probability()
