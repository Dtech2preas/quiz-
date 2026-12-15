"""Grade 10 Physical Sciences — Electric Circuits (Paper 1, Term 2)."""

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
    filename="paper1_physci10_electric_circuits.json",
    prefix="physci10_circ",
    topic_name="Electric Circuits",
    paper="Paper 1",
    term=2,
    default_seed=104,
)

# ---------------------------------------------------------------------------
# EASY (Recall / Comprehension)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Potential Difference and Current", REC)
def easy_v_eq_w_over_q(rng):
    find_v = rng.choice([True, False])
    Q = rng.choice([2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25])
    V = rng.choice([1.5, 3, 4.5, 6, 9, 12, 15, 18, 24])
    W = V * Q
    if find_v:
        return {
            "q": f"A battery transfers ${fmt_num(W)}\\text{{ J}}$ of energy to ${Q}\\text{{ C}}$ of charge passing through a resistor. Calculate the potential difference across the resistor.",
            "a": fmt_qty(V, "V"),
            "wrongs": numeric_distractors(V, "V", rng, extras=[W * Q, Q / W, V * 2, V / 2]),
            "memo": memo(
                f"Given: $W = {fmt_num(W)}\\text{{ J}}$, $Q = {Q}\\text{{ C}}$.",
                "Formula: $V = \\frac{W}{Q}$.",
                f"Substitute: $V = \\frac{{{fmt_num(W)}}}{{{Q}}}$.",
                f"Answer: $V = {fmt_num(V)}\\text{{ V}}$.",
            ),
        }
    return {
        "q": f"A cell maintains a potential difference of ${fmt_num(V)}\\text{{ V}}$ across a lamp. How much electrical energy is transferred when ${Q}\\text{{ C}}$ of charge flows through the lamp?",
        "a": fmt_qty(W, "J"),
        "wrongs": numeric_distractors(W, "J", rng, extras=[V / Q, Q / V, W * 2, W / 2]),
        "memo": memo(
            f"Given: $V = {fmt_num(V)}\\text{{ V}}$, $Q = {Q}\\text{{ C}}$.",
            "Formula: $W = VQ$.",
            f"Substitute: $W = ({fmt_num(V)})({Q})$.",
            f"Answer: $W = {fmt_num(W)}\\text{{ J}}$.",
        ),
    }


@bank.archetype("easy", "Potential Difference and Current", REC)
def easy_i_eq_q_over_t(rng):
    I = rng.choice([0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0])
    t = rng.choice([4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50])
    Q = I * t
    if rng.choice([True, False]):
        return {
            "q": f"A charge of ${fmt_num(Q)}\\text{{ C}}$ passes a point in a conductor in ${t}\\text{{ s}}$. Calculate the electric current in the conductor.",
            "a": fmt_qty(I, "A"),
            "wrongs": numeric_distractors(I, "A", rng, extras=[Q * t, t / Q, I * 2, I / 2]),
            "memo": memo(
                f"Given: $Q = {fmt_num(Q)}\\text{{ C}}$, $\\Delta t = {t}\\text{{ s}}$.",
                "Formula: $I = \\frac{Q}{\\Delta t}$.",
                f"Substitute: $I = \\frac{{{fmt_num(Q)}}}{{{t}}}$.",
                f"Answer: $I = {fmt_num(I)}\\text{{ A}}$.",
            ),
        }
    return {
        "q": f"A steady current of ${fmt_num(I)}\\text{{ A}}$ flows through a circuit for ${t}\\text{{ s}}$. Calculate the total charge that passes a point in the circuit.",
        "a": fmt_qty(Q, "C"),
        "wrongs": numeric_distractors(Q, "C", rng, extras=[I / t, t / I, Q * 2, Q / 2]),
        "memo": memo(
            f"Given: $I = {fmt_num(I)}\\text{{ A}}$, $\\Delta t = {t}\\text{{ s}}$.",
            "Formula: $Q = I\\Delta t$.",
            f"Substitute: $Q = ({fmt_num(I)})({t})$.",
            f"Answer: $Q = {fmt_num(Q)}\\text{{ C}}$.",
        ),
    }


