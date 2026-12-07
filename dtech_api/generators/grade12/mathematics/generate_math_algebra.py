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


def generate_math_algebra():
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen_texts = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen_texts, counts, targets, "Algebra, Equations & Inequalities", "Paper 1")
    rng = random.Random(random.getrandbits(64))

    # ---------------- EASY ----------------
    def easy_linear(r):
        a = r.choice([-7, -6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7, 8, 9])
        b = r.randint(-28, 28)
        x = r.randint(-18, 18)
        c = a * x + b
        ans = str(x)
        wrongs = unique_distractors(ans, [str(-x), str(x + 1), str(x - 1), str(x + 2), str(-x + 2), "0"])
        return add_q(
            "easy", "Linear Equations",
            f"Solve for $x$: ${fmt_lin(a, b)} = {c}$",
            ans, wrongs,
            f"${a}x = {c - b} \\implies x = {x}$.",
            "Knowledge",
        )

    def _root_pair(u: int, v: int) -> str:
        a, b = sorted([u, v])
        return f"$x = {a}$ or $x = {b}$"

    def easy_quad_factored(r):
        r1 = r.randint(-14, 14)
        r2 = r.randint(-14, 14)
        if r1 == r2:
            return False
        lo, hi = sorted([r1, r2])
        a1 = r.choice([1, 2, 3, 4, 5])
        term1 = fmt_lin(a1, -a1 * r1) if a1 != 1 else fmt_lin(1, -r1)
        term2 = fmt_lin(1, -r2)
        ans = _root_pair(lo, hi)
        cand_pairs = [
            (-hi, -lo),
            (lo, -hi) if lo != -hi else (lo + 2, hi + 2),
            (-lo, hi) if -lo != hi else (lo - 2, hi - 2),
            (lo + 1, hi - 1) if lo + 1 != hi - 1 else (lo + 2, hi - 1),
            (lo - 1, hi + 1),
            (lo - 2, hi),
        ]
        wrongs = unique_distractors(
            ans,
            [_root_pair(u, v) for u, v in cand_pairs if u != v] + [f"$x = {lo}$ only"],
        )
        if r2 == 0 and a1 == 1:
            eq_lhs = f"{term2}({term1})"
        elif r1 == 0 and a1 == 1:
            eq_lhs = f"{term1}({term2})"
        else:
            eq_lhs = f"({term1})({term2})"
        return add_q(
            "easy", "Quadratic Equations",
            f"Solve for $x$: ${eq_lhs} = 0$",
            ans, wrongs,
            f"Either ${term1} = 0$ giving $x = {r1}$, or ${term2} = 0$ giving $x = {r2}$.",
            "Knowledge",
        )

    def easy_quad_monic(r):
        r1 = r.randint(-14, 14)
        r2 = r.randint(-14, 14)
        if r1 == r2 or r1 == 0 or r2 == 0:
            return False
        b = -(r1 + r2)
        c = r1 * r2
        lo, hi = sorted([r1, r2])
        ans = _root_pair(lo, hi)
        cand_pairs = [
            (-hi, -lo),
            (lo, -hi) if lo != -hi else (lo + 2, hi + 2),
            (-lo, hi) if -lo != hi else (lo - 2, hi - 2),
            (lo - 1, hi + 1),
            (lo + 1, hi - 1) if lo + 1 != hi - 1 else (lo + 2, hi - 1),
            (b, c) if b != c else (b + 1, c),
        ]
        wrongs = unique_distractors(ans, [_root_pair(u, v) for u, v in cand_pairs if u != v])
        return add_q(
            "easy", "Quadratic Equations",
            f"Solve for $x$ by factorisation: ${fmt_quad(1, b, c)} = 0$",
            ans, wrongs,
            f"Factorising gives $(x {'-' if lo >= 0 else '+'} {abs(lo)})(x {'-' if hi >= 0 else '+'} {abs(hi)}) = 0$, so $x = {lo}$ or $x = {hi}$.",
            "Routine Procedures",
        )

    def easy_exponent_simple(r):
        b = r.choice([2, 3, 5, 7])
        m = r.randint(1, 7)
        x_val = r.randint(-7, 8)
        k = r.randint(-9, 9)
        exp_val = m * x_val + k
        if abs(exp_val) > 6:
            return False
        rhs = b ** exp_val if exp_val >= 0 else f"\\frac{{1}}{{{b ** abs(exp_val)}}}"
        ans = str(x_val)
        wrongs = unique_distractors(ans, [str(-x_val), str(x_val + 1), str(x_val - 1), str(exp_val), str(x_val + 2)])
        return add_q(
            "easy", "Exponential Equations",
            f"Solve for $x$: ${b}^{{{fmt_lin(m, k)}}} = {rhs}$",
            ans, wrongs,
            f"Rewrite the right side as ${b}^{{{exp_val}}}$. Equating exponents: ${fmt_lin(m, k)} = {exp_val} \\implies x = {x_val}$.",
            "Knowledge",
        )

    def easy_log_eval(r):
        b = r.choice([2, 3, 4, 5, 6, 7, 8, 9, 10])
        k = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        if b > 5 and abs(k) > 3:
            return False
        arg = b ** k if k >= 0 else f"\\frac{{1}}{{{b ** abs(k)}}}"
        ans = str(k)
        wrongs = unique_distractors(ans, [str(-k), str(k + 1), str(k - 1), str(b), f"\\frac{{1}}{{{max(2, abs(k))}}}"])
        return add_q(
            "easy", "Logarithms",
            f"Determine the exact value of $\\log_{{{b}}}\\left({arg}\\right)$ without a calculator.",
            ans, wrongs,
            f"Since ${b}^{{{k}}} = {arg}$, we have $\\log_{{{b}}}({arg}) = {k}$.",
            "Knowledge",
        )

    def easy_log_solve_x(r):
        b = r.choice([2, 3, 4, 5, 6, 7, 8, 9, 10])
        k = r.choice([-3, -2, -1, 1, 2, 3, 4, 5])
        if b > 5 and abs(k) > 3:
            return False
        if k >= 0:
            x_val = b ** k
            ans, wrongs = numeric_distractors(x_val, decimals=0, allow_negative=False)
            ex = f"$x = {b}^{{{k}}} = {x_val}$."
        else:
            den = b ** abs(k)
            ans = f"${fmt_frac(1, den)}$"
            wrongs = unique_distractors(ans, [f"${-den}$", f"${den}$", f"${fmt_frac(1, den + 1)}$", f"${fmt_frac(-1, den)}$", f"${fmt_frac(1, max(2, den - 1))}$", f"${fmt_frac(k, b)}$"])
            ex = f"$x = {b}^{{{k}}} = {fmt_frac(1, den)}$."
        return add_q(
            "easy", "Logarithms",
            f"Solve for $x$: $\\log_{{{b}}}(x) = {k}$",
            ans, wrongs, ex,
            "Knowledge",
        )

    def easy_surd_simplify(r):
        k = r.randint(2, 7)
        s = r.choice([2, 3, 5, 6, 7])
        c1 = r.randint(1, 5)
        c2 = r.randint(1, 5)
        rad1 = (k * k) * s
        rad2 = (c2 * c2) * s
        ans_coeff = c1 * k + c2
        ans = f"${ans_coeff}\\sqrt{{{s}}}$"
        wrongs = unique_distractors(
            ans,
            [
                f"${ans_coeff - 1}\\sqrt{{{s}}}$",
                f"${ans_coeff + 2}\\sqrt{{{s}}}$",
                f"${max(1, ans_coeff - 2)}\\sqrt{{{s}}}$",
                f"${ans_coeff + k}\\sqrt{{{s}}}$",
                f"${k + c2}\\sqrt{{{s}}}$",
                f"$\\sqrt{{{c1 * rad1 + rad2}}}$",
                f"${ans_coeff}\\sqrt{{{2 * s}}}$",
            ],
        )
        prefix = "" if c1 == 1 else str(c1)
        return add_q(
            "easy", "Surds",
            f"Simplify completely without a calculator: ${prefix}\\sqrt{{{rad1}}} + \\sqrt{{{rad2}}}$",
            ans, wrongs,
            f"${prefix}\\sqrt{{{rad1}}} = {c1 * k}\\sqrt{{{s}}}$ and $\\sqrt{{{rad2}}} = {c2}\\sqrt{{{s}}}$, summing to ${ans_coeff}\\sqrt{{{s}}}$.",
            "Knowledge",
        )

    def easy_linear_ineq(r):
        a = r.choice([-5, -4, -3, -2, 2, 3, 4, 5])
        x_bound = r.randint(-8, 8)
        b = r.randint(-12, 12)
        c = a * x_bound + b
        ineq = r.choice(["<", ">", "\\le", "\\ge"])
        flip = {"<": ">", ">": "<", "\\le": "\\ge", "\\ge": "\\le"}
        final_ineq = flip[ineq] if a < 0 else ineq
        wrong_ineq = flip[final_ineq]
        ans = f"$x {final_ineq} {x_bound}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$x {wrong_ineq} {x_bound}$",
                f"$x {final_ineq} {-x_bound}$",
                f"$x {wrong_ineq} {-x_bound}$",
                f"$x {final_ineq} {x_bound + 1}$",
                f"$x {final_ineq} {x_bound - 1}$",
            ],
        )
        return add_q(
            "easy", "Linear Inequalities",
            f"Solve for $x$: ${fmt_lin(a, b)} {ineq} {c}$",
            ans, wrongs,
            f"Subtract ${b}$ and divide by ${a}${' (reversing the inequality sign)' if a < 0 else ''} to obtain $x {final_ineq} {x_bound}$.",
            "Routine Procedures",
        )

    # ---------------- MEDIUM ----------------
    def med_quad_formula_2dp(r):
        a = r.choice([1, 2, 3, 4])
        b = r.choice([i for i in range(-11, 12) if i != 0])
        c = r.choice([i for i in range(-9, 10) if i != 0])
        disc = b * b - 4 * a * c
        if disc <= 0 or math.isqrt(disc) ** 2 == disc:
            return False
        x1 = (-b - math.sqrt(disc)) / (2 * a)
        x2 = (-b + math.sqrt(disc)) / (2 * a)
        ans = f"$x = {x1:.2f}$ or $x = {x2:.2f}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$x = {-x2:.2f}$ or $x = {-x1:.2f}$",
                f"$x = {x1 + 0.5:.2f}$ or $x = {x2 - 0.5:.2f}$",
                f"$x = {(-b - math.sqrt(disc)) / a:.2f}$ or $x = {(-b + math.sqrt(disc)) / a:.2f}$",
                f"$x = {x1 - 1:.2f}$ or $x = {x2 + 1:.2f}$",
                "No real roots",
            ],
        )
        return add_q(
            "medium", "Quadratic Equations",
            f"Solve for $x$ correct to TWO decimal places: ${fmt_quad(a, b, c)} = 0$",
            ans, wrongs,
            f"Using $x = \\frac{{-b \\pm \\sqrt{{b^2 - 4ac}}}}{{2a}}$ with $\\Delta = {disc}$ gives $x = {x1:.2f}$ or $x = {x2:.2f}$.",
            "Routine Procedures",
        )

    def med_quad_ineq(r):
        r1 = r.randint(-8, 4)
        r2 = r1 + r.randint(2, 8)
        lead = r.choice([1, 2])
        b = -lead * (r1 + r2)
        c = lead * r1 * r2
        sign_mode = r.choice(["\\le", "<", "\\ge", ">"])
        if sign_mode in ("\\le", "<"):
            ans = f"${r1} {sign_mode} x {sign_mode} {r2}$"
            bad_out = f"$x {sign_mode} {r1}$ or $x {'>' if sign_mode == '<' else '\\ge'} {r2}$"
            strict_alt = "<" if sign_mode == "\\le" else "\\le"
            wrongs = unique_distractors(
                ans,
                [
                    bad_out,
                    f"${-r2} {sign_mode} x {sign_mode} {-r1}$",
                    f"${r1} {strict_alt} x {strict_alt} {r2}$",
                    f"$x {'>' if sign_mode == '<' else '\\ge'} {r2}$",
                    f"$x {sign_mode} {r1}$",
                ],
            )
            explain = f"Critical values $x = {r1}$ and $x = {r2}$. Since the parabola opens upwards, the expression is ${sign_mode} 0$ between the roots."
        else:
            op_lo = "<" if sign_mode == ">" else "\\le"
            op_sw = "\\le" if sign_mode == ">" else "<"
            ans = f"$x {op_lo} {r1}$ or $x {sign_mode} {r2}$"
            wrongs = unique_distractors(
                ans,
                [
                    f"${r1} {op_lo} x {op_lo} {r2}$",
                    f"$x {op_lo} {-r2}$ or $x {sign_mode} {-r1}$",
                    f"$x {op_sw} {r1}$ or $x {'>' if sign_mode == '\\ge' else '\\ge'} {r2}$",
                    f"$x {sign_mode} {r2}$",
                    f"$x {op_lo} {r1}$",
                ],
            )
            explain = f"Critical values $x = {r1}$ and $x = {r2}$. Since the parabola opens upwards, values lie outside the roots."
        return add_q(
            "medium", "Quadratic Inequalities",
            f"Solve for $x$: ${fmt_quad(lead, b, c)} {sign_mode} 0$",
            ans, wrongs, explain, "Routine Procedures",
        )

    def med_surd_eq(r):
        # sqrt(a*x + b) = x + c  =>  x^2 + (2c - a)x + (c^2 - b) = 0
        valid_x = r.randint(1, 9)
        extra_x = r.randint(-8, 0)
        c = r.randint(-valid_x + 1, -extra_x - 1) if -extra_x - 1 >= -valid_x + 1 else 0
        if valid_x + c < 0 or extra_x + c >= 0:
            return False
        a = 2 * c + valid_x + extra_x
        b = c * c - valid_x * extra_x
        if a <= 0:
            return False
        if a * valid_x + b < 0 or abs(math.sqrt(a * valid_x + b) - (valid_x + c)) > 1e-9:
            return False
        ans = f"$x = {valid_x}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$x = {valid_x}$ or $x = {extra_x}$",
                f"$x = {extra_x}$",
                f"$x = {-valid_x}$",
                f"$x = {valid_x + 1}$",
                "No solution",
            ],
        )
        return add_q(
            "medium", "Equations with Surds",
            f"Solve for $x$: $\\sqrt{{{fmt_lin(a, b)}}} = {fmt_lin(1, c)}$",
            ans, wrongs,
            f"Squaring gives $x^2 - {valid_x + extra_x}x + {valid_x * extra_x} = 0$, so $x = {valid_x}$ or $x = {extra_x}$. Checking $x + ({c}) \\ge 0$ rejects $x = {extra_x}$, leaving $x = {valid_x}$.",
            "Complex Procedures",
        )

    def med_exp_common_factor(r):
        b = r.choice([2, 3, 5])
        s = r.choice([1, 2])
        c1 = r.choice([1, 2, 3])
        c2 = r.choice([1, 2, 3, 4])
        factor = c1 * (b ** s) + c2
        if factor == 0:
            return False
        x_val = r.randint(-2, 4)
        k = r.randint(-2, 2)
        rhs = factor * (b ** (x_val + k))
        if isinstance(rhs, float) or rhs != int(rhs) or rhs <= 0:
            return False
        rhs = int(rhs)
        t1 = f"{'' if c1 == 1 else str(c1) + ' \\cdot '}{b}^{{{fmt_lin(1, k + s)}}}"
        t2 = f"{'' if c2 == 1 else str(c2) + ' \\cdot '}{b}^{{{fmt_lin(1, k)}}}"
        ans = str(x_val)
        wrongs = unique_distractors(ans, [str(-x_val), str(x_val + 1), str(x_val - 1), str(x_val + s), str(x_val - s)])
        return add_q(
            "medium", "Exponential Equations",
            f"Solve for $x$: ${t1} + {t2} = {rhs}$",
            ans, wrongs,
            f"Factor out ${b}^{{{fmt_lin(1, k)}}}$: ${b}^{{{fmt_lin(1, k)}}}({c1}\\cdot{b}^{{{s}}} + {c2}) = {rhs} \\implies {b}^{{{fmt_lin(1, k)}}} = {b ** (x_val + k)} \\implies x = {x_val}$.",
            "Complex Procedures",
        )

    def med_nature_roots_disc(r):
        a = r.choice([1, 2, 3, 4])
        b = r.randint(-10, 10)
        c = r.randint(-8, 12)
        if b == 0 or c == 0:
            return False
        disc = b * b - 4 * a * c
        if disc < 0:
            ans = "Non-real (imaginary) roots"
        elif disc == 0:
            ans = "Real and equal roots"
        elif math.isqrt(disc) ** 2 == disc:
            ans = "Real, rational and unequal roots"
        else:
            ans = "Real, irrational and unequal roots"
        wrongs = unique_distractors(
            ans,
            [
                "Non-real (imaginary) roots",
                "Real and equal roots",
                "Real, rational and unequal roots",
                "Real, irrational and unequal roots",
                "Real and negative roots only",
                "Complex conjugate and equal roots",
            ],
        )
        return add_q(
            "medium", "Nature of Roots",
            f"Without solving the equation, determine the nature of the roots of ${fmt_quad(a, b, c)} = 0$.",
            ans, wrongs,
            f"$\\Delta = b^2 - 4ac = ({b})^2 - 4({a})({c}) = {disc}$, hence {ans.lower()}.",
            "Routine Procedures",
        )

    def med_completing_square(r):
        a = r.choice([1, 2, 3, -1, -2, -3])
        p = r.randint(-9, 9)
        q = r.randint(-18, 18)
        if p == 0:
            return False
        # a(x - p)^2 + q = ax^2 - 2ap x + a p^2 + q
        b = -2 * a * p
        c = a * p * p + q
        kind = "minimum" if a > 0 else "maximum"
        ans, wrongs = numeric_distractors(q, decimals=0)
        return add_q(
            "medium", "Completing the Square",
            f"Determine the {kind} value of $f(x) = {fmt_quad(a, b, c)}$.",
            ans, wrongs,
            f"Completing the square gives $f(x) = {'' if a == 1 else '-' if a == -1 else a}(x {'-' if p > 0 else '+'} {abs(p)})^2 {'+' if q >= 0 else '-'} {abs(q)}$, so the {kind} value is ${q}$.",
            "Routine Procedures",
        )

    def med_log_equation(r):
        b = r.choice([2, 3, 5])
        x_val = r.randint(1, 10)
        shift = r.randint(-x_val + 1, 8)
        k = r.randint(1, 3)
        rhs_pow = k
        # log_b(a*x + shift) = k  =>  a*x + shift = b^k
        a = r.choice([1, 2, 3])
        c_rhs = b ** rhs_pow
        const = c_rhs - a * x_val
        ans = str(x_val)
        wrongs = unique_distractors(ans, [str(x_val + 1), str(x_val - 1), str(-x_val), str(c_rhs), str(x_val + k)])
        return add_q(
            "medium", "Logarithmic Equations",
            f"Solve for $x$: $\\log_{{{b}}}({fmt_lin(a, const)}) = {rhs_pow}$",
            ans, wrongs,
            f"Rewriting in exponential form: ${fmt_lin(a, const)} = {b}^{{{rhs_pow}}} = {c_rhs} \\implies x = {x_val}$.",
            "Routine Procedures",
        )

    # ---------------- HARD ----------------
    def hard_simultaneous(r):
        # y = mx + c and x^2 + axy + by^2 = d -> generate 2 distinct integer solutions first
        x1 = r.randint(-5, 5)
        y1 = r.randint(-5, 5)
        x2 = r.randint(-5, 5)
        if x1 == x2:
            return False
        m = r.choice([-2, -1, 1, 2, 3])
        c = y1 - m * x1
        y2 = m * x2 + c
        # Use parabola x^2 + px + q = y (equivalently y = x^2 + px + q) combined with y = mx + c
        # Choose quadratic coefficients so x1, x2 are roots of x^2 + px + q - (mx + c) = 0
        # i.e. (x - x1)(x - x2) + mx + c = y
        p = -(x1 + x2) + m
        q = x1 * x2 + c
        if p == 0 or q == 0:
            return False
        sols = sorted([(x1, y1), (x2, y2)])
        ans = f"$({sols[0][0]}; {sols[0][1]})$ and $({sols[1][0]}; {sols[1][1]})$"
        wrongs = unique_distractors(
            ans,
            [
                f"$({-sols[0][0]}; {sols[0][1]})$ and $({-sols[1][0]}; {sols[1][1]})$",
                f"$({sols[0][1]}; {sols[0][0]})$ and $({sols[1][1]}; {sols[1][0]})$",
                f"$({sols[0][0]}; {-sols[0][1]})$ and $({sols[1][0]}; {-sols[1][1]})$",
                f"$({sols[0][0] + 1}; {sols[0][1]})$ and $({sols[1][0] - 1}; {sols[1][1]})$",
                f"$({sols[0][0]}; {sols[0][1] + 2})$ and $({sols[1][0]}; {sols[1][1] - 2})$",
            ],
        )
        return add_q(
            "hard", "Simultaneous Equations",
            f"Solve simultaneously for $x$ and $y$: $y = {fmt_lin(m, c)}$ and $y = {fmt_quad(1, p, q)}$",
            ans, wrongs,
            f"Equating gives ${fmt_quad(1, -(x1 + x2), x1 * x2)} = 0$, yielding $x = {x1}$ or $x = {x2}$, with corresponding $y$ values giving {ans}.",
            "Complex Procedures",
        )

    def hard_k_substitution_exp(r):
        base = r.choice([2, 3, 5, 7])
        e1 = r.randint(0, 3)
        e2 = r.randint(-2, 3)
        if base >= 5 and (e1 > 2 or e2 > 2 or e2 < -1):
            return False
        if e1 == e2:
            e2 += 1
        k1 = base ** e1 if e1 >= 0 else 1 / (base ** abs(e1))
        k2 = base ** e2 if e2 >= 0 else 1 / (base ** abs(e2))
        if e2 < 0:
            # Make coefficients integers: multiply out denominator
            den = base ** abs(e2)
            A = den
            B = -int(round(den * (k1 + k2)))
            C = int(round(den * k1 * k2))
        else:
            A = 1
            B = -int(k1 + k2)
            C = int(k1 * k2)
        if B == 0 or C == 0:
            return False
        lo, hi = sorted([e1, e2])
        ans = f"$x = {lo}$ or $x = {hi}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$x = {lo}$ only",
                f"$x = {hi}$ only",
                f"$x = {-hi}$ or $x = {-lo}$",
                f"$x = {lo + 2}$ or $x = {hi + 2}$",
                f"$x = {lo - 1}$ or $x = {hi + 1}$",
                f"$x = {lo + 1}$ or $x = {hi - 1}$",
            ],
        )
        expr = fmt_quad(A, B, C, var="k").replace("k^2", f"{base}^{{2x}}").replace("k", f"{base}^x")
        return add_q(
            "hard", "k-Substitution Exponentials",
            f"Solve for $x$: ${expr} = 0$",
            ans, wrongs,
            f"Let $k = {base}^x > 0$. Factorising ${fmt_quad(A, B, C, 'k')} = 0$ gives $k = {base}^{{{lo}}}$ or $k = {base}^{{{hi}}}$, hence $x = {lo}$ or $x = {hi}$.",
            "Complex Procedures",
        )

    def hard_nature_roots_k(r):
        # x^2 + bx + (c - k) = 0 -> equal roots or non-real roots
        # Choose a = 1, b even = 2m so Δ = 4m^2 - 4(c - k) = 4(k + m^2 - c)
        m = r.choice([-5, -4, -3, -2, 2, 3, 4, 5])
        b = 2 * m
        c = r.randint(-8, 12)
        k_crit = c - m * m
        mode = r.choice(["equal", "non_real", "real_distinct"])
        if mode == "equal":
            ans = f"$k = {k_crit}$"
            wrongs = unique_distractors(
                ans,
                [f"$k = {-k_crit}$", f"$k > {k_crit}$", f"$k < {k_crit}$", f"$k = {k_crit + 4}$", f"$k = {m * m}$"],
            )
            q_tail = "equal roots"
            ex = f"Set $\\Delta = b^2 - 4ac = ({b})^2 - 4(1)({c} - k) = 0 \\implies 4({m*m} - {c} + k) = 0 \\implies k = {k_crit}$."
        elif mode == "non_real":
            ans = f"$k < {k_crit}$"
            wrongs = unique_distractors(
                ans,
                [f"$k > {k_crit}$", f"$k \\le {k_crit}$", f"$k < {-k_crit}$", f"$k > {-k_crit}$", f"$k = {k_crit}$"],
            )
            q_tail = "non-real roots"
            ex = f"For non-real roots, $\\Delta < 0 \\implies {4*m*m} - 4({c} - k) < 0 \\implies k < {k_crit}$."
        else:
            ans = f"$k > {k_crit}$"
            wrongs = unique_distractors(
                ans,
                [f"$k < {k_crit}$", f"$k \\ge {k_crit}$", f"$k > {-k_crit}$", f"$k < {-k_crit}$", f"$k = {k_crit}$"],
            )
            q_tail = "two distinct real roots"
            ex = f"For two distinct real roots, $\\Delta > 0 \\implies {4*m*m} - 4({c} - k) > 0 \\implies k > {k_crit}$."
        return add_q(
            "hard", "Nature of Roots",
            f"Determine the value(s) of $k$ for which the equation $x^2 {'+' if b > 0 else '-'} {abs(b)}x + {c} = k$ has {q_tail}.",
            ans, wrongs, ex, "Problem Solving",
        )

    def hard_rational_ineq_or_power(r):
        # (x - a)^2 (x - b) >= 0 or <= 0 with a != b
        a = r.randint(-6, 6)
        b = r.randint(-6, 6)
        if a == b:
            return False
        mode = r.choice(["\\ge", "\\le"])
        if mode == "\\ge":
            if a < b:
                ans = f"$x \\ge {b}$ or $x = {a}$"
            else:
                ans = f"$x \\ge {b}$"
            wrongs = unique_distractors(
                ans,
                [
                    f"$x \\ge {b}$" if a < b else f"$x \\ge {b}$ or $x = {a}$",
                    f"$x \\le {b}$",
                    f"${min(a,b)} \\le x \\le {max(a,b)}$",
                    f"$x > {b}$",
                    f"$x \\le {a}$ or $x \\ge {b}$",
                ],
            )
            exp_note = f"$(x {'-' if a >= 0 else '+'} {abs(a)})^2 \\ge 0$ for all real $x$ and equals $0$ at $x = {a}$, so we require $x - ({b}) \\ge 0$ or $x = {a}$."
        else:
            if a > b:
                ans = f"$x \\le {b}$ or $x = {a}$"
            else:
                ans = f"$x \\le {b}$"
            wrongs = unique_distractors(
                ans,
                [
                    f"$x \\le {b}$" if a > b else f"$x \\le {b}$ or $x = {a}$",
                    f"$x \\ge {b}$",
                    f"${min(a,b)} \\le x \\le {max(a,b)}$",
                    f"$x < {b}$",
                    f"$x \\le {b}$ or $x \\ge {a}$",
                ],
            )
            exp_note = f"$(x {'-' if a >= 0 else '+'} {abs(a)})^2 \\ge 0$ always, so the product is $\\le 0$ when $x \\le {b}$ or $x = {a}$."
        sa = f"x {'-' if a >= 0 else '+'} {abs(a)}" if a != 0 else "x"
        sb = f"x {'-' if b >= 0 else '+'} {abs(b)}" if b != 0 else "x"
        return add_q(
            "hard", "Higher-Order Inequalities",
            f"Solve for $x$: $({sa})^2({sb}) {mode} 0$",
            ans, wrongs, exp_note, "Problem Solving",
        )

    def hard_exp_rational_roots(r):
        # Solve x^(m/n) = k  (rational exponent)
        x_base = r.choice([2, 3, 4, 5, 6, 7])
        den = r.choice([2, 3, 4])
        num = r.choice([1, 2, 3, 5])
        if num == den or math.gcd(num, den) != 1 or (x_base > 4 and den > 3):
            return False
        x_val = x_base ** den
        rhs = x_base ** num
        ans = f"$x = {x_val}$" if den % 2 == 1 or num % 2 == 1 else f"$x = \\pm {x_val}$"
        wrongs = unique_distractors(
            ans,
            [
                f"$x = {rhs ** den}$",
                f"$x = {x_base ** (num + 1)}$",
                f"$x = {x_val + 1}$",
                f"$x = {-x_val}$",
                f"$x = {fmt_frac(rhs * den, num)}$",
            ],
        )
        return add_q(
            "hard", "Exponential Equations",
            f"Solve for $x$: $x^{{\\frac{{{num}}}{{{den}}}}} = {rhs}$",
            ans, wrongs,
            f"Raise both sides to the reciprocal power $\\frac{{{den}}}{{{num}}}$: $x = {rhs}^{{\\frac{{{den}}}{{{num}}}}} = {x_val}$.",
            "Complex Procedures",
        )

    builders = {
        "easy": [easy_linear, easy_quad_factored, easy_quad_monic, easy_exponent_simple, easy_log_eval, easy_log_solve_x, easy_surd_simplify, easy_linear_ineq],
        "medium": [med_quad_formula_2dp, med_quad_ineq, med_surd_eq, med_exp_common_factor, med_nature_roots_disc, med_completing_square, med_log_equation],
        "hard": [hard_simultaneous, hard_k_substitution_exp, hard_nature_roots_k, hard_rational_ineq_or_power, hard_exp_rational_roots],
    }
    run_balanced_builders(builders, targets, counts, rng)

    os.makedirs("dataset/grade12/mathematics", exist_ok=True)
    output_path = "dataset/grade12/mathematics/paper1_algebra.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    generate_math_algebra()
