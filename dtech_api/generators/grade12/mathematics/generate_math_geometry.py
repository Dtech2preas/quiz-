import json
import math
import os
import random

from _math_common import (
    get_target_counts,
    make_adder,
    numeric_distractors,
    run_balanced_builders,
    unique_distractors,
)


def generate_math_geometry():
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen_texts = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen_texts, counts, targets, "Euclidean Geometry", "Paper 2")
    rng = random.Random(random.getrandbits(64))

    POINT_SETS = [
        ("A", "B", "C", "D"),
        ("P", "Q", "R", "S"),
        ("K", "L", "M", "N"),
        ("E", "F", "G", "H"),
        ("D", "E", "F", "G"),
        ("W", "X", "Y", "Z"),
    ]

    # ---------------- EASY ----------------
    def easy_angle_at_centre(r):
        p1, p2, p3, _ = r.choice(POINT_SETS)
        circ = r.randint(18, 82) + r.choice([0.0, 0.5])
        centre = 2 * circ
        circ_s = str(int(circ)) if circ == int(circ) else f"{circ:.1f}"
        cen_s = str(int(centre)) if centre == int(centre) else f"{centre:.1f}"
        if r.random() < 0.5:
            ans, wrongs = numeric_distractors(centre, decimals=None, unit="°", allow_negative=False)
            return add_q(
                "easy", "Angle at Centre",
                f"In a circle with centre $O$, points ${p1}$, ${p2}$, and ${p3}$ lie on the circumference. If inscribed angle $\\hat{{{p3}}} = {circ_s}^\\circ$, calculate $A\\hat{{O}}B$ (angle at centre $O$ subtended by the same arc ${p1}{p2}$).".replace("A\\hat{O}B", f"{p1}\\hat{{O}}{p2}"),
                ans, wrongs,
                f"Angle at centre $= 2 \\times$ angle at circumference $= 2({circ_s}^\\circ) = {cen_s}^\\circ$.",
                "Knowledge",
                diagram={"type": "euclidean_circle_geometry", "config": {"theorem": "angle_at_centre", "p1": p1, "p2": p2, "p3": p3}},
            )
        ans, wrongs = numeric_distractors(circ, decimals=None, unit="°", allow_negative=False)
        return add_q(
            "easy", "Angle at Centre",
            f"In circle centre $O$, central angle ${p1}\\hat{{O}}{p2} = {cen_s}^\\circ$. Calculate angle ${p1}\\hat{{{p3}}}{p2}$ subtended at the circumference on the same arc.",
            ans, wrongs,
            f"Angle at circumference $= \\frac{{1}}{{2}}$ angle at centre $= \\frac{{{cen_s}^\\circ}}{{2}} = {circ_s}^\\circ$.",
            "Knowledge",
            diagram={"type": "euclidean_circle_geometry", "config": {"theorem": "angle_at_centre", "p1": p1, "p2": p2, "p3": p3}},
        )

    def easy_cyclic_quad(r):
        p1, p2, p3, p4 = r.choice(POINT_SETS)
        ext_pt = "T" if "T" not in (p1, p2, p3, p4) else "V"
        ang_a = r.randint(48, 134) + r.choice([0.0, 0.5])
        ang_c = 180.0 - ang_a
        a_s = str(int(ang_a)) if ang_a == int(ang_a) else f"{ang_a:.1f}"
        c_s = str(int(ang_c)) if ang_c == int(ang_c) else f"{ang_c:.1f}"
        if r.random() < 0.5:
            ans, wrongs = numeric_distractors(ang_c, decimals=None, unit="°", allow_negative=False)
            return add_q(
                "easy", "Cyclic Quadrilateral",
                f"${p1}{p2}{p3}{p4}$ is a cyclic quadrilateral with $\\hat{{{p1}}} = {a_s}^\\circ$. Calculate the size of opposite interior angle $\\hat{{{p3}}}$.",
                ans, wrongs,
                f"Opposite angles of a cyclic quadrilateral are supplementary: $\\hat{{{p3}}} = 180^\\circ - {a_s}^\\circ = {c_s}^\\circ$.",
                "Knowledge",
                diagram={"type": "euclidean_circle_geometry", "config": {"theorem": "cyclic_quad", "p1": p1, "p2": p2, "p3": p3, "p4": p4}},
            )
        ans, wrongs = numeric_distractors(ang_a, decimals=None, unit="°", allow_negative=False)
        return add_q(
            "easy", "Cyclic Quadrilateral",
            f"Side ${p2}{p3}$ of cyclic quadrilateral ${p1}{p2}{p3}{p4}$ is produced to ${ext_pt}$. If interior angle $\\hat{{{p1}}} = {a_s}^\\circ$, determine exterior angle ${p4}\\hat{{{p3}}}{ext_pt}$.",
            ans, wrongs,
            f"The exterior angle of a cyclic quadrilateral equals the interior opposite angle: ${p4}\\hat{{{p3}}}{ext_pt} = \\hat{{{p1}}} = {a_s}^\\circ$.",
            "Knowledge",
            diagram={"type": "euclidean_circle_geometry", "config": {"theorem": "cyclic_quad", "p1": p1, "p2": p2, "p3": p3, "p4": p4, "show_exterior": True, "ext_pt": ext_pt}},
        )

    def easy_semi_circle_or_same_seg(r):
        p1, p2, p3, p4 = r.choice(POINT_SETS)
        if r.random() < 0.5:
            ang = r.randint(15, 75) + r.choice([0.0, 0.5])
            other = 90.0 - ang
            ang_s = str(int(ang)) if ang == int(ang) else f"{ang:.1f}"
            oth_s = str(int(other)) if other == int(other) else f"{other:.1f}"
            ans, wrongs = numeric_distractors(other, decimals=None, unit="°", allow_negative=False)
            return add_q(
                "easy", "Angle in Semi-circle",
                f"${p1}{p2}$ is a diameter of circle centre $O$, and ${p3}$ lies on the circumference. If ${p3}\\hat{{{p1}}}{p2} = {ang_s}^\\circ$, calculate ${p1}\\hat{{{p2}}}{p3}$.",
                ans, wrongs,
                f"$\\hat{{{p3}}} = 90^\\circ$ (angle in semi-circle), so $\\hat{{{p2}}} = 90^\\circ - {ang_s}^\\circ = {oth_s}^\\circ$.",
                "Knowledge",
            )
        ang = r.randint(18, 82) + r.choice([0.0, 0.5])
        ang_s = str(int(ang)) if ang == int(ang) else f"{ang:.1f}"
        ans, wrongs = numeric_distractors(ang, decimals=None, unit="°", allow_negative=False)
        return add_q(
            "easy", "Angles in Same Segment",
            f"Points ${p1}, {p2}, {p3}, {p4}$ lie on a circle. Chord ${p1}{p2}$ subtends ${p1}\\hat{{{p3}}}{p2} = {ang_s}^\\circ$ and ${p1}\\hat{{{p4}}}{p2}$ in the same segment. Determine ${p1}\\hat{{{p4}}}{p2}$.",
            ans, wrongs,
            f"Angles in the same segment subtended by chord ${p1}{p2}$ are equal, giving ${ang_s}^\\circ$.",
            "Knowledge",
        )

    # ---------------- MEDIUM ----------------
    def med_tan_chord(r):
        p1, p2, p3, _ = r.choice(POINT_SETS)
        tan_pt = "T" if "T" not in (p1, p2, p3) else "V"
        ang = r.randint(24, 84) + r.choice([0.0, 0.5])
        ang_s = str(int(ang)) if ang == int(ang) else f"{ang:.1f}"
        if r.random() < 0.5:
            ans, wrongs = numeric_distractors(ang, decimals=None, unit="°", allow_negative=False)
            return add_q(
                "medium", "Tan-Chord Theorem",
                f"${tan_pt}{p1}$ is a tangent to circle ${p1}{p2}{p3}$ at ${p1}$. Chord ${p1}{p2}$ makes angle ${tan_pt}\\hat{{{p1}}}{p2} = {ang_s}^\\circ$ with the tangent. Calculate angle ${p1}\\hat{{{p3}}}{p2}$ subtended by ${p1}{p2}$ in the alternate segment.",
                ans, wrongs,
                f"By the Tan-Chord Theorem, ${p1}\\hat{{{p3}}}{p2} = {tan_pt}\\hat{{{p1}}}{p2} = {ang_s}^\\circ$.",
                "Routine Procedures",
                diagram={"type": "euclidean_circle_geometry", "config": {"theorem": "tangent_chord", "p1": p1, "p2": p2, "p3": p3, "tan_pt": tan_pt}},
            )
        b_ang = r.randint(28, 98) + r.choice([0.0, 0.5])
        if ang + b_ang >= 168:
            return False
        bac = 180.0 - (ang + b_ang)
        b_s = str(int(b_ang)) if b_ang == int(b_ang) else f"{b_ang:.1f}"
        bac_s = str(int(bac)) if bac == int(bac) else f"{bac:.1f}"
        ans, wrongs = numeric_distractors(bac, decimals=None, unit="°", allow_negative=False)
        return add_q(
            "medium", "Tan-Chord Theorem",
            f"Tangent ${tan_pt}{p1}$ touches circle ${p1}{p2}{p3}$ at ${p1}$. If ${tan_pt}\\hat{{{p1}}}{p2} = {ang_s}^\\circ$ and ${p1}\\hat{{{p2}}}{p3} = {b_s}^\\circ$, calculate ${p2}\\hat{{{p1}}}{p3}$.",
            ans, wrongs,
            f"By Tan-Chord Theorem, ${p1}\\hat{{{p3}}}{p2} = {ang_s}^\\circ$. By angle sum of $\\triangle {p1}{p2}{p3}$, ${p2}\\hat{{{p1}}}{p3} = 180^\\circ - {ang_s}^\\circ - {b_s}^\\circ = {bac_s}^\\circ$.",
            "Routine Procedures",
            diagram={"type": "euclidean_circle_geometry", "config": {"theorem": "tangent_chord", "p1": p1, "p2": p2, "p3": p3, "tan_pt": tan_pt}},
        )

    def med_chord_bisect_pythagoras(r):
        p1, p2, _, _ = r.choice(POINT_SETS)
        rad = r.randint(8, 45)
        perp_d = r.randint(3, rad - 2)
        half_c = math.sqrt(rad * rad - perp_d * perp_d)
        chord = 2.0 * half_c
        ans, wrongs = numeric_distractors(chord, decimals=2, unit=" cm", allow_negative=False)
        return add_q(
            "medium", "Chord and Radius",
            f"A circle with centre $O$ has radius ${rad}\\text{{ cm}}$. Chord ${p1}{p2}$ lies at a perpendicular distance of ${perp_d}\\text{{ cm}}$ from $O$. Calculate the length of chord ${p1}{p2}$ (correct to TWO decimal places).",
            ans, wrongs,
            f"Half-chord $= \\sqrt{{{rad}^2 - {perp_d}^2}} = {half_c:.3f}\\text{{ cm}}$, so ${p1}{p2} = 2 \\times {half_c:.3f} = {chord:.2f}\\text{{ cm}}$.",
            "Routine Procedures",
        )

    def med_proportionality_theorem(r):
        ad = r.randint(3, 28)
        db = r.randint(3, 28)
        ae = r.randint(4, 34)
        ec = (db * ae) / ad
        ans, wrongs = numeric_distractors(ec, decimals=2 if ec != int(ec) else 0, allow_negative=False)
        return add_q(
            "medium", "Proportionality Theorem",
            f"In $\\triangle ABC$, $DE \\parallel BC$ with $D$ on $AB$ and $E$ on $AC$. Given $AD = {ad}$, $DB = {db}$, and $AE = {ae}$, calculate the length of $EC$ ($x$, to TWO decimal places where applicable).",
            ans, wrongs,
            f"Since $DE \\parallel BC$, $\\frac{{{ad}}}{{{db}}} = \\frac{{{ae}}}{{x}} \\implies x = {ans}$.",
            "Routine Procedures",
            diagram={"type": "proportionality_triangle", "config": {"ad": str(ad), "db": str(db), "ae": str(ae), "ec": "x"}},
        )

    def med_similarity_sides(r):
        s1 = round(r.randint(6, 36) / 2.0, 1)
        s2 = round(r.randint(6, 36) / 2.0, 1)
        if s1 == s2:
            s2 += 1.5
        ratio = r.choice([1.2, 1.5, 1.8, 2.0, 2.4, 2.5, 3.0, 3.5])
        p_s1 = round(s1 * ratio, 2)
        p_s2 = round(s2 * ratio, 2)
        s1_s = str(int(s1)) if s1 == int(s1) else f"{s1:.1f}"
        s2_s = str(int(s2)) if s2 == int(s2) else f"{s2:.1f}"
        p1_s = str(int(p_s1)) if p_s1 == int(p_s1) else f"{p_s1:.2f}".rstrip("0").rstrip(".")
        ans_v = int(p_s2) if p_s2 == int(p_s2) else round(p_s2, 2)
        ans, wrongs = numeric_distractors(ans_v, decimals=None, unit=" cm", allow_negative=False)
        return add_q(
            "medium", "Similarity",
            f"$\\triangle ABC \\;|||\\; \\triangle PQR$. If $AB = {s1_s}\\text{{ cm}}$, $BC = {s2_s}\\text{{ cm}}$, and $PQ = {p1_s}\\text{{ cm}}$, calculate the length of $QR$.",
            ans, wrongs,
            f"From similarity, $\\frac{{QR}}{{BC}} = \\frac{{PQ}}{{AB}} \\implies QR = {s2_s} \\times \\frac{{{p1_s}}}{{{s1_s}}} = {ans_v}\\text{{ cm}}$.",
            "Routine Procedures",
        )

    # ---------------- HARD ----------------
    def hard_combined_circle_chasing(r):
        p1, p2, p3, p4 = r.choice(POINT_SETS)
        mode = r.choice(["two_tangents", "diam_tan", "isosceles_centre"])
        if mode == "two_tangents":
            theta = r.randint(22, 94) * 2
            # Wait keep theta in 24..110 even so pab integer!
            theta = r.randint(12, 55) * 2
            pab = (180 - theta) // 2
            ans, wrongs = numeric_distractors(pab, decimals=0, unit="°", allow_negative=False)
            return add_q(
                "hard", "Tangents & Tan-Chord",
                f"Two tangents $T{p1}$ and $T{p2}$ from external point $T$ touch circle ${p1}{p2}{p3}$ (centre $O$) at ${p1}$ and ${p2}$. If ${p1}\\hat{{T}}{p2} = {theta}^\\circ$ and ${p3}$ lies on major arc ${p1}{p2}$, calculate ${p1}\\hat{{{p3}}}{p2}$.",
                ans, wrongs,
                f"$T{p1} = T{p2} \\implies T\\hat{{{p1}}}{p2} = \\frac{{180^\\circ - {theta}^\\circ}}{{2}} = {pab}^\\circ$. By the Tan-Chord Theorem, ${p1}\\hat{{{p3}}}{p2} = {pab}^\\circ$.",
                "Problem Solving",
            )
        if mode == "diam_tan":
            x_ang = r.randint(14, 76) + r.choice([0.0, 0.5])
            tda = 90.0 - x_ang
            x_s = str(int(x_ang)) if x_ang == int(x_ang) else f"{x_ang:.1f}"
            tda_s = str(int(tda)) if tda == int(tda) else f"{tda:.1f}"
            ans, wrongs = numeric_distractors(tda, decimals=None, unit="°", allow_negative=False)
            return add_q(
                "hard", "Cyclic Quad & Tan-Chord",
                f"${p1}{p2}$ is a diameter of circle ${p1}{p2}{p4}$. Tangent $T{p4}$ touches the circle at ${p4}$. If ${p4}\\hat{{{p1}}}{p2} = {x_s}^\\circ$, calculate acute angle $T\\hat{{{p4}}}{p1}$ between the tangent and chord ${p4}{p1}$.",
                ans, wrongs,
                f"$\\hat{{{p4}}} = 90^\\circ$ (semi-circle), so ${p1}\\hat{{{p2}}}{p4} = 90^\\circ - {x_s}^\\circ = {tda_s}^\\circ$. By Tan-Chord Theorem, $T\\hat{{{p4}}}{p1} = {tda_s}^\\circ$.",
                "Complex Procedures",
                diagram={"type": "euclidean_circle_geometry", "config": {"theorem": "tangent_chord"}},
            )
        # Cyclic quad + angle at centre: in circle centre O, cyclic quad ABCD has angle BAD = x_ang -> obtuse BOD = 2*x_ang (or reflex) -> BCD = 180 - x_ang -> compute O_1 = 2*(180 - BCD)
        bod = r.randint(25, 78) * 2
        bcd = 180 - (bod // 2)
        ans, wrongs = numeric_distractors(bcd, decimals=0, unit="°", allow_negative=False)
        return add_q(
            "hard", "Cyclic Quad & Angle at Centre",
            f"Cyclic quadrilateral ${p1}{p2}{p3}{p4}$ is inscribed in a circle with centre $O$. If central angle ${p2}\\hat{{O}}{p4} = {bod}^\\circ$ subtends minor arc ${p2}{p4}$ (on the same side as ${p1}$'s opposite arc), and ${p1}$ lies on major arc ${p2}{p4}$, calculate $\\hat{{{p3}}}$.",
            ans, wrongs,
            f"$\\hat{{{p1}}} = \\frac{{1}}{{2}}{p2}\\hat{{O}}{p4} = {bod // 2}^\\circ$ (angle at centre). Opposite cyclic angle $\\hat{{{p3}}} = 180^\\circ - {bod // 2}^\\circ = {bcd}^\\circ$.",
            "Complex Procedures",
            diagram={"type": "euclidean_circle_geometry", "config": {"theorem": "cyclic_quad"}},
        )

    def hard_algebraic_proportionality(r):
        x_ans = r.randint(3, 24)
        d = r.randint(2, 16)
        g = math.gcd(x_ans, x_ans + d)
        mult = r.randint(1, 5)
        ae = (x_ans // g) * mult
        ec = ((x_ans + d) // g) * mult
        ans, wrongs = numeric_distractors(x_ans, decimals=0, allow_negative=False)
        return add_q(
            "hard", "Proportionality Theorem",
            f"In $\\triangle ABC$, $DE \\parallel BC$. Given $AD = x$, $DB = x + {d}$, $AE = {ae}$, and $EC = {ec}$, solve for $x$.",
            ans, wrongs,
            f"$\\frac{{x}}{{x + {d}}} = \\frac{{{ae}}}{{{ec}}} \\implies {ec}x = {ae}(x + {d}) \\implies {ec - ae}x = {ae * d} \\implies x = {x_ans}$.",
            "Complex Procedures",
            diagram={"type": "proportionality_triangle", "config": {"ad": "x", "db": f"x + {d}", "ae": str(ae), "ec": str(ec)}},
        )

    def hard_triangle_area_ratio(r):
        # In triangle ABC, DE || BC with AD/AB = p/q -> Area(ADE) / Area(ABC) = (p/q)^2, or Area(ADE) / Area(BCED) = p^2 / (q^2 - p^2)
        p = r.randint(1, 5)
        q = p + r.randint(1, 4)
        if math.gcd(p, q) != 1:
            return False
        area_ade = p * p * r.randint(2, 5)
        # ratio_mode
        if r.random() < 0.5:
            area_abc = (area_ade * q * q) // (p * p)
            area_trap = area_abc - area_ade
            ans, wrongs = numeric_distractors(area_trap, decimals=0, unit=" cm²", allow_negative=False)
            return add_q(
                "hard", "Proportionality & Areas",
                f"In $\\triangle ABC$, $DE \\parallel BC$ with $AD : AB = {p} : {q}$. If $\\text{{Area}}(\\triangle ADE) = {area_ade}\\text{{ cm}}^2$, calculate $\\text{{Area}}(\\text{{quadrilateral }} DBCE)$.",
                ans, wrongs,
                f"Since $\\triangle ADE \\;|||\\; \\triangle ABC$, $\\frac{{\\text{{Area}}(\\triangle ADE)}}{{\\text{{Area}}(\\triangle ABC)}} = \\left(\\frac{{{p}}}{{{q}}}\\right)^2 = \\frac{{{p*p}}}{{{q*q}}}$, so $\\text{{Area}}(\\triangle ABC) = {area_abc}\\text{{ cm}}^2$ and $\\text{{Area}}(DBCE) = {area_abc} - {area_ade} = {area_trap}\\text{{ cm}}^2$.",
                "Problem Solving",
                diagram={"type": "proportionality_triangle", "config": {"ad": str(p), "db": str(q - p), "ae": "AE", "ec": "EC", "title": "Ratio of Areas in Similar Triangles"}},
            )
        # Same height: AD/AB = p/q and AE/AC = m/n -> Area(ADE)/Area(ABC) = (p*m)/(q*n)
        m = r.randint(1, 4)
        n = m + r.randint(1, 3)
        from _math_common import fmt_frac
        ans = f"${fmt_frac(p * m, q * n)}$"
        wrongs = unique_distractors(
            ans,
            [
                f"${fmt_frac(p, q)}$",
                f"${fmt_frac(m, n)}$",
                f"${fmt_frac(p + m, q + n)}$",
                f"${fmt_frac(p * n, q * m)}$",
                f"${fmt_frac(p * m, q * n + 1)}$",
                f"${fmt_frac(p * m + 1, q * n)}$",
            ],
        )
        return add_q(
            "hard", "Proportionality & Areas",
            f"In $\\triangle ABC$, $D$ lies on $AB$ such that $\\frac{{AD}}{{AB}} = \\frac{{{p}}}{{{q}}}$, and $E$ lies on $AC$ such that $\\frac{{AE}}{{AC}} = \\frac{{{m}}}{{{n}}}$. Determine the ratio $\\frac{{\\text{{Area}}(\\triangle ADE)}}{{\\text{{Area}}(\\triangle ABC)}}$ in simplest form.",
            ans, wrongs,
            f"Both triangles share $\\hat{{A}}$, so $\\frac{{\\text{{Area}}(\\triangle ADE)}}{{\\text{{Area}}(\\triangle ABC)}} = \\frac{{\\frac{{1}}{{2}}AD \\cdot AE \\sin A}}{{\\frac{{1}}{{2}}AB \\cdot AC \\sin A}} = \\frac{{{p}}}{{{q}}} \\times \\frac{{{m}}}{{{n}}} = {fmt_frac(p * m, q * n)}$.",
            "Problem Solving",
        )

    def hard_similarity_product_relation(r):
        bd = r.randint(3, 18)
        dc = r.randint(4, 28)
        bc = bd + dc
        ab = math.sqrt(bd * bc)
        ab_s = str(int(ab)) if ab == int(ab) else f"{ab:.2f}"
        ans, wrongs = numeric_distractors(ab, decimals=2 if ab != int(ab) else 0, unit=" cm", allow_negative=False)
        return add_q(
            "hard", "Similarity",
            f"In circle geometry, $\\triangle ABD \\;|||\\; \\triangle CBA$ so that $AB^2 = BD \\cdot BC$, where points $B, D, C$ lie on a straight line. If $BD = {bd}\\text{{ cm}}$ and $DC = {dc}\\text{{ cm}}$, calculate the length of $AB$ (correct to TWO decimal places where applicable).",
            ans, wrongs,
            f"$BC = {bd} + {dc} = {bc}\\text{{ cm}}$. From similarity, $AB = \\sqrt{{{bd} \\times {bc}}} = {ab_s}\\text{{ cm}}$.",
            "Problem Solving",
        )

    builders = {
        "easy": [easy_angle_at_centre, easy_cyclic_quad, easy_semi_circle_or_same_seg],
        "medium": [med_tan_chord, med_chord_bisect_pythagoras, med_proportionality_theorem, med_similarity_sides],
        "hard": [hard_combined_circle_chasing, hard_algebraic_proportionality, hard_triangle_area_ratio, hard_similarity_product_relation],
    }
    run_balanced_builders(builders, targets, counts, rng)

    os.makedirs("dataset/grade12/mathematics", exist_ok=True)
    out_file = "dataset/grade12/mathematics/paper2_geometry.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    generate_math_geometry()
