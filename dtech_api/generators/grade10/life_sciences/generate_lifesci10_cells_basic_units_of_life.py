"""Grade 10 Life Sciences — Cells: Basic Units of Life (Paper 1, Term 1)."""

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
    filename="paper1_lifesci10_cells_basic_units_of_life.json",
    prefix="lifesci10_cells",
    topic_name="Cells: Basic Units of Life",
    paper="Paper 1",
    term=1,
    default_seed=302,
)

# ---------------------------------------------------------------------------
# EASY (Knowing Science / Understanding Science)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Cell Organelles", KNOW, visual=True)
def easy_organelle_function(rng):
    orgs = [
        ("Mitochondrion", "is the site of cellular respiration, releasing energy (ATP) for the cell"),
        ("Chloroplast", "is the site of photosynthesis in plant cells, converting light energy into chemical energy"),
        ("Nucleus", "controls cell activities and stores hereditary DNA"),
        ("Ribosome", "is the site of protein synthesis"),
        ("Cell wall", "provides rigid structural support and protection in plant cells (made of cellulose)"),
        ("Vacuole (tonoplast)", "stores water and cell sap and maintains turgor pressure in plant cells"),
        ("Cell membrane", "is a selectively permeable boundary controlling movement of substances into and out of the cell"),
    ]
    org, func = rng.choice(orgs)
    wrongs = [o[0] for o in orgs if o[0] != org]
    ctx = rng.choice(["Which cell organelle", "Which eukaryotic cell structure", "In a cell diagram, which organelle"])
    return {
        "q": f"{ctx} {func}?",
        "a": org,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Function = {func}.",
            "Cell structure-function: Each organelle performs a specialised metabolic or structural role.",
            f"Match: {org} {func}.",
            f"Answer: {org}.",
        ),
        "diagram": {"type": "cell_organelle_diagram", "kind": "plant" if org in ("Chloroplast", "Cell wall", "Vacuole (tonoplast)") else "animal", "letter_only": True},
    }


@bank.archetype("easy", "Microscopy and Magnification", KNOW, weight=3.0)
def easy_total_magnification_eyepiece_objective(rng):
    eye = rng.choice([5, 10, 12, 15, 20])
    obj = rng.choice([4, 10, 20, 40, 60, 100])
    tot = eye * obj
    return {
        "q": f"A compound light microscope has an eyepiece lens of ${eye}\\times$ and an objective lens of ${obj}\\times$. Calculate the total magnification.",
        "a": f"${tot}\\times$",
        "wrongs": [
            f"${eye + obj}\\times$",
            f"${obj // eye if obj >= eye else eye}\\times$",
            f"${tot * 10}\\times$",
            f"${max(1, tot // 10)}\\times$",
            f"${tot * 2}\\times$",
            f"${max(1, tot // 2)}\\times$",
        ],
        "memo": memo(
            f"Given: Eyepiece $= {eye}\\times$, Objective $= {obj}\\times$.",
            "Formula: $\\text{Total magnification} = \\text{Eyepiece} \\times \\text{Objective}$.",
            f"Substitute: ${eye} \\times {obj}$.",
            f"Answer: ${tot}\\times$.",
        ),
    }


@bank.archetype("easy", "Plant vs Animal Cells", UND, visual=True)
def easy_plant_vs_animal_differences(rng):
    diffs = [
        ("Presence of a cellulose cell wall, chloroplasts, and a large central vacuole", "Plant cell", "Animal cell"),
        ("Absence of a cell wall and chloroplasts, with small temporary vacuoles", "Animal cell", "Plant cell"),
    ]
    feat, ans, wrong_cell = rng.choice(diffs)
    return {
        "q": f"A student examines a eukaryotic cell under a microscope and notes: {feat}. How is this cell classified?",
        "a": ans,
        "wrongs": [
            wrong_cell,
            "Prokaryotic bacterial cell",
            "Virus particle",
            "Fungal spore only",
            "Red blood cell with chloroplasts",
            "Non-living crystal",
        ],
        "memo": memo(
            f"Given: {feat}.",
            "Comparison: Plant cells uniquely possess a cellulose cell wall, chloroplasts, and a large permanent vacuole.",
            f"Classify: These features identify {'an' if ans[0].lower() in 'aeiou' else 'a'} {ans.lower()}.",
            f"Answer: {ans}.",
        ),
        "diagram": {"type": "cell_organelle_diagram", "kind": "plant" if ans == "Plant cell" else "animal", "title": "Cell Diagram", "blind": True},
    }


