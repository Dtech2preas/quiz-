import math
import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math11_common import Math11BankBuilder


def _fmt_frac(num, den):
    if den < 0:
        num, den = -num, -den
    g = math.gcd(abs(num), abs(den))
    num //= g
    den //= g
    if den == 1:
        return str(num)
    if num < 0:
        return f"-\\frac{{{abs(num)}}}{{{den}}}"
    return f"\\frac{{{num}}}{{{den}}}"


def _fmt_line_eq(m_num, m_den, c_num, c_den):
    g = math.gcd(abs(m_num), abs(m_den))
    m_num //= g
    m_den //= g
    if m_den < 0:
        m_num, m_den = -m_num, -m_den
    if m_num == 0:
        c_str = _fmt_frac(c_num, c_den)
        return f"y = {c_str}"
    if m_den == 1:
        m_part = "x" if m_num == 1 else ("-x" if m_num == -1 else f"{m_num}x")
    else:
        m_part = f"{_fmt_frac(m_num, m_den)}x"

    gc = math.gcd(abs(c_num), abs(c_den))
    c_num //= gc
    c_den //= gc
    if c_den < 0:
        c_num, c_den = -c_num, -c_den
    if c_num == 0:
        return f"y = {m_part}"
    sign = "+" if c_num > 0 else "-"
    c_abs = str(abs(c_num)) if c_den == 1 else f"\\frac{{{abs(c_num)}}}{{{c_den}}}"
    return f"y = {m_part} {sign} {c_abs}"


def _pt_str(x, y):
    def _n(v):
        return str(int(v)) if v == int(v) else f"{v:.1f}"
    return f"({_n(x)}; {_n(y)})"


