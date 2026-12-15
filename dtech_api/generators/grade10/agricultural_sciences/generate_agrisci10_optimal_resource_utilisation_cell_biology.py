"""Grade 10 Agricultural Sciences — Optimal Resource Utilisation & Cell Biology (Paper 2, Term 4)."""
from agrisci10_common import (
    KNOW, COMP, EVAL, AgriSci10Bank, fmt_num, fmt_qty, numeric_distractors, round_half_up, memo
)


def _cap_sent(s: str) -> str:
    s = s.strip()
    if not s:
        return s
    s = s[0].upper() + s[1:]
    return s if s.endswith(".") else s + "."

bank = AgriSci10Bank(
    filename="paper2_agrisci10_optimal_resource_utilisation_cell_biology.json",
    prefix="agrisci10_rescell",
    topic_name="Optimal Resource Utilisation & Cell Biology",
    paper="Paper 2",
    term=4,
    default_seed=10806,
)

# ── EASY (Knowledge and Recall) ──────────────────────────────────────────────

@bank.archetype("easy", "Soil Conservation and Erosion", KNOW, term=4)
def easy_erosion_control(rng):
    practices = [
        ("Contour ploughing", "ploughing across the slope along lines of equal elevation to slow surface runoff",
         ["ploughing straight up and down steep slopes to speed drainage",
          "burning all crop residues after harvest to clear the field",
          "overgrazing riverbanks during dry winter months",
          "removing windbreaks to increase sunlight on bare sand",
          "flooding saline soils with brackish borehole water",
          "compacting topsoil with heavy rollers before rain"]),
        ("Mulching / conservation tillage", "leaving crop residues on the soil surface to absorb raindrop impact and reduce evaporation",
         ["inverting topsoil deeply every month to expose bare soil",
          "channelling stormwater into steep unlined gullies",
          "clearing all natural vegetation along stream banks",
          "applying excess nitrate fertiliser on bare sandy slopes",
          "stocking goats above carrying capacity during drought",
          "draining natural wetlands for continuous row cropping"]),
        ("Gabions and contour banks", "physical structures built across gullies or slopes to trap sediment and slow water velocity",
         ["chemical herbicides sprayed into farm dams",
          "synthetic plastic sheets buried 2 m below bedrock",
          "high-pressure sprinklers used during midday winds",
          "monoculture planting up and down mountain slopes",
          "deep subsoiling through wetland reed beds",
          "clearing indigenous bush on 40% gradients"]),
    ]
    prac, ans, wrongs = rng.choice(practices)
    verb = "do" if "and" in prac.lower() else "does"
    work_v = "work" if "and" in prac.lower() else "works"
    q = f"How {verb} {prac.lower()} help conserve agricultural soil resources?"
    m = memo(
        f"Conservation practice: {prac}.",
        "Soil conservation reduces raindrop splash, runoff speed, and wind shear.",
        f"{prac} {work_v} by {ans}.",
        f"Answer: {_cap_sent(ans)}",
    )
    return {"q": q, "a": _cap_sent(ans), "wrongs": [_cap_sent(w) for w in wrongs], "memo": m}


@bank.archetype("easy", "Water Management and Pollution", KNOW, term=4)
def easy_agricultural_pollution(rng):
    cases = [
        ("Eutrophication of farm dams", "excess nitrogen and phosphorus fertilisers washing into water bodies and triggering algal blooms",
         ["planting deep-rooted indigenous trees along contours",
          "applying agricultural lime to acidic sandy soils",
          "installing drip irrigation lines under plastic mulch",
          "rotating maize with deep-rooted winter cover crops",
          "constructing lined silt traps above wetlands",
          "composting animal manure in covered concrete bays"]),
        ("Soil salinisation under irrigation", "accumulation of dissolved salts in the root zone due to poor drainage and high evaporation",
         ["heavy leaching of nitrates by winter rainfall",
          "biological nitrogen fixation by Rhizobium in soybeans",
          "rapid decomposition of earthworm casts in loam",
          "contour ploughing across gentle 3% slopes",
          "wind erosion of dry organic mulch",
          "application of organic compost to sandy topsoil"]),
    ]
    issue, ans, wrongs = rng.choice(cases)
    q = f"What is the primary cause of {issue.lower()} on commercial farms?"
    m = memo(
        f"Environmental issue: {issue}",
        "Sustainable resource utilisation prevents nutrient runoff and salt build-up.",
        f"{issue} is caused by {ans}.",
        ans,
    )
    return {"q": q, "a": ans, "wrongs": wrongs, "memo": m}


