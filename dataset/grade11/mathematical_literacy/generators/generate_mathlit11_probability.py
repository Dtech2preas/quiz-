import math
import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from mathlit11_common import MathLit11BankBuilder


def _fmt_frac(n, d):
    g = math.gcd(n, d)
    return f"{n // g}/{d // g}"


def generate_mathlit11_probability():
    random.seed(11304)
    b = MathLit11BankBuilder(
        "paper1_mathlit11_probability.json",
        "ML11_P1_PROB",
        "Probability",
        "paper1",
    )

    # 1. EASY (300): Simple fractions, percentages, decimals, probability scale (0 to 1)
    for total in [20, 25, 40, 50, 80, 100, 120, 150, 200, 250]:
        if b.done("easy"):
            break
        for fav in range(4, total - 2, 2):
            if b.done("easy"):
                break
            pct = round((fav / total) * 100, 1)
            pct_str = f"{int(pct)}%" if pct == int(pct) else f"{pct:.1f}%"
            q = f"In a Grade 11 survey of {total} learners, {fav} walk to school. Express the probability that a randomly selected learner walks to school as a percentage."
            cands = [round(100 - pct, 1), round(pct * 0.5, 1), min(99, round(pct + 10, 1)), max(1, round(pct - 10, 1)), min(99, round(pct + 20, 1)), max(1, round(pct - 5, 1)), min(99, round(pct + 15, 1))]
            w = [f"{int(v)}%" if v == int(v) else f"{v:.1f}%" for v in cands if abs(v - pct) > 0.2]
            b.add_q("easy", "Probability as Percentage", q, pct_str, w,
                    f"P(walks) = ({fav} ÷ {total}) × 100% = {pct_str}.")

    for sides in [6, 8, 10, 12]:
        for ctx in ["even number", "odd number", "number greater than 2", "multiple of 3"]:
            if b.done("easy"):
                break
            fav = sum(1 for x in range(1, sides + 1) if (
                (ctx == "even number" and x % 2 == 0) or
                (ctx == "odd number" and x % 2 == 1) or
                (ctx == "number greater than 2" and x > 2) or
                (ctx == "multiple of 3" and x % 3 == 0)
            ))
            ans = _fmt_frac(fav, sides)
            q = f"A fair {sides}-sided spinner numbered 1 to {sides} is spun once. What is the probability of landing on a(n) {ctx} (in simplest fraction form)?"
            cands = ["1/2", "1/3", "2/3", "1/4", "3/4", "1/5", "2/5", "1/6", "5/6", "1/8", "3/8"]
            w = [c for c in cands if c != ans][:7]
            b.add_q("easy", "Theoretical Probability", q, ans, w,
                    f"There are {fav} favourable outcomes out of {sides}, giving {fav}/{sides} = {ans}.")

    # 2. MEDIUM (500): Two-Way Contingency Tables & Experimental Relative Frequency
    # 2a. Two-way contingency tables (weather/transport/gender) (280)
    med_tab = 0
    for b_bus in range(12, 32, 4):
        for b_car in range(8, 24, 4):
            for g_bus in range(14, 34, 4):
                for g_car in range(10, 26, 4):
                    if med_tab >= 280 or b.done("medium"):
                        break
                    tot = b_bus + b_car + g_bus + g_car
                    tot_bus = b_bus + g_bus
                    tot_g = g_bus + g_car
                    pct_bus = round((tot_bus / tot) * 100, 1)
                    q = (f"A transport survey of {tot} learners shows: Boys (Bus: {b_bus}, Car: {b_car}) and Girls (Bus: {g_bus}, Car: {g_car}). "
                         f"What is the probability (as a percentage to 1 d.p.) that a randomly chosen learner travels by bus?")
                    w = [f"{v:.1f}%" for v in [
                        100 - pct_bus, round((b_bus / tot) * 100, 1), round((g_bus / tot) * 100, 1),
                        round((tot_g / tot) * 100, 1), pct_bus + 8.5, max(1.0, pct_bus - 8.5),
                    ] if abs(v - pct_bus) > 0.2]
                    if b.add_q("medium", "Two-Way Tables", q, f"{pct_bus:.1f}%", w,
                               f"Total bus riders = {b_bus} + {g_bus} = {tot_bus} out of {tot}. ({tot_bus}/{tot})×100 = {pct_bus:.1f}%."):
                        med_tab += 1

    # 2b. Relative frequency & expected outcomes in trials (remaining medium)
    for trials in [120, 150, 200, 250, 300, 400, 500, 600]:
        for wins in range(25, min(trials - 10, 220), 15):
            for future_n in [80, 100, 150, 200]:
                if b.done("medium"):
                    break
                rel = wins / trials
                exp_val = round(rel * future_n)
                q = (f"In a quality check of {trials} light bulbs, {wins} were found to be defective. "
                     f"Using this experimental probability, how many defective bulbs would you expect in a new batch of {future_n} bulbs?")
                w = [str(exp_val + o) for o in [-15, -10, -5, 5, 10, 15, 25] if exp_val + o > 0]
                b.add_q("medium", "Relative Frequency & Prediction", q, str(exp_val), w,
                        f"Relative frequency = {wins}/{trials} = {rel:.3f}. Expected = {rel:.3f} × {future_n} ≈ {exp_val}.")

    # 3. HARD (200): Tree Diagrams (Two-Stage Compound Events) & Conditional Table Reading
    # 3a. Tree diagram compound probability (100)
    hard_tree = 0
    for p1_pct in [20, 25, 30, 35, 40, 45, 55, 60, 70]:
        for p2_pct in [10, 20, 30, 40, 50, 60, 75, 80]:
            for mode in ["both_pass", "one_only"]:
                if hard_tree >= 100 or b.done("hard"):
                    break
                p1, p2 = p1_pct / 100, p2_pct / 100
                if mode == "both_pass":
                    ans = round(p1 * p2 * 100, 2)
                    q = (f"A commuter passes through two traffic lights. The probability that Light 1 is green is {p1_pct}%, "
                         f"and independently the probability that Light 2 is green is {p2_pct}%. What is the percentage probability that BOTH lights are green?")
                    expl = f"P(G, G) = {p1:.2f} × {p2:.2f} = {p1*p2:.4f} = {ans:.2f}%."
                else:
                    ans = round((p1 * (1 - p2) + (1 - p1) * p2) * 100, 2)
                    q = (f"The probability of rain on Saturday is {p1_pct}% and independently on Sunday is {p2_pct}%. "
                         f"Calculate the percentage probability that it rains on **exactly one** of the two days.")
                    expl = f"P(Rain Sat only) + P(Rain Sun only) = ({p1:.2f}×{1-p2:.2f}) + ({1-p1:.2f}×{p2:.2f}) = {ans:.2f}%."
                w = [f"{v:.2f}%" for v in [100 - ans, min(99, ans + 12.5), max(0.5, ans - 11.5), p1_pct + p2_pct if p1_pct + p2_pct < 100 else 95, abs(p1_pct - p2_pct), ans * 0.5, min(99, ans * 1.5)] if abs(v - ans) > 0.2]
                if b.add_q("hard", "Compound Events and Tree Diagrams", q, f"{ans:.2f}%", w, expl):
                    hard_tree += 1

    # 3b. Conditional probability from two-way tables ("Given that a learner is a girl...") (remaining hard)
    for b_pass in range(18, 36, 3):
        for b_fail in range(6, 18, 3):
            for g_pass in range(20, 40, 4):
                for g_fail in range(4, 16, 3):
                    if b.done("hard"):
                        break
                    tot_g = g_pass + g_fail
                    tot = b_pass + b_fail + g_pass + g_fail
                    pct = round((g_pass / tot_g) * 100, 1)
                    q = (f"Test results for {tot} learners show: Boys (Pass: {b_pass}, Fail: {b_fail}) and Girls (Pass: {g_pass}, Fail: {g_fail}). "
                         f"**Given that** a randomly selected learner is a girl, what is the probability (as a % to 1 d.p.) that she passed?")
                    w = [f"{v:.1f}%" for v in [
                        round((g_pass / tot) * 100, 1),
                        round((g_pass / (b_pass + g_pass)) * 100, 1),
                        100 - pct,
                        pct + 7.5 if pct + 7.5 < 100 else pct - 14.0,
                        max(1.0, pct - 7.5),
                        round((tot_g / tot) * 100, 1),
                    ] if abs(v - pct) > 0.2]
                    b.add_q("hard", "Conditional Table Probability", q, f"{pct:.1f}%", w,
                            f"Restrict sample space to girls ({tot_g}). P(Pass | Girl) = ({g_pass} ÷ {tot_g}) × 100 = {pct:.1f}%.")

    b.save()


if __name__ == "__main__":
    generate_mathlit11_probability()