@bank.archetype("easy", "Microscopy and Magnification", UND, weight=3.0)
def easy_mm_to_um_conversion(rng):
    mm_val = round(rng.uniform(0.2, 8.5), 2)
    um_val = mm_val * 1000.0
    if rng.choice([True, False]):
        return {
            "q": f"A micrograph scale bar measures ${fmt_num(mm_val)}\\text{{ mm}}$. Convert this length into micrometres ($\\mu\\text{{m}}$), given $1\\text{{ mm}} = 1000\\text{{ }}\\mu\\text{{m}}$.",
            "a": fmt_qty(um_val, "μm", dp=0),
            "wrongs": numeric_distractors(um_val, "μm", rng, extras=[mm_val * 100, mm_val / 1000.0, um_val * 10, um_val / 10], dp=0),
            "memo": memo(
                f"Given: Length $= {fmt_num(mm_val)}\\text{{ mm}}$.",
                "Conversion: $1\\text{ mm} = 1000\\text{ }\\mu\\text{m}$ (multiply by $1000$).",
                f"Calculate: ${fmt_num(mm_val)} \\times 1000$.",
                f"Answer: ${fmt_num(um_val, 0)}\\text{{ }}\\mu\\text{{m}}$.",
            ),
        }
    um_int = rng.randint(150, 9500)
    mm_ans = um_int / 1000.0
    return {
        "q": f"A plant cell has an actual diameter of ${um_int}\\text{{ }}\\mu\\text{{m}}$. Convert this diameter into millimetres ($\\text{{mm}}$).",
        "a": fmt_qty(mm_ans, "mm", dp=3),
        "wrongs": numeric_distractors(mm_ans, "mm", rng, extras=[um_int / 100.0, um_int / 10.0, mm_ans * 10, mm_ans / 10], dp=3),
        "memo": memo(
            f"Given: Length $= {um_int}\\text{{ }}\\mu\\text{{m}}$.",
            "Conversion: Divide by $1000$ to convert $\\mu\\text{m}$ to $\\text{mm}$.",
            f"Calculate: $\\frac{{{um_int}}}{{1000}}$.",
            f"Answer: ${fmt_num(mm_ans, 3)}\\text{{ mm}}$.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Understanding Science / Applying Scientific Knowledge)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Microscopy and Magnification", APP, visual=True, weight=3.5)
def med_magnification_image_actual(rng):
    actual_um = rng.randint(15, 180)
    mag = rng.choice([200, 400, 500, 800, 1000, 1200, 1500, 2000])
    image_mm = (actual_um * mag) / 1000.0
    if rng.choice([True, False]):
        return {
            "q": f"In a micrograph, a cell organelle measures ${fmt_num(image_mm)}\\text{{ mm}}$ in length under a magnification of ${mag}\\times$. Calculate the actual size of the organelle in micrometres ($\\mu\\text{{m}}$).",
            "a": fmt_qty(actual_um, "μm", dp=1),
            "wrongs": numeric_distractors(actual_um, "μm", rng, extras=[image_mm / mag, actual_um * 10, actual_um / 10.0, actual_um * 2], dp=1),
            "memo": memo(
                f"Given: Image size $I = {fmt_num(image_mm)}\\text{{ mm}} = {fmt_num(image_mm * 1000, 0)}\\text{{ }}\\mu\\text{{m}}$, $M = {mag}\\times$.",
                "Formula: $\\text{Actual size} = \\frac{\\text{Image size}}{\\text{Magnification}}$.",
                f"Substitute: $A = \\frac{{{fmt_num(image_mm * 1000, 0)}}}{{{mag}}}$.",
                f"Answer: $A = {actual_um}\\text{{ }}\\mu\\text{{m}}$.",
            ),
            "diagram": {"type": "cell_organelle_diagram", "kind": "animal", "scale_label": f"Image = {fmt_num(image_mm)} mm ({mag}x)"},
        }
    return {
        "q": f"A cheek cell has an actual diameter of ${actual_um}\\text{{ }}\\mu\\text{{m}}$ and appears ${fmt_num(image_mm)}\\text{{ mm}}$ wide in a drawing. Calculate the magnification of the drawing.",
        "a": f"${mag}\\times$",
        "wrongs": [
            f"${max(1, mag // 10)}\\times$",
            f"${mag * 10}\\times$",
            f"${mag * 2}\\times$",
            f"${max(1, mag // 2)}\\times$",
            f"${int(round(actual_um / image_mm))}\\times$",
            f"${mag + 100}\\times$",
        ],
        "memo": memo(
            f"Given: Image $I = {fmt_num(image_mm)}\\text{{ mm}} = {fmt_num(image_mm * 1000, 0)}\\text{{ }}\\mu\\text{{m}}$, Actual $A = {actual_um}\\text{{ }}\\mu\\text{{m}}$.",
            "Formula: $M = \\frac{I}{A}$.",
            f"Substitute: $M = \\frac{{{fmt_num(image_mm * 1000, 0)}}}{{{actual_um}}}$.",
            f"Answer: ${mag}\\times$.",
        ),
        "diagram": {"type": "cell_organelle_diagram", "kind": "animal", "scale_label": f"Actual = {actual_um} μm"},
    }


@bank.archetype("medium", "Diffusion and Osmosis", APP, weight=3.0)
def med_osmosis_percentage_mass_change(rng):
    m_init = round(rng.uniform(2.0, 8.0), 2)
    pct_change = rng.choice([10, 15, 20, 25, 30, -10, -15, -20, -25])
    m_final = round(m_init * (1 + pct_change / 100.0), 2)
    actual_pct = ((m_final - m_init) / m_init) * 100.0
    sol_type = "distilled water (hypotonic)" if pct_change > 0 else "concentrated salt solution (hypertonic)"
    return {
        "q": f"A potato cylinder of initial mass ${fmt_num(m_init)}\\text{{ g}}$ is placed in {sol_type} for $45\\text{{ minutes}}$. Its final mass is ${fmt_num(m_final)}\\text{{ g}}$. Calculate the percentage change in mass.",
        "a": f"${fmt_num(actual_pct, 1)}\\%$",
        "wrongs": [
            f"${fmt_num(-actual_pct, 1)}\\%$",
            f"${fmt_num(m_final - m_init, 2)}\\%$",
            f"${fmt_num(actual_pct / 2.0, 1)}\\%$",
            f"${fmt_num(actual_pct * 2.0, 1)}\\%$",
            f"${fmt_num(((m_final - m_init) / m_final) * 100.0, 1)}\\%$",
            f"${fmt_num(actual_pct + 5.0, 1)}\\%$",
        ],
        "memo": memo(
            f"Given: $m_i = {fmt_num(m_init)}\\text{{ g}}$, $m_f = {fmt_num(m_final)}\\text{{ g}}$.",
            "Formula: $\\%\\text{ change} = \\frac{m_f - m_i}{m_i} \\times 100\\%$.",
            f"Substitute: $\\frac{{{fmt_num(m_final)} - {fmt_num(m_init)}}}{{{fmt_num(m_init)}}} \\times 100\\%$.",
            f"Answer: ${fmt_num(actual_pct, 1)}\\%$.",
        ),
    }


@bank.archetype("medium", "Diffusion and Osmosis", UND)
def med_osmosis_plasmolysis_turgid(rng):
    cases = [
        (
            "plant cells placed in a concentrated sucrose solution",
            "Water leaves the vacuole by osmosis down a water potential gradient, causing the cell membrane to pull away from the cell wall (plasmolysis).",
            [
                "Water enters the cell by osmosis until the plant cell bursts.",
                "Sucrose diffuses rapidly through the cell wall and swells the vacuole.",
                "The cellulose cell wall shrinks to half its size.",
                "Active transport pumps water into the vacuole.",
                "No water movement occurs because the cell wall is waterproof.",
                "Chloroplasts leave the cell through the cell membrane.",
            ],
        ),
        (
            "animal red blood cells placed in pure distilled water",
            "Water enters the cells by osmosis down a water potential gradient, causing them to swell and burst (haemolysis) because they lack a cell wall.",
            [
                "The cells become turgid and resist bursting due to their cell wall.",
                "Water leaves the cells, causing them to shrivel.",
                "Salt ions diffuse out until the cell turns into a plant cell.",
                "Nothing happens because red blood cells are impermeable to water.",
                "The nucleus swells and pushes out the cell membrane.",
                "Osmosis only occurs in plant cells, not animal cells.",
            ],
        ),
    ]
    ctx, ans, wrongs = rng.choice(cases)
    return {
        "q": f"What happens to {ctx}, and why?",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Given: {ctx.capitalize()}.",
            "Osmosis: Net movement of water molecules from a region of higher water potential to a region of lower water potential across a selectively permeable membrane.",
            f"Explain: {ans}",
            f"Answer: {ans}",
        ),
    }