@bank.archetype("easy", "Plant and Animal Cell Structure", KNOW, term=4, visual=True)
def easy_cell_organelle_role(rng):
    cases = [
        ("plant", "Chloroplast", "site of photosynthesis where light energy is converted into chemical energy (glucose)"),
        ("plant", "Large central vacuole", "maintains cell turgor pressure and stores water, dissolved sugars, and ions"),
        ("plant", "Cell wall (cellulose)", "provides rigid structural support and prevents the plant cell from bursting in hypotonic water"),
        ("animal", "Mitochondrion", "site of aerobic cellular respiration producing ATP energy for cell processes"),
        ("animal", "Nucleus", "houses DNA chromosomes and controls gene expression and cell activities"),
        ("animal", "Ribosome", "synthesises proteins by translating messenger RNA instructions"),
    ]
    kind, org, ans = rng.choice(cases)
    pool = [d for _, o, d in cases if o != org] + [
        "transports water through dead xylem vessels between roots and leaves",
        "fixes atmospheric nitrogen gas directly inside mammalian muscle cells",
    ]
    q = f"Refer to the {kind} cell diagram. What is the main function of the {org}?"
    m = memo(
        f"Cell type: {kind}, Organelle: {org}",
        "Eukaryotic plant and animal cells have specialised membrane-bound organelles.",
        f"The {org} is the {ans}.",
        ans,
    )
    return {
        "q": q,
        "a": ans,
        "wrongs": pool[:6],
        "memo": m,
        "diagram": {"type": "cell_organelle_diagram", "kind": kind, "scale_label": "10 um"},
    }


@bank.archetype("easy", "Cell Division (Mitosis)", KNOW, term=4)
def easy_mitosis_stages(rng):
    stages = [
        ("Prophase", "chromatin condenses into visible chromosomes and the nuclear membrane begins to break down"),
        ("Metaphase", "chromosomes align along the cell's equatorial plate attached to spindle fibres"),
        ("Anaphase", "sister chromatids separate and are pulled to opposite poles of the cell"),
        ("Telophase", "new nuclear membranes form around the two separated chromosome sets and chromosomes decondense"),
    ]
    st, ans = rng.choice(stages)
    wrongs = [d for s, d in stages if s != st] + [
        "DNA replication occurs before chromosomes become visible (S-phase of interphase)",
        "cell walls dissolve completely to fuse two neighbouring cells",
        "chloroplasts divide into four haploid spores",
    ]
    q = f"During mitosis in growing plant root tips, what key event occurs in {st}?"
    m = memo(
        f"Mitosis stage: {st}",
        "Mitosis proceeds through Prophase, Metaphase, Anaphase, and Telophase (PMAT).",
        f"During {st}, {ans}.",
        ans,
    )
    return {"q": q, "a": ans, "wrongs": wrongs[:6], "memo": m}


@bank.archetype("easy", "Plant and Animal Cell Structure", KNOW, term=4)
def easy_magnification_image_size(rng):
    actual_um = rng.randint(12, 95)
    mag = rng.choice([100, 200, 250, 400, 500, 800, 1000])
    image_mm = round((actual_um * mag) / 1000.0, 2)
    q = f"A plant cell has an actual length of {actual_um} $\\mu\\text{{m}}$. What length (in mm) will it appear in a micrograph at $\\times {mag}$ magnification ($1\\text{{ mm}} = 1\\;000\\;\\mu\\text{{m}}$)?"
    a = fmt_qty(image_mm, "mm", dp=2)
    wrongs = numeric_distractors(image_mm, "mm", rng, dp=2)
    m = memo(
        f"Actual length = {actual_um} $\\mu\\text{{m}}$, magnification = $\\times {mag}$.",
        "Image size = Actual size x Magnification; divide $\\mu\\text{m}$ by $1\\;000$ to convert to mm.",
        f"Image length = $({actual_um} \\times {mag}) / 1\\;000 = {fmt_num(image_mm, 2)}\\text{{ mm}}$.",
        f"Answer: {a}.",
    )
    return {"q": q, "a": a, "wrongs": wrongs, "memo": m}


