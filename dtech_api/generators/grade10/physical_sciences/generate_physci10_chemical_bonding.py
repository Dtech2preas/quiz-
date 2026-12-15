"""Grade 10 Physical Sciences — Chemical Bonding (Paper 2, Term 2)."""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phys10_common import (  # noqa: E402
    APP,
    COMP,
    EVAL,
    REC,
    Phys10Bank,
    memo,
    numeric_distractors,
)

bank = Phys10Bank(
    filename="paper2_physci10_chemical_bonding.json",
    prefix="physci10_bond",
    topic_name="Chemical Bonding",
    paper="Paper 2",
    term=2,
    default_seed=203,
)

# ---------------------------------------------------------------------------
# EASY (Recall / Comprehension)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Bond Types", REC, weight=2.0)
def easy_identify_bond_type(rng):
    cases = [
        ("sodium chloride ($\\text{NaCl}$)", "Ionic bonding", "Transfer of electrons from metal (Na) to non-metal (Cl)."),
        ("magnesium oxide ($\\text{MgO}$)", "Ionic bonding", "Transfer of electrons from metal (Mg) to non-metal (O)."),
        ("calcium fluoride ($\\text{CaF}_2$)", "Ionic bonding", "Electrostatic attraction between $\\text{Ca}^{2+}$ and $\\text{F}^-$ ions."),
        ("potassium bromide ($\\text{KBr}$)", "Ionic bonding", "Transfer of electrons from metal (K) to non-metal (Br)."),
        ("water ($\\text{H}_2\\text{O}$)", "Covalent bonding", "Sharing of electron pairs between non-metal atoms (H and O)."),
        ("carbon dioxide ($\\text{CO}_2$)", "Covalent bonding", "Sharing of electron pairs between non-metal atoms (C and O)."),
        ("ammonia ($\\text{NH}_3$)", "Covalent bonding", "Sharing of electron pairs between non-metal atoms (N and H)."),
        ("methane ($\\text{CH}_4$)", "Covalent bonding", "Sharing of electron pairs between non-metal atoms (C and H)."),
        ("copper metal ($\\text{Cu}$)", "Metallic bonding", "Positive metal kernels surrounded by a sea of delocalised electrons."),
        ("pure iron ($\\text{Fe}$)", "Metallic bonding", "Positive metal kernels surrounded by a sea of delocalised electrons."),
        ("aluminium foil ($\\text{Al}$)", "Metallic bonding", "Positive metal kernels surrounded by a sea of delocalised electrons."),
    ]
    sub, ans, why = rng.choice(cases)
    ctx = rng.choice(["Which type of chemical bonding holds the particles together in", "What is the primary chemical bond present in", "In chemistry, what bonding classifies a sample of"])
    wrongs = [
        x for x in [
            "Ionic bonding", "Covalent bonding", "Metallic bonding",
            "Nuclear bonding", "Electrostatic repulsion", "Magnetic bonding", "Gravitational attraction",
        ] if x != ans
    ]
    return {
        "q": f"{ctx} {sub}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Substance = {sub}.",
            "Rule: Metal + non-metal = ionic; non-metal + non-metal = covalent; metal atoms = metallic.",
            f"Reason: {why}",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("easy", "Lewis Diagrams and Valence", REC, weight=2.5)
def easy_lewis_dot_count(rng):
    elems = [
        ("H", "Hydrogen", 1), ("Li", "Lithium", 1), ("Na", "Sodium", 1), ("K", "Potassium", 1),
        ("Be", "Beryllium", 2), ("Mg", "Magnesium", 2), ("Ca", "Calcium", 2),
        ("B", "Boron", 3), ("Al", "Aluminium", 3),
        ("C", "Carbon", 4), ("Si", "Silicon", 4),
        ("N", "Nitrogen", 5), ("P", "Phosphorus", 5),
        ("O", "Oxygen", 6), ("S", "Sulphur", 6),
        ("F", "Fluorine", 7), ("Cl", "Chlorine", 7),
        ("Ne", "Neon", 8), ("Ar", "Argon", 8),
    ]
    sym, name, dots = rng.choice(elems)
    q_txt = rng.choice([
        f"In a Lewis dot diagram for a neutral atom of {name} ($\\text{{{sym}}}$), how many valence electrons are shown?",
        f"How many valence electron dots are drawn around the symbol in a Lewis structure of {name} ($\\text{{{sym}}}$)?",
        f"When drawing the Lewis diagram of a neutral atom of {name} ($\\text{{{sym}}}$), how many dots are drawn?",
    ])
    return {
        "q": q_txt,
        "a": f"${dots}$",
        "wrongs": [f"${k}$" for k in range(1, 10) if k != dots][:6],
        "memo": memo(
            f"Given: Neutral atom of {name} ($\\text{{{sym}}}$).",
            "Rule: Lewis dot diagrams show only the valence (outermost-shell) electrons.",
            f"Count: {name} has ${dots}$ valence {'electron' if dots == 1 else 'electrons'}.",
            f"Answer: ${dots}$.",
        ),
    }


@bank.archetype("easy", "Chemical Formulae and Naming", REC, weight=2.5)
def easy_simple_binary_naming(rng):
    compounds = [
        ("NaCl", "Sodium chloride"), ("KBr", "Potassium bromide"), ("MgO", "Magnesium oxide"),
        ("CaCl_2", "Calcium chloride"), ("Al_2O_3", "Aluminium oxide"), ("Li_2O", "Lithium oxide"),
        ("MgS", "Magnesium sulphide"), ("KF", "Potassium fluoride"), ("CaO", "Calcium oxide"),
        ("CO_2", "Carbon dioxide"), ("CO", "Carbon monoxide"), ("SO_2", "Sulphur dioxide"),
        ("SO_3", "Sulphur trioxide"), ("NH_3", "Ammonia"), ("CH_4", "Methane"),
    ]
    form, name = rng.choice(compounds)
    ask_name = rng.choice([True, False])
    if ask_name:
        wrongs = [c[1] for c in compounds if c[1] != name]
        rng.shuffle(wrongs)
        return {
            "q": f"Write the chemical name for the compound with formula $\\text{{{form}}}$.",
            "a": name,
            "wrongs": wrongs[:6],
            "memo": memo(
                f"Given: Formula $\\text{{{form}}}$.",
                "IUPAC naming: Binary ionic compounds end in '-ide'; covalent oxides use prefixes (mono-, di-, tri-).",
                f"Identify: $\\text{{{form}}}$ is {name}.",
                f"Answer: {name}.",
            ),
        }
    wrongs = [f"$\\text{{{c[0]}}}$" for c in compounds if c[0] != form]
    rng.shuffle(wrongs)
    return {
        "q": f"Write the chemical formula for {name}.",
        "a": f"$\\text{{{form}}}$",
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Compound name = {name}.",
            "Formula rule: Balance ion charges (for ionic) or prefix counts (for covalent).",
            f"Write: {name} has formula $\\text{{{form}}}$.",
            f"Answer: $\\text{{{form}}}$.",
        ),
    }


