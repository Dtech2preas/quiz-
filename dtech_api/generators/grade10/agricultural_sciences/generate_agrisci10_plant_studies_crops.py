"""Grade 10 Agricultural Sciences — Plant Studies: Crops & Production (Paper 2, Terms 3-4)."""
from agrisci10_common import (
    KNOW, COMP, EVAL, AgriSci10Bank, fmt_num, fmt_qty, fmt_rand, numeric_distractors, rand_distractors, round_half_up, memo
)


def _cap_sent(s: str) -> str:
    s = s.strip()
    if not s:
        return s
    s = s[0].upper() + s[1:]
    return s if s.endswith(".") else s + "."

bank = AgriSci10Bank(
    filename="paper2_agrisci10_plant_studies_crops.json",
    prefix="agrisci10_plant",
    topic_name="Plant Studies: Crops & Production",
    paper="Paper 2",
    term=3,
    default_seed=10805,
)

# ── EASY (Knowledge and Recall) ──────────────────────────────────────────────

@bank.archetype("easy", "Crop Classification", KNOW, term=3)
def easy_crop_group(rng):
    crops = [
        ("Maize, wheat, and sorghum", "Field crops (grain/agronomic crops)",
         ["Horticultural vegetable crops", "Subtropical fruit crops", "Ornamental floriculture crops", "Commercial forestry timber crops", "Fodder legume pasture crops", "Medicinal essential-oil crops"]),
        ("Tomatoes, cabbage, and carrots", "Horticultural crops (vegetables)",
         ["Field cereal grain crops", "Industrial oilseed crops", "Hardwood timber plantation crops", "Dryland hay fodder crops", "Fibre crops", "Stimulant beverage crops"]),
        ("Lucerne (alfalfa) and kikuyu grass", "Fodder / pasture crops",
         ["Citrus orchard crops", "Root and tuber staple crops", "Commercial pulpwood trees", "Cut-flower ornamental crops", "Grain oilseed crops", "Stone fruit crops"]),
        ("Pine and eucalyptus (gum) plantations", "Forestry (silviculture) crops",
         ["Annual cereal field crops", "Hydroponic leafy vegetables", "Summer pulse grain crops", "Deciduous orchard fruit crops", "Winter cover pastures", "Oilseed field crops"]),
    ]
    ex, ans, wrongs = rng.choice(crops)
    q = f"In South African agricultural classification, {ex} belong to which main crop category?"
    m = memo(
        f"Examples given: {ex}",
        "Agricultural crops are grouped into field crops, horticultural crops, fodder crops, and forestry crops.",
        f"{ex} are cultivated as {ans.lower()}.",
        ans,
    )
    return {"q": q, "a": ans, "wrongs": wrongs, "memo": m}


@bank.archetype("easy", "Field Crops", KNOW, term=3)
def easy_field_crop_use(rng):
    cases = [
        ("Sunflower", "cooking oil and oilcake protein meal for livestock",
         ["cane sugar and ethanol", "linen fabric fibres", "pine sawn timber", "table grapes and raisins", "natural rubber latex", "citrus essential oil"]),
        ("Soybean", "high-protein plant meal, vegetable oil, and nitrogen fixation in rotation",
         ["commercial newsprint pulp", "refined sucrose crystals", "natural wool fibres", "cold-climate apple juice", "mineral phosphate rock", "synthetic urea fertiliser"]),
        ("Sugarcane", "refined sucrose (sugar), molasses, and bagasse",
         ["high-protein livestock silage only", "hardwood furniture timber", "cold-pressed olive oil", "cotton lint fibres", "wheat bran flour", "potato starch tubers"]),
        ("Cotton", "natural lint fibres for textiles and cottonseed oil",
         ["fermented silage for dairy cows", "citrus pectin and juice", "hardwood structural poles", "malted barley for brewing", "root tubers for chips", "nitrogen-fixing lucerne hay"]),
    ]
    crop, ans, wrongs = rng.choice(cases)
    q = f"What is the primary agricultural and economic product obtained from {crop}?"
    m = memo(
        f"Industrial/field crop: {crop}",
        "Each major South African field crop is grown for specific food, feed, fibre, or oil products.",
        f"{crop} is primarily produced for {ans}.",
        ans,
    )
    return {"q": q, "a": ans, "wrongs": wrongs, "memo": m}


