import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math11_common import Math11BankBuilder


def _deg_wrongs(ans, extras=()):
    pool = [ans + o for o in [-30, -20, -15, -10, -5, 5, 10, 15, 20, 30, 45]] + list(extras)
    return [f"${v}^\\circ$" for v in pool if 0 < v < 360 and v != ans]


def generate_math11_euclidean_geometry():
    random.seed(11202)
    b = Math11BankBuilder(
        "paper2_math11_euclidean_geometry.json",
        "MATH11_P2_EUCL",
        "Euclidean Geometry",
        "paper2",
    )

    # ==========================================================
    # 1. EASY (300): Core Circle Theorem Statements, Centre-Chord, Angle at Centre, Cyclic Quad
    # ==========================================================
    theorems_easy = [
        ("A line drawn from the centre of a circle perpendicular to a chord...", "bisects the chord",
         ["is equal to half the chord", "is parallel to the tangent", "subtends a 90° angle at the centre",
          "bisects the opposite arc only", "forms a cyclic quadrilateral", "doubles the radius"],
         "Theorem 1: A line from the centre perpendicular to a chord bisects the chord.", "chord_perp"),
        ("The angle subtended by an arc at the centre of a circle is...", "double the angle it subtends at any point on the circle",
         ["equal to the angle at the circumference", "half the angle at the circumference", "supplementary to the angle at the circumference",
          "complementary to the angle at the circumference", "equal to 90° for any chord", "three times the circumference angle"],
         "Theorem 2: The angle at the centre is twice the angle at the circumference subtended by the same arc.", "angle_at_centre"),
        ("The angle subtended by a diameter at the circumference of a circle is always...", "90°",
         ["45°", "60°", "120°", "180°", "30°", "135°"],
         "Theorem 3 (Angle in a semicircle): A diameter subtends a right angle ($90^\\circ$) at the circumference.", "semicircle"),
        ("Angles subtended by a chord of a circle, on the same side of the chord, are...", "equal",
         ["supplementary (sum to 180°)", "complementary (sum to 90°)", "in the ratio 2:1",
          "always 45°", "bisected by the radius", "unequal unless the chord is a diameter"],
         "Theorem 4: Angles in the same segment of a circle are equal.", "angle_at_centre"),
        ("The opposite interior angles of a cyclic quadrilateral are...", "supplementary (sum to 180°)",
         ["equal", "complementary (sum to 90°)", "in the ratio 2:1",
          "always 90° each", "equal to 360° combined for one pair", "parallel"],
         "Theorem 5: Opposite angles of a cyclic quadrilateral add up to $180^\\circ$.", "cyclic_quad"),
        ("The exterior angle of a cyclic quadrilateral is equal to the...", "interior opposite angle",
         ["adjacent interior angle", "sum of both opposite interior angles", "half of the central angle",
          "supplement of the opposite interior angle", "angle at the centre", "chord angle"],
         "Theorem 6: An exterior angle of a cyclic quadrilateral equals the interior opposite angle.", "cyclic_quad"),
        ("A tangent to a circle is always...", "perpendicular to the radius drawn to the point of contact",
         ["parallel to the radius at the point of contact", "equal in length to the diameter", "bisected by the centre",
          "at 45° to the chord through the centre", "shorter than any chord", "parallel to every chord"],
         "Theorem 7: Tangent $\\perp$ radius at the point of contact.", "tangent_chord"),
        ("Two tangents drawn to a circle from the same point outside the circle are...", "equal in length",
         ["perpendicular to each other", "parallel to each other", "equal to the diameter",
          "half the length of the radius", "always collinear", "bisected by the circumference"],
         "Theorem 8: Tangents drawn from the same external point to a circle are equal in length.", "two_tangents"),
        ("The angle between a tangent to a circle and a chord drawn from the point of contact is equal to...", "the angle in the alternate segment",
         ["half the angle in the alternate segment", "the supplement of the angle in the alternate segment", "90° minus the central angle",
          "the angle at the centre", "double the inscribed angle", "the adjacent chord angle"],
         "Theorem 9 (Tan-Chord Theorem): Angle between tangent and chord equals the angle subtended by the chord in the alternate segment.", "tangent_chord"),
    ]
    for q_stem, corr, wrongs, expl, thm in theorems_easy:
        b.add_q("easy", "Circle Theorems", q_stem, corr, wrongs, expl, diagram={"type": "euclidean_circle_geometry", "theorem": thm})

    # 1b. Angle at centre = 2 * angle at circumference (100)
    for c_ang in range(20, 86):
        if b.done("easy"):
            break
        o_ang = 2 * c_ang
        for mode in ["find_centre", "find_circ"]:
            if b.done("easy"):
                break
            if mode == "find_centre":
                q = f"In a circle with centre $O$, arc $AB$ subtends $\\hat{{C}} = {c_ang}^\\circ$ at the circumference. Calculate $A\\hat{{O}}B$."
                corr = f"${o_ang}^\\circ$"
                wrongs = _deg_wrongs(o_ang, [c_ang, c_ang // 2, 180 - c_ang, 180 - o_ang])
                expl = f"Angle at centre $= 2 \\times$ angle at circumference $= 2 \\times {c_ang}^\\circ = {o_ang}^\\circ$."
            else:
                q = f"In a circle with centre $O$, reflex/central angle $A\\hat{{O}}B = {o_ang}^\\circ$ subtends arc $AB$. Find $\\hat{{C}}$ at the circumference in the major segment."
                corr = f"${c_ang}^\\circ$"
                wrongs = _deg_wrongs(c_ang, [o_ang, 2 * o_ang, 180 - o_ang, 90 - c_ang])
                expl = f"Angle at circumference $= \\frac{{1}}{{2}} A\\hat{{O}}B = \\frac{{1}}{{2}}({o_ang}^\\circ) = {c_ang}^\\circ$."
            b.add_q("easy", "Angle at Centre", q, corr, wrongs, expl, diagram={"type": "euclidean_circle_geometry", "theorem": "angle_at_centre"})

    # 1c. Cyclic quad opposite angles (100)
    for ang_a in range(42, 145):
        if b.done("easy"):
            break
        ang_c = 180 - ang_a
        q = f"In cyclic quadrilateral $ABCD$, $\\hat{{A}} = {ang_a}^\\circ$. Calculate the size of opposite interior angle $\\hat{{C}}$."
        corr = f"${ang_c}^\\circ$"
        wrongs = _deg_wrongs(ang_c, [ang_a, 90 - ang_a if ang_a < 90 else 360 - ang_a, 2 * ang_a])
        b.add_q("easy", "Cyclic Quadrilaterals", q, corr, wrongs,
                f"Opposite angles of a cyclic quadrilateral are supplementary: $\\hat{{C}} = 180^\\circ - {ang_a}^\\circ = {ang_c}^\\circ$.",
                diagram={"type": "euclidean_circle_geometry", "theorem": "cyclic_quad"})

    # 1d. Semicircle right triangle (remaining easy)
    for ang_a in range(15, 76):
        if b.done("easy"):
            break
        ang_b = 90 - ang_a
        q = f"$AB$ is a diameter of a circle with centre $O$, and $C$ lies on the circumference. If $C\\hat{{A}}B = {ang_a}^\\circ$, find $A\\hat{{B}}C$."
        corr = f"${ang_b}^\\circ$"
        wrongs = _deg_wrongs(ang_b, [90, ang_a, 180 - ang_a, 2 * ang_a])
        b.add_q("easy", "Angle in a Semicircle", q, corr, wrongs,
                f"$A\\hat{{C}}B = 90^\\circ$ (angle in semicircle), so $A\\hat{{B}}C = 180^\\circ - 90^\\circ - {ang_a}^\\circ = {ang_b}^\\circ$.",
                diagram={"type": "euclidean_circle_geometry", "theorem": "semicircle"})

    # ==========================================================
    # 2. MEDIUM (500): Centre-Chord Pythagoras, Tan-Chord, Cyclic Ext, Same Segment, Tangents
    # ==========================================================
    # 2a. Perpendicular from centre to chord using Pythagorean triples (130)
    triples = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15), (7, 24, 25), (10, 24, 26), (12, 16, 20), (15, 20, 25), (12, 35, 37)]
    med_chord = 0
    for d_om, half_ab, r in triples:
        for mult in range(1, 10):
            if med_chord >= 130 or b.done("medium"):
                break
            om, hm, rad = d_om * mult, half_ab * mult, r * mult
            chord = 2 * hm
            q1 = f"A circle with centre $O$ has radius $r = {rad}$ cm. A chord $AB$ is at a perpendicular distance $OM = {om}$ cm from $O$. Calculate the full length of chord $AB$."
            w1 = [f"${hm}$ cm", f"${rad - om}$ cm", f"${rad + om}$ cm", f"${chord + 2}$ cm", f"${max(2, chord - 4)}$ cm", f"${om * 2}$ cm", f"${chord + 6}$ cm"]
            if b.add_q("medium", "Centre Perpendicular to Chord", q1, f"${chord}$ cm", w1,
                       f"$AM = \\sqrt{{{rad}^2 - {om}^2}} = {hm}$ cm. Since $OM \\perp AB$, $AB = 2(AM) = {chord}$ cm.",
                       diagram={"type": "euclidean_circle_geometry", "theorem": "chord_perp"}):
                med_chord += 1
            if med_chord < 130 and not b.done("medium"):
                q2 = f"In a circle with centre $O$ and radius ${rad}$ cm, chord $AB$ has length ${chord}$ cm. Calculate the perpendicular distance $OM$ from $O$ to chord $AB$."
                w2 = [f"${hm}$ cm", f"${rad - hm}$ cm", f"${om + 2}$ cm", f"${max(1, om - 2)}$ cm", f"${chord}$ cm", f"${om * 2}$ cm", f"${om + 5}$ cm"]
                if b.add_q("medium", "Centre Perpendicular to Chord", q2, f"${om}$ cm", w2,
                           f"$AM = \\frac{{{chord}}}{{2}} = {hm}$ cm. By Pythagoras, $OM = \\sqrt{{{rad}^2 - {hm}^2}} = {om}$ cm.",
                           diagram={"type": "euclidean_circle_geometry", "theorem": "chord_perp"}):
                    med_chord += 1

    # 2b. Tan-Chord Theorem & Alternate Segment (130)
    med_tc = 0
    for tc_ang in range(28, 78):
        for other_ang in range(35, 80):
            if med_tc >= 130 or b.done("medium"):
                break
            third = 180 - tc_ang - other_ang
            if third <= 15:
                continue
            q = (f"Tangent $T_1AT_2$ touches the circle at $A$. Triangle $ABC$ is inscribed in the circle such that "
                 f"angle $T_2\\hat{{A}}B = {tc_ang}^\\circ$ and $A\\hat{{B}}C = {other_ang}^\\circ$. Calculate $B\\hat{{A}}C$.")
            corr = f"${third}^\\circ$"
            wrongs = _deg_wrongs(third, [tc_ang, other_ang, 180 - tc_ang, 90 - tc_ang if tc_ang < 90 else 180 - other_ang])
            if b.add_q("medium", "Tan-Chord Theorem", q, corr, wrongs,
                       f"By the tan-chord theorem, $A\\hat{{C}}B = T_2\\hat{{A}}B = {tc_ang}^\\circ$. In $\\triangle ABC$, $B\\hat{{A}}C = 180^\\circ - {tc_ang}^\\circ - {other_ang}^\\circ = {third}^\\circ$.",
                       diagram={"type": "euclidean_circle_geometry", "theorem": "tangent_chord"}):
                med_tc += 1

    # 2c. Cyclic quadrilateral algebraic angle & exterior angle (130)
    med_cyc = 0
    for x_val in range(12, 42):
        for a_coef in [1, 2, 3]:
            for b_coef in [1, 2, 3]:
                if med_cyc >= 130 or b.done("medium"):
                    break
                # (a_coef*x + c1) + (b_coef*x + c2) = 180
                ang1 = a_coef * x_val + 10
                ang2 = 180 - ang1
                c2 = ang2 - b_coef * x_val
                if ang1 <= 20 or ang2 <= 20 or abs(c2) > 40:
                    continue
                c2_str = f"+ {c2}" if c2 > 0 else (f"- {abs(c2)}" if c2 < 0 else "")
                q = (f"In cyclic quadrilateral $ABCD$, $\\hat{{A}} = ({a_coef}x + 10)^\\circ$ and opposite angle "
                     f"$\\hat{{C}} = ({b_coef}x {c2_str})^\\circ$. Solve for $x$.")
                corr = f"$x = {x_val}$"
                wrongs = [f"$x = {x_val + o}$" for o in [-6, -4, -2, 2, 4, 6, 8] if x_val + o > 0]
                if b.add_q("medium", "Cyclic Quadrilaterals", q, corr, wrongs,
                           f"Opposite angles of a cyclic quad sum to $180^\\circ$: $({a_coef}x+10)+({b_coef}x{c2_str}) = 180 \\Rightarrow {a_coef+b_coef}x = {180 - 10 - c2} \\Rightarrow x = {x_val}$.",
                           diagram={"type": "euclidean_circle_geometry", "theorem": "cyclic_quad"}):
                    med_cyc += 1

    # 2d. Tangents from external point & exterior angle of cyclic quad (remaining medium)
    for t_ang in range(20, 110, 2):
        for r_ctx in ["PA and PB", "TA and TB", "KA and KB"]:
            if b.done("medium"):
                break
            base_ang = (180 - t_ang) // 2
            p1, _, p2 = r_ctx.split()
            pt, a_pt, b_pt = p1[0], p1[1], p2[1]
            q = f"Two tangents ${p1}$ and ${p2}$ are drawn from external point ${pt}$ to a circle at ${a_pt}$ and ${b_pt}$. If ${a_pt}\\hat{{{pt}}}{b_pt} = {t_ang}^\\circ$, calculate ${pt}\\hat{{{a_pt}}}{b_pt}$."
            corr = f"${base_ang}^\\circ$"
            wrongs = _deg_wrongs(base_ang, [t_ang, 90 - t_ang if t_ang < 90 else 180 - base_ang, 180 - t_ang, 90 - base_ang])
            b.add_q("medium", "Tangents from External Point", q, corr, wrongs,
                    f"Since ${p1} = {p2}$ (tangents from same point), $\\triangle {pt}{a_pt}{b_pt}$ is isosceles: ${pt}\\hat{{{a_pt}}}{b_pt} = \\frac{{180^\\circ - {t_ang}^\\circ}}{{2}} = {base_ang}^\\circ$.",
                    diagram={"type": "euclidean_circle_geometry", "theorem": "two_tangents", "ext_pt": pt, "p1": a_pt, "p2": b_pt})

    for ext_ang in range(55, 145):
        if b.done("medium"):
            break
        for part_a in range(15, 50, 5):
            if b.done("medium"):
                break
            ans_bac = ext_ang - part_a
            if ans_bac <= 5:
                continue
            q = f"In cyclic quadrilateral $ABCD$, side $BC$ is produced to $E$ such that exterior angle $D\\hat{{C}}E = {ext_ang}^\\circ$. If $D\\hat{{A}}C = {part_a}^\\circ$, calculate $B\\hat{{A}}C$."
            wrongs = _deg_wrongs(ans_bac, [ext_ang, 180 - ext_ang, part_a])
            b.add_q("medium", "Cyclic Quadrilaterals", q, f"${ans_bac}^\\circ$", wrongs,
                    f"Exterior angle of cyclic quad equals interior opposite angle $D\\hat{{A}}B = {ext_ang}^\\circ$, so $B\\hat{{A}}C = {ext_ang}^\\circ - {part_a}^\\circ = {ans_bac}^\\circ$.",
                    diagram={"type": "euclidean_circle_geometry", "theorem": "cyclic_quad"})

    # ==========================================================
    # 3. HARD (200): Multi-Theorem Circle Geometry Riders
    # ==========================================================
    # 3a. Rider 1: Centre O + Cyclic Quad + Isosceles radius triangle (70)
    hard_r1 = 0
    for aob in range(64, 156, 2):
        if hard_r1 >= 70 or b.done("hard"):
            break
        # A, B, C on circle with D on major arc opposite C -> ADBC cyclic. AOB = aob -> ACB (minor or major).
        # Let C be on major arc: ACB = aob/2, so opposite angle ADB = 180 - aob/2, and OAB = (180 - aob)/2.
        acb = aob // 2
        adb = 180 - acb
        oab = (180 - aob) // 2
        q = (f"Points $A, C, B, D$ lie in order on a circle with centre $O$. Central angle $A\\hat{{O}}B = {aob}^\\circ$ "
             f"(subtended by minor arc $AB$, with $C$ on the major arc). Calculate $A\\hat{{D}}B$ on the minor arc.")
        corr = f"${adb}^\\circ$"
        wrongs = _deg_wrongs(adb, [acb, aob, oab, 180 - aob])
        if b.add_q("hard", "Multi-Theorem Riders", q, corr, wrongs,
                   f"Angle at circumference $A\\hat{{C}}B = \\frac{{1}}{{2}}A\\hat{{O}}B = {acb}^\\circ$. Since $ACBD$ is cyclic, $A\\hat{{D}}B = 180^\\circ - {acb}^\\circ = {adb}^\\circ$.",
                   diagram={"type": "euclidean_circle_geometry", "theorem": "cyclic_quad"}):
            hard_r1 += 1

    # 3b. Rider 2: Tangent + Centre O + Diameter/Chord combined (70)
    hard_r2 = 0
    for ang_tab in range(20, 68):
        if hard_r2 >= 70 or b.done("hard"):
            break
        # Tangent T1AT2 at A, centre O, chord AB -> OAB = 90 - ang_tab, AOB = 180 - 2*OAB = 2*ang_tab!
        oab = 90 - ang_tab
        aob = 2 * ang_tab
        q = (f"Tangent $PT$ touches a circle with centre $O$ at $A$. Chord $AB$ is drawn such that $T\\hat{{A}}B = {ang_tab}^\\circ$ "
             f"(acute). Using $OA \\perp PT$ and $\\triangle OAB$, calculate $A\\hat{{O}}B$.")
        corr = f"${aob}^\\circ$"
        wrongs = _deg_wrongs(aob, [oab, ang_tab, 180 - ang_tab, 90 - ang_tab])
        if b.add_q("hard", "Multi-Theorem Riders", q, corr, wrongs,
                   f"$O\\hat{{A}}T = 90^\\circ$ (tan $\\perp$ rad), so $O\\hat{{A}}B = 90^\\circ - {ang_tab}^\\circ = {oab}^\\circ$. Since $OA = OB$, $O\\hat{{B}}A = {oab}^\\circ$, hence $A\\hat{{O}}B = 180^\\circ - 2({oab}^\\circ) = {aob}^\\circ$.",
                   diagram={"type": "euclidean_circle_geometry", "theorem": "tangent_chord"}):
            hard_r2 += 1

    # 3c. Rider 3: Sagitta / Chord depth problem (find radius r when chord and depth h are given) (remaining hard)
    for half_c, om, r in [(4, 3, 5), (8, 6, 10), (12, 5, 13), (15, 8, 17), (12, 9, 15), (24, 7, 25), (24, 10, 26), (16, 12, 20), (35, 12, 37), (40, 9, 41)]:
        for mult in range(1, 16):
            if b.done("hard"):
                break
            hc, d_om, rad = half_c * mult, om * mult, r * mult
            chord = 2 * hc
            depth = rad - d_om
            q = (f"A horizontal water pipe has a circular cross-section with centre $O$. Water fills the bottom segment so the surface chord $AB = {chord}$ cm "
                 f"and the maximum depth of water below the chord is $h = {depth}$ cm. Calculate the radius $r$ of the pipe.")
            corr = f"${rad}$ cm"
            wrongs = [f"${rad + o}$ cm" for o in [-4, -2, -1, 1, 2, 4, 6, 8] if rad + o > depth]
            b.add_q("hard", "Centre Perpendicular to Chord", q, corr, wrongs,
                    f"Half-chord $AM = {hc}$ cm and $OM = r - {depth}$. By Pythagoras, $r^2 = {hc}^2 + (r - {depth})^2 \\Rightarrow {2*depth}r = {hc*hc + depth*depth} \\Rightarrow r = {rad}$ cm.",
                    diagram={"type": "euclidean_circle_geometry", "theorem": "chord_perp"})

    b.save()


if __name__ == "__main__":
    generate_math11_euclidean_geometry()