@bank.archetype("medium", "Microscopy and Magnification", UND)
def med_light_vs_electron_microscope(rng):
    ask_em = rng.choice([True, False])
    if ask_em:
        return {
            "q": "Why can a transmission electron microscope (TEM) reveal internal structures of mitochondria and ribosomes that a light microscope cannot?",
            "a": "An electron beam has a much shorter wavelength than visible light, giving far higher resolving power and magnification.",
            "wrongs": [
                "An electron microscope uses brighter glass lenses to focus sunlight.",
                "Living cells glow naturally under an electron microscope.",
                "Electron microscopes only magnify up to $400\\times$ with thicker specimens.",
                "Visible light has a shorter wavelength than electrons.",
                "Light microscopes cannot view stained specimens.",
                "Electron microscopes do not require a vacuum.",
            ],
            "memo": memo(
                "Given: Comparing TEM vs light microscope.",
                "Resolution principle: Shorter wavelength of electrons allows higher resolution (~$0.2\\text{ nm}$) and magnification ($>100\\,000\\times$).",
                "Apply: Fine ultrastructure like ribosomes requires higher resolving power.",
                "Answer: An electron beam has a much shorter wavelength than visible light, giving far higher resolving power and magnification.",
            ),
        }
    return {
        "q": "What is a major advantage of a compound light microscope over a transmission electron microscope in a school laboratory?",
        "a": "It can be used to observe living cells and processes such as cytoplasmic streaming.",
        "wrongs": [
            "It has higher resolving power than an electron microscope.",
            "It magnifies specimens up to $500\\,000\\times$.",
            "It requires specimens to be placed in a high vacuum.",
            "It uses beams of electrons instead of lenses.",
            "It requires no light source.",
            "It shows atoms individually.",
        ],
        "memo": memo(
            "Given: Advantage of light microscope over TEM.",
            "Comparison: TEM requires dead specimens in a vacuum; light microscopes can view living cells.",
            "Apply: Living movement/processes can be observed directly.",
            "Answer: It can be used to observe living cells and processes such as cytoplasmic streaming.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Applying Scientific Knowledge / Evaluating, Analysing & Synthesising)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Microscopy and Magnification", APP, visual=True, weight=3.5)
def hard_scale_bar_magnification(rng):
    bar_mm = rng.choice([10, 15, 20, 25, 30, 40, 50])
    rep_um = rng.choice([5, 10, 20, 25, 50, 100])
    mag = (bar_mm * 1000.0) / rep_um
    cell_img_mm = rng.randint(30, 120)
    cell_actual_um = (cell_img_mm * 1000.0) / mag
    return {
        "q": f"A micrograph has a scale bar measuring ${bar_mm}\\text{{ mm}}$ that represents an actual length of ${rep_um}\\text{{ }}\\mu\\text{{m}}$. A cell in the same micrograph measures ${cell_img_mm}\\text{{ mm}}$ across. Calculate the actual diameter of the cell in $\\mu\\text{{m}}$.",
        "a": fmt_qty(cell_actual_um, "μm", dp=1),
        "wrongs": numeric_distractors(cell_actual_um, "μm", rng, extras=[cell_img_mm * rep_um, (cell_img_mm / bar_mm), cell_actual_um * 10, cell_actual_um / 10.0], dp=1),
        "memo": memo(
            f"Given: Scale bar $= {bar_mm}\\text{{ mm}}$ represents ${rep_um}\\text{{ }}\\mu\\text{{m}}$; Cell image $= {cell_img_mm}\\text{{ mm}}$.",
            "Steps: $M = \\frac{\\text{bar (}\\mu\\text{m)}}{\\text{rep (}\\mu\\text{m)}}$, then $\\text{Actual} = \\frac{\\text{Image (}\\mu\\text{m)}}{M}$ (or proportion $\\frac{\\text{cell}_\\text{img}}{\\text{bar}_\\text{img}} \\times \\text{rep}$).",
            f"Calculate: $\\text{{Actual}} = \\frac{{{cell_img_mm}}}{{{bar_mm}}} \\times {rep_um}$.",
            f"Answer: ${fmt_num(cell_actual_um, 1)}\\text{{ }}\\mu\\text{{m}}$.",
        ),
        "diagram": {"type": "cell_organelle_diagram", "kind": "plant", "scale_label": f"{bar_mm} mm = {rep_um} μm"},
    }


@bank.archetype("hard", "Diffusion and Osmosis", EVAL, weight=3.0)
def hard_isotonic_concentration_estimate(rng):
    # Potato strips in 0.0, 0.2, 0.4, 0.6 M sucrose -> find isotonic point where % change = 0
    iso = rng.choice([0.10, 0.15, 0.25, 0.30, 0.35, 0.45, 0.50, 0.55])
    c_list = [0.0, 0.2, 0.4, 0.6]
    slope = rng.randint(35, 50)
    changes = [round((iso - c) * slope, 1) for c in c_list]
    bracket = None
    for idx in range(len(c_list) - 1):
        if changes[idx] > 0 and changes[idx + 1] < 0:
            bracket = (c_list[idx], c_list[idx + 1])
            break
    if bracket is None:
        return None
    c_lo, c_hi = bracket
    ans = f"Between ${c_lo}$ and ${c_hi}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$, because the percentage mass change crosses $0\\%$ (no net osmosis) in that interval."
    all_intervals = [
        (0.0, 0.2, "Between $0.0$ and $0.2\\text{ mol}\\cdot\\text{dm}^{-3}$, because mass gain is largest there."),
        (0.2, 0.4, "Between $0.2$ and $0.4\\text{ mol}\\cdot\\text{dm}^{-3}$, because the solution is near neutral."),
        (0.4, 0.6, "Between $0.4$ and $0.6\\text{ mol}\\cdot\\text{dm}^{-3}$, because mass loss is greatest there."),
    ]
    wrongs = [txt for lo_i, hi_i, txt in all_intervals if (lo_i, hi_i) != bracket] + [
        "At $0.0\\text{ mol}\\cdot\\text{dm}^{-3}$, because pure water has no solutes.",
        "At $0.6\\text{ mol}\\cdot\\text{dm}^{-3}$, because all water has left the cells.",
        "Cannot be determined because osmosis does not depend on concentration.",
        "At $0.1\\text{ mol}\\cdot\\text{dm}^{-3}$, where all cells burst.",
    ]
    data_str = ", ".join(f"${c}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}} \\to {fmt_num(ch, 1)}\\%$" for c, ch in zip(c_list, changes))
    return {
        "q": f"Potato strips were placed in sucrose solutions of different concentrations and their percentage mass changes were recorded: {data_str}. Between which two concentrations does the isotonic point of the potato cell sap lie, and why?",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Given: Data {data_str}.",
            "Isotonic point: Concentration at which water potential inside and outside the cells is equal (0% net mass change).",
            f"Read table: Mass change switches from positive at ${c_lo}$ to negative at ${c_hi}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$.",
            f"Answer: Between ${c_lo}$ and ${c_hi}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$.",
        ),
    }


