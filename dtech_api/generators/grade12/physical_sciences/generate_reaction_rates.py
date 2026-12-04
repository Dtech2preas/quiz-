"""Grade 12 Physical Sciences (Paper 2) — Reaction Rates generator."""

from __future__ import annotations

import json
import math
import os
import random
import time

from _physci_common import (
    MOLAR_MASSES,
    VM_STP,
    get_target_counts,
    make_adder,
    phys_numeric_distractors,
    run_balanced_builders,
)

TOPIC_LABEL = "Reaction Rates"


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 2")

    # ---------------- EASY ----------------
    def b_easy_avg_rate(r: random.Random) -> bool:
        mode = r.choice(["mass", "volume", "conc"])
        dt = r.randint(15, 180)
        if mode == "mass":
            m0 = round(r.uniform(120.0, 220.0), 2)
            dm = round(r.uniform(0.45, 4.80), 2)
            m1 = m0 - dm
            rate = dm / dt
            ans, wrongs = phys_numeric_distractors(
                rate, unit=r"\text{ g}\cdot\text{s}^{-1}", decimals=4,
                custom_vals=[dt / dm, m0 / dt, m1 / dt, dm * dt],
            )
            q = (
                f"During the reaction between $\\text{{CaCO}}_3(\\text{{s}})$ and excess $\\text{{HCl}}(\\text{{aq}})$ in an open flask, "
                f"the total mass drops from ${m0:.2f}\\text{{ g}}$ to ${m1:.2f}\\text{{ g}}$ in ${dt}\\text{{ s}}$. "
                f"Calculate the average rate of mass loss in $\\text{{g}}\\cdot\\text{{s}}^{{-1}}$."
            )
            exp = f"$\\text{{Rate}} = \\frac{{\\Delta m}}{{\\Delta t}} = \\frac{{{dm:.2f}}}{{{dt}}} = {rate:.4f}\\text{{ g}}\\cdot\\text{{s}}^{{-1}}$."
            diag = None
        elif mode == "volume":
            v_cm3 = r.randint(30, 480)
            rate = v_cm3 / dt
            diag = {"type": "gas_syringe_rate", "config": {"gas": r.choice(["CO₂ gas", "H₂ gas"])}} if r.random() < 0.45 else None
            ans, wrongs = phys_numeric_distractors(
                rate, unit=r"\text{ cm}^3\cdot\text{s}^{-1}", decimals=2,
                custom_vals=[dt / v_cm3, v_cm3 * dt, rate * 0.5, rate * 2.0],
            )
            q = (
                f"A gas syringe collects ${v_cm3}\\text{{ cm}}^3$ of gas during the first ${dt}\\text{{ s}}$ of a reaction. "
                f"Calculate the average rate of gas production in $\\text{{cm}}^3\\cdot\\text{{s}}^{{-1}}$."
            )
            exp = f"$\\text{{Rate}} = \\frac{{\\Delta V}}{{\\Delta t}} = \\frac{{{v_cm3}}}{{{dt}}} = {rate:.2f}\\text{{ cm}}^3\\cdot\\text{{s}}^{{-1}}$."
        else:
            c1 = round(r.uniform(0.80, 2.40), 2)
            dc = round(r.uniform(0.15, c1 - 0.15), 2)
            c2 = c1 - dc
            rate = dc / dt
            diag = None
            ans, wrongs = phys_numeric_distractors(
                rate, unit=r"\text{ mol}\cdot\text{dm}^{-3}\cdot\text{s}^{-1}", decimals=4,
                custom_vals=[c1 / dt, c2 / dt, dt / dc, dc * dt],
            )
            q = (
                f"The concentration of a reactant decreases from ${c1:.2f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$ to ${c2:.2f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$ "
                f"over ${dt}\\text{{ s}}$. Calculate the average reaction rate."
            )
            exp = f"$\\text{{Rate}} = \\frac{{-\\Delta c}}{{\\Delta t}} = \\frac{{{c1:.2f} - {c2:.2f}}}{{{dt}}} = {rate:.4f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}\\cdot\\text{{s}}^{{-1}}$."
        return add_q("easy", "Average Reaction Rate", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_easy_energy_profile(r: random.Random) -> bool:
        exo = r.random() < 0.5
        h_react = r.randint(40, 140)
        h_prod = (h_react - r.randint(25, min(90, h_react - 10))) if exo else (h_react + r.randint(25, 95))
        h_act = max(h_react, h_prod) + r.randint(35, 110)
        dh = h_prod - h_react
        ea_fwd = h_act - h_react
        diag = {
            "type": "energy_profile",
            "config": {"type_reaction": "exothermic" if exo else "endothermic", "catalyzed": False},
        }
        if r.random() < 0.5:
            ans, wrongs = phys_numeric_distractors(
                dh, unit=r"\text{ kJ}\cdot\text{mol}^{-1}", decimals=1, allow_negative=True,
                custom_vals=[-dh, ea_fwd, h_act - h_prod, float(h_prod)],
            )
            q = (
                f"For a chemical reaction, the potential energy of reactants is ${h_react}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$, "
                f"activated complex is ${h_act}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$, and products is ${h_prod}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$. "
                f"Calculate $\\Delta H$ for the forward reaction."
            )
            exp = f"$\\Delta H = E_{{\\text{{products}}}} - E_{{\\text{{reactants}}}} = {h_prod} - {h_react} = {dh:.1f}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$."
        else:
            ans, wrongs = phys_numeric_distractors(
                ea_fwd, unit=r"\text{ kJ}\cdot\text{mol}^{-1}", decimals=1,
                custom_vals=[h_act - h_prod, float(h_act), abs(dh), float(h_react)],
            )
            q = (
                f"In the potential energy profile of a reaction, reactants lie at ${h_react}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$, "
                f"the activated complex peak is at ${h_act}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$, and products are at ${h_prod}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$. "
                f"Calculate the forward activation energy $E_a$."
            )
            exp = f"$E_a = E_{{\\text{{activated complex}}}} - E_{{\\text{{reactants}}}} = {h_act} - {h_react} = {ea_fwd:.1f}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$."
        return add_q("easy", "Reaction Energy Profiles", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_easy_collision_factors(r: random.Random) -> bool:
        factor = r.choice(["temp", "surface_area", "conc", "catalyst"])
        rxn_sub = r.choice(["zinc granules and HCl", "marble chips and dilute HCl", "magnesium ribbon and HCl", "sodium thiosulfate and HCl"])
        if factor == "temp":
            t1 = r.randint(20, 30)
            t2 = t1 + r.randint(15, 30)
            diag = {"type": "maxwell_boltzmann", "config": {"compare_temp": True, "catalyst": False, "hide_temp_hints": True}}
            q = (
                f"When reacting {rxn_sub}, the reaction temperature is raised from ${t1}^\\circ\\text{{C}}$ to ${t2}^\\circ\\text{{C}}$. "
                f"According to collision theory, why does the reaction rate increase?"
            )
            ans = "Average kinetic energy of particles increases, so more collisions per unit time have energy equal to or greater than Ea."
            wrongs = [
                "The activation energy Ea decreases significantly when the solution is heated.",
                "The enthalpy change of the reaction becomes twice as exothermic.",
                "A positive catalyst is formed inside the flask during heating.",
                "The molar mass of the reactants decreases so particles vanish faster.",
                "All collisions become effective regardless of particle orientation.",
            ]
            exp = "Higher temperature raises average kinetic energy, shifting the Maxwell-Boltzmann curve right so a larger fraction of collisions possess $E \\ge E_a$."
        elif factor == "surface_area":
            diag = None
            q = (
                f"In an experiment with {rxn_sub}, solid lumps are ground into a fine powder of identical mass. "
                f"How does this affect the initial reaction rate and total volume of gas produced (with excess acid)?"
            )
            ans = "Initial reaction rate increases; total volume of gas produced remains unchanged."
            wrongs = [
                "Both initial reaction rate and total volume of gas produced increase.",
                "Initial reaction rate remains unchanged; total volume of gas increases.",
                "Initial reaction rate decreases because powder has lower density.",
                "Activation energy Ea is lowered when the solid is powdered.",
                "Total volume of gas halves because the powder reacts too quickly.",
            ]
            exp = "Powdered solid exposes greater surface area for collisions (faster rate), while the same number of moles yields the same total gas volume."
        elif factor == "conc":
            c1 = round(r.uniform(0.4, 0.8), 1)
            c2 = round(c1 * 2.0, 1)
            diag = None
            q = (
                f"If the concentration of excess $\\text{{HCl}}(\\text{{aq}})$ reacting with a fixed mass of metal is increased from ${c1:.1f}$ to ${c2:.1f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$, "
                f"which collision-theory statement is correct?"
            )
            ans = "There are more acid particles per unit volume, causing more effective collisions per second."
            wrongs = [
                "The average kinetic energy of individual acid molecules doubles.",
                "The activation energy of the reaction is halved.",
                "Each collision becomes twice as energetic even at constant temperature.",
                "The enthalpy change becomes more negative.",
                "The total moles of metal consumed doubles.",
            ]
            exp = "Higher concentration increases particle number density, directly increasing the frequency of effective collisions per unit time."
        else:
            diag = {"type": "maxwell_boltzmann", "config": {"compare_temp": False, "catalyst": True, "hide_temp_hints": True}}
            q = "How does adding an appropriate catalyst increase the rate of a chemical reaction without being consumed?"
            ans = "It provides an alternative reaction pathway with a lower activation energy Ea."
            wrongs = [
                "It increases the average kinetic energy of all reactant molecules.",
                "It makes the reaction more exothermic by decreasing product potential energy.",
                "It increases the equilibrium constant Kc for the forward reaction.",
                "It shifts the kinetic energy of particles above the uncatalysed Ea.",
                "It increases the total mass of reactants available to react.",
            ]
            exp = "A catalyst lowers activation energy $E_a$ via an alternative pathway, increasing the fraction of particles with $E \\ge E_a$."
        return add_q("easy", "Collision Theory and Rate Factors", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_easy_stp_moles(r: random.Random) -> bool:
        v_cm3 = r.randint(112, 1680)
        v_dm3 = v_cm3 / 1000.0
        mol = v_dm3 / VM_STP
        gas = r.choice([r"\text{CO}_2", r"\text{H}_2", r"\text{O}_2"])
        diag = {"type": "gas_syringe_rate", "config": {"gas": "CO₂ gas" if "CO" in gas else "H₂ gas"}} if r.random() < 0.4 else None
        ans, wrongs = phys_numeric_distractors(
            mol, unit=r"\text{ mol}", decimals=4,
            custom_vals=[v_cm3 / VM_STP, v_dm3 * VM_STP, mol * 2.0, mol * 0.5],
        )
        q = f"A reaction produces ${v_cm3}\\text{{ cm}}^3$ of ${gas}(\\text{{g}})$ measured at STP ($V_m = 22.4\\text{{ dm}}^3\\cdot\\text{{mol}}^{{-1}}$). Calculate the number of moles of gas collected."
        exp = f"$V = {v_dm3:.3f}\\text{{ dm}}^3$, so $n = \\frac{{{v_dm3:.3f}}}{{22.4}} = {mol:.4f}\\text{{ mol}}$."
        return add_q("easy", "Gas Volume at STP", q, ans, wrongs, exp, "Routine Procedures", diag)

    # ---------------- MEDIUM ----------------
    def b_med_rev_cat_ea(r: random.Random) -> bool:
        ea_fwd = r.randint(95, 220)
        exo = r.random() < 0.55
        dh = -r.randint(20, 65) if exo else r.randint(20, min(ea_fwd - 35, 70))
        max_drop = min(50, ea_fwd - abs(dh) - 10)
        if max_drop < 16:
            return False
        cat_drop = r.randint(15, max_drop)
        diag = {"type": "energy_profile", "config": {"type_reaction": "exothermic" if exo else "endothermic", "catalyzed": True}}
        if r.random() < 0.55:
            ea_rev = ea_fwd - dh
            ans, wrongs = phys_numeric_distractors(
                ea_rev, unit=r"\text{ kJ}\cdot\text{mol}^{-1}", decimals=1,
                custom_vals=[ea_fwd + dh, float(ea_fwd), float(abs(dh)), ea_rev - cat_drop],
            )
            q = (
                f"A reversible reaction has a forward activation energy $E_a = {ea_fwd}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$ "
                f"and enthalpy change $\\Delta H = {dh}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$. "
                f"Calculate the activation energy of the reverse reaction."
            )
            exp = f"$E_{{a,\\text{{rev}}}} = E_{{a,\\text{{fwd}}}} - \\Delta H = {ea_fwd} - ({dh}) = {ea_rev:.1f}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$."
        else:
            ea_cat = ea_fwd - cat_drop
            ans, wrongs = phys_numeric_distractors(
                ea_cat, unit=r"\text{ kJ}\cdot\text{mol}^{-1}", decimals=1,
                custom_vals=[ea_fwd - dh, float(ea_fwd), float(cat_drop), ea_fwd + cat_drop],
            )
            q = (
                f"An uncatalysed reaction has forward activation energy $E_a = {ea_fwd}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$ "
                f"and $\\Delta H = {dh}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$. Adding a catalyst lowers the activated complex peak by ${cat_drop}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$. "
                f"What is the catalysed forward activation energy?"
            )
            exp = f"Adding a catalyst lowers $E_a$ by ${cat_drop}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$: $E_{{a,\\text{{cat}}}} = {ea_fwd} - {cat_drop} = {ea_cat:.1f}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$ (while $\\Delta H$ stays unchanged)."
        return add_q("medium", "Reverse and Catalysed Activation Energy", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_stoich_rate(r: random.Random) -> bool:
        reactant = r.choice([
            ("CaCO3", 100.0, "CO2", 1, "marble chips (CaCO₃)"),
            ("Zn", 65.0, "H2", 1, "zinc granules (Zn)"),
            ("Mg", 24.0, "H2", 1, "magnesium ribbon (Mg)"),
        ])
        sym, mm, gas_sym, gas_ratio, desc = reactant
        mass_g = round(r.uniform(1.2, 12.0), 2)
        dt = r.randint(25, 160)
        n_solid = mass_g / mm
        n_gas = n_solid * gas_ratio
        v_gas_cm3 = n_gas * VM_STP * 1000.0
        diag = {"type": "gas_syringe_rate", "config": {"gas": "CO₂ gas" if gas_sym == "CO2" else "H₂ gas"}} if r.random() < 0.4 else None
        if r.random() < 0.55:
            rate_mol = n_gas / dt
            ans, wrongs = phys_numeric_distractors(
                rate_mol, unit=r"\text{ mol}\cdot\text{s}^{-1}", decimals=5,
                custom_vals=[mass_g / dt, n_gas * dt, rate_mol * 2.0, rate_mol * 0.5],
            )
            q = (
                f"${mass_g:.2f}\\text{{ g}}$ of pure {desc} reacts completely with excess dilute $\\text{{HCl}}(\\text{{aq}})$ in ${dt}\\text{{ s}}$. "
                f"Calculate the average rate of formation of gas in $\\text{{mol}}\\cdot\\text{{s}}^{{-1}}$."
            )
            exp = f"$n = \\frac{{{mass_g:.2f}}}{{{mm:.1f}}} = {n_solid:.4f}\\text{{ mol}}$. $\\text{{Rate}} = \\frac{{{n_gas:.4f}}}{{{dt}}} = {rate_mol:.5f}\\text{{ mol}}\\cdot\\text{{s}}^{{-1}}$."
        else:
            rate_cm3 = v_gas_cm3 / dt
            ans, wrongs = phys_numeric_distractors(
                rate_cm3, unit=r"\text{ cm}^3\cdot\text{s}^{-1}", decimals=2,
                custom_vals=[(n_gas * VM_STP) / dt, rate_cm3 * 0.5, rate_cm3 * 2.0, v_gas_cm3],
            )
            q = (
                f"${mass_g:.2f}\\text{{ g}}$ of pure {desc} reacts completely with excess $\\text{{HCl}}(\\text{{aq}})$ in ${dt}\\text{{ s}}$ at STP. "
                f"Calculate the average rate of gas formation in $\\text{{cm}}^3\\cdot\\text{{s}}^{{-1}}$."
            )
            exp = f"$n = {n_gas:.4f}\\text{{ mol}} \\implies V = {v_gas_cm3:.1f}\\text{{ cm}}^3$. $\\text{{Rate}} = \\frac{{{v_gas_cm3:.1f}}}{{{dt}}} = {rate_cm3:.2f}\\text{{ cm}}^3\\cdot\\text{{s}}^{{-1}}$."
        return add_q("medium", "Stoichiometric Rate Calculations", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_maxwell_analysis(r: random.Random) -> bool:
        variant = r.choice(["compare_curves", "total_area", "catalyst_curve"])
        diag = {
            "type": "maxwell_boltzmann",
            "config": {"compare_temp": variant != "catalyst_curve", "catalyst": variant == "catalyst_curve", "hide_temp_hints": True},
        }
        if variant == "compare_curves":
            q = (
                "The Maxwell-Boltzmann distribution curves P and Q represent the same gas sample at two different temperatures. "
                "Curve Q has a lower peak shifted to higher kinetic energy. Which statement about Curve Q is correct?"
            )
            ans = "Curve Q is at a higher temperature and has a larger fraction of molecules with kinetic energy at least Ea."
            wrongs = [
                "Curve Q is at a lower temperature and has fewer effective collisions per second.",
                "Curve Q represents the addition of a catalyst, lowering the activation energy Ea.",
                "The total area under Curve Q is larger because more gas molecules were added.",
                "Curve Q has a higher peak because particles move slower at higher temperatures.",
                "Curve Q has a smaller fraction of molecules exceeding Ea.",
            ]
            exp = "Increasing temperature flattens and shifts the curve right (Curve Q), increasing the shaded area beyond $E_a$ while total area remains constant."
        elif variant == "total_area":
            q = (
                "When a fixed mass of gas is heated from $T_1$ to $T_2$ in a sealed vessel, how does the total area under the Maxwell-Boltzmann curve change?"
            )
            ans = "It remains unchanged because the total number of molecules is constant."
            wrongs = [
                "It increases proportionally to the Kelvin temperature.",
                "It decreases because the peak height drops at higher temperatures.",
                "It shifts entirely to zero because Ea increases.",
                "It doubles when temperature is doubled.",
                "It equals the enthalpy change of the reaction.",
            ]
            exp = "The area under a Maxwell-Boltzmann curve represents the total number of molecules, which stays constant when only temperature changes."
        else:
            q = (
                "On the Maxwell-Boltzmann kinetic energy distribution diagram with a catalyst added, why does the shape of the distribution curve itself not shift?"
            )
            ans = "A catalyst does not alter temperature or molecular kinetic energies; it only shifts the vertical Ea line to the left."
            wrongs = [
                "A catalyst increases the temperature of the reactants equally.",
                "A catalyst shifts the peak to the right while shifting Ea to the right.",
                "A catalyst doubles the total area under the curve.",
                "A catalyst converts exothermic reactions into endothermic reactions.",
                "A catalyst reduces the total number of collisions per second.",
            ]
            exp = "At constant temperature the kinetic energy distribution is fixed; a catalyst lowers the activation energy threshold line $E_a$ to the left."
        return add_q("medium", "Maxwell-Boltzmann Distribution", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_med_interval_rate(r: random.Random) -> bool:
        t1 = r.randint(10, 40)
        t2 = t1 + r.randint(15, 55)
        v1 = r.randint(25, 160)
        dv = r.randint(20, 140)
        v2 = v1 + dv
        rate = dv / (t2 - t1)
        ans, wrongs = phys_numeric_distractors(
            rate, unit=r"\text{ cm}^3\cdot\text{s}^{-1}", decimals=2,
            custom_vals=[v2 / t2, v1 / t1, (v2 + v1) / (t2 - t1), dv / t2],
        )
        q = (
            f"In a reaction-rate investigation, the cumulative volume of hydrogen gas collected is ${v1}\\text{{ cm}}^3$ at $t = {t1}\\text{{ s}}$ "
            f"and ${v2}\\text{{ cm}}^3$ at $t = {t2}\\text{{ s}}$. Calculate the average rate of reaction over the interval $t = {t1}\\text{{ s}}$ to $t = {t2}\\text{{ s}}$."
        )
        exp = f"$\\text{{Rate}} = \\frac{{V_2 - V_1}}{{t_2 - t_1}} = \\frac{{{v2} - {v1}}}{{{t2} - {t1}}} = \\frac{{{dv}}}{{{t2 - t1}}} = {rate:.2f}\\text{{ cm}}^3\\cdot\\text{{s}}^{{-1}}$."
        return add_q("medium", "Time-Interval Rate", q, ans, wrongs, exp, "Routine Procedures")

    # ---------------- HARD ----------------
    def b_hard_limiting_gas(r: random.Random) -> bool:
        # Mg/Zn + 2HCl -> Salt + H2
        metal, metal_tex, mm = r.choice([
            ("Mg", r"\text{Mg}", 24.0),
            ("Zn", r"\text{Zn}", 65.0),
            ("CaCO3", r"\text{CaCO}_3", 100.0),
        ])
        m_g = round(r.uniform(1.8, 12.0), 2)
        n_metal = m_g / mm
        v_acid_cm3 = r.randint(40, 220)
        c_acid = round(r.uniform(0.30, 1.50), 2)
        n_hcl = c_acid * (v_acid_cm3 / 1000.0)
        if abs(n_metal - n_hcl / 2.0) < 0.005:
            return False
        n_lim = min(n_metal, n_hcl / 2.0)
        v_gas_dm3 = n_lim * VM_STP
        wrong_other = max(n_metal, n_hcl / 2.0) * VM_STP
        diag = {"type": "gas_syringe_rate", "config": {"gas": "CO₂ gas" if metal == "CaCO3" else "H₂ gas"}} if r.random() < 0.4 else None
        ans, wrongs = phys_numeric_distractors(
            v_gas_dm3, unit=r"\text{ dm}^3", decimals=3,
            custom_vals=[wrong_other, n_hcl * VM_STP, n_metal * 2.0 * VM_STP, v_gas_dm3 * 0.5],
        )
        eq = "$\\text{CaCO}_3 + 2\\text{HCl} \\to \\text{CaCl}_2 + \\text{H}_2\\text{O} + \\text{CO}_2$" if metal == "CaCO3" else f"$\\text{{{metal}}} + 2\\text{{HCl}} \\to \\text{{{metal}Cl}}_2 + \\text{{H}}_2$"
        q = (
            f"A student reacts ${m_g:.2f}\\text{{ g}}$ of pure ${metal_tex}$ with ${v_acid_cm3}\\text{{ cm}}^3$ of ${c_acid:.2f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$ $\\text{{HCl}}(\\text{{aq}})$ "
            f"according to {eq}. Calculate the maximum volume of gas collected at STP once the reaction stops."
        )
        exp = (
            f"$n({metal_tex}) = {n_metal:.4f}\\text{{ mol}}$ and $n(\\text{{HCl}}) = {n_hcl:.4f}\\text{{ mol}}$ (can produce ${n_hcl/2:.4f}\\text{{ mol}}$ gas). "
            f"Limiting moles of gas $= {n_lim:.4f}\\text{{ mol}}$, so $V = {n_lim:.4f} \\times 22.4 = {v_gas_dm3:.3f}\\text{{ dm}}^3$."
        )
        return add_q("hard", "Limiting Reagent in Rate Experiments", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    def b_hard_purity_from_gas(r: random.Random) -> bool:
        sample_m = round(r.uniform(3.5, 18.0), 2)
        purity = r.randint(52, 92)
        solid_tex, mm, gas_tex = r.choice([
            (r"\text{CaCO}_3", 100.0, r"\text{CO}_2"),
            (r"\text{Zn}", 65.0, r"\text{H}_2"),
            (r"\text{Mg}", 24.0, r"\text{H}_2"),
        ])
        pure_m = sample_m * (purity / 100.0)
        n_gas = pure_m / mm
        v_cm3 = round(n_gas * VM_STP * 1000.0, 1)
        pure_recalc = ((v_cm3 / 1000.0) / VM_STP) * mm
        pct_recalc = (pure_recalc / sample_m) * 100.0
        ans, wrongs = phys_numeric_distractors(
            pct_recalc, unit=r"\%", decimals=2,
            custom_vals=[100.0 - pct_recalc, pct_recalc * 0.5, min(99.5, pct_recalc * 1.25), pure_recalc],
        )
        q = (
            f"An impure sample of ${solid_tex}$ of total mass ${sample_m:.2f}\\text{{ g}}$ reacts completely with excess $\\text{{HCl}}(\\text{{aq}})$, "
            f"producing ${v_cm3:.1f}\\text{{ cm}}^3$ of ${gas_tex}(\\text{{g}})$ at STP. "
            f"Assuming impurities do not react, calculate the percentage purity of the sample."
        )
        exp = (
            f"$n({gas_tex}) = \\frac{{{v_cm3/1000.0:.4f}}}{{22.4}} = {pure_recalc/mm:.4f}\\text{{ mol}} = n({solid_tex})$. "
            f"$m_{{\\text{{pure}}}} = {pure_recalc:.3f}\\text{{ g}}$, so $\\%\\text{{ purity}} = \\frac{{{pure_recalc:.3f}}}{{{sample_m:.2f}}} \\times 100\\% = {pct_recalc:.2f}\\%$."
        )
        return add_q("hard", "Percentage Purity from Gas Volume", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_cat_reverse_ea(r: random.Random) -> bool:
        h_react = r.randint(40, 120)
        exo = r.random() < 0.5
        dh = -r.randint(25, min(70, h_react - 10)) if exo else r.randint(25, 75)
        h_prod = h_react + dh
        ea_fwd = r.randint(abs(dh) + 45, abs(dh) + 125)
        h_peak = h_react + ea_fwd
        cat_drop = r.randint(15, 38)
        ea_rev_cat = (h_peak - cat_drop) - h_prod
        diag = {"type": "energy_profile", "config": {"type_reaction": "exothermic" if exo else "endothermic", "catalyzed": True}}
        ans, wrongs = phys_numeric_distractors(
            ea_rev_cat, unit=r"\text{ kJ}\cdot\text{mol}^{-1}", decimals=1,
            custom_vals=[h_peak - h_prod, ea_fwd - cat_drop, float(ea_fwd), float(abs(dh))],
        )
        q = (
            f"For a reversible reaction, $E_{{\\text{{reactants}}}} = {h_react}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$, "
            f"$E_{{\\text{{products}}}} = {h_prod}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$, and the uncatalysed activated complex is at ${h_peak}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$. "
            f"If a catalyst lowers the activation energy by ${cat_drop}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$, calculate the catalysed activation energy of the REVERSE reaction."
        )
        exp = (
            f"Catalysed activated complex $= {h_peak} - {cat_drop} = {h_peak - cat_drop}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$. "
            f"$E_{{a,\\text{{rev,cat}}}} = {h_peak - cat_drop} - {h_prod} = {ea_rev_cat:.1f}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$."
        )
        return add_q("hard", "Catalysed Reverse Activation Energy", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    def b_hard_open_flask_hcl_rate(r: random.Random) -> bool:
        dm_co2 = round(r.uniform(0.44, 3.52), 2)
        dt = r.randint(30, 120)
        n_co2 = dm_co2 / 44.0
        n_hcl = 2.0 * n_co2
        rate_hcl = n_hcl / dt
        ans, wrongs = phys_numeric_distractors(
            rate_hcl, unit=r"\text{ mol}\cdot\text{s}^{-1}", decimals=5,
            custom_vals=[n_co2 / dt, dm_co2 / dt, (0.5 * n_co2) / dt, rate_hcl * 2.0],
        )
        q = (
            f"Excess $\\text{{CaCO}}_3$ reacts with $\\text{{HCl}}(\\text{{aq}})$ in an open beaker on a mass balance according to "
            f"$\\text{{CaCO}}_3(\\text{{s}}) + 2\\text{{HCl}}(\\text{{aq}}) \\to \\text{{CaCl}}_2(\\text{{aq}}) + \\text{{H}}_2\\text{{O}}(\\text{{l}}) + \\text{{CO}}_2(\\text{{g}})$. "
            f"Over ${dt}\\text{{ s}}$, the mass of the beaker contents decreases by ${dm_co2:.2f}\\text{{ g}}$. "
            f"Calculate the average rate of consumption of $\\text{{HCl}}$ in $\\text{{mol}}\\cdot\\text{{s}}^{{-1}}$."
        )
        exp = (
            f"Mass lost equals $\\text{{CO}}_2$ escaped: $n(\\text{{CO}}_2) = \\frac{{{dm_co2:.2f}}}{{44}} = {n_co2:.4f}\\text{{ mol}}$. "
            f"By 1:2 stoichiometry, $n(\\text{{HCl}}) = {n_hcl:.4f}\\text{{ mol}}$, so $\\text{{Rate}}(\\text{{HCl}}) = {rate_hcl:.5f}\\text{{ mol}}\\cdot\\text{{s}}^{{-1}}$."
        )
        return add_q("hard", "Molar Rate of Reactant Consumption", q, ans, wrongs, exp, "Higher-Order Reasoning")

    builders = {
        "easy": [b_easy_avg_rate, b_easy_energy_profile, b_easy_collision_factors, b_easy_stp_moles],
        "medium": [b_med_rev_cat_ea, b_med_stoich_rate, b_med_maxwell_analysis, b_med_interval_rate],
        "hard": [b_hard_limiting_gas, b_hard_purity_from_gas, b_hard_cat_reverse_ea, b_hard_open_flask_hcl_rate],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../paper2_reaction_rates.json"))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
