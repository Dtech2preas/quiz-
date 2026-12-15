"""Grade 10 Agricultural Sciences — Basic Soil Science (Paper 2, Term 3)."""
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
    filename="paper2_agrisci10_soil_science_basic.json",
    prefix="agrisci10_soil",
    topic_name="Basic Soil Science",
    paper="Paper 2",
    term=3,
    default_seed=10804,
)

# ── EASY (Knowledge and Recall) ──────────────────────────────────────────────

@bank.archetype("easy", "Soil Composition", KNOW, term=3)
def easy_ideal_soil_component(rng):
    comps = [
        ("mineral particles (inorganic matter)", 45, "Provides mechanical anchorage and essential mineral nutrients."),
        ("soil water", 25, "Dissolves mineral salts for root uptake and supports transpiration."),
        ("soil air", 25, "Supplies oxygen for root and microbial respiration."),
        ("organic matter (humus)", 5, "Improves water-holding capacity, soil structure, and nutrient retention."),
    ]
    comp, pct, role = rng.choice(comps)
    q = f"In an ideal loam soil suitable for plant growth, what percentage of the total soil volume is occupied by {comp}?"
    a = f"{pct}%"
    wrongs = [f"{v}%" for v in [5, 10, 15, 20, 25, 35, 45, 50, 65, 75] if v != pct][:6]
    m = memo(
        f"Component: {comp}",
        "An ideal agricultural soil consists of 45% mineral matter, 25% water, 25% air, and 5% organic matter.",
        f"{role}",
        f"{pct}%",
    )
    return {"q": q, "a": a, "wrongs": wrongs, "memo": m}


@bank.archetype("easy", "Rock Types and Weathering", KNOW, term=3)
def easy_rock_types(rng):
    items = [
        ("Igneous rock", "solidification and cooling of molten magma or lava", "granite or basalt",
         ["deposition and cementation of sediments", "heat and pressure altering existing rocks", "accumulation of peat in wetlands", "crystallisation of evaporites in salt pans", "biological precipitation of coral reefs", "chemical oxidation of iron-rich clay"]),
        ("Sedimentary rock", "deposition, compaction, and cementation of weathered particles", "sandstone, shale, or limestone",
         ["rapid cooling of volcanic lava on the surface", "recrystallisation under extreme tectonic pressure", "slow cooling of magma deep underground", "melting of mantle rock beneath the crust", "hydrothermal alteration near magma chambers", "partial fusion of crustal rocks"]),
        ("Metamorphic rock", "intense heat and pressure altering pre-existing rocks without melting", "marble, slate, or quartzite",
         ["erosion and transport by rivers into deltas", "solidification of basaltic lava flows", "evaporation of mineral-rich lake water", "compaction of wind-blown loess dust", "cooling of intrusive granite plutons", "precipitation of silica in hot springs"]),
    ]
    rock, proc, ex, wrongs = rng.choice(items)
    q = f"Which geological process forms {rock.lower()} (such as {ex}), a parent material of agricultural soils?"
    m = memo(
        f"Rock class: {rock} (examples: {ex})",
        "Parent rocks are classified by origin into igneous, sedimentary, and metamorphic rocks.",
        f"{rock} originates from {proc}.",
        proc,
    )
    return {"q": q, "a": proc, "wrongs": wrongs, "memo": m}


@bank.archetype("easy", "Weathering Processes", KNOW, term=3)
def easy_weathering_agent(rng):
    cases = [
        ("Physical weathering", "exfoliation caused by repeated daytime heating and nighttime cooling",
         "breaks rock mechanically without changing its chemical composition",
         ["hydrolysis of feldspar into clay", "carbonation dissolving limestone", "oxidation of ferrous iron", "root exudates dissolving mica", "acid rain reacting with calcite", "hydration expanding anhydrite"]),
        ("Chemical weathering", "hydrolysis where water reacts with silicate minerals to form clay",
         "alters the mineral composition of the rock into new secondary minerals",
         ["frost wedging in rock cracks", "abrasion by wind-blown sand", "thermal expansion and contraction", "root wedging in bedrock fractures", "glacial grinding of boulders", "unloading and pressure release"]),
        ("Biological weathering", "plant roots growing into rock fissures and secreting organic acids",
         "combines physical prying with chemical dissolution by living organisms",
         ["freeze-thaw cracking in alpine zones", "thermal spalling in desert climates", "sandblasting by prevailing winds", "tectonic faulting of strata", "wave pounding along coastlines", "gravitational rockfall on slopes"]),
    ]
    wtype, ex, desc, wrongs = rng.choice(cases)
    q = f"Which example correctly illustrates {wtype.lower()} during soil formation?"
    m = memo(
        f"Weathering category: {wtype}",
        f"{wtype} {desc}.",
        f"Therefore, {ex} is a classic example of {wtype.lower()}.",
        ex,
    )
    return {"q": q, "a": ex, "wrongs": wrongs, "memo": m}


