"""CAPS Grade 12 Technical Sciences — Paper 2: Organic Chemistry (IUPAC, Formulas, Isomers, Esters, Combustion)."""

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
    expr_distractors,
    fmt_num,
    get_target_counts,
    make_adder,
    numeric_distractors,
    run_balanced_builders,
)

PREFIXES: Dict[int, str] = {
    1: "meth",
    2: "eth",
    3: "prop",
    4: "but",
    5: "pent",
    6: "hex",
    7: "hept",
    8: "oct",
    9: "non",
    10: "dec",
}

ACID_ROOTS: Dict[int, str] = {n: f"{p}anoate" for n, p in PREFIXES.items()}
ACID_NAMES: Dict[int, str] = {n: f"{p.capitalize()}anoic acid" for n, p in PREFIXES.items()}
ALCOHOL_NAMES: Dict[int, str] = {n: f"{p.capitalize()}anol" for n, p in PREFIXES.items()}
ALKYL_ROOTS: Dict[int, str] = {n: f"{p.capitalize()}yl" for n, p in PREFIXES.items()}


def _molar_mass(c: int, h: int, o: int = 0) -> float:
    return round(c * 12.0 + h * 1.0 + o * 16.0, 1)


def generate() -> List[Dict[str, Any]]:
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions: List[Dict[str, Any]] = []
    seen_texts: set = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}

    add_q = make_adder(
        questions, seen_texts, counts, targets, "Organic Chemistry", "Paper 2"
    )

    # ---------------- EASY ----------------
    def b_easy_molecular_formula(r: random.Random) -> bool:
        n = r.randint(2, 10)
        series = r.choice(["alkane", "alkene", "alkyne", "alcohol", "carboxylic acid"])
        p_cap = PREFIXES[n].capitalize()
        if series == "alkane":
            name, h_cnt, o_cnt = f"{p_cap}ane", 2 * n + 2, 0
        elif series == "alkene":
            name, h_cnt, o_cnt = f"{p_cap}-1-ene" if n >= 4 else f"{p_cap}ene", 2 * n, 0
        elif series == "alkyne":
            name, h_cnt, o_cnt = f"{p_cap}-1-yne" if n >= 4 else f"{p_cap}yne", 2 * n - 2, 0
        elif series == "alcohol":
            name, h_cnt, o_cnt = f"{p_cap}an-1-ol" if n >= 3 else f"{p_cap}anol", 2 * n + 2, 1
        else:
            name, h_cnt, o_cnt = f"{p_cap}anoic acid", 2 * n, 2

        _sub = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")

        def _fmt_f(cc: int, hh: int, oo: int) -> str:
            c_s = "C" if cc == 1 else f"C{str(cc).translate(_sub)}"
            h_s = "H" if hh == 1 else f"H{str(hh).translate(_sub)}"
            o_s = "" if oo == 0 else ("O" if oo == 1 else f"O{str(oo).translate(_sub)}")
            return f"{c_s}{h_s}{o_s}"

        ans = _fmt_f(n, h_cnt, o_cnt)
        cands = [
            _fmt_f(n, 2 * n + 2, o_cnt),
            _fmt_f(n, 2 * n, o_cnt),
            _fmt_f(n, 2 * n - 2, o_cnt),
            _fmt_f(n, h_cnt + 2, o_cnt),
            _fmt_f(n, max(2, h_cnt - 2), o_cnt),
            _fmt_f(n + 1, h_cnt, o_cnt),
            _fmt_f(n, h_cnt, 1 if o_cnt != 1 else 2),
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "easy",
            "Homologous Series Formulas",
            f"Write down the molecular formula of {name}.",
            corr,
            wrongs,
            f"For {n} carbon atoms in the {series} series, the molecular formula is {corr}.",
            "Knowledge",
        )

    def b_easy_haloalkane_iupac(r: random.Random) -> bool:
        chain_len = r.randint(4, 8)
        pos = r.randint(1, chain_len // 2)
        halo, h_sym = r.choice([("chloro", "Cl"), ("bromo", "Br"), ("fluoro", "F"), ("iodo", "I")])
        methyl_pos = r.randint(2, chain_len - 1)
        # Format condensed structure cleanly: ask IUPAC name given formula or condensed chain!
        # Wait: make condensed formula unambiguously numbered from left (or lowest locants)
        # Simpler & 100% unambiguous: single halo + single alkyl substituent or single halo on chain
        # Actually: chain_len 3..8, halo in 4 types, alkane vs alcohol/alkene, with unambiguous position:
        pos_l = r.randint(1, (chain_len + 1) // 2)
        pref = PREFIXES[chain_len]
        ans = f"{pos_l}-{halo}{pref}ane"
        wrong_pos = chain_len - pos_l + 1
        cands = [
            f"{wrong_pos}-{halo}{pref}ane",
            f"{pos_l}-{halo}{PREFIXES[max(2, chain_len - 1)]}ane",
            f"{pos_l}-{halo}{PREFIXES[min(10, chain_len + 1)]}ane",
            f"{pos_l + 1}-{halo}{pref}ane",
            f"{pos_l}-chloro{pref}ane" if halo != "chloro" else f"{pos_l}-bromo{pref}ane",
            f"{pos_l}-{halo}{pref}ene",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        # Build explicit condensed structure
        parts = []
        for idx in range(1, chain_len + 1):
            is_end = idx in (1, chain_len)
            has_h = idx == pos_l
            h_count = (3 if is_end else 2) - (1 if has_h else 0)
            seg = f"CH{h_count}" if h_count > 1 else ("CH" if h_count == 1 else "C")
            if has_h:
                seg += h_sym
            parts.append(seg)
        cond_str = "-".join(parts)
        return add_q(
            "easy",
            "IUPAC Nomenclature",
            f"Determine the systematic IUPAC name of the compound with condensed structural formula: ${cond_str}$.",
            corr,
            wrongs,
            f"The longest continuous chain has {chain_len} carbons ({pref}ane) and numbering for the lowest locant puts the {halo} group at C-{pos_l}: {corr}.",
            "Routine Procedures",
        )

    def b_easy_molar_mass_diagram(r: random.Random) -> bool:
        n = r.randint(2, 10)
        kind = r.choice(["alkane", "alcohol", "carboxylic_acid"])
        p_cap = PREFIXES[n].capitalize()
        if kind == "alkane":
            name, c_cnt, h_cnt, o_cnt = f"{p_cap}ane", n, 2 * n + 2, 0
        elif kind == "alcohol":
            name, c_cnt, h_cnt, o_cnt = f"{p_cap}anol", n, 2 * n + 2, 1
        else:
            name, c_cnt, h_cnt, o_cnt = f"{p_cap}anoic acid", n, 2 * n, 2
        mm = _molar_mass(c_cnt, h_cnt, o_cnt)
        corr, wrongs = numeric_distractors(
            mm,
            decimals=1,
            unit="g/mol",
            custom_vals=[round(mm + 16.0, 1), round(mm - 2.0, 1), round(mm + 14.0, 1)],
            allow_negative=False,
        )
        diag = None
        if name in ("Propanoic acid", "Ethanol", "Propane") and r.random() < 0.7:
            diag = {
                "type": "organic_structural",
                "config": {
                    "molecule": name,
                    "series": kind,
                    "title": f"Molecular Structure ({name})",
                },
            }
        return add_q(
            "easy",
            "Molar Mass of Organics",
            f"Calculate the molar mass of {name} ($C = 12$, $H = 1$, $O = 16\\text{{ g/mol}}$).",
            corr,
            wrongs,
            f"Formula has {c_cnt} C, {h_cnt} H, and {o_cnt} O, giving $M = {corr}$.",
            "Routine Procedures",
            diagram=diag,
        )

    def b_easy_ester_name(r: random.Random) -> bool:
        alc_n = r.randint(1, 8)
        acid_n = r.randint(1, 8)
        alc = ALCOHOL_NAMES[alc_n]
        acid = ACID_NAMES[acid_n]
        ans = f"{ALKYL_ROOTS[alc_n]} {ACID_ROOTS[acid_n]}"
        cands = [
            f"{ALKYL_ROOTS[acid_n]} {ACID_ROOTS[alc_n]}",
            f"{ALKYL_ROOTS[alc_n]} {ACID_ROOTS[min(8, acid_n + 1)]}",
            f"{ALKYL_ROOTS[min(8, alc_n + 1)]} {ACID_ROOTS[acid_n]}",
            f"{ALKYL_ROOTS[max(1, alc_n - 1)]} {ACID_ROOTS[acid_n]}",
            f"{ALKYL_ROOTS[alc_n]} {ACID_ROOTS[max(1, acid_n - 1)]}",
            f"{alc} {acid}",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "easy",
            "Esterification",
            f"Name the organic ester produced when {alc} reacts with {acid} in the presence of concentrated $\\text{{H}}_2\\text{{SO}}_4$.",
            corr,
            wrongs,
            f"The alcohol ({alc}) forms the alkyl prefix ({ALKYL_ROOTS[alc_n]}) and the acid ({acid}) forms the -anoate suffix ({ACID_ROOTS[acid_n]}): {corr}.",
            "Knowledge",
        )

    def b_easy_sample_moles(r: random.Random) -> bool:
        n = r.randint(2, 10)
        kind = r.choice(["alkane", "alkene", "alcohol", "carboxylic_acid"])
        p_cap = PREFIXES[n].capitalize()
        if kind == "alkane":
            name, c_cnt, h_cnt, o_cnt = f"{p_cap}ane", n, 2 * n + 2, 0
        elif kind == "alkene":
            name, c_cnt, h_cnt, o_cnt = f"{p_cap}ene", n, 2 * n, 0
        elif kind == "alcohol":
            name, c_cnt, h_cnt, o_cnt = f"{p_cap}anol", n, 2 * n + 2, 1
        else:
            name, c_cnt, h_cnt, o_cnt = f"{p_cap}anoic acid", n, 2 * n, 2
        mm = _molar_mass(c_cnt, h_cnt, o_cnt)
        mass_g = round(r.uniform(4.0, 240.0), 1)
        moles = round(mass_g / mm, 3)
        corr, wrongs = numeric_distractors(
            moles,
            decimals=3,
            unit="mol",
            custom_vals=[round(mm / mass_g, 3), round(moles * 2.0, 3), round(moles * 0.5, 3)],
            allow_negative=False,
        )
        diag = None
        if name in ("Propanoic acid", "Ethanol", "Propane") and r.random() < 0.8:
            diag = {
                "type": "organic_structural",
                "config": {
                    "molecule": name,
                    "series": kind,
                    "title": f"Organic Compound ({name})",
                },
            }
        return add_q(
            "easy",
            "Moles of Organic Samples",
            f"Calculate the number of moles in a ${fmt_num(mass_g, 1)}$ g sample of {name} ($M = {fmt_num(mm, 1)}\\text{{ g/mol}}$, to 3 d.p.).",
            corr,
            wrongs,
            f"$n = \\dfrac{{m}}{{M}} = \\dfrac{{{fmt_num(mass_g, 1)}}}{{{fmt_num(mm, 1)}}} = {corr}$.",
            "Routine Procedures",
            diagram=diag,
        )

    def b_easy_dihalo_iupac(r: random.Random) -> bool:
        chain_len = r.randint(4, 9)
        p1 = r.randint(1, (chain_len - 1) // 2)
        p2 = r.randint(p1 + 1, chain_len - p1)
        halo, h_sym = r.choice([("chloro", "Cl"), ("bromo", "Br"), ("fluoro", "F"), ("iodo", "I")])
        pref = PREFIXES[chain_len]
        ans = f"{p1},{p2}-di{halo}{pref}ane"
        cands = [
            f"{p1},{p2}-{halo}{pref}ane",
            f"{p1 + 1},{p2}-{halo}{pref}ane",
            f"{p1},{p2}-di{halo}{PREFIXES[max(2, chain_len - 1)]}ane",
            f"{p1},{p2}-di{halo}{PREFIXES[min(10, chain_len + 1)]}ane",
            f"{chain_len - p2 + 1},{chain_len - p1 + 1}-di{halo}{pref}ane",
            f"{p1},{p2}-di{'bromo' if halo != 'bromo' else 'chloro'}{pref}ane",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        parts = []
        for idx in range(1, chain_len + 1):
            base_h = 3 if idx in (1, chain_len) else 2
            subs = (1 if idx == p1 else 0) + (1 if idx == p2 else 0)
            rem_h = base_h - subs
            seg = f"CH{rem_h}" if rem_h > 1 else ("CH" if rem_h == 1 else "C")
            if subs:
                seg += h_sym
            parts.append(seg)
        cond_s = "-".join(parts)
        return add_q(
            "easy",
            "IUPAC Nomenclature",
            f"Name the dihaloalkane with condensed formula ${cond_s}$ (substituents numbered from left for lowest locants).",
            corr,
            wrongs,
            f"A {chain_len}-carbon parent chain ({pref}ane) with two {halo} substituents at C-{p1} and C-{p2} is named {corr}.",
            "Routine Procedures",
        )

    def b_easy_mass_from_moles(r: random.Random) -> bool:
        n = r.randint(2, 10)
        kind = r.choice(["alkane", "alkene", "alcohol", "carboxylic_acid"])
        p_cap = PREFIXES[n].capitalize()
        if kind == "alkane":
            name, c_cnt, h_cnt, o_cnt = f"{p_cap}ane", n, 2 * n + 2, 0
        elif kind == "alkene":
            name, c_cnt, h_cnt, o_cnt = f"{p_cap}ene", n, 2 * n, 0
        elif kind == "alcohol":
            name, c_cnt, h_cnt, o_cnt = f"{p_cap}anol", n, 2 * n + 2, 1
        else:
            name, c_cnt, h_cnt, o_cnt = f"{p_cap}anoic acid", n, 2 * n, 2
        mm = _molar_mass(c_cnt, h_cnt, o_cnt)
        moles = round(r.uniform(0.15, 8.50), 2)
        mass_g = round(moles * mm, 2)
        corr, wrongs = numeric_distractors(
            mass_g,
            decimals=2,
            unit="g",
            custom_vals=[round(moles / mm, 4), round(mass_g * 2.0, 2), round(mass_g * 0.5, 2)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Mass from Moles",
            f"Calculate the mass in grams (to 2 d.p.) of ${fmt_num(moles, 2)}$ mol of {name} ($M = {fmt_num(mm, 1)}\\text{{ g/mol}}$).",
            corr,
            wrongs,
            f"$m = nM = {fmt_num(moles, 2)} \\times {fmt_num(mm, 1)} = {corr}$.",
            "Routine Procedures",
        )

    # ---------------- MEDIUM ----------------
    def b_med_pct_carbon(r: random.Random) -> bool:
        n = r.randint(2, 10)
        kind = r.choice(["alkane", "alkene", "alcohol", "carboxylic acid"])
        p_cap = PREFIXES[n].capitalize()
        if kind == "alkane":
            name, h_cnt, o_cnt = f"{p_cap}ane", 2 * n + 2, 0
        elif kind == "alkene":
            name, h_cnt, o_cnt = f"{p_cap}ene", 2 * n, 0
        elif kind == "alcohol":
            name, h_cnt, o_cnt = f"{p_cap}anol", 2 * n + 2, 1
        else:
            name, h_cnt, o_cnt = f"{p_cap}anoic acid", 2 * n, 2
        mm = _molar_mass(n, h_cnt, o_cnt)
        pct_c = round(((n * 12.0) / mm) * 100.0, 2)
        corr, wrongs = numeric_distractors(
            pct_c,
            decimals=2,
            unit="%",
            custom_vals=[round(100.0 - pct_c, 2), round((h_cnt / mm) * 100.0, 2), round(pct_c * 0.5, 2)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Percentage Composition",
            f"Calculate the percentage mass of carbon in {name} (correct to 2 d.p., $C = 12$, $H = 1$, $O = 16$).",
            corr,
            wrongs,
            f"$M = {fmt_num(mm, 1)}$ g/mol; carbon mass $= {12*n}$ g/mol. $\\%C = ({12*n}/{fmt_num(mm, 1)}) \\times 100 = {corr}$.",
            "Routine Procedures",
        )

    def b_med_branched_alkane_iupac(r: random.Random) -> bool:
        # Unambiguous chain with branch: e.g. CH3-(CH2)... with CH3 branch closer to left end
        chain_len = r.randint(5, 9)
        b_pos = r.randint(2, (chain_len - 1) // 2)
        b_kind = r.choice(["methyl", "ethyl"]) if (b_pos >= 3 and chain_len >= 6) else "methyl"
        b_formula = "CH3" if b_kind == "methyl" else "CH2CH3"
        pref = PREFIXES[chain_len]
        ans = f"{b_pos}-{b_kind}{pref}ane"
        wrong_pos = chain_len - b_pos + 1
        cands = [
            f"{wrong_pos}-{b_kind}{pref}ane",
            f"{b_pos + 1}-{b_kind}{pref}ane",
            f"{b_pos}-{b_kind}{PREFIXES[chain_len - 1]}ane",
            f"{b_pos}-{b_kind}{PREFIXES[chain_len + 1]}ane",
            f"{b_pos}-{'ethyl' if b_kind == 'methyl' else 'methyl'}{pref}ane",
            f"{b_pos}-{b_kind}{pref}ene",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        parts = []
        for idx in range(1, chain_len + 1):
            if idx in (1, chain_len):
                parts.append("CH3")
            elif idx == b_pos:
                parts.append(f"CH({b_formula})")
            else:
                parts.append("CH2")
        cond_s = "-".join(parts)
        return add_q(
            "medium",
            "Branched IUPAC Naming",
            f"Give the correct IUPAC name for the branched hydrocarbon: ${cond_s}$.",
            corr,
            wrongs,
            f"Longest chain is {chain_len} carbons ({pref}ane); numbering from the nearer end puts the {b_kind} branch at C-{b_pos}: {corr}.",
            "Routine Procedures",
        )

    def b_med_ester_molar_mass_diagram(r: random.Random) -> bool:
        alc_n = r.randint(1, 7)
        acid_n = r.randint(1, 7)
        c_tot = alc_n + acid_n
        h_tot = 2 * c_tot
        mm = _molar_mass(c_tot, h_tot, 2)
        ester_name = f"{ALKYL_ROOTS[alc_n]} {ACID_ROOTS[acid_n]}"
        corr, wrongs = numeric_distractors(
            mm,
            decimals=1,
            unit="g/mol",
            custom_vals=[round(mm + 18.0, 1), round(mm - 14.0, 1), round(mm + 14.0, 1)],
            allow_negative=False,
        )
        diag = None
        if r.random() < 0.25:
            diag = {
                "type": "esterification_reaction",
                "config": {
                    "acid": ACID_NAMES[acid_n],
                    "alcohol": ALCOHOL_NAMES[alc_n],
                    "ester": ester_name,
                    "title": "Acid + Alcohol Esterification",
                },
            }
        return add_q(
            "medium",
            "Esters & Molar Mass",
            f"Calculate the molar mass of the ester {ester_name} formed from {ALCOHOL_NAMES[alc_n]} and {ACID_NAMES[acid_n]} ($C = 12$, $H = 1$, $O = 16$).",
            corr,
            wrongs,
            f"{ester_name} has formula $\\text{{C}}_{{{c_tot}}}\\text{{H}}_{{{h_tot}}}\\text{{O}}_2$, giving $M = {corr}$.",
            "Routine Procedures",
            diagram=diag,
        )

    def b_med_hydrolysis_products(r: random.Random) -> bool:
        alc_n = r.randint(1, 7)
        acid_n = r.randint(1, 7)
        ester_name = f"{ALKYL_ROOTS[alc_n]} {ACID_ROOTS[acid_n]}"
        ans = f"{ALCOHOL_NAMES[alc_n]} and {ACID_NAMES[acid_n]}"
        cands = [
            f"{ALCOHOL_NAMES[acid_n]} and {ACID_NAMES[alc_n]}",
            f"{ALCOHOL_NAMES[alc_n + 1]} and {ACID_NAMES[acid_n]}",
            f"{ALCOHOL_NAMES[alc_n]} and {ACID_NAMES[acid_n + 1]}",
            f"{ALCOHOL_NAMES[max(1, alc_n - 1)]} and {ACID_NAMES[acid_n]}",
            f"{ALCOHOL_NAMES[alc_n]} and {ACID_NAMES[max(1, acid_n - 1)]}",
            f"{PREFIXES[alc_n].capitalize()}ane and {ACID_NAMES[acid_n]}",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "medium",
            "Ester Hydrolysis",
            f"When {ester_name} undergoes acid hydrolysis with excess water, which alcohol and carboxylic acid are formed?",
            corr,
            wrongs,
            f"Breaking the ester linkage restores the parent alcohol ({ALCOHOL_NAMES[alc_n]}) and carboxylic acid ({ACID_NAMES[acid_n]}).",
            "Routine Procedures",
        )

    def b_med_sample_carbon_mass(r: random.Random) -> bool:
        n = r.randint(2, 9)
        kind = r.choice(["alkane", "alkene", "alcohol", "carboxylic_acid"])
        p_cap = PREFIXES[n].capitalize()
        if kind == "alkane":
            name, h_cnt, o_cnt = f"{p_cap}ane", 2 * n + 2, 0
        elif kind == "alkene":
            name, h_cnt, o_cnt = f"{p_cap}ene", 2 * n, 0
        elif kind == "alcohol":
            name, h_cnt, o_cnt = f"{p_cap}anol", 2 * n + 2, 1
        else:
            name, h_cnt, o_cnt = f"{p_cap}anoic acid", 2 * n, 2
        mm = _molar_mass(n, h_cnt, o_cnt)
        sample_g = round(r.uniform(8.0, 220.0), 1)
        mass_c = round(sample_g * ((12.0 * n) / mm), 2)
        corr, wrongs = numeric_distractors(
            mass_c,
            decimals=2,
            unit="g",
            custom_vals=[round(sample_g - mass_c, 2), round(sample_g * (h_cnt / mm), 2), round(mass_c * 0.5, 2)],
            allow_negative=False,
        )
        diag = None
        if name in ("Propanoic acid", "Ethanol", "Propane") and r.random() < 0.7:
            diag = {
                "type": "organic_structural",
                "config": {
                    "molecule": name,
                    "series": kind,
                    "title": f"Structural Formula ({name})",
                },
            }
        return add_q(
            "medium",
            "Organic Mass Composition",
            f"Calculate the mass of elemental carbon (in grams, to 2 d.p.) contained in ${fmt_num(sample_g, 1)}$ g of {name} ($C = 12$, $H = 1$, $O = 16$).",
            corr,
            wrongs,
            f"$m_C = {fmt_num(sample_g, 1)} \\times \\dfrac{{{12*n}}}{{{fmt_num(mm, 1)}}} = {corr}$.",
            "Routine Procedures",
            diagram=diag,
        )

    def b_med_ester_yield_stoich(r: random.Random) -> bool:
        alc_n = r.randint(1, 7)
        acid_n = r.randint(1, 7)
        alc = ALCOHOL_NAMES[alc_n]
        acid = ACID_NAMES[acid_n]
        ester_name = f"{ALKYL_ROOTS[alc_n]} {ACID_ROOTS[acid_n]}"
        mm_alc = _molar_mass(alc_n, 2 * alc_n + 2, 1)
        mm_est = _molar_mass(alc_n + acid_n, 2 * (alc_n + acid_n), 2)
        m_alc_g = round(r.uniform(5.0, 95.0), 1)
        m_est_g = round((m_alc_g / mm_alc) * mm_est, 2)
        corr, wrongs = numeric_distractors(
            m_est_g,
            decimals=2,
            unit="g",
            custom_vals=[round(m_alc_g + 18.0, 2), round((m_alc_g / mm_est) * mm_alc, 2), round(m_est_g * 0.5, 2)],
            allow_negative=False,
        )
        diag = None
        if r.random() < 0.50:
            diag = {
                "type": "esterification_reaction",
                "config": {
                    "acid": acid,
                    "alcohol": alc,
                    "ester": ester_name,
                    "title": "Acid + Alcohol Esterification",
                },
            }
        return add_q(
            "medium",
            "Esterification Stoichiometry",
            f"When ${fmt_num(m_alc_g, 1)}$ g of {alc} ($M = {fmt_num(mm_alc, 1)}\\text{{ g/mol}}$) reacts completely with excess {acid}, calculate the theoretical mass of {ester_name} ($M = {fmt_num(mm_est, 1)}\\text{{ g/mol}}$) formed (to 2 d.p.).",
            corr,
            wrongs,
            f"1:1 molar ratio gives $n = {fmt_num(m_alc_g/mm_alc, 3)}$ mol, so $m(\\text{{ester}}) = n \\times {fmt_num(mm_est, 1)} = {corr}$.",
            "Complex Procedures",
            diagram=diag,
        )

    # ---------------- HARD ----------------
    def b_hard_combustion_co2_mass(r: random.Random) -> bool:
        # Complete combustion of mass_g grams of alkane CnH(2n+2) -> find mass of CO2 produced
        n = r.randint(2, 9)
        mass_g = round(r.uniform(8.0, 95.0), 1)
        mm_alk = _molar_mass(n, 2 * n + 2, 0)
        n_alk = mass_g / mm_alk
        n_co2 = n * n_alk
        m_co2 = round(n_co2 * 44.0, 2)
        wrong_no_n = round(n_alk * 44.0, 2)
        corr, wrongs = numeric_distractors(
            m_co2,
            decimals=2,
            unit="g",
            custom_vals=[wrong_no_n, round(m_co2 * 0.5, 2), round(n_co2 * 18.0, 2)],
            allow_negative=False,
        )
        name = f"{PREFIXES[n].capitalize()}ane"
        return add_q(
            "hard",
            "Combustion Stoichiometry",
            f"Calculate the mass of carbon dioxide ($\\text{{CO}}_2$, $M = 44\\text{{ g/mol}}$) produced by the complete combustion of ${fmt_num(mass_g, 1)}$ g of {name} ($\\text{{C}}_{{{n}}}\\text{{H}}_{{{2*n+2}}}$) in excess oxygen (to 2 d.p.).",
            corr,
            wrongs,
            f"$n(\\text{{{name}}}) = {fmt_num(mass_g, 1)}/{fmt_num(mm_alk, 1)} = {fmt_num(n_alk, 3)}$ mol. Each mol gives {n} mol $\\text{{CO}}_2$, so $m(\\text{{CO}}_2) = {corr}$.",
            "Problem Solving",
        )

    def b_hard_combustion_o2_ratio(r: random.Random) -> bool:
        n = r.randint(2, 10)
        series = r.choice(["alkane", "alkene", "alcohol"])
        moles_fuel = round(r.uniform(1.5, 8.5), 1)
        if series == "alkane":
            name, o2_per_mol = f"{PREFIXES[n].capitalize()}ane", (3 * n + 1) / 2.0
        elif series == "alkene":
            name, o2_per_mol = f"{PREFIXES[n].capitalize()}ene", (3 * n) / 2.0
        else:
            name, o2_per_mol = f"{PREFIXES[n].capitalize()}anol", (3 * n) / 2.0
        o2_needed = round(moles_fuel * o2_per_mol, 2)
        corr, wrongs = numeric_distractors(
            o2_needed,
            decimals=2,
            unit="mol",
            custom_vals=[round(moles_fuel * n, 2), round(o2_needed * 2.0, 2), round(o2_needed * 0.5, 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Combustion Stoichiometry",
            f"How many moles of oxygen gas ($\\text{{O}}_2$) are required for the complete combustion of ${fmt_num(moles_fuel, 1)}$ mol of {name}?",
            corr,
            wrongs,
            f"Balancing $\\text{{{name}}} + \\text{{O}}_2 \\rightarrow \\text{{CO}}_2 + \\text{{H}}_2\\text{{O}}$ requires {fmt_num(o2_per_mol, 2)} mol $\\text{{O}}_2$ per mole of fuel, giving {corr}.",
            "Complex Procedures",
        )

    def b_hard_imf_boiling_comparison(r: random.Random) -> bool:
        n = r.randint(2, 6)
        alk = f"{PREFIXES[n].capitalize()}ane"
        alc = f"{PREFIXES[n].capitalize()}anol"
        acid = f"{PREFIXES[n].capitalize()}anoic acid"
        ket = f"{PREFIXES[max(3, n)].capitalize()}anone" if n >= 3 else "Propanone"
        if r.random() < 0.5:
            ans = f"{acid} forming hydrogen-bonded dimers"
            q_txt = f"Which compound among {alk}, {ket}, {alc}, and {acid} has the highest boiling point due to forming hydrogen-bonded dimers?"
            exp = f"{acid} forms two strong hydrogen bonds per dimer pair, raising its boiling point above alcohols, ketones, and alkanes."
        else:
            ans = f"{alk} with weak London dispersion forces"
            q_txt = f"Which of the following compounds has the lowest boiling point: {alk}, {ket}, {alc}, or {acid}?"
            exp = f"{alk} is non-polar and experiences only weak London dispersion forces, giving the lowest boiling point."
        cands = [
            f"{acid} forming hydrogen-bonded dimers",
            f"{alk} with weak London dispersion forces",
            f"{alc} with single OH hydrogen bonding",
            f"{ket} with dipole-dipole forces only",
            f"{PREFIXES[n].capitalize()}ene with pi-bond dispersion forces",
            "All four have identical boiling points",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q("hard", "Intermolecular Forces", q_txt, corr, wrongs, exp, "Complex Procedures")

    builders = {
        "easy": [
            b_easy_sample_moles,
            b_easy_sample_moles,
            b_easy_sample_moles,
            b_easy_mass_from_moles,
            b_easy_mass_from_moles,
            b_easy_mass_from_moles,
            b_easy_dihalo_iupac,
            b_easy_molecular_formula,
            b_easy_haloalkane_iupac,
            b_easy_molar_mass_diagram,
            b_easy_ester_name,
        ],
        "medium": [
            b_med_sample_carbon_mass,
            b_med_sample_carbon_mass,
            b_med_sample_carbon_mass,
            b_med_sample_carbon_mass,
            b_med_ester_yield_stoich,
            b_med_ester_yield_stoich,
            b_med_ester_yield_stoich,
            b_med_ester_yield_stoich,
            b_med_pct_carbon,
            b_med_branched_alkane_iupac,
            b_med_ester_molar_mass_diagram,
            b_med_hydrolysis_products,
        ],
        "hard": [b_hard_combustion_co2_mass, b_hard_combustion_o2_ratio, b_hard_imf_boiling_comparison],
    }

    run_balanced_builders(builders, targets, counts, rng)
    return questions


def main() -> None:
    qs = generate()
    out_file = os.path.join(_HERE, "paper2_organic_chemistry.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(qs)} Tech Sci Organic Chemistry questions -> {out_file}")


if __name__ == "__main__":
    main()
