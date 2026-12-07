"""CAPS Grade 12 Technical Sciences — Paper 2: Electrochemistry (Galvanic & Electrolytic Cells, Corrosion, Electroplating)."""

from __future__ import annotations

import json
import os
import random
import sys
from typing import Any, Dict, List, Tuple

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from _techsci_common import (  # noqa: E402
    FARADAY,
    expr_distractors,
    fmt_num,
    get_target_counts,
    make_adder,
    numeric_distractors,
    run_balanced_builders,
)

# Authentic CAPS Table 4B Standard Reduction Potentials (symbol, ion, n_e, E0_V, molar_mass)
REDOX_SPECIES: List[Tuple[str, str, int, float, float]] = [
    ("Mg", "Mg²⁺", 2, -2.36, 24.3),
    ("Al", "Al³⁺", 3, -1.66, 27.0),
    ("Mn", "Mn²⁺", 2, -1.18, 54.9),
    ("Zn", "Zn²⁺", 2, -0.76, 65.4),
    ("Cr", "Cr³⁺", 3, -0.74, 52.0),
    ("Fe", "Fe²⁺", 2, -0.44, 55.8),
    ("Cd", "Cd²⁺", 2, -0.40, 112.4),
    ("Co", "Co²⁺", 2, -0.28, 58.9),
    ("Ni", "Ni²⁺", 2, -0.27, 58.7),
    ("Sn", "Sn²⁺", 2, -0.14, 118.7),
    ("Pb", "Pb²⁺", 2, -0.13, 207.2),
    ("Cu", "Cu²⁺", 2, 0.34, 63.5),
    ("Ag", "Ag⁺", 1, 0.80, 107.9),
    ("Au", "Au³⁺", 3, 1.50, 197.0),
]

_ION_TEX: Dict[str, str] = {
    "Mg²⁺": r"\text{Mg}^{2+}",
    "Al³⁺": r"\text{Al}^{3+}",
    "Mn²⁺": r"\text{Mn}^{2+}",
    "Zn²⁺": r"\text{Zn}^{2+}",
    "Cr³⁺": r"\text{Cr}^{3+}",
    "Fe²⁺": r"\text{Fe}^{2+}",
    "Cd²⁺": r"\text{Cd}^{2+}",
    "Co²⁺": r"\text{Co}^{2+}",
    "Ni²⁺": r"\text{Ni}^{2+}",
    "Sn²⁺": r"\text{Sn}^{2+}",
    "Pb²⁺": r"\text{Pb}^{2+}",
    "Cu²⁺": r"\text{Cu}^{2+}",
    "Ag⁺": r"\text{Ag}^{+}",
    "Au³⁺": r"\text{Au}^{3+}",
}


def _ion_tex(ion: str) -> str:
    return _ION_TEX.get(ion, f"\\text{{{ion}}}")

OX_SPECIES: List[Tuple[str, str, int]] = [
    ("MnO₄⁻", "Mn", 7),
    ("Cr₂O₇²⁻", "Cr", 6),
    ("CrO₄²⁻", "Cr", 6),
    ("NO₃⁻", "N", 5),
    ("NO₂⁻", "N", 3),
    ("SO₄²⁻", "S", 6),
    ("SO₃²⁻", "S", 4),
    ("H₂SO₄", "S", 6),
    ("ClO₃⁻", "Cl", 5),
    ("ClO₄⁻", "Cl", 7),
    ("ClO⁻", "Cl", 1),
    ("PO₄³⁻", "P", 5),
    ("Fe₂O₃", "Fe", 3),
    ("Cu₂O", "Cu", 1),
    ("NH₃", "N", -3),
    ("H₂S", "S", -2),
]


