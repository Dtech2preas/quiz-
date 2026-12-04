"""Grade 12 Physical Sciences (Paper 1) — Momentum and Impulse generator."""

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

TOPIC_LABEL = "Momentum and Impulse"
VEHICLES = ["car", "truck", "trolley", "delivery van", "minibus", "railcar"]
BALLS = ["soccer ball", "hockey ball", "cricket ball", "tennis ball", "golf ball"]


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 1")

    # ---------------- EASY ----------------
    def b_easy_momentum(r: random.Random) -> bool:
        use_grams = r.random() < 0.4
        if use_grams:
            m_g = r.randint(150, 950)
            m = m_g / 1000.0
            v = round(r.uniform(6.0, 38.0), 1)
            obj = r.choice(BALLS)
            p = m * v
            ans, wrongs = phys_numeric_distractors(
                p, unit=r"\text{ kg}\cdot\text{m}\cdot\text{s}^{-1}", decimals=2,
                custom_vals=[m_g * v, 0.5 * m * (v ** 2), v / m, m / v],
            )
            q = f"A {obj} of mass ${m_g}\\text{{ g}}$ moves in a straight line at ${v:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. Calculate the magnitude of its linear momentum."
            exp = f"Convert mass to kg: $m = {m:.3f}\\text{{ kg}}$. $p = mv = ({m:.3f})({v:.1f}) = {p:.2f}\\text{{ kg}}\\cdot\\text{{m}}\\cdot\\text{{s}}^{{-1}}$."
        else:
            m = r.randint(650, 2400)
            v_kmh = r.choice([36, 54, 72, 90, 108, 126, 45, 63, 81, 99])
            v = v_kmh / 3.6
            veh = r.choice(VEHICLES)
            p = m * v
            ans, wrongs = phys_numeric_distractors(
                p, unit=r"\text{ kg}\cdot\text{m}\cdot\text{s}^{-1}", decimals=1,
                custom_vals=[m * v_kmh, m * (v_kmh * 3.6), 0.5 * m * (v ** 2), m / v],
            )
            q = f"A {veh} of mass ${m}\\text{{ kg}}$ travels along a straight level road at ${v_kmh}\\text{{ km}}\\cdot\\text{{h}}^{{-1}}$. Calculate the magnitude of its linear momentum."
            exp = f"$v = \\frac{{{v_kmh}}}{{3.6}} = {v:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. $p = mv = ({m})({v:.2f}) = {p:.1f}\\text{{ kg}}\\cdot\\text{{m}}\\cdot\\text{{s}}^{{-1}}$."
        return add_q("easy", "Linear Momentum", q, ans, wrongs, exp, "Routine Procedures")

    def b_easy_delta_p_same_dir(r: random.Random) -> bool:
        m = r.randint(400, 1800)
        vi = round(r.uniform(4.0, 18.0), 1)
        vf = round(vi + r.uniform(4.0, 18.0), 1)
        dp = m * (vf - vi)
        veh = r.choice(VEHICLES)
        ans, wrongs = phys_numeric_distractors(
            dp, unit=r"\text{ kg}\cdot\text{m}\cdot\text{s}^{-1}", decimals=1,
            custom_vals=[m * (vf + vi), m * vf, m * vi, 0.5 * m * (vf ** 2 - vi ** 2)],
        )
        q = (
            f"A {veh} of mass ${m}\\text{{ kg}}$ accelerates in a straight line from ${vi:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ to ${vf:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ in the same direction. "
            f"Calculate the magnitude of its change in momentum."
        )
        exp = f"$\\Delta p = m(v_f - v_i) = ({m})({vf:.1f} - {vi:.1f}) = {dp:.1f}\\text{{ kg}}\\cdot\\text{{m}}\\cdot\\text{{s}}^{{-1}}$."
        return add_q("easy", "Change in Momentum", q, ans, wrongs, exp, "Routine Procedures")

    def b_easy_impulse_const(r: random.Random) -> bool:
        if r.random() < 0.72:
            f_net = r.randint(40, 850)
            dt = round(r.uniform(0.05, 0.85), 2)
            imp = f_net * dt
            ans, wrongs = phys_numeric_distractors(
                imp, unit=r"\text{ N}\cdot\text{s}", decimals=2,
                custom_vals=[f_net / dt, dt / f_net, 0.5 * f_net * dt, f_net + dt],
            )
            q = (
                f"A constant net force of ${f_net}\\text{{ N}}$ acts on an object for ${dt:.2f}\\text{{ s}}$. "
                f"Calculate the magnitude of the impulse exerted on the object."
            )
            exp = f"$\\text{{Impulse}} = F_{{\\text{{net}}}}\\Delta t = ({f_net})({dt:.2f}) = {imp:.2f}\\text{{ N}}\\cdot\\text{{s}}$."
            return add_q("easy", "Impulse Calculation", q, ans, wrongs, exp, "Routine Procedures")

        feat = r.choice(["airbags", "crumple zones", "padded arresting mats", "bending knees when landing"])
        q = (
            f"In road and sports safety, how do {feat} reduce the risk of severe injury during an impact? "
            f"Choose the most accurate physics explanation."
        )
        ans = "They increase the contact time, thereby decreasing the net force required for the same change in momentum."
        wrongs = [
            "They decrease the contact time, thereby increasing the impulse exerted on the person.",
            "They reduce the total change in momentum of the person to zero before impact.",
            "They increase the final velocity after collision to conserve kinetic energy.",
            "They eliminate all gravitational forces acting during the collision interval.",
            "They double the net force while halving the duration of the collision.",
        ]
        exp = f"From $F_{{\\text{{net}}}}\\Delta t = \\Delta p$, for a fixed $\\Delta p$, increasing contact time $\\Delta t$ decreases $F_{{\\text{{net}}}}$."
        return add_q("easy", "Impulse Safety Principles", q, ans, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_inelastic_rest(r: random.Random) -> bool:
        m1 = r.randint(2, 16)
        m2 = r.randint(2, 16)
        v1 = round(r.uniform(3.0, 18.0), 1)
        vf = (m1 * v1) / (m1 + m2)
        diag = {"type": "momentum_collision", "config": {"m1": m1, "v1": v1, "m2": m2, "v2": 0, "vf": "v_f = ?"}} if r.random() < 0.5 else None
        ans, wrongs = phys_numeric_distractors(
            vf, unit=r"\text{ m}\cdot\text{s}^{-1}", decimals=2,
            custom_vals=[v1, (m2 * v1) / (m1 + m2), (m1 * v1) / m2, v1 * 0.5],
        )
        q = (
            f"A ${m1}\\text{{ kg}}$ trolley moving at ${v1:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ collides with a stationary ${m2}\\text{{ kg}}$ trolley "
            f"on a frictionless track, and the two trolleys stick together. Calculate their common speed after the collision."
        )
        exp = f"$m_1 v_1 = (m_1 + m_2)v_f \\implies v_f = \\frac{{({m1})({v1:.1f})}}{{{m1} + {m2}}} = {vf:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$."
        return add_q("easy", "Inelastic Collision with Stationary Target", q, ans, wrongs, exp, "Routine Procedures", diag)

    # ---------------- MEDIUM ----------------
    def b_med_rebound_dp(r: random.Random) -> bool:
        m_g = r.randint(120, 850)
        m = m_g / 1000.0
        v_in = round(r.uniform(8.0, 26.0), 1)
        v_out = round(r.uniform(4.0, v_in - 1.0), 1)
        dp = m * (v_in + v_out)
        wrong_sub = m * abs(v_in - v_out)
        obj = r.choice(BALLS)
        ans, wrongs = phys_numeric_distractors(
            dp, unit=r"\text{ kg}\cdot\text{m}\cdot\text{s}^{-1}", decimals=2,
            custom_vals=[wrong_sub, m * v_in, m * v_out, m_g * (v_in + v_out)],
        )
        q = (
            f"A {obj} of mass ${m_g}\\text{{ g}}$ strikes a vertical wall horizontally at ${v_in:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ "
            f"and rebounds directly back in the opposite direction at ${v_out:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. "
            f"Calculate the magnitude of the change in momentum of the {obj}."
        )
        exp = (
            f"Taking away from the wall as positive: $v_i = -{v_in:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, $v_f = +{v_out:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. "
            f"$\\Delta p = ({m:.3f})({v_out:.1f} - (-{v_in:.1f})) = {dp:.2f}\\text{{ kg}}\\cdot\\text{{m}}\\cdot\\text{{s}}^{{-1}}$."
        )
        return add_q("medium", "Vector Change in Momentum (Rebound)", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_net_force_rebound(r: random.Random) -> bool:
        m = round(r.uniform(0.15, 0.75), 2)
        v_in = round(r.uniform(10.0, 28.0), 1)
        v_out = round(r.uniform(5.0, v_in - 1.5), 1)
        dt = round(r.uniform(0.02, 0.12), 2)
        f_net = m * (v_in + v_out) / dt
        wrong_sub = m * abs(v_in - v_out) / dt
        ans, wrongs = phys_numeric_distractors(
            f_net, unit=r"\text{ N}", decimals=1,
            custom_vals=[wrong_sub, m * v_in / dt, m * (v_in + v_out) * dt, m * v_out / dt],
        )
        q = (
            f"A {r.choice(BALLS)} of mass ${m:.2f}\\text{{ kg}}$ hits a bat at ${v_in:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ east "
            f"and rebounds west at ${v_out:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. If contact with the bat lasts ${dt:.2f}\\text{{ s}}$, "
            f"calculate the magnitude of the average net force exerted on the ball."
        )
        exp = (
            f"$F_{{\\text{{net}}}} = \\frac{{\\Delta p}}{{\\Delta t}} = \\frac{{{m:.2f}({v_out:.1f} + {v_in:.1f})}}{{{dt:.2f}}} = {f_net:.1f}\\text{{ N}}$."
        )
        return add_q("medium", "Average Force During Impact", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_force_time_graph(r: random.Random) -> bool:
        fmax = r.randint(200, 1200)
        dt = round(r.uniform(0.02, 0.25), 2)
        m = round(r.uniform(0.4, 4.5), 1)
        imp = 0.5 * fmax * dt
        vf = imp / m
        diag = {"type": "impulse_force_time", "config": {"fmax": fmax, "dt": f"{dt:.2f}", "hide_formula": True}}
        if r.random() < 0.55:
            ans, wrongs = phys_numeric_distractors(
                imp, unit=r"\text{ N}\cdot\text{s}", decimals=2,
                custom_vals=[fmax * dt, 0.5 * fmax / dt, fmax / dt, 0.25 * fmax * dt],
            )
            q = (
                f"The force-time graph shows the net force acting on an object over a contact interval $\\Delta t = {dt:.2f}\\text{{ s}}$ "
                f"with peak force $F_{{\\max}} = {fmax}\\text{{ N}}$. Calculate the impulse delivered to the object."
            )
            exp = f"Impulse equals the triangular area under the $F_{{\\text{{net}}}}$-$t$ graph: $J = \\frac{{1}}{{2}} F_{{\\max}}\\Delta t = \\frac{{1}}{{2}}({fmax})({dt:.2f}) = {imp:.2f}\\text{{ N}}\\cdot\\text{{s}}$."
        else:
            ans, wrongs = phys_numeric_distractors(
                vf, unit=r"\text{ m}\cdot\text{s}^{-1}", decimals=2,
                custom_vals=[(fmax * dt) / m, imp * m, (0.5 * fmax) / m, fmax / m],
            )
            q = (
                f"A stationary ${m:.1f}\\text{{ kg}}$ object experiences the triangular net force pulse shown, with $F_{{\\max}} = {fmax}\\text{{ N}}$ over $\\Delta t = {dt:.2f}\\text{{ s}}$. "
                f"Calculate the final speed of the object immediately after the pulse."
            )
            exp = f"Impulse $J = \\frac{{1}}{{2}}({fmax})({dt:.2f}) = {imp:.2f}\\text{{ N}}\\cdot\\text{{s}} = m v_f \\implies v_f = {vf:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$."
        return add_q("medium", "Force-Time Graphs", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_head_on(r: random.Random) -> bool:
        m1 = r.randint(3, 18)
        m2 = r.randint(3, 18)
        v1 = round(r.uniform(4.0, 16.0), 1)
        v2 = round(r.uniform(2.0, 12.0), 1)
        p_tot = m1 * v1 - m2 * v2
        if abs(p_tot) < 1.5:
            return False
        vf = p_tot / (m1 + m2)
        speed = abs(vf)
        direction = "east" if vf > 0 else "west"
        opp = "west" if direction == "east" else "east"
        wrong_add = (m1 * v1 + m2 * v2) / (m1 + m2)
        diag = {"type": "momentum_collision", "config": {"m1": m1, "v1": v1, "m2": m2, "v2": v2, "vf": "v_f = ?"}} if r.random() < 0.35 else None
        ans, wrongs = phys_numeric_distractors(
            speed, unit=r"\text{ m}\cdot\text{s}^{-1}", decimals=2,
            direction=direction,
            custom_vals=[wrong_add, abs(m1 * v1 - m2 * v2) / m1, abs(v1 - v2)],
        )
        wrongs = [f"${speed:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ {opp}"] + wrongs[:6]
        q = (
            f"A ${m1}\\text{{ kg}}$ trolley moving east at ${v1:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ collides head-on with a ${m2}\\text{{ kg}}$ trolley moving west at ${v2:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. "
            f"After collision they remain coupled together. Determine their combined velocity immediately after collision."
        )
        exp = (
            f"Taking east as positive: $\\Sigma p_i = ({m1})({v1:.1f}) - ({m2})({v2:.1f}) = {p_tot:.2f}\\text{{ kg}}\\cdot\\text{{m}}\\cdot\\text{{s}}^{{-1}}$. "
            f"$v_f = \\frac{{{p_tot:.2f}}}{{{m1 + m2}}} = {vf:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ ({direction})."
        )
        return add_q("medium", "Head-On Inelastic Collisions", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_recoil(r: random.Random) -> bool:
        m_big = r.randint(15, 85)
        m_small = round(r.uniform(0.04, 2.5), 2)
        v_small = round(r.uniform(12.0, 95.0), 1)
        v_big = (m_small * v_small) / m_big
        ans, wrongs = phys_numeric_distractors(
            v_big, unit=r"\text{ m}\cdot\text{s}^{-1}", decimals=2,
            custom_vals=[(m_small * v_small) / (m_big + m_small), v_small * m_small, m_big / (m_small * v_small), v_big * 2.0],
        )
        q = (
            f"A stationary launcher of mass ${m_big}\\text{{ kg}}$ fires a ${m_small:.2f}\\text{{ kg}}$ projectile horizontally at ${v_small:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ east. "
            f"Calculate the magnitude of the recoil speed of the launcher."
        )
        exp = f"$0 = m_1 v_1 + m_2 v_2 \\implies v_{{\\text{{recoil}}}} = \\frac{{({m_small:.2f})({v_small:.1f})}}{{{m_big}}} = {v_big:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$."
        return add_q("medium", "Recoil and Explosions", q, ans, wrongs, exp, "Routine Procedures")

    # ---------------- HARD ----------------
    def b_hard_ke_lost(r: random.Random) -> bool:
        m1 = r.randint(2, 14)
        m2 = r.randint(2, 14)
        v1 = round(r.uniform(4.0, 18.0), 1)
        v2 = round(r.uniform(-8.0, 6.0), 1)
        if abs(v1 - v2) < 2.0:
            return False
        vf = (m1 * v1 + m2 * v2) / (m1 + m2)
        ek_i = 0.5 * m1 * (v1 ** 2) + 0.5 * m2 * (v2 ** 2)
        ek_f = 0.5 * (m1 + m2) * (vf ** 2)
        ke_lost = ek_i - ek_f
        if ke_lost <= 2.0:
            return False
        v2_desc = "at rest" if abs(v2) < 1e-6 else (f"moving east at ${v2:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$" if v2 > 0 else f"moving west at ${abs(v2):.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$")
        ans, wrongs = phys_numeric_distractors(
            ke_lost, unit=r"\text{ J}", decimals=2,
            custom_vals=[ek_i, ek_f, 0.5 * m1 * ((v1 - vf) ** 2), ke_lost * 0.5],
        )
        q = (
            f"A ${m1}\\text{{ kg}}$ block moving east at ${v1:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ collides with a ${m2}\\text{{ kg}}$ block that is {v2_desc}. "
            f"The two blocks stick together after the collision. Calculate the total kinetic energy lost during the collision."
        )
        exp = (
            f"$v_f = {vf:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. "
            f"$E_{{k,i}} = {ek_i:.2f}\\text{{ J}}$, $E_{{k,f}} = {ek_f:.2f}\\text{{ J}}$, so $\\Delta E_{{k,\\text{{lost}}}} = {ke_lost:.2f}\\text{{ J}}$."
        )
        return add_q("hard", "Kinetic Energy Loss in Collisions", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_ballistic(r: random.Random) -> bool:
        m_b = r.randint(10, 45)
        m_kg = m_b / 1000.0
        M = round(r.uniform(1.5, 6.0), 1)
        v_b = r.randint(180, 480)
        v_comb = (m_kg * v_b) / (m_kg + M)
        h_swing = (v_comb ** 2) / (2.0 * G_ACC)
        ans, wrongs = phys_numeric_distractors(
            h_swing, unit=r"\text{ m}", decimals=3,
            custom_vals=[(v_b ** 2) / (2.0 * G_ACC), ((m_kg * v_b / M) ** 2) / (2.0 * G_ACC), v_comb, h_swing * 2.0],
        )
        q = (
            f"A ${m_b}\\text{{ g}}$ bullet travelling horizontally at ${v_b}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ strikes and embeds itself in a stationary ${M:.1f}\\text{{ kg}}$ wooden pendulum block. "
            f"Calculate the maximum vertical height to which the block-bullet system swings."
        )
        exp = (
            f"Conservation of momentum gives $v_{{\\text{{comb}}}} = \\frac{{({m_kg:.3f})({v_b})}}{{{m_kg + M:.3f}}} = {v_comb:.3f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. "
            f"Conservation of mechanical energy gives $h = \\frac{{v_{{\\text{{comb}}}}^2}}{{2g}} = {h_swing:.3f}\\text{{ m}}$."
        )
        return add_q("hard", "Ballistic Pendulum", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_floor_normal(r: random.Random) -> bool:
        m_g = r.randint(180, 680)
        m = m_g / 1000.0
        h1 = round(r.uniform(2.0, 8.0), 1)
        h2 = round(r.uniform(0.8, h1 - 0.5), 1)
        dt = round(r.uniform(0.02, 0.08), 2)
        v1 = math.sqrt(2.0 * G_ACC * h1)
        v2 = math.sqrt(2.0 * G_ACC * h2)
        f_net = m * (v1 + v2) / dt
        normal_f = f_net + m * G_ACC
        ans, wrongs = phys_numeric_distractors(
            normal_f, unit=r"\text{ N}", decimals=1,
            custom_vals=[f_net, abs(f_net - m * G_ACC), m * abs(v1 - v2) / dt + m * G_ACC, m * G_ACC],
        )
        q = (
            f"A ${m_g}\\text{{ g}}$ ball is dropped from ${h1:.1f}\\text{{ m}}$ onto a horizontal floor and rebounds to ${h2:.1f}\\text{{ m}}$. "
            f"If the floor is in contact with the ball for ${dt:.2f}\\text{{ s}}$, calculate the magnitude of the average normal force exerted BY THE FLOOR on the ball during contact."
        )
        exp = (
            f"Impact speed $v_1 = {v1:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ down; rebound $v_2 = {v2:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ up. "
            f"$F_{{\\text{{net}}}} = N - mg = \\frac{{{m:.3f}({v2:.2f}+{v1:.2f})}}{{{dt:.2f}}} = {f_net:.2f}\\text{{ N}}$, so $N = F_{{\\text{{net}}}} + mg = {normal_f:.1f}\\text{{ N}}$."
        )
        return add_q("hard", "Normal Force During Vertical Bounce", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_graph_rebound_v(r: random.Random) -> bool:
        m = round(r.uniform(0.8, 3.6), 1)
        vi = round(r.uniform(4.0, 14.0), 1)
        fmax = r.randint(250, 900)
        dt = round(r.uniform(0.04, 0.16), 2)
        imp = 0.5 * fmax * dt
        vf = imp / m - vi
        if abs(vf) < 0.8:
            return False
        speed = abs(vf)
        diag = {"type": "impulse_force_time", "config": {"fmax": fmax, "dt": f"{dt:.2f}", "hide_formula": True}} if r.random() < 0.45 else None
        direction = "in the opposite direction to its initial motion" if vf > 0 else "in its initial direction of motion"
        opp = "in its initial direction of motion" if vf > 0 else "in the opposite direction to its initial motion"
        ans, wrongs = phys_numeric_distractors(
            speed, unit=r"\text{ m}\cdot\text{s}^{-1}", decimals=2,
            direction=direction,
            custom_vals=[imp / m + vi, imp / m, (fmax * dt) / m - vi],
        )
        wrongs = [f"${speed:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ {opp}"] + wrongs[:6]
        q = (
            f"A ${m:.1f}\\text{{ kg}}$ puck sliding west at ${vi:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ receives a triangular force pulse directed east "
            f"with peak force $F_{{\\max}} = {fmax}\\text{{ N}}$ over $\\Delta t = {dt:.2f}\\text{{ s}}$. Find its final velocity."
        )
        exp = (
            f"Taking east as positive: $J = +\\frac{{1}}{{2}}({fmax})({dt:.2f}) = +{imp:.2f}\\text{{ N}}\\cdot\\text{{s}}$ and $p_i = -({m:.1f})({vi:.1f})$. "
            f"$v_f = \\frac{{J + p_i}}{{m}} = {vf:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ ({direction})."
        )
        return add_q("hard", "Impulse Vector Combination", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    builders = {
        "easy": [b_easy_momentum, b_easy_delta_p_same_dir, b_easy_impulse_const, b_easy_inelastic_rest],
        "medium": [b_med_rebound_dp, b_med_net_force_rebound, b_med_force_time_graph, b_med_head_on, b_med_recoil],
        "hard": [b_hard_ke_lost, b_hard_ballistic, b_hard_floor_normal, b_hard_graph_rebound_v],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../paper1_momentum_impulse.json"))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
