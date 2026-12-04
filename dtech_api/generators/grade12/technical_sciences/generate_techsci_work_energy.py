"""CAPS Grade 12 Technical Sciences — Paper 1: Work, Energy, Conservation & Power."""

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
)


def generate() -> List[Dict[str, Any]]:
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions: List[Dict[str, Any]] = []
    seen_texts: set = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}

    add_q = make_adder(
        questions, seen_texts, counts, targets, "Work, Energy & Power", "Paper 1"
    )

    # ---------------- EASY ----------------
    def b_easy_work_done_angle(r: random.Random) -> bool:
        force = r.randint(25, 280)
        dist = r.randint(4, 45)
        ang = r.choice([0, 20, 25, 30, 35, 40, 45, 50, 60])
        work = round(force * dist * math.cos(math.radians(ang)), 1)
        wrong_sin = round(force * dist * math.sin(math.radians(ang if ang else 30)), 1)
        corr, wrongs = numeric_distractors(
            work,
            decimals=1,
            unit="J",
            custom_vals=[wrong_sin, float(force * dist), round(work * 2.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Mechanical Work",
            f"A force of ${force}$ N acts at ${ang}^\\circ$ above the horizontal displacement while pulling a pallet ${dist}$ m across a warehouse floor. Calculate the work done by the force (to 1 d.p.).",
            corr,
            wrongs,
            f"$W = F\\Delta x\\cos\\theta = {force} \\times {dist} \\times \\cos({ang}^\\circ) = {corr}$.",
            "Routine Procedures",
        )

    def b_easy_kinetic_energy(r: random.Random) -> bool:
        mass = r.randint(12, 1800)
        vel = round(r.uniform(3.0, 28.0), 1)
        ek = round(0.5 * mass * vel * vel, 1)
        corr, wrongs = numeric_distractors(
            ek,
            decimals=1,
            unit="J",
            custom_vals=[round(mass * vel * vel, 1), round(mass * vel, 1), round(0.5 * mass * vel, 1)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Kinetic & Potential Energy",
            f"Calculate the kinetic energy of a ${mass}$ kg trolley moving at ${fmt_num(vel, 1)}$ m/s.",
            corr,
            wrongs,
            f"$E_k = \\frac{{1}}{{2}}mv^2 = 0.5 \\times {mass} \\times ({fmt_num(vel, 1)})^2 = {corr}$.",
            "Knowledge",
        )

    def b_easy_potential_energy(r: random.Random) -> bool:
        mass = r.randint(15, 950)
        height = round(r.uniform(2.5, 42.0), 1)
        ep = round(mass * G * height, 1)
        corr, wrongs = numeric_distractors(
            ep,
            decimals=1,
            unit="J",
            custom_vals=[round(mass * height, 1), round(0.5 * mass * height * height, 1), round(ep * 2.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Kinetic & Potential Energy",
            f"A crane lifts a ${mass}$ kg steel beam vertically through a height of ${fmt_num(height, 1)}$ m. Calculate the gain in gravitational potential energy.",
            corr,
            wrongs,
            f"$E_p = mgh = {mass} \\times 9.8 \\times {fmt_num(height, 1)} = {corr}$.",
            "Knowledge",
        )

    def b_easy_power_basic(r: random.Random) -> bool:
        mass = r.randint(80, 1200)
        h = r.randint(4, 28)
        t = r.randint(5, 35)
        power_w = round((mass * G * h) / t, 1)
        corr, wrongs = numeric_distractors(
            power_w,
            decimals=1,
            unit="W",
            custom_vals=[round(mass * G * h * t, 1), round((mass * h) / t, 1), round(power_w * 2.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Mechanical Power",
            f"An electric hoist lifts a ${mass}$ kg load vertically by ${h}$ m at constant speed in ${t}$ s. Calculate its output power in Watts (to 1 d.p.).",
            corr,
            wrongs,
            f"$P = \\frac{{W}}{{\\Delta t}} = \\frac{{mgh}}{{\\Delta t}} = \\frac{{{mass} \\times 9.8 \\times {h}}}{{{t}}} = {corr}$.",
            "Routine Procedures",
        )

    # ---------------- MEDIUM ----------------
    def b_med_track_conservation(r: random.Random) -> bool:
        h1 = r.randint(14, 48)
        h2 = r.randint(2, h1 - 5)
        mass = r.randint(25, 220)
        v = round(math.sqrt(2.0 * G * (h1 - h2)), 2)
        wrong_h1 = round(math.sqrt(2.0 * G * h1), 2)
        wrong_no2 = round(math.sqrt(G * (h1 - h2)), 2)
        corr, wrongs = numeric_distractors(
            v,
            decimals=2,
            unit="m/s",
            custom_vals=[wrong_h1, wrong_no2, round(2.0 * G * (h1 - h2), 1)],
            allow_negative=False,
        )
        diag = {
            "type": "work_energy_track",
            "config": {
                "h1": h1,
                "h2": h2,
                "mass": mass,
                "track_label": "Frictionless Track",
                "title": "Mechanical Energy Conservation Track",
            },
        }
        return add_q(
            "medium",
            "Conservation of Mechanical Energy",
            f"A ${mass}$ kg cart starts from rest at height $h_1 = {h1}$ m on a frictionless roller track. Calculate its speed when passing over a lower crest at height $h_2 = {h2}$ m (to 2 d.p.).",
            corr,
            wrongs,
            f"$mgh_1 = mgh_2 + \\frac{{1}}{{2}}mv^2 \\implies v = \\sqrt{{2g(h_1 - h_2)}} = \\sqrt{{2(9.8)({h1-h2})}} = {corr}$.",
            "Routine Procedures",
            diagram=diag,
        )

    def b_med_power_force_velocity(r: random.Random) -> bool:
        force = r.randint(250, 4800)
        vel = round(r.uniform(4.0, 35.0), 1)
        p_kw = round((force * vel) / 1000.0, 2)
        corr, wrongs = numeric_distractors(
            p_kw,
            decimals=2,
            unit="kW",
            custom_vals=[round(force * vel, 1), round(force / vel, 2), round(p_kw * 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Power at Constant Speed",
            f"A truck maintains a constant speed of ${fmt_num(vel, 1)}$ m/s against a total resistive force of ${force}$ N on a level road. Calculate the driving power developed by the engine in kW (to 2 d.p.).",
            corr,
            wrongs,
            f"$P = Fv = {force} \\times {fmt_num(vel, 1)} = {fmt_num(force*vel, 1)}$ W $= {corr}$.",
            "Routine Procedures",
        )

    def b_med_work_energy_braking(r: random.Random) -> bool:
        mass = r.randrange(600, 2400, 50)
        v_i = r.randint(12, 34)
        dist = r.randint(18, 95)
        f_brake = round((0.5 * mass * v_i * v_i) / dist, 1)
        corr, wrongs = numeric_distractors(
            f_brake,
            decimals=1,
            unit="N",
            custom_vals=[round((mass * v_i * v_i) / dist, 1), round((mass * v_i) / dist, 1), round(f_brake * 0.5, 1)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Work-Energy Theorem",
            f"A ${mass}$ kg car travelling at ${v_i}$ m/s brakes uniformly to a complete stop over ${dist}$ m on a level road. Use the work-energy theorem to calculate the magnitude of the braking force (to 1 d.p.).",
            corr,
            wrongs,
            f"$W_{{\\text{{net}}}} = -F \\Delta x = 0 - \\frac{{1}}{{2}}mv_i^2 \\implies F = \\dfrac{{{mass}({v_i})^2}}{{2({dist})}} = {corr}$.",
            "Complex Procedures",
        )

    def b_med_motor_efficiency(r: random.Random) -> bool:
        mass = r.randint(120, 950)
        h = r.randint(5, 25)
        t = r.randint(6, 30)
        p_out = (mass * G * h) / t
        eff = r.randint(62, 92)
        p_in_kw = round((p_out / (eff / 100.0)) / 1000.0, 2)
        corr, wrongs = numeric_distractors(
            p_in_kw,
            decimals=2,
            unit="kW",
            custom_vals=[round(p_out / 1000.0, 2), round((p_out * (eff / 100.0)) / 1000.0, 2), round(p_in_kw * 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Power & Efficiency",
            f"A winch lift of efficiency ${eff}\\%$ raises a ${mass}$ kg load through ${h}$ m in ${t}$ s at constant speed. Calculate the electrical input power in kW (to 2 d.p.).",
            corr,
            wrongs,
            f"$P_{{\\text{{out}}}} = mgh/t = {fmt_num(p_out/1000, 3)}$ kW. Since $\\eta = P_{{\\text{{out}}}}/P_{{\\text{{in}}}}$, $P_{{\\text{{in}}}} = {corr}$.",
            "Complex Procedures",
        )

    # ---------------- HARD ----------------
    def b_hard_rough_incline_work_energy(r: random.Random) -> bool:
        mass = r.randint(15, 75)
        ang = r.randint(18, 42)
        dist = r.randint(6, 28)
        fk = r.randint(18, 120)
        # Starts from rest at top, slides down rough slope of length dist -> find v at bottom
        loss = fk * dist
        gain_p = mass * G * dist * math.sin(math.radians(ang))
        if gain_p <= loss + 40:
            fk = 15
            loss = fk * dist
        v_bot = round(math.sqrt(2.0 * (gain_p - loss) / mass), 2)
        wrong_no_fric = round(math.sqrt(2.0 * G * dist * math.sin(math.radians(ang))), 2)
        corr, wrongs = numeric_distractors(
            v_bot,
            decimals=2,
            unit="m/s",
            custom_vals=[wrong_no_fric, round(v_bot * 0.5, 2), round(v_bot * 1.5, 2)],
            allow_negative=False,
        )
        diag = {
            "type": "inclined_plane",
            "config": {
                "angle": ang,
                "mass": mass,
                "friction": True,
                "title": f"Rough Slope ({ang}°, length {dist} m)",
            },
        }
        return add_q(
            "hard",
            "Work-Energy on Rough Incline",
            f"A ${mass}$ kg crate starts from rest and slides ${dist}$ m down a ${ang}^\\circ$ incline against a constant kinetic friction force of ${fk}$ N. Calculate its speed at the bottom (to 2 d.p.).",
            corr,
            wrongs,
            f"$W_{{nc}} = -f_k d = \\Delta E_k + \\Delta E_p \\implies \\frac{{1}}{{2}}mv^2 = mg d\\sin({ang}^\\circ) - f_k d \\implies v = {corr}$.",
            "Problem Solving",
            diagram=diag,
        )

    def b_hard_pump_water_power(r: random.Random) -> bool:
        flow_lpm = r.randrange(120, 1800, 60)
        head = r.randint(8, 35)
        v_out = round(r.uniform(3.0, 12.0), 1)
        # 1 L water = 1 kg -> m/t = flow_lpm / 60 kg/s
        m_dot = flow_lpm / 60.0
        power_w = round(m_dot * (G * head + 0.5 * v_out * v_out), 1)
        wrong_no_ke = round(m_dot * G * head, 1)
        corr, wrongs = numeric_distractors(
            power_w,
            decimals=1,
            unit="W",
            custom_vals=[wrong_no_ke, round(power_w * 60.0, 1), round(power_w * 0.5, 1)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Pump Power & Kinetic Output",
            f"A mine pump delivers ${flow_lpm}$ litres of water ($1\\text{{ L}} = 1\\text{{ kg}}$) per minute from a shaft ${head}$ m deep, discharging it at ${fmt_num(v_out, 1)}$ m/s. Calculate the minimum useful output power required in Watts (to 1 d.p.).",
            corr,
            wrongs,
            f"$\\dot{{m}} = {flow_lpm}/60 = {fmt_num(m_dot, 2)}$ kg/s. $P = \\dot{{m}}(gh + \\frac{{1}}{{2}}v^2) = {corr}$.",
            "Problem Solving",
        )

    def b_hard_up_slope_power(r: random.Random) -> bool:
        mass = r.randrange(600, 2400, 100)
        ang = r.randint(6, 18)
        v = round(r.uniform(8.0, 22.0), 1)
        fk = r.randint(250, 950)
        f_engine = mass * G * math.sin(math.radians(ang)) + fk
        p_kw = round((f_engine * v) / 1000.0, 2)
        wrong_no_slope = round((fk * v) / 1000.0, 2)
        corr, wrongs = numeric_distractors(
            p_kw,
            decimals=2,
            unit="kW",
            custom_vals=[wrong_no_slope, round((mass * G * math.sin(math.radians(ang)) * v) / 1000.0, 2), round(p_kw * 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Engine Power on Incline",
            f"A ${mass}$ kg truck climbs a ${ang}^\\circ$ incline at a steady ${fmt_num(v, 1)}$ m/s against a total frictional resistance of ${fk}$ N. Calculate the required driving power in kW (to 2 d.p.).",
            corr,
            wrongs,
            f"$F = mg\\sin({ang}^\\circ) + f_k = {fmt_num(f_engine, 1)}$ N, so $P = Fv = {corr}$.",
            "Complex Procedures",
        )

    builders = {
        "easy": [b_easy_work_done_angle, b_easy_kinetic_energy, b_easy_potential_energy, b_easy_power_basic],
        "medium": [b_med_track_conservation, b_med_power_force_velocity, b_med_work_energy_braking, b_med_motor_efficiency],
        "hard": [b_hard_rough_incline_work_energy, b_hard_pump_water_power, b_hard_up_slope_power],
    }

    run_balanced_builders(builders, targets, counts, rng)
    return questions


def main() -> None:
    qs = generate()
    out_file = os.path.join(_HERE, "paper1_work_energy_and_power.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(qs)} Tech Sci Work/Energy questions -> {out_file}")


if __name__ == "__main__":
    main()