@bank.archetype("easy", "Climatic and Soil Requirements", KNOW, term=4)
def easy_crop_season(rng):
    cases = [
        ("Winter wheat", "cool winter temperatures for tillering and dry, sunny conditions at ripening",
         ["severe tropical monsoon flooding at harvest", "frost-free equatorial rainforest humidity", "continuous sub-zero permafrost soils", "heavy hailstorms during grain filling", "waterlogged saline marshes", "temperatures above 45 °C during germination"]),
        ("Maize", "warm summer temperatures (20-30 °C) and 450-900 mm summer rainfall without frost during growth",
         ["heavy frost during flowering and pollination", "mean winter temperatures below 5 °C", "permanent waterlogging in clay pans", "completely dry desert conditions with zero irrigation", "soil pH below 3.5", "sub-arctic day lengths"]),
        ("Citrus (oranges)", "warm frost-free subtropical conditions with well-drained deep sandy-loam soils",
         ["severe winter frost during fruit development", "shallow waterlogged clay soils", "snow-covered alpine slopes", "annual rainfall under 100 mm without irrigation", "heavy saline coastal marshes", "daily temperatures below 0 °C"]),
    ]
    crop, ans, wrongs = rng.choice(cases)
    q = f"Which climatic and soil condition is best suited for commercial production of {crop}?"
    m = memo(
        f"Crop: {crop}",
        "Matching crop thermal and moisture requirements to local agro-climatic zones maximises yield.",
        f"{crop} performs best under {ans}.",
        ans,
    )
    return {"q": q, "a": ans, "wrongs": wrongs, "memo": m}


@bank.archetype("easy", "Fodder and Forestry", KNOW, term=4)
def easy_lucerne_forestry_role(rng):
    cases = [
        ("Lucerne (Medicago sativa)", "a perennial legume fodder crop that fixes atmospheric nitrogen and provides high-protein hay",
         ["an annual cereal grain crop grown only for bread flour",
          "an exotic pine tree harvested for structural timber",
          "a tropical fruit tree sensitive to all lime soils",
          "a root vegetable grown in acidic peat bogs",
          "a non-legume grass that depletes soil nitrogen rapidly",
          "a fibre crop harvested for linen textiles"]),
        ("Commercial agroforestry windbreaks", "planted to reduce wind erosion, lower crop moisture loss, and provide shelter for livestock",
         ["increase soil salinity in irrigated orchards",
          "eliminate the need for soil nutrients completely",
          "replace all cereal crops on arable farmland",
          "prevent rainwater from infiltrating into topsoil",
          "raise daytime wind speed across seedbeds",
          "cause permanent waterlogging on steep slopes"]),
    ]
    subj, ans, wrongs = rng.choice(cases)
    q = f"Which statement accurately describes {subj} in South African farming systems?"
    verb = "are" if subj.startswith("Commercial") else "is"
    m = memo(
        f"Topic: {subj}.",
        "Fodder legumes and farm forestry trees support sustainable livestock and soil conservation.",
        f"{subj} {verb} {ans}.",
        f"Answer: {_cap_sent(ans)}",
    )
    return {"q": q, "a": _cap_sent(ans), "wrongs": [_cap_sent(w) for w in wrongs], "memo": m}


@bank.archetype("easy", "Yield and Economics", KNOW, term=3)
def easy_harvest_tonnage(rng):
    area = rng.randint(5, 80)
    y_t = rng.choice([3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0])
    tot = round(area * y_t, 1)
    q = f"A {area} ha grain field produces an average yield of {fmt_num(y_t, 1)} t/ha. What is the total mass of grain harvested?"
    a = fmt_qty(tot, "t", dp=1)
    wrongs = numeric_distractors(tot, "t", rng, dp=1)
    m = memo(
        f"Area = {area} ha, yield = {fmt_num(y_t, 1)} t/ha",
        "Total harvest = Area x Yield per hectare.",
        f"Total = {area} x {fmt_num(y_t, 1)} = {fmt_num(tot, 1)} t.",
        a,
    )
    return {"q": q, "a": a, "wrongs": wrongs, "memo": m}


# ── MEDIUM (Comprehension and Application) ───────────────────────────────────

