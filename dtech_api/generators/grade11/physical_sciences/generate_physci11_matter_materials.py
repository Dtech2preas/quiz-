import json
import os
import random
import time


def generate_physci11_matter_materials():
    t0 = time.time()
    random.seed(11203)

    targets = {"easy": 300, "medium": 500, "hard": 200}
    diff_counts = {"easy": 0, "medium": 0, "hard": 0}
    seen_texts = set()
    questions = []

    topic = "Matter and Materials: Bonding & Intermolecular Forces"
    paper = "paper2"
    prefix = "PS11_P2_MAT"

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
    # 1. EASY (300): VSEPR Shapes (with diagrams), IMF Types, Electronegativity & Bond Type, Bond Angles & Dative Bonds
    # ==========================================================
    vsepr_data = [
        ("CH₄ (methane)", "Tetrahedral", "4 bonding pairs and 0 lone pairs around carbon", "tetrahedral", "C", "H", "109.5°"),
        ("NH₃ (ammonia)", "Trigonal pyramidal", "3 bonding pairs and 1 lone pair around nitrogen", "trigonal_pyramidal", "N", "H", "~107°"),
        ("H₂O (water)", "Bent (angular)", "2 bonding pairs and 2 lone pairs around oxygen", "angular_bent", "O", "H", "~104.5°"),
        ("CO₂ (carbon dioxide)", "Linear", "2 double-bond regions and 0 lone pairs around carbon", "linear", "C", "O", "180°"),
        ("BF₃ (boron trifluoride)", "Trigonal planar", "3 bonding pairs and 0 lone pairs around boron", "trigonal_planar", "B", "F", "120°"),
        ("BeCl₂ (beryllium chloride)", "Linear", "2 bonding pairs and 0 lone pairs around beryllium", "linear", "Be", "Cl", "180°"),
        ("H₂S (hydrogen sulphide)", "Bent (angular)", "2 bonding pairs and 2 lone pairs around sulphur", "angular_bent", "S", "H", "~92°"),
        ("CCl₄ (carbon tetrachloride)", "Tetrahedral", "4 bonding pairs and 0 lone pairs around carbon", "tetrahedral", "C", "Cl", "109.5°"),
        ("SO₃ (sulphur trioxide)", "Trigonal planar", "3 bonding regions and 0 lone pairs around sulphur", "trigonal_planar", "S", "O", "120°"),
        ("PH₃ (phosphine)", "Trigonal pyramidal", "3 bonding pairs and 1 lone pair around phosphorus", "trigonal_pyramidal", "P", "H", "~93°"),
    ]
    all_shapes = ["Linear", "Bent (angular)", "Trigonal planar", "Trigonal pyramidal", "Tetrahedral", "Trigonal bipyramidal", "Octahedral", "Square planar"]
    for mol, shape, reason, svg_shape, cen, out, ang in vsepr_data:
        diag = {"type": "molecular_geometry", "shape": svg_shape, "center": cen, "outer": out, "title": f"VSEPR Model: {mol}", "show_angle": False}
        for tmpl in [
            f"According to VSEPR theory, what is the molecular shape of {mol}?",
            f"Identify the 3D molecular geometry of {mol}.",
            f"Which molecular shape is predicted by VSEPR theory for {mol}?",
        ]:
            add_q("easy", "Molecular Geometry (VSEPR)", tmpl, shape, [s for s in all_shapes if s != shape], f"{mol} has {reason}, giving a {shape.lower()} shape.", diagram=diag)

        if ang in ["180°", "120°", "109.5°", "~107°", "~104.5°"]:
            all_angs = ["180°", "120°", "109.5°", "~107°", "~104.5°", "90°", "60°"]
            add_q("easy", "Bond Angles", f"What is the approximate bond angle in a molecule of {mol} ({shape})?", ang, [a for a in all_angs if a != ang], f"{mol} has a {shape.lower()} geometry with bond angle {ang}.", diagram=diag)

    imf_data = [
        ("H₂O (water)", "Hydrogen bonding", "O–H bonds allow strong hydrogen bonding between molecules."),
        ("NH₃ (ammonia)", "Hydrogen bonding", "N–H bonds allow hydrogen bonding between molecules."),
        ("HF (hydrogen fluoride)", "Hydrogen bonding", "H–F bonds allow strong hydrogen bonding between molecules."),
        ("CH₃OH (methanol)", "Hydrogen bonding", "The –OH group forms hydrogen bonds between molecules."),
        ("HCl (hydrogen chloride)", "Dipole-dipole forces", "HCl is a polar molecule without H bonded to N, O, or F."),
        ("H₂S (hydrogen sulphide)", "Dipole-dipole forces", "H₂S is a bent polar molecule with dipole-dipole forces."),
        ("SO₂ (sulphur dioxide)", "Dipole-dipole forces", "SO₂ is a bent polar molecule with permanent dipoles."),
        ("CH₄ (methane)", "London dispersion (induced dipole) forces", "CH₄ is symmetrical and non-polar."),
        ("CO₂ (carbon dioxide)", "London dispersion (induced dipole) forces", "CO₂ is linear and non-polar overall."),
        ("I₂ (iodine)", "London dispersion (induced dipole) forces", "I₂ is a non-polar diatomic molecule."),
        ("Br₂ (bromine)", "London dispersion (induced dipole) forces", "Br₂ is a non-polar diatomic molecule."),
        ("N₂ (nitrogen)", "London dispersion (induced dipole) forces", "N₂ is a non-polar diatomic molecule."),
    ]
    all_imfs = ["Hydrogen bonding", "Dipole-dipole forces", "London dispersion (induced dipole) forces", "Ion-dipole forces", "Ionic bonding", "Covalent bonding", "Metallic bonding", "Ion-induced dipole forces"]
    for mol, imf, reason in imf_data:
        for tmpl in [
            f"What is the strongest type of intermolecular force present between {mol} molecules?",
            f"Identify the dominant intermolecular force in a pure sample of {mol}.",
            f"Which intermolecular force primarily holds {mol} molecules together in the liquid phase?",
        ]:
            add_q("easy", "Intermolecular Forces", tmpl, imf, [x for x in all_imfs if x != imf], reason)

    dative_concepts = [
        ("Which type of covalent bond forms when one atom donates both shared electrons (e.g., $\\text{NH}_3 + \\text{H}^+ \\to \\text{NH}_4^+$)?", "Dative (coordinate) covalent bond",
         ["Ionic bond", "Metallic bond", "Hydrogen bond", "Non-polar covalent bond", "London dispersion force", "Pi bond only"],
         "In a dative covalent bond, both bonding electrons originate from the same donor atom (the lone pair on N or O)."),
        ("How many valence electrons surround the central nitrogen atom in $\\text{NH}_3$ (including its lone pair)?", "8 valence electrons (3 bonding pairs + 1 lone pair)",
         ["6 valence electrons", "4 valence electrons", "10 valence electrons", "5 valence electrons", "2 valence electrons", "12 valence electrons"],
         "Nitrogen contributes 5 valence electrons and each of the 3 H atoms shares 1, completing the octet (8 electrons)."),
    ]
    for q_t, corr, wr, ex in dative_concepts:
        add_q("easy", "Covalent & Dative Bonding", q_t, corr, wr, ex)

    en_values = {
        "H": 2.1, "Li": 1.0, "Be": 1.5, "B": 2.0, "C": 2.5, "N": 3.0, "O": 3.5, "F": 4.0,
        "Na": 0.9, "Mg": 1.2, "Al": 1.5, "Si": 1.8, "P": 2.1, "S": 2.5, "Cl": 3.0,
        "K": 0.8, "Ca": 1.0, "Br": 2.8, "I": 2.5, "Cs": 0.7,
    }
    nonmetals = {"H", "B", "C", "N", "O", "F", "Si", "P", "S", "Cl", "Br", "I"}
    metals = {"Li", "Be", "Na", "Mg", "Al", "K", "Ca", "Cs"}
    elems = list(en_values.keys())
    for tmpl in [
        "Given electronegativities $EN(\\text{{{a}}}) = {ena}$ and $EN(\\text{{{b}}}) = {enb}$, what type of bond forms between {a} and {b}?",
        "Using $EN(\\text{{{a}}}) = {ena}$ and $EN(\\text{{{b}}}) = {enb}$, classify the chemical bond between {a} and {b}.",
        "Classify the chemical bond between atoms {a} ($EN = {ena}$) and {b} ($EN = {enb}$) according to $\\Delta EN$:",
    ]:
        for a in elems:
            for b in elems:
                if a == b or diff_counts["easy"] >= targets["easy"]:
                    continue
                den = round(abs(en_values[a] - en_values[b]), 1)
                a_met, b_met = a in metals, b in metals
                if a_met and b_met:
                    continue  # Never classify metal-metal pairs as covalent
                if (a_met or b_met) and den < 1.7:
                    continue  # Avoid ambiguous low-ΔEN metal pairs as "polar covalent"
                if den == 0:
                    if a_met or b_met:
                        continue
                    btype = "Non-polar (pure) covalent bond"
                elif den < 1.7:
                    if a in {"B", "Si"} or b in {"B", "Si"}:
                        if a_met or b_met:
                            continue
                    btype = "Polar covalent bond"
                else:
                    btype = "Ionic bond"
                all_btypes = ["Non-polar (pure) covalent bond", "Polar covalent bond", "Ionic bond", "Metallic bond", "Hydrogen bond", "Dative covalent bond", "Dipole-dipole bond"]
                q_text = tmpl.format(a=a, b=b, ena=en_values[a], enb=en_values[b])
                expl = f"$\\Delta EN = |{en_values[a]} - {en_values[b]}| = {den}$. Bond is {btype.lower()}."
                add_q("easy", "Electronegativity & Bond Type", q_text, btype, [x for x in all_btypes if x != btype], expl)

    # ==========================================================
    # 2. MEDIUM (500): Molecular Polarity vs Bond Polarity, Bond Energy/Length, ΔEN Calculations
    # ==========================================================
    polarity_cases = [
        ("CO₂", "linear", "C", "O", "Non-polar molecule with polar covalent bonds", "Although C=O bonds are polar, the linear symmetry cancels the bond dipoles."),
        ("CCl₄", "tetrahedral", "C", "Cl", "Non-polar molecule with polar covalent bonds", "The four equal C–Cl bond dipoles cancel symmetrically in a tetrahedral geometry."),
        ("BF₃", "trigonal_planar", "B", "F", "Non-polar molecule with polar covalent bonds", "The three trigonal-planar B–F dipoles cancel out completely."),
        ("H₂O", "angular_bent", "O", "H", "Polar molecule with polar covalent bonds", "Because water is bent (angular), the two O–H dipoles do not cancel."),
        ("NH₃", "trigonal_pyramidal", "N", "H", "Polar molecule with polar covalent bonds", "The trigonal pyramidal shape creates a net dipole towards the lone pair on N."),
        ("CH₄", "tetrahedral", "C", "H", "Non-polar molecule with weakly polar/symmetrical bonds", "Tetrahedral symmetry gives a net dipole moment of zero."),
        ("CHCl₃", "tetrahedral", "C", "Cl", "Polar molecule due to asymmetrical charge distribution", "Unlike CCl₄, the C–H and three C–Cl bonds do not cancel symmetrically."),
        ("SO₂", "angular_bent", "S", "O", "Polar molecule with polar covalent bonds", "Bent geometry prevents cancellation of the two S=O bond dipoles."),
    ]
    all_pols = [
        "Non-polar molecule with polar covalent bonds",
        "Polar molecule with polar covalent bonds",
        "Non-polar molecule with weakly polar/symmetrical bonds",
        "Polar molecule due to asymmetrical charge distribution",
        "Ionic crystal lattice",
        "Non-polar molecule with ionic bonds",
        "Polar molecule due to linear symmetry",
    ]
    for mol, svg_s, cen, out, corr, expl in polarity_cases:
        diag = {"type": "molecular_geometry", "shape": svg_s, "center": cen, "outer": out, "title": f"Polarity Analysis: {mol}", "show_angle": False}
        for stem in [
            f"Classify the overall molecular polarity of {mol} based on its VSEPR shape and bond dipoles:",
            f"Even though {mol} contains electronegative outer atoms, how is the whole molecule classified?",
        ]:
            add_q("medium", "Molecular Polarity", stem, corr, [p for p in all_pols if p != corr], expl, diagram=diag)

    # Bond order/length/energy trends
    bond_trends = [
        ("C–C, C=C, C≡C", "C≡C (triple bond)", "C–C (single bond)", "Triple bonds share 6 electrons, pulling nuclei closest (shortest bond length, highest bond energy)."),
        ("N–N, N=N, N≡N", "N≡N (triple bond)", "N–N (single bond)", "Increasing bond order from single to triple increases bond energy and decreases bond length."),
        ("F₂, Cl₂, Br₂, I₂", "F–F (smallest atoms)", "I–I (largest atomic radius)", "As atomic radius increases down Group 17, bond length increases."),
    ]
    for series, shortest, longest, expl in bond_trends:
        add_q("medium", "Bond Length & Bond Energy", f"Among the covalent bonds {series}, which has the **shortest** bond length?", shortest, [longest, "All have identical bond lengths", "Single bonds are always shortest", "Bond length depends only on mass", "Cannot be compared", "None are covalent"], expl)

    # ΔEN calculations (fill remaining medium)
    for tmpl in [
        "Calculate the electronegativity difference ($\\Delta EN$) for a bond between {a} ($EN = {ena}$) and {b} ($EN = {enb}$).",
        "Determine $\\Delta EN$ for a bond formed between {a} ($EN = {ena}$) and {b} ($EN = {enb}$).",
        "What is the magnitude of $\\Delta EN$ between {a} ($EN = {ena}$) and {b} ($EN = {enb}$)?",
    ]:
        for a in elems:
            for b in elems:
                if a == b or diff_counts["medium"] >= targets["medium"]:
                    continue
                den = round(abs(en_values[a] - en_values[b]), 1)
                corr = f"{den:.1f}"
                wrongs = [
                    f"{round(en_values[a] + en_values[b], 1):.1f}",
                    f"{round(den + 0.5, 1):.1f}",
                    f"{round(den + 1.0, 1):.1f}",
                    f"{round(max(0.1, den - 0.4), 1):.1f}",
                    f"{round(den * 2, 1):.1f}",
                    f"{round(en_values[a], 1):.1f}",
                    f"{round(en_values[b], 1):.1f}",
                ]
                q_text = tmpl.format(a=a, b=b, ena=en_values[a], enb=en_values[b])
                expl = f"$\\Delta EN = |{en_values[a]} - {en_values[b]}| = {den:.1f}$."
                add_q("medium", "Electronegativity Calculations", q_text, corr, wrongs, expl)

    # ==========================================================
    # 3. HARD (200): Boiling Point, Vapour Pressure, Viscosity, Solubility & IMF Synthesis (NO "sample #N"!)
    # ==========================================================
    bp_comparisons = [
        ("H₂O (bp 100 °C)", "H₂S (bp −60 °C)", "H₂O forms strong hydrogen bonds, whereas H₂S only has weaker dipole-dipole forces",
         ["H₂O has a higher molar mass than H₂S", "H₂S is an ionic compound", "H₂O has weaker London dispersion forces", "H₂S forms stronger hydrogen bonds", "H₂O is a linear non-polar molecule", "Covalent bonds in H₂O break during boiling"]),
        ("HF (bp 19.5 °C)", "HCl (bp −85 °C)", "HF forms strong intermolecular hydrogen bonds, whereas HCl only has dipole-dipole forces",
         ["HF has a larger molar mass than HCl", "HCl is non-polar", "HF has weaker intermolecular forces", "HCl forms hydrogen bonds", "HF is an ionic lattice", "Covalent bonds in HF are weaker"]),
        ("I₂ (solid at 25 °C)", "F₂ (gas at 25 °C)", "I₂ has a much larger electron cloud and molar mass, producing stronger London dispersion forces",
         ["I₂ forms hydrogen bonds", "F₂ is an ionic molecule", "I₂ is polar while F₂ is non-polar", "F₂ has stronger London dispersion forces", "I₂ has weaker covalent bonds", "F₂ has a higher molar mass"]),
        ("CH₃CH₂OH (ethanol, bp 78 °C)", "CH₃OCH₃ (methoxymethane, bp −24 °C)", "Ethanol forms intermolecular hydrogen bonds via its –OH group, while methoxymethane only has dipole-dipole forces",
         ["Ethanol has a higher molar mass", "Methoxymethane is non-polar", "Ethanol is an ionic compound", "Methoxymethane forms stronger hydrogen bonds", "Ethanol has no dipole-dipole forces", "Methoxymethane has a larger surface area"]),
        ("NH₃ (bp −33 °C)", "PH₃ (bp −88 °C)", "NH₃ forms intermolecular hydrogen bonds, whereas PH₃ only has weaker dipole-dipole forces",
         ["NH₃ has a higher molar mass than PH₃", "PH₃ forms stronger hydrogen bonds", "NH₃ is an ionic compound", "PH₃ is non-polar", "N–H covalent bonds break on boiling", "PH₃ has no dispersion forces"]),
        ("Br₂ (liquid at 25 °C)", "Cl₂ (gas at 25 °C)", "Br₂ has more electrons and a larger molar mass, giving stronger London dispersion forces",
         ["Br₂ forms hydrogen bonds", "Cl₂ is non-polar while Br₂ is polar", "Cl₂ has stronger intermolecular forces", "Br₂ has weaker covalent bonds", "Br₂ is an ionic liquid", "Cl₂ has a higher molar mass"]),
    ]
    for hi, lo, corr, wrongs in bp_comparisons:
        for ctx in [
            f"Why does {hi} have a significantly higher boiling point than {lo}?",
            f"Which statement best accounts for the higher boiling point of {hi} compared to {lo}?",
            f"In terms of intermolecular forces, explain why {hi} boils higher than {lo}:",
        ]:
            add_q("hard", "IMF & Boiling Point Trends", ctx, corr, wrongs, corr + ".")

    # Programmatic comparative pairs across vapour pressure, viscosity, melting point, evaporation rate, surface tension
    prop_pairs = [
        ("CH₄", "London dispersion", "H₂O", "hydrogen bonding"),
        ("CH₄", "London dispersion", "NH₃", "hydrogen bonding"),
        ("HCl", "dipole-dipole", "HF", "hydrogen bonding"),
        ("H₂S", "dipole-dipole", "H₂O", "hydrogen bonding"),
        ("PH₃", "dipole-dipole", "NH₃", "hydrogen bonding"),
        ("CH₃OCH₃", "dipole-dipole", "CH₃CH₂OH", "hydrogen bonding"),
        ("F₂", "weak London dispersion", "I₂", "strong London dispersion"),
        ("Cl₂", "weak London dispersion", "Br₂", "stronger London dispersion"),
        ("Ne", "weak London dispersion", "Xe", "stronger London dispersion"),
        ("CH₄", "weak London dispersion", "C₈H₁₈ (octane)", "stronger London dispersion"),
    ]
    prop_questions = [
        ("higher vapour pressure at 20 °C", lambda a, fa, b, fb: f"{a}, because it has weaker intermolecular forces ({fa}) so molecules escape more easily",
         lambda a, fa, b, fb: [f"{b}, because it has stronger intermolecular forces ({fb})", f"{b}, because it has a higher boiling point", f"{a}, because its covalent bonds break easily", f"{b}, because its molecules evaporate faster", f"Both have identical vapour pressures at 20 °C", f"{a}, because it has stronger hydrogen bonding"]),
        ("faster rate of evaporation in an open beaker", lambda a, fa, b, fb: f"{a}, because less energy is required to overcome its weaker intermolecular forces ({fa})",
         lambda a, fa, b, fb: [f"{b}, because stronger {fb} speeds up evaporation", f"{b}, because it has a higher boiling point", f"{a}, because covalent bonds snap faster", f"{b}, because it absorbs no thermal energy", f"Both evaporate at the exact same rate", f"{a}, because its molar mass is infinite"]),
        ("higher viscosity at room temperature", lambda a, fa, b, fb: f"{b}, because stronger intermolecular forces ({fb}) create greater resistance to flow",
         lambda a, fa, b, fb: [f"{a}, because weaker {fa} increases resistance to flow", f"{a}, because it has a lower boiling point", f"{b}, because its covalent bonds break during flow", f"{a}, because it evaporates faster", f"Both have zero viscosity", f"{b}, because it is non-polar"]),
        ("higher melting point", lambda a, fa, b, fb: f"{b}, because more thermal energy is needed to overcome its stronger intermolecular forces ({fb})",
         lambda a, fa, b, fb: [f"{a}, because weaker {fa} requires more energy to melt", f"{a}, because it boils at a lower temperature", f"{b}, because its intramolecular covalent bonds melt first", f"{a}, because it has higher vapour pressure", f"Both melt at exactly 0 °C", f"{b}, because it lacks London forces"]),
        ("stronger surface tension as a liquid", lambda a, fa, b, fb: f"{b}, because stronger intermolecular attractions ({fb}) pull surface molecules inward",
         lambda a, fa, b, fb: [f"{a}, because weaker {fa} pulls surface molecules tighter", f"{a}, because it evaporates more rapidly", f"{b}, because it has weaker intramolecular bonds", f"{a}, because it has a higher boiling point", f"Neither liquid exhibits surface tension", f"{b}, because it is a gas at 25 °C"]),
    ]
    for a, fa, b, fb in prop_pairs:
        for prop_desc, corr_fn, wr_fn in prop_questions:
            for verb in ["Which substance has the", "Compare the two substances: which exhibits the", "Between the two, which shows the", "At the same temperature, which possesses the"]:
                if diff_counts["hard"] >= targets["hard"]:
                    break
                q_t = f"{verb} {prop_desc}: {a} or {b}?"
                corr = corr_fn(a, fa, b, fb)
                wrongs = wr_fn(a, fa, b, fb)
                add_q("hard", "IMF & Physical Properties", q_t, corr, wrongs, corr + ".")

    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "paper2_physci11_matter_materials.json"))
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)

    print(f"Generated {len(questions)} questions for Grade 11 Physical Sciences: {topic} ({diff_counts}) in {time.time()-t0:.2f}s")


if __name__ == "__main__":
    generate_physci11_matter_materials()