@bank.archetype("hard", "Cell Organelles", EVAL)
def hard_organelle_density_adaptation(rng):
    cases = [
        ("flight muscle cells of a hummingbird", "mitochondria", "Continuous rapid wing beats require large amounts of ATP energy from cellular respiration."),
        ("palisade mesophyll cells on the upper side of a leaf", "chloroplasts", "Maximises light absorption for photosynthesis near the upper leaf surface."),
        ("pancreatic cells that secrete digestive enzymes", "ribosomes and Golgi apparatus", "Enzymes are proteins synthesised on ribosomes and packaged for secretion by the Golgi apparatus."),
    ]
    tissue, org, why = rng.choice(cases)
    return {
        "q": f"Electron micrographs of {tissue} show an unusually high number of {org}. Explain why this structural adaptation is essential.",
        "a": why,
        "wrongs": [
            "These organelles store extra starch grains for winter dormancy.",
            "They thicken the cellulose cell wall to prevent wilting.",
            "They carry out mitosis faster than other body cells.",
            "They absorb mineral salts directly from the air.",
            "They convert oxygen into nitrogen gas.",
            "They prevent water from entering the cell by osmosis.",
        ],
        "memo": memo(
            f"Given: {tissue.capitalize()} contain abundant {org}.",
            "Structure-function relationship: Organelle abundance reflects the cell's primary metabolic workload.",
            f"Explain: {why}",
            f"Answer: {why}",
        ),
    }


