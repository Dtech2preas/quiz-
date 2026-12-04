"""CAPS Grade 12 Technical Sciences — Paper 1: Newton's Laws, Friction, Inclined Planes & Coupled Bodies."""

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
        questions, seen_texts, counts, targets, "Newton's Laws", "Paper 1"
    )

    # ---------------- EASY ----------------
    def b_easy_fnet_ma(r: random.Random) -> bool:
        mass = r.randint(4, 150)
        acc = round(r.uniform(0.8, 8.5), 2)
        f_net = round(mass * acc, 2)
        corr, wrongs = numeric_distractors(
            f_net,
            decimals=2,
            unit="N",
            custom_vals=[round(mass * G, 2), round(mass / acc, 2), round(f_net * 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Newton's Second Law",
            f"A crate of mass ${mass}$ kg accelerates horizontally at ${fmt_num(acc, 2)}\\text{{ m/s}}^2$. Calculate the magnitude of the net horizontal force acting on it.",
            corr,
            wrongs,
            f"$F_{{\\text{{net}}}} = ma = {mass} \\times {fmt_num(acc, 2)} = {corr}$.",
            "Knowledge",
        )

    def b_easy_horizontal_friction(r: random.Random) -> bool:
        mass = r.randint(5, 80)
        mu = round(r.uniform(0.15, 0.55), 2)
        fk = round(mu * mass * G, 2)
        corr, wrongs = numeric_distractors(
            fk,
            decimals=2,
            unit="N",
            custom_vals=[round(mu * mass, 2), round(mass * G, 2), round(fk * 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Kinetic Friction",
            f"A ${mass}$ kg steel block slides across a horizontal workshop bench with coefficient of kinetic friction $\\mu_k = {fmt_num(mu, 2)}$. Calculate the kinetic friction force.",
            corr,
            wrongs,
            f"$N = mg = {fmt_num(mass * G, 2)}$ N, so $f_k = \\mu_k N = {fmt_num(mu, 2)} \\times {fmt_num(mass * G, 2)} = {corr}$.",
            "Routine Procedures",
        )

    def b_easy_slope_parallel_component(r: random.Random) -> bool:
        mass = r.randint(4, 65)
        ang = r.randint(15, 55)
        fg_par = round(mass * G * math.sin(math.radians(ang)), 2)
        fg_perp = round(mass * G * math.cos(math.radians(ang)), 2)
        corr, wrongs = numeric_distractors(
            fg_par,
            decimals=2,
            unit="N",
            custom_vals=[fg_perp, round(mass * G, 2), round(mass * math.sin(math.radians(ang)), 2)],
            allow_negative=False,
        )
        diag = {
            "type": "inclined_plane",
            "config": {
                "angle": ang,
                "mass": mass,
                "friction": False,
                "title": "Crate on Inclined Ramp",
            },
        }
        return add_q(
            "easy",
            "Inclined Plane Forces",
            f"A ${mass}$ kg crate rests on a loading ramp inclined at ${ang}^\\circ$ to the horizontal. Calculate the component of gravitational force parallel to the ramp (to 2 d.p.).",
            corr,
            wrongs,
            f"$F_{{g\\parallel}} = mg\\sin\\theta = {mass}(9.8)\\sin({ang}^\\circ) = {corr}$.",
            "Routine Procedures",
            diagram=diag,
        )

    def b_easy_horizontal_pull_acc(r: random.Random) -> bool:
        mass = r.randint(6, 55)
        mu = round(r.uniform(0.12, 0.35), 2)
        fk = mu * mass * G
        f_app = round(fk + mass * r.uniform(0.8, 4.5), 1)
        acc = round((f_app - fk) / mass, 2)
        corr, wrongs = numeric_distractors(
            acc,
            decimals=2,
            unit="m/s²",
            custom_vals=[round(f_app / mass, 2), round((f_app + fk) / mass, 2), round(fk / mass, 2)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Newton's Second Law & Friction",
            f"A horizontal force of ${fmt_num(f_app, 1)}$ N pulls a ${mass}$ kg box across a floor where $\\mu_k = {fmt_num(mu, 2)}$. Calculate the magnitude of the acceleration (to 2 d.p.).",
            corr,
            wrongs,
            f"$f_k = {fmt_num(fk, 2)}$ N, $F_{{\\text{{net}}}} = {fmt_num(f_app - fk, 2)}$ N, so $a = F_{{\\text{{net}}}}/m = {corr}$.",
            "Routine Procedures",
        )

    # ---------------- MEDIUM ----------------
    def b_med_angled_pull_normal_friction(r: random.Random) -> bool:
        mass = r.randint(8, 45)
        f_app = r.randint(35, 160)
        ang = r.randint(18, 45)
        mu = round(r.uniform(0.18, 0.45), 2)
        normal = mass * G - f_app * math.sin(math.radians(ang))
        if normal <= 5.0:
            f_app = 40
            normal = mass * G - f_app * math.sin(math.radians(ang))
        fk = round(mu * normal, 2)
        wrong_no_angle = round(mu * mass * G, 2)
        wrong_plus = round(mu * (mass * G + f_app * math.sin(math.radians(ang))), 2)
        corr, wrongs = numeric_distractors(
            fk,
            decimals=2,
            unit="N",
            custom_vals=[wrong_no_angle, wrong_plus, round(mu * (mass * G - f_app * math.cos(math.radians(ang))), 2)],
            allow_negative=False,
        )
        diag = {
            "type": "free_body",
            "config": {
                "fn": True,
                "fg": True,
                "fk": True,
                "fapp": f_app,
                "angle": ang,
                "mass": mass,
                "title": "Angled Force on Horizontal Surface",
            },
        }
        return add_q(
            "medium",
            "Angled Forces & Friction",
            f"A ${mass}$ kg block is pulled across a rough horizontal floor ($\\mu_k = {fmt_num(mu, 2)}$) by a rope force of ${f_app}$ N angled at ${ang}^\\circ$ above the horizontal. Calculate the kinetic friction force (to 2 d.p.).",
            corr,
            wrongs,
            f"$N = mg - F\\sin\\theta = {fmt_num(normal, 2)}$ N, so $f_k = \\mu_k N = {corr}$.",
            "Complex Procedures",
            diagram=diag,
        )

    def b_med_incline_accel_down(r: random.Random) -> bool:
        mass = r.randint(5, 40)
        ang = r.randint(25, 52)
        mu = round(r.uniform(0.10, 0.30), 2)
        acc = round(G * (math.sin(math.radians(ang)) - mu * math.cos(math.radians(ang))), 2)
        wrong_no_fric = round(G * math.sin(math.radians(ang)), 2)
        wrong_plus = round(G * (math.sin(math.radians(ang)) + mu * math.cos(math.radians(ang))), 2)
        corr, wrongs = numeric_distractors(
            acc,
            decimals=2,
            unit="m/s²",
            custom_vals=[wrong_no_fric, wrong_plus, round(G * math.cos(math.radians(ang)), 2)],
            allow_negative=False,
        )
        diag = {
            "type": "inclined_plane",
            "config": {
                "angle": ang,
                "mass": mass,
                "friction": True,
                "title": f"Block Sliding Down {ang}° Slope",
            },
        }
        return add_q(
            "medium",
            "Inclined Plane Dynamics",
            f"A ${mass}$ kg block slides freely down an incline of ${ang}^\\circ$ where $\\mu_k = {fmt_num(mu, 2)}$. Calculate its acceleration down the slope (to 2 d.p.).",
            corr,
            wrongs,
            f"$a = g(\\sin\\theta - \\mu_k\\cos\\theta) = 9.8(\\sin {ang}^\\circ - {fmt_num(mu, 2)}\\cos {ang}^\\circ) = {corr}$.",
            "Routine Procedures",
            diagram=diag,
        )

    def b_med_two_body_tension(r: random.Random) -> bool:
        m1 = r.randint(3, 14)
        m2 = r.randint(4, 18)
        f_pull = r.randint(25, 160)
        acc = f_pull / (m1 + m2)
        # m1 is trailing, m2 is pulled by f_pull -> Tension T pulls m1
        tension = round(m1 * acc, 2)
        wrong_m2 = round(m2 * acc, 2)
        corr, wrongs = numeric_distractors(
            tension,
            decimals=2,
            unit="N",
            custom_vals=[wrong_m2, round(float(f_pull), 2), round(f_pull / 2.0, 2)],
            allow_negative=False,
        )
        diag = {
            "type": "two_body_horizontal",
            "config": {
                "m1": m1,
                "m2": m2,
                "force": f_pull,
                "title": "Two Coupled Blocks on Smooth Surface",
            },
        }
        return add_q(
            "medium",
            "Connected Bodies",
            f"Two blocks of masses $m_1 = {m1}$ kg and $m_2 = {m2}$ kg connected by a light inextensible rope sit on a frictionless surface. A horizontal force of ${f_pull}$ N pulls $m_2$ to the right. Calculate the tension $T$ in the rope connecting them (to 2 d.p.).",
            corr,
            wrongs,
            f"$a = \\frac{{{f_pull}}}{{{m1}+{m2}}} = {fmt_num(acc, 2)}\\text{{ m/s}}^2$. For $m_1$, $T = m_1 a = {corr}$.",
            "Routine Procedures",
            diagram=diag,
        )

    def b_med_pulley_atwood(r: random.Random) -> bool:
        m1 = r.randint(3, 12)
        m2 = m1 + r.randint(2, 10)
        acc = round(((m2 - m1) * G) / (m1 + m2), 2)
        wrong_sum = round(((m2 + m1) * G) / (m2 - m1), 2)
        corr, wrongs = numeric_distractors(
            acc,
            decimals=2,
            unit="m/s²",
            custom_vals=[wrong_sum, round(((m2 - m1) * G) / m2, 2), round(G, 2)],
            allow_negative=False,
        )
        diag = {
            "type": "pulley_atwood",
            "config": {
                "m1": m1,
                "m2": m2,
                "type": "vertical",
                "title": "Atwood Pulley System",
            },
        }
        return add_q(
            "medium",
            "Pulley Systems",
            f"Two masses $m_1 = {m1}$ kg and $m_2 = {m2}$ kg hang over a light frictionless pulley. Calculate the magnitude of the acceleration of the system (to 2 d.p.).",
            corr,
            wrongs,
            f"$F_{{\\text{{net}}}} = (m_2 - m_1)g = {(m2-m1)*G:.1f}$ N on total mass {m1+m2} kg, so $a = {corr}$.",
            "Complex Procedures",
            diagram=diag,
        )

    # ---------------- HARD ----------------
    def b_hard_table_pulley_with_friction(r: random.Random) -> bool:
        m_table = r.randint(6, 22)
        mu = round(r.uniform(0.15, 0.35), 2)
        min_hang = int(math.ceil(mu * m_table)) + 2
        m_hang = r.randint(min_hang, min_hang + 12)
        fk = mu * m_table * G
        acc = (m_hang * G - fk) / (m_table + m_hang)
        tension = round(m_hang * (G - acc), 2)
        wrong_t_add = round(m_hang * (G + acc), 2)
        corr, wrongs = numeric_distractors(
            tension,
            decimals=2,
            unit="N",
            custom_vals=[wrong_t_add, round(m_hang * G, 2), round(fk, 2)],
            allow_negative=False,
        )
        diag = {
            "type": "pulley_atwood",
            "config": {
                "m1": m_table,
                "m2": m_hang,
                "type": "table",
                "title": "Rough Table & Hanging Mass Pulley",
            },
        }
        return add_q(
            "hard",
            "Coupled Pulley & Friction",
            f"A ${m_table}$ kg block on a rough horizontal table ($\\mu_k = {fmt_num(mu, 2)}$) is tied via a frictionless pulley to a hanging ${m_hang}$ kg mass. Calculate the tension $T$ in the cord while accelerating (to 2 d.p.).",
            corr,
            wrongs,
            f"$f_k = {fmt_num(fk, 2)}$ N, $a = \\frac{{m_2 g - f_k}}{{m_1 + m_2}} = {fmt_num(acc, 2)}\\text{{ m/s}}^2$, and $T = m_2(g - a) = {corr}$.",
            "Problem Solving",
            diagram=diag,
        )

    def b_hard_incline_pull_up_mu(r: random.Random) -> bool:
        mass = r.randint(8, 35)
        ang = r.randint(18, 42)
        mu = round(r.uniform(0.14, 0.32), 2)
        fg_par = mass * G * math.sin(math.radians(ang))
        fk = mu * mass * G * math.cos(math.radians(ang))
        acc_target = round(r.uniform(0.8, 3.2), 1)
        f_pull = round(fg_par + fk + mass * acc_target, 1)
        wrong_no_fric = round(fg_par + mass * acc_target, 1)
        corr, wrongs = numeric_distractors(
            f_pull,
            decimals=1,
            unit="N",
            custom_vals=[wrong_no_fric, round(fg_par + fk, 1), round(f_pull - 2 * fk, 1)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Inclined Plane Dynamics",
            f"Calculate the parallel pulling force $F$ required to accelerate a ${mass}$ kg machine crate UP a ${ang}^\\circ$ rough incline ($\\mu_k = {fmt_num(mu, 2)}$) at ${fmt_num(acc_target, 1)}\\text{{ m/s}}^2$ (to 1 d.p.).",
            corr,
            wrongs,
            f"$F - m g \\sin\\theta - \\mu_k m g \\cos\\theta = m a \\implies F = {fmt_num(fg_par, 1)} + {fmt_num(fk, 1)} + {fmt_num(mass * acc_target, 1)} = {corr}$.",
            "Problem Solving",
        )

    def b_hard_angled_push_acc(r: random.Random) -> bool:
        mass = r.randint(10, 40)
        ang = r.randint(20, 42)
        mu = round(r.uniform(0.15, 0.32), 2)
        f_push = r.randint(140, 380)
        normal = mass * G + f_push * math.sin(math.radians(ang))
        fk = mu * normal
        fx = f_push * math.cos(math.radians(ang))
        if fx <= fk + 5.0:
            f_push += 120
            normal = mass * G + f_push * math.sin(math.radians(ang))
            fk = mu * normal
            fx = f_push * math.cos(math.radians(ang))
        acc = round((fx - fk) / mass, 2)
        wrong_minus = round((fx - mu * (mass * G - f_push * math.sin(math.radians(ang)))) / mass, 2)
        corr, wrongs = numeric_distractors(
            acc,
            decimals=2,
            unit="m/s²",
            custom_vals=[wrong_minus, round((fx - mu * mass * G) / mass, 2), round(fx / mass, 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Angled Push Force",
            f"A worker pushes a ${mass}$ kg crate along a rough floor ($\\mu_k = {fmt_num(mu, 2)}$) with a force of ${f_push}$ N directed at ${ang}^\\circ$ BELOW the horizontal. Calculate the crate's horizontal acceleration (to 2 d.p.).",
            corr,
            wrongs,
            f"Downward push increases normal force: $N = mg + F\\sin\\theta = {fmt_num(normal, 1)}$ N, $f_k = {fmt_num(fk, 1)}$ N. $a = (F\\cos\\theta - f_k)/m = {corr}$.",
            "Complex Procedures",
        )

    builders = {
        "easy": [b_easy_fnet_ma, b_easy_horizontal_friction, b_easy_slope_parallel_component, b_easy_horizontal_pull_acc],
        "medium": [b_med_angled_pull_normal_friction, b_med_incline_accel_down, b_med_two_body_tension, b_med_pulley_atwood],
        "hard": [b_hard_table_pulley_with_friction, b_hard_incline_pull_up_mu, b_hard_angled_push_acc],
    }

    run_balanced_builders(builders, targets, counts, rng)
    return questions


def main() -> None:
    qs = generate()
    out_file = os.path.join(_HERE, "paper1_newtons_laws.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(qs)} Tech Sci Newton's Laws questions -> {out_file}")


if __name__ == "__main__":
    main()
