"""CAPS Grade 12 Technical Mathematics — Paper 2: Circles, Angular Velocity, Arcs/Sectors & Euclidean Theorems."""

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

from _techmath_common import (  # noqa: E402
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
        questions, seen_texts, counts, targets, "Circles & Angular Velocity", "Paper 2"
    )

    # ---------------- EASY ----------------
    def b_easy_deg_rad(r: random.Random) -> bool:
        if r.random() < 0.5:
            deg = r.randint(15, 345)
            rad = round(math.radians(deg), 3)
            corr, wrongs = numeric_distractors(
                rad,
                decimals=3,
                unit="rad",
                custom_vals=[round(deg / math.pi, 3), round(rad * 2, 3), round(rad / 2, 3), round(deg / 180.0, 3)],
                allow_negative=False,
            )
            return add_q(
                "easy",
                "Radians & Degrees",
                f"Convert ${deg}^\\circ$ to radians (correct to 3 decimal places).",
                corr,
                wrongs,
                f"Multiply by $\\pi / 180^\\circ$: ${deg} \\times \\pi / 180 = {fmt_num(rad, 3)}\\text{{ rad}}$.",
                "Knowledge",
            )
        rad = round(r.uniform(0.35, 5.80), 2)
        deg = round(math.degrees(rad), 1)
        corr, wrongs = numeric_distractors(
            deg,
            decimals=1,
            unit="°",
            custom_vals=[round(rad * 180.0, 1), round(rad * math.pi, 1), round(deg / 2, 1), round(deg + 15.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Radians & Degrees",
            f"Convert ${fmt_num(rad, 2)}$ radians to degrees (correct to 1 decimal place).",
            corr,
            wrongs,
            f"Multiply by $180^\\circ / \\pi$: ${fmt_num(rad, 2)} \\times 180 / \\pi = {corr}$.",
            "Knowledge",
        )

    def b_easy_arc_length(r: random.Random) -> bool:
        rad = round(r.uniform(0.4, 3.8), 2)
        radius = r.randint(4, 35)
        s = round(radius * rad, 2)
        corr, wrongs = numeric_distractors(
            s,
            decimals=2,
            unit="cm",
            custom_vals=[round(0.5 * radius * radius * rad, 2), round(radius / rad, 2), round(s * 2, 2), round(s + radius, 2)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Arc Length & Sector Area",
            f"Calculate the arc length $s$ of a sector with radius $r = {radius}$ cm and central angle $\\theta = {fmt_num(rad, 2)}$ rad.",
            corr,
            wrongs,
            f"$s = r\\theta = {radius} \\times {fmt_num(rad, 2)} = {corr}$.",
            "Routine Procedures",
        )

    def b_easy_sector_area(r: random.Random) -> bool:
        rad = round(r.uniform(0.4, 3.2), 2)
        radius = r.randint(4, 28)
        area = round(0.5 * radius * radius * rad, 2)
        corr, wrongs = numeric_distractors(
            area,
            decimals=2,
            unit="cm²",
            custom_vals=[round(radius * radius * rad, 2), round(radius * rad, 2), round(0.5 * radius * rad, 2), round(area + 10.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Arc Length & Sector Area",
            f"Calculate the area of a circular sector with radius $r = {radius}$ cm and central angle $\\theta = {fmt_num(rad, 2)}$ radians.",
            corr,
            wrongs,
            f"$A = \\frac{{1}}{{2}}r^2\\theta = 0.5 \\times {radius}^2 \\times {fmt_num(rad, 2)} = {corr}$.",
            "Routine Procedures",
        )

    def b_easy_angular_vel(r: random.Random) -> bool:
        rpm = r.randint(120, 3600)
        omega = round(2 * math.pi * (rpm / 60.0), 2)
        corr, wrongs = numeric_distractors(
            omega,
            decimals=2,
            unit="rad/s",
            custom_vals=[round(2 * math.pi * rpm, 2), round(rpm / 60.0, 2), round(omega / 2.0, 2), round(math.pi * (rpm / 60.0), 2)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Angular Velocity",
            f"A lathe spindle rotates at ${rpm}$ revolutions per minute (rpm). Calculate its angular velocity $\\omega$ in rad/s (to 2 d.p.).",
            corr,
            wrongs,
            f"Frequency $n = {rpm}/60 = {fmt_num(rpm/60.0, 2)}$ r/s. $\\omega = 2\\pi n = {corr}$.",
            "Routine Procedures",
        )

    def b_easy_circle_theorem(r: random.Random) -> bool:
        kind = r.choice(["angle_at_centre", "cyclic_quad", "semicircle", "tangent_chord"])
        if kind == "angle_at_centre":
            circ_ang = r.randint(24, 82)
            ans = float(2 * circ_ang)
            q_txt = f"In circle $O$, angle at the circumference subtended by minor arc $AB$ is ${circ_ang}^\\circ$. Calculate the angle $\\hat{{O}}$ subtended at the centre."
            exp = f"Angle at centre $= 2 \\times$ angle at circumference $= 2 \\times {circ_ang}^\\circ = {int(ans)}^\\circ$."
            c_vals = [circ_ang, 180 - circ_ang, 90 - circ_ang, ans + 10]
        elif kind == "cyclic_quad":
            ang_a = r.randint(52, 138)
            ans = float(180 - ang_a)
            q_txt = f"$ABCD$ is a cyclic quadrilateral with $\\hat{{A}} = {ang_a}^\\circ$. Calculate the size of the opposite interior angle $\\hat{{C}}$."
            exp = f"Opposite angles of a cyclic quadrilateral are supplementary: $180^\\circ - {ang_a}^\\circ = {int(ans)}^\\circ$."
            c_vals = [ang_a, 90 - abs(90 - ang_a), 360 - ang_a, ans + 15]
        elif kind == "semicircle":
            ang_p = r.randint(18, 72)
            ans = float(90 - ang_p)
            q_txt = f"$AB$ is a diameter of a circle and $C$ lies on the circumference such that $\\hat{{A}} = {ang_p}^\\circ$. Calculate $\\hat{{B}}$."
            exp = f"Angle in a semicircle $\\hat{{C}} = 90^\\circ$, so $\\hat{{B}} = 90^\\circ - {ang_p}^\\circ = {int(ans)}^\\circ$."
            c_vals = [180 - ang_p, ang_p, 90.0, ans + 12]
        else:
            tan_ang = r.randint(25, 78)
            ans = float(tan_ang)
            q_txt = f"Line $PQ$ is a tangent to the circle at $A$, and chord $AB$ makes an angle $\\angle PAB = {tan_ang}^\\circ$. Find the angle subtended by chord $AB$ in the alternate segment."
            exp = f"By the tan-chord theorem, the angle in the alternate segment equals $\\angle PAB = {tan_ang}^\\circ$."
            c_vals = [90 - tan_ang, 180 - tan_ang, tan_ang * 2, tan_ang + 10]

        corr, wrongs = numeric_distractors(ans, decimals=0, unit="°", custom_vals=c_vals, allow_negative=False)
        diag = {
            "type": "euclidean_circle_geometry",
            "config": {
                "theorem": kind,
                "title": "Circle Geometry Theorem Diagram",
            },
        }
        return add_q("easy", "Circle Geometry Theorems", q_txt, corr, wrongs, exp, "Knowledge", diagram=diag)

    # ---------------- MEDIUM ----------------
    def b_med_linear_velocity(r: random.Random) -> bool:
        diam_cm = r.randint(12, 80)
        rpm = r.randint(180, 2400)
        n = rpm / 60.0
        v = round(math.pi * (diam_cm / 100.0) * n, 2)
        corr, wrongs = numeric_distractors(
            v,
            decimals=2,
            unit="m/s",
            custom_vals=[round(math.pi * diam_cm * n, 2), round(2 * math.pi * (diam_cm / 100.0) * n, 2), round(v * 60, 2), round(v / 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Circumferential Velocity",
            f"A grinding wheel of diameter ${diam_cm}$ cm rotates at ${rpm}$ rpm. Calculate the peripheral (linear) velocity $v$ on its rim in m/s (to 2 d.p.).",
            corr,
            wrongs,
            f"$D = {diam_cm/100:.2f}$ m, $n = {rpm}/60 = {fmt_num(n, 2)}$ r/s. $v = \\pi D n = {fmt_num(v, 2)}\\text{{ m/s}}$.",
            "Routine Procedures",
        )

    def b_med_pulley_ratio(r: random.Random) -> bool:
        d1 = r.randint(10, 45)
        n1 = r.randint(400, 1800)
        d2 = r.randint(12, 60)
        if d1 == d2:
            d2 += 5
        n2 = round((n1 * d1) / d2, 1)
        corr, wrongs = numeric_distractors(
            n2,
            decimals=1,
            unit="rpm",
            custom_vals=[round((n1 * d2) / d1, 1), round(n1 * (d1 + d2) / d2, 1), round(n2 * 2, 1), round(n2 / 2, 1)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Pulley & Belt Drives",
            f"A motor pulley of diameter ${d1}$ cm rotating at ${n1}$ rpm drives a machine pulley of diameter ${d2}$ cm via a non-slipping belt. Calculate the rotational speed of the driven pulley in rpm.",
            corr,
            wrongs,
            f"Since belt speed is equal: $N_1 D_1 = N_2 D_2 \\implies N_2 = \\frac{{{n1} \\times {d1}}}{{{d2}}} = {corr}$.",
            "Routine Procedures",
        )

    def b_med_sector_angle_from_deg(r: random.Random) -> bool:
        deg = r.randint(35, 165)
        radius = r.randint(6, 30)
        rad = math.radians(deg)
        area = round(0.5 * radius * radius * rad, 2)
        corr, wrongs = numeric_distractors(
            area,
            decimals=2,
            unit="cm²",
            custom_vals=[round(0.5 * radius * radius * deg, 2), round(radius * rad, 2), round(radius * radius * rad, 2), round(area * 2, 2)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Arc Length & Sector Area",
            f"A circular sector has radius ${radius}$ cm and central angle ${deg}^\\circ$. Calculate its area in $\\text{{cm}}^2$ (to 2 d.p.).",
            corr,
            wrongs,
            f"Convert ${deg}^\\circ = {fmt_num(rad, 4)}$ rad. $A = \\frac{{1}}{{2}}r^2\\theta = {corr}$.",
            "Routine Procedures",
        )

    def b_med_segment_height(r: random.Random) -> bool:
        # Chord length x and circle diameter D -> 4h^2 - 4Dh + x^2 = 0 (minor segment h < D/2)
        diam = r.randint(14, 50)
        chord = r.randint(6, diam - 2)
        # h = (4D - sqrt(16D^2 - 16x^2)) / 8 = (D - sqrt(D^2 - x^2)) / 2
        h = round((diam - math.sqrt(diam * diam - chord * chord)) / 2.0, 2)
        h_major = round((diam + math.sqrt(diam * diam - chord * chord)) / 2.0, 2)
        corr, wrongs = numeric_distractors(
            h,
            decimals=2,
            unit="cm",
            custom_vals=[h_major, round(chord / 2.0, 2), round(h * 2, 2), round(math.sqrt(diam * diam - chord * chord), 2)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Chord & Segment Height",
            f"A circular pipe of diameter $D = {diam}$ cm has a horizontal water surface forming a chord of length $x = {chord}$ cm. Calculate the minor segment height $h$ (to 2 d.p.).",
            corr,
            wrongs,
            f"Using $4h^2 - 4Dh + x^2 = 0$, $h = \\frac{{D - \\sqrt{{D^2 - x^2}}}}{{2}} = {corr}$.",
            "Complex Procedures",
        )

    def b_med_chord_perp_theorem(r: random.Random) -> bool:
        half_c = r.randint(4, 15)
        dist = r.randint(3, 14)
        rad = round(math.hypot(half_c, dist), 2)
        chord = 2 * half_c
        corr, wrongs = numeric_distractors(
            rad,
            decimals=2,
            unit="cm",
            custom_vals=[round(math.hypot(chord, dist), 2), round(half_c + dist, 2), round(rad * 2, 2), round(abs(half_c - dist) + 2, 2)],
            allow_negative=False,
        )
        diag = {
            "type": "euclidean_circle_geometry",
            "config": {
                "theorem": "chord_perp",
                "title": f"Chord AB = {chord} cm, OM = {dist} cm",
            },
        }
        return add_q(
            "medium",
            "Circle Geometry Theorems",
            f"A chord $AB$ of length ${chord}$ cm is at a perpendicular distance of ${dist}$ cm from the centre $O$ of a circle. Calculate the radius of the circle (to 2 d.p.).",
            corr,
            wrongs,
            f"A perpendicular from the centre bisects the chord, so $AM = {half_c}$ cm. By Pythagoras, $r = \\sqrt{{{half_c}^2 + {dist}^2}} = {corr}$.",
            "Routine Procedures",
            diagram=diag,
        )

    # ---------------- HARD ----------------
    def b_hard_diameter_from_chord_height(r: random.Random) -> bool:
        # From 4h^2 - 4Dh + x^2 = 0 -> D = h + x^2 / (4h)
        h = r.randint(3, 12)
        half_x = r.randint(h + 2, h + 16)
        x = 2 * half_x
        diam = round(h + (x * x) / (4.0 * h), 2)
        corr, wrongs = numeric_distractors(
            diam,
            decimals=2,
            unit="mm",
            custom_vals=[round((x * x) / (4.0 * h), 2), round(diam / 2.0, 2), round(2 * h + x, 2), round(diam + h, 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Chord & Segment Height",
            f"An arched doorway segment has chord width $x = {x}$ mm and segment height $h = {h}$ mm. Calculate the diameter $D$ of the circular arch (to 2 d.p.).",
            corr,
            wrongs,
            f"Rearranging $4h^2 - 4Dh + x^2 = 0$ gives $D = h + \\dfrac{{x^2}}{{4h}} = {h} + \\dfrac{{{x*x}}}{{{4*h}}} = {corr}$.",
            "Complex Procedures",
        )

    def b_hard_linear_to_rpm(r: random.Random) -> bool:
        v = round(r.uniform(8.0, 45.0), 1)
        radius_mm = r.randint(80, 320)
        rad_m = radius_mm / 1000.0
        n_rps = v / (2.0 * math.pi * rad_m)
        rpm = round(n_rps * 60.0, 1)
        corr, wrongs = numeric_distractors(
            rpm,
            decimals=1,
            unit="rpm",
            custom_vals=[round(n_rps, 1), round(rpm * 2, 1), round(rpm / 2, 1), round((v / (math.pi * rad_m)) * 60.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Angular & Linear Velocity",
            f"A circular saw blade of radius ${radius_mm}$ mm must have a tooth cutting speed of ${fmt_num(v, 1)}$ m/s. Calculate the required rotational speed in rpm (to 1 d.p.).",
            corr,
            wrongs,
            f"$r = {rad_m:.3f}$ m. $n = \\dfrac{{v}}{{2\\pi r}} = {fmt_num(n_rps, 2)}$ r/s, so $\\text{{rpm}} = 60n = {fmt_num(rpm, 1)}\\text{{ rpm}}$.",
            "Problem Solving",
        )

    def b_hard_sector_radius_from_arc_area(r: random.Random) -> bool:
        # Given arc s and sector area A -> A = 1/2 r s -> r = 2A / s, theta = s / r
        rad_val = round(r.uniform(0.6, 2.8), 2)
        radius = r.randint(6, 24)
        s = round(radius * rad_val, 2)
        area = round(0.5 * radius * s, 2)
        theta_back = round(s / ((2.0 * area) / s), 2)
        if r.random() < 0.5:
            corr, wrongs = numeric_distractors(
                float(radius),
                decimals=1,
                unit="cm",
                custom_vals=[round(area / s, 1), round(s / area, 1), round(radius * 2.0, 1), round(radius + 3.0, 1)],
                allow_negative=False,
            )
            return add_q(
                "hard",
                "Arc Length & Sector Area",
                f"A sector has arc length $s = {fmt_num(s, 2)}$ cm and area $A = {fmt_num(area, 2)}\\text{{ cm}}^2$. Calculate the radius $r$ of the circle (to 1 d.p.).",
                corr,
                wrongs,
                f"Since $A = \\frac{{1}}{{2}}r^2\\theta = \\frac{{1}}{{2}}rs$, $r = \\dfrac{{2A}}{{s}} = {corr}$.",
                "Complex Procedures",
            )
        corr, wrongs = numeric_distractors(
            theta_back,
            decimals=2,
            unit="rad",
            custom_vals=[round(theta_back / 2.0, 2), round(theta_back * 2.0, 2), round(math.degrees(theta_back), 1), round(theta_back + 0.5, 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Arc Length & Sector Area",
            f"A sector has arc length $s = {fmt_num(s, 2)}$ cm and area $A = {fmt_num(area, 2)}\\text{{ cm}}^2$. Determine the central angle $\\theta$ in radians (to 2 d.p.).",
            corr,
            wrongs,
            f"Find $r = \\frac{{2A}}{{s}} = {fmt_num((2*area)/s, 2)}$ cm, then $\\theta = \\frac{{s}}{{r}} = {corr}$.",
            "Problem Solving",
        )

    def b_hard_cyclic_tangent_combo(r: random.Random) -> bool:
        a_tan = r.randint(24, 62)
        b_tri = r.randint(28, 72)
        if a_tan + b_tri >= 165:
            b_tri = 155 - a_tan
        opp_ang = 180 - (a_tan + b_tri)
        ans = float(180 - opp_ang)
        corr, wrongs = numeric_distractors(
            ans,
            decimals=0,
            unit="°",
            custom_vals=[float(opp_ang), float(a_tan + b_tri), float(a_tan), float(b_tri), ans + 12],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Circle Geometry Theorems",
            f"$ABCD$ is a cyclic quadrilateral. Tangent $TC$ at $C$ forms $\\angle TCD = {a_tan}^\\circ$ with chord $CD$, and $\\angle BCD$ has $\\angle BDC = {b_tri}^\\circ$ inside $\\triangle BCD$. Calculate $\\hat{{A}}$ inside the cyclic quadrilateral.",
            corr,
            wrongs,
            f"By tan-chord theorem, $\\angle CBD = \\angle TCD = {a_tan}^\\circ$. In $\\triangle BCD$, $\\hat{{C}}_{{\\text{{in }}\\triangle}} = 180^\\circ - ({a_tan}^\\circ + {b_tri}^\\circ) = {opp_ang}^\\circ$, wait—opposite angle to $\\angle BCD$: $\\hat{{A}} = 180^\\circ - \\angle BCD = {int(ans)}^\\circ$.",
            "Problem Solving",
        )

    builders = {
        "easy": [
            b_easy_deg_rad,
            b_easy_arc_length,
            b_easy_sector_area,
            b_easy_angular_vel,
            b_easy_circle_theorem,
        ],
        "medium": [
            b_med_linear_velocity,
            b_med_pulley_ratio,
            b_med_sector_angle_from_deg,
            b_med_segment_height,
            b_med_chord_perp_theorem,
        ],
        "hard": [
            b_hard_diameter_from_chord_height,
            b_hard_linear_to_rpm,
            b_hard_sector_radius_from_arc_area,
            b_hard_cyclic_tangent_combo,
        ],
    }

    run_balanced_builders(builders, targets, counts, rng)
    return questions


def main() -> None:
    qs = generate()
    out_file = os.path.join(_HERE, "paper2_tech_circle_angular.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(qs)} Technical Math Circle & Angular questions -> {out_file}")


if __name__ == "__main__":
    main()
