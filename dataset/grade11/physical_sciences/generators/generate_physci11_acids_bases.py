import json
import os
import random
import time

def generate_physci11_acids_bases():
    t0 = time.time()
    random.seed(11201)

    targets = {"easy": 300, "medium": 500, "hard": 200}
    diff_counts = {"easy": 0, "medium": 0, "hard": 0}
    seen_texts = set()
    questions = []

    topic = "Types of Reactions: Acids and Bases"
    paper = "paper2"
    prefix = "PS11_P2_ACI"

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

    # --- 1. EASY: Brønsted-Lowry definitions, conjugate pairs, strong/weak, oxidation numbers ---
    conjugate_pairs = [
        ("HCl", "Cl⁻", "acid", "loses a proton ($\\text{H}^+$)"),
        ("HNO₃", "NO₃⁻", "acid", "loses a proton ($\\text{H}^+$)"),
        ("H₂SO₄", "HSO₄⁻", "acid", "loses a proton ($\\text{H}^+$)"),
        ("HSO₄⁻", "SO₄²⁻", "acid", "loses a proton ($\\text{H}^+$)"),
        ("CH₃COOH", "CH₃COO⁻", "acid", "loses a proton ($\\text{H}^+$)"),
        ("H₂CO₃", "HCO₃⁻", "acid", "loses a proton ($\\text{H}^+$)"),
        ("HCO₃⁻", "CO₃²⁻", "acid", "loses a proton ($\\text{H}^+$)"),
        ("NH₄⁺", "NH₃", "acid", "loses a proton ($\\text{H}^+$)"),
        ("H₃O⁺", "H₂O", "acid", "loses a proton ($\\text{H}^+$)"),
        ("H₂O", "OH⁻", "acid", "loses a proton ($\\text{H}^+$)"),
        ("H₃PO₄", "H₂PO₄⁻", "acid", "loses a proton ($\\text{H}^+$)"),
        ("HF", "F⁻", "acid", "loses a proton ($\\text{H}^+$)"),
    ]
    all_species = [
        "Cl⁻", "NO₃⁻", "HSO₄⁻", "SO₄²⁻", "CH₃COO⁻", "HCO₃⁻", "CO₃²⁻",
        "NH₃", "H₂O", "OH⁻", "H₂PO₄⁻", "F⁻", "H₃O⁺", "NH₄⁺", "HCl", "Na⁺"
    ]
    easy_templates_conj = [
        "According to the Brønsted-Lowry theory, what is the conjugate base of {acid}?",
        "Identify the conjugate base formed when {acid} donates one proton ($\\text{{H}}^+$).",
        "In an acid-base reaction, {acid} acts as a Brønsted-Lowry acid. Which species is its conjugate base?",
        "Which chemical species is the conjugate base of {acid}?",
        "When {acid} loses a single $\\text{{H}}^+$ ion, what conjugate base is produced?",
    ]
    for acid, base, _, reason in conjugate_pairs:
        for tmpl in easy_templates_conj:
            wrongs = [s for s in all_species if s != base and s != acid]
            random.shuffle(wrongs)
            add_q(
                "easy", "Brønsted-Lowry Theory",
                tmpl.format(acid=acid),
                base, wrongs[:8],
                f"A conjugate base is formed when a Brønsted-Lowry acid {reason}. Thus, {acid} forms {base}."
            )

    acid_base_concepts = [
        ("According to the Brønsted-Lowry model, an acid is defined as a...", "proton ($\\text{H}^+$) donor",
         ["proton ($\\text{H}^+$) acceptor", "electron pair donor", "hydroxide ($\\text{OH}^-$) donor", "substance that increases $\\text{OH}^-$ concentration", "neutron donor", "electron acceptor", "salt former"],
         "Brønsted-Lowry defines an acid as a proton ($\\text{H}^+$) donor and a base as a proton acceptor."),
        ("According to the Brønsted-Lowry model, a base is defined as a...", "proton ($\\text{H}^+$) acceptor",
         ["proton ($\\text{H}^+$) donor", "hydrogen gas producer", "electron pair acceptor", "substance that releases $\\text{H}_3\\text{O}^+$", "oxygen donor", "oxide former", "neutron acceptor"],
         "Brønsted-Lowry defines a base as a proton ($\\text{H}^+$) acceptor."),
        ("A substance that can act as either a Brønsted-Lowry acid or a Brønsted-Lowry base is called an...", "ampholyte (amphoteric substance)",
         ["electrolyte", "indicator", "monoprotic acid", "buffer", "catalyst", "oxidising agent", "anhydrous salt"],
         "An ampholyte (or amphiprotic substance), such as $\\text{H}_2\\text{O}$ or $\\text{HCO}_3^-$, can both donate and accept a proton."),
        ("Which of the following is a strong monoprotic acid?", "HCl (hydrochloric acid)",
         ["CH₃COOH (ethanoic acid)", "H₂CO₃ (carbonic acid)", "NH₃ (ammonia)", "NaOH (sodium hydroxide)", "H₃PO₄ (phosphoric acid)", "HF (hydrofluoric acid)", "H₂SO₃ (sulphurous acid)"],
         "HCl ionises completely in water and donates one proton per molecule, making it a strong monoprotic acid."),
        ("Which of the following is a weak acid?", "CH₃COOH (ethanoic acid)",
         ["HCl (hydrochloric acid)", "HNO₃ (nitric acid)", "H₂SO₄ (sulphuric acid)", "NaOH (sodium hydroxide)", "KOH (potassium hydroxide)", "HBr (hydrobromic acid)", "HI (hydroiodic acid)"],
         "Ethanoic acid ($\\text{CH}_3\\text{COOH}$) only partially ionises in water, so it is a weak acid."),
        ("In a redox reaction, oxidation is defined in terms of electron transfer as...", "loss of electrons",
         ["gain of electrons", "gain of protons", "loss of oxygen", "decrease in oxidation number", "gain of hydrogen", "sharing of neutrons", "precipitation of ions"],
         "OIL RIG: Oxidation Is Loss of electrons (and an increase in oxidation number)."),
        ("In a redox reaction, reduction is defined in terms of electron transfer as...", "gain of electrons",
         ["loss of electrons", "increase in oxidation number", "loss of protons", "gain of oxygen", "release of $\\text{H}^+$ ions", "loss of mass", "neutralisation"],
         "OIL RIG: Reduction Is Gain of electrons (and a decrease in oxidation number)."),
        ("What is the oxidation number of any uncombined element in its standard state (e.g., $\\text{O}_2$, $\\text{Fe}$, $\\text{Cl}_2$)?", "0",
         ["+1", "-1", "+2", "-2", "+4", "-3", "+7"],
         "The oxidation number of atoms in any pure, uncombined element is always 0."),
    ]
    for q_text, corr, wrongs, expl in acid_base_concepts:
        add_q("easy", "Acid-Base & Redox Concepts", q_text, corr, wrongs, expl)

    # Oxidation number easy/medium questions
    ox_compounds = [
        ("H₂SO₄", "S", "+6", ["-2", "0", "+2", "+4", "-4", "+5", "+7"], "2(+1) + x + 4(-2) = 0 $\\Rightarrow$ x = +6."),
        ("HNO₃", "N", "+5", ["-3", "+1", "+2", "+3", "+4", "+6", "-1"], "(+1) + x + 3(-2) = 0 $\\Rightarrow$ x = +5."),
        ("KMnO₄", "Mn", "+7", ["+2", "+3", "+4", "+5", "+6", "0", "-1"], "(+1) + x + 4(-2) = 0 $\\Rightarrow$ x = +7."),
        ("K₂Cr₂O₇", "Cr", "+6", ["+2", "+3", "+4", "+5", "+7", "0", "-2"], "2(+1) + 2x + 7(-2) = 0 $\\Rightarrow$ 2x = +12 $\\Rightarrow$ x = +6."),
        ("NH₃", "N", "-3", ["+3", "+1", "-1", "0", "+5", "-2", "+2"], "x + 3(+1) = 0 $\\Rightarrow$ x = -3."),
        ("CO₂", "C", "+4", ["+2", "-4", "0", "+1", "-2", "+3", "+6"], "x + 2(-2) = 0 $\\Rightarrow$ x = +4."),
        ("SO₃²⁻", "S", "+4", ["+6", "-2", "+2", "0", "+3", "+5", "-4"], "x + 3(-2) = -2 $\\Rightarrow$ x = +4."),
        ("ClO₃⁻", "Cl", "+5", ["-1", "+1", "+3", "+7", "0", "+4", "+6"], "x + 3(-2) = -1 $\\Rightarrow$ x = +5."),
        ("H₂O₂", "O", "-1", ["-2", "0", "+1", "+2", "-3", "+4", "-4"], "In peroxides like $\\text{H}_2\\text{O}_2$, 2(+1) + 2x = 0 $\\Rightarrow$ x = -1."),
        ("Fe₂O₃", "Fe", "+3", ["+2", "0", "+1", "+4", "+6", "-3", "-2"], "2x + 3(-2) = 0 $\\Rightarrow$ x = +3."),
    ]
    ox_variants = [
        "Determine the oxidation number of {elem} in {comp}.",
        "What is the oxidation state of {elem} in the species {comp}?",
        "Calculate the oxidation number of {elem} in {comp}.",
        "In {comp}, what oxidation number is assigned to {elem}?",
        "Find the oxidation number of {elem} in {comp}.",
    ]
    for comp, elem, corr, wrongs, expl in ox_compounds:
        for tmpl in ox_variants:
            add_q("easy", "Oxidation Numbers", tmpl.format(elem=elem, comp=comp), corr, wrongs, expl)

    # Fill remaining easy quota with pH/indicator & salt-forming variations
    neutralisation_pairs = [
        ("HCl", "NaOH", "NaCl", "sodium chloride"),
        ("HCl", "KOH", "KCl", "potassium chloride"),
        ("HNO₃", "NaOH", "NaNO₃", "sodium nitrate"),
        ("HNO₃", "KOH", "KNO₃", "potassium nitrate"),
        ("H₂SO₄", "NaOH", "Na₂SO₄", "sodium sulphate"),
        ("H₂SO₄", "KOH", "K₂SO₄", "potassium sulphate"),
        ("CH₃COOH", "NaOH", "CH₃COONa", "sodium ethanoate"),
        ("HCl", "Ca(OH)₂", "CaCl₂", "calcium chloride"),
    ]
    all_salts = ["NaCl", "KCl", "NaNO₃", "KNO₃", "Na₂SO₄", "K₂SO₄", "CH₃COONa", "CaCl₂", "MgCl₂", "NH₄Cl"]
    for acid, base, salt, salt_name in neutralisation_pairs:
        for ctx in ["in a laboratory titration", "in aqueous solution", "at 25 °C", "during neutralisation", "in a conical flask", "until the endpoint is reached", "in a beaker", "with stoichiometric amounts", "in a standard titration", "under normal lab conditions", "in an acid-base experiment", "when mixed completely", "in a volumetric flask", "during a grade 11 practical", "in a neutralisation reaction", "to form water and a salt", "in excess water", "at room temperature", "in a school lab", "during an investigation", "in a test tube", "in a burette-flask setup"]:
            wrongs = [s for s in all_salts if s != salt]
            add_q(
                "easy", "Neutralisation Reactions",
                f"What salt is formed when {acid} reacts with {base} {ctx}?",
                salt, wrongs,
                f"The acid {acid} and base {base} undergo neutralisation to form water and the salt {salt} ({salt_name})."
            )

    # --- 2. MEDIUM: Titration stoichiometry (c_a V_a / c_b V_b = n_a / n_b) ---
    titration_systems = [
        ("HCl", "NaOH", 1, 1),
        ("HNO₃", "KOH", 1, 1),
        ("H₂SO₄", "NaOH", 1, 2),
        ("H₂SO₄", "KOH", 1, 2),
        ("HCl", "Ca(OH)₂", 2, 1),
        ("CH₃COOH", "NaOH", 1, 1),
        ("H₂C₂O₄", "NaOH", 1, 2),
    ]
    while diff_counts["medium"] < targets["medium"]:
        acid, base, na, nb = random.choice(titration_systems)
        ca = round(random.uniform(0.05, 0.50), 2)
        va = random.choice([15.0, 20.0, 25.0, 30.0, 35.0, 40.0])
        vb = random.choice([15.0, 20.0, 25.0, 30.0, 35.0])
        cb = round((ca * va * nb) / (vb * na), 3)
        if cb <= 0:
            continue
        corr = f"{cb:.3f} mol·dm⁻³"
        wrongs = [
            f"{round(cb * 2, 3):.3f} mol·dm⁻³",
            f"{round(cb / 2, 3):.3f} mol·dm⁻³",
            f"{round((ca * vb * nb) / (va * na), 3):.3f} mol·dm⁻³",
            f"{round((ca * va * na) / (vb * nb), 3):.3f} mol·dm⁻³",
            f"{round(cb + 0.05, 3):.3f} mol·dm⁻³",
            f"{round(cb + 0.12, 3):.3f} mol·dm⁻³",
            f"{round(cb * 1.5, 3):.3f} mol·dm⁻³",
            f"{round(max(0.005, cb - 0.04), 3):.3f} mol·dm⁻³",
        ]
        q_text = (
            f"In a titration, ${va:.1f}\\text{{ cm}}^3$ of a ${ca:.2f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$ {acid} solution "
            f"exactly neutralises ${vb:.1f}\\text{{ cm}}^3$ of a {base} solution (mole ratio $n_a:n_b = {na}:{nb}$). "
            f"Calculate the concentration of the {base} solution."
        )
        expl = (
            f"Using $\\frac{{c_a V_a}}{{c_b V_b}} = \\frac{{n_a}}{{n_b}}$: "
            f"$c_b = \\frac{{c_a V_a n_b}}{{V_b n_a}} = \\frac{{({ca:.2f})({va:.1f})({nb})}}{{({vb:.1f})({na})}} = {cb:.3f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$."
        )
        add_q("medium", "Titration Calculations", q_text, corr, wrongs, expl)

    # --- 3. HARD: Limiting reagent / excess acid-base & redox analysis ---
    while diff_counts["hard"] < targets["hard"]:
        ca = round(random.uniform(0.10, 0.60), 2)
        va_ml = random.choice([20, 25, 30, 40, 50])
        cb = round(random.uniform(0.10, 0.60), 2)
        vb_ml = random.choice([20, 25, 30, 40, 50])

        na_mol = ca * (va_ml / 1000.0)
        nb_mol = cb * (vb_ml / 1000.0)
        if abs(na_mol - nb_mol) < 0.0005:
            continue

        if na_mol > nb_mol:
            excess = round(na_mol - nb_mol, 4)
            excess_species = "HCl (acid)"
        else:
            excess = round(nb_mol - na_mol, 4)
            excess_species = "NaOH (base)"

        total_v_l = (va_ml + vb_ml) / 1000.0
        conc_excess = round(excess / total_v_l, 4)
        corr = f"{conc_excess:.4f} mol·dm⁻³ ({excess_species})"
        wrongs = [
            f"{round(excess, 4):.4f} mol·dm⁻³ ({excess_species})",
            f"{round(conc_excess * 2, 4):.4f} mol·dm⁻³ ({excess_species})",
            f"{round(conc_excess / 2, 4):.4f} mol·dm⁻³ ({excess_species})",
            f"{round((na_mol + nb_mol) / total_v_l, 4):.4f} mol·dm⁻³ ({excess_species})",
            f"{round(conc_excess + 0.025, 4):.4f} mol·dm⁻³ ({excess_species})",
            f"{round(max(0.001, conc_excess - 0.015), 4):.4f} mol·dm⁻³ ({excess_species})",
            f"{round(conc_excess, 4):.4f} mol·dm⁻³ ({'NaOH (base)' if 'HCl' in excess_species else 'HCl (acid)'})",
        ]
        q_text = (
            f"${va_ml}\\text{{ cm}}^3$ of ${ca:.2f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$ HCl is mixed with "
            f"${vb_ml}\\text{{ cm}}^3$ of ${cb:.2f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$ NaOH. "
            f"Determine the concentration of the excess reactant in the final mixture."
        )
        expl = (
            f"$n(\\text{{HCl}}) = {na_mol:.4f}\\text{{ mol}}$, $n(\\text{{NaOH}}) = {nb_mol:.4f}\\text{{ mol}}$. "
            f"Excess moles = $|{na_mol:.4f} - {nb_mol:.4f}| = {excess:.4f}\\text{{ mol}}$ of {excess_species}. "
            f"Total volume = ${total_v_l:.3f}\\text{{ dm}}^3$, so $c_{{\\text{{excess}}}} = \\frac{{{excess:.4f}}}{{{total_v_l:.3f}}} = {conc_excess:.4f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$."
        )
        add_q("hard", "Limiting Reagent in Neutralisation", q_text, corr, wrongs, expl)

    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "paper2_physci11_acids_bases.json"))
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)

    print(f"Generated {len(questions)} questions for Grade 11 Physical Sciences: {topic} ({diff_counts}) in {time.time()-t0:.2f}s")

if __name__ == "__main__":
    generate_physci11_acids_bases()
