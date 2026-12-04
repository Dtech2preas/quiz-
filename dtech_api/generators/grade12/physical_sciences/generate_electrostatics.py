"""Grade 12 Physical Sciences (Paper 1) — Electrostatics generator."""

from __future__ import annotations

import json
import math
import os
import random
import time

from _physci_common import (
    G_ACC,
    K_COULOMB,
    Q_ELECTRON,
    fmt_sci,
    get_target_counts,
    make_adder,
    phys_numeric_distractors,
    run_balanced_builders,
    sci_distractors,
)

TOPIC_LABEL = "Electrostatics"


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 1")

    # ---------------- EASY ----------------
    def b_easy_quantisation(r: random.Random) -> bool:
        q_val = round(r.uniform(1.2, 48.0), 1)
        is_micro = r.random() < 0.5
        scale = 1e-6 if is_micro else 1e-9
        unit_sym = r"\mu\text{C}" if is_micro else r"\text{nC}"
        sign = r.choice(["-", "+"])
        q_c = q_val * scale
        n_elec = q_c / Q_ELECTRON
        ans, wrongs = sci_distractors(
            n_elec, unit="", decimals=2,
            custom_vals=[q_c * Q_ELECTRON, q_val / Q_ELECTRON, n_elec * 1000.0, n_elec / 1000.0],
        )
        if sign == "-":
            q = (
                f"A plastic sphere carries a net charge of $-{q_val:.1f}\\text{{ }}{unit_sym}$. "
                f"Calculate the number of excess electrons on the sphere. (Use $|q_e| = 1.6 \\times 10^{{-19}}\\text{{ C}}$.)"
            )
            exp = f"$n = \\frac{{Q}}{{q_e}} = \\frac{{{q_val:.1f} \\times 10^{{{-6 if is_micro else -9}}}}}{{1.6 \\times 10^{{-19}}}} = {fmt_sci(n_elec, math_wrap=False)}$."
        else:
            q = (
                f"A glass rod carries a net charge of $+{q_val:.1f}\\text{{ }}{unit_sym}$. "
                f"How many electrons were removed from the neutral rod to give it this charge?"
            )
            exp = f"$n = \\frac{{Q}}{{e}} = \\frac{{{q_val:.1f} \\times 10^{{{-6 if is_micro else -9}}}}}{{1.6 \\times 10^{{-19}}}} = {fmt_sci(n_elec, math_wrap=False)}$."
        return add_q("easy", "Quantisation of Charge", q, ans, wrongs, exp, "Routine Procedures")

    def b_easy_touch_separate(r: random.Random) -> bool:
        q1 = r.randint(2, 24)
        q2 = -r.randint(1, 20)
        if q1 + q2 == 0:
            q2 -= 3
        q_new = (q1 + q2) / 2.0
        is_nC = r.random() < 0.5
        unit = r"\text{ nC}" if is_nC else r"\text{ }\mu\text{C}"
        ans, wrongs = phys_numeric_distractors(
            q_new, unit=unit, decimals=2, allow_negative=True,
            custom_vals=[float(q1 + q2), (q1 - q2) / 2.0, -(q1 + q2) / 2.0, float(q1), float(q2)],
        )
        q = (
            f"Two identical insulated conducting spheres A and B carry charges of $+{q1}{unit}$ and ${q2}{unit}$ respectively. "
            f"They are brought into contact and then separated. What is the new charge on each sphere?"
        )
        exp = f"$Q_{{\\text{{new}}}} = \\frac{{Q_A + Q_B}}{{2}} = \\frac{{{q1} + ({q2})}}{{2}} = {q_new:.2f}{unit}$."
        return add_q("easy", "Conservation of Charge", q, ans, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_coulomb_direct(r: random.Random) -> bool:
        q1_u = r.randint(2, 18)
        q2_u = r.randint(2, 18)
        s1 = r.choice(["+", "-"])
        s2 = r.choice(["+", "-"])
        dist_cm = r.randint(12, 85)
        dist_m = dist_cm / 100.0
        f = K_COULOMB * (q1_u * 1e-6) * (q2_u * 1e-6) / (dist_m ** 2)
        diag = None
        if r.random() < 0.45:
            diag = {
                "type": "coulomb_charges",
                "config": {
                    "q1": f"{s1}{q1_u} µC",
                    "q2": f"{s2}{q2_u} µC",
                    "distance": f"{dist_m:.2f} m",
                    "force_dir": "attract" if s1 != s2 else "repel",
                },
            }
        ans, wrongs = phys_numeric_distractors(
            f, unit=r"\text{ N}", decimals=2,
            custom_vals=[
                K_COULOMB * (q1_u * 1e-6) * (q2_u * 1e-6) / dist_m,
                K_COULOMB * (q1_u * 1e-6) * (q2_u * 1e-6) / (dist_cm ** 2),
                f * 2.0,
                f * 0.5,
            ],
        )
        q = (
            f"Two point charges $Q_1 = {s1}{q1_u}\\text{{ }}\\mu\\text{{C}}$ and $Q_2 = {s2}{q2_u}\\text{{ }}\\mu\\text{{C}}$ "
            f"are placed ${dist_cm}\\text{{ cm}}$ apart in a vacuum. Calculate the magnitude of the electrostatic force between them."
        )
        exp = f"$F = \\frac{{k |Q_1 Q_2|}}{{r^2}} = \\frac{{(9.0 \\times 10^9)({q1_u} \\times 10^{{-6}})({q2_u} \\times 10^{{-6}})}}{{({dist_m:.2f})^2}} = {f:.2f}\\text{{ N}}$."
        return add_q("easy", "Coulomb's Law Magnitude", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_easy_efield(r: random.Random) -> bool:
        if r.random() < 0.6:
            q_n = r.randint(2, 45)
            dist_cm = r.randint(15, 90)
            dist_m = dist_cm / 100.0
            e_val = K_COULOMB * (q_n * 1e-9) / (dist_m ** 2)
            diag = {"type": "electric_field_lines", "config": {"setup": r.choice(["dipole", "parallel_plates"])}} if r.random() < 0.35 else None
            ans, wrongs = phys_numeric_distractors(
                e_val, unit=r"\text{ N}\cdot\text{C}^{-1}", decimals=1,
                custom_vals=[K_COULOMB * (q_n * 1e-9) / dist_m, K_COULOMB * (q_n * 1e-9) / (dist_cm ** 2), e_val * 0.5, e_val * 2.0],
            )
            q = (
                f"Calculate the magnitude of the electric field at a point ${dist_cm}\\text{{ cm}}$ from a point charge of $+{q_n}\\text{{ nC}}$ in air."
            )
            exp = f"$E = \\frac{{k|Q|}}{{r^2}} = \\frac{{(9.0 \\times 10^9)({q_n} \\times 10^{{-9}})}}{{({dist_m:.2f})^2}} = {e_val:.1f}\\text{{ N}}\\cdot\\text{{C}}^{{-1}}$."
            return add_q("easy", "Electric Field Strength", q, ans, wrongs, exp, "Routine Procedures", diag)

        q_u = round(r.uniform(1.5, 9.5), 1)
        e_field = r.randint(250, 2500)
        f = (q_u * 1e-6) * e_field
        ans, wrongs = sci_distractors(
            f, unit=r"\text{ N}", decimals=2,
            custom_vals=[e_field / (q_u * 1e-6), q_u * e_field, f * 1000.0],
        )
        q = (
            f"A test charge of $+{q_u:.1f}\\text{{ }}\\mu\\text{{C}}$ is placed in a uniform electric field of strength ${e_field}\\text{{ N}}\\cdot\\text{{C}}^{{-1}}$. "
            f"Calculate the magnitude of the electrostatic force acting on the test charge."
        )
        exp = f"$F = qE = ({q_u:.1f} \\times 10^{{-6}})({e_field}) = {fmt_sci(f, math_wrap=False)}\\text{{ N}}$."
        return add_q("easy", "Force in Electric Field", q, ans, wrongs, exp, "Knowledge / Comprehension")

    # ---------------- MEDIUM ----------------
    def b_med_coulomb_solve_r(r: random.Random) -> bool:
        q1_u = r.randint(3, 20)
        q2_u = r.randint(3, 20)
        target_r = round(r.uniform(0.15, 1.20), 2)
        f_val = round(K_COULOMB * (q1_u * 1e-6) * (q2_u * 1e-6) / (target_r ** 2), 2)
        r_calc = math.sqrt(K_COULOMB * (q1_u * 1e-6) * (q2_u * 1e-6) / f_val)
        diag = {"type": "coulomb_charges", "config": {"q1": f"+{q1_u} µC", "q2": f"+{q2_u} µC", "distance": "r = ?", "force_dir": "repel"}} if r.random() < 0.45 else None
        ans, wrongs = phys_numeric_distractors(
            r_calc, unit=r"\text{ m}", decimals=2,
            custom_vals=[r_calc ** 2, 2.0 * r_calc, 0.5 * r_calc, K_COULOMB * (q1_u * 1e-6) * (q2_u * 1e-6) * f_val],
        )
        q = (
            f"Two point charges $+{q1_u}\\text{{ }}\\mu\\text{{C}}$ and $+{q2_u}\\text{{ }}\\mu\\text{{C}}$ repel each other with a force of ${f_val:.2f}\\text{{ N}}$. "
            f"Calculate the distance between the two charges."
        )
        exp = f"$r = \\sqrt{{\\frac{{k |Q_1 Q_2|}}{{F}}}} = \\sqrt{{\\frac{{(9.0 \\times 10^9)({q1_u}\\times 10^{{-6}})({q2_u}\\times 10^{{-6}})}}{{{f_val:.2f}}}}} = {r_calc:.2f}\\text{{ m}}$."
        return add_q("medium", "Solving Distance in Coulomb's Law", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_collinear_force(r: random.Random) -> bool:
        q1_u = r.randint(2, 12)
        q2_u = r.randint(2, 12)
        q3_u = r.randint(2, 10)
        d1_cm = r.randint(15, 45)
        d2_cm = r.randint(15, 45)
        r1 = d1_cm / 100.0
        r2 = d2_cm / 100.0
        # Q1(+ve) ---(r1)--- Q3(+ve) ---(r2)--- Q2(-ve or +ve)
        q2_neg = r.random() < 0.55
        f1 = K_COULOMB * (q1_u * 1e-6) * (q3_u * 1e-6) / (r1 ** 2)  # east
        f2 = K_COULOMB * (q2_u * 1e-6) * (q3_u * 1e-6) / (r2 ** 2)
        if q2_neg:
            # Q2 is negative -> attracts Q3 east -> forces add!
            f_net = f1 + f2
            dir_str = "to the right"
            opp = "to the left"
            wrong_alt = abs(f1 - f2)
            q2_lbl = f"-{q2_u}"
        else:
            # Q2 is positive -> repels Q3 west -> forces subtract
            f_net_signed = f1 - f2
            if abs(f_net_signed) < 0.4:
                return False
            f_net = abs(f_net_signed)
            dir_str = "to the right" if f_net_signed > 0 else "to the left"
            opp = "to the left" if dir_str == "to the right" else "to the right"
            wrong_alt = f1 + f2
            q2_lbl = f"+{q2_u}"
        ans, wrongs = phys_numeric_distractors(
            f_net, unit=r"\text{ N}", decimals=2, direction=dir_str,
            custom_vals=[wrong_alt, f1, f2, f_net * 0.5],
        )
        wrongs = [f"${f_net:.2f}\\text{{ N}}$ {opp}"] + wrongs[:6]
        q = (
            f"Three point charges lie along a straight horizontal line: $Q_1 = +{q1_u}\\text{{ }}\\mu\\text{{C}}$ on the left, "
            f"$Q_3 = +{q3_u}\\text{{ }}\\mu\\text{{C}}$ placed ${d1_cm}\\text{{ cm}}$ to the right of $Q_1$, and $Q_2 = {q2_lbl}\\text{{ }}\\mu\\text{{C}}$ placed ${d2_cm}\\text{{ cm}}$ further to the right of $Q_3$. "
            f"Calculate the net electrostatic force acting on $Q_3$."
        )
        exp = f"$F_1 = {f1:.2f}\\text{{ N}}$ to the right, $F_2 = {f2:.2f}\\text{{ N}}$ {'to the right' if q2_neg else 'to the left'}. $F_{{\\text{{net}}}} = {f_net:.2f}\\text{{ N}}$ {dir_str}."
        return add_q("medium", "1D Net Electrostatic Force", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_collinear_field(r: random.Random) -> bool:
        q1_n = r.randint(4, 30)
        q2_n = r.randint(4, 30)
        d1_cm = r.randint(15, 50)
        d2_cm = r.randint(15, 50)
        r1 = d1_cm / 100.0
        r2 = d2_cm / 100.0
        q2_neg = r.random() < 0.5
        e1 = K_COULOMB * (q1_n * 1e-9) / (r1 ** 2)
        e2 = K_COULOMB * (q2_n * 1e-9) / (r2 ** 2)
        if q2_neg:
            e_net = e1 + e2
            wrong_alt = abs(e1 - e2)
            q2_lbl = f"-{q2_n}"
        else:
            if abs(e1 - e2) < 80.0:
                return False
            e_net = abs(e1 - e2)
            wrong_alt = e1 + e2
            q2_lbl = f"+{q2_n}"
        diag = {"type": "electric_field_lines", "config": {"setup": "dipole" if q2_neg else "like_charges"}} if r.random() < 0.35 else None
        ans, wrongs = phys_numeric_distractors(
            e_net, unit=r"\text{ N}\cdot\text{C}^{-1}", decimals=1,
            custom_vals=[wrong_alt, e1, e2, e_net * 0.5],
        )
        q = (
            f"Point charges $Q_1 = +{q1_n}\\text{{ nC}}$ and $Q_2 = {q2_lbl}\\text{{ nC}}$ are placed on the x-axis. "
            f"Point P lies directly between them at distance ${d1_cm}\\text{{ cm}}$ from $Q_1$ and ${d2_cm}\\text{{ cm}}$ from $Q_2$. "
            f"Calculate the magnitude of the net electric field at point P."
        )
        exp = f"$E_1 = {e1:.1f}\\text{{ N}}\\cdot\\text{{C}}^{{-1}}$, $E_2 = {e2:.1f}\\text{{ N}}\\cdot\\text{{C}}^{{-1}}$. Combining vectors gives $E_{{\\text{{net}}}} = {e_net:.1f}\\text{{ N}}\\cdot\\text{{C}}^{{-1}}$."
        return add_q("medium", "1D Net Electric Field", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_touch_and_coulomb(r: random.Random) -> bool:
        q1_u = r.choice([4, 6, 8, 10, 12, 16])
        q2_u = -r.choice([2, 4, 6, 8, 10, 14])
        if q1_u + q2_u == 0:
            q2_u -= 2
        dist_m = round(r.uniform(0.20, 0.80), 2)
        q_new_u = (q1_u + q2_u) / 2.0
        f_new = K_COULOMB * ((q_new_u * 1e-6) ** 2) / (dist_m ** 2)
        f_old = K_COULOMB * (abs(q1_u * q2_u) * 1e-12) / (dist_m ** 2)
        ans, wrongs = phys_numeric_distractors(
            f_new, unit=r"\text{ N}", decimals=2,
            custom_vals=[f_old, f_new * 4.0, f_new * 2.0, K_COULOMB * (((q1_u - q2_u) / 2.0 * 1e-6) ** 2) / (dist_m ** 2)],
        )
        q = (
            f"Two identical small metal spheres carry charges $+{q1_u}\\text{{ }}\\mu\\text{{C}}$ and ${q2_u}\\text{{ }}\\mu\\text{{C}}$. "
            f"They are touched together and then separated to a distance of ${dist_m:.2f}\\text{{ m}}$ apart. "
            f"Calculate the magnitude of the electrostatic force between them after separation."
        )
        exp = f"After contact, each sphere has $Q' = \\frac{{{q1_u} + ({q2_u})}}{{2}} = {q_new_u:.1f}\\text{{ }}\\mu\\text{{C}}$. $F = \\frac{{k(Q')^2}}{{r^2}} = {f_new:.2f}\\text{{ N}}$."
        return add_q("medium", "Charge Redistribution and Coulomb Force", q, ans, wrongs, exp, "Routine Procedures")

    # ---------------- HARD ----------------
    def b_hard_null_field(r: random.Random) -> bool:
        k_ratio = r.choice([4, 9, 16, 25])
        s = int(round(math.sqrt(k_ratio)))
        q1_n = r.randint(2, 8)
        q2_n = q1_n * k_ratio
        d_cm = r.randint(20, 90)
        like_charges = r.random() < 0.65
        if like_charges:
            # between Q1 and Q2: 1/x = s/(d-x) -> x = d / (s + 1)
            x_cm = d_cm / (s + 1.0)
            q2_lbl = f"+{q2_n}"
            desc = "between the two charges"
            wrong_alt = d_cm / (s - 1.0) if s > 1 else d_cm * 0.5
        else:
            # outside, closer to smaller charge Q1: x = d / (s - 1)
            x_cm = d_cm / (s - 1.0)
            q2_lbl = f"-{q2_n}"
            desc = "outside the charges, on the side of Q₁"
            wrong_alt = d_cm / (s + 1.0)
        ans, wrongs = phys_numeric_distractors(
            x_cm, unit=r"\text{ cm}", decimals=2,
            custom_vals=[wrong_alt, d_cm - x_cm if d_cm > x_cm else x_cm * 2.0, d_cm / (k_ratio + 1.0), d_cm * 0.5],
        )
        q = (
            f"Two point charges $Q_1 = +{q1_n}\\text{{ nC}}$ and $Q_2 = {q2_lbl}\\text{{ nC}}$ are fixed ${d_cm}\\text{{ cm}}$ apart. "
            f"At what distance from $Q_1$ ({desc}) is the net electric field equal to zero?"
        )
        exp = (
            f"Setting $\\frac{{k|Q_1|}}{{x^2}} = \\frac{{k|Q_2|}}{{{'(d-x)' if like_charges else '(d+x)'}^2}}$ gives "
            f"$x = \\frac{{{d_cm}}}{{{s} {'+' if like_charges else '-'} 1}} = {x_cm:.2f}\\text{{ cm}}$."
        )
        return add_q("hard", "Zero Net Electric Field Point", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_2d_coulomb(r: random.Random) -> bool:
        q_c = r.randint(2, 9)
        qx = r.randint(2, 12)
        qy = r.randint(2, 12)
        rx_cm = r.randint(15, 50)
        ry_cm = r.randint(15, 50)
        fx = K_COULOMB * (q_c * 1e-6) * (qx * 1e-6) / ((rx_cm / 100.0) ** 2)
        fy = K_COULOMB * (q_c * 1e-6) * (qy * 1e-6) / ((ry_cm / 100.0) ** 2)
        f_net = math.hypot(fx, fy)
        ans, wrongs = phys_numeric_distractors(
            f_net, unit=r"\text{ N}", decimals=2,
            custom_vals=[fx + fy, abs(fx - fy), fx, fy, 0.5 * (fx + fy)],
        )
        q = (
            f"Three point charges form a right angle at charge $Q_0 = +{q_c}\\text{{ }}\\mu\\text{{C}}$. "
            f"Charge $Q_1 = +{qx}\\text{{ }}\\mu\\text{{C}}$ is ${rx_cm}\\text{{ cm}}$ east of $Q_0$, and charge $Q_2 = -{qy}\\text{{ }}\\mu\\text{{C}}$ is ${ry_cm}\\text{{ cm}}$ north of $Q_0$. "
            f"Calculate the magnitude of the net electrostatic force acting on $Q_0$."
        )
        exp = f"$F_1 = {fx:.2f}\\text{{ N}}$ west, $F_2 = {fy:.2f}\\text{{ N}}$ north. By Pythagoras, $F_{{\\text{{net}}}} = \\sqrt{{F_1^2 + F_2^2}} = {f_net:.2f}\\text{{ N}}$."
        return add_q("hard", "2D Right-Angle Coulomb Forces", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_suspended_sphere(r: random.Random) -> bool:
        m_g = round(r.uniform(2.0, 18.0), 1)
        m = m_g / 1000.0
        theta = r.randint(12, 38)
        q_u = round(r.uniform(0.4, 5.0), 1)
        f_e = m * G_ACC * math.tan(math.radians(theta))
        e_field = f_e / (q_u * 1e-6)
        ans, wrongs = sci_distractors(
            e_field, unit=r"\text{ N}\cdot\text{C}^{-1}", decimals=2,
            custom_vals=[
                (m * G_ACC * math.sin(math.radians(theta))) / (q_u * 1e-6),
                (m * G_ACC * math.cos(math.radians(theta))) / (q_u * 1e-6),
                (m * G_ACC) / (q_u * 1e-6),
            ],
        )
        q = (
            f"A small charged sphere of mass ${m_g:.1f}\\text{{ g}}$ and charge $+{q_u:.1f}\\text{{ }}\\mu\\text{{C}}$ hangs in equilibrium from a light insulating thread at ${theta}^\\circ$ to the vertical "
            f"in a uniform horizontal electric field. Calculate the magnitude of the electric field."
        )
        exp = f"$F_E = mg\\tan\\theta = ({m:.4f})(9.8)\\tan({theta}^\\circ) = {fmt_sci(f_e, decimals=2, math_wrap=False)}\\text{{ N}}$, so $E = \\frac{{F_E}}{{q}} = {fmt_sci(e_field, math_wrap=False)}\\text{{ N}}\\cdot\\text{{C}}^{{-1}}$."
        return add_q("hard", "Electrostatic Equilibrium with Tension", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_2d_efield(r: random.Random) -> bool:
        q1_n = r.randint(5, 35)
        q2_n = r.randint(5, 35)
        r1_cm = r.randint(20, 60)
        r2_cm = r.randint(20, 60)
        e1 = K_COULOMB * (q1_n * 1e-9) / ((r1_cm / 100.0) ** 2)
        e2 = K_COULOMB * (q2_n * 1e-9) / ((r2_cm / 100.0) ** 2)
        e_net = math.hypot(e1, e2)
        ans, wrongs = phys_numeric_distractors(
            e_net, unit=r"\text{ N}\cdot\text{C}^{-1}", decimals=1,
            custom_vals=[e1 + e2, abs(e1 - e2), e1, e2, math.sqrt(e1 + e2)],
        )
        q = (
            f"At point P in a vacuum, charge $Q_1 = +{q1_n}\\text{{ nC}}$ lies ${r1_cm}\\text{{ cm}}$ due west of P, "
            f"and charge $Q_2 = -{q2_n}\\text{{ nC}}$ lies ${r2_cm}\\text{{ cm}}$ due south of P. "
            f"Calculate the magnitude of the net electric field at point P."
        )
        exp = f"$E_1 = {e1:.1f}\\text{{ N}}\\cdot\\text{{C}}^{{-1}}$ east, $E_2 = {e2:.1f}\\text{{ N}}\\cdot\\text{{C}}^{{-1}}$ south. $E_{{\\text{{net}}}} = \\sqrt{{E_1^2 + E_2^2}} = {e_net:.1f}\\text{{ N}}\\cdot\\text{{C}}^{{-1}}$."
        return add_q("hard", "2D Net Electric Field", q, ans, wrongs, exp, "Higher-Order Reasoning")

    builders = {
        "easy": [b_easy_quantisation, b_easy_touch_separate, b_easy_coulomb_direct, b_easy_efield],
        "medium": [b_med_coulomb_solve_r, b_med_collinear_force, b_med_collinear_field, b_med_touch_and_coulomb],
        "hard": [b_hard_null_field, b_hard_2d_coulomb, b_hard_suspended_sphere, b_hard_2d_efield],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../paper1_electrostatics.json"))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