@bank.archetype("easy", "Ionic vs Covalent Properties", COMP)
def easy_cation_anion_formation(rng):
    metals = [("Na", "Sodium", "+1", "loses 1 electron"), ("Mg", "Magnesium", "+2", "loses 2 electrons"), ("Al", "Aluminium", "+3", "loses 3 electrons"), ("Ca", "Calcium", "+2", "loses 2 electrons"), ("K", "Potassium", "+1", "loses 1 electron")]
    nonmetals = [("F", "Fluorine", "-1", "gains 1 electron"), ("Cl", "Chlorine", "-1", "gains 1 electron"), ("O", "Oxygen", "-2", "gains 2 electrons"), ("S", "Sulphur", "-2", "gains 2 electrons"), ("N", "Nitrogen", "-3", "gains 3 electrons")]
    if rng.choice([True, False]):
        sym, name, chg, act = rng.choice(metals)
        return {
            "q": f"During ionic bonding, a {name} atom ($\\text{{{sym}}}$) {act}. What type of ion is formed and what is its charge?",
            "a": f"Cation with charge ${chg}$ ($\\text{{{sym}}}^{{{chg}}}$)",
            "wrongs": [
                f"Anion with charge ${chg}$ ($\\text{{{sym}}}^{{{chg}}}$)",
                f"Cation with charge $-{chg[1:]}$",
                f"Anion with charge $-{chg[1:]}$",
                "Neutral atom with zero charge",
                "Polyatomic ion",
                "Covalent molecule",
            ],
            "memo": memo(
                f"Given: {name} {act}.",
                "Definition: Losing electrons produces a positively charged ion (cation).",
                f"Apply: Charge is ${chg}$.",
                f"Answer: Cation with charge ${chg}$ ($\\text{{{sym}}}^{{{chg}}}$).",
            ),
        }
    sym, name, chg, act = rng.choice(nonmetals)
    return {
        "q": f"During ionic bonding, a {name} atom ($\\text{{{sym}}}$) {act}. What type of ion is formed and what is its charge?",
        "a": f"Anion with charge ${chg}$ ($\\text{{{sym}}}^{{{chg}}}$)",
        "wrongs": [
            f"Cation with charge ${chg}$ ($\\text{{{sym}}}^{{{chg}}}$)",
            f"Cation with charge $+{chg[1:]}$",
            f"Anion with charge $+{chg[1:]}$",
            "Neutral atom with zero charge",
            "Metallic kernel",
            "Covalent molecule",
        ],
        "memo": memo(
            f"Given: {name} {act}.",
            "Definition: Gaining electrons produces a negatively charged ion (anion).",
            f"Apply: Charge is ${chg}$.",
            f"Answer: Anion with charge ${chg}$ ($\\text{{{sym}}}^{{{chg}}}$).",
        ),
    }


