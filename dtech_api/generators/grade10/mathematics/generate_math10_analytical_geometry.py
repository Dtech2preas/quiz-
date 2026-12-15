"""Grade 10 Mathematics — Analytical Geometry (Paper 2, CAPS Term 2).

DBE scope: distance between two points, midpoint & unknown endpoint,
gradient & collinearity, parallel & perpendicular gradients, equation of
a straight line y = mx + c, classifying triangles, and finding the 4th
vertex of a parallelogram.
EXCLUDED: angle of inclination (tan theta = m), circle equations, tangents.
"""

import math
import os
import sys
from fractions import Fraction

cur_dir = os.path.dirname(os.path.abspath(__file__))
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import (  # noqa: E402
    CP, K, PS, RP, Math10Bank, coord, fmt_coeff, fmt_fixed, fmt_frac, fmt_linear, fmt_num, fmt_signed_const, m, memo, nonzero, numeric_wrongs, par,
)

bank = Math10Bank(
    "paper2_math10_analytical_geometry.json",
    "MATH10_P2_ANA",
    "Analytical Geometry",
    "paper2",
    term=2,
    default_seed=10202,
)


def _fmt_line_eq(m_val: Fraction, c_val: Fraction) -> str:
    if m_val.denominator == 1:
        mi = m_val.numerator
        m_part = "x" if mi == 1 else ("-x" if mi == -1 else f"{mi}x")
    else:
        m_part = f"{fmt_frac(m_val.numerator, m_val.denominator)}x"
    if c_val == 0:
        return f"y = {m_part}"
    if c_val.denominator == 1:
        ci = c_val.numerator
        c_part = f" + {ci}" if ci > 0 else f" - {abs(ci)}"
    else:
        c_part = f" + {fmt_frac(c_val.numerator, c_val.denominator)}" if c_val > 0 else f" - {fmt_frac(abs(c_val.numerator), c_val.denominator)}"
    return f"y = {m_part}{c_part}"


# ===========================================================================
# EASY (300) — Knowledge & Routine Procedures
# ===========================================================================

@bank.archetype("easy", "Midpoint of a Line Segment", K, visual=True)
def e_midpoint(rng):
    x1 = rng.randint(-9, 9)
    y1 = rng.randint(-9, 9)
    dx = nonzero(rng, -6, 6) * 2
    dy = nonzero(rng, -6, 6) * 2
    x2, y2 = x1 + dx, y1 + dy
    mx, my = (x1 + x2) // 2, (y1 + y2) // 2
    ans = m(coord(mx, my))
    wrongs = [
        m(coord(my, mx)) if mx != my else m(coord(mx + 1, my - 1)),
        m(coord(-mx, my)) if mx != 0 else m(coord(1, my)),
        m(coord(mx, -my)) if my != 0 else m(coord(mx, 1)),
        m(coord((x2 - x1) // 2, (y2 - y1) // 2)),
        m(coord(mx + 1, my)),
        m(coord(mx, my + 1)),
        m(coord(x1 + x2, y1 + y2)),
    ]
    return {
        "q": f"Determine the coordinates of the midpoint $M$ of the line segment joining $A{coord(x1, y1)}$ and $B{coord(x2, y2)}$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Use $M\\left(\\frac{{x_1 + x_2}}{{2}}; \\frac{{y_1 + y_2}}{{2}}\\right)$: $M\\left(\\frac{{{x1} + {par(x2)}}}{{2}}; \\frac{{{y1} + {par(y2)}}}{{2}}\\right)$.",
            f"Simplify to obtain $M{coord(mx, my)}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "analytical_geometry",
            "shape": "segment",
            "p1": f"A{coord(x1, y1)}",
            "p2": f"B{coord(x2, y2)}",
            "midpoint": "M",
        },
    }


@bank.archetype("easy", "Gradient Between Two Points", K)
def e_gradient(rng):
    x1 = rng.randint(-6, 6)
    y1 = rng.randint(-6, 6)
    x2 = nonzero(rng, -6, 8, exclude=[x1])
    y2 = nonzero(rng, -6, 8, exclude=[y1])
    grad = Fraction(y2 - y1, x2 - x1)
    ans = m(fmt_frac(grad.numerator, grad.denominator))
    cands = [
        -grad,
        Fraction(x2 - x1, y2 - y1),
        Fraction(y2 + y1, x2 - x1) if x2 != x1 else Fraction(1, 2),
        grad + 1,
        grad - 1,
        grad + Fraction(1, 2),
    ]
    wrongs = [m(fmt_frac(c.numerator, c.denominator)) for c in cands if c != grad]
    simp_g = fmt_frac(grad.numerator, grad.denominator)
    dy, dx = y2 - y1, x2 - x1
    grad_step = f"\\frac{{{dy}}}{{{dx}}} = {simp_g}" if (dy != grad.numerator or dx != grad.denominator) else simp_g
    return {
        "q": f"Calculate the gradient of the line passing through $P{coord(x1, y1)}$ and $Q{coord(x2, y2)}$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Use $m = \\frac{{y_2 - y_1}}{{x_2 - x_1}}$: $m = \\frac{{{y2} - {par(y1)}}}{{{x2} - {par(x1)}}}$.",
            f"Simplify: $m = {grad_step}$.",
            answer=ans,
        ),
    }


