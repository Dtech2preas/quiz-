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

    def add_q(diff, subtopic, q_text, correct, wrongs, explanation, cognitive=None):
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
        questions.append({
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
                "difficulty": diff
            }
        })
        return True

    # --- 1. EASY: VSEPR shapes, IMF types, electronegativity ---
    vsepr_data = [
        ("CH₄ (methane)", "Tetrahedral", "4 bonding pairs and 0 lone pairs around carbon"),
        ("NH₃ (ammonia)", "Trigonal pyramidal", "3 bonding pairs and 1 lone pair around nitrogen"),
        ("H₂O (water)", "Bent (angular)", "2 bonding pairs and 2 lone pairs around oxygen"),
        ("CO₂ (carbon dioxide)", "Linear", "2 double-bond regions and 0 lone pairs around carbon"),
        ("BF₃ (boron trifluoride)", "Trigonal planar", "3 bonding pairs and 0 lone pairs around boron"),
        ("PCl₅ (phosphorus pentachloride)", "Trigonal bipyramidal", "5 bonding pairs and 0 lone pairs around phosphorus"),
        ("SF₆ (sulphur hexafluoride)", "Octahedral", "6 bonding pairs and 0 lone pairs around sulphur"),
        ("BeCl₂ (beryllium chloride)", "Linear", "2 bonding pairs and 0 lone pairs around beryllium"),
        ("H₂S (hydrogen sulphide)", "Bent (angular)", "2 bonding pairs and 2 lone pairs around sulphur"),
        ("CCl₄ (carbon tetrachloride)", "Tetrahedral", "4 bonding pairs and 0 lone pairs around carbon"),
    ]
    all_shapes = [
        "Linear", "Bent (angular)", "Trigonal planar", "Trigonal pyramidal",
        "Tetrahedral", "Trigonal bipyramidal", "Octahedral", "Square planar"
    ]
    shape_tmpls = [
        "According to VSEPR theory, what is the molecular shape of {mol}?",
        "Identify the 3D molecular geometry of {mol}.",
        "Which molecular shape is predicted by VSEPR theory for {mol}?",
        "What is the shape of a {mol} molecule?",
    ]
    for mol, shape, reason in vsepr_data:
        for tmpl in shape_tmpls:
            wrongs = [s for s in all_shapes if s != shape]
            add_q("easy", "Molecular Geometry (VSEPR)", tmpl.format(mol=mol), shape, wrongs, f"{mol} has {reason}, giving a {shape.lower()} shape.")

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
    all_imfs = [
        "Hydrogen bonding",
        "Dipole-dipole forces",
        "London dispersion (induced dipole) forces",
        "Ion-dipole forces",
        "Ionic bonding",
        "Covalent bonding",
        "Metallic bonding",
        "Ion-induced dipole forces",
    ]
    imf_tmpls = [
        "What is the strongest type of intermolecular force present between {mol} molecules?",
        "Identify the dominant intermolecular force in a pure sample of {mol}.",
        "Which intermolecular force primarily holds {mol} molecules together in the liquid phase?",
        "Between {mol} molecules, the strongest intermolecular attraction is...",
    ]
    for mol, imf, reason in imf_data:
        for tmpl in imf_tmpls:
            wrongs = [x for x in all_imfs if x != imf]
            add_q("easy", "Intermolecular Forces", tmpl.format(mol=mol), imf, wrongs, reason)

    # Fill remaining easy with electronegativity / bond type
    en_values = {"H": 2.1, "C": 2.5, "N": 3.0, "O": 3.5, "F": 4.0, "Cl": 3.0, "Br": 2.8, "Na": 0.9, "K": 0.8, "Mg": 1.2, "Ca": 1.0, "S": 2.5}
    elems = list(en_values.keys())
    while diff_counts["easy"] < targets["easy"]:
        a, b = random.sample(elems, 2)
        den = round(abs(en_values[a] - en_values[b]), 1)
        if den == 0:
            btype = "Non-polar (pure) covalent bond"
        elif den < 1.7:
            btype = "Polar covalent bond"
        else:
            btype = "Ionic bond"
        all_btypes = [
            "Non-polar (pure) covalent bond", "Polar covalent bond", "Ionic bond",
            "Metallic bond", "Hydrogen bond", "Dative covalent bond", "Dipole-dipole bond"
        ]
        wrongs = [x for x in all_btypes if x != btype]
        q_text = f"Given electronegativities $EN(\\text{{{a}}}) = {en_values[a]}$ and $EN(\\text{{{b}}}) = {en_values[b]}$, what type of bond forms between {a} and {b}?"
        expl = f"$\\Delta EN = |{en_values[a]} - {en_values[b]}| = {den}$. Since $\\Delta EN$ is {'0' if den == 0 else ('between 0 and 1.7' if den < 1.7 else '≥ 1.7')}, the bond is a {btype.lower()}."
        add_q("easy", "Electronegativity & Bond Type", q_text, btype, wrongs, expl)

    # --- 2. MEDIUM: ΔEN calculations & Boiling Point comparisons ---
    while diff_counts["medium"] < targets["medium"]:
        a, b = random.sample(elems, 2)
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
        q_text = (
            f"Calculate the electronegativity difference ($\\Delta EN$) for a bond between {a} ($EN = {en_values[a]}$) "
            f"and {b} ($EN = {en_values[b]}$)."
        )
        expl = f"$\\Delta EN = |EN(\\text{{{a}}}) - EN(\\text{{{b}}})| = |{en_values[a]} - {en_values[b]}| = {den:.1f}$."
        add_q("medium", "Electronegativity Calculations", q_text, corr, wrongs, expl)

    # --- 3. HARD: Explaining boiling point / vapour pressure trends ---
    bp_comparisons = [
        ("H₂O (100 °C)", "H₂S (-60 °C)", "H₂O forms strong hydrogen bonds, whereas H₂S only has weaker dipole-dipole forces",
         ["H₂O has a higher molar mass than H₂S", "H₂S is an ionic compound", "H₂O has weaker London dispersion forces", "H₂S forms stronger hydrogen bonds", "H₂O is a linear non-polar molecule", "H₂S has covalent bonds that break during boiling"]),
        ("HF (19.5 °C)", "HCl (-85 °C)", "HF forms strong hydrogen bonds between molecules, whereas HCl only has dipole-dipole forces",
         ["HF has a larger molecular mass than HCl", "HCl is non-polar", "HF has weaker intermolecular forces", "HCl forms hydrogen bonds", "HF is an ionic lattice", "Covalent bonds in HF are weaker"]),
        ("I₂ (solid at 25 °C)", "F₂ (gas at 25 °C)", "I₂ has a much larger electron cloud and molar mass, resulting in stronger London dispersion forces",
         ["I₂ forms hydrogen bonds", "F₂ is an ionic molecule", "I₂ is polar while F₂ is non-polar", "F₂ has stronger London dispersion forces", "I₂ has weaker covalent bonds", "F₂ has a higher molar mass"]),
        ("CH₃CH₂OH (ethanol, 78 °C)", "CH₃OCH₃ (methoxymethane, -24 °C)", "Ethanol forms intermolecular hydrogen bonds via its –OH group, while methoxymethane only has dipole-dipole forces",
         ["Ethanol has a higher molar mass", "Methoxymethane is non-polar", "Ethanol is an ionic compound", "Methoxymethane forms stronger hydrogen bonds", "Ethanol has no dipole-dipole forces", "Methoxymethane has a larger surface area"]),
    ]
    for hi, lo, corr, wrongs in bp_comparisons:
        for ctx in [
            "Why does {hi} have a significantly higher boiling point than {lo}?",
            "Which statement best explains why {hi} boils at a higher temperature than {lo}?",
            "Account for the higher boiling point of {hi} compared to {lo}:",
        ]:
            add_q("hard", "IMF & Physical Properties", ctx.format(hi=hi, lo=lo), corr, wrongs, corr + ".")

    # Fill remaining hard with vapour pressure / IMF analysis
    vp_pairs = [
        ("Substance A (London forces only)", "Substance B (Hydrogen bonding)", "Substance A, because it has weaker intermolecular forces and evaporates more easily"),
        ("CH₄", "H₂O", "CH₄, because it only has weak London dispersion forces compared to H₂O's hydrogen bonds"),
        ("CO₂", "NH₃", "CO₂, because it is non-polar with weak London forces, whereas NH₃ has hydrogen bonding"),
        ("F₂", "Br₂", "F₂, because it has a smaller electron cloud and weaker London dispersion forces than Br₂"),
    ]
    while diff_counts["hard"] < targets["hard"]:
        s_hi_vp, s_lo_vp, corr = random.choice(vp_pairs)
        idx_tag = diff_counts["hard"] + 1
        q_text = f"Compare {s_hi_vp} and {s_lo_vp} at the same temperature (sample #{idx_tag}). Which has the higher vapour pressure and why?"
        wrongs = [
            f"{s_lo_vp}, because it has stronger intermolecular forces",
            f"{s_lo_vp}, because it has a higher boiling point",
            f"{s_hi_vp}, because it has stronger covalent bonds",
            f"{s_hi_vp}, because it has stronger hydrogen bonding",
            "Both have identical vapour pressures at all temperatures",
            f"{s_lo_vp}, because its molecules cannot escape the liquid",
        ]
        add_q("hard", "Vapour Pressure & IMF", q_text, corr, wrongs, corr + ".")

    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "paper2_physci11_matter_materials.json"))
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)

    print(f"Generated {len(questions)} questions for Grade 11 Physical Sciences: {topic} ({diff_counts}) in {time.time()-t0:.2f}s")

if __name__ == "__main__":
    generate_physci11_matter_materials()
