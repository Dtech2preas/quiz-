"""Grade 10 Life Sciences — Plant and Animal Tissues and Organs (Paper 1, Term 2)."""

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
    filename="paper1_lifesci10_plant_animal_tissues_organs.json",
    prefix="lifesci10_tiss",
    topic_name="Plant and Animal Tissues and Organs",
    paper="Paper 1",
    term=2,
    default_seed=304,
)

# ---------------------------------------------------------------------------
# EASY (Knowing Science / Understanding Science)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Plant Tissues", KNOW)
def easy_plant_tissue_function(rng):
    tissues = [
        ("Meristematic tissue", "actively dividing unspecialised cells responsible for primary and secondary plant growth"),
        ("Parenchyma", "thin-walled living cells used for storage, photosynthesis (chlorenchyma), and gaseous exchange"),
        ("Collenchyma", "living cells with unevenly thickened corners providing flexible support in young stems"),
        ("Sclerenchyma", "dead cells with thick lignified walls (fibres and sclereids) providing rigid mechanical support"),
        ("Xylem", "transports water and dissolved mineral salts from roots to leaves and provides support"),
        ("Phloem", "transports dissolved organic food (sucrose) from leaves to other parts of the plant"),
        ("Epidermis", "outermost protective layer of cells covered by a waxy cuticle to reduce water loss"),
    ]
    ans, desc = rng.choice(tissues)
    wrongs = [t[0] for t in tissues if t[0] != ans]
    ctx = rng.choice(["Which plant tissue", "In botany, which tissue is characterised by the fact that it", "Which plant tissue matches this description:"])
    return {
        "q": f"{ctx} {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Description = {desc}.",
            "Plant tissues (CAPS Grade 10): Meristematic (growth) vs permanent (epidermis, parenchyma, collenchyma, sclerenchyma, xylem, phloem).",
            f"Match: {ans} matches the description.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("easy", "Animal Tissues", KNOW)
def easy_animal_tissue_function(rng):
    tissues = [
        ("Squamous epithelial tissue", "consists of a single thin flat layer of cells lining blood capillaries and alveoli for rapid diffusion"),
        ("Ciliated columnar epithelial tissue", "lines the trachea and sweeps mucus and trapped dust upwards"),
        ("Cardiac muscle tissue", "involuntary, branched, striated muscle found only in the walls of the heart"),
        ("Skeletal (striated) muscle tissue", "voluntary muscle attached to bones by tendons for body movement"),
        ("Smooth muscle tissue", "involuntary, spindle-shaped unstriated muscle in the walls of the gut and blood vessels"),
        ("Cartilage (connective tissue)", "flexible, shock-absorbing tissue with chondrocytes in lacunae at the ends of bones"),
        ("Nervous tissue (neurons)", "transmits electrical nerve impulses throughout the body"),
    ]
    ans, desc = rng.choice(tissues)
    wrongs = [t[0] for t in tissues if t[0] != ans]
    ctx = rng.choice(["Which animal tissue", "Identify the animal tissue that", "In mammalian histology, which tissue"])
    return {
        "q": f"{ctx} {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Function/structure = {desc}.",
            "Animal tissues: Epithelial (lining), Connective (bone, cartilage, blood, tendons), Muscle (skeletal, smooth, cardiac), Nervous.",
            f"Match: {ans}.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("easy", "Leaf Organ Anatomy", KNOW)
def easy_leaf_layers(rng):
    layers = [
        ("Waxy cuticle", "waterproof layer on the upper epidermis that reduces water loss by evaporation"),
        ("Palisade mesophyll", "tightly packed, elongated cells rich in chloroplasts beneath the upper epidermis for maximum light absorption"),
        ("Spongy mesophyll", "loosely packed cells with large intercellular air spaces for gaseous exchange ($\\text{CO}_2$ and $\\text{O}_2$)"),
        ("Guard cells and stomata", "pair of specialised epidermal cells that regulate the opening and closing of pores for gas exchange and transpiration"),
        ("Vascular bundle (vein)", "contains xylem and phloem to transport water in and sugars out of the leaf"),
    ]
    ans, desc = rng.choice(layers)
    wrongs = [l[0] for l in layers if l[0] != ans] + ["Root hair", "Casparian strip"]
    return {
        "q": f"In a dicotyledonous leaf cross-section, which structure is the {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Leaf structure role = {desc}.",
            "Leaf anatomy: Cuticle -> Upper epidermis -> Palisade -> Spongy mesophyll -> Lower epidermis with stomata.",
            f"Identify: {ans}.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("easy", "Xylem vs Phloem", UND)
def easy_xylem_vs_phloem_comparison(rng):
    ask_xylem = rng.choice([True, False])
    if ask_xylem:
        return {
            "q": "How are xylem vessels structurally adapted for water transport?",
            "a": "They are hollow dead cells with no cross-walls and walls thickened with lignin.",
            "wrongs": [
                "They are living cells with sieve plates and companion cells.",
                "They contain numerous chloroplasts to pump water upwards.",
                "They transport sucrose bidirectionally through cytoplasm.",
                "They have thin unlignified cellulose walls that collapse easily.",
                "They are filled with haemoglobin.",
                "They lack pits in their side walls.",
            ],
            "memo": memo(
                "Given: Structure of xylem vessels.",
                "Xylem adaptations: Dead hollow tubes, no end walls, lignified walls (prevents collapse under tension).",
                "Compare: Phloem has living sieve tubes and companion cells.",
                "Answer: Hollow dead cells with no cross-walls and lignified walls.",
            ),
        }
    return {
        "q": "Why do phloem sieve-tube elements require adjacent companion cells?",
        "a": "Sieve-tube elements lack nuclei and many organelles, so companion cells supply ATP and metabolic support for translocation.",
        "wrongs": [
            "Companion cells carry water from the roots to the leaves.",
            "Companion cells deposit thick lignin rings inside sieve tubes.",
            "Sieve-tube elements are dead and hollow like xylem.",
            "Companion cells open and close stomata on the stem.",
            "Companion cells store starch permanently without transporting it.",
            "Sieve tubes transport only mineral ions upwards.",
        ],
        "memo": memo(
            "Given: Phloem sieve tubes and companion cells.",
            "Phloem structure: Living cells with perforated sieve plates; companion cells have nuclei and many mitochondria.",
            "Explain: Companion cells provide energy (ATP) for sucrose loading/translocation.",
            "Answer: Companion cells supply ATP and metabolic support.",
        ),
    }


@bank.archetype("easy", "Leaf Organ Anatomy", KNOW, weight=4.0)
def easy_leaf_palisade_cell_count(rng):
    rows = rng.randint(2, 6)
    cols = rng.randint(12, 45)
    tot = rows * cols
    thick_um = rng.randint(18, 45)
    if rng.choice([True, False]):
        return {
            "q": f"In a dicot leaf cross-section, the palisade mesophyll has ${rows}$ layers of cells, with ${cols}$ cells visible per layer across the field of view. How many palisade cells are visible in total?",
            "a": f"${tot}$",
            "wrongs": numeric_distractors(tot, "", rng, extras=[rows + cols, cols - rows, tot * 2, tot // 2, tot + cols], dp=0),
            "memo": memo(
                f"Given: ${rows}$ layers $\\times {cols}$ cells per layer.",
                "Formula: $\\text{Total cells} = \\text{Layers} \\times \\text{Cells per layer}$.",
                f"Calculate: ${rows} \\times {cols}$.",
                f"Answer: ${tot}$ cells.",
            ),
        }
    tot_thick = rows * thick_um
    tissue = rng.choice(["palisade mesophyll", "spongy mesophyll", "cortical parenchyma"])
    return {
        "q": f"A {tissue} region is ${rows}$ cell layers thick, with each cell averaging ${thick_um}\\text{{ }}\\mu\\text{{m}}$ in thickness. Calculate the total thickness of this tissue region in $\\mu\\text{{m}}$.",
        "a": fmt_qty(tot_thick, "μm", dp=0),
        "wrongs": numeric_distractors(tot_thick, "μm", rng, extras=[rows + thick_um, thick_um / rows, tot_thick * 2, tot_thick / 2.0], dp=0),
        "memo": memo(
            f"Given: ${rows}$ layers $\\times {thick_um}\\text{{ }}\\mu\\text{{m}}$ per layer.",
            "Formula: $\\text{Total thickness} = \\text{Layers} \\times \\text{Cell thickness}$.",
            f"Calculate: ${rows} \\times {thick_um}$.",
            f"Answer: ${tot_thick}\\text{{ }}\\mu\\text{{m}}$.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Understanding Science / Applying Scientific Knowledge)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Leaf Organ Anatomy", APP, weight=3.5)
def med_stomatal_density_calc(rng):
    area = rng.choice([0.2, 0.25, 0.4, 0.5, 0.8, 1.0, 1.25, 2.0])
    count = rng.randint(15, 160)
    density = count / area
    leaf_side = rng.choice(["lower epidermis", "upper epidermis"])
    return {
        "q": f"A learner counts ${count}$ stomata on the {leaf_side} of a leaf within a microscope field of view of area ${fmt_num(area)}\\text{{ mm}}^{{2}}$. Calculate the stomatal density in $\\text{{stomata}}\\cdot\\text{{mm}}^{{-2}}$.",
        "a": fmt_qty(density, "stomata\\cdot mm^{-2}", dp=1),
        "wrongs": numeric_distractors(density, "stomata\\cdot mm^{-2}", rng, extras=[count * area, area / count, density * 2, density / 2.0], dp=1),
        "memo": memo(
            f"Given: Stomata count $= {count}$, area $= {fmt_num(area)}\\text{{ mm}}^{{2}}$.",
            "Formula: $\\text{Stomatal density} = \\frac{\\text{Number of stomata}}{\\text{Area (mm}^2\\text{)}}$.",
            f"Substitute: $\\frac{{{count}}}{{{fmt_num(area)}}}$.",
            f"Answer: ${fmt_num(density, 1)}\\text{{ stomata}}\\cdot\\text{{mm}}^{{-2}}$.",
        ),
    }


@bank.archetype("medium", "Animal Tissues", APP, weight=3.0)
def med_blood_cell_ratio_or_count(rng):
    rbc_mil = rng.choice([4.5, 4.8, 5.0, 5.2, 5.5, 6.0])
    wbc_thou = rng.choice([5.0, 6.0, 8.0, 10.0, 12.0])
    ratio = (rbc_mil * 1e6) / (wbc_thou * 1e3)
    return {
        "q": f"A blood sample contains ${fmt_num(rbc_mil, 1)} \\times 10^{{6}}$ red blood cells and ${fmt_num(wbc_thou, 1)} \\times 10^{{3}}$ white blood cells per $\\text{{mm}}^{{3}}$. Approximately how many red blood cells are present for every $1$ white blood cell?",
        "a": f"${int(round(ratio))}$",
        "wrongs": numeric_distractors(round(ratio), "", rng, extras=[round(ratio / 10), round(ratio * 10), round(ratio * 2), round(ratio / 2.0), round(rbc_mil / wbc_thou, 1)], dp=0),
        "memo": memo(
            f"Given: $\\text{{RBC}} = {fmt_num(rbc_mil, 1)} \\times 10^{{6}}$, $\\text{{WBC}} = {fmt_num(wbc_thou, 1)} \\times 10^{{3}}$.",
            "Formula: $\\text{Ratio} = \\frac{\\text{RBC}}{\\text{WBC}}$.",
            f"Substitute: $\\frac{{{fmt_num(rbc_mil, 1)} \\times 10^{{6}}}}{{{fmt_num(wbc_thou, 1)} \\times 10^{{3}}}}$.",
            f"Answer: ${int(round(ratio))}$ red blood cells per white blood cell.",
        ),
    }


@bank.archetype("medium", "Plant Tissues", UND)
def med_collenchyma_vs_sclerenchyma(rng):
    return {
        "q": "Why is collenchyma rather than sclerenchyma found just beneath the epidermis of young, growing herbaceous stems?",
        "a": "Collenchyma cells are living and flexible, allowing the stem to grow and bend without snapping.",
        "wrongs": [
            "Collenchyma cells are dead and lignified, preventing any stem growth.",
            "Sclerenchyma cells carry out photosynthesis more rapidly.",
            "Collenchyma transports water faster than xylem.",
            "Sclerenchyma cells have no cell walls.",
            "Collenchyma is waterproof and blocks all gas exchange.",
            "Sclerenchyma only occurs in animal tendons.",
        ],
        "memo": memo(
            "Given: Comparing collenchyma vs sclerenchyma in young stems.",
            "Structure-function: Collenchyma (living, cellulose thickenings at corners) allows elongation; sclerenchyma (dead, lignified) is rigid.",
            "Apply: Growing stems need flexible support.",
            "Answer: Collenchyma cells are living and flexible.",
        ),
    }


@bank.archetype("medium", "Animal Tissues", UND)
def med_tendons_ligaments_connective(rng):
    return {
        "q": "Explain why tendons (attaching muscle to bone) and ligaments (joining bone to bone) are classified as dense connective tissues.",
        "a": "They consist of tightly packed collagen fibres (with fibroblasts) embedded in an extracellular matrix that withstands high tensile forces.",
        "wrongs": [
            "They are composed of voluntary striated muscle cells that contract.",
            "They contain chloroplasts for energy storage.",
            "They are single-layered squamous epithelial sheets.",
            "They conduct electrical nerve impulses directly.",
            "They are hollow dead tubes thickened with lignin.",
            "They produce red blood cells in the matrix.",
        ],
        "memo": memo(
            "Given: Tendons and ligaments as connective tissues.",
            "Connective tissue feature: Cells scattered in a non-living extracellular matrix rich in protein fibres.",
            "Apply: Collagen fibres provide high tensile strength.",
            "Answer: Tightly packed collagen fibres in an extracellular matrix.",
        ),
    }


@bank.archetype("medium", "Leaf Organ Anatomy", APP, weight=2.5)
def med_total_stomata_on_leaf_area(rng):
    density = rng.randint(40, 220)
    leaf_area_cm2 = rng.randint(8, 35)
    # 1 cm^2 = 100 mm^2
    leaf_area_mm2 = leaf_area_cm2 * 100
    tot = density * leaf_area_mm2
    return {
        "q": f"A dicot leaf has a lower-surface area of ${leaf_area_cm2}\\text{{ cm}}^{{2}}$ ($1\\text{{ cm}}^{{2}} = 100\\text{{ mm}}^{{2}}$) and an average stomatal density of ${density}\\text{{ stomata}}\\cdot\\text{{mm}}^{{-2}}$. Estimate the total number of stomata on the lower surface.",
        "a": f"${tot}$",
        "wrongs": numeric_distractors(tot, "", rng, extras=[density * leaf_area_cm2, density * leaf_area_cm2 * 10, tot * 2, tot / 2.0, tot / 10.0], dp=0),
        "memo": memo(
            f"Given: Area $= {leaf_area_cm2}\\text{{ cm}}^{{2}} = {leaf_area_mm2}\\text{{ mm}}^{{2}}$, density $= {density}\\text{{ mm}}^{{-2}}$.",
            "Formula: $\\text{Total stomata} = \\text{Density} \\times \\text{Area (mm}^2\\text{)}$.",
            f"Substitute: ${density} \\times {leaf_area_mm2}$.",
            f"Answer: ${tot}$ stomata.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Applying Scientific Knowledge / Evaluating, Analysing & Synthesising)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Leaf Organ Anatomy", EVAL, weight=3.0)
def hard_upper_vs_lower_stomata_ratio(rng):
    lower_d = rng.randint(120, 320)
    upper_d = rng.choice([0, 10, 15, 20, 30, 40])
    plant_env = rng.choice(["terrestrial mesophyte", "semi-arid shrub", "broad-leaved garden plant"])
    return {
        "q": f"A {plant_env} has ${upper_d}\\text{{ stomata}}\\cdot\\text{{mm}}^{{-2}}$ on its upper epidermis and ${lower_d}\\text{{ stomata}}\\cdot\\text{{mm}}^{{-2}}$ on its lower epidermis. Explain the ecological advantage of this distribution.",
        "a": "Having far more stomata on the cooler, shaded lower surface reduces excessive water loss by transpiration while still allowing gas exchange.",
        "wrongs": [
            "Having fewer stomata on the upper surface prevents sunlight from entering the palisade cells.",
            "Lower stomata absorb liquid rainwater directly into the xylem.",
            "Upper stomata are blocked by lignin to stop photosynthesis.",
            "Stomata on the lower surface release nitrogen gas into the soil.",
            "This arrangement stops carbon dioxide from entering the spongy mesophyll.",
            "Lower stomata only open at night in all terrestrial plants.",
        ],
        "memo": memo(
            f"Given: Upper $= {upper_d}\\text{{ mm}}^{{-2}}$, Lower $= {lower_d}\\text{{ mm}}^{{-2}}$ in a {plant_env}.",
            "Adaptation: The upper surface receives direct sunlight and heats up faster; placing stomata underneath minimises evaporation.",
            "Evaluate: Balances $\\text{CO}_2$ uptake with water conservation.",
            "Answer: Reduces excessive transpiration while allowing gas exchange.",
        ),
    }


@bank.archetype("hard", "Animal Tissues", EVAL, weight=2.5)
def hard_rbc_and_stem_cell_analysis(rng):
    cases = [
        (
            "Mature mammalian red blood cells (erythrocytes) lack a nucleus and mitochondria. How do these two features adapt them for oxygen transport?",
            "Lacking a nucleus creates a biconcave shape with more room for haemoglobin; lacking mitochondria prevents them from consuming the oxygen they carry.",
            [
                "Lacking a nucleus allows red blood cells to divide rapidly by mitosis in the blood.",
                "Lacking mitochondria allows them to photosynthesise in capillaries.",
                "Lacking a nucleus makes them rigid so they cannot bend through capillaries.",
                "They carry oxygen inside their mitochondria instead of haemoglobin.",
                "Lacking a nucleus turns them into white blood cells.",
                "They absorb oxygen from the stomach instead of the lungs.",
            ],
        ),
        (
            "Why are embryonic stem cells medically valuable compared to fully differentiated adult nerve or muscle cells?",
            "Embryonic stem cells are unspecialised and pluripotent, capable of dividing and differentiating into many specialised tissue types to repair damaged organs.",
            [
                "Embryonic stem cells have no DNA and therefore cannot be rejected.",
                "Adult nerve cells divide much faster by mitosis than embryonic stem cells.",
                "Embryonic stem cells are dead cells like sclerenchyma.",
                "Embryonic stem cells contain chloroplasts that produce glucose.",
                "Differentiated muscle cells can easily turn back into bone cells without stem cells.",
                "Stem cells replace haemoglobin directly without bone marrow.",
            ],
        ),
    ]
    q_txt, a_txt, wrongs = rng.choice(cases)
    return {
        "q": q_txt,
        "a": a_txt,
        "wrongs": wrongs,
        "memo": memo(
            "Concept: Cell differentiation and specialised animal tissue adaptations.",
            "Principle: Specialisation sacrifices general features (like nuclei in RBCs) to maximise a specific physiological function.",
            f"Explain: {a_txt}",
            f"Answer: {a_txt}",
        ),
    }


@bank.archetype("hard", "Leaf Organ Anatomy", APP, weight=3.0)
def hard_leaf_transpiration_stomata_area(rng):
    n_stomata = rng.randint(50, 200)
    pore_um2 = rng.choice([20, 25, 30, 40, 50, 60, 80, 100])
    # 1 mm^2 = 1e6 um^2; given 1 mm^2 leaf area, calculate % of surface area occupied by open pores
    pore_total_um2 = n_stomata * pore_um2
    pct_area = (pore_total_um2 / 1_000_000.0) * 100.0
    return {
        "q": f"On $1\\text{{ mm}}^{{2}}$ ($= 1\\,000\\,000\\text{{ }}\\mu\\text{{m}}^{{2}}$) of leaf epidermis, there are ${n_stomata}$ open stomata, each with a pore area of ${pore_um2}\\text{{ }}\\mu\\text{{m}}^{{2}}$. Calculate the percentage of the epidermis area occupied by open stomatal pores.",
        "a": f"${fmt_num(pct_area, 2)}\\%$",
        "wrongs": [
            f"${fmt_num(pct_area * 10, 2)}\\%$",
            f"${fmt_num(pct_area / 10.0, 3)}\\%$",
            f"${fmt_num(pct_area * 2, 2)}\\%$",
            f"${fmt_num(pct_area / 2.0, 2)}\\%$",
            f"${fmt_num(100.0 - pct_area, 2)}\\%$",
            f"${fmt_num(pct_area * 100, 1)}\\%$",
        ],
        "memo": memo(
            f"Given: ${n_stomata}$ stomata $\\times {pore_um2}\\text{{ }}\\mu\\text{{m}}^{{2}}$ in $1\\,000\\,000\\text{{ }}\\mu\\text{{m}}^{{2}}$.",
            "Formula: $\\%\\text{ area} = \\frac{N \\times A_{\\text{pore}}}{1\\,000\\,000} \\times 100\\%$.",
            f"Substitute: $\\frac{{{pore_total_um2}}}{{1\\,000\\,000}} \\times 100\\%$.",
            f"Answer: ${fmt_num(pct_area, 2)}\\%$.",
        ),
    }


@bank.archetype("hard", "Plant Tissues", EVAL)
def hard_ring_barking_girdling(rng):
    tree = rng.choice(["apple tree", "eucalyptus tree", "oak tree", "jacaranda tree"])
    art = "an" if tree.startswith(("apple", "oak")) else "a"
    return {
        "q": f"A gardener accidentally removes a complete ring of bark (down to the outer phloem, leaving the central xylem intact) around the trunk of {art} {tree}. Why do the leaves remain green for several weeks before the entire tree eventually dies?",
        "a": "Xylem still transports water and minerals up to the leaves, but phloem is severed so sugars cannot reach the roots; the roots starve and die, halting water uptake.",
        "wrongs": [
            "Phloem still carries water up to the leaves while xylem carries food down.",
            "Leaves immediately wilt within minutes because xylem is on the outside of the bark.",
            "The tree dies because oxygen cannot enter through the bark for photosynthesis.",
            "Companion cells turn into cork and block the stomata.",
            "Water evaporates from the roots into the soil.",
            "Sclerenchyma cells dissolve and poison the leaves.",
        ],
        "memo": memo(
            f"Given: Ring-barking removes outer phloem while leaving inner xylem intact on {art} {tree}.",
            "Vascular layout: Phloem lies near the bark (outside); xylem lies deeper toward the wood.",
            "Consequence: Water continues upward initially, but root starvation eventually kills the tree.",
            "Answer: Xylem still supplies water initially, but severed phloem starves the roots.",
        ),
    }


if __name__ == "__main__":
    bank.save()
