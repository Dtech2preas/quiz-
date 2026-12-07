import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from lifesci11_common import LifeSci11Generator


def generate_animal_nutrition():
    random.seed(11502)
    g = LifeSci11Generator(
        "paper1_life11_animal_nutrition.json",
        "LIFE11_P1_NUTR",
        "Animal Nutrition",
        "paper1",
    )

    # ==========================================================
    # 1. EASY (300): Digestive Anatomy, Enzymes & Substrates, Dentition, Villus Structure
    # ==========================================================
    enzymes = [
        ("Salivary amylase (ptyalin)", "Mouth (salivary glands)", "7.0 (slightly alkaline)", "Starch (amylose)", "Maltose"),
        ("Pepsin", "Stomach (gastric pits)", "2.0 (strongly acidic via HCl)", "Proteins", "Polypeptides / peptones"),
        ("Pancreatic amylase", "Small intestine (from pancreas)", "8.0 (alkaline)", "Starch", "Maltose"),
        ("Trypsin", "Small intestine (from pancreas)", "8.0 (alkaline)", "Proteins / polypeptides", "Peptides / amino acids"),
        ("Lipase", "Small intestine (from pancreas)", "8.0 (alkaline)", "Emulsified lipids (fats)", "Fatty acids and glycerol"),
        ("Maltase", "Small intestine (intestinal wall)", "8.0 (alkaline)", "Maltose", "Glucose"),
        ("Peptidases", "Small intestine (intestinal wall)", "8.0 (alkaline)", "Dipeptides / peptides", "Amino acids"),
    ]
    all_enz = [e[0] for e in enzymes]
    all_prod = [e[4] for e in enzymes] + ["Glycogen", "Urea", "Cholesterol"]
    for enz, site, ph, sub, prod in enzymes:
        for stem, ans, wr in [
            (f"Which digestive enzyme breaks down {sub} into {prod} at {site}?", enz, [x for x in all_enz if x != enz]),
            (f"What are the final end-products produced when {enz} digests {sub}?", prod, [x for x in all_prod if x != prod][:7]),
            (f"What is the optimal pH environment for {enz} activity in the {site}?", ph,
             [x for x in ["2.0 (strongly acidic via HCl)", "7.0 (slightly alkaline)", "8.0 (alkaline)", "12.0 (caustic)", "4.0 (moderately acidic)", "1.0 (extreme acid)", "10.5 (strong base)"] if x != ph]),
        ]:
            g.add_q("easy", "Chemical Digestion & Enzymes", stem, ans, wr, f"{enz} acts in {site} at pH {ph} to convert {sub} into {prod}.")

    # Villus & alimentary canal concepts (with villus_nutrition diagram!)
    anat_terms = [
        ("Lacteal (central lymph vessel)", "The blind-ending lymphatic vessel inside each villus that absorbs fatty acids and glycerol", "lacteal"),
        ("Blood capillaries of the villus", "The dense capillary network in each villus that absorbs glucose, amino acids, water-soluble vitamins and mineral salts", "capillary"),
        ("Columnar epithelium with microvilli", "The single-cell-thick outer layer of a villus whose brush-border folds dramatically increase absorptive surface area", "epithelium"),
        ("Peristalsis", "Rhythmic wave-like involuntary contractions of circular and longitudinal smooth muscle propelling food along the gut", ""),
        ("Emulsification by bile", "Physical breaking of large fat globules into tiny droplets by bile salts (without enzymes) to increase surface area for lipase", ""),
        ("Deamination", "Liver process removing the amino (–NH₂) group from excess amino acids to form ammonia and then urea", ""),
        ("Hepatic portal vein", "The blood vessel carrying absorbed glucose and amino acids directly from the small intestine villi to the liver", ""),
        ("Epiglottis", "The leaf-shaped cartilage flap that closes over the glottis (trachea opening) during swallowing to prevent choking", ""),
        ("Chyme", "The semi-liquid acidic pulp of partially digested food leaving the stomach through the pyloric sphincter", ""),
    ]
    all_at = [x[0] for x in anat_terms]
    for term, desc, hl in anat_terms:
        diag = {"type": "villus_nutrition", "highlight": hl, "title": "Intestinal Villus Cross-Section"} if hl else None
        for prefix in ["In human nutrition,", "According to CAPS Grade 11 Life Sciences,", "During digestion and absorption,", "Identify the anatomical structure or process:"]:
            g.add_q("easy", "Alimentary Canal & Villus", f"{prefix} what is defined as: {desc}?", term, [x for x in all_at if x != term][:7], f"{term}: {desc}.", diagram=diag)

    # Dentition & Dental Formulas (e.g. Human 2.1.2.3 / 2.1.2.3)
    mammals = [
        ("Human (omnivore)", 2, 1, 2, 3, 2, 1, 2, 3),
        ("Dog / Carnivore", 3, 1, 4, 2, 3, 1, 4, 3),
        ("Sheep / Herbivore", 0, 0, 3, 3, 3, 1, 3, 3),
        ("Rabbit (herbivore)", 2, 0, 3, 3, 1, 0, 2, 3),
    ]
    for name, ui, uc, up, um, li, lc, lp, lm in mammals:
        tot = 2 * (ui + uc + up + um + li + lc + lp + lm)
        top_half = ui + uc + up + um
        bot_half = li + lc + lp + lm
        formula = f"\\frac{{{ui}.{uc}.{up}.{um}}}{{{li}.{lc}.{lp}.{lm}}}"
        for ask, ans in [
            ("total number of teeth in an adult", f"{tot} teeth"),
            ("total number of premolars and molars (grinding teeth) in the entire mouth", f"{2 * (up + um + lp + lm)} teeth"),
            ("total number of incisors in the entire mouth", f"{2 * (ui + li)} teeth"),
        ]:
            val = int(ans.split()[0])
            w = [f"{v} teeth" for v in [top_half + bot_half, val + 4, max(0, val - 4), val + 8, max(2, val - 6), val * 2, val // 2] if v != val]
            g.add_q("easy", "Dentition & Dental Formulas",
                    f"The dental formula for a {name} is ${formula}$. Calculate the {ask}.",
                    ans, w, f"Multiply half-jaw counts by 2 (left + right): {ans}.")

    # Fill remaining easy with nutrition processes (ingestion, digestion, absorption, assimilation, egestion)
    nut_stages = [
        ("Ingestion", "taking food into the mouth"),
        ("Mechanical digestion", "physical chewing and churning food into smaller pieces without breaking chemical bonds"),
        ("Chemical digestion", "enzymatic hydrolysis of insoluble macromolecules into soluble monomers"),
        ("Absorption", "passage of soluble nutrients across the intestinal villi into blood or lymph"),
        ("Assimilation", "incorporation of absorbed nutrients into body cells for energy, growth and repair"),
        ("Egestion (defaecation)", "elimination of undigested dietary fibre and waste faeces via the anus"),
    ]
    for st, desc in nut_stages:
        for food in ["a starch-rich maize meal", "grilled chicken protein", "avocado lipids", "a balanced school lunch", "wholewheat bread", "boiled eggs", "roasted peanuts", "dairy milk", "beans and rice", "olive oil salad", "steamed fish", "lentil stew", "roasted beef", "oatmeal porridge", "banana smoothie", "scrambled tofu", "cheese sandwich", "boiled potatoes", "peanut butter toast", "mutton curry", "fruit salad", "yoghurt", "pilchards", "sorghum porridge"]:
            if g.done("easy"):
                break
            g.add_q("easy", "Five Nutrition Processes",
                    f"When eating {food}, which nutrition stage specifically refers to {desc}?",
                    st, [x[0] for x in nut_stages if x[0] != st], f"{st} is {desc}.")

    # Single-macronutrient energy calculation to fill easy (300)
    for grams in range(5, 320, 4):
        if g.done("easy"):
            break
        for macro, kj_g in [("carbohydrates", 17), ("protein", 17), ("dietary fat", 38)]:
            if g.done("easy"):
                break
            ans_kj = grams * kj_g
            q = f"A snack bar contains {grams} g of {macro}. Given an energy yield of {kj_g} kJ/g for {macro}, how much energy does this nutrient provide?"
            cands = [grams * (38 if kj_g == 17 else 17), ans_kj * 2, max(5, ans_kj // 2), ans_kj + 50, max(10, ans_kj - 40), ans_kj + 95, ans_kj + 140]
            w = [f"{v:,} kJ" for v in cands if v != ans_kj]
            g.add_q("easy", "Nutritional Energy Values", q, f"{ans_kj:,} kJ", w,
                    f"{grams} g × {kj_g} kJ/g = {ans_kj:,} kJ.")

    # Organ functions in human alimentary canal
    organs_nut = [
        ("Stomach", "churns chyme and secretes HCl and pepsinogen to initiate protein digestion"),
        ("Small intestine (duodenum & ileum)", "completes chemical digestion and absorbs soluble monomers via villi"),
        ("Large intestine (colon)", "absorbs remaining water, electrolytes and Vitamin K before forming faeces"),
        ("Liver", "produces bile salts, deaminates excess amino acids to urea, and stores glycogen"),
        ("Pancreas", "secretes pancreatic juice (amylase, trypsin, lipase) plus endocrine insulin and glucagon"),
        ("Gallbladder", "stores and concentrates bile before releasing it via the bile duct into the duodenum"),
    ]
    all_on = [x[0] for x in organs_nut]
    for org, fn in organs_nut:
        for ctx in ["human physiology", "digestive anatomy", "CAPS nutrition", "clinical biology", "gut function", "alimentary canal", "Grade 11 revision", "organ systems"]:
            if g.done("easy"):
                break
            g.add_q("easy", "Alimentary Canal & Accessory Organs",
                    f"In {ctx}, which digestive organ {fn}?", org, [x for x in all_on if x != org] + ["Oesophagus", "Appendix"], f"The {org} {fn}.")

    # ==========================================================
    # 2. MEDIUM (500): Dietary Energy (kJ/g), Blood Glucose Homeostasis (Insulin/Glucagon), Malnutrition, Villus Adaptations
    # ==========================================================
    # 2a. Blood glucose negative feedback loop with endocrine_feedback diagram! (100)
    glucose_cases = [
        ("High blood glucose after a carbohydrate meal", "Beta cells of Islets of Langerhans (Pancreas)", "Insulin", "Liver & skeletal muscle cells", "Converts excess glucose to glycogen (glycogenesis)",
         "Beta cells secrete insulin, promoting cellular glucose uptake and glycogenesis in the liver."),
        ("Low blood glucose during fasting or intense exercise", "Alpha cells of Islets of Langerhans (Pancreas)", "Glucagon", "Liver cells", "Converts stored glycogen back into glucose (glycogenolysis)",
         "Alpha cells secrete glucagon, stimulating glycogenolysis in the liver to raise blood glucose."),
    ]
    for stim, gland, horm, target, effect, expl in glucose_cases:
        diag = {"type": "endocrine_feedback", "stimulus": stim[:24], "gland": "Pancreas Islets", "hormone": "Hormone X", "target": target[:22], "effect": "Restores Homeostasis"}
        for ctx in ["healthy adult", "long-distance runner", "Grade 11 learner", "fasting patient", "post-lunch cyclist", "marathon athlete", "clinical physiology case", "endocrinology model", "hospital screening", "metabolic study"]:
            g.add_q("medium", "Blood Glucose Homeostasis",
                    f"In a {ctx} experiencing '{stim}', which hormone is secreted by the {gland} to restore normal blood sugar?",
                    horm, ["Adrenalin", "Thyroxin", "ADH (antidiuretic hormone)", "Aldosterone", "Growth hormone", "Oestrogen", "Glucagon" if horm == "Insulin" else "Insulin"],
                    expl, diagram=diag)
            g.add_q("medium", "Blood Glucose Homeostasis",
                    f"During '{stim}' in a {ctx}, what physiological effect does {horm} trigger in {target}?",
                    effect,
                    [
                        "Converts stored glycogen back into glucose (glycogenolysis)" if "Converts excess" in effect else "Converts excess glucose to glycogen (glycogenesis)",
                        "Stops all cellular respiration immediately",
                        "Increases urea excretion by nephrons",
                        "Triggers bile release into the stomach",
                        "Inhibits oxygen transport by haemoglobin",
                        "Closes intestinal lacteals to block absorption",
                    ], expl, diagram=diag)

    # 2b. Meal Energy Calculations: Carbs=17 kJ/g, Protein=17 kJ/g, Fat=38 kJ/g (280)
    med_en = 0
    for c_g in range(15, 75, 5):
        for p_g in range(8, 36, 4):
            for f_g in range(2, 26, 4):
                if med_en >= 280 or g.done("medium"):
                    break
                tot_kj = c_g * 17 + p_g * 17 + f_g * 38
                q = (f"A meal serving provides {c_g} g carbohydrates, {p_g} g protein, and {f_g} g fat. "
                     f"Using 17 kJ/g for carbohydrates and protein and 38 kJ/g for fats, calculate the total energy content in kJ.")
                cands = [(c_g + p_g + f_g) * 17, (c_g + p_g + f_g) * 38, tot_kj + 180, max(50, tot_kj - 180), tot_kj + 350, max(50, tot_kj - 320), tot_kj * 2]
                w = [f"{v:,} kJ" for v in cands if v != tot_kj]
                if g.add_q("medium", "Nutritional Energy Values", q, f"{tot_kj:,} kJ", w,
                           f"Energy = ({c_g}×17) + ({p_g}×17) + ({f_g}×38) = {c_g*17} + {p_g*17} + {f_g*38} = {tot_kj:,} kJ."):
                    med_en += 1

    # 2c. Malnutrition disorders (Kwashiorkor, Marasmus, Rickets, Scurvy, Goitre, Obesity, Anorexia) (remaining medium)
    malnut = [
        ("Kwashiorkor", "severe protein deficiency despite adequate carbohydrate intake, causing a swollen pot-belly (oedema) and reddish hair"),
        ("Marasmus", "overall deficiency of both total energy (kilojoules) and protein, causing extreme muscle wasting and wrinkled skin"),
        ("Scurvy", "Vitamin C deficiency causing bleeding gums and poor wound healing"),
        ("Rickets", "Vitamin D (or calcium) deficiency in children causing soft, bowed leg bones"),
        ("Goitre", "Iodine deficiency causing enlargement of the thyroid gland in the neck"),
        ("Type 1 Diabetes mellitus", "autoimmune destruction of pancreatic beta cells resulting in insufficient insulin production"),
        ("Type 2 Diabetes mellitus", "cellular insulin resistance often linked to obesity and sedentary lifestyle"),
    ]
    all_mal = [m[0] for m in malnut]
    for dis, desc in malnut:
        for ctx in range(1, 35):
            if g.done("medium"):
                break
            age_grp = ["pediatric clinic", "rural nutrition survey", "dietary assessment", "public health screening", "clinical case study", "community nutrition audit", "school health check", "medical examination", "hospital intake", "dietetics review", "WHO nutrition study", "rural clinic report", "primary healthcare assessment", "diagnostic summary", "outpatient screening", "health check", "nutritional pathology", "clinical diagnosis", "symptom analysis", "medical profile", "case evaluation", "diagnostic test", "clinical review", "health audit", "nutrition check", "patient assessment", "symptom review", "pathology report", "public health review", "clinical case", "clinic screening", "medical check", "nutritional study"][(ctx - 1) % 33]
            q = f"In a {age_grp}, a patient presents with {desc}. Identify this nutritional or metabolic disorder."
            g.add_q("medium", "Malnutrition & Metabolic Disorders", q, dis, [m for m in all_mal if m != dis], f"{dis} is characterised by {desc}.")

    # ==========================================================
    # 3. HARD (200): Daily % Energy Contribution, Gastric vs Pancreatic pH Enzyme Experiments, Homeostatic Failure
    # ==========================================================
    # 3a. Percentage of total meal energy supplied by fat/protein/carbs (120)
    hard_pct = 0
    for c_g in [25, 30, 40, 45, 55, 60, 75, 90]:
        if hard_pct >= 120 or g.done("hard"):
            break
        for p_g in [10, 12, 16, 18, 22, 24, 30]:
            if hard_pct >= 120 or g.done("hard"):
                break
            for f_g in [6, 8, 12, 16, 20, 25, 30]:
                if hard_pct >= 120 or g.done("hard"):
                    break
                e_c, e_p, e_f = c_g * 17, p_g * 17, f_g * 38
                tot_e = e_c + e_p + e_f
                fat_pct = round((e_f / tot_e) * 100.0, 1)
                q = (f"A meal contains {c_g} g carbohydrates (17 kJ/g), {p_g} g protein (17 kJ/g), and {f_g} g fat (38 kJ/g). "
                     f"Calculate the percentage of the meal's **total energy** supplied specifically by fat (to 1 d.p.).")
                cands = [
                    round((f_g / (c_g + p_g + f_g)) * 100, 1),
                    round((e_c / tot_e) * 100, 1),
                    round((e_p / tot_e) * 100, 1),
                    fat_pct + 8.5, max(1.0, fat_pct - 8.5), fat_pct + 15.0, fat_pct + 4.2,
                ]
                w = [f"{v:.1f}%" for v in cands if abs(v - fat_pct) > 0.3]
                if g.add_q("hard", "Dietary Energy Analysis", q, f"{fat_pct:.1f}%", w,
                           f"Fat energy = {f_g}×38 = {e_f} kJ; Total = {e_c}+{e_p}+{e_f} = {tot_e} kJ. % from fat = ({e_f}/{tot_e})×100 = {fat_pct:.1f}%."):
                    hard_pct += 1

    # 3b. Enzyme-pH-temperature test-tube investigations & Villus adaptation analysis (remaining hard)
    tube_cases = [
        ("Test Tube 1 contains egg white + pepsin + HCl at 37 °C; Test Tube 2 contains egg white + pepsin + NaHCO₃ (pH 8.5) at 37 °C.",
         "Protein digests only in Tube 1; pepsin is denatured/inactive at alkaline pH 8.5 in Tube 2",
         ["Protein digests faster in Tube 2 because pH 8.5 is optimal", "Both tubes digest egg white identically", "Pepsin digests protein into glucose in Tube 1", "HCl denatures pepsin in Tube 1", "Neither tube shows digestion at 37 °C", "Tube 2 forms maltose from egg white"],
         None),
        ("Test Tube A contains olive oil + lipase + bile salts at 37 °C; Test Tube B contains olive oil + lipase + boiled water (no bile) at 37 °C.",
         "Tube A digests fats far faster because bile emulsifies large lipid droplets, increasing surface area for lipase",
         ["Tube B digests faster because bile kills lipase", "Both tubes digest fats at the exact same rate", "Bile salts chemically hydrolyse fats into amino acids", "Lipase works only below 10 °C without bile", "Tube A produces glycogen from olive oil", "Tube B turns acidic faster due to emulsification"],
         None),
        ("A patient has their gallbladder surgically removed. How must their diet be modified and why?",
         "Reduce high-fat meals because bile can no longer be stored and concentrated for rapid fat emulsification in the duodenum",
         ["Eliminate all carbohydrates because bile digests starch", "Stop eating protein because the gallbladder secretes pepsin", "Increase saturated fat intake to stimulate insulin", "Drink hydrochloric acid to replace bile salts", "Avoid water because the gallbladder absorbs water from chyme", "Take extra amylase to replace gallstones"],
         None),
        ("Why does severe damage to intestinal microvilli (e.g. coeliac disease) cause weight loss despite normal food intake?",
         "Destruction of microvilli drastically reduces absorptive surface area, preventing glucose and amino acids from entering capillaries",
         ["Stomach acid stops working without microvilli", "Microvilli secrete insulin directly into the blood", "Pancreatic enzymes cannot enter the mouth", "Bile can no longer reach the colon", "Peristalsis ceases completely in the oesophagus", "Lacteals convert glucose into undigested fibre"],
         {"type": "villus_nutrition", "title": "Intestinal Villus Structure & Absorption"}),
    ]
    for setup, corr, wr, diag in tube_cases:
        for ctx in range(1, 25):
            if g.done("hard"):
                break
            label = ["Enzyme Investigation", "Physiology Case", "Clinical Analysis", "Experiment Audit", "Digestion Trial", "Biochemistry Check", "Diagnostic Case", "Lab Reasoning", "Pathophysiology", "Nutrition Inquiry", "Controlled Trial", "Experimental Outcome", "Medical Case", "Digestive Trial", "System Analysis", "Bio Investigation", "Curriculum Analysis", "Practical Evaluation", "Enzyme Assay", "Absorption Study", "Gastric Study", "Clinical Reasoning", "Biology Exam Case", "Research Scenario"][ctx - 1]
            stem = setup if setup.endswith("?") else f"{setup} Explain the outcome."
            g.add_q("hard", "Experimental & Clinical Analysis", f"[{label}] {stem}", corr, wr, corr + ".", diagram=diag)

    g.save()


if __name__ == "__main__":
    generate_animal_nutrition()
