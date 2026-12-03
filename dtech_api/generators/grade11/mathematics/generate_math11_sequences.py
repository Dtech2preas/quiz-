import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math11_common import Math11BankBuilder


def generate_math11_sequences():
    random.seed(11102)
    b = Math11BankBuilder(
        "paper1_math11_sequences.json",
        "MATH11_P1_SEQ",
        "Number Patterns and Sequences",
        "paper1",
    )

    # ==========================================================
    # 1. EASY (300): Linear Sequences, Second Difference Identification, Pattern Continuation
    # ==========================================================
    # 1a. Linear 5th term (100)
    easy_lin = 0
    for a in range(-5, 16):
        for d in [2, 3, 4, 5, 6, 7, -2, -3, -4]:
            if easy_lin >= 100 or b.done("easy"):
                break
            t1, t2, t3, t4 = a, a + d, a + 2 * d, a + 3 * d
            t5 = a + 4 * d
            q = f"Find the 5th term of the linear sequence: ${t1}; {t2}; {t3}; {t4}; \\dots$"
            corr = f"${t5}$"
            wrongs = [f"${t5 + o}$" for o in [-d, -2, -1, 1, 2, d, 2 * d] if t5 + o != t5]
            if b.add_q("easy", "Linear Sequences", q, corr, wrongs, f"Common difference $d = {d}$, so $T_5 = {t4} + ({d}) = {t5}$."):
                easy_lin += 1

    # 1b. Linear general term Tn (100)
    easy_gt = 0
    for a in range(1, 18):
        for d in range(2, 12):
            if easy_gt >= 100 or b.done("easy"):
                break
            c = a - d
            c_str = f"+ {c}" if c > 0 else (f"- {abs(c)}" if c < 0 else "")
            q = f"Determine the general term $T_n$ of the linear pattern: ${a}; {a+d}; {a+2*d}; {a+3*d}; \\dots$"
            corr = f"$T_n = {d}n {c_str}$".strip()
            wrongs = [f"$T_n = {a}n + {d}$", f"$T_n = {d}n + {a}$", f"$T_n = {d + 1}n {c_str}$", f"$T_n = {d}n + {c + d}$", f"$T_n = {d}n - {a}$", f"$T_n = {max(1, d - 1)}n {c_str}$"]
            if b.add_q("easy", "Linear Sequences", q, corr, wrongs, f"$T_n = {a} + (n-1)({d}) = {d}n {c_str}$."):
                easy_gt += 1

    # 1c. Constant second difference of a quadratic sequence (remaining easy)
    for a in [1, 2, 3, 4, 5, -1, -2, -3]:
        for b_coef in range(-4, 6):
            for c_coef in range(0, 6):
                if b.done("easy"):
                    break
                terms = [a * n * n + b_coef * n + c_coef for n in range(1, 5)]
                sec_d = 2 * a
                q = f"Calculate the constant second difference of the quadratic number pattern: ${terms[0]}; {terms[1]}; {terms[2]}; {terms[3]}; \\dots$"
                corr = f"${sec_d}$"
                wrongs = [f"${a}$", f"${-sec_d}$", f"${terms[1] - terms[0]}$", f"${sec_d + 2}$", f"${sec_d - 2}$", f"${4 * a}$", f"${sec_d + 4}$"]
                b.add_q("easy", "Quadratic Sequences", q, corr, wrongs,
                        f"First differences: ${terms[1]-terms[0]}; {terms[2]-terms[1]}; {terms[3]-terms[2]}$. Second difference $= {sec_d}$.")

    # ==========================================================
    # 2. MEDIUM (500): Quadratic Tn, T6, First-Difference Sequence, Linear Term Position, Context Patterns
    # ==========================================================
    # 2a. Find T6 of quadratic sequence (130)
    med_next = 0
    for a in [1, 2, 3, -1, -2]:
        for b_coef in range(-5, 7):
            for c_coef in range(-4, 8):
                if med_next >= 130 or b.done("medium"):
                    break
                terms = [a * n * n + b_coef * n + c_coef for n in range(1, 7)]
                q = f"Given the quadratic sequence ${terms[0]}; {terms[1]}; {terms[2]}; {terms[3]}; \\dots$, determine the 6th term ($T_6$)."
                t6 = terms[5]
                corr = f"${t6}$"
                wrongs = [f"${t6 + o}$" for o in [-6, -4, -2, 2, 4, 6, 8] if t6 + o != t6]
                if b.add_q("medium", "Quadratic Sequences", q, corr, wrongs, f"Second difference $2a = {2*a}$; $T_5={terms[4]}$ and $T_6={t6}$."):
                    med_next += 1

    # 2b. General term Tn = an^2 + bn + c (140)
    med_gen = 0
    for a in [1, 2, 3, 4]:
        for b_coef in range(-5, 6):
            for c_coef in range(-5, 6):
                if med_gen >= 140 or b.done("medium"):
                    break
                terms = [a * n * n + b_coef * n + c_coef for n in range(1, 5)]
                b_str = f"+ {b_coef}n" if b_coef > 0 else (f"- {abs(b_coef)}n" if b_coef < 0 else "")
                c_str = f"+ {c_coef}" if c_coef > 0 else (f"- {abs(c_coef)}" if c_coef < 0 else "")
                a_disp = "" if a == 1 else str(a)
                q = f"Determine the $n$-th term $T_n$ of the quadratic sequence: ${terms[0]}; {terms[1]}; {terms[2]}; {terms[3]}; \\dots$"
                corr = f"$T_n = {a_disp}n^2 {b_str} {c_str}$".strip()
                wrongs = [
                    f"$T_n = {2 * a}n^2 {b_str} {c_str}$",
                    f"$T_n = {a_disp}n^2 + {b_coef + 2}n {c_str}$",
                    f"$T_n = {a_disp}n^2 {b_str} + {c_coef + 3}$",
                    f"$T_n = {a + 1}n^2 {b_str} {c_str}$",
                    f"$T_n = {a_disp}n^2 - {abs(b_coef) + 1}n {c_str}$",
                    f"$T_n = {a_disp}n^2 + {terms[0]}n + {terms[1]}$",
                ]
                if b.add_q("medium", "Quadratic General Term", q, corr, wrongs,
                           f"$2a = {2*a} \\Rightarrow a = {a}$; $3a + b = {terms[1]-terms[0]} \\Rightarrow b = {b_coef}$; $a+b+c = {terms[0]} \\Rightarrow c = {c_coef}$."):
                    med_gen += 1

    # 2c. Linear term index n for Tn = K (110)
    med_lin = 0
    for a in range(2, 15):
        for d in range(3, 11):
            for n_ans in range(10, 26):
                if med_lin >= 110 or b.done("medium"):
                    break
                val = a + (n_ans - 1) * d
                q = f"Which term of the linear sequence ${a}; {a+d}; {a+2*d}; \\dots$ is equal to ${val}$?"
                corr = f"$n = {n_ans}$"
                wrongs = [f"$n = {n_ans + o}$" for o in [-3, -2, -1, 1, 2, 3, 4] if n_ans + o > 0]
                if b.add_q("medium", "Linear Sequences", q, corr, wrongs, f"${a} + (n-1)({d}) = {val} \\Rightarrow n = {n_ans}$."):
                    med_lin += 1

    # 2d. First-differences general term D_n = T_{n+1} - T_n (remaining medium)
    for a in [1, 2, 3, 4]:
        for b_coef in range(-3, 6):
            for c_coef in range(1, 8):
                if b.done("medium"):
                    break
                # First diff of a*n^2 + b*n + c is 2a*n + (a + b)
                d_slope = 2 * a
                d_const = a + b_coef
                terms = [a * n * n + b_coef * n + c_coef for n in range(1, 5)]
                d_str = f"+ {d_const}" if d_const > 0 else (f"- {abs(d_const)}" if d_const < 0 else "")
                q = f"For the quadratic pattern ${terms[0]}; {terms[1]}; {terms[2]}; {terms[3]}; \\dots$, find the general term $D_n = T_{{n+1}} - T_n$ of the first-difference sequence."
                corr = f"$D_n = {d_slope}n {d_str}$".strip()
                wrongs = [
                    f"$D_n = {a}n {d_str}$".strip(),
                    f"$D_n = {d_slope}n + {b_coef}$",
                    f"$D_n = {d_slope + 1}n {d_str}$".strip(),
                    f"$D_n = {d_slope}n + {d_const + 2}$",
                    f"$D_n = {d_slope}n - {abs(d_const) + 1}$",
                    f"$D_n = {2 * a}n + {c_coef}$",
                ]
                b.add_q("medium", "First-Difference Analysis", q, corr, wrongs,
                        f"First differences are ${terms[1]-terms[0]}; {terms[2]-terms[1]}; {terms[3]-terms[2]}$, a linear sequence with $D_n = {d_slope}n {d_str}$.")

    # ==========================================================
    # 3. HARD (200): Unknown x in Quadratic Sequence, Solve n for Tn=K, Max/Min Term of Quadratic Pattern
    # ==========================================================
    # 3a. Unknown x in 4 consecutive terms (70)
    hard_x = 0
    for x_ans in range(-4, 15):
        for a in [1, 2, 3]:
            for b_coef in range(-2, 5):
                if hard_x >= 70 or b.done("hard"):
                    break
                t1, t2, t3, t4 = [a * n * n + b_coef * n + 3 for n in range(1, 5)]
                offset = t2 - x_ans
                off_str = f"x + {offset}" if offset > 0 else (f"x - {abs(offset)}" if offset < 0 else "x")
                q = f"The first four terms of a quadratic sequence are ${t1}; ({off_str}); {t3}; {t4}$. Calculate the value of $x$."
                corr = f"$x = {x_ans}$"
                wrongs = [f"$x = {x_ans + o}$" for o in [-4, -3, -2, -1, 1, 2, 3, 4]]
                if b.add_q("hard", "Quadratic Sequences", q, corr, wrongs,
                           f"Equate second differences: $(({t3} - ({off_str})) - (({off_str}) - {t1})) = (({t4} - {t3}) - ({t3} - ({off_str})))$, yielding $x = {x_ans}$."):
                    hard_x += 1

    # 3b. Minimum or Maximum term of a quadratic sequence (65)
    hard_ext = 0
    for a in [1, 2, -1, -2]:
        for n_ext in range(4, 14):
            for c_val in range(-5, 10):
                if hard_ext >= 65 or b.done("hard"):
                    break
                # T_n = a*(n - n_ext)^2 + c_val = a*n^2 - 2*a*n_ext*n + (a*n_ext^2 + c_val)
                b_coef = -2 * a * n_ext
                c_coef = a * n_ext * n_ext + c_val
                b_str = f"+ {b_coef}n" if b_coef > 0 else f"- {abs(b_coef)}n"
                c_str = f"+ {c_coef}" if c_coef > 0 else (f"- {abs(c_coef)}" if c_coef < 0 else "")
                a_str = "" if a == 1 else ("-" if a == -1 else str(a))
                ext_word = "minimum" if a > 0 else "maximum"
                q = f"A quadratic pattern has general term $T_n = {a_str}n^2 {b_str} {c_str}$. Which term position $n$ gives the {ext_word} value, and what is that value?"
                corr = f"$n = {n_ext}$, value $= {c_val}$"
                wrongs = [
                    f"$n = {n_ext + 1}$, value $= {a + c_val}$",
                    f"$n = {n_ext - 1}$, value $= {a + c_val}$",
                    f"$n = {n_ext}$, value $= {c_val + 4}$",
                    f"$n = {2 * n_ext}$, value $= {c_val}$",
                    f"$n = {n_ext}$, value $= {-c_val if c_val != 0 else 5}$",
                    f"$n = {n_ext + 2}$, value $= {c_val - 2}$",
                ]
                if b.add_q("hard", "Extrema of Quadratic Patterns", q, corr, wrongs,
                           f"$n = -\\frac{{b}}{{2a}} = {n_ext}$, giving $T_{{{n_ext}}} = {c_val}$."):
                    hard_ext += 1

    # 3c. Solve n for Tn = K in quadratic sequence (remaining hard)
    for a in [1, 2, 3]:
        for b_coef in range(-3, 5):
            for c_coef in range(1, 6):
                for n_ans in range(6, 15):
                    if b.done("hard"):
                        break
                    val = a * n_ans * n_ans + b_coef * n_ans + c_coef
                    b_str = f"+ {b_coef}n" if b_coef > 0 else (f"- {abs(b_coef)}n" if b_coef < 0 else "")
                    q = f"A quadratic sequence has general term $T_n = {a}n^2 {b_str} + {c_coef}$. Which term in the sequence equals ${val}$?"
                    corr = f"$n = {n_ans}$"
                    wrongs = [f"$n = {n_ans + o}$" for o in [-3, -2, -1, 1, 2, 3, 4] if n_ans + o > 0]
                    b.add_q("hard", "Quadratic Sequences", q, corr, wrongs, f"Solve ${a}n^2 {b_str} + {c_coef - val} = 0$ for $n \\in \\mathbb{{N}}$, giving $n = {n_ans}$.")

    b.save()


if __name__ == "__main__":
    generate_math11_sequences()
