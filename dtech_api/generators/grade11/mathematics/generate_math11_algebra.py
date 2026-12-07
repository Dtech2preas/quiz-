import math
import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math11_common import Math11BankBuilder


def _fmt_quad(a, b_coef, c):
    a_str = "" if a == 1 else ("-" if a == -1 else str(a))
    b_str = f" + {b_coef}x" if b_coef > 1 else (f" - {abs(b_coef)}x" if b_coef < -1 else (" + x" if b_coef == 1 else (" - x" if b_coef == -1 else "")))
    c_str = f" + {c}" if c > 0 else (f" - {abs(c)}" if c < 0 else "")
    return f"{a_str}x^2{b_str}{c_str}"


def generate_math11_algebra():
    random.seed(11101)
    b = Math11BankBuilder(
        "paper1_math11_algebra.json",
        "MATH11_P1_ALG",
        "Algebra, Equations and Inequalities",
        "paper1",
    )

    # ==========================================================
    # 1. EASY (300): Exponents (Laws, Negative & Rational), Surds, Linear/Factored Quadratics
    # ==========================================================
    # 1a. Exponent laws: multiplication, division & power of a power (90)
    easy_exp = 0
    for base in [2, 3, 5, 7, 10]:
        for m in range(2, 9):
            for n in range(1, 7):
                if easy_exp >= 90 or b.done("easy"):
                    break
                if (m + n) % 2 == 0:
                    ans = m + n
                    q = f"Simplify using exponent laws: ${base}^{{{m}}} \\times {base}^{{{n}}}$"
                    corr = f"${base}^{{{ans}}}$"
                    wrongs = [f"${base}^{{{m * n}}}$", f"${base}^{{{abs(m - n) + 1}}}$", f"${base * 2}^{{{ans}}}$", f"${base}^{{{ans + 1}}}$", f"${base}^{{{ans - 1}}}$", f"${base}^{{{m + n + 2}}}$", f"${base * base}^{{{m}}}$"]
                    expl = f"Add exponents for same base: ${base}^{{{m}+{n}}} = {base}^{{{ans}}}$."
                else:
                    ans = m * n
                    q = f"Simplify: $({base}^{{{m}}})^{{{n}}}$"
                    corr = f"${base}^{{{ans}}}$"
                    wrongs = [f"${base}^{{{m + n}}}$", f"${base}^{{{ans + 1}}}$", f"${base}^{{{max(1, ans - 1)}}}$", f"${base * n}^{{{m}}}$", f"${base}^{{{ans + 2}}}$", f"${base}^{{{m + 2}}}$"]
                    expl = f"Multiply exponents: $({base}^{{{m}}})^{{{n}}} = {base}^{{{m}\\times {n}}} = {base}^{{{ans}}}$."
                if b.add_q("easy", "Exponents", q, corr, wrongs, expl):
                    easy_exp += 1

    # 1b. Rational exponents a^(m/n) evaluation (70)
    easy_rat = 0
    for base in [2, 3, 4, 5]:
        for den in [2, 3]:
            for num in [1, 2, 3, 4]:
                if easy_rat >= 70 or b.done("easy"):
                    break
                if num % den == 0:
                    continue
                rad = base ** den
                ans = base ** num
                q = f"Evaluate without a calculator: ${rad}^{{\\frac{{{num}}}{{{den}}}}}$"
                corr = f"${ans}$"
                wrongs = [f"${ans + o}$" for o in [-4, -2, -1, 1, 2, 4, 6] if ans + o > 0 and ans + o != ans]
                if len(wrongs) < 6:
                    wrongs.extend([f"${rad * num}$", f"${base * den}$"])
                if b.add_q("easy", "Rational Exponents", q, corr, wrongs,
                           f"${rad}^{{{num}/{den}}} = (\\sqrt[{den}]{{{rad}}})^{{{num}}} = {base}^{{{num}}} = {ans}$."):
                    easy_rat += 1

    # 1c. Surd simplification (70)
    easy_surd = 0
    for k in [2, 3, 5, 6, 7, 10, 11]:
        for a in range(2, 12):
            if easy_surd >= 70 or b.done("easy"):
                break
            rad = a * a * k
            q = f"Simplify the surd $\\sqrt{{{rad}}}$ into simplest surd form."
            corr = f"${a}\\sqrt{{{k}}}$"
            wrongs = [f"${k}\\sqrt{{{a}}}$", f"${a * a}\\sqrt{{{k}}}$", f"${a + 1}\\sqrt{{{k}}}$", f"${max(1, a - 1)}\\sqrt{{{k}}}$", f"${a}\\sqrt{{{k + 1}}}$", f"${a}\\sqrt{{{k * 2}}}$", f"${2 * a}\\sqrt{{{k}}}$"]
            if b.add_q("easy", "Surds", q, corr, wrongs, f"$\\sqrt{{{rad}}} = \\sqrt{{{a*a} \\times {k}}} = {a}\\sqrt{{{k}}}$."):
                easy_surd += 1

    # 1d. Factored quadratic equations (remaining easy)
    for r1 in range(-8, 9):
        for r2 in range(r1 + 1, 10):
            if b.done("easy"):
                break
            f1 = f"x - {r1}" if r1 > 0 else (f"x + {abs(r1)}" if r1 < 0 else "x")
            f2 = f"x - {r2}" if r2 > 0 else (f"x + {abs(r2)}" if r2 < 0 else "x")
            q = f"Solve for $x$: $({f1})({f2}) = 0$"
            corr = f"$x = {r1}$ or $x = {r2}$"
            wrongs = [
                f"$x = {-r1}$ or $x = {-r2}$",
                f"$x = {r1}$ or $x = {-r2}$",
                f"$x = {-r1}$ or $x = {r2}$",
                f"$x = {r1 + 1}$ or $x = {r2}$",
                f"$x = {r1}$ or $x = {r2 + 1}$",
                f"$x = {r1 + r2}$ or $x = {r1 * r2}$",
                f"$x = {r1 - 1}$ or $x = {r2 + 1}$",
            ]
            b.add_q("easy", "Quadratic Equations", q, corr, wrongs, f"Set each factor to zero: $x = {r1}$ or $x = {r2}$.")

    # ==========================================================
    # 2. MEDIUM (500): Quadratics, Quadratic Inequalities, Exponential Equations, Surd Equations, Rationalising Denominators, Completing the Square
    # ==========================================================
    # 2a. Quadratic equations x^2 + bx + c = 0 (100)
    med_quad = 0
    for r1 in range(-9, 10):
        for r2 in range(r1 + 1, 10):
            if med_quad >= 100 or b.done("medium"):
                break
            B, C = -(r1 + r2), r1 * r2
            q = f"Solve for $x$: ${_fmt_quad(1, B, C)} = 0$"
            corr = f"$x = {r1}$ or $x = {r2}$"
            wrongs = [
                f"$x = {-r1}$ or $x = {-r2}$",
                f"$x = {r1}$ or $x = {-r2}$",
                f"$x = {-r1}$ or $x = {r2}$",
                f"$x = {r1 + 1}$ or $x = {r2 - 1}$",
                f"$x = {r1 - 1}$ or $x = {r2 + 1}$",
                f"$x = {B}$ or $x = {C}$",
                f"$x = {r1 * 2}$ or $x = {r2}$",
            ]
            if b.add_q("medium", "Quadratic Equations", q, corr, wrongs, f"Factorise into $(x - {r1})(x - {r2}) = 0$, giving $x = {r1}$ or $x = {r2}$.".replace("- -", "+ ")):
                med_quad += 1

    # 2b. Quadratic inequalities (100)
    med_ineq = 0
    for r1 in range(-7, 5):
        for r2 in range(r1 + 2, 9):
            for op in ["\\le 0", "> 0"]:
                if med_ineq >= 100 or b.done("medium"):
                    break
                B, C = -(r1 + r2), r1 * r2
                q = f"Solve the quadratic inequality: ${_fmt_quad(1, B, C)} {op}$"
                if op == "\\le 0":
                    corr = f"${r1} \\le x \\le {r2}$"
                    wrongs = [f"$x \\le {r1}$ or $x \\ge {r2}$", f"${r1} < x < {r2}$", f"${-r2} \\le x \\le {-r1}$", f"$x \\le {-r2}$ or $x \\ge {-r1}$", f"$x \\ge {r1}$", f"$x \\le {r2}$"]
                else:
                    corr = f"$x < {r1}$ or $x > {r2}$"
                    wrongs = [f"${r1} < x < {r2}$", f"${r1} \\le x \\le {r2}$", f"$x \\le {r1}$ or $x \\ge {r2}$", f"$x < {-r2}$ or $x > {-r1}$", f"$x > {r2}$", f"$x < {r1}$"]
                if b.add_q("medium", "Quadratic Inequalities", q, corr, wrongs, f"Critical values are $x = {r1}$ and $x = {r2}$."):
                    med_ineq += 1

    # 2c. Exponential equations (100)
    med_exp = 0
    for base in [2, 3, 5]:
        for m in [1, 2, 3]:
            for c in range(-4, 6):
                for p in range(2, 7):
                    if med_exp >= 100 or b.done("medium"):
                        break
                    rhs = base ** p
                    if (p - c) % m != 0:
                        continue
                    x_val = (p - c) // m
                    lhs_exp = f"{'' if m == 1 else m}x + {c}" if c > 0 else (f"{'' if m == 1 else m}x - {abs(c)}" if c < 0 else f"{'' if m == 1 else m}x")
                    q = f"Solve for $x$: ${base}^{{{lhs_exp}}} = {rhs}$"
                    corr = f"$x = {x_val}$"
                    wrongs = [f"$x = {x_val + o}$" for o in [-3, -2, -1, 1, 2, 3, 4]]
                    if b.add_q("medium", "Exponential Equations", q, corr, wrongs, f"Express ${rhs} = {base}^{{{p}}}$, so ${lhs_exp} = {p} \\Rightarrow x = {x_val}$."):
                        med_exp += 1

    # 2d. Completing the square: a(x + p)^2 + q (100)
    med_comp = 0
    for p in range(-6, 7):
        for q_val in range(-8, 9):
            if p == 0 or med_comp >= 100 or b.done("medium"):
                continue
            B = 2 * p
            C = p * p + q_val
            p_str = f"+ {p}" if p > 0 else f"- {abs(p)}"
            q_str = f"+ {q_val}" if q_val > 0 else (f"- {abs(q_val)}" if q_val < 0 else "")
            q = f"Write ${_fmt_quad(1, B, C)}$ in completed-square form $(x + p)^2 + q$."
            q_part = f" {q_str}" if q_str else ""
            corr = f"$(x {p_str})^2{q_part}$"
            wrongs = [
                f"$(x {'-' if p > 0 else '+'} {abs(p)})^2{q_part}$",
                f"$(x {p_str})^2 {'-' if q_val > 0 else '+'} {abs(q_val) if q_val != 0 else 1}$",
                f"$(x {p_str})^2 + {C}$",
                f"$(x + {B})^2{q_part}$",
                f"$(x {p_str})^2 + {q_val + 2}$",
                f"$(x {p_str})^2 - {abs(q_val) + 3}$",
            ]
            if b.add_q("medium", "Completing the Square", q, corr, wrongs,
                       f"Half of ${B}$ is ${p}$: $(x {p_str})^2 - {p*p} + ({C}) =$ {corr}."):
                med_comp += 1

    # 2e. Surd equations sqrt(ax + b) = c (remaining medium)
    for a in [1, 2, 3, 4, 5]:
        for c_rhs in range(2, 12):
            for x_ans in range(1, 16):
                if b.done("medium"):
                    break
                b_val = c_rhs * c_rhs - a * x_ans
                b_str = f"+ {b_val}" if b_val >= 0 else f"- {abs(b_val)}"
                a_str = "" if a == 1 else str(a)
                q = f"Solve for $x$: $\\sqrt{{{a_str}x {b_str}}} = {c_rhs}$"
                corr = f"$x = {x_ans}$"
                wrongs = [f"$x = {x_ans + o}$" for o in [-4, -2, -1, 1, 2, 3, 5] if x_ans + o != x_ans]
                b.add_q("medium", "Surd Equations", q, corr, wrongs, f"Square both sides: ${a_str}x {b_str} = {c_rhs*c_rhs} \\Rightarrow x = {x_ans}$.")

    # ==========================================================
    # 3. HARD (200): Nature of Roots (find nature & find k), Simultaneous Linear+Quad, Exponential k-substitution
    # ==========================================================
    # 3a. Nature of roots classification (70)
    hard_disc = 0
    all_natures = [
        "Non-real (imaginary) roots",
        "Real and equal roots",
        "Real, rational and unequal roots",
        "Real, irrational and unequal roots",
        "Undefined roots",
        "Real, irrational and equal roots",
        "Infinite solutions",
    ]
    for a in [1, 2, 3]:
        for B in range(-8, 9):
            for c in range(-5, 6):
                if hard_disc >= 70 or b.done("hard"):
                    break
                if B == 0:
                    continue
                delta = B * B - 4 * a * c
                if delta < 0:
                    nature = "Non-real (imaginary) roots"
                elif delta == 0:
                    nature = "Real and equal roots"
                else:
                    sq = int(math.isqrt(delta))
                    nature = "Real, rational and unequal roots" if sq * sq == delta else "Real, irrational and unequal roots"
                q = f"Determine the nature of the roots of ${_fmt_quad(a, B, c)} = 0$."
                wrongs = [n for n in all_natures if n != nature]
                if b.add_q("hard", "Nature of Roots", q, nature, wrongs, f"$\\Delta = ({B})^2 - 4({a})({c}) = {delta}$, giving {nature.lower()}."):
                    hard_disc += 1

    # 3b. Nature of roots: find k for equal roots (Delta = 0) (60)
    hard_k = 0
    for a in [1, 2, 3, 4, 5]:
        for b_root in range(2, 16, 2):
            if hard_k >= 60 or b.done("hard"):
                break
            # a*x^2 + B*x + k = 0 -> B^2 - 4ak = 0 -> let B = 2*a*m -> k = a*m^2
            for m in range(1, 8):
                if hard_k >= 60 or b.done("hard"):
                    break
                B = 2 * a * m
                k_ans = a * m * m
                q = f"For which value of $k$ does the equation ${a if a > 1 else ''}x^2 + {B}x + k = 0$ have equal real roots?"
                corr = f"$k = {k_ans}$"
                wrongs = [f"$k = {k_ans + o}$" for o in [-4, -2, -1, 1, 2, 4, 6] if k_ans + o > 0]
                if b.add_q("hard", "Nature of Roots", q, corr, wrongs,
                           f"For equal roots, $\\Delta = b^2 - 4ac = 0 \\Rightarrow ({B})^2 - 4({a})k = 0 \\Rightarrow k = {k_ans}$."):
                    hard_k += 1

    # 3c. Simultaneous linear + quadratic (remaining hard)
    for x1 in range(-5, 5):
        for x2 in range(x1 + 1, 6):
            for m in [1, 2]:
                for k in range(-4, 5):
                    if b.done("hard"):
                        break
                    p = m - (x1 + x2)
                    q_coef = k + x1 * x2
                    y1 = m * x1 + k
                    y2 = m * x2 + k
                    k_str = f"+ {k}" if k > 0 else (f"- {abs(k)}" if k < 0 else "")
                    m_str = "" if m == 1 else str(m)
                    q_txt = f"Solve simultaneously for $(x; y)$: $y = {m_str}x {k_str}$ and $y = {_fmt_quad(1, p, q_coef)}$."
                    corr = f"$({x1}; {y1})$ and $({x2}; {y2})$"
                    wrongs = [
                        f"$({-x1}; {y1})$ and $({-x2}; {y2})$",
                        f"$({x1}; {-y1})$ and $({x2}; {-y2})$",
                        f"$({y1}; {x1})$ and $({y2}; {x2})$",
                        f"$({x1 + 1}; {y1 + 1})$ and $({x2}; {y2})$",
                        f"$({x1}; {y1})$ and $({x2 + 1}; {y2 - 1})$",
                        f"$({x1}; {y2})$ and $({x2}; {y1})$",
                    ]
                    b.add_q("hard", "Simultaneous Equations", q_txt, corr, wrongs, f"Equating gives $x^2 - ({x1+x2})x + {x1*x2} = 0$, so $x={x1}, y={y1}$ and $x={x2}, y={y2}$.")

    b.save()


if __name__ == "__main__":
    generate_math11_algebra()
