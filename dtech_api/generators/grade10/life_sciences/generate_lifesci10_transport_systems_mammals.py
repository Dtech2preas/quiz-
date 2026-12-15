"""Grade 10 Life Sciences — Transport Systems in Mammals (Paper 2, Term 3)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lifesci10_common import (  # noqa: E402
    APP,
    EVAL,
    KNOW,
    UND,
    LifeSci10Bank,
    fmt_num,
    fmt_qty,
    memo,
    numeric_distractors,
)

bank = LifeSci10Bank(
    filename="paper2_lifesci10_transport_systems_mammals.json",
    prefix="lifesci10_circ",
    topic_name="Transport Systems in Mammals",
    paper="Paper 2",
    term=3,
    default_seed=306,
)

# ---------------------------------------------------------------------------
# EASY (Knowing Science / Understanding Science)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Heart Chambers and Vessels", KNOW, visual=True)
def easy_heart_vessel_or_chamber(rng):
    items = [
        ("Pulmonary artery", "carries deoxygenated blood from the right ventricle to the lungs"),
        ("Pulmonary vein", "returns oxygenated blood from the lungs to the left atrium"),
        ("Aorta", "main artery carrying oxygenated blood from the left ventricle to the systemic body"),
        ("Superior and inferior vena cava", "return deoxygenated blood from the body to the right atrium"),
        ("Bicuspid (mitral) valve", "prevents backflow of blood from the left ventricle into the left atrium"),
        ("Tricuspid valve", "prevents backflow of blood from the right ventricle into the right atrium"),
        ("Septum", "muscular wall separating the left and right sides of the heart so oxygenated and deoxygenated blood do not mix"),
    ]
    ans, desc = rng.choice(items)
    wrongs = [i[0] for i in items if i[0] != ans]
    ctx = rng.choice(["In the mammalian heart, which structure", "Identify the heart chamber, valve, or blood vessel that", "Which part of the human circulatory system"])
    return {
        "q": f"{ctx} {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Function = {desc}.",
            "Heart anatomy (CAPS Grade 10): Right side pumps deoxygenated blood to lungs; left side pumps oxygenated blood to body.",
            f"Match: {ans}.",
            f"Answer: {ans}.",
        ),
        "diagram": {"type": "heart_circulation_diagram", "title": "Mammalian Double Circulation"},
    }


@bank.archetype("easy", "Blood Vessels", KNOW)
def easy_artery_vein_capillary(rng):
    vessels = [
        ("Artery", "thick elastic muscular wall, narrow lumen, no valves (except semilunar at heart exit), carries high-pressure blood away from the heart"),
        ("Vein", "thinner muscular wall, wide lumen, contains pocket valves to prevent backflow, carries low-pressure blood toward the heart"),
        ("Capillary", "one-cell-thick squamous endothelial wall allowing rapid diffusion of gases, nutrients, and wastes with body tissues"),
    ]
    ans, desc = rng.choice(vessels)
    wrongs = [v[0] for v in vessels if v[0] != ans] + ["Lymph node", "Coronary valve", "Aortic arch", "Bronchiole"]
    ctx = rng.choice(["Which type of blood vessel has a", "Identify the blood vessel characterised by a"])
    return {
        "q": f"{ctx} {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Vessel features = {desc}.",
            "Vessel structure-function: Arteries (thick elastic walls for high pressure), Veins (valves, wide lumen), Capillaries (1 cell thick for exchange).",
            f"Match: {ans}.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("easy", "Cardiac Cycle and Output", KNOW, weight=4.0)
def easy_cardiac_cycle_duration(rng):
    state = rng.choice(["at rest", "sleeping", "walking briskly", "jogging", "recovering after exercise", "cycling steadily"])
    if state in ("at rest", "sleeping"):
        hr = rng.randint(58, 84)
    else:
        hr = rng.randint(102, 155)
    dur = 60.0 / hr
    return {
        "q": f"A person {state} has a heart rate of ${hr}\\text{{ beats}}\\cdot\\text{{min}}^{{-1}}$. Calculate the duration of one complete cardiac cycle (heartbeat) in seconds.",
        "a": fmt_qty(dur, "s", dp=2),
        "wrongs": numeric_distractors(dur, "s", rng, extras=[hr / 60.0, 1.0 / hr, dur * 2, dur / 2.0], dp=2),
        "memo": memo(
            f"Given: Heart rate $\\text{{HR}} = {hr}\\text{{ beats}}\\cdot\\text{{min}}^{{-1}}$ ($1\\text{{ min}} = 60\\text{{ s}}$).",
            "Formula: $T = \\frac{60}{\\text{HR}}$.",
            f"Substitute: $T = \\frac{{60}}{{{hr}}}$.",
            f"Answer: $T = {fmt_num(dur, 2)}\\text{{ s}}$.",
        ),
    }


@bank.archetype("easy", "Double Circulation", UND, visual=True)
def easy_pulmonary_vs_systemic(rng):
    ask_pulm = rng.choice([True, False])
    if ask_pulm:
        return {
            "q": "Describe the pathway of blood during pulmonary circulation in mammals.",
            "a": "Right ventricle -> pulmonary artery -> lungs (gas exchange) -> pulmonary vein -> left atrium.",
            "wrongs": [
                "Left ventricle -> aorta -> body tissues -> vena cava -> right atrium.",
                "Right atrium -> pulmonary vein -> lungs -> aorta -> left ventricle.",
                "Left atrium -> pulmonary artery -> body -> vena cava -> right ventricle.",
                "Right ventricle -> aorta -> lungs -> vena cava -> left atrium.",
                "Left ventricle -> pulmonary vein -> lungs -> pulmonary artery -> right atrium.",
                "Right atrium -> vena cava -> lungs -> aorta -> left atrium.",
            ],
            "memo": memo(
                "Given: Pulmonary circulation pathway.",
                "Double circulation: Pulmonary circuit links the heart and lungs for oxygenation.",
                "Trace: RV -> Pulmonary artery -> Lungs -> Pulmonary vein -> LA.",
                "Answer: Right ventricle -> pulmonary artery -> lungs -> pulmonary vein -> left atrium.",
            ),
            "diagram": {"type": "heart_circulation_diagram", "title": "Pulmonary vs Systemic Circulation"},
        }
    return {
        "q": "Why is the muscular wall of the left ventricle significantly thicker than that of the right ventricle?",
        "a": "The left ventricle must generate high pressure to pump blood around the entire systemic body, whereas the right ventricle only pumps to the nearby lungs.",
        "wrongs": [
            "The left ventricle receives deoxygenated blood from the vena cava.",
            "The right ventricle pumps blood faster to the brain.",
            "The left ventricle stores extra red blood cells.",
            "The right ventricle has no valves.",
            "The left ventricle pumps blood at lower pressure than the atria.",
            "The lungs require higher blood pressure than the legs.",
        ],
        "memo": memo(
            "Given: Left vs right ventricular wall thickness.",
            "Structure-function: Systemic circuit has much higher resistance and distance than the pulmonary circuit.",
            "Explain: Thicker myocardium generates greater systolic pressure.",
            "Answer: Left ventricle pumps blood to the entire body at higher pressure.",
        ),
        "diagram": {"type": "heart_circulation_diagram", "title": "Heart Ventricular Walls"},
    }


# ---------------------------------------------------------------------------
# MEDIUM (Understanding Science / Applying Scientific Knowledge)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Cardiac Cycle and Output", APP, weight=4.0)
def med_cardiac_output_calc(rng):
    sv = rng.choice([60, 65, 70, 75, 80, 85, 90, 95, 100])
    in_dm3 = rng.choice([True, False])
    if in_dm3:
        hr = rng.randint(105, 160)
        co_cm3 = hr * sv
        co_dm3 = co_cm3 / 1000.0
        return {
            "q": f"During moderate exercise, an athlete has a heart rate of ${hr}\\text{{ beats}}\\cdot\\text{{min}}^{{-1}}$ and a stroke volume of ${sv}\\text{{ cm}}^{{3}}$ per beat. Calculate the cardiac output in $\\text{{dm}}^{{3}}\\cdot\\text{{min}}^{{-1}}$ ($1\\text{{ dm}}^{{3}} = 1000\\text{{ cm}}^{{3}}$).",
            "a": fmt_qty(co_dm3, "dm^{3}\\cdot min^{-1}", dp=2),
            "wrongs": numeric_distractors(co_dm3, "dm^{3}\\cdot min^{-1}", rng, extras=[co_cm3, hr / sv, co_dm3 * 2, co_dm3 / 2.0], dp=2),
            "memo": memo(
                f"Given: $\\text{{HR}} = {hr}\\text{{ beats}}\\cdot\\text{{min}}^{{-1}}$, $\\text{{SV}} = {sv}\\text{{ cm}}^{{3}}$.",
                "Formula: $\\text{CO} = \\text{HR} \\times \\text{SV}$, then divide by $1000$ for $\\text{dm}^3\\cdot\\text{min}^{-1}$.",
                f"Calculate: $\\text{{CO}} = {hr} \\times {sv} = {co_cm3}\\text{{ cm}}^{{3}}\\cdot\\text{{min}}^{{-1}}$.",
                f"Answer: ${fmt_num(co_dm3, 2)}\\text{{ dm}}^{{3}}\\cdot\\text{{min}}^{{-1}}$.",
            ),
        }
    hr = rng.randint(58, 92)
    co_cm3 = hr * sv
    co_dm3 = co_cm3 / 1000.0
    return {
        "q": f"A resting patient has a heart rate of ${hr}\\text{{ beats}}\\cdot\\text{{min}}^{{-1}}$ and a stroke volume of ${sv}\\text{{ cm}}^{{3}}$ per beat. Calculate the cardiac output in $\\text{{cm}}^{{3}}\\cdot\\text{{min}}^{{-1}}$.",
        "a": fmt_qty(co_cm3, "cm^{3}\\cdot min^{-1}", dp=0),
        "wrongs": numeric_distractors(co_cm3, "cm^{3}\\cdot min^{-1}", rng, extras=[co_dm3, hr + sv, co_cm3 * 2, co_cm3 / 2.0], dp=0),
        "memo": memo(
            f"Given: $\\text{{HR}} = {hr}\\text{{ beats}}\\cdot\\text{{min}}^{{-1}}$, $\\text{{SV}} = {sv}\\text{{ cm}}^{{3}}$.",
            "Formula: $\\text{Cardiac Output} = \\text{HR} \\times \\text{SV}$.",
            f"Substitute: ${hr} \\times {sv}$.",
            f"Answer: ${co_cm3}\\text{{ cm}}^{{3}}\\cdot\\text{{min}}^{{-1}}$.",
        ),
    }


@bank.archetype("medium", "Cardiac Cycle and Output", APP, weight=2.5)
def med_systole_diastole_phases(rng):
    phases = [
        ("Atrial systole", "both atria contract together, forcing blood through the AV valves into the ventricles"),
        ("Ventricular systole", "both ventricles contract, closing the AV valves ('lub') and forcing blood through semilunar valves into the aorta and pulmonary artery"),
        ("General diastole", "all four chambers relax, semilunar valves close ('dub'), and blood flows passively from veins into the atria"),
    ]
    ans, desc = rng.choice(phases)
    wrongs = [p[0] for p in phases if p[0] != ans] + ["Pulmonary diastole", "Valve stenosis", "Cardiac arrest", "Venous return only"]
    return {
        "q": f"During which phase of the cardiac cycle do(es) {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Cardiac event = {desc}.",
            "Cardiac cycle: Atrial systole (~0.1 s) -> Ventricular systole (~0.3 s) -> General diastole (~0.4 s).",
            f"Match: {ans}.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("medium", "Cardiovascular Diseases", UND)
def med_cardiovascular_disease_causes(rng):
    diseases = [
        ("Atherosclerosis / coronary heart disease", "fatty cholesterol plaques narrow the coronary arteries, reducing oxygenated blood flow to the heart muscle"),
        ("Hypertension (high blood pressure)", "chronically elevated arterial blood pressure forces the left ventricle to work harder and damages vessel walls"),
        ("Stroke", "a blood clot or ruptured vessel blocks oxygen supply to part of the brain"),
        ("Anaemia", "insufficient haemoglobin or red blood cells reduces the blood's oxygen-carrying capacity"),
    ]
    ans, desc = rng.choice(diseases)
    wrongs = [d[0] for d in diseases if d[0] != ans] + ["Rickets", "Osteoporosis", "Eutrophication"]
    return {
        "q": f"Which cardiovascular or blood disorder occurs when {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Mechanism = {desc}.",
            "Cardiovascular health (CAPS Grade 10): Lifestyle factors (diet, smoking, exercise) affect arterial health and blood pressure.",
            f"Match: {ans}.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("medium", "Double Circulation", UND)
def med_double_vs_single_circulation(rng):
    return {
        "q": "What is the key physiological advantage of double circulation in mammals compared to single circulation in fish?",
        "a": "Blood returns to the heart after oxygenation in the lungs and is re-pumped at high pressure to the body, supporting high metabolic rates.",
        "wrongs": [
            "Oxygenated and deoxygenated blood mix in a single ventricle to save energy.",
            "Blood flows directly from the lungs to the legs without returning to the heart.",
            "Mammals have no capillaries, allowing faster blood flow.",
            "Single circulation delivers higher pressure to the body than double circulation.",
            "Double circulation eliminates the need for heart valves.",
            "Blood only passes through the heart once per complete circuit.",
        ],
        "memo": memo(
            "Given: Double circulation vs single circulation.",
            "Principle: Passing through lung capillaries lowers blood pressure; returning to the left heart restores pressure before systemic delivery.",
            "Advantage: Rapid delivery of oxygenated blood supports warm-blooded endothermy.",
            "Answer: Blood is re-pumped at high pressure after oxygenation in the lungs.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Applying Scientific Knowledge / Evaluating, Analysing & Synthesising)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Cardiac Cycle and Output", APP, weight=3.5)
def hard_find_stroke_volume_or_hr_increase(rng):
    hr_rest = rng.choice([60, 64, 70, 72, 75, 80])
    sv_rest = rng.choice([60, 70, 75, 80])
    hr_ex = hr_rest + rng.randint(50, 85)
    sv_ex = sv_rest + rng.randint(20, 45)
    co_rest = (hr_rest * sv_rest) / 1000.0
    co_ex = (hr_ex * sv_ex) / 1000.0
    factor = co_ex / co_rest
    return {
        "q": f"At rest, a runner's heart rate is ${hr_rest}\\text{{ beats}}\\cdot\\text{{min}}^{{-1}}$ with stroke volume ${sv_rest}\\text{{ cm}}^{{3}}$. During sprinting, heart rate rises to ${hr_ex}\\text{{ beats}}\\cdot\\text{{min}}^{{-1}}$ and stroke volume rises to ${sv_ex}\\text{{ cm}}^{{3}}$. By how many $\\text{{dm}}^{{3}}\\cdot\\text{{min}}^{{-1}}$ does cardiac output increase?",
        "a": fmt_qty(co_ex - co_rest, "dm^{3}\\cdot min^{-1}", dp=2),
        "wrongs": numeric_distractors(co_ex - co_rest, "dm^{3}\\cdot min^{-1}", rng, extras=[co_ex, co_rest, factor, (co_ex - co_rest) * 2], dp=2),
        "memo": memo(
            f"Given: Rest (${hr_rest} \\times {sv_rest}$); Sprint (${hr_ex} \\times {sv_ex}$).",
            "Steps: $\\text{CO}_{\\text{rest}} = \\frac{\\text{HR}_1 \\cdot \\text{SV}_1}{1000}$, $\\text{CO}_{\\text{sprint}} = \\frac{\\text{HR}_2 \\cdot \\text{SV}_2}{1000}$, $\\Delta \\text{CO} = \\text{CO}_{\\text{sprint}} - \\text{CO}_{\\text{rest}}$.",
            f"Calculate: ${fmt_num(co_ex, 2)} - {fmt_num(co_rest, 2)}$.",
            f"Answer: ${fmt_num(co_ex - co_rest, 2)}\\text{{ dm}}^{{3}}\\cdot\\text{{min}}^{{-1}}$.",
        ),
    }


@bank.archetype("hard", "Cardiac Cycle and Output", EVAL, weight=2.5)
def hard_heart_rate_recovery_fitness(rng):
    hr_rest = rng.choice([58, 62, 65, 70])
    peak_a = rng.randint(145, 175)
    rec_a = hr_rest + rng.randint(2, 10)
    rec_b = peak_a - rng.randint(15, 30)
    return {
        "q": f"After $5\\text{{ minutes}}$ of intense exercise, Person A's heart rate drops from ${peak_a}$ to ${rec_a}\\text{{ bpm}}$ within $3\\text{{ minutes}}$, whereas Person B's drops from ${peak_a}$ to ${rec_b}\\text{{ bpm}}$ in the same $3\\text{{ minutes}}$. Which person has better cardiovascular fitness, and why?",
        "a": "Person A, because a faster heart-rate recovery back toward resting level indicates a stronger, more efficient heart.",
        "wrongs": [
            "Person B, because keeping a high heart rate longer burns more oxygen.",
            "Person B, because a slow recovery means higher stroke volume.",
            "Both have identical fitness because their peak heart rates were equal.",
            "Person A, because their heart stopped pumping during recovery.",
            "Neither; heart rate recovery is unrelated to cardiovascular fitness.",
            "Person B, because veins carry blood faster than arteries.",
        ],
        "memo": memo(
            f"Given: Person A recovered to ${rec_a}\\text{{ bpm}}$ vs Person B to ${rec_b}\\text{{ bpm}}$ in $3\\text{{ min}}$.",
            "Cardiovascular fitness indicator: Shorter recovery time after exercise reflects a stronger myocardium and larger stroke volume.",
            "Compare: Person A recovered much closer to resting HR.",
            "Answer: Person A has better cardiovascular fitness.",
        ),
    }


@bank.archetype("hard", "Blood Vessels", EVAL)
def hard_valve_failure_varicose_veins(rng):
    return {
        "q": "Why can damaged or weakened pocket valves in the leg veins lead to blood pooling (varicose veins), whereas arteries do not develop this problem?",
        "a": "Venous blood moves at low pressure against gravity and relies on skeletal muscle contractions and one-way valves; arterial blood is propelled by high ventricular pressure.",
        "wrongs": [
            "Arteries contain stronger pocket valves than veins.",
            "Veins pump blood using their own thick cardiac muscle.",
            "Arteries carry blood toward the heart from the feet.",
            "Capillaries block blood from entering arteries.",
            "Venous blood pressure is higher than aortic blood pressure.",
            "Red blood cells sink only in arteries.",
        ],
        "memo": memo(
            "Given: Valve failure in leg veins vs arteries.",
            "Haemodynamics: Veins carry low-pressure blood back to the heart against gravity using skeletal muscle pump + semilunar valves.",
            "Consequence: Faulty valves allow backflow and pooling in veins.",
            "Answer: Veins rely on low-pressure flow and one-way valves; arteries have high ventricular pressure.",
        ),
    }


@bank.archetype("hard", "Heart Chambers and Vessels", APP, visual=True)
def hard_hole_in_septum_effect(rng):
    return {
        "q": "A newborn has a small hole in the interventricular septum (septal defect). Predict the immediate physiological effect on blood leaving the aorta.",
        "a": "Oxygenated blood in the left ventricle mixes with deoxygenated blood from the right ventricle, lowering the oxygen saturation of blood pumped to the body.",
        "wrongs": [
            "Blood flows backwards from the aorta directly into the lungs without entering the heart.",
            "Oxygen concentration in the aorta increases above normal.",
            "The tricuspid valve opens into the aorta.",
            "Pulmonary veins stop carrying blood from the lungs.",
            "Red blood cells gain nuclei in the left ventricle.",
            "Blood pressure in the vena cava exceeds aortic pressure.",
        ],
        "memo": memo(
            "Given: Hole in the interventricular septum.",
            "Septum role: Separates oxygenated blood (left heart) from deoxygenated blood (right heart).",
            "Consequence: Mixing lowers oxygen content delivered to systemic tissues.",
            "Answer: Mixing lowers the oxygen saturation of blood pumped to the body.",
        ),
        "diagram": {"type": "heart_circulation_diagram", "title": "Heart Septum Separation"},
    }


if __name__ == "__main__":
    bank.save()
