import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math11_common import Math11BankBuilder


def _prob_wrongs(val):
    cands = [
        round(1 - val, 3),
        round(val * 0.5, 3),
        round(min(0.99, val + 0.12), 3),
        round(max(0.01, val - 0.12), 3),
        round(min(0.99, val + 0.2), 3),
        round(max(0.01, val - 0.2), 3),
        round(min(0.99, val * 1.4), 3),
        round(max(0.01, val * 0.7), 3),
    ]
    return [f"{x:.3f}".rstrip("0").rstrip(".") if "." in f"{x:.3f}" else str(x) for x in cands if abs(x - val) > 1e-4]


def _fmt_p(val):
    s = f"{val:.3f}".rstrip("0").rstrip(".")
    return s if s else "0"


def generate_math11_probability():
    random.seed(11105)
    b = Math11BankBuilder(
        "paper1_math11_probability.json",
        "MATH11_P1_PROB",
        "Probability",
        "paper1",
    )

    # ==========================================================
    # 1. EASY (300): Complement, Mutually Exclusive, Independent Events, Sample Space Rules
    # ==========================================================
    for p_pct in range(10, 90, 2):
        if b.done("easy"):
            break
        p = round(p_pct / 100, 2)
        comp = round(1 - p, 2)
        q = f"If $P(A) = {p}$, what is $P(\\text{{not }} A)$?"
        b.add_q("easy", "Complementary Events", q, _fmt_p(comp), _prob_wrongs(comp), f"$P(A') = 1 - P(A) = 1 - {p} = {comp}$.")

    for pa_pct in range(15, 50, 5):
        for pb_pct in range(15, 50, 5):
            if b.done("easy"):
                break
            pa, pb = pa_pct / 100, pb_pct / 100
            p_or = round(pa + pb, 2)
            if p_or > 1:
                continue
            q = f"Events $A$ and $B$ are mutually exclusive with $P(A) = {pa}$ and $P(B) = {pb}$. Find $P(A \\text{{ or }} B)$."
            b.add_q("easy", "Mutually Exclusive Events", q, _fmt_p(p_or), _prob_wrongs(p_or), f"Mutually exclusive means $P(A \\cap B) = 0$, so $P(A \\cup B) = {pa} + {pb} = {p_or}$.")

    for pa_pct in range(10, 90, 5):
        for pb_pct in range(10, 90, 5):
            if b.done("easy"):
                break
            pa, pb = pa_pct / 100, pb_pct / 100
            p_and = round(pa * pb, 3)
            q = f"Events $A$ and $B$ are independent with $P(A) = {pa}$ and $P(B) = {pb}$. Calculate $P(A \\text{{ and }} B)$."
            b.add_q("easy", "Dependent and Independent Events", q, _fmt_p(p_and), _prob_wrongs(p_and), f"For independent events, $P(A \\cap B) = P(A) \\times P(B) = {pa} \\times {pb} = {_fmt_p(p_and)}$.")

    # ==========================================================
    # 2. MEDIUM (500): Venn Diagrams (2-set & 3-set), Tree Diagrams, Contingency Tables
    # ==========================================================
    # 2a. Inclusion-exclusion (140)
    med_venn = 0
    for pa_pct in range(25, 75, 5):
        for pb_pct in range(25, 75, 5):
            for pab_pct in range(5, min(pa_pct, pb_pct), 5):
                if med_venn >= 140 or b.done("medium"):
                    break
                pa, pb, pab = pa_pct / 100, pb_pct / 100, pab_pct / 100
                p_or = round(pa + pb - pab, 2)
                if p_or > 1:
                    continue
                q = f"Given $P(A) = {pa}$, $P(B) = {pb}$ and $P(A \\text{{ and }} B) = {pab}$, calculate $P(A \\text{{ or }} B)$."
                if b.add_q("medium", "Venn Diagrams", q, _fmt_p(p_or), _prob_wrongs(p_or), f"$P(A \\cup B) = {pa} + {pb} - {pab} = {p_or}$."):
                    med_venn += 1

    # 2b. Venn diagram: find "neither A nor B" or "A only" from learner counts (120)
    med_venn2 = 0
    for n_tot in [60, 80, 100, 120]:
        for only_a in range(10, 30, 5):
            for both in range(5, 20, 5):
                for only_b in range(10, 30, 5):
                    if med_venn2 >= 120 or b.done("medium"):
                        break
                    neither = n_tot - (only_a + both + only_b)
                    if neither <= 2:
                        continue
                    p_neith = round(neither / n_tot, 3)
                    q = (f"In a group of {n_tot} Grade 11 learners, {only_a + both} take Physical Sciences, "
                         f"{only_b + both} take Accounting, and {both} take both subjects. "
                         f"What is the probability that a randomly selected learner takes neither subject (to 3 d.p.)?")
                    if b.add_q("medium", "Venn Diagrams", q, _fmt_p(p_neith), _prob_wrongs(p_neith),
                               f"$n(P \\cup A) = {only_a + both} + {only_b + both} - {both} = {only_a + both + only_b}$. Neither $= {n_tot} - {only_a + both + only_b} = {neither}$, so $P = \\frac{{{neither}}}{{{n_tot}}} = {_fmt_p(p_neith)}$."):
                        med_venn2 += 1

    # 2c. Tree diagrams without replacement (120)
    med_tree = 0
    for r in range(3, 10):
        for bl in range(3, 10):
            if med_tree >= 120 or b.done("medium"):
                break
            tot = r + bl
            p_rr = round((r / tot) * ((r - 1) / (tot - 1)), 3)
            q = f"A bag contains {r} red marbles and {bl} blue marbles. Two marbles are drawn one after the other without replacement. Calculate the probability that both are red (to 3 d.p.)."
            if b.add_q("medium", "Tree Diagrams", q, _fmt_p(p_rr), _prob_wrongs(p_rr), f"$P(R, R) = \\frac{{{r}}}{{{tot}}} \\times \\frac{{{r-1}}}{{{tot-1}}} = {_fmt_p(p_rr)}$."):
                med_tree += 1

    # 2d. Contingency tables (remaining medium)
    for m_pass in range(15, 40, 3):
        for m_fail in range(5, 25, 3):
            for f_pass in range(15, 40, 3):
                for f_fail in range(5, 25, 3):
                    if b.done("medium"):
                        break
                    total = m_pass + m_fail + f_pass + f_fail
                    p_val = round(f_pass / total, 3)
                    q = (f"In a survey of {total} learners: {m_pass} boys passed, {m_fail} boys failed, "
                         f"{f_pass} girls passed, and {f_fail} girls failed. If a learner is chosen at random, "
                         f"what is the probability of selecting a girl who passed (to 3 d.p.)?")
                    b.add_q("medium", "Contingency Tables", q, _fmt_p(p_val), _prob_wrongs(p_val), f"$P(\\text{{Girl and Passed}}) = \\frac{{{f_pass}}}{{{total}}} = {_fmt_p(p_val)}$.")

    # ==========================================================
    # 3. HARD (200): "At Least One", Different Colours, Testing Independence, 3-Event Tree
    # ==========================================================
    # 3a. At least one defective (70)
    hard_atleast = 0
    for r in range(4, 12):
        for g in range(4, 12):
            if hard_atleast >= 70 or b.done("hard"):
                break
            tot = r + g
            p_none_r = (g / tot) * ((g - 1) / (tot - 1))
            p_at_least_1_r = round(1 - p_none_r, 3)
            q = f"A box holds {r} defective and {g} working bulbs. Two bulbs are selected at random without replacement. Find the probability that at least one bulb is defective (to 3 d.p.)."
            if b.add_q("hard", "Tree Diagrams", q, _fmt_p(p_at_least_1_r), _prob_wrongs(p_at_least_1_r),
                       f"$P(\\text{{at least 1 defective}}) = 1 - P(\\text{{both working}}) = 1 - \\frac{{{g}}}{{{tot}}}\\times\\frac{{{g-1}}}{{{tot-1}}} = {_fmt_p(p_at_least_1_r)}$."):
                hard_atleast += 1

    # 3b. Testing independence from contingency table counts (65)
    hard_ind = 0
    for a in [10, 12, 15, 20]:
        for k1 in [2, 3, 4]:
            for k2 in [2, 3, 4]:
                for delta in [0, 3, 5, 7]:
                    if hard_ind >= 65 or b.done("hard"):
                        break
                    # Matrix: [a, a*k1] / [a*k2 + delta, a*k1*k2] -> independent iff delta == 0!
                    b_val = a * k1
                    c_val = a * k2 + delta
                    d_val = a * k1 * k2
                    tot = a + b_val + c_val + d_val
                    p_m = (a + b_val) / tot
                    p_s = (a + c_val) / tot
                    p_ms = a / tot
                    is_indep = (delta == 0)
                    q = (f"A contingency table of {tot} learners shows: {a} boys play sport, {b_val} boys do not; "
                         f"{c_val} girls play sport, {d_val} girls do not. Are the events 'being a boy' and 'playing sport' statistically independent?")
                    corr = "Yes, because P(Boy and Sport) = P(Boy) × P(Sport)" if is_indep else "No, because P(Boy and Sport) ≠ P(Boy) × P(Sport)"
                    wrongs = [
                        "No, because P(Boy and Sport) ≠ P(Boy) × P(Sport)" if is_indep else "Yes, because P(Boy and Sport) = P(Boy) × P(Sport)",
                        "Yes, because the events are mutually exclusive",
                        "No, because P(Boy) + P(Sport) ≠ 1",
                        "Yes, because P(Boy or Sport) = 1",
                        "No, because the sample size is uneven",
                        "Cannot be determined without a tree diagram",
                    ]
                    if b.add_q("hard", "Contingency Tables and Independence", q, corr, wrongs,
                               f"$P(B) \\times P(S) = {p_m:.3f} \\times {p_s:.3f} = {p_m*p_s:.4f}$ while $P(B \\cap S) = {p_ms:.4f}$ ({'equal -> independent' if is_indep else 'unequal -> dependent'})."):
                        hard_ind += 1

    # 3c. Different colours without replacement (remaining hard)
    for r in range(3, 12):
        for bl in range(3, 12):
            for gr in range(2, 6):
                if b.done("hard"):
                    break
                tot = r + bl + gr
                p_same = ((r * (r - 1)) + (bl * (bl - 1)) + (gr * (gr - 1))) / (tot * (tot - 1))
                p_diff = round(1 - p_same, 3)
                q = f"A jar contains {r} red, {bl} blue and {gr} green counters. Two counters are drawn without replacement. What is the probability they are different colours (to 3 d.p.)?"
                b.add_q("hard", "Dependent and Independent Events", q, _fmt_p(p_diff), _prob_wrongs(p_diff),
                        f"$P(\\text{{different}}) = 1 - P(\\text{{same}}) = 1 - \\frac{{{r*(r-1) + bl*(bl-1) + gr*(gr-1)}}}{{{tot*(tot-1)}}} = {_fmt_p(p_diff)}$.")

    b.save()


if __name__ == "__main__":
    generate_math11_probability()
