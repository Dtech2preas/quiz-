"""Grade 10 Life Sciences — Support and Transport in Plants and Animals (Paper 1, Term 2)."""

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
    filename="paper1_lifesci10_support_transport_plants_animals.json",
    prefix="lifesci10_supp",
    topic_name="Support and Transport in Plants and Animals",
    paper="Paper 1",
    term=2,
    default_seed=305,
)

# ---------------------------------------------------------------------------
# EASY (Knowing Science / Understanding Science)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Transpiration and Water Uptake", KNOW)
def easy_root_hair_and_transpiration_terms(rng):
    terms = [
        ("Transpiration", "loss of water vapour from the aerial parts of a plant, mainly through stomata in the leaves"),
        ("Guttation", "exudation of liquid water droplets from hydathodes at leaf margins under high root pressure and high humidity"),
        ("Wilting", "loss of turgor pressure in plant cells when water loss exceeds water uptake"),
        ("Root hair", "unicellular epidermal outgrowth that increases surface area for water absorption by osmosis"),
        ("Casparian strip", "waterproof suberin band in the endodermis that forces water through the cytoplasm before entering root xylem"),
    ]
    ans, desc = rng.choice(terms)
    wrongs = [t[0] for t in terms if t[0] != ans] + ["Translocation", "Plasmolysis"]
    ctx = rng.choice(["Which biological term describes the", "Identify the plant transport process or structure defined as", "In plant physiology, what is the"])
    return {
        "q": f"{ctx} {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Definition = {desc}.",
            "Plant water transport terminology (CAPS Grade 10).",
            f"Match: {ans}.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("easy", "Human Skeleton", KNOW)
def easy_axial_vs_appendicular_skeleton(rng):
    axial = ["skull (cranium)", "vertebral column (spine)", "rib cage (ribs and sternum)"]
    appendic = ["pectoral girdle (clavicle and scapula)", "pelvic girdle", "humerus and radius/ulna", "femur and tibia/fibula", "carpals and metacarpals", "tarsals and metatarsals"]
    ask_axial = rng.choice([True, False])
    if ask_axial:
        ans = rng.choice(axial)
        wrongs = rng.sample(appendic, 6)
        return {
            "q": f"Which of the listed structures belongs to the axial skeleton of a human: {', '.join(wrongs + [ans])}?",
            "a": ans.capitalize(),
            "wrongs": [w.capitalize() for w in wrongs],
            "memo": memo(
                "Concept: Axial skeleton forms the central vertical axis (skull, vertebral column, rib cage).",
                "Appendicular skeleton comprises the girdles and limb bones.",
                f"Identify: {ans.capitalize()} is part of the axial skeleton.",
                f"Answer: {ans.capitalize()}.",
            ),
        }
    ans = rng.choice(appendic)
    wrongs = [a.capitalize() for a in axial] + ["Thoracic vertebrae", "Sacrum and coccyx", "Hyoid bone"]
    return {
        "q": f"Identify the bone or girdle that forms part of the human appendicular skeleton: {', '.join(wrongs + [ans])}.",
        "a": ans.capitalize(),
        "wrongs": wrongs[:6],
        "memo": memo(
            "Concept: Appendicular skeleton includes pectoral/pelvic girdles and upper/lower limb bones.",
            "Axial skeleton includes skull, spine, and rib cage.",
            f"Identify: {ans.capitalize()} belongs to the appendicular skeleton.",
            f"Answer: {ans.capitalize()}.",
        ),
    }


@bank.archetype("easy", "Joints and Muscles", KNOW)
def easy_synovial_joints_and_antagonistic(rng):
    joints = [
        ("Hinge joint (e.g. elbow or knee)", "allows movement in one plane only (flexion and extension)"),
        ("Ball-and-socket joint (e.g. shoulder or hip)", "allows rotational movement in all planes"),
        ("Pivot joint (e.g. atlas-axis in the neck)", "allows rotation around a single central axis"),
        ("Gliding joint (e.g. between carpals in the wrist)", "allows flat bone surfaces to slide smoothly over one another"),
    ]
    ans, desc = rng.choice(joints)
    wrongs = [j[0] for j in joints if j[0] != ans] + ["Fixed fibrous suture (skull)", "Cartilaginous symphysis", "Ligamentous band"]
    return {
        "q": f"Which type of synovial joint {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Joint movement = {desc}.",
            "Synovial joint types: Hinge (1 plane), Ball-and-socket (all planes), Pivot (rotation), Gliding (sliding).",
            f"Match: {ans}.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("easy", "Transpiration and Water Uptake", UND, weight=3.5)
def easy_potometer_distance_calc(rng):
    d_mm = rng.randint(12, 120)
    t_min = rng.choice([2, 3, 4, 5, 6, 8, 10, 12, 15, 20])
    rate = d_mm / t_min
    cond = rng.choice(["bright light", "gentle breeze", "warm room", "shaded bench", "humid air"])
    return {
        "q": f"In a potometer experiment under {cond}, an air bubble moves ${d_mm}\\text{{ mm}}$ along the capillary tube in ${t_min}\\text{{ minutes}}$. Calculate the rate of water uptake in $\\text{{mm}}\\cdot\\text{{min}}^{{-1}}$.",
        "a": fmt_qty(rate, "mm\\cdot min^{-1}", dp=2),
        "wrongs": numeric_distractors(rate, "mm\\cdot min^{-1}", rng, extras=[d_mm * t_min, t_min / d_mm, rate * 2, rate / 2.0], dp=2),
        "memo": memo(
            f"Given: Distance $= {d_mm}\\text{{ mm}}$, time $= {t_min}\\text{{ min}}$.",
            "Formula: $\\text{Rate} = \\frac{\\text{Distance}}{\\text{Time}}$.",
            f"Substitute: $\\frac{{{d_mm}}}{{{t_min}}}$.",
            f"Answer: ${fmt_num(rate, 2)}\\text{{ mm}}\\cdot\\text{{min}}^{{-1}}$.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Understanding Science / Applying Scientific Knowledge)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Transpiration and Water Uptake", APP, weight=3.5)
def med_potometer_volume_rate(rng):
    # Capillary radius or cross-sectional area A (mm^2) * distance d (mm) = volume (mm^3) -> / 1000 for cm^3
    area_mm2 = rng.choice([0.5, 1.0, 1.5, 2.0, 2.5, 4.0])
    d_mm = rng.randint(20, 150)
    t_min = rng.choice([5, 10, 15, 20, 30])
    vol_mm3 = area_mm2 * d_mm
    rate_mm3_min = vol_mm3 / t_min
    return {
        "q": f"A potometer capillary tube has a cross-sectional area of ${fmt_num(area_mm2, 1)}\\text{{ mm}}^{{2}}$. The air bubble moves ${d_mm}\\text{{ mm}}$ in ${t_min}\\text{{ minutes}}$. Calculate the volume rate of transpiration in $\\text{{mm}}^{{3}}\\cdot\\text{{min}}^{{-1}}$.",
        "a": fmt_qty(rate_mm3_min, "mm^{3}\\cdot min^{-1}", dp=2),
        "wrongs": numeric_distractors(rate_mm3_min, "mm^{3}\\cdot min^{-1}", rng, extras=[d_mm / t_min, vol_mm3, rate_mm3_min * 2, rate_mm3_min / 2.0], dp=2),
        "memo": memo(
            f"Given: Area $= {fmt_num(area_mm2, 1)}\\text{{ mm}}^{{2}}$, $d = {d_mm}\\text{{ mm}}$, $t = {t_min}\\text{{ min}}$.",
            "Formulas: $\\text{Volume} = A \\times d$, $\\text{Rate} = \\frac{\\text{Volume}}{t}$.",
            f"Calculate: $V = {fmt_num(vol_mm3, 1)}\\text{{ mm}}^{{3}}$, $\\text{{Rate}} = \\frac{{{fmt_num(vol_mm3, 1)}}}{{{t_min}}}$.",
            f"Answer: ${fmt_num(rate_mm3_min, 2)}\\text{{ mm}}^{{3}}\\cdot\\text{{min}}^{{-1}}$.",
        ),
    }


@bank.archetype("medium", "Transpiration and Water Uptake", UND, weight=2.5)
def med_environmental_factors_transpiration(rng):
    factors = [
        ("increasing wind speed across the leaf surface", "increases", "Wind blows away the humid boundary layer of water vapour around stomata, steepening the diffusion gradient."),
        ("increasing relative atmospheric humidity", "decreases", "High humidity reduces the water-vapour concentration gradient between inside the leaf and outside air."),
        ("increasing light intensity (from dark to bright sunlight)", "increases", "Light stimulates stomata to open wider for $\\text{CO}_2$ uptake, allowing more water vapour to escape."),
        ("increasing ambient temperature", "increases", "Higher temperature increases kinetic energy of water molecules, speeding up evaporation and diffusion."),
    ]
    fac, direction, why = rng.choice(factors)
    return {
        "q": f"How does {fac} affect the rate of transpiration in a leafy shoot, and why?",
        "a": f"Transpiration rate {direction}: {why}",
        "wrongs": [
            f"Transpiration rate {'decreases' if direction == 'increases' else 'increases'}: {why}",
            "Transpiration rate remains unchanged because xylem vessels are dead.",
            "Transpiration stops completely because stomata close permanently.",
            "Transpiration reverses so water enters through stomata.",
            "Transpiration rate drops to zero under all conditions.",
            "Transpiration rate depends only on root pressure, not leaf environment.",
        ],
        "memo": memo(
            f"Given: Environmental change = {fac}.",
            "Transpiration physics: Rate depends on stomatal aperture and the water-vapour concentration gradient.",
            f"Explain: {why}",
            f"Answer: Transpiration rate {direction}.",
        ),
    }


@bank.archetype("medium", "Joints and Muscles", UND)
def med_antagonistic_biceps_triceps(rng):
    flex = rng.choice([True, False])
    if flex:
        return {
            "q": "When a person bends (flexes) their arm at the elbow to lift a weight, how do the biceps and triceps muscles act as an antagonistic pair?",
            "a": "The biceps contracts and shortens (pulling the radius up) while the triceps relaxes and lengthens.",
            "wrongs": [
                "Both the biceps and triceps contract simultaneously to lift the forearm.",
                "The triceps contracts and pushes the forearm upward while the biceps relaxes.",
                "The biceps pushes the ulna downward while the triceps contracts.",
                "Both muscles relax and tendons pull the bone by themselves.",
                "Ligaments contract to bend the elbow joint.",
                "Cartilage contracts to pull the humerus.",
            ],
            "memo": memo(
                "Given: Flexion (bending) of the elbow joint.",
                "Antagonistic muscle principle: Muscles can only pull (never push), so opposing muscles work in pairs.",
                "Apply: Biceps (flexor) contracts; triceps (extensor) relaxes.",
                "Answer: Biceps contracts while triceps relaxes.",
            ),
        }
    return {
        "q": "When a person straightens (extends) their arm at the elbow, what happens to the triceps and biceps muscles?",
        "a": "The triceps contracts while the biceps relaxes.",
        "wrongs": [
            "The biceps contracts while the triceps relaxes.",
            "Both biceps and triceps contract at the same time.",
            "The triceps pushes the forearm straight without contracting.",
            "Both biceps and triceps relax completely.",
            "Tendons stretch permanently to straighten the joint.",
            "The humerus bends at the elbow.",
        ],
        "memo": memo(
            "Given: Extension (straightening) of the elbow joint.",
            "Antagonistic muscle principle: Triceps is the extensor; biceps is the flexor.",
            "Apply: Triceps contracts; biceps relaxes.",
            "Answer: Triceps contracts while biceps relaxes.",
        ),
    }


@bank.archetype("medium", "Skeletal and Joint Disorders", APP, weight=2.5)
def med_bone_and_joint_disorders(rng):
    disorders = [
        ("Rickets", "Vitamin D and calcium deficiency in children, causing soft, bowed leg bones"),
        ("Osteoporosis", "loss of bone mineral density in older adults, making bones porous and brittle"),
        ("Arthritis", "inflammation and degeneration of cartilage in synovial joints, causing pain and stiffness"),
    ]
    ans, desc = rng.choice(disorders)
    wrongs = [d[0] for d in disorders if d[0] != ans] + ["Scurvy", "Anaemia", "Goitre", "Kwashiorkor"]
    return {
        "q": f"Which skeletal disorder is characterised by {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Condition = {desc}.",
            "Skeletal disorders (CAPS Grade 10): Rickets (children, Vit D/Ca), Osteoporosis (brittle porous bone), Arthritis (joint inflammation).",
            f"Match: {ans}.",
            f"Answer: {ans}.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Applying Scientific Knowledge / Evaluating, Analysing & Synthesising)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Transpiration and Water Uptake", EVAL, weight=3.5)
def hard_potometer_condition_comparison(rng):
    r_ctrl = rng.randint(8, 22)
    r_fan = r_ctrl + rng.randint(10, 25)
    r_bag = max(1, r_ctrl - rng.randint(4, r_ctrl - 2))
    pct_inc = ((r_fan - r_ctrl) / r_ctrl) * 100.0
    return {
        "q": f"A leafy twig in a potometer transpires at ${r_ctrl}\\text{{ mm}}\\cdot\\text{{min}}^{{-1}}$ in still air, ${r_fan}\\text{{ mm}}\\cdot\\text{{min}}^{{-1}}$ in front of a fan, and ${r_bag}\\text{{ mm}}\\cdot\\text{{min}}^{{-1}}$ inside a clear plastic bag. Calculate the percentage increase in transpiration rate caused by the fan compared to still air.",
        "a": f"${fmt_num(pct_inc, 1)}\\%$",
        "wrongs": [
            f"${fmt_num(((r_fan - r_ctrl) / r_fan) * 100.0, 1)}\\%$",
            f"${fmt_num(r_fan - r_ctrl, 1)}\\%$",
            f"${fmt_num(pct_inc / 2.0, 1)}\\%$",
            f"${fmt_num(pct_inc * 2.0, 1)}\\%$",
            f"${fmt_num(((r_ctrl - r_bag) / r_ctrl) * 100.0, 1)}\\%$",
            f"${fmt_num(pct_inc + 10.0, 1)}\\%$",
        ],
        "memo": memo(
            f"Given: Still air $= {r_ctrl}$, Fan $= {r_fan}\\text{{ mm}}\\cdot\\text{{min}}^{{-1}}$.",
            "Formula: $\\%\\text{ increase} = \\frac{R_{\\text{fan}} - R_{\\text{ctrl}}}{R_{\\text{ctrl}}} \\times 100\\%$.",
            f"Substitute: $\\frac{{{r_fan} - {r_ctrl}}}{{{r_ctrl}}} \\times 100\\%$.",
            f"Answer: ${fmt_num(pct_inc, 1)}\\%$.",
        ),
    }


@bank.archetype("hard", "Transpiration and Water Uptake", EVAL, weight=2.5)
def hard_vaseline_leaf_surface_experiment(rng):
    cases = [
        (
            "vaseline (petroleum jelly) is smeared only on the LOWER epidermis of a terrestrial dicot leaf",
            "Transpiration drops drastically because most stomata are located on the lower epidermis.",
            [
                "Transpiration increases because vaseline heats the leaf.",
                "Transpiration stays the same because all stomata are on the upper epidermis.",
                "Xylem vessels immediately fill with vaseline.",
                "Photosynthesis doubles because no water escapes.",
                "The leaf absorbs water vapour from the vaseline.",
                "Guard cells divide rapidly by mitosis.",
            ],
        ),
        (
            "the leafy shoot in a potometer is cut underwater before inserting it into the apparatus",
            "To prevent air bubbles from entering the xylem vessels and breaking the continuous water column (transpiration pull).",
            [
                "To wash chlorophyll out of the stem.",
                "To make the stem swell by mitosis.",
                "To dissolve the Casparian strip.",
                "To cool the leaves below freezing.",
                "To force phloem sap out of the cut.",
                "To increase the air humidity inside xylem vessels.",
            ],
        ),
    ]
    proc, ans, wrongs = rng.choice(cases)
    return {
        "q": f"In a plant-transport practical, {proc}. What is the outcome or scientific reason for this?",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Given: Practical procedure = {proc}.",
            "Cohesion-tension theory & stomatal distribution: Water moves as an unbroken column in xylem; stomata are mostly on the lower epidermis.",
            f"Evaluate: {ans}",
            f"Answer: {ans}",
        ),
    }


@bank.archetype("hard", "Human Skeleton", APP, weight=2.5)
def hard_human_bone_count_fractions(rng):
    # Total adult bones = 206; axial = 80, appendicular = 126
    part = rng.choice([("axial skeleton", 80), ("appendicular skeleton", 126)])
    name, count = part
    pct = (count / 206.0) * 100.0
    return {
        "q": f"An adult human skeleton consists of $206$ bones, of which ${count}$ belong to the {name}. Approximately what percentage of all human bones are in the {name}?",
        "a": f"${fmt_num(pct, 1)}\\%$",
        "wrongs": [
            f"${fmt_num(100.0 - pct, 1)}\\%$",
            f"${fmt_num(pct / 2.0, 1)}\\%$",
            f"${fmt_num(min(99.0, pct * 1.3), 1)}\\%$",
            f"${fmt_num(max(1.0, pct - 15.0), 1)}\\%$",
            f"${fmt_num(count / 2.0, 1)}\\%$",
            f"$50.0\\%$",
        ],
        "memo": memo(
            f"Given: {name.capitalize()} $= {count}$ bones out of $206$ total bones.",
            "Formula: $\\% = \\frac{\\text{Part}}{\\text{Total}} \\times 100\\%$.",
            f"Substitute: $\\frac{{{count}}}{{206}} \\times 100\\%$.",
            f"Answer: ${fmt_num(pct, 1)}\\%$.",
        ),
    }


@bank.archetype("hard", "Joints and Muscles", EVAL)
def hard_lever_and_cartilage_damage(rng):
    cases = [
        (
            "articular cartilage at the ends of bones in a knee joint wears away",
            "Bone surfaces rub directly against each other, increasing friction and causing severe pain and stiffness (osteoarthritis).",
            [
                "The femur and tibia fuse instantly into a single muscle.",
                "Synovial fluid turns into solid lignin.",
                "Red blood cell production in the cartilage stops.",
                "The patella moves to the shoulder girdle.",
                "Tendons convert into ligaments.",
                "The joint becomes more flexible with less friction.",
            ],
        ),
        (
            "a ligament in the ankle joint is severely torn (sprained)",
            "Joint stability is compromised because ligaments connect bone to bone and prevent excessive movement or dislocation.",
            [
                "Muscles can no longer attach to bones because ligaments connect muscle to bone.",
                "The ankle bones dissolve due to lack of calcium.",
                "Blood supply to the heart stops immediately.",
                "Cartilage turns into striated muscle.",
                "Synovial fluid leaks into the lungs.",
                "The tibia grows longer than the fibula.",
            ],
        ),
    ]
    cond, ans, wrongs = rng.choice(cases)
    return {
        "q": f"Predict the physiological consequence when {cond}.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Given: Damage = {cond}.",
            "Joint structure: Articular cartilage reduces friction; ligaments bind bone to bone for stability; tendons bind muscle to bone.",
            f"Conclude: {ans}",
            f"Answer: {ans}",
        ),
    }


if __name__ == "__main__":
    bank.save()
