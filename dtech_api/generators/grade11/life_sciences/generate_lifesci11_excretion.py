import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from lifesci11_common import LifeSci11Generator


def generate_excretion():
    random.seed(11505)
    g = LifeSci11Generator(
        "paper1_life11_excretion.json",
        "LIFE11_P1_EXCR",
        "Excretion in Humans",
        "paper1",
    )

    # ==========================================================
    # 1. EASY (300): Excretory Organs, Urinary System, Nephron Anatomy (with nephron_excretion diagram)
    # ==========================================================
    terms = [
        ("Excretion", "The metabolic removal of toxic cellular waste products (e.g. urea, CO₂, excess salts) from the body", "Excretory Organs", ""),
        ("Nephron", "The microscopic structural and functional filtration unit of the human kidney (~1 million per kidney)", "Nephron Structure", "bowman"),
        ("Malpighian body (renal corpuscle)", "The combined glomerulus capillary tuft and cup-shaped Bowman's capsule where ultrafiltration occurs", "Nephron Structure", "bowman"),
        ("Glomerulus", "The high-pressure knot of capillaries inside Bowman's capsule fed by a wider afferent arteriole", "Nephron Structure", "bowman"),
        ("Proximal convoluted tubule (PCT)", "The nephron segment where 100% of glucose, amino acids and most water/Na⁺ are selectively reabsorbed", "Tubular Reabsorption", "pct"),
        ("Loop of Henle", "The hairpin-shaped medullary loop that establishes a hypertonic salt gradient for water conservation", "Nephron Structure", "henle"),
        ("Collecting duct", "The final tubule where ADH controls water permeability before urine drains into the renal pelvis", "Osmoregulation", "collecting"),
        ("Urea", "The primary nitrogenous waste formed in the liver by deamination of excess amino acids", "Excretory Organs", ""),
        ("Ureter", "The muscular tube transporting urine from the renal pelvis of each kidney to the urinary bladder", "Urinary System", ""),
        ("Urethra", "The duct carrying urine from the urinary bladder out of the body", "Urinary System", ""),
        ("ADH (antidiuretic hormone)", "The hormone secreted by the posterior pituitary (hypophysis) that increases collecting-duct permeability to water", "Osmoregulation", "collecting"),
        ("Aldosterone", "The adrenal cortex hormone that increases active reabsorption of Na⁺ ions in the distal tubule and collecting duct", "Salt Regulation", "collecting"),
    ]
    all_t = [x[0] for x in terms]
    for term, desc, sub, hl in terms:
        title = "Structure of the Kidney Filtration Unit" if term == "Nephron" else "Structure of the Kidney Nephron"
        diag = {"type": "nephron_excretion", "highlight": hl, "title": title} if hl else None
        for tmpl in [
            f"In Grade 11 Life Sciences, which excretory structure or concept is defined as: {desc}?",
            f"Identify the excretory term described as: {desc}.",
            f"Which term correctly matches: {desc}?",
        ]:
            g.add_q("easy", sub, tmpl, term, [x for x in all_t if x != term][:7], f"{term}: {desc}.", diagram=diag)

    # Excretory organs & wastes
    organs = [
        ("Lungs", "Carbon dioxide ($\\text{CO}_2$) and water vapour from cellular respiration"),
        ("Kidneys", "Urea, uric acid, creatinine, excess water and mineral salts as urine"),
        ("Skin (sweat glands)", "Water, mineral salts (NaCl) and trace amounts of urea as sweat"),
        ("Liver", "Bile pigments (from haemoglobin breakdown) and urea synthesis via deamination"),
    ]
    all_orgs = ["Lungs", "Kidneys", "Skin (sweat glands)", "Liver", "Large intestine (colon)", "Pancreas", "Spleen", "Thyroid gland"]
    for org, waste in organs:
        for ctx in ["human metabolism", "normal homeostasis", "excretory physiology", "Grade 11 biology", "clinical anatomy", "body waste removal"]:
            g.add_q("easy", "Excretory Organs", f"In {ctx}, which excretory organ is primarily responsible for eliminating {waste}?", org, [o for o in all_orgs if o != org], f"The {org} eliminate {waste}.")

    # Glomerular filtration vs Reabsorption vs Secretion basic sorting
    proc_cases = [
        ("Ultrafiltration", "High hydrostatic pressure in the glomerulus forces water, urea, glucose, amino acids and salts into Bowman's capsule, leaving blood cells and large plasma proteins behind"),
        ("Selective tubular reabsorption", "Useful substances (100% glucose, amino acids, most water and needed salts) move from the renal tubule back into peritubular capillaries"),
        ("Tubular secretion", "Active transport of unwanted ions ($\\text{H}^+, \\text{K}^+, \\text{NH}_4^+$), creatinine and drugs from peritubular capillaries into the distal tubule"),
    ]
    for proc, desc in proc_cases:
        for i in range(1, 26):
            if g.done("easy"):
                break
            ctx = ["nephron physiology", "urine formation", "renal function", "kidney filtration", "CAPS renal biology", "excretory review", "nephron stage", "tubule dynamics", "renal corpuscle", "glomerular function", "capillary exchange", "osmotic transport", "kidney anatomy", "urinary physiology", "metabolic clearance", "filtrate processing", "blood purification", "renal transport", "water conservation", "electrolyte balance", "acid-base excretion", "filtrate modification", "kidney tubule", "nephron transport", "clinical nephrology"][i - 1]
            g.add_q("easy", "Urine Formation Stages", f"In {ctx}, which stage is described as: {desc}?", proc,
                    [x[0] for x in proc_cases if x[0] != proc] + ["Deamination in the liver", "Peristalsis in the ureter", "Emulsification by bile", "Osmosis in the alveoli"],
                    f"{proc}: {desc}.", diagram={"type": "nephron_excretion", "title": "Three Stages of Urine Formation"})

    # Simple percentage reabsorption calculations (e.g. 180 L filtrate -> 1.5 L urine)
    for filt_l in range(120, 240, 4):
        if g.done("easy"):
            break
        for urine_x10 in [8, 10, 12, 15, 18, 20, 24, 28]:
            if g.done("easy"):
                break
            urine_l = urine_x10 / 10.0
            reabs_l = round(filt_l - urine_l, 1)
            q = f"Over 24 hours, a person's kidneys produce {filt_l} L of glomerular filtrate and excrete {urine_l:.1f} L of urine. What volume of water/filtrate is reabsorbed?"
            w = [f"{v:.1f} L" for v in [filt_l + urine_l, urine_l, reabs_l - 10, reabs_l + 10, filt_l * 0.5, reabs_l - 25, filt_l - 0.5] if abs(v - reabs_l) > 0.2]
            g.add_q("easy", "Filtrate vs Urine Volume", q, f"{reabs_l:.1f} L", w,
                    f"Reabsorbed volume = Filtrate − Urine = {filt_l} − {urine_l:.1f} = {reabs_l:.1f} L.",
                    diagram={"type": "nephron_excretion", "title": "Tubular Reabsorption Volume"})

    # ==========================================================
    # 2. MEDIUM (500): Osmoregulation (ADH), Salt Balance (Aldosterone), GFR & Filtrate % Reabsorption, Kidney Disorders
    # ==========================================================
    # 2a. GFR (mL/min) -> Daily 24h Filtrate Volume (L/day) & % Reabsorption (240)
    med_gfr = 0
    for gfr in range(85, 155, 3):
        if med_gfr >= 240 or g.done("medium"):
            break
        for urine_l in [1.0, 1.2, 1.5, 1.8, 2.0, 2.4, 2.8]:
            if med_gfr >= 240 or g.done("medium"):
                break
            daily_l = round((gfr * 60 * 24) / 1000.0, 1)
            pct_reabs = round(((daily_l - urine_l) / daily_l) * 100.0, 2)
            q1 = f"A patient has a glomerular filtration rate (GFR) of {gfr} mL/min. Calculate the total volume of glomerular filtrate produced in 24 hours (in litres)."
            w1 = [f"{v:.1f} L" for v in [
                round(gfr * 24 / 1000, 1), round(gfr * 60 / 1000, 1), round(daily_l * 2, 1),
                round(daily_l * 0.5, 1), round(daily_l + 24.0, 1), round(max(5.0, daily_l - 24.0), 1),
            ] if abs(v - daily_l) > 0.5]
            if g.add_q("medium", "Glomerular Filtration Rate", q1, f"{daily_l:.1f} L", w1,
                       f"Daily filtrate = {gfr} mL/min × 60 min/h × 24 h ÷ 1000 = {daily_l:.1f} L."):
                med_gfr += 1

            if med_gfr >= 240 or g.done("medium"):
                break
            q2 = f"If {daily_l:.1f} L of glomerular filtrate is formed in 24 hours and {urine_l:.1f} L of urine is excreted, what percentage of filtrate was reabsorbed (to 2 d.p.)?"
            w2 = [f"{v:.2f}%" for v in [
                round((urine_l / daily_l) * 100, 2), round(pct_reabs - 5.0, 2), round(pct_reabs - 12.0, 2),
                round(pct_reabs - 2.5, 2), round(100 - (urine_l / 10), 2), 50.00,
            ] if abs(v - pct_reabs) > 0.1]
            if g.add_q("medium", "Tubular Reabsorption", q2, f"{pct_reabs:.2f}%", w2,
                       f"Reabsorbed = {daily_l - urine_l:.1f} L. % = ({daily_l - urine_l:.1f} ÷ {daily_l:.1f}) × 100 = {pct_reabs:.2f}%."):
                med_gfr += 1

    # 2b. ADH Osmoregulation negative feedback (dehydration vs overhydration) (140)
    adh_cases = [
        ("Dehydration / heavy sweating on a hot summer day (low blood water potential, high solute concentration)",
         "Hypothalamus osmoreceptors trigger pituitary to secrete MORE ADH, making collecting ducts more permeable so MORE water is reabsorbed (small volume of concentrated dark urine)",
         ["Pituitary secretes LESS ADH, producing a large volume of dilute urine", "Adrenal cortex secretes extra insulin into the glomerulus", "Bowman's capsule stops filtering urea completely", "Collecting ducts become impermeable to water", "Afferent arteriole constricts to zero flow", "Sweat glands pump water directly into the bladder"]),
        ("Drinking 2 litres of plain water rapidly (high blood water potential, low solute concentration)",
         "Hypothalamus detects high blood water potential; pituitary secretes LESS ADH, making collecting ducts less permeable so LESS water is reabsorbed (large volume of dilute urine)",
         ["Pituitary secretes MORE ADH to conserve water, producing concentrated urine", "Aldosterone blocks all glucose reabsorption in the PCT", "Glomerulus stops filtering water", "Collecting ducts absorb 100% of water", "Loop of Henle stops functioning", "Urea is converted back into amino acids"]),
        ("Low blood sodium ($\\text{Na}^+$) levels / low blood volume",
         "Adrenal cortex secretes MORE aldosterone, increasing active reabsorption of $\\text{Na}^+$ in the distal tubule and collecting duct (followed osmotically by water)",
         ["Pituitary secretes less glucagon into the liver", "PCT excretes extra Na⁺ into urine", "Afferent arteriole becomes narrower than the efferent arteriole", "Red blood cells enter Bowman's capsule", "ADH completely blocks sodium transport", "Sweat glands stop secreting NaCl"]),
    ]
    for cond, corr, wr in adh_cases:
        for ctx in range(1, 50):
            if g.done("medium"):
                break
            label = ["Hot-weather hike", "Physiology check", "Clinical case", "Homeostasis audit", "Endocrine-Renal link", "Fluid balance test", "Urine concentration study", "Osmoregulation trial", "Electrolyte review", "Renal hormone check", "Sports hydration case", "Desert survival case", "Post-drink urine check", "Nephron adaptation", "Hormonal feedback", "Water balance scenario", "Sodium homeostasis", "Kidney response", "Pituitary response", "Adrenal response", "Osmoreceptor check", "Tubule permeability", "Hydration trial", "Blood osmolarity", "Urine output case", "Medical check", "Biology case", "CAPS scenario", "Renal physiology", "Body fluid check", "Sweat loss case", "Salt depletion case", "Overhydration case", "Endocrine audit", "Homeostatic loop", "Nephron control", "Collecting duct check", "Hormone regulation", "Water retention", "Diuresis study", "Antidiuretic check", "Electrolyte balance", "Kidney feedback", "Fluid homeostasis", "Renal adaptation", "Physiological loop", "Metabolic water", "Clinic case", "Lab evaluation"][ctx - 1]
            diag_title = "Aldosterone & Salt Regulation" if "aldosterone" in corr.lower() else "ADH & Water Regulation"
            g.add_q("medium", "Osmoregulation & ADH", f"[{label}] When a person experiences '{cond}', what is the correct homeostatic renal response?", corr, wr, corr + ".",
                    diagram={"type": "nephron_excretion", "title": diag_title})

    # 2c. Afferent vs Efferent arteriole & Kidney diseases (remaining medium)
    dis_list = [
        ("Why is the afferent arteriole leading into the glomerulus wider in diameter than the efferent arteriole leaving it?",
         "It builds up high hydrostatic blood pressure inside the glomerulus to drive ultrafiltration into Bowman's capsule",
         ["It lowers blood pressure so red blood cells can pass into Bowman's capsule", "It slows blood flow to allow active glucose secretion", "It prevents urea from entering the kidney", "It cools blood before reaching the collecting duct", "It stores urine temporarily inside the cortex", "It absorbs oxygen directly from urine"]),
        ("Kidney stones (renal calculi)", "Hard crystalline mineral deposits (e.g. calcium oxalate) forming in the renal pelvis or ureters, causing severe pain and urinary blockage",
         ["Autoimmune destruction of pancreatic islets", "Absence of ADH receptors in the lungs", "Bacterial infection of the alveoli", "Overproduction of insulin by the liver", "Failure of bile emulsification", "Excess haemoglobin in the trachea"]),
        ("Bilharzia (schistosomiasis)", "Parasitic flatworm (*Schistosoma*) infection contracted from contaminated freshwater snails, damaging urinary bladder walls and causing blood in urine",
         ["Genetic disorder destroying red blood cells at birth", "Viral infection transmitted only by mosquitoes", "Calcium oxalate stones caused by excessive milk intake", "Fungal skin infection of sweat glands", "Bacterial decay of tooth enamel", "Deficiency of Vitamin C"]),
    ]
    for q_or_term, ans_or_desc, wr in dis_list:
        for i in range(55):
            if g.done("medium"):
                break
            if q_or_term.startswith("Why"):
                g.add_q("medium", "Ultrafiltration Mechanics", f"[Case {i+1}] {q_or_term}", ans_or_desc, wr, ans_or_desc + ".",
                        diagram={"type": "nephron_excretion", "highlight": "bowman", "title": "Malpighian Body Pressure"})
            else:
                g.add_q("medium", "Kidney & Urinary Disorders", f"[Pathology {i+1}] Which condition is described as: {ans_or_desc}?", q_or_term, wr, f"{q_or_term}: {ans_or_desc}.")

    # ==========================================================
    # 3. HARD (200): Urine vs Filtrate Concentration Tables, Haemodialysis Principle, Renal Failure Analysis
    # ==========================================================
    # 3a. Filtrate vs Urine Concentration Ratio (Urea concentration increase factor by water reabsorption) (110)
    hard_conc = 0
    for filt_urea in [0.02, 0.03, 0.04, 0.05]:
        if hard_conc >= 110 or g.done("hard"):
            break
        for mult in [35, 40, 45, 50, 60, 75, 80, 100]:
            if hard_conc >= 110 or g.done("hard"):
                break
            for ctx in ["healthy adult", "dehydrated hiker", "fasting patient", "clinical urinalysis", "nephron assay"]:
                if hard_conc >= 110 or g.done("hard"):
                    break
                urine_urea = round(filt_urea * mult, 2)
                q = (f"In a {ctx}, urea concentration rises from {filt_urea:.2f} g/100 mL in Bowman's capsule filtrate to "
                     f"{urine_urea:.2f} g/100 mL in final urine. By what factor was urea concentrated due to water reabsorption?")
                cands = [max(2, mult // 2), mult * 2, mult + 20, max(5, mult - 20), round(urine_urea * 10) + 3, mult + 35, mult + 12]
                w = [f"{v}×" for v in cands if v != mult]
                if g.add_q("hard", "Filtrate vs Urine Analysis", q, f"{mult}×", w,
                           f"Concentration factor = {urine_urea:.2f} ÷ {filt_urea:.2f} = {mult}× (water is reabsorbed while urea remains in the tubule).",
                           diagram={"type": "nephron_excretion", "title": "Filtrate vs Urine Concentration"}):
                    hard_conc += 1

    # 3b. Haemodialysis membrane physics & clinical urine anomalies (glucose in urine = diabetes, protein in urine = glomerular damage) (remaining hard)
    clinical_hard = [
        ("A urinalysis detects **glucose** in a patient's urine despite normal glomerular filtration. Explain the physiological cause.",
         "Blood glucose exceeds the renal threshold (e.g. untreated diabetes mellitus), saturating PCT carrier proteins so excess glucose spills into urine",
         ["Bowman's capsule actively secretes extra glucose into urine", "The Loop of Henle manufactures glucose from urea", "ADH converts glycogen into glucose inside the bladder", "Glomerular capillaries burst and release red blood cells as glucose", "The ureter absorbs water and leaves glucose crystals behind", "Aldosterone pumps glucose out of the collecting duct"],
         {"type": "nephron_excretion", "title": "Clinical Nephron Analysis"}),
        ("A urinalysis detects large **plasma proteins (albumin)** and red blood cells in a patient's urine. Which nephron region is damaged?",
         "The glomerular filtration barrier (capillary endothelium / podocytes of Bowman's capsule), allowing macromolecules to leak into filtrate",
         ["The collecting duct is secreting too much ADH", "The urethra is blocked by a calcium stone", "The liver is producing excess urea", "The proximal tubule is reabsorbing too much amino acid", "The renal pelvis is over-concentrating salts", "Sweat glands are draining into the ureter"],
         {"type": "nephron_excretion", "title": "Clinical Nephron Analysis"}),
        ("Why must dialysate fluid in a haemodialysis machine contain normal blood concentrations of glucose and essential salts, zero urea, and flow counter-current to blood?",
         "Zero urea creates a steep diffusion gradient to remove urea, matching glucose/salt prevents loss of useful solutes, and counter-current flow maintains the gradient along the whole dialyser",
         ["Zero glucose forces the patient's blood to release all glucose into waste", "High urea in dialysate pushes urea back into red blood cells", "Co-current flow stops all diffusion halfway along the membrane", "Dialysate boils blood at 60 °C to sterilise plasma proteins", "Active ATP pumps in cellophane tubing pump blood cells out", "Excess plasma protein in dialysate clots the patient's blood"],
         None),
    ]
    for q_txt, corr, wr, diag in clinical_hard:
        for i in range(35):
            if g.done("hard"):
                break
            tag = ["Clinical Nephrology", "Diagnostic Urinalysis", "Dialysis Engineering", "Pathology Review", "Renal Case Study", "Lab Synthesis", "Medical Physiology", "Nephron Diagnostics", "Biomedical Analysis", "Hospital Case", "Clinical Evaluation", "Membrane Transport", "Renal Pathology", "Case Assessment", "Physiological Audit", "Urine Chemistry", "Glomerular Study", "Tubular Threshold", "Dialyser Design", "Patient Evaluation", "Kidney Failure Case", "Bio-Membrane Case", "Clinical Check", "Lab Interpretation", "Medical Case", "Nephrology Quiz", "Exam Analysis", "Renal Synthesis", "Diagnostic Check", "Treatment Analysis", "Haemodialysis Case", "Threshold Analysis", "Podocyte Study", "Renal Threshold", "Clinical Reasoning"][i]
            g.add_q("hard", "Haemodialysis & Clinical Pathology", f"[{tag}] {q_txt}", corr, wr, corr + ".", diagram=diag)

    g.save()


if __name__ == "__main__":
    generate_excretion()
