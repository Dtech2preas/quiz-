"""CAPS Grade 12 Technical Sciences — Paper 1: Electricity, Internal Resistance, Power & Capacitors."""

from __future__ import annotations

import json
import os
import random
import sys
from typing import Any, Dict, List

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from _techsci_common import (  # noqa: E402
    EPS0,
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
        questions, seen_texts, counts, targets, "Electricity & Capacitors", "Paper 1"
    )

    # ---------------- EASY ----------------
    def b_easy_ohms_law(r: random.Random) -> bool:
        res = round(r.uniform(2.5, 65.0), 1)
        curr = round(r.uniform(0.4, 8.5), 2)
        volt = round(curr * res, 2)
        corr, wrongs = numeric_distractors(
            volt,
            decimals=2,
            unit="V",
            custom_vals=[round(res / curr, 2), round(curr / res, 2), round(volt * 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Ohm's Law",
            f"A heating resistor of ${fmt_num(res, 1)}\\,\\Omega$ carries a steady current of ${fmt_num(curr, 2)}$ A. Calculate the potential difference across the resistor (to 2 d.p.).",
            corr,
            wrongs,
            f"$V = IR = {fmt_num(curr, 2)} \\times {fmt_num(res, 1)} = {corr}$.",
            "Knowledge",
        )

    def b_easy_series_parallel_r(r: random.Random) -> bool:
        r1 = r.randint(3, 30)
        r2 = r.randint(4, 36)
        is_parallel = r.random() < 0.65
        if is_parallel:
            req = round((r1 * r2) / (r1 + r2), 2)
            wrong_sum = float(r1 + r2)
            corr, wrongs = numeric_distractors(
                req,
                decimals=2,
                unit="Ω",
                custom_vals=[wrong_sum, round((r1 + r2) / (r1 * r2), 3), round(req * 2.0, 2)],
                allow_negative=False,
            )
            diag = {
                "type": "circuit",
                "config": {
                    "battery": 12,
                    "internal_r": 0,
                    "r1": r1,
                    "r2": r2,
                    "config": "parallel",
                    "ammeter": True,
                    "voltmeter": False,
                    "title": "Parallel Resistor Network",
                },
            }
            return add_q(
                "easy",
                "Equivalent Resistance",
                f"Resistors $R_1 = {r1}\\,\\Omega$ and $R_2 = {r2}\\,\\Omega$ are connected in parallel. Calculate their total equivalent resistance (to 2 d.p.).",
                corr,
                wrongs,
                f"$\\frac{{1}}{{R_p}} = \\frac{{1}}{{{r1}}} + \\frac{{1}}{{{r2}}} \\implies R_p = \\frac{{{r1}\\times {r2}}}{{{r1}+{r2}}} = {corr}$.",
                "Routine Procedures",
                diagram=diag,
            )
        req = float(r1 + r2)
        corr, wrongs = numeric_distractors(
            req,
            decimals=1,
            unit="Ω",
            custom_vals=[round((r1 * r2) / (r1 + r2), 2), float(abs(r1 - r2) + 1), round(req * 2.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Equivalent Resistance",
            f"Two workshop loads $R_1 = {r1}\\,\\Omega$ and $R_2 = {r2}\\,\\Omega$ are connected in series. Determine their total resistance.",
            corr,
            wrongs,
            f"In series, $R_s = R_1 + R_2 = {r1} + {r2} = {corr}$.",
            "Knowledge",
        )

    def b_easy_capacitor_qv(r: random.Random) -> bool:
        cap_uf = r.randint(10, 820)
        volt = r.randint(6, 120)
        q_mc = round((cap_uf * volt) / 1000.0, 2)
        corr, wrongs = numeric_distractors(
            q_mc,
            decimals=2,
            unit="mC",
            custom_vals=[round(cap_uf / volt, 2), round(q_mc * 1000.0, 1), round(0.5 * cap_uf * volt / 1000.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Capacitors",
            f"A ${cap_uf}\\,\\mu\\text{{F}}$ capacitor is charged across a ${volt}$ V DC supply. Calculate the charge stored on one plate in millicoulombs (mC, to 2 d.p.).",
            corr,
            wrongs,
            f"$Q = CV = ({cap_uf} \\times 10^{{-6}})({volt}) = {corr}$.",
            "Routine Procedures",
        )

    def b_easy_power_vi(r: random.Random) -> bool:
        volt = r.choice([12, 24, 110, 220, 230, 240])
        curr = round(r.uniform(1.2, 16.5), 2)
        pw = round(volt * curr, 1)
        corr, wrongs = numeric_distractors(
            pw,
            decimals=1,
            unit="W",
            custom_vals=[round(volt / curr, 1), round(pw * 2.0, 1), round(pw / 2.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Electrical Power",
            f"A power drill operates at ${volt}$ V and draws ${fmt_num(curr, 2)}$ A. Calculate the electrical power drawn (to 1 d.p.).",
            corr,
            wrongs,
            f"$P = VI = {volt} \\times {fmt_num(curr, 2)} = {corr}$.",
            "Knowledge",
        )

    # ---------------- MEDIUM ----------------
    def b_med_internal_resistance_current(r: random.Random) -> bool:
        emf = r.randint(9, 24)
        r_int = round(r.uniform(0.4, 2.5), 1)
        r1 = r.randint(4, 18)
        r2 = r.randint(4, 18)
        r_ext = (r1 * r2) / (r1 + r2)
        curr = round(emf / (r_ext + r_int), 2)
        wrong_no_r = round(emf / r_ext, 2)
        wrong_ser = round(emf / (r1 + r2 + r_int), 2)
        corr, wrongs = numeric_distractors(
            curr,
            decimals=2,
            unit="A",
            custom_vals=[wrong_no_r, wrong_ser, round(curr * 2.0, 2)],
            allow_negative=False,
        )
        diag = {
            "type": "circuit",
            "config": {
                "battery": emf,
                "internal_r": r_int,
                "r1": r1,
                "r2": r2,
                "config": "parallel",
                "ammeter": True,
                "voltmeter": True,
                "title": "Battery EMF & Internal Resistance Circuit",
            },
        }
        return add_q(
            "medium",
            "EMF & Internal Resistance",
            f"A battery of EMF ${emf}$ V and internal resistance $r = {fmt_num(r_int, 1)}\\,\\Omega$ is connected across a parallel combination of $R_1 = {r1}\\,\\Omega$ and $R_2 = {r2}\\,\\Omega$. Calculate the total circuit current (to 2 d.p.).",
            corr,
            wrongs,
            f"$R_{{\\text{{ext}}}} = {fmt_num(r_ext, 2)}\\,\\Omega$, so $I = \\dfrac{{\\varepsilon}}{{R_{{\\text{{ext}}}} + r}} = {corr}$.",
            "Routine Procedures",
            diagram=diag,
        )

    def b_med_electricity_cost(r: random.Random) -> bool:
        power_kw = round(r.uniform(1.2, 5.5), 1)
        hours = round(r.uniform(1.5, 12.0), 1)
        tariff = round(r.uniform(2.15, 3.85), 2)
        cost = round(power_kw * hours * tariff, 2)
        corr, wrongs = numeric_distractors(
            cost,
            decimals=2,
            unit="R",
            custom_vals=[round(power_kw * 1000 * hours * tariff, 2), round(cost / 2.0, 2), round(cost * 2.0, 2)],
            allow_negative=False,
        )
        # Put R prefix cleanly
        corr_r = f"R{fmt_num(cost, 2)}"
        wrongs_r = [f"R{fmt_num(float(w.replace(' R', '')), 2)}" for w in wrongs if "R" in w]
        if len(wrongs_r) < 5:
            wrongs_r = [f"R{fmt_num(v, 2)}" for v in [cost * 1.25, cost * 0.75, cost * 2.0, cost * 0.5, cost + 12.0, max(1.0, cost - 8.0), cost * 1.5]]
        return add_q(
            "medium",
            "Cost of Electrical Energy",
            f"A {fmt_num(power_kw, 1)} kW workshop compressor runs continuously for {fmt_num(hours, 1)} hours at an electricity tariff of R{fmt_num(tariff, 2)} per kWh. Calculate the total energy cost.",
            corr_r,
            wrongs_r,
            f"$E = P \\times t = {fmt_num(power_kw, 1)} \\times {fmt_num(hours, 1)} = {fmt_num(power_kw * hours, 2)}$ kWh. Cost $= {fmt_num(power_kw * hours, 2)} \\times \\text{{R}}{fmt_num(tariff, 2)} = {corr_r}$.",
            "Routine Procedures",
        )

    def b_med_capacitor_geometry(r: random.Random) -> bool:
        area_cm2 = r.randint(40, 450)
        d_mm = round(r.uniform(0.5, 4.0), 1)
        cap = EPS0 * (area_cm2 * 1e-4) / (d_mm * 1e-3)
        corr, wrongs = sci_distractors(
            cap,
            unit="\\text{ F}",
            decimals=2,
            custom_vals=[cap * 10.0, cap * 0.1, EPS0 * area_cm2 / d_mm],
        )
        return add_q(
            "medium",
            "Parallel-Plate Capacitors",
            f"A parallel-plate capacitor with air between plates of area ${area_cm2}\\text{{ cm}}^2$ has plate separation $d = {fmt_num(d_mm, 1)}$ mm. Calculate its capacitance in scientific notation to 2 d.p. ($\\varepsilon_0 = 8.85 \\times 10^{{-12}}\\text{{ F/m}}$).",
            corr,
            wrongs,
            f"$C = \\dfrac{{\\varepsilon_0 A}}{{d}} = \\dfrac{{(8.85 \\times 10^{{-12}})({area_cm2} \\times 10^{{-4}})}}{{{d_mm} \\times 10^{{-3}}}} =$ {corr}.",
            "Routine Procedures",
        )

    def b_med_internal_r_graph_solve(r: random.Random) -> bool:
        emf = round(r.uniform(9.0, 24.0), 1)
        r_int = round(r.uniform(0.5, 2.5), 1)
        curr = round(r.uniform(1.5, 4.5), 1)
        v_term = round(emf - curr * r_int, 2)
        corr, wrongs = numeric_distractors(
            v_term,
            decimals=2,
            unit="V",
            custom_vals=[round(curr * r_int, 2), round(emf + curr * r_int, 2), round(emf, 2)],
            allow_negative=False,
        )
        diag = {
            "type": "internal_resistance_graph",
            "config": {
                "emf": emf,
                "r": r_int,
                "title": "Terminal Potential Difference vs Current",
            },
        }
        return add_q(
            "medium",
            "Internal Resistance & Lost Volts",
            f"A battery with EMF $\\varepsilon = {fmt_num(emf, 1)}$ V and internal resistance $r = {fmt_num(r_int, 1)}\\,\\Omega$ delivers a current of ${fmt_num(curr, 1)}$ A to an external load. Calculate the terminal potential difference across the battery (to 2 d.p.).",
            corr,
            wrongs,
            f"$V_{{\\text{{term}}}} = \\varepsilon - Ir = {fmt_num(emf, 1)} - ({fmt_num(curr, 1)})({fmt_num(r_int, 1)}) = {corr}$.",
            "Routine Procedures",
            diagram=diag,
        )

    # ---------------- HARD ----------------
    def b_hard_solve_internal_r_from_two_loads(r: random.Random) -> bool:
        emf = r.randint(12, 24)
        r_int = round(r.uniform(0.6, 2.4), 1)
        r_ext = r.randint(4, 14)
        curr = emf / (r_ext + r_int)
        v_term = round(curr * r_ext, 2)
        # Given emf and terminal PD v_term across external R_ext -> find r_int
        i_calc = v_term / r_ext
        r_calc = round((emf - v_term) / i_calc, 2)
        corr, wrongs = numeric_distractors(
            r_calc,
            decimals=2,
            unit="Ω",
            custom_vals=[round(v_term / i_calc, 2), round(emf / i_calc, 2), round(r_calc * 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "EMF & Internal Resistance",
            f"A battery of EMF ${emf}$ V is connected across an external resistor of ${r_ext}\\,\\Omega$, and the terminal potential difference drops to ${fmt_num(v_term, 2)}$ V. Calculate the internal resistance $r$ of the battery (to 2 d.p.).",
            corr,
            wrongs,
            f"$I = V/R = {fmt_num(v_term, 2)}/{r_ext} = {fmt_num(i_calc, 3)}$ A. $r = (\\varepsilon - V)/I = {corr}$.",
            "Complex Procedures",
        )

    def b_hard_capacitor_energy_stored(r: random.Random) -> bool:
        cap_uf = r.randint(40, 680)
        volt = r.randint(12, 240)
        energy_mj = round(0.5 * (cap_uf * 1e-6) * (volt * volt) * 1000.0, 2)
        wrong_no_half = round((cap_uf * 1e-6) * (volt * volt) * 1000.0, 2)
        wrong_no_sq = round(0.5 * (cap_uf * 1e-6) * volt * 1000.0, 2)
        corr, wrongs = numeric_distractors(
            energy_mj,
            decimals=2,
            unit="mJ",
            custom_vals=[wrong_no_half, wrong_no_sq, round(energy_mj * 0.5, 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Capacitor Energy",
            f"A ${cap_uf}\\,\\mu\\text{{F}}$ filter capacitor in a power supply is charged to ${volt}$ V. Calculate the electrical energy stored in millijoules (mJ, to 2 d.p.).",
            corr,
            wrongs,
            f"$U = \\frac{{1}}{{2}}CV^2 = 0.5 \\times ({cap_uf} \\times 10^{{-6}}) \\times {volt}^2 = {corr}$.",
            "Complex Procedures",
        )

    def b_hard_power_dissipated_branch_r(r: random.Random) -> bool:
        # Parallel branches r1, r2 connected across supply V -> find power in R1 only!
        volt = r.randint(12, 48)
        r1 = r.randint(4, 24)
        r2 = r.randint(6, 30)
        p1 = round((volt * volt) / r1, 2)
        p_tot = round((volt * volt) * (1.0 / r1 + 1.0 / r2), 2)
        wrong_r2 = round((volt * volt) / r2, 2)
        corr, wrongs = numeric_distractors(
            p1,
            decimals=2,
            unit="W",
            custom_vals=[p_tot, wrong_r2, round((volt * volt) / (r1 + r2), 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Power in Parallel Branches",
            f"Resistors $R_1 = {r1}\\,\\Omega$ and $R_2 = {r2}\\,\\Omega$ are connected in parallel across a ${volt}$ V ideal DC supply. Calculate the electrical power dissipated exclusively by $R_1$ (to 2 d.p.).",
            corr,
            wrongs,
            f"In parallel, full ${volt}$ V appears across $R_1$, so $P_1 = V^2/R_1 = {volt}^2/{r1} = {corr}$.",
            "Problem Solving",
        )

    builders = {
        "easy": [b_easy_ohms_law, b_easy_series_parallel_r, b_easy_capacitor_qv, b_easy_power_vi],
        "medium": [b_med_internal_resistance_current, b_med_electricity_cost, b_med_capacitor_geometry, b_med_internal_r_graph_solve],
        "hard": [b_hard_solve_internal_r_from_two_loads, b_hard_capacitor_energy_stored, b_hard_power_dissipated_branch_r],
    }

    run_balanced_builders(builders, targets, counts, rng)
    return questions


def main() -> None:
    qs = generate()
    out_file = os.path.join(_HERE, "paper1_electricity.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(qs)} Tech Sci Electricity questions -> {out_file}")


if __name__ == "__main__":
    main()
