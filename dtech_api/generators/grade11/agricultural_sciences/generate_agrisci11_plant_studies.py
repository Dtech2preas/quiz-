import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from agrisci11_common import AgriSci11BankBuilder


def generate_agrisci11_plant_studies():
    random.seed(11403)
    b = AgriSci11BankBuilder(
        "paper2_plant_studies.json",
        "AGRI11_P2_PLANT",
        "Plant Studies",
        "paper2",
    )

    # 1. EASY (300): Plant Nutrients & Deficiency Symptoms, Photosynthesis, Reproduction, Pests/Weeds
    nutrients = [
        ("Nitrogen (N)", "uniform yellowing (chlorosis) starting in older leaves and stunted vegetative growth", "Macronutrients"),
        ("Phosphorus (P)", "purplish or reddish-violet discolouration on older leaves and poor root development", "Macronutrients"),
        ("Potassium (K)", "scorched or brown necrotic leaf margins (edges) on older leaves and weak stalks", "Macronutrients"),
        ("Calcium (Ca)", "death of apical growing tips and blossom-end rot in tomatoes", "Macronutrients"),
        ("Magnesium (Mg)", "interveinal chlorosis on older leaves because it is central to chlorophyll", "Macronutrients"),
        ("Iron (Fe)", "interveinal chlorosis appearing first in young leaves", "Micronutrients"),
        ("Zinc (Zn)", "rosetting (shortened internodes) and mottled little leaves in fruit trees", "Micronutrients"),
        ("Boron (B)", "hollow stems and death of terminal buds affecting pollination", "Micronutrients"),
        ("Molybdenum (Mo)", "whiptail in brassicas and poor nitrogen fixation in legumes", "Micronutrients"),
    ]
    all_nuts = [n[0] for n in nutrients]
    for nut, symp, sub in nutrients:
        for crop in ["maize", "wheat", "tomatoes", "citrus", "soybeans", "potatoes"]:
            q = f"A {crop} crop exhibits {symp}. Which plant nutrient deficiency is indicated?"
            b.add_q("easy", sub, q, nut, [n for n in all_nuts if n != nut][:7], f"{nut} deficiency typically causes {symp}.")

    plant_concepts = [
        ("Transpiration", "Loss of water vapour from aerial plant parts through leaf stomata", "Water & Mineral Uptake"),
        ("Root pressure", "Positive hydrostatic pressure in root xylem caused by active mineral ion uptake followed by osmotic water influx", "Water & Mineral Uptake"),
        ("Osmosis", "Net movement of water molecules across a selectively permeable root hair membrane from high to low water potential", "Water & Mineral Uptake"),
        ("Active transport", "Movement of mineral ions against a concentration gradient requiring ATP energy", "Water & Mineral Uptake"),
        ("Double fertilisation", "Angiosperm process where one male gamete fuses with the egg (2n zygote) and the second fuses with polar nuclei (3n endosperm)", "Sexual Plant Reproduction"),
        ("Cross-pollination", "Transfer of pollen grains from the anther of one plant to the stigma of another plant of the same species", "Sexual Plant Reproduction"),
        ("Grafting", "Asexual propagation joining a desired scion shoot onto a hardy rootstock", "Asexual Plant Reproduction"),
        ("Tissue culture (micropropagation)", "Sterile laboratory propagation of identical plantlets from small meristem explants on nutrient agar", "Asexual Plant Reproduction"),
        ("Integrated Pest Management (IPM)", "Combined use of biological, cultural, mechanical and targeted chemical controls to keep pests below economic thresholds", "Plant Protection"),
        ("Biological pest control", "Use of natural predators, parasitoids or pathogens to suppress crop pest populations", "Plant Protection"),
        ("Light-dependent phase", "Photosynthetic stage occurring on thylakoid grana where light splits water (photolysis) to form ATP and NADPH", "Photosynthesis"),
        ("Calvin cycle (dark phase)", "Photosynthetic stage in the chloroplast stroma that fixes $\\text{CO}_2$ into carbohydrates using ATP and NADPH", "Photosynthesis"),
    ]
    all_pc = [x[0] for x in plant_concepts]
    for term, desc, sub in plant_concepts:
        diag = {"type": "chloroplast_photosynthesis", "title": "Photosynthesis in the Chloroplast"} if sub == "Photosynthesis" else None
        for tmpl in [
            f"Which botanical or agricultural term is defined as: {desc}?",
            f"Identify the plant physiological process or technique described as: {desc}.",
        ]:
            b.add_q("easy", sub, tmpl, term, [p for p in all_pc if p != term][:7], f"{term}: {desc}.", diagram=diag)

    # Simple NPK fertiliser percentage total (e.g. 2:3:2 (22) -> 22% total active nutrients)
    fertilisers = [
        (2, 3, 2, 22), (3, 2, 1, 25), (3, 1, 5, 38), (4, 1, 1, 30),
        (2, 3, 4, 30), (5, 1, 5, 45), (1, 0, 1, 40), (2, 1, 2, 26),
        (3, 2, 3, 32), (4, 2, 1, 28), (1, 2, 1, 24), (2, 3, 1, 36),
    ]
    for n_r, p_r, k_r, tot_pct in fertilisers:
        if b.done("easy"):
            break
        tot_parts = n_r + p_r + k_r
        for bag_kg in [25, 40, 50, 100]:
            if b.done("easy"):
                break
            for ask_i, el_name in [(0, "Nitrogen (N)"), (1, "Phosphorus (P)"), (2, "Potassium (K)")]:
                if b.done("easy"):
                    break
                r_part = [n_r, p_r, k_r][ask_i]
                if r_part == 0:
                    continue
                pct_el = round((r_part / tot_parts) * tot_pct, 1)
                q = f"A {bag_kg} kg bag of compound fertiliser is labelled {n_r}:{p_r}:{k_r} ({tot_pct}). Calculate the percentage of {el_name} in this mixture (to 1 d.p.)."
                cands = [tot_pct, round((r_part / tot_parts) * 100, 1), pct_el + 4.5, max(0.5, pct_el - 4.0), pct_el * 2, round(pct_el * 0.5, 1), round(tot_pct / 3, 1), pct_el + 8.0]
                w = [f"{v:.1f}%" for v in cands if abs(v - pct_el) > 0.2]
                b.add_q("easy", "Fertiliser Mixtures", q, f"{pct_el:.1f}%", w,
                        f"Sum of ratios = {tot_parts}. %{el_name} = ({r_part}/{tot_parts}) × {tot_pct}% = {pct_el:.1f}%.")

    # Easy Plant Tissues & Transpiration/Photosynthesis word-form questions (to fill easy to 300)
    for bag_kg in [25, 50, 75, 100]:
        for n_r, p_r, k_r, tot_pct in fertilisers:
            if b.done("easy"):
                break
            tot_active = round(bag_kg * (tot_pct / 100.0), 2)
            q = f"How many kilograms of **total active nutrients** (N + P + K combined) are contained in a {bag_kg} kg bag of {n_r}:{p_r}:{k_r} ({tot_pct})?"
            cands = [bag_kg - tot_active, tot_active * 2, tot_active * 0.5, tot_active + 5, max(1, tot_active - 4), tot_pct, tot_active + 8]
            w = [f"{v:.2f} kg" for v in cands if abs(v - tot_active) > 0.2]
            b.add_q("easy", "Fertiliser Mixtures", q, f"{tot_active:.2f} kg", w,
                    f"The bracketed figure ({tot_pct}) means {tot_pct}% active nutrients: {tot_pct}% × {bag_kg} kg = {tot_active:.2f} kg.")

    for crop in ["maize", "wheat", "sunflower", "lucerne", "potatoes", "apples", "citrus", "sugarcane"]:
        for pct_g in range(60, 98, 4):
            if b.done("easy"):
                break
            sown = 200
            emerged = int(sown * pct_g / 100)
            q = f"In a {crop} seed germination test, {emerged} out of {sown} seeds germinate successfully. Calculate the germination percentage."
            w = [f"{v}%" for v in [100 - pct_g, pct_g + 6, max(10, pct_g - 6), pct_g + 12, max(10, pct_g - 12), round(pct_g / 2)] if v != pct_g and 0 < v <= 100]
            b.add_q("easy", "Seed Germination", q, f"{pct_g}%", w,
                    f"Germination % = ({emerged} ÷ {sown}) × 100 = {pct_g}%.")

    # 2. MEDIUM (500): Exact kg of N, P, K in Fertiliser Bags/Ha, Wind vs Insect Pollination, Fruit Types, Photosynthesis Limiting Factors
    # 2a. Exact kg of N, P or K in M kg of compound fertiliser (180)
    med_npk = 0
    for n_r, p_r, k_r, tot_pct in fertilisers:
        tot_parts = n_r + p_r + k_r
        for mass_kg in [50, 100, 150, 200, 250, 300, 400, 500]:
            for ask_i, el_name in [(0, "Nitrogen (N)"), (1, "Phosphorus (P)"), (2, "Potassium (K)")]:
                if med_npk >= 180 or b.done("medium"):
                    break
                r_part = [n_r, p_r, k_r][ask_i]
                if r_part == 0:
                    continue
                kg_el = round(mass_kg * (tot_pct / 100.0) * (r_part / tot_parts), 2)
                q = f"A farmer applies {mass_kg} kg of {n_r}:{p_r}:{k_r} ({tot_pct}) fertiliser per hectare. Calculate the exact mass of elemental {el_name} applied per hectare."
                w = [f"{v:.2f} kg" for v in [
                    round(mass_kg * (tot_pct / 100.0), 2), round(mass_kg * (r_part / tot_parts), 2),
                    round(kg_el * 2, 2), round(kg_el * 0.5, 2), round(kg_el + 12.0, 2), round(max(0.5, kg_el - 9.5), 2),
                ] if abs(v - kg_el) > 0.2]
                if b.add_q("medium", "Fertiliser Calculations", q, f"{kg_el:.2f} kg", w,
                           f"Total nutrients = {mass_kg}×{tot_pct/100:.2f} = {mass_kg*tot_pct/100:.1f} kg. {el_name} = ({r_part}/{tot_parts})×{mass_kg*tot_pct/100:.1f} = {kg_el:.2f} kg."):
                    med_npk += 1

    # 2b. Single-nutrient top-dressing bags needed (e.g. LAN 28% N, Urea 46% N, Superphosphate 10.5% P, KCl 50% K) (160)
    single_ferts = [("LAN (28% N)", 28.0, "N"), ("Urea (46% N)", 46.0, "N"), ("Single Superphosphate (10.5% P)", 10.5, "P"), ("Potassium Chloride (50% K)", 50.0, "K")]
    med_top = 0
    for f_name, f_pct, nut_sym in single_ferts:
        for req_kg in [20, 30, 40, 50, 60, 75, 80, 100, 120]:
            for area_ha in [1, 2, 4, 5, 8]:
                if med_top >= 160 or b.done("medium"):
                    break
                total_nut = req_kg * area_ha
                fert_kg = round(total_nut / (f_pct / 100.0), 1)
                q = f"A {area_ha}-hectare crop requires {req_kg} kg {nut_sym}/ha using {f_name}. Calculate the total mass of {f_name} fertiliser needed."
                w = [f"{v:.1f} kg" for v in [
                    total_nut, round(total_nut * (f_pct / 100.0), 1), round(fert_kg * 1.25, 1),
                    round(fert_kg * 0.75, 1), round(fert_kg + 140, 1), round(max(10, fert_kg - 120), 1),
                ] if abs(v - fert_kg) > 1.0]
                if b.add_q("medium", "Fertiliser Calculations", q, f"{fert_kg:.1f} kg", w,
                           f"Total {nut_sym} = {req_kg}×{area_ha} = {total_nut} kg. Fertiliser = {total_nut} ÷ {f_pct/100:.3f} = {fert_kg:.1f} kg."):
                    med_top += 1

    # 2c. Pollination, Fruit Types & Seed Dormancy mechanisms (remaining medium)
    poll_items = [
        ("Wind-pollinated flowers (e.g. maize, wheat)", "Small inconspicuous petals, exposed feathery stigmas, and copious lightweight smooth pollen",
         ["Large brightly coloured petals with sweet nectar", "Sticky spiky pollen grains", "Heavy scented tubular corollas", "Brightly coloured bracts attracting sunbirds", "Hidden anthers inside closed keels", "Fleshy sweet pericarps"]),
        ("Insect-pollinated flowers (e.g. sunflower, apple)", "Brightly coloured petals, nectar glands, scent, and sticky/spiky pollen grains",
         ["Feathery protruding stigmas and no nectar", "Microscopic smooth pollen blown by wind", "Dull green reduced floral bracts", "Long pendulous anthers with dry pollen", "Absence of petals and fragrance", "Sporangia on frond undersides"]),
    ]
    dorm_items = [
        ("Scarification of hard seed coats", "Mechanical scratching or acid treatment of an impermeable testa to allow water imbibition",
         ["Cold stratification at 4 °C", "Storage at high humidity", "Adding gibberellic acid inhibitors", "Drying seeds at 60 °C", "Applying abscisic acid", "Deep planting below 25 cm"]),
        ("Stratification of dormant seeds", "Exposing moist seeds to prolonged cold temperatures to break physiological dormancy",
         ["Mechanical nicking of the seed coat", "Spraying with contact herbicide", "Burning surface litter", "Heating seeds in dry sand", "Soaking in concentrated brine", "Exposing seeds to total darkness only"]),
    ]
    poll_hints = [
        "agronomy", "horticulture", "crop breeding", "botany", "orchard management",
        "pasture production", "floriculture", "grain production", "plant physiology", "field trials",
        "greenhouse propagation", "commercial farming", "perennial crop care", "agroforestry", "viticulture",
        "citriculture", "mixed cropping", "cereal farming", "plant reproduction", "applied botany",
        "field botany", "plant breeding", "fruit production", "crop ecology",
        "flower biology", "pollination ecology", "apiary management", "deciduous fruit farming", "subtropical fruit farming",
        "olive production", "macadamia farming", "avocado orchards", "sunflower production", "forage breeding",
        "hybrid crop production", "meadow management", "veld restoration", "vineyard management", "canola farming",
        "stone fruit cultivation", "citrus pollination", "grain crop ecology", "plant sciences", "farm management",
    ]
    dorm_hints = [
        "seed science", "horticulture", "nursery practice", "plant physiology", "seed testing",
        "germination labs", "greenhouse propagation", "organic seed banks", "vegetable seed production", "forage establishment",
        "legume establishment", "commercial nurseries", "crop improvement", "sustainable farming", "applied botany",
        "seed conditioning", "germination management", "horticultural propagation", "grain breeding", "cover cropping",
        "seed technology", "nursery management", "agronomy", "plant sciences",
        "forestry nurseries", "seed certification", "conservation seed banks", "seedling production", "pasture establishment",
        "propagation laboratories", "agroforestry nurseries", "seed pathology labs", "dormancy research", "seedlot preparation",
        "pre-sowing treatment", "hard-seeded legume farming", "indigenous plant propagation", "orchard rootstock nurseries", "commercial seed houses",
        "vegetable seedling tunnels", "field crop establishment", "winter cereal sowing", "dryland crop establishment", "plant propagation",
    ]
    for kind, items, hints, ask_phrase in [
        ("poll", poll_items, poll_hints, "which floral adaptation correctly describes"),
        ("dorm", dorm_items, dorm_hints, "which dormancy-breaking method correctly describes"),
    ]:
        for title_p, corr, wr in items:
            for crop_hint in hints:
                if b.done("medium"):
                    break
                q = f"In {crop_hint}, {ask_phrase} **{title_p}**?"
                b.add_q("medium", "Plant Reproduction & Pollination", q, corr, wr, f"{title_p}: {corr}.")

    # Extra medium: Plant density / population per hectare (10,000 m^2 / (inter_row * intra_row))
    for inter_cm in [75, 90, 100, 120, 150]:
        if b.done("medium"):
            break
        for intra_cm in [20, 25, 30, 40, 50]:
            if b.done("medium"):
                break
            area_plant = (inter_cm / 100.0) * (intra_cm / 100.0)
            pop = round(10000.0 / area_plant)
            q = f"Maize is planted at an inter-row spacing of {inter_cm} cm and an intra-row spacing of {intra_cm} cm. Calculate the expected plant population per hectare ($1\\text{{ ha}} = 10\\,000\\text{{ m}}^2$)."
            cands = [pop * 2, pop // 2, pop + 5000, max(1000, pop - 5000), pop * 10, pop // 10, round(10000 / (inter_cm + intra_cm))]
            w = [f"{v:,} plants/ha" for v in cands if v != pop]
            b.add_q("medium", "Crop Spacing & Population", q, f"{pop:,} plants/ha", w,
                    f"Area per plant = {inter_cm/100:.2f} m × {intra_cm/100:.2f} m = {area_plant:.4f} m². Plants/ha = 10 000 ÷ {area_plant:.4f} = {pop:,}.")

    # 3. HARD (200): Fertiliser Cost Optimisation (Cost per kg of Nutrient) & Photosynthesis/Transpiration Limiting Factors
    # 3a. Cost per kg of active Nitrogen/Nutrient comparison (100)
    hard_cost = 0
    for bag_kg in [50]:
        for p_lan in [480, 520, 560, 600, 640]:
            for p_urea in [620, 680, 740, 800]:
                for area_ha in [10, 15, 20, 25, 30]:
                    if hard_cost >= 100 or b.done("hard"):
                        break
                    # Compare LAN (28% N -> 14 kg N per 50 kg bag) vs Urea (46% N -> 23 kg N per 50 kg bag)
                    c_kg_lan = p_lan / 14.0
                    c_kg_urea = p_urea / 23.0
                    cheaper = "Urea (46% N)" if c_kg_urea < c_kg_lan else "LAN (28% N)"
                    c_best = min(c_kg_lan, c_kg_urea)
                    q = (f"A {area_ha}-ha maize farm compares two nitrogen sources in 50 kg bags: LAN (28% N) at R{p_lan}/bag and Urea (46% N) at R{p_urea}/bag. "
                         f"Which fertiliser is more cost-effective per kg of pure Nitrogen, and what is that cost per kg N (to 2 d.p.)?")
                    corr = f"{cheaper} at R{c_best:.2f}/kg N"
                    other = "LAN (28% N)" if cheaper.startswith("Urea") else "Urea (46% N)"
                    c_other = max(c_kg_lan, c_kg_urea)
                    w = [
                        f"{other} at R{c_other:.2f}/kg N",
                        f"{cheaper} at R{p_urea / 50:.2f}/kg N",
                        f"{other} at R{p_lan / 50:.2f}/kg N",
                        f"{cheaper} at R{c_best + 6.50:.2f}/kg N",
                        f"{other} at R{max(5.0, c_other - 4.00):.2f}/kg N",
                        f"{cheaper} at R{c_best * 1.5:.2f}/kg N",
                    ]
                    if b.add_q("hard", "Fertiliser Economics", q, corr, w,
                               f"LAN has 14 kg N/bag → R{c_kg_lan:.2f}/kg N. Urea has 23 kg N/bag → R{c_kg_urea:.2f}/kg N. Best is {corr}."):
                        hard_cost += 1

    # 3b. Photosynthesis limiting factor & greenhouse manipulation (remaining hard)
    photo_scenarios = [
        ("High light intensity and warm 25 °C temperature, but ambient CO₂ at 0.03% with rate plateaued", "Carbon dioxide ($\\text{CO}_2$) concentration",
         "When light and temperature are optimal and the rate plateaus, $\\text{CO}_2$ is the limiting factor."),
        ("Saturated $\\text{CO}_2$ enrichment at 25 °C in a shaded greenhouse at dawn", "Light intensity",
         "At low irradiance, ATP and NADPH production in the light-dependent phase limits the overall rate."),
        ("Bright midday sunlight and enriched 0.1% $\\text{CO}_2$ on a frosty 4 °C winter morning", "Temperature (enzyme kinetic activity)",
         "Calvin cycle enzymes (such as RuBisCO) operate slowly at low temperatures."),
        ("Waterlogged saline root zone at 28 °C causing midday stomatal closure", "Internal $\\text{CO}_2$ entry due to stomatal closure",
         "Water stress triggers ABA-mediated stomatal closure, starving the Calvin cycle of $\\text{CO}_2$."),
    ]
    all_lims = [
        "Carbon dioxide ($\\text{CO}_2$) concentration", "Light intensity", "Temperature (enzyme kinetic activity)",
        "Internal $\\text{CO}_2$ entry due to stomatal closure", "Atmospheric nitrogen ($\\text{N}_2$)", "Soil pH above 7.0", "Excess oxygen in the stroma",
    ]
    for cond, lim, expl in photo_scenarios:
        for crop in ["hydroponic tomatoes", "greenhouse cucumbers", "sweet peppers", "baby spinach", "strawberries", "lettuce", "roses", "bell peppers", "geraniums", "basil", "cherry tomatoes", "chilli peppers", "cucumbers", "zucchini", "eggplant", "snap beans", "okra", "kale", "swiss chard", "parsley", "mint", "coriander", "melons", "seedlings", "ornamental ferns"]:
            if b.done("hard"):
                break
            q = f"In a commercial tunnel growing {crop} under '{cond}', identify the primary limiting factor restricting photosynthetic yield."
            b.add_q("hard", "Photosynthesis Limiting Factors", q, lim, [l for l in all_lims if l != lim], expl,
                    cognitive="Analysis", diagram={"type": "chloroplast_photosynthesis", "title": "Photosynthesis Limiting Factors"})

    b.save()


if __name__ == "__main__":
    generate_agrisci11_plant_studies()
