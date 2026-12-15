"""Grade 10 Physical Sciences — Mechanical Energy (Paper 1, Term 4)."""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phys10_common import (  # noqa: E402
    APP,
    COMP,
    EVAL,
    G_ACCEL,
    REC,
    Phys10Bank,
    fmt_num,
    fmt_qty,
    memo,
    numeric_distractors,
)

bank = Phys10Bank(
    filename="paper1_physci10_mechanical_energy.json",
    prefix="physci10_energy",
    topic_name="Mechanical Energy",
    paper="Paper 1",
    term=4,
    default_seed=106,
)

# ---------------------------------------------------------------------------
# EASY (Recall / Comprehension)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Gravitational Potential Energy", REC)
def easy_ep_mgh(rng):
    m = rng.choice([1.5, 2, 2.5, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 40, 50, 60])
    h = rng.choice([1.5, 2, 2.5, 3, 4, 5, 6, 8, 10, 12, 15, 20])
    ep = m * G_ACCEL * h
    obj = rng.choice(["rock", "crate", "book", "brick", "bag of cement", "steel ball"])
    return {
        "q": f"A ${fmt_num(m)}\\text{{ kg}}$ {obj} is lifted to a height of ${fmt_num(h)}\\text{{ m}}$ above the ground. Calculate its gravitational potential energy ($g = 9.8\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$).",
        "a": fmt_qty(ep, "J"),
        "wrongs": numeric_distractors(ep, "J", rng, extras=[m * h, 0.5 * m * h * h, ep * 2, ep / 2.0, m * G_ACCEL / h]),
        "memo": memo(
            f"Given: $m = {fmt_num(m)}\\text{{ kg}}$, $h = {fmt_num(h)}\\text{{ m}}$, $g = 9.8\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$.",
            "Formula: $E_p = mgh$.",
            f"Substitute: $E_p = ({fmt_num(m)})(9.8)({fmt_num(h)})$.",
            f"Answer: $E_p = {fmt_num(ep)}\\text{{ J}}$.",
        ),
    }


@bank.archetype("easy", "Kinetic Energy", REC)
def easy_ek_half_mv2(rng):
    m, obj = rng.choice([
        (0.16, "cricket ball"),
        (rng.choice([2, 3, 4, 5, 6, 8, 10]), rng.choice(["trolley", "crate", "toy car"])),
        (rng.choice([12, 15, 20, 50, 80, 100]), rng.choice(["cyclist", "runner", "skateboarder"])),
    ])
    v = rng.choice([2, 3, 4, 5, 6, 8, 10, 12, 15, 20])
    ek = 0.5 * m * v * v
    return {
        "q": f"A ${m}\\text{{ kg}}$ {obj} moves at a speed of ${v}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. Calculate its kinetic energy.",
        "a": fmt_qty(ek, "J"),
        "wrongs": numeric_distractors(ek, "J", rng, extras=[m * v * v, 0.5 * m * v, m * v, ek * 2, ek / 2.0]),
        "memo": memo(
            f"Given: $m = {m}\\text{{ kg}}$, $v = {v}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
            "Formula: $E_k = \\frac{1}{2}mv^2$.",
            f"Substitute: $E_k = \\frac{{1}}{{2}}({m})({v})^2$.",
            f"Answer: $E_k = {fmt_num(ek)}\\text{{ J}}$.",
        ),
    }


@bank.archetype("easy", "Total Mechanical Energy", REC)
def easy_total_mechanical_energy(rng):
    m = rng.choice([2, 3, 4, 5, 6, 8, 10])
    h = rng.choice([2, 4, 5, 6, 8, 10, 12, 15])
    v = rng.choice([2, 4, 6, 8, 10, 12])
    ep = m * G_ACCEL * h
    ek = 0.5 * m * v * v
    em = ep + ek
    return {
        "q": f"A ${m}\\text{{ kg}}$ bird flies at a height of ${h}\\text{{ m}}$ above the ground with a speed of ${v}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. Calculate its total mechanical energy ($g = 9.8\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$).",
        "a": fmt_qty(em, "J"),
        "wrongs": numeric_distractors(em, "J", rng, extras=[ep, ek, abs(ep - ek), ep + m * v * v, em * 2]),
        "memo": memo(
            f"Given: $m = {m}\\text{{ kg}}$, $h = {h}\\text{{ m}}$, $v = {v}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
            "Formula: $E_M = E_p + E_k = mgh + \\frac{1}{2}mv^2$.",
            f"Calculate: $E_p = {fmt_num(ep)}\\text{{ J}}$, $E_k = {fmt_num(ek)}\\text{{ J}}$, $E_M = {fmt_num(ep)} + {fmt_num(ek)}$.",
            f"Answer: $E_M = {fmt_num(em)}\\text{{ J}}$.",
        ),
    }