@bank.archetype("easy", "Chemical Formulae and Naming", REC, weight=4.0)
def easy_count_atoms_in_units(rng):
    mols = [
        ("H_2O", "water", 3), ("CO_2", "carbon dioxide", 3), ("NH_3", "ammonia", 4),
        ("CH_4", "methane", 5), ("H_2SO_4", "sulphuric acid", 7), ("CaCO_3", "calcium carbonate", 5),
        ("Na_2CO_3", "sodium carbonate", 6), ("HNO_3", "nitric acid", 5), ("NaOH", "sodium hydroxide", 3),
        ("C_2H_6", "ethane", 8), ("C_3H_8", "propane", 11), ("SO_3", "sulphur trioxide", 4),
        ("PCl_3", "phosphorus trichloride", 4), ("Al_2O_3", "aluminium oxide", 5), ("Fe_2O_3", "iron(III) oxide", 5),
    ]
    form, name, per_unit = rng.choice(mols)
    k = rng.randint(2, 25)
    tot = k * per_unit
    return {
        "q": f"How many total atoms are present in ${k}$ molecules (or formula units) of {name}, ${k}\\text{{{form}}}$?",
        "a": f"${tot}$",
        "wrongs": numeric_distractors(tot, "", rng, extras=[per_unit, k, tot + k, max(1, tot - k), tot * 2, tot + per_unit], dp=0),
        "memo": memo(
            f"Given: ${k}$ units of $\\text{{{form}}}$ ({per_unit} atoms per unit).",
            "Rule: Total atoms $= \\text{coefficient} \\times \\text{atoms per formula unit}$.",
            f"Calculate: ${k} \\times {per_unit}$.",
            f"Answer: ${tot}$ atoms.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Comprehension / Analysis & Application)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Chemical Formulae and Naming", APP, weight=3.0)
def med_ionic_formula_from_ions(rng):
    cations = [
        ("Na", 1, "sodium"), ("K", 1, "potassium"), ("NH_4", 1, "ammonium"),
        ("Mg", 2, "magnesium"), ("Ca", 2, "calcium"), ("Zn", 2, "zinc"),
        ("Al", 3, "aluminium"),
    ]
    anions = [
        ("Cl", 1, "chloride", False), ("NO_3", 1, "nitrate", True), ("OH", 1, "hydroxide", True),
        ("O", 2, "oxide", False), ("SO_4", 2, "sulphate", True), ("CO_3", 2, "carbonate", True),
        ("PO_4", 3, "phosphate", True),
    ]
    c_sym, c_q, c_name = rng.choice(cations)
    a_sym, a_q, a_name, a_poly = rng.choice(anions)
    if c_sym == "NH_4" and a_sym == "O":
        return None
    g = math.gcd(c_q, a_q)
    c_sub = a_q // g
    a_sub = c_q // g
    def _fmt_ion_part(sym: str, sub: int, is_poly: bool) -> str:
        # Clean KaTeX: move subscripts outside \text{...}
        base = "\\text{NH}_4" if sym == "NH_4" else (
            "\\text{NO}_3" if sym == "NO_3" else (
                "\\text{SO}_4" if sym == "SO_4" else (
                    "\\text{CO}_3" if sym == "CO_3" else (
                        "\\text{PO}_4" if sym == "PO_4" else f"\\text{{{sym}}}"
                    )
                )
            )
        )
        if sub <= 1:
            return base
        if is_poly:
            return f"({base})_{sub}"
        return f"{base}_{sub}"

    def _fmt_formula(c_s: int, a_s: int) -> str:
        return f"${_fmt_ion_part(c_sym, c_s, c_sym == 'NH_4')}{_fmt_ion_part(a_sym, a_s, a_poly)}$"

    ans = _fmt_formula(c_sub, a_sub)
    wrongs = []
    candidates = [
        _fmt_formula(1, 1),
        _fmt_formula(c_q, a_q),
        _fmt_formula(a_sub, c_sub),
        _fmt_formula(1, c_q + 1),
        _fmt_formula(2, 3),
        _fmt_formula(3, 2),
        _fmt_formula(2, 1),
        _fmt_formula(1, 2),
    ]
    seen = {ans}
    for w in candidates:
        if w not in seen:
            seen.add(w)
            wrongs.append(w)
    if len(wrongs) < 6:
        return None
    cq_lbl = "+" if c_q == 1 else f"{c_q}+"
    aq_lbl = "-" if a_q == 1 else f"{a_q}-"
    c_ion_tex = f"{_fmt_ion_part(c_sym, 1, False)}^{{{cq_lbl}}}"
    a_ion_tex = f"{_fmt_ion_part(a_sym, 1, False)}^{{{aq_lbl}}}"
    return {
        "q": f"Determine the correct chemical formula for {c_name} {a_name} (formed from ${c_ion_tex}$ and ${a_ion_tex}$ ions).",
        "a": ans,
        "wrongs": wrongs[:7],
        "memo": memo(
            f"Given: Cation ${c_ion_tex}$ and anion ${a_ion_tex}$.",
            "Crisscross / charge-balance rule: Total positive charge must equal total negative charge.",
            f"Balance: ${c_sub} \\times (+{c_q}) + {a_sub} \\times (-{a_q}) = 0$.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("medium", "Chemical Formulae and Naming", APP, weight=2.0)
def med_stock_notation_naming(rng):
    stock = [
        ("FeCl_2", "Iron(II) chloride", "Fe^{2+}", "Cl^{-}"),
        ("FeCl_3", "Iron(III) chloride", "Fe^{3+}", "Cl^{-}"),
        ("FeO", "Iron(II) oxide", "Fe^{2+}", "O^{2-}"),
        ("Fe_2O_3", "Iron(III) oxide", "Fe^{3+}", "O^{2-}"),
        ("CuCl_2", "Copper(II) chloride", "Cu^{2+}", "Cl^{-}"),
        ("CuO", "Copper(II) oxide", "Cu^{2+}", "O^{2-}"),
        ("Cu_2O", "Copper(I) oxide", "Cu^{+}", "O^{2-}"),
        ("CuSO_4", "Copper(II) sulphate", "Cu^{2+}", "SO_4^{2-}"),
        ("Pb(NO_3)_2", "Lead(II) nitrate", "Pb^{2+}", "NO_3^{-}"),
        ("PbO", "Lead(II) oxide", "Pb^{2+}", "O^{2-}"),
    ]
    form, name, cat, an = rng.choice(stock)
    if rng.choice([True, False]):
        wrongs = [s[1] for s in stock if s[1] != name]
        rng.shuffle(wrongs)
        return {
            "q": f"Write the correct Stock-notation chemical name for $\\text{{{form}}}$.",
            "a": name,
            "wrongs": wrongs[:6],
            "memo": memo(
                f"Given: Formula $\\text{{{form}}}$ containing anion ${an}$.",
                "Stock notation: Roman numeral indicates the positive charge on the metal cation.",
                f"Balance: Metal ion is ${cat}$, so the name is {name}.",
                f"Answer: {name}.",
            ),
        }
    wrongs = [f"$\\text{{{s[0]}}}$" for s in stock if s[0] != form]
    rng.shuffle(wrongs)
    return {
        "q": f"Write the chemical formula for {name}.",
        "a": f"$\\text{{{form}}}$",
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: {name} (${cat}$ and ${an}$).",
            "Charge balance: Total positive charge equals total negative charge.",
            f"Combine: ${cat}$ and ${an}$ give $\\text{{{form}}}$.",
            f"Answer: $\\text{{{form}}}$.",
        ),
    }


@bank.archetype("medium", "Covalent Bonding", COMP)
def med_covalent_bonding_pairs(rng):
    mols = [
        ("H_2", 1, 0, "single covalent bond"),
        ("Cl_2", 1, 6, "single covalent bond"),
        ("O_2", 2, 4, "double covalent bond"),
        ("N_2", 3, 2, "triple covalent bond"),
        ("H_2O", 2, 2, "two single covalent bonds"),
        ("NH_3", 3, 1, "three single covalent bonds"),
        ("CH_4", 4, 0, "four single covalent bonds"),
        ("CO_2", 4, 4, "two double covalent bonds"),
        ("HCl", 1, 3, "single covalent bond"),
    ]
    form, shared_pairs, lone_pairs, desc = rng.choice(mols)
    ask_shared = rng.choice([True, False])
    if ask_shared:
        return {
            "q": f"How many shared electron pairs (covalent bond lines) are present in a single molecule of $\\text{{{form}}}$?",
            "a": f"${shared_pairs}$",
            "wrongs": [f"${k}$" for k in range(0, 8) if k != shared_pairs][:6],
            "memo": memo(
                f"Given: Molecule $\\text{{{form}}}$.",
                "Lewis structure: Each covalent bond line represents 1 shared pair of electrons.",
                f"Count: $\\text{{{form}}}$ has {desc} (${shared_pairs}$ shared pairs).",
                f"Answer: ${shared_pairs}$.",
            ),
        }
    return {
        "q": f"How many unshared (lone) pairs of valence electrons are present in a single molecule of $\\text{{{form}}}$?",
        "a": f"${lone_pairs}$",
        "wrongs": [f"${k}$" for k in range(0, 8) if k != lone_pairs][:6],
        "memo": memo(
            f"Given: Molecule $\\text{{{form}}}$.",
            "Lewis structure: Count valence electron pairs not involved in covalent bonds.",
            f"Count: $\\text{{{form}}}$ has ${lone_pairs}$ lone pairs.",
            f"Answer: ${lone_pairs}$.",
        ),
    }


@bank.archetype("medium", "Ionic vs Covalent Properties", COMP)
def med_electrical_conductivity(rng):
    cases = [
        (
            "solid sodium chloride ($\\text{NaCl}(s)$)",
            "Does not conduct electricity, because ions are locked in a rigid crystal lattice and cannot move.",
            [
                "Conducts electricity well because $\\text{Na}^+$ and $\\text{Cl}^-$ ions move freely.",
                "Conducts electricity via delocalised electrons.",
                "Conducts electricity only because chlorine is a non-metal.",
                "Does not conduct because it contains no charged particles.",
                "Conducts electricity better than copper wire.",
                "Dissolves electrons into the air.",
            ],
        ),
        (
            "aqueous sodium chloride solution ($\\text{NaCl}(aq)$)",
            "Conducts electricity, because $\\text{Na}^+$ and $\\text{Cl}^-$ ions are free to move through the solution.",
            [
                "Does not conduct electricity because water is covalent.",
                "Conducts electricity because delocalised electrons flow through water.",
                "Does not conduct because ions remain locked in a lattice.",
                "Conducts electricity because neutral $\\text{NaCl}$ molecules carry charge.",
                "Conducts electricity only if frozen into ice.",
                "Forms metallic bonds in water.",
            ],
        ),
        (
            "sugar dissolved in water ($\\text{C}_{12}\\text{H}_{22}\\text{O}_{11}(aq)$)",
            "Does not conduct electricity, because sugar consists of neutral covalent molecules with no free ions.",
            [
                "Conducts electricity strongly because sugar forms $\\text{C}^{4+}$ ions.",
                "Conducts electricity via delocalised electrons.",
                "Conducts electricity because all dissolved solids are electrolytes.",
                "Does not conduct because sugar is a metallic crystal.",
                "Conducts electricity only at room temperature.",
                "Breaks down into pure carbon and hydrogen gas.",
            ],
        ),
    ]
    sub, ans, wrongs = rng.choice(cases)
    q_txt = rng.choice([
        f"A learner tests the electrical conductivity of {sub}. What is observed?",
        f"In a conductivity experiment, what is observed for {sub}?",
    ])
    return {
        "q": q_txt,
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Given: Testing conductivity of {sub}.",
            "Principle: Electrical conduction requires mobile charged particles (free ions or delocalised electrons).",
            f"Apply: {ans}",
            f"Answer: {ans}",
        ),
    }


@bank.archetype("medium", "Chemical Formulae and Naming", APP, weight=4.0)
def med_count_ions_in_units(rng):
    salts = [
        ("NaCl", 2), ("CaCl_2", 3), ("Mg(NO_3)_2", 3), ("Al_2(SO_4)_3", 5),
        ("Na_2CO_3", 3), ("(NH_4)_2SO_4", 3), ("Fe(NO_3)_3", 4), ("K_3PO_4", 4),
        ("Ca_3(PO_4)_2", 5), ("AlCl_3", 4), ("K_2SO_4", 3), ("MgCl_2", 3),
    ]
    form, ions_per = rng.choice(salts)
    k = rng.randint(2, 60)
    tot = k * ions_per
    return {
        "q": f"How many total ions are contained in ${k}$ formula units of $\\text{{{form}}}$?",
        "a": f"${tot}$",
        "wrongs": numeric_distractors(tot, "", rng, extras=[ions_per, k, tot + k, max(1, tot - k), tot * 2, tot + ions_per], dp=0),
        "memo": memo(
            f"Given: ${k}$ formula units of $\\text{{{form}}}$ ({ions_per} ions per formula unit).",
            "Rule: Multiply the number of formula units by the number of cations + anions in one unit.",
            f"Calculate: ${k} \\times {ions_per}$.",
            f"Answer: ${tot}$ ions.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Analysis & Application / Evaluation & Synthesis)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Bond Types", APP, weight=3.0)
def hard_predict_formula_from_z(rng):
    # Metal + Non-metal
    metals = [(3, 1), (4, 2), (11, 1), (12, 2), (13, 3), (19, 1), (20, 2)]
    nonmetals = [(7, 3), (8, 2), (9, 1), (15, 3), (16, 2), (17, 1)]
    zx, vx = rng.choice(metals)
    zy, vy = rng.choice(nonmetals)
    sym_x, sym_y = rng.choice([("X", "Y"), ("M", "Q"), ("A", "B"), ("P", "R"), ("J", "L")])
    g = math.gcd(vx, vy)
    sx = vy // g
    sy = vx // g
    px = f"{sym_x}_{{{sx}}}" if sx > 1 else sym_x
    py = f"{sym_y}_{{{sy}}}" if sy > 1 else sym_y
    form = f"$\\text{{{px}{py}}}$"
    ans = f"{form} (ionic)"
    cand_wrongs = [
        f"{form} (covalent)",
        f"$\\text{{{sym_x}{sym_y}}}$ (ionic)",
        f"$\\text{{{sym_x}{sym_y}}}$ (covalent)",
        f"$\\text{{{sym_x}_{{{vx}}}{sym_y}_{{{vy}}}}}$ (ionic)",
        f"$\\text{{{sym_x}_{{{sx + 1}}}{sym_y}_{{{sy}}}}}$ (ionic)",
        f"$\\text{{{sym_x}_{{{sy}}}{sym_y}_{{{sx}}}}}$ (ionic)",
        f"$\\text{{{sym_x}_2{sym_y}_3}}$ (covalent)",
        f"$\\text{{{sym_x}_3{sym_y}_2}}$ (ionic)",
    ]
    wrongs = []
    seen = {ans}
    for w in cand_wrongs:
        if w not in seen:
            seen.add(w)
            wrongs.append(w)
    if len(wrongs) < 6:
        return None
    rule_txt = f"Rules: Metal + non-metal forms an ionic compound; balance ion charges $\\text{{{sym_x}}}^{{{vx}+}}$ and $\\text{{{sym_y}}}^{{{vy}-}}$."
    return {
        "q": f"Element {sym_x} has atomic number $Z = {zx}$ and element {sym_y} has atomic number $Z = {zy}$. Predict the chemical formula and bond type of the compound formed between {sym_x} and {sym_y}.",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: {sym_x} ($Z = {zx}$, valency ${vx}$, metal) and {sym_y} ($Z = {zy}$, valency ${vy}$, non-metal).",
            rule_txt,
            f"Crisscross: ${sx}$ of {sym_x} and ${sy}$ of {sym_y} give {form}.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("hard", "Chemical Formulae and Naming", APP, weight=3.0)
def hard_total_atoms_or_ions_in_formula(rng):
    # Formula: (name, latex_formula, total_atoms, total_ions)
    compounds = [
        ("aluminium sulphate", "Al_2(SO_4)_3", 17, 5),
        ("calcium phosphate", "Ca_3(PO_4)_2", 13, 5),
        ("ammonium carbonate", "(NH_4)_2CO_3", 14, 3),
        ("ammonium sulphate", "(NH_4)_2SO_4", 15, 3),
        ("magnesium nitrate", "Mg(NO_3)_2", 9, 3),
        ("iron(III) nitrate", "Fe(NO_3)_3", 13, 4),
        ("calcium hydroxide", "Ca(OH)_2", 5, 3),
        ("aluminium nitrate", "Al(NO_3)_3", 13, 4),
        ("ammonium phosphate", "(NH_4)_3PO_4", 20, 4),
        ("lead(II) nitrate", "Pb(NO_3)_2", 9, 3),
    ]
    name, form, atoms, ions = rng.choice(compounds)
    k = rng.randint(2, 18)
    ask_atoms = rng.choice([True, False])
    if ask_atoms:
        tot = k * atoms
        return {
            "q": f"How many total atoms are represented in ${k}$ formula units of {name}, ${k}\\text{{{form}}}$?",
            "a": f"${tot}$",
            "wrongs": numeric_distractors(tot, "", rng, extras=[atoms, k * ions, tot - k, tot + k, tot * 2], dp=0),
            "memo": memo(
                f"Given: ${k}$ formula units of $\\text{{{form}}}$ ({atoms} atoms per unit).",
                "Rule: Multiply the atoms per formula unit by the coefficient.",
                f"Calculate: ${k} \\times {atoms} = {tot}$.",
                f"Answer: ${tot}$ atoms.",
            ),
        }
    tot = k * ions
    return {
        "q": f"How many total ions (cations + polyatomic anions) make up ${k}$ formula units of {name}, ${k}\\text{{{form}}}$?",
        "a": f"${tot}$",
        "wrongs": numeric_distractors(tot, "", rng, extras=[ions, k * atoms, tot + k, max(1, tot - k), tot * 2], dp=0),
        "memo": memo(
            f"Given: ${k}$ formula units of $\\text{{{form}}}$ ({ions} ions per unit).",
            "Rule: Multiply the ions per formula unit by the coefficient.",
            f"Calculate: ${k} \\times {ions} = {tot}$.",
            f"Answer: ${tot}$ ions.",
        ),
    }


@bank.archetype("hard", "Ionic vs Covalent Properties", EVAL)
def hard_crystal_lattice_properties(rng):
    cases = [
        (
            "Why do ionic crystals such as $\\text{NaCl}$ have high melting points yet shatter when struck with a hammer?",
            "Strong electrostatic attractions between oppositely charged ions require high energy to break, but shifting layers aligns like charges which repel and cleave the crystal.",
            [
                "Ionic crystals have weak covalent bonds that break easily when struck.",
                "Delocalised electrons prevent ions from sliding without breaking.",
                "Like-charged ions attract each other until heated.",
                "Ionic crystals consist of small neutral molecules with low melting points.",
                "Metals and non-metals repel each other at room temperature.",
                "Striking the crystal converts ionic bonds into metallic bonds.",
            ],
        ),
        (
            "Why are pure metals malleable and ductile, whereas ionic solids are brittle?",
            "In metals, positive kernels can slide past each other while remaining bonded by the sea of delocalised electrons; in ionic solids, shifting layers causes like-charge repulsion.",
            [
                "Metal atoms are held together by directional covalent bonds that bend easily.",
                "Ionic solids contain delocalised electrons that resist bending.",
                "Metals have much weaker bonds than all covalent substances.",
                "Ionic crystals melt before they can bend.",
                "Metal atoms have zero attraction for one another.",
                "Ionic solids only contain anions.",
            ],
        ),
    ]
    q_txt, a_txt, wrongs = rng.choice(cases)
    return {
        "q": q_txt,
        "a": a_txt,
        "wrongs": wrongs,
        "memo": memo(
            "Concept: Structure-property relationships in metallic vs ionic bonding (CAPS Grade 10).",
            "Key idea: Metallic bonds are non-directional (sea of delocalised electrons); ionic lattices depend on alternating $+$ and $-$ positions.",
            f"Explain: {a_txt}",
            f"Answer: {a_txt}",
        ),
    }


@bank.archetype("hard", "Covalent Bonding", APP)
def hard_total_valence_electrons_molecule(rng):
    mols = [
        ("H_2O", 8), ("NH_3", 8), ("CH_4", 8), ("CO_2", 16), ("O_2", 12),
        ("N_2", 10), ("Cl_2", 14), ("HCl", 8), ("SO_2", 18), ("SO_3", 24),
        ("CCl_4", 32), ("PCl_3", 26), ("H_2S", 8), ("CO", 10),
    ]
    form, tot_v = rng.choice(mols)
    return {
        "q": f"Calculate the total number of valence electrons shared or unshared across all atoms in one molecule of $\\text{{{form}}}$.",
        "a": f"${tot_v}$",
        "wrongs": numeric_distractors(tot_v, "", rng, extras=[tot_v // 2, tot_v + 2, tot_v - 2, tot_v + 4, tot_v * 2], dp=0),
        "memo": memo(
            f"Given: Molecule $\\text{{{form}}}$.",
            "Rule: Sum the valence electrons contributed by every atom in the molecule.",
            f"Calculate: Total valence electrons in $\\text{{{form}}}$ equals ${tot_v}$.",
            f"Answer: ${tot_v}$.",
        ),
    }


if __name__ == "__main__":
    bank.save()
