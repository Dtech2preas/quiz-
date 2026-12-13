"""Grade 10 Mathematics — Euclidean Geometry (Paper 2, CAPS Terms 2 & 4).

DBE scope: parallel lines & transversals, triangle angle sums & exterior
angles, congruence (SSS/SAS/AAS/RHS) & similarity ratios, special quadrilateral
properties & equations (with exact-data quadrilateral_angles SVGs), DBE
geometric reason-matching prompts, and the Midpoint Theorem & converse (Term 4,
with proportionality_triangle SVGs).
EXCLUDED: circle geometry theorems (cyclic quads, tangents, chords, subtend).
"""

import os
import sys

cur_dir = os.path.dirname(os.path.abspath(__file__))
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import (  # noqa: E402
    CP, K, PS, RP, Math10Bank, fmt_linear, fmt_num, m, memo, nonzero, numeric_wrongs,
)

bank = Math10Bank(
    "paper2_math10_euclidean_geometry.json",
    "MATH10_P2_EUC",
    "Euclidean Geometry",
    "paper2",
    term=2,
    default_seed=10203,
)


# ===========================================================================
# EASY (300) — Knowledge & Routine Procedures
# ===========================================================================

@bank.archetype("easy", "Parallel Lines & Transversal Angles", K, term=2)
def e_parallel_lines(rng):
    ang = rng.randint(35, 145)
    if ang == 90:
        ang = 72
    rel = rng.choice(["corresponding", "alternate interior", "co-interior"])
    ans_val = ang if rel != "co-interior" else 180 - ang
    ans = m(f"{ans_val}^\\circ")
    wrongs = numeric_wrongs(ans_val, lambda v: m(f"{int(round(v))}^\\circ"), extra=[180 - ans_val, 90 - ang if ang < 90 else ang - 90, ans_val + 10, max(5, ans_val - 10)], positive_only=True, integer=True)
    reason = {"corresponding": "corr angles; AB || CD", "alternate interior": "alt angles; AB || CD", "co-interior": "co-int angles; AB || CD"}[rel]
    return {
        "q": (
            f"Two parallel lines $AB \\parallel CD$ are cut by a transversal $EF$. "
            f"If one angle measures ${ang}^\\circ$, what is the size of its {rel} angle?"
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Identify the parallel-line relationship ({reason}).",
            f"{'Corresponding and alternate angles are equal' if rel != 'co-interior' else 'Co-interior angles sum to 180°'}: answer is ${ans_val}^\\circ$.",
            answer=ans,
        ),
    }


@bank.archetype("easy", "Special Quadrilateral Properties", K, term=2, visual=True)
def e_quad_properties(rng):
    items = [
        ("rhombus", "All four sides are equal and the diagonals bisect each other at $90^\\circ$, bisecting the interior angles.", "A parallelogram with unequal adjacent sides and non-perpendicular diagonals", "All four interior angles are $90^\\circ$ and diagonals are unequal"),
        ("rectangle", "Both pairs of opposite sides are equal and parallel, all interior angles are $90^\\circ$, and diagonals are equal in length.", "Diagonals always intersect at $90^\\circ$", "All four sides must be equal in length"),
        ("kite", "Two pairs of adjacent sides are equal, the diagonals intersect at $90^\\circ$, and one diagonal bisects the other.", "Both pairs of opposite sides are parallel", "All four interior angles are always equal"),
        ("parallelogram", "Both pairs of opposite sides are parallel and equal, opposite angles are equal, and diagonals bisect each other.", "Diagonals are always equal in length", "Diagonals always intersect at $90^\\circ$"),
        ("trapezium", "Exactly one pair of opposite sides is parallel.", "Both pairs of opposite angles are always equal", "Diagonals always bisect each other"),
    ]
    shape, prop, w1, w2 = rng.choice(items)
    ans = prop
    wrongs = [
        w1,
        w2,
        "All interior angles are always $60^\\circ$.",
        "Opposite sides are never parallel.",
        "The sum of the interior angles is $180^\\circ$.",
        "Every diagonal is always equal to a side.",
    ]
    return {
        "q": f"State the defining geometric property of a {shape}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Recall the CAPS classification of quadrilaterals for a {shape}.",
            prop,
            answer=ans,
        ),
        "diagram": {
            "type": "quadrilateral_angles",
            "shape": shape,
            "vertices": ["A", "B", "C", "D"],
            "diagonals": True,
            "title": shape.capitalize(),
        },
    }


