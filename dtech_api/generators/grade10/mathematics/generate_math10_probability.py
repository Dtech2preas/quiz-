import math
import os
import random
import sys
from fractions import Fraction

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import Math10BankBuilder


def _fmt_frac(num: int, den: int) -> str:
    fr = Fraction(num, den)
    if fr.denominator == 1:
        return str(fr.numerator)
    return f"\\frac{{{fr.numerator}}}{{{fr.denominator}}}"


def generate_math10_probability():
    random.seed(10107)
    b = Math10BankBuilder(
        "paper1_math10_probability.json",
        "MATH10_P1_PROB",
        "Probability",
        "paper1",
    )

    # ==========================================================
    # 1. EASY (300): Theoretical Probability (Marbles/Bags), Complementary Events, Relative Frequency
    # ==========================================================
    # 1a. Bag of coloured marbles / tickets (120)
    easy_bag = 0
    for red in range(2, 9):
        for blue in range(2, 9):
            for green in range(1, 6):
                if easy_bag >= 120 or b.done("easy"):
                    break
                tot = red + blue + green
                fr = Fraction(red, tot)
                q = (
                    f"A bag contains ${red}$ red, ${blue}$ blue, and ${green}$ green marbles. "
                    f"One marble is drawn at random. What is the probability that it is red?"
                )
                corr = f"${_fmt_frac(fr.numerator, fr.denominator)}$"
                wrongs = []
                for cand in [
                    Fraction(blue, tot),
                    Fraction(green, tot),
                    Fraction(red, blue + green),
                    Fraction(tot - red, tot),
                    Fraction(red + 1, tot),
                    Fraction(max(1, red - 1), tot),
                    Fraction(red, tot + 1),
                    Fraction(red, max(red + 1, tot - 1)),
                ]:
                    if cand != fr and 0 < cand <= 1:
                        wrongs.append(f"${_fmt_frac(cand.numerator, cand.denominator)}$")
                if b.add_q("easy", "Theoretical Probability", q, corr, wrongs,
                           f"Total marbles $= {red} + {blue} + {green} = {tot}$, so $P(\\text{{Red}}) = \\frac{{{red}}}{{{tot}}} = {_fmt_frac(fr.numerator, fr.denominator)}$."):
                    easy_bag += 1

    # 1b. Complementary events P(not A) = 1 - P(A) (100)
    easy_comp = 0
    events_ctx = [
        ("rains tomorrow", "does not rain tomorrow"),
        ("a learner passes on the first try", "the learner does not pass on the first try"),
        ("a train arrives on time", "the train does not arrive on time"),
        ("a spinner lands on blue", "the spinner does not land on blue"),
    ]
    for ev_a, ev_not in events_ctx:
        for num in range(1, 10):
            for den in [10, 12, 15, 20, 25]:
                if easy_comp >= 100 or b.done("easy"):
                    break
                if num >= den or math.gcd(num, den) != 1:
                    continue
                comp = Fraction(den - num, den)
                p_a = Fraction(num, den)
                q = f"The probability that {ev_a} is ${_fmt_frac(p_a.numerator, p_a.denominator)}$. Calculate the probability that {ev_not}."
                corr = f"${_fmt_frac(comp.numerator, comp.denominator)}$"
                wrongs = [
                    f"${_fmt_frac(p_a.numerator, p_a.denominator)}$",
                    f"${_fmt_frac(max(1, comp.numerator - 1), comp.denominator)}$",
                    f"${_fmt_frac(min(comp.denominator - 1, comp.numerator + 1), comp.denominator)}$",
                    f"${_fmt_frac(1, den)}$",
                    f"${_fmt_frac(den - 1, den)}$",
                    f"$1$",
                    f"$0$",
                ]
                if b.add_q("easy", "Complementary Events", q, corr, wrongs,
                           f"$P(A') = 1 - P(A) = 1 - {_fmt_frac(p_a.numerator, p_a.denominator)} = {_fmt_frac(comp.numerator, comp.denominator)}$."):
                    easy_comp += 1

    # 1c. Relative frequency from experiment trials (remaining easy -> 300)
    for trials in [40, 50, 60, 80, 100, 120]:
        for hits in range(7, min(trials - 3, 55), 3):
            if b.done("easy"):
                break
            fr = Fraction(hits, trials)
            q = (
                f"In a coin-and-spinner experiment repeated ${trials}$ times, event $E$ occurs ${hits}$ times. "
                f"What is the relative frequency of event $E$?"
            )
            corr = f"${_fmt_frac(fr.numerator, fr.denominator)}$"
            wrongs = [
                f"${_fmt_frac(trials - hits, trials)}$",
                f"${_fmt_frac(hits, trials + 10)}$",
                f"${_fmt_frac(hits + 1, trials)}$",
                f"${_fmt_frac(max(1, hits - 1), trials)}$",
                f"${_fmt_frac(hits, max(hits + 1, trials - hits))}$",
                f"${_fmt_frac(hits + 2, trials)}$",
                f"${_fmt_frac(max(1, hits - 2), trials)}$",
            ]
            b.add_q("easy", "Relative Frequency", q, corr, wrongs,
                    f"Relative frequency $= \\frac{{{hits}}}{{{trials}}} = {_fmt_frac(fr.numerator, fr.denominator)}$.")

    # ==========================================================
    # 2. MEDIUM (500): Venn Diagrams (both with & without diagrams), Mutually Exclusive & Addition Rule
    # ==========================================================
    # 2a. 2-circle Venn diagram probability (260, ~50% venn_diagram SVG)
    med_venn = 0
    venn_labels = [("Maths", "Physics"), ("Soccer", "Rugby"), ("Music", "Art"), ("Coding", "Robotics")]
    for la, lb in venn_labels:
        for only_a in [8, 12, 15, 18, 22]:
            for both in [4, 6, 7, 9, 11]:
                for only_b in [5, 9, 11, 14, 17]:
                    for neither in [3, 5, 8, 10]:
                        if med_venn >= 260 or b.done("medium"):
                            break
                        tot = only_a + both + only_b + neither
                        # Alternate between P(neither), P(both), P(A or B), P(only A)
                        mode_q = med_venn % 4
                        if mode_q == 0:
                            ans = Fraction(only_a + both + only_b, tot)
                            ask = f"plays at least one of {la} or {lb}" if la in ("Soccer", "Music") else f"takes at least one of {la} or {lb}"
                            expl_step = f"$n(A \\cup B) = {only_a} + {both} + {only_b} = {only_a + both + only_b}$ out of ${tot}$"
                        elif mode_q == 1:
                            ans = Fraction(both, tot)
                            ask = f"does both {la} and {lb}"
                            expl_step = f"$n(A \\cap B) = {both}$ out of ${tot}$"
                        elif mode_q == 2:
                            ans = Fraction(neither, tot)
                            ask = f"does neither {la} nor {lb}"
                            expl_step = f"$n((A \\cup B)') = {neither}$ out of ${tot}$"
                        else:
                            ans = Fraction(only_a, tot)
                            ask = f"does {la} only"
                            expl_step = f"Only {la} $= {only_a}$ out of ${tot}$"
                        q = (
                            f"In a survey of ${tot}$ Grade 10 learners regarding {la} and {lb}: "
                            f"${only_a}$ do {la} only, ${both}$ do both, ${only_b}$ do {lb} only, and ${neither}$ do neither. "
                            f"Find the probability that a randomly chosen learner {ask}."
                        )
                        corr = f"${_fmt_frac(ans.numerator, ans.denominator)}$"
                        wrongs = []
                        for w_n in [only_a + both, only_b + both, only_a, both, only_b, neither, only_a + only_b, tot - both, ans.numerator + 1, max(1, ans.numerator - 1)]:
                            if 0 < w_n <= tot:
                                cf = Fraction(w_n, tot)
                                if cf != ans:
                                    wrongs.append(f"${_fmt_frac(cf.numerator, cf.denominator)}$")
                        diag = (
                            {
                                "type": "venn_diagram",
                                "title": f"{la} vs {lb} Survey (Total = {tot})",
                                "label_a": la,
                                "label_b": lb,
                                "only_a": only_a,
                                "both": both,
                                "only_b": only_b,
                                "neither": neither,
                            }
                            if med_venn % 2 == 0 else None
                        )
                        if b.add_q("medium", "Venn Diagrams", q, corr, wrongs,
                                   f"{expl_step}, giving ${_fmt_frac(ans.numerator, ans.denominator)}$.",
                                   diagram=diag):
                            med_venn += 1

    # 2b. General Addition Rule P(A U B) = P(A) + P(B) - P(A and B) & Mutually Exclusive (remaining medium -> 500)
    for denom in [20, 25, 40, 50, 100]:
        for pa_n in range(4, denom // 2, 2):
            for pb_n in range(4, denom // 2, 3):
                for pab_n in [1, 2, 3]:
                    if b.done("medium"):
                        break
                    if pab_n >= min(pa_n, pb_n):
                        continue
                    if pa_n + pb_n - pab_n >= denom:
                        continue
                    pa = Fraction(pa_n, denom)
                    pb = Fraction(pb_n, denom)
                    pab = Fraction(pab_n, denom)
                    pun = pa + pb - pab
                    q = (
                        f"For two events $A$ and $B$, $P(A) = {_fmt_frac(pa.numerator, pa.denominator)}$, "
                        f"$P(B) = {_fmt_frac(pb.numerator, pb.denominator)}$, and $P(A \\cap B) = {_fmt_frac(pab.numerator, pab.denominator)}$. "
                        f"Calculate $P(A \\cup B)$."
                    )
                    corr = f"${_fmt_frac(pun.numerator, pun.denominator)}$"
                    wrongs = []
                    for wf in [pa + pb, pa + pb + pab, abs(pa - pb), 1 - pun, pun + Fraction(1, denom), max(Fraction(1, denom), pun - Fraction(1, denom)), pa + Fraction(1, denom)]:
                        if wf != pun and 0 < wf <= 1:
                            wrongs.append(f"${_fmt_frac(wf.numerator, wf.denominator)}$")
                    b.add_q("medium", "Addition Rule", q, corr, wrongs,
                            f"$P(A \\cup B) = P(A) + P(B) - P(A \\cap B) = {_fmt_frac(pa.numerator, pa.denominator)} + {_fmt_frac(pb.numerator, pb.denominator)} - {_fmt_frac(pab.numerator, pab.denominator)} = {_fmt_frac(pun.numerator, pun.denominator)}$.")

    # ==========================================================
    # 3. HARD (200): Finding Unknown x in Venn Diagram, Solving P(A and B) from Exhaustive / Union Sets
    # ==========================================================
    # 3a. Unknown x in intersection of Venn diagram (110)
    hard_x = 0
    for la, lb in venn_labels:
        for na_tot in range(18, 36, 3):
            for nb_tot in range(15, 32, 3):
                for x_int in range(4, min(na_tot, nb_tot) - 3, 2):
                    for neither in [2, 4, 6, 9]:
                        if hard_x >= 110 or b.done("hard"):
                            break
                        tot = na_tot + nb_tot - x_int + neither
                        q = (
                            f"Out of ${tot}$ Grade 10 learners, ${na_tot}$ study {la}, ${nb_tot}$ study {lb}, "
                            f"and ${neither}$ study neither subject. How many learners study BOTH {la} and {lb}?"
                        )
                        corr = f"${x_int}$"
                        wrongs = [f"${x_int + o}$" for o in [-3, -2, -1, 1, 2, 3, neither, -neither] if x_int + o > 0 and x_int + o != x_int]
                        diag = (
                            {
                                "type": "venn_diagram",
                                "title": f"{la} and {lb} (Total = {tot})",
                                "label_a": la,
                                "label_b": lb,
                                "only_a": f"{na_tot} - x",
                                "both": "x",
                                "only_b": f"{nb_tot} - x",
                                "neither": neither,
                            }
                            if hard_x % 2 == 0 else None
                        )
                        if b.add_q("hard", "Algebraic Venn Diagrams", q, corr, wrongs,
                                   f"Let intersection be $x$. Then $({na_tot} - x) + x + ({nb_tot} - x) + {neither} = {tot} \\Rightarrow {na_tot + nb_tot + neither} - x = {tot} \\Rightarrow x = {x_int}$.",
                                   diagram=diag):
                            hard_x += 1

    # 3b. Solving for P(A and B) from P(neither), P(A), and P(B) (remaining hard -> 200)
    for denom in [20, 25, 40, 50, 100]:
        for pa_n in range(7, denom - 6, 2):
            for pb_n in range(6, denom - 6, 2):
                for neither_n in [2, 3, 4, 5, 6]:
                    if b.done("hard"):
                        break
                    union_n = denom - neither_n
                    pab_n = pa_n + pb_n - union_n
                    if pab_n <= 0 or pab_n >= min(pa_n, pb_n):
                        continue
                    pa = Fraction(pa_n, denom)
                    pb = Fraction(pb_n, denom)
                    pne = Fraction(neither_n, denom)
                    pab = Fraction(pab_n, denom)
                    q = (
                        f"Given $P(A) = {_fmt_frac(pa.numerator, pa.denominator)}$, "
                        f"$P(B) = {_fmt_frac(pb.numerator, pb.denominator)}$, and $P((A \\cup B)') = {_fmt_frac(pne.numerator, pne.denominator)}$, "
                        f"calculate $P(A \\cap B)$."
                    )
                    corr = f"${_fmt_frac(pab.numerator, pab.denominator)}$"
                    wrongs = []
                    for wf in [1 - pab, pa + pb - Fraction(union_n - 1, denom), pab + Fraction(1, denom), max(Fraction(1, denom), pab - Fraction(1, denom)), pab + Fraction(2, denom), Fraction(union_n, denom), pne]:
                        if wf != pab and 0 < wf <= 1:
                            wrongs.append(f"${_fmt_frac(wf.numerator, wf.denominator)}$")
                    b.add_q("hard", "Complementary and Union Rules", q, corr, wrongs,
                            f"$P(A \\cup B) = 1 - P((A \\cup B)') = {_fmt_frac(union_n, denom)}$. Then $P(A \\cap B) = P(A) + P(B) - P(A \\cup B) = {_fmt_frac(pab.numerator, pab.denominator)}$.")

    b.save()


if __name__ == "__main__":
    generate_math10_probability()
