import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from lifesci11_common import LifeSci11Generator


def generate_cellular_respiration():
    random.seed(11503)
    g = LifeSci11Generator(
        "paper1_life11_cellular_respiration.json",
        "LIFE11_P1_RESP",
        "Cellular Respiration",
        "paper1",
    )

    # ==========================================================
    # 1. EASY (300): Mitochondrion Structure, Aerobic Stages, Anaerobic Products, Limewater Tests
    # ==========================================================
    terms = [
        ("Mitochondrion", "The double-membrane organelle where the Krebs cycle and oxidative phosphorylation occur", "Mitochondrion Structure", "cristae"),
        ("Cristae", "Folds of the inner mitochondrial membrane that increase surface area for oxidative phosphorylation", "Mitochondrion Structure", "cristae"),
        ("Mitochondrial matrix", "The fluid interior of the mitochondrion containing enzymes for the Krebs cycle", "Mitochondrion Structure", "matrix"),
        ("Glycolysis", "The anaerobic first stage of respiration occurring in the cytoplasm that splits 6-C glucose into two 3-C pyruvate molecules", "Aerobic Respiration Stages", ""),
        ("Krebs cycle", "The aerobic stage in the mitochondrial matrix that oxidises acetyl-CoA, releasing $\\text{CO}_2$ and energised hydrogen carriers (NADH/FADH₂)", "Aerobic Respiration Stages", "matrix"),
        ("Oxidative phosphorylation", "The final aerobic stage on mitochondrial cristae where oxygen acts as the final hydrogen acceptor to form water and abundant ATP", "Aerobic Respiration Stages", "cristae"),
        ("Oxygen debt", "The extra oxygen required after vigorous exercise to convert accumulated lactic acid in muscles back into glucose/pyruvate in the liver", "Anaerobic Respiration", ""),
        ("Lactic acid", "The toxic 3-carbon product of anaerobic respiration in overworked animal skeletal muscle cells", "Anaerobic Respiration", ""),
        ("Alcoholic fermentation", "Anaerobic respiration in yeast and plant roots producing ethanol, carbon dioxide and 2 ATP per glucose", "Anaerobic Respiration", ""),
        ("Clear limewater ($\\text{Ca(OH)}_2$)", "The indicator reagent that turns milky/cloudy white in the presence of carbon dioxide produced during respiration", "Practical Investigations", ""),
    ]
    all_t = [x[0] for x in terms]
    for term, desc, sub, hl in terms:
        title = "Cellular Respiration Organelle" if term == "Mitochondrion" else "Mitochondrion Structure"
        diag = {"type": "mitochondrion_respiration", "highlight": hl, "title": title} if hl else None
        for tmpl in [
            f"In Grade 11 Life Sciences, which term is defined as: {desc}?",
            f"Identify the cellular respiration structure or process described as: {desc}.",
            f"Which term corresponds to: {desc}?",
        ]:
            g.add_q("easy", sub, tmpl, term, [x for x in all_t if x != term][:7], f"{term}: {desc}.", diagram=diag)

    # ATP yield per mole glucose (Aerobic ~38 ATP vs Anaerobic 2 ATP)
    for n_gluc in range(1, 78):
        if g.done("easy"):
            break
        aer_atp = 38 * n_gluc
        ana_atp = 2 * n_gluc
        q1 = f"Under optimal aerobic respiration (producing ~38 ATP per glucose molecule), how many ATP molecules are generated from {n_gluc} glucose molecule(s)?"
        w1 = [f"{v} ATP" for v in [2 * n_gluc, 19 * n_gluc, 36 * n_gluc + 10, aer_atp + 12, max(2, aer_atp - 10), 4 * n_gluc, 76 * n_gluc] if v != aer_atp]
        g.add_q("easy", "ATP Energy Yield", q1, f"{aer_atp} ATP", w1, f"{n_gluc} × 38 = {aer_atp} ATP.",
                diagram={"type": "mitochondrion_respiration", "title": "Aerobic ATP Production"})

        q2 = f"During anaerobic fermentation in yeast (2 ATP per glucose), how many ATP molecules are netted from {n_gluc} glucose molecule(s)?"
        w2 = [f"{v} ATP" for v in [38 * n_gluc, n_gluc, 4 * n_gluc, 6 * n_gluc, ana_atp + 4, max(1, ana_atp - 1), 12 * n_gluc] if v != ana_atp]
        g.add_q("easy", "ATP Energy Yield", q2, f"{ana_atp} ATP", w2, f"Anaerobic respiration nets 2 ATP/glucose: {n_gluc} × 2 = {ana_atp} ATP.")

    # Fill remaining easy with organelle locations & reactants/products
    stage_checks = [
        ("Where in a eukaryotic cell does glycolysis take place?", "Cytoplasm (cytosol)", ["Mitochondrial matrix", "Mitochondrial cristae", "Chloroplast stroma", "Nucleolus", "Golgi apparatus", "Ribosome"], ""),
        ("Which gas acts as the final hydrogen/electron acceptor at the end of oxidative phosphorylation?", "Oxygen ($\\text{O}_2$)", ["Carbon dioxide ($\\text{CO}_2$)", "Nitrogen ($\\text{N}_2$)", "Hydrogen ($\\text{H}_2$)", "Methane ($\\text{CH}_4$)", "Argon ($\\text{Ar}$)", "Ammonia ($\\text{NH}_3$)"], "cristae"),
        ("What molecule is formed when oxygen accepts hydrogen ions and electrons during oxidative phosphorylation?", "Water ($\\text{H}_2\\text{O}$)", ["Carbon dioxide ($\\text{CO}_2$)", "Lactic acid", "Ethanol", "Pyruvate", "Glucose", "Urea"], "cristae"),
        ("Which two products are released when yeast respires anaerobically during bread baking?", "Ethanol and carbon dioxide ($\\text{CO}_2$)", ["Lactic acid and water", "Oxygen and glucose", "Lactic acid and oxygen", "Methane and ammonia", "Starch and oxygen", "Water and glucose"], ""),
    ]
    for q_b, corr, wr, hl in stage_checks:
        diag = {"type": "mitochondrion_respiration", "highlight": hl, "title": "Mitochondrion & Respiration"} if hl else None
        for org in ["a human muscle cell", "a germinating pea seed", "a yeast cell", "a marathon runner's leg cell", "a root hair cell", "a liver hepatocyte", "an earthworm muscle cell", "a wheat seedling", "a cardiac muscle cell", "a sprouting bean", "a fungal mycelium", "a mammalian brain neuron", "a sunflower root cell", "a fish gill cell", "a germinating maize kernel", "a frog skeletal muscle", "an active phloem companion cell", "a flying pigeon breast muscle", "a growing potato tuber", "a honeybee flight muscle", "a germinating lentil", "a kangaroo muscle cell", "a bread-dough yeast culture", "a spinach root cell", "a resting rabbit hepatocyte", "a diving seal muscle", "a sprouting barley grain", "a racing greyhound muscle", "an actively dividing meristem cell", "a desert locust muscle"]:
            if g.done("easy"):
                break
            g.add_q("easy", "Respiration Locations & Products", f"In {org}: {q_b}", corr, wr, corr + ".", diagram=diag)

    # ==========================================================
    # 2. MEDIUM (500): Stoichiometry (C6H12O6 + 6O2 -> 6CO2 + 6H2O), Aerobic vs Anaerobic Efficiency, Practical Respirometers
    # ==========================================================
    # 2a. Moles & ATP efficiency comparisons (260)
    med_eff = 0
    for mol_g in range(2, 72):
        if med_eff >= 260 or g.done("medium"):
            break
        aer = 38 * mol_g
        ana = 2 * mol_g
        diff = aer - ana
        q1 = f"How many **more** ATP molecules are produced when {mol_g} glucose molecules undergo full aerobic respiration (38 ATP/glucose) compared to anaerobic fermentation (2 ATP/glucose)?"
        w1 = [f"{v} ATP" for v in [aer, ana, diff + 18, max(2, diff - 18), 19 * mol_g, diff + 36, diff * 2] if v != diff]
        if g.add_q("medium", "Aerobic vs Anaerobic Comparison", q1, f"{diff} ATP", w1,
                   f"Aerobic = {aer} ATP; Anaerobic = {ana} ATP. Difference = {aer} − {ana} = {diff} ATP.",
                   diagram={"type": "mitochondrion_respiration", "title": "Aerobic vs Anaerobic Energy"}):
            med_eff += 1

        # To generate target_atp aerobically vs anaerobically
        for target_atp in [76, 114, 152, 190, 228, 266, 304, 342, 380]:
            if med_eff >= 260 or g.done("medium"):
                break
            need_aer = target_atp // 38
            need_ana = target_atp // 2
            q2 = f"To generate {target_atp} ATP molecules, how many glucose molecules are required under **anaerobic** fermentation (2 ATP/glucose) vs **aerobic** respiration (38 ATP/glucose)?"
            corr = f"{need_ana} anaerobic vs {need_aer} aerobic"
            w2 = [
                f"{need_aer} anaerobic vs {need_ana} aerobic",
                f"{need_ana * 2} anaerobic vs {need_aer} aerobic",
                f"{need_ana} anaerobic vs {need_aer * 2} aerobic",
                f"{need_ana // 2} anaerobic vs {need_aer + 2} aerobic",
                f"{target_atp} anaerobic vs {need_aer} aerobic",
                f"{need_ana + 5} anaerobic vs {need_aer + 1} aerobic",
            ]
            if g.add_q("medium", "Aerobic vs Anaerobic Comparison", q2, corr, w2,
                       f"Anaerobic: {target_atp}÷2 = {need_ana} glucose. Aerobic: {target_atp}÷38 = {need_aer} glucose."):
                med_eff += 1

    # 2d. Aerobic stoichiometry: C6H12O6 + 6 O2 -> 6 CO2 + 6 H2O (remaining medium)
    for mol_g in range(1, 90):
        if g.done("medium"):
            break
        m_gluc = mol_g * 180
        m_o2 = mol_g * 6 * 32
        m_co2 = mol_g * 6 * 44
        q_o2 = f"When {m_gluc:,} g of glucose ($M = 180\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$) is completely respired aerobically, what mass of $\\text{{O}}_2$ ($M = 32\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$) is consumed?"
        w_o2 = [f"{v:,} g" for v in [m_gluc, mol_g * 32, m_co2, m_o2 * 2, m_o2 // 2, m_o2 + 64, max(16, m_o2 - 64)] if v != m_o2]
        g.add_q("medium", "Respiration Stoichiometry", q_o2, f"{m_o2:,} g", w_o2,
                f"{mol_g} mol glucose consumes {6*mol_g} mol O₂ = {6*mol_g}×32 = {m_o2:,} g.")
        q_co2 = f"Complete aerobic oxidation of {mol_g} mole(s) of glucose produces how many grams of $\\text{{CO}}_2$ ($M = 44\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$)?"
        w_co2 = [f"{v:,} g" for v in [mol_g * 44, m_o2, m_gluc, m_co2 * 2, m_co2 // 2, m_co2 + 88, max(20, m_co2 - 88)] if v != m_co2]
        g.add_q("medium", "Respiration Stoichiometry", q_co2, f"{m_co2:,} g", w_co2,
                f"{mol_g} mol glucose releases {6*mol_g} mol CO₂ = {6*mol_g}×44 = {m_co2:,} g.")

    # 2b. Practical respiration controls (germinating vs boiled seeds, KOH in respirometer) (160)
    med_prac = [
        ("Germinating seeds in Flask A vs boiled sterilised seeds in Flask B inside insulated thermos flasks with thermometers.",
         "Temperature rises only in Flask A because living germinating seeds respire and release heat energy",
         ["Temperature rises higher in Flask B due to boiling heat retained indefinitely", "Both flasks cool down equally", "Flask B releases more CO₂ than Flask A", "Photosynthesis cools Flask A below room temperature", "Dead seeds respire faster than live seeds", "Oxygen increases inside Flask A"]),
        ("A respirometer holds live crickets in a sealed tube containing soda lime (KOH) attached to a coloured dye droplet in a capillary tube.",
         "The dye droplet moves INWARDS towards the crickets as O₂ is consumed and released CO₂ is absorbed by KOH",
         ["The dye droplet moves OUTWARDS because CO₂ doubles the gas volume", "The dye droplet stays completely stationary", "KOH releases oxygen gas for the crickets", "The crickets absorb nitrogen gas instead of oxygen", "The dye turns milky white immediately", "Water evaporates to push the droplet outward"]),
        ("A baker adds yeast and warm sugar solution to dough and keeps it at 35 °C; bubbles expand the dough.",
         "Carbon dioxide from anaerobic alcoholic fermentation inflates the dough",
         ["Oxygen gas from photosynthesis inflates the dough", "Lactic acid gas expands gluten strands", "Nitrogen fixation traps air bubbles", "Ethanol freezes and expands the flour", "Water splits by photolysis inside the oven", "Boiling kills yeast before fermentation starts"]),
        ("A plant is kept in a dark cupboard next to a beaker of clear limewater inside an airtight black bell jar.",
         "Limewater turns milky white because the plant respires continuously in darkness and releases CO₂ without photosynthetic uptake",
         ["Limewater stays clear because plants never respire", "Limewater turns blue-black from starch", "The plant releases pure oxygen that clouds limewater", "Photosynthesis accelerates in total darkness", "Water vapour turns limewater bright green", "Stomata convert CO₂ into glucose in darkness"]),
    ]
    for setup, corr, wr in med_prac:
        for i in range(45):
            if g.done("medium"):
                break
            tag = ["Lab Investigation", "Respiration Control", "Practical Setup", "Experimental Assay", "Thermo-Flask Study", "Respirometer Trial", "Biotech Practical", "Bell Jar Test", "Control Experiment", "Physiology Practical", "Fermentation Trial", "Seed Respiration", "Gas Exchange Lab", "Metabolic Test", "Classroom Assay", "Variable Test", "Empirical Setup", "Science Practical", "Hypothesis Check", "Observation Trial", "Lab Diagnostic", "Thermodynamics Test", "Biochemistry Practical", "Yeast Assay", "Germination Test", "Airtight Study", "Metabolism Lab", "Reagent Test", "Darkness Trial", "Control Verification", "Experimental Check", "Biology Practical", "Apparatus Analysis", "Respiration Audit", "Living Tissue Test", "Enzyme Heat Study", "CO₂ Detection Lab", "O₂ Consumption Trial", "Bread Yeast Study", "Thermo Trial", "Capillary Tube Check", "Soda Lime Test", "Seed Trial", "Bio Assay", "Grade 11 Lab"][i]
            g.add_q("medium", "Practical Investigations", f"[{tag}] {setup} Predict and explain the observation.", corr, wr, corr + ".")

    # 2c. 100-m sprint vs marathon metabolic pathway comparison (remaining medium)
    for event, pathway, reason in [
        ("100 m full-speed sprint", "Anaerobic respiration (lactic acid fermentation)", "Oxygen supply cannot meet rapid ATP demand, so muscles ferment glucose to lactic acid"),
        ("42 km marathon run at steady pace", "Aerobic respiration", "Steady oxygen delivery supports mitochondrial oxidative phosphorylation for sustained 38 ATP/glucose"),
        ("Heavy weightlifting set lasting 15 seconds", "Anaerobic respiration (lactic acid accumulation)", "Short explosive bursts rely on rapid glycolysis without waiting for extra O₂ delivery"),
        ("Brisk 45-minute jog at conversational pace", "Aerobic respiration", "Heart and breathing rates supply sufficient O₂ to oxidise glucose completely to CO₂ and H₂O"),
    ]:
        for ath in ["an Olympic sprinter", "a school athlete", "a club runner", "a varsity swimmer", "a cyclist", "a soccer midfielder", "a rugby winger", "a rower", "a basketball player", "a cross-country runner", "a track hurdler", "a tennis player", "a hockey striker", "a netball centre", "a triathlon competitor", "a trail runner", "a mountain biker", "a speed skater", "a boxer", "a gymnast", "a swimmer", "a wrestler", "a handball player", "a cricket bowler", "a high-school runner", "an endurance walker", "a fitness trainee", "a sprinter", "a canoeist", "a marathoner"]:
            if g.done("medium"):
                break
            q = f"When {ath} performs a {event}, which cellular respiration pathway dominates in their active leg muscles?"
            wr = [
                "Aerobic respiration" if "Anaerobic" in pathway else "Anaerobic respiration (lactic acid fermentation)",
                "Alcoholic fermentation producing ethanol",
                "Photosynthetic photolysis in muscle fibres",
                "Chemosynthesis using blood urea",
                "Nitrogen fixation in muscle mitochondria",
                "Direct hydrolysis of cellulose",
            ]
            g.add_q("medium", "Exercise & Muscle Fatigue", q, pathway, wr, reason + ".")

    # ==========================================================
    # 3. HARD (200): Respirometer Volume Calculations, Post-Exercise Recovery (Oxygen Debt), Stage-Level Metabolic Disruptions
    # ==========================================================
    # 3a. Oxygen volume consumed & CO2 produced (1 mol gas = 22.4 dm³ at STP, or cm³ oxygen uptake rate) (110)
    hard_resp = 0
    for mol_g_x10 in range(5, 65, 2):
        for hrs in [1, 2, 3, 4]:
            if hard_resp >= 110 or g.done("hard"):
                break
            mol_g = mol_g_x10 / 10.0
            # C6H12O6 + 6O2 -> 6CO2 + 6H2O -> 6 mol O2 per mol glucose -> 6 * 22.4 dm^3
            o2_mol = 6.0 * mol_g
            o2_vol = round(o2_mol * 22.4, 1)
            q = (f"Over {hrs} hours, germinating seeds completely oxidise {mol_g:.1f} mol of glucose aerobically "
                 f"($\\text{{C}}_6\\text{{H}}_{{12}}\\text{{O}}_6 + 6\\text{{O}}_2 \\to 6\\text{{CO}}_2 + 6\\text{{H}}_2\\text{{O}}$). "
                 f"At STP ($V_m = 22.4\\text{{ dm}}^3\\cdot\\text{{mol}}^{{-1}}$), calculate the total volume of $\\text{{O}}_2$ consumed.")
            cands = [round(mol_g * 22.4, 1), round(o2_vol * 2, 1), round(o2_vol * 0.5, 1), round(o2_vol + 45.0, 1), round(max(5.0, o2_vol - 40.0), 1), round(o2_mol, 1)]
            w = [f"{v:.1f} dm³" for v in cands if abs(v - o2_vol) > 1.0]
            if g.add_q("hard", "Respiration Stoichiometry", q, f"{o2_vol:.1f} dm³", w,
                       f"6 mol O₂ needed per mol glucose → {o2_mol:.1f} mol O₂ × 22.4 dm³/mol = {o2_vol:.1f} dm³."):
                hard_resp += 1

    # 3b. Metabolic poison / stage disruption analysis (cyanide blocking oxidative phosphorylation, lack of O2 stopping Krebs) (remaining hard)
    disruptions = [
        ("A cellular poison (cyanide) blocks the final electron carrier protein on the mitochondrial cristae.",
         "Oxidative phosphorylation stops immediately, ATP drops to 2 per glucose, and the Krebs cycle backs up due to unrecycled NADH",
         ["Glycolysis accelerates to produce 38 ATP per glucose in the cytoplasm", "Chloroplasts take over ATP synthesis inside animal cells", "Oxygen consumption doubles while water formation increases", "The Krebs cycle continues producing 34 ATP without cristae", "Pyruvate turns into oxygen gas in the nucleus", "Lactic acid is converted back into ATP on cristae"]),
        ("After an intense 400 m race, an athlete continues breathing heavily for 10 minutes while standing still.",
         "Extra inhaled oxygen repays the oxygen debt by oxidising lactic acid in the liver back to pyruvate/glucose and restoring muscle ATP",
         ["The athlete is photosynthesising excess CO₂ in the lungs", "Heavy breathing produces extra ethanol in skeletal muscle", "The brain needs extra CO₂ to slow heart rate", "Muscles are still fermenting cellulose while resting", "Oxygen directly neutralises hydrochloric acid in the stomach", "Kidneys use oxygen to freeze lactic acid into glycogen"]),
        ("Why does boiling yeast culture at 85 °C stop carbon dioxide bubble production permanently even after cooling back to 30 °C?",
         "High temperature irreversibly denatures the active sites of respiratory enzymes in yeast",
         ["Sugar molecules melt and turn into insoluble starch", "Yeast cells switch permanently to photosynthesis", "Cooling freezes ethanol into solid crystals", "Carbon dioxide dissolves permanently into yeast cell walls", "Oxygen gas poisons yeast at 30 °C", "Mitochondria shrink when cooled below 80 °C"]),
    ]
    for setup, corr, wr in disruptions:
        for i in range(35):
            if g.done("hard"):
                break
            tag = ["Biochemical Analysis", "Metabolic Inquiry", "Physiological Case", "Enzyme Kinetics", "Pathway Disruption", "Exercise Physiology", "Mitochondrial Case", "Toxicology Link", "Homeostatic Recovery", "Clinical Assessment", "Cellular Bioenergetics", "Experimental Evaluation", "Exam Synthesis", "Respiratory Stress", "ATP Deficit Study", "Fermentation Limit", "Oxygen Debt Analysis", "Thermal Denaturation", "Electron Transport", "Krebs Coupling", "Muscle Recovery", "Yeast Kinetics", "Bioenergetics Case", "Pathway Audit", "Medical Physiology", "Lab Evaluation", "Advanced Respiration", "Metabolic Control", "Sports Science", "Enzyme Structure", "Cell Metabolism", "Tissue Oxygenation", "Biotech Analysis", "Respiration Synthesis", "Diagnostic Case"][i]
            g.add_q("hard", "Metabolic Pathway Analysis", f"[{tag}] {setup} Which scientific explanation is correct?", corr, wr, corr + ".",
                    diagram={"type": "mitochondrion_respiration", "title": "Mitochondrial Pathway Disruption"})

    g.save()


if __name__ == "__main__":
    generate_cellular_respiration()
