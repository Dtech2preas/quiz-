"""Grade 12 Physical Sciences (Paper 1) — Optical Phenomena and Properties of Matter generator."""

from __future__ import annotations

import json
import math
import os
import random
import time

from _physci_common import (
    C_LIGHT,
    H_PLANCK,
    M_ELECTRON,
    Q_ELECTRON,
    fmt_sci,
    get_target_counts,
    make_adder,
    phys_numeric_distractors,
    run_balanced_builders,
    sci_distractors,
)

TOPIC_LABEL = "Optical Phenomena and Properties of Matter"

# Metals with authentic approximate threshold frequencies (Hz)
METALS = [
    ("Caesium", 4.7e14),
    ("Potassium", 5.5e14),
    ("Sodium", 5.6e14),
    ("Lithium", 7.0e14),
    ("Calcium", 6.5e14),
    ("Zinc", 1.04e15),
    ("Silver", 1.07e15),
    ("Copper", 1.13e15),
    ("Platinum", 1.52e15),
]


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 1")

    # ---------------- EASY ----------------
    def b_easy_photon_energy(r: random.Random) -> bool:
        if r.random() < 0.5:
            f_e14 = round(r.uniform(3.5, 18.0), 2)
            freq = f_e14 * 1e14
            energy = H_PLANCK * freq
            ans, wrongs = sci_distractors(
                energy, unit=r"\text{ J}", decimals=2,
                custom_vals=[H_PLANCK / freq, freq / H_PLANCK, energy * 10.0, energy * 0.5],
            )
            q = f"Calculate the energy of a photon of light having frequency $f = {f_e14:.2f} \\times 10^{{14}}\\text{{ Hz}}$. (Use $h = 6.63 \\times 10^{{-34}}\\text{{ J}}\\cdot\\text{{s}}$.)"
            exp = f"$E = hf = (6.63 \\times 10^{{-34}})({f_e14:.2f} \\times 10^{{14}}) = {fmt_sci(energy, math_wrap=False)}\\text{{ J}}$."
        else:
            lam_nm = r.randint(180, 680)
            lam_m = lam_nm * 1e-9
            energy = (H_PLANCK * C_LIGHT) / lam_m
            ans, wrongs = sci_distractors(
                energy, unit=r"\text{ J}", decimals=2,
                custom_vals=[H_PLANCK * lam_m, (H_PLANCK * C_LIGHT) / lam_nm, energy * 0.5, energy * 2.0],
            )
            q = f"Light of wavelength $\\lambda = {lam_nm}\\text{{ nm}}$ strikes a metal plate. Calculate the energy of each photon."
            exp = f"$\\lambda = {lam_nm} \\times 10^{{-9}}\\text{{ m}}$. $E = \\frac{{hc}}{{\\lambda}} = \\frac{{(6.63\\times 10^{{-34}})(3.0\\times 10^8)}}{{{lam_nm}\\times 10^{{-9}}}} = {fmt_sci(energy, math_wrap=False)}\\text{{ J}}$."
        return add_q("easy", "Photon Energy", q, ans, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_work_function_thresh(r: random.Random) -> bool:
        metal, f0_base = r.choice(METALS)
        f0 = round(f0_base * r.uniform(0.95, 1.05), 3)
        w0 = H_PLANCK * f0
        if r.random() < 0.55:
            ans, wrongs = sci_distractors(
                w0, unit=r"\text{ J}", decimals=2,
                custom_vals=[w0 * 10.0, w0 * 0.1, H_PLANCK / f0, w0 * 2.0],
            )
            q = f"The threshold frequency of {metal} is $f_0 = {fmt_sci(f0, decimals=2, math_wrap=False)}\\text{{ Hz}}$. Calculate the work function $W_0$ of {metal}."
            exp = f"$W_0 = h f_0 = (6.63 \\times 10^{{-34}})({fmt_sci(f0, decimals=2, math_wrap=False)}) = {fmt_sci(w0, math_wrap=False)}\\text{{ J}}$."
        else:
            w0_disp = round(w0 * 1e19, 2) * 1e-19
            lam0_nm = ((H_PLANCK * C_LIGHT) / w0_disp) * 1e9
            ans, wrongs = phys_numeric_distractors(
                lam0_nm, unit=r"\text{ nm}", decimals=1,
                custom_vals=[lam0_nm * 0.5, lam0_nm * 2.0, (w0_disp / (H_PLANCK * C_LIGHT)) * 1e9, lam0_nm * 1.25],
            )
            q = f"A {metal} cathode has a work function of $W_0 = {fmt_sci(w0_disp, decimals=2, math_wrap=False)}\\text{{ J}}$. Calculate its threshold wavelength in nanometres."
            exp = f"$\\lambda_0 = \\frac{{hc}}{{W_0}} = \\frac{{(6.63\\times 10^{{-34}})(3.0\\times 10^8)}}{{{fmt_sci(w0_disp, decimals=2, math_wrap=False)}}} = {lam0_nm:.1f}\\text{{ nm}}$."
        return add_q("easy", "Work Function and Threshold", q, ans, wrongs, exp, "Routine Procedures")

    def b_easy_ek_basic(r: random.Random) -> bool:
        metal, f0_base = r.choice(METALS)
        w0_e19 = round((H_PLANCK * f0_base) * 1e19, 2)
        w0 = w0_e19 * 1e-19
        e_phot_e19 = round(w0_e19 + r.uniform(0.8, 4.5), 2)
        e_phot = e_phot_e19 * 1e-19
        ek_max = e_phot - w0
        diag = {"type": "photoelectric_graph", "config": {"metal": metal, "hide_hints": True}} if r.random() < 0.45 else None
        ans, wrongs = sci_distractors(
            ek_max, unit=r"\text{ J}", decimals=2,
            custom_vals=[e_phot + w0, e_phot, w0, ek_max * 0.5],
        )
        q = (
            f"Photons each carrying energy $E = {e_phot_e19:.2f} \\times 10^{{-19}}\\text{{ J}}$ strike a {metal} surface whose work function is "
            f"$W_0 = {w0_e19:.2f} \\times 10^{{-19}}\\text{{ J}}$. Calculate the maximum kinetic energy of the emitted photoelectrons."
        )
        exp = f"$E_{{k(\\max)}} = E - W_0 = ({e_phot_e19:.2f} - {w0_e19:.2f}) \\times 10^{{-19}} = {fmt_sci(ek_max, math_wrap=False)}\\text{{ J}}$."
        return add_q("easy", "Photoelectric Equation", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_easy_concepts_spectra(r: random.Random) -> bool:
        variant = r.choice(["intensity", "below_f0", "graph_slope", "emission_spec", "absorption_spec"])
        metal, _ = r.choice(METALS)
        if variant == "intensity":
            diag = {"type": "photoelectric_graph", "config": {"metal": metal, "hide_hints": True}}
            q = (
                f"Monochromatic light of frequency $f > f_0$ ejects photoelectrons from a {metal} plate. "
                f"If the intensity of this same-frequency light is doubled, what happens to the photocurrent and $E_{{k(\\max)}}$?"
            )
            ans = "Photocurrent doubles; maximum kinetic energy remains unchanged."
            wrongs = [
                "Photocurrent stays constant; maximum kinetic energy doubles.",
                "Both photocurrent and maximum kinetic energy double.",
                "Photocurrent halves; maximum kinetic energy increases.",
                "Neither photocurrent nor maximum kinetic energy changes.",
                "Electrons stop being emitted because intensity does not carry energy.",
            ]
            exp = "Higher intensity at fixed frequency delivers more photons per second (more electrons, larger current), but each photon still has energy $hf$."
        elif variant == "below_f0":
            diag = None
            q = (
                f"Dim blue light ejects electrons from a {metal} surface immediately, whereas very intense red light of lower frequency than $f_0$ ejects no electrons. "
                f"What does this confirm?"
            )
            ans = "Emission depends on photon frequency exceeding the threshold frequency, supporting the particle nature of light."
            wrongs = [
                "Light behaves purely as a continuous classical wave whose energy adds up over time.",
                "Red light always moves faster than blue light in a vacuum.",
                "Increasing the intensity of red light increases each photon's energy $hf$.",
                "Work function $W_0$ doubles when red light is shone on the surface.",
                "Blue light has a longer wavelength and therefore lower photon energy.",
            ]
            exp = "No electrons are emitted if $f < f_0$, regardless of intensity, confirming quantised photon packets $E = hf$."
        elif variant == "graph_slope":
            diag = {"type": "photoelectric_graph", "config": {"metal": metal, "hide_hints": True}}
            q = (
                f"The graph shows maximum kinetic energy $E_{{k(\\max)}}$ plotted against frequency $f$ for {metal}. "
                f"What physical constant does the gradient of this straight line represent?"
            )
            ans = "Planck's constant, h"
            wrongs = [
                f"The work function of {metal}",
                "The threshold frequency of the surface",
                "The speed of light in vacuum",
                "The elementary charge of an electron",
                "The mass of an emitted photoelectron",
            ]
            exp = "From $E_{k(\\max)} = hf - W_0$, comparing with $y = mx + c$ shows the gradient $m$ equals Planck's constant $h$."
        elif variant == "emission_spec":
            diag = None
            gas = r.choice(["low-pressure hydrogen gas", "neon gas in a discharge tube", "heated sodium vapour", "mercury vapour"])
            q = f"How is an atomic line emission spectrum formed by {gas}?"
            ans = "Excited electrons fall from higher energy levels to lower energy levels, emitting photons of specific frequencies."
            wrongs = [
                "Ground-state electrons absorb all visible wavelengths equally to create bright bands.",
                "Free protons collide with neutrons to release a continuous rainbow spectrum.",
                "Electrons gain kinetic energy continuously from thermal blackbody radiation only.",
                "Photons are slowed down below $c$ inside empty space between gas atoms.",
                "Electrons jump from lower energy levels to higher energy levels by releasing photons.",
            ]
            exp = "An emission line corresponds to a photon of frequency $f = \\Delta E / h$ emitted when an electron drops to a lower discrete energy state."
        else:
            diag = None
            q = "How is an atomic line absorption spectrum produced when white light passes through a cool gas?"
            ans = "Atoms absorb photons whose energies match exact transitions from lower to higher electron energy levels, leaving dark lines."
            wrongs = [
                "The gas emits bright monochromatic laser lines at all wavelengths simultaneously.",
                "Cool gas atoms reflect only red wavelengths while transmitting ultraviolet light.",
                "Free electrons annihilate white light photons independently of atomic energy levels.",
                "Dark lines form because Planck's constant decreases inside a cool gas.",
                "Excited electrons drop downwards to produce dark fringes by destructive gravity.",
            ]
            exp = "Cool gas atoms absorb specific wavelengths matching $\\Delta E = hf$ to excite electrons upward, creating dark absorption lines on a continuous background."
        return add_q("easy", "Photoelectric Principles and Spectra", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    # ---------------- MEDIUM ----------------
    def b_med_ek_from_lambda(r: random.Random) -> bool:
        metal, f0_base = r.choice(METALS)
        w0 = H_PLANCK * f0_base
        w0_e19 = round(w0 * 1e19, 2)
        w0_clean = w0_e19 * 1e-19
        lam_max_nm = int((H_PLANCK * C_LIGHT / w0_clean) * 1e9)
        lam_nm = r.randint(max(110, lam_max_nm - 190), max(140, lam_max_nm - 35))
        e_phot = (H_PLANCK * C_LIGHT) / (lam_nm * 1e-9)
        ek = e_phot - w0_clean
        if ek <= 1e-20:
            return False
        ans, wrongs = sci_distractors(
            ek, unit=r"\text{ J}", decimals=2,
            custom_vals=[e_phot, e_phot + w0_clean, w0_clean, ek * 0.5],
        )
        q = (
            f"Ultraviolet or visible light of wavelength $\\lambda = {lam_nm}\\text{{ nm}}$ falls on a {metal} surface "
            f"whose work function is $W_0 = {w0_e19:.2f} \\times 10^{{-19}}\\text{{ J}}$. "
            f"Calculate the maximum kinetic energy of the ejected photoelectrons."
        )
        exp = f"$E = \\frac{{hc}}{{\\lambda}} = {fmt_sci(e_phot, math_wrap=False)}\\text{{ J}}$. $E_{{k(\\max)}} = E - W_0 = {fmt_sci(ek, math_wrap=False)}\\text{{ J}}$."
        return add_q("medium", "Kinetic Energy from Wavelength", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_max_speed(r: random.Random) -> bool:
        metal, f0_base = r.choice(METALS)
        w0_e19 = round((H_PLANCK * f0_base) * 1e19, 2)
        w0 = w0_e19 * 1e-19
        f_e14 = round((f0_base / 1e14) + r.uniform(1.8, 8.5), 2)
        freq = f_e14 * 1e14
        ek = H_PLANCK * freq - w0
        v_max = math.sqrt((2.0 * ek) / M_ELECTRON)
        ans, wrongs = sci_distractors(
            v_max, unit=r"\text{ m}\cdot\text{s}^{-1}", decimals=2,
            custom_vals=[math.sqrt(ek / M_ELECTRON), math.sqrt((2.0 * H_PLANCK * freq) / M_ELECTRON), (2.0 * ek) / M_ELECTRON, v_max * 0.5],
        )
        q = (
            f"Electromagnetic radiation of frequency ${f_e14:.2f} \\times 10^{{14}}\\text{{ Hz}}$ strikes a {metal} plate "
            f"of work function $W_0 = {w0_e19:.2f} \\times 10^{{-19}}\\text{{ J}}$. "
            f"Calculate the maximum speed of the emitted photoelectrons. (Use $m_e = 9.11 \\times 10^{{-31}}\\text{{ kg}}$.)"
        )
        exp = (
            f"$E_{{k(\\max)}} = hf - W_0 = {fmt_sci(ek, math_wrap=False)}\\text{{ J}}$. "
            f"$v_{{\\max}} = \\sqrt{{\\frac{{2 E_{{k(\\max)}}}}{{m_e}}}} = {fmt_sci(v_max, math_wrap=False)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$."
        )
        return add_q("medium", "Maximum Photoelectron Speed", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_solve_f0_from_ek(r: random.Random) -> bool:
        metal, f0_base = r.choice(METALS)
        f_e14 = round((f0_base / 1e14) + r.uniform(2.0, 9.0), 2)
        freq = f_e14 * 1e14
        v_e5 = round(math.sqrt(max(0.5, 2.0 * H_PLANCK * (freq - f0_base) / M_ELECTRON)) / 1e5, 2)
        v_ms = v_e5 * 1e5
        ek = 0.5 * M_ELECTRON * (v_ms ** 2)
        w0 = H_PLANCK * freq - ek
        if w0 <= 1e-19:
            return False
        f0_calc = w0 / H_PLANCK
        diag = {"type": "photoelectric_graph", "config": {"metal": metal, "show_f0_value": False, "hide_hints": True}} if r.random() < 0.4 else None
        ans, wrongs = sci_distractors(
            f0_calc, unit=r"\text{ Hz}", decimals=2,
            custom_vals=[freq + ek / H_PLANCK, freq, ek / H_PLANCK, f0_calc * 0.5],
        )
        q = (
            f"When radiation of frequency ${f_e14:.2f} \\times 10^{{14}}\\text{{ Hz}}$ illuminates a {metal} surface, "
            f"photoelectrons are emitted with a maximum speed of ${v_e5:.2f} \\times 10^5\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. "
            f"Calculate the threshold frequency $f_0$ of the surface."
        )
        exp = (
            f"$E_{{k(\\max)}} = \\frac{{1}}{{2}}m_e v_{{\\max}}^2 = {fmt_sci(ek, math_wrap=False)}\\text{{ J}}$, "
            f"$W_0 = hf - E_{{k(\\max)}} = {fmt_sci(w0, math_wrap=False)}\\text{{ J}}$, so $f_0 = \\frac{{W_0}}{{h}} = {fmt_sci(f0_calc, math_wrap=False)}\\text{{ Hz}}$."
        )
        return add_q("medium", "Determining Threshold Frequency", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_atomic_transition(r: random.Random) -> bool:
        e_low = round(r.uniform(1.2, 6.5), 2)
        e_high = round(e_low + r.uniform(1.4, 5.5), 2)
        de_e19 = e_high - e_low
        de = de_e19 * 1e-19
        if r.random() < 0.5:
            freq = de / H_PLANCK
            ans, wrongs = sci_distractors(
                freq, unit=r"\text{ Hz}", decimals=2,
                custom_vals=[(e_high * 1e-19) / H_PLANCK, (e_low * 1e-19) / H_PLANCK, (de_e19 * 1e-19) * H_PLANCK],
            )
            q = (
                f"An electron in an atom transitions from a higher energy level $E_2 = {e_high:.2f} \\times 10^{{-19}}\\text{{ J}}$ "
                f"to a lower energy level $E_1 = {e_low:.2f} \\times 10^{{-19}}\\text{{ J}}$. Calculate the frequency of the emitted photon."
            )
            exp = f"$\\Delta E = E_2 - E_1 = {de_e19:.2f} \\times 10^{{-19}}\\text{{ J}}$, $f = \\frac{{\\Delta E}}{{h}} = {fmt_sci(freq, math_wrap=False)}\\text{{ Hz}}$."
        else:
            lam_nm = ((H_PLANCK * C_LIGHT) / de) * 1e9
            ans, wrongs = phys_numeric_distractors(
                lam_nm, unit=r"\text{ nm}", decimals=1,
                custom_vals=[lam_nm * 0.5, lam_nm * 2.0, ((H_PLANCK * C_LIGHT) / (e_high * 1e-19)) * 1e9, lam_nm * 1.3],
            )
            q = (
                f"An electron drops between two atomic energy levels separated by $\\Delta E = {de_e19:.2f} \\times 10^{{-19}}\\text{{ J}}$. "
                f"Calculate the wavelength of the emitted photon in nanometres."
            )
            exp = f"$\\lambda = \\frac{{hc}}{{\\Delta E}} = {lam_nm:.1f}\\text{{ nm}}$."
        return add_q("medium", "Atomic Energy Level Transitions", q, ans, wrongs, exp, "Routine Procedures")

    # ---------------- HARD ----------------
    def b_hard_two_frequencies(r: random.Random) -> bool:
        f0_e14 = round(r.uniform(3.8, 7.5), 2)
        f1_e14 = round(f0_e14 + r.uniform(1.5, 4.0), 2)
        f2_e14 = round(f1_e14 + r.uniform(2.5, 6.0), 2)
        ek1 = H_PLANCK * ((f1_e14 - f0_e14) * 1e14)
        ek2 = H_PLANCK * ((f2_e14 - f0_e14) * 1e14)
        ek1_disp = round(ek1 * 1e19, 2) * 1e-19
        w0_calc = H_PLANCK * (f1_e14 * 1e14) - ek1_disp
        ek2_calc = H_PLANCK * (f2_e14 * 1e14) - w0_calc
        v2 = math.sqrt((2.0 * ek2_calc) / M_ELECTRON)
        v1 = math.sqrt((2.0 * ek1_disp) / M_ELECTRON)
        ans, wrongs = sci_distractors(
            v2, unit=r"\text{ m}\cdot\text{s}^{-1}", decimals=2,
            custom_vals=[v1 * (f2_e14 / f1_e14), math.sqrt((2.0 * H_PLANCK * f2_e14 * 1e14) / M_ELECTRON), v1 * math.sqrt(f2_e14 / f1_e14), v2 * 0.5],
        )
        q = (
            f"When light of frequency $f_1 = {f1_e14:.2f} \\times 10^{{14}}\\text{{ Hz}}$ strikes a metal surface, the maximum kinetic energy of emitted electrons is "
            f"${fmt_sci(ek1_disp, decimals=2, math_wrap=False)}\\text{{ J}}$. "
            f"If the frequency is increased to $f_2 = {f2_e14:.2f} \\times 10^{{14}}\\text{{ Hz}}$, calculate the new maximum speed of the emitted photoelectrons."
        )
        exp = (
            f"$W_0 = h f_1 - E_{{k1}} = {fmt_sci(w0_calc, math_wrap=False)}\\text{{ J}}$, "
            f"$E_{{k2}} = h f_2 - W_0 = {fmt_sci(ek2_calc, math_wrap=False)}\\text{{ J}}$, "
            f"so $v_2 = \\sqrt{{\\frac{{2 E_{{k2}}}}{{m_e}}}} = {fmt_sci(v2, math_wrap=False)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$."
        )
        return add_q("hard", "Two-Frequency Photoelectric Experiment", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_laser_photons(r: random.Random) -> bool:
        p_mw = r.randint(15, 250)
        p_w = p_mw / 1000.0
        lam_nm = r.randint(250, 650)
        lam_m = lam_nm * 1e-9
        e_phot = (H_PLANCK * C_LIGHT) / lam_m
        n_per_sec = p_w / e_phot
        ans, wrongs = sci_distractors(
            n_per_sec, unit=r"\text{ photons}\cdot\text{s}^{-1}", decimals=2,
            custom_vals=[p_w * e_phot, p_mw / e_phot, e_phot / p_w, n_per_sec * 0.5],
        )
        q = (
            f"A monochromatic laser pointer of power ${p_mw}\\text{{ mW}}$ emits light of wavelength $\\lambda = {lam_nm}\\text{{ nm}}$. "
            f"Calculate the number of photons emitted per second."
        )
        exp = (
            f"$E_{{\\text{{photon}}}} = \\frac{{hc}}{{\\lambda}} = {fmt_sci(e_phot, math_wrap=False)}\\text{{ J}}$. "
            f"$\\frac{{N}}{{\\Delta t}} = \\frac{{P}}{{E_{{\\text{{photon}}}}}} = \\frac{{{p_w:.3f}}}{{{fmt_sci(e_phot, math_wrap=False)}}} = {fmt_sci(n_per_sec, math_wrap=False)}\\text{{ photons}}\\cdot\\text{{s}}^{{-1}}$."
        )
        return add_q("hard", "Photon Flux from Power", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_stopping_potential(r: random.Random) -> bool:
        metal, f0_base = r.choice(METALS)
        w0_e19 = round((H_PLANCK * f0_base) * 1e19, 2)
        w0 = w0_e19 * 1e-19
        lam_max_nm = int((H_PLANCK * C_LIGHT / w0) * 1e9)
        lam_nm = r.randint(max(115, lam_max_nm - 180), max(135, lam_max_nm - 35))
        e_phot = (H_PLANCK * C_LIGHT) / (lam_nm * 1e-9)
        ek = e_phot - w0
        if ek <= 2e-20:
            return False
        vs = ek / Q_ELECTRON
        ans, wrongs = phys_numeric_distractors(
            vs, unit=r"\text{ V}", decimals=2,
            custom_vals=[e_phot / Q_ELECTRON, w0 / Q_ELECTRON, vs * 2.0, vs * 0.5],
        )
        q = (
            f"Light of wavelength ${lam_nm}\\text{{ nm}}$ illuminates a {metal} photocathode ($W_0 = {w0_e19:.2f} \\times 10^{{-19}}\\text{{ J}}$). "
            f"Calculate the minimum stopping potential $V_s$ required to just halt the fastest photoelectrons."
        )
        exp = f"$E_{{k(\\max)}} = \\frac{{hc}}{{\\lambda}} - W_0 = {fmt_sci(ek, math_wrap=False)}\\text{{ J}}$, so $V_s = \\frac{{E_{{k(\\max)}}}}{{q_e}} = {vs:.2f}\\text{{ V}}$."
        return add_q("hard", "Stopping Potential", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_graph_y_intercept(r: random.Random) -> bool:
        metal, f0_base = r.choice(METALS)
        f0_e14 = round(f0_base / 1e14, 2)
        f1_e14 = round(f0_e14 + r.uniform(2.0, 5.5), 2)
        ek1 = round((H_PLANCK * (f1_e14 - f0_e14) * 1e14) * 1e19, 2) * 1e-19
        # Compute from displayed rounded values: h_eff = H_PLANCK -> f0 = f1 - ek1/H_PLANCK -> W0 = H_PLANCK*f1 - ek1
        w0_val = H_PLANCK * (f1_e14 * 1e14) - ek1
        if w0_val <= 1e-19:
            return False
        y_int = -w0_val
        diag = {"type": "photoelectric_graph", "config": {"metal": metal, "show_f0_value": False, "hide_hints": True}}
        ans, wrongs = sci_distractors(
            y_int, unit=r"\text{ J}", decimals=2, allow_negative=True,
            custom_vals=[w0_val, -ek1, -(H_PLANCK * f1_e14 * 1e14), y_int * 2.0],
        )
        q = (
            f"From an experiment on {metal}, a straight-line graph of $E_{{k(\\max)}}$ versus frequency $f$ passes through $(f = {f1_e14:.2f} \\times 10^{{14}}\\text{{ Hz}},\\; E_{{k(\\max)}} = {fmt_sci(ek1, decimals=2, math_wrap=False)}\\text{{ J}})$ "
            f"with gradient $h = 6.63 \\times 10^{{-34}}\\text{{ J}}\\cdot\\text{{s}}$. Determine the y-intercept of the extrapolated line."
        )
        exp = f"At $f = 0$, the y-intercept is $-W_0 = E_{{k(\\max)}} - hf_1 = {fmt_sci(y_int, math_wrap=False)}\\text{{ J}}$."
        return add_q("hard", "Photoelectric Graph Extrapolation", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    builders = {
        "easy": [b_easy_photon_energy, b_easy_work_function_thresh, b_easy_ek_basic, b_easy_concepts_spectra],
        "medium": [b_med_ek_from_lambda, b_med_max_speed, b_med_solve_f0_from_ek, b_med_atomic_transition],
        "hard": [b_hard_two_frequencies, b_hard_laser_photons, b_hard_stopping_potential, b_hard_graph_y_intercept],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../paper1_optical_phenomena.json"))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
