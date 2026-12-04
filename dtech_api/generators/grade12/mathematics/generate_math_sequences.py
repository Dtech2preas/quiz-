import json
import math
import os
import random

from _math_common import (
    fmt_frac,
    fmt_lin,
    fmt_quad,
    get_target_counts,
    make_adder,
    numeric_distractors,
    run_balanced_builders,
    unique_distractors,
)


def generate_math_sequences():
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen_texts = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen_texts, counts, targets, "Sequences & Series", "Paper 1")
    rng = random.Random(random.getrandbits(64))

    # ---------------- EASY ----------------
    def easy_arith_tn(r):
        a = r.randint(-25, 35)
        d = r.choice([-11, -9, -7, -5, -4, -3, 3, 4, 5, 6, 7, 8, 9, 11, 13])
        n = r.randint(12, 60)
        seq = ", ".join(str(a + i * d) for i in range(4))
        tn = a + (n - 1) * d
        ans, wrongs = numeric_distractors(tn, decimals=0)
        return add_q(
            "easy", "Arithmetic Sequences",
            f"Consider the arithmetic sequence: ${seq}; \\dots$ Determine the value of $T_{{{n}}}$.",
            ans, wrongs,
            f"Here $a = {a}$ and $d = {d}$. $T_{{{n}}} = a + ({n - 1})d = {a} + {n - 1}({d}) = {tn}$.",
            "Knowledge",
        )

    def easy_geom_tn(r):
        a = r.choice([-9, -7, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7, 8, 9, 11])
        ratio = r.choice([-4, -3, -2, 2, 3, 4])
        n = r.randint(5, 9)
        seq = ", ".join(str(a * (ratio ** i)) for i in range(4))
        tn = a * (ratio ** (n - 1))
        ans, wrongs = numeric_distractors(tn, decimals=0)
        return add_q(
            "easy", "Geometric Sequences",
            f"Determine $T_{{{n}}}$ of the geometric sequence: ${seq}; \\dots$",
            ans, wrongs,
            f"With $a = {a}$ and $r = {ratio}$, $T_{{{n}}} = {a}({ratio})^{{{n - 1}}} = {tn}$.",
            "Knowledge",
        )

    def easy_quad_second_diff(r):
        a = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        b = r.randint(-12, 12)
        c = r.randint(-20, 25)
        terms = [a * n * n + b * n + c for n in range(1, 6)]
        t_next = a * 36 + b * 6 + c
        ans, wrongs = numeric_distractors(t_next, decimals=0)
        return add_q(
            "easy", "Quadratic Sequences",
            f"Determine the next term ($T_6$) of the quadratic sequence: ${'; '.join(map(str, terms))}; \\dots$",
            ans, wrongs,
            f"First differences increase by constant second difference $2a = {2 * a}$, giving $T_6 = {t_next}$.",
            "Knowledge",
        )

    def easy_find_diff_or_ratio(r):
        if r.random() < 0.5:
            a = r.randint(-8, 15)
            d = r.choice([-6, -4, -3, 3, 4, 5, 7, 9])
            seq = ", ".join(str(a + i * d) for i in range(4))
            ans = fmt_lin(d, a - d, var="n")
            wrongs = unique_distractors(
                ans,
                [
                    fmt_lin(d, a, var="n"),
                    fmt_lin(d, a + d, var="n"),
                    fmt_lin(d, a - 2 * d, var="n"),
                    fmt_lin(d + 1, a - d, var="n"),
                    fmt_lin(-d, a + d, var="n"),
                    fmt_lin(a, d, var="n"),
                ],
            )
            return add_q(
                "easy", "Arithmetic Sequences",
                f"Write down the general term $T_n$ of the linear sequence ${seq}; \\dots$",
                f"${ans}$", [f"${w}$" for w in wrongs],
                f"$T_n = {a} + (n - 1)({d}) = {ans}$.",
                "Knowledge",
            )
        a = r.choice([3, 4, 5, 6, 8, 9, 12, 16, 27])
        num = r.choice([1, 2, -1, -2])
        den = r.choice([2, 3])
        if abs(num) == den:
            den += 1
        t2_num = a * num
        t2_str = f"${fmt_frac(t2_num, den)}$"
        t3_num = a * num * num
        t3_str = f"${fmt_frac(t3_num, den * den)}$"
        ans = f"${fmt_frac(num, den)}$"
        wrongs = unique_distractors(
            ans,
            [
                f"${fmt_frac(den, num)}$",
                f"${fmt_frac(-num, den)}$",
                f"${fmt_frac(num + 1, den)}$",
                f"${fmt_frac(num, den + 1)}$",
                f"${fmt_frac(num, den + 2)}$",
                f"${fmt_frac(-num, den + 1)}$",
                f"${t2_num}$",
            ],
        )
        return add_q(
            "easy", "Geometric Sequences",
            f"Determine the common ratio $r$ of the geometric sequence: ${a}$; {t2_str}; {t3_str}; $\\dots$",
            ans, wrongs,
            f"$r = \\frac{{T_2}}{{T_1}} = {fmt_frac(num, den)}$.",
            "Knowledge",
        )

    def easy_sigma_short(r):
        m = r.choice([-5, -4, -3, 2, 3, 4, 5, 6, 7, 8])
        c = r.randint(-15, 18)
        k0 = r.choice([1, 2, 3, 4])
        k1 = k0 + r.randint(4, 9)
        total = sum(m * k + c for k in range(k0, k1 + 1))
        ans, wrongs = numeric_distractors(total, decimals=0)
        return add_q(
            "easy", "Sigma Notation",
            f"Calculate the value of $\\sum_{{k={k0}}}^{{{k1}}} ({fmt_lin(m, c, var='k')})$.",
            ans, wrongs,
            f"There are ${k1 - k0 + 1}$ terms from $k = {k0}$ to ${k1}$, summing to ${total}$.",
            "Routine Procedures",
        )

    # ---------------- MEDIUM ----------------
    def med_arith_sn(r):
        a = r.randint(-25, 35)
        d = r.choice([-9, -7, -6, -4, -3, 3, 4, 5, 6, 7, 8, 9, 11])
        n = r.randint(15, 50)
        sn = n * (2 * a + (n - 1) * d) // 2
        terms_s = [a + i * d for i in range(4)]
        seq = str(terms_s[0]) + "".join(f" + {t}" if t >= 0 else f" - {abs(t)}" for t in terms_s[1:])
        ans, wrongs = numeric_distractors(sn, decimals=0)
        return add_q(
            "medium", "Arithmetic Series",
            f"Calculate the sum of the first ${n}$ terms of the arithmetic series: ${seq} + \\dots$",
            ans, wrongs,
            f"Using $S_n = \\frac{{n}}{{2}}[2a + (n - 1)d]$ with $a = {a}, d = {d}, n = {n}$ gives $S_{{{n}}} = {sn}$.",
            "Routine Procedures",
        )

    def med_geom_sn(r):
        a = r.choice([-7, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7, 8, 9, 11])
        ratio = r.choice([2, 3, 4, -2, -3])
        n = r.randint(5, 9)
        sn = a * (ratio ** n - 1) // (ratio - 1)
        terms_g = [a * (ratio ** i) for i in range(3)]
        seq = str(terms_g[0]) + "".join(f" + {t}" if t >= 0 else f" - {abs(t)}" for t in terms_g[1:])
        ans, wrongs = numeric_distractors(sn, decimals=0)
        return add_q(
            "medium", "Geometric Series",
            f"Determine the sum of the first ${n}$ terms of the geometric series: ${seq} + \\dots$",
            ans, wrongs,
            f"$S_{{{n}}} = \\frac{{{a}({ratio}^{{{n}}} - 1)}}{{{ratio} - 1}} = {sn}$.",
            "Routine Procedures",
        )

    def med_sum_to_infinity(r):
        num = r.choice([1, 2, 3, -1, -2])
        den = r.choice([2, 3, 4, 5])
        if abs(num) >= den or math.gcd(abs(num), den) != 1:
            return False
        a = r.choice([6, 8, 9, 10, 12, 15, 16, 18, 20, 24])
        # S_inf = a / (1 - num/den) = a*den / (den - num)
        s_num = a * den
        s_den = den - num
        t2 = fmt_frac(abs(a * num), den)
        t3 = fmt_frac(a * num * num, den * den)
        s_sign = "+" if (a * num) >= 0 else "-"
        ans = f"${fmt_frac(s_num, s_den)}$"
        wrongs = unique_distractors(
            ans,
            [
                f"${fmt_frac(a * den, den + num)}$",
                f"${fmt_frac(s_den, s_num)}$",
                f"${fmt_frac(-s_num, s_den)}$",
                f"${fmt_frac(a * num, s_den)}$",
                f"${fmt_frac(s_num + 2, s_den)}$",
            ],
        )
        return add_q(
            "medium", "Sum to Infinity",
            f"Calculate the sum to infinity of the convergent geometric series: ${a} {s_sign} {t2} + {t3} + \\dots$",
            ans, wrongs,
            f"With $a = {a}$ and $r = {fmt_frac(num, den)}$, $S_\\infty = \\frac{{a}}{{1 - r}} = {fmt_frac(s_num, s_den)}$.",
            "Routine Procedures",
        )

    def med_quad_general_term(r):
        a = r.choice([1, 2, 3, -1, -2])
        b = r.choice([i for i in range(-6, 7) if i != 0])
        c = r.randint(-9, 12)
        terms = [a * n * n + b * n + c for n in range(1, 5)]
        ans = f"$T_n = {fmt_quad(a, b, c, var='n')}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$T_n = {fmt_quad(2 * a, b, c, var='n')}$",
                f"$T_n = {fmt_quad(a, -b, c, var='n')}$",
                f"$T_n = {fmt_quad(a, b, c + 1, var='n')}$",
                f"$T_n = {fmt_quad(a, b + 1, c, var='n')}$",
                f"$T_n = {fmt_quad(-a, b, c, var='n')}$",
            ],
        )
        return add_q(
            "medium", "Quadratic Sequences",
            f"Determine an expression for the $n^{{\\text{{th}}}}$ term $T_n$ of the quadratic sequence: ${'; '.join(map(str, terms))}; \\dots$",
            ans, wrongs,
            f"$2a = {2 * a} \\implies a = {a}$, $3a + b = {terms[1] - terms[0]} \\implies b = {b}$, $a + b + c = {terms[0]} \\implies c = {c}$.",
            "Routine Procedures",
        )

    def med_which_term(r):
        a = r.randint(-15, 25)
        d = r.choice([-8, -5, -4, 3, 4, 6, 7, 9])
        n_target = r.randint(16, 55)
        val = a + (n_target - 1) * d
        seq = ", ".join(str(a + i * d) for i in range(4))
        ans, wrongs = numeric_distractors(n_target, decimals=0, allow_negative=False)
        return add_q(
            "medium", "Arithmetic Sequences",
            f"Which term in the arithmetic sequence ${seq}; \\dots$ is equal to ${val}$?",
            ans, wrongs,
            f"${a} + (n - 1)({d}) = {val} \\implies n - 1 = {n_target - 1} \\implies n = {n_target}$.",
            "Routine Procedures",
        )

    def med_first_term_gt_or_lt(r):
        a = r.randint(60, 140)
        d = r.choice([-7, -6, -5, -4, -3])
        # First negative term: a + (n - 1)d < 0 => n > 1 - a/d
        n_first = math.floor(1 - a / d) + 1
        if a + (n_first - 1) * d >= 0:
            n_first += 1
        seq = ", ".join(str(a + i * d) for i in range(4))
        ans, wrongs = numeric_distractors(n_first, decimals=0, allow_negative=False)
        return add_q(
            "medium", "Arithmetic Sequences",
            f"Given the arithmetic sequence ${seq}; \\dots$, determine the position $n$ of the FIRST negative term.",
            ans, wrongs,
            f"Set ${a} + (n - 1)({d}) < 0 \\implies n > {1 - a / d:.2f}$, so the first negative term is at $n = {n_first}$.",
            "Complex Procedures",
        )

    def med_geom_sigma_eval(r):
        a = r.choice([-5, -3, -2, 2, 3, 4, 5, 6, 7, 8, 9])
        ratio = r.choice([-3, -2, 2, 3, 4])
        k0 = r.choice([1, 2, 3])
        n_terms = r.randint(5, 8)
        k1 = k0 + n_terms - 1
        first = a * (ratio ** (k0 - 1))
        total = first * (ratio ** n_terms - 1) // (ratio - 1)
        ans, wrongs = numeric_distractors(total, decimals=0, allow_negative=False)
        return add_q(
            "medium", "Sigma Notation",
            f"Evaluate: $\\sum_{{k={k0}}}^{{{k1}}} {a}({ratio})^{{k-1}}$",
            ans, wrongs,
            f"There are $n = {k1} - {k0} + 1 = {n_terms}$ terms with $T_1 = {first}$ and $r = {ratio}$, giving $S = {total}$.",
            "Routine Procedures",
        )

    # ---------------- HARD ----------------
    def hard_solve_n_from_sn(r):
        a = r.randint(2, 24)
        d = r.choice([2, 3, 4, 5, 6, 7, 8, 9])
        n_ans = r.randint(10, 38)
        sn = n_ans * (2 * a + (n_ans - 1) * d) // 2
        ans, wrongs = numeric_distractors(n_ans, decimals=0, allow_negative=False)
        return add_q(
            "hard", "Arithmetic Series",
            f"The sum of the first $n$ terms of the arithmetic series ${a} + {a + d} + {a + 2 * d} + \\dots$ is ${sn}$. Calculate the value of $n$.",
            ans, wrongs,
            f"$\\frac{{n}}{{2}}[2({a}) + (n - 1)({d})] = {sn}$ forms a quadratic in $n$ whose positive integer solution is $n = {n_ans}$.",
            "Complex Procedures",
        )

    def hard_convergence_interval(r):
        # r = (ax + b)/c with |r| < 1  =>  (-c - b)/a < x < (c - b)/a
        a = r.choice([1, 2, 3, 4, 5])
        c = r.choice([2, 3, 4, 5, 6, 7, 8, 9])
        b = r.randint(-12, 12)
        if b == 0:
            return False
        lo_str = fmt_frac(-c - b, a)
        hi_str = fmt_frac(c - b, a)
        ans = f"${lo_str} < x < {hi_str}$"
        wrongs = unique_distractors(
            ans,
            [
                f"${lo_str} \\le x \\le {hi_str}$",
                f"$x < {lo_str}$ or $x > {hi_str}$",
                f"${fmt_frac(-c + b, a)} < x < {fmt_frac(c + b, a)}$",
                f"$-1 < x < 1$",
                f"$x > {hi_str}$",
            ],
        )
        r_expr = f"\\frac{{{fmt_lin(a, b)}}}{{{c}}}"
        return add_q(
            "hard", "Convergence",
            f"Determine the values of $x$ for which the geometric series $\\sum_{{k=1}}^{{\\infty}} \\left({r_expr}\\right)^{{k}}$ converges.",
            ans, wrongs,
            f"A geometric series converges when $-1 < r < 1$: $-1 < {r_expr} < 1 \\implies {lo_str} < x < {hi_str}$.",
            "Complex Procedures",
        )

    def hard_sn_to_tn(r):
        # Given S_n = A*n^2 + B*n, find T_k = S_k - S_{k-1}
        A = r.choice([1, 2, 3, 4, 5, 6, -2, -3])
        B = r.choice([i for i in range(-15, 16) if i != 0])
        k = r.randint(8, 40)
        tk = (A * k * k + B * k) - (A * (k - 1) ** 2 + B * (k - 1))
        ans, wrongs = numeric_distractors(tk, decimals=0)
        return add_q(
            "hard", "Sum-to-Term Relationship",
            f"The sum to $n$ terms of a sequence is given by $S_n = {fmt_quad(A, B, 0, var='n')}$. Calculate the value of $T_{{{k}}}$.",
            ans, wrongs,
            f"$T_{{{k}}} = S_{{{k}}} - S_{{{k - 1}}} = {A * k * k + B * k} - {A * (k - 1) ** 2 + B * (k - 1)} = {tk}$.",
            "Complex Procedures",
        )

    def hard_quad_extremum_or_value(r):
        # Minimum or maximum value of quadratic sequence T_n = a n^2 + b n + c
        a = r.choice([1, 2, -1, -2])
        n_opt = r.randint(4, 14)
        b = -2 * a * n_opt
        c = r.randint(-30, 80)
        ext_val = a * n_opt * n_opt + b * n_opt + c
        kind = "minimum" if a > 0 else "maximum"
        terms = [a * n * n + b * n + c for n in range(1, 5)]
        ans, wrongs = numeric_distractors(ext_val, decimals=0)
        return add_q(
            "hard", "Quadratic Extremum",
            f"Consider the quadratic sequence: ${'; '.join(map(str, terms))}; \\dots$ Determine the {kind} term value in this sequence.",
            ans, wrongs,
            f"Finding $T_n = {fmt_quad(a, b, c, 'n')}$, the turning point occurs at $n = -\\frac{{b}}{{2a}} = {n_opt}$, giving $T_{{{n_opt}}} = {ext_val}$.",
            "Problem Solving",
        )

    def hard_simultaneous_arith_or_geom(r):
        # Arithmetic: T_p and T_q given -> find a and d or T_k
        a = r.randint(-8, 15)
        d = r.choice([-6, -4, -3, 3, 4, 5, 7])
        p = r.randint(3, 7)
        q = p + r.randint(4, 8)
        k = q + r.randint(5, 12)
        tp = a + (p - 1) * d
        tq = a + (q - 1) * d
        tk = a + (k - 1) * d
        ans, wrongs = numeric_distractors(tk, decimals=0)
        return add_q(
            "hard", "Simultaneous Arithmetic Sequences",
            f"In an arithmetic sequence, $T_{{{p}}} = {tp}$ and $T_{{{q}}} = {tq}$. Calculate the value of $T_{{{k}}}$.",
            ans, wrongs,
            f"$(q - p)d = {tq - tp} \\implies d = {d}$ and $a = {a}$. Therefore $T_{{{k}}} = {a} + {k - 1}({d}) = {tk}$.",
            "Complex Procedures",
        )

    def hard_mixed_even_odd_series(r):
        # Alternating arithmetic (odd terms) + geometric (even terms)
        a0 = r.randint(2, 12)
        d = r.choice([3, 4, 5, 6])
        g0 = r.choice([2, 3, 4])
        ratio = r.choice([2, 3])
        n_half = r.choice([5, 6, 7])
        total_terms = 2 * n_half
        terms = []
        for i in range(3):
            terms.append(str(a0 + i * d))
            terms.append(str(g0 * (ratio ** i)))
        s_arith = n_half * (2 * a0 + (n_half - 1) * d) // 2
        s_geom = g0 * (ratio ** n_half - 1) // (ratio - 1)
        total = s_arith + s_geom
        ans, wrongs = numeric_distractors(total, decimals=0, allow_negative=False)
        return add_q(
            "hard", "Combined Series",
            f"Consider the combined sequence: ${'; '.join(terms)}; \\dots$ where odd-positioned terms form an arithmetic sequence and even-positioned terms form a geometric sequence. Calculate the sum of the first ${total_terms}$ terms.",
            ans, wrongs,
            f"Sum of ${n_half}$ arithmetic terms $= {s_arith}$; sum of ${n_half}$ geometric terms $= {s_geom}$. Total $= {total}$.",
            "Problem Solving",
        )

    builders = {
        "easy": [easy_arith_tn, easy_geom_tn, easy_quad_second_diff, easy_find_diff_or_ratio, easy_sigma_short],
        "medium": [med_arith_sn, med_geom_sn, med_sum_to_infinity, med_quad_general_term, med_which_term, med_first_term_gt_or_lt, med_geom_sigma_eval],
        "hard": [hard_solve_n_from_sn, hard_convergence_interval, hard_sn_to_tn, hard_quad_extremum_or_value, hard_simultaneous_arith_or_geom, hard_mixed_even_odd_series],
    }
    run_balanced_builders(builders, targets, counts, rng)

    os.makedirs("dataset/grade12/mathematics", exist_ok=True)
    output_path = "dataset/grade12/mathematics/paper1_sequences.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    generate_math_sequences()
