"""Grade 10 Life Sciences — Biosphere to Ecosystems (Paper 2, Term 3)."""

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
    filename="paper2_lifesci10_biosphere_ecosystems.json",
    prefix="lifesci10_eco",
    topic_name="Biosphere to Ecosystems",
    paper="Paper 2",
    term=3,
    default_seed=307,
)

# ---------------------------------------------------------------------------
# EASY (Knowing Science / Understanding Science)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "South African Biomes", KNOW)
def easy_sa_biomes(rng):
    biomes = [
        ("Fynbos", "Western Cape winter-rainfall biome famous for proteas, ericas, restios, and fire-adapted biodiversity"),
        ("Savanna", "largest South African biome featuring grassy ground cover with scattered umbrella-shaped acacia/marula trees and Big Five wildlife"),
        ("Grassland", "Highveld summer-rainfall biome dominated by grasses with very few trees due to frost and fire"),
        ("Succulent Karoo", "arid winter-rainfall biome on the West Coast rich in fleshy water-storing succulents"),
        ("Nama-Karoo", "semi-arid central plateau biome with summer rainfall, dwarf shrubs, and sheep farming"),
        ("Forest", "smallest South African biome with tall evergreen trees and closed canopy (e.g. Knysna and Tsitsikamma)"),
    ]
    ans, desc = rng.choice(biomes)
    wrongs = [b[0] for b in biomes if b[0] != ans] + ["Tundra", "Boreal taiga"]
    ctx = rng.choice(["Which South African biome is the", "Identify the SA terrestrial biome described as the", "In South African ecology, which biome is the"])
    return {
        "q": f"{ctx} {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Biome description = {desc}.",
            "South African Biomes (CAPS Grade 10): Fynbos, Savanna, Grassland, Succulent Karoo, Nama-Karoo, Forest, Thicket.",
            f"Match: {ans}.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("easy", "Abiotic and Biotic Factors", KNOW)
def easy_abiotic_vs_biotic(rng):
    abiotic = ["soil pH", "temperature", "light intensity", "rainfall", "wind speed", "soil moisture", "altitude"]
    biotic = ["herbivores", "decomposer bacteria", "predators", "pollinating bees", "parasitic fungi", "shade trees"]
    ask_abio = rng.choice([True, False])
    if ask_abio:
        ans = rng.choice(abiotic)
        wrongs = rng.sample(biotic, 6)
        return {
            "q": f"Which factor in a terrestrial ecosystem is an abiotic (non-living physical/chemical) factor: {', '.join(wrongs + [ans])}?",
            "a": ans.capitalize(),
            "wrongs": [w.capitalize() for w in wrongs],
            "memo": memo(
                "Definition: Abiotic factors are non-living physical/chemical conditions; biotic factors are living organisms.",
                f"Classify: {ans.capitalize()} is non-living (abiotic).",
                "Apply: Unlike herbivores or bacteria, it is a physical/chemical condition.",
                f"Answer: {ans.capitalize()}.",
            ),
        }
    ans = rng.choice(biotic)
    wrongs = rng.sample(abiotic, 6)
    return {
        "q": f"Identify the biotic (living) factor in an ecosystem from the list: {', '.join(wrongs + [ans])}.",
        "a": ans.capitalize(),
        "wrongs": [w.capitalize() for w in wrongs],
        "memo": memo(
            "Definition: Biotic factors are living organisms and their interactions.",
            f"Classify: {ans.capitalize()} is living (biotic).",
            "Apply: Unlike temperature or pH, it is a living organism.",
            f"Answer: {ans.capitalize()}.",
        ),
    }


@bank.archetype("easy", "Trophic Levels and Pyramids", KNOW, visual=True, weight=3.5)
def easy_ten_percent_one_step(rng):
    e_prod = rng.choice([1000, 2000, 2500, 4000, 5000, 8000, 10000, 12000, 15000, 20000, 50000])
    e_prim = e_prod * 0.1
    e_sec = e_prim * 0.1
    e_tert = e_sec * 0.1
    ask_prim = rng.choice([True, False])
    ans = e_prim if ask_prim else e_sec
    target = "primary consumers" if ask_prim else "secondary consumers"
    return {
        "q": f"In a grassland food chain, producers capture ${e_prod}\\text{{ kJ}}$ of energy. Using the $10\\%$ energy transfer rule between trophic levels, how much energy is available to the {target}?",
        "a": fmt_qty(ans, "kJ", dp=0),
        "wrongs": numeric_distractors(ans, "kJ", rng, extras=[e_prod, e_tert, e_prod * 0.9, ans * 2, ans / 2.0, ans * 10], dp=0),
        "memo": memo(
            f"Given: Producers $= {e_prod}\\text{{ kJ}}$, $10\\%$ transfer per level.",
            "Rule: Each trophic level receives $10\\%$ ($\\times 0.1$) of the previous level's energy.",
            f"Calculate: Primary $= {fmt_num(e_prim, 0)}\\text{{ kJ}}$; Secondary $= {fmt_num(e_sec, 0)}\\text{{ kJ}}$.",
            f"Answer: ${fmt_num(ans, 0)}\\text{{ kJ}}$.",
        ),
        "diagram": {
            "type": "ecological_pyramid",
            "unit": "kJ",
            "levels": [
                {"label": "Producers", "value": str(e_prod)},
                {"label": "Primary", "value": str(int(e_prim))},
                {"label": "Secondary", "value": str(int(e_sec))},
                {"label": "Tertiary", "value": str(int(e_tert))},
            ],
        },
    }


@bank.archetype("easy", "Nutrient Cycles", KNOW)
def easy_carbon_and_nitrogen_cycles(rng):
    procs = [
        ("Photosynthesis", "removes carbon dioxide ($\\text{CO}_2$) from the atmosphere and fixes it into organic glucose in plants"),
        ("Cellular respiration", "releases carbon dioxide ($\\text{CO}_2$) back into the atmosphere as living organisms break down glucose"),
        ("Nitrogen fixation", "converts atmospheric nitrogen gas ($\\text{N}_2$) into ammonia/nitrates via Rhizobium bacteria in legume root nodules or lightning"),
        ("Denitrification", "converts soil nitrates back into atmospheric nitrogen gas ($\\text{N}_2$) under anaerobic conditions"),
        ("Nitrification", "oxidises ammonium ions ($\\text{NH}_4^+$) into nitrites ($\\text{NO}_2^-$) and nitrates ($\\text{NO}_3^-$) for plant uptake"),
    ]
    ans, desc = rng.choice(procs)
    wrongs = [p[0] for p in procs if p[0] != ans] + ["Transpiration", "Eutrophication"]
    return {
        "q": f"In ecosystem nutrient cycling, which process {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Cycle process = {desc}.",
            "Carbon & Nitrogen cycles (CAPS Grade 10).",
            f"Match: {ans}.",
            f"Answer: {ans}.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Understanding Science / Applying Scientific Knowledge)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Trophic Levels and Pyramids", APP, visual=True, weight=4.0)
def med_multi_level_energy_or_reverse(rng):
    e_tert = rng.randint(5, 950)
    e_sec = e_tert * 10
    e_prim = e_sec * 10
    e_prod = e_prim * 10
    return {
        "q": f"A tertiary consumer (eagle) at the top of a food chain receives ${e_tert}\\text{{ kJ}}$ of energy. Assuming $10\\%$ energy transfer efficiency at each trophic step, how much energy was originally stored in the producers?",
        "a": fmt_qty(e_prod, "kJ", dp=0),
        "wrongs": numeric_distractors(e_prod, "kJ", rng, extras=[e_sec, e_prim, e_prod * 10, e_prod / 10, e_tert * 30], dp=0),
        "memo": memo(
            f"Given: Tertiary consumer $= {e_tert}\\text{{ kJ}}$ (3 trophic transfers from producers).",
            "Rule: Moving down each level multiplies by $10$ ($\\times 10^3 = \\times 1000$ for 3 steps).",
            f"Calculate: ${e_tert} \\times 1000$.",
            f"Answer: ${e_prod}\\text{{ kJ}}$.",
        ),
        "diagram": {
            "type": "ecological_pyramid",
            "unit": "kJ",
            "levels": [
                {"label": "Producers", "value": "?"},
                {"label": "Primary", "value": str(e_prim)},
                {"label": "Secondary", "value": str(e_sec)},
                {"label": "Tertiary", "value": str(e_tert)},
            ],
        },
    }


@bank.archetype("medium", "Trophic Levels and Pyramids", UND)
def med_why_only_ten_percent_transferred(rng):
    return {
        "q": "Why is roughly $90\\%$ of energy lost at each trophic transfer in a food chain, limiting most food chains to 4 or 5 trophic levels?",
        "a": "Energy is lost mainly as heat during cellular respiration, in undigested/egested waste, and in inedible body parts.",
        "wrongs": [
            "Decomposers destroy $90\\%$ of the sunlight before plants can absorb it.",
            "Top predators store $100\\%$ of all energy in their bones.",
            "Plants only transfer nitrogen, not chemical energy.",
            "Energy is converted into matter at each trophic level.",
            "Herbivores eat $100\\%$ of all plant roots and trunks.",
            "Secondary consumers do not carry out cellular respiration.",
        ],
        "memo": memo(
            "Given: Ecological energy pyramid efficiency (~10%).",
            "Concept: Energy cannot be recycled; most is dissipated as heat via respiration or lost in faeces/unconsumed tissues.",
            "Consequence: Too little energy remains beyond 4–5 levels to support a viable population.",
            "Answer: Lost as heat in respiration, undigested waste, and inedible parts.",
        ),
    }


@bank.archetype("medium", "Food Chains and Webs", APP, weight=2.5)
def med_food_web_removal_impact(rng):
    # Grass -> Locust -> Frog -> Snake -> Eagle
    scenarios = [
        ("all frogs are wiped out by a disease", "Locust numbers increase due to less predation, while snake numbers decrease due to less food.", "frog"),
        ("locusts are eliminated by heavy pesticide spraying", "Grass biomass increases while frog and snake populations decrease due to food shortage.", "locust"),
        ("eagles are removed by illegal poisoning", "Snake numbers increase initially (fewer predators), causing frog numbers to drop.", "eagle"),
    ]
    event, ans, target = rng.choice(scenarios)
    return {
        "q": f"In the food chain Grass $\\to$ Locust $\\to$ Frog $\\to$ Snake $\\to$ Eagle, predict the immediate effect if {event}.",
        "a": ans,
        "wrongs": [
            f"All organisms in the food chain immediately double in number.",
            "Grass dies out completely because frogs pollinate grass.",
            "Eagles begin eating grass directly.",
            "Energy flow reverses from eagles back to locusts.",
            "No other species in the food chain is affected.",
            f"The {target} population increases immediately.",
        ],
        "memo": memo(
            f"Given: Chain Grass -> Locust -> Frog -> Snake -> Eagle; {event}.",
            "Food-web rule: Removing a trophic link increases its prey population and decreases its predator population.",
            f"Predict: {ans}",
            f"Answer: {ans}",
        ),
    }


@bank.archetype("medium", "Abiotic and Biotic Factors", UND)
def med_physiographic_aspect_slope(rng):
    hem = "Southern Hemisphere (South Africa)"
    north = rng.choice([True, False])
    if north:
        return {
            "q": f"In the {hem}, why do north-facing mountain slopes generally have warmer, drier microclimates than south-facing slopes?",
            "a": "North-facing slopes receive more direct sunlight throughout the day, increasing temperature and evaporation.",
            "wrongs": [
                "South-facing slopes receive more direct midday sunlight in South Africa.",
                "North-facing slopes are always at higher altitude.",
                "Gravity pulls rainwater only onto south-facing slopes.",
                "North-facing slopes have no soil.",
                "Wind never blows on south-facing slopes.",
                "South-facing slopes are closer to the equator.",
            ],
            "memo": memo(
                f"Given: Physiographic factor (aspect) in {hem}.",
                "Aspect rule: In the Southern Hemisphere, the sun tracks across the northern sky, so north-facing slopes receive more insolation.",
                "Apply: Warmer, drier conditions favour drought-tolerant plants on north slopes.",
                "Answer: North-facing slopes receive more direct sunlight.",
            ),
        }
    return {
        "q": "Why does increasing altitude on a mountain generally cause air temperature to decrease and wind exposure to increase?",
        "a": "Higher altitudes have thinner air that retains less heat and fewer windbreaks, producing colder, windier conditions.",
        "wrongs": [
            "Higher altitudes are further from the sun in space, making them colder.",
            "Soil pH increases to 14 at the top of every mountain.",
            "Plants at the summit absorb all thermal energy.",
            "Air pressure increases with altitude.",
            "Oxygen turns into nitrogen above 1000 m.",
            "Rainfall stops completely above 500 m.",
        ],
        "memo": memo(
            "Given: Physiographic factor (altitude).",
            "Altitude rule: Temperature drops ~0.65°C per 100 m elevation; wind speed increases.",
            "Apply: Creates distinct altitudinal vegetation zones.",
            "Answer: Thinner air retains less heat and wind exposure is higher.",
        ),
    }


@bank.archetype("medium", "Abiotic and Biotic Factors", APP, weight=3.5)
def med_quadrat_population_estimate(rng):
    area_tot = rng.choice([100, 150, 200, 250, 300, 400, 500, 600, 800, 1000])
    q_area = rng.choice([1, 2, 4, 5, 10])
    mean_per_q = rng.randint(3, 28)
    est = (mean_per_q / q_area) * area_tot
    species = rng.choice(["aloe plants", "proteas", "grasshoppers", "dandelion rosettes", "earthworms"])
    return {
        "q": f"An ecologist samples {species} in a ${area_tot}\\text{{ m}}^{{2}}$ field using ${q_area}\\text{{ m}}^{{2}}$ quadrats and finds an average of ${mean_per_q}$ individuals per quadrat. Estimate the total population of {species} in the field.",
        "a": f"${int(round(est))}$",
        "wrongs": numeric_distractors(round(est), "", rng, extras=[mean_per_q * area_tot, est / 2.0, est * 2.0, area_tot / q_area, est + 50], dp=0),
        "memo": memo(
            f"Given: Field area $= {area_tot}\\text{{ m}}^{{2}}$, quadrat $= {q_area}\\text{{ m}}^{{2}}$, mean $= {mean_per_q}$.",
            "Formula: $\\text{Estimated population} = \\frac{\\text{Mean per quadrat}}{\\text{Quadrat area}} \\times \\text{Total area}$.",
            f"Substitute: $\\frac{{{mean_per_q}}}{{{q_area}}} \\times {area_tot}$.",
            f"Answer: ${int(round(est))}$ individuals.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Applying Scientific Knowledge / Evaluating, Analysing & Synthesising)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Trophic Levels and Pyramids", APP, weight=3.5)
def hard_custom_efficiency_transfer(rng):
    e_prod = rng.choice([2000, 4000, 5000, 8000, 10000, 20000])
    eff1 = rng.choice([8, 10, 12, 15])
    eff2 = rng.choice([10, 12, 15, 20])
    e_prim = e_prod * (eff1 / 100.0)
    e_sec = e_prim * (eff2 / 100.0)
    return {
        "q": f"In a wetland ecosystem, algae produce ${e_prod}\\text{{ kJ}}$ of energy. Herbivorous fish assimilate ${eff1}\\%$ of this energy, and piscivorous birds assimilate ${eff2}\\%$ of the fish's energy. Calculate the energy assimilated by the birds.",
        "a": fmt_qty(e_sec, "kJ", dp=1),
        "wrongs": numeric_distractors(e_sec, "kJ", rng, extras=[e_prim, e_prod * 0.01, e_sec * 2, e_sec / 2.0, e_prod * ((eff1 + eff2) / 100.0)], dp=1),
        "memo": memo(
            f"Given: Producers $= {e_prod}\\text{{ kJ}}$, step 1 $= {eff1}\\%$, step 2 $= {eff2}\\%$.",
            "Formula: $E_{\\text{birds}} = E_{\\text{prod}} \\times \\frac{\\text{eff}_1}{100} \\times \\frac{\\text{eff}_2}{100}$.",
            f"Calculate: $E_{{\\text{{fish}}}} = {fmt_num(e_prim, 1)}\\text{{ kJ}}$, $E_{{\\text{{birds}}}} = {fmt_num(e_prim, 1)} \\times \\frac{{{eff2}}}{{100}}$.",
            f"Answer: ${fmt_num(e_sec, 1)}\\text{{ kJ}}$.",
        ),
    }


@bank.archetype("hard", "Trophic Levels and Pyramids", EVAL, weight=2.5)
def hard_inverted_pyramid_of_numbers(rng):
    n_trees = rng.randint(2, 10)
    n_insects = rng.randint(500, 3000)
    n_birds = rng.randint(20, 80)
    return {
        "q": f"An ecologist counts ${n_trees}$ large marula trees, ${n_insects}$ leaf-eating caterpillars, and ${n_birds}$ insectivorous birds in a savanna plot. Why is the pyramid of numbers inverted at the base, whereas the pyramid of energy remains upright?",
        "a": "A few huge trees have massive biomass and energy compared to tiny caterpillars, and energy always decreases upward due to ~90% loss per trophic level.",
        "wrongs": [
            "Caterpillars produce more energy by photosynthesis than marula trees.",
            "Energy increases at higher trophic levels in savannas.",
            "Birds have greater total biomass than marula trees.",
            "Pyramids of energy can also be inverted in summer.",
            "Trees are primary consumers rather than producers.",
            "Caterpillars are decomposers that add energy to trees.",
        ],
        "memo": memo(
            f"Given: ${n_trees}$ trees → ${n_insects}$ caterpillars → ${n_birds}$ birds.",
            "Ecological pyramids: Pyramids of numbers can invert when producers are large; pyramids of energy are ALWAYS upright (Second Law of Thermodynamics).",
            "Explain: Each large tree supports hundreds of tiny herbivores, while energy still drops ~90% per step.",
            "Answer: Huge trees have massive energy/biomass, and energy always decreases upward.",
        ),
    }


@bank.archetype("hard", "Nutrient Cycles", EVAL)
def hard_deforestation_carbon_cycle(rng):
    area_ha = rng.choice([50, 100, 200, 500])
    return {
        "q": f"If ${area_ha}\\text{{ hectares}}$ of indigenous forest are cleared and burned for agriculture, how does this affect the atmospheric carbon cycle in two distinct ways?",
        "a": "Burning releases stored carbon directly as $\\text{CO}_2$, and removing trees reduces future $\\text{CO}_2$ uptake by photosynthesis.",
        "wrongs": [
            "Burning removes $\\text{CO}_2$ from the air and increases oxygen levels.",
            "Removing trees increases photosynthesis in the soil.",
            "Burning converts $\\text{CO}_2$ into nitrogen gas.",
            "Trees release only oxygen during burning.",
            "Deforestation stops cellular respiration in all animals.",
            "Soil bacteria immediately freeze all carbon.",
        ],
        "memo": memo(
            f"Given: Clearing and burning ${area_ha}\\text{{ ha}}$ of forest.",
            "Carbon cycle: Combustion oxidises organic carbon to $\\text{CO}_2$; fewer trees means less photosynthetic carbon fixation.",
            "Consequence: Net increase in atmospheric $\\text{CO}_2$ (enhanced greenhouse effect).",
            "Answer: Releases stored $\\text{CO}_2$ and reduces photosynthetic $\\text{CO}_2$ uptake.",
        ),
    }


@bank.archetype("hard", "Trophic Levels and Pyramids", APP, weight=2.5)
def hard_bioaccumulation_or_biomass_ratio(rng):
    # Biomass ratio: producer biomass vs consumer biomass
    b_prod = rng.randint(1500, 6000)
    b_prim = rng.randint(120, 450)
    ratio = b_prod / b_prim
    return {
        "q": f"In a grassland quadrat, the dry biomass of grasses (producers) is ${b_prod}\\text{{ g}}\\cdot\\text{{m}}^{{-2}}$ and that of herbivorous grasshoppers is ${b_prim}\\text{{ g}}\\cdot\\text{{m}}^{{-2}}$. Calculate the ratio of producer biomass to primary-consumer biomass (to 1 decimal place).",
        "a": f"${fmt_num(ratio, 1)} : 1$",
        "wrongs": [
            f"$1 : {fmt_num(ratio, 1)}$",
            f"${fmt_num(ratio * 2, 1)} : 1$",
            f"${fmt_num(ratio / 2.0, 1)} : 1$",
            f"${fmt_num(ratio + 5.0, 1)} : 1$",
            f"${fmt_num(max(1.1, ratio - 3.0), 1)} : 1$",
            f"${fmt_num(b_prod - b_prim, 0)} : 1$",
        ],
        "memo": memo(
            f"Given: Producer biomass $= {b_prod}$, Primary consumer biomass $= {b_prim}\\text{{ g}}\\cdot\\text{{m}}^{{-2}}$.",
            "Formula: $\\text{Ratio} = \\frac{B_{\\text{prod}}}{B_{\\text{prim}}} : 1$.",
            f"Calculate: $\\frac{{{b_prod}}}{{{b_prim}}} = {fmt_num(ratio, 1)}$.",
            f"Answer: ${fmt_num(ratio, 1)} : 1$.",
        ),
    }


if __name__ == "__main__":
    bank.save()