@bank.archetype("easy", "Midpoint Theorem (Direct Calculation)", RP, term=4, visual=True)
def e_midpoint_theorem(rng):
    de = rng.randint(4, 24)
    bc = 2 * de
    ask_bc = rng.choice([True, False])
    ans_val = bc if ask_bc else de
    ans = f"{ans_val} cm"
    wrongs = numeric_wrongs(ans_val, lambda v: f"{int(round(v))} cm", extra=[de if ask_bc else bc, ans_val + 2, max(1, ans_val - 2), ans_val + 4], positive_only=True, integer=True)
    given_txt = f"$DE = {de}\\text{{ cm}}$" if ask_bc else f"$BC = {bc}\\text{{ cm}}$"
    find_txt = "$BC$" if ask_bc else "$DE$"
    return {
        "q": (
            f"In $\\triangle ABC$, $D$ and $E$ are the midpoints of $AB$ and $AC$ respectively. "
            f"If {given_txt}, calculate the length of {find_txt}."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            "By the Midpoint Theorem, $DE \\parallel BC$ and $DE = \\frac{1}{2}BC$.",
            f"Hence {find_txt} $= {ans_val}\\text{{ cm}}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "proportionality_triangle",
            "ad": "m",
            "db": "m",
            "ae": "n",
            "ec": "n",
            "title": "Midpoint Theorem: DE || BC",
        },
    }


@bank.archetype("easy", "Triangle Congruence Criteria", K, term=2)
def e_congruence_criteria(rng):
    crit, desc = rng.choice([
        ("SAS", "Two sides and the included angle of one triangle are equal to two sides and the included angle of the other."),
        ("SSS", "All three sides of one triangle are equal in length to the corresponding three sides of the other."),
        ("RHS", "Both triangles are right-angled, with equal hypotenuses and one pair of equal corresponding sides."),
        ("AAS", "Two angles and a corresponding side of one triangle equal two angles and the corresponding side of the other."),
    ])
    ans = crit
    wrongs = ["SSA", "AAA", "ASS", "SSS", "SAS", "RHS", "AAS"]
    wrongs = [w for w in wrongs if w != ans]
    return {
        "q": f"Two triangles satisfy the condition: {desc} Which valid congruence test proves the triangles congruent?",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Recall the four valid Euclidean congruence tests: SSS, SAS, AAS, and RHS (AAA and SSA are invalid).",
            f"The stated condition matches {crit}.",
            answer=ans,
        ),
    }


# ===========================================================================
# MEDIUM (500) — Routine & Complex Procedures
# ===========================================================================