@bank.archetype("medium", "Planting Calculations", COMP, term=3)
def med_seeding_rate_total(rng):
    area = rng.randint(8, 80)
    rate = rng.randint(15, 45)
    total_kg = area * rate
    bag_size = 25
    bags = (total_kg + bag_size - 1) // bag_size
    q = (
        f"A farmer plans to plant {area} ha of dryland soybeans at a recommended seeding rate of {rate} kg/ha. "
        f"Seed is sold in {bag_size} kg bags. How many full bags of seed must the farmer buy?"
    )
    a = fmt_qty(bags, "bags", dp=0)
    wrongs = [
        "1 bag" if w.startswith("$1\\text{") else w
        for w in numeric_distractors(bags, "bags", rng, dp=0)
    ]
    m = memo(
        f"Area = {area} ha, seeding rate = {rate} kg/ha, bag size = {bag_size} kg",
        "Total seed required = Area x Seeding rate; Bags = ceil(Total seed / Bag size).",
        f"Total seed = {area} x {rate} = {total_kg} kg. Bags = {total_kg} / {bag_size} -> {bags} full bags.",
        f"{bags} bags",
    )
    return {"q": q, "a": a, "wrongs": wrongs, "memo": m}


@bank.archetype("medium", "Planting Calculations", COMP, term=3)
def med_plant_population_per_ha(rng):
    row_m = rng.choice([0.75, 0.90, 1.00, 1.50])
    in_row_m = rng.choice([0.20, 0.25, 0.30, 0.40, 0.50])
    pop = int(round(10000.0 / (row_m * in_row_m)))
    q = (
        f"Maize is planted with an inter-row spacing of {fmt_num(row_m, 2)} m and an intra-row (in-row) spacing of {fmt_num(in_row_m, 2)} m. "
        f"Calculate the target plant population per hectare (1 ha = 10 000 m^2)."
    )
    a = fmt_qty(pop, "plants/ha", dp=0)
    wrongs = numeric_distractors(pop, "plants/ha", rng, dp=0)
    m = memo(
        f"Inter-row = {fmt_num(row_m, 2)} m, Intra-row = {fmt_num(in_row_m, 2)} m, 1 ha = 10 000 m^2",
        "Plant population/ha = 10 000 / (inter-row spacing x intra-row spacing).",
        f"Area per plant = {fmt_num(row_m, 2)} x {fmt_num(in_row_m, 2)} = {fmt_num(row_m * in_row_m, 3)} m^2. Population = 10 000 / {fmt_num(row_m * in_row_m, 3)} = {a}.",
        a,
    )
    return {"q": q, "a": a, "wrongs": wrongs, "memo": m}


@bank.archetype("medium", "Yield and Economics", COMP, term=4)
def med_total_yield_and_income(rng):
    area = rng.randint(8, 60)
    yield_t_ha = rng.choice([3.5, 4.0, 4.2, 4.5, 4.8, 5.0, 5.2, 5.5, 6.0, 6.4])
    price_per_t = rng.randrange(3200, 5200, 200)
    total_t = round(area * yield_t_ha, 1)
    gross = int(round(total_t * price_per_t))
    q = (
        f"A {area} ha maize enterprise yields an average of {fmt_num(yield_t_ha, 1)} t/ha. "
        f"If the grain is sold at {fmt_rand(price_per_t)} per tonne, calculate the gross income from the harvest."
    )
    a = fmt_rand(gross, dp=0)
    wrongs = rand_distractors(gross, rng, dp=0)
    m = memo(
        f"Area = {area} ha, yield = {fmt_num(yield_t_ha, 1)} t/ha, price = {fmt_rand(price_per_t)}/t",
        "Total harvest = Area x Yield; Gross income = Total harvest x Price per tonne.",
        f"Total harvest = {area} x {fmt_num(yield_t_ha, 1)} = {fmt_num(total_t, 1)} t. Gross income = {fmt_num(total_t, 1)} x {price_per_t} = {a}.",
        a,
    )
    return {"q": q, "a": a, "wrongs": wrongs, "memo": m}


