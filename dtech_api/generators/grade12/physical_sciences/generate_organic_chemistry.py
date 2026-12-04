"""Grade 12 Physical Sciences (Paper 2) — Organic Chemistry generator."""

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

TOPIC_LABEL = "Organic Chemistry"

PREFIXES = {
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
    11: "undec",
    12: "dodec",
}
ALKYL = {1: "methyl", 2: "ethyl", 3: "propyl", 4: "butyl", 5: "pentyl", 6: "hexyl", 7: "heptyl", 8: "octyl"}


def _ester_name(alc_n: int, acid_n: int) -> str:
    return f"{ALKYL[alc_n]} {PREFIXES[acid_n]}anoate"


def _molar_mass(c: int, h: int, o: int = 0, br: int = 0, cl: int = 0) -> float:
    return (
        c * MOLAR_MASSES["C"]
        + h * MOLAR_MASSES["H"]
        + o * MOLAR_MASSES["O"]
        + br * 80.0
        + cl * MOLAR_MASSES["Cl"]
    )


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 2")

    # ---------------- EASY ----------------
    def b_easy_series_formula(r: random.Random) -> bool:
        series_info = [
            ("alkane", r"C_nH_{2n+2}", lambda n: (n, 2 * n + 2, 0), "saturated C-C single bonds", range(2, 11)),
            ("alkene", r"C_nH_{2n}", lambda n: (n, 2 * n, 0), "C=C carbon-carbon double bond", range(2, 11)),
            ("alkyne", r"C_nH_{2n-2}", lambda n: (n, 2 * n - 2, 0), "C≡C carbon-carbon triple bond", range(2, 11)),
            ("alcohol", r"C_nH_{2n+1}OH", lambda n: (n, 2 * n + 2, 1), "hydroxyl (-OH) functional group", range(1, 10)),
            ("carboxylic acid", r"C_nH_{2n}O_2", lambda n: (n, 2 * n, 2), "carboxyl (-COOH) functional group", range(1, 10)),
            ("aldehyde", r"C_nH_{2n}O", lambda n: (n, 2 * n, 1), "terminal formyl (-CHO) carbonyl group", range(1, 10)),
            ("ketone", r"C_nH_{2n}O", lambda n: (n, 2 * n, 1), "internal carbonyl (-CO-) group", range(3, 10)),
        ]
        s_name, gen_f, fn, desc, n_rng = r.choice(series_info)
        n = r.choice(list(n_rng))
        c_cnt, h_cnt, o_cnt = fn(n)
        fmt_f = f"$\\text{{C}}_{{{c_cnt}}}\\text{{H}}_{{{h_cnt}}}$" + ("" if o_cnt == 0 else (r"\text{O}" if o_cnt == 1 else f"\\text{{O}}_{{{o_cnt}}}"))
        if r.random() < 0.65:
            q = (
                f"Determine the molecular formula of the unbranched {s_name} containing $n = {n}$ carbon atoms "
                f"(general formula ${gen_f}$)."
            )
            cands = [
                f"$\\text{{C}}_{{{c_cnt}}}\\text{{H}}_{{{h_cnt + 2}}}$" + ("" if o_cnt == 0 else (r"\text{O}" if o_cnt == 1 else f"\\text{{O}}_{{{o_cnt}}}")),
                f"$\\text{{C}}_{{{c_cnt}}}\\text{{H}}_{{{max(2, h_cnt - 2)}}}$" + ("" if o_cnt == 0 else (r"\text{O}" if o_cnt == 1 else f"\\text{{O}}_{{{o_cnt}}}")),
                f"$\\text{{C}}_{{{c_cnt + 1}}}\\text{{H}}_{{{h_cnt}}}$" + ("" if o_cnt == 0 else (r"\text{O}" if o_cnt == 1 else f"\\text{{O}}_{{{o_cnt}}}")),
                f"$\\text{{C}}_{{{c_cnt}}}\\text{{H}}_{{{h_cnt + 1}}}$" + ("" if o_cnt == 0 else (r"\text{O}" if o_cnt == 1 else f"\\text{{O}}_{{{o_cnt}}}")),
                f"$\\text{{C}}_{{{c_cnt}}}\\text{{H}}_{{{h_cnt}}}\\text{{O}}_{{{o_cnt + 1}}}$",
                f"$\\text{{C}}_{{{max(1, c_cnt - 1)}}}\\text{{H}}_{{{h_cnt}}}$",
            ]
            wrongs = [w for w in dict.fromkeys(cands) if w != fmt_f][:6]
            exp = f"Substituting $n = {n}$ into ${gen_f}$ gives {fmt_f}."
            diag = {"type": "organic_structural", "config": {"series": s_name.replace(" ", "_"), "hide_labels": True}} if (s_name in ("alkene", "alcohol", "carboxylic acid", "aldehyde", "ketone") and r.random() < 0.35) else None
            return add_q("easy", "Homologous Series Formulas", q, fmt_f, wrongs, exp, "Knowledge / Comprehension", diag)

        name_map = {
            "alkane": f"{PREFIXES[n]}ane",
            "alkene": f"{PREFIXES[n]}-1-ene" if n >= 4 else f"{PREFIXES[n]}ene",
            "alkyne": f"{PREFIXES[n]}-1-yne" if n >= 4 else f"{PREFIXES[n]}yne",
            "alcohol": f"{PREFIXES[n]}an-1-ol" if n >= 3 else f"{PREFIXES[n]}anol",
            "carboxylic acid": f"{PREFIXES[n]}anoic acid",
            "aldehyde": f"{PREFIXES[n]}anal",
            "ketone": f"{PREFIXES[n]}an-2-one",
        }
        ex_name = name_map[s_name]
        q = f"To which homologous series does the compound {ex_name} (with a {desc}) belong?"
        all_s = ["Alkane", "Alkene", "Alkyne", "Alcohol", "Carboxylic acid", "Aldehyde", "Ketone", "Ester"]
        corr = s_name.capitalize()
        wrongs = [x for x in all_s if x != corr][:6]
        exp = f"{ex_name} belongs to the {s_name} homologous series."
        return add_q("easy", "Homologous Series Classification", q, corr, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_molar_mass_mol(r: random.Random) -> bool:
        fam = r.choice(["alkane", "alkene", "alkyne", "alcohol", "carboxylic_acid", "haloalkane", "ester"])
        n = r.randint(2, 10)
        br_n, cl_n = 0, 0
        if fam == "alkane":
            c, h, o = n, 2 * n + 2, 0
            name = f"{PREFIXES[n]}ane"
        elif fam == "alkene":
            c, h, o = n, 2 * n, 0
            name = f"{PREFIXES[n]}-1-ene" if n >= 4 else f"{PREFIXES[n]}ene"
        elif fam == "alkyne":
            c, h, o = n, 2 * n - 2, 0
            name = f"{PREFIXES[n]}-1-yne" if n >= 4 else f"{PREFIXES[n]}yne"
        elif fam == "alcohol":
            c, h, o = n, 2 * n + 2, 1
            name = f"{PREFIXES[n]}an-1-ol" if n >= 3 else f"{PREFIXES[n]}anol"
        elif fam == "carboxylic_acid":
            c, h, o = n, 2 * n, 2
            name = f"{PREFIXES[n]}anoic acid"
        elif fam == "ester":
            alc_n = r.randint(1, min(6, n - 1))
            acid_n = min(8, max(1, n - alc_n))
            c, h, o = alc_n + acid_n, 2 * (alc_n + acid_n), 2
            name = _ester_name(alc_n, acid_n)
        else:
            hal = r.choice(["bromo", "chloro"])
            cnt = r.choice([1, 2])
            c, h, o = n, 2 * n + 2 - cnt, 0
            br_n = cnt if hal == "bromo" else 0
            cl_n = cnt if hal == "chloro" else 0
            pref = f"1-{hal}" if cnt == 1 else f"1,2-di{hal}"
            name = f"{pref}{PREFIXES[n]}ane"
        mm = _molar_mass(c, h, o, br_n, cl_n)
        mass_g = round(r.uniform(8.0, 125.0), 1)
        moles = mass_g / mm
        diag = None
        if fam in ("alkene", "alcohol", "carboxylic_acid", "haloalkane", "ester") and r.random() < 0.25:
            diag = {"type": "organic_structural", "config": {"molecule": name.capitalize(), "series": fam, "hide_labels": True}}
        if r.random() < 0.25:
            ans, wrongs = phys_numeric_distractors(
                mm, unit=r"\text{ g}\cdot\text{mol}^{-1}", decimals=1,
                custom_vals=[mm + 16.0, max(12.0, mm - 14.0), mm + 2.0, max(10.0, mm - 2.0)],
            )
            q = f"Determine the molar mass of {name} ($\\text{{C}}_{{{c}}}\\text{{H}}_{{{h}}}$" + ("" if o == 0 else (r"\text{O}" if o == 1 else f"\\text{{O}}_{{{o}}}")) + (f"\\text{{Br}}_{{{br_n}}}" if br_n else "") + (f"\\text{{Cl}}_{{{cl_n}}}" if cl_n else "") + ")."
            exp = f"$M = {c}(12) + {h}(1) + {o}(16) + {br_n}(80) + {cl_n}(35.5) = {mm:.1f}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$."
        elif r.random() < 0.55:
            n_mol = round(r.uniform(0.15, 4.85), 2)
            m_req = n_mol * mm
            ans, wrongs = phys_numeric_distractors(
                m_req, unit=r"\text{ g}", decimals=2,
                custom_vals=[n_mol / mm, mm / n_mol, m_req * 0.5, m_req * 2.0],
            )
            q = f"Calculate the mass in grams of ${n_mol:.2f}\\text{{ mol}}$ of pure {name} ($M = {mm:.1f}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$)."
            exp = f"$m = n M = ({n_mol:.2f})({mm:.1f}) = {m_req:.2f}\\text{{ g}}$."
        else:
            ans, wrongs = phys_numeric_distractors(
                moles, unit=r"\text{ mol}", decimals=3,
                custom_vals=[mass_g * mm, mm / mass_g, moles * 2.0, moles * 0.5],
            )
            q = f"Calculate the number of moles present in a ${mass_g:.1f}\\text{{ g}}$ sample of pure {name} ($M = {mm:.1f}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$)."
            exp = f"$n = \\frac{{m}}{{M}} = \\frac{{{mass_g:.1f}}}{{{mm:.1f}}} = {moles:.3f}\\text{{ mol}}$."
        return add_q("easy", "Organic Molar Mass and Moles", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_easy_ester_name(r: random.Random) -> bool:
        alc_n = r.randint(1, 8)
        acid_n = r.randint(1, 8)
        alc_name = f"{PREFIXES[alc_n]}an-1-ol" if alc_n >= 3 else f"{PREFIXES[alc_n]}anol"
        acid_name = f"{PREFIXES[acid_n]}anoic acid"
        ester = _ester_name(alc_n, acid_n)
        cands = [
            _ester_name(acid_n, alc_n),
            f"{ALKYL[alc_n]} {PREFIXES[max(1, acid_n - 1 if acid_n > 1 else 2)]}anoate",
            f"{PREFIXES[alc_n]}yl {PREFIXES[acid_n]}anoic acid",
            f"{ALKYL[min(8, alc_n + 1)]} {PREFIXES[acid_n]}anoate",
            f"{ALKYL[alc_n]} {PREFIXES[min(8, acid_n + 1)]}anoate",
            f"{PREFIXES[acid_n]}an-1-yl {PREFIXES[alc_n]}anoate",
        ]
        wrongs = [w.capitalize() for w in dict.fromkeys(cands) if w.lower() != ester.lower()][:6]
        if len(wrongs) < 5:
            return False
        diag = {
            "type": "esterification_reaction",
            "config": {"acid": acid_name.capitalize(), "alcohol": alc_name.capitalize(), "hide_ester": True, "hide_catalyst": False},
        } if r.random() < 0.35 else None
        temp_c = r.randint(55, 85)
        q = (
            f"When {alc_name} and {acid_name} are heated together at ${temp_c}^\\circ\\text{{C}}$ with a few drops of concentrated $\\text{{H}}_2\\text{{SO}}_4$, "
            f"what is the IUPAC name of the ester formed?"
        )
        exp = f"Alkyl group from {alc_name} ({ALKYL[alc_n]}) + carboxylate from {acid_name} ({PREFIXES[acid_n]}anoate) yields {ester.capitalize()}."
        return add_q("easy", "Ester Nomenclature", q, ester.capitalize(), wrongs, exp, "Knowledge / Comprehension", diag)

    def b_easy_branched_halo_alkane(r: random.Random) -> bool:
        n = r.randint(4, 9)
        pos_m = r.randint(2, n // 2 + 1)
        if pos_m >= n:
            pos_m = n - 1
        hal_sym, hal_pref = r.choice([("Br", "bromo"), ("Cl", "chloro")])
        pos_h = r.randint(1, n)
        if pos_h == 1 or pos_h == n:
            pos_h = 1
        elif pos_h > n // 2:
            pos_h = n + 1 - pos_h
        if pos_h == pos_m and pos_h > 1:
            corr = f"{pos_h}-{hal_pref}-{pos_m}-methyl{PREFIXES[n]}ane"
        else:
            # Lowest locant from left if pos_h=1
            corr = f"{pos_h}-{hal_pref}-{pos_m}-methyl{PREFIXES[n]}ane"
        wrongs = [
            f"{pos_m}-methyl-{pos_h}-{hal_pref}{PREFIXES[n]}ane",
            f"{n + 1 - pos_h}-{hal_pref}-{n + 1 - pos_m}-methyl{PREFIXES[n]}ane",
            f"{pos_h}-{hal_pref}-{pos_m}-methyl{PREFIXES[n - 1]}ane",
            f"{pos_h}-{hal_pref}-{pos_m}-methyl{PREFIXES[n + 1]}ane",
            f"{pos_h}-{'chloro' if hal_pref == 'bromo' else 'bromo'}-{pos_m}-methyl{PREFIXES[n]}ane",
            f"{pos_h}-{hal_pref}-{pos_m}-ethyl{PREFIXES[n]}ane",
        ]
        wrongs = [w for w in dict.fromkeys(wrongs) if w != corr][:6]
        if len(wrongs) < 5:
            return False
        q = (
            f"Name the haloalkane consisting of a {n}-carbon main chain with a $-{hal_sym}$ atom on carbon-{pos_h} "
            f"and a $-\\text{{CH}}_3$ branch on carbon-{pos_m} (numbered for lowest locants)."
        )
        exp = f"Numbering gives locants ({pos_h}, {pos_m}) and substituents are ordered alphabetically: {corr}."
        return add_q("easy", "Haloalkane Nomenclature", q, corr, wrongs, exp, "Knowledge / Comprehension")

    # ---------------- MEDIUM ----------------
    def b_med_multi_branched_iupac(r: random.Random) -> bool:
        chain_len = r.randint(5, 10)
        root = PREFIXES[chain_len]
        variant = r.choice(["dimethyl_alkane", "chloro_bromo_alkane", "alcohol_branch", "alkene_branch", "acid_branch"])
        if variant == "dimethyl_alkane":
            p1 = r.randint(2, chain_len // 2)
            p2 = r.randint(p1, chain_len - 1)
            corr = f"{p1},{p2}-dimethyl{root}ane"
            r1 = chain_len + 1 - p2
            r2 = chain_len + 1 - p1
            wrongs = [
                f"{r1},{r2}-dimethyl{root}ane" if (r1, r2) != (p1, p2) else f"{p1},{min(chain_len - 1, p2 + 1)}-dimethyl{root}ane",
                f"{p1},{p2}-methyl{root}ane",
                f"{p1},{p2}-dimethyl{PREFIXES[chain_len - 1]}ane",
                f"{p1},{p2}-dimethyl{PREFIXES[chain_len + 1]}ane",
                f"{p1}-ethyl-{p2}-methyl{root}ane",
            ]
            desc = f"a {chain_len}-carbon alkane backbone with two methyl branches on C-{p1} and C-{p2}"
        elif variant == "chloro_bromo_alkane":
            p_br = r.randint(2, chain_len - 2)
            p_cl = r.randint(p_br + 1, chain_len - 1)
            if p_br + p_cl > chain_len + 1:
                p_br, p_cl = chain_len + 1 - p_cl, chain_len + 1 - p_br
            corr = f"{p_br}-bromo-{p_cl}-chloro{root}ane"
            wrongs = [
                f"{p_cl}-chloro-{p_br}-bromo{root}ane",
                f"{chain_len + 1 - p_br}-bromo-{chain_len + 1 - p_cl}-chloro{root}ane",
                f"{p_br}-bromo-{p_cl}-chloro{PREFIXES[chain_len - 1]}ane",
                f"{p_br}-bromo-{p_cl}-chloro{PREFIXES[chain_len + 1]}ane",
                f"{p_cl}-bromo-{p_br}-chloro{root}ane",
            ]
            desc = f"a {chain_len}-carbon alkane backbone bearing a bromo substituent at C-{p_br} and a chloro substituent at C-{p_cl}"
        elif variant == "alcohol_branch":
            oh_pos = r.choice([1, 2])
            me_pos = r.randint(oh_pos + 1, chain_len - 1)
            sub = r.choice(["methyl", "bromo", "chloro"])
            corr = f"{me_pos}-{sub}{root}an-{oh_pos}-ol"
            wrongs = [
                f"{chain_len + 1 - me_pos}-{sub}{root}an-{chain_len + 1 - oh_pos}-ol",
                f"{oh_pos}-hydroxy-{me_pos}-{sub}{root}ane",
                f"{me_pos}-{sub}{PREFIXES[chain_len - 1]}an-{oh_pos}-ol",
                f"{me_pos}-{sub}{root}an-{oh_pos}-one",
                f"{me_pos}-ethyl{root}an-{oh_pos}-ol",
            ]
            desc = f"a {chain_len}-carbon alcohol with $-\\text{{OH}}$ on C-{oh_pos} and a {sub} substituent on C-{me_pos}"
        elif variant == "alkene_branch":
            db_pos = r.choice([1, 2])
            me_pos = r.randint(db_pos + 2 if db_pos == 1 else 3, chain_len - 1)
            sub = r.choice(["methyl", "bromo", "chloro"])
            corr = f"{me_pos}-{sub}{root}-{db_pos}-ene"
            wrongs = [
                f"{chain_len + 1 - me_pos}-{sub}{root}-{chain_len - db_pos}-ene",
                f"{me_pos}-{sub}{root}ane",
                f"{me_pos}-{sub}{PREFIXES[chain_len - 1]}-{db_pos}-ene",
                f"{db_pos}-{sub}{root}-{me_pos}-ene",
                f"{me_pos}-ethyl{root}-{db_pos}-ene",
            ]
            desc = f"a {chain_len}-carbon alkene with the C=C bond starting at C-{db_pos} and a {sub} group at C-{me_pos}"
        else:
            me_pos = r.randint(2, chain_len - 1)
            sub = r.choice(["methyl", "bromo", "chloro"])
            corr = f"{me_pos}-{sub}{root}anoic acid"
            wrongs = [
                f"{chain_len + 1 - me_pos}-{sub}{root}anoic acid",
                f"{me_pos}-{sub}{root}anal",
                f"{me_pos}-{sub}{PREFIXES[chain_len - 1]}anoic acid",
                f"{me_pos}-{sub}{root}anoate",
                f"{me_pos}-ethyl{root}anoic acid",
            ]
            desc = f"a {chain_len}-carbon carboxylic acid (C-1 at $-\\text{{COOH}}$) with a {sub} group on C-{me_pos}"

        wrongs = [w for w in dict.fromkeys(wrongs) if w != corr][:6]
        if len(wrongs) < 5:
            return False
        q = f"Give the IUPAC name of the compound having {desc}."
        exp = f"Numbering from the end giving the principal functional group (or first substituent) the lowest locants yields {corr}."
        return add_q("medium", "Branched IUPAC Nomenclature", q, corr, wrongs, exp, "Routine Procedures")

    def b_med_percent_comp(r: random.Random) -> bool:
        fam = r.choice(["alkane", "alkene", "alcohol", "acid", "ester", "haloalkane"])
        n = r.randint(2, 10)
        br_n, cl_n = 0, 0
        if fam == "alkane":
            c, h, o = n, 2 * n + 2, 0
            name = f"{PREFIXES[n]}ane"
        elif fam == "alkene":
            c, h, o = n, 2 * n, 0
            name = f"{PREFIXES[n]}-1-ene" if n >= 4 else f"{PREFIXES[n]}ene"
        elif fam == "alcohol":
            c, h, o = n, 2 * n + 2, 1
            name = f"{PREFIXES[n]}an-1-ol" if n >= 3 else f"{PREFIXES[n]}anol"
        elif fam == "acid":
            c, h, o = n, 2 * n, 2
            name = f"{PREFIXES[n]}anoic acid"
        elif fam == "ester":
            alc_n = r.randint(1, min(6, n - 1))
            acid_n = max(1, min(6, n - alc_n))
            c, h, o = alc_n + acid_n, 2 * (alc_n + acid_n), 2
            name = _ester_name(alc_n, acid_n)
        else:
            hal = r.choice(["bromo", "chloro"])
            c, h, o = n, 2 * n + 1, 0
            br_n = 1 if hal == "bromo" else 0
            cl_n = 1 if hal == "chloro" else 0
            name = f"1-{hal}{PREFIXES[n]}ane"
        mm = _molar_mass(c, h, o, br_n, cl_n)
        elem = r.choice(["C", "H"] if o == 0 else ["C", "O", "H"])
        elem_m = {"C": c * 12.0, "H": h * 1.0, "O": o * 16.0}[elem]
        pct = (elem_m / mm) * 100.0
        e_name = {"C": "carbon", "H": "hydrogen", "O": "oxygen"}[elem]
        if r.random() < 0.72:
            m_sample = round(r.uniform(5.5, 92.5), 1)
            m_elem = m_sample * (elem_m / mm)
            ans, wrongs = phys_numeric_distractors(
                m_elem, unit=r"\text{ g}", decimals=2,
                custom_vals=[m_sample - m_elem, m_sample * (12.0 / mm), m_elem * 0.5, m_elem * 2.0],
            )
            q = f"Calculate the mass of {e_name} contained in a ${m_sample:.1f}\\text{{ g}}$ sample of pure {name} ($M = {mm:.1f}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$)."
            exp = f"$m_{{\\text{{{elem}}}}} = {m_sample:.1f} \\times \\frac{{{elem_m:.1f}}}{{{mm:.1f}}} = {m_elem:.2f}\\text{{ g}}$."
            return add_q("medium", "Elemental Mass in Organic Sample", q, ans, wrongs, exp, "Routine Procedures")
        ans, wrongs = phys_numeric_distractors(
            pct, unit=r"\%", decimals=2,
            custom_vals=[(12.0 / mm) * 100.0, 100.0 - pct, pct * 0.5, min(95.0, pct * 1.35)],
        )
        q = f"Calculate the percentage by mass of {e_name} in pure {name} ($M = {mm:.1f}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$)."
        exp = f"$\\%\\text{{ {elem}}} = \\frac{{{elem_m:.1f}}}{{{mm:.1f}}} \\times 100\\% = {pct:.2f}\\%$."
        return add_q("medium", "Percentage Composition", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_elim_subst_stoich(r: random.Random) -> bool:
        n = r.randint(2, 8)
        m_sub = round(r.uniform(8.0, 78.0), 1)
        if r.random() < 0.5:
            # Dehydration of alcohol -> alkene + H2O
            mm_sub = _molar_mass(n, 2 * n + 2, 1)
            mm_prod = _molar_mass(n, 2 * n, 0)
            sub_name = f"{PREFIXES[n]}an-1-ol" if n >= 3 else f"{PREFIXES[n]}anol"
            prod_name = f"{PREFIXES[n]}-1-ene" if n >= 4 else f"{PREFIXES[n]}ene"
            rxn_desc = "acid-catalysed dehydration (excess conc. $\\text{H}_2\\text{SO}_4$, heat)"
        else:
            # Hydrolysis of 1-bromoalkane -> alcohol
            mm_sub = _molar_mass(n, 2 * n + 1, 0, br=1)
            mm_prod = _molar_mass(n, 2 * n + 2, 1)
            sub_name = f"1-bromo{PREFIXES[n]}ane"
            prod_name = f"{PREFIXES[n]}an-1-ol" if n >= 3 else f"{PREFIXES[n]}anol"
            rxn_desc = "aqueous substitution/hydrolysis (warm dilute $\\text{NaOH}(\\text{aq})$)"
        m_prod = (m_sub / mm_sub) * mm_prod
        ans, wrongs = phys_numeric_distractors(
            m_prod, unit=r"\text{ g}", decimals=2,
            custom_vals=[m_sub, (m_sub / mm_prod) * mm_sub, m_prod * 0.5, m_prod * 2.0],
        )
        q = (
            f"In a complete {rxn_desc}, ${m_sub:.1f}\\text{{ g}}$ of {sub_name} ($M = {mm_sub:.1f}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$) "
            f"converts to {prod_name} ($M = {mm_prod:.1f}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$). "
            f"Calculate the theoretical mass of {prod_name} produced."
        )
        exp = f"$n = \\frac{{{m_sub:.1f}}}{{{mm_sub:.1f}}} = {m_sub/mm_sub:.3f}\\text{{ mol}}$. By 1:1 stoichiometry, $m = {m_sub/mm_sub:.3f} \\times {mm_prod:.1f} = {m_prod:.2f}\\text{{ g}}$."
        return add_q("medium", "Substitution and Elimination Stoichiometry", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_addition_hydration_stoich(r: random.Random) -> bool:
        n = r.randint(2, 8)
        m_alk = round(r.uniform(7.0, 84.0), 1)
        mm_alk = _molar_mass(n, 2 * n, 0)
        rxn = r.choice(["hydrogenation", "bromination", "hydration", "hydrobromination"])
        if rxn == "hydrogenation":
            mm_prod = _molar_mass(n, 2 * n + 2, 0)
            prod_name = f"{PREFIXES[n]}ane"
            reactant = r"\text{H}_2"
        elif rxn == "bromination":
            mm_prod = _molar_mass(n, 2 * n, 0, br=2)
            prod_name = f"1,2-dibromo{PREFIXES[n]}ane"
            reactant = r"\text{Br}_2"
        elif rxn == "hydration":
            mm_prod = _molar_mass(n, 2 * n + 2, 1)
            prod_name = f"{PREFIXES[n]}an-2-ol" if n >= 3 else "ethanol"
            reactant = r"\text{H}_2\text{O}"
        else:
            mm_prod = _molar_mass(n, 2 * n + 1, 0, br=1)
            prod_name = f"2-bromo{PREFIXES[n]}ane" if n >= 3 else "bromoethane"
            reactant = r"\text{HBr}"
        alk_name = f"{PREFIXES[n]}-1-ene" if n >= 4 else f"{PREFIXES[n]}ene"
        m_prod = (m_alk / mm_alk) * mm_prod
        diag = {"type": "organic_structural", "config": {"molecule": alk_name.capitalize(), "series": "alkene", "hide_labels": True}} if r.random() < 0.35 else None
        ans, wrongs = phys_numeric_distractors(
            m_prod, unit=r"\text{ g}", decimals=2,
            custom_vals=[m_alk, (m_alk / mm_prod) * mm_alk, m_prod * 0.5, m_prod * 2.0],
        )
        q = (
            f"In a complete addition reaction ({rxn}), ${m_alk:.1f}\\text{{ g}}$ of {alk_name} ($M = {mm_alk:.1f}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$) "
            f"reacts with excess ${reactant}$ to form {prod_name} ($M = {mm_prod:.1f}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$). "
            f"Calculate the theoretical mass of {prod_name} formed."
        )
        exp = f"$n = \\frac{{{m_alk:.1f}}}{{{mm_alk:.1f}}} = {m_alk/mm_alk:.3f}\\text{{ mol}}$. By 1:1 addition stoichiometry, $m = {m_alk/mm_alk:.3f}\\times {mm_prod:.1f} = {m_prod:.2f}\\text{{ g}}$."
        return add_q("medium", "Addition Reaction Stoichiometry", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_reaction_conditions(r: random.Random) -> bool:
        alc_n = r.randint(1, 6)
        acid_n = r.randint(1, 6)
        alc = f"{PREFIXES[alc_n]}an-1-ol" if alc_n >= 3 else f"{PREFIXES[alc_n]}anol"
        acid = f"{PREFIXES[acid_n]}anoic acid"
        ester = _ester_name(alc_n, acid_n)
        diag = {"type": "esterification_reaction", "config": {"acid": acid.capitalize(), "alcohol": alc.capitalize(), "ester": ester.capitalize(), "hide_catalyst": True}}
        q = f"To synthesise {ester} from {acid} and {alc}, which catalyst and temperature condition are required?"
        ans = r"Concentrated $\text{H}_2\text{SO}_4$ catalyst with gentle heating"
        wrongs = [
            r"Finely divided $\text{Fe}$ catalyst at $450^\circ\text{C}$ and $200\text{ atm}$",
            r"$\text{Pt}$ catalyst in $\text{H}_2(\text{g})$ at room temperature",
            r"Dilute aqueous $\text{NaOH}$ without heating",
            r"Strong UV radiation in liquid $\text{Br}_2$",
            r"Concentrated alcoholic $\text{KOH}$ at reflux",
        ]
        exp = "Esterification requires concentrated $\\text{H}_2\\text{SO}_4$ as catalyst and dehydrating agent under gentle heat."
        return add_q("medium", "Organic Reaction Conditions", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    # ---------------- HARD ----------------
    def b_hard_combustion_stp(r: random.Random) -> bool:
        fam = r.choice(["alkane", "alkene", "alcohol"])
        n = r.randint(2, 7)
        mass_g = round(r.uniform(8.0, 68.0), 1)
        if fam == "alkane":
            c, h, o = n, 2 * n + 2, 0
            name = f"{PREFIXES[n]}ane"
            o2_coeff = (3 * n + 1) / 2.0
        elif fam == "alkene":
            c, h, o = n, 2 * n, 0
            name = f"{PREFIXES[n]}ene" if n <= 3 else f"{PREFIXES[n]}-1-ene"
            o2_coeff = 1.5 * n
        else:
            c, h, o = n, 2 * n + 2, 1
            name = f"{PREFIXES[n]}an-1-ol" if n >= 3 else f"{PREFIXES[n]}anol"
            o2_coeff = 1.5 * n
        mm = _molar_mass(c, h, o)
        moles_fuel = mass_g / mm
        if r.random() < 0.6:
            v_co2 = moles_fuel * n * VM_STP
            ans, wrongs = phys_numeric_distractors(
                v_co2, unit=r"\text{ dm}^3", decimals=2,
                custom_vals=[moles_fuel * VM_STP, moles_fuel * o2_coeff * VM_STP, v_co2 * 0.5, v_co2 * 2.0],
            )
            q = (
                f"Calculate the volume of $\\text{{CO}}_2(\\text{{g}})$ produced at STP ($V_m = 22.4\\text{{ dm}}^3\\cdot\\text{{mol}}^{{-1}}$) "
                f"when ${mass_g:.1f}\\text{{ g}}$ of {name} undergoes complete combustion in excess oxygen."
            )
            exp = (
                f"$n({name}) = \\frac{{{mass_g:.1f}}}{{{mm:.1f}}} = {moles_fuel:.3f}\\text{{ mol}}$. "
                f"$V(\\text{{CO}}_2) = {moles_fuel:.3f} \\times {n} \\times 22.4 = {v_co2:.2f}\\text{{ dm}}^3$."
            )
        else:
            m_h2o = moles_fuel * (h / 2.0) * 18.0
            ans, wrongs = phys_numeric_distractors(
                m_h2o, unit=r"\text{ g}", decimals=2,
                custom_vals=[moles_fuel * 18.0, moles_fuel * n * 44.0, moles_fuel * h * 18.0, m_h2o * 0.5],
            )
            q = f"${mass_g:.1f}\\text{{ g}}$ of {name} burns completely in excess $\\text{{O}}_2$. Calculate the mass of water formed."
            exp = f"$n({name}) = {moles_fuel:.3f}\\text{{ mol}}$; $n(\\text{{H}}_2\\text{{O}}) = {h/2.0:.1f}\\,n \\implies m = {m_h2o:.2f}\\text{{ g}}$."
        return add_q("hard", "Organic Combustion Stoichiometry", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_ester_yield(r: random.Random) -> bool:
        alc_n = r.randint(1, 5)
        acid_n = r.randint(1, 5)
        alc_name = f"{PREFIXES[alc_n]}an-1-ol" if alc_n >= 3 else f"{PREFIXES[alc_n]}anol"
        acid_name = f"{PREFIXES[acid_n]}anoic acid"
        ester = _ester_name(alc_n, acid_n)
        mm_alc = _molar_mass(alc_n, 2 * alc_n + 2, 1)
        mm_est = _molar_mass(alc_n + acid_n, 2 * (alc_n + acid_n), 2)
        m_alc = round(r.uniform(8.0, 48.0), 1)
        pct_yield = r.randint(52, 92)
        m_theo = (m_alc / mm_alc) * mm_est
        m_actual = m_theo * (pct_yield / 100.0)
        diag = {
            "type": "esterification_reaction",
            "config": {"acid": acid_name.capitalize(), "alcohol": alc_name.capitalize(), "ester": ester.capitalize(), "hide_ester": True},
        } if r.random() < 0.45 else None
        ans, wrongs = phys_numeric_distractors(
            m_actual, unit=r"\text{ g}", decimals=2,
            custom_vals=[m_theo, m_theo / (pct_yield / 100.0), (m_alc / mm_est) * mm_alc * (pct_yield / 100.0), m_actual * 0.5],
        )
        q = (
            f"In a synthesis of {ester}, ${m_alc:.1f}\\text{{ g}}$ of {alc_name} is warmed with excess {acid_name}. "
            f"If the percentage yield is ${pct_yield}\\%$, calculate the actual mass of ester collected."
        )
        exp = f"Theoretical ester $= \\frac{{{m_alc:.1f}}}{{{mm_alc:.1f}}}\\times {mm_est:.1f} = {m_theo:.2f}\\text{{ g}}$; at ${pct_yield}\\%$ yield, $m = {m_actual:.2f}\\text{{ g}}$."
        return add_q("hard", "Esterification Yield Stoichiometry", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    def b_hard_formula_from_pct(r: random.Random) -> bool:
        fam = r.choice(["alkane", "alcohol", "acid"])
        if fam == "alkane":
            n = r.randint(3, 8)
            c, h, o = n, 2 * n + 2, 0
            mm = _molar_mass(c, h, o)
            corr = f"$\\text{{C}}_{{{c}}}\\text{{H}}_{{{h}}}$"
            wrongs = [
                f"$\\text{{C}}_{{{c}}}\\text{{H}}_{{{2*c}}}$",
                f"$\\text{{C}}_{{{c - 1}}}\\text{{H}}_{{{h + 12}}}$",
                f"$\\text{{C}}_{{{c + 1}}}\\text{{H}}_{{{h}}}$",
                f"$\\text{{C}}_{{{c}}}\\text{{H}}_{{{h - 2}}}$",
                f"$\\text{{C}}_{{{c}}}\\text{{H}}_{{{h}}}\\text{{O}}$",
            ]
        elif fam == "alcohol":
            n = r.randint(2, 7)
            c, h, o = n, 2 * n + 2, 1
            mm = _molar_mass(c, h, o)
            corr = f"$\\text{{C}}_{{{c}}}\\text{{H}}_{{{h}}}\\text{{O}}$"
            wrongs = [
                f"$\\text{{C}}_{{{c}}}\\text{{H}}_{{{2*c}}}\\text{{O}}$",
                f"$\\text{{C}}_{{{c}}}\\text{{H}}_{{{h}}}\\text{{O}}_2$",
                f"$\\text{{C}}_{{{c + 1}}}\\text{{H}}_{{{h - 12}}}\\text{{O}}$" if h > 12 else f"$\\text{{C}}_{{{c + 1}}}\\text{{H}}_{{{h}}}\\text{{O}}$",
                f"$\\text{{C}}_{{{c}}}\\text{{H}}_{{{h - 2}}}\\text{{O}}_2$",
                f"$\\text{{C}}_{{{c - 1}}}\\text{{H}}_{{{h + 2}}}\\text{{O}}$",
            ]
        else:
            n = r.randint(2, 7)
            c, h, o = n, 2 * n, 2
            mm = _molar_mass(c, h, o)
            corr = f"$\\text{{C}}_{{{c}}}\\text{{H}}_{{{h}}}\\text{{O}}_2$"
            wrongs = [
                f"$\\text{{C}}_{{{c}}}\\text{{H}}_{{{h + 2}}}\\text{{O}}_2$",
                f"$\\text{{C}}_{{{c}}}\\text{{H}}_{{{h}}}\\text{{O}}$",
                f"$\\text{{C}}_{{{c + 1}}}\\text{{H}}_{{{h}}}\\text{{O}}_2$",
                f"$\\text{{C}}_{{{c}}}\\text{{H}}_{{{h - 2}}}\\text{{O}}_2$",
                f"$\\text{{C}}_{{{max(1, c - 1)}}}\\text{{H}}_{{{h}}}\\text{{O}}_2$",
            ]
        pct_c = round((c * 12.0 / mm) * 100.0, 2)
        pct_h = round((h * 1.0 / mm) * 100.0, 2)
        pct_o = round(100.0 - pct_c - pct_h, 2)
        comp_txt = f"${pct_c:.2f}\\%$ carbon and ${pct_h:.2f}\\%$ hydrogen" + (f", with ${pct_o:.2f}\\%$ oxygen" if o > 0 else "")
        wrongs = [w for w in dict.fromkeys(wrongs) if w != corr][:6]
        if len(wrongs) < 5:
            return False
        q = f"An organic compound of molar mass ${mm:.1f}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$ contains {comp_txt}. Determine its molecular formula."
        exp = f"Multiplying percentage mass by $M = {mm:.1f}$ and dividing by atomic masses ($12, 1, 16$) gives {corr}."
        return add_q("hard", "Molecular Formula Determination", q, corr, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_cracking_stoich(r: random.Random) -> bool:
        n_total = r.randint(8, 18)
        n_alkane = r.randint(3, n_total - 4)
        k_alkene = r.choice([1, 2])
        rem_c = n_total - n_alkane
        if rem_c % k_alkene != 0:
            k_alkene = 1
        c_alkene = rem_c // k_alkene
        if c_alkene < 2:
            return False
        corr = f"$\\text{{C}}_{{{c_alkene}}}\\text{{H}}_{{{2*c_alkene}}}$"
        wrongs = [
            f"$\\text{{C}}_{{{c_alkene}}}\\text{{H}}_{{{2*c_alkene + 2}}}$",
            f"$\\text{{C}}_{{{c_alkene + 1}}}\\text{{H}}_{{{2*(c_alkene + 1)}}}$",
            f"$\\text{{C}}_{{{max(2, c_alkene - 1)}}}\\text{{H}}_{{{2*max(2, c_alkene - 1)}}}$",
            f"$\\text{{C}}_{{{rem_c}}}\\text{{H}}_{{{2*rem_c + 2}}}$",
            f"$\\text{{C}}_{{{c_alkene}}}\\text{{H}}_{{{2*c_alkene - 2}}}$",
        ]
        wrongs = [w for w in dict.fromkeys(wrongs) if w != corr][:6]
        coeff_str = f"{k_alkene}" if k_alkene > 1 else ""
        q = (
            f"In catalytic cracking, one molecule of $\\text{{C}}_{{{n_total}}}\\text{{H}}_{{{2*n_total+2}}}$ breaks down cleanly into "
            f"$\\text{{C}}_{{{n_alkane}}}\\text{{H}}_{{{2*n_alkane+2}}}$ and ${k_alkene}$ molecule{'s' if k_alkene > 1 else ''} of hydrocarbon X: "
            f"$\\text{{C}}_{{{n_total}}}\\text{{H}}_{{{2*n_total+2}}} \\to \\text{{C}}_{{{n_alkane}}}\\text{{H}}_{{{2*n_alkane+2}}} + {coeff_str}\\text{{X}}$. Identify the molecular formula of X."
        )
        exp = f"Balancing carbon ($n_C = ({n_total} - {n_alkane}) / {k_alkene} = {c_alkene}$) and hydrogen gives X as {corr}."
        return add_q("hard", "Thermal and Catalytic Cracking", q, corr, wrongs, exp, "Higher-Order Reasoning")

    builders = {
        "easy": [b_easy_molar_mass_mol, b_easy_molar_mass_mol, b_easy_molar_mass_mol, b_easy_molar_mass_mol, b_easy_branched_halo_alkane, b_easy_series_formula, b_easy_ester_name],
        "medium": [b_med_addition_hydration_stoich, b_med_addition_hydration_stoich, b_med_elim_subst_stoich, b_med_elim_subst_stoich, b_med_percent_comp, b_med_percent_comp, b_med_multi_branched_iupac, b_med_reaction_conditions],
        "hard": [b_hard_combustion_stp, b_hard_ester_yield, b_hard_formula_from_pct, b_hard_cracking_stoich],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../paper2_organic_chemistry.json"))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
