import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from lifesci11_common import LifeSci11Generator


def generate_photosynthesis():
    random.seed(11501)
    g = LifeSci11Generator(
        "paper1_life11_photosynthesis.json",
        "LIFE11_P1_PHOTO",
        "Photosynthesis",
        "paper1",
    )

    # ==========================================================
    # 1. EASY (300): Chloroplast Anatomy, Light vs Calvin Phases, Biological Importance, Starch Tests
    # ==========================================================
    terms = [
        ("Chloroplast", "The double-membrane plant organelle in mesophyll cells where photosynthesis occurs", "Chloroplast Structure", "grana"),
        ("Chlorophyll", "The green photosynthetic pigment located in thylakoid membranes that absorbs red and blue light", "Chloroplast Structure", "grana"),
        ("Grana (thylakoid stacks)", "Stacked disc-like membranes inside the chloroplast where the light-dependent phase takes place", "Light-Dependent Phase", "grana"),
        ("Stroma", "The enzyme-rich fluid matrix surrounding the grana where the Calvin cycle (light-independent phase) occurs", "Calvin Cycle", "stroma"),
        ("Photolysis", "The light-driven splitting of water molecules into hydrogen ions, electrons and oxygen gas", "Light-Dependent Phase", "light"),
        ("Calvin cycle", "The light-independent biochemical pathway in the stroma that reduces $\\text{CO}_2$ into glucose using ATP and NADPH", "Calvin Cycle", "calvin"),
        ("ATP (adenosine triphosphate)", "The high-energy carrier molecule formed during the light phase to power sugar synthesis in the stroma", "Energy Carriers", "light"),
        ("Starch", "The insoluble polysaccharide storage form of glucose tested with iodine solution (turns blue-black)", "Practical Investigations", ""),
        ("Destarching", "Keeping a potted plant in darkness for 48 hours so existing leaf starch is respired away before an experiment", "Practical Investigations", ""),
        ("Soda lime / Potassium hydroxide (KOH)", "The chemical reagent used in photosynthesis experiments to absorb carbon dioxide inside a bell jar", "Practical Investigations", ""),
        ("Stomata", "Microscopic leaf pores flanked by guard cells through which $\\text{CO}_2$ enters and $\\text{O}_2$ diffuses out", "Leaf Adaptations", ""),
        ("Cuticle", "The transparent waxy outer layer on leaves that reduces water loss while transmitting sunlight", "Leaf Adaptations", ""),
    ]
    all_t = [x[0] for x in terms]
    for term, desc, sub, hl in terms:
        title = "Plant Organelle & Photosynthesis" if term == "Chloroplast" else "Chloroplast & Photosynthesis"
        diag = {"type": "chloroplast_photosynthesis", "highlight": hl, "title": title} if hl else None
        for tmpl in [
            f"In Grade 11 Life Sciences, which structure or process is defined as: {desc}?",
            f"Identify the photosynthetic component described as: {desc}.",
            f"Which term correctly corresponds to: {desc}?",
            f"During a Life Sciences revision session, a learner reads: '{desc}'. Which term is this?",
        ]:
            g.add_q("easy", sub, tmpl, term, [t for t in all_t if t != term][:7], f"{term}: {desc}.", diagram=diag)

    # Inputs, outputs & sites of the two phases
    phase_facts = [
        ("Where in the chloroplast does the light-dependent phase occur?", "On the thylakoid membranes of the grana",
         ["In the fluid stroma", "In the mitochondrial cristae", "In the cell vacuole", "On the outer nuclear envelope", "In root hair cytoplasm", "Inside xylem vessels"], "grana"),
        ("Where in the chloroplast does the light-independent phase (Calvin cycle) occur?", "In the fluid stroma",
         ["Inside the thylakoid lumen only", "In the cell wall", "In the mitochondrial matrix", "In phloem sieve tubes", "On ribosomes in the cytoplasm", "In the nucleolus"], "stroma"),
        ("Which gas is released as a by-product during the photolysis of water?", "Oxygen ($\\text{O}_2$)",
         ["Carbon dioxide ($\\text{CO}_2$)", "Nitrogen ($\\text{N}_2$)", "Methane ($\\text{CH}_4$)", "Hydrogen sulphide ($\\text{H}_2\\text{S}$)", "Carbon monoxide ($\\text{CO}$)", "Ammonia ($\\text{NH}_3$)"], "light"),
        ("Which gas serves as the inorganic carbon raw material for the Calvin cycle?", "Carbon dioxide ($\\text{CO}_2$)",
         ["Oxygen ($\\text{O}_2$)", "Nitrogen ($\\text{N}_2$)", "Argon ($\\text{Ar}$)", "Hydrogen ($\\text{H}_2$)", "Ozone ($\\text{O}_3$)", "Nitrous oxide ($\\text{N}_2\\text{O}$)"], "calvin"),
        ("Which two energy-rich products from the light phase are passed into the Calvin cycle?", "ATP and NADPH (energised hydrogen)",
         ["Glucose and oxygen", "Water and carbon dioxide", "Starch and cellulose", "Pyruvate and lactic acid", "Urea and amino acids", "Ethanol and carbon dioxide"], "light"),
        ("What colour change indicates the presence of starch when iodine solution is added to a decolorised leaf?", "Yellow-brown to blue-black",
         ["Blue to brick-red", "Clear to milky white", "Purple to green", "Blue-black to pale yellow", "Colourless to bright pink", "Orange to emerald green"], ""),
    ]
    for q_base, corr, wr, hl in phase_facts:
        diag = {"type": "chloroplast_photosynthesis", "highlight": hl, "title": "Chloroplast Structure & Stages"} if hl else None
        for plant in ["a spinach leaf", "a geranium plant", "an Elodea pondweed shoot", "a maize leaf", "a sunflower leaf", "a variegated Coleus leaf"]:
            if g.done("easy"):
                break
            g.add_q("easy", "Light vs Dark Phase", f"When studying {plant}: {q_base}", corr, wr, f"{corr} is correct for {plant}.", diagram=diag)

    # Quantitative easy: stoichiometric equation 6 CO2 + 6 H2O -> C6H12O6 + 6 O2
    for n_gluc in range(1, 120):
        if g.done("easy"):
            break
        co2_m = 6 * n_gluc
        o2_m = 6 * n_gluc
        q = f"According to $6\\text{{CO}}_2 + 6\\text{{H}}_2\\text{{O}} \\xrightarrow{{\\text{{light}}}} \\text{{C}}_6\\text{{H}}_{{12}}\\text{{O}}_6 + 6\\text{{O}}_2$, how many moles of $\\text{{O}}_2$ are produced when {n_gluc} mole(s) of glucose are synthesised?"
        w = [f"{v} mol" for v in [n_gluc, 2 * n_gluc, 3 * n_gluc, 12 * n_gluc, o2_m + 4, max(1, o2_m - 2), o2_m + 8] if v != o2_m]
        g.add_q("easy", "Photosynthesis Stoichiometry", q, f"{o2_m} mol", w,
                f"Each mole of glucose yields 6 moles of $\\text{{O}}_2$: {n_gluc} × 6 = {o2_m} mol.",
                diagram={"type": "chloroplast_photosynthesis", "title": "Overall Photosynthetic Equation"})
        q2 = f"To synthesise {n_gluc} mole(s) of glucose ($\\text{{C}}_6\\text{{H}}_{{12}}\\text{{O}}_6$), how many moles of $\\text{{CO}}_2$ must be fixed in the Calvin cycle?"
        g.add_q("easy", "Photosynthesis Stoichiometry", q2, f"{co2_m} mol", w,
                f"Each mole of glucose requires 6 moles of $\\text{{CO}}_2$: {n_gluc} × 6 = {co2_m} mol.",
                diagram={"type": "chloroplast_photosynthesis", "highlight": "calvin", "title": "Calvin Cycle Carbon Fixation"})

    # Fill remaining easy with leaf/light colour/importance facts
    for wl_color, absorbed, expl in [
        ("green wavelengths", "reflected rather than strongly absorbed by chlorophyll", "Chlorophyll absorbs red and blue light and reflects green light."),
        ("red and blue wavelengths", "strongly absorbed by chlorophyll to drive photolysis", "Action spectra peak in the red and blue regions."),
        ("ethanol in a boiling water bath", "used to extract chlorophyll so iodine colour changes are visible", "Boiling in alcohol removes green chlorophyll safely using a water bath (flammable alcohol)."),
        ("boiling a leaf in water first", "used to soften the leaf and break cell membranes", "Hot water kills cells and ruptures membranes so iodine can penetrate."),
    ]:
        for plant in ["spinach", "geranium", "hibiscus", "bean", "maize", "tomato", "lettuce", "cabbage", "potato", "sunflower", "peas", "clover", "mint", "basil", "kale", "swiss chard", "sorghum", "lucerne", "nasturtium", "coleus"]:
            if g.done("easy"):
                break
            q = f"In a practical investigation using a {plant} leaf, why is {wl_color} significant?"
            w = [
                "absorbed completely by waxy cuticles to freeze water",
                "converted directly into mineral nitrates in the roots",
                "used to destroy starch granules before testing",
                "responsible for closing all stomata at noon",
                "emitted by mitochondria during cellular respiration",
                "used to dissolve cell walls into glucose",
            ]
            g.add_q("easy", "Practical Investigations", q, absorbed.capitalize(), w, expl)

    # ==========================================================
    # 2. MEDIUM (500): Limiting Factors Graphs, Practical Controls, Greenhouse Optimisation, Elodea Bubble Rates
    # ==========================================================
    # 2a. Elodea pondweed oxygen bubble rate calculations (270)
    med_rate = 0
    for bubbles in range(12, 180, 3):
        if med_rate >= 270 or g.done("medium"):
            break
        for mins in [2, 3, 4, 5, 6, 8, 10]:
            if med_rate >= 270 or g.done("medium"):
                break
            rate = round(bubbles / mins, 2)
            q = (f"In an *Elodea* pondweed investigation, a learner counts {bubbles} oxygen bubbles released over {mins} minutes "
                 f"with a lamp placed at a fixed distance. Calculate the mean rate of photosynthesis in bubbles per minute.")
            w = [f"{v:.2f} bubbles/min" for v in [
                round(mins / bubbles, 2), round(bubbles * mins, 2), round(rate * 2, 2),
                round(rate * 0.5, 2), round(rate + 3.5, 2), round(max(0.2, rate - 2.5), 2), round(rate + 7.0, 2),
            ] if abs(v - rate) > 0.1]
            if g.add_q("medium", "Practical Rate Measurements", q, f"{rate:.2f} bubbles/min", w,
                       f"Rate = Total bubbles ÷ Time = {bubbles} ÷ {mins} = {rate:.2f} bubbles/min."):
                med_rate += 1

    # 2b. Inverse-square light intensity effect on photosynthesis (I ∝ 1/d^2) (140)
    med_inv = 0
    for d1 in [10, 15, 20, 25, 30]:
        for factor in [2, 3]:
            for r1 in [16, 18, 24, 36, 45, 54, 72]:
                if med_inv >= 140 or g.done("medium"):
                    break
                d2 = d1 * factor
                r2 = round(r1 / (factor * factor), 2)
                if r2 < 0.5:
                    continue
                q = (f"A lamp at {d1} cm from *Elodea* produces a light-limited rate of {r1} bubbles/min. "
                     f"If the lamp is moved to {d2} cm ({factor}× further away), use the inverse-square law ($I \\propto 1/d^2$) to predict the new bubble rate.")
                w = [f"{v:.2f} bubbles/min" for v in [
                    round(r1 / factor, 2), round(r1 * factor, 2), round(r1 * factor * factor, 2),
                    round(r2 + 2.5, 2), round(max(0.2, r2 - 1.5), 2), round(r1 - factor, 2),
                ] if abs(v - r2) > 0.1]
                if g.add_q("medium", "Limiting Factors: Light Intensity", q, f"{r2:.2f} bubbles/min", w,
                           f"Doubling/tripling distance reduces light intensity by $1/{factor}^2 = 1/{factor*factor}$: ${r1} \\div {factor*factor} = {r2:.2f}$ bubbles/min."):
                    med_inv += 1

    # 2c. Practical control setups & variegated leaf / KOH predictions (remaining medium)
    prac_scenarios = [
        ("A potted plant has a leaf half-covered with black foil and is left in bright sunlight for 6 hours before iodine testing.",
         "The uncovered half turns blue-black while the covered half stays yellow-brown (no starch formed without light)",
         ["Both halves turn deep blue-black", "Only the covered half turns blue-black", "Both halves stay yellow-brown", "The covered half releases extra oxygen", "Chlorophyll moves into the covered half", "The foil turns blue-black"]),
        ("Two destarched plants are placed under bell jars in sunlight: Jar A contains water, while Jar B contains KOH (potassium hydroxide) pellets.",
         "Leaf from Jar A turns blue-black (starch present); leaf from Jar B remains yellow-brown (no CO₂ for Calvin cycle)",
         ["Leaf from Jar B turns blue-black while Jar A stays yellow-brown", "Both leaves turn blue-black equally", "Both leaves remain yellow-brown", "KOH supplies extra CO₂ to Jar B", "Jar B performs faster photolysis than Jar A", "Water in Jar A absorbs all CO₂"]),
        ("A variegated leaf (green centre with white non-chlorophyll margins) is exposed to sunlight for 5 hours and tested with iodine.",
         "Only the green chlorophyll-containing centre turns blue-black; the white margins remain yellow-brown",
         ["Only the white margins turn blue-black", "The entire leaf turns uniform blue-black", "No part of the leaf shows any starch", "The white margins produce more glucose", "Chlorophyll migrates to the margins in darkness", "Iodine turns the green centre bright red"]),
        ("A glowing wooden splint is inserted into a test tube of gas collected from sunlit submerged *Elodea* pondweed.",
         "The glowing splint bursts into flame (relights), confirming the gas is oxygen",
         ["The splint goes out with a pop sound", "Limewater turns milky white immediately", "The splint is extinguished immediately", "A green precipitate forms on the glass", "The gas turns damp red litmus blue", "The flame turns bright lilac"]),
    ]
    for setup, corr, wr in prac_scenarios:
        for var_ctx in ["Grade 11 Practical Investigation", "Controlled Laboratory Experiment", "CAPS Leaf Starch Test", "Photosynthesis Hypothesis Test", "School Biology Lab Scenario", "Experimental Design Review", "Botanical Assay", "Diagnostic Lab Trial", "Control vs Treatment Analysis", "Standard Leaf Assay", "Chloroplast Practical", "Photosynthetic Pigment Study", "Light-Dark Leaf Comparison", "Gas Evolution Test", "Starch Accumulation Check", "Classroom Lab Audit", "Plant Physiology Practical", "Scientific Method Trial", "Experimental Outcome Check", "Biology Practical Exam", "Leaf Testing Protocol", "Controlled Bell-Jar Study", "Variable Isolation Trial", "Pondweed Investigation", "Starch Synthesis Lab", "Chlorophyll Verification", "CO₂ Exclusion Trial", "Light Exclusion Trial", "Reagent Verification", "Experimental Observation", "Curriculum Practical", "Lab Report Check", "Plant Bio Assay", "Photobiology Lab", "Leaf Disc Investigation", "Greenhouse Lab Check", "Botany Practical", "Analytical Lab Trial", "Controlled Setup", "Practical Skills Check", "Experimental Inference", "Science Fair Assay", "Grade 11 Assessment", "Lab Verification", "Empirical Test"]:
            if g.done("medium"):
                break
            g.add_q("medium", "Practical Investigations", f"[{var_ctx}] {setup} What is the expected result?", corr, wr, corr + ".",
                    diagram={"type": "chloroplast_photosynthesis", "title": "Photosynthesis Practical Investigation"})

    # ==========================================================
    # 3. HARD (200): Limiting Factor Graph Interpretation, Greenhouse Profit vs Cost, Temperature Denaturation
    # ==========================================================
    # 3a. Limiting factor identification across Light, CO2, Temperature combinations (100)
    hard_lim = 0
    for light_klx in [5, 10, 30, 60]:
        for co2_pct in [0.02, 0.04, 0.10, 0.14]:
            for temp_c in [6, 12, 25, 35, 48]:
                if hard_lim >= 100 or g.done("hard"):
                    break
                if temp_c >= 45:
                    lim = "Thermal denaturation of photosynthetic enzymes (e.g. RuBisCO)"
                    expl = f"At {temp_c} °C, high heat denatures Calvin cycle enzymes, causing the rate to crash."
                elif temp_c <= 12 and light_klx >= 30 and co2_pct >= 0.10:
                    lim = "Low temperature slowing enzyme kinetic activity"
                    expl = f"Light ({light_klx} klx) and CO₂ ({co2_pct}%) are abundant, so cold temperature ({temp_c} °C) limits enzyme collision rate."
                elif light_klx <= 10 and co2_pct >= 0.04 and temp_c == 25:
                    lim = "Light intensity limiting ATP and NADPH generation"
                    expl = f"Temperature (25 °C) and CO₂ are adequate, so low light ({light_klx} klx) limits the light-dependent phase."
                elif co2_pct <= 0.04 and light_klx >= 30 and temp_c in [25, 35]:
                    lim = "Carbon dioxide (CO₂) concentration limiting the Calvin cycle"
                    expl = f"When light is high ({light_klx} klx) and temperature is warm ({temp_c} °C), ambient CO₂ ({co2_pct}%) caps the plateau rate."
                else:
                    continue
                all_lims = [
                    "Thermal denaturation of photosynthetic enzymes (e.g. RuBisCO)",
                    "Low temperature slowing enzyme kinetic activity",
                    "Light intensity limiting ATP and NADPH generation",
                    "Carbon dioxide (CO₂) concentration limiting the Calvin cycle",
                    "Excess oxygen gas poisoning chlorophyll molecules",
                    "Complete absence of plant cell mitochondria",
                    "Root pressure pushing water out of stomata",
                ]
                q = (f"A commercial greenhouse tomato trial records environmental conditions of Light = {light_klx} klx, "
                     f"$\\text{{CO}}_2 = {co2_pct}\\%$, and Temperature = {temp_c} °C. Identify the primary factor limiting the photosynthetic rate.")
                if g.add_q("hard", "Limiting Factors Analysis", q, lim, [x for x in all_lims if x != lim], expl,
                           diagram={"type": "chloroplast_photosynthesis", "title": "Greenhouse Limiting Factor Analysis"}):
                    hard_lim += 1

    # 3b. Greenhouse economic yield vs heating/CO2 cost optimisation (remaining hard)
    for base_yield in [200, 250, 300, 350, 400]:
        for boost_pct in [20, 25, 30, 40]:
            for price_kg in [18, 22, 25, 30]:
                for extra_cost in [600, 900, 1200, 1500]:
                    if g.done("hard"):
                        break
                    extra_kg = base_yield * (boost_pct / 100.0)
                    extra_rev = extra_kg * price_kg
                    net_gain = round(extra_rev - extra_cost, 2)
                    if net_gain <= 100:
                        continue
                    q = (f"A greenhouse yields {base_yield} kg of peppers under ambient conditions. Enriching $\\text{{CO}}_2$ to 0.1% boosts yield by {boost_pct}%. "
                         f"If peppers sell at R{price_kg}/kg and $\\text{{CO}}_2$ enrichment costs R{extra_cost:,}, calculate the **net additional profit** from enrichment.")
                    w = [f"R{v:,.2f}" for v in [
                        extra_rev, base_yield * price_kg, net_gain + extra_cost,
                        round(net_gain * 1.35, 2), round(net_gain * 0.65, 2),
                        round(net_gain + 450, 2), round(max(20, net_gain - 400), 2),
                    ] if abs(v - net_gain) > 20]
                    g.add_q("hard", "Greenhouse Systems & Economics", q, f"R{net_gain:,.2f}", w,
                            f"Extra yield = {boost_pct}%×{base_yield} = {extra_kg:.1f} kg → extra revenue = R{extra_rev:,.2f}. Net profit = R{extra_rev:,.2f} − R{extra_cost:,} = R{net_gain:,.2f}.")

    g.save()


if __name__ == "__main__":
    generate_photosynthesis()
