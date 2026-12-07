"""CAPS Grade 12 Technical Mathematics — Paper 2: Analytical Geometry (Lines, Circles at Origin, Ellipses)."""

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
    expr_distractors,
    fmt_frac,
    fmt_num,
    get_target_counts,
    make_adder,
    numeric_distractors,
    run_balanced_builders,
)


def _fmt_pt(x: float, y: float) -> str:
    return f"({fmt_num(x)}; {fmt_num(y)})"


def generate() -> List[Dict[str, Any]]:
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions: List[Dict[str, Any]] = []
    seen_texts: set = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}

    add_q = make_adder(
        questions, seen_texts, counts, targets, "Analytical Geometry", "Paper 2"
    )

    # ---------------- EASY ----------------
    def b_easy_distance(r: random.Random) -> bool:
        x1, y1 = r.randint(-9, 9), r.randint(-9, 9)
        dx = r.choice([i for i in range(-9, 10) if i != 0])
        dy = r.choice([i for i in range(-9, 10) if i != 0])
        x2, y2 = x1 + dx, y1 + dy
        dist = round(math.hypot(dx, dy), 2)
        corr, wrongs = numeric_distractors(
            dist,
            decimals=2,
            custom_vals=[round(abs(dx) + abs(dy), 2), round(dx * dx + dy * dy, 2), round(dist + 2, 2), round(max(0.5, dist - 2), 2)],
            allow_negative=False,
        )
        diag = {
            "type": "analytical_geometry",
            "config": {
                "shape": "segment",
                "p1": f"A({x1}; {y1})",
                "p2": f"B({x2}; {y2})",
                "midpoint": "M",
                "title": "Line Segment AB on Cartesian Plane",
            },
        }
        return add_q(
            "easy",
            "Distance & Midpoint",
            f"Calculate the length of line segment $AB$ connecting $A({x1}; {y1})$ and $B({x2}; {y2})$ (correct to 2 decimal places if needed).",
            corr,
            wrongs,
            f"$AB = \\sqrt{{({x2} - {x1})^2 + ({y2} - {y1})^2}} = \\sqrt{{{dx*dx + dy*dy}}} = {corr}$.",
            "Routine Procedures",
            diagram=diag,
        )

    def b_easy_midpoint(r: random.Random) -> bool:
        x1, y1 = r.randint(-12, 12), r.randint(-12, 12)
        x2, y2 = r.randint(-12, 12), r.randint(-12, 12)
        if (x1, y1) == (x2, y2):
            x2 += 4
        mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        ans = _fmt_pt(mx, my)
        cands = [
            _fmt_pt(my, mx),
            _fmt_pt((x2 - x1) / 2.0, (y2 - y1) / 2.0),
            _fmt_pt(x1 + x2, y1 + y2),
            _fmt_pt(-mx, -my),
            _fmt_pt(mx + 1, my),
            _fmt_pt(mx, my - 1),
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "easy",
            "Distance & Midpoint",
            f"Determine the coordinates of midpoint $M$ of segment $PQ$ where $P({x1}; {y1})$ and $Q({x2}; {y2})$.",
            corr,
            wrongs,
            f"$M = \\left(\\dfrac{{{x1} + {x2}}}{{2}}; \\dfrac{{{y1} + {y2}}}{{2}}\\right) = {corr}$.",
            "Knowledge",
        )

    def b_easy_gradient(r: random.Random) -> bool:
        x1, y1 = r.randint(-10, 10), r.randint(-10, 10)
        dx = r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
        m_num = r.randint(-5, 5)
        x2, y2 = x1 + dx, y1 + m_num * dx
        corr, wrongs = numeric_distractors(
            float(m_num),
            decimals=0,
            custom_vals=[-m_num, m_num + 1, m_num - 1, m_num + 2, dx],
        )
        return add_q(
            "easy",
            "Gradient of a Line",
            f"Find the gradient of the straight line passing through $A({x1}; {y1})$ and $B({x2}; {y2})$.",
            corr,
            wrongs,
            f"$m = \\dfrac{{{y2} - ({y1})}}{{{x2} - ({x1})}} = \\dfrac{{{y2 - y1}}}{{{dx}}} = {corr}$.",
            "Knowledge",
        )

    def b_easy_circle_radius(r: random.Random) -> bool:
        rad = r.randint(2, 65)
        r_sq = rad * rad
        scale = r.choice([1, 1, 2, 3, 4])
        corr, wrongs = numeric_distractors(
            float(rad),
            decimals=0,
            custom_vals=[r_sq, rad * 2, rad + 1, max(1, rad - 1), rad + 3],
            allow_negative=False,
        )
        eq_disp = f"x^2 + y^2 = {r_sq}" if scale == 1 else f"{scale}x^2 + {scale}y^2 = {scale * r_sq}"
        diag = {
            "type": "analytical_geometry",
            "config": {
                "shape": "circle",
                "title": f"Circle: {eq_disp}",
            },
        }
        return add_q(
            "easy",
            "Circle Centered at Origin",
            f"Determine the radius $r$ of the circle defined by ${eq_disp}$.",
            corr,
            wrongs,
            f"Dividing by {scale} gives $x^2 + y^2 = {r_sq}$, so $r = \\sqrt{{{r_sq}}} = {corr}$ units.",
            "Knowledge",
            diagram=diag,
        )

    def b_easy_ellipse_intercepts(r: random.Random) -> bool:
        a = r.randint(2, 26)
        b = r.randint(2, 26)
        if a == b:
            b = a + 2
        a2, b2 = a * a, b * b
        if r.random() < 0.5:
            major = max(a, b) * 2
            corr, wrongs = numeric_distractors(
                float(major),
                decimals=0,
                custom_vals=[max(a, b), min(a, b) * 2, major + 2, max(2, major - 2), a2],
                allow_negative=False,
            )
            return add_q(
                "easy",
                "Ellipse Centered at Origin",
                f"An ellipse has equation $\\dfrac{{x^2}}{{{a2}}} + \\dfrac{{y^2}}{{{b2}}} = 1$. Calculate the total length of its major axis.",
                corr,
                wrongs,
                f"Semi-axes are $a = {a}$ and $b = {b}$, so major axis length $= 2 \\times {max(a, b)} = {corr}$ units.",
                "Routine Procedures",
            )
        # x-intercepts or y-intercepts
        ask_x = r.random() < 0.5
        val = a if ask_x else b
        ans = f"(±{val}; 0)" if ask_x else f"(0; ±{val})"
        other = f"(0; ±{b})" if ask_x else f"(±{a}; 0)"
        cands = [
            other,
            f"(±{val*val}; 0)" if ask_x else f"(0; ±{val*val})",
            f"(±{val + 1}; 0)" if ask_x else f"(0; ±{val + 1})",
            f"({val}; 0)" if ask_x else f"(0; {val})",
            f"(±{max(1, val - 1)}; 0)" if ask_x else f"(0; ±{max(1, val - 1)})",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        axis_name = "x-intercepts" if ask_x else "y-intercepts"
        return add_q(
            "easy",
            "Ellipse Centered at Origin",
            f"Write down the {axis_name} of the ellipse $\\dfrac{{x^2}}{{{a2}}} + \\dfrac{{y^2}}{{{b2}}} = 1$.",
            corr,
            wrongs,
            f"Setting {'y = 0' if ask_x else 'x = 0'} gives {'x^2' if ask_x else 'y^2'} = {val*val}, so the {axis_name} are {corr}.",
            "Knowledge",
        )

    # ---------------- MEDIUM ----------------
    def b_med_inclination(r: random.Random) -> bool:
        x1, y1 = r.randint(-6, 6), r.randint(-6, 6)
        dx = r.choice([i for i in range(1, 8)])
        dy = r.choice([i for i in range(-8, 9) if i != 0])
        x2, y2 = x1 + dx, y1 + dy
        m = dy / dx
        ang = math.degrees(math.atan(m))
        if ang < 0:
            ang += 180.0
        ang_r = round(ang, 1)
        corr, wrongs = numeric_distractors(
            ang_r,
            decimals=1,
            unit="°",
            custom_vals=[
                round(abs(math.degrees(math.atan(m))), 1),
                round(180.0 - ang_r, 1),
                round(90.0 - (ang_r % 90.0), 1),
                round(ang_r + 10.0, 1),
            ],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Angle of Inclination",
            f"Calculate the angle of inclination $\\theta$ (with $0^\\circ \\le \\theta < 180^\\circ$, to 1 d.p.) of the line through $A({x1}; {y1})$ and $B({x2}; {y2})$.",
            corr,
            wrongs,
            f"Gradient $m = {dy}/{dx} = {fmt_num(m, 3)}$. Using $\\tan\\theta = m$ gives $\\theta = {corr}$.",
            "Routine Procedures",
        )

    def b_med_perp_line(r: random.Random) -> bool:
        m_num = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        x0, y0 = r.randint(-5, 5), r.randint(-5, 5)
        # Parallel vs perpendicular
        perp = r.random() < 0.7
        if perp:
            # Make gradient m_ref = 1/k or k/1 so perpendicular slope is integer!
            m_perp = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
            # Given line slope = -1/m_perp
            m_given = f"-1/{m_perp}" if m_perp > 0 else f"1/{abs(m_perp)}"
            if abs(m_perp) == 1:
                m_given = str(-m_perp)
            c = y0 - m_perp * x0
            m_ans = m_perp
            rel_txt = "perpendicular"
        else:
            m_ans = m_num
            m_given = str(m_num)
            c = y0 - m_ans * x0
            rel_txt = "parallel"
        c_part = f" + {c}" if c > 0 else (f" - {abs(c)}" if c < 0 else "")
        mx_part = "x" if m_ans == 1 else ("-x" if m_ans == -1 else f"{m_ans}x")
        ans = f"y = {mx_part}{c_part}"
        cands = [
            f"y = -{mx_part}{c_part}",
            f"y = {m_ans}x + {y0 + abs(x0) + 2}",
            f"y = {-m_ans}x - {abs(c) + 1}",
            f"y = {m_ans + 1}x{c_part}",
            f"y = {m_ans - 1}x{c_part}",
            f"y = {mx_part} + {abs(c) + 3}",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "medium",
            "Parallel & Perpendicular Lines",
            f"Determine the equation of the straight line passing through $P({x0}; {y0})$ that is {rel_txt} to a line with gradient $m = {m_given}$.",
            corr,
            wrongs,
            f"The required gradient is $m = {m_ans}$. Substituting $P({x0}; {y0})$ into $y = mx + c$ yields ${corr}$.",
            "Routine Procedures",
        )

    def b_med_tangent_circle_origin(r: random.Random) -> bool:
        px = r.randint(2, 18)
        py = r.randint(2, 18)
        x1 = px * r.choice([-1, 1])
        y1 = py * r.choice([-1, 1])
        r2 = x1 * x1 + y1 * y1
        # Tangent: x1*x + y1*y = r2
        g = math.gcd(abs(x1), math.gcd(abs(y1), r2))
        ax, ay, ac = x1 // g, y1 // g, r2 // g
        if ax < 0:
            ax, ay, ac = -ax, -ay, -ac
        x_t = f"{ax}x" if ax != 1 else "x"
        y_t = (f" + {ay}y" if ay > 1 else (" + y" if ay == 1 else (f" - {abs(ay)}y" if ay < -1 else " - y")))
        ans = f"{x_t}{y_t} = {ac}"
        cands = [
            f"{x_t}{' - ' + str(abs(ay)) + 'y' if ay > 0 else ' + ' + str(abs(ay)) + 'y'} = {ac}",
            f"{ay}x + {ax}y = {ac}",
            f"{x_t}{y_t} = {-ac}",
            f"{x_t}{y_t} = {ac + 5}",
            f"{ax + 1}x{y_t} = {ac}",
            f"{x_t}{y_t} = {int(math.isqrt(r2))}",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        diag = {
            "type": "analytical_geometry",
            "config": {
                "shape": "circle",
                "title": f"Tangent at P({x1}; {y1}) to x^2 + y^2 = {r2}",
            },
        }
        return add_q(
            "medium",
            "Tangents to Circles",
            f"Find the equation of the tangent to the circle $x^2 + y^2 = {r2}$ at the point $P({x1}; {y1})$ in simplified form $ax + by = c$.",
            corr,
            wrongs,
            f"Radius slope $m_r = {fmt_frac(y1, x1)}$, so tangent slope $m_t = {fmt_frac(-x1, y1)}$. Using $y - ({y1}) = m_t(x - ({x1}))$ simplifies to ${corr}$.",
            "Complex Procedures",
            diagram=diag,
        )

    def b_med_point_circle_rel(r: random.Random) -> bool:
        rad = r.randint(4, 13)
        r2 = rad * rad
        x1 = r.randint(-rad - 3, rad + 3)
        y1 = r.randint(-rad - 3, rad + 3)
        d2 = x1 * x1 + y1 * y1
        if d2 < r2:
            ans = "Inside the circle"
        elif d2 == r2:
            ans = "On the circumference of the circle"
        else:
            ans = "Outside the circle"
        cands = [
            "Inside the circle",
            "On the circumference of the circle",
            "Outside the circle",
            "At the origin",
            "On the tangent line",
            "Cannot be determined from coordinates",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "medium",
            "Circle Centered at Origin",
            f"Determine whether the point $P({x1}; {y1})$ lies inside, on, or outside the circle $x^2 + y^2 = {r2}$.",
            corr,
            wrongs,
            f"$x^2 + y^2 = ({x1})^2 + ({y1})^2 = {d2}$ compared with $r^2 = {r2}$ shows $P$ is: {corr}.",
            "Routine Procedures",
        )

    def b_med_ellipse_from_axes(r: random.Random) -> bool:
        a = r.randint(2, 24)
        b = r.randint(2, 24)
        if a == b:
            b = a + 2
        a2, b2 = a * a, b * b
        ans = f"x^2/{a2} + y^2/{b2} = 1"
        cands = [
            f"x^2/{b2} + y^2/{a2} = 1",
            f"x^2/{a} + y^2/{b} = 1",
            f"x^2/{a2} - y^2/{b2} = 1",
            f"x^2/{2*a} + y^2/{2*b} = 1",
            f"x^2/{a2 + 4} + y^2/{b2} = 1",
            f"x^2/{a2} + y^2/{b2 + 4} = 1",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "medium",
            "Ellipse Centered at Origin",
            f"Write down the equation of the ellipse centered at the origin with x-intercepts $(\\pm {a}; 0)$ and y-intercepts $(0; \\pm {b})$.",
            corr,
            wrongs,
            f"With $a = {a}$ and $b = {b}$, standard form $\\frac{{x^2}}{{a^2}} + \\frac{{y^2}}{{b^2}} = 1$ gives ${corr}$.",
            "Routine Procedures",
        )

    # ---------------- HARD ----------------
    def b_hard_unknown_coord_perp(r: random.Random) -> bool:
        # A(x1, y1), B(x2, y2), C(x3, k) with AB perp BC
        x1, y1 = r.randint(-5, 5), r.randint(-5, 5)
        dx = r.choice([-3, -2, -1, 1, 2, 3])
        dy = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        x2, y2 = x1 + dx, y1 + dy
        # Slope BC = -dx / dy -> choose x3 = x2 + t * dy so y3 = y2 - t * dx
        t = r.choice([-3, -2, -1, 1, 2, 3])
        x3 = x2 + t * dy
        k = y2 - t * dx
        corr, wrongs = numeric_distractors(
            float(k),
            decimals=0,
            custom_vals=[-k, y2 + t * dx, k + 2, k - 2, y2 + t * dy],
        )
        return add_q(
            "hard",
            "Perpendicularity Applications",
            f"Given points $A({x1}; {y1})$, $B({x2}; {y2})$, and $C({x3}; k)$, calculate $k$ such that $AB \\perp BC$.",
            corr,
            wrongs,
            f"$m_{{AB}} \\times m_{{BC}} = -1 \\implies \\frac{{{dy}}}{{{dx}}} \\times \\frac{{k - ({y2})}}{{{x3 - x2}}} = -1 \\implies k = {corr}$.",
            "Complex Procedures",
        )

    def b_hard_chord_midpoint_circle(r: random.Random) -> bool:
        # Chord midpoint M(mx, my) on x^2 + y^2 = r^2 -> chord perp OM -> mx*x + my*y = mx^2 + my^2
        mx = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        my = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        rhs = mx * mx + my * my
        rad2 = rhs + r.randint(12, 45)
        g = math.gcd(abs(mx), math.gcd(abs(my), rhs))
        ax, ay, ac = mx // g, my // g, rhs // g
        if ax < 0:
            ax, ay, ac = -ax, -ay, -ac
        x_t = "x" if ax == 1 else f"{ax}x"
        y_t = f" + {ay}y" if ay > 1 else (" + y" if ay == 1 else (f" - {abs(ay)}y" if ay < -1 else " - y"))
        ans = f"{x_t}{y_t} = {ac}"
        cands = [
            f"{x_t}{' - ' + str(abs(ay)) + 'y' if ay > 0 else ' + ' + str(abs(ay)) + 'y'} = {ac}",
            f"{ay}x + {ax}y = {ac}",
            f"{x_t}{y_t} = {rad2}",
            f"{x_t}{y_t} = {-ac}",
            f"{ax + 1}x{y_t} = {ac}",
            f"{x_t}{y_t} = {ac + 2}",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "hard",
            "Circle Chord Properties",
            f"A chord of the circle $x^2 + y^2 = {rad2}$ has its midpoint at $M({mx}; {my})$. Find the equation of the chord in the form $ax + by = c$.",
            corr,
            wrongs,
            f"The line from the origin $O(0;0)$ to midpoint $M({mx}; {my})$ is perpendicular to the chord. Using $m_{{OM}} = {fmt_frac(my, mx)}$ gives chord gradient ${fmt_frac(-mx, my)}$ and equation ${corr}$.",
            "Problem Solving",
        )

    def b_hard_ellipse_find_k_point(r: random.Random) -> bool:
        # Point (x1, y1) lies on x^2/a^2 + y^2/b^2 = 1 -> find a^2 or unknown y1
        # Choose cos/sin-like rational or simple integer: set x^2/a^2 + y^2/b^2 = 1 with x=0..
        # Better: x^2 / k + y^2 / b2 = 1 passes through (px, py)
        px = r.randint(2, 8)
        py = r.randint(1, 5)
        b = py + r.randint(2, 6)
        b2 = b * b
        # px^2 / k = 1 - py^2/b2 = (b2 - py^2)/b2 => k = px^2 * b2 / (b2 - py^2)
        # To keep k clean integer/2dp: pick b, py so b^2 - py^2 divides px^2*b^2 OR round 2dp
        num = px * px * b2
        den = b2 - py * py
        k_val = round(num / den, 2)
        corr, wrongs = numeric_distractors(
            k_val,
            decimals=2,
            custom_vals=[round(px * px + py * py, 2), round(k_val * 2, 2), round(abs(k_val - b2), 2) + 1.0, round(k_val + 4.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Ellipse Centered at Origin",
            f"The ellipse $\\dfrac{{x^2}}{{k}} + \\dfrac{{y^2}}{{{b2}}} = 1$ passes through the point $({px}; {py})$. Calculate the value of $k$ (to 2 d.p.).",
            corr,
            wrongs,
            f"Substitute $({px}; {py})$: $\\frac{{{px*px}}}{{k}} = 1 - \\frac{{{py*py}}}{{{b2}}} = \\frac{{{den}}}{{{b2}}} \\implies k = {corr}$.",
            "Complex Procedures",
        )

    def b_hard_tangent_angle_or_intersection(r: random.Random) -> bool:
        # Angle of tangent at P(x1, y1) on x^2 + y^2 = r^2
        px = r.choice([-8, -6, -5, -4, -3, 3, 4, 5, 6, 8])
        py = r.choice([-7, -5, -4, -2, 2, 4, 5, 7])
        r2 = px * px + py * py
        m_t = -px / py
        ang = math.degrees(math.atan(m_t))
        if ang < 0:
            ang += 180.0
        ang_r = round(ang, 1)
        m_r_ang = math.degrees(math.atan(py / px))
        if m_r_ang < 0:
            m_r_ang += 180.0
        corr, wrongs = numeric_distractors(
            ang_r,
            decimals=1,
            unit="°",
            custom_vals=[round(m_r_ang, 1), round(180.0 - ang_r, 1), round((ang_r + 90.0) % 180.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Tangents to Circles",
            f"Calculate the angle of inclination (to 1 d.p., $0^\\circ \\le \\theta < 180^\\circ$) of the tangent to $x^2 + y^2 = {r2}$ at $P({px}; {py})$.",
            corr,
            wrongs,
            f"Radius gradient $m_r = {fmt_frac(py, px)}$, so tangent gradient $m_t = {fmt_frac(-px, py)} = {fmt_num(m_t, 3)}$. Thus $\\theta = {corr}$.",
            "Complex Procedures",
        )

    builders = {
        "easy": [
            b_easy_distance,
            b_easy_midpoint,
            b_easy_gradient,
            b_easy_circle_radius,
            b_easy_ellipse_intercepts,
        ],
        "medium": [
            b_med_inclination,
            b_med_perp_line,
            b_med_tangent_circle_origin,
            b_med_point_circle_rel,
            b_med_ellipse_from_axes,
        ],
        "hard": [
            b_hard_unknown_coord_perp,
            b_hard_chord_midpoint_circle,
            b_hard_ellipse_find_k_point,
            b_hard_tangent_angle_or_intersection,
        ],
    }

    run_balanced_builders(builders, targets, counts, rng)
    return questions


def main() -> None:
    qs = generate()
    out_file = os.path.join(_HERE, "paper2_tech_analytical.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(qs)} Technical Math Analytical questions -> {out_file}")


if __name__ == "__main__":
    main()
