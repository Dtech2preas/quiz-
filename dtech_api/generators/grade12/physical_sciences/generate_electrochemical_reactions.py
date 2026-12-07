"""Grade 12 Physical Sciences (Paper 2) — Electrochemical Reactions generator."""

from __future__ import annotations

import json
import math
import os
import random
import time

from _physci_common import (
    DBE_SRP_TABLE,
    FARADAY,
    VM_STP,
    get_target_counts,
    make_adder,
    phys_numeric_distractors,
    run_balanced_builders,
)

TOPIC_LABEL = "Electrochemical Reactions"

_DIAT_TEX = {
    "H2": r"\text{H}_2",
    "I2": r"\text{I}_2",
    "Br2": r"\text{Br}_2",
    "Cl2": r"\text{Cl}_2",
    "O2": r"\text{O}_2",
}
_DIAT_UNI = {
    "H2": "H₂",
    "I2": "I₂",
    "Br2": "Br₂",
    "Cl2": "Cl₂",
    "O2": "O₂",
}


def _sym_tex(sym: str) -> str:
    return _DIAT_TEX.get(sym, f"\\text{{{sym}}}")


def _sym_uni(sym: str) -> str:
    return _DIAT_UNI.get(sym, sym)

SOLID_METALS = [
    ("Mg", "Mg²⁺ (aq)", r"\text{Mg}^{2+}", 2, -2.36, 24.0),
    ("Al", "Al³⁺ (aq)", r"\text{Al}^{3+}", 3, -1.66, 27.0),
    ("Zn", "Zn²⁺ (aq)", r"\text{Zn}^{2+}", 2, -0.76, 65.0),
    ("Fe", "Fe²⁺ (aq)", r"\text{Fe}^{2+}", 2, -0.44, 56.0),
    ("Ni", "Ni²⁺ (aq)", r"\text{Ni}^{2+}", 2, -0.27, 59.0),
    ("Sn", "Sn²⁺ (aq)", r"\text{Sn}^{2+}", 2, -0.14, 119.0),
    ("Pb", "Pb²⁺ (aq)", r"\text{Pb}^{2+}", 2, -0.13, 207.0),
    ("Cu", "Cu²⁺ (aq)", r"\text{Cu}^{2+}", 2, 0.34, 63.5),
    ("Ag", "Ag⁺ (aq)", r"\text{Ag}^+", 1, 0.80, 108.0),
]

