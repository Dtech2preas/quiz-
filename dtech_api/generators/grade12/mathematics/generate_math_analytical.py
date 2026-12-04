import json
import math
import os
import random

from _math_common import (
    fmt_frac,
    fmt_lin,
    fmt_shift,
    get_target_counts,
    make_adder,
    numeric_distractors,
    run_balanced_builders,
    unique_distractors,
)


def generate_math_analytical():
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen_texts = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen_texts, counts, targets, "Analytical Geometry", "Paper 2")
    rng = random.Random(random.getrandbits(64))

    # ---------------- EASY ----------------
    def easy_distance_or_midpoint(r):
        x1, y1 = r.randint(-7, 7), r.randint(-7, 7)
        x2, y2 = r.randint(-7, 7), r.randint(-7, 7)
        if (x1, y1) == (x2, y2):
            return False
        if r.random() < 0.5:
            # Make coordinates share parity so midpoint is clean integer/0.5
            d = math.hypot(x2 - x1, y2 - y1)
            ans, wrongs = numeric_distractors(d, decimals=2, allow_negative=False)
            return add_q(
                "easy", "Distance Formula",
                f"Calculate the distance $AB$ (correct to TWO decimal places) between $A({x1}; {y1})$ and $B({x2}; {y2})$.",
                ans, wrongs,
                f"$AB = \\sqrt{{({x2} - ({x1}))^2 + ({y2} - ({y1}))^2}} = \\sqrt{{{(x2-x1)**2 + (y2-y1)**2}}} = {d:.2f}$.",
                "Knowledge",
                diagram={"type": "analytical_geometry", "config": {"p1": f"A({x1}; {y1})", "p2": f"B({x2}; {y2})"}},
            )
        mx = (x1 + x2) / 2
        my = (y1 + y2) / 2
        mx_s = str(int(mx)) if mx == int(mx) else f"{mx:.1f}"
        my_s = str(int(my)) if my == int(my) else f"{my:.1f}"
        ans = f"$({mx_s}; {my_s})$"
        wrongs = unique_distractors(
            ans,
            [
                f"$({my_s}; {mx_s})$",
                f"$({x2 - x1}; {y2 - y1})$",
                f"$({mx + 1:.1f}; {my_s})$" if mx != int(mx) else f"$({int(mx) + 1}; {my_s})$",
                f"$({mx_s}; {my + 1:.1f})$" if my != int(my) else f"$({mx_s}; {int(my) + 1})$",
                f"$({x1 + x2}; {y1 + y2})$",
            ],
        )
        return add_q(
            "easy", "Midpoint",
            f"Determine the coordinates of $M$, the midpoint of segment $AB$ joining $A({x1}; {y1})$ and $B({x2}; {y2})$.",
            ans, wrongs,
            f"$M = \\left(\\frac{{{x1} + ({x2})}}{{2}}; \\frac{{{y1} + ({y2})}}{{2}}\\right) = ({mx_s}; {my_s})$.",
            "Knowledge",
            diagram={"type": "analytical_geometry", "config": {"p1": f"A({x1}; {y1})", "p2": f"B({x2}; {y2})", "midpoint": "M"}},
        )

    def easy_gradient_perp(r):
        x1, y1 = r.randint(-6, 6), r.randint(-6, 6)
        dx = r.choice([-4, -3, -2, 2, 3, 4])
        dy = r.choice([-5, -3, -2, -1, 1, 2, 3, 5])
        x2, y2 = x1 + dx, y1 + dy
        if r.random() < 0.5:
            ans = f"${fmt_frac(dy, dx)}$"
            wrongs = unique_distractors(
                ans,
                [
                    f"${fmt_frac(dx, dy)}$",
                    f"${fmt_frac(-dy, dx)}$",
                    f"${fmt_frac(-dx, dy)}$",
                    f"${fmt_frac(dy + 1, dx)}$",
                ],
            )
            return add_q(
                "easy", "Gradient",
                f"Calculate the gradient of the straight line passing through $P({x1}; {y1})$ and $Q({x2}; {y2})$.",
                ans, wrongs,
                f"$m = \\frac{{{y2} - ({y1})}}{{{x2} - ({x1})}} = {fmt_frac(dy, dx)}$.",
                "Knowledge",
            )
        ans = f"${fmt_frac(-dx, dy)}$"
        wrongs = unique_distractors(
            ans,
            [
                f"${fmt_frac(dy, dx)}$",
                f"${fmt_frac(dx, dy)}$",
                f"${fmt_frac(-dy, dx)}$",
                f"${fmt_frac(-dx, dy + 1)}$" if dy != -1 else "$0$",
            ],
        )
        return add_q(
            "easy", "Gradient",
            f"Line $PQ$ has gradient $m = {fmt_frac(dy, dx)}$. Determine the gradient of a line perpendicular to $PQ$.",
            ans, wrongs,
            f"For perpendicular lines, $m_1 \\cdot m_2 = -1$, so $m_2 = {fmt_frac(-dx, dy)}$.",
            "Knowledge",
        )

    def easy_circle_centre_radius(r):
        a = r.randint(-8, 8)
        b = r.randint(-8, 8)
        rad = r.randint(2, 12)
        if a == 0 and b == 0:
            return False
        eq = f"{fmt_shift('x', -a)}^2 + {fmt_shift('y', -b)}^2 = {rad * rad}"
        ans = f"Centre $({a}; {b})$, $r = {rad}$"
        wrongs = unique_distractors(
            ans,
            [
                f"Centre $({-a}; {-b})$, $r = {rad}$",
                f"Centre $({a}; {b})$, $r = {rad * rad}$",
                f"Centre $({-a}; {b})$, $r = {rad}$",
                f"Centre $({b}; {a})$, $r = {rad}$",
            ],
        )
        return add_q(
            "easy", "Circle Equation",
            f"Write down the coordinates of the centre and radius of the circle ${eq}$.",
            ans, wrongs,
            f"Comparing with $(x - a)^2 + (y - b)^2 = r^2$ gives centre $({a}; {b})$ and $r = \\sqrt{{{rad * rad}}} = {rad}$.",
            "Knowledge",
        )

    # ---------------- MEDIUM ----------------
    def med_inclination(r):
        m = r.choice([0.5, 1.5, 2.0, 2.5, -0.5, -1.5, -2.0, -3.0])
        theta = math.degrees(math.atan(m))
        if theta < 0:
            theta += 180.0
        ans = f"{theta:.2f}°"
        wrongs = unique_distractors(
            ans,
            [
                f"{(180.0 - theta):.2f}°",
                f"{abs(math.degrees(math.atan(m))):.2f}°",
                f"{min(179.0, theta + 15.0):.2f}°",
                f"{max(1.0, theta - 15.0):.2f}°",
                f"{(90.0 - abs(math.degrees(math.atan(m)))):.2f}°",
            ],
        )
        return add_q(
            "medium", "Angle of Inclination",
            f"Calculate the angle of inclination $\\theta \\in [0^\\circ; 180^\\circ)$ (correct to TWO decimal places) of a straight line with gradient $m = {m}$.",
            ans, wrongs,
            f"$\\tan\\theta = {m} \\implies$ reference angle $= {abs(math.degrees(math.atan(m))):.2f}^\\circ \\implies \\theta = {theta:.2f}^\\circ$.",
            "Routine Procedures",
            diagram={"type": "analytical_geometry", "config": {"p1": f"m = {m}", "p2": "θ"}},
        )

    def med_circle_complete_square(r):
        a = r.randint(-7, 7)
        b = r.randint(-7, 7)
        rad = r.randint(2, 9)
        if a == 0 or b == 0:
            return False
        # x^2 + y^2 + Dx + Ey + F = 0 where D = -2a, E = -2b, F = a^2 + b^2 - rad^2
        D = -2 * a
        E = -2 * b
        F = a * a + b * b - rad * rad
        eq = f"x^2 {'+' if D >= 0 else '-'} {abs(D)}x + y^2 {'+' if E >= 0 else '-'} {abs(E)}y {'+' if F >= 0 else '-'} {abs(F)} = 0" if F != 0 else f"x^2 {'+' if D >= 0 else '-'} {abs(D)}x + y^2 {'+' if E >= 0 else '-'} {abs(E)}y = 0"
        if r.random() < 0.5:
            ans, wrongs = numeric_distractors(rad, decimals=0, allow_negative=False)
            return add_q(
                "medium", "Circle Equation",
                f"Determine the length of the radius of the circle given by ${eq}$.",
                ans, wrongs,
                f"Completing the square gives $(x - ({a}))^2 + (y - ({b}))^2 = {rad * rad}$, so $r = {rad}$.",
                "Routine Procedures",
            )
        ans = f"$({a}; {b})$"
        wrongs = unique_distractors(
            ans,
            [f"$({-a}; {-b})$", f"$({D}; {E})$", f"$({-a}; {b})$", f"$({b}; {a})$"],
        )
        return add_q(
            "medium", "Circle Equation",
            f"Determine the coordinates of the centre of the circle ${eq}$.",
            ans, wrongs,
            f"Centre is $\\left(-\\frac{{D}}{{2}}; -\\frac{{E}}{{2}}\\right) = ({a}; {b})$.",
            "Routine Procedures",
        )

    def med_tangent_to_circle(r):
        a = r.randint(-4, 4)
        b = r.randint(-4, 4)
        dx = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        dy = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        px = a + dx
        py = b + dy
        # Radius slope = dy/dx -> Tangent slope = -dx/dy
        m_num, m_den = -dx, dy
        c_num = py * m_den - m_num * px
        m_s = fmt_frac(m_num, m_den)
        alt_c1 = fmt_frac(c_num + m_den, m_den)
        alt_c2 = fmt_frac(c_num - m_den, m_den)
        ans = f"$y = {m_s}x {'+' if (c_num * m_den) >= 0 else '-'} {fmt_frac(abs(c_num), abs(m_den))}$" if c_num != 0 else f"$y = {m_s}x$"
        wrongs = unique_distractors(
            ans,
            [
                f"$y = {fmt_frac(dy, dx)}x {'+' if (py * dx - dy * px) * dx >= 0 else '-'} {fmt_frac(abs(py * dx - dy * px), abs(dx))}$",
                f"$y = {fmt_frac(-m_num, m_den)}x {'+' if (c_num * m_den) >= 0 else '-'} {fmt_frac(abs(c_num), abs(m_den))}$" if c_num != 0 else f"$y = {fmt_frac(-m_num, m_den)}x$",
                f"$y = {m_s}x {'-' if (c_num * m_den) >= 0 else '+'} {fmt_frac(abs(c_num), abs(m_den))}$" if c_num != 0 else f"$y = {m_s}x + 1$",
                f"$y = {m_s}x {'+' if py >= 0 else '-'} {abs(py)}$" if py != 0 else f"$y = {m_s}x + 2$",
                f"$y = {m_s}x + {alt_c1}$" if not alt_c1.startswith("-") else f"$y = {m_s}x - {alt_c1[1:]}$",
                f"$y = {m_s}x + {alt_c2}$" if not alt_c2.startswith("-") else f"$y = {m_s}x - {alt_c2[1:]}$",
            ],
        )
        return add_q(
            "medium", "Tangents to Circles",
            f"Determine the equation of the tangent at $P({px}; {py})$ to the circle with centre $M({a}; {b})$.",
            ans, wrongs,
            f"Radius gradient $m_{{MP}} = {fmt_frac(dy, dx)}$, so tangent gradient $m_t = {m_s}$. Substituting $P({px}; {py})$ gives {ans}.",
            "Routine Procedures",
            diagram={"type": "analytical_geometry", "config": {"shape": "circle", "p1": f"P({px}; {py})"}},
        )

    def med_collinear_points(r):
        x1, y1 = r.randint(-4, 3), r.randint(-4, 3)
        dx = r.choice([2, 3, 4])
        dy = r.choice([-3, -2, -1, 1, 2, 3])
        x2, y2 = x1 + dx, y1 + dy
        mult = r.choice([2, 3, -1, -2])
        x3 = x1 + mult * dx
        k_val = y1 + mult * dy
        ans, wrongs = numeric_distractors(k_val, decimals=0)
        return add_q(
            "medium", "Collinear Points",
            f"The points $A({x1}; {y1})$, $B({x2}; {y2})$, and $C({x3}; k)$ are collinear. Calculate the value of $k$.",
            ans, wrongs,
            f"$m_{{AB}} = m_{{AC}} \\implies {fmt_frac(dy, dx)} = \\frac{{k - ({y1})}}{{{x3 - x1}}} \\implies k = {k_val}$.",
            "Routine Procedures",
        )

    def med_perp_bisector(r):
        x1, y1 = r.randint(-6, 4), r.randint(-6, 4)
        dx = r.choice([-4, -2, 2, 4]) * 2
        dy = r.choice([-3, -1, 1, 3]) * 2
        x2, y2 = x1 + dx, y1 + dy
        mx = (x1 + x2) // 2
        my = (y1 + y2) // 2
        m_num, m_den = -dx, dy
        c_num = my * m_den - m_num * mx
        m_s = fmt_frac(m_num, m_den)
        alt_c1 = fmt_frac(c_num + 2 * m_den, m_den)
        alt_c2 = fmt_frac(c_num - 2 * m_den, m_den)
        ans = f"$y = {m_s}x {'+' if c_num * m_den >= 0 else '-'} {fmt_frac(abs(c_num), abs(m_den))}$" if c_num != 0 else f"$y = {m_s}x$"
        wrongs = unique_distractors(
            ans,
            [
                f"$y = {fmt_frac(dy, dx)}x {'+' if (my * dx - dy * mx) * dx >= 0 else '-'} {fmt_frac(abs(my * dx - dy * mx), abs(dx))}$" if (my * dx - dy * mx) != 0 else f"$y = {fmt_frac(dy, dx)}x$",
                f"$y = {fmt_frac(-m_num, m_den)}x {'+' if c_num * m_den >= 0 else '-'} {fmt_frac(abs(c_num), abs(m_den))}$" if c_num != 0 else f"$y = {fmt_frac(-m_num, m_den)}x$",
                f"$y = {m_s}x {'+' if my >= 0 else '-'} {abs(my)}$" if my != 0 else f"$y = {m_s}x + 1$",
                f"$y = {m_s}x {'-' if c_num * m_den >= 0 else '+'} {fmt_frac(abs(c_num), abs(m_den))}$" if c_num != 0 else f"$y = {m_s}x - 2$",
                f"$y = {m_s}x + {alt_c1}$" if not alt_c1.startswith("-") else f"$y = {m_s}x - {alt_c1[1:]}$",
                f"$y = {m_s}x + {alt_c2}$" if not alt_c2.startswith("-") else f"$y = {m_s}x - {alt_c2[1:]}$",
            ],
        )
        return add_q(
            "medium", "Coordinate Geometry",
            f"Determine the equation of the perpendicular bisector of segment $AB$ joining $A({x1}; {y1})$ and $B({x2}; {y2})$.",
            ans, wrongs,
            f"Midpoint $M({mx}; {my})$, gradient $m_{{AB}} = {fmt_frac(dy, dx)}$, so perpendicular gradient is ${fmt_frac(m_num, m_den)}$, giving {ans}.",
            "Complex Procedures",
        )

    # ---------------- HARD ----------------
    def hard_touching_circles(r):
        # Circle 1 centre (a1, b1), r1; Circle 2 centre (a2, b2), r2 touches externally -> d = r1 + r2
        a1, b1 = r.randint(-4, 4), r.randint(-4, 4)
        # Use Pythagorean triple for exact distance!
        dx, dy, d = r.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17)])
        a2 = a1 + r.choice([1, -1]) * dx
        b2 = b1 + r.choice([1, -1]) * dy
        r1 = r.randint(2, d - 2)
        mode = r.choice(["external", "internal"])
        if mode == "external":
            r2 = d - r1
            desc = "externally"
            ex = f"Distance between centres $d = \\sqrt{{{dx}^2 + {dy}^2}} = {d}$. For external tangency, $d = r_1 + r_2 \\implies {d} = {r1} + r_2 \\implies r_2 = {r2}$."
        else:
            r2 = d + r1
            desc = "internally (with circle $C_1$ inside $C_2$)"
            ex = f"Distance $d = {d}$. For internal tangency, $d = |r_2 - r_1| \\implies r_2 = d + r_1 = {d} + {r1} = {r2}$."
        ans, wrongs = numeric_distractors(r2, decimals=0, allow_negative=False)
        return add_q(
            "hard", "Intersecting Circles",
            f"Circle $C_1$ has centre $({a1}; {b1})$ and radius $r_1 = {r1}$. Circle $C_2$ has centre $({a2}; {b2})$ and radius $r_2$. If the two circles touch {desc}, calculate the value of $r_2$.",
            ans, wrongs, ex, "Problem Solving",
        )

    def hard_tangent_length_external_point(r):
        a, b = r.randint(-5, 5), r.randint(-5, 5)
        rad = r.randint(3, 8)
        dx = r.randint(rad + 2, rad + 9)
        dy = r.randint(2, 9)
        qx = a + dx
        qy = b + dy
        d2 = dx * dx + dy * dy
        t_len = math.sqrt(d2 - rad * rad)
        ans, wrongs = numeric_distractors(t_len, decimals=2, allow_negative=False)
        return add_q(
            "hard", "Tangents to Circles",
            f"Calculate the length of the tangent (correct to TWO decimal places) drawn from point $Q({qx}; {qy})$ to the circle $(x {'-' if a >= 0 else '+'} {abs(a)})^2 + (y {'-' if b >= 0 else '+'} {abs(b)})^2 = {rad * rad}$.",
            ans, wrongs,
            f"Distance from centre $M({a}; {b})$ to $Q$ has $MQ^2 = {d2}$. By Pythagoras ($MT \\perp QT$), $QT = \\sqrt{{MQ^2 - r^2}} = \\sqrt{{{d2} - {rad * rad}}} = {t_len:.2f}$.",
            "Problem Solving",
        )

    def hard_parallelogram_4th_vertex(r):
        ax, ay = r.randint(-5, 5), r.randint(-5, 5)
        bx, by = r.randint(-5, 5), r.randint(-5, 5)
        cx, cy = r.randint(-5, 5), r.randint(-5, 5)
        if (ax, ay) == (bx, by) or (bx, by) == (cx, cy):
            return False
        # Verify not collinear
        if (bx - ax) * (cy - by) - (by - ay) * (cx - bx) == 0:
            return False
        # ABCD in order: D = A + C - B
        dx = ax + cx - bx
        dy = ay + cy - by
        ans = f"$D({dx}; {dy})$"
        wrongs = unique_distractors(
            ans,
            [
                f"$D({ax + bx - cx}; {ay + by - cy})$",
                f"$D({bx + cx - ax}; {by + cy - ay})$",
                f"$D({dx + 1}; {dy})$",
                f"$D({dx}; {dy - 2})$",
            ],
        )
        return add_q(
            "hard", "Coordinate Geometry",
            f"$A({ax}; {ay})$, $B({bx}; {by})$, $C({cx}; {cy})$, and $D$ are the vertices of parallelogram $ABCD$ (in order). Determine the coordinates of $D$.",
            ans, wrongs,
            f"Diagonals $AC$ and $BD$ share the same midpoint, so $D = A + C - B = ({dx}; {dy})$.",
            "Complex Procedures",
        )

    def hard_angle_between_lines(r):
        m1 = r.choice([1.5, 2.0, 2.5, 3.0, 4.0])
        m2 = r.choice([-1.5, -2.0, -0.5, 0.25, 0.5])
        a1 = math.degrees(math.atan(m1))
        if a1 < 0:
            a1 += 180.0
        a2 = math.degrees(math.atan(m2))
        if a2 < 0:
            a2 += 180.0
        diff = abs(a2 - a1)
        acute = min(diff, 180.0 - diff)
        if acute < 5.0:
            return False
        ans = f"{acute:.2f}°"
        wrongs = unique_distractors(
            ans,
            [
                f"{(180.0 - acute):.2f}°",
                f"{abs(a1 + a2) % 180:.2f}°",
                f"{min(89.0, acute + 12.5):.2f}°",
                f"{max(1.0, acute - 12.5):.2f}°",
            ],
        )
        return add_q(
            "hard", "Angle of Inclination",
            f"Calculate the ACUTE angle (correct to TWO decimal places) between lines $L_1$ (with gradient $m_1 = {m1}$) and $L_2$ (with gradient $m_2 = {m2}$).",
            ans, wrongs,
            f"Inclinations are $\\alpha = {a1:.2f}^\\circ$ and $\\beta = {a2:.2f}^\\circ$, giving acute angle ${acute:.2f}^\\circ$.",
            "Complex Procedures",
        )

    def hard_area_triangle_shoelace(r):
        ax, ay = r.randint(-5, 4), r.randint(-5, 4)
        bx, by = ax + r.randint(2, 7), ay + r.randint(-3, 5)
        cx, cy = ax + r.randint(1, 6), ay + r.randint(3, 8)
        area2 = abs((bx - ax) * (cy - ay) - (cx - ax) * (by - ay))
        if area2 < 4:
            return False
        area = area2 / 2.0
        ans, wrongs = numeric_distractors(area, decimals=1 if area2 % 2 else 0, unit=" units^2", allow_negative=False)
        return add_q(
            "hard", "Coordinate Geometry",
            f"Calculate the area of $\\triangle ABC$ with vertices $A({ax}; {ay})$, $B({bx}; {by})$, and $C({cx}; {cy})$.",
            ans, wrongs,
            f"Using vector/shoelace determinant $\\frac{{1}}{{2}}|({bx-ax})({cy-ay}) - ({cx-ax})({by-ay})| = {area}$.",
            "Problem Solving",
        )

    builders = {
        "easy": [easy_distance_or_midpoint, easy_gradient_perp, easy_circle_centre_radius],
        "medium": [med_inclination, med_circle_complete_square, med_tangent_to_circle, med_collinear_points, med_perp_bisector],
        "hard": [hard_touching_circles, hard_tangent_length_external_point, hard_parallelogram_4th_vertex, hard_angle_between_lines, hard_area_triangle_shoelace],
    }
    run_balanced_builders(builders, targets, counts, rng)

    os.makedirs("dataset/grade12/mathematics", exist_ok=True)
    out_file = "dataset/grade12/mathematics/paper2_analytical.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    generate_math_analytical()
