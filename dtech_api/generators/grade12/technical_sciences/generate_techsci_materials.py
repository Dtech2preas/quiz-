"""CAPS Grade 12 Technical Sciences — Paper 2: Materials (Heat Capacity, Expansion, Alloys & Semiconductors)."""

from __future__ import annotations

import json
import os
import random
import sys
from typing import Any, Dict, List, Tuple

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from _techsci_common import (  # noqa: E402
    fmt_num,
    fmt_sci,
    get_target_counts,
    make_adder,
    numeric_distractors,
    run_balanced_builders,
    sci_distractors,
)

# (material_name, specific_heat_J_per_kgK, linear_coeff_per_K)
THERMAL_MATERIALS: List[Tuple[str, int, float]] = [
    ("Aluminium", 900, 2.3e-5),
    ("Copper", 385, 1.7e-5),
    ("Mild Steel", 470, 1.2e-5),
    ("Brass", 380, 1.9e-5),
    ("Cast Iron", 460, 1.1e-5),
    ("Zinc", 388, 3.0e-5),
    ("Nickel", 440, 1.3e-5),
    ("Lead", 128, 2.9e-5),
]


def generate() -> List[Dict[str, Any]]:
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions: List[Dict[str, Any]] = []
    seen_texts: set = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}

    add_q = make_adder(
        questions, seen_texts, counts, targets, "Materials & Thermal Properties", "Paper 2"
    )

    # ---------------- EASY ----------------
    def b_easy_heat_q_mcdt(r: random.Random) -> bool:
        mat, c_val, _ = r.choice(THERMAL_MATERIALS)
        mass = round(r.uniform(1.2, 18.0), 1)
        t1 = r.randint(15, 32)
        t2 = r.randint(65, 220)
        q_kj = round((mass * c_val * (t2 - t1)) / 1000.0, 2)
        corr, wrongs = numeric_distractors(
            q_kj,
            decimals=2,
            unit="kJ",
            custom_vals=[round(q_kj * 1000.0, 1), round((mass * c_val * t2) / 1000.0, 2), round(q_kj / 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Specific Heat Capacity",
            f"Calculate the thermal energy required (in kJ, to 2 d.p.) to heat a ${fmt_num(mass, 1)}$ kg block of {mat} ($c = {c_val}\\text{{ J/kg}}\\cdot\\text{{K}}$) from ${t1}^\\circ\\text{{C}}$ to ${t2}^\\circ\\text{{C}}$.",
            corr,
            wrongs,
            f"$Q = mc\\Delta T = {fmt_num(mass, 1)} \\times {c_val} \\times ({t2} - {t1}) = {fmt_num(mass*c_val*(t2-t1), 0)}$ J $= {corr}$.",
            "Routine Procedures",
        )

    def b_easy_thermal_expansion_dl(r: random.Random) -> bool:
        mat, _, alpha = r.choice(THERMAL_MATERIALS)
        l0 = r.randint(6, 45)
        dt = r.randint(18, 95)
        dl_mm = round(alpha * l0 * dt * 1000.0, 2)
        corr, wrongs = numeric_distractors(
            dl_mm,
            decimals=2,
            unit="mm",
            custom_vals=[round(alpha * l0 * dt, 5), round(dl_mm * 10.0, 2), round(dl_mm * 0.5, 2)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Linear Thermal Expansion",
            f"A {mat} structural beam of original length ${l0}$ m ($\\alpha = {fmt_sci(alpha, decimals=1, math_wrap=False)}\\text{{ K}}^{{-1}}$) experiences a temperature rise of ${dt}\\text{{ K}}$. Calculate the increase in length in mm (to 2 d.p.).",
            corr,
            wrongs,
            f"$\\Delta L = \\alpha L_0 \\Delta T = ({fmt_sci(alpha, decimals=1, math_wrap=False)})({l0})({dt}) = {fmt_num(dl_mm/1000, 5)}$ m $= {corr}$.",
            "Routine Procedures",
        )

    def b_easy_alloy_mass_pct(r: random.Random) -> bool:
        alloys = [
            ("Brass", "Copper", r.randint(60, 75), "Zinc"),
            ("Bronze", "Copper", r.randint(82, 92), "Tin"),
            ("Lead-free Solder", "Tin", r.randint(92, 97), "Silver/Copper"),
            ("Duralumin", "Aluminium", r.randint(91, 96), "Copper/Magnesium"),
        ]
        alloy_name, main_el, pct, _ = r.choice(alloys)
        total_kg = r.randint(15, 250)
        mass_main = round(total_kg * (pct / 100.0), 2)
        mass_rem = round(total_kg - mass_main, 2)
        corr, wrongs = numeric_distractors(
            mass_main,
            decimals=2,
            unit="kg",
            custom_vals=[mass_rem, float(total_kg), round(mass_main * 0.5, 2)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Engineering Alloys",
            f"A batch of ${total_kg}$ kg of {alloy_name} alloy contains ${pct}\\%$ {main_el} by mass. Calculate the mass of {main_el} in the alloy.",
            corr,
            wrongs,
            f"$m = {total_kg} \\times \\frac{{{pct}}}{{100}} = {corr}$.",
            "Knowledge",
        )

    def b_easy_led_series_resistor(r: random.Random) -> bool:
        vs = r.choice([5.0, 6.0, 9.0, 12.0, 15.0, 24.0])
        vf = round(r.choice([0.7, 1.8, 2.0, 2.1, 2.2, 3.0, 3.2]), 1)
        i_ma = r.randint(10, 35)
        res = round((vs - vf) / (i_ma / 1000.0), 1)
        wrong_no_vf = round(vs / (i_ma / 1000.0), 1)
        corr, wrongs = numeric_distractors(
            res,
            decimals=1,
            unit="Ω",
            custom_vals=[wrong_no_vf, round((vs + vf) / (i_ma / 1000.0), 1), round(res * 2.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Semiconductor Diodes",
            f"An LED with forward voltage drop $V_f = {fmt_num(vf, 1)}$ V is powered by a ${fmt_num(vs, 1)}$ V DC supply. Calculate the series current-limiting resistor required to set the diode current to ${i_ma}$ mA (to 1 d.p.).",
            corr,
            wrongs,
            f"$R = \\dfrac{{V_s - V_f}}{{I}} = \\dfrac{{{fmt_num(vs, 1)} - {fmt_num(vf, 1)}}}{{{i_ma} \\times 10^{{-3}}}} = {corr}$.",
            "Routine Procedures",
        )

    # ---------------- MEDIUM ----------------
    def b_med_heating_time_power(r: random.Random) -> bool:
        mat, c_val, _ = r.choice(THERMAL_MATERIALS + [("Water", 4184, 0.0)])
        mass = round(r.uniform(2.0, 15.0), 1)
        t1 = r.randint(18, 28)
        t2 = r.randint(60, 98)
        power_w = r.randrange(800, 3600, 200)
        time_s = round((mass * c_val * (t2 - t1)) / power_w, 1)
        corr, wrongs = numeric_distractors(
            time_s,
            decimals=1,
            unit="s",
            custom_vals=[round(time_s / 60.0, 1), round((mass * c_val * t2) / power_w, 1), round(time_s * 2.0, 1)],
            allow_negative=False,
        )
        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": f"Thermal Heating Data ({mat})",
                "headers": ["Property", "Value"],
                "rows": [
                    ["Mass", f"{fmt_num(mass, 1)} kg"],
                    ["Specific Heat c", f"{c_val} J/kg·K"],
                    ["ΔT", f"{t2 - t1} K"],
                    ["Heater Power", f"{power_w} W"],
                ],
            },
        }
        return add_q(
            "medium",
            "Electrical Heating & Specific Heat",
            f"A ${power_w}$ W electric immersion element heats ${fmt_num(mass, 1)}$ kg of {mat} ($c = {c_val}\\text{{ J/kg}}\\cdot\\text{{K}}$) from ${t1}^\\circ\\text{{C}}$ to ${t2}^\\circ\\text{{C}}$ assuming no heat loss. Calculate the heating time in seconds (to 1 d.p.).",
            corr,
            wrongs,
            f"$t = \\dfrac{{mc\\Delta T}}{{P}} = \\dfrac{{{fmt_num(mass, 1)} \\times {c_val} \\times {t2-t1}}}{{{power_w}}} = {corr}$.",
            "Routine Procedures",
            diagram=diag,
        )

    def b_med_find_specific_heat(r: random.Random) -> bool:
        mass = round(r.uniform(1.5, 9.5), 1)
        dt = r.randint(25, 110)
        q_kj = round(r.uniform(45.0, 280.0), 1)
        c_calc = round((q_kj * 1000.0) / (mass * dt), 1)
        corr, wrongs = numeric_distractors(
            c_calc,
            decimals=1,
            unit="J/(kg·K)",
            custom_vals=[round(c_calc / 1000.0, 2), round(c_calc * 2.0, 1), round(c_calc / 2.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Specific Heat Capacity",
            f"Supplying ${fmt_num(q_kj, 1)}$ kJ of heat energy raises the temperature of a ${fmt_num(mass, 1)}$ kg metal sample by ${dt}$ K. Calculate the specific heat capacity of the metal (to 1 d.p.).",
            corr,
            wrongs,
            f"$c = \\dfrac{{Q}}{{m\\Delta T}} = \\dfrac{{{fmt_num(q_kj, 1)} \\times 10^3}}{{{fmt_num(mass, 1)} \\times {dt}}} = {corr}$.",
            "Routine Procedures",
        )

    def b_med_thermal_expansion_alpha(r: random.Random) -> bool:
        l0 = round(r.uniform(4.0, 28.0), 1)
        dt = r.randint(25, 120)
        alpha_true = round(r.uniform(1.0, 3.2), 2) * 1e-5
        dl_mm = round(alpha_true * l0 * dt * 1000.0, 2)
        alpha_calc = (dl_mm / 1000.0) / (l0 * dt)
        corr, wrongs = sci_distractors(
            alpha_calc,
            unit="\\text{ K}^{-1}",
            decimals=2,
            custom_vals=[alpha_calc * 1000.0, alpha_calc * 0.5, alpha_calc * 2.0],
        )
        return add_q(
            "medium",
            "Linear Thermal Expansion",
            f"A ${fmt_num(l0, 1)}$ m metal bar expands by ${fmt_num(dl_mm, 2)}$ mm when heated through ${dt}$ K. Calculate its coefficient of linear thermal expansion $\\alpha$.",
            corr,
            wrongs,
            f"$\\alpha = \\dfrac{{\\Delta L}}{{L_0 \\Delta T}} = \\dfrac{{{dl_mm/1000:.5f}}}{{{fmt_num(l0, 1)} \\times {dt}}} = {corr}$.",
            "Complex Procedures",
        )

    def b_med_si_ge_forward_resistor(r: random.Random) -> bool:
        mat, vf = r.choice([("Silicon", 0.7), ("Germanium", 0.3)])
        vs = round(r.uniform(4.5, 18.0), 1)
        res = r.randint(120, 1500)
        i_ma = round(((vs - vf) / res) * 1000.0, 2)
        wrong_no_vf = round((vs / res) * 1000.0, 2)
        corr, wrongs = numeric_distractors(
            i_ma,
            decimals=2,
            unit="mA",
            custom_vals=[wrong_no_vf, round(((vs + vf) / res) * 1000.0, 2), round(i_ma * 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "P-N Junction Diodes",
            f"A forward-biased {mat} diode ($V_f = {vf}$ V) is connected in series with a ${res}\\,\\Omega$ resistor across a ${fmt_num(vs, 1)}$ V DC source. Calculate the circuit current in mA (to 2 d.p.).",
            corr,
            wrongs,
            f"$I = \\dfrac{{V_s - V_f}}{{R}} = \\dfrac{{{fmt_num(vs, 1)} - {vf}}}{{{res}}} = {corr}$.",
            "Routine Procedures",
        )

    # ---------------- HARD ----------------
    def b_hard_calorimetry_equilibrium(r: random.Random) -> bool:
        mat, c_m, _ = r.choice(THERMAL_MATERIALS[:5])
        m_m = round(r.uniform(0.5, 4.0), 2)
        t_m = r.randint(120, 320)
        m_w = round(r.uniform(1.0, 5.0), 2)
        t_w = r.randint(15, 28)
        c_w = 4184.0
        t_f = round((m_m * c_m * t_m + m_w * c_w * t_w) / (m_m * c_m + m_w * c_w), 1)
        wrong_avg = round((t_m + t_w) / 2.0, 1)
        corr, wrongs = numeric_distractors(
            t_f,
            decimals=1,
            unit="°C",
            custom_vals=[wrong_avg, round(t_f + 12.0, 1), round(max(t_w + 1.0, t_f - 8.0), 1)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Thermal Equilibrium (Calorimetry)",
            f"A ${fmt_num(m_m, 2)}$ kg {mat} block ($c = {c_m}\\text{{ J/kg}}\\cdot\\text{{K}}$) at ${t_m}^\\circ\\text{{C}}$ is quenched in ${fmt_num(m_w, 2)}$ kg of water ($c = 4184\\text{{ J/kg}}\\cdot\\text{{K}}$) at ${t_w}^\\circ\\text{{C}}$. Assuming negligible heat loss, calculate the final equilibrium temperature (to 1 d.p.).",
            corr,
            wrongs,
            f"Equate heat lost by metal to heat gained by water: $m_m c_m (T_m - T_f) = m_w c_w (T_f - T_w) \\implies T_f = {corr}$.",
            "Problem Solving",
        )

    def b_hard_expansion_gap_temp_limit(r: random.Random) -> bool:
        # Steel rail of length L0 laid at T1 with gap gap_mm -> find max temperature T_max before buckling
        mat, _, alpha = r.choice(THERMAL_MATERIALS[:5])
        l0 = r.randint(12, 36)
        t1 = r.randint(12, 24)
        gap_mm = round(r.uniform(3.0, 14.0), 1)
        dt_max = (gap_mm / 1000.0) / (alpha * l0)
        t_max = round(t1 + dt_max, 1)
        corr, wrongs = numeric_distractors(
            t_max,
            decimals=1,
            unit="°C",
            custom_vals=[round(dt_max, 1), round(t_max - t1, 1), round(t_max + 15.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Expansion Allowance",
            f"A {mat} rail section of length ${l0}$ m ($\\alpha = {fmt_sci(alpha, decimals=1, math_wrap=False)}\\text{{ K}}^{{-1}}$) is laid at ${t1}^\\circ\\text{{C}}$ with a ${fmt_num(gap_mm, 1)}$ mm expansion gap. At what temperature (to 1 d.p.) will the gap close completely?",
            corr,
            wrongs,
            f"$\\Delta T = \\dfrac{{\\Delta L}}{{\\alpha L_0}} = {fmt_num(dt_max, 1)}$ K, so $T_{{\\max}} = {t1} + {fmt_num(dt_max, 1)} = {corr}$.",
            "Complex Procedures",
        )

    def b_hard_boiler_efficiency_heating(r: random.Random) -> bool:
        m_w = round(r.uniform(5.0, 45.0), 1)
        t1 = r.randint(16, 25)
        t2 = r.randint(75, 98)
        power_kw = round(r.uniform(2.0, 6.0), 1)
        eff = r.randint(72, 92)
        c_w = 4184.0
        q_needed = m_w * c_w * (t2 - t1)
        p_useful = power_kw * 1000.0 * (eff / 100.0)
        t_mins = round((q_needed / p_useful) / 60.0, 1)
        wrong_ideal = round((q_needed / (power_kw * 1000.0)) / 60.0, 1)
        corr, wrongs = numeric_distractors(
            t_mins,
            decimals=1,
            unit="min",
            custom_vals=[wrong_ideal, round(t_mins * 0.5, 1), round(t_mins * 2.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Thermal Efficiency & Boilers",
            f"An electric geyser rated at ${fmt_num(power_kw, 1)}$ kW and ${eff}\\%$ thermal efficiency heats ${fmt_num(m_w, 1)}$ kg of water ($c = 4184\\text{{ J/kg}}\\cdot\\text{{K}}$) from ${t1}^\\circ\\text{{C}}$ to ${t2}^\\circ\\text{{C}}$. Calculate the heating time in minutes (to 1 d.p.).",
            corr,
            wrongs,
            f"$Q = {fmt_num(q_needed/1000, 1)}$ kJ, $P_{{\\text{{useful}}}} = {fmt_num(p_useful, 1)}$ W. $t = Q/P_{{\\text{{useful}}}} = {corr}$.",
            "Problem Solving",
        )

    builders = {
        "easy": [b_easy_heat_q_mcdt, b_easy_thermal_expansion_dl, b_easy_alloy_mass_pct, b_easy_led_series_resistor],
        "medium": [b_med_heating_time_power, b_med_find_specific_heat, b_med_thermal_expansion_alpha, b_med_si_ge_forward_resistor],
        "hard": [b_hard_calorimetry_equilibrium, b_hard_expansion_gap_temp_limit, b_hard_boiler_efficiency_heating],
    }

    run_balanced_builders(builders, targets, counts, rng)
    return questions


def main() -> None:
    qs = generate()
    out_file = os.path.join(_HERE, "paper2_materials.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(qs)} Tech Sci Materials questions -> {out_file}")


if __name__ == "__main__":
    main()
