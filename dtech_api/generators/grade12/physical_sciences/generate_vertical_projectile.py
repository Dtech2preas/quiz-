"""Grade 12 Physical Sciences (Paper 1) — Vertical Projectile Motion generator."""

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

TOPIC_LABEL = "Vertical Projectile Motion"
PROJECTILES = ["rubber ball", "stone", "tennis ball", "metal sphere", "marble", "cricket ball"]


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 1")

    # ---------------- EASY ----------------
    def b_easy_drop(r: random.Random) -> bool:
        h = round(r.uniform(8.0, 95.0), 1)
        obj = r.choice(PROJECTILES)
        v_imp = math.sqrt(2.0 * G_ACC * h)
        t_fall = math.sqrt(2.0 * h / G_ACC)
        if r.random() < 0.5:
            ans, wrongs = phys_numeric_distractors(
                v_imp, unit=r"\text{ m}\cdot\text{s}^{-1}", decimals=2,
                custom_vals=[math.sqrt(G_ACC * h), 2.0 * G_ACC * h, G_ACC * h, t_fall, v_imp * 0.5],
            )
            q = (
                f"A {obj} is dropped from rest from a height of ${h:.1f}\\text{{ m}}$ above the ground. "
                f"Ignoring air resistance, calculate the speed at which it strikes the ground."
            )
            exp = f"$v_f^2 = v_i^2 + 2g\\Delta y = 0 + 2(9.8)({h:.1f}) \\implies v_f = {v_imp:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$."
        else:
            ans, wrongs = phys_numeric_distractors(
                t_fall, unit=r"\text{ s}", decimals=2,
                custom_vals=[h / G_ACC, math.sqrt(h / G_ACC), 2.0 * h / G_ACC, t_fall * 2.0],
            )
            q = (
                f"A {obj} is dropped from rest from a balcony ${h:.1f}\\text{{ m}}$ above the ground. "
                f"Calculate the time taken to reach the ground."
            )
            exp = f"$\\Delta y = \\frac{{1}}{{2}}gt^2 \\implies t = \\sqrt{{\\frac{{2({h:.1f})}}{{9.8}}}} = {t_fall:.2f}\\text{{ s}}$."
        return add_q("easy", "Free Fall from Rest", q, ans, wrongs, exp, "Routine Procedures")

    def b_easy_up_time(r: random.Random) -> bool:
        v0 = round(r.uniform(8.0, 38.0), 1)
        obj = r.choice(PROJECTILES)
        t_apex = v0 / G_ACC
        t_total = 2.0 * t_apex
        diag = {"type": "kinematics_graph", "config": {"v0": round(v0, 1), "show_time_values": False, "show_accel_value": False}} if r.random() < 0.45 else None
        if r.random() < 0.55:
            ans, wrongs = phys_numeric_distractors(
                t_apex, unit=r"\text{ s}", decimals=2,
                custom_vals=[t_total, v0 / 10.0, v0 / (2.0 * G_ACC), G_ACC / v0],
            )
            q = (
                f"A {obj} is projected vertically upwards from the ground at ${v0:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. "
                f"Calculate the time taken to reach its maximum height."
            )
            exp = f"At maximum height $v_f = 0$: $0 = {v0:.1f} - 9.8t \\implies t = {t_apex:.2f}\\text{{ s}}$."
        else:
            ans, wrongs = phys_numeric_distractors(
                t_total, unit=r"\text{ s}", decimals=2,
                custom_vals=[t_apex, v0 / G_ACC * 0.5, (v0 ** 2) / (2 * G_ACC), t_total * 1.5],
            )
            q = (
                f"A {obj} is thrown vertically upwards from the ground with an initial velocity of ${v0:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ "
                f"and returns to the thrower's hand. Calculate the total time the {obj} is in the air."
            )
            exp = f"$t_{{\\text{{total}}}} = 2 \\times \\frac{{v_i}}{{g}} = \\frac{{2({v0:.1f})}}{{9.8}} = {t_total:.2f}\\text{{ s}}$."
        return add_q("easy", "Time of Flight", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_easy_max_height(r: random.Random) -> bool:
        v0 = round(r.uniform(9.0, 42.0), 1)
        obj = r.choice(PROJECTILES)
        h_max = (v0 ** 2) / (2.0 * G_ACC)
        ans, wrongs = phys_numeric_distractors(
            h_max, unit=r"\text{ m}", decimals=2,
            custom_vals=[(v0 ** 2) / G_ACC, v0 / (2.0 * G_ACC), v0 / G_ACC, v0 * G_ACC],
        )
        q = (
            f"A {obj} is launched vertically upwards from the ground at ${v0:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. "
            f"Calculate the maximum height reached above the ground."
        )
        exp = f"$v_f^2 = v_i^2 - 2gh \\implies h = \\frac{{{v0:.1f}^2}}{{2(9.8)}} = {h_max:.2f}\\text{{ m}}$."
        return add_q("easy", "Maximum Height", q, ans, wrongs, exp, "Routine Procedures")

    def b_easy_vel_after_t(r: random.Random) -> bool:
        v0 = round(r.uniform(14.0, 36.0), 1)
        t_max = v0 / G_ACC
        after_apex = r.random() < 0.5
        if after_apex:
            t = round(r.uniform(t_max + 0.3, min(2.0 * t_max - 0.2, t_max + 2.2)), 2)
            vf = v0 - G_ACC * t
            dir_str = "downwards"
            speed = abs(vf)
            wrong_dir_same = v0 + G_ACC * t
        else:
            t = round(r.uniform(0.4, max(0.6, t_max - 0.3)), 2)
            vf = v0 - G_ACC * t
            dir_str = "upwards"
            speed = abs(vf)
            wrong_dir_same = v0 + G_ACC * t
        ans, wrongs = phys_numeric_distractors(
            speed, unit=r"\text{ m}\cdot\text{s}^{-1}", decimals=2,
            direction=dir_str,
            custom_vals=[wrong_dir_same, G_ACC * t, abs(v0 - 10.0 * t)],
        )
        opp_dir = "upwards" if dir_str == "downwards" else "downwards"
        wrongs = [f"${speed:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ {opp_dir}"] + wrongs[:6]
        q = (
            f"A {r.choice(PROJECTILES)} is thrown vertically upwards with an initial velocity of ${v0:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. "
            f"Determine its velocity after ${t:.2f}\\text{{ s}}$."
        )
        exp = (
            f"Taking upwards as positive: $v_f = v_i + a\\Delta t = {v0:.1f} - 9.8({t:.2f}) = {vf:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, "
            f"which is ${speed:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ {dir_str}."
        )
        return add_q("easy", "Velocity After Time t", q, ans, wrongs, exp, "Routine Procedures")

    # ---------------- MEDIUM ----------------
    def b_med_up_from_cliff(r: random.Random) -> bool:
        H = round(r.uniform(15.0, 75.0), 1)
        v0 = round(r.uniform(6.0, 26.0), 1)
        choice = r.choice(["max_h", "impact_v", "height_t"])
        if choice == "max_h":
            h_above_cliff = (v0 ** 2) / (2.0 * G_ACC)
            total_h = H + h_above_cliff
            ans, wrongs = phys_numeric_distractors(
                total_h, unit=r"\text{ m}", decimals=2,
                custom_vals=[h_above_cliff, H - h_above_cliff, H + (v0 ** 2) / G_ACC, H + v0],
            )
            q = (
                f"A {r.choice(PROJECTILES)} is thrown vertically upwards at ${v0:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ "
                f"from the edge of a cliff ${H:.1f}\\text{{ m}}$ high. Calculate its maximum height above the ground at the base of the cliff."
            )
            exp = f"$h_{{\\max}} = H + \\frac{{v_i^2}}{{2g}} = {H:.1f} + {h_above_cliff:.2f} = {total_h:.2f}\\text{{ m}}$."
        elif choice == "impact_v":
            v_imp = math.sqrt(v0 ** 2 + 2.0 * G_ACC * H)
            ans, wrongs = phys_numeric_distractors(
                v_imp, unit=r"\text{ m}\cdot\text{s}^{-1}", decimals=2,
                custom_vals=[math.sqrt(2.0 * G_ACC * H), math.sqrt(max(1.0, abs(v0 ** 2 - 2.0 * G_ACC * H))), v0 + math.sqrt(2.0 * G_ACC * H), v0],
            )
            q = (
                f"A {r.choice(PROJECTILES)} is projected vertically upwards at ${v0:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ "
                f"from the top of a building ${H:.1f}\\text{{ m}}$ high. Calculate the speed at which it hits the ground below."
            )
            exp = f"$v_f^2 = v_i^2 + 2gH = {v0:.1f}^2 + 2(9.8)({H:.1f}) \\implies v_f = {v_imp:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$."
        else:
            t_hit = (v0 + math.sqrt(v0 ** 2 + 2.0 * G_ACC * H)) / G_ACC
            t = round(r.uniform(0.5, max(0.8, t_hit - 0.4)), 2)
            y_above_ground = H + v0 * t - 0.5 * G_ACC * (t ** 2)
            if y_above_ground <= 0.5:
                return False
            ans, wrongs = phys_numeric_distractors(
                y_above_ground, unit=r"\text{ m}", decimals=2,
                custom_vals=[v0 * t - 0.5 * G_ACC * (t ** 2), H - v0 * t + 0.5 * G_ACC * (t ** 2), H + v0 * t + 0.5 * G_ACC * (t ** 2)],
            )
            q = (
                f"A {r.choice(PROJECTILES)} is thrown vertically upwards at ${v0:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ from a roof ${H:.1f}\\text{{ m}}$ above the ground. "
                f"Calculate its height above the ground ${t:.2f}\\text{{ s}}$ after release."
            )
            exp = f"$y = H + v_i t - \\frac{{1}}{{2}}gt^2 = {H:.1f} + ({v0:.1f})({t:.2f}) - 4.9({t:.2f})^2 = {y_above_ground:.2f}\\text{{ m}}$."
        return add_q("medium", "Projection from Elevated Point", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_down_from_height(r: random.Random) -> bool:
        H = round(r.uniform(18.0, 85.0), 1)
        v0 = round(r.uniform(4.0, 20.0), 1)
        v_imp = math.sqrt(v0 ** 2 + 2.0 * G_ACC * H)
        t_hit = (v_imp - v0) / G_ACC
        if r.random() < 0.5:
            ans, wrongs = phys_numeric_distractors(
                v_imp, unit=r"\text{ m}\cdot\text{s}^{-1}", decimals=2,
                custom_vals=[math.sqrt(2.0 * G_ACC * H), v0 + math.sqrt(2.0 * G_ACC * H), math.sqrt(max(1.0, 2.0 * G_ACC * H - v0 ** 2))],
            )
            q = (
                f"A {r.choice(PROJECTILES)} is thrown vertically downwards at ${v0:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ "
                f"from a bridge ${H:.1f}\\text{{ m}}$ above a river. Calculate its speed just as it strikes the water."
            )
            exp = f"$v_f^2 = v_i^2 + 2g\\Delta y = ({v0:.1f})^2 + 2(9.8)({H:.1f}) \\implies v_f = {v_imp:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$."
        else:
            ans, wrongs = phys_numeric_distractors(
                t_hit, unit=r"\text{ s}", decimals=2,
                custom_vals=[math.sqrt(2.0 * H / G_ACC), (v_imp + v0) / G_ACC, H / v0, v0 / G_ACC],
            )
            q = (
                f"A {r.choice(PROJECTILES)} is thrown vertically downwards at ${v0:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ "
                f"from a tower ${H:.1f}\\text{{ m}}$ high. Calculate the time taken to reach the ground."
            )
            exp = (
                f"Impact speed $v_f = \\sqrt{{{v0:.1f}^2 + 2(9.8)({H:.1f})}} = {v_imp:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$; "
                f"$t = \\frac{{v_f - v_i}}{{g}} = {t_hit:.2f}\\text{{ s}}$."
            )
        return add_q("medium", "Downward Projection", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_vt_graph(r: random.Random) -> bool:
        t_top = round(r.uniform(1.2, 4.2), 1)
        v0 = round(t_top * G_ACC, 2)
        h_max = 0.5 * v0 * t_top
        t_tot = 2.0 * t_top
        diag = {
            "type": "kinematics_graph",
            "config": {"v0": f"{v0:.2f}", "t_top": f"{t_top:.1f}", "show_time_values": True, "show_accel_value": False},
        }
        if r.random() < 0.6:
            ans, wrongs = phys_numeric_distractors(
                h_max, unit=r"\text{ m}", decimals=2,
                custom_vals=[v0 * t_top, v0 * t_tot, h_max * 2.0, G_ACC * t_top],
            )
            q = (
                f"The velocity-time graph shows the motion of a ball thrown vertically upwards from the ground with initial velocity $+{v0:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ "
                f"and reaching $v = 0$ at $t = {t_top:.1f}\\text{{ s}}$. Using the area under the graph, calculate the maximum height reached."
            )
            exp = f"Displacement up to apex is the area of the upper triangle: $\\Delta y = \\frac{{1}}{{2}} b h = \\frac{{1}}{{2}}({t_top:.1f})({v0:.2f}) = {h_max:.2f}\\text{{ m}}$."
        else:
            disp = 0.0
            ans = r"$0\text{ m}$"
            wrongs = [
                f"${h_max:.2f}\\text{{ m}}$",
                f"${2*h_max:.2f}\\text{{ m}}$",
                f"${v0*t_tot:.2f}\\text{{ m}}$",
                f"${h_max/2:.2f}\\text{{ m}}$",
                f"$-{h_max:.2f}\\text{{ m}}$",
            ]
            q = (
                f"From the velocity-time graph of a ball thrown vertically upwards at $+{v0:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ "
                f"and returning at $t = {t_tot:.1f}\\text{{ s}}$ with velocity $-{v0:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, "
                f"what is the net displacement of the ball over the full ${t_tot:.1f}\\text{{ s}}$?"
            )
            exp = "The positive upper triangle area (upwards) equals the negative lower triangle area (downwards), so total displacement is $0\\text{ m}$."
        return add_q("medium", "Velocity-Time Graphs", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_balloon(r: random.Random) -> bool:
        H = round(r.uniform(30.0, 120.0), 1)
        v_bal = round(r.uniform(3.0, 14.0), 1)
        rising = r.random() < 0.65
        if rising:
            v_imp = math.sqrt(v_bal ** 2 + 2.0 * G_ACC * H)
            h_peak = H + (v_bal ** 2) / (2.0 * G_ACC)
            if r.random() < 0.55:
                ans, wrongs = phys_numeric_distractors(
                    v_imp, unit=r"\text{ m}\cdot\text{s}^{-1}", decimals=2,
                    custom_vals=[math.sqrt(2.0 * G_ACC * H), v_bal + math.sqrt(2.0 * G_ACC * H), math.sqrt(max(1.0, 2.0 * G_ACC * H - v_bal ** 2))],
                )
                q = (
                    f"A hot-air balloon is ascending vertically at a constant speed of ${v_bal:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. "
                    f"A sandbag is dropped from the balloon when it is ${H:.1f}\\text{{ m}}$ above the ground. "
                    f"Calculate the speed at which the sandbag hits the ground."
                )
                exp = f"At release, the sandbag has $v_i = +{v_bal:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ upwards. $v_f^2 = ({v_bal:.1f})^2 + 2(9.8)({H:.1f}) \\implies v_f = {v_imp:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$."
            else:
                ans, wrongs = phys_numeric_distractors(
                    h_peak, unit=r"\text{ m}", decimals=2,
                    custom_vals=[H, H - (v_bal ** 2) / (2.0 * G_ACC), (v_bal ** 2) / (2.0 * G_ACC), H + (v_bal ** 2) / G_ACC],
                )
                q = (
                    f"A hot-air balloon rises vertically at ${v_bal:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. "
                    f"At height ${H:.1f}\\text{{ m}}$ above the ground, a camera is accidentally dropped over the side. "
                    f"Calculate the maximum height above the ground reached by the camera."
                )
                exp = f"The camera initially rises with $v_i = {v_bal:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$: $h_{{\\max}} = {H:.1f} + \\frac{{{v_bal:.1f}^2}}{{2(9.8)}} = {h_peak:.2f}\\text{{ m}}$."
        else:
            v_imp = math.sqrt(v_bal ** 2 + 2.0 * G_ACC * H)
            ans, wrongs = phys_numeric_distractors(
                v_imp, unit=r"\text{ m}\cdot\text{s}^{-1}", decimals=2,
                custom_vals=[math.sqrt(2.0 * G_ACC * H), math.sqrt(max(1.0, 2.0 * G_ACC * H - v_bal ** 2)), v_imp - v_bal],
            )
            q = (
                f"A hot-air balloon is descending vertically at a constant speed of ${v_bal:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. "
                f"A packet is dropped when the balloon is ${H:.1f}\\text{{ m}}$ above the ground. Calculate the packet's impact speed."
            )
            exp = f"At release, $v_i = -{v_bal:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ downwards: $v_f = \\sqrt{{{v_bal:.1f}^2 + 2(9.8)({H:.1f})}} = {v_imp:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$."
        return add_q("medium", "Release from Moving Balloon", q, ans, wrongs, exp, "Higher-Order Reasoning")

    # ---------------- HARD ----------------
    def b_hard_cliff_time(r: random.Random) -> bool:
        H = round(r.uniform(18.0, 80.0), 1)
        v0 = round(r.uniform(8.0, 28.0), 1)
        v_imp = math.sqrt(v0 ** 2 + 2.0 * G_ACC * H)
        t_tot = (v0 + v_imp) / G_ACC
        ans, wrongs = phys_numeric_distractors(
            t_tot, unit=r"\text{ s}", decimals=2,
            custom_vals=[(v_imp - v0) / G_ACC, math.sqrt(2.0 * H / G_ACC), 2.0 * v0 / G_ACC, v_imp / G_ACC],
        )
        q = (
            f"A {r.choice(PROJECTILES)} is thrown vertically upwards at ${v0:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ from the top of a building ${H:.1f}\\text{{ m}}$ high "
            f"and falls past the building to the ground below. Calculate the total time taken from launch until it hits the ground."
        )
        exp = (
            f"Using $\\Delta y = -H$: $-{H:.1f} = {v0:.1f}t - 4.9t^2 \\implies v_f = {v_imp:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ downwards, "
            f"so $t = \\frac{{{v0:.1f} + {v_imp:.2f}}}{{9.8}} = {t_tot:.2f}\\text{{ s}}$."
        )
        return add_q("hard", "Full Flight Time from Cliff", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_two_balls(r: random.Random) -> bool:
        H = round(r.uniform(25.0, 90.0), 1)
        min_vb = math.sqrt(0.5 * G_ACC * H) + 3.0
        v_b = round(r.uniform(min_vb, min_vb + 18.0), 1)
        t_meet = H / v_b
        y_meet = H - 0.5 * G_ACC * (t_meet ** 2)
        if y_meet <= 1.0:
            return False
        if r.random() < 0.5:
            ans, wrongs = phys_numeric_distractors(
                y_meet, unit=r"\text{ m}", decimals=2,
                custom_vals=[0.5 * H, 0.5 * G_ACC * (t_meet ** 2), H - y_meet + 2.0, v_b * t_meet],
            )
            q = (
                f"Ball A is dropped from rest from a height of ${H:.1f}\\text{{ m}}$. At the exact same instant, "
                f"Ball B is thrown vertically upwards from the ground directly below at ${v_b:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. "
                f"At what height above the ground do the two balls pass each other?"
            )
            exp = (
                f"$y_A = H - \\frac{{1}}{{2}}gt^2$ and $y_B = v_B t - \\frac{{1}}{{2}}gt^2$. Setting $y_A = y_B$ gives "
                f"$t = \\frac{{H}}{{v_B}} = \\frac{{{H:.1f}}}{{{v_b:.1f}}} = {t_meet:.3f}\\text{{ s}}$, so $y = {y_meet:.2f}\\text{{ m}}$."
            )
        else:
            ans, wrongs = phys_numeric_distractors(
                t_meet, unit=r"\text{ s}", decimals=2,
                custom_vals=[H / (2.0 * v_b), math.sqrt(2.0 * H / G_ACC), v_b / G_ACC, 2.0 * H / v_b],
            )
            q = (
                f"Ball A is dropped from rest from a height of ${H:.1f}\\text{{ m}}$ while Ball B is simultaneously launched vertically upwards from the ground at ${v_b:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. "
                f"Calculate the time elapsed before they pass each other."
            )
            exp = f"$t = \\frac{{H}}{{v_B}} = \\frac{{{H:.1f}}}{{{v_b:.1f}}} = {t_meet:.2f}\\text{{ s}}$."
        return add_q("hard", "Two-Projectile Meeting Point", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_bounce(r: random.Random) -> bool:
        h1 = round(r.uniform(3.5, 16.0), 1)
        h2 = round(r.uniform(1.4, h1 - 0.8), 1)
        dt = round(r.uniform(0.03, 0.14), 2)
        v_down = math.sqrt(2.0 * G_ACC * h1)
        v_up = math.sqrt(2.0 * G_ACC * h2)
        dv = v_up + v_down
        a_avg = dv / dt
        ans, wrongs = phys_numeric_distractors(
            a_avg, unit=r"\text{ m}\cdot\text{s}^{-2}", decimals=1,
            custom_vals=[abs(v_up - v_down) / dt, v_down / dt, v_up / dt, G_ACC],
        )
        q = (
            f"A {r.choice(PROJECTILES)} is dropped from a height of ${h1:.1f}\\text{{ m}}$ onto a concrete floor and rebounds vertically to a maximum height of ${h2:.1f}\\text{{ m}}$. "
            f"If it remains in contact with the floor for ${dt:.2f}\\text{{ s}}$, calculate the magnitude of its average acceleration during contact with the floor."
        )
        exp = (
            f"Before impact: $v_1 = \\sqrt{{2(9.8)({h1:.1f})}} = {v_down:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ down; "
            f"rebound: $v_2 = \\sqrt{{2(9.8)({h2:.1f})}} = {v_up:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ up. "
            f"$a_{{\\text{{ave}}}} = \\frac{{{v_up:.2f} - (-{v_down:.2f})}}{{{dt:.2f}}} = {a_avg:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$."
        )
        return add_q("hard", "Bouncing Ball Acceleration", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_window(r: random.Random) -> bool:
        h_above = round(r.uniform(1.5, 12.0), 1)
        v_top = math.sqrt(2.0 * G_ACC * h_above)
        dt = round(r.uniform(0.20, 0.55), 2)
        win_len = round(v_top * dt + 0.5 * G_ACC * (dt ** 2), 2)
        v_top_recalc = (win_len - 0.5 * G_ACC * (dt ** 2)) / dt
        h_calc = (v_top_recalc ** 2) / (2.0 * G_ACC)
        ans, wrongs = phys_numeric_distractors(
            h_calc, unit=r"\text{ m}", decimals=2,
            custom_vals=[((win_len / dt) ** 2) / (2.0 * G_ACC), v_top_recalc, ((win_len + 0.5 * G_ACC * (dt ** 2)) / dt) ** 2 / (2.0 * G_ACC)],
        )
        obj = r.choice(PROJECTILES)
        q = (
            f"A {obj} falls from rest past a vertical window of height ${win_len:.2f}\\text{{ m}}$ in ${dt:.2f}\\text{{ s}}$. "
            f"Calculate the vertical distance above the top of the window from which the {obj} was dropped."
        )
        exp = (
            f"$L = v_{{\\text{{top}}}}\\Delta t + \\frac{{1}}{{2}}g(\\Delta t)^2 \\implies v_{{\\text{{top}}}} = {v_top_recalc:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. "
            f"Then $h = \\frac{{v_{{\\text{{top}}}}^2}}{{2g}} = {h_calc:.2f}\\text{{ m}}$."
        )
        return add_q("hard", "Multi-Stage Free Fall", q, ans, wrongs, exp, "Higher-Order Reasoning")

    builders = {
        "easy": [b_easy_drop, b_easy_up_time, b_easy_max_height, b_easy_vel_after_t],
        "medium": [b_med_up_from_cliff, b_med_down_from_height, b_med_vt_graph, b_med_balloon],
        "hard": [b_hard_cliff_time, b_hard_two_balls, b_hard_bounce, b_hard_window],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../paper1_vertical_projectile.json"))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
