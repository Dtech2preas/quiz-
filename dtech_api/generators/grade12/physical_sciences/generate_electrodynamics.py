"""Grade 12 Physical Sciences (Paper 1) — Electrodynamics generator."""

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

TOPIC_LABEL = "Electrodynamics"


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 1")

    # ---------------- EASY ----------------
    def b_easy_rms_peak(r: random.Random) -> bool:
        use_v = r.random() < 0.65
        to_rms = r.random() < 0.6
        if use_v:
            if to_rms:
                vmax = r.randint(120, 420)
                vrms = vmax / math.sqrt(2.0)
                diag = {
                    "type": "ac_wave_graph",
                    "config": {
                        "vmax": vmax,
                        "vmax_label": f"+{vmax} V",
                        "vmin_label": f"-{vmax} V",
                        "hide_rms_formula": True,
                    },
                } if r.random() < 0.45 else None
                ans, wrongs = phys_numeric_distractors(
                    vrms, unit=r"\text{ V}", decimals=2,
                    custom_vals=[vmax * math.sqrt(2.0), vmax * 0.5, vmax / 2.0, float(vmax)],
                )
                q = f"An alternating voltage has a peak value of $V_{{\\max}} = {vmax}\\text{{ V}}$. Calculate the root-mean-square voltage $V_{{\\text{{rms}}}}$."
                exp = f"$V_{{\\text{{rms}}}} = \\frac{{V_{{\\max}}}}{{\\sqrt{{2}}}} = \\frac{{{vmax}}}{{\\sqrt{{2}}}} = {vrms:.2f}\\text{{ V}}$."
            else:
                vrms = r.randint(100, 260)
                vmax = vrms * math.sqrt(2.0)
                ans, wrongs = phys_numeric_distractors(
                    vmax, unit=r"\text{ V}", decimals=2,
                    custom_vals=[vrms / math.sqrt(2.0), vrms * 2.0, vrms * 0.5, float(vrms)],
                )
                diag = None
                q = f"A South African household wall socket supplies an RMS voltage of ${vrms}\\text{{ V}}$. Calculate the peak voltage $V_{{\\max}}$."
                exp = f"$V_{{\\max}} = \\sqrt{{2}}\\,V_{{\\text{{rms}}}} = \\sqrt{{2}}({vrms}) = {vmax:.2f}\\text{{ V}}$."
        else:
            if to_rms:
                imax = round(r.uniform(2.5, 18.0), 1)
                irms = imax / math.sqrt(2.0)
                ans, wrongs = phys_numeric_distractors(
                    irms, unit=r"\text{ A}", decimals=2,
                    custom_vals=[imax * math.sqrt(2.0), imax * 0.5, imax * 2.0, imax],
                )
                diag = None
                q = f"The peak alternating current in a heating coil is $I_{{\\max}} = {imax:.1f}\\text{{ A}}$. Calculate the RMS current."
                exp = f"$I_{{\\text{{rms}}}} = \\frac{{{imax:.1f}}}{{\\sqrt{{2}}}} = {irms:.2f}\\text{{ A}}$."
            else:
                irms = round(r.uniform(1.8, 15.0), 1)
                imax = irms * math.sqrt(2.0)
                ans, wrongs = phys_numeric_distractors(
                    imax, unit=r"\text{ A}", decimals=2,
                    custom_vals=[irms / math.sqrt(2.0), irms * 2.0, irms * 0.5, irms],
                )
                diag = None
                q = f"An AC ammeter reads an RMS current of ${irms:.1f}\\text{{ A}}$. Calculate the maximum peak current."
                exp = f"$I_{{\\max}} = \\sqrt{{2}}({irms:.1f}) = {imax:.2f}\\text{{ A}}$."
        return add_q("easy", "RMS and Peak Values", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_easy_period_freq(r: random.Random) -> bool:
        freq = r.choice([25, 40, 50, 60, 80, 100, 120, 125, 200, 250])
        t_ms = round(1000.0 / freq, 2)
        t_sec = t_ms / 1000.0
        half_ms = t_ms / 2.0
        vmax = r.randint(150, 350)
        diag = {
            "type": "ac_wave_graph",
            "config": {
                "vmax": vmax,
                "vmax_label": f"+{vmax} V",
                "vmin_label": f"-{vmax} V",
                "period_label": f"{t_sec:.3f} s",
                "half_period_label": f"{t_sec/2:.4f} s",
                "hide_rms_formula": True,
            },
        }
        f_calc = 1.0 / t_sec
        ans, wrongs = phys_numeric_distractors(
            f_calc, unit=r"\text{ Hz}", decimals=1,
            custom_vals=[1.0 / (2.0 * t_sec), 1.0 / (t_sec / 2.0), 0.25 * f_calc, f_calc * 2.0],
        )
        q = (
            f"The AC voltage-time graph shows one full cycle completed in $T = {t_sec:.3f}\\text{{ s}}$ with peak voltage $V_{{\\max}} = {vmax}\\text{{ V}}$. "
            f"Calculate the frequency of the alternating current."
        )
        exp = f"$f = \\frac{{1}}{{T}} = \\frac{{1}}{{{t_sec:.3f}}} = {f_calc:.1f}\\text{{ Hz}}$."
        return add_q("easy", "AC Period and Frequency", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_easy_ave_power(r: random.Random) -> bool:
        vrms = r.choice([110, 120, 220, 230, 240])
        if r.random() < 0.5:
            irms = round(r.uniform(1.5, 12.0), 1)
            p_ave = vrms * irms
            ans, wrongs = phys_numeric_distractors(
                p_ave, unit=r"\text{ W}", decimals=1,
                custom_vals=[p_ave * 0.5, p_ave * 2.0, vrms / irms, p_ave * math.sqrt(2.0)],
            )
            q = f"An AC appliance operates at an RMS voltage of ${vrms}\\text{{ V}}$ and draws an RMS current of ${irms:.1f}\\text{{ A}}$. Calculate the average power dissipated."
            exp = f"$P_{{\\text{{ave}}}} = V_{{\\text{{rms}}}} I_{{\\text{{rms}}}} = ({vrms})({irms:.1f}) = {p_ave:.1f}\\text{{ W}}$."
        else:
            res = r.randint(15, 95)
            p_ave = (vrms ** 2) / res
            ans, wrongs = phys_numeric_distractors(
                p_ave, unit=r"\text{ W}", decimals=2,
                custom_vals=[0.5 * p_ave, 2.0 * p_ave, vrms / res, vrms * res],
            )
            q = f"A pure resistor of resistance ${res}\\text{{ }}\\Omega$ is connected across a ${vrms}\\text{{ V}}$ RMS AC supply. Calculate the average power dissipated."
            exp = f"$P_{{\\text{{ave}}}} = \\frac{{V_{{\\text{{rms}}}}^2}}{{R}} = \\frac{{{vrms}^2}}{{{res}}} = {p_ave:.2f}\\text{{ W}}$."
        return add_q("easy", "Average AC Power", q, ans, wrongs, exp, "Routine Procedures")

    def b_easy_machine_principles(r: random.Random) -> bool:
        variant = r.choice(["ac_slip", "dc_comm", "motor_conv", "gen_conv", "fleming_motor", "fleming_gen"])
        if variant == "ac_slip":
            diag = {"type": "generator_motor", "config": {"motor_type": "ac", "hide_title": True}}
            q = "The electromagnetic machine shown uses two separate circular rings labelled Component X connected to carbon brushes. Identify Component X and the type of current in the external circuit."
            ans = "Slip rings; alternating current"
            wrongs = [
                "Split-ring commutator; direct current",
                "Slip rings; direct current",
                "Split-ring commutator; alternating current",
                "Armature core; induced static charge",
                "Carbon rectifier; constant DC voltage",
            ]
            exp = "Two continuous slip rings maintain constant contact with each end of the coil, producing alternating current in the external circuit."
        elif variant == "dc_comm":
            diag = {"type": "generator_motor", "config": {"motor_type": "dc", "hide_title": True}}
            q = "The electromagnetic machine shown contains a single split ring divided into two insulated halves labelled Component X. What is the function of Component X?"
            ans = "It reverses the connection to the external circuit every half-turn so current flows in one direction."
            wrongs = [
                "It increases the magnetic flux density inside the permanent magnets.",
                "It converts alternating voltage into high-frequency radio waves.",
                "It eliminates mechanical friction between the coil and the axle.",
                "It decreases the EMF to zero throughout the entire cycle.",
                "It allows the external load to receive alternating sinusoidal current.",
            ]
            exp = "A split-ring commutator swaps brush contacts every 180 degrees to keep output polarity (or motor torque direction) unidirectional."
        elif variant == "motor_conv":
            diag = {"type": "generator_motor", "config": {"motor_type": "dc", "hide_title": True}}
            motor_kind = r.choice(["DC electric motor", "electric drill motor", "cooling fan motor"])
            q = f"What is the fundamental energy conversion taking place inside a {motor_kind}?"
            ans = "Electrical energy to mechanical energy"
            wrongs = [
                "Mechanical energy to electrical energy",
                "Chemical potential energy to light energy",
                "Magnetic field energy to nuclear energy",
                "Thermal energy directly to electrical energy",
                "Gravitational potential energy to sound energy",
            ]
            exp = "An electric motor uses electrical energy from a power source to produce rotational mechanical work."
        elif variant == "gen_conv":
            diag = {"type": "generator_motor", "config": {"motor_type": "ac", "hide_title": True}}
            gen_kind = r.choice(["AC generator", "hydroelectric turbine generator", "wind turbine alternator"])
            q = f"Which energy conversion takes place inside an {gen_kind}, and which physics law explains the induced EMF?"
            ans = "Mechanical energy to electrical energy; Faraday's law of electromagnetic induction"
            wrongs = [
                "Electrical energy to mechanical energy; Coulomb's law",
                "Mechanical energy to electrical energy; Newton's universal gravitation",
                "Electrical energy to kinetic energy; Ohm's law",
                "Thermal energy to electrical energy; Lenz's conservation of charge",
                "Chemical energy to electrical energy; Faraday's law of electrolysis",
            ]
            exp = "Generators convert mechanical rotational work into electrical energy via electromagnetic induction (Faraday's law)."
        elif variant == "fleming_motor":
            diag = None
            q = "Which hand rule correctly predicts the direction of force (thrust) on a current-carrying conductor placed in a magnetic field inside a DC motor?"
            ans = "Fleming's left-hand motor rule"
            wrongs = [
                "Fleming's right-hand dynamo rule",
                "Right-hand thumb grip rule only",
                "Lenz's left-hand current rule",
                "Ampere's right-hand voltage rule",
                "Faraday's left-hand flux rule",
            ]
            exp = "Fleming's left-hand rule links magnetic field (First finger), current (seCond finger), and motor thrust (Thumb)."
        else:
            diag = None
            q = "Which rule is used to determine the direction of induced conventional current in the armature coil of a rotating generator?"
            ans = "Fleming's right-hand rule"
            wrongs = [
                "Fleming's left-hand rule",
                "Newton's third law of motion",
                "Ohm's inverse proportionality rule",
                "Coulomb's electrostatic direction rule",
                "Kirchhoff's closed-loop capacitance rule",
            ]
            exp = "Fleming's right-hand rule predicts the induced current direction when a conductor moves through a magnetic field."
        return add_q("easy", "Motors and Generators Principles", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    # ---------------- MEDIUM ----------------
    def b_med_power_from_vmax(r: random.Random) -> bool:
        vmax = r.randint(140, 380)
        res = r.randint(12, 85)
        p_ave = (vmax ** 2) / (2.0 * res)
        wrong_no_half = (vmax ** 2) / res
        wrong_sqrt = (vmax ** 2) / (math.sqrt(2.0) * res)
        diag = {
            "type": "ac_wave_graph",
            "config": {
                "vmax": vmax,
                "vmax_label": f"+{vmax} V",
                "vmin_label": f"-{vmax} V",
                "hide_rms_formula": True,
            },
        } if r.random() < 0.45 else None
        ans, wrongs = phys_numeric_distractors(
            p_ave, unit=r"\text{ W}", decimals=2,
            custom_vals=[wrong_no_half, wrong_sqrt, p_ave * 0.5, vmax / res],
        )
        q = (
            f"An AC voltage with peak value $V_{{\\max}} = {vmax}\\text{{ V}}$ is applied across a resistor of $R = {res}\\text{{ }}\\Omega$. "
            f"Calculate the average power dissipated in the resistor."
        )
        exp = (
            f"$V_{{\\text{{rms}}}} = \\frac{{{vmax}}}{{\\sqrt{{2}}}}$, so "
            f"$P_{{\\text{{ave}}}} = \\frac{{V_{{\\text{{rms}}}}^2}}{{R}} = \\frac{{V_{{\\max}}^2}}{{2R}} = \\frac{{{vmax}^2}}{{2({res})}} = {p_ave:.2f}\\text{{ W}}$."
        )
        return add_q("medium", "Average Power from Peak Voltage", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_peak_i_from_power(r: random.Random) -> bool:
        p_ave = r.randint(400, 2800)
        vrms = r.choice([110, 120, 220, 230, 240])
        irms = p_ave / vrms
        imax = irms * math.sqrt(2.0)
        ans, wrongs = phys_numeric_distractors(
            imax, unit=r"\text{ A}", decimals=2,
            custom_vals=[irms, irms / math.sqrt(2.0), imax * 2.0, imax * 0.5],
        )
        q = (
            f"An electric iron rated at ${p_ave}\\text{{ W}}$ average power operates normally on a ${vrms}\\text{{ V}}$ RMS AC supply. "
            f"Calculate the maximum peak current drawn by the iron."
        )
        exp = (
            f"$I_{{\\text{{rms}}}} = \\frac{{P_{{\\text{{ave}}}}}}{{V_{{\\text{{rms}}}}}} = \\frac{{{p_ave}}}{{{vrms}}} = {irms:.2f}\\text{{ A}}$, "
            f"so $I_{{\\max}} = \\sqrt{{2}}\\,I_{{\\text{{rms}}}} = {imax:.2f}\\text{{ A}}$."
        )
        return add_q("medium", "Peak Current from Power Rating", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_resistance_and_energy(r: random.Random) -> bool:
        p_ave = r.randint(500, 2400)
        vrms = r.choice([220, 230, 240])
        res = (vrms ** 2) / p_ave
        t_min = r.randint(2, 12)
        energy_kj = (p_ave * t_min * 60.0) / 1000.0
        if r.random() < 0.6:
            ans, wrongs = phys_numeric_distractors(
                res, unit=r"\text{ }\Omega", decimals=2,
                custom_vals=[p_ave / vrms, vrms / p_ave, (vrms ** 2) / (2.0 * p_ave), 2.0 * res],
            )
            q = (
                f"A heater rated at ${p_ave}\\text{{ W}}$ is connected to a ${vrms}\\text{{ V}}$ RMS AC mains supply. "
                f"Calculate the resistance of the heating element."
            )
            exp = f"$P_{{\\text{{ave}}}} = \\frac{{V_{{\\text{{rms}}}}^2}}{{R}} \\implies R = \\frac{{{vrms}^2}}{{{p_ave}}} = {res:.2f}\\text{{ }}\\Omega$."
        else:
            ans, wrongs = phys_numeric_distractors(
                energy_kj, unit=r"\text{ kJ}", decimals=1,
                custom_vals=[p_ave * t_min / 1000.0, energy_kj * 0.5, energy_kj * 2.0, p_ave * t_min * 60.0],
            )
            q = (
                f"A ${p_ave}\\text{{ W}}$ AC kettle runs on a ${vrms}\\text{{ V}}$ RMS supply for ${t_min}\\text{{ minutes}}$. "
                f"Calculate the total electrical energy transferred in kilojoules."
            )
            exp = f"$E = P_{{\\text{{ave}}}} \\Delta t = ({p_ave})({t_min}\\times 60) = {p_ave*t_min*60:.0f}\\text{{ J}} = {energy_kj:.1f}\\text{{ kJ}}$."
        return add_q("medium", "AC Appliance Resistance and Energy", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_generator_speed_double(r: random.Random) -> bool:
        vmax1 = r.randint(80, 240)
        f1 = r.choice([25, 40, 50, 60])
        k = r.choice([2, 3])
        if r.random() < 0.5:
            vmax2 = k * vmax1
            vrms2 = vmax2 / math.sqrt(2.0)
            ans, wrongs = phys_numeric_distractors(
                vmax2, unit=r"\text{ V}", decimals=1,
                custom_vals=[float(vmax1), vmax1 / k, vmax1 * (k ** 2), vrms2],
            )
            q = (
                f"An AC generator produces a peak voltage of ${vmax1}\\text{{ V}}$ when its coil rotates at ${f1}\\text{{ Hz}}$. "
                f"If the rotational frequency is increased by a factor of ${k}$ (to ${k * f1}\\text{{ Hz}}$) with no other changes, what is the new peak voltage?"
            )
            exp = f"Induced peak EMF $E_{{\\max}} = N B A \\omega \\propto f$, so multiplying frequency by ${k}$ multiplies $V_{{\\max}}$ by ${k}$ to give ${vmax2:.1f}\\text{{ V}}$."
        else:
            t1 = round(1.0 / f1, 4)
            t2 = t1 / k
            ans, wrongs = phys_numeric_distractors(
                t2, unit=r"\text{ s}", decimals=4,
                custom_vals=[t1 * k, t1, t1 / (k ** 2), float(f1 * k)],
            )
            q = (
                f"An AC generator rotates at frequency ${f1}\\text{{ Hz}}$ (period $T = {t1:.4f}\\text{{ s}}$). "
                f"If its rotational speed is multiplied by ${k}$, what is the new period of the induced AC waveform?"
            )
            exp = f"$T = \\frac{{1}}{{f}}$. Multiplying frequency by ${k}$ divides the period by ${k}$: $T_2 = \\frac{{{t1:.4f}}}{{{k}}} = {t2:.4f}\\text{{ s}}$."
        return add_q("medium", "Generator Rotational Speed Changes", q, ans, wrongs, exp, "Higher-Order Reasoning")

    # ---------------- HARD ----------------
    def b_hard_wave_energy_cycles(r: random.Random) -> bool:
        vmax = r.randint(120, 340)
        freq = r.choice([25, 50, 100])
        t_per = 1.0 / freq
        res = r.randint(20, 80)
        n_cycles = r.randint(50, 400)
        p_ave = (vmax ** 2) / (2.0 * res)
        total_t = n_cycles * t_per
        energy = p_ave * total_t
        diag = {
            "type": "ac_wave_graph",
            "config": {
                "vmax": vmax,
                "vmax_label": f"+{vmax} V",
                "vmin_label": f"-{vmax} V",
                "period_label": f"{t_per:.3f} s",
                "half_period_label": f"{t_per/2:.4f} s",
                "hide_rms_formula": True,
            },
        } if r.random() < 0.45 else None
        ans, wrongs = phys_numeric_distractors(
            energy, unit=r"\text{ J}", decimals=1,
            custom_vals=[energy * 2.0, energy * 0.5, p_ave, (vmax ** 2 / res) * t_per],
        )
        shown_txt = "shown " if diag else ""
        q = (
            f"An AC generator outputs the sinusoidal voltage {shown_txt}with peak $V_{{\\max}} = {vmax}\\text{{ V}}$ and period $T = {t_per:.3f}\\text{{ s}}$ "
            f"across a ${res}\\text{{ }}\\Omega$ load resistor. Calculate the total thermal energy dissipated during ${n_cycles}$ complete cycles."
        )
        exp = (
            f"$P_{{\\text{{ave}}}} = \\frac{{V_{{\\max}}^2}}{{2R}} = {p_ave:.2f}\\text{{ W}}$ and total time $t = {n_cycles} \\times {t_per:.3f} = {total_t:.2f}\\text{{ s}}$. "
            f"$W = P_{{\\text{{ave}}}} t = {energy:.1f}\\text{{ J}}$."
        )
        return add_q("hard", "Multi-Cycle AC Energy Dissipation", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    def b_hard_transmission_loss(r: random.Random) -> bool:
        p_mw = r.randint(2, 12)
        p_w = p_mw * 1e6
        v_low_kv = r.choice([10, 11, 20, 22])
        k_step = r.choice([4, 5, 8, 10])
        v_high_kv = v_low_kv * k_step
        r_line = r.randint(4, 18)
        i_high = p_w / (v_high_kv * 1000.0)
        p_loss_kw = ((i_high ** 2) * r_line) / 1000.0
        p_loss_low_kw = ((p_w / (v_low_kv * 1000.0)) ** 2 * r_line) / 1000.0
        ans, wrongs = phys_numeric_distractors(
            p_loss_kw, unit=r"\text{ kW}", decimals=2,
            custom_vals=[p_loss_low_kw, i_high * r_line, ((v_high_kv * 1000.0) ** 2 / r_line) / 1000.0, p_loss_kw * k_step],
        )
        q = (
            f"A power station transmits ${p_mw}\\text{{ MW}}$ of electrical power along cables of total resistance ${r_line}\\text{{ }}\\Omega$. "
            f"If the RMS voltage is stepped up from ${v_low_kv}\\text{{ kV}}$ to ${v_high_kv}\\text{{ kV}}$ before transmission, calculate the power lost as heat in the cables at ${v_high_kv}\\text{{ kV}}$ (in kW)."
        )
        exp = (
            f"$I = \\frac{{P}}{{V}} = \\frac{{{p_mw} \\times 10^6}}{{{v_high_kv} \\times 10^3}} = {i_high:.2f}\\text{{ A}}$. "
            f"$P_{{\\text{{loss}}}} = I^2 R = ({i_high:.2f})^2({r_line}) = {p_loss_kw:.2f}\\text{{ kW}}$."
        )
        return add_q("hard", "High-Voltage AC Transmission Losses", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_parallel_appliances(r: random.Random) -> bool:
        vrms = r.choice([220, 230, 240])
        p1 = r.randint(600, 1800)
        p2 = r.randint(300, 1200)
        i_tot_rms = (p1 + p2) / vrms
        i_tot_max = i_tot_rms * math.sqrt(2.0)
        ans, wrongs = phys_numeric_distractors(
            i_tot_max, unit=r"\text{ A}", decimals=2,
            custom_vals=[i_tot_rms, i_tot_rms / math.sqrt(2.0), (p1 / vrms) * math.sqrt(2.0), i_tot_max * 0.5],
        )
        q = (
            f"Two appliances rated at ${p1}\\text{{ W}}$ and ${p2}\\text{{ W}}$ are connected in parallel to a ${vrms}\\text{{ V}}$ RMS AC source. "
            f"Calculate the total peak current supplied by the source."
        )
        exp = (
            f"$P_{{\\text{{tot}}}} = {p1} + {p2} = {p1+p2}\\text{{ W}}$, $I_{{\\text{{rms}}}} = \\frac{{{p1+p2}}}{{{vrms}}} = {i_tot_rms:.2f}\\text{{ A}}$, "
            f"and $I_{{\\max}} = \\sqrt{{2}}\\,I_{{\\text{{rms}}}} = {i_tot_max:.2f}\\text{{ A}}$."
        )
        return add_q("hard", "Parallel AC Appliances", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_peak_power_target(r: random.Random) -> bool:
        p_ave = r.randint(500, 2500)
        res = r.randint(15, 75)
        if r.random() < 0.5:
            p_max = 2.0 * p_ave
            ans, wrongs = phys_numeric_distractors(
                p_max, unit=r"\text{ W}", decimals=1,
                custom_vals=[float(p_ave), p_ave * math.sqrt(2.0), p_ave / math.sqrt(2.0), 0.5 * p_ave],
            )
            q = (
                f"A resistive AC heater dissipates an average power of ${p_ave}\\text{{ W}}$ when connected to an AC supply. "
                f"Calculate the instantaneous peak power $P_{{\\max}}$ dissipated during each cycle."
            )
            exp = f"Since $V_{{\\max}} = \\sqrt{{2}}V_{{\\text{{rms}}}}$ and $I_{{\\max}} = \\sqrt{{2}}I_{{\\text{{rms}}}}$, $P_{{\\max}} = V_{{\\max}}I_{{\\max}} = 2 P_{{\\text{{ave}}}} = 2({p_ave}) = {p_max:.1f}\\text{{ W}}$."
        else:
            v_rms = math.sqrt(p_ave * res)
            vmax = math.sqrt(2.0) * v_rms
            ans, wrongs = phys_numeric_distractors(
                vmax, unit=r"\text{ V}", decimals=2,
                custom_vals=[v_rms, math.sqrt(p_ave / res), 2.0 * v_rms, vmax * 0.5],
            )
            q = (
                f"An AC generator must deliver an average power of ${p_ave}\\text{{ W}}$ to a ${res}\\text{{ }}\\Omega$ heating element. "
                f"Calculate the minimum required peak voltage $V_{{\\max}}$ of the generator."
            )
            exp = f"$P_{{\\text{{ave}}}} = \\frac{{V_{{\\max}}^2}}{{2R}} \\implies V_{{\\max}} = \\sqrt{{2 P_{{\\text{{ave}}}} R}} = \\sqrt{{2({p_ave})({res})}} = {vmax:.2f}\\text{{ V}}$."
        return add_q("hard", "Peak Power and Generator Voltage", q, ans, wrongs, exp, "Higher-Order Reasoning")

    builders = {
        "easy": [b_easy_rms_peak, b_easy_period_freq, b_easy_ave_power, b_easy_machine_principles],
        "medium": [b_med_power_from_vmax, b_med_peak_i_from_power, b_med_resistance_and_energy, b_med_generator_speed_double],
        "hard": [b_hard_wave_energy_cycles, b_hard_transmission_loss, b_hard_parallel_appliances, b_hard_peak_power_target],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../paper1_electrodynamics.json"))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