@bank.archetype("easy", "Series Circuits", REC, visual=True)
def easy_series_total_resistance(rng):
    r1 = rng.randint(2, 18)
    r2 = rng.randint(2, 18)
    r3 = rng.choice([0, 2, 4, 5, 6, 8, 10])
    v = rng.choice([6, 9, 12, 18, 24])
    if r3 == 0:
        rt = r1 + r2
        return {
            "q": f"Two resistors of $R_1 = {r1}\\text{{ }}\\Omega$ and $R_2 = {r2}\\text{{ }}\\Omega$ are connected in series to a ${v}\\text{{ V}}$ battery. Calculate the total resistance of the circuit.",
            "a": fmt_qty(rt, "\\Omega"),
            "wrongs": numeric_distractors(rt, "\\Omega", rng, extras=[(r1 * r2) / (r1 + r2), abs(r1 - r2), r1 * r2, rt * 2]),
            "memo": memo(
                f"Given: $R_1 = {r1}\\text{{ }}\\Omega$, $R_2 = {r2}\\text{{ }}\\Omega$ in series.",
                "Formula: $R_s = R_1 + R_2$.",
                f"Substitute: $R_s = {r1} + {r2}$.",
                f"Answer: $R_s = {rt}\\text{{ }}\\Omega$.",
            ),
            "diagram": {"type": "circuit", "config": "series", "battery": v, "r1": r1, "r2": r2},
        }
    rt = r1 + r2 + r3
    return {
        "q": f"Three resistors of ${r1}\\text{{ }}\\Omega$, ${r2}\\text{{ }}\\Omega$, and ${r3}\\text{{ }}\\Omega$ are connected in series. Calculate their equivalent resistance.",
        "a": fmt_qty(rt, "\\Omega"),
        "wrongs": numeric_distractors(rt, "\\Omega", rng, extras=[r1 + r2, r2 + r3, rt / 3.0, rt * 2]),
        "memo": memo(
            f"Given: $R_1 = {r1}\\text{{ }}\\Omega$, $R_2 = {r2}\\text{{ }}\\Omega$, $R_3 = {r3}\\text{{ }}\\Omega$ in series.",
            "Formula: $R_s = R_1 + R_2 + R_3$.",
            f"Substitute: $R_s = {r1} + {r2} + {r3}$.",
            f"Answer: $R_s = {rt}\\text{{ }}\\Omega$.",
        ),
    }


