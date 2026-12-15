"""Grade 10 Agricultural Sciences — Agri-Ecology (Paper 1, Term 1)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agrisci10_common import (  # noqa: E402
    COMP,
    EVAL,
    KNOW,
    AgriSci10Bank,
    fmt_num,
    fmt_qty,
    memo,
    numeric_distractors,
)

bank = AgriSci10Bank(
    filename="paper1_agrisci10_agri_ecology.json",
    prefix="agrisci10_eco",
    topic_name="Agri-Ecology",
    paper="Paper 1",
    term=1,
    default_seed=601,
)

# ---------------------------------------------------------------------------
# EASY (Knowledge and Recall)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Veld Types", KNOW)
def easy_veld_types_sa(rng):
    velds = [
        ("Sweetveld", "arid/low-rainfall areas with grasses that remain palatable and nutritious even in winter"),
        ("Sourveld", "high-rainfall, cooler areas with leached soils where grasses lose palatability and nutritional value in winter"),
        ("Mixed veld", "transitional rainfall zones containing a combination of both sweet and sour grass species"),
    ]
    ans, desc = rng.choice(velds)
    wrongs = [v[0] for v in velds if v[0] != ans] + ["Fynbos shrubland", "Irrigated lucerne pasture", "Tropical rainforest", "Hydroponic turf"]
    ctx = rng.choice(["In South African grazing management, which veld type occurs in", "Identify the veld type characterised by"])
    return {
        "q": f"{ctx} {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(f"Given: Veld = {desc}.", "SA Veld classification (CAPS Grade 10).", f"Match: {ans}.", f"Answer: {ans}."),
    }


@bank.archetype("easy", "Energy Flow in Agro-Ecosystems", KNOW, visual=True, weight=3.5)
def easy_energy_pyramid_ten_percent(rng):
    e_prod = rng.randint(15, 250) * 100
    e_prim = e_prod * 0.1
    e_sec = e_prim * 0.1
    ask_prim = rng.choice([True, False])
    ans = e_prim if ask_prim else e_sec
    target = "grazing cattle (primary consumers)" if ask_prim else "secondary consumers"
    return {
        "q": f"Pasture grasses capture ${e_prod}\\text{{ kJ}}$ of solar energy. Using the $10\\%$ energy transfer rule per trophic level, how much energy reaches {target}?",
        "a": fmt_qty(ans, "kJ", dp=0),
        "wrongs": numeric_distractors(ans, "kJ", rng, extras=[e_prod, e_prod * 0.9, ans * 2, ans / 2.0, e_sec * 0.1], dp=0),
        "memo": memo(
            f"Given: Producers $= {e_prod}\\text{{ kJ}}$, $10\\%$ transfer per trophic step.",
            "Rule: Multiply by $0.1$ for each trophic transfer.",
            f"Calculate: Primary $= {fmt_num(e_prim, 0)}\\text{{ kJ}}$, Secondary $= {fmt_num(e_sec, 0)}\\text{{ kJ}}$.",
            f"Answer: ${fmt_num(ans, 0)}\\text{{ kJ}}$.",
        ),
        "diagram": {
            "type": "ecological_pyramid",
            "unit": "kJ",
            "levels": [
                {"label": "Pasture Grass", "value": str(e_prod)},
                {"label": "Cattle", "value": str(int(e_prim))},
                {"label": "Secondary", "value": str(int(e_sec))},
                {"label": "Tertiary", "value": str(int(e_sec * 0.1))},
            ],
        },
    }


@bank.archetype("easy", "Carrying Capacity and Stocking Rate", KNOW, weight=3.5)
def easy_total_lsu_from_carrying_capacity(rng):
    lsu = rng.randint(15, 180)
    ha_per_lsu = rng.choice([2, 3, 4, 5, 6, 8, 10, 12])
    ha = lsu * ha_per_lsu
    return {
        "q": f"A farm has ${ha}\\text{{ ha}}$ of grazing veld with a carrying capacity of ${ha_per_lsu}\\text{{ ha}}\\cdot\\text{{LSU}}^{{-1}}$ (hectares per Large Stock Unit). How many LSUs can this farm sustainably support?",
        "a": fmt_qty(lsu, "LSU", dp=0),
        "wrongs": numeric_distractors(lsu, "LSU", rng, extras=[ha * ha_per_lsu, lsu * 2, lsu / 2.0, ha], dp=0),
        "memo": memo(
            f"Given: Farm area $= {ha}\\text{{ ha}}$, carrying capacity $= {ha_per_lsu}\\text{{ ha}}\\cdot\\text{{LSU}}^{{-1}}$.",
            "Formula: $\\text{Max LSU} = \\frac{\\text{Area (ha)}}{\\text{ha per LSU}}$.",
            f"Substitute: $\\frac{{{ha}}}{{{ha_per_lsu}}}$.",
            f"Answer: ${fmt_num(lsu, 0)}\\text{{ LSU}}$.",
        ),
    }


@bank.archetype("easy", "Ecological Factors", KNOW)
def easy_climatic_edaphic_biotic_factors(rng):
    factors = [
        ("Climatic factor", rng.choice(["annual rainfall", "frost frequency", "wind speed", "daylight length", "ambient temperature"])),
        ("Edaphic (soil) factor", rng.choice(["soil pH", "soil texture", "soil depth", "soil organic matter", "soil drainage"])),
        ("Topographic (physiographic) factor", rng.choice(["slope gradient", "altitude above sea level", "north-facing aspect"])),
        ("Biotic factor", rng.choice(["pollinating honeybees", "soil nitrogen-fixing bacteria", "grazing herbivores"])),
    ]
    ans, item = rng.choice(factors)
    all_cats = ["Climatic factor", "Edaphic (soil) factor", "Topographic (physiographic) factor", "Biotic factor", "Economic factor", "Legislative factor", "Genetic factor"]
    wrongs = [c for c in all_cats if c != ans]
    return {
        "q": f"In agri-ecology, how is '{item}' classified among environmental factors affecting crop and livestock production?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(f"Given: Factor = {item}.", "Ecological factors: Climatic (weather), Edaphic (soil), Topographic (terrain), Biotic (living).", f"Classify: {ans}.", f"Answer: {ans}."),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Comprehension and Application)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Carrying Capacity and Stocking Rate", COMP, weight=4.0)
def med_stocking_rate_vs_carrying_capacity(rng):
    ha = rng.randrange(60, 360, 30)
    ha_per_lsu = rng.choice([3, 4, 5, 6])
    max_lsu = ha / ha_per_lsu
    actual_lsu = int(max_lsu + rng.randint(10, 40))
    over_pct = ((actual_lsu - max_lsu) / max_lsu) * 100.0
    return {
        "q": f"A ${ha}\\text{{ ha}}$ camp has a safe carrying capacity of ${ha_per_lsu}\\text{{ ha}}\\cdot\\text{{LSU}}^{{-1}}$ (maximum ${fmt_num(max_lsu, 0)}\\text{{ LSU}}$), but a farmer currently stocks ${actual_lsu}\\text{{ LSU}}$ on it. By how many LSUs is the camp overstocked?",
        "a": fmt_qty(actual_lsu - max_lsu, "LSU", dp=0),
        "wrongs": numeric_distractors(actual_lsu - max_lsu, "LSU", rng, extras=[max_lsu, actual_lsu, actual_lsu + max_lsu, (actual_lsu - max_lsu) * 2], dp=0),
        "memo": memo(
            f"Given: Safe max $= \\frac{{{ha}}}{{{ha_per_lsu}}} = {fmt_num(max_lsu, 0)}\\text{{ LSU}}$, actual $= {actual_lsu}\\text{{ LSU}}$.",
            "Formula: $\\text{Overstocking} = \\text{Actual LSU} - \\text{Safe Max LSU}$.",
            f"Calculate: ${actual_lsu} - {fmt_num(max_lsu, 0)}$ (${fmt_num(over_pct, 1)}\\%$ overstocked).",
            f"Answer: ${fmt_num(actual_lsu - max_lsu, 0)}\\text{{ LSU}}$.",
        ),
    }


@bank.archetype("medium", "Grazing Systems", COMP, weight=3.0)
def med_rotational_grazing_paddocks(rng):
    grazing_days = rng.choice([7, 10, 14, 21])
    rest_days = rng.choice([35, 42, 49, 56, 63, 70])
    # Number of paddocks = (rest / grazing) + 1
    if rest_days % grazing_days != 0:
        return None
    paddocks = (rest_days // grazing_days) + 1
    return {
        "q": f"A farmer uses rotational grazing with ${grazing_days}\\text{{ days}}$ of grazing per camp and a ${rest_days}\\text{{ day}}$ rest period before returning to a camp. How many camps (paddocks) are needed for one herd?",
        "a": f"${paddocks}$ camps",
        "wrongs": [
            f"${paddocks - 1}$ {'camp' if paddocks - 1 == 1 else 'camps'}",
            f"${paddocks + 1}$ camps",
            f"${paddocks + 2}$ camps",
            f"${paddocks * 2}$ camps",
            f"${max(1, paddocks // 2)}$ {'camp' if max(1, paddocks // 2) == 1 else 'camps'}",
            f"${grazing_days + rest_days}$ camps",
        ],
        "memo": memo(
            f"Given: Grazing period $= {grazing_days}\\text{{ d}}$, rest period $= {rest_days}\\text{{ d}}$.",
            "Formula: $\\text{Number of camps} = \\frac{\\text{Rest period}}{\\text{Grazing period}} + 1$.",
            f"Substitute: $\\frac{{{rest_days}}}{{{grazing_days}}} + 1$.",
            f"Answer: ${paddocks}$ camps.",
        ),
    }


@bank.archetype("medium", "Grazing Systems", COMP)
def med_sweetveld_vs_sourveld_management(rng):
    return {
        "q": "Why must farmers in sourveld regions provide protein/energy winter licks or planted pastures during winter, unlike sweetveld farmers?",
        "a": "Sourveld grasses translocate nutrients to their roots in winter, becoming unpalatable and low in protein, whereas sweetveld retains nutritive value.",
        "wrongs": [
            "Sourveld has acidic soil that poisons cattle only in summer.",
            "Sweetveld grasses die completely every winter and cannot be grazed.",
            "Sourveld receives zero rainfall in summer.",
            "Cattle refuse to drink water in sourveld regions.",
            "Sweetveld grasses contain twice as much lignin in winter as sourveld.",
            "Sourveld only supports sheep, never cattle.",
        ],
        "memo": memo(
            "Given: Winter grazing management in sourveld vs sweetveld.",
            "Veld ecology: Sourveld loses palatability/nutrients after frost; sweetveld stays nutritious.",
            "Management: Supplement sourveld livestock in winter.",
            "Answer: Sourveld becomes unpalatable and low in nutrients in winter.",
        ),
    }


@bank.archetype("medium", "Energy Flow in Agro-Ecosystems", COMP, visual=True, weight=3.0)
def med_reverse_energy_pyramid_stocking(rng):
    e_sec = rng.randint(15, 250)
    e_prod = e_sec * 100
    return {
        "q": f"If secondary consumers in a farm ecosystem receive ${e_sec}\\text{{ kJ}}$ of energy, how much energy was originally captured by the pasture producers (assuming $10\\%$ transfer at each step)?",
        "a": fmt_qty(e_prod, "kJ", dp=0),
        "wrongs": numeric_distractors(e_prod, "kJ", rng, extras=[e_sec * 10, e_sec * 1000, e_prod * 2, e_prod / 2.0], dp=0),
        "memo": memo(
            f"Given: Secondary consumers $= {e_sec}\\text{{ kJ}}$ (2 steps from producers).",
            "Rule: Multiply by $10^2 = 100$ to step back to producers.",
            f"Calculate: ${e_sec} \\times 100$.",
            f"Answer: ${e_prod}\\text{{ kJ}}$.",
        ),
        "diagram": {
            "type": "ecological_pyramid",
            "unit": "kJ",
            "levels": [
                {"label": "Producers", "value": str(e_prod)},
                {"label": "Primary", "value": str(e_sec * 10)},
                {"label": "Secondary", "value": str(e_sec)},
                {"label": "Tertiary", "value": str(round(e_sec * 0.1, 1))},
            ],
        },
    }


# ---------------------------------------------------------------------------
# HARD (Analysis, Evaluation and Synthesis)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Carrying Capacity and Stocking Rate", EVAL, weight=4.0)
def hard_mixed_herd_lsu_conversion(rng):
    # 1 mature cow = 1.0 LSU; 6 sheep = 1.0 LSU (or 5 sheep = 1 LSU; state explicitly!)
    n_cattle = rng.randint(15, 65)
    n_sheep = rng.randrange(30, 240, 30)
    total_lsu = n_cattle + (n_sheep // 6)
    ha_per_lsu = rng.choice([4, 5, 6])
    req_ha = total_lsu * ha_per_lsu
    return {
        "q": f"A mixed livestock farmer owns ${n_cattle}$ mature beef cattle ($1\\text{{ cow}} = 1\\text{{ LSU}}$) and ${n_sheep}$ sheep ($6\\text{{ sheep}} = 1\\text{{ LSU}}$). If the veld carrying capacity is ${ha_per_lsu}\\text{{ ha}}\\cdot\\text{{LSU}}^{{-1}}$, calculate the minimum farm area (in hectares) required.",
        "a": fmt_qty(req_ha, "ha", dp=0),
        "wrongs": numeric_distractors(req_ha, "ha", rng, extras=[(n_cattle + n_sheep) * ha_per_lsu, total_lsu, req_ha * 2, req_ha / 2.0], dp=0),
        "memo": memo(
            f"Given: Cattle $= {n_cattle}\\text{{ LSU}}$, Sheep $= {n_sheep} / 6 = {n_sheep // 6}\\text{{ LSU}}$, carrying capacity $= {ha_per_lsu}\\text{{ ha}}\\cdot\\text{{LSU}}^{{-1}}$.",
            "Steps: $\\text{Total LSU} = \\text{Cattle} + \\frac{\\text{Sheep}}{6}$; $\\text{Area} = \\text{Total LSU} \\times \\text{ha}\\cdot\\text{LSU}^{-1}$.",
            f"Calculate: $\\text{{Total LSU}} = {total_lsu}$, $\\text{{Area}} = {total_lsu} \\times {ha_per_lsu}$.",
            f"Answer: ${req_ha}\\text{{ ha}}$.",
        ),
    }


@bank.archetype("hard", "Grazing Systems", EVAL, weight=3.0)
def hard_overgrazing_selective_vs_nonselective(rng):
    return {
        "q": "Continuous overgrazing in sweetveld causes desirable climax ('decreaser') grasses to disappear and be replaced by unpalatable pioneer ('increaser') species and bare patches. Explain why this happens.",
        "a": "Livestock selectively graze palatable decreaser grasses repeatedly without rest, exhausting their root reserves and allowing unpalatable weeds/pioneers to outcompete them.",
        "wrongs": [
            "Cattle prefer eating unpalatable pioneer grasses first.",
            "Overgrazing increases soil organic matter and water infiltration.",
            "Decreaser grasses turn into sourveld overnight.",
            "Bare patches prevent soil erosion by wind and rain.",
            "Resting veld for 60 days kills all palatable grasses.",
            "Manure from cattle sterilises the soil.",
        ],
        "memo": memo(
            "Given: Ecological succession under continuous overgrazing.",
            "Range ecology: Palatable decreaser species need recovery periods to replenish root carbohydrates.",
            "Consequence: Veld condition score drops and erosion risk rises.",
            "Answer: Repeated selective grazing exhausts palatable grasses' root reserves.",
        ),
    }


@bank.archetype("hard", "Ecological Factors", EVAL, weight=2.5)
def hard_climate_change_adaptation_strategy(rng):
    drought_pct = rng.choice([20, 25, 30, 35])
    return {
        "q": f"If regional rainfall drops by ${drought_pct}\\%$ over a 5-year drought, which adaptive grazing-management decision prevents permanent veld degradation?",
        "a": "Reduce stocking rate in proportion to reduced forage production, and adopt rotational grazing with longer rest periods.",
        "wrongs": [
            f"Increase stocking rate by ${drought_pct}\\%$ to trample the soil harder.",
            "Graze all camps simultaneously for the entire year.",
            "Burn the remaining dry grass every month.",
            "Switch from drought-hardy Nguni cattle to high-water-demand dairy breeds.",
            "Eliminate all rest periods between grazing cycles.",
            "Plough steep veld slopes during heavy winds.",
        ],
        "memo": memo(
            f"Given: ${drought_pct}\\%$ rainfall reduction.",
            "Drought management: Match animal demand (LSU) to available forage carrying capacity.",
            "Evaluate: Destocking early + longer camp rest protects perennial grass crowns.",
            "Answer: Reduce stocking rate and lengthen rest periods.",
        ),
    }


@bank.archetype("hard", "Veld Types", EVAL)
def hard_biomes_agricultural_suitability(rng):
    cases = [
        ("Karoo (Nama-Karoo / Succulent Karoo)", "extensive sheep and Angora goat farming", "Low, erratic rainfall (~150–300 mm/yr) cannot support dryland maize, but drought-tolerant dwarf shrubs suit extensive small-stock browsing."),
        ("Highveld Grassland", "commercial maize production and beef/dairy cattle", "Summer rainfall (~600–850 mm/yr), fertile soils, and open grass cover suit summer grain crops and grazing."),
    ]
    biome, enterprise, why = rng.choice(cases)
    return {
        "q": f"Why is the {biome} best suited to {enterprise} rather than intensive tropical fruit farming?",
        "a": why,
        "wrongs": [
            "Because South African law prohibits fruit farming outside Gauteng.",
            "Because the biome receives 3 000 mm of winter rain per year.",
            "Because frost-free tropical conditions occur year-round in every biome.",
            "Because sheep and maize require zero water.",
            "Because soils in that biome contain 90% organic matter.",
            "Because all crops grow identically in every biome.",
        ],
        "memo": memo(f"Given: {biome} -> {enterprise}.", "Agro-ecological matching: Climate, rainfall seasonality, and soil determine sustainable land use.", f"Explain: {why}", f"Answer: {why}"),
    }


if __name__ == "__main__":
    bank.save()
