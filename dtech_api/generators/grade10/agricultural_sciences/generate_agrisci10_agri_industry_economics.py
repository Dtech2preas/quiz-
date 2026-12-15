"""Grade 10 Agricultural Sciences — Agri-Industry and Economics (Paper 1, Terms 1–2)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agrisci10_common import (  # noqa: E402
    COMP,
    EVAL,
    KNOW,
    AgriSci10Bank,
    fmt_fixed,
    fmt_num,
    fmt_qty,
    fmt_rand,
    memo,
    numeric_distractors,
    rand_distractors,
)

bank = AgriSci10Bank(
    filename="paper1_agrisci10_agri_industry_economics.json",
    prefix="agrisci10_ind",
    topic_name="Agri-Industry and Economics",
    paper="Paper 1",
    term=1,
    default_seed=602,
)

# ---------------------------------------------------------------------------
# EASY (Knowledge and Recall)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Economic Importance of Agriculture", KNOW)
def easy_economic_roles(rng):
    roles = [
        ("Food security", "ensuring all people have physical and economic access to sufficient, safe, nutritious food"),
        ("Foreign exchange earnings", "exporting citrus, wine, wool, and maize brings foreign currency into South Africa"),
        ("Raw materials for secondary industry", "supplying cotton, wool, timber, sugar cane, and hides to processing factories"),
        ("Rural employment", "providing direct farm jobs and supporting rural livelihoods"),
    ]
    ans, desc = rng.choice(roles)
    wrongs = [r[0] for r in roles if r[0] != ans] + ["Urban housing construction", "Nuclear power generation", "Deep-sea oil drilling"]
    return {
        "q": f"Which economic contribution of agriculture is described as: {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(f"Given: {desc}.", "Economic importance of SA agriculture (CAPS Grade 10).", f"Match: {ans}.", f"Answer: {ans}."),
    }


@bank.archetype("easy", "Land Reform Programmes", KNOW, term=2)
def easy_land_reform_three_pillars(rng):
    pillars = [
        ("Land Restitution", "returning land (or paying financial compensation) to people dispossessed by racially discriminatory laws after 19 June 1913"),
        ("Land Redistribution", "assisting previously disadvantaged citizens to buy agricultural land via state grants/programmes to broaden ownership"),
        ("Land Tenure Reform", "securing and upgrading the legal rights of farm workers, labour tenants, and communal land users"),
    ]
    ans, desc = rng.choice(pillars)
    wrongs = [p[0] for p in pillars if p[0] != ans] + ["Crop Rotation Reform", "Soil Conservation Act", "Tariff Protection", "Expropriation of Water"]
    return {
        "q": f"In South African agricultural policy, which pillar of land reform focuses on {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(f"Given: {desc}.", "Three pillars of SA Land Reform: Restitution, Redistribution, Tenure Reform.", f"Match: {ans}.", f"Answer: {ans}."),
    }


@bank.archetype("easy", "Farm Economics", KNOW, weight=3.5)
def easy_gross_farm_income_and_profit(rng):
    rev = rng.randrange(80000, 450000, 10000)
    costs = rng.randrange(40000, rev - 10000, 5000)
    profit = rev - costs
    crop = rng.choice(["maize", "wheat", "sunflower", "citrus", "potatoes"])
    return {
        "q": f"A {crop} farmer earns {fmt_rand(rev, 0)} in gross sales and incurs total production costs of {fmt_rand(costs, 0)}. Calculate the net farm profit.",
        "a": fmt_rand(profit, 0),
        "wrongs": rand_distractors(profit, rng, extras=[rev + costs, rev, costs, profit * 2], dp=0),
        "memo": memo(
            f"Given: Revenue $= {fmt_rand(rev, 0)}$, Costs $= {fmt_rand(costs, 0)}$.",
            "Formula: $\\text{Net Profit} = \\text{Gross Revenue} - \\text{Total Costs}$.",
            f"Calculate: ${fmt_num(rev, 0)} - {fmt_num(costs, 0)}$.",
            f"Answer: {fmt_rand(profit, 0)}.",
        ),
    }


@bank.archetype("easy", "Indigenous Knowledge Systems (IKS)", KNOW, term=2)
def easy_iks_agriculture(rng):
    practices = [
        ("Intercropping maize with beans and pumpkins (e.g. 'Three Sisters')", "Legume beans fix atmospheric nitrogen while pumpkins shade out weeds and conserve soil moisture."),
        ("Storing dried grain in sealed clay pots or underground pits coated with ash", "Wood ash deters storage weevils and low moisture prevents fungal rot."),
        ("Using kraal manure and compost instead of synthetic chemicals", "Improves soil organic matter, water retention, and slow-release nutrients sustainably."),
    ]
    prac, why = rng.choice(practices)
    return {
        "q": f"Why is the traditional Indigenous Knowledge (IKS) practice of '{prac}' scientifically effective?",
        "a": why,
        "wrongs": [
            "It completely eliminates the need for sunlight during photosynthesis.",
            "It converts sand into clay overnight.",
            "It increases soil erosion on steep slopes.",
            "It destroys all beneficial soil bacteria.",
            "It forces maize to grow without any roots.",
            "It prevents rain from reaching the soil.",
        ],
        "memo": memo(f"Given: IKS practice = {prac}.", "IKS in SA agriculture integrates ecological sustainability with local knowledge.", f"Explain: {why}", f"Answer: {why}"),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Comprehension and Application)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Farm Economics", COMP, weight=3.5)
def med_export_value_percentage_share(rng):
    tot_export = rng.randrange(200, 900, 50)
    citrus_val = rng.randint(30, int(tot_export * 0.45))
    pct = (citrus_val / tot_export) * 100.0
    prod = rng.choice(["citrus fruit", "wine", "wool", "maize", "macadamia nuts"])
    verb = "account" if prod.endswith("s") else "accounts"
    poss = f"{prod}'" if prod.endswith("s") else f"{prod}'s"
    return {
        "q": f"A province's total agricultural exports equal R{tot_export} million, of which {prod} {verb} for R{citrus_val} million. Calculate {poss} percentage share of total agricultural exports (to 1 decimal place).",
        "a": f"${fmt_fixed(pct, 1)}\\%$",
        "wrongs": [
            f"${fmt_fixed(100.0 - pct, 1)}\\%$",
            f"${fmt_fixed(pct / 2.0, 1)}\\%$",
            f"${fmt_fixed(min(99.0, pct * 2.0), 1)}\\%$",
            f"${fmt_fixed(min(99.5, float(citrus_val)), 1)}\\%$",
            f"${fmt_fixed(max(1.0, pct - 6.5), 1)}\\%$",
            f"${fmt_fixed(min(99.0, pct + 8.0), 1)}\\%$",
        ],
        "memo": memo(
            f"Given: {prod.capitalize()} $= \\text{{R}}{citrus_val}\\text{{ m}}$, Total $= \\text{{R}}{tot_export}\\text{{ m}}$.",
            "Formula: $\\%\\text{ share} = \\frac{\\text{Part}}{\\text{Total}} \\times 100\\%$.",
            f"Substitute: $\\frac{{{citrus_val}}}{{{tot_export}}} \\times 100\\%$.",
            f"Answer: ${fmt_fixed(pct, 1)}\\%$.",
        ),
    }


@bank.archetype("medium", "Farm Economics", COMP, weight=3.5)
def med_profit_margin_per_hectare(rng):
    ha = rng.randrange(20, 200, 10)
    rev_ha = rng.randrange(12000, 32000, 1000)
    cost_ha = rng.randrange(6000, rev_ha - 2000, 1000)
    tot_profit = ha * (rev_ha - cost_ha)
    return {
        "q": f"A commercial farmer plants ${ha}\\text{{ ha}}$ of soybeans. Revenue is {fmt_rand(rev_ha, 0)}/ha and input costs are {fmt_rand(cost_ha, 0)}/ha. Calculate the total net profit from the ${ha}\\text{{ ha}}$.",
        "a": fmt_rand(tot_profit, 0),
        "wrongs": rand_distractors(tot_profit, rng, extras=[rev_ha - cost_ha, ha * rev_ha, ha * cost_ha, tot_profit * 2], dp=0),
        "memo": memo(
            f"Given: Area $= {ha}\\text{{ ha}}$, Margin/ha $= {fmt_rand(rev_ha, 0)} - {fmt_rand(cost_ha, 0)} = {fmt_rand(rev_ha - cost_ha, 0)}$.",
            "Formula: $\\text{Total Profit} = \\text{Area} \\times (\\text{Revenue/ha} - \\text{Cost/ha})$.",
            f"Calculate: ${ha} \\times {fmt_num(rev_ha - cost_ha, 0)}$.",
            f"Answer: {fmt_rand(tot_profit, 0)}.",
        ),
    }


@bank.archetype("medium", "Agri-Industry Sectors", COMP)
def med_primary_secondary_tertiary_sectors(rng):
    cases = [
        ("Primary sector", "growing and harvesting raw wheat and milking dairy cows on a farm"),
        ("Secondary sector", "milling wheat into flour, canning peaches, and pasteurising milk in a factory"),
        ("Tertiary sector", "transporting, grading, insuring, financing, and retailing packaged food to consumers"),
    ]
    ans, desc = rng.choice(cases)
    wrongs = [c[0] for c in cases if c[0] != ans] + ["Quaternary mining sector", "Informal subsistence-only sector", "Legislative sector", "Hydrological sector"]
    return {
        "q": f"In the agricultural value chain, which economic sector is responsible for {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(f"Given: Activity = {desc}.", "Value chain: Primary (raw production) -> Secondary (processing) -> Tertiary (services/marketing).", f"Match: {ans}.", f"Answer: {ans}."),
    }


@bank.archetype("medium", "Land Classification", COMP, term=2)
def med_commercial_vs_subsistence_vs_communal(rng):
    cases = [
        ("Commercial farming", "large-scale, capital-intensive farming aimed at maximum profit and supplying local/export markets"),
        ("Subsistence farming", "small-scale farming primarily aimed at producing enough food to feed the farmer's own household"),
        ("Communal land tenure", "land owned collectively by a community and allocated by traditional leaders/councils for shared grazing or plots"),
    ]
    ans, desc = rng.choice(cases)
    wrongs = [c[0] for c in cases if c[0] != ans] + ["Freehold mining lease", "Urban industrial zoning", "Hydroponic monoculture", "National park reserve"]
    return {
        "q": f"Which agricultural land-use or farming system is defined as {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(f"Given: {desc}.", "SA farming systems (CAPS Grade 10).", f"Match: {ans}.", f"Answer: {ans}."),
    }


# ---------------------------------------------------------------------------
# HARD (Analysis, Evaluation and Synthesis)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Farm Economics", EVAL, weight=3.5)
def hard_value_adding_processing_profit(rng):
    raw_kg = rng.randrange(2000, 10000, 500)
    raw_price = round(rng.uniform(4.0, 8.0), 2)
    proc_price = round(raw_price * rng.choice([2.0, 2.5, 3.0]), 2)
    proc_cost = rng.randrange(4000, 15000, 1000)
    raw_rev = raw_kg * raw_price
    proc_net = raw_kg * proc_price - proc_cost
    gain = proc_net - raw_rev
    if gain <= 0:
        return None
    return {
        "q": f"A farmer harvests ${raw_kg}\\text{{ kg}}$ of tomatoes. Sold raw at {fmt_rand(raw_price)}/kg, they earn {fmt_rand(raw_rev)}. If processed into sauce and sold at {fmt_rand(proc_price)}/kg (same weight) with processing costs of {fmt_rand(proc_cost, 0)}, how much EXTRA net income does value-adding generate?",
        "a": fmt_rand(gain),
        "wrongs": rand_distractors(gain, rng, extras=[proc_net, gain + proc_cost, raw_rev, gain * 2]),
        "memo": memo(
            f"Given: Raw $= {fmt_rand(raw_rev)}$; Processed net $= {fmt_rand(raw_kg * proc_price)} - {fmt_rand(proc_cost, 0)} = {fmt_rand(proc_net)}$.",
            "Formula: $\\text{Extra income} = \\text{Processed net} - \\text{Raw revenue}$.",
            f"Calculate: ${fmt_num(proc_net, 2)} - {fmt_num(raw_rev, 2)}$.",
            f"Answer: {fmt_rand(gain)}.",
        ),
    }


@bank.archetype("hard", "Land Reform Programmes", EVAL, term=2, weight=2.5)
def hard_post_settlement_support_challenge(rng):
    return {
        "q": "Why do some newly resettled land-reform farms experience declining productivity in their first few years unless post-settlement support is provided?",
        "a": "New farmers often lack access to production credit, implements, extension training, and reliable market linkages needed for commercial-scale operations.",
        "wrongs": [
            "Resettled land loses all soil minerals automatically when ownership changes.",
            "Rainfall stops permanently on redistributed farms.",
            "Commercial crops refuse to grow for new owners.",
            "All agricultural legislation bans newly resettled farmers from selling produce.",
            "Tractors cannot operate on redistributed land.",
            "Extension officers are prohibited from visiting farms.",
        ],
        "memo": memo(
            "Given: Post-settlement challenges in land reform.",
            "Policy evaluation: Land transfer alone is insufficient without capital, training, inputs, and market access.",
            "Evaluate: Comprehensive Farmer Support Programmes (CASP) bridge this gap.",
            "Answer: Lack of credit, implements, training, and market linkages.",
        ),
    }


@bank.archetype("hard", "Farm Economics", EVAL, weight=3.0)
def hard_food_security_vs_population_growth(rng):
    pop_m = rng.choice([50, 55, 60, 62, 65])
    demand_per_person_kg = rng.choice([120, 140, 150, 160])
    # Total maize needed in million tonnes (1 tonne = 1000 kg)
    need_mt = (pop_m * demand_per_person_kg) / 1000.0
    local_prod_mt = round(need_mt * rng.choice([0.80, 0.85, 0.90]), 2)
    deficit_mt = round(need_mt - local_prod_mt, 2)
    return {
        "q": f"A country of ${pop_m}\\text{{ million}}$ people requires ${demand_per_person_kg}\\text{{ kg}}$ of staple grain per person per year ($1\\text{{ tonne}} = 1000\\text{{ kg}}$). If local farms produce ${fmt_num(local_prod_mt, 2)}\\text{{ million tonnes}}$, how many million tonnes must be imported to ensure food security?",
        "a": fmt_qty(deficit_mt, "million tonnes", dp=2),
        "wrongs": numeric_distractors(deficit_mt, "million tonnes", rng, extras=[need_mt, local_prod_mt, deficit_mt * 2, deficit_mt / 2.0], dp=2),
        "memo": memo(
            f"Given: Population $= {pop_m}\\text{{ m}}$, demand $= {demand_per_person_kg}\\text{{ kg/person}}$, local $= {fmt_num(local_prod_mt, 2)}\\text{{ m tonnes}}$.",
            "Steps: $\\text{Required (m tonnes)} = \\frac{\\text{Pop (m)} \\times \\text{kg/person}}{1000}$; $\\text{Import} = \\text{Required} - \\text{Local}$.",
            f"Calculate: Required $= {fmt_num(need_mt, 2)}\\text{{ m tonnes}}$, Import $= {fmt_num(need_mt, 2)} - {fmt_num(local_prod_mt, 2)}$.",
            f"Answer: ${fmt_num(deficit_mt, 2)}\\text{{ million tonnes}}$.",
        ),
    }


@bank.archetype("hard", "Agri-Industry Sectors", EVAL, weight=2.5)
def hard_legislation_purpose_matching(rng):
    acts = [
        ("Conservation of Agricultural Resources Act (CARA)", "prevent soil erosion, control invader weeds, and protect water resources on farmland"),
        ("National Water Act", "regulate equitable and sustainable allocation of irrigation water licences"),
        ("Animal Diseases Act", "control notifiable livestock diseases (e.g. foot-and-mouth) via quarantine and vaccination"),
    ]
    act, purpose = rng.choice(acts)
    wrongs = [a[0] for a in acts if a[0] != act] + ["Companies Act", "Basic Conditions of Employment Act only", "VAT Act", "Customs Tariff Act"]
    return {
        "q": f"Which South African agricultural law empowers the state to {purpose}?",
        "a": act,
        "wrongs": wrongs[:6],
        "memo": memo(f"Given: Mandate = {purpose}.", "Agricultural legislation (CAPS Grade 10).", f"Match: {act}.", f"Answer: {act}."),
    }


if __name__ == "__main__":
    bank.save()
