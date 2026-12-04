"""Grade 12 Physical Sciences (Paper 1) — Work, Energy and Power generator."""

from __future__ import annotations

import json
import math
import os
import random
import time

from _physci_common import (
    G_ACC,
    get_target_counts,
    make_adder,
    phys_numeric_distractors,
    run_balanced_builders,
)

TOPIC_LABEL = "Work, Energy and Power"
BLOCKS = ["crate", "trolley", "block", "sled", "wooden box"]


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 1")

    # ---------------- EASY ----------------
    def b_easy_work_angled(r: random.Random) -> bool:
        f = r.randint(15, 160)
        dx = round(r.uniform(2.5, 25.0), 1)
        theta = r.choice([0, 25, 30, 35, 40, 45, 55, 60, 90])
        obj = r.choice(BLOCKS)
        w = f * dx * math.cos(math.radians(theta))
        diag = {"type": "free_body", "config": {"angle": theta, "fapp": f, "mass": r.randint(4, 15)}} if (0 < theta < 90 and r.random() < 0.35) else None
        if theta == 90:
            ans = r"$0\text{ J}$"
            wrongs = [
                f"${f * dx:.2f}\\text{{ J}}$",
                f"${f * dx * 0.5:.2f}\\text{{ J}}$",
                f"${-f * dx:.2f}\\text{{ J}}$",
                f"${f * dx * 0.866:.2f}\\text{{ J}}$",
                f"${f / dx:.2f}\\text{{ J}}$",
            ]
            q = (
                f"A constant force of ${f}\\text{{ N}}$ acts vertically upwards on a {obj} as it slides ${dx:.1f}\\text{{ m}}$ horizontally to the right ($\\theta = 90^\\circ$). "
                f"Calculate the work done by this force."
            )
            exp = "$W = F\\Delta x \\cos(90^\\circ) = 0\\text{ J}$ because the force is perpendicular to displacement."
        else:
            ans, wrongs = phys_numeric_distractors(
                w, unit=r"\text{ J}", decimals=2,
                custom_vals=[f * dx * math.sin(math.radians(theta)), f * dx, f / dx, w * 2.0, w * 0.5],
            )
            q = (
                f"A constant force of ${f}\\text{{ N}}$ directed at ${theta}^\\circ$ above the horizontal pulls a {obj} through a horizontal displacement of ${dx:.1f}\\text{{ m}}$. "
                f"Calculate the work done by this force."
            )
            exp = f"$W = F\\Delta x \\cos\\theta = ({f})({dx:.1f})\\cos({theta}^\\circ) = {w:.2f}\\text{{ J}}$."
        return add_q("easy", "Work Done by a Constant Force", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_easy_ep_ek(r: random.Random) -> bool:
        m = round(r.uniform(2.0, 60.0), 1)
        if r.random() < 0.5:
            h = round(r.uniform(2.5, 45.0), 1)
            ep = m * G_ACC * h
            ans, wrongs = phys_numeric_distractors(
                ep, unit=r"\text{ J}", decimals=2,
                custom_vals=[m * h, m * 10.0 * h, 0.5 * m * (h ** 2), ep * 0.5],
            )
            q = f"Calculate the gravitational potential energy of a ${m:.1f}\\text{{ kg}}$ mass held ${h:.1f}\\text{{ m}}$ above the ground."
            exp = f"$E_p = mgh = ({m:.1f})(9.8)({h:.1f}) = {ep:.2f}\\text{{ J}}$."
            return add_q("easy", "Gravitational Potential Energy", q, ans, wrongs, exp, "Knowledge / Comprehension")
        v = round(r.uniform(3.0, 28.0), 1)
        ek = 0.5 * m * (v ** 2)
        ans, wrongs = phys_numeric_distractors(
            ek, unit=r"\text{ J}", decimals=2,
            custom_vals=[m * (v ** 2), 0.5 * m * v, m * v, ek * 2.0],
        )
        q = f"Calculate the kinetic energy of a ${m:.1f}\\text{{ kg}}$ {r.choice(BLOCKS)} moving at ${v:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$."
        exp = f"$E_k = \\frac{{1}}{{2}}mv^2 = 0.5({m:.1f})({v:.1f})^2 = {ek:.2f}\\text{{ J}}$."
        return add_q("easy", "Kinetic Energy", q, ans, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_work_friction(r: random.Random) -> bool:
        fk = r.randint(12, 95)
        dx = round(r.uniform(3.0, 30.0), 1)
        w_f = -fk * dx
        ans, wrongs = phys_numeric_distractors(
            w_f, unit=r"\text{ J}", decimals=1, allow_negative=True,
            custom_vals=[fk * dx, -0.5 * fk * dx, -fk / dx, -fk * G_ACC * dx],
        )
        q = (
            f"A constant kinetic frictional force of ${fk}\\text{{ N}}$ opposes a {r.choice(BLOCKS)} sliding ${dx:.1f}\\text{{ m}}$ across a rough floor. "
            f"Calculate the work done by the frictional force."
        )
        exp = f"$W_f = f_k \\Delta x \\cos(180^\\circ) = ({fk})({dx:.1f})(-1) = {w_f:.1f}\\text{{ J}}$."
        return add_q("easy", "Work Done by Friction", q, ans, wrongs, exp, "Routine Procedures")

    def b_easy_power(r: random.Random) -> bool:
        if r.random() < 0.5:
            m = r.randint(40, 220)
            h = round(r.uniform(3.0, 24.0), 1)
            dt = round(r.uniform(4.0, 35.0), 1)
            w = m * G_ACC * h
            p = w / dt
            ans, wrongs = phys_numeric_distractors(
                p, unit=r"\text{ W}", decimals=2,
                custom_vals=[w * dt, (m * h) / dt, w, p * 2.0],
            )
            q = (
                f"A crane lifts a ${m}\\text{{ kg}}$ load vertically through ${h:.1f}\\text{{ m}}$ at constant speed in ${dt:.1f}\\text{{ s}}$. "
                f"Calculate the average power developed by the crane."
            )
            exp = f"$P = \\frac{{W}}{{\\Delta t}} = \\frac{{mgh}}{{\\Delta t}} = \\frac{{({m})(9.8)({h:.1f})}}{{{dt:.1f}}} = {p:.2f}\\text{{ W}}$."
        else:
            f = r.randint(180, 1600)
            v = round(r.uniform(6.0, 32.0), 1)
            p = f * v
            ans, wrongs = phys_numeric_distractors(
                p, unit=r"\text{ W}", decimals=1,
                custom_vals=[f / v, 0.5 * f * (v ** 2), f + v, p * 0.5],
            )
            q = (
                f"A car travels along a level road at a constant speed of ${v:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ "
                f"while the engine exerts a forward driving force of ${f}\\text{{ N}}$ to overcome resistive forces. Calculate the power output."
            )
            exp = f"$P = Fv = ({f})({v:.1f}) = {p:.1f}\\text{{ W}}$."
        return add_q("easy", "Average and Constant-Speed Power", q, ans, wrongs, exp, "Routine Procedures")

    # ---------------- MEDIUM ----------------
    def b_med_mech_energy_track(r: random.Random) -> bool:
        m = r.randint(25, 85)
        h1 = round(r.uniform(14.0, 36.0), 1)
        h2 = round(r.uniform(4.0, h1 - 5.0), 1)
        v_bot = math.sqrt(2.0 * G_ACC * h1)
        v_c = math.sqrt(2.0 * G_ACC * (h1 - h2))
        diag = {"type": "work_energy_track", "config": {"h1": h1, "h2": h2, "mass": m}}
        if r.random() < 0.5:
            ans, wrongs = phys_numeric_distractors(
                v_c, unit=r"\text{ m}\cdot\text{s}^{-1}", decimals=2,
                custom_vals=[v_bot, math.sqrt(2.0 * G_ACC * h2), 2.0 * G_ACC * (h1 - h2), math.sqrt(G_ACC * (h1 - h2))],
            )
            q = (
                f"A ${m}\\text{{ kg}}$ cart starts from rest at Point A ($h_1 = {h1:.1f}\\text{{ m}}$) on the frictionless roller-coaster track shown. "
                f"Calculate its speed when it reaches Point C at height $h_2 = {h2:.1f}\\text{{ m}}$."
            )
            exp = f"$mgh_1 = mgh_2 + \\frac{{1}}{{2}}mv_C^2 \\implies v_C = \\sqrt{{2g(h_1 - h_2)}} = \\sqrt{{2(9.8)({h1 - h2:.1f})}} = {v_c:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$."
        else:
            ans, wrongs = phys_numeric_distractors(
                v_bot, unit=r"\text{ m}\cdot\text{s}^{-1}", decimals=2,
                custom_vals=[v_c, math.sqrt(G_ACC * h1), 2.0 * G_ACC * h1, v_bot * 0.5],
            )
            q = (
                f"A ${m}\\text{{ kg}}$ cart starts from rest at Point A ($h_1 = {h1:.1f}\\text{{ m}}$) on the frictionless track shown. "
                f"Calculate its maximum speed at the lowest point B ($h = 0\\text{{ m}}$)."
            )
            exp = f"$v_B = \\sqrt{{2gh_1}} = \\sqrt{{2(9.8)({h1:.1f})}} = {v_bot:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$."
        return add_q("medium", "Conservation of Mechanical Energy", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_work_energy_rough_horiz(r: random.Random) -> bool:
        m = r.randint(3, 25)
        f_app = r.randint(45, 180)
        fk = r.randint(10, f_app - 12)
        dx = round(r.uniform(3.0, 18.0), 1)
        vi = round(r.choice([0.0, 2.0, 3.0, 4.0]), 1)
        w_net = (f_app - fk) * dx
        vf = math.sqrt(vi ** 2 + (2.0 * w_net) / m)
        ans, wrongs = phys_numeric_distractors(
            vf, unit=r"\text{ m}\cdot\text{s}^{-1}", decimals=2,
            custom_vals=[math.sqrt(vi ** 2 + (2.0 * f_app * dx) / m), w_net / m, math.sqrt((2.0 * fk * dx) / m), vf * 0.5],
        )
        start_txt = "starting from rest" if vi == 0.0 else f"initially moving at ${vi:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$"
        q = (
            f"A ${m}\\text{{ kg}}$ {r.choice(BLOCKS)}, {start_txt}, is pulled ${dx:.1f}\\text{{ m}}$ across a rough horizontal floor "
            f"by a constant horizontal force of ${f_app}\\text{{ N}}$ against a constant kinetic frictional force of ${fk}\\text{{ N}}$. "
            f"Use the work-energy theorem to calculate its final speed."
        )
        exp = (
            f"$W_{{\\text{{net}}}} = (F - f_k)\\Delta x = ({f_app}-{fk})({dx:.1f}) = {w_net:.1f}\\text{{ J}}$. "
            f"From $W_{{\\text{{net}}}} = \\frac{{1}}{{2}}m(v_f^2 - v_i^2)$, $v_f = {vf:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$."
        )
        return add_q("medium", "Work-Energy Theorem Horizontal", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_work_gravity_incline(r: random.Random) -> bool:
        m = r.randint(4, 30)
        theta = r.randint(18, 52)
        d = round(r.uniform(4.0, 20.0), 1)
        up = r.random() < 0.5
        wg_mag = m * G_ACC * d * math.sin(math.radians(theta))
        wg = -wg_mag if up else wg_mag
        diag = {"type": "inclined_plane", "config": {"angle": theta, "mass": m, "friction": False}} if r.random() < 0.4 else None
        ans, wrongs = phys_numeric_distractors(
            wg, unit=r"\text{ J}", decimals=2, allow_negative=True,
            custom_vals=[-wg, m * G_ACC * d * math.cos(math.radians(theta)), -m * G_ACC * d * math.cos(math.radians(theta)), m * G_ACC * d],
        )
        dir_txt = "up" if up else "down"
        q = (
            f"A ${m}\\text{{ kg}}$ block moves ${d:.1f}\\text{{ m}}$ {dir_txt} a slope inclined at ${theta}^\\circ$ to the horizontal. "
            f"Calculate the work done on the block by the gravitational force during this displacement."
        )
        exp = (
            f"$h = d\\sin\\theta = {d * math.sin(math.radians(theta)):.2f}\\text{{ m}}$. "
            f"Because the block moves {dir_txt} the slope, $W_g = {'-' if up else '+'}mg d\\sin\\theta = {wg:.2f}\\text{{ J}}$."
        )
        return add_q("medium", "Work Done by Gravity on Incline", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_pump_power(r: random.Random) -> bool:
        m_total = r.randint(120, 960)
        h = round(r.uniform(6.0, 32.0), 1)
        mins = r.choice([1, 2, 3, 4, 5])
        t_sec = mins * 60.0
        p = (m_total * G_ACC * h) / t_sec
        ans, wrongs = phys_numeric_distractors(
            p, unit=r"\text{ W}", decimals=2,
            custom_vals=[(m_total * G_ACC * h) / mins, m_total * G_ACC * h, (m_total * h) / t_sec, p * 2.0],
        )
        q = (
            f"An electric water pump raises ${m_total}\\text{{ kg}}$ of water at constant speed through a vertical height of ${h:.1f}\\text{{ m}}$ every ${mins}\\text{{ min}}$. "
            f"Calculate the minimum power rating of the pump."
        )
        exp = f"$t = {mins}\\times 60 = {int(t_sec)}\\text{{ s}}$. $P = \\frac{{mgh}}{{t}} = \\frac{{({m_total})(9.8)({h:.1f})}}{{{int(t_sec)}}} = {p:.2f}\\text{{ W}}$."
        return add_q("medium", "Mechanical Pump Power", q, ans, wrongs, exp, "Routine Procedures")

    # ---------------- HARD ----------------
    def b_hard_rough_incline_wnc(r: random.Random) -> bool:
        m = r.randint(5, 22)
        theta = r.randint(20, 40)
        d = round(r.uniform(4.0, 14.0), 1)
        fk = r.randint(8, 35)
        rad = math.radians(theta)
        dh = d * math.sin(rad)
        f_app = round(m * G_ACC * math.sin(rad) + fk + r.randint(18, 65), 1)
        delta_ek = f_app * d - fk * d - m * G_ACC * dh
        if delta_ek <= 5.0:
            return False
        vf = math.sqrt((2.0 * delta_ek) / m)
        diag = {"type": "inclined_plane", "config": {"angle": theta, "mass": m, "friction": True, "pulling_force": f_app}} if r.random() < 0.45 else None
        ans, wrongs = phys_numeric_distractors(
            vf, unit=r"\text{ m}\cdot\text{s}^{-1}", decimals=2,
            custom_vals=[
                math.sqrt(max(1.0, (2.0 * (f_app * d - m * G_ACC * dh)) / m)),
                math.sqrt((2.0 * (f_app - fk) * d) / m),
                math.sqrt(max(1.0, (2.0 * (f_app * d - fk * d - m * G_ACC * d * math.cos(rad))) / m)),
            ],
        )
        q = (
            f"A ${m}\\text{{ kg}}$ block starts from rest at the bottom of a rough ${theta}^\\circ$ incline and is pulled ${d:.1f}\\text{{ m}}$ up the slope "
            f"by a constant force of ${f_app:.1f}\\text{{ N}}$ parallel to the plane against a constant frictional force of ${fk}\\text{{ N}}$. "
            f"Using energy principles ($W_{{nc}} = \\Delta E_k + \\Delta E_p$), calculate the speed of the block at the top."
        )
        exp = (
            f"$W_{{nc}} = (F - f_k)d = ({f_app:.1f} - {fk})({d:.1f}) = {(f_app-fk)*d:.2f}\\text{{ J}}$, "
            f"$\\Delta E_p = mg d\\sin({theta}^\\circ) = {m*G_ACC*dh:.2f}\\text{{ J}}$. "
            f"$\\frac{{1}}{{2}}mv_f^2 = W_{{nc}} - \\Delta E_p = {delta_ek:.2f}\\text{{ J}} \\implies v_f = {vf:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$."
        )
        return add_q("hard", "Non-Conservative Work on Rough Incline", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    def b_hard_track_stopping(r: random.Random) -> bool:
        m = r.randint(15, 65)
        h = round(r.uniform(5.0, 24.0), 1)
        mu = round(r.uniform(0.18, 0.55), 2)
        d_stop = h / mu
        diag = {"type": "work_energy_track", "config": {"h1": h, "h2": round(h * 0.4, 1), "mass": m}} if r.random() < 0.4 else None
        ans, wrongs = phys_numeric_distractors(
            d_stop, unit=r"\text{ m}", decimals=2,
            custom_vals=[mu * h, G_ACC * h / mu, (2.0 * h) / mu, h / (2.0 * mu)],
        )
        q = (
            f"A ${m}\\text{{ kg}}$ crate slides from rest down a frictionless curved ramp of vertical height ${h:.1f}\\text{{ m}}$ "
            f"and then onto a rough horizontal floor with coefficient of kinetic friction $\\mu_k = {mu:.2f}$. "
            f"Use energy principles to calculate how far it slides across the rough floor before coming to rest."
        )
        exp = (
            f"Mechanical energy at bottom equals initial $mgh$, which is dissipated by friction: "
            f"$mgh = f_k d = \\mu_k mg d \\implies d = \\frac{{h}}{{\\mu_k}} = \\frac{{{h:.1f}}}{{{mu:.2f}}} = {d_stop:.2f}\\text{{ m}}$."
        )
        return add_q("hard", "Curved Ramp into Rough Section", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    def b_hard_car_incline_power(r: random.Random) -> bool:
        m = r.randint(900, 1800)
        theta = r.randint(6, 18)
        v = round(r.uniform(12.0, 28.0), 1)
        fk = r.randint(250, 950)
        f_engine = m * G_ACC * math.sin(math.radians(theta)) + fk
        p_kw = (f_engine * v) / 1000.0
        ans, wrongs = phys_numeric_distractors(
            p_kw, unit=r"\text{ kW}", decimals=2,
            custom_vals=[(fk * v) / 1000.0, ((m * G_ACC * math.sin(math.radians(theta))) * v) / 1000.0, ((m * G_ACC + fk) * v) / 1000.0, p_kw * 2.0],
        )
        q = (
            f"A ${m}\\text{{ kg}}$ vehicle drives up a straight hill inclined at ${theta}^\\circ$ to the horizontal at a constant speed of ${v:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ "
            f"against a constant total resistive force of ${fk}\\text{{ N}}$. Calculate the power delivered by the engine in kilowatts."
        )
        exp = (
            f"At constant velocity: $F_{{\\text{{engine}}}} = mg\\sin({theta}^\\circ) + f = {f_engine:.1f}\\text{{ N}}$. "
            f"$P = Fv = ({f_engine:.1f})({v:.1f}) = {p_kw:.2f}\\text{{ kW}}$."
        )
        return add_q("hard", "Constant-Velocity Incline Power", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_angled_rough_wet(r: random.Random) -> bool:
        m = r.randint(6, 20)
        f_app = r.randint(45, 110)
        theta = r.choice([25, 30, 35, 37, 40])
        mu = round(r.uniform(0.15, 0.35), 2)
        d = round(r.uniform(4.0, 12.0), 1)
        rad = math.radians(theta)
        n_val = m * G_ACC - f_app * math.sin(rad)
        if n_val <= 5.0:
            return False
        fk = mu * n_val
        w_net = (f_app * math.cos(rad) - fk) * d
        if w_net <= 8.0:
            return False
        vf = math.sqrt((2.0 * w_net) / m)
        wrong_no_sin = math.sqrt(max(1.0, (2.0 * (f_app * math.cos(rad) - mu * m * G_ACC) * d) / m))
        ans, wrongs = phys_numeric_distractors(
            vf, unit=r"\text{ m}\cdot\text{s}^{-1}", decimals=2,
            custom_vals=[wrong_no_sin, math.sqrt((2.0 * (f_app - fk) * d) / m), math.sqrt((2.0 * f_app * math.cos(rad) * d) / m)],
        )
        q = (
            f"A ${m}\\text{{ kg}}$ {r.choice(BLOCKS)}, initially at rest, is pulled ${d:.1f}\\text{{ m}}$ across a rough horizontal floor ($\\mu_k = {mu:.2f}$) "
            f"by a ${f_app}\\text{{ N}}$ force angled at ${theta}^\\circ$ above the horizontal. "
            f"Use the work-energy theorem to calculate its speed after ${d:.1f}\\text{{ m}}$."
        )
        exp = (
            f"$N = mg - F\\sin\\theta = {n_val:.2f}\\text{{ N}}$, $f_k = \\mu_k N = {fk:.2f}\\text{{ N}}$. "
            f"$W_{{\\text{{net}}}} = (F\\cos\\theta - f_k)d = {w_net:.2f}\\text{{ J}} = \\frac{{1}}{{2}}mv_f^2 \\implies v_f = {vf:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$."
        )
        return add_q("hard", "Work-Energy Theorem with Angled Force", q, ans, wrongs, exp, "Higher-Order Reasoning")

    builders = {
        "easy": [b_easy_work_angled, b_easy_ep_ek, b_easy_work_friction, b_easy_power],
        "medium": [b_med_mech_energy_track, b_med_work_energy_rough_horiz, b_med_work_gravity_incline, b_med_pump_power],
        "hard": [b_hard_rough_incline_wnc, b_hard_track_stopping, b_hard_car_incline_power, b_hard_angled_rough_wet],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../paper1_work_energy_power.json"))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