# ── MEDIUM (Comprehension and Application) ───────────────────────────────────

@bank.archetype("medium", "Water Management and Pollution", COMP, term=4)
def med_irrigation_efficiency(rng):
    crop_need = rng.randrange(200, 720, 10)
    eff = rng.choice([55, 60, 65, 70, 75, 80, 85, 90])
    gross_mm = int(round(crop_need / (eff / 100.0)))
    q = (
        f"An irrigated vegetable crop requires {crop_need} mm of net water in the root zone over the season. "
        f"If the irrigation system operates at {eff}% application efficiency, calculate the gross depth of water (in mm) that must be pumped."
    )
    a = fmt_qty(gross_mm, "mm", dp=0)
    wrongs = numeric_distractors(gross_mm, "mm", rng, dp=0)
    m = memo(
        f"Net crop requirement = {crop_need} mm, application efficiency = {eff}%",
        "Gross irrigation depth = Net water requirement / (Efficiency% / 100).",
        f"Gross depth = {crop_need} / {eff / 100:.2f} = {gross_mm} mm.",
        a,
    )
    return {"q": q, "a": a, "wrongs": wrongs, "memo": m}


@bank.archetype("medium", "Soil Conservation and Erosion", COMP, term=4)
def med_soil_loss_tonnes(rng):
    area = rng.randint(10, 90)
    loss_t_ha = rng.choice([3.5, 4.0, 4.5, 5.0, 6.0, 7.5, 8.0, 9.5, 10.5, 12.0])
    total_loss = round(area * loss_t_ha, 1)
    q = (
        f"On a bare ploughed slope of {area} ha, water erosion removes an average of {fmt_num(loss_t_ha, 1)} t/ha of topsoil per year. "
        f"Calculate the total mass of topsoil lost from this land annually."
    )
    a = fmt_qty(total_loss, "t", dp=1)
    wrongs = numeric_distractors(total_loss, "t", rng, dp=1)
    m = memo(
        f"Area = {area} ha, annual erosion rate = {fmt_num(loss_t_ha, 1)} t/ha",
        "Total soil loss = Area x Annual soil loss per hectare.",
        f"Total loss = {area} x {fmt_num(loss_t_ha, 1)} = {fmt_num(total_loss, 1)} t.",
        a,
    )
    return {"q": q, "a": a, "wrongs": wrongs, "memo": m}


@bank.archetype("medium", "Plant and Animal Cell Structure", COMP, term=4, visual=True)
def med_plant_vs_animal_comparison(rng):
    cases = [
        ("cell wall, chloroplasts, and a large central vacuole",
         "plant cell",
         ["animal liver cell", "mammalian red blood cell", "animal muscle fibre", "animal neuron", "mammalian sperm cell", "animal epithelial cell"]),
        ("centrioles and small temporary vacuoles, with no cell wall or chloroplasts",
         "animal cell",
         ["palisade mesophyll plant cell", "root hair plant cell", "guard cell in a leaf", "spongy mesophyll cell", "parenchyma tuber cell", "xylem companion cell"]),
    ]
    obs, ans, wrongs = rng.choice(cases)
    kind = "plant" if "plant" in ans else "animal"
    q = f"Under a light microscope (see diagram style), a specimen shows {obs}. Identify whether this is a plant cell or an animal cell."
    art = "an" if ans[0].lower() in "aeiou" else "a"
    m = memo(
        f"Observed structures: {obs}.",
        "Plant cells possess cellulose cell walls, plastids (chloroplasts), and a large central vacuole; animal cells lack cell walls and chloroplasts.",
        f"Presence/absence of these features identifies the specimen as {art} {ans}.",
        f"Answer: {_cap_sent(ans)}",
    )
    return {
        "q": q,
        "a": _cap_sent(ans),
        "wrongs": [_cap_sent(w) for w in wrongs],
        "memo": m,
        "diagram": {"type": "cell_organelle_diagram", "kind": kind, "scale_label": "10 um"},
    }