def generate() -> List[Dict[str, Any]]:
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions: List[Dict[str, Any]] = []
    seen_texts: set = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}

    add_q = make_adder(
        questions, seen_texts, counts, targets, "Electrochemistry", "Paper 2"
    )

    def _pick_cell_pair(r: random.Random):
        i, j = sorted(r.sample(range(len(REDOX_SPECIES)), 2))
        return REDOX_SPECIES[i], REDOX_SPECIES[j]  # anode (lower E0), cathode (higher E0)

    # ---------------- EASY ----------------
    def b_easy_emf_standard(r: random.Random) -> bool:
        anode, cathode = _pick_cell_pair(r)
        a_sym, a_ion, _, a_e0, _ = anode
        c_sym, c_ion, _, c_e0, _ = cathode
        emf = round(c_e0 - a_e0, 2)
        wrong_add = round(c_e0 + a_e0, 2)
        wrong_flip = round(a_e0 - c_e0, 2)
        corr, wrongs = numeric_distractors(
            emf,
            decimals=2,
            unit="V",
            custom_vals=[wrong_add, wrong_flip, round(abs(c_e0), 2), round(abs(a_e0), 2)],
            allow_negative=False,
        )
        diag = {
            "type": "galvanic_cell",
            "config": {
                "anode": a_sym,
                "cathode": c_sym,
                "voltage": "?",
                "title": f"Galvanic Cell: {a_sym} | {a_ion} || {c_ion} | {c_sym}",
            },
        }
        return add_q(
            "easy",
            "Standard Cell EMF",
            f"A standard galvanic cell uses the half-cells $\\text{{{a_sym}}}/{_ion_tex(a_ion)}$ ($E^\\circ = {fmt_num(a_e0, 2)}$ V) and $\\text{{{c_sym}}}/{_ion_tex(c_ion)}$ ($E^\\circ = {fmt_num(c_e0, 2)}$ V). Calculate the standard cell EMF $E^\\circ_{{\\text{{cell}}}}$ (to 2 d.p.).",
            corr,
            wrongs,
            f"Cathode is $\\text{{{c_sym}}}$ (higher $E^\\circ$), anode is $\\text{{{a_sym}}}$. $E^\\circ_{{\\text{{cell}}}} = E^\\circ_{{\\text{{cathode}}}} - E^\\circ_{{\\text{{anode}}}} = {fmt_num(c_e0, 2)} - ({fmt_num(a_e0, 2)}) =$ {corr}.",
            "Routine Procedures",
            diagram=diag,
        )

    def b_easy_charge_it(r: random.Random) -> bool:
        curr = round(r.uniform(1.5, 18.0), 1)
        mins = r.randint(5, 45)
        q_c = round(curr * mins * 60.0, 1)
        corr, wrongs = numeric_distractors(
            q_c,
            decimals=1,
            unit="C",
            custom_vals=[round(curr * mins, 1), round(curr / (mins * 60.0), 3), round(q_c * 2.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Electrolytic Charge",
            f"A steady direct current of ${fmt_num(curr, 1)}$ A flows through an electrolytic bath for ${mins}$ minutes. Calculate the total electric charge transferred (to 1 d.p.).",
            corr,
            wrongs,
            f"$t = {mins} \\times 60 = {mins*60}$ s, so $Q = It = {fmt_num(curr, 1)} \\times {mins*60} = {corr}$.",
            "Knowledge",
        )

    def b_easy_identify_anode_cathode(r: random.Random) -> bool:
        anode, cathode = _pick_cell_pair(r)
        a_sym, a_ion, _, a_e0, _ = anode
        c_sym, c_ion, _, c_e0, _ = cathode
        ask_electron = r.random() < 0.5
        if ask_electron:
            ans = f"From {a_sym} (anode) to {c_sym} (cathode)"
            q_txt = f"In a galvanic cell constructed from $\\text{{{a_sym}}}/{_ion_tex(a_ion)}$ ($E^\\circ = {fmt_num(a_e0, 2)}$ V) and $\\text{{{c_sym}}}/{_ion_tex(c_ion)}$ ($E^\\circ = {fmt_num(c_e0, 2)}$ V), in which direction do electrons flow in the external wire?"
            exp = f"$\\text{{{a_sym}}}$ has the more negative $E^\\circ$, so it oxidizes (anode) and sends electrons through the wire to $\\text{{{c_sym}}}$ (cathode)."
        else:
            ans = f"{a_sym} is the anode; {c_sym} is the cathode"
            q_txt = f"A voltaic cell combines $\\text{{{a_sym}}}/{_ion_tex(a_ion)}$ ($E^\\circ = {fmt_num(a_e0, 2)}$ V) and $\\text{{{c_sym}}}/{_ion_tex(c_ion)}$ ($E^\\circ = {fmt_num(c_e0, 2)}$ V). Identify the anode and cathode."
            exp = f"Lower $E^\\circ$ ($\\text{{{a_sym}}}$) undergoes oxidation at the anode; higher $E^\\circ$ ($\\text{{{c_sym}}}$) undergoes reduction at the cathode."
        cands = [
            f"From {a_sym} (anode) to {c_sym} (cathode)",
            f"From {c_sym} (anode) to {a_sym} (cathode)",
            f"From {c_sym} (cathode) to {a_sym} (anode)",
            f"From {a_sym} (cathode) to {c_sym} (anode)",
            f"{a_sym} is the anode; {c_sym} is the cathode",
            f"{c_sym} is the anode; {a_sym} is the cathode",
            "Electrons only flow through the salt bridge",
            "Both electrodes act as cathodes simultaneously",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q("easy", "Galvanic Cell Operation", q_txt, corr, wrongs, exp, "Knowledge")

    def b_easy_oxidation_number(r: random.Random) -> bool:
        spec, target_el, ox_num = r.choice(OX_SPECIES)
        # Add varying prefix phrasing or reaction context with coefficient/temperature so distinct if picked often, OR wide species list
        temp_c = r.choice([20, 25, 30, 35, 40, 50, 60])
        ctx = r.choice(["industrial reagent", "electrolyte sample", "laboratory solution", "standard assay"])
        ans = f"+{ox_num}" if ox_num > 0 else str(ox_num)
        cands = ["+7", "+6", "+5", "+4", "+3", "+2", "+1", "-1", "-2", "-3", "0"]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "easy",
            "Oxidation Numbers",
            f"In a {ctx} at ${temp_c}^\\circ\\text{{C}}$, determine the oxidation number of {target_el} in $\\text{{{spec}}}$.",
            corr,
            wrongs,
            f"Using standard rules ($\\text{{O}}=-2$, $\\text{{H}}=+1$) summing to the overall ion/molecule charge gives {target_el} $= {corr}$.",
            "Knowledge",
        )

    def b_easy_current_from_qt(r: random.Random) -> bool:
        q_c = r.randrange(450, 48000, 150)
        mins = r.randint(5, 65)
        curr = round(q_c / (mins * 60.0), 2)
        corr, wrongs = numeric_distractors(
            curr,
            decimals=2,
            unit="A",
            custom_vals=[round(q_c / mins, 2), round(curr * 2.0, 2), round(curr * 0.5, 2)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Electrolytic Current",
            f"During electrolysis, a total charge of ${q_c}$ C passes through the electrolyte in ${mins}$ minutes. Calculate the average electric current (to 2 d.p.).",
            corr,
            wrongs,
            f"$I = Q/t = {q_c}/({mins} \\times 60) = {corr}$.",
            "Routine Procedures",
        )

    def b_easy_faraday_moles_charge(r: random.Random) -> bool:
        sym, ion, n_e, _, _ = r.choice([m for m in REDOX_SPECIES if m[2] in (1, 2, 3)])
        moles = round(r.uniform(0.05, 4.50), 2)
        q_c_str = f"{round(moles * n_e * FARADAY):,}".replace(",", " ")
        q_kc = round((moles * n_e * FARADAY) / 1000.0, 2)
        corr, wrongs = numeric_distractors(
            q_kc,
            decimals=2,
            unit="kC",
            custom_vals=[round((moles * FARADAY) / 1000.0, 2), round(q_kc * 2.0, 2), round(q_kc * 0.5, 2)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Faraday Constant & Moles",
            f"Calculate the total charge in kilocoulombs (kC, to 2 d.p.) needed to reduce ${fmt_num(moles, 2)}$ mol of ${_ion_tex(ion)}$ ions to solid {sym} ($n = {n_e}$, $F = 96\\,500\\text{{ C/mol}}$).",
            corr,
            wrongs,
            f"$Q = n_{{\\text{{mol}}}} \\cdot n_{{e^-}} \\cdot F = {fmt_num(moles, 2)} \\times {n_e} \\times 96\\,500 =$ {q_c_str} C = {corr}.",
            "Routine Procedures",
        )

    # ---------------- MEDIUM ----------------
    def b_med_electroplating_mass(r: random.Random) -> bool:
        # m = (M * I * t) / (n * F)
        metals = [m for m in REDOX_SPECIES if m[0] in ("Cu", "Ag", "Zn", "Ni", "Cr", "Sn", "Au")]
        sym, ion, n_e, _, molar_m = r.choice(metals)
        curr = round(r.uniform(1.5, 16.0), 1)
        mins = r.randint(10, 90)
        t_sec = mins * 60.0
        mass = round((molar_m * curr * t_sec) / (n_e * FARADAY), 2)
        wrong_no_n = round((molar_m * curr * t_sec) / FARADAY, 2)
        wrong_no_60 = round((molar_m * curr * mins) / (n_e * FARADAY), 2)
        corr, wrongs = numeric_distractors(
            mass,
            decimals=2,
            unit="g",
            custom_vals=[wrong_no_n, wrong_no_60, round(mass * 2.0, 2)],
            allow_negative=False,
        )
        diag = {
            "type": "electrolytic_cell",
            "config": {
                "anode": f"{sym} plate",
                "cathode": "Steel object to plate",
                "electrolyte": f"{ion} solution",
                "title": f"Electroplating of {sym}",
            },
        }
        return add_q(
            "medium",
            "Faraday's Laws of Electrolysis",
            f"A steel component is electroplated with {sym} ($M = {fmt_num(molar_m, 1)}\\text{{ g/mol}}$, $n = {n_e}$) using a current of ${fmt_num(curr, 1)}$ A for ${mins}$ minutes ($F = 96\\,500\\text{{ C/mol}}$). Calculate the mass of {sym} deposited (to 2 d.p.).",
            corr,
            wrongs,
            f"$Q = {fmt_num(curr, 1)} \\times {int(t_sec)} = {fmt_num(curr*t_sec, 0)}$ C. $m = \\dfrac{{M Q}}{{n F}} = {corr}$.",
            "Routine Procedures",
            diagram=diag,
        )

    def b_med_moles_electrons_charge(r: random.Random) -> bool:
        metals = [m for m in REDOX_SPECIES if m[0] in ("Cu", "Ag", "Zn", "Ni", "Al", "Mg")]
        sym, ion, n_e, _, molar_m = r.choice(metals)
        mass_g = round(r.uniform(1.5, 28.0), 1)
        q_c = round((mass_g / molar_m) * n_e * FARADAY, 0)
        corr, wrongs = numeric_distractors(
            q_c,
            decimals=0,
            unit="C",
            custom_vals=[round((mass_g / molar_m) * FARADAY, 0), round(q_c * 2.0, 0), round(q_c / 2.0, 0)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Faraday's Laws of Electrolysis",
            f"Calculate the total charge (in Coulombs, nearest whole number) required to deposit ${fmt_num(mass_g, 1)}$ g of {sym} ($M = {fmt_num(molar_m, 1)}\\text{{ g/mol}}$) from aqueous ${_ion_tex(ion)}$ ($n = {n_e}$, $F = 96\\,500\\text{{ C/mol}}$).",
            corr,
            wrongs,
            f"$n_{{\\text{{{sym}}}}} = {fmt_num(mass_g, 1)}/{fmt_num(molar_m, 1)}$, so $n_{{e^-}} = {n_e} n_{{\\text{{{sym}}}}}$ and $Q = n_{{e^-}} F =$ {corr}.",
            "Complex Procedures",
        )

    def b_med_sacrificial_anode(r: random.Random) -> bool:
        anode, cathode = _pick_cell_pair(r)
        a_sym, a_ion, _, a_e0, _ = anode
        c_sym, c_ion, _, c_e0, _ = cathode
        ans = f"{a_sym} oxidizes preferentially to protect {c_sym}"
        cands = [
            f"{a_sym} oxidizes preferentially to protect {c_sym}",
            f"{c_sym} oxidizes preferentially to protect {a_sym}",
            f"{a_sym} acts as the cathode and resists all oxidation",
            f"{c_sym} loses electrons to {a_sym}",
            "Both metals dissolve at the exact same rate",
            "No galvanic reaction can occur between these two metals",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "medium",
            "Galvanic Corrosion & Protection",
            f"A structural pipe made of {c_sym} ($E^\\circ = {fmt_num(c_e0, 2)}$ V) is bolted in moist soil to a block of {a_sym} ($E^\\circ = {fmt_num(a_e0, 2)}$ V) for cathodic protection. What electrochemical process protects the pipe?",
            corr,
            wrongs,
            f"Since {a_sym} has the lower standard reduction potential ({fmt_num(a_e0, 2)} V < {fmt_num(c_e0, 2)} V), {corr}.",
            "Routine Procedures",
        )

    def b_med_spontaneity_test(r: random.Random) -> bool:
        anode, cathode = _pick_cell_pair(r)
        a_sym, a_ion, _, a_e0, _ = anode
        c_sym, c_ion, _, c_e0, _ = cathode
        # Pick random order: half the time test non-spontaneous reverse (can C oxidize A2+? No!)
        is_spont = r.random() < 0.5
        if is_spont:
            # Metal A placed in C_ion solution -> Ecell = E(C) - E(A) > 0 -> Spontaneous
            emf = round(c_e0 - a_e0, 2)
            corr, wrongs = numeric_distractors(
                emf,
                decimals=2,
                unit="V",
                custom_vals=[-emf, round(c_e0 + a_e0, 2), round(abs(c_e0), 2)],
            )
            return add_q(
                "medium",
                "Cell Spontaneity",
                f"When solid {a_sym} ($E^\\circ = {fmt_num(a_e0, 2)}$ V) is immersed in aqueous ${_ion_tex(c_ion)}$ ($E^\\circ = {fmt_num(c_e0, 2)}$ V), calculate $E^\\circ_{{\\text{{cell}}}}$ for the reaction $\\text{{{a_sym}}} + {_ion_tex(c_ion)} \\rightarrow$ products.",
                corr,
                wrongs,
                f"$E^\\circ_{{\\text{{cell}}}} = E^\\circ_{{\\text{{red}}}} - E^\\circ_{{\\text{{ox}}}} = {fmt_num(c_e0, 2)} - ({fmt_num(a_e0, 2)}) =$ {corr} (> 0, spontaneous).",
                "Routine Procedures",
            )
        emf_neg = round(a_e0 - c_e0, 2)
        corr, wrongs = numeric_distractors(
            emf_neg,
            decimals=2,
            unit="V",
            custom_vals=[-emf_neg, round(a_e0 + c_e0, 2), round(emf_neg * 2.0, 2)],
        )
        return add_q(
            "medium",
            "Cell Spontaneity",
            f"Calculate $E^\\circ_{{\\text{{cell}}}}$ (including sign) to test whether solid {c_sym} ($E^\\circ = {fmt_num(c_e0, 2)}$ V) can spontaneously reduce aqueous ${_ion_tex(a_ion)}$ ($E^\\circ = {fmt_num(a_e0, 2)}$ V).",
            corr,
            wrongs,
            f"$E^\\circ_{{\\text{{cell}}}} = E^\\circ(\\text{{{a_sym}}}) - E^\\circ(\\text{{{c_sym}}}) = {fmt_num(a_e0, 2)} - ({fmt_num(c_e0, 2)}) =$ {corr} (< 0, non-spontaneous).",
            "Complex Procedures",
        )

    def b_med_plating_current_from_mass(r: random.Random) -> bool:
        metals = [m for m in REDOX_SPECIES if m[0] in ("Cu", "Ag", "Zn", "Ni", "Cr", "Sn", "Au")]
        sym, ion, n_e, _, molar_m = r.choice(metals)
        mass_g = round(r.uniform(1.8, 36.0), 1)
        mins = r.randint(10, 95)
        curr = round((mass_g * n_e * FARADAY) / (molar_m * mins * 60.0), 2)
        corr, wrongs = numeric_distractors(
            curr,
            decimals=2,
            unit="A",
            custom_vals=[round((mass_g * FARADAY) / (molar_m * mins * 60.0), 2), round(curr * 2.0, 2), round(curr * 0.5, 2)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Faraday's Laws of Electrolysis",
            f"An electrolytic refining tank deposits ${fmt_num(mass_g, 1)}$ g of pure {sym} ($M = {fmt_num(molar_m, 1)}\\text{{ g/mol}}$, $n = {n_e}$, $F = 96\\,500\\text{{ C/mol}}$) from ${_ion_tex(ion)}$ in ${mins}$ minutes. Calculate the steady current required (to 2 d.p.).",
            corr,
            wrongs,
            f"$I = \\dfrac{{m n F}}{{M t}} = \\dfrac{{{fmt_num(mass_g, 1)} \\times {n_e} \\times 96\\,500}}{{{fmt_num(molar_m, 1)} \\times {mins*60}}} =$ {corr}.",
            "Routine Procedures",
        )

    # ---------------- HARD ----------------
    def b_hard_solve_electroplating_time(r: random.Random) -> bool:
        metals = [m for m in REDOX_SPECIES if m[0] in ("Cu", "Ag", "Zn", "Ni", "Sn", "Pb")]
        sym, ion, n_e, _, molar_m = r.choice(metals)
        mass_g = round(r.uniform(2.5, 22.0), 1)
        curr = round(r.uniform(2.5, 15.0), 1)
        t_sec = (mass_g * n_e * FARADAY) / (molar_m * curr)
        t_mins = round(t_sec / 60.0, 1)
        wrong_no_n = round((mass_g * FARADAY) / (molar_m * curr) / 60.0, 1)
        corr, wrongs = numeric_distractors(
            t_mins,
            decimals=1,
            unit="min",
            custom_vals=[wrong_no_n, round(t_sec, 1), round(t_mins * 2.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Faraday's Laws of Electrolysis",
            f"How many minutes are required to deposit ${fmt_num(mass_g, 1)}$ g of {sym} ($M = {fmt_num(molar_m, 1)}\\text{{ g/mol}}$, $n = {n_e}$) at the cathode using a steady current of ${fmt_num(curr, 1)}$ A ($F = 96\\,500\\text{{ C/mol}}$)? Give answer to 1 d.p.",
            corr,
            wrongs,
            f"$t = \\dfrac{{m n F}}{{M I}} = {fmt_num(t_sec, 1)}$ s $= {corr}$.",
            "Problem Solving",
        )

    def b_hard_solve_unknown_electrode_e0(r: random.Random) -> bool:
        anode, _ = _pick_cell_pair(r)
        a_sym, a_ion, _, a_e0, _ = anode
        e0_x = round(r.uniform(-0.20, 1.45), 2)
        if abs(e0_x - a_e0) < 0.25:
            e0_x += 0.65
        emf = round(e0_x - a_e0, 2)
        corr, wrongs = numeric_distractors(
            e0_x,
            decimals=2,
            unit="V",
            custom_vals=[round(a_e0 - emf, 2), round(emf + abs(a_e0), 2), round(-e0_x, 2)],
        )
        return add_q(
            "hard",
            "Unknown Half-Cell Potential",
            f"A standard galvanic cell with $\\text{{{a_sym}}}/{_ion_tex(a_ion)}$ ($E^\\circ = {fmt_num(a_e0, 2)}$ V) as the ANODE and unknown half-cell $\\text{{X}}^{{2+}}/\\text{{X}}$ as the CATHODE has a measured standard EMF of ${fmt_num(emf, 2)}$ V. Calculate $E^\\circ$ for $\\text{{X}}^{{2+}}/\\text{{X}}$ (to 2 d.p.).",
            corr,
            wrongs,
            f"$E^\\circ_{{\\text{{cell}}}} = E^\\circ(\\text{{X}}) - E^\\circ(\\text{{{a_sym}}}) \\implies E^\\circ(\\text{{X}}) = {fmt_num(emf, 2)} + ({fmt_num(a_e0, 2)}) =$ {corr}.",
            "Complex Procedures",
        )

    def b_hard_plating_thickness_current(r: random.Random) -> bool:
        # Electroplate area A (cm^2) to thickness d (um), density rho -> mass -> find current I in time t
        sym, _, n_e, _, molar_m = ("Cu", "Cu²⁺", 2, 0.34, 63.5) if r.random() < 0.5 else ("Ni", "Ni²⁺", 2, -0.27, 58.7)
        rho = 8.96 if sym == "Cu" else 8.90
        area_cm2 = r.randint(40, 280)
        thick_um = r.randint(12, 85)
        mins = r.randint(15, 75)
        vol_cm3 = area_cm2 * (thick_um * 1e-4)
        mass_g = vol_cm3 * rho
        curr = round((mass_g * n_e * FARADAY) / (molar_m * mins * 60.0), 2)
        wrong_no_n = round((mass_g * FARADAY) / (molar_m * mins * 60.0), 2)
        corr, wrongs = numeric_distractors(
            curr,
            decimals=2,
            unit="A",
            custom_vals=[wrong_no_n, round(curr * 10.0, 2), round(curr * 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Industrial Electroplating",
            f"A flat metal plate of surface area ${area_cm2}\\text{{ cm}}^2$ is electroplated with a ${thick_um}\\,\\mu\\text{{m}}$ layer of {sym} ($\\rho = {rho}\\text{{ g/cm}}^3$, $M = {molar_m}\\text{{ g/mol}}$, $n = {n_e}$, $F = 96\\,500\\text{{ C/mol}}$) over ${mins}$ minutes. Calculate the required constant current (to 2 d.p.).",
            corr,
            wrongs,
            f"$V = {area_cm2} \\times ({thick_um} \\times 10^{{-4}}) = {fmt_num(vol_cm3, 4)}\\text{{ cm}}^3$, $m = \\rho V = {fmt_num(mass_g, 2)}$ g, so $I = \\dfrac{{m n F}}{{M t}} = {corr}$.",
            "Problem Solving",
        )

    builders = {
        "easy": [
            b_easy_emf_standard,
            b_easy_charge_it,
            b_easy_current_from_qt,
            b_easy_faraday_moles_charge,
            b_easy_charge_it,
            b_easy_identify_anode_cathode,
            b_easy_oxidation_number,
        ],
        "medium": [
            b_med_electroplating_mass,
            b_med_moles_electrons_charge,
            b_med_plating_current_from_mass,
            b_med_electroplating_mass,
            b_med_moles_electrons_charge,
            b_med_sacrificial_anode,
            b_med_spontaneity_test,
        ],
        "hard": [b_hard_solve_electroplating_time, b_hard_solve_unknown_electrode_e0, b_hard_plating_thickness_current],
    }

    run_balanced_builders(builders, targets, counts, rng)
    return questions


def main() -> None:
    qs = generate()
    out_file = os.path.join(_HERE, "paper2_electrochemistry.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(qs)} Tech Sci Electrochemistry questions -> {out_file}")


if __name__ == "__main__":
    main()