def generate_math11_analytical_geometry():
    random.seed(11201)
    b = Math11BankBuilder(
        "paper2_math11_analytical_geometry.json",
        "MATH11_P2_ANAL",
        "Analytical Geometry",
        "paper2",
    )

    # ==========================================================
    # 1. EASY (300): Distance, Midpoint, Gradient, Inclination basics
    # ==========================================================
    # 1a. Midpoint of AB (100)
    easy_mid = 0
    for x1 in range(-6, 8, 2):
        for y1 in range(-6, 8, 2):
            for x2 in range(-4, 10, 2):
                for y2 in range(-4, 10, 2):
                    if easy_mid >= 100 or b.done("easy"):
                        break
                    if (x1, y1) == (x2, y2):
                        continue
                    mx, my = (x1 + x2) // 2, (y1 + y2) // 2
                    q = f"Determine the coordinates of the midpoint $M$ of the line segment joining $A{ _pt_str(x1, y1) }$ and $B{ _pt_str(x2, y2) }$."
                    corr = f"${_pt_str(mx, my)}$"
                    wrongs = [
                        f"${_pt_str((x2 - x1) // 2, (y2 - y1) // 2)}$",
                        f"${_pt_str(x1 + x2, y1 + y2)}$",
                        f"${_pt_str(my, mx)}$",
                        f"${_pt_str(mx + 1, my)}$",
                        f"${_pt_str(mx, my - 1)}$",
                        f"${_pt_str(-mx, -my)}$",
                        f"${_pt_str(mx - 1, my + 1)}$",
                    ]
                    diag = {"type": "analytical_geometry", "shape": "segment", "p1": f"A({x1}; {y1})", "p2": f"B({x2}; {y2})", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "midpoint": "M", "show_midpoint": True, "show_inclination": False}
                    if b.add_q("easy", "Midpoint Formula", q, corr, wrongs,
                               f"$M = \\left(\\frac{{{x1} + ({x2})}}{{2}}; \\frac{{{y1} + ({y2})}}{{2}}\\right) = ({mx}; {my})$.",
                               diagram=diag):
                        easy_mid += 1

    # 1b. Distance between two points (Pythagorean triples & exact surds) (100)
    triples = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15), (7, 24, 25)]
    easy_dist = 0
    for dx, dy, dist in triples:
        for sx in [1, -1]:
            for sy in [1, -1]:
                for x1 in range(-3, 5):
                    for y1 in range(-3, 4):
                        if easy_dist >= 100 or b.done("easy"):
                            break
                        x2, y2 = x1 + sx * dx, y1 + sy * dy
                        q = f"Calculate the distance between points $P({x1}; {y1})$ and $Q({x2}; {y2})$."
                        corr = f"${dist}$ units"
                        wrongs = [
                            f"${abs(dx) + abs(dy)}$ units",
                            f"${dist * dist}$ units",
                            f"$\\sqrt{{{dx + dy}}}$ units",
                            f"${dist + 2}$ units",
                            f"${max(1, dist - 2)}$ units",
                            f"${abs(dx - dy) + 1}$ units",
                            f"${dist + 4}$ units",
                        ]
                        diag = {"type": "analytical_geometry", "shape": "segment", "p1": f"P({x1}; {y1})", "p2": f"Q({x2}; {y2})", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "show_midpoint": False, "show_inclination": False}
                        if b.add_q("easy", "Distance Formula", q, corr, wrongs,
                                   f"$PQ = \\sqrt{{({x2} - ({x1}))^2 + ({y2} - ({y1}))^2}} = \\sqrt{{{dx*dx} + {dy*dy}}} = \\sqrt{{{dist*dist}}} = {dist}$ units.",
                                   diagram=diag):
                            easy_dist += 1

    # 1c. Gradient of line through two points (100)
    for x1 in range(-4, 5):
        for y1 in range(-4, 5):
            for dx in [1, 2, 3, 4]:
                for dy in [-6, -4, -3, -2, 2, 3, 4, 6]:
                    if b.done("easy"):
                        break
                    x2, y2 = x1 + dx, y1 + dy
                    m_str = _fmt_frac(dy, dx)
                    inv_str = _fmt_frac(dx, dy)
                    neg_str = _fmt_frac(-dy, dx)
                    q = f"Calculate the gradient $m$ of the line passing through $A({x1}; {y1})$ and $B({x2}; {y2})$."
                    corr = f"${m_str}$"
                    wrongs = [
                        f"${neg_str}$",
                        f"${inv_str}$",
                        f"${_fmt_frac(-dx, dy)}$",
                        f"${_fmt_frac(dy + 1, dx)}$",
                        f"${_fmt_frac(dy - 1, dx)}$",
                        f"${dy + dx}$",
                        f"${dx - dy}$",
                    ]
                    if b.add_q("easy", "Gradient of a Line", q, corr, wrongs,
                               f"$m_{{AB}} = \\frac{{y_2 - y_1}}{{x_2 - x_1}} = \\frac{{{y2} - ({y1})}}{{{x2} - ({x1})}} = {m_str}$."):
                        pass

    # ==========================================================
    # 2. MEDIUM (500): Inclination, Parallel/Perpendicular, Line Equations, Collinearity, Reverse Midpoint
    # ==========================================================
    # 2a. Angle of inclination (acute & obtuse) (110)
    med_inc = 0
    for num in range(-8, 9):
        for den in [1, 2, 3, 4, 5]:
            if med_inc >= 110 or b.done("medium"):
                break
            if num == 0 or math.gcd(abs(num), den) != 1:
                continue
            m_val = num / den
            raw_deg = math.degrees(math.atan(m_val))
            theta = raw_deg if raw_deg >= 0 else 180.0 + raw_deg
            theta_r = round(theta, 1)
            m_str = _fmt_frac(num, den)
            q = f"Calculate the angle of inclination $\\theta$ (to 1 decimal place) of a straight line with gradient $m = {m_str}$."
            corr = f"${theta_r:.1f}^\\circ$"
            cands = [
                f"${abs(round(raw_deg, 1)):.1f}^\\circ$",
                f"${round(180 - theta_r, 1):.1f}^\\circ$",
                f"${round(90 - abs(raw_deg), 1):.1f}^\\circ$",
                f"${round(theta_r + 12.5, 1):.1f}^\\circ$",
                f"${round(max(1.0, theta_r - 12.5), 1):.1f}^\\circ$",
                f"${round(math.degrees(math.atan(den / num)) % 180, 1):.1f}^\\circ$",
                f"${round((theta_r + 45) % 180, 1):.1f}^\\circ$",
            ]
            diag = {"type": "analytical_geometry", "shape": "segment", "p1": "A", "p2": "B", "midpoint": "M"}
            if b.add_q("medium", "Angle of Inclination", q, corr, cands,
                       f"$\\tan\\theta = {m_str}$. Since $m {'< 0$ (obtuse)' if m_val < 0 else '> 0$ (acute)'}, $\\theta = {theta_r:.1f}^\\circ$.",
                       diagram=diag):
                med_inc += 1

    # 2b. Equation of parallel or perpendicular line through a point (130)
    med_line = 0
    for m_num in [-3, -2, -1, 1, 2, 3, 4]:
        for m_den in [1, 2, 3]:
            if math.gcd(abs(m_num), m_den) != 1:
                continue
            for x0 in range(-3, 4):
                for y0 in range(-3, 4):
                    for mode in ["parallel", "perpendicular"]:
                        if med_line >= 130 or b.done("medium"):
                            break
                        if mode == "parallel":
                            mn, md = m_num, m_den
                        else:
                            mn, md = -m_den, m_num
                        # y - y0 = (mn/md)(x - x0) -> c = y0 - (mn/md)*x0 = (y0*md - mn*x0)/md
                        c_num = y0 * md - mn * x0
                        c_den = md
                        given_m = _fmt_frac(m_num, m_den)
                        corr_eq = _fmt_line_eq(mn, md, c_num, c_den)
                        q = (f"Find the equation of the straight line passing through $P({x0}; {y0})$ "
                             f"that is {mode} to the line with gradient $m = {given_m}$.")
                        wrongs = [
                            _fmt_line_eq(-mn, md, c_num, c_den),
                            _fmt_line_eq(mn, md, c_num + md, c_den),
                            _fmt_line_eq(mn, md, -c_num if c_num != 0 else md, c_den),
                            _fmt_line_eq(md, mn if mn != 0 else 1, c_num, c_den),
                            _fmt_line_eq(m_num if mode == "perpendicular" else -m_den, m_den if mode == "perpendicular" else m_num, y0, 1),
                            _fmt_line_eq(mn, md, y0 * md + mn * x0, c_den),
                            _fmt_line_eq(mn + 1 if mn != -1 else 2, md, c_num, c_den),
                        ]
                        wrongs = [f"${w}$" for w in wrongs]
                        m_use = _fmt_frac(mn, md)
                        if b.add_q("medium", "Parallel and Perpendicular Lines", q, f"${corr_eq}$", wrongs,
                                   f"The required gradient is $m = {m_use}$. Substituting $({x0}; {y0})$ into $y - y_1 = m(x - x_1)$ gives ${corr_eq}$."):
                            med_line += 1

    # 2c. Collinear points — find unknown coordinate k (100)
    med_col = 0
    for x1 in range(-4, 4):
        for y1 in range(-4, 4):
            for dx in [1, 2, 3]:
                for m in [-3, -2, -1, 1, 2, 3]:
                    if med_col >= 100 or b.done("medium"):
                        break
                    x2, y2 = x1 + dx, y1 + m * dx
                    x3, y3 = x2 + 2 * dx, y2 + m * 2 * dx
                    q = f"Points $A({x1}; {y1})$, $B({x2}; {y2})$ and $C({x3}; k)$ are collinear. Calculate the value of $k$."
                    corr = f"$k = {y3}$"
                    wrongs = [f"$k = {y3 + o}$" for o in [-4, -2, -1, 1, 2, 3, 5] if y3 + o != y3]
                    if b.add_q("medium", "Collinearity", q, corr, wrongs,
                               f"Equating gradients $m_{{AB}} = m_{{BC}} = {m}$: $\\frac{{k - ({y2})}}{{{x3} - ({x2})}} = {m} \\Rightarrow k = {y3}$."):
                        med_col += 1

    # 2d. Reverse midpoint — find endpoint B given A and midpoint M (80)
    med_rmid = 0
    for x1 in range(-6, 7):
        for y1 in range(-6, 7):
            for mx in range(-3, 5):
                for my in range(-3, 5):
                    if med_rmid >= 80 or b.done("medium"):
                        break
                    if (x1, y1) == (mx, my):
                        continue
                    x2, y2 = 2 * mx - x1, 2 * my - y1
                    q = f"Point $M({mx}; {my})$ is the midpoint of line segment $AB$. If $A$ is $({x1}; {y1})$, find the coordinates of $B$."
                    corr = f"$({x2}; {y2})$"
                    wrongs = [
                        f"$({(x1 + mx) / 2}; {(y1 + my) / 2})$",
                        f"$({x1 - mx}; {y1 - my})$",
                        f"$({y2}; {x2})$",
                        f"$({x2 + 2}; {y2})$",
                        f"$({x2}; {y2 - 2})$",
                        f"$({-x2}; {-y2})$",
                        f"$({mx - x1}; {my - y1})$",
                    ]
                    if b.add_q("medium", "Midpoint Formula", q, corr, wrongs,
                               f"$\\frac{{{x1} + x_B}}{{2}} = {mx} \\Rightarrow x_B = {x2}$ and $\\frac{{{y1} + y_B}}{{2}} = {my} \\Rightarrow y_B = {y2}$."):
                        med_rmid += 1

    # 2e. Perpendicularity parameter k (remaining medium)
    for x1 in range(-3, 3):
        for y1 in range(-3, 3):
            for m1n, m1d in [(1, 2), (2, 3), (3, 4), (-1, 2), (-2, 3)]:
                for mult in [1, 2]:
                    if b.done("medium"):
                        break
                    x2, y2 = x1 + m1d * mult, y1 + m1n * mult
                    # Second line through (0, 0) and (m1n*mult, k) perpendicular to AB -> k = -m1d*mult
                    x3 = m1n * mult
                    k_ans = -m1d * mult
                    q = f"Line $AB$ passes through $A({x1}; {y1})$ and $B({x2}; {y2})$. Line $CD$ passes through $C(0; 0)$ and $D({x3}; k)$. If $AB \\perp CD$, find $k$."
                    corr = f"$k = {k_ans}$"
                    wrongs = [f"$k = {-k_ans}$"] + [f"$k = {k_ans + o}$" for o in [-4, -2, -1, 1, 2, 3] if k_ans + o != k_ans and k_ans + o != -k_ans]
                    b.add_q("medium", "Parallel and Perpendicular Lines", q, corr, wrongs,
                            f"$m_{{AB}} = {_fmt_frac(m1n, m1d)}$. For $AB \\perp CD$, $m_{{CD}} = {_fmt_frac(-m1d, m1n)} = \\frac{{k}}{{{x3}}} \\Rightarrow k = {k_ans}$.")

    # ==========================================================
    # 3. HARD (200): Quadrilateral vertices, Angles between lines, Triangle Area & Altitude
    # ==========================================================
    # 3a. 4th vertex D of parallelogram ABCD (70)
    hard_para = 0
    for ax in range(-4, 3):
        for ay in range(-4, 3):
            for bx in range(1, 7):
                for by in range(-2, 5):
                    for cx in range(3, 9):
                        for cy in range(2, 8):
                            if hard_para >= 70 or b.done("hard"):
                                break
                            # Check not collinear
                            if (bx - ax) * (cy - ay) == (by - ay) * (cx - ax):
                                continue
                            # ABCD in order -> M_AC = M_BD -> D = A + C - B
                            dx, dy = ax + cx - bx, ay + cy - by
                            q = (f"Vertices $A({ax}; {ay})$, $B({bx}; {by})$ and $C({cx}; {cy})$ form three consecutive "
                                 f"vertices of parallelogram $ABCD$. Calculate the coordinates of vertex $D$.")
                            corr = f"$({dx}; {dy})$"
                            wrongs = [
                                f"$({bx + cx - ax}; {by + cy - ay})$",
                                f"$({ax + bx - cx}; {ay + by - cy})$",
                                f"$({dy}; {dx})$",
                                f"$({dx + 2}; {dy - 1})$",
                                f"$({dx - 1}; {dy + 2})$",
                                f"$({-dx}; {-dy})$",
                            ]
                            if b.add_q("hard", "Quadrilaterals on Cartesian Plane", q, corr, wrongs,
                                       f"Diagonals $AC$ and $BD$ bisect each other: $D = A + C - B = ({ax}+{cx}-{bx}; {ay}+{cy}-{by}) = ({dx}; {dy})$."):
                                hard_para += 1

    # 3b. Acute angle between two intersecting lines using inclination angles (70)
    hard_ang = 0
    grads = [(-3, 1), (-2, 1), (-1, 2), (1, 3), (1, 2), (1, 1), (2, 1), (3, 1), (4, 1)]
    for i, (n1, d1) in enumerate(grads):
        for j, (n2, d2) in enumerate(grads):
            if i >= j or hard_ang >= 70 or b.done("hard"):
                continue
            m1, m2 = n1 / d1, n2 / d2
            if abs(m1 * m2 + 1) < 1e-6:
                continue
            a1 = math.degrees(math.atan(m1)) % 180
            a2 = math.degrees(math.atan(m2)) % 180
            diff = abs(a1 - a2)
            acute = round(min(diff, 180 - diff), 1)
            for ctx in ["intersect at point $P$", "meet at vertex $K$"]:
                if hard_ang >= 70 or b.done("hard"):
                    break
                q = (f"Two straight lines with gradients $m_1 = {_fmt_frac(n1, d1)}$ and $m_2 = {_fmt_frac(n2, d2)}$ "
                     f"{ctx}. Calculate the acute angle between the two lines (to 1 d.p.).")
                corr = f"${acute:.1f}^\\circ$"
                wrongs = [
                    f"${round(180 - acute, 1):.1f}^\\circ$",
                    f"${round(abs(a1 + a2) % 180, 1):.1f}^\\circ$",
                    f"${round(acute + 10.5, 1):.1f}^\\circ$",
                    f"${round(max(1.0, acute - 8.5), 1):.1f}^\\circ$",
                    f"${round(90 - acute if acute < 90 else acute - 45, 1):.1f}^\\circ$",
                    f"${round(acute / 2, 1):.1f}^\\circ$",
                ]
                if b.add_q("hard", "Angle Between Lines", q, corr, wrongs,
                           f"Inclinations $\\theta_1 = {a1:.1f}^\\circ$ and $\\theta_2 = {a2:.1f}^\\circ$; acute angle $= {acute:.1f}^\\circ$."):
                    hard_ang += 1

    # 3c. Area of right triangle / triangle from coordinates & perpendicularity (remaining hard)
    for ax in range(-5, 6):
        if b.done("hard"):
            break
        for ay in range(-5, 6):
            if b.done("hard"):
                break
            for k1 in [1, 2, 3, 4]:
                for k2 in [1, 2, 3, 4]:
                    if b.done("hard"):
                        break
                    # AB vector = (2*k1, k1), AC vector = (-k2, 2*k2) -> perpendicular at A!
                    bx, by = ax + 2 * k1, ay + k1
                    cx, cy = ax - k2, ay + 2 * k2
                    area = 2.5 * k1 * k2
                    area_str = str(int(area)) if area == int(area) else f"{area:.1f}"
                    q = (f"In $\\triangle ABC$, vertices are $A({ax}; {ay})$, $B({bx}; {by})$ and $C({cx}; {cy})$. "
                         f"Verify that $\\hat{{A}} = 90^\\circ$ and hence calculate the area of $\\triangle ABC$.")
                    corr = f"${area_str}$ units$^2$"
                    cands = [area * 2, area * 0.5, area + 3, area + 5, area + 7, area + 9, max(0.5, area - 1.5), area * 1.5]
                    wrongs = []
                    for v in cands:
                        vs = str(int(v)) if v == int(v) else f"{v:.1f}"
                        if vs != area_str:
                            wrongs.append(f"${vs}$ units$^2$")
                    b.add_q("hard", "Polygons and Area", q, corr, wrongs,
                            f"$m_{{AB}} \\cdot m_{{AC}} = \\frac{{1}}{{2}} \\cdot (-2) = -1$, so $\\hat{{A}} = 90^\\circ$. Area $= \\frac{{1}}{{2}}(AB)(AC) = {area_str}$ units$^2$.")

    b.save()


if __name__ == "__main__":
    generate_math11_analytical_geometry()