@bank.archetype("easy", "Soil Horizons", KNOW, term=3, visual=True)
def easy_horizon_function(rng):
    horizons = [
        ("O horizon", "organic surface layer rich in decomposing plant litter and humus"),
        ("A horizon", "topsoil layer rich in humus, plant roots, and soil organisms"),
        ("B horizon", "subsoil layer where leached clay, iron, and minerals accumulate (illuviation)"),
        ("C horizon", "partially weathered parent rock material above solid bedrock"),
        ("R horizon", "unweathered, consolidated solid bedrock at the base of the profile"),
    ]
    h, desc = rng.choice(horizons)
    all_descs = [d for name, d in horizons if name != h] + [
        "saturated peat layer formed exclusively in marine estuaries",
        "artificial plough pan formed only by tractor compaction",
    ]
    q = f"Study the soil profile diagram. Which description best matches the {h}?"
    m = memo(
        f"Target horizon: {h}",
        "A mature soil profile is divided from top to bottom into O, A, B, C, and R horizons.",
        f"The {h} is defined as the {desc}.",
        desc,
    )
    return {
        "q": q,
        "a": desc,
        "wrongs": all_descs[:6],
        "memo": m,
        "diagram": {"type": "soil_profile", "title": "Typical Soil Profile"},
    }


@bank.archetype("easy", "Soil Composition", KNOW, term=3)
def easy_soil_mass_fraction(rng):
    total_g = rng.randint(120, 480)
    pct = rng.choice([5, 10, 15, 20, 25, 30, 35, 40, 45])
    part_g = round(total_g * pct / 100.0, 1)
    q = f"A {total_g} g oven-dry soil sample contains {pct}% clay by mass. Calculate the mass of clay in the sample."
    a = fmt_qty(part_g, "g", dp=1)
    wrongs = numeric_distractors(part_g, "g", rng, dp=1)
    m = memo(
        f"Total sample = {total_g} g, clay % = {pct}%",
        "Component mass = Total mass x (Percentage / 100).",
        f"Clay mass = {total_g} x {pct / 100:.2f} = {fmt_num(part_g, 1)} g.",
        a,
    )
    return {"q": q, "a": a, "wrongs": wrongs, "memo": m}


@bank.archetype("easy", "Soil Forming Factors", KNOW, term=3)
def easy_clorpt_factor(rng):
    factors = [
        ("Climate (rainfall and temperature)", "governs the rate of chemical weathering, leaching, and organic matter decomposition"),
        ("Organisms (plants, microbes, burrowing animals)", "adds organic matter, mixes soil horizons, and accelerates nutrient cycling"),
        ("Relief / Topography (slope and aspect)", "controls surface runoff, erosion rate, and drainage depth"),
        ("Parent material (underlying rock or sediment)", "determines initial mineral composition, texture, and inherent fertility"),
        ("Time", "determines how mature and deeply weathered the soil profile becomes"),
    ]
    fac, role = rng.choice(factors)
    wrongs = [r for f, r in factors if f != fac] + [
        "fixes the exact daily market price of maize grain",
        "prevents solar radiation from reaching crop leaves",
    ]
    q = f"In Jenny's soil-forming model (CLORPT), how does the factor '{fac}' influence soil formation?"
    m = memo(
        f"Soil-forming factor: {fac}",
        "The five passive and active soil-forming factors are Climate, Organisms, Relief, Parent material, and Time.",
        f"{fac} {role}.",
        role,
    )
    return {"q": q, "a": role, "wrongs": wrongs[:6], "memo": m}


# ── MEDIUM (Comprehension and Application) ───────────────────────────────────

