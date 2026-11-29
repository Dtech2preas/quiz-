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

    # --- 1. EASY: Definitions, exothermic vs endothermic, catalyst effects ---
    easy_concepts = [
        ("A chemical reaction that releases energy to the surroundings ($\\Delta H < 0$) is called...", "an exothermic reaction",
         ["an endothermic reaction", "an isothermic reaction", "a photochemical reaction", "a decomposition reaction", "an equilibrium reaction", "a reversible reaction", "an adiabatic reaction"],
         "Exothermic reactions release thermal energy to the surroundings, so $\\Delta H < 0$."),
        ("A chemical reaction that absorbs energy from the surroundings ($\\Delta H > 0$) is called...", "an endothermic reaction",
         ["an exothermic reaction", "a combustion reaction", "a neutralisation reaction", "a nuclear reaction", "an isobaric reaction", "a precipitation reaction", "a condensation reaction"],
         "Endothermic reactions absorb energy from the surroundings, so $\\Delta H > 0$."),
        ("The minimum energy required to start a chemical reaction is called the...", "activation energy ($E_a$)",
         ["heat of reaction ($\\Delta H$)", "enthalpy of products", "kinetic energy", "bond dissociation energy", "ionisation energy", "activated complex", "potential energy"],
         "Activation energy ($E_a$) is the minimum energy colliding particles must have for a reaction to occur."),
        ("The unstable, high-energy transition state formed at the peak of an energy profile diagram is called the...", "activated complex",
         ["catalyst", "limiting reagent", "enthalpy change", "product", "reactant", "spectator ion", "intermediate salt"],
         "The activated complex is the temporary, unstable arrangement of atoms at the maximum potential energy."),
        ("How does adding a catalyst affect the activation energy ($E_a$) and heat of reaction ($\\Delta H$)?", "Lowers $E_a$ and leaves $\\Delta H$ unchanged",
         ["Increases $E_a$ and leaves $\\Delta H$ unchanged", "Lowers both $E_a$ and $\\Delta H$", "Increases both $E_a$ and $\\Delta H$", "Leaves $E_a$ unchanged and lowers $\\Delta H$", "Leaves $E_a$ unchanged and increases $\\Delta H$", "Doubles $E_a$ and halves $\\Delta H$", "Eliminates $\\Delta H$ completely"],
         "A catalyst provides an alternative pathway with lower activation energy ($E_a$), but $\\Delta H$ depends only on reactants and products."),
    ]
    for q_text, corr, wrongs, expl in easy_concepts:
        add_q("easy", "Enthalpy & Activation Energy", q_text, corr, wrongs, expl)

    # Parametric easy: classify ΔH sign as exothermic or endothermic
    while diff_counts["easy"] < targets["easy"]:
        is_exo = random.choice([True, False])
        dh_mag = random.randint(15, 950)
        dh_val = -dh_mag if is_exo else dh_mag
        corr = "Exothermic (releases energy)" if is_exo else "Endothermic (absorbs energy)"
        wrongs = [
            "Endothermic (absorbs energy)" if is_exo else "Exothermic (releases energy)",
            "Isothermal (no energy change)",
            "Equilibrium ($\\Delta H = 0$)",
            "Spontaneous with zero activation energy",
            "Catalysed with zero enthalpy",
            "Reversible with $\\Delta H = 0$",
            "Nuclear fusion",
        ]
        ctx = random.choice([
            "In a laboratory investigation,",
            "For a certain chemical process,",
            "During a reaction in a calorimeter,",
            "A student measures the enthalpy change of a reaction and finds",
            "Given a chemical equation where",
        ])
        q_text = f"{ctx} the heat of reaction is $\\Delta H = {dh_val:+d}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$. How is this reaction classified?"
        expl = f"Since $\\Delta H = {dh_val:+d}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$ is {'negative ($\\Delta H < 0$)' if is_exo else 'positive ($\\Delta H > 0$)'}, the reaction is {'exothermic' if is_exo else 'endothermic'}."
        add_q("easy", "Exothermic vs Endothermic", q_text, corr, wrongs, expl)

    # --- 2. MEDIUM: Calculate ΔH = H_products - H_reactants and E_a = E_complex - E_reactants ---
    while diff_counts["medium"] < targets["medium"]:
        h_react = random.randint(40, 250)
        h_prod = random.randint(20, 300)
        if h_react == h_prod:
            continue
        e_complex = max(h_react, h_prod) + random.randint(30, 180)
        dh = h_prod - h_react
        ea_fwd = e_complex - h_react

        if random.choice([True, False]):
            corr = f"{dh:+d} kJ·mol⁻¹"
            wrongs = [
                f"{-dh:+d} kJ·mol⁻¹",
                f"{ea_fwd} kJ·mol⁻¹",
                f"{e_complex - h_prod} kJ·mol⁻¹",
                f"{h_react + h_prod} kJ·mol⁻¹",
                f"{dh + 25:+d} kJ·mol⁻¹",
                f"{dh - 25:+d} kJ·mol⁻¹",
                f"{e_complex} kJ·mol⁻¹",
            ]
            q_text = (
                f"For a chemical reaction, the potential energy of the reactants is ${h_react}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$, "
                f"the potential energy of the products is ${h_prod}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$, and the activated complex is at "
                f"${e_complex}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$. Calculate the heat of reaction ($\\Delta H$)."
            )
            expl = f"$\\Delta H = H_{{\\text{{products}}}} - H_{{\\text{{reactants}}}} = {h_prod} - {h_react} = {dh:+d}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$."
            add_q("medium", "Heat of Reaction (ΔH)", q_text, corr, wrongs, expl)
        else:
            corr = f"{ea_fwd} kJ·mol⁻¹"
            wrongs = [
                f"{e_complex - h_prod} kJ·mol⁻¹",
                f"{e_complex} kJ·mol⁻¹",
                f"{abs(dh)} kJ·mol⁻¹",
                f"{h_react + e_complex} kJ·mol⁻¹",
                f"{ea_fwd + 30} kJ·mol⁻¹",
                f"{max(5, ea_fwd - 20)} kJ·mol⁻¹",
                f"{h_prod} kJ·mol⁻¹",
            ]
            q_text = (
                f"In a reaction, the reactants have potential energy ${h_react}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$ and the activated complex "
                f"has potential energy ${e_complex}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$ (products at ${h_prod}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$). "
                f"Calculate the activation energy ($E_a$) for the forward reaction."
            )
            expl = f"$E_a(\\text{{forward}}) = E_{{\\text{{activated complex}}}} - H_{{\\text{{reactants}}}} = {e_complex} - {h_react} = {ea_fwd}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$."
            add_q("medium", "Activation Energy Calculations", q_text, corr, wrongs, expl)

    # --- 3. HARD: Reverse activation energy & catalyst-lowered activation energy ---
    while diff_counts["hard"] < targets["hard"]:
        ea_fwd = random.randint(60, 220)
        dh = random.choice([-1, 1]) * random.randint(20, 120)
        ea_rev = ea_fwd - dh
        if ea_rev <= 10:
            continue
        cat_drop = random.randint(15, min(45, ea_fwd - 15))
        ea_fwd_cat = ea_fwd - cat_drop
        ea_rev_cat = ea_rev - cat_drop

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
            f"A reversible reaction has a forward activation energy of ${ea_fwd}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$ and "
            f"$\\Delta H = {dh:+d}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$. When a catalyst is added, the forward activation energy "
            f"decreases by ${cat_drop}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$. Calculate the activation energy of the reverse reaction in the presence of the catalyst."
        )
        expl = (
            f"Without catalyst: $E_a(\\text{{reverse}}) = E_a(\\text{{forward}}) - \\Delta H = {ea_fwd} - ({dh:+d}) = {ea_rev}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$. "
            f"The catalyst lowers both forward and reverse barriers by ${cat_drop}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$, giving ${ea_rev} - {cat_drop} = {ea_rev_cat}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$."
        )
        add_q("hard", "Reverse Activation Energy & Catalysts", q_text, corr, wrongs, expl)

    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "paper2_physci11_energy_change.json"))
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)

    print(f"Generated {len(questions)} questions for Grade 11 Physical Sciences: {topic} ({diff_counts}) in {time.time()-t0:.2f}s")

if __name__ == "__main__":
    generate_physci11_energy_change()