@bank.archetype("medium", "Cell Division (Mitosis)", COMP, term=4)
def med_mitosis_chromosome_count(rng):
    species = [
        ("maize (Zea mays)", 20),
        ("soybean (Glycine max)", 40),
        ("cattle (Bos taurus)", 60),
        ("sheep (Ovis aries)", 54),
        ("potato (Solanum tuberosum)", 48),
        ("bread wheat (Triticum aestivum)", 42),
        ("pig (Sus scrofa)", 38),
    ]
    sp, two_n = rng.choice(species)
    n_divs = rng.choice([3, 4, 5])
    cells = 2 ** n_divs
    q = (
        f"A somatic body cell of {sp} has a diploid chromosome number of $2n = {two_n}$. "
        f"If one cell undergoes {n_divs} consecutive rounds of mitosis, how many daughter cells are produced "
        f"and how many chromosomes does each daughter cell contain?"
    )
    a = f"{cells} daughter cells, each with {two_n} chromosomes."
    wrongs = [
        f"{cells} daughter cells, each with {two_n // 2} chromosomes.",
        f"{n_divs * 2} daughter cells, each with {two_n} chromosomes.",
        f"{cells * 2} daughter cells, each with {two_n} chromosomes.",
        f"{cells} daughter cells, each with {two_n * 2} chromosomes.",
        f"{max(2, cells // 2)} daughter cells, each with {two_n // 2} chromosomes.",
        f"{n_divs * 2} daughter cells, each with {two_n // 2} chromosomes.",
    ]
    m = memo(
        f"Species: {sp}, $2n = {two_n}$, mitotic rounds $= {n_divs}$.",
        "Each round of mitosis doubles the number of cells ($2^k$) while preserving the exact diploid chromosome number ($2n$).",
        f"Cells $= 2^{{{n_divs}}} = {cells}$; chromosome number remains $2n = {two_n}$.",
        f"Answer: {a}",
    )
    return {"q": q, "a": a, "wrongs": wrongs, "memo": m}


# ── HARD (Analysis, Evaluation and Synthesis) ────────────────────────────────

@bank.archetype("hard", "Water Management and Pollution", EVAL, term=4)
def hard_irrigation_water_savings(rng):
    area = rng.randint(8, 60)
    net_mm = rng.randrange(240, 600, 20)
    eff_flood = rng.choice([45, 50, 55, 60])
    eff_drip = rng.choice([85, 90, 92, 95])
    gross_flood_mm = net_mm / (eff_flood / 100.0)
    gross_drip_mm = net_mm / (eff_drip / 100.0)
    # 1 mm over 1 ha = 10 m^3
    saved_m3 = int(round_half_up((gross_flood_mm - gross_drip_mm) * 10 * area, 0))
    q = (
        f"A {area} ha orchard needs {net_mm} mm of net irrigation water per season. "
        f"Upgrading from flood irrigation ({eff_flood}% efficiency) to drip irrigation ({eff_drip}% efficiency) saves water "
        f"(note: $1\\text{{ mm}}$ of water over $1\\text{{ ha}}$ equals $10\\text{{ m}}^3$). Calculate the volume of water saved per season in $\\text{{m}}^3$."
    )
    a = fmt_qty(saved_m3, "m^3", dp=0)
    wrongs = numeric_distractors(saved_m3, "m^3", rng, extras=[int(round_half_up(gross_flood_mm * 10 * area, 0)), int(round_half_up(gross_drip_mm * 10 * area, 0))], dp=0)
    m = memo(
        f"Area = {area} ha, net = {net_mm} mm, flood = {eff_flood}%, drip = {eff_drip}%, $1\\text{{ mm/ha}} = 10\\text{{ m}}^3$.",
        "Saved volume = $(G_{\\text{flood}} - G_{\\text{drip}}) \\times 10 \\times \\text{Area}$.",
        f"$G_{{\\text{{flood}}}} = {gross_flood_mm:.2f}\\text{{ mm}}$; $G_{{\\text{{drip}}}} = {gross_drip_mm:.2f}\\text{{ mm}}$; Difference (using unrounded values) $= {gross_flood_mm - gross_drip_mm:.3f}\\text{{ mm}} \\times 10 \\times {area} = {saved_m3}\\text{{ m}}^3$.",
        f"Answer: {a}.",
    )
    return {"q": q, "a": a, "wrongs": wrongs, "memo": m}


