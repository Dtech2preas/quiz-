import os
import random
import sys
from fractions import Fraction

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import Math10BankBuilder, fmt_coeff, fmt_linear, fmt_num, fmt_signed_const


def generate_math10_number_patterns():
    random.seed(10103)
    b = Math10BankBuilder(
        "paper1_math10_number_patterns.json",
        "MATH10_P1_PAT",
        "Number Patterns",
        "paper1",
    )

    # ==========================================================
    # 1. EASY (300): Constant First Difference, Next Terms, Simple Tn Evaluation
    # ==========================================================
    # 1a. Find constant difference & next two terms (150)
    easy_next = 0
    for a1 in range(-10, 20):
        for d in [-7, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7, 8, 9]:
            if easy_next >= 150 or b.done("easy"):
                break
            terms = [a1 + i * d for i in range(4)]
            t5 = a1 + 4 * d
            t6 = a1 + 5 * d
            seq_str = "; ".join(str(x) for x in terms)
            q = f"Write down the next two terms of the linear number pattern: ${seq_str}; \\dots$"
            corr = f"${t5}$ and ${t6}$"
            wrongs = [
                f"${t5 + d}$ and ${t6 + d}$",
                f"${t5 - 1}$ and ${t6 - 1}$",
                f"${t5 + 1}$ and ${t6 + 2}$",
                f"${terms[-1] - d}$ and ${terms[-1] - 2 * d}$",
                f"${t5}$ and ${t6 + d}$",
                f"${t5 * 2}$ and ${t6 * 2}$",
            ]
            if b.add_q("easy", "Next Terms and Common Difference", q, corr, wrongs,
                       f"The constant first difference is $d = {d}$. Adding ${d}$ gives $T_5 = {t5}$ and $T_6 = {t6}$."):
                easy_next += 1

    # 1b. Evaluate specific term given formula Tn = dn + c (remaining easy -> 300)
    for d in [-6, -5, -3, -2, 2, 3, 4, 5, 7, 9]:
        for c in range(-8, 12):
            for n_val in [10, 12, 15, 20, 25, 30, 50]:
                if b.done("easy"):
                    break
                if c == 0:
                    continue
                tn_expr = fmt_linear(d, c, "n")
                val = d * n_val + c
                q = f"A linear pattern has general term $T_n = {tn_expr}$. Calculate the value of $T_{{{n_val}}}$."
                corr = f"${val}$"
                wrongs = [f"${val + o}$" for o in [-d, d, -2 * c, 2 * c, 1, -1, 5, -5] if val + o != val]
                b.add_q("easy", "Evaluating Terms", q, corr, wrongs,
                        f"Substitute $n = {n_val}$: $T_{{{n_val}}} = {d}({n_val}){fmt_signed_const(c)} = {val}$.")

    # ==========================================================
    # 2. MEDIUM (500): Finding General Term Tn = dn + c, Finding Position n, Fractional Linear Sequences
    # ==========================================================
    # 2a. Determine general term Tn = dn + c from first 4 terms (260)
    med_gen = 0
    for d in [-8, -6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7, 8, 9, 11]:
        for c in range(-12, 15):
            if med_gen >= 260 or b.done("medium"):
                break
            if c == 0:
                continue
            terms = [d * i + c for i in range(1, 5)]
            seq_str = "; ".join(str(x) for x in terms)
            corr_expr = fmt_linear(d, c, "n")
            q = f"Determine the general term $T_n$ of the linear number pattern: ${seq_str}; \\dots$"
            corr = f"$T_n = {corr_expr}$"
            wrongs = [
                f"$T_n = {fmt_linear(d, -c, 'n')}$",
                f"$T_n = {fmt_linear(d, terms[0], 'n')}$",
                f"$T_n = {fmt_linear(-d, c, 'n')}$",
                f"$T_n = {fmt_linear(d, c + d, 'n')}$",
                f"$T_n = {fmt_linear(d, c - d, 'n')}$",
                f"$T_n = {fmt_linear(d + 1, c - 1, 'n')}$",
            ]
            if b.add_q("medium", "General Term Formula", q, corr, wrongs,
                       f"Constant difference $d = {d}$. Since $T_1 = {d}(1) + c = {terms[0]}$, $c = {c}$, so $T_n = {corr_expr}$."):
                med_gen += 1

    # 2b. Find which term position n equals a target value (remaining medium -> 500)
    for d in [-7, -5, -4, -3, 3, 4, 5, 6, 7, 8, 9]:
        for c in range(-10, 12):
            for n_ans in range(12, 48, 3):
                if b.done("medium"):
                    break
                if c == 0:
                    continue
                terms = [d * i + c for i in range(1, 5)]
                target = d * n_ans + c
                seq_str = "; ".join(str(x) for x in terms)
                q = f"Which term in the linear pattern ${seq_str}; \\dots$ is equal to ${target}$?"
                corr = f"Term {n_ans}"
                wrongs = [f"Term {n_ans + o}" for o in [-4, -3, -2, -1, 1, 2, 3, 5] if n_ans + o > 4]
                b.add_q("medium", "Finding Term Position", q, corr, wrongs,
                        f"General term is $T_n = {fmt_linear(d, c, 'n')}$. Setting ${fmt_linear(d, c, 'n')} = {target}$ gives ${d}n = {target - c} \\Rightarrow n = {n_ans}$.")

    # ==========================================================
    # 3. HARD (200): Unknown x in Consecutive Terms, Tile/Matchstick Contexts, Rational Sequences
    # ==========================================================
    # 3a. Solve for x given three consecutive terms of a linear pattern (90)
    hard_x = 0
    # Pattern: T1 = 2x + a, T2 = 5x + b, T3 = 6x + c => (5x+b) - (2x+a) = (6x+c) - (5x+b)
    # 3x + (b - a) = x + (c - b) => 2x = c - 2b + a
    for x_sol in range(-6, 12):
        for a_off in range(-5, 6):
            for b_off in range(-4, 5):
                if hard_x >= 90 or b.done("hard"):
                    break
                c_off = 2 * x_sol + 2 * b_off - a_off
                t1_v = 2 * x_sol + a_off
                t2_v = 5 * x_sol + b_off
                t3_v = 6 * x_sol + c_off
                if t2_v - t1_v == 0:
                    continue
                s1 = fmt_linear(2, a_off, "x")
                s2 = fmt_linear(5, b_off, "x")
                s3 = fmt_linear(6, c_off, "x")
                q = f"The first three terms of a linear number pattern are ${s1}$; ${s2}$; ${s3}$. Calculate the value of $x$."
                corr = f"$x = {x_sol}$"
                wrongs = [f"$x = {x_sol + o}$" for o in [-3, -2, -1, 1, 2, 3, 4] if x_sol + o != x_sol]
                if b.add_q("hard", "Algebraic Sequences", q, corr, wrongs,
                           f"Equate first differences: $({s2}) - ({s1}) = ({s3}) - ({s2}) \\Rightarrow 3x{fmt_signed_const(b_off - a_off)} = x{fmt_signed_const(c_off - b_off)} \\Rightarrow x = {x_sol}$."):
                    hard_x += 1

    # 3b. Contextual matchstick / tile / seating linear pattern problems + rational sequences (remaining hard -> 200)
    contexts = [
        ("matchsticks", "pattern"),
        ("square floor tiles", "row"),
        ("chairs around joined tables", "table arrangement"),
        ("wooden fence poles", "section"),
    ]
    for item_lbl, step_lbl in contexts:
        for per_step in [3, 4, 5, 6, 8]:
            for base_extra in [1, 2, 3, 4]:
                for target_n in [15, 20, 24, 30, 35, 40]:
                    if b.done("hard"):
                        break
                    t1 = per_step + base_extra
                    t2 = 2 * per_step + base_extra
                    t3 = 3 * per_step + base_extra
                    ans = per_step * target_n + base_extra
                    q = (
                        f"A repeating geometric design uses ${t1}$ {item_lbl} in {step_lbl} $1$, "
                        f"${t2}$ in {step_lbl} $2$, and ${t3}$ in {step_lbl} $3$. "
                        f"How many {item_lbl} are needed for {step_lbl} ${target_n}$?"
                    )
                    corr = f"${ans}$"
                    wrongs = [f"${ans + o}$" for o in [-per_step, per_step, -base_extra, base_extra, 2 * per_step, -2 * per_step, 1, -1] if ans + o > 0 and ans + o != ans]
                    b.add_q("hard", "Contextual Linear Patterns", q, corr, wrongs,
                            f"Constant difference $d = {per_step}$, $T_n = {per_step}n + {base_extra}$. For $n = {target_n}$: $T_{{{target_n}}} = {ans}$.")

    b.save()


if __name__ == "__main__":
    generate_math10_number_patterns()
