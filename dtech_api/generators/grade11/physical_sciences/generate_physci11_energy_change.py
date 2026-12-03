import json
import os
import random
import time


def generate_physci11_energy_change():
    t0 = time.time()
    random.seed(11202)

    targets = {"easy": 300, "medium": 500, "hard": 200}
    diff_counts = {"easy": 0, "medium": 0, "hard": 0}
    seen_texts = set()
    questions = []

    topic = "Energy and Chemical Change"
    paper = "paper2"
    prefix = "PS11_P2_ENE"

    def add_q(diff, subtopic, q_text, correct, wrongs, explanation, cognitive=None, diagram=None):
        if diff_counts[diff] >= targets[diff]:
            return False
        q_clean = q_text.strip()
        if q_clean in seen_texts:
            return False
        corr = str(correct).strip()
        clean_wrongs = []
        w_seen = set()
        for w in wrongs:
            ws = str(w).strip()
            if ws and ws != corr and ws not in w_seen:
                w_seen.add(ws)
                clean_wrongs.append(ws)
        if len(clean_wrongs) < 6:
            return False

        seen_texts.add(q_clean)
        diff_counts[diff] += 1
        cog = cognitive or ("Knowledge" if diff == "easy" else ("Application" if diff == "medium" else "Analysis"))
        q_obj = {
            "id": f"{prefix}_{len(questions)+1:04d}",
            "topic": topic,
            "subtopic": subtopic,
            "paper": paper,
            "difficulty": diff,
            "question": q_clean,
            "correct_answer": corr,
            "wrong_answers_pool": clean_wrongs[:8],
            "explanation": explanation.strip(),
            "tags": {
                "grade": "11",
                "subject": "Physical Sciences",
                "paper": paper,
                "topic": topic,
                "subtopic": subtopic,
                "cognitive_level": cog,
                "difficulty": diff,
            },
        }
        if diagram:
            q_obj["diagram"] = diagram
        questions.append(q_obj)
        return True

    # ==========================================================
    # 1. EASY (300): Concepts, Exo vs Endo Classification, Bond Breaking vs Forming
    # ==========================================================
    easy_concepts = [
        ("A chemical reaction that releases thermal energy to the surroundings ($\\Delta H < 0$) is called...", "an exothermic reaction",
         ["an endothermic reaction", "an isothermic reaction", "a photochemical reaction", "a decomposition reaction", "an equilibrium reaction", "a reversible reaction", "an adiabatic reaction"],
         "Exothermic reactions release energy to the surroundings, so $H_{\\text{products}} < H_{\\text{reactants}}$ and $\\Delta H < 0$.",
         {"type": "energy_profile", "type_reaction": "exothermic", "catalyzed": False, "delta_h_label": "ΔH < 0"}),
        ("A chemical reaction that absorbs energy from the surroundings ($\\Delta H > 0$) is called...", "an endothermic reaction",
         ["an exothermic reaction", "a combustion reaction", "a neutralisation reaction", "a nuclear reaction", "an isobaric reaction", "a precipitation reaction", "a condensation reaction"],
         "Endothermic reactions absorb energy from the surroundings, so $H_{\\text{products}} > H_{\\text{reactants}}$ and $\\Delta H > 0$.",
         {"type": "energy_profile", "type_reaction": "endothermic", "catalyzed": False, "delta_h_label": "ΔH > 0"}),
        ("The minimum energy required to start a chemical reaction is called the...", "activation energy ($E_a$)",
         ["heat of reaction ($\\Delta H$)", "enthalpy of products", "kinetic energy", "bond dissociation energy", "ionisation energy", "activated complex", "potential energy"],
         "Activation energy ($E_a$) is the minimum energy colliding particles must possess for an effective collision.",
         {"type": "energy_profile", "type_reaction": "exothermic", "catalyzed": False, "delta_h_label": "ΔH"}),
        ("The unstable, high-energy transition state formed at the peak of an energy profile diagram is called the...", "activated complex",
         ["catalyst", "limiting reagent", "enthalpy change", "product", "reactant", "spectator ion", "intermediate salt"],
         "The activated complex is the temporary, unstable arrangement of atoms at maximum potential energy.",
         {"type": "energy_profile", "type_reaction": "exothermic", "catalyzed": False, "delta_h_label": "ΔH"}),
        ("How does adding a catalyst affect the activation energy ($E_a$) and heat of reaction ($\\Delta H$)?", "Lowers $E_a$ and leaves $\\Delta H$ unchanged",
         ["Increases $E_a$ and leaves $\\Delta H$ unchanged", "Lowers both $E_a$ and $\\Delta H$", "Increases both $E_a$ and $\\Delta H$", "Leaves $E_a$ unchanged and lowers $\\Delta H$", "Leaves $E_a$ unchanged and increases $\\Delta H$", "Doubles $E_a$ and halves $\\Delta H$", "Eliminates $\\Delta H$ completely"],
         "A catalyst provides an alternative pathway of lower $E_a$, leaving reactant and product enthalpies (and $\\Delta H$) unchanged.",
         {"type": "energy_profile", "type_reaction": "exothermic", "catalyzed": True, "delta_h_label": "ΔH"}),
        ("Is bond breaking an endothermic or exothermic process?", "Endothermic, because energy must be absorbed to overcome attractive forces",
         ["Exothermic, because energy is released when bonds snap", "Isothermic, with zero enthalpy change", "Exothermic, because potential energy decreases", "Neither, bond breaking involves no energy transfer", "Spontaneous with $\\Delta H < 0$", "Exothermic in gases only"],
         "Breaking chemical bonds requires energy input from the surroundings (endothermic); forming new bonds releases energy (exothermic).",
         None),
        ("Is bond formation an endothermic or exothermic process?", "Exothermic, because energy is released as atoms attain a lower potential energy state",
         ["Endothermic, because energy must be absorbed to join atoms", "Isothermic, with zero energy change", "Endothermic in covalent compounds only", "Neither, bond formation involves no energy change", "Endothermic with $\\Delta H > 0$", "Only exothermic in ionic crystals"],
         "When new chemical bonds form, potential energy decreases and thermal energy is released (exothermic).",
         None),
    ]
    for q_text, corr, wrongs, expl, diag in easy_concepts:
        add_q("easy", "Enthalpy & Activation Energy", q_text, corr, wrongs, expl, diagram=diag)

    # Exo vs endo real-world / equation classification
    processes = [
        ("combustion of methane ($\\text{CH}_4 + 2\\text{O}_2 \\to \\text{CO}_2 + 2\\text{H}_2\\text{O}$)", True),
        ("neutralisation of $\\text{HCl}$ with $\\text{NaOH}$", True),
        ("photosynthesis ($6\\text{CO}_2 + 6\\text{H}_2\\text{O} \\to \\text{C}_6\\text{H}_{12}\\text{O}_6 + 6\\text{O}_2$)", False),
        ("thermal decomposition of limestone ($\\text{CaCO}_3 \\to \\text{CaO} + \\text{CO}_2$)", False),
        ("cellular respiration of glucose", True),
        ("dissolving ammonium nitrate in an instant cold pack", False),
        ("combustion of magnesium ribbon in oxygen", True),
        ("electrolysis of water into hydrogen and oxygen", False),
    ]
    for proc, is_exo in processes:
        for stem in [
            f"Classify the {proc} as exothermic or endothermic:",
            f"During the {proc}, how does energy transfer occur between system and surroundings?",
        ]:
            corr = "Exothermic ($\\Delta H < 0$, releases energy)" if is_exo else "Endothermic ($\\Delta H > 0$, absorbs energy)"
            wrongs = [
                "Endothermic ($\\Delta H > 0$, absorbs energy)" if is_exo else "Exothermic ($\\Delta H < 0$, releases energy)",
                "Isothermal ($\\Delta H = 0$, no heat flow)",
                "Exothermic with $\\Delta H > 0$",
                "Endothermic with $\\Delta H < 0$",
                "Equilibrium process with zero activation energy",
                "Nuclear decay with zero enthalpy change",
            ]
            add_q("easy", "Exothermic vs Endothermic", stem, corr, wrongs,
                  f"The {proc} is {'exothermic ($\\Delta H < 0$)' if is_exo else 'endothermic ($\\Delta H > 0$)'}.",
                  diagram={"type": "energy_profile", "type_reaction": "exothermic" if is_exo else "endothermic", "catalyzed": False, "delta_h_label": "ΔH"})

    # Parametric easy: ΔH sign and temperature change of surroundings
    ctxs = [
        "In a laboratory investigation,",
        "For a chemical reaction in a beaker,",
        "During a calorimetry measurement,",
        "A learner records the enthalpy change of a process and obtains",
        "Given a thermochemical equation where",
        "In an experiment at constant pressure,",
    ]
    while diff_counts["easy"] < targets["easy"]:
        is_exo = random.choice([True, False])
        dh_mag = random.randint(15, 980)
        dh_val = -dh_mag if is_exo else dh_mag
        ctx = random.choice(ctxs)
        if random.choice([True, False]):
            corr = "Exothermic (releases energy to surroundings)" if is_exo else "Endothermic (absorbs energy from surroundings)"
            wrongs = [
                "Endothermic (absorbs energy from surroundings)" if is_exo else "Exothermic (releases energy to surroundings)",
                "Isothermal (no energy change)",
                "Equilibrium ($\\Delta H = 0$)",
                "Catalysed with zero activation energy",
                "Reversible with $\\Delta H = 0$",
                "Non-spontaneous with zero enthalpy",
            ]
            q_text = f"{ctx} the heat of reaction is $\\Delta H = {dh_val:+d}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$. How is this reaction classified?"
            expl = f"Since $\\Delta H = {dh_val:+d}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$ is {'negative ($\\Delta H < 0$)' if is_exo else 'positive ($\\Delta H > 0$)'}, the reaction is {'exothermic' if is_exo else 'endothermic'}."
            add_q("easy", "Exothermic vs Endothermic", q_text, corr, wrongs, expl,
                  diagram={"type": "energy_profile", "type_reaction": "exothermic" if is_exo else "endothermic", "catalyzed": False, "delta_h_label": "ΔH"})
        else:
            corr = "Increases (solution becomes warmer)" if is_exo else "Decreases (solution becomes colder)"
            wrongs = [
                "Decreases (solution becomes colder)" if is_exo else "Increases (solution becomes warmer)",
                "Remains strictly constant throughout",
                "Drops immediately to 0 °C",
                "Doubles in Kelvin regardless of mass",
                "Oscillates above and below room temperature",
                "Cannot change because mass is conserved",
            ]
            q_text = f"{ctx} a reaction with $\\Delta H = {dh_val:+d}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$ occurs in an aqueous solution. What happens to the temperature of the thermometer reading?"
            expl = f"{'Exothermic ($\\\\Delta H < 0$) reactions release heat into the solution, raising its temperature.' if is_exo else 'Endothermic ($\\\\Delta H > 0$) reactions absorb heat from the solution, lowering its temperature.'}"
            add_q("easy", "Calorimetry & Temperature", q_text, corr, wrongs, expl)

    # ==========================================================
    # 2. MEDIUM (500): ΔH, Forward/Reverse Ea from Energy Profiles, & Bond Energy Calculations
    # ==========================================================
    # 2a. Bond energy calculations: ΔH = ΣE(broken) - ΣE(formed) (180)
    # Standard CAPS bond energies (kJ/mol): H-H=436, Cl-Cl=243, H-Cl=432, O=O=498, O-H=464, N≡N=945, N-H=391, C-H=413, C=O=799, Br-Br=193, H-Br=366, F-F=158, H-F=568
    bond_reactions = [
        ("H₂(g) + Cl₂(g) → 2HCl(g)", [("H–H", 436, 1), ("Cl–Cl", 243, 1)], [("H–Cl", 432, 2)]),
        ("H₂(g) + Br₂(g) → 2HBr(g)", [("H–H", 436, 1), ("Br–Br", 193, 1)], [("H–Br", 366, 2)]),
        ("H₂(g) + F₂(g) → 2HF(g)", [("H–H", 436, 1), ("F–F", 158, 1)], [("H–F", 568, 2)]),
        ("2H₂(g) + O₂(g) → 2H₂O(g)", [("H–H", 436, 2), ("O=O", 498, 1)], [("O–H", 464, 4)]),
        ("N₂(g) + 3H₂(g) → 2NH₃(g)", [("N≡N", 945, 1), ("H–H", 436, 3)], [("N–H", 391, 6)]),
        ("CH₄(g) + 2O₂(g) → CO₂(g) + 2H₂O(g)", [("C–H", 413, 4), ("O=O", 498, 2)], [("C=O", 799, 2), ("O–H", 464, 4)]),
        ("2H₂O₂(g) → 2H₂O(g) + O₂(g)", [("O–H", 464, 4), ("O–O", 146, 2)], [("O–H", 464, 4), ("O=O", 498, 1)]),
        ("CH₄(g) + Cl₂(g) → CH₃Cl(g) + HCl(g)", [("C–H", 413, 4), ("Cl–Cl", 243, 1)], [("C–H", 413, 3), ("C–Cl", 339, 1), ("H–Cl", 432, 1)]),
    ]
    med_bond = 0
    for eq, broken, formed in bond_reactions:
        for mult in range(1, 25):
            if med_bond >= 180 or b_done(diff_counts, targets, "medium"):
                break
            e_brk = sum(val * cnt for _, val, cnt in broken) * mult
            e_frm = sum(val * cnt for _, val, cnt in formed) * mult
            dh = e_brk - e_frm
            all_b = list({name: val for name, val, _ in broken + formed}.items())
            be_str = ", ".join(f"{n} = {v}" for n, v in all_b)
            q_text = (
                f"Using the average bond energies ({be_str} $\\text{{kJ}}\\cdot\\text{{mol}}^{{-1}}$), "
                f"calculate the total enthalpy change $\\Delta H$ when {mult} mol of the reaction "
                f"${eq}$ proceeds to completion."
            )
            corr = f"{dh:+d} kJ"
            wrongs = [
                f"{-dh:+d} kJ",
                f"{e_brk + e_frm} kJ",
                f"{e_brk} kJ",
                f"{-e_frm} kJ",
                f"{dh + 85:+d} kJ",
                f"{dh - 85:+d} kJ",
                f"{dh * 2:+d} kJ",
            ]
            expl = (
                f"$\\Delta H = \\sum E_{{\\text{{bonds broken}}}} - \\sum E_{{\\text{{bonds formed}}}} = "
                f"{e_brk} - {e_frm} = {dh:+d}\\text{{ kJ}}$."
            )
            if add_q("medium", "Bond Energy Calculations", q_text, corr, wrongs, expl,
                     diagram={"type": "energy_profile", "type_reaction": "exothermic" if dh < 0 else "endothermic", "catalyzed": False, "delta_h_label": "ΔH"}):
                med_bond += 1

    # 2b. Energy profile ΔH and E_a (forward & reverse) (remaining 320 medium)
    while diff_counts["medium"] < targets["medium"]:
        h_react = random.randint(40, 260)
        h_prod = random.randint(20, 310)
        if abs(h_react - h_prod) < 15:
            continue
        e_complex = max(h_react, h_prod) + random.randint(30, 180)
        dh = h_prod - h_react
        ea_fwd = e_complex - h_react
        ea_rev = e_complex - h_prod
        is_exo = dh < 0
        diag = {"type": "energy_profile", "type_reaction": "exothermic" if is_exo else "endothermic", "catalyzed": False, "delta_h_label": "ΔH"}

        choice = random.randint(0, 2)
        if choice == 0:
            corr = f"{dh:+d} kJ·mol⁻¹"
            wrongs = [f"{-dh:+d} kJ·mol⁻¹", f"{ea_fwd} kJ·mol⁻¹", f"{ea_rev} kJ·mol⁻¹", f"{h_react + h_prod} kJ·mol⁻¹", f"{dh + 25:+d} kJ·mol⁻¹", f"{dh - 25:+d} kJ·mol⁻¹", f"{e_complex} kJ·mol⁻¹"]
            q_text = f"For a chemical reaction, $H_{{\\text{{reactants}}}} = {h_react}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$, $H_{{\\text{{products}}}} = {h_prod}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$, and $E_{{\\text{{activated complex}}}} = {e_complex}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$. Calculate $\\Delta H$."
            expl = f"$\\Delta H = H_{{\\text{{products}}}} - H_{{\\text{{reactants}}}} = {h_prod} - {h_react} = {dh:+d}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$."
            add_q("medium", "Heat of Reaction (ΔH)", q_text, corr, wrongs, expl, diagram=diag)
        elif choice == 1:
            corr = f"{ea_fwd} kJ·mol⁻¹"
            wrongs = [f"{ea_rev} kJ·mol⁻¹", f"{e_complex} kJ·mol⁻¹", f"{abs(dh)} kJ·mol⁻¹", f"{h_react + e_complex} kJ·mol⁻¹", f"{ea_fwd + 30} kJ·mol⁻¹", f"{max(5, ea_fwd - 20)} kJ·mol⁻¹", f"{h_prod} kJ·mol⁻¹"]
            q_text = f"In an energy profile, $H_{{\\text{{reactants}}}} = {h_react}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$, $H_{{\\text{{products}}}} = {h_prod}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$, and the peak (activated complex) is at ${e_complex}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$. Calculate the forward activation energy ($E_a$)."
            expl = f"$E_a(\\text{{forward}}) = E_{{\\text{{complex}}}} - H_{{\\text{{reactants}}}} = {e_complex} - {h_react} = {ea_fwd}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$."
            add_q("medium", "Activation Energy Calculations", q_text, corr, wrongs, expl, diagram=diag)
        else:
            corr = f"{ea_rev} kJ·mol⁻¹"
            wrongs = [f"{ea_fwd} kJ·mol⁻¹", f"{e_complex} kJ·mol⁻¹", f"{abs(dh)} kJ·mol⁻¹", f"{h_prod + e_complex} kJ·mol⁻¹", f"{ea_rev + 25} kJ·mol⁻¹", f"{max(5, ea_rev - 15)} kJ·mol⁻¹", f"{h_react} kJ·mol⁻¹"]
            q_text = f"Given $H_{{\\text{{reactants}}}} = {h_react}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$, $H_{{\\text{{products}}}} = {h_prod}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$, and activated complex energy ${e_complex}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$, determine the activation energy for the reverse reaction."
            expl = f"$E_a(\\text{{reverse}}) = E_{{\\text{{complex}}}} - H_{{\\text{{products}}}} = {e_complex} - {h_prod} = {ea_rev}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$."
            add_q("medium", "Reverse Activation Energy", q_text, corr, wrongs, expl, diagram=diag)

    # ==========================================================
    # 3. HARD (200): Catalyst-Lowered Reverse Ea & Mass-Enthalpy Stoichiometry
    # ==========================================================
    # 3a. Mass-based enthalpy stoichiometry (100)
    fuels = [
        ("methane (CH₄)", 16.0, -890),
        ("propane (C₃H₈)", 44.0, -2220),
        ("ethanol (C₂H₅OH)", 46.0, -1367),
        ("carbon (C)", 12.0, -394),
        ("hydrogen (H₂)", 2.0, -286),
    ]
    hard_stoich = 0
    for name, mm, dh_mol in fuels:
        for mass_g in range(4, 100, 4):
            if hard_stoich >= 100 or diff_counts["hard"] >= targets["hard"]:
                break
            n_mol = mass_g / mm
            q_rel = round(n_mol * abs(dh_mol), 1)
            q_text = (
                f"The complete combustion of {name} ($M = {mm:.1f}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$) has $\\Delta H = {dh_mol}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$. "
                f"Calculate the total energy released when ${mass_g}\\text{{ g}}$ of {name} burns completely."
            )
            corr = f"{q_rel:.1f} kJ"
            wrongs = [
                f"{round(q_rel * 2, 1):.1f} kJ",
                f"{round(q_rel * 0.5, 1):.1f} kJ",
                f"{round(mass_g * abs(dh_mol), 1):.1f} kJ",
                f"{round(abs(dh_mol) / n_mol, 1):.1f} kJ",
                f"{round(q_rel + 120, 1):.1f} kJ",
                f"{round(max(5.0, q_rel - 110), 1):.1f} kJ",
            ]
            expl = f"$n = \\frac{{m}}{{M}} = \\frac{{{mass_g}}}{{{mm:.1f}}} = {n_mol:.3f}\\text{{ mol}}$. Energy released $= {n_mol:.3f} \\times {abs(dh_mol)} = {q_rel:.1f}\\text{{ kJ}}$."
            if add_q("hard", "Thermochemical Stoichiometry", q_text, corr, wrongs, expl):
                hard_stoich += 1

    # 3b. Reverse Ea with catalyst (remaining 100 hard)
    while diff_counts["hard"] < targets["hard"]:
        ea_fwd = random.randint(60, 230)
        dh = random.choice([-1, 1]) * random.randint(20, 120)
        ea_rev = ea_fwd - dh
        if ea_rev <= 20:
            continue
        cat_drop = random.randint(15, min(45, ea_fwd - 15, ea_rev - 10))
        ea_fwd_cat = ea_fwd - cat_drop
        ea_rev_cat = ea_rev - cat_drop
        is_exo = dh < 0

        corr = f"{ea_rev_cat} kJ·mol⁻¹"
        wrongs = [
            f"{ea_rev} kJ·mol⁻¹",
            f"{ea_fwd_cat} kJ·mol⁻¹",
            f"{ea_fwd + dh} kJ·mol⁻¹",
            f"{ea_rev + cat_drop} kJ·mol⁻¹",
            f"{abs(dh)} kJ·mol⁻¹",
            f"{ea_rev_cat + 20} kJ·mol⁻¹",
            f"{max(5, ea_rev_cat - 15)} kJ·mol⁻¹",
        ]
        q_text = (
            f"A reversible reaction has forward activation energy $E_a = {ea_fwd}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$ and "
            f"$\\Delta H = {dh:+d}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$. Adding a catalyst lowers the forward activation energy "
            f"by ${cat_drop}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$. Calculate the catalysed reverse activation energy."
        )
        expl = (
            f"Uncatalysed $E_a(\\text{{rev}}) = {ea_fwd} - ({dh:+d}) = {ea_rev}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$. "
            f"Catalyst lowers both barriers equally by ${cat_drop}$, giving ${ea_rev_cat}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$."
        )
        add_q("hard", "Reverse Activation Energy & Catalysts", q_text, corr, wrongs, expl,
              diagram={"type": "energy_profile", "type_reaction": "exothermic" if is_exo else "endothermic", "catalyzed": True, "delta_h_label": "ΔH"})

    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "paper2_physci11_energy_change.json"))
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)

    print(f"Generated {len(questions)} questions for Grade 11 Physical Sciences: {topic} ({diff_counts}) in {time.time()-t0:.2f}s")


def b_done(diff_counts, targets, diff):
    return diff_counts[diff] >= targets[diff]


if __name__ == "__main__":
    generate_physci11_energy_change()
