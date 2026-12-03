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
    # 1. EASY (300): Conjugate Pairs, Concepts, Oxidation Numbers, Neutralisation & Acid Reactions
    # ==========================================================
    conjugate_pairs = [
        ("HCl", "Cl⁻"), ("HNO₃", "NO₃⁻"), ("H₂SO₄", "HSO₄⁻"), ("HSO₄⁻", "SO₄²⁻"),
        ("CH₃COOH", "CH₃COO⁻"), ("H₂CO₃", "HCO₃⁻"), ("HCO₃⁻", "CO₃²⁻"), ("NH₄⁺", "NH₃"),
        ("H₃O⁺", "H₂O"), ("H₂O", "OH⁻"), ("H₃PO₄", "H₂PO₄⁻"), ("HF", "F⁻"),
    ]
    all_species = [
        "Cl⁻", "NO₃⁻", "HSO₄⁻", "SO₄²⁻", "CH₃COO⁻", "HCO₃⁻", "CO₃²⁻",
        "NH₃", "H₂O", "OH⁻", "H₂PO₄⁻", "F⁻", "H₃O⁺", "NH₄⁺", "HCl", "Na⁺",
    ]
    for acid, base in conjugate_pairs:
        for tmpl in [
            f"According to Brønsted-Lowry theory, what is the conjugate base of {acid}?",
            f"Identify the conjugate base formed when {acid} donates one $\\text{{H}}^+$ ion.",
            f"When {acid} acts as a Brønsted-Lowry acid, which species is its conjugate base?",
        ]:
            wrongs = [s for s in all_species if s != base and s != acid]
            random.shuffle(wrongs)
            add_q("easy", "Brønsted-Lowry Theory", tmpl, base, wrongs[:8], f"{acid} loses one $\\text{{H}}^+$ to form its conjugate base {base}.")

        for tmpl_b in [
            f"What is the conjugate acid of the Brønsted-Lowry base {base}?",
            f"Identify the species formed when {base} accepts a single proton ($\\text{{H}}^+$).",
        ]:
            wrongs = [s for s in all_species if s != acid and s != base]
            random.shuffle(wrongs)
            add_q("easy", "Brønsted-Lowry Theory", tmpl_b, acid, wrongs[:8], f"{base} accepts one $\\text{{H}}^+$ to form its conjugate acid {acid}.")

    acid_base_concepts = [
        ("According to the Brønsted-Lowry model, an acid is defined as a...", "proton ($\\text{H}^+$) donor",
         ["proton ($\\text{H}^+$) acceptor", "electron pair donor", "hydroxide ($\\text{OH}^-$) donor", "substance that increases $\\text{OH}^-$ concentration", "neutron donor", "electron acceptor", "salt former"],
         "Brønsted-Lowry defines an acid as a proton ($\\text{H}^+$) donor."),
        ("According to the Brønsted-Lowry model, a base is defined as a...", "proton ($\\text{H}^+$) acceptor",
         ["proton ($\\text{H}^+$) donor", "hydrogen gas producer", "electron pair acceptor", "substance that releases $\\text{H}_3\\text{O}^+$", "oxygen donor", "oxide former", "neutron acceptor"],
         "Brønsted-Lowry defines a base as a proton ($\\text{H}^+$) acceptor."),
        ("A substance that can act as either a Brønsted-Lowry acid or base (e.g. $\\text{H}_2\\text{O}$ or $\\text{HCO}_3^-$) is called an...", "ampholyte (amphiprotic substance)",
         ["electrolyte", "indicator", "monoprotic acid", "buffer", "catalyst", "oxidising agent", "anhydrous salt"],
         "An ampholyte can either donate or accept a proton depending on the reaction partner."),
        ("In a redox reaction, oxidation is defined in terms of electron transfer as...", "loss of electrons",
         ["gain of electrons", "gain of protons", "loss of oxygen", "decrease in oxidation number", "gain of hydrogen", "sharing of neutrons", "precipitation of ions"],
         "OIL RIG: Oxidation Is Loss of electrons (and increase in oxidation number)."),
        ("In a redox reaction, reduction is defined in terms of electron transfer as...", "gain of electrons",
         ["loss of electrons", "increase in oxidation number", "loss of protons", "gain of oxygen", "release of $\\text{H}^+$ ions", "loss of mass", "neutralisation"],
         "OIL RIG: Reduction Is Gain of electrons (and decrease in oxidation number)."),
        ("Which gas is always produced when a dilute acid reacts with a metal carbonate (e.g. $\\text{CaCO}_3$)?", "Carbon dioxide ($\\text{CO}_2$)",
         ["Hydrogen ($\\text{H}_2$)", "Oxygen ($\\text{O}_2$)", "Nitrogen ($\\text{N}_2$)", "Ammonia ($\\text{NH}_3$)", "Chlorine ($\\text{Cl}_2$)", "Sulphur dioxide ($\\text{SO}_2$)"],
         "Acid + metal carbonate $\\to$ salt + water + carbon dioxide gas."),
        ("Which gas is produced when an active metal (such as $\\text{Zn}$ or $\\text{Mg}$) reacts with dilute hydrochloric acid?", "Hydrogen ($\\text{H}_2$)",
         ["Carbon dioxide ($\\text{CO}_2$)", "Oxygen ($\\text{O}_2$)", "Chlorine ($\\text{Cl}_2$)", "Water vapour ($\\text{H}_2\\text{O}$)", "Nitrogen ($\\text{N}_2$)", "Methane ($\\text{CH}_4$)"],
         "Acid + reactive metal $\\to$ salt + hydrogen gas."),
    ]
    for q_text, corr, wrongs, expl in acid_base_concepts:
        add_q("easy", "Acid-Base & Redox Concepts", q_text, corr, wrongs, expl)

    ox_compounds = [
        ("H₂SO₄", "S", "+6", ["-2", "0", "+2", "+4", "-4", "+5", "+7"], "2(+1) + x + 4(-2) = 0 $\\Rightarrow$ x = +6."),
        ("HNO₃", "N", "+5", ["-3", "+1", "+2", "+3", "+4", "+6", "-1"], "(+1) + x + 3(-2) = 0 $\\Rightarrow$ x = +5."),
        ("KMnO₄", "Mn", "+7", ["+2", "+3", "+4", "+5", "+6", "0", "-1"], "(+1) + x + 4(-2) = 0 $\\Rightarrow$ x = +7."),
        ("K₂Cr₂O₇", "Cr", "+6", ["+2", "+3", "+4", "+5", "+7", "0", "-2"], "2(+1) + 2x + 7(-2) = 0 $\\Rightarrow$ x = +6."),
        ("NH₃", "N", "-3", ["+3", "+1", "-1", "0", "+5", "-2", "+2"], "x + 3(+1) = 0 $\\Rightarrow$ x = -3."),
        ("CO₂", "C", "+4", ["+2", "-4", "0", "+1", "-2", "+3", "+6"], "x + 2(-2) = 0 $\\Rightarrow$ x = +4."),
        ("SO₃²⁻", "S", "+4", ["+6", "-2", "+2", "0", "+3", "+5", "-4"], "x + 3(-2) = -2 $\\Rightarrow$ x = +4."),
        ("ClO₃⁻", "Cl", "+5", ["-1", "+1", "+3", "+7", "0", "+4", "+6"], "x + 3(-2) = -1 $\\Rightarrow$ x = +5."),
        ("H₂O₂", "O", "-1", ["-2", "0", "+1", "+2", "-3", "+4", "-4"], "In peroxides, 2(+1) + 2x = 0 $\\Rightarrow$ x = -1."),
        ("Fe₂O₃", "Fe", "+3", ["+2", "0", "+1", "+4", "+6", "-3", "-2"], "2x + 3(-2) = 0 $\\Rightarrow$ x = +3."),
        ("MnO₂", "Mn", "+4", ["+2", "+7", "+6", "0", "-2", "+3", "+5"], "x + 2(-2) = 0 $\\Rightarrow$ x = +4."),
        ("CrO₄²⁻", "Cr", "+6", ["+3", "+2", "+4", "+5", "+7", "0", "-2"], "x + 4(-2) = -2 $\\Rightarrow$ x = +6."),
        ("NO₂⁻", "N", "+3", ["+5", "-3", "+4", "+1", "0", "+2", "-1"], "x + 2(-2) = -1 $\\Rightarrow$ x = +3."),
        ("PO₄³⁻", "P", "+5", ["+3", "-3", "+1", "+4", "0", "+6", "-1"], "x + 4(-2) = -3 $\\Rightarrow$ x = +5."),
    ]
    for comp, elem, corr, wrongs, expl in ox_compounds:
        for tmpl in [
            f"Determine the oxidation number of {elem} in {comp}.",
            f"What is the oxidation state of {elem} in {comp}?",
            f"Calculate the oxidation number assigned to {elem} in {comp}.",
        ]:
            add_q("easy", "Oxidation Numbers", tmpl, corr, wrongs, expl)

    neutralisation_pairs = [
        ("HCl", "NaOH", "NaCl", "sodium chloride"),
        ("HCl", "KOH", "KCl", "potassium chloride"),
        ("HNO₃", "NaOH", "NaNO₃", "sodium nitrate"),
        ("HNO₃", "KOH", "KNO₃", "potassium nitrate"),
        ("H₂SO₄", "NaOH", "Na₂SO₄", "sodium sulphate"),
        ("H₂SO₄", "KOH", "K₂SO₄", "potassium sulphate"),
        ("CH₃COOH", "NaOH", "CH₃COONa", "sodium ethanoate"),
        ("HCl", "Ca(OH)₂", "CaCl₂", "calcium chloride"),
        ("HNO₃", "Mg(OH)₂", "Mg(NO₃)₂", "magnesium nitrate"),
    ]
    all_salts = ["NaCl", "KCl", "NaNO₃", "KNO₃", "Na₂SO₄", "K₂SO₄", "CH₃COONa", "CaCl₂", "MgCl₂", "NH₄Cl", "Mg(NO₃)₂"]
    for acid, base, salt, salt_name in neutralisation_pairs:
        for ctx in ["in a laboratory titration", "in aqueous solution", "at 25 °C", "during complete neutralisation", "in a conical flask", "at the equivalence point", "in a beaker", "in stoichiometric quantities", "in a volumetric experiment", "under standard lab conditions", "during an acid-base practical", "when mixed in solution", "in a burette-flask titration", "in an acid-base reaction", "to form water and a salt", "in excess water", "at room temperature", "in a school investigation", "during a neutralisation study", "when reacted completely"]:
            if diff_counts["easy"] >= targets["easy"]:
                break
            wrongs = [s for s in all_salts if s != salt]
            add_q("easy", "Neutralisation Reactions",
                  f"What salt is formed when {acid} reacts with {base} {ctx}?",
                  salt, wrongs, f"{acid} + {base} forms water and the salt {salt} ({salt_name}).")

    # Strong vs weak acids/bases & pH classification to complete easy (300)
    strength_items = [
        ("HCl (hydrochloric acid)", "Strong acid (ionises completely in water)"),
        ("HNO₃ (nitric acid)", "Strong acid (ionises completely in water)"),
        ("H₂SO₄ (sulphuric acid)", "Strong acid (ionises completely in water)"),
        ("CH₃COOH (ethanoic acid)", "Weak acid (ionises incompletely in water)"),
        ("H₂CO₃ (carbonic acid)", "Weak acid (ionises incompletely in water)"),
        ("H₂C₂O₄ (oxalic acid)", "Weak acid (ionises incompletely in water)"),
        ("NaOH (sodium hydroxide)", "Strong base (dissociates completely in water)"),
        ("KOH (potassium hydroxide)", "Strong base (dissociates completely in water)"),
        ("NH₃ (ammonia)", "Weak base (ionises incompletely in water)"),
        ("CaCO₃ / Na₂CO₃ (carbonate base)", "Weak base (partially accepts protons in water)"),
    ]
    all_str_labels = list({lbl for _, lbl in strength_items}) + ["Neutral salt with pH = 7", "Amphoteric oxide", "Non-electrolyte"]
    for subst, lbl in strength_items:
        for stem in [
            f"Classify {subst} in terms of its degree of ionisation/dissociation in aqueous solution:",
            f"In CAPS Grade 11 acid-base chemistry, how is {subst} classified?",
        ]:
            if diff_counts["easy"] >= targets["easy"]:
                break
            add_q("easy", "Acid and Base Strength", stem, lbl, [x for x in all_str_labels if x != lbl], f"{subst} is a {lbl.lower()}.")

    # ==========================================================
    # 2. MEDIUM (500): Titration Stoichiometry (with Titration Curve), Indicators, Redox Agents
    # ==========================================================
    # 2a. Redox reducing/oxidising agents (120)
    redox_cases = [
        ("Zn(s) + Cu²⁺(aq) → Zn²⁺(aq) + Cu(s)", "Zn(s)", "Cu²⁺(aq)", "Zn loses 2e⁻ (0 → +2) and Cu²⁺ gains 2e⁻ (+2 → 0)."),
        ("Mg(s) + 2HCl(aq) → MgCl₂(aq) + H₂(g)", "Mg(s)", "H⁺(aq) in HCl", "Mg is oxidised (0 → +2) and H⁺ is reduced (+1 → 0)."),
        ("2Fe³⁺(aq) + Sn²⁺(aq) → 2Fe²⁺(aq) + Sn⁴⁺(aq)", "Sn²⁺(aq)", "Fe³⁺(aq)", "Sn²⁺ is oxidised (+2 → +4) and Fe³⁺ is reduced (+3 → +2)."),
        ("Cl₂(g) + 2Br⁻(aq) → 2Cl⁻(aq) + Br₂(l)", "Br⁻(aq)", "Cl₂(g)", "Br⁻ is oxidised (-1 → 0) and Cl₂ is reduced (0 → -1)."),
        ("Cu(s) + 2Ag⁺(aq) → Cu²⁺(aq) + 2Ag(s)", "Cu(s)", "Ag⁺(aq)", "Cu is oxidised (0 → +2) and Ag⁺ is reduced (+1 → 0)."),
        ("2Al(s) + 3Fe²⁺(aq) → 2Al³⁺(aq) + 3Fe(s)", "Al(s)", "Fe²⁺(aq)", "Al is oxidised (0 → +3) and Fe²⁺ is reduced (+2 → 0)."),
        ("H₂S(g) + Cl₂(g) → 2HCl(g) + S(s)", "H₂S(g)", "Cl₂(g)", "S in H₂S is oxidised (-2 → 0) and Cl₂ is reduced (0 → -1)."),
        ("2I⁻(aq) + H₂O₂(aq) + 2H⁺(aq) → I₂(s) + 2H₂O(l)", "I⁻(aq)", "H₂O₂(aq)", "I⁻ is oxidised (-1 → 0) and O in H₂O₂ is reduced (-1 → -2)."),
    ]
    species_pool = ["Zn(s)", "Cu²⁺(aq)", "Zn²⁺(aq)", "Cu(s)", "Mg(s)", "H⁺(aq) in HCl", "H₂(g)", "Sn²⁺(aq)", "Fe³⁺(aq)", "Fe²⁺(aq)", "Br⁻(aq)", "Cl₂(g)", "Ag⁺(aq)", "Al(s)", "H₂S(g)", "I⁻(aq)", "H₂O₂(aq)"]
    for eq, red_ag, ox_ag, expl in redox_cases:
        for role_q, ans in [
            (f"In the redox reaction ${eq}$, identify the **reducing agent**.", red_ag),
            (f"In the redox reaction ${eq}$, identify the **oxidising agent**.", ox_ag),
            (f"In the redox reaction ${eq}$, which species undergoes **oxidation**?", red_ag),
            (f"In the redox reaction ${eq}$, which species undergoes **reduction**?", ox_ag),
        ]:
            wrongs = [s for s in species_pool if s != ans]
            random.shuffle(wrongs)
            add_q("medium", "Redox Identification", role_q, ans, wrongs[:8], expl)

    # 2b. Titration indicator selection (40)
    ind_cases = [
        ("strong acid (HCl) and strong base (NaOH)", "7.0", "Bromothymol blue (pH 6.0–7.6)",
         ["Methyl orange (pH 3.1–4.4)", "Phenolphthalein (pH 8.3–10.0)", "Congo red (pH 3.0–5.0)", "Thymol blue acidic range (pH 1.2–2.8)", "Alizarin yellow (pH 10.1–12.0)", "Universal pH 1 buffer"]),
        ("weak acid (CH₃COOH) and strong base (NaOH)", "8.8", "Phenolphthalein (pH 8.3–10.0)",
         ["Methyl orange (pH 3.1–4.4)", "Bromothymol blue (pH 6.0–7.6)", "Methyl red (pH 4.2–6.2)", "Congo red (pH 3.0–5.0)", "Thymol blue acidic range", "Bromophenol blue (pH 3.0–4.6)"]),
        ("strong acid (HCl) and weak base (NH₃ / Na₂CO₃)", "5.1", "Methyl orange (pH 3.1–4.4)",
         ["Phenolphthalein (pH 8.3–10.0)", "Alizarin yellow (pH 10.1–12.0)", "Thymolphthalein (pH 9.3–10.5)", "Bromothymol blue (pH 6.0–7.6)", "Litmus alkaline range", "Phenol red (pH 6.8–8.4)"]),
    ]
    for pair_desc, eq_ph, corr, wrongs in ind_cases:
        for ctx in ["standard titration", "volumetric analysis", "endpoint determination", "laboratory practical", "neutralisation titration"]:
            q_text = f"Which indicator is best suited for a {ctx} between a {pair_desc}, where the equivalence point lies near pH {eq_ph}?"
            add_q("medium", "Titration Indicators", q_text, corr, wrongs,
                  f"The indicator colour-change range must span the equivalence point (pH ≈ {eq_ph}): {corr}.",
                  diagram={"type": "titration_curve", "eq_ph": eq_ph, "eq_vol": 25, "show_eq_values": False})

    # 2c. Titration stoichiometry with Titration Curve diagrams (remaining medium)
    titration_systems = [
        ("HCl", "NaOH", 1, 1, "7.0"),
        ("HNO₃", "KOH", 1, 1, "7.0"),
        ("H₂SO₄", "NaOH", 1, 2, "7.0"),
        ("H₂SO₄", "KOH", 1, 2, "7.0"),
        ("HCl", "Ca(OH)₂", 2, 1, "7.0"),
        ("CH₃COOH", "NaOH", 1, 1, "8.8"),
        ("H₂C₂O₄", "NaOH", 1, 2, "8.6"),
    ]
    while diff_counts["medium"] < targets["medium"]:
        acid, base, na, nb, eq_ph = random.choice(titration_systems)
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
            f"$c_b = \\frac{{c_a V_a n_b}}{{V_b n_a}} = \\frac{{({ca:.2f})({va:.1f})({nb})}}{{({vb:.1f})({na})}} = {cb:.3f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$."
        )
        diag = {"type": "titration_curve", "eq_ph": eq_ph, "eq_vol": int(vb), "show_eq_values": False}
        add_q("medium", "Titration Calculations", q_text, corr, wrongs, expl, diagram=diag)

    # ==========================================================
    # 3. HARD (200): Excess Acid/Base + Percentage Purity via Back-Titration / Acid-Carbonate
    # ==========================================================
    # 3a. Percentage purity of impure CaCO3 sample reacted with excess/exact HCl (100)
    hard_pur = 0
    for m_impure in [2.0, 2.5, 3.0, 4.0, 5.0, 6.0]:
        for c_hcl in [0.4, 0.5, 0.6, 0.8, 1.0]:
            for v_hcl_ml in [40, 50, 60, 75, 80, 100]:
                if hard_pur >= 100 or diff_counts["hard"] >= targets["hard"]:
                    break
                # CaCO3 + 2HCl -> CaCl2 + H2O + CO2 (M(CaCO3)=100)
                n_hcl = c_hcl * (v_hcl_ml / 1000.0)
                n_caco3 = 0.5 * n_hcl
                m_pure = n_caco3 * 100.0
                pct = round((m_pure / m_impure) * 100.0, 1)
                if not (35.0 <= pct <= 98.0):
                    continue
                q_text = (
                    f"An impure limestone sample of mass ${m_impure:.1f}\\text{{ g}}$ reacts completely with "
                    f"${v_hcl_ml}\\text{{ cm}}^3$ of ${c_hcl:.1f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$ $\\text{{HCl}}$ "
                    f"($\\text{{CaCO}}_3 + 2\\text{{HCl}} \\to \\text{{CaCl}}_2 + \\text{{H}}_2\\text{{O}} + \\text{{CO}}_2$). "
                    f"Calculate the percentage purity of $\\text{{CaCO}}_3$ ($M = 100\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$)."
                )
                corr = f"{pct:.1f}%"
                wrongs = [
                    f"{min(99.9, round(pct * 2, 1)):.1f}%",
                    f"{round(pct * 0.5, 1):.1f}%",
                    f"{round(pct + 8.5, 1):.1f}%",
                    f"{round(max(5.0, pct - 8.5), 1):.1f}%",
                    f"{round(pct + 14.0, 1):.1f}%",
                    f"{round(max(5.0, pct - 14.0), 1):.1f}%",
                ]
                expl = (
                    f"$n(\\text{{HCl}}) = {c_hcl:.1f} \\times {v_hcl_ml/1000:.3f} = {n_hcl:.4f}\\text{{ mol}}$. "
                    f"$n(\\text{{CaCO}}_3) = \\frac{{1}}{{2}}({n_hcl:.4f}) = {n_caco3:.4f}\\text{{ mol}} \\Rightarrow m = {m_pure:.2f}\\text{{ g}}$. "
                    f"\\% Purity $= \\frac{{{m_pure:.2f}}}{{{m_impure:.1f}}} \\times 100 = {pct:.1f}\\%$."
                )
                if add_q("hard", "Percentage Purity Titration", q_text, corr, wrongs, expl,
                         diagram={"type": "stoichiometry_flask", "gas": "CO₂", "stp": False, "title": "Carbonate Purity Investigation"}):
                    hard_pur += 1

    # 3b. Excess HCl / NaOH limiting reagent mixture (remaining 100 hard)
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
            f"Excess $= {excess:.4f}\\text{{ mol}}$ of {excess_species} in ${total_v_l:.3f}\\text{{ dm}}^3$, so $c = {conc_excess:.4f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$."
        )
        add_q("hard", "Limiting Reagent in Neutralisation", q_text, corr, wrongs, expl,
              diagram={"type": "titration_curve", "eq_ph": "7.0", "eq_vol": va_ml, "show_eq_values": False})

    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "paper2_physci11_acids_bases.json"))
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)

    print(f"Generated {len(questions)} questions for Grade 11 Physical Sciences: {topic} ({diff_counts}) in {time.time()-t0:.2f}s")


if __name__ == "__main__":
    generate_physci11_acids_bases()
