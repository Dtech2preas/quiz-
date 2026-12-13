import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import Math10BankBuilder, fmt_num


def generate_math10_euclidean_geometry():
    random.seed(10203)
    b = Math10BankBuilder(
        "paper2_math10_euclidean_geometry.json",
        "MATH10_P2_EUCLID",
        "Euclidean Geometry",
        "paper2",
    )

    # ==========================================================
    # 1. EASY (300): Parallel Lines, Triangle Angle Sum, Special Quadrilateral Properties, Congruence Criteria
    # ==========================================================
    # 1a. Quadrilateral classification properties (18 core conceptual + variants)
    quad_props = [
        ("Parallelogram", "Opposite sides are parallel and equal; diagonals bisect each other",
         ["Diagonals are always equal and perpendicular", "Only one pair of opposite sides is parallel", "All four interior angles are always 90°", "Diagonals never bisect each other", "Adjacent sides are always equal", "Opposite angles are always supplementary (180°)"]),
        ("Rhombus", "All four sides are equal and diagonals bisect each other at 90° (bisecting the angles)",
         ["Diagonals are always equal in length", "Only one pair of opposite sides is parallel", "Interior angles are always 90°", "Adjacent sides are unequal in pairs", "Diagonals do not intersect at right angles", "Sum of interior angles is 180°"]),
        ("Rectangle", "All interior angles are 90° and diagonals are equal and bisect each other",
         ["Diagonals always bisect each other at 90°", "All four sides must be equal", "Opposite sides are perpendicular only", "Only one diagonal bisects the other", "Adjacent sides must be equal", "Interior angle sum is 540°"]),
        ("Kite", "Two pairs of adjacent sides are equal and diagonals intersect at 90° (longer diagonal bisects the shorter)",
         ["Both pairs of opposite sides are parallel", "Both diagonals bisect each other", "Both pairs of opposite angles are always equal", "All four sides are always equal", "Diagonals are always equal in length", "No angles can ever be 90°"]),
        ("Trapezium", "Exactly one pair of opposite sides is parallel",
         ["Both pairs of opposite sides are parallel", "All four sides are always equal", "Diagonals always bisect each other at 90°", "All interior angles equal 90°", "Opposite angles are always equal", "Two pairs of adjacent sides are equal"]),
        ("Square", "All sides equal, all angles 90°, and diagonals equal, perpendicular, and bisecting corner angles at 45°",
         ["Diagonals are unequal in length", "Opposite sides are not parallel", "Interior angles are 60° and 120°", "Diagonals bisect angles at 60°", "Only one diagonal bisects the other", "Exterior angle sum is 180°"]),
    ]
    for q_name, corr_prop, wr_props in quad_props:
        q = f"Which statement accurately describes the defining geometric properties of a {q_name.lower()}?"
        b.add_q("easy", "Quadrilateral Properties", q, corr_prop, wr_props,
                f"By CAPS Grade 10 definitions, a {q_name.lower()} has: {corr_prop}.")

    # 1b. Angle calculations in Triangles, Parallelograms & Rhombuses (up to 150 easy)
    easy_ang = 0
    for ang_a in range(32, 82, 2):
        for shape in ["isosceles_apex", "co_interior_parallel", "parallelogram_adj"]:
            if easy_ang >= 150 or b.done("easy"):
                break
            if shape == "isosceles_apex":
                base_ang = (180 - ang_a) / 2
                if base_ang != int(base_ang):
                    continue
                base_ang = int(base_ang)
                q = f"In isosceles $\\triangle ABC$, $AB = AC$ and $\\hat{{A}} = {ang_a}^\\circ$. Calculate the size of base angle $\\hat{{B}}$."
                corr = f"${base_ang}^\\circ$"
                wrongs = [f"${w}^\\circ$" for w in [180 - ang_a, ang_a, base_ang + 5, max(5, base_ang - 5), 90 - ang_a, base_ang + 10] if w != base_ang]
                expl = f"Base angles opposite equal sides are equal: $\\hat{{B}} = \\frac{{180^\\circ - {ang_a}^\\circ}}{{2}} = {base_ang}^\\circ$."
                sub = "Triangle Angles"
            elif shape == "co_interior_parallel":
                ans = 180 - ang_a
                q = f"Parallel lines $AB \\parallel CD$ are cut by a transversal, forming co-interior angles of ${ang_a}^\\circ$ and $x$. Find $x$."
                corr = f"${ans}^\\circ$"
                wrongs = [f"${w}^\\circ$" for w in [ang_a, 90 - ang_a if ang_a < 90 else 45, ans + 10, ans - 10, 360 - ang_a, ans + 15] if w != ans]
                expl = f"Co-interior angles between parallel lines are supplementary: $x = 180^\\circ - {ang_a}^\\circ = {ans}^\\circ$."
                sub = "Parallel Lines"
            else:
                ans = 180 - ang_a
                q = f"In parallelogram $PQRS$, $\\hat{{P}} = {ang_a}^\\circ$. Calculate the size of adjacent angle $\\hat{{Q}}$."
                corr = f"${ans}^\\circ$"
                wrongs = [f"${w}^\\circ$" for w in [ang_a, 90 - ang_a if ang_a < 90 else 40, ans + 8, ans - 8, 360 - ang_a, 90] if w != ans]
                expl = f"Adjacent angles in a parallelogram are co-interior ($PS \\parallel QR$), so $\\hat{{Q}} = 180^\\circ - {ang_a}^\\circ = {ans}^\\circ$."
                sub = "Quadrilateral Properties"
            if b.add_q("easy", sub, q, corr, wrongs, expl):
                easy_ang += 1

    # 1c. Midpoint Theorem direct base / midsegment length calculations (remaining easy -> 300)
    for half_len in range(4, 56):
        for mult in [1, 2, 3]:
            if b.done("easy"):
                break
            mid_seg = half_len + (mult - 1) * 0
            # Keep distinct contexts across loops
            if mult == 1:
                bc_len = 2 * half_len
                q = f"In $\\triangle ABC$, $D$ is the midpoint of $AB$ and $E$ is the midpoint of $AC$. If $BC = {bc_len}\\text{{ cm}}$, calculate the length of $DE$."
                corr = f"${half_len}\\text{{ cm}}$"
                wrongs = [f"${w}\\text{{ cm}}$" for w in [bc_len, bc_len * 2, half_len + 2, max(1, half_len - 2), half_len + 4, half_len + 1] if w != half_len]
                expl = f"By the Midpoint Theorem, $DE = \\frac{{1}}{{2}}BC = \\frac{{1}}{{2}}({bc_len}) = {half_len}\\text{{ cm}}$."
            elif mult == 2:
                de_len = half_len + 3
                bc_ans = 2 * de_len
                q = f"In $\\triangle PQR$, $M$ and $N$ are the midpoints of $PQ$ and $PR$ respectively. If $MN = {de_len}\\text{{ cm}}$, calculate $QR$."
                corr = f"${bc_ans}\\text{{ cm}}$"
                wrongs = [f"${w}\\text{{ cm}}$" for w in [de_len, de_len // 2 if de_len % 2 == 0 else de_len + 1, bc_ans + 2, bc_ans - 2, bc_ans + 4, de_len * 3] if w != bc_ans]
                expl = f"By the Midpoint Theorem, $QR = 2 \\cdot MN = 2({de_len}) = {bc_ans}\\text{{ cm}}$."
            else:
                ab_seg = half_len + 5
                q = f"In $\\triangle ABC$, $D$ is the midpoint of $AB$ and $E$ is the midpoint of $AC$. If $AD = {ab_seg}\\text{{ cm}}$ and $BC = {2 * (half_len + 1)}\\text{{ cm}}$, what is the perimeter contribution $DB + DE$?"
                ans = ab_seg + half_len + 1
                corr = f"${ans}\\text{{ cm}}$"
                wrongs = [f"${ans + o}\\text{{ cm}}$" for o in [-4, -2, -1, 1, 2, 4, half_len + 1] if ans + o > 0 and ans + o != ans]
                expl = f"$DB = AD = {ab_seg}\\text{{ cm}}$ and $DE = \\frac{{1}}{{2}}BC = {half_len + 1}\\text{{ cm}}$, so $DB + DE = {ans}\\text{{ cm}}$."
            diag = (
                {"type": "proportionality_triangle", "title": "Midpoint Theorem (DE || BC)", "ad": "AD", "db": "DB", "ae": "AE", "ec": "EC"}
                if len(b.questions) % 2 == 0 else None
            )
            b.add_q("easy", "Midpoint Theorem", q, corr, wrongs, expl, diagram=diag)

    # ==========================================================
    # 2. MEDIUM (500): Algebraic Angles in Triangles/Quads, Rhombus/Kite Diagonals, Midpoint Theorem Algebra
    # ==========================================================
    # 2a. Algebraic linear equations in quadrilateral / exterior angles (200)
    med_alg = 0
    for x_v in range(10, 42):
        for a in [2, 3, 4, 5]:
            for b_c in [1, 2, 3]:
                if med_alg >= 200 or b.done("medium"):
                    break
                # Parallelogram opposite angles: (a*x + c1) and (b_c*x + c2) => equal!
                if a <= b_c:
                    continue
                for off1 in [-10, 0, 12, 20]:
                    if med_alg >= 200 or b.done("medium"):
                        break
                    val_ang = a * x_v + off1
                    if val_ang <= 20 or val_ang >= 155:
                        continue
                    off2 = val_ang - b_c * x_v
                    e1 = f"{a}x" if off1 == 0 else (f"{a}x + {off1}" if off1 > 0 else f"{a}x - {abs(off1)}")
                    e2 = f"{b_c}x" if off2 == 0 else (f"{b_c}x + {off2}" if off2 > 0 else f"{b_c}x - {abs(off2)}")
                    q = f"In parallelogram $ABCD$, opposite angles are $\\hat{{A}} = ({e1})^\\circ$ and $\\hat{{C}} = ({e2})^\\circ$. Calculate $x$."
                    corr = f"$x = {x_v}$"
                    wrongs = [f"$x = {x_v + o}$" for o in [-6, -4, -2, 2, 4, 6, 8] if x_v + o > 0 and x_v + o != x_v]
                    if b.add_q("medium", "Quadrilateral Equations", q, corr, wrongs,
                               f"Opposite angles of a parallelogram are equal: ${e1} = {e2} \\Rightarrow x = {x_v}$."):
                        med_alg += 1

    # 2b. Midpoint Theorem with linear expressions: DE = ax + p, BC = bx + q (150)
    med_mid = 0
    for x_v in range(3, 25):
        for a in [1, 2, 3]:
            for p in [-2, 1, 3, 5]:
                for q_off in [-6, -2, 2, 6]:
                    if med_mid >= 150 or b.done("medium"):
                        break
                    de_v = a * x_v + p
                    if de_v <= 2:
                        continue
                    bc_v = 2 * de_v
                    # Choose BC = (2*a - 1)*x + c_bc or (2*a + 1)*x + c_bc so x doesn't cancel
                    b_coef = 2 * a + 1
                    c_bc = bc_v - b_coef * x_v
                    de_expr = f"x" if a == 1 and p == 0 else (f"{'' if a == 1 else a}x {'+' if p > 0 else '-'} {abs(p)}")
                    bc_expr = f"{b_coef}x {'+' if c_bc > 0 else '-'} {abs(c_bc)}" if c_bc != 0 else f"{b_coef}x"
                    q = (
                        f"In $\\triangle ABC$, $D$ is the midpoint of $AB$ and $E$ is the midpoint of $AC$. "
                        f"If $DE = {de_expr}$ and $BC = {bc_expr}$, calculate the numerical length of $BC$."
                    )
                    corr = f"${bc_v}$"
                    wrongs = [f"${w}$" for w in [de_v, bc_v + 4, bc_v - 4, x_v, bc_v + 2, max(2, bc_v - 2), bc_v * 2] if w != bc_v]
                    diag = (
                        {"type": "proportionality_triangle", "title": "Midpoint Theorem (DE || BC)", "ad": "AD", "db": "DB", "ae": "AE", "ec": "EC"}
                        if med_mid % 2 == 0 else None
                    )
                    if b.add_q("medium", "Midpoint Theorem", q, corr, wrongs,
                               f"By the Midpoint Theorem, $BC = 2DE \\Rightarrow {bc_expr} = 2({de_expr}) \\Rightarrow x = {x_v}$, so $BC = {bc_v}$.",
                               diagram=diag):
                        med_mid += 1

    # 2c. Rhombus / Kite diagonal Pythagoras calculations (remaining medium -> 500)
    triples = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25)]
    for k in range(1, 18):
        for d1h, d2h, side in triples:
            if b.done("medium"):
                break
            d1 = 2 * d1h * k
            d2 = 2 * d2h * k
            s_len = side * k
            perim = 4 * s_len
            q = f"A rhombus has diagonals of lengths ${d1}\\text{{ cm}}$ and ${d2}\\text{{ cm}}$. Calculate its perimeter."
            corr = f"${perim}\\text{{ cm}}$"
            wrongs = [
                f"${s_len}\\text{{ cm}}$",
                f"${2 * (d1 + d2)}\\text{{ cm}}$",
                f"${d1 + d2}\\text{{ cm}}$",
                f"${perim + 4 * k}\\text{{ cm}}$",
                f"${max(4, perim - 4 * k)}\\text{{ cm}}$",
                f"${2 * s_len}\\text{{ cm}}$",
            ]
            b.add_q("medium", "Diagonals of Quadrilaterals", q, corr, wrongs,
                    f"Diagonals bisect at $90^\\circ$ into half-diagonals ${d1h * k}\\text{{ cm}}$ and ${d2h * k}\\text{{ cm}}$. Side $= \\sqrt{{{d1h * k}^2 + {d2h * k}^2}} = {s_len}\\text{{ cm}}$, perimeter $= 4({s_len}) = {perim}\\text{{ cm}}$.")

    # ==========================================================
    # 3. HARD (200): Congruence & Proof Reasoning, Combined Midpoint + Parallel Line Chains, Nested Kite/Rhombus
    # ==========================================================
    # 3a. Nested Midpoint Theorem + Angle chasing in Triangle DEF formed by midpoints of ABC (110)
    hard_mid = 0
    for s1 in range(6, 20):
        for s2 in range(s1 + 2, s1 + 10):
            for s3 in range(s2 + 1, s1 + s2 - 1):
                if hard_mid >= 110 or b.done("hard"):
                    break
                if (s1 + s2 + s3) % 2 != 0:
                    continue
                perim_abc = s1 + s2 + s3
                perim_def = perim_abc // 2
                q = (
                    f"In $\\triangle ABC$, sides are $AB = {s1}\\text{{ cm}}$, $BC = {s2}\\text{{ cm}}$, and $AC = {s3}\\text{{ cm}}$. "
                    f"Points $D$, $E$, and $F$ are the midpoints of $AB$, $BC$, and $AC$ respectively. Calculate the perimeter of $\\triangle DEF$."
                )
                corr = f"${perim_def}\\text{{ cm}}$"
                wrongs = [
                    f"${perim_abc}\\text{{ cm}}$",
                    f"${perim_def + 2}\\text{{ cm}}$",
                    f"${max(3, perim_def - 2)}\\text{{ cm}}$",
                    f"${perim_abc // 4 if perim_abc % 4 == 0 else perim_def + 4}\\text{{ cm}}$",
                    f"${s1 + s2}\\text{{ cm}}$",
                    f"${perim_def + 3}\\text{{ cm}}$",
                ]
                diag = (
                    {"type": "proportionality_triangle", "title": "Midpoints Triangle DEF", "ad": "AD", "db": "DB", "ae": "AE", "ec": "EC"}
                    if hard_mid % 2 == 0 else None
                )
                if b.add_q("hard", "Midpoint Theorem Applications", q, corr, wrongs,
                           f"By the Midpoint Theorem, $DE = \\frac{{1}}{{2}}AC$, $EF = \\frac{{1}}{{2}}AB$, $DF = \\frac{{1}}{{2}}BC$, so Perimeter($\\triangle DEF$) $= \\frac{{1}}{{2}}({perim_abc}) = {perim_def}\\text{{ cm}}$.",
                           diagram=diag):
                    hard_mid += 1

    # 3b. Kite angle synthesis & Exterior Angle + Parallel Lines multi-step problems (remaining hard -> 200)
    for ang_a in range(44, 112, 4):
        for ang_c in range(30, 102, 4):
            if b.done("hard"):
                break
            if ang_a + ang_c >= 300:
                continue
            rem = 360 - ang_a - ang_c
            if rem % 2 != 0:
                continue
            ang_b = rem // 2
            q = (
                f"In kite $ABCD$, $AB = AD$ and $CB = CD$. Given $\\hat{{A}} = {ang_a}^\\circ$ and $\\hat{{C}} = {ang_c}^\\circ$, "
                f"calculate the size of $\\hat{{B}}$."
            )
            corr = f"${ang_b}^\\circ$"
            wrongs = [f"${w}^\\circ$" for w in [180 - ang_b, ang_b + 10, max(10, ang_b - 10), rem, (ang_a + ang_c) // 2, ang_b + 5] if w != ang_b]
            b.add_q("hard", "Quadrilateral Angle Synthesis", q, corr, wrongs,
                    f"In kite $ABCD$, $\\hat{{B}} = \\hat{{D}}$. Interior angles sum to $360^\\circ$: $2\\hat{{B}} = 360^\\circ - {ang_a}^\\circ - {ang_c}^\\circ = {rem}^\\circ \\Rightarrow \\hat{{B}} = {ang_b}^\\circ$.")

    b.save()


if __name__ == "__main__":
    generate_math10_euclidean_geometry()