@bank.archetype("medium", "Parallelogram / Rhombus Angle Equation", RP, term=2, visual=True)
def m_quad_angle_eq(rng):
    shape = rng.choice(["parallelogram", "rhombus"])
    a_deg = rng.randrange(48, 128, 2)
    b_deg = 180 - a_deg
    # Angle A = a_deg, Angle B = k*x + c -> solve for x
    k = rng.randint(2, 5)
    x_ans = rng.randint(8, 28)
    c = b_deg - k * x_ans
    b_expr = fmt_linear(k, c)
    ans = m(f"x = {x_ans}")
    wrongs = [m(f"x = {v}") for v in [x_ans + 2, max(1, x_ans - 2), x_ans + 5, max(1, x_ans - 5), a_deg // k, b_deg, x_ans + 1] if v != x_ans]
    return {
        "q": (
            f"In {shape} $ABCD$, $\\hat{{A}} = {a_deg}^\\circ$ and the adjacent interior angle $\\hat{{B}} = ({b_expr})^\\circ$. "
            f"Solve for $x$."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Adjacent interior angles between parallel sides ($AD \\parallel BC$) are supplementary (co-int angles; $AD \\parallel BC$).",
            f"Set ${a_deg} + ({b_expr}) = 180 \\implies {k}x = {180 - a_deg - c} \\implies x = {x_ans}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "quadrilateral_angles",
            "shape": shape,
            "vertices": ["A", "B", "C", "D"],
            "angles": {"A": f"{a_deg}°", "B": b_expr},
            "title": f"{shape.capitalize()} ABCD",
        },
    }


@bank.archetype("medium", "Algebraic Triangle Exterior Angle Rider", RP, term=2)
def m_exterior_angle_eq(rng):
    # Exterior angle = sum of two opposite interior angles
    x_ans = rng.randint(10, 32)
    a1 = rng.randint(2, 4)
    b1 = nonzero(rng, -10, 15)
    a2 = rng.randint(1, 3)
    b2 = nonzero(rng, -10, 15)
    ang1 = a1 * x_ans + b1
    ang2 = a2 * x_ans + b2
    if ang1 < 20 or ang2 < 20 or ang1 + ang2 > 155:
        return None
    ext = ang1 + ang2
    ans = m(f"x = {x_ans}")
    wrongs = [m(f"x = {v}") for v in [x_ans + 2, max(1, x_ans - 2), x_ans + 4, max(1, x_ans - 4), (180 - b1 - b2) // (a1 + a2), x_ans + 1, x_ans + 3] if v != x_ans]
    return {
        "q": (
            f"In $\\triangle ABC$, side $BC$ is produced to $D$. If $\\hat{{A}} = ({fmt_linear(a1, b1)})^\\circ$, "
            f"$\\hat{{B}} = ({fmt_linear(a2, b2)})^\\circ$, and exterior angle $A\\hat{{C}}D = {ext}^\\circ$, solve for $x$."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            "Use the exterior angle of a triangle theorem (ext angle of triangle = sum of two opp int angles).",
            f"Set $({fmt_linear(a1, b1)}) + ({fmt_linear(a2, b2)}) = {ext} \\implies {fmt_linear(a1 + a2, b1 + b2)} = {ext}$.",
            f"Solve for $x$: $x = {x_ans}$.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "DBE Geometric Reason Matching", RP, term=2)
def m_dbe_reasons(rng):
    items = [
        ("In parallelogram $ABCD$, $AB = CD$ and $AD = BC$.", "opp sides of parm", "alt angles; AB || CD", "Midpoint Theorem"),
        ("In $\\triangle ABC$, $D$ is the midpoint of $AB$ and $E$ is the midpoint of $AC$, so $DE \\parallel BC$.", "Midpoint Theorem", "opp angles of parm", "co-int angles; DE || BC"),
        ("Given $AB \\parallel CD$ with transversal $PQ$, alternate interior angles $\\hat{{P}}_1 = \\hat{{Q}}_2$.", "alt angles; AB || CD", "corr angles; AB || CD", "angles on a str line"),
        ("In kite $ABCD$ with $AB = AD$ and $CB = CD$, diagonals $AC \\perp BD$.", "diags of kite perp", "diags of rect equal", "opp sides of parm"),
        ("In $\\triangle ABC$ with $AB = AC$, the base angles satisfy $\\hat{{B}} = \\hat{{C}}$.", "angles opp equal sides", "sides opp equal angles", "ext angle of triangle"),
    ]
    stmt, ans, w1, w2 = rng.choice(items)
    wrongs = [
        w1,
        w2,
        "sum of angles in triangle",
        "vert opp angles",
        "diags of parm bisect",
        "corr angles; AB || CD",
        "angles on a str line",
    ]
    wrongs = [w for w in wrongs if w != ans]
    return {
        "q": f"Consider the geometric statement: {stmt} Which official DBE acceptable reason justifies this statement?",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Identify the geometric theorem or property used in the statement.",
            f"The standard DBE marking-guideline reason is '{ans}'.",
            answer=ans,
        ),
    }


@bank.archetype("medium", "Kite & Trapezium Angle Calculations", RP, term=2, visual=True)
def m_kite_trapezium(rng):
    if rng.choice([True, False]):
        # Kite ABCD with AB = AD, CB = CD -> angle B = angle D
        a_deg = rng.randrange(44, 108, 2)
        c_deg = rng.randrange(36, 98, 2)
        b_deg = (360 - a_deg - c_deg) // 2
        ans = m(f"{b_deg}^\\circ")
        wrongs = numeric_wrongs(b_deg, lambda v: m(f"{int(round(v))}^\\circ"), extra=[360 - a_deg - c_deg, 180 - a_deg, b_deg + 10, max(10, b_deg - 10)], positive_only=True, integer=True)
        return {
            "q": (
                f"In kite $ABCD$ with $AB = AD$ and $CB = CD$, $\\hat{{A}} = {a_deg}^\\circ$ and $\\hat{{C}} = {c_deg}^\\circ$. "
                f"Calculate the size of $\\hat{{B}}$."
            ),
            "a": ans,
            "wrongs": wrongs,
            "memo": memo(
                "In a kite, the pair of angles between the unequal sides are equal ($\\hat{B} = \\hat{D}$).",
                f"Sum of interior angles of a quadrilateral is $360^\\circ$: $2\\hat{{B}} = 360^\\circ - {a_deg}^\\circ - {c_deg}^\\circ = {360 - a_deg - c_deg}^\\circ \\implies \\hat{{B}} = {b_deg}^\\circ$.",
                answer=ans,
            ),
            "diagram": {
                "type": "quadrilateral_angles",
                "shape": "kite",
                "vertices": ["A", "B", "C", "D"],
                "angles": {"A": f"{a_deg}°", "C": f"{c_deg}°", "B": "x"},
                "title": "Kite ABCD",
            },
        }
    # Trapezium ABCD with AB || DC -> co-interior A + D = 180
    a_deg = rng.randint(62, 134)
    d_deg = 180 - a_deg
    ans = m(f"{d_deg}^\\circ")
    wrongs = numeric_wrongs(d_deg, lambda v: m(f"{int(round(v))}^\\circ"), extra=[a_deg, 360 - a_deg, d_deg + 12, max(10, d_deg - 12)], positive_only=True, integer=True)
    return {
        "q": f"In trapezium $ABCD$, $AB \\parallel DC$ and $\\hat{{A}} = {a_deg}^\\circ$. Calculate the size of $\\hat{{D}}$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            "Since $AB \\parallel DC$, $\\hat{A}$ and $\\hat{D}$ are co-interior angles (co-int angles; $AB \\parallel DC$).",
            f"Subtract from $180^\\circ$: $\\hat{{D}} = 180^\\circ - {a_deg}^\\circ = {d_deg}^\\circ$.",
            answer=ans,
        ),
        "diagram": {
            "type": "quadrilateral_angles",
            "shape": "trapezium",
            "vertices": ["A", "B", "C", "D"],
            "angles": {"A": f"{a_deg}°", "D": "x"},
            "title": "Trapezium ABCD (AB || DC)",
        },
    }


# ===========================================================================
# HARD (200) — Complex Procedures & Problem-Solving
# ===========================================================================

@bank.archetype("hard", "Midpoint Theorem Algebraic Rider", CP, term=4, visual=True)
def h_midpoint_algebraic(rng):
    x_ans = rng.randint(4, 18)
    a1 = rng.randint(2, 4)
    b1 = nonzero(rng, -6, 8)
    de = a1 * x_ans + b1
    if de < 5:
        return None
    bc = 2 * de
    a2 = rng.randint(a1 + 1, 7)
    b2 = bc - a2 * x_ans
    de_expr = fmt_linear(a1, b1)
    bc_expr = fmt_linear(a2, b2)
    ans = m(f"x = {x_ans}")
    wrongs = [m(f"x = {v}") for v in [x_ans + 1, max(1, x_ans - 1), x_ans + 2, max(1, x_ans - 2), x_ans + 3, de, bc] if v != x_ans]
    return {
        "q": (
            f"In $\\triangle ABC$, $D$ and $E$ are the midpoints of $AB$ and $AC$ respectively. "
            f"If $DE = {de_expr}$ and $BC = {bc_expr}$, solve for $x$."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            "By the Midpoint Theorem, $BC = 2 \\cdot DE$.",
            f"Set ${bc_expr} = 2({de_expr}) = {fmt_linear(2 * a1, 2 * b1)}$.",
            f"Solve the linear equation to get $x = {x_ans}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "proportionality_triangle",
            "ad": "m",
            "db": "m",
            "ae": "n",
            "ec": "n",
            "title": "Midpoint Theorem",
        },
    }


@bank.archetype("hard", "Rhombus Diagonal & Pythagoras Rider", PS, term=2, visual=True)
def h_rhombus_diagonals(rng):
    a, b, c = rng.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (6, 8, 10), (9, 12, 15)])
    d1 = 2 * a
    d2 = 2 * b
    side = c
    ans = f"{side} cm"
    wrongs = numeric_wrongs(side, lambda v: f"{int(round(v))} cm", extra=[a + b, d1, d2, side + 2, max(1, side - 2)], positive_only=True, integer=True)
    return {
        "q": (
            f"The diagonals of rhombus $ABCD$ have lengths $AC = {d1}\\text{{ cm}}$ and $BD = {d2}\\text{{ cm}}$. "
            f"Calculate the length of side $AB$."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"The diagonals of a rhombus bisect each other at $90^\\circ$, so the half-diagonals are ${a}\\text{{ cm}}$ and ${b}\\text{{ cm}}$.",
            f"Apply Pythagoras: $AB = \\sqrt{{{a}^2 + {b}^2}} = \\sqrt{{{a * a + b * b}}} = {side}\\text{{ cm}}$.",
            answer=ans,
        ),
        "diagram": {
            "type": "quadrilateral_angles",
            "shape": "rhombus",
            "vertices": ["A", "B", "C", "D"],
            "diagonals": True,
            "title": "Rhombus ABCD",
        },
    }


@bank.archetype("hard", "Nested Midpoint Theorem (Varignon Quadrilateral)", PS, term=4)
def h_nested_midpoint(rng):
    # Diagonal AC = 2*k, BD = 2*m -> perimeter of midpoint quad PQRS = AC + BD
    ac = rng.randrange(10, 40, 2)
    bd = rng.randrange(12, 44, 2)
    perim = ac + bd
    ans = f"{perim} cm"
    wrongs = numeric_wrongs(perim, lambda v: f"{int(round(v))} cm", extra=[perim // 2, 2 * perim, ac, bd, perim + 4], positive_only=True, integer=True)
    return {
        "q": (
            f"In quadrilateral $ABCD$, $P, Q, R, S$ are the midpoints of $AB, BC, CD, DA$ respectively. "
            f"If the diagonals have lengths $AC = {ac}\\text{{ cm}}$ and $BD = {bd}\\text{{ cm}}$, calculate the perimeter of $PQRS$."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"By the Midpoint Theorem in $\\triangle ABC$ and $\\triangle ADC$, $PQ = SR = \\frac{{1}}{{2}}AC = {ac // 2}\\text{{ cm}}$.",
            f"Similarly in $\\triangle ABD$ and $\\triangle CBD$, $PS = QR = \\frac{{1}}{{2}}BD = {bd // 2}\\text{{ cm}}$.",
            f"Perimeter of $PQRS = 2({ac // 2}) + 2({bd // 2}) = {perim}\\text{{ cm}}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Similarity Side-Ratio Calculation", CP, term=2)
def h_similarity_ratio(rng):
    k = rng.choice([2, 3, 4])
    ab = rng.randint(4, 14)
    bc = rng.randint(5, 16)
    de = k * ab
    ef = k * bc
    ans = f"{ef} cm"
    wrongs = numeric_wrongs(ef, lambda v: f"{int(round(v))} cm", extra=[bc + (de - ab), ef + k, max(1, ef - k), de, ab + bc], positive_only=True, integer=True)
    return {
        "q": (
            f"Given $\\triangle ABC \\parallel\\!\\parallel\\!\\parallel \\triangle DEF$ with $AB = {ab}\\text{{ cm}}$, "
            f"$BC = {bc}\\text{{ cm}}$, and $DE = {de}\\text{{ cm}}$, calculate the length of $EF$."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"From similarity, $\\frac{{DE}}{{AB}} = \\frac{{EF}}{{BC}}$, so the scale factor is $\\frac{{{de}}}{{{ab}}} = {k}$.",
            f"Multiply: $EF = {k} \\times {bc} = {ef}\\text{{ cm}}$.",
            answer=ans,
        ),
    }


if __name__ == "__main__":
    bank.save()