@bank.archetype("easy", "Measuring Instruments and Rules", COMP)
def easy_meter_connections(rng):
    items = [
        (
            "How must an ammeter and a voltmeter be connected to measure the current through and potential difference across a resistor?",
            "Ammeter in series; voltmeter in parallel.",
            [
                "Ammeter in parallel; voltmeter in series.",
                "Both the ammeter and voltmeter in series.",
                "Both the ammeter and voltmeter in parallel.",
                "Ammeter across the battery; voltmeter in series with the switch.",
                "Ammeter in parallel with high resistance; voltmeter in series with low resistance.",
                "Neither meter requires a closed circuit to measure current.",
            ],
        ),
        (
            "In a series circuit containing two different resistors $R_1$ and $R_2$, how does the current through $R_1$ compare to the current through $R_2$?",
            "The current is the same through both resistors.",
            [
                "The larger resistor carries a larger current.",
                "The smaller resistor carries all the current.",
                "Current is divided equally only if $R_1 = R_2$.",
                "Current decreases after passing through each resistor.",
                "The current through $R_1$ is always double the current through $R_2$.",
                "Current only flows through the first resistor.",
            ],
        ),
        (
            "Two resistors $R_1$ and $R_2$ ($R_1 \\neq R_2$) are connected in parallel across a battery. Which quantity is identical for both resistors?",
            "The potential difference across each resistor.",
            [
                "The current through each resistor.",
                "The charge passing through each resistor per second.",
                "The resistance of each branch.",
                "The drift speed of electrons in each branch.",
                "Both the current and potential difference are split equally.",
                "Neither potential difference nor current is shared.",
            ],
        ),
    ]
    q_txt, a_txt, wrongs = rng.choice(items)
    context = rng.choice(["In a Grade 10 laboratory circuit,", "During a practical investigation,", "In an electrical circuit,"])
    return {
        "q": f"{context} {q_txt[0].lower() + q_txt[1:]}",
        "a": a_txt,
        "wrongs": wrongs,
        "memo": memo(
            "Concept: Grade 10 CAPS series/parallel circuit rules and meter connections.",
            "Rules: Ammeters connect in series (same current in series); voltmeters connect in parallel (same potential difference across parallel branches).",
            f"Apply: {a_txt}",
            f"Answer: {a_txt}",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Comprehension / Analysis & Application)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Parallel Circuits", APP, visual=True)
def med_parallel_equivalent_resistance(rng):
    pairs = [
        (3, 6, 2), (4, 4, 2), (6, 6, 3), (4, 12, 3), (6, 12, 4),
        (10, 10, 5), (5, 20, 4), (6, 30, 5), (8, 8, 4), (12, 12, 6),
        (12, 24, 8), (10, 15, 6), (15, 30, 10), (20, 20, 10), (18, 9, 6),
    ]
    r1, r2, rp = rng.choice(pairs)
    v = rng.choice([6, 9, 12, 18, 24])
    return {
        "q": f"Two resistors of $R_1 = {r1}\\text{{ }}\\Omega$ and $R_2 = {r2}\\text{{ }}\\Omega$ are connected in parallel across a ${v}\\text{{ V}}$ battery. Calculate the equivalent (total) resistance of the parallel combination.",
        "a": fmt_qty(rp, "\\Omega"),
        "wrongs": numeric_distractors(rp, "\\Omega", rng, extras=[r1 + r2, (r1 + r2) / 2.0, 1.0 / rp, rp * 2, abs(r1 - r2)]),
        "memo": memo(
            f"Given: $R_1 = {r1}\\text{{ }}\\Omega$, $R_2 = {r2}\\text{{ }}\\Omega$ in parallel.",
            "Formula: $\\frac{1}{R_p} = \\frac{1}{R_1} + \\frac{1}{R_2}$.",
            f"Substitute: $\\frac{{1}}{{R_p}} = \\frac{{1}}{{{r1}}} + \\frac{{1}}{{{r2}}} = \\frac{{{r1 + r2}}}{{{r1 * r2}}}$.",
            f"Answer: $R_p = {rp}\\text{{ }}\\Omega$.",
        ),
        "diagram": {"type": "circuit", "config": "parallel", "battery": v, "r1": r1, "r2": r2},
    }


@bank.archetype("medium", "Series Circuits", APP, visual=True)
def med_series_current_and_v_drop(rng):
    r1 = rng.randint(2, 10)
    r2 = rng.randint(2, 10)
    i_curr = rng.choice([0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0])
    v_tot = i_curr * (r1 + r2)
    v1 = i_curr * r1
    ask_r1 = rng.choice([True, False])
    target_r = r1 if ask_r1 else r2
    target_v = v1 if ask_r1 else i_curr * r2
    label = "R_1" if ask_r1 else "R_2"
    return {
        "q": f"Resistors $R_1 = {r1}\\text{{ }}\\Omega$ and $R_2 = {r2}\\text{{ }}\\Omega$ are connected in series to a ${fmt_num(v_tot)}\\text{{ V}}$ battery. Calculate the potential difference across ${label}$.",
        "a": fmt_qty(target_v, "V"),
        "wrongs": numeric_distractors(target_v, "V", rng, extras=[v_tot, i_curr, v_tot / 2.0, i_curr * abs(r1 - r2), target_v * 2]),
        "memo": memo(
            f"Given: $R_1 = {r1}\\text{{ }}\\Omega$, $R_2 = {r2}\\text{{ }}\\Omega$ in series, $V_{{\\text{{total}}}} = {fmt_num(v_tot)}\\text{{ V}}$.",
            "Formulas: $R_s = R_1 + R_2$, $I = \\frac{V}{R_s}$, $V_{{\\text{{res}}}} = I R_{{\\text{{res}}}}$.",
            f"Calculate: $R_s = {r1 + r2}\\text{{ }}\\Omega$, $I = \\frac{{{fmt_num(v_tot)}}}{{{r1 + r2}}} = {fmt_num(i_curr)}\\text{{ A}}$, $V = ({fmt_num(i_curr)})({target_r})$.",
            f"Answer: $V = {fmt_num(target_v)}\\text{{ V}}$.",
        ),
        "diagram": {"type": "circuit", "config": "series", "battery": v_tot, "r1": r1, "r2": r2},
    }


@bank.archetype("medium", "Potential Difference and Current", APP)
def med_charge_in_minutes(rng):
    I = rng.choice([0.5, 1.2, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0])
    mins = rng.choice([1, 2, 3, 4, 5, 6, 8, 10, 12, 15])
    t_sec = mins * 60
    Q = I * t_sec
    return {
        "q": f"An electric heater draws a steady current of ${fmt_num(I)}\\text{{ A}}$ for ${mins}\\text{{ {'minute' if mins == 1 else 'minutes'}}}$. Calculate the total charge that flows through the heater.",
        "a": fmt_qty(Q, "C"),
        "wrongs": numeric_distractors(Q, "C", rng, extras=[I * mins, I / t_sec, Q / 60.0, Q * 2, Q / 2]),
        "memo": memo(
            f"Given: $I = {fmt_num(I)}\\text{{ A}}$, $\\Delta t = {mins}\\text{{ min}} = {t_sec}\\text{{ s}}$.",
            "Formula: $Q = I\\Delta t$.",
            f"Substitute: $Q = ({fmt_num(I)})({t_sec})$.",
            f"Answer: $Q = {fmt_num(Q)}\\text{{ C}}$.",
        ),
    }


@bank.archetype("medium", "Parallel Circuits", APP, visual=True)
def med_parallel_total_current(rng):
    pairs = [(4, 4, 2), (6, 6, 3), (3, 6, 2), (4, 12, 3), (6, 12, 4), (10, 15, 6), (12, 24, 8)]
    r1, r2, rp = rng.choice(pairs)
    v = rng.choice([6, 12, 18, 24, 36])
    i_tot = v / rp
    return {
        "q": f"Two resistors $R_1 = {r1}\\text{{ }}\\Omega$ and $R_2 = {r2}\\text{{ }}\\Omega$ are connected in parallel across a ${v}\\text{{ V}}$ battery. Calculate the total current drawn from the battery.",
        "a": fmt_qty(i_tot, "A"),
        "wrongs": numeric_distractors(i_tot, "A", rng, extras=[v / (r1 + r2), v / r1, v / r2, i_tot * 2, i_tot / 2]),
        "memo": memo(
            f"Given: $R_1 = {r1}\\text{{ }}\\Omega$, $R_2 = {r2}\\text{{ }}\\Omega$ in parallel, $V = {v}\\text{{ V}}$.",
            "Formulas: $\\frac{1}{R_p} = \\frac{1}{R_1} + \\frac{1}{R_2}$ and $I = \\frac{V}{R_p}$.",
            f"Calculate: $R_p = {rp}\\text{{ }}\\Omega$, $I = \\frac{{{v}}}{{{rp}}}$.",
            f"Answer: $I = {fmt_num(i_tot)}\\text{{ A}}$.",
        ),
        "diagram": {"type": "circuit", "config": "parallel", "battery": v, "r1": r1, "r2": r2},
    }


# ---------------------------------------------------------------------------
# HARD (Analysis & Application / Evaluation & Synthesis)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Combined Series-Parallel Circuits", APP)
def hard_mixed_circuit_total_current(rng):
    par_pairs = [(4, 4, 2), (6, 6, 3), (3, 6, 2), (4, 12, 3), (6, 12, 4), (10, 15, 6)]
    r1, r2, rp = rng.choice(par_pairs)
    rs = rng.randint(1, 8)
    r_tot = rs + rp
    i_tot = rng.choice([1.0, 1.5, 2.0, 2.5, 3.0, 4.0])
    v_bat = i_tot * r_tot
    return {
        "q": f"A ${rs}\\text{{ }}\\Omega$ resistor is connected in series with a parallel combination of ${r1}\\text{{ }}\\Omega$ and ${r2}\\text{{ }}\\Omega$ resistors. The circuit is powered by a ${fmt_num(v_bat)}\\text{{ V}}$ battery. Calculate the total current in the circuit.",
        "a": fmt_qty(i_tot, "A"),
        "wrongs": numeric_distractors(
            i_tot, "A", rng,
            extras=[v_bat / (rs + r1 + r2), v_bat / rp, v_bat / rs, i_tot * 2, i_tot / 2],
        ),
        "memo": memo(
            f"Given: $R_s = {rs}\\text{{ }}\\Omega$ in series with $({r1}\\text{{ }}\\Omega \\parallel {r2}\\text{{ }}\\Omega)$, $V = {fmt_num(v_bat)}\\text{{ V}}$.",
            "Formulas: $\\frac{1}{R_p} = \\frac{1}{R_1} + \\frac{1}{R_2}$, $R_{\\text{total}} = R_s + R_p$, $I = \\frac{V}{R_{\\text{total}}}$.",
            f"Calculate: $R_p = {rp}\\text{{ }}\\Omega$, $R_{{\\text{{total}}}} = {rs} + {rp} = {r_tot}\\text{{ }}\\Omega$, $I = \\frac{{{fmt_num(v_bat)}}}{{{r_tot}}}$.",
            f"Answer: $I = {fmt_num(i_tot)}\\text{{ A}}$.",
        ),
    }


@bank.archetype("hard", "Combined Series-Parallel Circuits", APP)
def hard_parallel_branch_current_in_mixed(rng):
    par_pairs = [(3, 6, 2), (4, 12, 3), (6, 12, 4), (10, 15, 6), (12, 24, 8)]
    r1, r2, rp = rng.choice(par_pairs)
    rs = rng.randint(2, 8)
    r_tot = rs + rp
    i_tot = rng.choice([1.5, 2.0, 3.0, 4.0, 5.0])
    v_bat = i_tot * r_tot
    v_par = i_tot * rp
    i1 = v_par / r1
    return {
        "q": f"A ${rs}\\text{{ }}\\Omega$ resistor is connected in series with a parallel pair of $R_1 = {r1}\\text{{ }}\\Omega$ and $R_2 = {r2}\\text{{ }}\\Omega$ across a ${fmt_num(v_bat)}\\text{{ V}}$ battery. Calculate the current passing through the ${r1}\\text{{ }}\\Omega$ resistor.",
        "a": fmt_qty(i1, "A"),
        "wrongs": numeric_distractors(
            i1, "A", rng,
            extras=[i_tot, v_par / r2, v_bat / r1, i_tot / 2.0, i1 * 2],
        ),
        "memo": memo(
            f"Given: $R_s = {rs}\\text{{ }}\\Omega$, $R_1 = {r1}\\text{{ }}\\Omega \\parallel R_2 = {r2}\\text{{ }}\\Omega$, $V = {fmt_num(v_bat)}\\text{{ V}}$.",
            "Steps: Find $R_p$, $R_{{\\text{{total}}}}$, $I_{{\\text{{total}}}}$, then $V_p = I_{{\\text{{total}}}} R_p$ and $I_1 = \\frac{V_p}{R_1}$.",
            f"Calculate: $R_p = {rp}\\text{{ }}\\Omega$, $R_{{\\text{{total}}}} = {r_tot}\\text{{ }}\\Omega$, $I_{{\\text{{total}}}} = {fmt_num(i_tot)}\\text{{ A}}$, $V_p = {fmt_num(v_par)}\\text{{ V}}$, $I_1 = \\frac{{{fmt_num(v_par)}}}{{{r1}}}$.",
            f"Answer: $I_1 = {fmt_num(i1)}\\text{{ A}}$.",
        ),
    }


@bank.archetype("hard", "Series and Parallel Analysis", EVAL)
def hard_switch_or_bulb_change(rng):
    scenario = rng.choice(["open_parallel", "close_parallel", "short_series", "add_series"])
    v_bat = rng.choice([6, 9, 12, 18, 24])
    if scenario == "open_parallel":
        return {
            "q": f"Two identical lamps $L_1$ and $L_2$ are connected in parallel across a ${v_bat}\\text{{ V}}$ battery with an ammeter $A$ in the main branch. If lamp $L_2$ burns out (creating an open branch), how do the total resistance and the ammeter reading $A$ change?",
            "a": "Total resistance increases and the ammeter reading decreases.",
            "wrongs": [
                "Total resistance decreases and the ammeter reading increases.",
                "Total resistance increases and the ammeter reading increases.",
                "Total resistance stays the same and the ammeter reading halves.",
                "Total resistance decreases and the ammeter reading drops to zero.",
                "Both total resistance and ammeter reading remain unchanged.",
                "Total resistance increases and lamp L1 becomes brighter.",
            ],
            "memo": memo(
                f"Given: Parallel lamps $L_1 \\parallel L_2$ across ${v_bat}\\text{{ V}}$; $L_2$ opens.",
                "Parallel resistance rule: Removing a parallel branch reduces the number of current paths, increasing $R_{{\\text{{total}}}}$.",
                "Ohm's law: With constant battery voltage $V$ and larger $R_{{\\text{{total}}}}$, $I = \\frac{V}{R_{{\\text{{total}}}}}$ decreases.",
                "Answer: Total resistance increases and the ammeter reading decreases.",
            ),
        }
    if scenario == "close_parallel":
        return {
            "q": f"Resistor $R_1$ is connected to a ${v_bat}\\text{{ V}}$ battery. A second resistor $R_2$ with a switch $S$ is connected in parallel with $R_1$. When switch $S$ is closed, what happens to the total resistance and total current from the battery?",
            "a": "Total resistance decreases and total current increases.",
            "wrongs": [
                "Total resistance increases and total current decreases.",
                "Total resistance increases and total current increases.",
                "Total resistance decreases and total current decreases.",
                "Total resistance stays the same and total current doubles.",
                "Total resistance drops to zero and current stops flowing.",
                "Total current stays constant because the battery voltage is fixed.",
            ],
            "memo": memo(
                f"Given: Closing switch $S$ adds $R_2$ in parallel with $R_1$ across ${v_bat}\\text{{ V}}$.",
                "Parallel rule: Adding a parallel branch creates an extra path for charge, reducing $R_{{\\text{{total}}}}$.",
                "Ohm's law: Since $V$ is constant and $R_{{\\text{{total}}}}$ decreases, $I_{{\\text{{total}}}} = \\frac{V}{R_{{\\text{{total}}}}}$ increases.",
                "Answer: Total resistance decreases and total current increases.",
            ),
        }
    if scenario == "add_series":
        return {
            "q": f"A ${v_bat}\\text{{ V}}$ battery is connected to a single resistor $R_1$. Another resistor $R_2$ is now inserted in series with $R_1$. How do the total resistance and the potential difference across $R_1$ change?",
            "a": "Total resistance increases and the potential difference across R1 decreases.",
            "wrongs": [
                "Total resistance decreases and the potential difference across R1 increases.",
                "Total resistance increases and the potential difference across R1 stays at the battery voltage.",
                "Total resistance increases and the potential difference across R1 increases.",
                "Total resistance stays the same and the current increases.",
                "Total resistance decreases and the potential difference across R1 decreases.",
                "Both total resistance and current increase.",
            ],
            "memo": memo(
                f"Given: Adding $R_2$ in series with $R_1$ across ${v_bat}\\text{{ V}}$.",
                "Series rule: $R_s = R_1 + R_2 > R_1$, so total current $I = \\frac{V}{R_s}$ decreases.",
                "Potential divider: $V_1 = I R_1$ decreases because $I$ decreased while $R_1$ stayed constant.",
                "Answer: Total resistance increases and the potential difference across R1 decreases.",
            ),
        }
    return {
        "q": f"In a series circuit with two identical resistors $R_1$ and $R_2$ connected to a ${v_bat}\\text{{ V}}$ battery, a connecting wire of zero resistance is placed in parallel across $R_2$ (short-circuiting $R_2$). What happens to the current in the circuit?",
        "a": "The current doubles because total resistance halves.",
        "wrongs": [
            "The current halves because total resistance doubles.",
            "The current drops to zero because the wire blocks $R_2$.",
            "The current stays the same because $R_1$ is unchanged.",
            "The current increases by half.",
            "The potential difference across $R_1$ drops to zero.",
            "The total resistance becomes infinite.",
        ],
        "memo": memo(
            f"Given: Identical $R_1 = R_2 = R$ in series across ${v_bat}\\text{{ V}}$; $R_2$ is short-circuited.",
            "Analysis: All current bypasses $R_2$ via the zero-resistance wire, so $R_{{\\text{{total}}}}$ drops from $2R$ to $R$.",
            "Ohm's law: $I = \\frac{V}{R}$ is double the original current $\\frac{V}{2R}$.",
            "Answer: The current doubles because total resistance halves.",
        ),
    }


@bank.archetype("hard", "Combined Series-Parallel Circuits", APP)
def hard_find_unknown_resistor(rng):
    r1 = rng.randint(2, 12)
    rx = rng.randint(3, 18)
    i_curr = rng.choice([0.5, 1.0, 1.5, 2.0, 2.5, 3.0])
    v_bat = i_curr * (r1 + rx)
    return {
        "q": f"A ${r1}\\text{{ }}\\Omega$ resistor is connected in series with an unknown resistor $R_x$ and a ${fmt_num(v_bat)}\\text{{ V}}$ battery. An ammeter in the circuit reads ${fmt_num(i_curr)}\\text{{ A}}$. Calculate the resistance $R_x$.",
        "a": fmt_qty(rx, "\\Omega"),
        "wrongs": numeric_distractors(
            rx, "\\Omega", rng,
            extras=[r1 + rx, v_bat / i_curr, rx * 2, rx / 2.0, r1],
        ),
        "memo": memo(
            f"Given: $R_1 = {r1}\\text{{ }}\\Omega$, $V = {fmt_num(v_bat)}\\text{{ V}}$, $I = {fmt_num(i_curr)}\\text{{ A}}$ in series.",
            "Formulas: $R_{\\text{total}} = \\frac{V}{I}$ and $R_x = R_{\\text{total}} - R_1$.",
            f"Calculate: $R_{{\\text{{total}}}} = \\frac{{{fmt_num(v_bat)}}}{{{fmt_num(i_curr)}}} = {fmt_num(r1 + rx)}\\text{{ }}\\Omega$, $R_x = {fmt_num(r1 + rx)} - {r1}$.",
            f"Answer: $R_x = {rx}\\text{{ }}\\Omega$.",
        ),
    }


if __name__ == "__main__":
    bank.save()