@bank.archetype("easy", "Conservation of Mechanical Energy", COMP)
def easy_conservation_condition(rng):
    prompts = [
        (
            "Under what condition is the total mechanical energy of a falling object conserved?",
            "When the system is isolated (no air resistance or friction acts on the object).",
            [
                "Only when the object falls at constant velocity.",
                "When air resistance equals the weight of the object.",
                "Only when the object has a mass greater than 1 kg.",
                "When kinetic energy and potential energy remain equal throughout the fall.",
                "Only when the object moves horizontally.",
                "Total mechanical energy is always conserved even with large friction.",
            ],
        ),
        (
            "A roller-coaster car rolls down a frictionless track from rest at the top of a hill. Which statement best describes the energy transformation?",
            "Gravitational potential energy is converted into kinetic energy while total mechanical energy remains constant.",
            [
                "Kinetic energy is converted into gravitational potential energy.",
                "Total mechanical energy increases as the car speeds up.",
                "Gravitational potential energy is destroyed as the height decreases.",
                "Kinetic energy remains zero until the car reaches the bottom.",
                "Both potential energy and kinetic energy increase together.",
                "Total mechanical energy decreases because height is lost.",
            ],
        ),
    ]
    q_txt, a_txt, wrongs = rng.choice(prompts)
    return {
        "q": q_txt,
        "a": a_txt,
        "wrongs": wrongs,
        "memo": memo(
            "Principle of Conservation of Mechanical Energy (Grade 10 CAPS).",
            "Statement: The total mechanical energy ($E_M = E_p + E_k$) in an isolated system remains constant.",
            f"Apply: {a_txt}",
            f"Answer: {a_txt}",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Comprehension / Analysis & Application)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Conservation of Mechanical Energy", APP, weight=2.5)
def med_dropped_speed_at_bottom(rng):
    m = rng.choice([1.5, 2, 3, 4, 5, 8, 10, 12])
    h = rng.choice([2.5, 4.0, 5.0, 7.5, 10.0, 12.5, 15.0, 18.0, 20.0, 25.0, 30.0])
    v = math.sqrt(2.0 * G_ACCEL * h)
    obj = rng.choice(["stone", "metal ball", "apple", "parcel", "wrench"])
    return {
        "q": f"A ${fmt_num(m)}\\text{{ kg}}$ {obj} is dropped from rest from a height of ${fmt_num(h)}\\text{{ m}}$ above the ground. Assuming air resistance is negligible, calculate its speed just before hitting the ground ($g = 9.8\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$).",
        "a": fmt_qty(v, "m\\cdot s^{-1}"),
        "wrongs": numeric_distractors(v, "m\\cdot s^{-1}", rng, extras=[2 * G_ACCEL * h, math.sqrt(G_ACCEL * h), G_ACCEL * h, v * 2, v / 2.0]),
        "memo": memo(
            f"Given: $h_i = {fmt_num(h)}\\text{{ m}}$, $v_i = 0$, $h_f = 0$, $g = 9.8\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$.",
            "Conservation of $E_M$: $mgh_i + 0 = 0 + \\frac{1}{2}mv_f^2 \\Rightarrow v_f = \\sqrt{2gh_i}$.",
            f"Substitute: $v_f = \\sqrt{{2(9.8)({fmt_num(h)})}}$.",
            f"Answer: $v_f = {fmt_num(v)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
        ),
    }


@bank.archetype("medium", "Conservation of Mechanical Energy", APP, weight=2.5)
def med_thrown_up_max_height(rng):
    m = rng.choice([0.5, 1, 2, 3, 4, 5])
    v = rng.choice([4, 5, 6, 7, 8, 10, 12, 14, 15, 16, 18, 20])
    h = (v * v) / (2.0 * G_ACCEL)
    return {
        "q": f"A ${fmt_num(m)}\\text{{ kg}}$ ball is thrown vertically upwards from the ground with a speed of ${v}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. Ignoring air resistance, calculate the maximum height reached by the ball ($g = 9.8\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$).",
        "a": fmt_qty(h, "m"),
        "wrongs": numeric_distractors(h, "m", rng, extras=[v / G_ACCEL, (v * v) / G_ACCEL, 2.0 * G_ACCEL * v, h * 2, h / 2.0]),
        "memo": memo(
            f"Given: $v_i = {v}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, $h_i = 0$, $v_f = 0$ at maximum height.",
            "Conservation of $E_M$: $\\frac{1}{2}mv_i^2 = mgh_{{\\text{{max}}}} \\Rightarrow h_{{\\text{{max}}}} = \\frac{v_i^2}{2g}$.",
            f"Substitute: $h_{{\\text{{max}}}} = \\frac{{{v}^2}}{{2(9.8)}}$.",
            f"Answer: $h_{{\\text{{max}}}} = {fmt_num(h)}\\text{{ m}}$.",
        ),
    }


@bank.archetype("medium", "Roller-Coaster and Pendulum Energy", APP, visual=True)
def med_track_speed_at_h2(rng):
    m = rng.choice([2, 4, 5, 10, 20, 40, 50])
    h1 = rng.choice([12, 15, 18, 20, 24, 25, 30])
    h2 = rng.choice([2, 4, 5, 6, 8, 10])
    if h2 >= h1:
        return None
    v2 = math.sqrt(2.0 * G_ACCEL * (h1 - h2))
    return {
        "q": f"A ${m}\\text{{ kg}}$ cart starts from rest at point A at a height of ${h1}\\text{{ m}}$ on a frictionless track and rolls down to point B at a height of ${h2}\\text{{ m}}$. Calculate the speed of the cart at point B ($g = 9.8\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$).",
        "a": fmt_qty(v2, "m\\cdot s^{-1}"),
        "wrongs": numeric_distractors(
            v2, "m\\cdot s^{-1}", rng,
            extras=[math.sqrt(2.0 * G_ACCEL * h1), math.sqrt(2.0 * G_ACCEL * h2), 2.0 * G_ACCEL * (h1 - h2), v2 * 2],
        ),
        "memo": memo(
            f"Given: $h_1 = {h1}\\text{{ m}}$, $v_1 = 0$, $h_2 = {h2}\\text{{ m}}$, frictionless track.",
            "Conservation of $E_M$: $mgh_1 = mgh_2 + \\frac{1}{2}mv_2^2 \\Rightarrow v_2 = \\sqrt{2g(h_1 - h_2)}$.",
            f"Substitute: $v_2 = \\sqrt{{2(9.8)({h1} - {h2})}}$.",
            f"Answer: $v_2 = {fmt_num(v2)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
        ),
        "diagram": {"type": "work_energy_track", "h1": h1, "h2": h2, "mass": m},
    }


@bank.archetype("medium", "Kinetic Energy", COMP)
def med_ek_scaling_factor(rng):
    m_scale = rng.choice([1, 2, 3])
    v_scale = rng.choice([2, 3, 4])
    if m_scale == 1 and v_scale == 1:
        v_scale = 2
    factor = m_scale * v_scale * v_scale
    m_txt = "unchanged" if m_scale == 1 else f"multiplied by ${m_scale}$"
    return {
        "q": f"The mass of a moving trolley is {m_txt} and its speed is multiplied by ${v_scale}$. By what factor does its kinetic energy change?",
        "a": f"Increases by a factor of ${factor}$",
        "wrongs": [
            f"Increases by a factor of ${m_scale * v_scale}$",
            f"Increases by a factor of ${v_scale}$",
            f"Increases by a factor of ${m_scale + v_scale}$",
            f"Increases by a factor of ${factor * 2}$",
            f"Decreases by a factor of ${factor}$",
            "Remains unchanged",
        ],
        "memo": memo(
            f"Given: $m' = {m_scale}m$, $v' = {v_scale}v$.",
            "Formula: $E_k = \\frac{1}{2}mv^2$.",
            f"Substitute: $E_k' = \\frac{{1}}{{2}}({m_scale}m)({v_scale}v)^2 = {factor} E_k$.",
            f"Answer: Increases by a factor of ${factor}$.",
        ),
    }


@bank.archetype("medium", "Gravitational Potential Energy", APP, weight=2.5)
def med_find_height_or_speed_from_energy(rng):
    if rng.choice([True, False]):
        m = rng.choice([2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25])
        h = rng.choice([2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25])
        ep = m * G_ACCEL * h
        obj = rng.choice(["crate", "backpack", "tool box", "block", "bucket"])
        return {
            "q": f"A ${m}\\text{{ kg}}$ {obj} has ${fmt_num(ep)}\\text{{ J}}$ of gravitational potential energy relative to the floor. Calculate its height above the floor ($g = 9.8\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$).",
            "a": fmt_qty(h, "m"),
            "wrongs": numeric_distractors(h, "m", rng, extras=[ep / m, ep / G_ACCEL, h * 2, h / 2.0]),
            "memo": memo(
                f"Given: $m = {m}\\text{{ kg}}$, $E_p = {fmt_num(ep)}\\text{{ J}}$, $g = 9.8\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$.",
                "Formula: $E_p = mgh \\Rightarrow h = \\frac{E_p}{mg}$.",
                f"Substitute: $h = \\frac{{{fmt_num(ep)}}}{{({m})(9.8)}}$.",
                f"Answer: $h = {h}\\text{{ m}}$.",
            ),
        }
    m = rng.choice([2, 4, 5, 8, 10, 12, 16, 20])
    v = rng.choice([3, 4, 5, 6, 8, 10, 12, 15])
    ek = 0.5 * m * v * v
    obj = rng.choice(["trolley", "cart", "ball", "puck", "scooter"])
    return {
        "q": f"A ${m}\\text{{ kg}}$ {obj} has ${fmt_num(ek)}\\text{{ J}}$ of kinetic energy. Calculate the speed of the {obj}.",
        "a": fmt_qty(v, "m\\cdot s^{-1}"),
        "wrongs": numeric_distractors(v, "m\\cdot s^{-1}", rng, extras=[v * v, 2 * ek / m, ek / m, v * 2, v / 2.0]),
        "memo": memo(
            f"Given: $m = {m}\\text{{ kg}}$, $E_k = {fmt_num(ek)}\\text{{ J}}$.",
            "Formula: $E_k = \\frac{1}{2}mv^2 \\Rightarrow v = \\sqrt{\\frac{2E_k}{m}}$.",
            f"Substitute: $v = \\sqrt{{\\frac{{2({fmt_num(ek)})}}{{{m}}}}}$.",
            f"Answer: $v = {v}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Analysis & Application / Evaluation & Synthesis)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Conservation of Mechanical Energy", APP)
def hard_height_where_ek_multiple_of_ep(rng):
    h_start = rng.choice([12, 15, 18, 20, 24, 30, 36, 40, 45, 50, 60])
    # Find height h where E_k = k * E_p => (k + 1) * E_p = E_M = mgh_start => h = h_start / (k + 1)
    k = rng.choice([1, 2, 3, 4, 5])
    h_ans = h_start / (k + 1.0)
    desc = "equal to its gravitational potential energy ($E_k = E_p$)" if k == 1 else f"${k}$ times its gravitational potential energy ($E_k = {k}E_p$)"
    return {
        "q": f"A ball is released from rest at a height of ${h_start}\\text{{ m}}$ above the ground in the absence of air resistance. At what height above the ground is its kinetic energy {desc}?",
        "a": fmt_qty(h_ans, "m"),
        "wrongs": numeric_distractors(h_ans, "m", rng, extras=[h_start / k if k > 0 else h_start, h_start - h_ans, h_start / 2.0, h_ans * 2]),
        "memo": memo(
            f"Given: $h_0 = {h_start}\\text{{ m}}$, $v_0 = 0$, $E_k = {k}E_p$.",
            "Conservation of $E_M$: $E_p + E_k = mgh_0 \\Rightarrow E_p + {k}E_p = mgh_0$.".replace("{k}", str(k)),
            f"Simplify: $({k + 1})mgh = mgh_0 \\Rightarrow h = \\frac{{{h_start}}}{{{k + 1}}}$.",
            f"Answer: $h = {fmt_num(h_ans)}\\text{{ m}}$.",
        ),
    }


@bank.archetype("hard", "Roller-Coaster and Pendulum Energy", APP, visual=True)
def hard_track_nonzero_initial_speed(rng):
    m = rng.choice([2, 4, 5, 10, 20, 50])
    h1 = rng.choice([10, 12, 15, 18, 20, 25])
    h2 = rng.choice([2, 3, 4, 5, 6, 8])
    if h2 >= h1:
        return None
    v1 = rng.choice([2, 3, 4, 5, 6, 8, 10])
    v2 = math.sqrt(v1 * v1 + 2.0 * G_ACCEL * (h1 - h2))
    return {
        "q": f"A ${m}\\text{{ kg}}$ sled passes point A at a height of ${h1}\\text{{ m}}$ with a speed of ${v1}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ on a frictionless slope. Calculate its speed at point B at a lower height of ${h2}\\text{{ m}}$ ($g = 9.8\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$).",
        "a": fmt_qty(v2, "m\\cdot s^{-1}"),
        "wrongs": numeric_distractors(
            v2, "m\\cdot s^{-1}", rng,
            extras=[math.sqrt(2.0 * G_ACCEL * (h1 - h2)), v1 + math.sqrt(2.0 * G_ACCEL * (h1 - h2)), v2 * 2, v2 / 2.0],
        ),
        "memo": memo(
            f"Given: $h_1 = {h1}\\text{{ m}}$, $v_1 = {v1}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, $h_2 = {h2}\\text{{ m}}$.",
            "Conservation of $E_M$: $mgh_1 + \\frac{1}{2}mv_1^2 = mgh_2 + \\frac{1}{2}mv_2^2$.",
            f"Solve for $v_2$: $v_2 = \\sqrt{{{v1}^2 + 2(9.8)({h1} - {h2})}}$.",
            f"Answer: $v_2 = {fmt_num(v2)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
        ),
        "diagram": {"type": "work_energy_track", "h1": h1, "h2": h2, "mass": m},
    }


@bank.archetype("hard", "Conservation of Mechanical Energy", EVAL)
def hard_evaluate_conservation_from_data(rng):
    m = rng.choice([2, 4, 5, 8, 10])
    h1 = rng.choice([10, 12, 15, 20])
    v1 = 0
    h2 = rng.choice([2, 4, 5])
    conserved = rng.choice([True, False])
    v2_ideal = math.sqrt(2.0 * G_ACCEL * (h1 - h2))
    if conserved:
        v2 = round(v2_ideal, 2)
        em1 = m * G_ACCEL * h1
        em2 = m * G_ACCEL * h2 + 0.5 * m * v2 * v2
        return {
            "q": f"A ${m}\\text{{ kg}}$ block starts from rest at height ${h1}\\text{{ m}}$ and slides down a ramp to height ${h2}\\text{{ m}}$, where its measured speed is ${fmt_num(v2)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. Determine whether mechanical energy is conserved ($g = 9.8\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$).",
            "a": f"Yes, mechanical energy is conserved ($E_{{M1}} \\approx E_{{M2}} \\approx {fmt_num(em1)}\\text{{ J}}$).",
            "wrongs": [
                "No, mechanical energy is lost to friction because speed increased.",
                "No, because potential energy decreased while kinetic energy increased.",
                "No, mechanical energy increased because the block accelerated.",
                "Yes, because $E_p$ and $E_k$ are equal at height 2 m.",
                "Cannot be determined without knowing the angle of the ramp.",
                "No, because $E_{{M2}}$ is half of $E_{{M1}}$.",
            ],
            "memo": memo(
                f"Given: $m = {m}\\text{{ kg}}$, $h_1 = {h1}\\text{{ m}}$ ($v_1 = 0$), $h_2 = {h2}\\text{{ m}}$ ($v_2 = {fmt_num(v2)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$).",
                "Check $E_M$: $E_{{M1}} = mgh_1$ and $E_{{M2}} = mgh_2 + \\frac{1}{2}mv_2^2$.",
                f"Calculate: $E_{{M1}} = {fmt_num(em1)}\\text{{ J}}$ and $E_{{M2}} = {fmt_num(em2)}\\text{{ J}}$.",
                f"Answer: Yes, mechanical energy is conserved ($E_{{M1}} \\approx E_{{M2}} \\approx {fmt_num(em1)}\\text{{ J}}$).",
            ),
        }
    v2 = round(v2_ideal * rng.choice([0.6, 0.7, 0.75]), 2)
    em1 = m * G_ACCEL * h1
    em2 = m * G_ACCEL * h2 + 0.5 * m * v2 * v2
    lost = em1 - em2
    return {
        "q": f"A ${m}\\text{{ kg}}$ block slides from rest at height ${h1}\\text{{ m}}$ down a rough ramp to height ${h2}\\text{{ m}}$, where its measured speed is ${fmt_num(v2)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. Calculate the mechanical energy lost to friction ($g = 9.8\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$).",
        "a": fmt_qty(lost, "J"),
        "wrongs": numeric_distractors(lost, "J", rng, extras=[em1, em2, em1 + em2, lost * 2, lost / 2.0]),
        "memo": memo(
            f"Given: $m = {m}\\text{{ kg}}$, $h_1 = {h1}\\text{{ m}}$, $h_2 = {h2}\\text{{ m}}$, $v_2 = {fmt_num(v2)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
            "Formula: $E_{{\\text{{lost}}}} = E_{{M1}} - E_{{M2}} = mgh_1 - (mgh_2 + \\frac{1}{2}mv_2^2)$.",
            f"Calculate: $E_{{M1}} = {fmt_num(em1)}\\text{{ J}}$, $E_{{M2}} = {fmt_num(em2)}\\text{{ J}}$, $E_{{\\text{{lost}}}} = {fmt_num(em1)} - {fmt_num(em2)}$.",
            f"Answer: $E_{{\\text{{lost}}}} = {fmt_num(lost)}\\text{{ J}}$.",
        ),
    }


@bank.archetype("hard", "Total Mechanical Energy", APP)
def hard_find_unknown_mass_from_em(rng):
    m = rng.choice([2, 3, 4, 5, 6, 8, 10, 12, 15, 20])
    h = rng.choice([2, 3, 4, 5, 6, 8, 10])
    v = rng.choice([2, 4, 6, 8, 10])
    em = m * (G_ACCEL * h + 0.5 * v * v)
    return {
        "q": f"An object at a height of ${h}\\text{{ m}}$ moves at ${v}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ and has a total mechanical energy of ${fmt_num(em)}\\text{{ J}}$. Calculate the mass of the object ($g = 9.8\\text{{ m}}\\cdot\\text{{s}}^{{-2}}$).",
        "a": fmt_qty(m, "kg"),
        "wrongs": numeric_distractors(m, "kg", rng, extras=[em / (G_ACCEL * h), em / (0.5 * v * v), m * 2, m / 2.0]),
        "memo": memo(
            f"Given: $h = {h}\\text{{ m}}$, $v = {v}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, $E_M = {fmt_num(em)}\\text{{ J}}$.",
            "Formula: $E_M = m(gh + \\frac{1}{2}v^2) \\Rightarrow m = \\frac{E_M}{gh + \\frac{1}{2}v^2}$.",
            f"Substitute: $m = \\frac{{{fmt_num(em)}}}{{(9.8)({h}) + 0.5({v})^2}}$.",
            f"Answer: $m = {m}\\text{{ kg}}$.",
        ),
    }


if __name__ == "__main__":
    bank.save()
