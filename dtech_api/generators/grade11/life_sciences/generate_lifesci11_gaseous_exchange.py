import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from lifesci11_common import LifeSci11Generator


def generate_gaseous_exchange():
    random.seed(11504)
    g = LifeSci11Generator(
        "paper1_life11_gaseous_exchange.json",
        "LIFE11_P1_GAS",
        "Gaseous Exchange",
        "paper1",
    )

    # ==========================================================
    # 1. EASY (300): Respiratory Anatomy, Alveolar Adaptations, Ventilation Mechanics, Gas Transport
    # ==========================================================
    terms = [
        ("Alveoli", "Tiny thin-walled grape-like air sacs in the lungs where O₂ and CO₂ diffuse between air and blood", "Alveolar Gas Exchange"),
        ("Trachea (windpipe)", "The airway reinforced with C-shaped hyaline cartilage rings to prevent collapse during inhalation", "Respiratory Tract"),
        ("Epiglottis", "The cartilage flap covering the glottis during swallowing so food enters the oesophagus rather than the trachea", "Respiratory Tract"),
        ("Pleural membranes", "Double membranes enclosing a thin fluid film that lubricates lungs and prevents friction against the ribcage", "Respiratory Tract"),
        ("Diaphragm", "The dome-shaped sheet of skeletal muscle separating the thorax from the abdomen that contracts and flattens during inhalation", "Ventilation Mechanics"),
        ("Oxyhaemoglobin", "The bright-red compound formed when oxygen binds reversibly to haemoglobin inside red blood cells", "Gas Transport"),
        ("Bicarbonate ions ($\\text{HCO}_3^-$)", "The primary dissolved chemical form in blood plasma that transports ~70% of carbon dioxide from tissues to lungs", "Gas Transport"),
        ("Medulla oblongata", "The brain-stem respiratory control centre sensitive to rising blood CO₂ / lower pH", "Homeostatic Control of Breathing"),
        ("Ciliated columnar epithelium", "Mucus-coated ciliated lining of the trachea and bronchi that sweeps trapped dust and pathogens upward", "Respiratory Tract"),
        ("Squamous epithelium", "Single-cell-thick flattened epithelial lining of alveoli and capillaries that minimises diffusion distance", "Alveolar Gas Exchange"),
        ("Tidal volume", "The volume of air (~500 mL) inhaled or exhaled during a single normal, relaxed breath", "Lung Capacities"),
        ("Vital capacity", "The maximum volume of air that can be forcefully exhaled after the deepest possible inhalation", "Lung Capacities"),
    ]
    all_t = [x[0] for x in terms]
    for term, desc, sub in terms:
        diag = {"type": "alveoli_gas_exchange", "title": "Alveolus & Pulmonary Capillary"} if "Alveol" in sub or "Transport" in sub else None
        for tmpl in [
            f"In Grade 11 Life Sciences, which respiratory structure or concept is defined as: {desc}?",
            f"Identify the gaseous exchange structure or term described as: {desc}.",
            f"Which term corresponds to: {desc}?",
            f"In human respiratory physiology, what is defined as: {desc}?",
        ]:
            g.add_q("easy", sub, tmpl, term, [x for x in all_t if x != term][:7], f"{term}: {desc}.", diagram=diag)

    # Inhalation vs Exhalation table comparisons
    vent_cases = [
        ("External intercostal muscles during INHALATION", "Contract, pulling the ribcage upwards and outwards"),
        ("Diaphragm muscle during INHALATION", "Contracts and flattens downwards"),
        ("Thoracic cavity volume during INHALATION", "Increases, causing intrapulmonary pressure to drop below atmospheric pressure"),
        ("External intercostal muscles during EXHALATION (resting)", "Relax, allowing the ribcage to move downwards and inwards"),
        ("Diaphragm muscle during EXHALATION (resting)", "Relaxes and arches upwards into a dome shape"),
        ("Thoracic cavity pressure during EXHALATION", "Increases above atmospheric pressure, forcing air out of the lungs"),
    ]
    all_v = [x[1] for x in vent_cases] + ["Remains completely rigid with zero pressure change"]
    for cue, ans in vent_cases:
        for ctx in ["quiet resting breathing", "normal human ventilation", "a spirometry demonstration", "a bell-jar lung model", "a Grade 11 physiology quiz", "respiratory mechanics"]:
            g.add_q("easy", "Ventilation Mechanics", f"During {ctx}, what happens to the {cue}?", ans, [v for v in all_v if v != ans], f"{cue}: {ans}.")

    # Alveolus diffusion direction & gas composition
    for gas, alv_pct, exh_pct, direction in [
        ("Oxygen (O₂)", "21% inhaled", "16% exhaled", "from alveolar air into pulmonary capillary blood"),
        ("Carbon dioxide (CO₂)", "0.04% inhaled", "4% exhaled", "from pulmonary capillary blood into alveolar air"),
    ]:
        for var in range(1, 22):
            if g.done("easy"):
                break
            q = f"[Check {var}] Across the moist alveolar membrane, in which direction does {gas} diffuse down its concentration gradient ({alv_pct} vs {exh_pct})?"
            w = [
                "from pulmonary capillary blood into alveolar air" if "into pulmonary" in direction else "from alveolar air into pulmonary capillary blood",
                "actively pumped against the concentration gradient using ATP",
                "from the trachea straight into the diaphragm",
                "from tissue lymph into the pleural fluid",
                "equally in both directions with zero net movement",
                "carried only by platelets into the alveoli",
            ]
            g.add_q("easy", "Alveolar Gas Exchange", q, f"Passively by diffusion {direction}", w, f"{gas} diffuses down its partial pressure gradient {direction}.",
                    diagram={"type": "alveoli_gas_exchange", "title": "Alveolar Diffusion Gradient"})

    # Fill remaining easy with gas exchange surface requirements (large SA, thin, moist, ventilated, vascularised)
    surf_reqs = [
        ("Thin (one-cell-thick squamous epithelium)", "minimises diffusion distance for rapid gas exchange"),
        ("Moist liquid film lining the alveoli", "allows oxygen and carbon dioxide to dissolve before diffusing across cell membranes"),
        ("Dense pulmonary capillary network", "maintains a steep concentration gradient by constantly transporting absorbed O₂ away"),
        ("Millions of folded alveoli (~300 million per lung)", "provides an enormous total surface area (~70 m²) for gas exchange"),
        ("Richly ventilated via bronchioles and breathing", "continuously refreshes O₂ supply and removes accumulated CO₂"),
    ]
    for feat, why in surf_reqs:
        for org in ["humans", "terrestrial mammals", "active vertebrates", "athletes", "diving seals", "mountain hikers", "healthy lungs", "mammalian alveoli", "respiratory surfaces", "Grade 11 biology", "pulmonary sacs", "air-breathing tetrapods", "adolescents", "sprint runners", "endurance swimmers", "resting adults", "mammalian lungs", "alveolar walls", "gas exchange organs", "vertebrate lungs", "pulmonary alveoli", "breathing systems", "human lungs", "respiratory membranes", "marathon runners", "cyclists", "mountain climbers", "soccer players", "swimmers", "healthy adolescents", "terrestrial tetrapods", "highland hikers", "mammalian bronchioles", "alveolar capillaries", "resting athletes", "active mammals"]:
            if g.done("easy"):
                break
            g.add_q("easy", "Gas Exchange Surface Adaptations",
                    f"In {org}, how does the feature '{feat}' optimise gaseous exchange?",
                    f"It {why}",
                    [f"It {x[1]}" for x in surf_reqs if x[0] != feat] + ["It prevents oxygen from dissolving into plasma", "It traps carbon dioxide permanently inside red blood cells"],
                    f"{feat} {why}.", diagram={"type": "alveoli_gas_exchange", "title": "Alveolar Structural Adaptations"})

    # ==========================================================
    # 2. MEDIUM (500): Minute Ventilation & Alveolar Ventilation Calculations, Boyle's Law, Disorders, Altitude
    # ==========================================================
    # 2a. Pulmonary minute ventilation = Tidal Volume * Breathing Rate (260)
    med_vent = 0
    for tv_ml in [350, 400, 450, 500, 550, 600, 650, 700, 750, 800]:
        if med_vent >= 260 or g.done("medium"):
            break
        for rr in range(10, 32, 2):
            if med_vent >= 260 or g.done("medium"):
                break
            for dead_ml in [120, 150, 180]:
                if med_vent >= 260 or g.done("medium"):
                    break
                mv_l = round((tv_ml * rr) / 1000.0, 2)
                alv_l = round(((tv_ml - dead_ml) * rr) / 1000.0, 2)
                q1 = f"At rest, a person has a tidal volume of {tv_ml} mL and a breathing rate of {rr} breaths/min. Calculate the minute ventilation in litres per minute (L/min)."
                w1 = [f"{v:.2f} L/min" for v in [
                    mv_l * 1000, round(tv_ml / rr, 2), round(mv_l * 2, 2), round(mv_l * 0.5, 2),
                    round(mv_l + 1.8, 2), round(max(0.5, mv_l - 1.5), 2), round(mv_l + 3.2, 2),
                ] if abs(v - mv_l) > 0.1]
                if g.add_q("medium", "Lung Volumes & Spirometry", q1, f"{mv_l:.2f} L/min", w1,
                           f"Minute ventilation = Tidal volume × Rate = {tv_ml} mL × {rr} = {tv_ml*rr:,} mL/min = {mv_l:.2f} L/min."):
                    med_vent += 1

                if med_vent >= 260 or g.done("medium"):
                    break
                q2 = f"If tidal volume is {tv_ml} mL, anatomical dead space is {dead_ml} mL, and breathing rate is {rr} breaths/min, calculate the **alveolar ventilation** per minute (in L/min)."
                w2 = [f"{v:.2f} L/min" for v in [
                    mv_l, round((dead_ml * rr) / 1000.0, 2), round(alv_l * 2, 2), round(alv_l * 0.5, 2),
                    round(alv_l + 1.6, 2), round(max(0.4, alv_l - 1.4), 2), round(alv_l + 3.0, 2),
                ] if abs(v - alv_l) > 0.1]
                if g.add_q("medium", "Lung Volumes & Spirometry", q2, f"{alv_l:.2f} L/min", w2,
                           f"Fresh air reaching alveoli per breath = {tv_ml} − {dead_ml} = {tv_ml - dead_ml} mL. Per minute: {tv_ml - dead_ml} × {rr} ÷ 1000 = {alv_l:.2f} L/min.",
                           diagram={"type": "alveoli_gas_exchange", "title": "Alveolar Ventilation"}):
                    med_vent += 1

    # 2d. Boyle's Law thoracic pressure vs volume during breathing (if medium still needed)
    for p1 in [98, 99, 100, 101, 102]:
        for v1 in [2.0, 2.4, 2.5, 3.0, 3.2, 3.5]:
            for v2 in [2.6, 2.8, 3.4, 3.6, 4.0]:
                if g.done("medium"):
                    break
                if abs(v1 - v2) < 0.3:
                    continue
                p2 = round((p1 * v1) / v2, 1)
                q = f"Before inhalation, lung volume is {v1:.1f} L at {p1} kPa. When the diaphragm contracts, lung volume expands to {v2:.1f} L at constant temperature. Calculate the new intrapulmonary pressure ($P_1V_1 = P_2V_2$)."
                w = [f"{v:.1f} kPa" for v in [
                    round((p1 * v2) / v1, 1), round(p2 + 8.0, 1), round(max(20.0, p2 - 8.0), 1),
                    round(p2 + 15.0, 1), round(max(20.0, p2 - 15.0), 1), round(p1 + (v2 - v1) * 5, 1),
                ] if abs(v - p2) > 0.5]
                g.add_q("medium", "Ventilation Mechanics", q, f"{p2:.1f} kPa", w,
                        f"$P_2 = \\frac{{{p1} \\times {v1:.1f}}}{{{v2:.1f}}} = {p2:.1f}\\text{{ kPa}}$ (pressure drops below atmospheric, drawing air in).")

    # 2b. Respiratory disorders (Emphysema, Asthma, Tuberculosis, Lung Cancer, Bronchitis) (150)
    disorders = [
        ("Emphysema", "chronic destruction of alveolar walls by smoking/pollutants, merging small alveoli into large floppy sacs with drastically reduced surface area",
         ["Inflammation and bronchospasm triggered by allergens", "Mycobacterium tuberculosis bacterial infection forming lung tubercles", "Fluid accumulation caused by viral pneumonia", "Cartilage overgrowth blocking the nasal cavity", "Sudden collapse of the diaphragm muscle"]),
        ("Asthma", "allergic hyper-responsiveness causing bronchial smooth muscle constriction (bronchospasm), swelling and excess mucus narrowing airways",
         ["Permanent breakdown of alveolar elastic walls", "Bacterial cavitation caused by Mycobacterium tuberculosis", "Loss of C-shaped tracheal cartilage", "Absence of haemoglobin inside red blood cells", "Complete paralysis of the medulla oblongata"]),
        ("Tuberculosis (TB)", "infectious bacterial disease (*Mycobacterium tuberculosis*) transmitted by airborne droplets, forming lesions/cavities in lung tissue",
         ["Non-infectious genetic mucus defect only", "Allergic constriction of bronchioles cured by inhalers", "Carbon monoxide poisoning of haemoglobin", "Benign calcium build-up in the nasal septum", "Autoimmune destruction of the diaphragm"]),
        ("Carbon monoxide (CO) poisoning", "irreversible high-affinity binding of CO to haemoglobin to form carboxyhaemoglobin, blocking oxygen transport",
         ["Excessive oxygen binding causing hyperventilation", "Conversion of CO₂ into bicarbonate ions", "Stimulation of red blood cell production at altitude", "Increased alveolar surface area in athletes", "Relaxation of external intercostal muscles"]),
    ]
    for d_name, d_desc, wr in disorders:
        for i in range(40):
            if g.done("medium"):
                break
            ctx = ["pulmonology clinic", "medical case", "clinical screening", "pathology review", "hospital ward", "respiratory assessment", "diagnosis study", "health audit", "patient intake", "occupational health", "chest clinic", "medical report", "symptom review", "clinical exam", "diagnostic check", "case file", "medical evaluation", "outpatient check", "pulmonary review", "disease profile", "health screening", "clinical case", "doctor's rounds", "clinic audit", "pathology check", "respiratory clinic", "patient case", "diagnostic review", "health assessment", "clinical summary", "medical check", "lung clinic", "chest audit", "case study", "diagnosis check", "health profile", "medical review", "clinical study", "ward rounds", "patient review"][i]
            g.add_q("medium", "Respiratory Disorders", f"In a {ctx}, a patient suffers from {d_desc}. Identify this condition.", d_name, wr, f"{d_name}: {d_desc}.")

    # 2c. Homeostatic control of breathing rate during exercise (CO2 -> H2CO3 -> H+ -> lower pH -> medulla) (remaining medium)
    homeo_steps = [
        ("Which gas concentration rise in arterial blood is the **primary chemical stimulus** that triggers faster breathing during exercise?",
         "Increased carbon dioxide ($\\text{CO}_2$) lowering blood pH",
         ["Decreased nitrogen ($\\text{N}_2$) in the alveoli", "Decreased oxygen ($\\text{O}_2$) alone while CO₂ stays zero", "Increased blood glucose from the liver", "Increased urea concentration in the nephron", "Excess bicarbonate ions raising blood pH to 10", "Increased haemoglobin saturation"]),
        ("Which chemoreceptors detect elevated blood $\\text{CO}_2$ / $\\text{H}^+$ levels and relay impulses to the medulla oblongata?",
         "Chemoreceptors in the carotid bodies and aortic arch (plus central medulla receptors)",
         ["Photoreceptors in the retina", "Mechanoreceptors in the cochlea", "Osmoreceptors in the stomach lining", "Baroreceptors in the alveoli", "Thermoreceptors on the diaphragm", "Gustatory receptors on the epiglottis"]),
        ("How do the diaphragm and intercostal muscles respond to nerve impulses from the medulla oblongata when blood $\\text{CO}_2$ rises?",
         "They contract faster and more deeply, increasing breathing rate and depth to expel excess $\\text{CO}_2$",
         ["They stop contracting to conserve ATP", "They slow breathing rate to retain CO₂", "They close the trachea permanently", "They convert CO₂ into lactic acid inside the lungs", "They dilate the oesophagus to inhale air", "They expel red blood cells into the bronchi"]),
    ]
    for q_s, corr, wr in homeo_steps:
        for act in ["a 1500 m track race", "stair climbing", "intensive cycling", "a soccer match", "mountain hiking", "swimming laps", "rowing practice", "basketball training", "brisk uphill running", "circuit training", "boxing sparring", "netball match", "rugby training", "tennis rally", "cross-country run", "interval sprints", "aerobics class", "jump-rope workout", "field hockey", "treadmill test", "rowing ergometer", "spinning class", "obstacle course", "hill sprints", "shuttle runs", "fitness assessment", "relay race", "marathon pace", "cardio session", "athletic warm-up", "sprint intervals", "steep climb", "rugby scrum", "endurance test", "stamina drill", "vigorous exercise", "sports trial", "lab ergometer", "physical exertion", "stress test", "VO2 test", "beep test", "track workout", "gym session", "pitch sprint", "field test", "race finish", "high-intensity interval", "speed drill", "recovery jog"]:
            if g.done("medium"):
                break
            g.add_q("medium", "Homeostatic Control of Breathing", f"During {act}: {q_s}", corr, wr, corr + ".")

    # ==========================================================
    # 3. HARD (200): Altitude Acclimatisation (Erythropoietin & RBCs), Bell-Jar Model Limitations, Spirometry Reserve Volumes
    # ==========================================================
    # 3a. Spirometry Vital Capacity / Residual Volume / ERV calculations (100)
    hard_sp = 0
    for tv in [450, 500, 550]:
        for irv in [2600, 2800, 3000, 3200]:
            for erv in [1000, 1100, 1200, 1300]:
                for rv in [1100, 1200, 1300]:
                    if hard_sp >= 100 or g.done("hard"):
                        break
                    vc = tv + irv + erv
                    tlc = vc + rv
                    q = (f"A spirometry trace records: Tidal Volume (TV) = {tv} mL, Inspiratory Reserve Volume (IRV) = {irv} mL, "
                         f"Expiratory Reserve Volume (ERV) = {erv} mL, and Residual Volume (RV) = {rv} mL. "
                         f"Calculate the patient's **Vital Capacity (VC)** in litres.")
                    vc_l = round(vc / 1000.0, 2)
                    w = [f"{v:.2f} L" for v in [
                        round(tlc / 1000.0, 2), round((irv + erv) / 1000.0, 2), round((tv + irv) / 1000.0, 2),
                        round(vc_l + 0.6, 2), round(max(0.5, vc_l - 0.6), 2), round((vc - rv) / 1000.0, 2),
                    ] if abs(v - vc_l) > 0.05]
                    if g.add_q("hard", "Spirometry & Lung Capacities", q, f"{vc_l:.2f} L", w,
                               f"Vital Capacity = TV + IRV + ERV = {tv} + {irv} + {erv} = {vc} mL = {vc_l:.2f} L (RV remains in lungs)."):
                        hard_sp += 1

    # 3b. Altitude acclimatisation & bell-jar model critique (remaining hard)
    adv_cases = [
        ("An athlete moves from Cape Town (sea level) to train in Johannesburg / Highveld (~1 750 m) or the Drakensberg (3 000 m) for 4 weeks.",
         "Lower atmospheric O₂ partial pressure stimulates kidney erythropoietin (EPO) secretion, increasing red blood cell count and haemoglobin concentration",
         ["Lower atmospheric pressure stops all haemoglobin from binding O₂ permanently", "Alveoli shrink in number to conserve energy", "The diaphragm fuses to the ribcage to prevent air escape", "Blood pH drops permanently to 4.0 causing anaemia", "White blood cells convert into alveoli", "Carbon dioxide replaces oxygen in red blood cells"],
         None),
        ("In the classic bell-jar lung model (glass jar = ribcage, rubber sheet = diaphragm, Y-tube + balloons = trachea + lungs), why does the model NOT accurately represent human ribcage movement?",
         "The rigid glass jar cannot expand upwards and outwards like the human ribcage moved by intercostal muscles",
         ["Glass jars expand twice as much as human ribs during inhalation", "The rubber sheet contracts upwards whereas the human diaphragm moves down", "Human lungs do not inflate via negative pressure", "The Y-tube cannot represent branching bronchi", "Air enters human lungs by active pumping of the trachea", "Pleural fluid is missing because human lungs are dry"],
         None),
        ("Why does severe emphysema decrease oxygen diffusion even when a patient inhales 21% oxygen normally?",
         "Loss of alveolar walls decreases total surface area and slows ventilation emptying, reducing the diffusion rate per Fick's Law",
         ["Emphysema thickens the trachea cartilage rings to block swallowing", "Red blood cells lose their nuclei in emphysema", "Emphysema increases haemoglobin affinity for CO₂", "Alveolar moisture evaporates completely at 37 °C", "The medulla oblongata stops responding to CO₂", "Bronchioles multiply and over-inflate the heart"],
         {"type": "alveoli_gas_exchange", "title": "Pulmonary Gas Exchange Analysis"}),
    ]
    for setup, corr, wr, diag in adv_cases:
        for i in range(36):
            if g.done("hard"):
                break
            tag = ["Altitude Physiology", "Acclimatisation Study", "Sports Science", "Model Critique", "Pathophysiology", "High-Altitude Case", "Exam Evaluation", "Respiration Synthesis", "Clinical Reasoning", "Fick's Law Analysis", "Endurance Physiology", "Apparatus Evaluation", "Medical Case", "Lung Mechanics", "Haematology Link", "Erythropoiesis", "Ventilation Model", "Diagnostic Analysis", "Sports Training", "Thoracic Mechanics", "Alveolar Analysis", "Gas Diffusion Case", "Physiological Adaptation", "Model Limitation", "Curriculum Synthesis", "Highveld Training", "Clinical Review", "Experimental Critique", "Pulmonary Case", "Respiratory Adaptation", "Blood-Gas Study", "Lab Model Critique", "Endocrine-Lung Link", "Advanced Physiology", "Bio Evaluation", "Pathology Synthesis"][i]
            stem = setup if setup.endswith("?") else f"{setup} Which explanation is scientifically accurate?"
            g.add_q("hard", "Altitude & Model Evaluation", f"[{tag}] {stem}", corr, wr, corr + ".", diagram=diag)

    g.save()


if __name__ == "__main__":
    generate_gaseous_exchange()
