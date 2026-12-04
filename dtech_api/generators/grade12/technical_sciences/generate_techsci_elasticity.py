"""CAPS Grade 12 Technical Sciences — Paper 1: Elasticity, Hooke's Law, Stress/Strain, Young's Modulus & Hydraulics."""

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

from _techsci_common import (  # noqa: E402
    G,
    fmt_num,
    get_target_counts,
    make_adder,
    numeric_distractors,
    run_balanced_builders,
    sci_distractors,
)


def generate() -> List[Dict[str, Any]]:
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions: List[Dict[str, Any]] = []
    seen_texts: set = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}

    add_q = make_adder(
        questions, seen_texts, counts, targets, "Elasticity & Hydraulics", "Paper 1"
    )

    # ---------------- EASY ----------------
    def b_easy_hookes_law(r: random.Random) -> bool:
        k = r.randint(120, 4500)
        ext_mm = r.randint(4, 85)
        ext_m = ext_mm / 1000.0
        force = round(k * ext_m, 2)
        corr, wrongs = numeric_distractors(
            force,
            decimals=2,
            unit="N",
            custom_vals=[round(k * ext_mm, 2), round(k / ext_m, 2), round(force * 0.5, 2), round(force * 10.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Hooke's Law",
            f"A helical suspension spring with spring constant $k = {k}\\text{{ N/m}}$ stretches by ${ext_mm}$ mm within its elastic limit. Calculate the restoring force.",
            corr,
            wrongs,
            f"Convert extension: $\\Delta x = {ext_m:.3f}$ m. By Hooke's law, $F = kx = {k} \\times {ext_m:.3f} = {corr}$.",
            "Routine Procedures",
        )

    def b_easy_tensile_stress(r: random.Random) -> bool:
        force_kn = round(r.uniform(8.0, 160.0), 1)
        area_cm2 = round(r.uniform(1.5, 25.0), 1)
        # sigma in MPa: (force_kn * 1e3) / (area_cm2 * 1e-4) / 1e6 = (force_kn * 10) / area_cm2
        stress_mpa = round((force_kn * 10.0) / area_cm2, 2)
        corr, wrongs = numeric_distractors(
            stress_mpa,
            decimals=2,
            unit="MPa",
            custom_vals=[round(force_kn / area_cm2, 2), round(stress_mpa * 10.0, 2), round(stress_mpa / 10.0, 2), round(stress_mpa * 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Stress & Strain",
            f"A steel tie rod of cross-sectional area ${fmt_num(area_cm2, 1)}\\text{{ cm}}^2$ carries a tensile load of ${fmt_num(force_kn, 1)}$ kN. Calculate the tensile stress in MPa (to 2 d.p.).",
            corr,
            wrongs,
            f"$A = {fmt_num(area_cm2, 1)} \\times 10^{{-4}}\\text{{ m}}^2$ and $F = {fmt_num(force_kn, 1)} \\times 10^3$ N. $\\sigma = F/A = {corr}$.",
            "Routine Procedures",
        )

    def b_easy_strain_calc(r: random.Random) -> bool:
        l0_m = round(r.uniform(1.2, 6.5), 2)
        dl_mm = round(r.uniform(0.6, 12.0), 2)
        strain = (dl_mm / 1000.0) / l0_m
        corr, wrongs = sci_distractors(
            strain,
            unit="",
            decimals=2,
            custom_vals=[dl_mm / l0_m, (dl_mm / 100.0) / l0_m, strain * 0.5, strain * 2.0],
        )
        return add_q(
            "easy",
            "Stress & Strain",
            f"An alloy bar of original length ${fmt_num(l0_m, 2)}$ m extends by ${fmt_num(dl_mm, 2)}$ mm under tension. Calculate the tensile strain.",
            corr,
            wrongs,
            f"$\\varepsilon = \\dfrac{{\\Delta L}}{{L_0}} = \\dfrac{{{dl_mm/1000:.5f}}}{{{fmt_num(l0_m, 2)}}} = {corr}$.",
            "Knowledge",
        )

    def b_easy_hydraulic_area_force(r: random.Random) -> bool:
        a1 = round(r.uniform(4.0, 28.0), 1)
        a2 = round(a1 * r.uniform(4.0, 18.0), 1)
        f1 = r.randint(60, 450)
        f2 = round(f1 * (a2 / a1), 1)
        corr, wrongs = numeric_distractors(
            f2,
            decimals=1,
            unit="N",
            custom_vals=[round(f1 * (a1 / a2), 1), round(f2 * 2.0, 1), round(f2 / 2.0, 1), round(f1 + (a2 - a1), 1)],
            allow_negative=False,
        )
        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": "Hydraulic Press Specifications",
                "headers": ["Piston", "Area (cm²)", "Force (N)"],
                "rows": [
                    ["Input (Small)", fmt_num(a1, 1), str(f1)],
                    ["Output (Large)", fmt_num(a2, 1), "F2"],
                ],
            },
        }
        return add_q(
            "easy",
            "Pascal's Law & Hydraulics",
            f"A hydraulic jack has an input piston area of ${fmt_num(a1, 1)}\\text{{ cm}}^2$ and an output piston area of ${fmt_num(a2, 1)}\\text{{ cm}}^2$. If ${f1}$ N is applied to the input piston, calculate the output force $F_2$.",
            corr,
            wrongs,
            f"By Pascal's principle, $\\frac{{F_1}}{{A_1}} = \\frac{{F_2}}{{A_2}} \\implies F_2 = {f1} \\times \\frac{{{fmt_num(a2, 1)}}}{{{fmt_num(a1, 1)}}} = {corr}$.",
            "Routine Procedures",
            diagram=diag,
        )

    # ---------------- MEDIUM ----------------
    def b_med_youngs_modulus(r: random.Random) -> bool:
        force_kn = round(r.uniform(15.0, 140.0), 1)
        l0 = round(r.uniform(1.5, 4.5), 2)
        area_mm2 = r.randint(40, 320)
        dl_mm = round(r.uniform(0.5, 4.2), 2)
        # E = (F * L0) / (A * dL) in GPa
        force_n = force_kn * 1000.0
        area_m2 = area_mm2 * 1e-6
        dl_m = dl_mm * 1e-3
        e_gpa = round((force_n * l0) / (area_m2 * dl_m) / 1e9, 2)
        corr, wrongs = numeric_distractors(
            e_gpa,
            decimals=2,
            unit="GPa",
            custom_vals=[round(e_gpa / 10.0, 2), round(e_gpa * 10.0, 2), round(e_gpa / 2.0, 2), round(e_gpa * 2.0, 2)],
            allow_negative=False,
        )
        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": "Tensile Test Measurements",
                "headers": ["Parameter", "Value"],
                "rows": [
                    ["Applied Force F", f"{fmt_num(force_kn, 1)} kN"],
                    ["Original Length L0", f"{fmt_num(l0, 2)} m"],
                    ["Area A", f"{area_mm2} mm²"],
                    ["Extension ΔL", f"{fmt_num(dl_mm, 2)} mm"],
                ],
            },
        }
        return add_q(
            "medium",
            "Young's Modulus",
            f"In a tensile test on a metal specimen of length ${fmt_num(l0, 2)}$ m and cross-sectional area ${area_mm2}\\text{{ mm}}^2$, a load of ${fmt_num(force_kn, 1)}$ kN produces an extension of ${fmt_num(dl_mm, 2)}$ mm. Calculate Young's modulus $E$ in GPa (to 2 d.p.).",
            corr,
            wrongs,
            f"$\\sigma = F/A$, $\\varepsilon = \\Delta L/L_0$, so $E = \\dfrac{{F L_0}}{{A \\Delta L}} = {corr}$.",
            "Complex Procedures",
            diagram=diag,
        )

    def b_med_hydraulic_diameters(r: random.Random) -> bool:
        d1 = r.randint(15, 55)
        d2 = d1 * r.randint(3, 8) + r.randint(0, 15)
        f1 = r.randint(80, 500)
        f2 = round(f1 * ((d2 / d1) ** 2), 1)
        wrong_linear = round(f1 * (d2 / d1), 1)
        wrong_inv = round(f1 * ((d1 / d2) ** 2), 1)
        corr, wrongs = numeric_distractors(
            f2,
            decimals=1,
            unit="N",
            custom_vals=[wrong_linear, wrong_inv, round(f2 * 2.0, 1), round(f2 / 2.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Hydraulic Diameter Ratio",
            f"A circular hydraulic lift has a small plunger of diameter ${d1}$ mm and a main ram of diameter ${d2}$ mm. If an effort of ${f1}$ N is exerted on the small plunger, calculate the maximum load lifted (to 1 d.p.).",
            corr,
            wrongs,
            f"Since area $\\propto d^2$, $F_2 = F_1\\left(\\dfrac{{d_2}}{{d_1}}\\right)^2 = {f1}\\left(\\dfrac{{{d2}}}{{{d1}}}\\right)^2 = {corr}$.",
            "Routine Procedures",
        )

    def b_med_hydrostatic_pressure(r: random.Random) -> bool:
        rho = r.choice([1000, 1025, 850, 920, 13600])
        fluid = {1000: "fresh water", 1025: "seawater", 850: "hydraulic oil", 920: "mineral oil", 13600: "mercury"}[rho]
        depth = round(r.uniform(1.2, 24.0), 1)
        p_kpa = round((rho * G * depth) / 1000.0, 2)
        corr, wrongs = numeric_distractors(
            p_kpa,
            decimals=2,
            unit="kPa",
            custom_vals=[round(rho * depth / 1000.0, 2), round(p_kpa * 10.0, 2), round(p_kpa / 2.0, 2), round(p_kpa * 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Hydrostatic Pressure",
            f"Calculate the gauge pressure (in kPa, to 2 d.p.) at a depth of ${fmt_num(depth, 1)}$ m in {fluid} of density ${rho}\\text{{ kg/m}}^3$ (use $g = 9.8\\text{{ m/s}}^2$).",
            corr,
            wrongs,
            f"$P = \\rho g h = {rho} \\times 9.8 \\times {fmt_num(depth, 1)} = {fmt_num(rho * G * depth, 1)}$ Pa $= {corr}$.",
            "Routine Procedures",
        )

    def b_med_extension_from_E(r: random.Random) -> bool:
        e_gpa = r.choice([70, 110, 190, 200, 210])
        l0 = round(r.uniform(1.5, 5.0), 2)
        area_mm2 = r.randint(50, 280)
        force_kn = round(r.uniform(12.0, 95.0), 1)
        dl_mm = round(((force_kn * 1000.0) * l0) / ((area_mm2 * 1e-6) * (e_gpa * 1e9)) * 1000.0, 2)
        corr, wrongs = numeric_distractors(
            dl_mm,
            decimals=2,
            unit="mm",
            custom_vals=[round(dl_mm * 10.0, 2), round(dl_mm / 10.0, 2), round(dl_mm * 2.0, 2), round(dl_mm * 0.5, 2)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Young's Modulus",
            f"A structural wire of length ${fmt_num(l0, 2)}$ m, area ${area_mm2}\\text{{ mm}}^2$, and Young's modulus $E = {e_gpa}$ GPa supports a load of ${fmt_num(force_kn, 1)}$ kN. Calculate its extension in mm (to 2 d.p.).",
            corr,
            wrongs,
            f"$\\Delta L = \\dfrac{{F L_0}}{{A E}} = {corr}$.",
            "Complex Procedures",
        )

    # ---------------- HARD ----------------
    def b_hard_hydraulic_stroke_work(r: random.Random) -> bool:
        d1 = r.randint(20, 50)
        d2 = d1 * r.randint(3, 6) + r.randint(4, 20)
        h1_mm = r.randint(60, 240)
        h2_mm = round(h1_mm * ((d1 / d2) ** 2), 2)
        wrong_linear = round(h1_mm * (d1 / d2), 2)
        wrong_flip = round(h1_mm * ((d2 / d1) ** 2), 2)
        corr, wrongs = numeric_distractors(
            h2_mm,
            decimals=2,
            unit="mm",
            custom_vals=[wrong_linear, wrong_flip, round(h2_mm * 2.0, 2), round(h2_mm + 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Hydraulic Volume Displacement",
            f"In a hydraulic press, the small piston (diameter ${d1}$ mm) moves downward by ${h1_mm}$ mm in one stroke. How far does the large piston (diameter ${d2}$ mm) rise in mm (to 2 d.p.)?",
            corr,
            wrongs,
            f"Volume displaced is conserved: $A_1 h_1 = A_2 h_2 \\implies h_2 = h_1\\left(\\dfrac{{d_1}}{{d_2}}\\right)^2 = {corr}$.",
            "Complex Procedures",
        )

    def b_hard_round_bar_max_load(r: random.Random) -> bool:
        diam_mm = r.randint(12, 48)
        limit_mpa = r.randint(140, 420)
        area_m2 = math.pi * ((diam_mm / 2000.0) ** 2)
        max_f_kn = round((limit_mpa * 1e6 * area_m2) / 1000.0, 2)
        wrong_diam = round((limit_mpa * 1e6 * math.pi * ((diam_mm / 1000.0) ** 2)) / 1000.0, 2)
        corr, wrongs = numeric_distractors(
            max_f_kn,
            decimals=2,
            unit="kN",
            custom_vals=[wrong_diam, round(max_f_kn / 2.0, 2), round(max_f_kn * 2.0, 2), round(max_f_kn * 0.75, 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Allowable Working Stress",
            f"A solid circular steel bolt has diameter ${diam_mm}$ mm and maximum safe tensile stress ${limit_mpa}$ MPa. Calculate the maximum safe load in kN (to 2 d.p.).",
            corr,
            wrongs,
            f"$A = \\pi r^2 = \\pi({diam_mm/2000:.4f})^2\\text{{ m}}^2$. $F_{{\\max}} = \\sigma_{{\\max}} A = {corr}$.",
            "Problem Solving",
        )

    def b_hard_spring_strain_energy(r: random.Random) -> bool:
        # Energy stored E = 1/2 F dx = 1/2 k dx^2
        k = r.randint(400, 4800)
        force = r.randint(80, 960)
        # dx = F / k -> E = F^2 / (2k)
        energy = round((force * force) / (2.0 * k), 2)
        wrong_no_half = round((force * force) / k, 2)
        corr, wrongs = numeric_distractors(
            energy,
            decimals=2,
            unit="J",
            custom_vals=[wrong_no_half, round(force / (2.0 * k), 2), round(energy * 2.0, 2), round(energy + 12.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Elastic Strain Energy",
            f"A shock absorber spring with stiffness $k = {k}\\text{{ N/m}}$ is compressed by a steady force of ${force}$ N. Calculate the elastic potential energy stored in the spring (to 2 d.p.).",
            corr,
            wrongs,
            f"$x = F/k = {fmt_num(force/k, 4)}$ m. Stored energy $E_p = \\frac{{1}}{{2}}kx^2 = \\frac{{F^2}}{{2k}} = {corr}$.",
            "Problem Solving",
        )

    builders = {
        "easy": [b_easy_hookes_law, b_easy_tensile_stress, b_easy_strain_calc, b_easy_hydraulic_area_force],
        "medium": [b_med_youngs_modulus, b_med_hydraulic_diameters, b_med_hydrostatic_pressure, b_med_extension_from_E],
        "hard": [b_hard_hydraulic_stroke_work, b_hard_round_bar_max_load, b_hard_spring_strain_energy],
    }

    run_balanced_builders(builders, targets, counts, rng)
    return questions


def main() -> None:
    qs = generate()
    out_file = os.path.join(_HERE, "paper1_elasticity_and_hydraulics.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(qs)} Tech Sci Elasticity questions -> {out_file}")


if __name__ == "__main__":
    main()
