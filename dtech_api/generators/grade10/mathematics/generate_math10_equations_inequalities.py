import math
import os
import random
import sys
from fractions import Fraction

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import Math10BankBuilder, fmt_bin, fmt_coeff, fmt_linear, fmt_signed_const


def _fmt_frac(fr: Fraction) -> str:
    if fr.denominator == 1:
        return str(fr.numerator)
    if fr.numerator < 0:
        return f"-\\frac{{{abs(fr.numerator)}}}{{{fr.denominator}}}"
    return f"\\frac{{{fr.numerator}}}{{{fr.denominator}}}"


def _fmt_quad(a: int, b: int, c: int) -> str:
    parts = []
    if a != 0:
        parts.append(fmt_coeff(a, "x^2", first=True))
    if b != 0:
        parts.append(fmt_coeff(b, "x", first=(a == 0)))
    if c != 0:
        parts.append(fmt_coeff(c, "", first=(a == 0 and b == 0)))
    return "".join(parts) if parts else "0"


def generate_math10_equations_inequalities():
    random.seed(10104)
    b = Math10BankBuilder(
        "paper1_math10_equations_inequalities.json",
        "MATH10_P1_EQN",
        "Equations and Inequalities",
        "paper1",
    )

    # ==========================================================
    # 1. EASY (300): Linear Equations, Basic Quadratic Factoring Equations, Simple Inequalities
    # ==========================================================
    # 1a. Linear equations with variables on both sides / brackets: a(x + p) = b_c*x + rhs (110)
    easy_lin = 0
    for a in [2, 3, 4, 5]:
        for p in [-4, -3, -2, -1, 1, 2, 3, 4]:
            for x_sol in range(-5, 7):
                for b_c in [1, -1, 2]:
                    if easy_lin >= 110 or b.done("easy"):
                        break
                    if a == b_c:
                        continue
                    rhs = a * (x_sol + p) - b_c * x_sol
                    bx_side = fmt_linear(b_c, rhs)
                    q = f"Solve for $x$: ${a}{fmt_bin('x', p)} = {bx_side}$."
                    corr = f"$x = {x_sol}$"
                    wrongs = [f"$x = {x_sol + o}$" for o in [-4, -3, -2, -1, 1, 2, 3] if x_sol + o != x_sol]
                    if b.add_q("easy", "Linear Equations", q, corr, wrongs,
                               f"Expand left side: ${fmt_linear(a, a * p)} = {bx_side} \\Rightarrow {fmt_coeff(a - b_c, 'x', True)} = {rhs - a * p} \\Rightarrow x = {x_sol}$."):
                        easy_lin += 1

    # 1b. Simple monic factorable quadratics: x^2 + Bx + C = 0 (100)
    easy_quad = 0
    for r1 in range(-7, 8):
        for r2 in range(r1 + 1, 8):
            if easy_quad >= 100 or b.done("easy"):
                break
            if r1 == 0 or r2 == 0 or r1 == -r2:
                continue
            B = -(r1 + r2)
            C = r1 * r2
            q = f"Solve for $x$: ${_fmt_quad(1, B, C)} = 0$."
            corr = f"$x = {r1}$ or $x = {r2}$"
            wrongs = [
                f"$x = {-r1}$ or $x = {-r2}$",
                f"$x = {-r1}$ or $x = {r2}$",
                f"$x = {r1}$ or $x = {-r2}$",
                f"$x = {r1 + 1}$ or $x = {r2 - 1}$",
                f"$x = {r1 - 1}$ or $x = {r2 + 1}$",
                f"$x = {r1}$ or $x = 0$",
                f"$x = {r1 + r2}$ or $x = {r1 * r2}$",
            ]
            if b.add_q("easy", "Quadratic Equations", q, corr, wrongs,
                       f"Factorise: ${fmt_bin('x', -r1)}{fmt_bin('x', -r2)} = 0 \\Rightarrow x = {r1}$ or $x = {r2}$."):
                easy_quad += 1

    # 1c. Linear inequalities ax + c < rhs (including sign flip) (remaining easy -> 300)
    for a in [-5, -4, -3, -2, 2, 3, 4, 5]:
        for x_bound in range(-6, 7):
            for c in range(-5, 6):
                if b.done("easy"):
                    break
                if c == 0:
                    continue
                rhs = a * x_bound + c
                ineq = ">" if a > 0 else "<"
                ans_sym = ">"
                q = f"Solve for $x$: ${fmt_linear(a, c)} {ineq} {rhs}$."
                corr = f"$x > {x_bound}$"
                wrongs = [
                    f"$x < {x_bound}$",
                    f"$x \\ge {x_bound}$",
                    f"$x > {-x_bound}$",
                    f"$x < {-x_bound}$",
                    f"$x > {x_bound + 1}$",
                    f"$x > {x_bound - 1}$",
                ]
                note = " Flip inequality sign when dividing by a negative." if a < 0 else ""
                b.add_q("easy", "Linear Inequalities", q, corr, wrongs,
                        f"${fmt_coeff(a, 'x', True)} {ineq} {rhs - c} \\Rightarrow x > {x_bound}$.{note}")

    # ==========================================================
    # 2. MEDIUM (500): Simultaneous Equations, Non-monic Quadratics, Literal Equations, Fraction Linear Eqns
    # ==========================================================
    # 2a. Simultaneous linear equations (150)
    med_sim = 0
    for a1, b1, a2, b2 in [(1, 1, 2, -1), (2, 1, 1, -1), (3, 1, 1, 2), (2, 3, 1, -2), (3, -2, 2, 1)]:
        for xs in range(-4, 6):
            for ys in range(-4, 6):
                if med_sim >= 150 or b.done("medium"):
                    break
                if xs == ys:
                    continue
                c1 = a1 * xs + b1 * ys
                c2 = a2 * xs + b2 * ys
                eq1 = f"{fmt_coeff(a1, 'x', True)}{fmt_coeff(b1, 'y', False)} = {c1}"
                eq2 = f"{fmt_coeff(a2, 'x', True)}{fmt_coeff(b2, 'y', False)} = {c2}"
                q = f"Solve simultaneously for $x$ and $y$: ${eq1}$ and ${eq2}$."
                corr = f"$x = {xs}$ and $y = {ys}$"
                wrongs = [
                    f"$x = {ys}$ and $y = {xs}$",
                    f"$x = {-xs}$ and $y = {ys}$",
                    f"$x = {xs}$ and $y = {-ys}$",
                    f"$x = {xs + 1}$ and $y = {ys}$",
                    f"$x = {xs}$ and $y = {ys - 1}$",
                    f"$x = {xs - 1}$ and $y = {ys + 1}$",
                ]
                if b.add_q("medium", "Simultaneous Linear Equations", q, corr, wrongs,
                           f"Using elimination/substitution gives $x = {xs}$ and $y = {ys}$."):
                    med_sim += 1

    # 2b. Non-monic factorable quadratics: (ax - p)(x - q) = 0 -> rational & integer root (150)
    med_quad = 0
    for a in [2, 3, 5]:
        for p in [-5, -4, -3, -2, -1, 1, 2, 3, 4, 5]:
            for q_r in [-4, -3, -2, -1, 1, 2, 3, 4]:
                if med_quad >= 150 or b.done("medium"):
                    break
                if math.gcd(a, abs(p)) != 1:
                    continue
                r1 = Fraction(p, a)
                if r1 == q_r:
                    continue
                B = -(a * q_r + p)
                C = p * q_r
                q = f"Solve for $x$ by factorisation: ${_fmt_quad(a, B, C)} = 0$."
                corr = f"$x = {_fmt_frac(r1)}$ or $x = {q_r}$"
                wrongs = [
                    f"$x = {_fmt_frac(-r1)}$ or $x = {-q_r}$",
                    f"$x = {_fmt_frac(-r1)}$ or $x = {q_r}$",
                    f"$x = {_fmt_frac(r1)}$ or $x = {-q_r}$",
                    f"$x = {p}$ or $x = {q_r}$",
                    f"$x = {_fmt_frac(Fraction(q_r, a))}$ or $x = {p}$",
                    f"$x = {_fmt_frac(r1 + 1)}$ or $x = {q_r}$",
                ]
                if b.add_q("medium", "Quadratic Equations", q, corr, wrongs,
                           f"Factorise: $({a}x {'-' if p > 0 else '+'} {abs(p)}){fmt_bin('x', -q_r)} = 0 \\Rightarrow x = {_fmt_frac(r1)}$ or $x = {q_r}$."):
                    med_quad += 1

    # 2c. Literal equations (changing the subject of a formula) (50)
    lit_bank = [
        ("v = u + at", "a", "\\frac{v - u}{t}", ["\\frac{u - v}{t}", "\\frac{v + u}{t}", "t(v - u)", "\\frac{v}{t} - u", "\\frac{v - t}{u}", "vt - u"]),
        ("s = ut + \\frac{1}{2}at^2", "a", "\\frac{2(s - ut)}{t^2}", ["\\frac{s - ut}{2t^2}", "\\frac{2s - ut}{t^2}", "\\frac{2(s + ut)}{t^2}", "\\frac{s - ut}{t^2}", "2t^2(s - ut)", "\\frac{2s}{t^2} - u"]),
        ("A = P(1 + in)", "i", "\\frac{A - P}{Pn}", ["\\frac{A + P}{Pn}", "\\frac{A}{Pn} - 1", "\\frac{P - A}{Pn}", "\\frac{A - P}{n}", "Pn(A - P)", "\\frac{A - 1}{Pn}"]),
        ("F = \\frac{9}{5}C + 32", "C", "\\frac{5}{9}(F - 32)", ["\\frac{9}{5}(F - 32)", "\\frac{5}{9}F - 32", "\\frac{5}{9}(F + 32)", "\\frac{F - 32}{9}", "\\frac{5F + 32}{9}", "5(F - 32)"]),
        ("E_k = \\frac{1}{2}mv^2", "m", "\\frac{2E_k}{v^2}", ["\\frac{E_k}{2v^2}", "\\frac{2E_k}{v}", "2E_k v^2", "\\frac{E_k}{v^2}", "\\sqrt{\\frac{2E_k}{m}}", "\\frac{v^2}{2E_k}"]),
        ("V = \\pi r^2 h", "h", "\\frac{V}{\\pi r^2}", ["\\frac{V}{2\\pi r}", "\\pi r^2 V", "\\frac{V}{\\pi r}", "\\frac{\\pi r^2}{V}", "\\sqrt{\\frac{V}{\\pi}}", "\\frac{V}{r^2}"]),
        ("P = 2l + 2b", "l", "\\frac{P - 2b}{2}", ["\\frac{P + 2b}{2}", "\\frac{P}{2} - 2b", "P - b", "\\frac{2b - P}{2}", "2(P - b)", "\\frac{P - b}{2}"]),
        ("y = mx + c", "x", "\\frac{y - c}{m}", ["\\frac{y + c}{m}", "\\frac{c - y}{m}", "\\frac{y}{m} - c", "m(y - c)", "\\frac{y - m}{c}", "\\frac{x - c}{m}"]),
    ]
    for formula, subj, ans, wrs in lit_bank:
        q = f"Make ${subj}$ the subject of the formula: ${formula}$."
        b.add_q("medium", "Literal Equations", q, f"${subj} = {ans}$", [f"${subj} = {w}$" for w in wrs],
                f"Isolate ${subj}$ algebraically to obtain ${subj} = {ans}$.")

    # 2d. Linear equations with fractions (remaining medium -> 500)
    for d1, d2 in [(2, 3), (3, 4), (2, 5), (3, 5), (4, 5), (2, 7), (3, 7), (5, 6)]:
        for x_sol in range(-12, 26):
            for c_off in range(-5, 6):
                if b.done("medium"):
                    break
                # x/d1 + (x + c_off)/d2 = rhs_val
                fr = Fraction(x_sol, d1) + Fraction(x_sol + c_off, d2)
                if fr.denominator != 1:
                    continue
                rhs_v = fr.numerator
                q = f"Solve for $x$: $\\frac{{x}}{{{d1}}} + \\frac{{{fmt_linear(1, c_off)}}}{{{d2}}} = {rhs_v}$."
                corr = f"$x = {x_sol}$"
                wrongs = [f"$x = {x_sol + o}$" for o in [-4, -3, -2, -1, 1, 2, 3] if x_sol + o != x_sol]
                b.add_q("medium", "Fractional Equations", q, corr, wrongs,
                        f"Multiply through by LCD ${d1 * d2}$: ${d2}x + {d1}({fmt_linear(1, c_off)}) = {rhs_v * d1 * d2} \\Rightarrow x = {x_sol}$.")

    # ==========================================================
    # 3. HARD (200): Double Linear Inequalities, Word Problems & Simultaneous Contexts
    # ==========================================================
    # 3a. Compound inequalities: low < ax + c <= high (with negative a) (110)
    hard_ineq = 0
    for a in [-4, -3, -2, 2, 3]:
        for lo in range(-4, 3):
            for hi in range(lo + 2, lo + 7):
                for c in range(-5, 6):
                    if hard_ineq >= 110 or b.done("hard"):
                        break
                    if c == 0:
                        continue
                    v1 = a * lo + c
                    v2 = a * hi + c
                    left_b, right_b = (v1, v2) if a > 0 else (v2, v1)
                    sym_l, sym_r = ("<", "\\le") if a > 0 else ("\\le", "<")
                    q = f"Solve for $x$: ${left_b} {sym_l} {fmt_linear(a, c)} {sym_r} {right_b}$."
                    corr = f"${lo} < x \\le {hi}$"
                    wrongs = [
                        f"${lo} \\le x < {hi}$",
                        f"${-hi} \\le x < {-lo}$",
                        f"${lo - 1} < x \\le {hi + 1}$",
                        f"${lo} < x < {hi}$",
                        f"${lo + 1} < x \\le {hi}$",
                        f"${lo} \\le x \\le {hi}$",
                        f"${v1} < x \\le {v2}$",
                    ]
                    if b.add_q("hard", "Compound Inequalities", q, corr, wrongs,
                               f"Subtract ${c}$ throughout and divide by ${a}$ (reversing inequalities if negative): ${corr}$."):
                        hard_ineq += 1

    # 3b. Contextual word problems (tickets, perimeter, consecutive integers) (remaining hard -> 200)
    for w_val in range(4, 24):
        for diff in [3, 5, 7, 9]:
            if b.done("hard"):
                break
            l_val = w_val + diff
            perim = 2 * (l_val + w_val)
            area = l_val * w_val
            q = f"A rectangular classroom is ${diff}\\text{{ m}}$ longer than it is wide. Its perimeter is ${perim}\\text{{ m}}$. Calculate its length."
            corr = f"${l_val}\\text{{ m}}$"
            wrongs = [f"${l_val + o}\\text{{ m}}$" for o in [-diff, -2, -1, 1, 2, diff, w_val + 1] if l_val + o > 0 and l_val + o != l_val]
            b.add_q("hard", "Word Problems", q, corr, wrongs,
                    f"Let width be $w$. Then $2(w + w + {diff}) = {perim} \\Rightarrow 2w + {diff} = {perim // 2} \\Rightarrow w = {w_val}$, so length $= {l_val}\\text{{ m}}$.")

    for adult_p in [45, 60, 75, 80, 90]:
        for child_p in [25, 30, 40]:
            for n_ad in [8, 12, 15, 20]:
                for n_ch in [10, 14, 18]:
                    if b.done("hard"):
                        break
                    tot_t = n_ad + n_ch
                    tot_r = adult_p * n_ad + child_p * n_ch
                    q = (
                        f"A school concert sold ${tot_t}$ tickets for a total of R${tot_r}$. "
                        f"Adult tickets cost R${adult_p}$ and learner tickets cost R${child_p}$. How many adult tickets were sold?"
                    )
                    corr = f"${n_ad}$"
                    wrongs = [f"${n_ad + o}$" for o in [-4, -2, -1, 1, 2, 4, n_ch - n_ad] if n_ad + o > 0 and n_ad + o != n_ad]
                    b.add_q("hard", "Word Problems", q, corr, wrongs,
                            f"Solve $a + c = {tot_t}$ and ${adult_p}a + {child_p}c = {tot_r}$ simultaneously: $a = {n_ad}$.")

    b.save()


if __name__ == "__main__":
    generate_math10_equations_inequalities()