@bank.archetype("medium", "Soil Composition", COMP, term=3)
def med_air_water_balance(rng):
    mineral = rng.choice([42, 44, 45, 46, 48])
    om = rng.choice([2, 3, 4, 5, 6, 7])
    pore_total = 100 - mineral - om
    water = rng.randint(10, pore_total - 8)
    air = pore_total - water
    q = (
        f"A soil sample has {mineral}% mineral matter and {om}% organic matter by volume. "
        f"After irrigation, soil water occupies {water}% of the total soil volume. "
        f"What percentage of the total soil volume is occupied by soil air?"
    )
    a = fmt_qty(air, "%", dp=0)
    err_cands = [100 - water, pore_total, mineral - water, water, abs(mineral - om - water)]
    wrongs = numeric_distractors(air, "%", rng, extras=err_cands, dp=0, max_val=99.0)
    m = memo(
        f"Mineral = {mineral}%, organic matter = {om}%, water = {water}%",
        "Total soil volume (100%) = mineral + organic matter + water + air.",
        f"Pore space = 100 - ({mineral} + {om}) = {pore_total}%. Soil air = {pore_total} - {water} = {air}%.",
        f"{air}%",
    )
    return {"q": q, "a": a, "wrongs": wrongs, "memo": m}


@bank.archetype("medium", "Soil Texture", COMP, term=3, visual=True)
def med_texture_missing_fraction(rng):
    sand = rng.randint(20, 60)
    silt = rng.randint(15, 90 - sand - 10)
    clay = 100 - sand - silt
    q = (
        f"In a mechanical soil texture analysis, the mineral fraction contains {sand}% sand and {silt}% silt. "
        f"Determine the percentage of clay in this soil."
    )
    a = fmt_qty(clay, "%", dp=0)
    err_cands = [100 - sand, 100 - silt, abs(sand - silt), sand + silt]
    wrongs = numeric_distractors(clay, "%", rng, extras=err_cands, dp=0, max_val=99.0)
    m = memo(
        f"Sand = {sand}%, Silt = {silt}%",
        "The mineral particle-size fractions (sand + silt + clay) always sum to 100%.",
        f"Clay % = 100% - ({sand}% + {silt}%) = {clay}%.",
        f"{clay}%",
    )
    return {
        "q": q,
        "a": a,
        "wrongs": wrongs,
        "memo": m,
        "diagram": {"type": "soil_texture_triangle", "sand": sand, "silt": silt, "clay": clay},
    }


@bank.archetype("medium", "Soil Texture", COMP, term=3, visual=True)
def med_texture_class_from_triangle(rng):
    presets = [
        (78, 12, 10, "Sandy loam", ["Clay", "Silty clay", "Silt", "Clay loam", "Silty clay loam", "Loamy silt"]),
        (20, 20, 60, "Clay", ["Sand", "Loamy sand", "Sandy loam", "Silt", "Silt loam", "Sandy clay loam"]),
        (40, 40, 20, "Loam", ["Sand", "Clay", "Silty clay", "Sandy clay", "Loamy sand", "Silt"]),
        (15, 70, 15, "Silt loam", ["Sand", "Clay", "Sandy clay", "Loamy sand", "Sandy loam", "Clay loam"]),
    ]
    sand, silt, clay, ans, wrongs = rng.choice(presets)
    q = (
        f"A soil sample consists of {sand}% sand, {silt}% silt, and {clay}% clay (shown on the soil texture triangle). "
        f"Which textural class best describes this soil?"
    )
    m = memo(
        f"Sand = {sand}%, Silt = {silt}%, Clay = {clay}%",
        "Read sand along the bottom axis, silt along the right axis, and clay along the left axis of the texture triangle.",
        f"The intersection of {sand}% sand, {silt}% silt, and {clay}% clay falls inside the {ans} zone.",
        ans,
    )
    return {
        "q": q,
        "a": ans,
        "wrongs": wrongs,
        "memo": m,
        "diagram": {"type": "soil_texture_triangle", "sand": sand, "silt": silt, "clay": clay},
    }


@bank.archetype("medium", "Soil Structure and Density", COMP, term=3)
def med_bulk_density(rng):
    mass = rng.randint(200, 420)
    vol = rng.choice([160, 180, 200, 220, 240, 250, 280])
    bd = round_half_up(mass / vol, 2)
    q = (
        f"An oven-dry undisturbed soil core has a mass of {mass} g and a total core volume of ${vol}\\text{{ cm}}^3$. "
        f"Calculate the bulk density of the soil in $\\text{{g/cm}}^3$."
    )
    a = fmt_qty(bd, "g/cm^3", dp=2)
    err_cands = [round_half_up(vol / mass, 2), round_half_up(bd * 2, 2), round_half_up(bd / 2.0, 2)]
    wrongs = numeric_distractors(bd, "g/cm^3", rng, extras=err_cands, dp=2)
    m = memo(
        f"Dry soil mass = {mass} g, total volume = {vol} cm^3",
        "Bulk density = (oven-dry mass of soil) / (total bulk volume of soil).",
        f"Bulk density = {mass} / {vol} = {fmt_num(bd, 2)} g/cm^3.",
        f"{fmt_num(bd, 2)} g/cm^3",
    )
    return {"q": q, "a": a, "wrongs": wrongs, "memo": m}


