"""Grade 12 Life Sciences (Paper 1) — Endocrine System and Homeostasis generator."""

from __future__ import annotations

import json
import os
import random
import time

from _life_common import (
    bio_numeric_distractors,
    get_target_counts,
    make_adder,
    run_balanced_builders,
)

TOPIC_LABEL = "Endocrine System and Homeostasis"

GLAND_HORMONE_MAP = [
    ("Insulin", "Beta cells of the Islets of Langerhans (Pancreas)", "lowers elevated blood glucose by promoting cellular glucose uptake and glycogenesis in liver and muscle"),
    ("Glucagon", "Alpha cells of the Islets of Langerhans (Pancreas)", "raises low blood glucose by stimulating glycogenolysis (glycogen to glucose) in the liver"),
    ("Thyroxin", "Thyroid gland", "regulates basal metabolic rate and cellular respiration across body tissues"),
    ("TSH (Thyroid-Stimulating Hormone)", "Anterior pituitary (hypophysis)", "stimulates the thyroid gland to secrete thyroxin"),
    ("ADH (Antidiuretic Hormone)", "Posterior pituitary (secreted via hypothalamus)", "increases water permeability of renal distal convoluted tubules and collecting ducts to conserve water"),
    ("Aldosterone", "Adrenal cortex", "stimulates reabsorption of Na⁺ ions in the kidney tubules to maintain blood salt balance"),
    ("Adrenaline", "Adrenal medulla", "prepares the body for fight-or-flight emergencies by raising heart rate, breathing rate, and blood glucose"),
    ("Growth Hormone (GH)", "Anterior pituitary (hypophysis)", "promotes growth of long bones and skeletal muscle protein synthesis"),
]


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 1")

    # ---------------- EASY ----------------
    def b_easy_gland_hormone(r: random.Random) -> bool:
        horm, gland, role = r.choice(GLAND_HORMONE_MAP)
        diag = {
            "type": "endocrine_feedback",
            "config": {"stimulus": "Homeostatic Imbalance", "gland": "Sensor Gland", "hormone": "Hormone X", "target": "Target Organ", "effect": "Restores Normal Level"},
        } if r.random() < 0.35 else None
        all_h = [g[0] for g in GLAND_HORMONE_MAP]
        wrongs = [x for x in all_h if x != horm][:6]
        if r.random() < 0.55:
            q = f"Identify the hormone secreted by the {gland} that {role}."
            exp = f"{horm} is secreted by the {gland} and {role}."
            ans = horm
        else:
            q = f"What is the endocrine source and primary physiological function of {horm}?"
            ans = f"Secreted by {gland}; {role}."
            wrongs = [f"Secreted by {g[1]}; {g[2]}." for g in GLAND_HORMONE_MAP if g[0] != horm][:6]
            exp = f"{horm} is produced by {gland} to {role}."
        return add_q("easy", "Endocrine Glands and Hormones", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_easy_homeostasis_terms(r: random.Random) -> bool:
        concepts = [
            ("Negative feedback mechanism", "A regulatory loop where a deviation from normal triggers a corrective response that reverses the original change back to the set point.",
             ["Positive feedback amplification", "Exocrine duct secretion", "Involuntary somatic reflex", "Meiotic non-disjunction", "Anaerobic lactic fermentation"]),
            ("Vasodilation of skin arterioles", "Widening of dermal blood vessels in warm conditions so more blood flows near the skin surface for heat loss by radiation and convection.",
             ["Vasoconstriction of skin arterioles", "Contracting erector pili muscles", "Decreasing sweat gland secretion", "Slowing heart rate to conserve heat", "Thickening subcutaneous adipose tissue"]),
            ("Vasoconstriction of skin arterioles", "Narrowing of dermal blood vessels in cold weather to divert warm blood away from the skin surface and conserve core heat.",
             ["Vasodilation of skin arterioles", "Increasing sweat evaporation rate", "Opening all dermal capillaries wide", "Stimulating insulin release from pancreas", "Dilating the iris pupil"]),
            ("Exocrine vs endocrine glands", "Endocrine glands are ductless and secrete hormones directly into blood, whereas exocrine glands release secretions through ducts.",
             ["Endocrine glands use ducts while exocrine glands are ductless", "Both gland types secrete digestive enzymes directly into blood", "Exocrine glands secrete thyroxin and ADH directly into plasma", "Endocrine glands operate only outside the human body", "Neither gland type produces chemical messengers"]),
        ]
        term, corr_txt, wrongs = r.choice(concepts)
        temp_c = round(r.uniform(4.0, 42.0), 1)
        if term == "Negative feedback mechanism":
            q = f"In human homeostasis, explain the general principle of a {term.lower()}."
            ans = corr_txt
        elif "skin arterioles" in term:
            q = f"When environmental temperature shifts to ${temp_c:.1f}^\\circ\\text{{C}}$, identify the term matching this thermoregulatory process: '{corr_txt}'"
            ans = term
        else:
            q = "Which statement correctly distinguishes human endocrine glands from exocrine glands (e.g. pancreatic islets vs pancreatic acinar/salivary glands)?"
            ans = corr_txt
        exp = f"{term}: {corr_txt}"
        return add_q("easy", "Homeostasis Principles", q, ans, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_glucose_pct(r: random.Random) -> bool:
        fast = round(r.uniform(4.2, 5.4), 1)
        peak = round(r.uniform(6.4, 9.8), 1)
        pct_inc = ((peak - fast) / fast) * 100.0
        ans, wrongs = bio_numeric_distractors(
            pct_inc, unit="%", decimals=1,
            custom_vals=[((peak - fast) / peak) * 100.0, peak - fast, pct_inc * 0.5, pct_inc * 2.0],
        )
        q = (
            f"In a glucose tolerance check, a healthy volunteer's fasting blood glucose is ${fast:.1f}\\text{{ mmol/L}}$ and rises to ${peak:.1f}\\text{{ mmol/L}}$ 45 minutes after a meal. "
            f"Calculate the percentage increase in blood glucose concentration."
        )
        exp = f"$\\%\\text{{ increase}} = \\frac{{{peak:.1f} - {fast:.1f}}}{{{fast:.1f}}} \\times 100\\% = {pct_inc:.1f}\\%$."
        return add_q("easy", "Blood Glucose Calculations", q, ans, wrongs, exp, "Routine Procedures")

    def b_easy_thyroxin_metabolism_pct(r: random.Random) -> bool:
        o2_base = r.randint(210, 290)
        inc_pct = r.randint(15, 55)
        o2_post = round(o2_base * (1.0 + inc_pct / 100.0), 1)
        state = r.choice(["administration of thyroxin supplement", "a 400 m sprint releasing adrenaline", "cold-water immersion boosting metabolic heat"])
        q = (
            f"A mammal's resting oxygen consumption rate is ${o2_base}\\text{{ mL O}}_2\\text{{/min}}$. "
            f"Following {state}, oxygen consumption rises to ${o2_post:.1f}\\text{{ mL O}}_2\\text{{/min}}$. "
            f"Calculate the percentage increase in metabolic oxygen consumption."
        )
        ans, wrongs = bio_numeric_distractors(
            inc_pct, unit="%", decimals=1,
            custom_vals=[((o2_post - o2_base) / o2_post) * 100.0, o2_post - o2_base, inc_pct * 0.5, inc_pct * 2.0],
        )
        exp = f"$\\%\\text{{ increase}} = \\frac{{{o2_post:.1f} - {o2_base}}}{{{o2_base}}} \\times 100 = {inc_pct:.1f}\\%$."
        return add_q("easy", "Metabolic Rate Calculations", q, ans, wrongs, exp, "Routine Procedures")

    # ---------------- MEDIUM ----------------
    def b_med_ogtt_diabetes(r: random.Random) -> bool:
        diabetic = r.random() < 0.55
        if diabetic:
            fast = round(r.uniform(7.2, 10.5), 1)
            hr2 = round(r.uniform(11.5, 17.8), 1)
            diag = {"type": "endocrine_feedback", "config": {"stimulus": "High Blood Glucose", "gland": "Pancreas (Beta Cells)", "hormone": "Insufficient Insulin", "target": "Liver & Muscle", "effect": "Hyperglycaemia persists"}}
            ans = "Diabetes mellitus; insufficient insulin secretion or cellular insulin resistance leaves blood glucose dangerously elevated."
            wrongs = [
                "Normal healthy homeostasis; insulin rapidly converted all glucose into glycogen.",
                "Hypoglycaemia caused by excessive glucagon secretion.",
                "Hyperthyroidism caused by low TSH feedback.",
                "Diabetes insipidus caused by excess ADH secretion.",
                "Goitre due to dietary iodine deficiency.",
            ]
            exp = f"Fasting glucose $\\ge 7.0\\text{{ mmol/L}}$ (${fast:.1f}$) and 2-hour post-load glucose $\\ge 11.1\\text{{ mmol/L}}$ (${hr2:.1f}$) confirm diabetes mellitus."
        else:
            fast = round(r.uniform(4.1, 5.3), 1)
            hr2 = round(r.uniform(4.8, 6.9), 1)
            diag = {"type": "endocrine_feedback", "config": {"stimulus": "High Blood Glucose", "gland": "Pancreas (Beta Cells)", "hormone": "Insulin Secretion", "target": "Liver & Muscle", "effect": "Glucose -> Glycogen"}}
            ans = "Normal glucose regulation; beta cells secreted insulin, stimulating cells and the liver to absorb glucose and store glycogen."
            wrongs = [
                "Type 1 diabetes mellitus caused by beta-cell destruction.",
                "Over-secretion of glucagon converting liver glycogen into excess blood glucose.",
                "Failure of kidneys to filter excess urea into sweat.",
                "Adrenal exhaustion blocking adrenaline release.",
                "Hyperthyroidism accelerating muscle glycolysis above 15 mmol/L.",
            ]
            exp = f"Glucose returned cleanly below $7.8\\text{{ mmol/L}}$ by 2 hours (${hr2:.1f}$), showing healthy insulin negative feedback."
        q = (
            f"An Oral Glucose Tolerance Test (OGTT) records a patient's fasting blood glucose as ${fast:.1f}\\text{{ mmol/L}}$ and their 2-hour post-glucose reading as ${hr2:.1f}\\text{{ mmol/L}}$. "
            f"Interpret this clinical result."
        )
        return add_q("medium", "Blood Glucose Regulation and Diabetes", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    def b_med_thyroid_tsh_panel(r: random.Random) -> bool:
        hypo = r.random() < 0.55
        if hypo:
            thyrox = round(r.uniform(3.5, 8.5), 1)
            tsh = round(r.uniform(12.0, 38.0), 1)
            q = (
                f"A patient complains of fatigue, weight gain, and a swollen neck (goitre). Blood tests reveal low thyroxin ($T_4 = {thyrox:.1f}\\text{{ pmol/L}}$) "
                f"and markedly elevated TSH (${tsh:.1f}\\text{{ mIU/L}}$). Why is TSH abnormally high?"
            )
            ans = "Low blood thyroxin reduces negative-feedback inhibition on the anterior pituitary, causing it to secrete excess TSH to stimulate the thyroid."
            wrongs = [
                "High thyroxin stimulates the pituitary to produce even more TSH.",
                "The thyroid gland secretes TSH directly into the bloodstream.",
                "Excess adrenaline inhibits the hypothalamus from releasing insulin.",
                "TSH rises to lower blood glucose during iodine deficiency.",
                "Negative feedback increases when thyroxin drops to zero.",
            ]
            exp = "Because thyroxin is low (often from iodine deficiency), negative feedback inhibition on the pituitary weakens, raising TSH."
        else:
            thyrox = round(r.uniform(28.0, 52.0), 1)
            tsh = round(r.uniform(0.02, 0.25), 2)
            q = (
                f"A patient with hyperthyroidism presents with weight loss and rapid heart rate; lab tests show high thyroxin ($T_4 = {thyrox:.1f}\\text{{ pmol/L}}$) "
                f"and suppressed TSH (${tsh:.2f}\\text{{ mIU/L}}$). Explain why TSH is so low."
            )
            ans = "High blood thyroxin exerts strong negative-feedback inhibition on the pituitary gland, suppressing TSH secretion."
            wrongs = [
                "The anterior pituitary has stopped responding to negative feedback completely.",
                "Thyroxin chemically destroys TSH molecules inside the thyroid gland.",
                "High TSH is being excreted into sweat via vasodilation.",
                "Low blood glucose inhibits the thyroid directly.",
                "The adrenal medulla replaces pituitary TSH with insulin.",
            ]
            exp = "Elevated thyroxin strengthens negative feedback on the anterior pituitary, inhibiting TSH output."
        diag = {
            "type": "endocrine_feedback",
            "config": {"stimulus": "Low Thyroxin Level" if hypo else "High Thyroxin Level", "gland": "Anterior Pituitary", "hormone": "Increased TSH" if hypo else "Decreased TSH", "target": "Thyroid Gland", "effect": "Negative Feedback Loop"},
        }
        return add_q("medium", "Thyroid-Pituitary Negative Feedback", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    def b_med_adh_osmoregulation(r: random.Random) -> bool:
        diag = {"type": "nephron_excretion", "config": {"highlight": "collecting"}}
        dehyd = r.random() < 0.6
        if dehyd:
            salt_g = round(r.uniform(4.5, 12.0), 1)
            urine_ml = r.randint(180, 420)
            q = (
                f"After intense exercise without drinking water (or eating ${salt_g:.1f}\\text{{ g}}$ salty food), blood osmolarity rises and daily urine drops to ${urine_ml}\\text{{ mL}}$ concentrated urine. "
                f"Describe the osmoregulatory feedback mechanism."
            )
            ans = "Hypothalamus osmoreceptors stimulate the posterior pituitary to release MORE ADH → renal collecting ducts become more permeable to water → more water is reabsorbed."
            wrongs = [
                "Posterior pituitary secretes LESS ADH → collecting ducts become impermeable to water → large volumes of dilute urine pass.",
                "Pancreas releases excess insulin → glomerulus stops filtering urea completely.",
                "Adrenal cortex stops secreting aldosterone → Na⁺ excretion doubles.",
                "Bowman's capsule increases filtration rate to remove more pure water.",
                "Kidneys stop all reabsorption so blood water drops further.",
            ]
            exp = "Dehydration raises blood solute potential, triggering increased ADH release to boost water reabsorption in the collecting ducts."
        else:
            water_l = round(r.uniform(1.5, 3.0), 1)
            urine_ml = r.randint(1400, 2600)
            q = (
                f"A person rapidly drinks ${water_l:.1f}\\text{{ L}}$ of pure water on a cool day, producing ${urine_ml}\\text{{ mL}}$ of pale dilute urine. "
                f"How did ADH levels and nephron collecting-duct permeability respond?"
            )
            ans = "ADH secretion decreased → distal tubules and collecting ducts became less permeable to water → less water reabsorbed, forming dilute urine."
            wrongs = [
                "ADH secretion surged → collecting ducts reabsorbed 99.9% of filtrate water.",
                "Insulin stimulated the Loop of Henle to secrete pure glucose into urine.",
                "Aldosterone increased Na⁺ loss while ADH increased water reabsorption.",
                "Vasodilation inside the glomerulus blocked all filtration.",
                "Thyroxin increased sweat loss instead of urinary excretion.",
            ]
            exp = "High water intake lowers blood osmolarity, inhibiting ADH secretion so excess water is excreted in dilute urine."
        return add_q("medium", "Osmoregulation and ADH", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_med_thermoregulation_data(r: random.Random) -> bool:
        t_amb = r.choice([5, 8, 12, 34, 38, 42])
        sweat_cold = r.randint(15, 45)
        sweat_hot = r.randint(480, 1250)
        flow_cold = round(r.uniform(0.8, 2.2), 1)
        flow_hot = round(r.uniform(14.0, 28.0), 1)
        if t_amb >= 30:
            pct_inc = ((sweat_hot - sweat_cold) / sweat_cold) * 100.0
            ans, wrongs = bio_numeric_distractors(
                pct_inc, unit="%", decimals=1,
                custom_vals=[float(sweat_hot - sweat_cold), (sweat_hot / sweat_cold), pct_inc * 0.5, pct_inc * 2.0],
            )
            q = (
                f"When ambient temperature increases from $15^\\circ\\text{{C}}$ to ${t_amb}^\\circ\\text{{C}}$, sweat secretion rises from ${sweat_cold}\\text{{ mL/h}}$ to ${sweat_hot}\\text{{ mL/h}}$ "
                f"as skin blood flow rises from ${flow_cold:.1f}$ to ${flow_hot:.1f}\\text{{ mL/min}}$. Calculate the percentage increase in sweat rate."
            )
            exp = f"$\\%\\text{{ increase}} = \\frac{{{sweat_hot} - {sweat_cold}}}{{{sweat_cold}}} \\times 100\\% = {pct_inc:.1f}\\%$."
        else:
            fold = flow_hot / flow_cold
            ans, wrongs = bio_numeric_distractors(
                fold, unit="times lower", decimals=1,
                custom_vals=[flow_hot - flow_cold, flow_cold / flow_hot, fold * 2.0, fold * 0.5],
            )
            q = (
                f"In a cold environment of ${t_amb}^\\circ\\text{{C}}$, vasoconstriction cuts skin blood flow from ${flow_hot:.1f}\\text{{ mL/min}}$ (warm) to ${flow_cold:.1f}\\text{{ mL/min}}$ (cold). "
                f"By what factor is skin blood flow reduced in the cold?"
            )
            exp = f"Reduction factor $= \\frac{{{flow_hot:.1f}}}{{{flow_cold:.1f}}} = {fold:.1f}$ times lower."
        return add_q("medium", "Thermoregulation Data Analysis", q, ans, wrongs, exp, "Routine Procedures")

    # ---------------- HARD ----------------
    def b_hard_fluid_balance(r: random.Random) -> bool:
        drink_ml = r.randint(1400, 2600)
        food_water = r.randint(550, 950)
        metab_water = r.randint(220, 380)
        tot_in = drink_ml + food_water + metab_water
        sweat_ml = r.randint(450, 1400)
        exhaled_ml = r.randint(300, 480)
        faeces_ml = r.randint(100, 200)
        # Steady-state urine output to balance intake:
        urine_ml = tot_in - sweat_ml - exhaled_ml - faeces_ml
        if urine_ml < 250:
            return False
        diag = {"type": "nephron_excretion", "config": {"highlight": "collecting"}} if r.random() < 0.35 else None
        ans, wrongs = bio_numeric_distractors(
            urine_ml, unit="mL", decimals=0,
            custom_vals=[drink_ml - sweat_ml, tot_in - sweat_ml, urine_ml + exhaled_ml, urine_ml * 2, urine_ml // 2],
        )
        q = (
            f"Over 24 hours under homeostatic water balance, an athlete gains ${drink_ml}\\text{{ mL}}$ from beverages, ${food_water}\\text{{ mL}}$ from food, "
            f"and ${metab_water}\\text{{ mL}}$ from cellular respiration. Losses are ${sweat_ml}\\text{{ mL}}$ via sweat, ${exhaled_ml}\\text{{ mL}}$ via exhaled air, "
            f"and ${faeces_ml}\\text{{ mL}}$ in faeces. Calculate the exact urine volume excreted to maintain zero net fluid change."
        )
        exp = f"Total intake $= {tot_in}\\text{{ mL}}$; non-urine losses $= {sweat_ml+exhaled_ml+faeces_ml}\\text{{ mL}}$; thus urine $= {tot_in} - {sweat_ml+exhaled_ml+faeces_ml} = {urine_ml}\\text{{ mL}}$."
        return add_q("hard", "24-Hour Homeostatic Fluid Balance", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    def b_hard_glucose_clearance_rate(r: random.Random) -> bool:
        g_peak = round(r.uniform(8.4, 14.2), 1)
        g_end = round(r.uniform(4.4, 5.6), 1)
        dt_min = r.choice([45, 60, 75, 90, 120])
        dt_hr = dt_min / 60.0
        rate_hr = (g_peak - g_end) / dt_hr
        ans, wrongs = bio_numeric_distractors(
            rate_hr, unit="mmol/L per hour", decimals=2,
            custom_vals=[(g_peak - g_end) / dt_min, g_peak - g_end, rate_hr * 2.0, rate_hr * 0.5],
        )
        q = (
            f"Following an insulin response in an OGTT, blood glucose drops from a peak of ${g_peak:.1f}\\text{{ mmol/L}}$ to ${g_end:.1f}\\text{{ mmol/L}}$ "
            f"over a period of ${dt_min}\\text{{ minutes}}$. Calculate the average rate of blood glucose clearance in $\\text{{mmol/L per hour}}$."
        )
        exp = f"$\\Delta t = \\frac{{{dt_min}}}{{60}} = {dt_hr:.2f}\\text{{ h}}$; $\\text{{Rate}} = \\frac{{{g_peak:.1f} - {g_end:.1f}}}{{{dt_hr:.2f}}} = {rate_hr:.2f}\\text{{ mmol/L per hour}}$."
        return add_q("hard", "Insulin Glucose Clearance Rate", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_co2_breathing_ventilation(r: random.Random) -> bool:
        tidal_rest = r.randint(450, 580)
        freq_rest = r.randint(12, 16)
        tidal_ex = r.randint(1600, 2600)
        freq_ex = r.randint(28, 44)
        ve_rest_l = (tidal_rest * freq_rest) / 1000.0
        ve_ex_l = (tidal_ex * freq_ex) / 1000.0
        inc_l = ve_ex_l - ve_rest_l
        ans, wrongs = bio_numeric_distractors(
            ve_ex_l, unit="L/min", decimals=2,
            custom_vals=[ve_rest_l, inc_l, ve_ex_l * 1000.0, ve_ex_l * 0.5],
        )
        q = (
            f"During intense running, elevated blood $\\text{{CO}}_2$ triggers chemoreceptors in the carotid bodies and medulla oblongata, "
            f"raising breathing rate from ${freq_rest}$ to ${freq_ex}\\text{{ breaths/min}}$ and tidal volume from ${tidal_rest}$ to ${tidal_ex}\\text{{ mL/breath}}$. "
            f"Calculate the athlete's minute ventilation during exercise in litres per minute ($\\text{{L/min}}$)."
        )
        exp = f"$\\text{{Minute ventilation}} = \\text{{frequency}} \\times \\text{{tidal volume}} = {freq_ex} \\times {tidal_ex/1000:.2f}\\text{{ L}} = {ve_ex_l:.2f}\\text{{ L/min}}$ (up from ${ve_rest_l:.2f}\\text{{ L/min}}$ at rest)."
        return add_q("hard", "CO₂ Respiratory Homeostasis Calculations", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_aldosterone_salt(r: random.Random) -> bool:
        na_rest = r.randint(135, 142)
        na_drop = r.randint(5, 11)
        na_low = na_rest - na_drop
        q = (
            f"After heavy sweating replaced solely with plain water, plasma sodium ($\\text{{Na}}^+$) falls from ${na_rest}$ to ${na_low}\\text{{ mmol/L}}$. "
            f"Trace the homeostatic endocrine sequence restoring plasma sodium concentration."
        )
        ans = "Adrenal cortex secretes more aldosterone → kidney distal tubules reabsorb more Na⁺ ions from filtrate into peritubular capillaries → plasma Na⁺ returns to normal."
        wrongs = [
            "Adrenal medulla secretes less aldosterone → Na⁺ is rapidly excreted into urine.",
            "Beta cells of pancreas release glucagon to convert glucose into sodium ions.",
            "Anterior pituitary secretes TSH to force red blood cells to store Na⁺.",
            "Posterior pituitary inhibits water reabsorption so plasma Na⁺ drops further.",
            "Sweat glands pump extra Na⁺ out onto the skin surface.",
        ]
        exp = "Low plasma sodium stimulates the adrenal cortex to secrete aldosterone, promoting active renal $\\text{Na}^+$ reabsorption."
        return add_q("hard", "Aldosterone Salt Homeostasis", q, ans, wrongs, exp, "Higher-Order Reasoning")

    builders = {
        "easy": [b_easy_gland_hormone, b_easy_homeostasis_terms, b_easy_glucose_pct, b_easy_glucose_pct, b_easy_glucose_pct, b_easy_thyroxin_metabolism_pct, b_easy_thyroxin_metabolism_pct, b_easy_thyroxin_metabolism_pct],
        "medium": [b_med_ogtt_diabetes, b_med_thyroid_tsh_panel, b_med_adh_osmoregulation, b_med_thermoregulation_data, b_med_thermoregulation_data],
        "hard": [b_hard_fluid_balance, b_hard_glucose_clearance_rate, b_hard_co2_breathing_ventilation, b_hard_aldosterone_salt],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/life_sciences/paper1_life_endocrine_system.json"))
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