CONDITIONS = [
    "at standard temperature ($25^\\circ\\text{C}$) and $1.0\\text{ mol}\\cdot\\text{dm}^{-3}$ electrolyte concentration",
    "under standard thermodynamic conditions ($298\\text{ K}$, $1.0\\text{ mol}\\cdot\\text{dm}^{-3}$)",
    "using a high-resistance digital voltmeter at $25^\\circ\\text{C}$",
    "at standard state ($298\\text{ K}$, $1.0\\text{ mol}\\cdot\\text{dm}^{-3}$)",
    "initially at $298\\text{ K}$ with $1.0\\text{ mol}\\cdot\\text{dm}^{-3}$ solutions",
]


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 2")

    # ---------------- EASY ----------------
    def b_easy_emf_any_pair(r: random.Random) -> bool:
        m1, m2 = sorted(r.sample(DBE_SRP_TABLE, 2), key=lambda x: x[3])
        an_sym, an_ion_tex, _, e_an = m1
        ca_sym, ca_ion_tex, _, e_ca = m2
        emf = e_ca - e_an
        wrong_add = abs(e_ca + e_an)
        wrong_rev = e_an - e_ca
        diag = None
        if an_sym not in ("H2", "I2", "Br2", "Cl2") and ca_sym not in ("H2", "I2", "Br2", "Cl2") and r.random() < 0.45:
            diag = {
                "type": "galvanic_cell",
                "config": {
                    "anode": an_sym,
                    "cathode": ca_sym,
                    "anode_ion": f"{an_sym} ions (aq)",
                    "cathode_ion": f"{ca_sym} ions (aq)",
                    "voltage": f"{emf:.2f}",
                    "show_voltage": False,
                    "hide_roles": True,
                },
            }
        ans, wrongs = phys_numeric_distractors(
            emf, unit=r"\text{ V}", decimals=2,
            custom_vals=[wrong_add if abs(wrong_add - emf) > 0.02 else emf + 0.45, wrong_rev, abs(e_ca), abs(e_an)],
        )
        an_tex, ca_tex = _sym_tex(an_sym), _sym_tex(ca_sym)
        cond = r.choice(CONDITIONS)
        q = (
            f"A galvanic cell is assembled from the ${an_ion_tex}/{an_tex}$ half-cell ($E^\\theta = {e_an:+.2f}\\text{{ V}}$) "
            f"and the ${ca_ion_tex}/{ca_tex}$ half-cell ($E^\\theta = {e_ca:+.2f}\\text{{ V}}$) {cond}. "
            f"Calculate the initial EMF ($E^\\theta_{{\\text{{cell}}}}$) of this cell."
        )
        exp = f"Cathode is ${ca_tex}$ (${e_ca:+.2f}\\text{{ V}}$), anode is ${an_tex}$ (${e_an:+.2f}\\text{{ V}}$). $E^\\theta_{{\\text{{cell}}}} = {e_ca:.2f} - ({e_an:.2f}) = {emf:.2f}\\text{{ V}}$."
        return add_q("easy", "Standard Galvanic Cell EMF", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_easy_faraday_charge_moles(r: random.Random) -> bool:
        curr = round(r.uniform(0.6, 14.5), 2)
        t_sec = r.randint(25, 650)
        q_c = curr * t_sec
        if r.random() < 0.5:
            ans, wrongs = phys_numeric_distractors(
                q_c, unit=r"\text{ C}", decimals=1,
                custom_vals=[curr / t_sec, t_sec / curr, q_c * 60.0, q_c * 0.5],
            )
            q = f"A steady current of ${curr:.2f}\\text{{ A}}$ passes through an electrolytic cell for ${t_sec}\\text{{ s}}$. Calculate the total electrical charge $Q$ transferred."
            exp = f"$Q = It = ({curr:.2f})({t_sec}) = {q_c:.1f}\\text{{ C}}$."
        else:
            n_e = q_c / FARADAY
            ans, wrongs = phys_numeric_distractors(
                n_e, unit=r"\text{ mol}", decimals=4,
                custom_vals=[q_c, FARADAY / q_c, n_e * 2.0, n_e * 0.5],
            )
            q = f"An electrolytic cell passes a constant current of ${curr:.2f}\\text{{ A}}$ for ${t_sec}\\text{{ s}}$. Calculate the number of moles of electrons transferred ($F = 96\\,500\\text{{ C}}\\cdot\\text{{mol}}^{{-1}}$)."
            exp = f"$Q = It = {q_c:.1f}\\text{{ C}}$, so $n(e^-) = \\frac{{Q}}{{F}} = \\frac{{{q_c:.1f}}}{{96500}} = {n_e:.4f}\\text{{ mol}}$."
        return add_q("easy", "Electrical Charge and Electron Moles", q, ans, wrongs, exp, "Routine Procedures")

    def b_easy_anode_cathode_eflow(r: random.Random) -> bool:
        m1, m2 = sorted(r.sample(SOLID_METALS, 2), key=lambda x: x[4])
        an_sym, an_ion_lbl, an_ion_tex, _, e_an, _ = m1
        ca_sym, ca_ion_lbl, ca_ion_tex, _, e_ca, _ = m2
        cond = r.choice(CONDITIONS)
        diag = {
            "type": "galvanic_cell",
            "config": {
                "anode": an_sym,
                "cathode": ca_sym,
                "anode_ion": an_ion_lbl,
                "cathode_ion": ca_ion_lbl,
                "show_voltage": False,
                "hide_roles": True,
            },
        }
        variant = r.choice(["anode", "eflow", "salt_bridge"])
        if variant == "anode":
            q = (
                f"A galvanic cell connects Half-Cell A (${an_sym}/{an_ion_tex}$, $E^\\theta = {e_an:+.2f}\\text{{ V}}$) "
                f"and Half-Cell B (${ca_sym}/{ca_ion_tex}$, $E^\\theta = {e_ca:+.2f}\\text{{ V}}$) {cond}. "
                f"Which electrode acts as the ANODE and undergoes oxidation?"
            )
            ans = f"{an_sym}, because it has the lower standard reduction potential"
            wrongs = [
                f"{ca_sym}, because it has the higher standard reduction potential",
                f"{ca_sym}, because it absorbs anions from the salt bridge",
                f"{an_sym}, because cations deposit onto its surface",
                f"Neither electrode oxidises when the voltmeter reads positive",
                f"Both {an_sym} and {ca_sym} oxidise equally",
            ]
            exp = f"The species with the more negative reduction potential (${an_sym}$, ${e_an:+.2f}\\text{{ V}}$) is the stronger reducing agent and oxidises at the anode."
        elif variant == "eflow":
            an_tex, ca_tex = _sym_tex(an_sym), _sym_tex(ca_sym)
            q = (
                f"In a cell combining ${an_tex}/{an_ion_tex}$ ($E^\\theta = {e_an:+.2f}\\text{{ V}}$) and ${ca_tex}/{ca_ion_tex}$ ($E^\\theta = {e_ca:+.2f}\\text{{ V}}$) {cond}, "
                f"in which direction do electrons flow through the external circuit?"
            )
            ans = f"From the {an_sym} anode to the {ca_sym} cathode"
            wrongs = [
                f"From the {ca_sym} electrode to the {an_sym} electrode",
                f"Through the salt bridge from {an_sym} to {ca_sym}",
                f"Through the aqueous electrolyte from {ca_sym} to {an_sym}",
                f"Alternating back and forth in the connecting wire",
                f"No electron flow occurs when $E^\\theta_{{\\text{{cell}}}} > 0$",
            ]
            exp = f"Oxidation at the ${an_tex}$ anode releases electrons that travel via the external wire to the ${ca_tex}$ cathode."
        else:
            q = (
                f"In a working ${an_sym}/{ca_sym}$ galvanic cell using a $\\text{{KNO}}_3$ salt bridge {cond}, "
                f"towards which compartments do $\\text{{K}}^+$ and $\\text{{NO}}_3^-$ ions migrate?"
            )
            ans = f"K⁺ ions migrate towards the {ca_sym} cathode; NO₃⁻ ions migrate towards the {an_sym} anode"
            wrongs = [
                f"K⁺ ions migrate towards the {an_sym} anode; NO₃⁻ ions migrate towards the {ca_sym} cathode",
                f"Both K⁺ and NO₃⁻ migrate into the {ca_sym} half-cell",
                f"Both K⁺ and NO₃⁻ migrate into the {an_sym} half-cell",
                f"Electrons migrate through the KNO₃ salt bridge instead of ions",
                f"Ions stop migrating as soon as the switch is closed",
            ]
            exp = f"Cations ($\\text{{K}}^+$) migrate towards the ${ca_sym}$ cathode and anions ($\\text{{NO}}_3^-$) towards the ${an_sym}$ anode to maintain electrical neutrality."
        return add_q("easy", "Galvanic Cell Operation", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_easy_cell_notation(r: random.Random) -> bool:
        m1, m2 = sorted(r.sample(SOLID_METALS, 2), key=lambda x: x[4])
        an_sym, _, an_ion_tex, _, e_an, _ = m1
        ca_sym, _, ca_ion_tex, _, e_ca, _ = m2
        cond = r.choice(CONDITIONS)
        corr = f"${an_sym}(\\text{{s}}) \\mid {an_ion_tex}(\\text{{aq}}) \\parallel {ca_ion_tex}(\\text{{aq}}) \\mid {ca_sym}(\\text{{s}})$"
        wrongs = [
            f"${ca_sym}(\\text{{s}}) \\mid {ca_ion_tex}(\\text{{aq}}) \\parallel {an_ion_tex}(\\text{{aq}}) \\mid {an_sym}(\\text{{s}})$",
            f"${an_ion_tex}(\\text{{aq}}) \\mid {an_sym}(\\text{{s}}) \\parallel {ca_sym}(\\text{{s}}) \\mid {ca_ion_tex}(\\text{{aq}})$",
            f"${an_sym}(\\text{{s}}) \\parallel {an_ion_tex}(\\text{{aq}}) \\mid {ca_ion_tex}(\\text{{aq}}) \\parallel {ca_sym}(\\text{{s}})$",
            f"${ca_sym}(\\text{{s}}) \\mid {an_ion_tex}(\\text{{aq}}) \\parallel {ca_ion_tex}(\\text{{aq}}) \\mid {an_sym}(\\text{{s}})$",
            f"${an_sym}(\\text{{s}}) + {ca_ion_tex}(\\text{{aq}}) \\mid {ca_sym}(\\text{{s}})$",
        ]
        q = (
            f"Write the standard cell notation for a galvanic cell built from ${an_sym}/{an_ion_tex}$ ($E^\\theta = {e_an:+.2f}\\text{{ V}}$) "
            f"and ${ca_sym}/{ca_ion_tex}$ ($E^\\theta = {e_ca:+.2f}\\text{{ V}}$) {cond}."
        )
        exp = f"Anode oxidation goes on the left and cathode reduction on the right, separated by $\\parallel$: {corr}."
        return add_q("easy", "Cell Notation", q, corr, wrongs, exp, "Knowledge / Comprehension")

    # ---------------- MEDIUM ----------------
    def b_med_unknown_e0(r: random.Random) -> bool:
        ref = r.choice(DBE_SRP_TABLE)
        unk = r.choice([x for x in DBE_SRP_TABLE if abs(x[3] - ref[3]) >= 0.15])
        if unk[3] < ref[3]:
            an, ca = unk, ref
            an_is_x = True
        else:
            an, ca = ref, unk
            an_is_x = False
        emf = round(ca[3] - an[3], 2)
        e_x = round(ca[3] - emf, 2) if an_is_x else round(an[3] + emf, 2)
        diag = {
            "type": "galvanic_cell",
            "config": {
                "anode": "X" if an_is_x else an[0],
                "cathode": ca[0] if an_is_x else "X",
                "anode_ion": "X ions" if an_is_x else f"{an[0]} ions",
                "cathode_ion": f"{ca[0]} ions" if an_is_x else "X ions",
                "voltage": f"{emf:.2f}",
                "show_voltage": True,
                "hide_roles": True,
            },
        } if (an[0] in ("Mg","Al","Zn","Fe","Ni","Sn","Pb","Cu","Ag") and ca[0] in ("Mg","Al","Zn","Fe","Ni","Sn","Pb","Cu","Ag") and r.random() < 0.4) else None
        ans, wrongs = phys_numeric_distractors(
            e_x, unit=r"\text{ V}", decimals=2, allow_negative=True,
            custom_vals=[-e_x, ref[3] + emf if an_is_x else ref[3] - emf, emf, e_x * 2.0],
        )
        cond = r.choice(CONDITIONS)
        q = (
            f"A standard galvanic cell {cond} connects an unknown half-cell X (serving as the {'anode' if an_is_x else 'cathode'}) "
            f"to a ${ref[1]}/{_sym_tex(ref[0])}$ half-cell ($E^\\theta = {ref[3]:+.2f}\\text{{ V}}$). "
            f"If the voltmeter initially reads ${emf:.2f}\\text{{ V}}$, calculate $E^\\theta$ of half-cell X."
        )
        exp = f"$E^\\theta_{{\\text{{cell}}}} = E^\\theta_{{\\text{{cathode}}}} - E^\\theta_{{\\text{{anode}}}}$ gives $E^\\theta(\\text{{X}}) = {e_x:+.2f}\\text{{ V}}$."
        return add_q("medium", "Unknown Standard Reduction Potential", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_spontaneity_srp(r: random.Random) -> bool:
        m_low, m_high = sorted(r.sample(DBE_SRP_TABLE, 2), key=lambda x: x[3])
        sp1, ion1, _, e1 = m_low
        sp2, ion2, _, e2 = m_high
        sp1_t, sp2_t = _sym_tex(sp1), _sym_tex(sp2)
        sp1_u, sp2_u = _sym_uni(sp1), _sym_uni(sp2)
        cond = r.choice(CONDITIONS)
        test_spontaneous = r.random() < 0.55
        if test_spontaneous:
            emf = e2 - e1
            q = (
                f"Consider $E^\\theta({ion1}/{sp1_t}) = {e1:+.2f}\\text{{ V}}$ and $E^\\theta({ion2}/{sp2_t}) = {e2:+.2f}\\text{{ V}}$ {cond}. "
                f"Predict whether ${sp1_t}$ will react spontaneously with ${ion2}(\\text{{aq}})$ and calculate $E^\\theta_{{\\text{{cell}}}}$."
            )
            ans = f"Yes, spontaneous ($E^\\theta_{{cell}} = +{emf:.2f}\\text{{ V}}$)"
            wrongs = [
                f"No, non-spontaneous ($E^\\theta_{{cell}} = -{emf:.2f}\\text{{ V}}$)",
                f"Yes, spontaneous ($E^\\theta_{{cell}} = {e1 + e2:+.2f}\\text{{ V}}$)",
                f"No, non-spontaneous ($E^\\theta_{{cell}} = +{emf:.2f}\\text{{ V}}$)",
                "Yes, only if external DC power is applied",
                f"Cannot react because {sp1_u} is a weaker reducing agent than {sp2_u}",
            ]
            exp = f"$E^\\theta_{{\\text{{cell}}}} = {e2:+.2f} - ({e1:+.2f}) = +{emf:.2f}\\text{{ V}} > 0$ (spontaneous)."
        else:
            emf = e1 - e2
            q = (
                f"Using $E^\\theta({ion1}/{sp1_t}) = {e1:+.2f}\\text{{ V}}$ and $E^\\theta({ion2}/{sp2_t}) = {e2:+.2f}\\text{{ V}}$ {cond}, "
                f"will placing ${sp2_t}$ in a solution of ${ion1}(\\text{{aq}})$ result in a spontaneous reaction?"
            )
            ans = f"No, non-spontaneous ($E^\\theta_{{cell}} = {emf:+.2f}\\text{{ V}}$)"
            wrongs = [
                f"Yes, spontaneous ($E^\\theta_{{cell}} = +{abs(emf):.2f}\\text{{ V}}$)",
                f"No, non-spontaneous ($E^\\theta_{{cell}} = +{abs(emf):.2f}\\text{{ V}}$)",
                f"Yes, because {sp2_u} is a stronger reducing agent than {sp1_u}",
                f"Yes, because $E^\\theta_{{cell}} = {e1 + e2:+.2f}\\text{{ V}}$",
                "It reaches equilibrium immediately at $+1.00\\text{ V}$",
            ]
            exp = f"$E^\\theta_{{\\text{{cell}}}} = {e1:+.2f} - ({e2:+.2f}) = {emf:+.2f}\\text{{ V}} < 0$ (non-spontaneous)."
        wrongs = [w for w in dict.fromkeys(wrongs) if w != ans][:6]
        return add_q("medium", "Spontaneity and Table 4B", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_electrolytic_apps(r: random.Random) -> bool:
        curr_ctx = round(r.uniform(2.0, 8.0), 1)
        apps = [
            (
                f"refining impure copper at ${curr_ctx:.1f}\\text{{ A}}$ using $\\text{{CuSO}}_4(\\text{{aq}})$ electrolyte",
                "Why do precious metals such as silver, gold, and platinum settle as anode sludge rather than plating onto the pure copper cathode?",
                "They are weaker reducing agents than copper and are not oxidised at the applied potential.",
                [
                    "They are stronger reducing agents than copper and evaporate as gases.",
                    "They are reduced at the anode and dissolve preferentially into solution.",
                    "They react with sulfate ions to form insoluble copper sulfate crystals.",
                    "Their atomic masses are smaller than copper atoms.",
                    "They gain electrons from the DC battery at the positive anode.",
                ],
                "Impure Cu", "Pure Cu", "CuSO₄ (aq)", "Cu²⁺ migration",
                "Ag, Au, and Pt have higher reduction potentials (weaker reducing agents) than Cu, so they remain unoxidised and drop as sludge.",
            ),
            (
                f"electroplating a steel spoon with silver at ${curr_ctx:.1f}\\text{{ A}}$ using $\\text{{AgNO}}_3(\\text{{aq}})$",
                "Which electrode must the steel spoon be connected to, and which half-reaction occurs on its surface?",
                "Connected to the negative cathode; Ag⁺(aq) + e⁻ → Ag(s)",
                [
                    "Connected to the positive anode; Ag(s) → Ag⁺(aq) + e⁻",
                    "Connected to the positive anode; Fe(s) → Fe²⁺(aq) + 2e⁻",
                    "Connected to the negative cathode; 2H₂O + 2e⁻ → H₂ + 2OH⁻",
                    "Connected to the salt bridge; Ag⁺ + NO₃⁻ → AgNO₃",
                    "Connected to the negative cathode; Fe²⁺(aq) + 2e⁻ → Fe(s)",
                ],
                "Pure Ag", "Steel spoon", "AgNO₃ (aq)", "Ag⁺ migration",
                "The object to be plated must be the negative cathode so Ag⁺ ions reduce onto it.",
            ),
            (
                f"electrolysis of concentrated $\\text{{CuCl}}_2(\\text{{aq}})$ with inert carbon electrodes at ${curr_ctx:.1f}\\text{{ A}}$",
                "What products are observed at the positive anode and negative cathode respectively?",
                "Chlorine gas bubbles at the anode; reddish-brown copper metal deposits at the cathode",
                [
                    "Copper metal deposits at the anode; chlorine gas bubbles at the cathode",
                    "Hydrogen gas evolves at the cathode; oxygen gas evolves at the anode",
                    "Solid carbon dissolves at the anode; hydrogen forms at the cathode",
                    "Chlorine gas forms at the cathode; copper ions oxidise at the anode",
                    "No reaction occurs when using inert carbon electrodes",
                ],
                "Carbon (+)", "Carbon (-)", "CuCl₂ (aq)", "Cu²⁺ → cathode",
                "At the cathode Cu²⁺ reduces to Cu(s); at the anode Cl⁻ oxidises to Cl₂(g).",
            ),
            (
                "electrolytic extraction of aluminium from molten Al₂O₃ dissolved in cryolite (Hall-Héroult process)",
                "Why is molten bauxite (Al₂O₃) dissolved in cryolite (Na₃AlF₆) before electrolysis?",
                "Cryolite lowers the melting point of Al₂O₃ from over 2000 °C to ~950 °C, saving electrical energy and cost.",
                [
                    "Cryolite acts as a salt bridge to connect the carbon anodes and cathode.",
                    "Cryolite prevents carbon anodes from reacting with oxygen gas.",
                    "Cryolite oxidises Al³⁺ ions into liquid aluminium directly without electricity.",
                    "Cryolite acts as an acid to dissolve the steel tank walls.",
                    "Cryolite increases the standard reduction potential of Al³⁺ above copper.",
                ],
                "Carbon Anodes", "Carbon Cathode", "Molten Al₂O₃ + Cryolite", "Al³⁺ → cathode",
                "Cryolite acts as a solvent/flux that lowers the melting temperature, reducing energy consumption.",
            ),
        ]
        proc_desc, question_end, ans, wrongs, an_lbl, ca_lbl, el_lbl, ion_lbl, exp = r.choice(apps)
        diag = {
            "type": "electrolytic_cell",
            "config": {"anode": an_lbl, "cathode": ca_lbl, "electrolyte": el_lbl, "ion_label": ion_lbl, "hide_roles": False},
        }
        q = f"During {proc_desc}, {question_end[0].lower() + question_end[1:]}"
        return add_q("medium", "Electrolytic Applications", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_med_redox_stoich(r: random.Random) -> bool:
        m_an = round(r.uniform(1.5, 22.0), 2)
        pair = r.choice([
            (("Zn", 2, 65.0), ("Ag", 1, 108.0)),
            (("Al", 3, 27.0), ("Cu", 2, 63.5)),
            (("Mg", 2, 24.0), ("Ag", 1, 108.0)),
            (("Cu", 2, 63.5), ("Ag", 1, 108.0)),
            (("Fe", 2, 56.0), ("Ag", 1, 108.0)),
            (("Zn", 2, 65.0), ("Cu", 2, 63.5)),
            (("Al", 3, 27.0), ("Ag", 1, 108.0)),
            (("Mg", 2, 24.0), ("Cu", 2, 63.5)),
        ])
        (an_s, an_z, an_mm), (ca_s, ca_z, ca_mm) = pair
        n_an = m_an / an_mm
        n_e = n_an * an_z
        n_ca = n_e / ca_z
        m_ca = n_ca * ca_mm
        ans, wrongs = phys_numeric_distractors(
            m_ca, unit=r"\text{ g}", decimals=2,
            custom_vals=[n_an * ca_mm, (n_an * ca_z / an_z) * ca_mm if an_z != ca_z else n_an * ca_mm * 2.0, m_ca * 2.0, m_ca * 0.5],
        )
        q = (
            f"In a ${an_s}/{ca_s}$ galvanic cell, the mass of the {an_s} anode ($M = {an_mm:.1f}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$, valence {an_z}) decreases by ${m_an:.2f}\\text{{ g}}$. "
            f"Calculate the corresponding increase in mass of the {ca_s} cathode ($M = {ca_mm:.1f}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$, valence {ca_z})."
        )
        exp = (
            f"$n(\\text{{{an_s}}}) = \\frac{{{m_an:.2f}}}{{{an_mm:.1f}}} = {n_an:.4f}\\text{{ mol}}$. "
            f"Electrons $= {n_e:.4f}\\text{{ mol}} \\implies n(\\text{{{ca_s}}}) = \\frac{{{n_e:.4f}}}{{{ca_z}}} = {n_ca:.4f}\\text{{ mol}}$, "
            f"$m = {n_ca:.4f} \\times {ca_mm:.1f} = {m_ca:.2f}\\text{{ g}}$."
        )
        return add_q("medium", "Redox Electron Stoichiometry", q, ans, wrongs, exp, "Routine Procedures")

    # ---------------- HARD ----------------
    def b_hard_faraday_plating(r: random.Random) -> bool:
        cath = r.choice([
            ("Cu", "Cu^{2+}", 2, 63.5, "CuSO₄(aq)"),
            ("Ag", "Ag^+", 1, 108.0, "AgNO₃(aq)"),
            ("Ni", "Ni^{2+}", 2, 59.0, "NiSO₄(aq)"),
            ("Al", "Al^{3+}", 3, 27.0, "molten Al₂O₃"),
        ])
        sym, ion_t, z, mm, el = cath
        curr = round(r.uniform(1.8, 12.0), 2)
        mins = r.randint(15, 120)
        t_sec = mins * 60.0
        q_c = curr * t_sec
        n_e = q_c / FARADAY
        n_met = n_e / z
        m_met = n_met * mm
        diag = {
            "type": "electrolytic_cell",
            "config": {"anode": sym, "cathode": "Object to plate", "electrolyte": el, "ion_label": f"{sym} ion migration", "hide_roles": False},
        } if r.random() < 0.4 else None
        ans, wrongs = phys_numeric_distractors(
            m_met, unit=r"\text{ g}", decimals=2,
            custom_vals=[n_e * mm, m_met / 60.0, (curr * mins / FARADAY / z) * mm, m_met * z],
        )
        q = (
            f"An electrolytic cell containing {el} operates at a constant current of ${curr:.2f}\\text{{ A}}$ for ${mins}\\text{{ minutes}}$. "
            f"Calculate the mass of $\\text{{{sym}}}$ ($M = {mm:.1f}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$, reduced from ${ion_t}$) deposited at the cathode. "
            f"($F = 96\\,500\\text{{ C}}\\cdot\\text{{mol}}^{{-1}}$.)"
        )
        exp = (
            f"$Q = It = ({curr:.2f})({mins}\\times 60) = {q_c:.1f}\\text{{ C}}$, "
            f"$n(e^-) = {n_e:.4f}\\text{{ mol}}$, $n(\\text{{{sym}}}) = \\frac{{{n_e:.4f}}}{{{z}}} = {n_met:.4f}\\text{{ mol}} \\implies m = {m_met:.2f}\\text{{ g}}$."
        )
        return add_q("hard", "Faraday Electrolysis Mass", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    def b_hard_faraday_gas_stp(r: random.Random) -> bool:
        curr = round(r.uniform(2.5, 15.0), 2)
        mins = r.randint(10, 90)
        t_sec = mins * 60.0
        q_c = curr * t_sec
        n_e = q_c / FARADAY
        n_gas = n_e / 2.0
        v_dm3 = n_gas * VM_STP
        gas_name = r.choice([r"$\text{Cl}_2(\text{g})$ at the anode", r"$\text{H}_2(\text{g})$ at the cathode"])
        ans, wrongs = phys_numeric_distractors(
            v_dm3, unit=r"\text{ dm}^3", decimals=3,
            custom_vals=[n_e * VM_STP, v_dm3 / 60.0, v_dm3 * 0.5, n_gas],
        )
        q = (
            f"During the electrolysis of concentrated brine ($\\text{{NaCl}}(\\text{{aq}})$), a steady current of ${curr:.2f}\\text{{ A}}$ flows for ${mins}\\text{{ minutes}}$. "
            f"Calculate the volume of {gas_name} collected at STP ($V_m = 22.4\\text{{ dm}}^3\\cdot\\text{{mol}}^{{-1}}$, $F = 96\\,500\\text{{ C}}\\cdot\\text{{mol}}^{{-1}}$)."
        )
        exp = (
            f"$Q = ({curr:.2f})({mins*60}) = {q_c:.1f}\\text{{ C}}$, $n(e^-) = {n_e:.4f}\\text{{ mol}}$. "
            f"Thus $n_{{\\text{{gas}}}} = {n_gas:.4f}\\text{{ mol}}$, giving $V = {n_gas:.4f}\\times 22.4 = {v_dm3:.3f}\\text{{ dm}}^3$."
        )
        return add_q("hard", "Electrolytic Gas Volume at STP", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_faraday_time_solve(r: random.Random) -> bool:
        sym, ion_t, z, mm = r.choice([("Cu", "Cu^{2+}", 2, 63.5), ("Ag", "Ag^+", 1, 108.0), ("Zn", "Zn^{2+}", 2, 65.0)])
        m_target = round(r.uniform(2.5, 25.0), 2)
        curr = round(r.uniform(2.0, 10.0), 2)
        n_met = m_target / mm
        q_c = n_met * z * FARADAY
        t_min = (q_c / curr) / 60.0
        ans, wrongs = phys_numeric_distractors(
            t_min, unit=r"\text{ min}", decimals=2,
            custom_vals=[q_c / curr, (n_met * FARADAY / curr) / 60.0, t_min * 2.0, t_min * 0.5],
        )
        q = (
            f"How many minutes must a steady current of ${curr:.2f}\\text{{ A}}$ pass through an aqueous solution containing ${ion_t}$ "
            f"to deposit exactly ${m_target:.2f}\\text{{ g}}$ of $\\text{{{sym}}}$ ($M = {mm:.1f}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$)?"
        )
        exp = (
            f"$n(\\text{{{sym}}}) = {n_met:.4f}\\text{{ mol}} \\implies Q = ({n_met:.4f})({z})(96500) = {q_c:.0f}\\text{{ C}}$. "
            f"$t = \\frac{{{q_c:.0f}}}{{{curr:.2f}}} = {q_c/curr:.1f}\\text{{ s}} = {t_min:.2f}\\text{{ min}}$."
        )
        return add_q("hard", "Electroplating Time Calculations", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_nonstandard_emf(r: random.Random) -> bool:
        m1, m2 = sorted(r.sample(SOLID_METALS, 2), key=lambda x: x[4])
        an_sym, an_ion_lbl, an_ion_tex, an_z, e_an, _ = m1
        ca_sym, ca_ion_lbl, ca_ion_tex, ca_z, e_ca, _ = m2
        g = math.gcd(an_z, ca_z)
        c_an = ca_z // g
        c_ca = an_z // g
        k_an = "" if c_an == 1 else str(c_an)
        k_ca = "" if c_ca == 1 else str(c_ca)
        eq_tex = (
            f"{k_an}{_sym_tex(an_sym)}(\\text{{s}}) + {k_ca}{ca_ion_tex}(\\text{{aq}}) "
            f"\\rightleftharpoons {k_an}{an_ion_tex}(\\text{{aq}}) + {k_ca}{_sym_tex(ca_sym)}(\\text{{s}})"
        )
        variant = r.choice(["inc_cath_ion", "inc_an_ion", "cell_dead"])
        diag = {
            "type": "galvanic_cell",
            "config": {"anode": an_sym, "cathode": ca_sym, "anode_ion": an_ion_lbl, "cathode_ion": ca_ion_lbl, "show_voltage": False, "hide_roles": False},
        } if r.random() < 0.45 else None
        if variant == "inc_cath_ion":
            q = (
                f"Consider ${eq_tex}$. "
                f"If the concentration of ${ca_ion_tex}(\\text{{aq}})$ is increased at constant temperature, how does the initial voltmeter reading change?"
            )
            ans = "It increases because the forward reaction is favoured by Le Chatelier's principle."
            wrongs = [
                "It decreases because the reverse reaction is favoured.",
                "It remains unchanged because E°cell never varies with concentration.",
                "It drops immediately to 0 V because equilibrium is destroyed.",
                "It stays identical because only solid electrodes determine cell voltage.",
                "It doubles regardless of the stoichiometric ratio.",
            ]
            exp = f"Increasing $[{ca_ion_tex}]$ shifts equilibrium forward, increasing the cell potential difference."
        elif variant == "inc_an_ion":
            q = (
                f"In a running cell ${eq_tex}$, "
                f"a soluble salt of ${an_ion_tex}$ is added to the anode beaker. What happens to the voltmeter reading?"
            )
            ans = "It decreases because higher anode-ion concentration favours the reverse reaction."
            wrongs = [
                "It increases because more ions improve conductivity in the salt bridge.",
                "It remains completely constant at E°cell.",
                "The salt bridge polarity instantly reverses.",
                "It increases because more anode metal dissolves faster.",
                "The cathode stops conducting electrons.",
            ]
            exp = f"Adding product ion ${an_ion_tex}$ favours the reverse reaction, reducing the measured cell EMF."
        else:
            art = "an" if an_sym[0].lower() in "aeio" else "a"
            an_tex, ca_tex = _sym_tex(an_sym), _sym_tex(ca_sym)
            q = f"Why does the voltmeter reading of {art} ${an_tex}/{ca_tex}$ galvanic cell eventually drop to $0.00\\text{{ V}}$?"
            ans = "The cell reaction reaches dynamic chemical equilibrium where forward and reverse rates are equal."
            wrongs = [
                "The standard reduction potentials of the two metals become equal.",
                "All ions in the salt bridge convert into pure metal crystals.",
                "The external wire resistance increases to infinity.",
                "The cathode dissolves completely into the anode beaker.",
                "Electrons stop existing inside the metallic electrodes.",
            ]
            exp = "At dynamic chemical equilibrium there is no net electron transfer, so $V = 0.00\\text{ V}$."
        return add_q("hard", "Non-Standard Cell Potential and Equilibrium", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    builders = {
        "easy": [b_easy_emf_any_pair, b_easy_emf_any_pair, b_easy_faraday_charge_moles, b_easy_faraday_charge_moles, b_easy_anode_cathode_eflow, b_easy_cell_notation],
        "medium": [b_med_unknown_e0, b_med_unknown_e0, b_med_redox_stoich, b_med_redox_stoich, b_med_spontaneity_srp, b_med_electrolytic_apps],
        "hard": [b_hard_faraday_plating, b_hard_faraday_gas_stp, b_hard_faraday_time_solve, b_hard_nonstandard_emf],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../paper2_electrochemical_reactions.json"))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