@bank.archetype("hard", "Soil Conservation and Erosion", EVAL, term=4)
def hard_erosion_reduction_savings(rng):
    area = rng.randint(12, 85)
    conv_loss = rng.choice([8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0])
    red_pct = rng.choice([55, 60, 65, 70, 75, 80])
    saved_t = round(area * conv_loss * (red_pct / 100.0), 1)
    q = (
        f"Conventional tillage on a {area} ha farm loses {fmt_num(conv_loss, 1)} t/ha of topsoil per year. "
        f"Switching to no-till conservation agriculture with cover crops reduces erosion by {red_pct}%. "
        f"Calculate how many tonnes of topsoil are saved across the whole farm each year."
    )
    a = fmt_qty(saved_t, "t", dp=1)
    wrongs = numeric_distractors(saved_t, "t", rng, dp=1)
    m = memo(
        f"Area = {area} ha, baseline loss = {fmt_num(conv_loss, 1)} t/ha, reduction = {red_pct}%",
        "Topsoil saved = Area x Baseline loss/ha x (Reduction% / 100).",
        f"Saved = {area} x {fmt_num(conv_loss, 1)} x {red_pct / 100:.2f} = {fmt_num(saved_t, 1)} t.",
        a,
    )
    return {"q": q, "a": a, "wrongs": wrongs, "memo": m}


@bank.archetype("hard", "Plant and Animal Cell Structure", EVAL, term=4)
def hard_magnification_actual_size(rng):
    image_mm = rng.choice([18, 24, 30, 36, 42, 48])
    mag = rng.choice([400, 500, 600, 800, 1000, 1200])
    actual_um = round_half_up((image_mm * 1000.0) / mag, 1)
    q = (
        f"In a micrograph taken at $\\times {mag}$ magnification, a plant palisade cell measures {image_mm} mm in length on the print. "
        f"Calculate the actual length of the cell in micrometres ($\\mu\\text{{m}}$) ($1\\text{{ mm}} = 1\\;000\\;\\mu\\text{{m}}$)."
    )
    a = fmt_qty(actual_um, "um", dp=1)
    wrongs = numeric_distractors(actual_um, "um", rng, dp=1)
    m = memo(
        f"Image length = {image_mm} mm = {image_mm * 1000} $\\mu\\text{{m}}$, Magnification = $\\times {mag}$.",
        "Actual size = Image size / Magnification.",
        f"Actual length = ${image_mm * 1000}\\;\\mu\\text{{m}} / {mag} = {fmt_num(actual_um, 1)}\\;\\mu\\text{{m}}$.",
        f"Answer: {a}.",
    )
    return {"q": q, "a": a, "wrongs": wrongs, "memo": m}


@bank.archetype("hard", "Cell Division (Mitosis)", EVAL, term=4)
def hard_meristem_mitosis_significance(rng):
    cases = [
        ("grazed kikuyu pasture shoots and maize root tips",
         "meristematic mitosis produces genetically identical diploid cells for rapid shoot regrowth and root elongation",
         ["mitosis halves chromosome numbers so leaves become haploid",
          "chloroplasts fuse with nuclei to create new roots",
          "cells divide only once per growing season in dormant seeds",
          "mitosis creates genetic variation by shuffling chromosomes randomly",
          "vacuoles split into independent organisms without DNA replication",
          "dead xylem vessels undergo rapid mitosis to seal wounds"]),
        ("tissue-culture micropropagation of disease-free banana plantlets",
         "mitotic division clones exact genetic copies of the elite parent cultivar with uniform yield and fruit quality",
         ["each daughter plantlet receives only half of the parent genes",
          "mitosis introduces random new mutations in every single cell",
          "fertilisation of pollen is required inside the agar medium",
          "cell walls prevent mitosis from occurring in sterile agar",
          "chromosome numbers double with every passage of subculture",
          "only animal stem cells are capable of mitotic cloning"]),
    ]
    ctx, ans, wrongs = rng.choice(cases)
    q = f"Explain the agricultural significance of mitosis in {ctx}."
    m = memo(
        f"Agricultural context: {ctx}",
        "Mitosis is equational division (2n -> 2n) responsible for growth, tissue repair, and vegetative cloning.",
        f"In {ctx}, {ans}.",
        ans,
    )
    return {"q": q, "a": ans, "wrongs": wrongs, "memo": m}


if __name__ == "__main__":
    bank.save()
