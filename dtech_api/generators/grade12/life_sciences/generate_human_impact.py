import json
import os
import random
import sys
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _life_common import (
    bio_numeric_distractors,
    get_target_counts,
    make_adder,
    run_balanced_builders,
)

TOPIC_LABEL = "Human Impact on the Environment"
PAPER = "Paper 1"


def generate_questions() -> List[Dict]:
    rng = random.Random(random.getrandbits(64))

    targets = get_target_counts(300, 500, 200)
    questions: List[Dict] = []
    seen_texts = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen_texts, counts, targets, TOPIC_LABEL, PAPER)

    # ── EASY POOL ─────────────────────────────────────────────────────────────
    POLLUTANTS = [
        ("Chlorofluorocarbons (CFCs)", "stratospheric ozone layer depletion allowing increased UV-B radiation",
         ["Carbon dioxide (CO₂)", "Methane (CH₄)", "Nitrogen gas (N₂)", "Oxygen gas (O₂)", "Phosphate runoff", "Water vapour"]),
        ("Excess nitrates and phosphates from fertilisers", "algal blooms and cultural eutrophication that depletes dissolved oxygen",
         ["Chlorofluorocarbons (CFCs)", "Stratospheric ozone", "Argon gas", "Lead particulates", "Asbestos fibres", "Silica dust"]),
        ("Acid mine drainage (sulphuric acid + heavy metals)", "acidifying rivers, leaching toxic metals, and killing freshwater invertebrates",
         ["Ozone-depleting aerosols", "Thermal cooling towers", "Organic compost mulch", "Photochemical smog only", "Clean hydroelectric tailwater", "Nitrogen fixation"]),
        ("Heated industrial cooling water discharged into a river", "thermal pollution that lowers dissolved oxygen solubility and stresses fish",
         ["Eutrophication", "Ozone depletion", "Biomagnification of plastics", "Salinisation", "Desertification", "Stratospheric cooling"]),
        ("Methane (CH₄) from cattle feedlots and anaerobic landfills", "enhanced greenhouse effect trapping outgoing infrared terrestrial radiation",
         ["Stratospheric ozone layer depletion", "Acid rain neutralisation", "Increased dissolved river oxygen", "Rapid coral calcification", "Ozone layer thickening", "Decreased solar irradiance"]),
        ("Alien invasive black wattle (Acacia mearnsii) and Eucalyptus trees", "excessive groundwater extraction and displacement of indigenous fynbos",
         ["Ozone hole widening", "Thermal river pollution", "Atmospheric nitrogen depletion", "Ocean plastic fragmentation", "Acid rain buffering", "Coral bleaching"]),
    ]

    CONCEPTS = [
        ("Enhanced greenhouse effect", "trapping of excess long-wave infrared radiation by rising atmospheric CO₂, CH₄, and N₂O",
         ["Ozone depletion", "Eutrophication", "Biomagnification", "Desertification", "Thermal inversion"]),
        ("Food security", "all people having reliable physical, social, and economic access to sufficient safe, nutritious food",
         ["Monoculture intensification", "Soil salinisation", "Eutrophication", "Poaching deterrence", "Bioaccumulation"]),
        ("Carbon footprint", "total greenhouse gas emissions (CO₂ equivalents) caused directly and indirectly by a person, product, or household",
         ["Ecological carrying capacity", "Biological oxygen demand", "Biochemical niche", "Stratospheric index", "Aquatic turbidity"]),
        ("Monoculture farming", "cultivating a single crop species over vast areas, decreasing biodiversity and increasing pest vulnerability",
         ["Crop rotation", "Biological pest control", "Contour ploughing", "Permaculture", "Mixed intercropping"]),
        ("Biological control of alien plants", "introducing a host-specific natural enemy such as a weevil or rust fungus from the weed's native habitat",
         ["Broad-spectrum aerial herbicides", "Slash-and-burn clearing", "Monoculture afforestation", "Deep borehole pumping", "Dredging wetlands"]),
        ("Leachate", "toxic liquid formed when rainwater percolates through landfill waste, dissolving chemicals that risk polluting groundwater",
         ["Compost humus", "Biogas methane", "Treated greywater", "Acid mine drainage", "Eutrophication runoff", "Sewage effluent"]),
    ]

    def b_easy_pollutant_effect(r: random.Random) -> bool:
        sa_region = r.choice(["Gauteng", "Mpumalanga Highveld", "Western Cape", "KwaZulu-Natal", "Limpopo", "Eastern Cape"])
        pol, eff, wrs = r.choice(POLLUTANTS)
        pol_inline = pol if pol[:2] in ("CH", "CO", "SO", "CF") else (pol[0].lower() + pol[1:])
        if "Acacia" in pol:
            pol_inline = "alien invasive black wattle (Acacia mearnsii) and Eucalyptus trees"
        if r.random() < 0.5:
            q = f"In a {sa_region} environmental monitoring report, which environmental factor or pollutant causes {eff}?"
            return add_q("easy", "Pollution & Atmosphere", q, pol, wrs,
                         f"{pol} causes {eff}.", "Knowledge")
        q = f"What is the primary ecological consequence of {pol_inline} in South African ecosystems (e.g., in {sa_region})?"
        other_effs = [p[1].capitalize() for p in POLLUTANTS if p[0] != pol] + [
            "Permanent thickening of stratospheric ozone over Antarctica",
            "Rapid conversion of atmospheric nitrogen into fossil coal",
        ]
        return add_q("easy", "Pollution & Atmosphere", q, eff.capitalize(), other_effs,
                     f"{pol} results in {eff}.", "Comprehension")

    def b_easy_concept_def(r: random.Random) -> bool:
        term, defn, wrs = r.choice(CONCEPTS)
        ctx = r.choice(["CAPS Life Sciences report", "municipal sustainability audit", "DBE environmental assessment", "agricultural policy brief"])
        q = f"In a {ctx}, which term is defined as {defn}?"
        return add_q("easy", "Environmental Concepts", q, term, wrs,
                     f"{term}: {defn}.", "Knowledge")

    def b_easy_food_security_calc(r: random.Random) -> bool:
        # Continuous tonnage & loss calculation
        harvest_t = r.randint(120, 850)
        loss_pct = r.randint(14, 38)
        lost_t = round(harvest_t * loss_pct / 100.0, 1)
        usable_t = round(harvest_t - lost_t, 1)
        crop = r.choice(["maize", "wheat", "sorghum", "potato", "soybean", "sunflower"])
        q = (f"A commercial farm harvests ${harvest_t}\\text{{ tonnes}}$ of {crop}, but ${loss_pct}\\%$ is spoiled post-harvest due to pests and poor storage. "
             f"Calculate the mass of usable {crop} remaining for consumption.")
        ans, wrs = bio_numeric_distractors(usable_t, unit=" tonnes", decimals=1, custom_vals=[
            lost_t,
            round(harvest_t * (1.0 + loss_pct / 100.0), 1),
            round(harvest_t - loss_pct, 1),
            round(usable_t * 0.5, 1),
            round(harvest_t / (1.0 + loss_pct / 100.0), 1),
        ])
        return add_q("easy", "Food Security", q, ans, wrs,
                     f"Spoiled mass = ${harvest_t} \\times {loss_pct}/100 = {lost_t}\\text{{ t}}$. Usable mass = ${harvest_t} - {lost_t} = {usable_t}\\text{{ tonnes}}$.",
                     "Routine Procedures")

    def b_easy_recycling_pct(r: random.Random) -> bool:
        total_kg = r.randint(180, 950)
        recycled_kg = r.randint(int(total_kg * 0.18), int(total_kg * 0.62))
        pct = round((recycled_kg / total_kg) * 100.0, 1)
        town = r.choice(["school", "household", "community centre", "office block", "municipality"])
        q = (f"A {town} produces ${total_kg}\\text{{ kg}}$ of solid waste in one month and diverts ${recycled_kg}\\text{{ kg}}$ to paper, glass, and plastic recycling. "
             f"What percentage of total waste is diverted away from landfill?")
        ans, wrs = bio_numeric_distractors(pct, unit="%", decimals=1, custom_vals=[
            round(((total_kg - recycled_kg) / total_kg) * 100.0, 1),
            round((recycled_kg / (total_kg - recycled_kg)) * 100.0, 1),
            round((total_kg / recycled_kg) * 100.0, 1),
            round(float(total_kg - recycled_kg), 1),
            round(pct * 0.5, 1),
        ])
        return add_q("easy", "Solid Waste Management", q, ans, wrs,
                     f"Diverted percentage = $({recycled_kg} / {total_kg}) \\times 100 = {pct}\\%$.",
                     "Routine Procedures")

    # ── MEDIUM POOL ───────────────────────────────────────────────────────────
    def b_med_carbon_footprint_sa(r: random.Random) -> bool:
        # Eskom grid ~0.95 kg CO2 / kWh; petrol 2.31 kg CO2 / L
        kwh = r.randint(250, 950)
        petrol_l = r.randint(40, 220)
        elec_co2 = round(kwh * 0.95, 2)
        fuel_co2 = round(petrol_l * 2.31, 2)
        total_co2 = round(elec_co2 + fuel_co2, 2)
        province = r.choice(["Gauteng", "Western Cape", "Free State", "KwaZulu-Natal", "Mpumalanga"])
        q = (f"A {province} household consumes ${kwh}\\text{{ kWh}}$ of coal-generated electricity "
             f"(emission factor $= 0.95\\text{{ kg CO}}_2\\text{{/kWh}}$) and burns ${petrol_l}\\text{{ L}}$ of petrol "
             f"(emission factor $= 2.31\\text{{ kg CO}}_2\\text{{/L}}$) in one month. "
             f"Calculate the household's combined monthly carbon footprint in $\\text{{kg CO}}_2$ (to 2 decimal places).")
        ans, wrs = bio_numeric_distractors(total_co2, unit=" kg CO₂", decimals=2, custom_vals=[
            elec_co2,
            fuel_co2,
            round(kwh * 2.31 + petrol_l * 0.95, 2),
            round((kwh + petrol_l) * 0.95, 2),
            round(total_co2 * 0.5, 2),
        ])
        return add_q("medium", "Carbon Footprint", q, ans, wrs,
                     f"Electricity: ${kwh} \\times 0.95 = {elec_co2}\\text{{ kg}}$; petrol: ${petrol_l} \\times 2.31 = {fuel_co2}\\text{{ kg}}$. Total = ${total_co2}\\text{{ kg CO}}_2$.",
                     "Application")

    def b_med_eutrophication_seq(r: random.Random) -> bool:
        dam = r.choice(["Hartbeespoort Dam", "Vaal Dam", "Roodeplaat Dam", "Inanda Dam", "Midmar Dam", "Loskop Dam"])
        o2_before = round(r.uniform(7.4, 9.6), 1)
        o2_after = round(r.uniform(1.1, 3.2), 1)
        drop_pct = round(((o2_before - o2_after) / o2_before) * 100.0, 1)
        if r.random() < 0.5:
            q = (f"Dissolved oxygen in {dam} dropped from ${o2_before}\\text{{ mg/L}}$ to ${o2_after}\\text{{ mg/L}}$ following severe agricultural runoff. "
                 f"Explain the biological cause of oxygen depletion AFTER the dense surface algal bloom begins to die.")
            ans = "Aerobic decomposing bacteria multiply rapidly to break down dead algae, consuming large amounts of dissolved oxygen"
            wrs = [
                "Living green algae stop respiring and pump dissolved oxygen gas straight into the atmosphere",
                "Nitrate ions react chemically with O₂ molecules to convert all river water into ammonia",
                "Dead fish immediately consume dissolved oxygen through anaerobic gill fermentation",
                "Surface algae increase water transparency so fish photosynthesise instead of breathing",
                "Phosphate salts freeze dissolved oxygen molecules onto river sediment pebbles",
            ]
        else:
            q = (f"Severe fertiliser runoff into {dam} caused dissolved oxygen concentration to fall from ${o2_before}\\text{{ mg/L}}$ "
                 f"to ${o2_after}\\text{{ mg/L}}$. Calculate the percentage decrease in dissolved oxygen concentration.")
            ans, wrs = bio_numeric_distractors(drop_pct, unit="%", decimals=1, custom_vals=[
                round(((o2_before - o2_after) / o2_after) * 100.0, 1),
                round((o2_after / o2_before) * 100.0, 1),
                round(o2_before - o2_after, 1),
                round(drop_pct * 0.5, 1),
            ])
        return add_q("medium", "Water Quality & Eutrophication", q, ans, wrs,
                     f"In eutrophication, blocked light kills submerged algae/plants; aerobic decomposers proliferate and exhaust dissolved $O_2$ (here dropping by ${drop_pct}\\%$).",
                     "Analysis")

    def b_med_alien_water_loss(r: random.Random) -> bool:
        n_trees = r.randint(150, 900)
        alien_l_day = r.randint(110, 220)
        fynbos_l_day = r.randint(8, 22)
        days = r.choice([30, 90, 180, 365])
        saved_kl = round((n_trees * (alien_l_day - fynbos_l_day) * days) / 1000.0, 1)
        species = r.choice(["Eucalyptus (blue gum)", "Acacia mearnsii (black wattle)", "Pinus pinaster (cluster pine)"])
        catchment = r.choice(["Berg River", "Breede River", "uMngeni", "Olifants", "Tugela"])
        q = (f"Clearing ${n_trees}$ invasive {species} trees in the {catchment} catchment (each transpiring ${alien_l_day}\\text{{ L/day}}$) "
             f"and restoring indigenous flora using ${fynbos_l_day}\\text{{ L/day}}$ per equivalent unit occurs over ${days}$ days. "
             f"Calculate the net water saved in kilolitres ($1\\text{{ kL}} = 1\\,000\\text{{ L}}$).")
        ans, wrs = bio_numeric_distractors(saved_kl, unit=" kL", decimals=1, custom_vals=[
            round((n_trees * alien_l_day * days) / 1000.0, 1),
            round((n_trees * fynbos_l_day * days) / 1000.0, 1),
            round((n_trees * (alien_l_day - fynbos_l_day)) / 1000.0, 1),
            round(saved_kl * 10.0, 1),
        ])
        return add_q("medium", "Water Availability & Aliens", q, ans, wrs,
                     f"Daily difference per unit = ${alien_l_day} - {fynbos_l_day} = {alien_l_day - fynbos_l_day}\\text{{ L/day}}$. Over ${days}$ days: $({n_trees} \\times {alien_l_day - fynbos_l_day} \\times {days})/1000 = {saved_kl}\\text{{ kL}}$.",
                     "Application")

    def b_med_poaching_biodiversity(r: random.Random) -> bool:
        p0 = r.randint(420, 1450)
        poached = r.randint(65, min(280, p0 // 3))
        births = r.randint(25, 75)
        net = p0 - poached + births
        pct_change = round(((net - p0) / p0) * 100.0, 1)
        reserve = r.choice(["Kruger National Park", "Hluhluwe-iMfolozi Park", "Addo Elephant Park", "Waterberg Reserve"])
        q = (f"A white rhinoceros subpopulation in {reserve} starts the year with ${p0}$ individuals. "
             f"During the year, ${poached}$ are lost to poaching and ${births}$ calves survive. "
             f"Calculate the net percentage change in population size (state negative sign for decline).")
        ans, wrs = bio_numeric_distractors(pct_change, unit="%", decimals=1, allow_negative=True, custom_vals=[
            round((-poached / p0) * 100.0, 1),
            round(((poached - births) / p0) * 100.0, 1),
            round((births / p0) * 100.0, 1),
            round(float(net - p0), 1),
        ])
        return add_q("medium", "Loss of Biodiversity", q, ans, wrs,
                     f"Net change = $+{births} - {poached} = {net - p0}$ individuals. Percentage change = $({net - p0}/{p0}) \\times 100 = {pct_change}\\%$.",
                     "Routine Procedures")

    def b_med_population_curve_diagram(r: random.Random) -> bool:
        yr_start, pop_start, pop_end = r.choice([
            (1960, 3.0, 8.1),
            (1975, 4.1, 8.1),
            (1987, 5.0, 8.1),
            (1999, 6.0, 8.1),
        ])
        diag = {"type": "population_curve", "mode": "geometric", "title": f"Human Population Trend ({yr_start} to Present)"}
        q = (f"The diagram illustrates a geometric (J-shaped) human population growth curve since {yr_start} "
             f"(rising from ${pop_start}\\text{{ billion}}$ to ${pop_end}\\text{{ billion}}$). "
             f"Which consequence for South Africa's freshwater and food security directly results from this trend?")
        ans = "Rising per-capita demand strains catchment capacity, wetlands, and arable soil, escalating water scarcity and habitat loss"
        wrs = [
            "Unlimited carrying capacity ensures biodiversity increases indefinitely with population size",
            "Rapid population growth stops atmospheric carbon dioxide emissions naturally",
            "Per-capita ecological footprint drops to zero once urban density passes 50%",
            "Groundwater aquifers recharge twice as fast when wetlands are drained for housing",
            "Geometric population growth permanently halts alien invasive plant dispersal",
        ]
        return add_q("medium", "Human Population Impact", q, ans, wrs,
                     "Geometric human population growth amplifies resource extraction, wastewater discharge, landfill waste, and habitat clearing.",
                     "Comprehension", diagram=diag)

    # ── HARD POOL ─────────────────────────────────────────────────────────────
    def b_hard_solar_reduction_pct(r: random.Random) -> bool:
        monthly_kwh = r.randint(480, 1250)
        solar_fraction = r.randint(45, 82)
        grid_factor = round(r.uniform(0.91, 1.04), 2)
        base_co2 = round(monthly_kwh * grid_factor, 2)
        saved_co2 = round(monthly_kwh * (solar_fraction / 100.0) * grid_factor, 2)
        annual_saved_t = round((saved_co2 * 12.0) / 1000.0, 2)
        city = r.choice(["Johannesburg", "Pretoria", "Durban", "Cape Town", "Gqeberha", "Bloemfontein"])
        q = (f"A {city} school consumes ${monthly_kwh}\\text{{ kWh/month}}$ from a coal grid emitting ${grid_factor}\\text{{ kg CO}}_2\\text{{/kWh}}$. "
             f"Installing rooftop solar PV replaces ${solar_fraction}\\%$ of monthly grid electricity. "
             f"Calculate the annual $\\text{{CO}}_2$ emissions avoided in metric tonnes ($1\\text{{ tonne}} = 1\\,000\\text{{ kg}}$, to 2 decimal places).")
        ans, wrs = bio_numeric_distractors(annual_saved_t, unit=" tonnes", decimals=2, custom_vals=[
            round(saved_co2 / 1000.0, 2),
            round((base_co2 * 12.0) / 1000.0, 2),
            round(((base_co2 - saved_co2) * 12.0) / 1000.0, 2),
            round(annual_saved_t * 2.0, 2),
            round(annual_saved_t * 0.5, 2),
        ])
        return add_q("hard", "Carbon Mitigation Math", q, ans, wrs,
                     f"Monthly CO₂ avoided = ${monthly_kwh} \\times ({solar_fraction}/100) \\times {grid_factor} = {saved_co2}\\text{{ kg}}$. Annual = $({saved_co2} \\times 12)/1000 = {annual_saved_t}\\text{{ tonnes}}$.",
                     "Analysis")

    def b_hard_landfill_methane_vs_co2eq(r: random.Random) -> bool:
        # Methane GWP = 28 (or stated 25-28 in prompt explicitly)
        gwp = r.choice([25, 28])
        waste_t = r.randint(400, 2400)
        organic_pct = r.randint(35, 62)
        ch4_per_t_org = round(r.uniform(0.05, 0.11), 3)
        capture_pct = r.randint(55, 85)
        ch4_t = waste_t * (organic_pct / 100.0) * ch4_per_t_org
        captured_co2e = round(ch4_t * (capture_pct / 100.0) * gwp, 1)
        site = r.choice(["Robinson Deep", "Bisaser Road", "Coastal Park", "Marianhill", "Chloorkop"])
        q = (f"A municipal landfill like {site} receives ${waste_t}\\text{{ tonnes}}$ of waste, of which ${organic_pct}\\%$ is biodegradable organic waste "
             f"generating ${ch4_per_t_org}\\text{{ tonnes of CH}}_4$ per tonne of organic matter. "
             f"A biogas capture system recovers ${capture_pct}\\%$ of this methane. Given $\\text{{CH}}_4$ has a global warming potential "
             f"${gwp}$ times that of $\\text{{CO}}_2$, calculate the $\\text{{CO}}_2$-equivalent emissions prevented (in tonnes to 1 decimal place).")
        ans, wrs = bio_numeric_distractors(captured_co2e, unit=" tonnes CO₂-eq", decimals=1, custom_vals=[
            round(ch4_t * gwp, 1),
            round(ch4_t * (capture_pct / 100.0), 1),
            round(waste_t * ch4_per_t_org * gwp, 1),
            round(captured_co2e / gwp, 1),
            round(captured_co2e * 0.5, 1),
        ])
        return add_q("hard", "Solid Waste & Biogas", q, ans, wrs,
                     f"Total CH₄ = ${waste_t} \\times {organic_pct/100:.2f} \\times {ch4_per_t_org} = {round(ch4_t, 2)}\\text{{ t}}$. Captured CO₂-eq = ${round(ch4_t, 2)} \\times {capture_pct/100:.2f} \\times {gwp} = {captured_co2e}\\text{{ tonnes}}$.",
                     "Evaluation")

    def b_hard_food_projection_deficit(r: random.Random) -> bool:
        pop_m = round(r.uniform(55.0, 68.0), 1)
        per_cap_kg = r.randint(155, 220)
        area_m_ha = round(r.uniform(2.2, 3.8), 2)
        yield_t_ha = round(r.uniform(3.8, 5.6), 2)
        drought_drop_pct = r.randint(15, 34)
        demand_mt = round((pop_m * per_cap_kg) / 1000.0, 2)
        actual_supply_mt = round(area_m_ha * yield_t_ha * (1.0 - drought_drop_pct / 100.0), 2)
        # Ensure deficit if supply < demand, or compute exact import gap / surplus
        diff = round(demand_mt - actual_supply_mt, 2)
        if diff <= 0.2:
            pop_m = round(actual_supply_mt * 1000.0 / per_cap_kg + 8.5, 1)
            demand_mt = round((pop_m * per_cap_kg) / 1000.0, 2)
            diff = round(demand_mt - actual_supply_mt, 2)
        q = (f"A country of ${pop_m}\\text{{ million}}$ people requires ${per_cap_kg}\\text{{ kg}}$ of grain per person annually. "
             f"Domestic farms plant ${area_m_ha}\\text{{ million ha}}$ at a normal yield of ${yield_t_ha}\\text{{ t/ha}}$, "
             f"but an El Nino drought slashes yields by ${drought_drop_pct}\\%$. "
             f"Calculate the annual grain deficit requiring imports (in million tonnes to 2 decimal places).")
        ans, wrs = bio_numeric_distractors(diff, unit=" million tonnes", decimals=2, custom_vals=[
            round(demand_mt - area_m_ha * yield_t_ha, 2),
            actual_supply_mt,
            demand_mt,
            round(diff * 1.4, 2),
            round(diff * 0.5, 2),
        ])
        return add_q("hard", "Food Security Projections", q, ans, wrs,
                     f"Demand = ${pop_m} \\times {per_cap_kg}/1000 = {demand_mt}\\text{{ Mt}}$. Drought supply = ${area_m_ha} \\times {yield_t_ha} \\times (1 - {drought_drop_pct/100:.2f}) = {actual_supply_mt}\\text{{ Mt}}$. Deficit = ${diff}\\text{{ Mt}}$.",
                     "Evaluation")

    def b_hard_wetland_biodiversity_strategy(r: random.Random) -> bool:
        ha = r.randint(45, 320)
        flow_ml_yr = round(r.uniform(1.8, 6.5), 1)
        scenario = r.choice([
            (f"draining a {ha}-hectare peat wetland yielding {flow_ml_yr} ML/yr baseflow for luxury townhouse paving",
             "Destroys flood attenuation, removes natural nitrate bio-filtration, drops dry-season river baseflow, and wipes out endemic amphibian habitats",
             "Increases downstream flood peaks and deteriorates drinking-water quality while releasing stored peat carbon"),
            (f"converting {ha} hectares of mixed indigenous grassland into genetically uniform exotic pine monoculture",
             "Collapses native pollinator and soil mycorrhizal diversity while drastically lowering catchment water yield",
             "Eliminates multi-trophic niches and boosts wildfire fuel load while reducing streamflow"),
            (f"releasing host-specific biocontrol weevils onto {ha} hectares of water hyacinth choking a reservoir",
             "Selectively weakens the invasive weed mat without adding persistent toxic chemicals to drinking water",
             "Restores dissolved oxygen and light penetration sustainably without non-target herbicide mortality"),
        ])
        q = (f"An environmental impact assessment evaluates {scenario[0]}. "
             f"Which ecological consequence is scientifically sound?")
        ans = scenario[1]
        wrs = [
            scenario[2] + " — therefore permanently boosting native fish richness tenfold",
            "Immediately increases stratospheric ozone concentration directly above the catchment",
            "Eliminates cellular respiration in aquatic bacteria while raising river salinity to sea levels",
            "Halts evaporation across the watershed completely within 48 hours",
            "Converts alien invasive roots into self-sustaining nitrogen-fixing coral reefs",
        ]
        if "biocontrol" in scenario[0]:
            wrs[0] = "Causes immediate mass poisoning of all indigenous reeds, frogs, and fish species"
        return add_q("hard", "Ecosystem Management", q, ans, wrs,
                     f"CAPS ecosystem analysis: {scenario[1]}.",
                     "Evaluation")

    builders = {
        "easy": [
            b_easy_pollutant_effect,
            b_easy_concept_def,
            b_easy_food_security_calc,
            b_easy_food_security_calc,
            b_easy_food_security_calc,
            b_easy_recycling_pct,
            b_easy_recycling_pct,
            b_easy_recycling_pct,
        ],
        "medium": [
            b_med_carbon_footprint_sa,
            b_med_carbon_footprint_sa,
            b_med_eutrophication_seq,
            b_med_alien_water_loss,
            b_med_alien_water_loss,
            b_med_poaching_biodiversity,
            b_med_poaching_biodiversity,
            b_med_population_curve_diagram,
        ],
        "hard": [
            b_hard_solar_reduction_pct,
            b_hard_solar_reduction_pct,
            b_hard_landfill_methane_vs_co2eq,
            b_hard_landfill_methane_vs_co2eq,
            b_hard_food_projection_deficit,
            b_hard_food_projection_deficit,
            b_hard_wetland_biodiversity_strategy,
        ],
    }

    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    qs = generate_questions()
    out_path = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/life_sciences/paper1_life_human_impact.json")
    )
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(qs, f, indent=2)
    print(f"Generated {len(qs)} questions in {out_path}")
