"""CAPS Grade 12 Technical Sciences — Paper 1: Momentum, Impulse & Conservation of Linear Momentum."""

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
        questions, seen_texts, counts, targets, "Momentum & Impulse", "Paper 1"
    )

    # ---------------- EASY ----------------
    def b_easy_momentum_basic(r: random.Random) -> bool:
        mass = r.randint(15, 2400)
        vel = round(r.uniform(2.5, 36.0), 1)
        direction = r.choice(["east", "to the right"])
        p = round(mass * vel, 1)
        corr, wrongs = numeric_distractors(
            p,
            decimals=1,
            unit="kg·m/s",
            direction=direction,
            custom_vals=[round(0.5 * mass * vel * vel, 1), round(mass / vel, 1), round(p * 2.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Linear Momentum",
            f"A vehicle of mass ${mass}$ kg moves at ${fmt_num(vel, 1)}$ m/s {direction}. Calculate the magnitude and direction of its linear momentum.",
            corr,
            wrongs,
            f"$p = mv = {mass} \\times {fmt_num(vel, 1)} = {corr}$.",
            "Knowledge",
        )

    def b_easy_delta_p_rebound(r: random.Random) -> bool:
        mass = round(r.uniform(0.4, 8.0), 2)
        v1 = round(r.uniform(8.0, 28.0), 1)
        v2 = round(r.uniform(4.0, v1 - 1.0), 1)
        # Takes initial direction as positive (+v1), rebounds in opposite direction (-v2)
        dp_mag = round(mass * (v1 + v2), 2)
        wrong_sub = round(mass * abs(v1 - v2), 2)
        corr, wrongs = numeric_distractors(
            dp_mag,
            decimals=2,
            unit="kg·m/s",
            custom_vals=[wrong_sub, round(mass * v1, 2), round(mass * v2, 2), round(dp_mag * 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Change in Momentum",
            f"A steel block of mass ${fmt_num(mass, 2)}$ kg hits a buffer wall at ${fmt_num(v1, 1)}$ m/s east and rebounds straight back at ${fmt_num(v2, 1)}$ m/s west. Calculate the magnitude of the change in momentum (to 2 d.p.).",
            corr,
            wrongs,
            f"Taking east as positive: $\\Delta p = m(v_f - v_i) = {fmt_num(mass, 2)}(-{fmt_num(v2, 1)} - {fmt_num(v1, 1)}) = -{corr}$, so magnitude is ${corr}$.",
            "Routine Procedures",
        )

    def b_easy_impulse_force_time(r: random.Random) -> bool:
        f_net = r.randint(120, 4500)
        dt = round(r.uniform(0.04, 0.85), 2)
        imp = round(f_net * dt, 2)
        corr, wrongs = numeric_distractors(
            imp,
            decimals=2,
            unit="N·s",
            custom_vals=[round(f_net / dt, 2), round(imp * 2.0, 2), round(imp / 2.0, 2), round(f_net * dt * 10.0, 2)],
            allow_negative=False,
        )
        diag = {
            "type": "impulse_force_time",
            "config": {
                "fmax": f_net,
                "dt": fmt_num(dt, 2),
                "title": "Constant Net Force Over Contact Interval",
            },
        }
        return add_q(
            "easy",
            "Impulse-Momentum Theorem",
            f"A constant net force of ${f_net}$ N acts on an engineering trolley for ${fmt_num(dt, 2)}$ s. Calculate the impulse exerted on the trolley (to 2 d.p.).",
            corr,
            wrongs,
            f"Impulse $= F_{{\\text{{net}}}} \\Delta t = {f_net} \\times {fmt_num(dt, 2)} = {corr}$.",
            "Knowledge",
            diagram=diag,
        )

    def b_easy_solve_velocity_from_p(r: random.Random) -> bool:
        mass = r.randint(25, 1600)
        vel = round(r.uniform(3.0, 32.0), 1)
        p = round(mass * vel, 1)
        corr, wrongs = numeric_distractors(
            vel,
            decimals=1,
            unit="m/s",
            custom_vals=[round(p * mass, 1), round(vel * 2.0, 1), round(vel / 2.0, 1), round(vel + 4.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Linear Momentum",
            f"A forklift of mass ${mass}$ kg has a momentum magnitude of ${fmt_num(p, 1)}\\text{{ kg}}\\cdot\\text{{m/s}}$. Calculate its speed.",
            corr,
            wrongs,
            f"$v = p / m = {fmt_num(p, 1)} / {mass} = {corr}$.",
            "Knowledge",
        )

    # ---------------- MEDIUM ----------------
    def b_med_inelastic_coupling(r: random.Random) -> bool:
        m1 = r.randrange(400, 3200, 100)
        m2 = r.randrange(300, 2600, 100)
        v1 = r.randint(6, 26)
        v2 = r.choice([0, 0, r.randint(2, v1 - 2)])
        vf = round((m1 * v1 + m2 * v2) / (m1 + m2), 2)
        corr, wrongs = numeric_distractors(
            vf,
            decimals=2,
            unit="m/s",
            direction="to the right",
            custom_vals=[round((v1 + v2) / 2.0, 2), round((m1 * v1 - m2 * v2) / (m1 + m2), 2), round(vf * 1.5, 2)],
            allow_negative=False,
        )
        diag = {
            "type": "momentum_collision",
            "config": {
                "m1": m1,
                "v1": v1,
                "m2": m2,
                "v2": v2,
                "vf": "?",
                "type": "inelastic",
                "title": "Inelastic Coupling Collision",
            },
        }
        return add_q(
            "medium",
            "Conservation of Momentum",
            f"A railway truck of mass ${m1}$ kg moving right at ${v1}$ m/s collides and couples with a {m2} kg truck moving right at ${v2}$ m/s. Calculate their combined velocity after coupling (to 2 d.p.).",
            corr,
            wrongs,
            f"Conserving momentum: $({m1})({v1}) + ({m2})({v2}) = ({m1+m2})v_f \\implies v_f = {corr}$.",
            "Routine Procedures",
            diagram=diag,
        )

    def b_med_net_force_airbag(r: random.Random) -> bool:
        mass = r.randint(55, 95)
        v_i = round(r.uniform(12.0, 32.0), 1)
        dt = round(r.uniform(0.08, 0.35), 2)
        f_mag = round((mass * v_i) / dt, 1)
        corr, wrongs = numeric_distractors(
            f_mag,
            decimals=1,
            unit="N",
            custom_vals=[round(mass * v_i * dt, 1), round(0.5 * mass * v_i * v_i / dt, 1), round(f_mag * 2.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Impulse & Road Safety",
            f"During a crash test, a ${mass}$ kg dummy travelling at ${fmt_num(v_i, 1)}$ m/s is brought to rest by an airbag in ${fmt_num(dt, 2)}$ s. Calculate the magnitude of the average net force exerted on the dummy (to 1 d.p.).",
            corr,
            wrongs,
            f"$|F_{{\\text{{net}}}}| = \\dfrac{{m|\\Delta v|}}{{\\Delta t}} = \\dfrac{{{mass} \\times {fmt_num(v_i, 1)}}}{{{fmt_num(dt, 2)}}} = {corr}$.",
            "Routine Procedures",
        )

    def b_med_recoil_opposite(r: random.Random) -> bool:
        m_a = round(r.uniform(1.5, 6.5), 1)
        m_b = round(r.uniform(2.0, 9.0), 1)
        v_a = round(r.uniform(4.0, 18.0), 1)
        v_b = round((m_a * v_a) / m_b, 2)
        corr, wrongs = numeric_distractors(
            v_b,
            decimals=2,
            unit="m/s",
            direction="to the right",
            custom_vals=[round((m_b * v_a) / m_a, 2), round(v_a, 2), round(v_b * 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Explosion & Recoil",
            f"Two stationary trolleys of masses ${fmt_num(m_a, 1)}$ kg (left) and ${fmt_num(m_b, 1)}$ kg (right) are pushed apart by an internal spring. If the ${fmt_num(m_a, 1)}$ kg trolley moves left at ${fmt_num(v_a, 1)}$ m/s, calculate the velocity of the ${fmt_num(m_b, 1)}$ kg trolley.",
            corr,
            wrongs,
            f"Initial momentum is 0, so $0 = -{fmt_num(m_a, 1)}({fmt_num(v_a, 1)}) + {fmt_num(m_b, 1)}v_B \\implies v_B = {corr}$.",
            "Routine Procedures",
        )

    def b_med_elastic_find_v2f(r: random.Random) -> bool:
        m1 = round(r.uniform(2.0, 8.0), 1)
        m2 = round(r.uniform(2.0, 8.0), 1)
        v1i = round(r.uniform(6.0, 16.0), 1)
        v2i = round(r.uniform(0.0, 4.0), 1)
        # Opposite bounce or forward slow-down for ball 1
        v1f = round(r.uniform(-3.0, min(4.0, v1i - 2.0)), 1)
        v2f = round((m1 * v1i + m2 * v2i - m1 * v1f) / m2, 2)
        corr, wrongs = numeric_distractors(
            v2f,
            decimals=2,
            unit="m/s",
            custom_vals=[round((m1 * v1i + m2 * v2i + m1 * v1f) / m2, 2), round(v2f * 0.5, 2), round(v2f + 3.0, 2)],
        )
        return add_q(
            "medium",
            "Conservation of Momentum",
            f"A ${fmt_num(m1, 1)}$ kg ball moving east at ${fmt_num(v1i, 1)}$ m/s collides head-on with a ${fmt_num(m2, 1)}$ kg ball moving east at ${fmt_num(v2i, 1)}$ m/s. Immediately after impact, the ${fmt_num(m1, 1)}$ kg ball has velocity ${fmt_num(v1f, 1)}$ m/s (east positive). Calculate the velocity of the ${fmt_num(m2, 1)}$ kg ball (to 2 d.p.).",
            corr,
            wrongs,
            f"By conservation of momentum: ${fmt_num(m1, 1)}({fmt_num(v1i, 1)}) + {fmt_num(m2, 1)}({fmt_num(v2i, 1)}) = {fmt_num(m1, 1)}({fmt_num(v1f, 1)}) + {fmt_num(m2, 1)}v_{{2f}} \\implies v_{{2f}} = {corr}$.",
            "Complex Procedures",
        )

    # ---------------- HARD ----------------
    def b_hard_ke_lost_inelastic(r: random.Random) -> bool:
        m1 = r.randrange(800, 2600, 100)
        m2 = r.randrange(700, 2200, 100)
        v1 = r.randint(10, 28)
        vf = (m1 * v1) / (m1 + m2)
        ke_i = 0.5 * m1 * v1 * v1
        ke_f = 0.5 * (m1 + m2) * vf * vf
        ke_lost_kj = round((ke_i - ke_f) / 1000.0, 2)
        corr, wrongs = numeric_distractors(
            ke_lost_kj,
            decimals=2,
            unit="kJ",
            custom_vals=[round(ke_i / 1000.0, 2), round(ke_f / 1000.0, 2), round(ke_lost_kj * 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Energy Lost in Inelastic Collisions",
            f"A ${m1}$ kg car moving at ${v1}$ m/s collides and locks together with a stationary ${m2}$ kg van on a frictionless test track. Calculate the mechanical kinetic energy lost during the impact in kJ (to 2 d.p.).",
            corr,
            wrongs,
            f"$v_f = {fmt_num(vf, 2)}$ m/s. $\\Delta E_k = E_{{k,i}} - E_{{k,f}} = {fmt_num(ke_i/1000, 2)} - {fmt_num(ke_f/1000, 2)} = {corr}$.",
            "Problem Solving",
        )

    def b_hard_opposite_direction_couple(r: random.Random) -> bool:
        m1 = r.randrange(500, 2500, 100)
        m2 = r.randrange(500, 2500, 100)
        v1 = r.randint(6, 20)
        v2 = r.randint(4, 18)
        # Moving toward each other: m1 east (+), m2 west (-)
        p_net = m1 * v1 - m2 * v2
        if p_net == 0:
            v1 += 2
            p_net = m1 * v1 - m2 * v2
        vf = round(abs(p_net) / (m1 + m2), 2)
        dir_txt = "east" if p_net > 0 else "west"
        corr, wrongs = numeric_distractors(
            vf,
            decimals=2,
            unit="m/s",
            direction=dir_txt,
            custom_vals=[round((m1 * v1 + m2 * v2) / (m1 + m2), 2), round(vf * 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Head-On Inelastic Collision",
            f"A ${m1}$ kg trolley moving east at ${v1}$ m/s collides head-on and sticks to a ${m2}$ kg trolley moving west at ${v2}$ m/s. Calculate their final velocity and direction.",
            corr,
            wrongs,
            f"Take east positive: $p_{{\\text{{total}}}} = ({m1})({v1}) - ({m2})({v2}) = {p_net}\\text{{ kg}}\\cdot\\text{{m/s}}$. Dividing by {m1+m2} kg gives ${corr}$.",
            "Complex Procedures",
        )

    def b_hard_impulse_rebound_force(r: random.Random) -> bool:
        mass = round(r.uniform(0.5, 4.5), 2)
        v1 = round(r.uniform(10.0, 25.0), 1)
        v2 = round(r.uniform(5.0, v1 - 1.0), 1)
        dt = round(r.uniform(0.02, 0.15), 2)
        f_mag = round((mass * (v1 + v2)) / dt, 1)
        wrong_sub = round((mass * abs(v1 - v2)) / dt, 1)
        corr, wrongs = numeric_distractors(
            f_mag,
            decimals=1,
            unit="N",
            custom_vals=[wrong_sub, round(mass * (v1 + v2), 1), round(f_mag / 2.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Impulse & Rebound Force",
            f"A ${fmt_num(mass, 2)}$ kg hammer strikes an anvil downward at ${fmt_num(v1, 1)}$ m/s and rebounds upward at ${fmt_num(v2, 1)}$ m/s. If contact lasts ${fmt_num(dt, 2)}$ s, calculate the magnitude of the average net force during contact (to 1 d.p.).",
            corr,
            wrongs,
            f"$|\\Delta p| = {fmt_num(mass, 2)}({fmt_num(v1, 1)} + {fmt_num(v2, 1)}) = {fmt_num(mass*(v1+v2), 2)}$ N·s, so $|F_{{\\text{{net}}}}| = |\\Delta p| / {fmt_num(dt, 2)} = {corr}$.",
            "Problem Solving",
        )

    builders = {
        "easy": [b_easy_momentum_basic, b_easy_delta_p_rebound, b_easy_impulse_force_time, b_easy_solve_velocity_from_p],
        "medium": [b_med_inelastic_coupling, b_med_net_force_airbag, b_med_recoil_opposite, b_med_elastic_find_v2f],
        "hard": [b_hard_ke_lost_inelastic, b_hard_opposite_direction_couple, b_hard_impulse_rebound_force],
    }

    run_balanced_builders(builders, targets, counts, rng)
    return questions


def main() -> None:
    qs = generate()
    out_file = os.path.join(_HERE, "paper1_momentum.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(qs)} Tech Sci Momentum questions -> {out_file}")


if __name__ == "__main__":
    main()
