"""Grade 12 Physical Sciences (Paper 1) — Newton's Laws and Gravitation generator."""

from __future__ import annotations

import json
import math
import os
import random
import time

from _physci_common import (
    G_ACC,
    G_UNIV,
    M_EARTH,
    R_EARTH,
    fmt_num,
    fmt_sci,
    get_target_counts,
    make_adder,
    phys_numeric_distractors,
    run_balanced_builders,
    sci_distractors,
)

TOPIC_LABEL = "Newton's Laws and Gravitation"
OBJECTS = [
    "crate",
    "wooden block",
    "steel trolley",
    "packing box",
    "toolbox",
    "sled",
    "metal trunk",
    "parcel",
]
SURFACES = [
    "rough horizontal floor",
    "concrete surface",
    "horizontal wooden bench",
    "level asphalt road",
    "tiled laboratory floor",
]


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 1")

    # ---------------- EASY ----------------
    def b_easy_weight_normal(r: random.Random) -> bool:
        m = round(r.uniform(2.5, 48.0), 1)
        obj = r.choice(OBJECTS)
        surf = r.choice(SURFACES)
        fg = m * G_ACC
        ans, wrongs = phys_numeric_distractors(
            fg,
            unit=r"\text{ N}",
            decimals=2,
            custom_vals=[m * 10.0, m * 9.81, m, m / G_ACC, fg * 2.0, fg * 0.5],
        )
        ask_normal = r.random() < 0.45
        if ask_normal:
            q = (
                f"A {obj} of mass ${m:.1f}\\text{{ kg}}$ rests on a {surf}. "
                f"Calculate the magnitude of the normal force acting on the {obj}. "
                f"(Use $g = 9.8\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$.)"
            )
            exp = f"On a horizontal surface with no vertical applied force, $N = F_g = mg = ({m:.1f})(9.8) = {fg:.2f}\\text{{ N}}$."
        else:
            q = (
                f"Calculate the weight of a {obj} of mass ${m:.1f}\\text{{ kg}}$ near the Earth's surface. "
                f"(Use $g = 9.8\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$.)"
            )
            exp = f"$F_g = mg = ({m:.1f})(9.8) = {fg:.2f}\\text{{ N}}$."
        return add_q("easy", "Weight and Normal Force", q, ans, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_fnet_horizontal(r: random.Random) -> bool:
        m = r.randint(2, 25)
        f_app = r.randint(18, 140)
        f_k = r.randint(4, f_app - 6)
        obj = r.choice(OBJECTS)
        surf = r.choice(SURFACES)
        f_net = f_app - f_k
        a = f_net / m
        ans, wrongs = phys_numeric_distractors(
            a,
            unit=r"\text{ m}\cdot\text{s}^{-2}",
            decimals=2,
            custom_vals=[f_app / m, (f_app + f_k) / m, f_k / m, f_net * m, a * 2.0],
        )
        diag = None
        if r.random() < 0.45:
            diag = {"type": "free_body", "config": {"angle": 0, "fapp": f_app, "mass": m}}
        q = (
            f"A horizontal force of ${f_app}\\text{{ N}}$ pushes a ${m}\\text{{ kg}}$ {obj} across a {surf}. "
            f"A constant kinetic frictional force of ${f_k}\\text{{ N}}$ opposes the motion. "
            f"Calculate the magnitude of the acceleration of the {obj}."
        )
        exp = (
            f"$F_{{\\text{{net}}}} = F_{{\\text{{app}}}} - f_k = {f_app} - {f_k} = {f_net}\\text{{ N}}$. "
            f"Thus $a = \\frac{{F_{{\\text{{net}}}}}}{{m}} = \\frac{{{f_net}}}{{{m}}} = {a:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$."
        )
        return add_q("easy", "Newton's Second Law", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_easy_friction(r: random.Random) -> bool:
        m = r.randint(3, 35)
        mu = round(r.uniform(0.15, 0.72), 2)
        obj = r.choice(OBJECTS)
        surf = r.choice(SURFACES)
        is_static = r.random() < 0.5
        n_val = m * G_ACC
        f_fric = mu * n_val
        ans, wrongs = phys_numeric_distractors(
            f_fric,
            unit=r"\text{ N}",
            decimals=2,
            custom_vals=[mu * m, mu * m * 10.0, n_val, n_val / mu, f_fric * 2.0, f_fric * 0.5],
        )
        if is_static:
            q = (
                f"A {obj} of mass ${m}\\text{{ kg}}$ rests on a {surf} where the coefficient of static friction is $\\mu_s = {mu:.2f}$. "
                f"Calculate the maximum static frictional force before the {obj} starts moving."
            )
            exp = f"$f_s^{{\\max}} = \\mu_s N = \\mu_s mg = ({mu:.2f})({m})(9.8) = {f_fric:.2f}\\text{{ N}}$."
            sub = "Static Friction"
        else:
            q = (
                f"A {obj} of mass ${m}\\text{{ kg}}$ slides across a {surf} with coefficient of kinetic friction $\\mu_k = {mu:.2f}$. "
                f"Calculate the magnitude of the kinetic frictional force acting on the {obj}."
            )
            exp = f"$f_k = \\mu_k N = \\mu_k mg = ({mu:.2f})({m})(9.8) = {f_fric:.2f}\\text{{ N}}$."
            sub = "Kinetic Friction"
        return add_q("easy", sub, q, ans, wrongs, exp, "Routine Procedures")

    def b_easy_incline_comp(r: random.Random) -> bool:
        m = r.randint(3, 30)
        theta = r.randint(15, 55)
        rad = math.radians(theta)
        fg_par = m * G_ACC * math.sin(rad)
        fg_perp = m * G_ACC * math.cos(rad)
        ask_normal = r.random() < 0.45
        diag = None
        if r.random() < 0.45:
            diag = {"type": "inclined_plane", "config": {"angle": theta, "mass": m, "friction": False}}
        if ask_normal:
            ans, wrongs = phys_numeric_distractors(
                fg_perp,
                unit=r"\text{ N}",
                decimals=2,
                custom_vals=[fg_par, m * G_ACC, m * math.cos(rad), m * G_ACC * math.tan(rad)],
            )
            q = (
                f"A ${m}\\text{{ kg}}$ block is placed on a plane inclined at ${theta}^\\circ$ to the horizontal. "
                f"Calculate the magnitude of the normal force acting on the block."
            )
            exp = f"$N = F_{{g\\perp}} = mg\\cos\\theta = ({m})(9.8)\\cos({theta}^\\circ) = {fg_perp:.2f}\\text{{ N}}$."
        else:
            ans, wrongs = phys_numeric_distractors(
                fg_par,
                unit=r"\text{ N}",
                decimals=2,
                custom_vals=[fg_perp, m * G_ACC, m * math.sin(rad), m * G_ACC * math.tan(rad)],
            )
            q = (
                f"A ${m}\\text{{ kg}}$ block rests on a smooth plane inclined at ${theta}^\\circ$ to the horizontal. "
                f"Calculate the component of gravitational force acting parallel to the incline."
            )
            exp = f"$F_{{g\\parallel}} = mg\\sin\\theta = ({m})(9.8)\\sin({theta}^\\circ) = {fg_par:.2f}\\text{{ N}}$."
        return add_q("easy", "Inclined Plane Components", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_easy_grav_ratio(r: random.Random) -> bool:
        variant = r.choice(["dist", "mass", "both"])
        f0 = r.choice([12, 16, 18, 24, 30, 36, 40, 48, 60, 72, 80, 96, 100, 120, 144, 160, 180, 200])
        if variant == "dist":
            k_dist = r.choice([2, 3, 4])
            mode = r.choice(["increased", "decreased"])
            new_f = (f0 / (k_dist ** 2)) if mode == "increased" else (f0 * (k_dist ** 2))
            q = (
                f"Two point masses attract each other with a gravitational force of ${f0}\\text{{ N}}$ when separated by distance $r$. "
                f"If the distance between their centres is {mode} by a factor of ${k_dist}$, what is the magnitude of the new gravitational force?"
            )
            exp = (
                f"$F \\propto \\frac{{1}}{{r^2}}$. Changing $r$ by a factor of ${k_dist}$ ({mode}) "
                f"changes $F$ by $\\frac{{1}}{{{k_dist}^2}}$, giving $F' = {new_f:.2f}\\text{{ N}}$."
            )
            ans, wrongs = phys_numeric_distractors(
                new_f, unit=r"\text{ N}", decimals=2,
                custom_vals=[f0 * k_dist, f0 / k_dist, f0 * (k_dist ** 2), f0 / (k_dist ** 2)],
            )
        elif variant == "mass":
            k1 = r.choice([2, 3, 4])
            k2 = r.choice([1, 2, 3])
            new_f = f0 * k1 * k2
            q = (
                f"The gravitational force between two spheres is ${f0}\\text{{ N}}$. "
                f"If one mass is multiplied by ${k1}$ and the other is multiplied by ${k2}$ at the same separation, calculate the new force."
            )
            exp = f"$F \\propto m_1 m_2$, so $F' = {f0} \\times {k1} \\times {k2} = {new_f:.2f}\\text{{ N}}$."
            ans, wrongs = phys_numeric_distractors(
                new_f, unit=r"\text{ N}", decimals=2,
                custom_vals=[f0 * (k1 + k2), f0 / (k1 * k2), f0 * k1, f0 * k2],
            )
        else:
            km = r.choice([2, 3, 4])
            kr = r.choice([2, 3])
            new_f = f0 * km / (kr ** 2)
            q = (
                f"Two planets experience a gravitational force of ${f0}\\text{{ N}}$. "
                f"If one mass increases by a factor of ${km}$ and the distance between centres increases by a factor of ${kr}$, calculate the new force."
            )
            exp = f"$F' = F \\times \\frac{{{km}}}{{{kr}^2}} = {f0} \\times \\frac{{{km}}}{{{kr**2}}} = {new_f:.2f}\\text{{ N}}$."
            ans, wrongs = phys_numeric_distractors(
                new_f, unit=r"\text{ N}", decimals=2,
                custom_vals=[f0 * km / kr, f0 * km * kr, f0 / (km * kr ** 2), f0 * km * (kr ** 2)],
            )
        return add_q("easy", "Universal Gravitation Ratios", q, ans, wrongs, exp, "Knowledge / Comprehension")

    # ---------------- MEDIUM ----------------
    def b_med_angled_pull(r: random.Random) -> bool:
        m = r.randint(5, 30)
        theta = r.choice([20, 25, 30, 35, 37, 40, 45])
        mu = round(r.uniform(0.15, 0.42), 2)
        rad = math.radians(theta)
        pull = r.random() < 0.65
        if pull:
            f_app = r.randint(int(m * 4.5), int(m * 8.5))
            n_val = m * G_ACC - f_app * math.sin(rad)
            if n_val <= 1.0:
                return False
            fk = mu * n_val
            f_net = f_app * math.cos(rad) - fk
            if f_net <= 0.4:
                return False
            a = f_net / m
            wrong_n = m * G_ACC
            wrong_a1 = (f_app * math.cos(rad) - mu * wrong_n) / m
            wrong_a2 = (f_app - fk) / m
            wrong_a3 = (f_app * math.sin(rad) - fk) / m
            diag = {"type": "free_body", "config": {"angle": theta, "fapp": f_app, "mass": m}} if r.random() < 0.45 else None
            q = (
                f"A {r.choice(OBJECTS)} of mass ${m}\\text{{ kg}}$ is pulled across a {r.choice(SURFACES)} "
                f"by a force of ${f_app}\\text{{ N}}$ directed at ${theta}^\\circ$ above the horizontal. "
                f"If the coefficient of kinetic friction is $\\mu_k = {mu:.2f}$, calculate the acceleration of the object."
            )
            exp = (
                f"$N = mg - F\\sin\\theta = ({m})(9.8) - {f_app}\\sin({theta}^\\circ) = {n_val:.2f}\\text{{ N}}$, "
                f"$f_k = {mu:.2f}({n_val:.2f}) = {fk:.2f}\\text{{ N}}$. "
                f"$a = \\frac{{F\\cos\\theta - f_k}}{{m}} = \\frac{{{f_app}\\cos({theta}^\\circ) - {fk:.2f}}}{{{m}}} = {a:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$."
            )
        else:
            f_app = r.randint(int(m * 6.0), int(m * 11.0))
            n_val = m * G_ACC + f_app * math.sin(rad)
            fk = mu * n_val
            f_net = f_app * math.cos(rad) - fk
            if f_net <= 0.4:
                return False
            a = f_net / m
            wrong_n = m * G_ACC
            wrong_a1 = (f_app * math.cos(rad) - mu * wrong_n) / m
            wrong_a2 = (f_app - fk) / m
            wrong_a3 = (f_app * math.cos(rad) - mu * (m * G_ACC - f_app * math.sin(rad))) / m
            diag = None
            q = (
                f"A {r.choice(OBJECTS)} of mass ${m}\\text{{ kg}}$ is pushed across a {r.choice(SURFACES)} "
                f"by a force of ${f_app}\\text{{ N}}$ directed downwards at ${theta}^\\circ$ below the horizontal. "
                f"If $\\mu_k = {mu:.2f}$, calculate the magnitude of the acceleration."
            )
            exp = (
                f"$N = mg + F\\sin\\theta = {n_val:.2f}\\text{{ N}}$, $f_k = \\mu_k N = {fk:.2f}\\text{{ N}}$, "
                f"$a = \\frac{{F\\cos\\theta - f_k}}{{m}} = {a:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$."
            )
        ans, wrongs = phys_numeric_distractors(
            a, unit=r"\text{ m}\cdot\text{s}^{-2}", decimals=2,
            custom_vals=[abs(wrong_a1), abs(wrong_a2), abs(wrong_a3), fk / m, a * 2.0],
        )
        return add_q("medium", "Angled Applied Force with Friction", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_rough_incline(r: random.Random) -> bool:
        m = r.randint(4, 28)
        theta = r.randint(20, 48)
        rad = math.radians(theta)
        fg_par = m * G_ACC * math.sin(rad)
        n_val = m * G_ACC * math.cos(rad)
        mode = r.choice(["down_a", "up_f"])
        if mode == "down_a":
            mu = round(r.uniform(0.10, max(0.15, math.tan(rad) - 0.08)), 2)
            fk = mu * n_val
            f_net = fg_par - fk
            if f_net <= 0.5:
                return False
            a = f_net / m
            diag = {"type": "inclined_plane", "config": {"angle": theta, "mass": m, "friction": True}} if r.random() < 0.45 else None
            q = (
                f"A ${m}\\text{{ kg}}$ block slides down a rough plane inclined at ${theta}^\\circ$ to the horizontal. "
                f"If the coefficient of kinetic friction is $\\mu_k = {mu:.2f}$, calculate the acceleration of the block down the slope."
            )
            exp = (
                f"$F_{{g\\parallel}} = mg\\sin\\theta = {fg_par:.2f}\\text{{ N}}$ and $f_k = \\mu_k mg\\cos\\theta = {fk:.2f}\\text{{ N}}$. "
                f"$a = \\frac{{F_{{g\\parallel}} - f_k}}{{m}} = {a:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$."
            )
            ans, wrongs = phys_numeric_distractors(
                a, unit=r"\text{ m}\cdot\text{s}^{-2}", decimals=2,
                custom_vals=[G_ACC * math.sin(rad), (fg_par + fk) / m, (n_val - fk) / m, (fg_par - mu * m * G_ACC) / m],
            )
        else:
            mu = round(r.uniform(0.15, 0.45), 2)
            a_target = round(r.uniform(0.8, 3.6), 1)
            fk = mu * n_val
            f_app = fg_par + fk + m * a_target
            diag = {"type": "inclined_plane", "config": {"angle": theta, "mass": m, "friction": True, "pulling_force": round(f_app, 1)}} if r.random() < 0.45 else None
            q = (
                f"A ${m}\\text{{ kg}}$ block is pulled up a rough ${theta}^\\circ$ incline with an acceleration of ${a_target:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$ parallel to the slope. "
                f"If the coefficient of kinetic friction is $\\mu_k = {mu:.2f}$, calculate the magnitude of the applied pulling force parallel to the incline."
            )
            exp = (
                f"$F_{{\\text{{app}}}} = F_{{g\\parallel}} + f_k + ma = {fg_par:.2f} + {fk:.2f} + {m*a_target:.2f} = {f_app:.2f}\\text{{ N}}$."
            )
            ans, wrongs = phys_numeric_distractors(
                f_app, unit=r"\text{ N}", decimals=2,
                custom_vals=[fg_par + fk, fg_par - fk + m * a_target, fg_par + m * a_target, fk + m * a_target],
            )
        return add_q("medium", "Rough Inclined Plane Dynamics", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_two_body_horiz(r: random.Random) -> bool:
        m1 = r.randint(2, 12)
        m2 = r.randint(3, 18)
        mu = round(r.choice([0.0, 0.12, 0.18, 0.22, 0.25, 0.30]), 2)
        f_pull = r.randint(int((m1 + m2) * 3.5), int((m1 + m2) * 9.0))
        fk1 = mu * m1 * G_ACC
        fk2 = mu * m2 * G_ACC
        f_net = f_pull - fk1 - fk2
        if f_net <= 2.0:
            return False
        a = f_net / (m1 + m2)
        tension = m1 * a + fk1
        ask_tension = r.random() < 0.55
        diag = {"type": "two_body_horizontal", "config": {"m1": m1, "m2": m2, "force": f_pull}} if r.random() < 0.45 else None
        surf_desc = "frictionless horizontal surface" if mu == 0.0 else f"rough horizontal surface with $\\mu_k = {mu:.2f}$"
        if ask_tension:
            ans, wrongs = phys_numeric_distractors(
                tension, unit=r"\text{ N}", decimals=2,
                custom_vals=[m2 * a + fk2, f_pull - m1 * a, f_pull / 2.0, f_pull * m1 / (m1 + m2)],
            )
            q = (
                f"Two blocks of mass $m_1 = {m1}\\text{{ kg}}$ (left) and $m_2 = {m2}\\text{{ kg}}$ (right) are connected by a light inextensible string on a {surf_desc}. "
                f"A horizontal force of $F = {f_pull}\\text{{ N}}$ pulls $m_2$ to the right. Calculate the tension $T$ in the connecting string."
            )
            exp = (
                f"$a = \\frac{{F - f_{{k1}} - f_{{k2}}}}{{m_1 + m_2}} = {a:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$. "
                f"For $m_1$: $T - f_{{k1}} = m_1 a \\implies T = {tension:.2f}\\text{{ N}}$."
            )
        else:
            ans, wrongs = phys_numeric_distractors(
                a, unit=r"\text{ m}\cdot\text{s}^{-2}", decimals=2,
                custom_vals=[f_pull / m2, f_pull / m1, (f_pull - fk1) / (m1 + m2), f_net / m2],
            )
            q = (
                f"Two blocks of mass $m_1 = {m1}\\text{{ kg}}$ and $m_2 = {m2}\\text{{ kg}}$ are connected by a light inextensible string on a {surf_desc}. "
                f"A horizontal pulling force of $F = {f_pull}\\text{{ N}}$ acts on $m_2$. Calculate the acceleration of the two-block system."
            )
            exp = f"$a = \\frac{{F - f_{{k1}} - f_{{k2}}}}{{m_1 + m_2}} = \\frac{{{f_net:.2f}}}{{{m1 + m2}}} = {a:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$."
        return add_q("medium", "Connected Horizontal System", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_atwood(r: random.Random) -> bool:
        m1 = r.randint(2, 12)
        m2 = m1 + r.randint(2, 10)
        a = ((m2 - m1) * G_ACC) / (m1 + m2)
        tension = (2.0 * m1 * m2 * G_ACC) / (m1 + m2)
        ask_tension = r.random() < 0.5
        diag = {"type": "pulley_atwood", "config": {"m1": m1, "m2": m2}} if r.random() < 0.5 else None
        if ask_tension:
            ans, wrongs = phys_numeric_distractors(
                tension, unit=r"\text{ N}", decimals=2,
                custom_vals=[m1 * G_ACC, m2 * G_ACC, (m2 - m1) * G_ACC, (m1 + m2) * G_ACC / 2.0],
            )
            q = (
                f"Masses $m_1 = {m1}\\text{{ kg}}$ and $m_2 = {m2}\\text{{ kg}}$ hang vertically from a light inextensible string passing over a frictionless pulley. "
                f"Calculate the magnitude of the tension $T$ in the string after the system is released from rest."
            )
            exp = (
                f"$a = \\frac{{(m_2 - m_1)g}}{{m_1 + m_2}} = {a:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$, "
                f"and $T = m_1(g + a) = {tension:.2f}\\text{{ N}}$."
            )
        else:
            ans, wrongs = phys_numeric_distractors(
                a, unit=r"\text{ m}\cdot\text{s}^{-2}", decimals=2,
                custom_vals=[((m2 - m1) * G_ACC) / m2, ((m2 - m1) * G_ACC) / m1, ((m1 + m2) * G_ACC) / (m2 - m1), G_ACC],
            )
            q = (
                f"Two masses $m_1 = {m1}\\text{{ kg}}$ and $m_2 = {m2}\\text{{ kg}}$ are connected over a light frictionless pulley and released from rest. "
                f"Calculate the magnitude of the acceleration of the system."
            )
            exp = f"$a = \\frac{{(m_2 - m_1)g}}{{m_1 + m_2}} = \\frac{{({m2}-{m1})(9.8)}}{{{m1}+{m2}}} = {a:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$."
        return add_q("medium", "Atwood Pulley System", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_grav_calc(r: random.Random) -> bool:
        if r.random() < 0.55:
            m1 = r.randint(2, 9) * (10 ** r.randint(2, 4))
            m2 = r.randint(2, 9) * (10 ** r.randint(2, 4))
            dist = round(r.uniform(1.5, 18.0), 1)
            f_grav = G_UNIV * m1 * m2 / (dist ** 2)
            ans, wrongs = sci_distractors(
                f_grav, unit=r"\text{ N}", decimals=2,
                custom_vals=[G_UNIV * m1 * m2 / dist, G_UNIV * (m1 + m2) / (dist ** 2), G_UNIV * m1 * m2 / ((dist * 10) ** 2)],
            )
            q = (
                f"Two spherical objects of masses ${fmt_sci(m1, decimals=1, math_wrap=False)}\\text{{ kg}}$ and ${fmt_sci(m2, decimals=1, math_wrap=False)}\\text{{ kg}}$ "
                f"have their centres separated by ${dist:.1f}\\text{{ m}}$. Calculate the magnitude of the gravitational force between them."
            )
            exp = f"$F = \\frac{{G m_1 m_2}}{{r^2}} = {fmt_sci(f_grav, decimals=2, math_wrap=False)}\\text{{ N}}$."
        else:
            alt_km = r.randint(200, 4800)
            alt_m = alt_km * 1000.0
            g_alt = G_UNIV * M_EARTH / ((R_EARTH + alt_m) ** 2)
            ans, wrongs = phys_numeric_distractors(
                g_alt, unit=r"\text{ m}\cdot\text{s}^{-2}", decimals=2,
                custom_vals=[G_UNIV * M_EARTH / (alt_m ** 2), G_UNIV * M_EARTH / (R_EARTH + alt_m), G_ACC, g_alt * 0.5],
            )
            q = (
                f"A satellite orbits at an altitude of ${alt_km}\\text{{ km}}$ above the Earth's surface. "
                f"Calculate the magnitude of the gravitational acceleration at this altitude. "
                f"(Use $M_E = 5.98 \\times 10^{{24}}\\text{{ kg}}$ and $R_E = 6.38 \\times 10^6\\text{{ m}}$.)"
            )
            exp = f"$r = R_E + h = {fmt_sci(R_EARTH + alt_m, decimals=3, math_wrap=False)}\\text{{ m}}$, so $g = \\frac{{G M_E}}{{r^2}} = {g_alt:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$."
        return add_q("medium", "Universal Gravitation Calculations", q, ans, wrongs, exp, "Routine Procedures")

    # ---------------- HARD ----------------
    def b_hard_table_pulley(r: random.Random) -> bool:
        m1 = r.randint(4, 16)
        mu = round(r.uniform(0.15, 0.42), 2)
        min_m2 = int(math.ceil(mu * m1)) + 2
        m2 = r.randint(min_m2, min_m2 + 12)
        fk = mu * m1 * G_ACC
        a = (m2 * G_ACC - fk) / (m1 + m2)
        tension = m2 * (G_ACC - a)
        ask_tension = r.random() < 0.5
        if ask_tension:
            ans, wrongs = phys_numeric_distractors(
                tension, unit=r"\text{ N}", decimals=2,
                custom_vals=[m2 * G_ACC, fk, m1 * a, (m2 * G_ACC + fk) / 2.0],
            )
            q = (
                f"Block A ($m_1 = {m1}\\text{{ kg}}$) rests on a rough horizontal table ($\\mu_k = {mu:.2f}$) and is connected by a light string over a frictionless pulley to a hanging block B ($m_2 = {m2}\\text{{ kg}}$). "
                f"Calculate the magnitude of the tension in the string once released."
            )
            exp = (
                f"$a = \\frac{{m_2 g - \\mu_k m_1 g}}{{m_1 + m_2}} = {a:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$, "
                f"then $T = m_2(g - a) = {tension:.2f}\\text{{ N}}$."
            )
        else:
            ans, wrongs = phys_numeric_distractors(
                a, unit=r"\text{ m}\cdot\text{s}^{-2}", decimals=2,
                custom_vals=[(m2 * G_ACC) / (m1 + m2), (m2 * G_ACC - fk) / m1, (m2 * G_ACC - fk) / m2, (m2 * G_ACC + fk) / (m1 + m2)],
            )
            q = (
                f"A ${m1}\\text{{ kg}}$ block on a rough horizontal table ($\\mu_k = {mu:.2f}$) is attached by a light cord over a frictionless pulley to a hanging ${m2}\\text{{ kg}}$ mass. "
                f"Calculate the magnitude of the acceleration of the system."
            )
            exp = f"$a = \\frac{{m_2 g - f_k}}{{m_1 + m_2}} = \\frac{{{m2*G_ACC:.2f} - {fk:.2f}}}{{{m1}+{m2}}} = {a:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$."
        return add_q("hard", "Table-Pulley Two-Body System", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_incline_pulley(r: random.Random) -> bool:
        m1 = r.randint(4, 14)
        theta = r.randint(25, 42)
        mu = round(r.uniform(0.12, 0.30), 2)
        rad = math.radians(theta)
        fg_par = m1 * G_ACC * math.sin(rad)
        fk = mu * m1 * G_ACC * math.cos(rad)
        min_m2 = int(math.ceil((fg_par + fk) / G_ACC)) + 1
        m2 = r.randint(min_m2, min_m2 + 10)
        a = (m2 * G_ACC - fg_par - fk) / (m1 + m2)
        tension = m2 * (G_ACC - a)
        diag = {"type": "inclined_plane", "config": {"angle": theta, "mass": m1, "friction": True}} if r.random() < 0.4 else None
        q = (
            f"A ${m1}\\text{{ kg}}$ block on a rough ${theta}^\\circ$ incline ($\\mu_k = {mu:.2f}$) is connected by a light string passing over a frictionless pulley at the top of the slope to a hanging ${m2}\\text{{ kg}}$ mass. "
            f"As the ${m2}\\text{{ kg}}$ mass accelerates downwards, calculate the tension $T$ in the string."
        )
        exp = (
            f"Along the slope up: $T - mg\\sin\\theta - f_k = m_1 a$; hanging mass down: $m_2 g - T = m_2 a$. "
            f"Thus $a = \\frac{{{m2*G_ACC:.2f} - {fg_par:.2f} - {fk:.2f}}}{{{m1}+{m2}}} = {a:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$, "
            f"and $T = m_2(g - a) = {tension:.2f}\\text{{ N}}$."
        )
        ans, wrongs = phys_numeric_distractors(
            tension, unit=r"\text{ N}", decimals=2,
            custom_vals=[m2 * G_ACC, fg_par + fk, m2 * (G_ACC + a), (m2 * G_ACC - fg_par) / 2.0],
        )
        return add_q("hard", "Incline-Pulley System", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    def b_hard_elevator(r: random.Random) -> bool:
        m = r.randint(45, 95)
        a = round(r.uniform(1.1, 3.8), 1)
        scenario = r.choice(["accel_up", "accel_down", "decel_up", "decel_down"])
        if scenario == "accel_up":
            desc = f"accelerates upwards at ${a:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$"
            n_val = m * (G_ACC + a)
        elif scenario == "decel_down":
            desc = f"moves downwards while slowing down at ${a:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$"
            n_val = m * (G_ACC + a)
        elif scenario == "accel_down":
            desc = f"accelerates downwards at ${a:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$"
            n_val = m * (G_ACC - a)
        else:
            desc = f"moves upwards while slowing down at ${a:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$"
            n_val = m * (G_ACC - a)
        other = m * (G_ACC - a) if n_val > m * G_ACC else m * (G_ACC + a)
        ans, wrongs = phys_numeric_distractors(
            n_val, unit=r"\text{ N}", decimals=2,
            custom_vals=[other, m * G_ACC, m * a, m * (G_ACC + 2 * a)],
        )
        q = (
            f"A person of mass ${m}\\text{{ kg}}$ stands on a bathroom scale inside a lift that {desc}. "
            f"Calculate the reading on the scale in newtons."
        )
        exp = f"$F_N = m(g \\pm a)$ with upward acceleration positive gives $F_N = {n_val:.2f}\\text{{ N}}$."
        return add_q("hard", "Apparent Weight in Lift", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_altitude_fraction(r: random.Random) -> bool:
        denom = r.choice([4, 9, 16, 25, 36])
        k = int(round(math.sqrt(denom)))
        h_km = (k - 1) * (R_EARTH / 1000.0)
        q = (
            f"At what altitude above the Earth's surface is the gravitational acceleration equal to $\\frac{{1}}{{{denom}}}$ of its value on the surface? "
            f"(Use $R_E = 6.38 \\times 10^6\\text{{ m}}$.)"
        )
        ans, wrongs = phys_numeric_distractors(
            h_km, unit=r"\text{ km}", decimals=1,
            custom_vals=[k * (R_EARTH / 1000.0), (denom - 1) * (R_EARTH / 1000.0), R_EARTH / 1000.0 / denom, (k + 1) * (R_EARTH / 1000.0)],
        )
        exp = (
            f"$\\frac{{g'}}{{g}} = \\left(\\frac{{R_E}}{{R_E + h}}\\right)^2 = \\frac{{1}}{{{denom}}} \\implies R_E + h = {k} R_E \\implies h = {k-1} R_E = {h_km:.1f}\\text{{ km}}$."
        )
        return add_q("hard", "Gravitation Altitude Analysis", q, ans, wrongs, exp, "Higher-Order Reasoning")

    builders = {
        "easy": [
            b_easy_weight_normal,
            b_easy_fnet_horizontal,
            b_easy_friction,
            b_easy_incline_comp,
            b_easy_grav_ratio,
        ],
        "medium": [
            b_med_angled_pull,
            b_med_rough_incline,
            b_med_two_body_horiz,
            b_med_atwood,
            b_med_grav_calc,
        ],
        "hard": [
            b_hard_table_pulley,
            b_hard_incline_pulley,
            b_hard_elevator,
            b_hard_altitude_fraction,
        ],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../paper1_newtons_laws.json"))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
