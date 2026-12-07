"""Grade 12 Physical Sciences (Paper 1) — Electric Circuits generator."""

from __future__ import annotations

import json
import math
import os
import random
import time

from _physci_common import (
    get_target_counts,
    make_adder,
    phys_numeric_distractors,
    run_balanced_builders,
)

TOPIC_LABEL = "Electric Circuits"
APPLIANCES = ["electric kettle", "space heater", "geyser element", "toaster", "hair dryer", "hotplate"]


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 1")

    # ---------------- EASY ----------------
    def b_easy_equiv_r(r: random.Random) -> bool:
        r1 = r.randint(2, 24)
        r2 = r.randint(3, 24)
        is_parallel = r.random() < 0.65
        diag = {"type": "circuit", "config": {"battery": 12, "r1": r1, "r2": r2, "config": "parallel" if is_parallel else "series"}} if r.random() < 0.45 else None
        if is_parallel:
            req = (r1 * r2) / (r1 + r2)
            ans, wrongs = phys_numeric_distractors(
                req, unit=r"\text{ }\Omega", decimals=2,
                custom_vals=[float(r1 + r2), 1.0 / req, abs(r1 - r2) + 0.5, (r1 + r2) / 2.0],
            )
            q = f"Two resistors of $R_1 = {r1}\\text{{ }}\\Omega$ and $R_2 = {r2}\\text{{ }}\\Omega$ are connected in parallel. Calculate their equivalent resistance."
            exp = f"$\\frac{{1}}{{R_p}} = \\frac{{1}}{{{r1}}} + \\frac{{1}}{{{r2}}} \\implies R_p = \\frac{{{r1}\\times {r2}}}{{{r1}+{r2}}} = {req:.2f}\\text{{ }}\\Omega$."
        else:
            req = r1 + r2
            ans, wrongs = phys_numeric_distractors(
                req, unit=r"\text{ }\Omega", decimals=2,
                custom_vals=[(r1 * r2) / (r1 + r2), abs(r1 - r2) + 1.0, req * 2.0, req * 0.5],
            )
            q = f"Two resistors of $R_1 = {r1}\\text{{ }}\\Omega$ and $R_2 = {r2}\\text{{ }}\\Omega$ are connected in series. Calculate the total resistance."
            exp = f"$R_s = R_1 + R_2 = {r1} + {r2} = {req:.2f}\\text{{ }}\\Omega$."
        return add_q("easy", "Equivalent Resistance", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_easy_ohm_charge(r: random.Random) -> bool:
        if r.random() < 0.55:
            res = r.randint(4, 40)
            i_val = round(r.uniform(0.5, 6.0), 2)
            v_val = res * i_val
            ans, wrongs = phys_numeric_distractors(
                v_val, unit=r"\text{ V}", decimals=2,
                custom_vals=[res / i_val, i_val / res, res + i_val, v_val * 2.0],
            )
            q = f"A current of ${i_val:.2f}\\text{{ A}}$ flows through a ${res}\\text{{ }}\\Omega$ ohmic resistor. Calculate the potential difference across the resistor."
            exp = f"$V = IR = ({i_val:.2f})({res}) = {v_val:.2f}\\text{{ V}}$."
            return add_q("easy", "Ohm's Law", q, ans, wrongs, exp, "Knowledge / Comprehension")
        i_val = round(r.uniform(0.8, 8.5), 2)
        mins = r.randint(2, 18)
        t_sec = mins * 60.0
        q_charge = i_val * t_sec
        ans, wrongs = phys_numeric_distractors(
            q_charge, unit=r"\text{ C}", decimals=1,
            custom_vals=[i_val * mins, i_val * t_sec / 2.0, q_charge + i_val, q_charge * 0.5],
        )
        q = f"A constant current of ${i_val:.2f}\\text{{ A}}$ flows through a conductor for ${mins}\\text{{ min}}$. Calculate the total charge that passes a cross-section of the conductor."
        exp = f"$Q = I\\Delta t = ({i_val:.2f})({mins} \\times 60) = {q_charge:.1f}\\text{{ C}}$."
        return add_q("easy", "Charge and Current", q, ans, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_emf_lost(r: random.Random) -> bool:
        emf = round(r.choice([6.0, 9.0, 12.0, 15.0, 18.0, 24.0]) + r.choice([0.0, 0.5, 1.5]), 1)
        r_int = round(r.uniform(0.3, 2.5), 2)
        i_val = round(r.uniform(0.8, 3.8), 2)
        v_lost = i_val * r_int
        if v_lost >= emf - 1.5:
            return False
        v_ext = emf - v_lost
        diag = {"type": "circuit", "config": {"battery": emf, "internal_r": r_int, "r1": 4, "r2": 8, "config": "series"}} if r.random() < 0.4 else None
        if r.random() < 0.5:
            ans, wrongs = phys_numeric_distractors(
                v_ext, unit=r"\text{ V}", decimals=2,
                custom_vals=[emf + v_lost, emf, v_lost, emf - r_int],
            )
            q = (
                f"A battery of EMF ${emf:.1f}\\text{{ V}}$ and internal resistance ${r_int:.2f}\\text{{ }}\\Omega$ supplies a current of ${i_val:.2f}\\text{{ A}}$ to an external circuit. "
                f"Calculate the terminal potential difference across the battery."
            )
            exp = f"$V_{{\\text{{ext}}}} = \\varepsilon - Ir = {emf:.1f} - ({i_val:.2f})({r_int:.2f}) = {v_ext:.2f}\\text{{ V}}$."
        else:
            ans, wrongs = phys_numeric_distractors(
                v_lost, unit=r"\text{ V}", decimals=2,
                custom_vals=[emf, v_ext, i_val / r_int, r_int],
            )
            q = (
                f"A battery of EMF ${emf:.1f}\\text{{ V}}$ and internal resistance ${r_int:.2f}\\text{{ }}\\Omega$ delivers ${i_val:.2f}\\text{{ A}}$ to a circuit. "
                f"Calculate the 'lost volts' across the internal resistance."
            )
            exp = f"$V_{{\\text{{lost}}}} = Ir = ({i_val:.2f})({r_int:.2f}) = {v_lost:.2f}\\text{{ V}}$."
        return add_q("easy", "EMF and Internal Volts", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_easy_power_cost(r: random.Random) -> bool:
        if r.random() < 0.5:
            p_kw = round(r.uniform(1.2, 3.6), 1)
            hrs = round(r.uniform(1.5, 6.0), 1)
            tariff = round(r.uniform(2.10, 3.85), 2)
            cost = p_kw * hrs * tariff
            ans, wrongs = phys_numeric_distractors(
                cost, unit="", decimals=2,
                custom_vals=[p_kw * tariff, hrs * tariff, cost * 60.0, cost * 0.5],
                math_wrap=False,
            )
            ans = f"R {cost:.2f}"
            wrongs = [f"R {w}" for w in wrongs]
            q = (
                f"A ${p_kw:.1f}\\text{{ kW}}$ {r.choice(APPLIANCES)} operates for ${hrs:.1f}\\text{{ hours}}$. "
                f"If electricity costs R {tariff:.2f} per kWh, calculate the total cost of operating the appliance."
            )
            exp = f"Energy $= {p_kw:.1f} \\times {hrs:.1f} = {p_kw*hrs:.2f}\\text{{ kWh}}$. Cost $= {p_kw*hrs:.2f} \\times {tariff:.2f} = \\text{{R }}{cost:.2f}$."
        else:
            v = r.choice([12, 24, 110, 220, 230, 240])
            res = r.randint(8, 80)
            p = (v ** 2) / res
            ans, wrongs = phys_numeric_distractors(
                p, unit=r"\text{ W}", decimals=2,
                custom_vals=[v / res, v * res, (res ** 2) / v, 0.5 * p],
            )
            q = f"A ${res}\\text{{ }}\\Omega$ resistor is connected across a potential difference of ${v}\\text{{ V}}$. Calculate the electrical power dissipated in the resistor."
            exp = f"$P = \\frac{{V^2}}{{R}} = \\frac{{{v}^2}}{{{res}}} = {p:.2f}\\text{{ W}}$."
        return add_q("easy", "Electrical Power and Cost", q, ans, wrongs, exp, "Routine Procedures")

    # ---------------- MEDIUM ----------------
    def b_med_complete_parallel_internal(r: random.Random) -> bool:
        emf = round(r.uniform(9.0, 24.0), 1)
        r_int = round(r.uniform(0.4, 2.0), 1)
        r1 = r.randint(3, 18)
        r2 = r.randint(4, 20)
        r_ext = (r1 * r2) / (r1 + r2)
        i_tot = emf / (r_ext + r_int)
        v_ext = i_tot * r_ext
        i_branch1 = v_ext / r1
        diag = {"type": "circuit", "config": {"battery": emf, "internal_r": r_int, "r1": r1, "r2": r2, "config": "parallel"}}
        choice = r.choice(["itot", "vext", "ibranch"])
        if choice == "itot":
            ans, wrongs = phys_numeric_distractors(
                i_tot, unit=r"\text{ A}", decimals=2,
                custom_vals=[emf / r_ext, emf / (r1 + r2 + r_int), emf / r_int, i_tot * 0.5],
            )
            q = (
                f"In the parallel circuit shown, the battery has EMF $\\varepsilon = {emf:.1f}\\text{{ V}}$ and internal resistance $r = {r_int:.1f}\\text{{ }}\\Omega$. "
                f"The parallel resistors are $R_1 = {r1}\\text{{ }}\\Omega$ and $R_2 = {r2}\\text{{ }}\\Omega$. Calculate the reading on ammeter A (total current)."
            )
            exp = f"$R_p = \\frac{{{r1}\\times {r2}}}{{{r1}+{r2}}} = {r_ext:.2f}\\text{{ }}\\Omega$, $I = \\frac{{\\varepsilon}}{{R_p + r}} = \\frac{{{emf:.1f}}}{{{r_ext + r_int:.2f}}} = {i_tot:.2f}\\text{{ A}}$."
        elif choice == "vext":
            ans, wrongs = phys_numeric_distractors(
                v_ext, unit=r"\text{ V}", decimals=2,
                custom_vals=[emf, i_tot * r_int, emf * r_int / (r_ext + r_int), emf + i_tot * r_int],
            )
            q = (
                f"A battery ($\\varepsilon = {emf:.1f}\\text{{ V}}$, $r = {r_int:.1f}\\text{{ }}\\Omega$) is connected to two parallel resistors $R_1 = {r1}\\text{{ }}\\Omega$ and $R_2 = {r2}\\text{{ }}\\Omega$ as shown. "
                f"When switch S is closed, calculate the reading on voltmeter V across the battery."
            )
            exp = f"$R_p = {r_ext:.2f}\\text{{ }}\\Omega$, $I = {i_tot:.2f}\\text{{ A}}$, so $V = \\varepsilon - Ir = {v_ext:.2f}\\text{{ V}}$."
        else:
            ans, wrongs = phys_numeric_distractors(
                i_branch1, unit=r"\text{ A}", decimals=2,
                custom_vals=[i_tot, v_ext / r2, emf / r1, 0.5 * i_tot],
            )
            q = (
                f"In the circuit shown ($\\varepsilon = {emf:.1f}\\text{{ V}}$, $r = {r_int:.1f}\\text{{ }}\\Omega$), resistors $R_1 = {r1}\\text{{ }}\\Omega$ and $R_2 = {r2}\\text{{ }}\\Omega$ are in parallel. "
                f"Calculate the current flowing through resistor $R_1$."
            )
            exp = f"$R_p = {r_ext:.2f}\\text{{ }}\\Omega$, $I_{{\\text{{tot}}}} = {i_tot:.2f}\\text{{ A}}$, $V_{{\\text{{ext}}}} = {v_ext:.2f}\\text{{ V}}$, so $I_1 = \\frac{{{v_ext:.2f}}}{{{r1}}} = {i_branch1:.2f}\\text{{ A}}$."
        return add_q("medium", "Parallel Circuit with Internal Resistance", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_solve_r_from_switch(r: random.Random) -> bool:
        emf = round(r.uniform(9.0, 24.0), 1)
        r_int = round(r.uniform(0.4, 2.5), 2)
        r_load = r.randint(4, 20)
        i_closed = emf / (r_load + r_int)
        v_closed = round(i_closed * r_load, 2)
        i_from_v = v_closed / r_load
        r_calc = (emf - v_closed) / i_from_v
        ans, wrongs = phys_numeric_distractors(
            r_calc, unit=r"\text{ }\Omega", decimals=2,
            custom_vals=[emf / i_from_v, v_closed / i_from_v, (emf + v_closed) / i_from_v, r_calc * 2.0],
        )
        q = (
            f"A voltmeter connected across a battery reads ${emf:.1f}\\text{{ V}}$ when the external circuit switch is open. "
            f"When the switch is closed so that the battery delivers current to a ${r_load}\\text{{ }}\\Omega$ external resistor, the voltmeter reading drops to ${v_closed:.2f}\\text{{ V}}$. "
            f"Calculate the internal resistance of the battery."
        )
        exp = (
            f"Open switch gives $\\varepsilon = {emf:.1f}\\text{{ V}}$. With switch closed: $I = \\frac{{{v_closed:.2f}}}{{{r_load}}} = {i_from_v:.2f}\\text{{ A}}$, "
            f"and $r = \\frac{{\\varepsilon - V}}{{I}} = \\frac{{{emf:.1f} - {v_closed:.2f}}}{{{i_from_v:.2f}}} = {r_calc:.2f}\\text{{ }}\\Omega$."
        )
        return add_q("medium", "Determining Internal Resistance", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_vi_graph(r: random.Random) -> bool:
        if r.random() < 0.72:
            emf = round(r.uniform(6.0, 18.0), 1)
            r_int = round(r.uniform(0.4, 2.4), 2)
            i_pt = round(r.uniform(1.5, 4.5), 1)
            v_pt = round(emf - i_pt * r_int, 2)
            if v_pt <= 1.0:
                return False
            r_calc = (emf - v_pt) / i_pt
            diag = {"type": "internal_resistance_graph", "config": {"emf": emf, "r": r_int, "show_emf_value": True, "show_r_value": False, "hide_hints": True}}
            ans, wrongs = phys_numeric_distractors(
                r_calc, unit=r"\text{ }\Omega", decimals=2,
                custom_vals=[v_pt / i_pt, emf / i_pt, (emf + v_pt) / i_pt, i_pt / (emf - v_pt)],
            )
            q = (
                f"A graph of terminal potential difference $V$ versus current $I$ for a battery is plotted as shown. "
                f"The y-intercept is ${emf:.1f}\\text{{ V}}$, and at current $I = {i_pt:.1f}\\text{{ A}}$ the terminal voltage is ${v_pt:.2f}\\text{{ V}}$. "
                f"Calculate the internal resistance of the battery."
            )
            exp = f"Gradient $= -r = \\frac{{V - \\varepsilon}}{{I - 0}} = \\frac{{{v_pt:.2f} - {emf:.1f}}}{{{i_pt:.1f}}} \\implies r = {r_calc:.2f}\\text{{ }}\\Omega$."
            return add_q("medium", "V vs I Graph Analysis", q, ans, wrongs, exp, "Routine Procedures", diag)

        emf = round(r.uniform(6.0, 15.0), 1)
        r_int = round(r.uniform(0.5, 2.0), 1)
        diag = {"type": "internal_resistance_graph", "config": {"emf": emf, "r": r_int, "show_emf_value": False, "show_r_value": False, "hide_hints": True}}
        ask_intercept = r.random() < 0.5
        if ask_intercept:
            q = "In the graph of terminal potential difference $V$ versus current $I$ for a cell, what physical quantity does the vertical-axis intercept represent?"
            ans = "The EMF of the battery"
            wrongs = [
                "The internal resistance of the battery",
                "The maximum short-circuit current",
                "The lost volts across the internal resistance",
                "The external load resistance",
                "The power dissipated in the circuit",
            ]
            exp = "Since $V = \\varepsilon - Ir$, when $I = 0$ the vertical intercept equals $\\varepsilon$, the EMF of the battery."
        else:
            q = "In the graph of terminal potential difference $V$ versus current $I$ for a battery, what does the magnitude of the gradient represent?"
            ans = "The internal resistance of the battery"
            wrongs = [
                "The EMF of the battery",
                "The external resistance in series",
                "The total charge delivered per second",
                "The maximum electrical power output",
                "The lost volts when the switch is open",
            ]
            exp = "From $V = -rI + \\varepsilon$, the slope is $-r$, so its magnitude equals the internal resistance $r$."
        return add_q("medium", "V vs I Graph Interpretation", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_med_resistor_power_energy(r: random.Random) -> bool:
        emf = round(r.uniform(12.0, 24.0), 1)
        r_int = round(r.uniform(0.5, 1.5), 1)
        r1 = r.randint(3, 12)
        r2 = r.randint(3, 12)
        i_tot = emf / (r1 + r2 + r_int)
        p1 = (i_tot ** 2) * r1
        t_min = r.randint(2, 8)
        energy = p1 * (t_min * 60.0)
        if r.random() < 0.5:
            ans, wrongs = phys_numeric_distractors(
                p1, unit=r"\text{ W}", decimals=2,
                custom_vals=[(emf ** 2) / r1, i_tot * emf, (i_tot ** 2) * (r1 + r2), (i_tot ** 2) * r2],
            )
            q = (
                f"Two resistors $R_1 = {r1}\\text{{ }}\\Omega$ and $R_2 = {r2}\\text{{ }}\\Omega$ are connected in series with a battery of EMF ${emf:.1f}\\text{{ V}}$ and internal resistance ${r_int:.1f}\\text{{ }}\\Omega$. "
                f"Calculate the power dissipated in resistor $R_1$."
            )
            exp = f"$I = \\frac{{{emf:.1f}}}{{{r1}+{r2}+{r_int:.1f}}} = {i_tot:.2f}\\text{{ A}}$, so $P_1 = I^2 R_1 = ({i_tot:.2f})^2({r1}) = {p1:.2f}\\text{{ W}}$."
        else:
            ans, wrongs = phys_numeric_distractors(
                energy, unit=r"\text{ J}", decimals=1,
                custom_vals=[p1 * t_min, p1, (i_tot ** 2) * (r1 + r2) * t_min * 60.0, energy * 0.5],
            )
            q = (
                f"Resistors $R_1 = {r1}\\text{{ }}\\Omega$ and $R_2 = {r2}\\text{{ }}\\Omega$ are in series with a ${emf:.1f}\\text{{ V}}$ battery ($r = {r_int:.1f}\\text{{ }}\\Omega$). "
                f"Calculate the thermal energy dissipated in $R_1$ in ${t_min}\\text{{ minutes}}$."
            )
            exp = f"$I = {i_tot:.2f}\\text{{ A}}$, $W = I^2 R_1 \\Delta t = ({i_tot:.2f})^2({r1})({t_min*60}) = {energy:.1f}\\text{{ J}}$."
        return add_q("medium", "Series Power and Energy", q, ans, wrongs, exp, "Routine Procedures")

    # ---------------- HARD ----------------
    def b_hard_simultaneous_switch(r: random.Random) -> bool:
        emf = round(r.uniform(9.0, 24.0), 1)
        r_int = round(r.uniform(0.5, 2.5), 2)
        r1 = r.randint(6, 18)
        r2 = r.randint(6, 18)
        r_p = (r1 * r2) / (r1 + r2)
        i_open = round(emf / (r1 + r_int), 3)
        i_closed = round(emf / (r_p + r_int), 3)
        if abs(i_closed - i_open) < 0.25:
            return False
        # Solve from displayed rounded currents: I1*(r1 + r) = I2*(r_p + r)
        r_calc = (i_closed * r_p - i_open * r1) / (i_open - i_closed)
        emf_calc = i_open * (r1 + r_calc)
        if r_calc <= 0.1 or emf_calc <= 2.0:
            return False
        diag = {"type": "circuit", "config": {"battery": "ε", "r1": r1, "r2": r2, "config": "parallel"}} if r.random() < 0.4 else None
        if r.random() < 0.5:
            ans, wrongs = phys_numeric_distractors(
                r_calc, unit=r"\text{ }\Omega", decimals=2,
                custom_vals=[abs((i_closed * r2 - i_open * r1) / max(0.1, i_open - i_closed)), r_calc * 2.0, r_calc * 0.5, emf_calc],
            )
            q = (
                f"A battery of unknown EMF $\\varepsilon$ and internal resistance $r$ is connected to two resistors $R_1 = {r1}\\text{{ }}\\Omega$ and $R_2 = {r2}\\text{{ }}\\Omega$ in parallel, with a switch in $R_2$'s branch. "
                f"When the switch is open (only $R_1$ connected), the main current is ${i_open:.3f}\\text{{ A}}$. "
                f"When the switch is closed (both $R_1$ and $R_2$ in parallel), the main current increases to ${i_closed:.3f}\\text{{ A}}$. "
                f"Calculate the internal resistance $r$ of the battery."
            )
            exp = (
                f"$R_p = \\frac{{{r1}\\times {r2}}}{{{r1}+{r2}}} = {r_p:.2f}\\text{{ }}\\Omega$. Setting $\\varepsilon = {i_open:.3f}({r1}+r) = {i_closed:.3f}({r_p:.2f}+r)$ gives $r = {r_calc:.2f}\\text{{ }}\\Omega$."
            )
        else:
            ans, wrongs = phys_numeric_distractors(
                emf_calc, unit=r"\text{ V}", decimals=2,
                custom_vals=[i_open * r1, i_closed * r_p, r_calc, emf_calc * 0.5],
            )
            q = (
                f"A battery of EMF $\\varepsilon$ and internal resistance $r$ delivers ${i_open:.3f}\\text{{ A}}$ when connected solely to $R_1 = {r1}\\text{{ }}\\Omega$, "
                f"and ${i_closed:.3f}\\text{{ A}}$ when $R_2 = {r2}\\text{{ }}\\Omega$ is connected in parallel across $R_1$. "
                f"Calculate the EMF $\\varepsilon$ of the battery."
            )
            exp = f"Solving $I_1(R_1+r) = I_2(R_p+r)$ gives $r = {r_calc:.2f}\\text{{ }}\\Omega$, and $\\varepsilon = {i_open:.3f}({r1}+{r_calc:.2f}) = {emf_calc:.2f}\\text{{ V}}$."
        return add_q("hard", "Simultaneous Two-State Circuits", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    def b_hard_unknown_rx(r: random.Random) -> bool:
        emf = round(r.uniform(12.0, 24.0), 1)
        r_int = round(r.uniform(0.5, 2.0), 1)
        r_series = r.randint(2, 6)
        r1 = r.randint(6, 15)
        rx = r.randint(5, 18)
        r_par = (r1 * rx) / (r1 + rx)
        i_tot = round(emf / (r_series + r_par + r_int), 2)
        r_tot_calc = emf / i_tot
        rp_calc = r_tot_calc - r_series - r_int
        if rp_calc <= 0.3 or rp_calc >= r1 - 0.3:
            return False
        rx_calc = (r1 * rp_calc) / (r1 - rp_calc)
        ans, wrongs = phys_numeric_distractors(
            rx_calc, unit=r"\text{ }\Omega", decimals=2,
            custom_vals=[rp_calc, r_tot_calc - r_series - r1, (r1 + rp_calc) / 2.0, rx_calc * 2.0],
        )
        q = (
            f"A battery ($\\varepsilon = {emf:.1f}\\text{{ V}}$, $r = {r_int:.1f}\\text{{ }}\\Omega$) is connected in series with a ${r_series}\\text{{ }}\\Omega$ resistor "
            f"and a parallel combination of a ${r1}\\text{{ }}\\Omega$ resistor and an unknown resistor $R_x$. "
            f"If the main circuit current is ${i_tot:.2f}\\text{{ A}}$, calculate the resistance $R_x$."
        )
        exp = (
            f"$R_{{\\text{{tot}}}} = \\frac{{{emf:.1f}}}{{{i_tot:.2f}}} = {r_tot_calc:.2f}\\text{{ }}\\Omega$, so "
            f"$R_p = {r_tot_calc:.2f} - {r_series} - {r_int:.1f} = {rp_calc:.2f}\\text{{ }}\\Omega$. "
            f"From $\\frac{{1}}{{R_p}} = \\frac{{1}}{{{r1}}} + \\frac{{1}}{{R_x}}$, $R_x = {rx_calc:.2f}\\text{{ }}\\Omega$."
        )
        return add_q("hard", "Solving Unknown Parallel Resistor", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_bulb_removal_dv(r: random.Random) -> bool:
        emf = round(r.uniform(12.0, 24.0), 1)
        r_int = round(r.uniform(0.8, 2.5), 1)
        r_b = r.randint(4, 12)
        # 2 identical bulbs in parallel -> total ext = r_b/2; remove one -> total ext = r_b
        v_before = emf * (r_b / 2.0) / (r_b / 2.0 + r_int)
        v_after = emf * r_b / (r_b + r_int)
        dv = v_after - v_before
        ans, wrongs = phys_numeric_distractors(
            dv, unit=r"\text{ V}", decimals=2,
            custom_vals=[v_after, v_before, emf - v_after, dv * 2.0],
        )
        q = (
            f"Two identical ${r_b}\\text{{ }}\\Omega$ bulbs are connected in parallel to a battery of EMF ${emf:.1f}\\text{{ V}}$ and internal resistance ${r_int:.1f}\\text{{ }}\\Omega$. "
            f"One bulb blows out (forming an open branch). By how much does the terminal potential difference across the battery increase?"
        )
        exp = (
            f"Initially $R_p = {r_b/2.0:.1f}\\text{{ }}\\Omega \\implies V_1 = {v_before:.2f}\\text{{ V}}$. "
            f"After one bulb blows, $R_{{\\text{{ext}}}} = {r_b}\\text{{ }}\\Omega \\implies V_2 = {v_after:.2f}\\text{{ V}}$, so $\\Delta V = {dv:.2f}\\text{{ V}}$."
        )
        return add_q("hard", "Circuit Fault Voltage Change", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_efficiency_shortcircuit(r: random.Random) -> bool:
        emf = round(r.uniform(9.0, 24.0), 1)
        r_int = round(r.uniform(0.5, 2.5), 2)
        r_load = r.randint(4, 20)
        diag = {"type": "internal_resistance_graph", "config": {"emf": emf, "r": r_int, "show_emf_value": True, "show_r_value": True, "hide_hints": True}} if r.random() < 0.45 else None
        if r.random() < 0.5:
            eta = (r_load / (r_load + r_int)) * 100.0
            ans, wrongs = phys_numeric_distractors(
                eta, unit=r"\%", decimals=2,
                custom_vals=[(r_int / (r_load + r_int)) * 100.0, (r_load / r_int) * 10.0, 100.0 - eta, 50.0],
            )
            q = (
                f"A battery of EMF ${emf:.1f}\\text{{ V}}$ and internal resistance ${r_int:.2f}\\text{{ }}\\Omega$ supplies power to an external load resistor of ${r_load}\\text{{ }}\\Omega$. "
                f"Calculate the percentage of the battery's total power that is delivered usefully to the external load resistor."
            )
            exp = f"$\\frac{{P_{{\\text{{ext}}}}}}{{P_{{\\text{{tot}}}}}} = \\frac{{I^2 R}}{{I^2(R+r)}} = \\frac{{{r_load}}}{{{r_load} + {r_int:.2f}}} \\times 100\\% = {eta:.2f}\\%$."
        else:
            i_sc = emf / r_int
            ans, wrongs = phys_numeric_distractors(
                i_sc, unit=r"\text{ A}", decimals=2,
                custom_vals=[emf / (r_load + r_int), emf * r_int, r_int / emf, i_sc * 0.5],
            )
            q = (
                f"A battery has an EMF of ${emf:.1f}\\text{{ V}}$ and an internal resistance of ${r_int:.2f}\\text{{ }}\\Omega$. "
                f"Calculate the maximum theoretical current (short-circuit current, x-intercept on a $V$-$I$ graph) when its terminals are shorted."
            )
            exp = f"At short circuit $V = 0$, so $0 = \\varepsilon - I_{{\\text{{sc}}}} r \\implies I_{{\\text{{sc}}}} = \\frac{{{emf:.1f}}}{{{r_int:.2f}}} = {i_sc:.2f}\\text{{ A}}$."
        return add_q("hard", "Battery Efficiency and Short Circuit", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    builders = {
        "easy": [b_easy_equiv_r, b_easy_ohm_charge, b_easy_emf_lost, b_easy_power_cost],
        "medium": [b_med_complete_parallel_internal, b_med_solve_r_from_switch, b_med_vi_graph, b_med_resistor_power_energy],
        "hard": [b_hard_simultaneous_switch, b_hard_unknown_rx, b_hard_bulb_removal_dv, b_hard_efficiency_shortcircuit],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../paper1_electric_circuits.json"))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
