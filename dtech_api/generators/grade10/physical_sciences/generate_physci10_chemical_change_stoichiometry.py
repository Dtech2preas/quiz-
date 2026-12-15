"""Grade 10 Physical Sciences — Chemical Change and Stoichiometry (Paper 2, Term 2–3)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phys10_common import (  # noqa: E402
    APP,
    COMP,
    EVAL,
    N_AVOGADRO,
    REC,
    V_MOLAR_STP,
    Phys10Bank,
    fmt_num,
    fmt_qty,
    fmt_sci,
    fmt_sci_qty,
    memo,
    numeric_distractors,
)

bank = Phys10Bank(
    filename="paper2_physci10_chemical_change_stoichiometry.json",
    prefix="physci10_stoich",
    topic_name="Chemical Change and Stoichiometry",
    paper="Paper 2",
    term=3,
    default_seed=204,
)

# (formula_tex, name, M in g/mol) using standard DBE Ar values
COMPOUNDS_M = [
    ("H_2O", "water", 18.0),
    ("CO_2", "carbon dioxide", 44.0),
    ("NH_3", "ammonia", 17.0),
    ("CH_4", "methane", 16.0),
    ("NaCl", "sodium chloride", 58.5),
    ("NaOH", "sodium hydroxide", 40.0),
    ("HCl", "hydrochloric acid", 36.5),
    ("H_2SO_4", "sulphuric acid", 98.0),
    ("CaCO_3", "calcium carbonate", 100.0),
    ("MgO", "magnesium oxide", 40.0),
    ("CuSO_4", "copper(II) sulphate", 159.5),
    ("Na_2CO_3", "sodium carbonate", 106.0),
    ("KCl", "potassium chloride", 74.5),
    ("Ca(OH)_2", "calcium hydroxide", 74.0),
    ("Al_2O_3", "aluminium oxide", 102.0),
    ("Fe_2O_3", "iron(III) oxide", 160.0),
]

# ---------------------------------------------------------------------------
# EASY (Recall / Comprehension)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Physical vs Chemical Change", REC, term=2)
def easy_physical_vs_chemical_change(rng):
    phys = [
        "melting of ice into liquid water",
        "dissolving table salt in water",
        "boiling ethanol to form vapour",
        "crushing limestone into fine powder",
        "sublimation of dry ice",
    ]
    chem = [
        "rusting of an iron nail in moist air",
        "burning magnesium ribbon in oxygen",
        "neutralisation of hydrochloric acid with sodium hydroxide",
        "electrolysis of water into hydrogen and oxygen gas",
        "thermal decomposition of calcium carbonate",
    ]
    is_chem = rng.choice([True, False])
    proc = rng.choice(chem if is_chem else phys)
    ans = "Chemical change, because new substances with different chemical properties are formed." if is_chem else "Physical change, because no new chemical substances are formed and the process is easily reversible."
    wrongs = [
        "Physical change, because no new chemical substances are formed and the process is easily reversible." if is_chem else "Chemical change, because new substances with different chemical properties are formed.",
        "Nuclear change, because atomic nuclei are altered.",
        "Chemical change, because only the state of matter changes.",
        "Physical change, because mass is not conserved.",
        "Chemical change, because the molecules simply move further apart.",
        "Physical change, because chemical bonds are permanently rearranged into new products.",
    ]
    return {
        "q": f"Classify the following process as a physical or chemical change: {proc}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Given: Process is {proc}.",
            "Distinction: Physical changes alter phase/shape without changing chemical identity; chemical changes form new substances.",
            f"Classify: {ans}",
            f"Answer: {ans}",
        ),
    }


@bank.archetype("easy", "Conservation of Mass", COMP, term=2)
def easy_conservation_of_mass(rng):
    m1 = rng.randint(8, 45)
    m2 = rng.randint(10, 60)
    m_prod1 = rng.randint(6, m1 + m2 - 4)
    m_prod2 = m1 + m2 - m_prod1
    return {
        "q": f"In a closed reaction vessel, ${m1}\\text{{ g}}$ of reactant A reacts completely with ${m2}\\text{{ g}}$ of reactant B to produce ${m_prod1}\\text{{ g}}$ of product C and an unknown mass of product D. According to the Law of Conservation of Mass, what mass of product D is formed?",
        "a": fmt_qty(m_prod2, "g", dp=1),
        "wrongs": numeric_distractors(m_prod2, "g", rng, extras=[m1 + m2, m_prod1, abs(m1 - m2), m_prod2 * 2, m_prod2 / 2.0], dp=1),
        "memo": memo(
            f"Given: $m_A = {m1}\\text{{ g}}$, $m_B = {m2}\\text{{ g}}$, $m_C = {m_prod1}\\text{{ g}}$.",
            "Law of Conservation of Mass: $\\text{Total mass of reactants} = \\text{Total mass of products}$.",
            f"Calculate: $m_D = ({m1} + {m2}) - {m_prod1}$.",
            f"Answer: $m_D = {m_prod2}\\text{{ g}}$.",
        ),
    }


@bank.archetype("easy", "Molar Mass and Mole Concept", REC, weight=2.5)
def easy_molar_mass_calc(rng):
    form, name, M = rng.choice(COMPOUNDS_M)
    # Vary context phrasing
    ctx = rng.choice([
        f"Calculate the molar mass $M$ of {name} ($\\text{{{form}}}$).",
        f"Determine the mass of $1\\text{{ mol}}$ of {name}, $\\text{{{form}}}$.",
        f"Using standard relative atomic masses, find the molar mass of $\\text{{{form}}}$.",
    ])
    return {
        "q": ctx,
        "a": fmt_qty(M, "g\\cdot mol^{-1}", dp=1),
        "wrongs": numeric_distractors(M, "g\\cdot mol^{-1}", rng, extras=[M * 2, M / 2.0, M + 16, abs(M - 12), M + 2], dp=1),
        "memo": memo(
            f"Given: Formula $\\text{{{form}}}$ ({name}).",
            "Rule: Sum the relative atomic masses of all atoms in one formula unit ($\\text{H}=1, \\text{C}=12, \\text{N}=14, \\text{O}=16, \\text{Na}=23, \\text{Mg}=24, \\text{Al}=27, \\text{S}=32, \\text{Cl}=35.5, \\text{K}=39, \\text{Ca}=40, \\text{Fe}=56, \\text{Cu}=63.5$).",
            f"Sum: $M(\\text{{{form}}}) = {fmt_num(M, 1)}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$.",
            f"Answer: ${fmt_num(M, 1)}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$.",
        ),
    }


@bank.archetype("easy", "Molar Mass and Mole Concept", REC, weight=2.5)
def easy_n_eq_m_over_M(rng):
    form, name, M = rng.choice(COMPOUNDS_M)
    n = rng.choice([0.2, 0.25, 0.5, 0.75, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0])
    m = n * M
    if rng.choice([True, False]):
        return {
            "q": f"Calculate the number of moles in ${fmt_num(m, 2)}\\text{{ g}}$ of {name} ($\\text{{{form}}}$, $M = {fmt_num(M, 1)}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$).",
            "a": fmt_qty(n, "mol", dp=2),
            "wrongs": numeric_distractors(n, "mol", rng, extras=[m * M, M / m, n * 2, n / 2.0], dp=2),
            "memo": memo(
                f"Given: $m = {fmt_num(m, 2)}\\text{{ g}}$, $M = {fmt_num(M, 1)}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$.",
                "Formula: $n = \\frac{m}{M}$.",
                f"Substitute: $n = \\frac{{{fmt_num(m, 2)}}}{{{fmt_num(M, 1)}}}$.",
                f"Answer: $n = {fmt_num(n, 2)}\\text{{ mol}}$.",
            ),
        }
    return {
        "q": f"Calculate the mass of ${fmt_num(n, 2)}\\text{{ mol}}$ of {name} ($\\text{{{form}}}$, $M = {fmt_num(M, 1)}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$).",
        "a": fmt_qty(m, "g", dp=2),
        "wrongs": numeric_distractors(m, "g", rng, extras=[n / M, M / n, m * 2, m / 2.0], dp=2),
        "memo": memo(
            f"Given: $n = {fmt_num(n, 2)}\\text{{ mol}}$, $M = {fmt_num(M, 1)}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$.",
            "Formula: $m = nM$.",
            f"Substitute: $m = ({fmt_num(n, 2)})({fmt_num(M, 1)})$.",
            f"Answer: $m = {fmt_num(m, 2)}\\text{{ g}}$.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Comprehension / Analysis & Application)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Balancing Equations", APP, term=2)
def med_balance_equation_coeff(rng):
    eqs = [
        ("a\\text{H}_2 + \\text{O}_2 \\to 2\\text{H}_2\\text{O}", "a", 2),
        ("2\\text{Mg} + \\text{O}_2 \\to b\\text{MgO}", "b", 2),
        ("\\text{N}_2 + a\\text{H}_2 \\to 2\\text{NH}_3", "a", 3),
        ("a\\text{Fe} + 3\\text{O}_2 \\to 2\\text{Fe}_2\\text{O}_3", "a", 4),
        ("\\text{CH}_4 + a\\text{O}_2 \\to \\text{CO}_2 + 2\\text{H}_2\\text{O}", "a", 2),
        ("2\\text{KClO}_3 \\to 2\\text{KCl} + a\\text{O}_2", "a", 3),
        ("a\\text{Al} + 3\\text{O}_2 \\to 2\\text{Al}_2\\text{O}_3", "a", 4),
        ("\\text{CaCO}_3 + a\\text{HCl} \\to \\text{CaCl}_2 + \\text{H}_2\\text{O} + \\text{CO}_2", "a", 2),
        ("a\\text{Na} + 2\\text{H}_2\\text{O} \\to 2\\text{NaOH} + \\text{H}_2", "a", 2),
        ("\\text{Fe}_2\\text{O}_3 + a\\text{CO} \\to 2\\text{Fe} + 3\\text{CO}_2", "a", 3),
    ]
    eq, var, ans = rng.choice(eqs)
    ctx = rng.choice(["Determine the stoichiometric coefficient", "Find the integer coefficient", "What is the balancing coefficient"])
    return {
        "q": f"{ctx} ${var}$ in the balanced reaction: ${eq}$.",
        "a": f"${ans}$",
        "wrongs": [f"${k}$" for k in range(1, 8) if k != ans],
        "memo": memo(
            f"Given: Unbalanced coefficient ${var}$ in ${eq}$.",
            "Conservation of atoms: The number of atoms of each element must be equal on both sides.",
            f"Balance: Setting ${var} = {ans}$ balances every element.",
            f"Answer: ${var} = {ans}$.",
        ),
    }


@bank.archetype("medium", "Molar Gas Volume at STP", APP, visual=True, weight=2.5)
def med_stp_gas_volume(rng):
    gas_form, gas_name, M_gas = rng.choice([("O_2", "oxygen", 32.0), ("CO_2", "carbon dioxide", 44.0), ("H_2", "hydrogen", 2.0), ("N_2", "nitrogen", 28.0), ("NH_3", "ammonia", 17.0)])
    n = rng.choice([0.25, 0.5, 0.75, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0])
    V = n * V_MOLAR_STP
    if rng.choice([True, False]):
        return {
            "q": f"Calculate the volume occupied by ${fmt_num(n, 2)}\\text{{ mol}}$ of {gas_name} gas ($\\text{{{gas_form}}}$) at STP ($V_m = 22.4\\text{{ dm}}^{{3}}\\cdot\\text{{mol}}^{{-1}}$).",
            "a": fmt_qty(V, "dm^{3}", dp=2),
            "wrongs": numeric_distractors(V, "dm^{3}", rng, extras=[V_MOLAR_STP / n, n * M_gas, V * 2, V / 2.0], dp=2),
            "memo": memo(
                f"Given: $n = {fmt_num(n, 2)}\\text{{ mol}}$, $V_m = 22.4\\text{{ dm}}^{{3}}\\cdot\\text{{mol}}^{{-1}}$ at STP.",
                "Formula: $V = n V_m$.",
                f"Substitute: $V = ({fmt_num(n, 2)})(22.4)$.",
                f"Answer: $V = {fmt_num(V, 2)}\\text{{ dm}}^{{3}}$.",
            ),
            "diagram": {"type": "stoichiometry_flask", "title": f"{gas_name.capitalize()} at STP", "gas": gas_form, "stp": True},
        }
    return {
        "q": f"A sample of {gas_name} gas ($\\text{{{gas_form}}}$) occupies ${fmt_num(V, 2)}\\text{{ dm}}^{{3}}$ at STP ($V_m = 22.4\\text{{ dm}}^{{3}}\\cdot\\text{{mol}}^{{-1}}$). Calculate the number of moles of gas present.",
        "a": fmt_qty(n, "mol", dp=2),
        "wrongs": numeric_distractors(n, "mol", rng, extras=[V * V_MOLAR_STP, V / M_gas, n * 2, n / 2.0], dp=2),
        "memo": memo(
            f"Given: $V = {fmt_num(V, 2)}\\text{{ dm}}^{{3}}$, $V_m = 22.4\\text{{ dm}}^{{3}}\\cdot\\text{{mol}}^{{-1}}$ at STP.",
            "Formula: $n = \\frac{V}{V_m}$.",
            f"Substitute: $n = \\frac{{{fmt_num(V, 2)}}}{{22.4}}$.",
            f"Answer: $n = {fmt_num(n, 2)}\\text{{ mol}}$.",
        ),
        "diagram": {"type": "stoichiometry_flask", "title": f"{gas_name.capitalize()} at STP", "gas": gas_form, "stp": True},
    }


@bank.archetype("medium", "Solution Concentration", APP, weight=2.5)
def med_concentration_cm3(rng):
    form, name, M = rng.choice([("NaOH", "sodium hydroxide", 40.0), ("NaCl", "sodium chloride", 58.5), ("Na_2CO_3", "sodium carbonate", 106.0), ("KCl", "potassium chloride", 74.5)])
    n = rng.choice([0.1, 0.2, 0.25, 0.4, 0.5, 0.6, 0.8, 1.0])
    m = n * M
    vol_cm3 = rng.choice([200, 250, 400, 500])
    vol_dm3 = vol_cm3 / 1000.0
    c = n / vol_dm3
    return {
        "q": f"A learner dissolves ${fmt_num(m, 2)}\\text{{ g}}$ of {name} ($\\text{{{form}}}$, $M = {fmt_num(M, 1)}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$) in water to make ${vol_cm3}\\text{{ cm}}^{{3}}$ of solution. Calculate the molar concentration of the solution.",
        "a": fmt_qty(c, "mol\\cdot dm^{-3}", dp=2),
        "wrongs": numeric_distractors(c, "mol\\cdot dm^{-3}", rng, extras=[c / 1000.0, n * vol_dm3, m / vol_dm3, c * 2, c / 2.0], dp=2),
        "memo": memo(
            f"Given: $m = {fmt_num(m, 2)}\\text{{ g}}$, $M = {fmt_num(M, 1)}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$, $V = {vol_cm3}\\text{{ cm}}^{{3}} = {fmt_num(vol_dm3, 3)}\\text{{ dm}}^{{3}}$.",
            "Formulas: $n = \\frac{m}{M}$ and $c = \\frac{n}{V}$.",
            f"Calculate: $n = {fmt_num(n, 2)}\\text{{ mol}}$, $c = \\frac{{{fmt_num(n, 2)}}}{{{fmt_num(vol_dm3, 3)}}}$.",
            f"Answer: $c = {fmt_num(c, 2)}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$.",
        ),
    }


@bank.archetype("medium", "Avogadro Constant", APP, weight=2.0)
def med_avogadro_particles(rng):
    form, name, M = rng.choice(COMPOUNDS_M[:10])
    n = round(rng.uniform(0.2, 4.5), 2)
    N = n * N_AVOGADRO
    return {
        "q": f"How many formula units (or molecules) are present in ${fmt_num(n, 2)}\\text{{ mol}}$ of {name} ($\\text{{{form}}}$)? ($N_A = 6.02 \\times 10^{{23}}\\text{{ mol}}^{{-1}}$)",
        "a": fmt_sci_qty(N, "particles", sig=3),
        "wrongs": numeric_distractors(N, "particles", rng, extras=[N_AVOGADRO / n, N * 10, N / 10, N * 2, N / 2.0], sci=True, sig=3),
        "memo": memo(
            f"Given: $n = {fmt_num(n, 2)}\\text{{ mol}}$, $N_A = 6.02 \\times 10^{{23}}\\text{{ mol}}^{{-1}}$.",
            "Formula: $N = n N_A$.",
            f"Substitute: $N = ({fmt_num(n, 2)})(6.02 \\times 10^{{23}})$.",
            f"Answer: $N = {fmt_sci(N, 3)}\\text{{ particles}}$.",
        ),
    }


@bank.archetype("medium", "Aqueous Reactions", COMP, term=2)
def med_aqueous_precipitation_tests(rng):
    tests = [
        ("chloride ions ($\\text{Cl}^-$)", "$\\text{AgNO}_3(aq)$", "white precipitate of $\\text{AgCl}$"),
        ("bromide ions ($\\text{Br}^-$)", "$\\text{AgNO}_3(aq)$", "cream precipitate of $\\text{AgBr}$"),
        ("iodide ions ($\\text{I}^-$)", "$\\text{AgNO}_3(aq)$", "yellow precipitate of $\\text{AgI}$"),
        ("sulphate ions ($\\text{SO}_4^{2-}$)", "$\\text{BaCl}_2(aq)$ acidified with $\\text{HNO}_3$", "white precipitate of $\\text{BaSO}_4$ that does not dissolve in acid"),
        ("carbonate ions ($\\text{CO}_3^{2-}$)", "$\\text{BaCl}_2(aq)$ followed by nitric acid", "white precipitate of $\\text{BaCO}_3$ that dissolves with fizzing in acid"),
    ]
    ion, reagent, obs = rng.choice(tests)
    wrongs = [t[2] for t in tests if t[2] != obs] + ["no visible reaction or precipitate", "bright blue gas evolution"]
    return {
        "q": f"In a qualitative aqueous test for {ion}, {reagent} is added to the test solution. What positive result is observed?",
        "a": f"A {obs}.",
        "wrongs": [f"A {w}." if not w.startswith("no ") else w.capitalize() + "." for w in wrongs[:6]],
        "memo": memo(
            f"Given: Testing for {ion} using {reagent}.",
            "Grade 10 CAPS ion tests: Halides react with $\\text{Ag}^+$ to form silver halide precipitates; $\\text{SO}_4^{2-}$ forms insoluble $\\text{BaSO}_4$.",
            f"Observe: {obs}.",
            f"Answer: A {obs}.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Analysis & Application / Evaluation & Synthesis)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Percentage Composition", APP, weight=2.5)
def hard_percentage_composition(rng):
    # (formula, element_sym, element_mass_total, molar_mass)
    items = [
        ("CaCO_3", "Ca", 40.0, 100.0),
        ("CaCO_3", "O", 48.0, 100.0),
        ("H_2SO_4", "S", 32.0, 98.0),
        ("H_2SO_4", "O", 64.0, 98.0),
        ("Na_2CO_3", "Na", 46.0, 106.0),
        ("Fe_2O_3", "Fe", 112.0, 160.0),
        ("Al_2O_3", "Al", 54.0, 102.0),
        ("CuSO_4", "Cu", 63.5, 159.5),
        ("NH_3", "N", 14.0, 17.0),
        ("CO_2", "C", 12.0, 44.0),
        ("NaOH", "Na", 23.0, 40.0),
        ("MgO", "Mg", 24.0, 40.0),
    ]
    form, el, el_m, M = rng.choice(items)
    pct = (el_m / M) * 100.0
    return {
        "q": f"Calculate the percentage by mass of {el} in $\\text{{{form}}}$ ($M = {fmt_num(M, 1)}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$).",
        "a": f"${fmt_num(pct, 1)}\\%$",
        "wrongs": [
            f"${fmt_num(100.0 - pct, 1)}\\%$",
            f"${fmt_num(pct / 2.0, 1)}\\%$",
            f"${fmt_num(min(99.0, pct * 1.5), 1)}\\%$",
            f"${fmt_num(el_m, 1)}\\%$",
            f"${fmt_num((M - el_m) / M * 100.0 / 2.0, 1)}\\%$",
            f"${fmt_num(max(1.0, pct - 12.0), 1)}\\%$",
        ],
        "memo": memo(
            f"Given: $\\text{{{form}}}$, mass of {el} per mole $= {fmt_num(el_m, 1)}\\text{{ g}}$, $M = {fmt_num(M, 1)}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$.",
            "Formula: $\\%\\text{ mass} = \\frac{m_{\\text{element}}}{M_{\\text{compound}}} \\times 100\\%$.",
            f"Substitute: $\\%\\text{{ {el}}} = \\frac{{{fmt_num(el_m, 1)}}}{{{fmt_num(M, 1)}}} \\times 100\\%$.",
            f"Answer: ${fmt_num(pct, 1)}\\%$.",
        ),
    }


@bank.archetype("hard", "Empirical Formula", APP, weight=2.5)
def hard_empirical_formula_from_pct(rng):
    # Clean compounds with exact percentages (Ar: C=12, H=1, O=16, N=14, S=32, Mg=24, Fe=56)
    cases = [
        ("CH_2O", [("C", 40.0, 12.0), ("H", 6.7, 1.0), ("O", 53.3, 16.0)]),
        ("NO_2", [("N", 30.4, 14.0), ("O", 69.6, 16.0)]),
        ("SO_3", [("S", 40.0, 32.0), ("O", 60.0, 16.0)]),
        ("SO_2", [("S", 50.0, 32.0), ("O", 50.0, 16.0)]),
        ("Fe_2O_3", [("Fe", 70.0, 56.0), ("O", 30.0, 16.0)]),
        ("MgO", [("Mg", 60.0, 24.0), ("O", 40.0, 16.0)]),
        ("CH_4", [("C", 75.0, 12.0), ("H", 25.0, 1.0)]),
        ("C_2H_6O", [("C", 52.2, 12.0), ("H", 13.0, 1.0), ("O", 34.8, 16.0)]),
        ("N_2O_5", [("N", 25.9, 14.0), ("O", 74.1, 16.0)]),
    ]
    emp, parts = rng.choice(cases)
    desc = ", ".join(f"${pct}\\%$ {sym}" for sym, pct, _ in parts)
    el_syms = [p[0] for p in parts]
    if len(el_syms) == 2:
        a, b = el_syms
        cands = [f"$\\text{{{a}{b}}}$", f"$\\text{{{a}_2{b}}}$", f"$\\text{{{a}{b}_2}}$", f"$\\text{{{a}_2{b}_3}}$", f"$\\text{{{a}_3{b}_2}}$", f"$\\text{{{a}{b}_3}}$", f"$\\text{{{a}_2{b}_5}}$"]
    else:
        a, b, c = el_syms
        cands = [f"$\\text{{{a}{b}{c}}}$", f"$\\text{{{a}_2{b}{c}}}$", f"$\\text{{{a}{b}_2{c}}}$", f"$\\text{{{a}{b}{c}_2}}$", f"$\\text{{{a}_2{b}_4{c}}}$", f"$\\text{{{a}_2{b}_6{c}}}$", f"$\\text{{{a}_3{b}_4{c}}}$"]
    ans = f"$\\text{{{emp}}}$"
    wrongs = [w for w in cands if w != ans]
    return {
        "q": f"A compound has the percentage composition by mass: {desc}. Determine its empirical formula.",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: {desc} (assume $100\\text{{ g}}$ sample).",
            "Steps: Divide each mass by its $A_r$ to get moles, then divide all mole values by the smallest mole value.",
            f"Ratio: Dividing by the smallest mole value gives the simplest whole-number ratio {emp}.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("hard", "Reaction Stoichiometry", APP, visual=True, weight=4.0)
def hard_stoich_mass_to_stp_gas(rng):
    # Clean 1:1 or 1:2 reactions producing a gas at STP
    rxns = [
        ("CaCO_3(s) + 2HCl(aq) \\to CaCl_2(aq) + H_2O(l) + CO_2(g)", "CaCO_3", 100.0, 1, "CO_2", 1),
        ("Mg(s) + 2HCl(aq) \\to MgCl_2(aq) + H_2(g)", "Mg", 24.0, 1, "H_2", 1),
        ("2Na(s) + 2H_2O(l) \\to 2NaOH(aq) + H_2(g)", "Na", 23.0, 2, "H_2", 1),
        ("2KClO_3(s) \\to 2KCl(s) + 3O_2(g)", "KClO_3", 122.5, 2, "O_2", 3),
    ]
    eq, r_sym, M_r, c_r, g_sym, c_g = rng.choice(rxns)
    n_r = round(rng.uniform(0.08, 4.80), 2)
    m_r = n_r * M_r
    n_g = n_r * (c_g / c_r)
    V_g = n_g * V_MOLAR_STP
    return {
        "q": f"Consider the balanced equation: ${eq}$. If ${fmt_num(m_r, 2)}\\text{{ g}}$ of $\\text{{{r_sym}}}$ ($M = {fmt_num(M_r, 1)}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$) reacts completely, calculate the volume of $\\text{{{g_sym}}}$ gas produced at STP ($V_m = 22.4\\text{{ dm}}^{{3}}\\cdot\\text{{mol}}^{{-1}}$).",
        "a": fmt_qty(V_g, "dm^{3}", dp=2),
        "wrongs": numeric_distractors(V_g, "dm^{3}", rng, extras=[n_r * V_MOLAR_STP, V_g * 2, V_g / 2.0, n_g], dp=2),
        "memo": memo(
            f"Given: $m(\\text{{{r_sym}}}) = {fmt_num(m_r, 2)}\\text{{ g}}$, $M = {fmt_num(M_r, 1)}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$, mole ratio $\\text{{{r_sym}}} : \\text{{{g_sym}}} = {c_r} : {c_g}$.",
            "Steps: $n(\\text{reactant}) = \\frac{m}{M}$, apply mole ratio, then $V = n(\\text{gas}) V_m$.",
            f"Calculate: $n(\\text{{{r_sym}}}) = {fmt_num(n_r, 2)}\\text{{ mol}}$, $n(\\text{{{g_sym}}}) = {fmt_num(n_g, 2)}\\text{{ mol}}$, $V = ({fmt_num(n_g, 2)})(22.4)$.",
            f"Answer: $V = {fmt_num(V_g, 2)}\\text{{ dm}}^{{3}}$.",
        ),
        "diagram": {"type": "stoichiometry_flask", "title": f"Gas Produced: {g_sym}", "gas": g_sym, "stp": True},
    }


@bank.archetype("hard", "Water of Crystallisation", EVAL, weight=3.0)
def hard_water_of_crystallisation(rng):
    # Anhydrous salt + x H2O
    salts = [
        ("CuSO_4", 159.5, [5]),
        ("Na_2CO_3", 106.0, [1, 7, 10]),
        ("MgSO_4", 120.0, [7]),
        ("BaCl_2", 208.0, [2]),
        ("CaSO_4", 136.0, [2]),
    ]
    salt_sym, M_salt, x_choices = rng.choice(salts)
    x_val = rng.choice(x_choices)
    n_salt = round(rng.uniform(0.05, 2.50), 2)
    m_anhyd = n_salt * M_salt
    m_water = n_salt * x_val * 18.0
    m_hyd = m_anhyd + m_water
    return {
        "q": f"A ${fmt_num(m_hyd, 2)}\\text{{ g}}$ sample of hydrated $\\text{{{salt_sym}}}\\cdot x\\text{{H}}_2\\text{{O}}$ is heated until all water of crystallisation is driven off, leaving ${fmt_num(m_anhyd, 2)}\\text{{ g}}$ of anhydrous $\\text{{{salt_sym}}}$ ($M = {fmt_num(M_salt, 1)}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$). Determine the integer value of $x$ ($M(\\text{{H}}_2\\text{{O}}) = 18\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$).",
        "a": f"${x_val}$",
        "wrongs": [f"${k}$" for k in range(1, 12) if k != x_val][:6],
        "memo": memo(
            f"Given: $m_{{\\text{{hydrated}}}} = {fmt_num(m_hyd, 2)}\\text{{ g}}$, $m_{{\\text{{anhydrous}}}} = {fmt_num(m_anhyd, 2)}\\text{{ g}}$.",
            "Steps: $m(\\text{H}_2\\text{O}) = m_{{\\text{hyd}}} - m_{{\\text{anhyd}}}$; $x = \\frac{n(\\text{H}_2\\text{O})}{n(\\text{salt})}$.",
            f"Calculate: $m(\\text{{H}}_2\\text{{O}}) = {fmt_num(m_water, 2)}\\text{{ g}}$, $n(\\text{{H}}_2\\text{{O}}) = {fmt_num(n_salt * x_val, 3)}\\text{{ mol}}$, $n(\\text{{{salt_sym}}}) = {fmt_num(n_salt, 3)}\\text{{ mol}}$.",
            f"Answer: $x = {x_val}$.",
        ),
    }


if __name__ == "__main__":
    bank.save()