@bank.archetype("medium", "Crop Rotation", COMP, term=4)
def med_rotation_legume_benefit(rng):
    cases = [
        ("maize -> soybeans -> wheat -> lucerne",
         "soybeans and lucerne fix atmospheric nitrogen via Rhizobium bacteria, reducing nitrogen fertiliser needed for the following cereal",
         ["wheat consumes extra phosphorus to poison soil nematodes",
          "maize produces excess nitrogen that burns soybean roots",
          "all four crops belong to the same grass family, maximising disease build-up",
          "continuous cereal monoculture is maintained every season",
          "deep ploughing is replaced by flooding the topsoil",
          "potassium is synthesised from atmospheric air"]),
        ("tomatoes -> cabbage -> carrots -> green beans",
         "rotating across Solanaceae, Brassicaceae, Apiaceae, and Fabaceae breaks pest and soil-borne disease cycles while balancing root depth",
         ["all four vegetables share identical root-knot nematode hosts",
          "deep-rooted carrots deplete nitrogen faster than nitrogen-fixing beans",
          "growing tomatoes and potatoes back-to-back prevents late blight",
          "brassicas fix atmospheric nitrogen in root nodules",
          "crop rotation eliminates the need for irrigation water",
          "planting the same family every year increases soil organic carbon"]),
    ]
    seq, ans, wrongs = rng.choice(cases)
    q = f"A farmer uses the crop rotation sequence: {seq}. Why is this sequence agronomically effective?"
    m = memo(
        f"Rotation sequence: {seq}",
        "Effective crop rotation alternates plant families, rooting depths, and legumes with heavy nitrogen feeders.",
        f"In this plan, {ans}.",
        ans,
    )
    return {"q": q, "a": ans, "wrongs": wrongs, "memo": m}


# ── HARD (Analysis, Evaluation and Synthesis) ────────────────────────────────

@bank.archetype("hard", "Planting Calculations", EVAL, term=4)
def hard_germination_adjusted_seeding(rng):
    target_kg_ha = rng.randint(18, 45)
    germ_pct = rng.choice([70, 75, 80, 85, 90])
    purity_pct = rng.choice([88, 90, 92, 95, 96])
    area = rng.randint(8, 40)
    pls_frac = (germ_pct / 100.0) * (purity_pct / 100.0)
    adj_rate = target_kg_ha / pls_frac
    total_kg = round_half_up(adj_rate * area, 1)
    q = (
        f"A recommended pure-live-seed (PLS) sowing rate for pasture grass is {target_kg_ha} kg/ha. "
        f"The seed lot has {germ_pct}% germination and {purity_pct}% purity. "
        f"Calculate the total mass of commercial seed (in kg, to 1 decimal place) needed to sow {area} ha."
    )
    a = fmt_qty(total_kg, "kg", dp=1, fixed=True)
    wrongs = numeric_distractors(total_kg, "kg", rng, dp=1, fixed=True)
    m = memo(
        f"Target PLS = {target_kg_ha} kg/ha, germination = {germ_pct}%, purity = {purity_pct}%, area = {area} ha",
        "PLS fraction = (germination% / 100) x (purity% / 100); Actual seeding rate = Target PLS / PLS fraction.",
        f"PLS fraction = {pls_frac:.4f}; Actual rate = {target_kg_ha} / {pls_frac:.4f} = {adj_rate:.2f} kg/ha; Total for {area} ha = {fmt_num(total_kg, 1)} kg.",
        a,
    )
    return {"q": q, "a": a, "wrongs": wrongs, "memo": m}


@bank.archetype("hard", "Yield and Economics", EVAL, term=4)
def hard_gross_margin_comparison(rng):
    area = rng.choice([10, 15, 20])
    y_a = rng.choice([4.5, 5.0, 5.5])
    p_a = rng.choice([3800, 4000, 4200])
    c_a = rng.choice([11000, 12000, 13000])
    y_b = rng.choice([2.2, 2.5, 2.8])
    p_b = rng.choice([7800, 8200, 8500])
    c_b = rng.choice([9500, 10500, 11500])
    gm_a = int(round((y_a * p_a - c_a) * area))
    gm_b = int(round((y_b * p_b - c_b) * area))
    if gm_a == gm_b:
        p_b += 400
        gm_b = int(round((y_b * p_b - c_b) * area))
    diff = abs(gm_a - gm_b)
    better = "Maize" if gm_a > gm_b else "Soybeans"
    q = (
        f"A farmer compares two {area} ha options: Maize yields {fmt_num(y_a, 1)} t/ha at {fmt_rand(p_a)}/t with variable costs of {fmt_rand(c_a)}/ha; "
        f"Soybeans yield {fmt_num(y_b, 1)} t/ha at {fmt_rand(p_b)}/t with variable costs of {fmt_rand(c_b)}/ha. "
        f"Which crop gives the higher total gross margin, and by how much?"
    )
    a = f"{better} by {fmt_rand(diff)}"
    other = "Soybeans" if better == "Maize" else "Maize"
    wrongs = [
        f"{other} by {fmt_rand(diff)}",
        f"{better} by {fmt_rand(diff + 15000)}",
        f"{better} by {fmt_rand(max(1000, diff - 12000))}",
        f"{other} by {fmt_rand(diff + 20000)}",
        f"{better} by {fmt_rand(max(1000, diff // 2))}",
        f"Both give the exact same gross margin",
    ]
    m = memo(
        f"Area = {area} ha; Maize: {y_a} t/ha x R{p_a} - R{c_a}/ha; Soybeans: {y_b} t/ha x R{p_b} - R{c_b}/ha",
        "Total Gross Margin = [(Yield x Price) - Variable cost/ha] x Area.",
        f"Maize GM = {fmt_rand(gm_a)}; Soybeans GM = {fmt_rand(gm_b)}. Difference = {fmt_rand(diff)} in favour of {better}.",
        a,
    )
    return {"q": q, "a": a, "wrongs": wrongs, "memo": m}