@bank.archetype("hard", "Microscopy and Magnification", APP, weight=2.5)
def hard_field_of_view_cell_count(rng):
    fov_um = rng.choice([400, 450, 500, 600, 800, 900, 1000, 1200, 1500, 1800, 2000])
    n_cells = rng.choice([4, 5, 6, 8, 10, 12, 15, 20])
    cell_len = fov_um / n_cells
    return {
        "q": f"A learner views a single row of ${n_cells}$ identical onion epidermal cells stretched edge-to-edge across a microscope field of view of diameter ${fov_um}\\text{{ }}\\mu\\text{{m}}$. Estimate the average length of one onion cell.",
        "a": fmt_qty(cell_len, "μm", dp=1),
        "wrongs": numeric_distractors(cell_len, "μm", rng, extras=[fov_um * n_cells, fov_um / (n_cells + 2), cell_len * 2, cell_len / 2.0], dp=1),
        "memo": memo(
            f"Given: Field of view $= {fov_um}\\text{{ }}\\mu\\text{{m}}$, number of cells across diameter $= {n_cells}$.",
            "Formula: $\\text{Average cell length} = \\frac{\\text{Field of view diameter}}{\\text{Number of cells}}$.",
            f"Substitute: $\\frac{{{fov_um}}}{{{n_cells}}}$.",
            f"Answer: ${fmt_num(cell_len, 1)}\\text{{ }}\\mu\\text{{m}}$.",
        ),
    }


if __name__ == "__main__":
    bank.save()
