"""Grade 12 Physical Sciences (Paper 2) — Acids and Bases generator."""

from __future__ import annotations

import json
import math
import os
import random
import time

from _physci_common import (
    K_WATER,
    fmt_sci,
    get_target_counts,
    make_adder,
    phys_numeric_distractors,
    run_balanced_builders,
    sci_distractors,
)

TOPIC_LABEL = "Acids and Bases"


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 2")

    # ---------------- EASY ----------------
    def b_easy_strong_acid_ph(r: random.Random) -> bool:
        acid, prot = r.choice([(r"\text{HCl}", 1), (r"\text{HNO}_3", 1), (r"\text{H}_2\text{SO}_4", 2)])
        conc = round(r.uniform(0.002, 0.28), 4)
        h_conc = conc * prot
        ph = -math.log10(h_conc)
        wrong_no_prot = -math.log10(conc)
        ans, wrongs = phys_numeric_distractors(
            ph, unit="", decimals=2,
            custom_vals=[14.0 - ph, wrong_no_prot if prot == 2 else ph * 2.0, -math.log10(conc / 2.0), conc],
        )
        q = (
            f"Calculate the pH of a ${conc:.4f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$ aqueous solution of the strong acid ${acid}$ at $25^\\circ\\text{{C}}$ "
            f"(assume complete ionisation)."
        )
        exp = (
            f"{'Since H₂SO₄ is diprotic, $[\\text{H}_3\\text{O}^+] = 2(' + f'{conc:.4f}' + ') = ' + f'{h_conc:.4f}' + r'\text{ mol}\cdot\text{dm}^{-3}$. ' if prot == 2 else f'$[\\text{{H}}_3\\text{{O}}^+] = {h_conc:.4f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$. '}"
            f"$\\text{{pH}} = -\\log[{h_conc:.4f}] = {ph:.2f}$."
        )
        return add_q("easy", "pH of Strong Acids", q, ans, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_strong_base_ph(r: random.Random) -> bool:
        base, prot = r.choice([(r"\text{NaOH}", 1), (r"\text{KOH}", 1), (r"\text{Ba(OH)}_2", 2)])
        conc = round(r.uniform(0.002, 0.25), 4)
        oh_conc = conc * prot
        poh = -math.log10(oh_conc)
        ph = 14.0 - poh
        ans, wrongs = phys_numeric_distractors(
            ph, unit="", decimals=2,
            custom_vals=[poh, 14.0 + math.log10(conc), 14.0 - math.log10(oh_conc), 7.0 + poh],
        )
        q = (
            f"Calculate the pH of a ${conc:.4f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$ aqueous solution of the strong base ${base}$ at $25^\\circ\\text{{C}}$ "
            f"($K_w = 1.0 \\times 10^{{-14}}$)."
        )
        exp = (
            f"$[\\text{{OH}}^-] = {oh_conc:.4f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$, "
            f"$[\\text{{H}}_3\\text{{O}}^+] = \\frac{{10^{{-14}}}}{{{oh_conc:.4f}}}$, giving $\\text{{pH}} = 14 + \\log({oh_conc:.4f}) = {ph:.2f}$."
        )
        return add_q("easy", "pH of Strong Bases", q, ans, wrongs, exp, "Routine Procedures")

    def b_easy_h3o_from_ph(r: random.Random) -> bool:
        ph = round(r.uniform(1.15, 12.85), 2)
        ask_oh = r.random() < 0.45
        h3o = 10.0 ** (-ph)
        oh = K_WATER / h3o
        if ask_oh:
            ans, wrongs = sci_distractors(oh, unit=r"\text{ mol}\cdot\text{dm}^{-3}", decimals=2, custom_vals=[h3o, oh * 10.0, oh * 0.1])
            q = f"An aqueous solution has a pH of ${ph:.2f}$ at $25^\\circ\\text{{C}}$. Calculate the hydroxide ion concentration $[\\text{{OH}}^-]$."
            exp = f"$\\text{{pOH}} = 14 - {ph:.2f} = {14.0 - ph:.2f} \\implies [\\text{{OH}}^-] = 10^{{-{14.0 - ph:.2f}}} = {fmt_sci(oh, decimals=2, math_wrap=False)}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$."
        else:
            ans, wrongs = sci_distractors(h3o, unit=r"\text{ mol}\cdot\text{dm}^{-3}", decimals=2, custom_vals=[oh, h3o * 10.0, h3o * 0.1])
            q = f"Calculate the hydronium ion concentration $[\\text{{H}}_3\\text{{O}}^+]$ of a solution whose pH is ${ph:.2f}$."
            exp = f"$[\\text{{H}}_3\\text{{O}}^+] = 10^{{-\\text{{pH}}}} = 10^{{-{ph:.2f}}} = {fmt_sci(h3o, decimals=2, math_wrap=False)}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$."
        return add_q("easy", "Concentration from pH", q, ans, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_salt_indicator(r: random.Random) -> bool:
        combos = [
            ("hydrochloric acid (HCl)", "sodium hydroxide (NaOH)", "NaCl", "neutral (pH ≈ 7)", "Bromothymol blue"),
            ("nitric acid (HNO₃)", "potassium hydroxide (KOH)", "KNO₃", "neutral (pH ≈ 7)", "Bromothymol blue"),
            ("ethanoic acid (CH₃COOH)", "sodium hydroxide (NaOH)", "CH₃COONa", "basic (pH > 7)", "Phenolphthalein"),
            ("oxalic acid (H₂C₂O₄)", "potassium hydroxide (KOH)", "K₂C₂O₄", "basic (pH > 7)", "Phenolphthalein"),
            ("hydrochloric acid (HCl)", "ammonia solution (NH₃)", "NH₄Cl", "acidic (pH < 7)", "Methyl orange"),
            ("sulfuric acid (H₂SO₄)", "sodium carbonate (Na₂CO₃)", "Na₂SO₄ + CO₂", "acidic (pH < 7)", "Methyl orange"),
        ]
        acid, base, salt, nature, ind = r.choice(combos)
        diag = {"type": "titration_curve", "config": {"eq_ph": "7.0" if "neutral" in nature else ("8.6" if "basic" in nature else "5.2"), "show_eq_values": False}} if r.random() < 0.45 else None
        vol_a = round(r.uniform(15.0, 40.0), 1)
        conc_a = round(r.uniform(0.08, 0.35), 2)
        if r.random() < 0.5:
            q = f"In a titration using ${vol_a:.1f}\\text{{ cm}}^3$ of ${conc_a:.2f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$ {acid} with {base}, which indicator is most suitable to detect the equivalence point?"
            all_ind = ["Bromothymol blue", "Phenolphthalein", "Methyl orange", "Universal indicator", "Litmus paper", "Starch solution"]
            wrongs = [x for x in all_ind if x != ind]
            ans = ind
            exp = f"The salt formed makes the equivalence point {nature}, matching the pH range of {ind.lower()}."
        else:
            q = f"What is the acid-base nature of an aqueous solution of the salt {salt} (formed from {acid} and {base}) due to hydrolysis?"
            ans = nature.split(" ")[0].capitalize()
            wrongs = ["Acidic", "Basic", "Neutral", "Amphoteric", "Strongly corrosive"]
            wrongs = [x for x in wrongs if x != ans]
            # Need >= 5 wrongs
            wrongs.append("Both acidic and basic equally")
            exp = f"Salt hydrolysis shifts pH to {nature} depending on whether the parent acid and base are strong or weak."
        return add_q("easy", "Salt Hydrolysis and Indicators", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    # ---------------- MEDIUM ----------------
    def b_med_titration(r: random.Random) -> bool:
        rxns = [
            (r"\text{HCl}", r"\text{NaOH}", 1, 1),
            (r"\text{HNO}_3", r"\text{KOH}", 1, 1),
            (r"\text{H}_2\text{SO}_4", r"\text{NaOH}", 1, 2),
            (r"\text{HCl}", r"\text{Na}_2\text{CO}_3", 2, 1),
            (r"\text{(COOH)}_2", r"\text{NaOH}", 1, 2),
        ]
        acid, base, na, nb = r.choice(rxns)
        va = round(r.uniform(18.0, 35.0), 1)
        vb = round(r.uniform(15.0, 38.0), 1)
        cb = round(r.uniform(0.08, 0.35), 2)
        ca = (na / nb) * (cb * vb) / va
        wrong_1to1 = (cb * vb) / va
        wrong_flip = (nb / na) * (cb * vb) / va
        diag = {"type": "titration_curve", "config": {"eq_ph": "7.0", "eq_vol": vb, "show_eq_values": True}} if r.random() < 0.45 else None
        ans, wrongs = phys_numeric_distractors(
            ca, unit=r"\text{ mol}\cdot\text{dm}^{-3}", decimals=3,
            custom_vals=[wrong_1to1 if na != nb else ca * 2.0, wrong_flip if na != nb else ca * 0.5, (cb * va) / vb, cb],
        )
        q = (
            f"In a titration, ${va:.1f}\\text{{ cm}}^3$ of ${acid}(\\text{{aq}})$ completely neutralises ${vb:.1f}\\text{{ cm}}^3$ of a ${cb:.2f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$ "
            f"${base}(\\text{{aq}})$ standard solution (mole ratio acid : base = ${na} : {nb}$). Calculate the concentration of the acid."
        )
        exp = f"$\\frac{{c_a V_a}}{{c_b V_b}} = \\frac{{{na}}}{{{nb}}} \\implies c_a = \\frac{{{na}}}{{{nb}}} \\times \\frac{{({cb:.2f})({vb:.1f})}}{{{va:.1f}}} = {ca:.3f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$."
        return add_q("medium", "Titration Stoichiometry", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_standard_solution(r: random.Random) -> bool:
        salts = [
            ("oxalic acid dihydrate, H₂C₂O₄·2H₂O", 126.0),
            ("sodium carbonate, Na₂CO₃", 106.0),
            ("sodium hydroxide, NaOH", 40.0),
            ("potassium hydroxide, KOH", 56.0),
        ]
        name, mm = r.choice(salts)
        vol_cm3 = r.choice([100, 200, 250, 500, 1000])
        vol_dm3 = vol_cm3 / 1000.0
        conc = round(r.uniform(0.05, 0.45), 2)
        mass = conc * mm * vol_dm3
        diag = {"type": "stoichiometry_flask", "config": {"gas": "Standard Solution", "stp": False}} if r.random() < 0.35 else None
        ans, wrongs = phys_numeric_distractors(
            mass, unit=r"\text{ g}", decimals=2,
            custom_vals=[conc * mm * vol_cm3, (conc * mm) / vol_dm3, conc * vol_dm3, mass * 0.5],
        )
        q = (
            f"A learner wants to prepare ${vol_cm3}\\text{{ cm}}^3$ of a standard solution of {name} ($M = {mm:.1f}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$) "
            f"with a concentration of ${conc:.2f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$. Calculate the mass of solute required."
        )
        exp = f"$V = {vol_dm3:.3f}\\text{{ dm}}^3$, so $m = c M V = ({conc:.2f})({mm:.1f})({vol_dm3:.3f}) = {mass:.2f}\\text{{ g}}$."
        return add_q("medium", "Standard Solution Preparation", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_conjugate_ampholyte(r: random.Random) -> bool:
        pairs = [
            (r"\text{H}_2\text{CO}_3", r"\text{HCO}_3^-", r"\text{CO}_3^{2-}"),
            (r"\text{H}_2\text{SO}_4", r"\text{HSO}_4^-", r"\text{SO}_4^{2-}"),
            (r"\text{H}_3\text{PO}_4", r"\text{H}_2\text{PO}_4^-", r"\text{HPO}_4^{2-}"),
            (r"\text{H}_2\text{S}", r"\text{HS}^-", r"\text{S}^{2-}"),
        ]
        acid, ampho, base = r.choice(pairs)
        mode = r.choice(["conj_base_of_ampho", "conj_acid_of_ampho", "ampho_id"])
        if mode == "conj_base_of_ampho":
            q = f"According to the Lowry-Brønsted model, what is the conjugate BASE of ${ampho}$?"
            ans = f"${base}$"
            cands = [f"${acid}$", r"$\text{H}_3\text{O}^+$", r"$\text{OH}^-$", r"$\text{H}_2\text{O}$", r"$\text{NH}_4^+$", f"${ampho}$"]
            exp = f"A conjugate base is formed when a species donates one proton ($\\text{{H}}^+$): ${ampho} \\to {base} + \\text{{H}}^+$."
        elif mode == "conj_acid_of_ampho":
            q = f"What is the conjugate ACID of the ion ${ampho}$?"
            ans = f"${acid}$"
            cands = [f"${base}$", r"$\text{H}_3\text{O}^+$", r"$\text{OH}^-$", r"$\text{H}_2\text{O}$", r"$\text{NH}_3$", f"${ampho}$"]
            exp = f"A conjugate acid is formed when a species accepts one proton ($\\text{{H}}^+$): ${ampho} + \\text{{H}}^+ \\to {acid}$."
        else:
            q = f"Consider the species ${acid}$, ${ampho}$, ${base}$, and $\\text{{NH}}_4^+$. Which species can act as an ampholyte?"
            ans = f"${ampho}$"
            cands = [f"${acid}$", f"${base}$", r"$\text{NH}_4^+$", r"$\text{CO}_2$", r"$\text{Na}^+$", r"$\text{Cl}^-$"]
            exp = f"${ampho}$ can both donate a proton (forming ${base}$) and accept a proton (forming ${acid}$), making it an ampholyte."
        wrongs = [w for w in dict.fromkeys(cands) if w != ans][:6]
        return add_q("medium", "Conjugate Pairs and Ampholytes", q, ans, wrongs, exp, "Knowledge / Comprehension")

    def b_med_ka_weak_acid(r: random.Random) -> bool:
        weak_acids = [
            ("ethanoic acid (CH₃COOH)", 1.8e-5),
            ("hydrofluoric acid (HF)", 6.8e-4),
            ("methanoic acid (HCOOH)", 1.8e-4),
            ("hydrocyanic acid (HCN)", 4.9e-10),
        ]
        name, ka = r.choice(weak_acids)
        conc = round(r.uniform(0.05, 0.40), 2)
        h3o = math.sqrt(ka * conc)
        ph = -math.log10(h3o)
        ans, wrongs = phys_numeric_distractors(
            ph, unit="", decimals=2,
            custom_vals=[-math.log10(conc), -math.log10(ka), 14.0 - ph, ph * 0.5],
        )
        q = (
            f"A ${conc:.2f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$ solution of weak monoprotic {name} has $K_a = {fmt_sci(ka, decimals=2, math_wrap=False)}$ at $25^\\circ\\text{{C}}$. "
            f"Using $[\\text{{H}}_3\\text{{O}}^+] \\approx \\sqrt{{K_a c}}$, calculate the pH of the solution."
        )
        exp = f"$[\\text{{H}}_3\\text{{O}}^+] \\approx \\sqrt{{({fmt_sci(ka, decimals=2, math_wrap=False)})({conc:.2f})}} = {fmt_sci(h3o, decimals=3, math_wrap=False)}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}} \\implies \\text{{pH}} = {ph:.2f}$."
        return add_q("medium", "Weak Acid Ka and pH", q, ans, wrongs, exp, "Routine Procedures")

    # ---------------- HARD ----------------
    def b_hard_excess_ph(r: random.Random) -> bool:
        va = r.randint(20, 60)
        vb = r.randint(20, 60)
        ca = round(r.uniform(0.10, 0.45), 2)
        cb = round(r.uniform(0.10, 0.45), 2)
        diprotic = r.random() < 0.35
        n_h = (2.0 if diprotic else 1.0) * ca * (va / 1000.0)
        n_oh = cb * (vb / 1000.0)
        diff = abs(n_h - n_oh)
        if diff < 0.0008:
            return False
        v_tot_dm3 = (va + vb) / 1000.0
        diag = {"type": "titration_curve", "config": {"eq_ph": "7.0", "eq_vol": vb, "show_eq_values": False}} if r.random() < 0.4 else None
        if n_h > n_oh:
            c_exc = diff / v_tot_dm3
            ph = -math.log10(c_exc)
            wrong_no_vol = -math.log10(diff / (va / 1000.0))
            wrong_opp = 14.0 + math.log10(c_exc)
            exp_txt = f"$n(\\text{{H}}^+) = {n_h:.4f}$, $n(\\text{{OH}}^-) = {n_oh:.4f}$. Excess $\\text{{H}}^+ = {diff:.4f}\\text{{ mol}}$ in $V_{{\\text{{tot}}}} = {v_tot_dm3:.3f}\\text{{ dm}}^3 \\implies c = {c_exc:.4f}$, $\\text{{pH}} = {ph:.2f}$."
        else:
            c_exc = diff / v_tot_dm3
            ph = 14.0 + math.log10(c_exc)
            wrong_no_vol = 14.0 + math.log10(diff / (vb / 1000.0))
            wrong_opp = -math.log10(c_exc)
            exp_txt = f"$n(\\text{{OH}}^-) = {n_oh:.4f}$ exceeds $n(\\text{{H}}^+) = {n_h:.4f}$ by ${diff:.4f}\\text{{ mol}}$ in ${v_tot_dm3:.3f}\\text{{ dm}}^3 \\implies \\text{{pOH}} = {-math.log10(c_exc):.2f}$, $\\text{{pH}} = {ph:.2f}$."
        valid_customs = [
            v for v in [
                wrong_no_vol,
                wrong_opp,
                7.0,
                ph - 1.0 if ph > 1.5 else ph + 1.0,
                ph + 0.5 if ph < 13.0 else ph - 0.5,
                ph - 0.5 if ph > 1.0 else ph + 1.5,
            ]
            if 0.05 < v < 13.95
        ]
        ans, wrongs = phys_numeric_distractors(
            ph, unit="", decimals=2,
            custom_vals=valid_customs,
            max_val=13.99,
        )
        acid_sym = r"\text{H}_2\text{SO}_4" if diprotic else r"\text{HCl}"
        q = (
            f"A learner mixes ${va}\\text{{ cm}}^3$ of ${ca:.2f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$ ${acid_sym}(\\text{{aq}})$ "
            f"with ${vb}\\text{{ cm}}^3$ of ${cb:.2f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$ $\\text{{NaOH}}(\\text{{aq}})$. "
            f"Calculate the final pH of the resulting mixture at $25^\\circ\\text{{C}}$."
        )
        return add_q("hard", "Excess Acid or Base Final pH", q, ans, wrongs, exp_txt, "Higher-Order Reasoning", diag)

    def b_hard_back_titration(r: random.Random) -> bool:
        m_sample = round(r.uniform(1.5, 4.8), 2)
        purity = r.randint(55, 88)
        m_pure = m_sample * (purity / 100.0)
        n_caco3 = m_pure / 100.0
        n_hcl_reacted = 2.0 * n_caco3
        v_hcl_cm3 = 100
        # Ensure excess HCl
        min_c_hcl = (n_hcl_reacted + 0.015) / 0.100
        c_hcl = round(r.uniform(min_c_hcl, min_c_hcl + 0.45), 2)
        n_hcl_tot = c_hcl * 0.100
        n_naoh = n_hcl_tot - n_hcl_reacted
        c_naoh = 0.50
        v_naoh_cm3 = round((n_naoh / c_naoh) * 1000.0, 1)
        # Recompute from displayed v_naoh_cm3
        n_hcl_left = c_naoh * (v_naoh_cm3 / 1000.0)
        n_hcl_used = n_hcl_tot - n_hcl_left
        if n_hcl_used <= 0.002:
            return False
        m_pure_calc = (n_hcl_used / 2.0) * 100.0
        pct_calc = (m_pure_calc / m_sample) * 100.0
        if pct_calc >= 99.0 or pct_calc <= 15.0:
            return False
        ans, wrongs = phys_numeric_distractors(
            pct_calc, unit=r"\%", decimals=2,
            custom_vals=[100.0 - pct_calc, min(98.0, pct_calc * 2.0), pct_calc * 0.5, (n_hcl_used * 100.0 / m_sample) * 50.0],
        )
        q = (
            f"An impure limestone sample ($\\%\\text{{ CaCO}}_3$ unknown) of mass ${m_sample:.2f}\\text{{ g}}$ is added to $100\\text{{ cm}}^3$ of ${c_hcl:.2f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$ $\\text{{HCl}}(\\text{{aq}})$ (in excess). "
            f"The excess $\\text{{HCl}}$ remaining after all carbonate has reacted requires ${v_naoh_cm3:.1f}\\text{{ cm}}^3$ of $0.50\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$ $\\text{{NaOH}}(\\text{{aq}})$ for complete neutralisation. "
            f"Calculate the percentage purity of $\\text{{CaCO}}_3$ ($M = 100\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$) in the sample."
        )
        exp = (
            f"Initial $n(\\text{{HCl}}) = {n_hcl_tot:.4f}$; excess $n(\\text{{HCl}}) = n(\\text{{NaOH}}) = {n_hcl_left:.4f}\\text{{ mol}}$. "
            f"Reacted $n(\\text{{HCl}}) = {n_hcl_used:.4f}\\text{{ mol}} \\implies n(\\text{{CaCO}}_3) = {n_hcl_used/2:.4f}\\text{{ mol}}$, "
            f"$m_{{\\text{{pure}}}} = {m_pure_calc:.3f}\\text{{ g}}$, purity $= {pct_calc:.2f}\\%$."
        )
        return add_q("hard", "Back-Titration Percentage Purity", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_dilution_ph(r: random.Random) -> bool:
        is_acid = r.random() < 0.55
        v1 = r.randint(15, 80)
        v_water = r.randint(80, 420)
        ph1 = round(r.uniform(1.1, 2.8) if is_acid else r.uniform(11.2, 13.1), 2)
        if is_acid:
            c1 = 10.0 ** (-ph1)
            c2 = c1 * v1 / (v1 + v_water)
            ph2 = -math.log10(c2)
            wrong_no_add = -math.log10(c1 * v1 / v_water)
        else:
            poh1 = 14.0 - ph1
            oh1 = 10.0 ** (-poh1)
            oh2 = oh1 * v1 / (v1 + v_water)
            ph2 = 14.0 + math.log10(oh2)
            wrong_no_add = 14.0 + math.log10(oh1 * v1 / v_water)
        ans, wrongs = phys_numeric_distractors(
            ph2, unit="", decimals=2,
            custom_vals=[wrong_no_add, ph1, 14.0 - ph2, ph1 * ((v1 + v_water) / v1)],
        )
        sol_name = r"\text{HCl}(\text{aq})" if is_acid else r"\text{NaOH}(\text{aq})"
        q = (
            f"${v_water}\\text{{ cm}}^3$ of distilled water is added to ${v1}\\text{{ cm}}^3$ of ${sol_name}$ initially at $\\text{{pH}} = {ph1:.2f}$. "
            f"Calculate the new pH after thorough mixing."
        )
        exp = f"Total volume becomes $V_2 = {v1 + v_water}\\text{{ cm}}^3$. Using $c_1 V_1 = c_2 V_2$ scales the ion concentration by $\\frac{{{v1}}}{{{v1+v_water}}}$, giving $\\text{{pH}}_2 = {ph2:.2f}$."
        return add_q("hard", "Dilution pH Calculations", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_unreacted_mass_ph(r: random.Random) -> bool:
        c_hcl = round(r.uniform(0.30, 0.90), 2)
        v_hcl_cm3 = r.randint(50, 140)
        n_hcl_i = c_hcl * (v_hcl_cm3 / 1000.0)
        m_mg = round(r.uniform(0.05, 0.25), 3)
        n_mg = m_mg / 24.0
        n_hcl_rem = n_hcl_i - 2.0 * n_mg
        if n_hcl_rem <= 0.002:
            return False
        c_rem = n_hcl_rem / (v_hcl_cm3 / 1000.0)
        ph = -math.log10(c_rem)
        ans, wrongs = phys_numeric_distractors(
            ph, unit="", decimals=2,
            custom_vals=[-math.log10(c_hcl), -math.log10((n_hcl_i - n_mg) / (v_hcl_cm3 / 1000.0)), 14.0 - ph, ph * 0.5],
        )
        q = (
            f"${m_mg:.3f}\\text{{ g}}$ of magnesium ribbon ($M = 24\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$) dissolves completely in ${v_hcl_cm3}\\text{{ cm}}^3$ of "
            f"${c_hcl:.2f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$ $\\text{{HCl}}(\\text{{aq}})$ ($\\text{{Mg}} + 2\\text{{HCl}} \\to \\text{{MgCl}}_2 + \\text{{H}}_2$). "
            f"Assuming constant solution volume, calculate the final pH of the solution."
        )
        exp = (
            f"$n(\\text{{Mg}}) = {n_mg:.5f}\\text{{ mol}}$ consumes $2n = {2*n_mg:.5f}\\text{{ mol HCl}}$. "
            f"Remaining $n(\\text{{HCl}}) = {n_hcl_rem:.5f}\\text{{ mol}}$ gives $[\\text{{H}}_3\\text{{O}}^+] = {c_rem:.4f}$, $\\text{{pH}} = {ph:.2f}$."
        )
        return add_q("hard", "Final pH After Metal-Acid Reaction", q, ans, wrongs, exp, "Higher-Order Reasoning")

    builders = {
        "easy": [b_easy_strong_acid_ph, b_easy_strong_acid_ph, b_easy_strong_base_ph, b_easy_strong_base_ph, b_easy_h3o_from_ph, b_easy_h3o_from_ph, b_easy_salt_indicator],
        "medium": [b_med_titration, b_med_titration, b_med_standard_solution, b_med_standard_solution, b_med_ka_weak_acid, b_med_ka_weak_acid, b_med_conjugate_ampholyte],
        "hard": [b_hard_excess_ph, b_hard_back_titration, b_hard_dilution_ph, b_hard_unreacted_mass_ph],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../paper2_acids_bases.json"))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