@bank.archetype("medium", "Soil Forming Factors", COMP, term=3)
def med_topography_aspect(rng):
    cases = [
        ("north-facing slope in South Africa (Southern Hemisphere)", "warmer and drier, resulting in faster evaporation and shallower soils",
         ["colder and wetter with deep waterlogged peat", "permanently frozen throughout the summer", "shielded from all solar radiation at midday", "identical in moisture to valley-bottom wetlands", "subject only to glacial erosion", "unable to experience chemical weathering"]),
        ("south-facing slope in South Africa (Southern Hemisphere)", "cooler and moister because it receives less direct sunlight",
         ["hotter and drier with high afternoon evaporation", "experiencing maximum midday solar radiation", "always more saline than coastal dunes", "composed purely of unweathered granite", "devoid of organic litter", "formed exclusively by wind deposition"]),
        ("steep upper slope (>25% gradient)", "thin, shallow A horizon due to rapid surface runoff and erosion",
         ["very deep alluvial B horizon", "poorly drained gleyed wetland horizon", "thick accumulation of valley-floor peat", "zero surface runoff during heavy storms", "complete absence of physical weathering"]),
    ]
    loc, ans, wrongs = rng.choice(cases)
    q = f"How does a {loc} typically influence soil temperature, moisture, and profile depth?"
    m = memo(
        f"Topographic position: {loc}",
        "Topography (aspect and slope gradient) alters solar radiation, runoff speed, and erosion versus deposition.",
        f"A {loc} is {ans}.",
        ans,
    )
    return {"q": q, "a": ans, "wrongs": wrongs, "memo": m}


# ── HARD (Analysis, Evaluation and Synthesis) ────────────────────────────────

@bank.archetype("hard", "Soil Structure and Density", EVAL, term=3)
def hard_porosity_from_bulk_density(rng):
    bd = round(rng.uniform(0.95, 1.85), 2)
    pd = 2.65
    porosity = round_half_up((1.0 - (bd / pd)) * 100.0, 1)
    q = (
        f"A compacted cultivated soil has a bulk density of ${fmt_num(bd, 2)}\\text{{ g/cm}}^3$ and a particle density of $2.65\\text{{ g/cm}}^3$. "
        f"Calculate the total percentage porosity of this soil (to 1 decimal place)."
    )
    a = fmt_qty(porosity, "%", dp=1, fixed=True)
    err_cands = [round_half_up((bd / pd) * 100.0, 1), round_half_up((1.0 - (pd / bd)) * 100.0, 1) if bd > pd else round_half_up(pd - bd, 1) * 10]
    wrongs = numeric_distractors(porosity, "%", rng, extras=err_cands, dp=1, max_val=99.0, fixed=True)
    m = memo(
        f"Bulk density (Db) = {fmt_num(bd, 2)} g/cm^3, Particle density (Dp) = 2.65 g/cm^3",
        "Total porosity (%) = [1 - (Db / Dp)] x 100.",
        f"Porosity = [1 - ({fmt_num(bd, 2)} / 2.65)] x 100 = {fmt_num(porosity, 1)}%.",
        f"{fmt_num(porosity, 1)}%",
    )
    return {"q": q, "a": a, "wrongs": wrongs, "memo": m}


@bank.archetype("hard", "Soil Texture", EVAL, term=3)
def hard_sand_vs_clay_management(rng):
    cases = [
        ("coarse sandy soil (82% sand, 8% clay)",
         "rapid drainage and low nutrient-holding capacity; apply split fertiliser dressings and add compost to boost retention",
         ["severe waterlogging; install deep subsurface tile drains immediately",
          "extreme surface crusting when wet; add coarse gravel to seal pores",
          "high swelling-shrinking cracks; flood continuously to keep clay expanded",
          "excessive organic matter retention; burn crop residues after every harvest",
          "zero leaching risk; apply the entire season's nitrogen in one pre-plant dose",
          "impermeable subsoil pan; avoid adding any organic matter"]),
        ("heavy clay soil (15% sand, 62% clay)",
         "slow drainage and poor aeration when wet; avoid tillage when too wet and incorporate organic matter to improve crumb structure",
         ["excessive leaching of water; irrigate lightly twice every day",
          "complete lack of cohesion; compact heavily with rollers after rain",
          "very low water-holding capacity; replace topsoil with pure river sand",
          "rapid downward percolation; apply soluble nitrates before heavy storms",
          "absence of micropores; remove all plant residues to speed drying",
          "high risk of wind erosion when saturated; keep soil permanently bare"]),
    ]
    soil, ans, wrongs = rng.choice(cases)
    q = f"A farmer's field has a {soil}. Evaluate its main physical limitation and the best management practice."
    m = memo(
        f"Soil texture: {soil}",
        "Macropores dominate sandy soils (rapid drainage, low retention), whereas micropores dominate clay soils (slow drainage, high retention).",
        f"Therefore, this soil exhibits {ans}.",
        ans,
    )
    return {"q": q, "a": ans, "wrongs": wrongs, "memo": m}


