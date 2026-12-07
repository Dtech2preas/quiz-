"""CAPS Grade 12 Technical Mathematics — Paper 2: Mensuration (Mid-Ordinate, Simpson's Rule, 3D Solids & Scaling)."""

from __future__ import annotations

import json
import math
import os
import random
import sys
from typing import Any, Dict, List

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from _techmath_common import (  # noqa: E402
    fmt_num,
    get_target_counts,
    make_adder,
    numeric_distractors,
    run_balanced_builders,
)


def generate() -> List[Dict[str, Any]]:
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions: List[Dict[str, Any]] = []
    seen_texts: set = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}

    add_q = make_adder(
        questions, seen_texts, counts, targets, "Mensuration", "Paper 2"
    )

    # ---------------- EASY ----------------
    def b_easy_cylinder_vol_sa(r: random.Random) -> bool:
        rad = r.randint(3, 18)
        h = r.randint(5, 30)
        if r.random() < 0.5:
            vol = round(math.pi * rad * rad * h, 2)
            corr, wrongs = numeric_distractors(
                vol,
                decimals=2,
                unit="cm³",
                custom_vals=[round(2 * math.pi * rad * h, 2), round(math.pi * rad * h, 2), round(vol / 3.0, 2), round(vol * 2.0, 2)],
                allow_negative=False,
            )
            return add_q(
                "easy",
                "Right Cylinders",
                f"Calculate the volume of a closed cylindrical fuel drum with radius $r = {rad}$ cm and height $h = {h}$ cm (to 2 d.p.).",
                corr,
                wrongs,
                f"$V = \\pi r^2 h = \\pi ({rad})^2 ({h}) = {corr}$.",
                "Routine Procedures",
            )
        sa = round(2 * math.pi * rad * rad + 2 * math.pi * rad * h, 2)
        corr, wrongs = numeric_distractors(
            sa,
            decimals=2,
            unit="cm²",
            custom_vals=[round(2 * math.pi * rad * h, 2), round(math.pi * rad * rad + 2 * math.pi * rad * h, 2), round(math.pi * rad * rad * h, 2), round(sa * 1.5, 2)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Right Cylinders",
            f"Calculate the total surface area of a closed right cylinder with radius $r = {rad}$ cm and height $h = {h}$ cm (to 2 d.p.).",
            corr,
            wrongs,
            f"$TSA = 2\\pi r^2 + 2\\pi r h = 2\\pi({rad})^2 + 2\\pi({rad})({h}) = {corr}$.",
            "Routine Procedures",
        )

    def b_easy_cone_vol(r: random.Random) -> bool:
        rad = r.randint(3, 15)
        h = r.randint(6, 28)
        vol = round((1.0 / 3.0) * math.pi * rad * rad * h, 2)
        corr, wrongs = numeric_distractors(
            vol,
            decimals=2,
            unit="cm³",
            custom_vals=[round(math.pi * rad * rad * h, 2), round(0.5 * math.pi * rad * rad * h, 2), round(vol * 2.0, 2), round(vol + 25.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Right Cones",
            f"Determine the volume of a right circular cone of radius $r = {rad}$ cm and perpendicular height $h = {h}$ cm (to 2 d.p.).",
            corr,
            wrongs,
            f"$V = \\frac{{1}}{{3}}\\pi r^2 h = \\frac{{1}}{{3}}\\pi({rad})^2({h}) = {corr}$.",
            "Routine Procedures",
        )

    def b_easy_sphere_vol_sa(r: random.Random) -> bool:
        rad = r.randint(3, 20)
        if r.random() < 0.5:
            vol = round((4.0 / 3.0) * math.pi * (rad ** 3), 2)
            corr, wrongs = numeric_distractors(
                vol,
                decimals=2,
                unit="cm³",
                custom_vals=[round(4.0 * math.pi * rad * rad, 2), round((2.0 / 3.0) * math.pi * (rad ** 3), 2), round(math.pi * (rad ** 3), 2), round(vol * 1.5, 2)],
                allow_negative=False,
            )
            return add_q(
                "easy",
                "Spheres & Hemispheres",
                f"Calculate the volume of a solid steel sphere with radius $r = {rad}$ cm (to 2 d.p.).",
                corr,
                wrongs,
                f"$V = \\frac{{4}}{{3}}\\pi r^3 = \\frac{{4}}{{3}}\\pi({rad})^3 = {corr}$.",
                "Knowledge",
            )
        sa = round(4.0 * math.pi * rad * rad, 2)
        corr, wrongs = numeric_distractors(
            sa,
            decimals=2,
            unit="cm²",
            custom_vals=[round(2.0 * math.pi * rad * rad, 2), round(math.pi * rad * rad, 2), round((4.0 / 3.0) * math.pi * (rad ** 3), 2), round(sa + 40.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Spheres & Hemispheres",
            f"Calculate the surface area of a sphere with radius $r = {rad}$ cm (to 2 d.p.).",
            corr,
            wrongs,
            f"$A = 4\\pi r^2 = 4\\pi({rad})^2 = {corr}$.",
            "Knowledge",
        )

    def b_easy_mid_ordinate_4(r: random.Random) -> bool:
        a = r.choice([2, 3, 4, 5, 6, 8, 10])
        mids = [round(r.uniform(3.0, 18.0), 1) for _ in range(4)]
        area = round(a * sum(mids), 2)
        mids_str = ", ".join(fmt_num(m, 1) for m in mids)
        corr, wrongs = numeric_distractors(
            area,
            decimals=1,
            unit="m²",
            custom_vals=[round(sum(mids), 1), round(area / 2.0, 1), round(area * 2.0, 1), round(a * (sum(mids) - mids[0]), 1)],
            allow_negative=False,
        )
        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": f"Irregular Plot Mid-Ordinates (width a = {a} m)",
                "headers": ["Strip", "Mid-ordinate (m)"],
                "rows": [[f"Strip {i+1}", fmt_num(m, 1)] for i, m in enumerate(mids)],
            },
        }
        return add_q(
            "easy",
            "Mid-Ordinate Rule",
            f"An irregular engineering site is divided into 4 equal strips of width $a = {a}$ m with mid-ordinates {mids_str} m. Use the mid-ordinate rule to approximate the area.",
            corr,
            wrongs,
            f"$A = a(m_1 + m_2 + m_3 + m_4) = {a} \\times ({fmt_num(sum(mids), 1)}) = {fmt_num(area, 1)}\\text{{ m}}^2$.",
            "Routine Procedures",
            diagram=diag,
        )

    # ---------------- MEDIUM ----------------
    def b_med_simpsons_rule(r: random.Random) -> bool:
        h = r.choice([1.5, 2.0, 2.5, 3.0, 4.0, 5.0])
        # 5 ordinates (4 equal strips -> even number of intervals)
        ys = [round(r.uniform(2.0, 14.0), 1) for _ in range(5)]
        area = round((h / 3.0) * (ys[0] + ys[4] + 4 * (ys[1] + ys[3]) + 2 * ys[2]), 2)
        wrong_mid = round(h * sum(ys[1:-1]), 2)
        wrong_no3 = round(h * (ys[0] + ys[4] + 4 * (ys[1] + ys[3]) + 2 * ys[2]), 2)
        wrong_swap = round((h / 3.0) * (ys[0] + ys[4] + 2 * (ys[1] + ys[3]) + 4 * ys[2]), 2)
        corr, wrongs = numeric_distractors(
            area,
            decimals=2,
            unit="m²",
            custom_vals=[wrong_mid, wrong_no3, wrong_swap, round(area + 10.0, 2)],
            allow_negative=False,
        )
        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": f"Simpson's Rule Ordinates (h = {fmt_num(h, 1)} m)",
                "headers": ["Ordinate", "Value (m)"],
                "rows": [[f"y{i}", fmt_num(y, 1)] for i, y in enumerate(ys)],
            },
        }
        y_list = ", ".join(fmt_num(y, 1) for y in ys)
        return add_q(
            "medium",
            "Simpson's Rule",
            f"The boundary ordinates of a dam cross-section at equal horizontal intervals $h = {fmt_num(h, 1)}$ m are {y_list} m. Use Simpson's rule to estimate the area (to 2 d.p.).",
            corr,
            wrongs,
            f"$A = \\frac{{h}}{{3}}[(y_0+y_4) + 4(y_1+y_3) + 2y_2] = \\frac{{{fmt_num(h, 1)}}}{{3}}[({fmt_num(ys[0]+ys[4], 1)}) + 4({fmt_num(ys[1]+ys[3], 1)}) + 2({fmt_num(ys[2], 1)})] = {corr}$.",
            "Routine Procedures",
            diagram=diag,
        )

    def b_med_cone_slant_tsa(r: random.Random) -> bool:
        rad = r.randint(3, 14)
        h = r.randint(4, 20)
        slant = math.hypot(rad, h)
        tsa = round(math.pi * rad * rad + math.pi * rad * slant, 2)
        lat_only = round(math.pi * rad * slant, 2)
        corr, wrongs = numeric_distractors(
            tsa,
            decimals=2,
            unit="cm²",
            custom_vals=[lat_only, round(math.pi * rad * rad + math.pi * rad * h, 2), round(tsa * 1.5, 2), round(tsa / 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Right Cones",
            f"A solid conical funnel cap has base radius $r = {rad}$ cm and perpendicular height $h = {h}$ cm. Calculate its total surface area (to 2 d.p.).",
            corr,
            wrongs,
            f"Slant height $l = \\sqrt{{{rad}^2 + {h}^2}} = {fmt_num(slant, 2)}$ cm. $TSA = \\pi r^2 + \\pi r l = {corr}$.",
            "Routine Procedures",
        )

    def b_med_hollow_pipe_vol(r: random.Random) -> bool:
        r_in = r.randint(3, 12)
        thick = r.randint(1, 5)
        r_out = r_in + thick
        length = r.randint(15, 90)
        vol = round(math.pi * (r_out * r_out - r_in * r_in) * length, 2)
        corr, wrongs = numeric_distractors(
            vol,
            decimals=2,
            unit="cm³",
            custom_vals=[round(math.pi * (thick ** 2) * length, 2), round(math.pi * r_out * r_out * length, 2), round(math.pi * r_in * r_in * length, 2), round(vol * 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Hollow & Composite Solids",
            f"A hollow cylindrical steel pipe of length ${length}$ cm has an inner radius of ${r_in}$ cm and an outer radius of ${r_out}$ cm. Calculate the volume of steel used (to 2 d.p.).",
            corr,
            wrongs,
            f"$V = \\pi(R^2 - r^2)h = \\pi({r_out}^2 - {r_in}^2)({length}) = {corr}$.",
            "Routine Procedures",
        )

    def b_med_scale_factor_vol_sa(r: random.Random) -> bool:
        base_vol = r.randint(25, 240)
        k = r.choice([2, 3, 4, 5])
        if r.random() < 0.5:
            new_vol = float(base_vol * (k ** 3))
            corr, wrongs = numeric_distractors(
                new_vol,
                decimals=0,
                unit="cm³",
                custom_vals=[base_vol * k, base_vol * (k ** 2), base_vol * (k ** 3) * 2, base_vol + k ** 3],
                allow_negative=False,
            )
            return add_q(
                "medium",
                "Scaling of 3D Solids",
                f"A machined casting has volume ${base_vol}\\text{{ cm}}^3$. If all its linear dimensions are multiplied by a scale factor $k = {k}$, what is the new volume?",
                corr,
                wrongs,
                f"Volume scales by $k^3$: ${base_vol} \\times {k}^3 = {fmt_num(new_vol, 0)}\\text{{ cm}}^3$.",
                "Routine Procedures",
            )
        base_sa = r.randint(30, 300)
        new_sa = float(base_sa * (k ** 2))
        corr, wrongs = numeric_distractors(
            new_sa,
            decimals=0,
            unit="cm²",
            custom_vals=[base_sa * k, base_sa * (k ** 3), base_sa * 2 * k, new_sa + 20],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Scaling of 3D Solids",
            f"A component has surface area ${base_sa}\\text{{ cm}}^2$. If every linear dimension is enlarged by a scale factor $k = {k}$, determine its new surface area.",
            corr,
            wrongs,
            f"Surface area scales by $k^2$: ${base_sa} \\times {k}^2 = {corr}$.",
            "Routine Procedures",
        )

    # ---------------- HARD ----------------
    def b_hard_silo_cylinder_hemisphere(r: random.Random) -> bool:
        rad = round(r.uniform(2.0, 7.5), 1)
        cyl_h = round(r.uniform(5.0, 16.0), 1)
        vol = round(math.pi * rad * rad * cyl_h + (2.0 / 3.0) * math.pi * (rad ** 3), 2)
        wrong_full_sphere = round(math.pi * rad * rad * cyl_h + (4.0 / 3.0) * math.pi * (rad ** 3), 2)
        wrong_cone = round(math.pi * rad * rad * cyl_h + (1.0 / 3.0) * math.pi * (rad ** 2) * rad, 2)
        corr, wrongs = numeric_distractors(
            vol,
            decimals=2,
            unit="m³",
            custom_vals=[wrong_full_sphere, wrong_cone, round(math.pi * rad * rad * cyl_h, 2), round(vol * 1.25, 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Composite Engineering Solids",
            f"A cylindrical grain silo of radius $r = {fmt_num(rad, 1)}$ m and cylindrical wall height $h = {fmt_num(cyl_h, 1)}$ m is topped by a hemispherical dome of the same radius. Calculate its total internal volume (to 2 d.p.).",
            corr,
            wrongs,
            f"$V = \\pi r^2 h + \\frac{{2}}{{3}}\\pi r^3 = {corr}$.",
            "Complex Procedures",
        )

    def b_hard_mid_ordinate_solve_unknown(r: random.Random) -> bool:
        a = r.choice([2, 4, 5, 6, 8])
        m1 = round(r.uniform(4.0, 12.0), 1)
        m2 = round(r.uniform(5.0, 14.0), 1)
        m4 = round(r.uniform(4.0, 12.0), 1)
        m3_ans = round(r.uniform(5.5, 16.5), 1)
        area = round(a * (m1 + m2 + m3_ans + m4), 1)
        corr, wrongs = numeric_distractors(
            m3_ans,
            decimals=1,
            unit="m",
            custom_vals=[round(area / a, 1), round(m3_ans * 2.0, 1), round(m3_ans + 2.5, 1), round(max(1.0, m3_ans - 2.5), 1)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Mid-Ordinate Rule",
            f"An irregular strip of land of total area ${fmt_num(area, 1)}\\text{{ m}}^2$ has 4 equal sub-intervals of width $a = {a}$ m. If the mid-ordinates are ${fmt_num(m1, 1)}$ m, ${fmt_num(m2, 1)}$ m, $x$ m, and ${fmt_num(m4, 1)}$ m, determine $x$ using the mid-ordinate rule.",
            corr,
            wrongs,
            f"Sum of mid-ordinates $= {fmt_num(area, 1)} / {a} = {fmt_num(area/a, 2)}$. Subtracting ${fmt_num(m1+m2+m4, 1)}$ gives $x = {corr}$.",
            "Complex Procedures",
        )

    def b_hard_metal_mass_cylinder_cone(r: random.Random) -> bool:
        # Machined brass pin = cylinder + cone, given density in g/cm^3 -> mass in kg
        rad = r.randint(2, 6)
        h_cyl = r.randint(6, 16)
        h_cone = r.randint(3, 9)
        density = r.choice([7.85, 8.4, 8.96, 2.7])
        vol = math.pi * rad * rad * h_cyl + (1.0 / 3.0) * math.pi * rad * rad * h_cone
        mass_kg = round((vol * density) / 1000.0, 2)
        corr, wrongs = numeric_distractors(
            mass_kg,
            decimals=2,
            unit="kg",
            custom_vals=[round(vol * density, 1), round(vol / density, 2), round(mass_kg * 2.0, 2), round(mass_kg + 1.5, 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Density & Composite Mass",
            f"A machined metal pin consists of a cylinder ($r = {rad}$ cm, $h = {h_cyl}$ cm) joined cleanly to a cone ($r = {rad}$ cm, $h = {h_cone}$ cm). If the metal density is ${density}\\text{{ g/cm}}^3$, calculate the pin's mass in kg (to 2 d.p.).",
            corr,
            wrongs,
            f"Total $V = \\pi({rad})^2({h_cyl}) + \\frac{{1}}{{3}}\\pi({rad})^2({h_cone}) = {fmt_num(vol, 2)}\\text{{ cm}}^3$. Mass $= {fmt_num(vol*density, 1)}\\text{{ g}} = {corr}$.",
            "Problem Solving",
        )

    def b_hard_melt_sphere_to_cylinder(r: random.Random) -> bool:
        r_sph = r.randint(3, 9)
        r_cyl = r.randint(2, 6)
        # 4/3 pi r_sph^3 = pi r_cyl^2 * h => h = 4 * r_sph^3 / (3 * r_cyl^2)
        h_cyl = round((4.0 * (r_sph ** 3)) / (3.0 * (r_cyl ** 2)), 2)
        corr, wrongs = numeric_distractors(
            h_cyl,
            decimals=2,
            unit="cm",
            custom_vals=[round((4.0 * (r_sph ** 2)) / (r_cyl ** 2), 2), round(h_cyl * 2.0, 2), round(h_cyl / 2.0, 2), round(h_cyl + 3.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Volume Conservation",
            f"A solid lead sphere of radius ${r_sph}$ cm is melted and recast into a solid right cylinder of radius ${r_cyl}$ cm. Calculate the height of the cylinder (to 2 d.p.).",
            corr,
            wrongs,
            f"Equate volumes: $\\frac{{4}}{{3}}\\pi({r_sph})^3 = \\pi({r_cyl})^2 h \\implies h = \\frac{{4({r_sph})^3}}{{3({r_cyl})^2}} = {fmt_num(h_cyl, 2)}\\text{{ cm}}$.",
            "Problem Solving",
        )

    builders = {
        "easy": [
            b_easy_cylinder_vol_sa,
            b_easy_cone_vol,
            b_easy_sphere_vol_sa,
            b_easy_mid_ordinate_4,
        ],
        "medium": [
            b_med_simpsons_rule,
            b_med_cone_slant_tsa,
            b_med_hollow_pipe_vol,
            b_med_scale_factor_vol_sa,
        ],
        "hard": [
            b_hard_silo_cylinder_hemisphere,
            b_hard_mid_ordinate_solve_unknown,
            b_hard_metal_mass_cylinder_cone,
            b_hard_melt_sphere_to_cylinder,
        ],
    }

    run_balanced_builders(builders, targets, counts, rng)
    return questions


def main() -> None:
    qs = generate()
    out_file = os.path.join(_HERE, "paper2_tech_mensuration.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(qs)} Technical Math Mensuration questions -> {out_file}")


if __name__ == "__main__":
    main()
