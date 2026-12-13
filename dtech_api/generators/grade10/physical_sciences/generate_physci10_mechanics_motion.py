"""Grade 10 Physical Sciences — Mechanics and Motion (Paper 1, Term 3)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phys10_common import (  # noqa: E402
    APP,
    COMP,
    EVAL,
    REC,
    Phys10Bank,
    fmt_num,
    fmt_qty,
    memo,
    numeric_distractors,
)

bank = Phys10Bank(
    filename="paper1_physci10_mechanics_motion.json",
    prefix="physci10_mech",
    topic_name="Mechanics and Motion",
    paper="Paper 1",
    term=3,
    default_seed=105,
)

# ---------------------------------------------------------------------------
# EASY (Recall / Comprehension)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Vectors and Scalars", REC)
def easy_vector_vs_scalar(rng):
    scalars = ["distance", "speed", "mass", "time", "energy", "temperature", "volume"]
    vectors = ["displacement", "velocity", "acceleration", "force", "weight"]
    ask_vector = rng.choice([True, False])
    if ask_vector:
        ans = rng.choice(vectors)
        pool = rng.sample(scalars, 6)
        return {
            "q": f"In mechanics, physical quantities are classified as either scalars or vectors. Identify the vector quantity from the options below: {', '.join(pool + [ans])}.",
            "a": ans.capitalize(),
            "wrongs": [s.capitalize() for s in pool],
            "memo": memo(
                "Definition: A vector quantity has both magnitude and direction; a scalar has magnitude only.",
                f"Classify: {', '.join(pool)} have magnitude only (scalars); {ans} requires both magnitude and direction.",
                f"Identify: {ans.capitalize()} is a vector.",
                f"Answer: {ans.capitalize()}.",
            ),
        }
    ans = rng.choice(scalars)
    pool = rng.sample(vectors, 5)
    # Need 6 distractors: add one more vector phrase
    wrongs = [v.capitalize() for v in pool] + ["Resultant displacement", "Average velocity"]
    return {
        "q": f"A learner lists the following mechanics quantities: {', '.join(pool + [ans])}. Which one is a scalar quantity?",
        "a": ans.capitalize(),
        "wrongs": wrongs[:6],
        "memo": memo(
            "Definition: A scalar quantity has magnitude only and no direction.",
            f"Classify: {', '.join(pool)} are vectors (magnitude + direction); {ans} has magnitude only.",
            f"Identify: {ans.capitalize()} is a scalar.",
            f"Answer: {ans.capitalize()}.",
        ),
    }


@bank.archetype("easy", "Vectors and Scalars", REC)
def easy_1d_resultant_vector(rng):
    f1 = rng.randint(5, 45)
    f2 = rng.randint(3, 40)
    if f1 == f2:
        f2 += 4
    same_dir = rng.choice([True, False])
    d1 = rng.choice(["east", "right", "north"])
    opp_map = {"east": "west", "right": "left", "north": "south"}
    d2 = d1 if same_dir else opp_map[d1]
    if same_dir:
        res = f1 + f2
        res_dir = d1
        op_txt = f"{f1} + {f2}"
    else:
        res = abs(f1 - f2)
        res_dir = d1 if f1 > f2 else d2
        op_txt = f"{max(f1, f2)} - {min(f1, f2)}"
    return {
        "q": f"Two forces act along the same straight line on a crate: ${f1}\\text{{ N}}$ {d1} and ${f2}\\text{{ N}}$ {d2}. Calculate the resultant force on the crate.",
        "a": f"${res}\\text{{ N}}$ {res_dir}",
        "wrongs": [
            f"${res}\\text{{ N}}$ {opp_map[res_dir] if res_dir in opp_map else d1}",
            f"${f1 + f2 if not same_dir else abs(f1 - f2)}\\text{{ N}}$ {res_dir}",
            f"${f1 + f2 if not same_dir else abs(f1 - f2)}\\text{{ N}}$ {opp_map[res_dir] if res_dir in opp_map else d1}",
            f"${f1}\\text{{ N}}$ {d1}",
            f"${f2}\\text{{ N}}$ {d2}",
            f"${res * 2}\\text{{ N}}$ {res_dir}",
        ],
        "memo": memo(
            f"Given: $\\vec{{F}}_1 = {f1}\\text{{ N}}$ {d1}, $\\vec{{F}}_2 = {f2}\\text{{ N}}$ {d2}.",
            "1D Vector addition: Add magnitudes in the same direction; subtract opposite directions.",
            f"Calculate: $F_{{\\text{{net}}}} = {op_txt} = {res}\\text{{ N}}$ {res_dir}.",
            f"Answer: ${res}\\text{{ N}}$ {res_dir}.",
        ),
    }


@bank.archetype("easy", "Distance and Displacement", COMP)
def easy_distance_vs_displacement(rng):
    d_east = rng.randint(15, 80)
    d_west = rng.randint(5, d_east - 3)
    tot_dist = d_east + d_west
    disp = d_east - d_west
    ask_disp = rng.choice([True, False])
    dir1, dir2 = rng.choice([("east", "west"), ("north", "south"), ("right", "left")])
    if ask_disp:
        return {
            "q": f"A runner jogs ${d_east}\\text{{ m}}$ {dir1} along a straight track and then turns around and jogs ${d_west}\\text{{ m}}$ {dir2}. What is the runner's net displacement?",
            "a": f"${disp}\\text{{ m}}$ {dir1}",
            "wrongs": [
                f"${tot_dist}\\text{{ m}}$ {dir1}",
                f"${disp}\\text{{ m}}$ {dir2}",
                f"${tot_dist}\\text{{ m}}$ {dir2}",
                f"${d_east}\\text{{ m}}$ {dir1}",
                f"${d_west}\\text{{ m}}$ {dir2}",
                f"${disp * 2}\\text{{ m}}$ {dir1}",
            ],
            "memo": memo(
                f"Given: $\\Delta x_1 = +{d_east}\\text{{ m}}$ ({dir1}), $\\Delta x_2 = -{d_west}\\text{{ m}}$ ({dir2}).",
                "Definition: Displacement is the straight-line change in position from start to finish.",
                f"Calculate: $\\Delta x = {d_east} - {d_west} = {disp}\\text{{ m}}$ {dir1}.",
                f"Answer: ${disp}\\text{{ m}}$ {dir1}.",
            ),
        }
    return {
        "q": f"A cyclist rides ${d_east}\\text{{ m}}$ {dir1} along a straight road and then turns around and rides ${d_west}\\text{{ m}}$ {dir2}. What is the total distance travelled?",
        "a": fmt_qty(tot_dist, "m", dp=0),
        "wrongs": numeric_distractors(tot_dist, "m", rng, extras=[disp, d_east, d_west, tot_dist * 2, tot_dist / 2.0], dp=0),
        "memo": memo(
            f"Given: Segments of ${d_east}\\text{{ m}}$ and ${d_west}\\text{{ m}}$.",
            "Definition: Distance is the total path length travelled regardless of direction.",
            f"Calculate: $\\text{{Distance}} = {d_east} + {d_west}$.",
            f"Answer: ${tot_dist}\\text{{ m}}$.",
        ),
    }


@bank.archetype("easy", "Speed, Velocity and Acceleration", REC)
def easy_avg_velocity_or_accel(rng):
    if rng.choice([True, False]):
        v = rng.randint(3, 25)
        t = rng.randint(4, 20)
        dx = v * t
        return {
            "q": f"A car travels ${dx}\\text{{ m}}$ due east in ${t}\\text{{ s}}$. Calculate its average velocity.",
            "a": f"${v}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ east",
            "wrongs": [
                f"${v}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ west",
                f"${fmt_num(dx * t)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ east",
                f"${fmt_num(t / dx, 3)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ east",
                f"${v * 2}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ east",
                f"${fmt_num(v / 2.0)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ east",
                f"${dx}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ east",
            ],
            "memo": memo(
                f"Given: $\\Delta x = {dx}\\text{{ m}}$ east, $\\Delta t = {t}\\text{{ s}}$.",
                "Formula: $\\vec{v}_{\\text{av}} = \\frac{\\Delta \\vec{x}}{\\Delta t}$.",
                f"Substitute: $v_{{\\text{{av}}}} = \\frac{{{dx}}}{{{t}}}$.",
                f"Answer: ${v}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ east.",
            ),
        }
    vi = rng.randint(2, 12)
    a = rng.randint(2, 6)
    t = rng.randint(3, 10)
    vf = vi + a * t
    return {
        "q": f"A sprinter accelerates uniformly from ${vi}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ to ${vf}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ in ${t}\\text{{ s}}$. Calculate the magnitude of the sprinter's acceleration.",
        "a": fmt_qty(a, "m\\cdot s^{-2}"),
        "wrongs": numeric_distractors(a, "m\\cdot s^{-2}", rng, extras=[vf / t, (vf + vi) / t, a * 2, a / 2.0]),
        "memo": memo(
            f"Given: $v_i = {vi}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, $v_f = {vf}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, $\\Delta t = {t}\\text{{ s}}$.",
            "Formula: $a = \\frac{v_f - v_i}{\\Delta t}$.",
            f"Substitute: $a = \\frac{{{vf} - {vi}}}{{{t}}}$.",
            f"Answer: $a = {a}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Comprehension / Analysis & Application)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Equations of Motion", APP, weight=3.5)
def med_kinematics_displacement_or_vf(rng):
    vi = rng.choice([0, 2, 4, 5, 6, 8, 10, 12])
    a = rng.choice([1, 2, 3, 4, 5])
    t = rng.choice([2, 3, 4, 5, 6, 8, 10])
    dx = vi * t + 0.5 * a * t * t
    vf = vi + a * t
    if rng.choice([True, False]):
        return {
            "q": f"A taxi starts with an initial velocity of ${vi}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ and accelerates uniformly at ${a}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$ for ${t}\\text{{ s}}$ along a straight road. Calculate the displacement of the taxi.",
            "a": fmt_qty(dx, "m"),
            "wrongs": numeric_distractors(dx, "m", rng, extras=[vi * t + a * t * t, 0.5 * a * t * t if vi > 0 else a * t * t, vf * t, dx * 2]),
            "memo": memo(
                f"Given: $v_i = {vi}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, $a = {a}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$, $\\Delta t = {t}\\text{{ s}}$.",
                "Formula: $\\Delta x = v_i\\Delta t + \\frac{1}{2}a\\Delta t^2$.",
                f"Substitute: $\\Delta x = ({vi})({t}) + \\frac{{1}}{{2}}({a})({t})^2$.",
                f"Answer: $\\Delta x = {fmt_num(dx)}\\text{{ m}}$.",
            ),
        }
    return {
        "q": f"A train moving at ${vi}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ accelerates uniformly at ${a}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$ over a displacement of ${fmt_num(dx)}\\text{{ m}}$. Calculate its final velocity.",
        "a": fmt_qty(vf, "m\\cdot s^{-1}"),
        "wrongs": numeric_distractors(vf, "m\\cdot s^{-1}", rng, extras=[vf * vf, vi + a * dx, vf * 2, vf / 2.0]),
        "memo": memo(
            f"Given: $v_i = {vi}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, $a = {a}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$, $\\Delta x = {fmt_num(dx)}\\text{{ m}}$.",
            "Formula: $v_f^2 = v_i^2 + 2a\\Delta x$.",
            f"Substitute: $v_f^2 = {vi}^2 + 2({a})({fmt_num(dx)}) = {fmt_num(vf * vf)}$.",
            f"Answer: $v_f = {vf}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
        ),
    }


@bank.archetype("medium", "Graphs of Motion", APP, visual=True)
def med_vt_graph_accel_or_disp(rng):
    t1 = rng.choice([2, 3, 4, 5, 6])
    t2 = t1 + rng.choice([3, 4, 5, 6])
    v_top = rng.choice([6, 8, 10, 12, 15, 18, 20, 24])
    pts = [[0, 0], [t1, v_top], [t2, v_top]]
    ask_disp = rng.choice([True, False])
    if ask_disp:
        disp = 0.5 * t1 * v_top + (t2 - t1) * v_top
        return {
            "q": f"A velocity-time ($v$-$t$) graph for a car starting from rest shows its velocity increasing uniformly from $0$ to ${v_top}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ in ${t1}\\text{{ s}}$, then remaining constant at ${v_top}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ until $t = {t2}\\text{{ s}}$. Calculate the total displacement from $t = 0$ to $t = {t2}\\text{{ s}}$.",
            "a": fmt_qty(disp, "m"),
            "wrongs": numeric_distractors(disp, "m", rng, extras=[v_top * t2, 0.5 * v_top * t2, 0.5 * t1 * v_top, disp * 2]),
            "memo": memo(
                f"Given: Triangle from $0$ to ${t1}\\text{{ s}}$ ($v = {v_top}$); rectangle from ${t1}$ to ${t2}\\text{{ s}}$.",
                "Graph rule: Displacement equals the area under the $v$-$t$ graph.",
                f"Calculate: $\\Delta x = \\frac{{1}}{{2}}({t1})({v_top}) + ({t2 - t1})({v_top})$.",
                f"Answer: $\\Delta x = {fmt_num(disp)}\\text{{ m}}$.",
            ),
            "diagram": {"type": "motion_graph_1d", "kind": "vt", "points": pts, "title": "Velocity vs Time Graph"},
        }
    acc = v_top / t1
    return {
        "q": f"A velocity-time ($v$-$t$) graph shows an object's velocity increasing uniformly from $0$ to ${v_top}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ between $t = 0\\text{{ s}}$ and $t = {t1}\\text{{ s}}$, then staying constant until $t = {t2}\\text{{ s}}$. Calculate the acceleration during the first ${t1}\\text{{ s}}$.",
        "a": fmt_qty(acc, "m\\cdot s^{-2}"),
        "wrongs": numeric_distractors(acc, "m\\cdot s^{-2}", rng, extras=[v_top / t2, 0.5 * t1 * v_top, t1 / v_top, acc * 2]),
        "memo": memo(
            f"Given: $(0; 0)$ to $({t1}; {v_top})$ on a $v$-$t$ graph.",
            "Graph rule: Acceleration equals the gradient of the $v$-$t$ graph: $a = \\frac{\\Delta v}{\\Delta t}$.",
            f"Substitute: $a = \\frac{{{v_top} - 0}}{{{t1} - 0}}$.",
            f"Answer: $a = {fmt_num(acc)}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$.",
        ),
        "diagram": {"type": "motion_graph_1d", "kind": "vt", "points": pts, "title": "Velocity vs Time Graph"},
    }


@bank.archetype("medium", "Speed, Velocity and Acceleration", COMP, weight=3.0)
def med_kmh_to_ms_braking(rng):
    v_kmh = rng.choice([36, 54, 72, 90, 108, 126, 144])
    v_ms = v_kmh / 3.6
    t_stop = rng.choice([2, 3, 4, 5, 6, 8, 10])
    dx = 0.5 * v_ms * t_stop
    return {
        "q": f"A bakkie travelling at ${v_kmh}\\text{{ km}}\\cdot\\text{{h}}^{{-1}}$ brakes uniformly to rest in ${t_stop}\\text{{ s}}$. Calculate the stopping distance.",
        "a": fmt_qty(dx, "m"),
        "wrongs": numeric_distractors(dx, "m", rng, extras=[v_ms * t_stop, 0.5 * v_kmh * t_stop, dx * 2, dx / 2.0]),
        "memo": memo(
            f"Given: $v_i = \\frac{{{v_kmh}}}{{3.6}} = {fmt_num(v_ms)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, $v_f = 0$, $\\Delta t = {t_stop}\\text{{ s}}$.",
            "Formula: $\\Delta x = \\left(\\frac{v_i + v_f}{2}\\right)\\Delta t$.",
            f"Substitute: $\\Delta x = \\left(\\frac{{{fmt_num(v_ms)} + 0}}{{2}}\\right)({t_stop})$.",
            f"Answer: $\\Delta x = {fmt_num(dx)}\\text{{ m}}$.",
        ),
    }


@bank.archetype("medium", "Graphs of Motion", COMP, visual=True)
def med_xt_graph_velocity(rng):
    t1 = rng.choice([2, 3, 4, 5])
    t2 = t1 + rng.choice([2, 3, 4])
    x1 = rng.choice([8, 10, 12, 15, 16, 18, 20, 24, 30])
    v1 = x1 / t1
    return {
        "q": f"A position-time ($x$-$t$) graph shows an object moving uniformly from $x = 0\\text{{ m}}$ at $t = 0\\text{{ s}}$ to $x = {x1}\\text{{ m}}$ at $t = {t1}\\text{{ s}}$, and then remaining stationary until $t = {t2}\\text{{ s}}$. What is its velocity during the first ${t1}\\text{{ s}}$?",
        "a": fmt_qty(v1, "m\\cdot s^{-1}"),
        "wrongs": numeric_distractors(v1, "m\\cdot s^{-1}", rng, extras=[x1 / t2, x1 * t1, 0.5 * x1 * t1, v1 * 2]),
        "memo": memo(
            f"Given: $(0; 0)$ to $({t1}; {x1})$ on an $x$-$t$ graph.",
            "Graph rule: Velocity equals the gradient of the $x$-$t$ graph: $v = \\frac{\\Delta x}{\\Delta t}$.",
            f"Substitute: $v = \\frac{{{x1} - 0}}{{{t1} - 0}}$.",
            f"Answer: $v = {fmt_num(v1)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
        ),
        "diagram": {"type": "motion_graph_1d", "kind": "xt", "points": [[0, 0], [t1, x1], [t2, x1]], "title": "Position vs Time Graph"},
    }


# ---------------------------------------------------------------------------
# HARD (Analysis & Application / Evaluation & Synthesis)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Equations of Motion", APP)
def hard_reaction_time_plus_braking(rng):
    v_kmh = rng.choice([54, 72, 90, 108])
    v_ms = v_kmh / 3.6
    t_react = rng.choice([0.5, 0.6, 0.8, 1.0, 1.2])
    a_mag = rng.choice([3.0, 4.0, 5.0, 6.0])
    d_react = v_ms * t_react
    d_brake = (v_ms * v_ms) / (2.0 * a_mag)
    d_tot = d_react + d_brake
    return {
        "q": f"A driver travelling at ${v_kmh}\\text{{ km}}\\cdot\\text{{h}}^{{-1}}$ spots a hazard and takes ${fmt_num(t_react)}\\text{{ s}}$ (reaction time, constant velocity) before applying the brakes. The car then decelerates uniformly at ${fmt_num(a_mag)}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$ until stopping. Calculate the total stopping distance.",
        "a": fmt_qty(d_tot, "m"),
        "wrongs": numeric_distractors(
            d_tot, "m", rng,
            extras=[d_brake, d_react, v_ms * t_react + v_ms * v_ms / a_mag, d_tot * 2, d_tot / 2.0],
        ),
        "memo": memo(
            f"Given: $v_i = \\frac{{{v_kmh}}}{{3.6}} = {fmt_num(v_ms)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, $t_{{\\text{{react}}}} = {fmt_num(t_react)}\\text{{ s}}$, $a = -{fmt_num(a_mag)}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$.",
            "Two stages: $\\Delta x_1 = v_i t_{\\text{react}}$ and $\\Delta x_2 = \\frac{v_f^2 - v_i^2}{2a}$.",
            f"Calculate: $\\Delta x_1 = {fmt_num(d_react)}\\text{{ m}}$, $\\Delta x_2 = \\frac{{0 - {fmt_num(v_ms)}^2}}{{2(-{fmt_num(a_mag)})}} = {fmt_num(d_brake)}\\text{{ m}}$.",
            f"Answer: $\\Delta x_{{\\text{{total}}}} = {fmt_num(d_react)} + {fmt_num(d_brake)} = {fmt_num(d_tot)}\\text{{ m}}$.",
        ),
    }


@bank.archetype("hard", "Graphs of Motion", APP, visual=True)
def hard_vt_three_segment_avg_vel(rng):
    t1 = rng.choice([2, 3, 4])
    dt2 = rng.choice([3, 4, 5, 6])
    dt3 = rng.choice([2, 3, 4])
    t2 = t1 + dt2
    t3 = t2 + dt3
    v_top = rng.choice([6, 8, 10, 12, 15, 16, 18, 20])
    disp = 0.5 * t1 * v_top + dt2 * v_top + 0.5 * dt3 * v_top
    v_avg = disp / t3
    pts = [[0, 0], [t1, v_top], [t2, v_top], [t3, 0]]
    return {
        "q": f"A train's $v$-$t$ graph consists of three linear stages: accelerating from $0$ to ${v_top}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ over $t = 0\\text{{–}}{t1}\\text{{ s}}$, cruising at ${v_top}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ from $t = {t1}\\text{{–}}{t2}\\text{{ s}}$, and braking uniformly to rest at $t = {t3}\\text{{ s}}$. Calculate the train's average velocity over the entire ${t3}\\text{{ s}}$ trip.",
        "a": fmt_qty(v_avg, "m\\cdot s^{-1}"),
        "wrongs": numeric_distractors(
            v_avg, "m\\cdot s^{-1}", rng,
            extras=[disp, v_top / 2.0, v_top, (v_top * dt2) / t3, v_avg * 2],
        ),
        "memo": memo(
            f"Given: Trapezium $v$-$t$ graph with parallel sides ${t3}\\text{{ s}}$ and ${dt2}\\text{{ s}}$, height ${v_top}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
            "Formulas: $\\Delta x = \\text{Area} = \\frac{1}{2}(t_3 + \\Delta t_2)v_{{\\text{{max}}}}$ and $v_{{\\text{{av}}}} = \\frac{\\Delta x}{t_3}$.",
            f"Calculate: $\\Delta x = \\frac{{1}}{{2}}({t3} + {dt2})({v_top}) = {fmt_num(disp)}\\text{{ m}}$, $v_{{\\text{{av}}}} = \\frac{{{fmt_num(disp)}}}{{{t3}}}$.",
            f"Answer: $v_{{\\text{{av}}}} = {fmt_num(v_avg)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
        ),
        "diagram": {"type": "motion_graph_1d", "kind": "vt", "points": pts, "title": "Train Velocity vs Time"},
    }


@bank.archetype("hard", "Equations of Motion", EVAL)
def hard_two_vehicles_meeting(rng):
    # Vehicle A starts from rest with accel a; Vehicle B is d ahead moving at constant v_b? Or A catches B from behind:
    # A starts at x=0, v_i=0, accel=a; B starts at x=0 at same instant? No, B passes at constant v_b when A starts from rest:
    # 0.5 * a * t^2 = v_b * t => t = 2 * v_b / a
    a = rng.choice([2, 3, 4, 5, 6])
    t_meet = rng.choice([4, 6, 8, 10, 12])
    v_b = 0.5 * a * t_meet
    x_meet = v_b * t_meet
    ask_dist = rng.choice([True, False])
    if ask_dist:
        return {
            "q": f"Car B passes a stationary patrol car A at a constant velocity of ${fmt_num(v_b)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. At that exact instant ($t = 0\\text{{ s}}$), car A starts from rest and accelerates uniformly at ${a}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$ in the same direction. How far does car A travel before catching up with car B?",
            "a": fmt_qty(x_meet, "m"),
            "wrongs": numeric_distractors(x_meet, "m", rng, extras=[x_meet / 2.0, x_meet * 2.0, t_meet, v_b * a]),
            "memo": memo(
                f"Given: Car A ($v_i = 0, a = {a}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$); Car B ($v_B = {fmt_num(v_b)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$).",
                "Condition to catch up: $\\Delta x_A = \\Delta x_B \\Rightarrow \\frac{1}{2}at^2 = v_B t$.",
                f"Calculate: $t = \\frac{{2v_B}}{{a}} = \\frac{{2({fmt_num(v_b)})}}{{{a}}} = {t_meet}\\text{{ s}}$, then $\\Delta x = ({fmt_num(v_b)})({t_meet})$.",
                f"Answer: $\\Delta x = {fmt_num(x_meet)}\\text{{ m}}$.",
            ),
        }
    return {
        "q": f"A truck passes a stationary motorcycle at a constant velocity of ${fmt_num(v_b)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. At that exact instant, the motorcycle starts from rest and accelerates uniformly at ${a}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$ in the same direction. How long does it take the motorcycle to catch up with the truck?",
        "a": fmt_qty(t_meet, "s"),
        "wrongs": numeric_distractors(t_meet, "s", rng, extras=[t_meet / 2.0, t_meet * 2.0, x_meet, v_b / a]),
        "memo": memo(
            f"Given: Motorcycle ($v_i = 0, a = {a}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$); Truck ($v = {fmt_num(v_b)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$).",
            "Condition to catch up: $\\frac{1}{2}at^2 = v_B t \\Rightarrow t = \\frac{2v_B}{a}$.",
            f"Substitute: $t = \\frac{{2({fmt_num(v_b)})}}{{{a}}}$.",
            f"Answer: $t = {t_meet}\\text{{ s}}$.",
        ),
    }


@bank.archetype("hard", "Graphs of Motion", EVAL)
def hard_graph_correspondence(rng):
    v_val = rng.choice([4, 6, 8, 10, 12])
    a_val = rng.choice([2, 3, 4])
    t_val = rng.choice([4, 5, 6])
    cases = [
        (
            f"An object moves with constant positive acceleration of ${a_val}\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$ starting from rest for ${t_val}\\text{{ s}}$. How do its $x$-$t$, $v$-$t$, and $a$-$t$ graphs appear?",
            "$x$-$t$ is a curve with increasing gradient; $v$-$t$ is a straight line with positive gradient; $a$-$t$ is a horizontal line above zero.",
            [
                "$x$-$t$ is a horizontal line; $v$-$t$ is a straight line; $a$-$t$ is a curve.",
                "$x$-$t$ is a straight line with positive gradient; $v$-$t$ is a horizontal line; $a$-$t$ is zero.",
                "$x$-$t$ is a curve; $v$-$t$ is a horizontal line; $a$-$t$ is a straight line with positive gradient.",
                "$x$-$t$, $v$-$t$, and $a$-$t$ are all straight lines passing through the origin with positive gradient.",
                "$x$-$t$ is a curve with decreasing gradient; $v$-$t$ slopes downward; $a$-$t$ is negative.",
                "$x$-$t$ is a straight line; $v$-$t$ is a parabola; $a$-$t$ is a horizontal line.",
            ],
        ),
        (
            f"An object moves at a constant velocity of $+{v_val}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ for ${t_val}\\text{{ s}}$. How do its $x$-$t$, $v$-$t$, and $a$-$t$ graphs appear?",
            "$x$-$t$ is a straight line with positive gradient; $v$-$t$ is a horizontal line above zero; $a$-$t$ lies on the zero axis.",
            [
                "$x$-$t$ is a horizontal line; $v$-$t$ is a straight line with positive gradient; $a$-$t$ is zero.",
                "$x$-$t$ is a curve; $v$-$t$ is a horizontal line; $a$-$t$ is a horizontal line above zero.",
                "$x$-$t$ is a straight line; $v$-$t$ lies on the zero axis; $a$-$t$ is a horizontal line.",
                "$x$-$t$ is a parabola; $v$-$t$ is a straight line; $a$-$t$ is constant and positive.",
                "$x$-$t$ has zero gradient; $v$-$t$ has positive gradient; $a$-$t$ has positive gradient.",
                "$x$-$t$ slopes downward; $v$-$t$ is positive; $a$-$t$ is positive.",
            ],
        ),
    ]
    q_txt, a_txt, wrongs = rng.choice(cases)
    return {
        "q": q_txt,
        "a": a_txt,
        "wrongs": wrongs,
        "memo": memo(
            "Concept: Relationships between $x$-$t$, $v$-$t$, and $a$-$t$ graphs.",
            "Rules: Gradient of $x$-$t$ gives $v$; gradient of $v$-$t$ gives $a$.",
            f"Apply: {a_txt}",
            f"Answer: {a_txt}",
        ),
    }


if __name__ == "__main__":
    bank.save()
