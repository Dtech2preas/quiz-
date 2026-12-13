import math
import os
import random
import sys
from fractions import Fraction

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import Math10BankBuilder, fmt_coeff, fmt_linear, fmt_num, fmt_signed_const


def _fmt_frac(fr: Fraction) -> str:
    if fr.denominator == 1:
        return str(fr.numerator)
    if fr.numerator < 0:
        return f"-\\frac{{{abs(fr.numerator)}}}{{{fr.denominator}}}"
    return f"\\frac{{{fr.numerator}}}{{{fr.denominator}}}"


def generate_math10_analytical_geometry():
    random.seed(10202)
    b = Math10BankBuilder(
        "paper2_math10_analytical_geometry.json",
        "MATH10_P2_ANALYT",
        "Analytical Geometry",
        "paper2",
    )

    # ==========================================================
    # 1. EASY (300): Midpoint Formula, Distance Formula, Gradient Between Two Points
    # ==========================================================
    # 1a. Midpoint of segment AB (100)
    easy_mid = 0
    for x1 in range(-5, 6):
        for y1 in range(-5, 6):
            for dx in [-4, -2, 2, 4, 6]:
                for dy in [-4, -2, 2, 4, 6]:
                    if easy_mid >= 100 or b.done("easy"):
                        break
                    x2, y2 = x1 + dx, y1 + dy
                    mx, my = (x1 + x2) // 2, (y1 + y2) // 2
                    q = f"Calculate the coordinates of the midpoint $M$ of line segment $AB$ joining $A({x1}; {y1})$ and $B({x2}; {y2})$."
                    corr = f"$({mx}; {my})$"
                    wrongs = [
                        f"$({my}; {mx})$" if mx != my else f"$({mx + 2}; {my - 2})$",
                        f"$({x2 - x1}; {y2 - y1})$",
                        f"$({mx + 1}; {my})$",
                        f"$({mx}; {my + 1})$",
                        f"$({-mx}; {my})$" if mx != 0 else f"$({mx + 2}; {my})$",
                        f"$({mx}; {-my})$" if my != 0 else f"$({mx}; {my + 2})$",
                        f"$({x1 + x2}; {y1 + y2})$",
                    ]
                    diag = (
                        {"type": "analytical_geometry", "p1": f"A({x1}; {y1})", "p2": f"B({x2}; {y2})", "midpoint": "M"}
                        if easy_mid % 2 == 0 else None
                    )
                    if b.add_q("easy", "Midpoint Formula", q, corr, wrongs,
                               f"$M = \\left(\\frac{{{x1} + {x2}}}{{2}}; \\frac{{{y1} + {y2}}}{{2}}\\right) = ({mx}; {my})$.",
                               diagram=diag):
                        easy_mid += 1

    # 1b. Exact integer distance between A and B using Pythagorean triples (100)
    easy_dist = 0
    triples = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17)]
    for x1 in range(-4, 5):
        for y1 in range(-4, 5):
            for dx_b, dy_b, d_ans in triples:
                for sx, sy in [(1, 1), (-1, 1), (1, -1)]:
                    if easy_dist >= 100 or b.done("easy"):
                        break
                    dx, dy = dx_b * sx, dy_b * sy
                    x2, y2 = x1 + dx, y1 + dy
                    q = f"Calculate the exact distance between $P({x1}; {y1})$ and $Q({x2}; {y2})$."
                    corr = f"${d_ans}$"
                    wrongs = [
                        f"${abs(dx) + abs(dy)}$",
                        f"${d_ans * d_ans}$",
                        f"${d_ans + 1}$",
                        f"${max(1, d_ans - 1)}$",
                        f"${d_ans + 2}$",
                        f"${abs(dx - dy) if abs(dx - dy) != d_ans else d_ans + 3}$",
                    ]
                    diag = (
                        {"type": "analytical_geometry", "p1": f"P({x1}; {y1})", "p2": f"Q({x2}; {y2})", "midpoint": "PQ"}
                        if easy_dist % 2 == 0 else None
                    )
                    if b.add_q("easy", "Distance Formula", q, corr, wrongs,
                               f"$d = \\sqrt{{({x2} - ({x1}))^2 + ({y2} - ({y1}))^2}} = \\sqrt{{{dx * dx} + {dy * dy}}} = {d_ans}$.",
                               diagram=diag):
                        easy_dist += 1

    # 1c. Gradient between two points (remaining easy -> 300)
    for x1 in range(-4, 4):
        for y1 in range(-5, 5):
            for dx in [1, 2, 3, 4]:
                for dy in [-6, -5, -4, -3, -2, 2, 3, 4, 5, 6]:
                    if b.done("easy"):
                        break
                    x2, y2 = x1 + dx, y1 + dy
                    m_fr = Fraction(dy, dx)
                    q = f"Calculate the gradient of the straight line passing through $A({x1}; {y1})$ and $B({x2}; {y2})$."
                    corr = f"${_fmt_frac(m_fr)}$"
                    inv = Fraction(dx, dy)
                    cands = [inv, -m_fr, -inv, m_fr + 1, m_fr - 1, Fraction(dy + 1, dx), Fraction(dy - 1, dx)]
                    wrongs = [f"${_fmt_frac(w)}$" for w in cands if w != m_fr]
                    b.add_q("easy", "Gradient of a Line", q, corr, wrongs,
                            f"$m = \\frac{{{y2} - ({y1})}}{{{x2} - ({x1})}} = \\frac{{{dy}}}{{{dx}}} = {_fmt_frac(m_fr)}$.")

    # ==========================================================
    # 2. MEDIUM (500): Missing Endpoint from Midpoint, Parallel/Perpendicular Gradients, Collinear k, Line Equations
    # ==========================================================
    # 2a. Missing endpoint B given A and midpoint M (130)
    med_end = 0
    for x1 in range(-5, 6):
        for y1 in range(-5, 6):
            for mx in range(-3, 5):
                for my in range(-3, 5):
                    if med_end >= 130 or b.done("medium"):
                        break
                    x2 = 2 * mx - x1
                    y2 = 2 * my - y1
                    if x2 == x1 and y2 == y1:
                        continue
                    q = f"$M({mx}; {my})$ is the midpoint of $AB$. If $A$ has coordinates $({x1}; {y1})$, determine the coordinates of $B$."
                    corr = f"$({x2}; {y2})$"
                    wrongs = [
                        f"$({y2}; {x2})$" if x2 != y2 else f"$({x2 + 2}; {y2 - 1})$",
                        f"$({(x1 + mx) // 2}; {(y1 + my) // 2})$" if (x1 + mx) % 2 == 0 and (y1 + my) % 2 == 0 else f"$({x2 + 1}; {y2 - 1})$",
                        f"$({-x2}; {y2})$" if x2 != 0 else f"$({x2 + 3}; {y2})$",
                        f"$({x2}; {-y2})$" if y2 != 0 else f"$({x2}; {y2 + 3})$",
                        f"$({x2 + 1}; {y2})$",
                        f"$({x2}; {y2 + 1})$",
                    ]
                    diag = (
                        {"type": "analytical_geometry", "p1": f"A({x1}; {y1})", "p2": "B(x; y)", "midpoint": f"M({mx}; {my})"}
                        if med_end % 2 == 0 else None
                    )
                    if b.add_q("medium", "Midpoint Formula", q, corr, wrongs,
                               f"$\\frac{{{x1} + x_B}}{{2}} = {mx} \\Rightarrow x_B = {x2}$ and $\\frac{{{y1} + y_B}}{{2}} = {my} \\Rightarrow y_B = {y2}$.",
                               diagram=diag):
                        med_end += 1

    # 2b. Perpendicular line equation passing through a point (130)
    med_perp = 0
    for m_given in [Fraction(2, 1), Fraction(3, 1), Fraction(-2, 1), Fraction(1, 2), Fraction(2, 3), Fraction(-3, 2)]:
        m_perp = -1 / m_given
        for x0 in range(-3, 5):
            for y0 in range(-4, 6):
                if med_perp >= 130 or b.done("medium"):
                    break
                c_perp = y0 - m_perp * x0
                if c_perp.denominator != 1 or m_perp.denominator != 1 and m_given.denominator != 1:
                    pass
                # Format y = m_perp * x + c_perp cleanly
                m_str = "" if m_perp == 1 else ("-" if m_perp == -1 else _fmt_frac(m_perp))
                c_str = "" if c_perp == 0 else (f" + {_fmt_frac(c_perp)}" if c_perp > 0 else f" - {_fmt_frac(-c_perp)}")
                mg_str = "" if m_given == 1 else ("-" if m_given == -1 else _fmt_frac(m_given))
                q = (
                    f"Determine the equation of the line perpendicular to $y = {mg_str}x + 3$ "
                    f"passing through $P({x0}; {y0})$."
                )
                corr = f"$y = {m_str}x{c_str}$"
                m_w1 = _fmt_frac(m_given) if abs(m_given) != 1 else ("" if m_given == 1 else "-")
                m_w2 = _fmt_frac(-m_perp) if abs(-m_perp) != 1 else ("" if -m_perp == 1 else "-")
                wrongs = [
                    f"$y = {m_w1}x{c_str}$",
                    f"$y = {m_w2}x{c_str}$",
                    f"$y = {m_str}x + {y0}$" if c_perp != y0 else f"$y = {m_str}x + {y0 + 1}$",
                    f"$y = {m_str}x + {_fmt_frac(c_perp + 1)}$",
                    f"$y = {m_str}x + {_fmt_frac(c_perp - 1)}$",
                    f"$y = {m_str}x + {_fmt_frac(y0 + m_perp * x0)}$" if y0 + m_perp * x0 != c_perp else f"$y = {m_str}x - {abs(c_perp) + 2}$",
                ]
                if b.add_q("medium", "Parallel and Perpendicular Lines", q, corr, wrongs,
                           f"Perpendicular gradient $m_2 = -\\frac{{1}}{{m_1}} = {_fmt_frac(m_perp)}$. Substituting $({x0}; {y0})$ gives $c = {_fmt_frac(c_perp)}$, so {corr}."):
                    med_perp += 1

    # 2c. Collinear points: find k so A, B, C are collinear (remaining medium -> 500)
    for m_v in [-3, -2, -1, 1, 2, 3, 4]:
        for x1 in range(-3, 3):
            for y1 in range(-4, 4):
                for dx1 in [1, 2, 3]:
                    for dx2 in [2, 3, 4]:
                        if b.done("medium"):
                            break
                        x2 = x1 + dx1
                        y2 = y1 + m_v * dx1
                        x3 = x2 + dx2
                        k_ans = y2 + m_v * dx2
                        q = f"Points $A({x1}; {y1})$, $B({x2}; {y2})$, and $C({x3}; k)$ are collinear. Calculate the value of $k$."
                        corr = f"$k = {k_ans}$"
                        wrongs = [f"$k = {k_ans + o}$" for o in [-4, -2, -1, 1, 2, 3, 5] if k_ans + o != k_ans]
                        b.add_q("medium", "Collinear Points", q, corr, wrongs,
                                f"Set $m_{{AB}} = m_{{BC}}$: $\\frac{{{y2} - ({y1})}}{{{x2} - ({x1})}} = {m_v} = \\frac{{k - ({y2})}}{{{x3} - ({x2})}} \\Rightarrow k = {k_ans}$.")

    # ==========================================================
    # 3. HARD (200): 4th Vertex of Parallelogram, Triangle Area/Right-Angle Check via Coordinates
    # ==========================================================
    # 3a. Fourth vertex D of parallelogram ABCD (midpoint of diagonals AC = midpoint of BD) (120)
    hard_par = 0
    for ax in range(-3, 4):
        for ay in range(-3, 4):
            for bx in range(ax + 2, ax + 6):
                for by in [-2, 0, 2, 4]:
                    for cx in range(bx + 1, bx + 5):
                        for cy in [by + 2, by + 4]:
                            if hard_par >= 120 or b.done("hard"):
                                break
                            # Parallelogram ABCD => D = A + C - B
                            dx = ax + cx - bx
                            dy = ay + cy - by
                            if (dx, dy) in ((ax, ay), (bx, by), (cx, cy)):
                                continue
                            q = (
                                f"$ABCD$ is a parallelogram with vertices $A({ax}; {ay})$, $B({bx}; {by})$, and $C({cx}; {cy})$. "
                                f"Determine the coordinates of vertex $D$."
                            )
                            corr = f"$({dx}; {dy})$"
                            wrongs = [
                                f"$({dy}; {dx})$" if dx != dy else f"$({dx + 2}; {dy - 1})$",
                                f"$({bx + cx - ax}; {by + cy - ay})$",
                                f"$({ax + bx - cx}; {ay + by - cy})$",
                                f"$({dx + 1}; {dy})$",
                                f"$({dx}; {dy + 1})$",
                                f"$({dx - 1}; {dy + 1})$",
                            ]
                            if b.add_q("hard", "Quadrilaterals on the Plane", q, corr, wrongs,
                                       f"Diagonals $AC$ and $BD$ bisect each other: $D = A + C - B = ({ax}+{cx}-{bx}; {ay}+{cy}-{by}) = ({dx}; {dy})$."):
                                hard_par += 1

    # 3b. Missing coordinate making angle ABC = 90 degrees via m_AB * m_BC = -1 (remaining hard -> 200)
    for ax in range(-3, 4):
        for ay in range(-3, 4):
            for v1x, v1y in [(1, 2), (2, 1), (1, 3), (3, 2), (2, 3)]:
                for k_scale in [1, 2, -1]:
                    if b.done("hard"):
                        break
                    # B = A + (v1x, v1y), perpendicular vector = (-v1y*k_scale, v1x*k_scale)
                    bx, by = ax + v1x, ay + v1y
                    cx = bx - v1y * k_scale
                    cy = by + v1x * k_scale
                    q = (
                        f"In $\\triangle ABC$, vertices are $A({ax}; {ay})$, $B({bx}; {by})$, and $C({cx}; k)$. "
                        f"Determine $k$ so that $\\angle ABC = 90^\\circ$."
                    )
                    corr = f"$k = {cy}$"
                    wrongs = [f"$k = {cy + o}$" for o in [-4, -2, -1, 1, 2, 3, 5] if cy + o != cy]
                    b.add_q("hard", "Perpendicularity in Triangles", q, corr, wrongs,
                            f"$m_{{AB}} = \\frac{{{v1y}}}{{{v1x}}}$, so perpendicular $m_{{BC}} = -\\frac{{{v1x}}}{{{v1y}}}$. Solving $\\frac{{k - ({by})}}{{{cx} - ({bx})}} = -\\frac{{{v1x}}}{{{v1y}}}$ gives $k = {cy}$.")

    b.save()


if __name__ == "__main__":
    generate_math10_analytical_geometry()