@bank.archetype("easy", "Distance Between Two Points", RP, visual=True)
def e_distance(rng):
    x1 = rng.randint(-6, 6)
    y1 = rng.randint(-6, 6)
    dx, dy = rng.choice([(3, 4), (4, 3), (5, 12), (6, 8), (8, 15)])
    sx = rng.choice([1, -1])
    sy = rng.choice([1, -1])
    x2 = x1 + sx * dx
    y2 = y1 + sy * dy
    dist = int(round(math.hypot(dx, dy)))
    ans = f"{dist} {'unit' if dist == 1 else 'units'}"
    wrongs = [f"{v} {'unit' if v == 1 else 'units'}" for v in [dx + dy, abs(dx - dy), dist + 1, max(1, dist - 1), dist + 2, dist * 2, dx * dy] if v != dist]
    return {
        "q": f"Calculate the length of line segment $AB$ joining $A{coord(x1, y1)}$ and $B{coord(x2, y2)}$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Apply the distance formula $AB = \\sqrt{{(x_2 - x_1)^2 + (y_2 - y_1)^2}}$.",
            f"Substitute: $AB = \\sqrt{{({x2 - x1})^2 + ({y2 - y1})^2}} = \\sqrt{{{dx * dx + dy * dy}}} = {dist}$ {'unit' if dist == 1 else 'units'}.",
            answer=ans,
        ),
        "diagram": {
            "type": "analytical_geometry",
            "shape": "segment",
            "p1": f"A{coord(x1, y1)}",
            "p2": f"B{coord(x2, y2)}",
            "midpoint": "",
        },
    }


@bank.archetype("easy", "Parallel & Perpendicular Gradients", K)
def e_par_perp_grad(rng):
    num = nonzero(rng, -5, 5)
    den = rng.randint(1, 5)
    f = Fraction(num, den)
    kind = rng.choice(["parallel", "perpendicular"])
    target = f if kind == "parallel" else -Fraction(f.denominator, f.numerator)
    ans = m(fmt_frac(target.numerator, target.denominator))
    cands = [-target, Fraction(f.denominator, f.numerator), f + 1, f - 1, target + 1, target - 1, Fraction(num + 1, den)]
    wrongs = [m(fmt_frac(c.numerator, c.denominator)) for c in cands if c != target]
    rule_txt = "Parallel lines have equal gradients ($m_1 = m_2$)." if kind == "parallel" else "Perpendicular lines satisfy $m_1 \\cdot m_2 = -1$."
    return {
        "q": f"A straight line has gradient $m = {fmt_frac(f.numerator, f.denominator)}$. What is the gradient of a line {kind} to it?",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            rule_txt,
            f"Therefore the required gradient is ${fmt_frac(target.numerator, target.denominator)}$.",
            answer=ans,
        ),
    }


# ===========================================================================
# MEDIUM (500) — Routine & Complex Procedures
# ===========================================================================

