"""Grade 10 Physical Sciences — Atomic Structure and Periodic Table (Paper 2, Term 2)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phys10_common import (  # noqa: E402
    APP,
    COMP,
    EVAL,
    REC,
    Phys10Bank,
    fmt_num,
    memo,
    numeric_distractors,
)

bank = Phys10Bank(
    filename="paper2_physci10_atomic_structure_periodic_table.json",
    prefix="physci10_atom",
    topic_name="Atomic Structure and Periodic Table",
    paper="Paper 2",
    term=2,
    default_seed=202,
)

# Z = 1..20: (Z, symbol, name, mass_num, group, period, sp_config, family)
ELEMENTS_20 = [
    (1, "H", "Hydrogen", 1, 1, 1, "1s^{1}", "Non-metal"),
    (2, "He", "Helium", 4, 18, 1, "1s^{2}", "Noble gas"),
    (3, "Li", "Lithium", 7, 1, 2, "1s^{2} 2s^{1}", "Alkali metal"),
    (4, "Be", "Beryllium", 9, 2, 2, "1s^{2} 2s^{2}", "Alkaline earth metal"),
    (5, "B", "Boron", 11, 13, 2, "1s^{2} 2s^{2} 2p^{1}", "Metalloid"),
    (6, "C", "Carbon", 12, 14, 2, "1s^{2} 2s^{2} 2p^{2}", "Non-metal"),
    (7, "N", "Nitrogen", 14, 15, 2, "1s^{2} 2s^{2} 2p^{3}", "Non-metal"),
    (8, "O", "Oxygen", 16, 16, 2, "1s^{2} 2s^{2} 2p^{4}", "Non-metal"),
    (9, "F", "Fluorine", 19, 17, 2, "1s^{2} 2s^{2} 2p^{5}", "Halogen"),
    (10, "Ne", "Neon", 20, 18, 2, "1s^{2} 2s^{2} 2p^{6}", "Noble gas"),
    (11, "Na", "Sodium", 23, 1, 3, "1s^{2} 2s^{2} 2p^{6} 3s^{1}", "Alkali metal"),
    (12, "Mg", "Magnesium", 24, 2, 3, "1s^{2} 2s^{2} 2p^{6} 3s^{2}", "Alkaline earth metal"),
    (13, "Al", "Aluminium", 27, 13, 3, "1s^{2} 2s^{2} 2p^{6} 3s^{2} 3p^{1}", "Metal"),
    (14, "Si", "Silicon", 28, 14, 3, "1s^{2} 2s^{2} 2p^{6} 3s^{2} 3p^{2}", "Metalloid"),
    (15, "P", "Phosphorus", 31, 15, 3, "1s^{2} 2s^{2} 2p^{6} 3s^{2} 3p^{3}", "Non-metal"),
    (16, "S", "Sulphur", 32, 16, 3, "1s^{2} 2s^{2} 2p^{6} 3s^{2} 3p^{4}", "Non-metal"),
    (17, "Cl", "Chlorine", 35, 17, 3, "1s^{2} 2s^{2} 2p^{6} 3s^{2} 3p^{5}", "Halogen"),
    (18, "Ar", "Argon", 40, 18, 3, "1s^{2} 2s^{2} 2p^{6} 3s^{2} 3p^{6}", "Noble gas"),
    (19, "K", "Potassium", 39, 1, 4, "1s^{2} 2s^{2} 2p^{6} 3s^{2} 3p^{6} 4s^{1}", "Alkali metal"),
    (20, "Ca", "Calcium", 40, 2, 4, "1s^{2} 2s^{2} 2p^{6} 3s^{2} 3p^{6} 4s^{2}", "Alkaline earth metal"),
]

# ---------------------------------------------------------------------------
# EASY (Recall / Comprehension)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Subatomic Particles", REC, visual=True, weight=4.0)
def easy_protons_neutrons_electrons(rng):
    z, sym, name, a_base, grp, per, sp, fam = rng.choice(ELEMENTS_20[2:])
    a = a_base + rng.choice([0, 1, 2])
    n_neut = a - z
    if n_neut < 1:
        return None
    ask = rng.choice(["neutrons", "protons", "electrons"])
    ans = n_neut if ask == "neutrons" else z
    stem = rng.choice([
        f"A neutral atom of {name} is represented as $^{{{a}}}_{{{z}}}\\text{{{sym}}}$. How many {ask} does this atom contain?",
        f"An isotope of {name} has nuclide notation $^{{{a}}}_{{{z}}}\\text{{{sym}}}$. Determine the number of {ask} in one neutral atom.",
        f"For the neutral nuclide $^{{{a}}}_{{{z}}}\\text{{{sym}}}$ ({name}), state the number of {ask}.",
    ])
    return {
        "q": stem,
        "a": f"${ans}$",
        "wrongs": numeric_distractors(ans, "", rng, extras=[a, a + z, abs(n_neut - z) if n_neut != z else z + 2, z + 1, n_neut + 2], dp=0),
        "memo": memo(
            f"Given: Atomic number $Z = {z}$, mass number $A = {a}$ (neutral atom).",
            "Rules: Protons $= Z$; electrons $= Z$ (neutral); neutrons $N = A - Z$.",
            f"Calculate: $Z = {z}$, $N = {a} - {z} = {n_neut}$.",
            f"Answer: ${ans}$ {ask}.",
        ),
        "diagram": {"type": "bohr_atom", "z": z, "mass_number": a, "symbol": sym},
    }


@bank.archetype("easy", "Valence and Core Electrons", REC, visual=True, weight=2.0)
def easy_valence_electrons(rng):
    z, sym, name, a, grp, per, sp, fam = rng.choice(ELEMENTS_20[2:])
    val = grp if grp <= 2 else grp - 10
    ask_val = rng.choice([True, False])
    if ask_val:
        return {
            "q": f"An atom of {name} ($Z = {z}$) is in Group {grp} of the Periodic Table. How many valence electrons does a neutral {name} atom have?",
            "a": f"${val}$",
            "wrongs": [f"${k}$" for k in range(1, 9) if k != val][:6],
            "memo": memo(
                f"Given: {name} ($Z = {z}$, Group {grp}).",
                "Rule: For main-group elements, valence electrons equal the units digit of the IUPAC group number (1, 2, or 13->3 ... 18->8).",
                f"Apply: Group {grp} has ${val}$ valence {'electron' if val == 1 else 'electrons'}.",
                f"Answer: ${val}$.",
            ),
            "diagram": {"type": "bohr_atom", "z": z, "mass_number": a, "symbol": sym},
        }
    core = z - val
    return {
        "q": f"A neutral atom of {name} ($Z = {z}$) has ${val}$ valence {'electron' if val == 1 else 'electrons'}. How many core (inner-shell) electrons does it have?",
        "a": f"${core}$",
        "wrongs": numeric_distractors(core, "", rng, extras=[z, val, core + 2, abs(core - 2) or 1, a - z], dp=0),
        "memo": memo(
            f"Given: Total electrons $= Z = {z}$, valence electrons $= {val}$.",
            "Formula: Core electrons $= Z - \\text{valence electrons}$.",
            f"Calculate: ${z} - {val}$.",
            f"Answer: ${core}$.",
        ),
        "diagram": {"type": "bohr_atom", "z": z, "mass_number": a, "symbol": sym},
    }


@bank.archetype("easy", "Isotopes", REC)
def easy_isotope_definition_pair(rng):
    pairs = [
        ("^{12}_{6}\\text{C}", "^{14}_{6}\\text{C}", 6, 12, 14),
        ("^{35}_{17}\\text{Cl}", "^{37}_{17}\\text{Cl}", 17, 35, 37),
        ("^{16}_{8}\\text{O}", "^{18}_{8}\\text{O}", 8, 16, 18),
        ("^{24}_{12}\\text{Mg}", "^{26}_{12}\\text{Mg}", 12, 24, 26),
        ("^{20}_{10}\\text{Ne}", "^{22}_{10}\\text{Ne}", 10, 20, 22),
        ("^{39}_{19}\\text{K}", "^{41}_{19}\\text{K}", 19, 39, 41),
    ]
    s1, s2, z, a1, a2 = rng.choice(pairs)
    return {
        "q": f"The atoms ${s1}$ and ${s2}$ are isotopes of the same element. How do these two isotopes differ?",
        "a": f"They have the same number of protons (${z}$), but different numbers of neutrons (${a1 - z}$ vs ${a2 - z}$).",
        "wrongs": [
            f"They have different numbers of protons (${a1}$ vs ${a2}$).",
            "They have different numbers of valence electrons.",
            "They belong to different groups on the Periodic Table.",
            f"They have the same mass number (${z}$) but different atomic numbers.",
            "They have different chemical properties because their proton counts differ.",
            "One is a metal and the other is a non-metal.",
        ],
        "memo": memo(
            f"Given: Isotopes ${s1}$ and ${s2}$.",
            "Definition: Isotopes are atoms of the same element (same $Z$, same protons) with different mass numbers $A$ (different neutrons).",
            f"Compare: Protons $= {z}$ for both; neutrons $= {a1 - z}$ and ${a2 - z}$.",
            f"Answer: Same protons (${z}$), different neutrons (${a1 - z}$ vs ${a2 - z}$).",
        ),
    }


@bank.archetype("easy", "Periodic Table Families", REC)
def easy_periodic_family(rng):
    fam_elems = [e for e in ELEMENTS_20 if e[7] in ("Alkali metal", "Alkaline earth metal", "Halogen", "Noble gas")]
    z, sym, name, a, grp, per, sp, fam = rng.choice(fam_elems)
    all_fams = ["Alkali metal", "Alkaline earth metal", "Halogen", "Noble gas", "Metalloid", "Chalcogen", "Actinide"]
    wrongs = [f for f in all_fams if f != fam]
    return {
        "q": f"{name} ($\\text{{{sym}}}$, Group {grp}, Period {per}) belongs to which chemical family on the Periodic Table?",
        "a": fam,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: {name} is in Group {grp}.",
            "Periodic Table groups: Group 1 = Alkali metals; Group 2 = Alkaline earth metals; Group 17 = Halogens; Group 18 = Noble gases.",
            f"Match: Group {grp} corresponds to {fam}.",
            f"Answer: {fam}.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Comprehension / Analysis & Application)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Electron Configuration", APP, weight=2.5)
def med_aufbau_sp_notation(rng):
    el = rng.choice(ELEMENTS_20[2:])
    z, sym, name, a, grp, per, sp, fam = el
    # Generate 6 plausible wrong sp configs
    wrong_els = [e for e in ELEMENTS_20[2:] if e[0] != z]
    rng.shuffle(wrong_els)
    wrongs = [f"${e[6]}$" for e in wrong_els[:6]]
    return {
        "q": f"Write the ground-state sp (Aufbau) electron configuration for a neutral atom of {name} ($Z = {z}$).",
        "a": f"${sp}$",
        "wrongs": wrongs,
        "memo": memo(
            f"Given: {name}, $Z = {z}$ electrons.",
            "Aufbau filling order: $1s \\to 2s \\to 2p \\to 3s \\to 3p \\to 4s$ (capacities $s=2, p=6$).",
            f"Fill {z} electrons: ${sp}$.",
            f"Answer: ${sp}$.",
        ),
    }


@bank.archetype("medium", "Relative Atomic Mass", APP, weight=2.5)
def med_relative_atomic_mass_two_isotopes(rng):
    m1 = rng.randint(10, 65)
    m2 = m1 + rng.choice([1, 2, 3])
    p1 = rng.randrange(10, 95, 5)
    p2 = 100 - p1
    ar = (m1 * p1 + m2 * p2) / 100.0
    return {
        "q": f"A naturally occurring sample of element X consists of ${p1}\\%$ isotope $^{{{m1}}}\\text{{X}}$ and ${p2}\\%$ isotope $^{{{m2}}}\\text{{X}}$. Calculate the relative atomic mass $A_r$ of element X.",
        "a": f"${fmt_num(ar, 2)}$",
        "wrongs": numeric_distractors(ar, "", rng, extras=[(m1 + m2) / 2.0, (m1 * p2 + m2 * p1) / 100.0, m1, m2, ar * 2], dp=2),
        "memo": memo(
            f"Given: $^{{{m1}}}\\text{{X}}$ (${p1}\\%$) and $^{{{m2}}}\\text{{X}}$ (${p2}\\%$).",
            "Formula: $A_r = \\frac{m_1 p_1 + m_2 p_2}{100}$.",
            f"Substitute: $A_r = \\frac{{({m1})({p1}) + ({m2})({p2})}}{{100}}$.",
            f"Answer: $A_r = {fmt_num(ar, 2)}$.",
        ),
    }


@bank.archetype("medium", "Ions and Noble Gas Configuration", COMP)
def med_ion_charge_and_electrons(rng):
    ions = [
        ("Li", "Lithium", 3, "+1", 2, "1s^{2}"),
        ("Na", "Sodium", 11, "+1", 10, "1s^{2} 2s^{2} 2p^{6}"),
        ("K", "Potassium", 19, "+1", 18, "1s^{2} 2s^{2} 2p^{6} 3s^{2} 3p^{6}"),
        ("Mg", "Magnesium", 12, "+2", 10, "1s^{2} 2s^{2} 2p^{6}"),
        ("Ca", "Calcium", 20, "+2", 18, "1s^{2} 2s^{2} 2p^{6} 3s^{2} 3p^{6}"),
        ("Al", "Aluminium", 13, "+3", 10, "1s^{2} 2s^{2} 2p^{6}"),
        ("N", "Nitrogen", 7, "-3", 10, "1s^{2} 2s^{2} 2p^{6}"),
        ("O", "Oxygen", 8, "-2", 10, "1s^{2} 2s^{2} 2p^{6}"),
        ("F", "Fluorine", 9, "-1", 10, "1s^{2} 2s^{2} 2p^{6}"),
        ("S", "Sulphur", 16, "-2", 18, "1s^{2} 2s^{2} 2p^{6} 3s^{2} 3p^{6}"),
        ("Cl", "Chlorine", 17, "-1", 18, "1s^{2} 2s^{2} 2p^{6} 3s^{2} 3p^{6}"),
    ]
    sym, name, z, chg, e_cnt, sp_ion = rng.choice(ions)
    if rng.choice([True, False]):
        return {
            "q": f"An atom of {name} ($Z = {z}$) forms a stable ion to achieve a noble-gas electron configuration. What is the charge on this ion?",
            "a": f"${chg}$",
            "wrongs": [f"${c}$" for c in ["+1", "+2", "+3", "-1", "-2", "-3", "0"] if c != chg],
            "memo": memo(
                f"Given: {name} ($Z = {z}$), nearest noble gas has ${e_cnt}$ electrons.",
                "Octet/duplet rule: Atoms lose or gain valence electrons to reach a filled outer shell.",
                f"Calculate: Electron count changes from ${z}$ to ${e_cnt}$, giving charge ${chg}$.",
                f"Answer: ${chg}$.",
            ),
        }
    return {
        "q": f"How many electrons are present in a $\\text{{{sym}}}^{{{chg}}}$ ion ($Z = {z}$)?",
        "a": f"${e_cnt}$",
        "wrongs": numeric_distractors(e_cnt, "", rng, extras=[z, z + (z - e_cnt), abs(z - abs(int(chg))), e_cnt + 2, e_cnt - 2], dp=0),
        "memo": memo(
            f"Given: $\\text{{{sym}}}^{{{chg}}}$, atomic number $Z = {z}$.",
            "Rule: Positive charge means electrons lost; negative charge means electrons gained.",
            f"Calculate: Electrons $= {z} - ({chg}) = {e_cnt}$.",
            f"Answer: ${e_cnt}$.",
        ),
    }


@bank.archetype("medium", "Electron Configuration", APP)
def med_identify_from_sp(rng):
    el = rng.choice(ELEMENTS_20[2:])
    z, sym, name, a, grp, per, sp, fam = el
    others = [e for e in ELEMENTS_20[2:] if e[0] != z]
    rng.shuffle(others)
    return {
        "q": f"A neutral atom has the ground-state electron configuration ${sp}$. Identify the element and its period on the Periodic Table.",
        "a": f"{name} (Period {per})",
        "wrongs": [f"{e[2]} (Period {e[5]})" for e in others[:6]],
        "memo": memo(
            f"Given: Electron configuration ${sp}$.",
            "Rules: Total electrons $= Z$; highest principal energy level $n$ equals the period.",
            f"Count: Total electrons $= {z}$ ({name}); highest $n = {per}$.",
            f"Answer: {name} (Period {per}).",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Analysis & Application / Evaluation & Synthesis)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Relative Atomic Mass", APP, weight=2.5)
def hard_find_isotope_abundance(rng):
    m1 = rng.randint(10, 60)
    m2 = m1 + rng.choice([2, 3])
    p1 = rng.randrange(15, 86, 5)
    p2 = 100 - p1
    ar = round((m1 * p1 + m2 * p2) / 100.0, 2)
    return {
        "q": f"Element Q has a relative atomic mass of $A_r = {fmt_num(ar, 2)}$ and consists of two isotopes: $^{{{m1}}}\\text{{Q}}$ and $^{{{m2}}}\\text{{Q}}$. Calculate the percentage abundance of the lighter isotope $^{{{m1}}}\\text{{Q}}$.",
        "a": f"${p1}\\%$",
        "wrongs": [
            f"${p2}\\%$",
            f"$50\\%$",
            f"${min(99, p1 + 10)}\\%$",
            f"${max(1, p1 - 10)}\\%$",
            f"${min(99, p1 + 15)}\\%$",
            f"${max(1, p1 - 15)}\\%$",
        ],
        "memo": memo(
            f"Given: $A_r = {fmt_num(ar, 2)}$, isotopes $m_1 = {m1}$ ($x\\%$) and $m_2 = {m2}$ ($(100 - x)\\%$).",
            "Equation: $\\frac{m_1 x + m_2(100 - x)}{100} = A_r$.",
            f"Solve: ${m1}x + {m2}(100 - x) = {fmt_num(ar * 100, 1)} \\Rightarrow {m2 - m1}x = {fmt_num(m2 * 100 - ar * 100, 1)}$.",
            f"Answer: $x = {p1}\\%$.",
        ),
    }


@bank.archetype("hard", "Periodic Table Trends", EVAL)
def hard_periodic_trends(rng):
    trends = [
        (
            "moving from left to right across Period 3 (Na to Cl)",
            "first ionisation energy",
            "Increases, because effective nuclear charge increases while electrons are added to the same shell (smaller atomic radius).",
            [
                "Decreases, because more energy levels are added.",
                "Decreases, because metallic character increases.",
                "Remains constant across a period.",
                "Increases, because shielding by core electrons increases.",
                "Decreases, because nuclear charge decreases.",
                "Increases, because atoms gain extra electron shells.",
            ],
        ),
        (
            "moving down Group 1 (Li to K)",
            "atomic radius",
            "Increases, because each step down adds a new electron energy level (shell) further from the nucleus.",
            [
                "Decreases, because nuclear charge increases.",
                "Remains constant because all Group 1 elements have 1 valence electron.",
                "Decreases, because valence electrons are pulled closer.",
                "Increases, because the number of valence electrons increases.",
                "Decreases, because shielding decreases.",
                "Increases only for non-metals, not metals.",
            ],
        ),
        (
            "moving from left to right across Period 2 (Li to F)",
            "atomic radius",
            "Decreases, because increasing nuclear charge pulls the same outer shell of electrons closer to the nucleus.",
            [
                "Increases, because more electrons are added to the outer shell.",
                "Remains constant across the same period.",
                "Increases, because electron shielding increases rapidly.",
                "Decreases, because energy levels are removed.",
                "Increases, because atomic mass increases.",
                "Decreases, because elements become more metallic.",
            ],
        ),
        (
            "moving down Group 17 (F to I)",
            "electronegativity",
            "Decreases, because atomic radius and inner-shell shielding increase, weakening attraction for bonding electrons.",
            [
                "Increases, because nuclear charge increases.",
                "Remains constant within the same group.",
                "Increases, because the atoms become larger.",
                "Decreases, because valence electron count decreases.",
                "Increases, because reactivity of halogens increases down the group.",
                "Remains zero because halogens are non-metals.",
            ],
        ),
    ]
    direction, prop, ans, wrongs = rng.choice(trends)
    ctx = rng.choice(["In terms of Periodic Table trends,", "Considering electrostatic attraction and electron shells,", "When analysing Periodic Table patterns,"])
    return {
        "q": f"{ctx} how does {prop} change when {direction}, and why?",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Given: Trend in {prop} when {direction}.",
            "Periodic trends: Across a period -> higher nuclear charge, same shell; down a group -> more shells, greater shielding.",
            f"Explain: {ans}",
            f"Answer: {ans}",
        ),
    }


@bank.archetype("hard", "Electron Configuration", APP, visual=True)
def hard_deduce_element_from_ion_and_group(rng):
    # Given ion X^{q} has same electron config as Noble gas (Ne=10 or Ar=18)
    cases = [
        ("X^{+}", 11, "Sodium (Na)", 1, 3, 23),
        ("X^{2+}", 12, "Magnesium (Mg)", 2, 3, 24),
        ("X^{3+}", 13, "Aluminium (Al)", 13, 3, 27),
        ("X^{-}", 9, "Fluorine (F)", 17, 2, 19),
        ("X^{2-}", 8, "Oxygen (O)", 16, 2, 16),
        ("X^{+}", 19, "Potassium (K)", 1, 4, 39),
        ("X^{2+}", 20, "Calcium (Ca)", 2, 4, 40),
        ("X^{-}", 17, "Chlorine (Cl)", 17, 3, 35),
        ("X^{2-}", 16, "Sulphur (S)", 16, 3, 32),
    ]
    ion_sym, z, name, grp, per, mass_n = rng.choice(cases)
    noble_e = 10 if z <= 13 else 18
    noble_name = "Neon (Ne)" if noble_e == 10 else "Argon (Ar)"
    others = [c[2] for c in cases if c[2] != name]
    return {
        "q": f"An ion ${ion_sym}$ has the exact same electron configuration as {noble_name} ($Z = {noble_e}$). Identify the neutral element X.",
        "a": name,
        "wrongs": others[:6],
        "memo": memo(
            f"Given: Ion ${ion_sym}$ has ${noble_e}$ electrons.",
            "Rule: Positive ion lost electrons ($Z = e^- + |q|$); negative ion gained electrons ($Z = e^- - |q|$).",
            f"Calculate: Neutral atom X has $Z = {z}$, which is {name}.",
            f"Answer: {name}.",
        ),
        "diagram": {"type": "bohr_atom", "z": z, "mass_number": mass_n, "symbol": name.split("(")[1][:-1]},
    }


@bank.archetype("hard", "Relative Atomic Mass", APP)
def hard_three_isotope_ar(rng):
    m1 = rng.randint(20, 40)
    m2 = m1 + 1
    m3 = m1 + 2
    p1 = rng.randrange(50, 81, 5)
    p2 = rng.randrange(5, 95 - p1, 5)
    p3 = 100 - p1 - p2
    if p3 <= 0:
        return None
    ar = (m1 * p1 + m2 * p2 + m3 * p3) / 100.0
    return {
        "q": f"An element has three isotopes: $^{{{m1}}}\\text{{E}}$ (${p1}\\%$), $^{{{m2}}}\\text{{E}}$ (${p2}\\%$), and $^{{{m3}}}\\text{{E}}$ (${p3}\\%$). Calculate its relative atomic mass $A_r$.",
        "a": f"${fmt_num(ar, 2)}$",
        "wrongs": numeric_distractors(ar, "", rng, extras=[(m1 + m2 + m3) / 3.0, m1, m2, m3, ar + 1.0, ar - 1.0], dp=2),
        "memo": memo(
            f"Given: $^{{{m1}}}\\text{{E}}$ (${p1}\\%$), $^{{{m2}}}\\text{{E}}$ (${p2}\\%$), $^{{{m3}}}\\text{{E}}$ (${p3}\\%$).",
            "Formula: $A_r = \\frac{m_1 p_1 + m_2 p_2 + m_3 p_3}{100}$.",
            f"Substitute: $A_r = \\frac{{({m1})({p1}) + ({m2})({p2}) + ({m3})({p3})}}{{100}}$.",
            f"Answer: $A_r = {fmt_num(ar, 2)}$.",
        ),
    }


if __name__ == "__main__":
    bank.save()