@bank.archetype("hard", "Climatic and Soil Requirements", EVAL, term=4)
def hard_soil_climate_diagnosis(rng):
    cases = [
        ("heavy, poorly drained clay soil at pH 4.6 in a frost-prone valley", "lucerne",
         "unsuitable: lucerne requires well-drained, near-neutral soil (pH 6.2-7.5) and suffers severe root rot and acid toxicity here",
         ["ideal: lucerne thrives in waterlogged acidic clay soils",
          "suitable once nitrogen fertiliser is doubled without liming",
          "ideal because frost increases lucerne root nodulation",
          "suitable because Rhizobium bacteria prefer pH below 4.8",
          "optimal provided no agricultural lime is applied",
          "unsuitable only because clay contains too much calcium"]),
        ("steep, stony, shallow (<25 cm) sandy soil in an arid (<250 mm/yr) zone without irrigation", "commercial maize",
         "unsuitable: commercial maize needs deeper soil for root moisture storage and at least 450-900 mm water during the growing season",
         ["ideal: maize produces >8 t/ha with 200 mm rainfall on shallow gravel",
          "suitable because shallow stone layers supply abundant nitrogen",
          "optimal if planted at double the standard plant population",
          "suitable because maize roots never grow deeper than 15 cm",
          "ideal provided potassium chloride is sprayed on leaves",
          "unsuitable only because sandy soils have too much humus"]),
    ]
    site, crop, ans, wrongs = rng.choice(cases)
    q = f"Evaluate the suitability of a {site} for establishing {crop}."
    m = memo(
        f"Site: {site}; Proposed crop: {crop}",
        "Crop suitability evaluation compares soil depth, drainage, pH, frost risk, and rainfall against crop thresholds.",
        f"This site is {ans}.",
        ans,
    )
    return {"q": q, "a": ans, "wrongs": wrongs, "memo": m}


@bank.archetype("hard", "Crop Classification", EVAL, term=4)
def hard_silage_harvest_tonnage(rng):
    area = rng.choice([8, 10, 12, 15, 20])
    dm_yield = rng.choice([10.5, 11.2, 12.0, 13.5, 14.0])
    dm_pct = rng.choice([30, 32, 35])
    fresh_t_ha = dm_yield / (dm_pct / 100.0)
    total_fresh = round_half_up(fresh_t_ha * area, 1)
    q = (
        f"A {area} ha fodder maize crop is harvested for silage at {dm_pct}% dry matter (DM), "
        f"yielding {fmt_num(dm_yield, 1)} t DM/ha. Calculate the total fresh (wet) silage mass harvested in tonnes (to 1 decimal place)."
    )
    a = fmt_qty(total_fresh, "t", dp=1, fixed=True)
    wrongs = numeric_distractors(total_fresh, "t", rng, dp=1, fixed=True)
    m = memo(
        f"Area = {area} ha, DM yield = {fmt_num(dm_yield, 1)} t/ha, DM% = {dm_pct}%",
        "Fresh mass/ha = DM yield / (DM% / 100); Total fresh mass = Fresh mass/ha x Area.",
        f"Fresh/ha = {fmt_num(dm_yield, 1)} / {dm_pct / 100:.2f} = {fresh_t_ha:.2f} t/ha. Total = {fresh_t_ha:.2f} x {area} = {fmt_num(total_fresh, 1)} t.",
        a,
    )
    return {"q": q, "a": a, "wrongs": wrongs, "memo": m}


if __name__ == "__main__":
    bank.save()