@bank.archetype("hard", "Soil Horizons", EVAL, term=3, visual=True)
def hard_horizon_diagnostic(rng):
    cases = [
        ("a pale, bleached E horizon directly beneath the A horizon",
         "intense downward leaching (eluviation) of clay, iron, and organic matter under high rainfall",
         ["upward capillary rise of lime in an arid desert",
          "recent deposition of fresh volcanic ash on the surface",
          "accumulation of unweathered granite boulders from a landslide",
          "deep ploughing by heavy tractors in dry sand",
          "termite mound building in semi-arid savanna",
          "accumulation of marine shells along a tidal beach"]),
        ("mottled grey and rust-orange colours in the B horizon",
         "fluctuating water table causing alternating reducing (waterlogged) and oxidising conditions",
         ["excessive wind erosion removing topsoil particles",
          "complete absence of iron minerals in the parent rock",
          "extremely rapid drainage in coarse desert sand",
          "recent application of agricultural lime on the surface",
          "intense frost shattering at the soil surface",
          "high earthworm activity in well-drained loam"]),
    ]
    obs, ans, wrongs = rng.choice(cases)
    q = f"While inspecting the soil profile diagram and a field pit, you observe {obs}. What soil-forming condition does this indicate?"
    obs_cap = obs[0].upper() + obs[1:]
    m = memo(
        f"Field observation: {obs}.",
        "Soil colour and horizon differentiation record long-term moisture, leaching, and aeration regimes.",
        f"{obs_cap} indicates {ans}.",
        f"Answer: {_cap_sent(ans)}",
    )
    return {
        "q": q,
        "a": _cap_sent(ans),
        "wrongs": [_cap_sent(w) for w in wrongs],
        "memo": m,
        "diagram": {"type": "soil_profile", "title": "Diagnostic Soil Profile"},
    }


@bank.archetype("hard", "Soil Composition", EVAL, term=3)
def hard_organic_matter_mass(rng):
    area_ha = rng.randint(2, 35)
    depth_m = rng.choice([0.15, 0.20, 0.25, 0.30])
    bd = rng.choice([1.15, 1.20, 1.25, 1.30, 1.35, 1.40, 1.45])
    om_pct = rng.choice([1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0])
    soil_vol_m3 = area_ha * 10000 * depth_m
    soil_mass_t = soil_vol_m3 * bd
    om_mass_t = round(soil_mass_t * (om_pct / 100.0), 1)
    q = (
        f"A {area_ha} ha field has a topsoil depth of {fmt_num(depth_m, 2)} m, a bulk density of {fmt_num(bd, 2)} t/m^3, "
        f"and an organic matter content of {fmt_num(om_pct, 1)}% by mass. "
        f"Calculate the total mass of organic matter (in tonnes) in this topsoil layer."
    )
    a = fmt_qty(om_mass_t, "t", dp=1)
    wrongs = numeric_distractors(om_mass_t, "t", rng, dp=1)
    m = memo(
        f"Area = {area_ha} ha = {area_ha * 10000} m^2, depth = {fmt_num(depth_m, 2)} m, Db = {fmt_num(bd, 2)} t/m^3, OM = {fmt_num(om_pct, 1)}%",
        "Soil mass = (Area x depth) x Db; Organic matter mass = Soil mass x (OM% / 100).",
        f"Volume = {int(soil_vol_m3)} m^3; Soil mass = {int(soil_mass_t)} t; OM mass = {int(soil_mass_t)} x {om_pct / 100:.3f} = {fmt_num(om_mass_t, 1)} t.",
        f"{fmt_num(om_mass_t, 1)} t",
    )
    return {"q": q, "a": a, "wrongs": wrongs, "memo": m}


if __name__ == "__main__":
    bank.save()