@bank.archetype("medium", "Find Unknown Endpoint Given Midpoint", RP)
def m_unknown_endpoint(rng):
    x1 = rng.randint(-8, 8)
    y1 = rng.randint(-8, 8)
    mx = rng.randint(-5, 6)
    my = rng.randint(-5, 6)
    x2 = 2 * mx - x1
    y2 = 2 * my - y1
    if (x1, y1) == (x2, y2):
        return None
    ans = m(coord(x2, y2))
    wrongs = [
        m(coord((x1 + mx) // 2, (y1 + my) // 2)),
        m(coord(mx - x1, my - y1)),
        m(coord(-x2, y2)) if x2 != 0 else m(coord(1, y2)),
        m(coord(x2, -y2)) if y2 != 0 else m(coord(x2, 1)),
        m(coord(x2 + 1, y2)),
        m(coord(x2, y2 + 1)),
        m(coord(y2, x2)) if x2 != y2 else m(coord(x2 - 1, y2 + 1)),
    ]
    return {
        "q": f"Point $M{coord(mx, my)}$ is the midpoint of $AB$. If $A{coord(x1, y1)}$ is one endpoint, find the coordinates of $B$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Set $\\frac{{{x1} + x_B}}{{2}} = {mx}$ and $\\frac{{{y1} + y_B}}{{2}} = {my}$.",
            f"Solve: $x_B = 2({mx}) - {par(x1)} = {x2}$ and $y_B = 2({my}) - {par(y1)} = {y2}$, giving $B{coord(x2, y2)}$.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "Equation of Line Through Two Points", RP)
def m_line_two_points(rng):
    m_val = nonzero(rng, -4, 4)
    c_val = nonzero(rng, -8, 8)
    x1 = rng.randint(-4, 2)
    x2 = rng.randint(x1 + 2, x1 + 6)
    y1 = m_val * x1 + c_val
    y2 = m_val * x2 + c_val
    ans = m(_fmt_line_eq(Fraction(m_val), Fraction(c_val)))
    wrongs = [
        m(_fmt_line_eq(Fraction(-m_val), Fraction(c_val))),
        m(_fmt_line_eq(Fraction(m_val), Fraction(-c_val))),
        m(_fmt_line_eq(Fraction(m_val), Fraction(c_val + 2))),
        m(_fmt_line_eq(Fraction(m_val), Fraction(y1))),
        m(_fmt_line_eq(Fraction(m_val + 1 if m_val != -1 else 2), Fraction(c_val))),
        m(_fmt_line_eq(Fraction(m_val - 1 if m_val != 1 else -2), Fraction(c_val))),
    ]
    return {
        "q": f"Determine the equation of the straight line passing through $A{coord(x1, y1)}$ and $B{coord(x2, y2)}$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Calculate the gradient: $m = \\frac{{{y2} - {par(y1)}}}{{{x2} - {par(x1)}}} = {m_val}$.",
            f"Substitute $A{coord(x1, y1)}$ into $y = {fmt_coeff(m_val, 'x', first=True)} + c$: ${y1} = {m_val}({x1}) + c \\implies c = {c_val}$.",
            f"Hence ${ans.strip('$')}$.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "Collinearity (Find Unknown Coordinate)", CP)
def m_collinear_k(rng):
    m_val = nonzero(rng, -3, 3)
    x1 = rng.randint(-4, 0)
    y1 = rng.randint(-5, 5)
    step1 = rng.randint(2, 4)
    step2 = rng.randint(2, 4)
    x2, y2 = x1 + step1, y1 + m_val * step1
    x3, y3 = x2 + step2, y2 + m_val * step2
    ans = m(f"k = {y3}")
    wrongs = [m(f"k = {v}") for v in [y3 + 1, y3 - 1, -y3, y3 + 2, y3 - 2, y3 + m_val, y2] if v != y3]
    return {
        "q": f"The points $A{coord(x1, y1)}$, $B{coord(x2, y2)}$, and $C({x3}; k)$ are collinear. Determine the value of $k$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Collinear points have equal gradients: $m_{{AB}} = \\frac{{{y2} - {par(y1)}}}{{{x2} - {par(x1)}}} = {m_val}$.",
            f"Set $m_{{BC}} = {m_val}$: $\\frac{{k - {par(y2)}}}{{{x3} - {par(x2)}}} = {m_val} \\implies k - {par(y2)} = {m_val * step2} \\implies k = {y3}$.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "Distance with Decimal Rounding (Non-Pythagorean)", RP, visual=True)
def m_distance_decimal(rng):
    x1 = rng.randint(-5, 5)
    y1 = rng.randint(-5, 5)
    dx = rng.randint(2, 8)
    dy = rng.randint(2, 8)
    if math.hypot(dx, dy).is_integer():
        dy += 1
    x2 = x1 + rng.choice([1, -1]) * dx
    y2 = y1 + rng.choice([1, -1]) * dy
    dist = round(math.hypot(dx, dy), 2)
    ans = f"{fmt_fixed(dist, 2)} units"
    wrongs = numeric_wrongs(dist, lambda v: f"{fmt_fixed(v, 2)} units", extra=[round(dx + dy, 2), round(dist + 1.0, 2), round(max(1.0, dist - 1.0), 2)], positive_only=True)
    return {
        "q": f"Calculate the distance between $P{coord(x1, y1)}$ and $Q{coord(x2, y2)}$, correct to TWO decimal places.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Use $PQ = \\sqrt{{({x2} - {par(x1)})^2 + ({y2} - {par(y1)})^2}} = \\sqrt{{{dx * dx} + {dy * dy}}} = \\sqrt{{{dx * dx + dy * dy}}}$.",
            f"Round to two decimal places: $PQ \\approx {ans}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "analytical_geometry",
            "shape": "segment",
            "p1": f"P{coord(x1, y1)}",
            "p2": f"Q{coord(x2, y2)}",
            "midpoint": "",
        },
    }


# ===========================================================================
# HARD (200) — Complex Procedures & Problem-Solving
# ===========================================================================

@bank.archetype("hard", "Perpendicular Line Equation Through a Point", CP)
def h_perp_line_eq(rng):
    m1 = rng.choice([Fraction(1, 2), Fraction(-1, 2), Fraction(1, 3), Fraction(-1, 3), Fraction(2, 1), Fraction(-2, 1)])
    m2 = -Fraction(m1.denominator, m1.numerator)
    x0 = rng.randint(-4, 4)
    y0 = rng.randint(-5, 5)
    c2 = y0 - m2 * x0
    c1 = nonzero(rng, -5, 5)
    eq1 = _fmt_line_eq(m1, Fraction(c1))
    ans = m(_fmt_line_eq(m2, c2))
    wrongs = [
        m(_fmt_line_eq(-m2, c2)),
        m(_fmt_line_eq(m1, y0 - m1 * x0)),
        m(_fmt_line_eq(m2, -c2)) if c2 != 0 else m(_fmt_line_eq(m2, Fraction(2))),
        m(_fmt_line_eq(m2, c2 + 2)),
        m(_fmt_line_eq(m2, c2 - 2)),
        m(_fmt_line_eq(Fraction(m1.denominator, m1.numerator), c2)),
    ]
    return {
        "q": f"Determine the equation of the straight line perpendicular to ${eq1}$ that passes through the point ${coord(x0, y0)}$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"The given line has gradient $m_1 = {fmt_frac(m1.numerator, m1.denominator)}$, so the perpendicular gradient is $m_2 = {fmt_frac(m2.numerator, m2.denominator)}$.",
            f"Substitute ${coord(x0, y0)}$ into $y = m_2 x + c$ to find $c = {fmt_frac(c2.numerator, c2.denominator)}$.",
            f"The required equation is ${ans.strip('$')}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Fourth Vertex of a Parallelogram (Midpoint of Diagonals)", CP)
def h_parallelogram_4th_vertex(rng):
    ax, ay = rng.randint(-5, 3), rng.randint(-5, 3)
    bx, by = ax + rng.randint(3, 7), ay + rng.randint(-2, 3)
    cx, cy = bx + rng.randint(-2, 4), by + rng.randint(3, 7)
    dx, dy = ax + cx - bx, ay + cy - by
    ans = m(coord(dx, dy))
    wrongs = [
        m(coord(ax + bx - cx, ay + by - cy)),
        m(coord(bx + cx - ax, by + cy - ay)),
        m(coord(-dx, dy)) if dx != 0 else m(coord(1, dy)),
        m(coord(dx, -dy)) if dy != 0 else m(coord(dx, 1)),
        m(coord(dx + 1, dy)),
        m(coord(dx, dy + 1)),
        m(coord(dy, dx)) if dx != dy else m(coord(dx - 1, dy + 1)),
    ]
    return {
        "q": (
            f"Vertices $A{coord(ax, ay)}$, $B{coord(bx, by)}$, $C{coord(cx, cy)}$, and $D$ form a parallelogram $ABCD$ "
            f"(in cyclic order). Determine the coordinates of $D$."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"The diagonals $AC$ and $BD$ bisect each other, so $\\text{{Midpoint}}(AC) = \\text{{Midpoint}}(BD)$.",
            f"Equate coordinates: $x_D = {ax} + {par(cx)} - {par(bx)} = {dx}$ and $y_D = {ay} + {par(cy)} - {par(by)} = {dy}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Right-Angled Triangle Coordinate Proof (Find k)", PS)
def h_right_triangle_k(rng):
    # A(x1, y1), B(x2, y2), C(x3, k) right-angled at B -> m_AB * m_BC = -1
    ax, ay = rng.randint(-4, 2), rng.randint(-4, 2)
    dx1 = nonzero(rng, 2, 4)
    dy1 = nonzero(rng, -3, 3)
    bx, by = ax + dx1, ay + dy1
    # Perpendicular vector to (dx1, dy1) is (-dy1, dx1) or (dy1, -dx1)
    s = rng.choice([1, -1])
    cx, cy = bx + s * (-dy1), by + s * dx1
    ans = m(f"k = {cy}")
    wrongs = [m(f"k = {v}") for v in [cy + 1, cy - 1, -cy, cy + 2, cy - 2, by + s * dy1, ay] if v != cy]
    return {
        "q": f"In $\\triangle ABC$, the vertices are $A{coord(ax, ay)}$, $B{coord(bx, by)}$, and $C({cx}; k)$. Find $k$ if $AB \\perp BC$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Find $m_{{AB}} = {fmt_frac(dy1, dx1)}$. Since $AB \\perp BC$, $m_{{BC}} = {fmt_frac(-dx1, dy1)}$.",
            f"Set $\\frac{{k - {par(by)}}}{{{cx - bx}}} = {fmt_frac(-dx1, dy1)}$ and solve for $k$: $k = {cy}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Classify Triangle Using Distance Formula", PS)
def h_classify_triangle(rng):
    # Build an isosceles right-angled or right-angled scalene or equilateral-impossible (isosceles) triangle
    ax, ay = rng.randint(-4, 4), rng.randint(-4, 4)
    kind = rng.choice(["right_isosceles", "right_scalene", "isosceles_only"])
    if kind == "right_isosceles":
        d = rng.randint(2, 5)
        bx, by = ax + d, ay + 1
        cx, cy = ax - 1, ay + d
        ans = "Right-angled isosceles triangle"
    elif kind == "right_scalene":
        bx, by = ax + 3, ay + 4
        cx, cy = ax - 4, ay + 3
        # Check if AB^2 = 25, AC^2 = 25 -> that's isosceles; make AC scaled by 2
        cx, cy = ax - 8, ay + 6
        ans = "Right-angled scalene triangle"
    else:
        d = rng.randint(3, 6)
        h = rng.randint(2, 5)
        if h == d:
            h += 1
        bx, by = ax + 2 * d, ay
        cx, cy = ax + d, ay + h
        ans = "Isosceles (non-right-angled) triangle"
    wrongs = [
        "Right-angled isosceles triangle",
        "Right-angled scalene triangle",
        "Isosceles (non-right-angled) triangle",
        "Equilateral triangle",
        "Scalene acute-angled triangle",
        "Collinear points (no triangle formed)",
        "Obtuse scalene triangle",
    ]
    wrongs = [w for w in wrongs if w != ans]
    ab2 = (bx - ax) ** 2 + (by - ay) ** 2
    bc2 = (cx - bx) ** 2 + (cy - by) ** 2
    ac2 = (cx - ax) ** 2 + (cy - ay) ** 2
    return {
        "q": f"Classify $\\triangle ABC$ with vertices $A{coord(ax, ay)}$, $B{coord(bx, by)}$, and $C{coord(cx, cy)}$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Compute squared side lengths: $AB^2 = {ab2}$, $BC^2 = {bc2}$, and $AC^2 = {ac2}$.",
            f"Compare side lengths and check Pythagoras ($a^2 + b^2 = c^2$): {ans}.",
            answer=ans,
        ),
    }


if __name__ == "__main__":
    bank.save()
