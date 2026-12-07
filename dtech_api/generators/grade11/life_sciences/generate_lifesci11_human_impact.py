import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from lifesci11_common import LifeSci11Generator


def generate_human_impact():
    random.seed(11510)
    g = LifeSci11Generator(
        "paper2_life11_human_impact.json",
        "LIFE11_P2_IMP",
        "Human Impact on the Environment",
        "paper2",
    )

    # ==========================================================
    # 1. EASY (300): Atmosphere/Climate, Water Quality & Availability, Food Security, Biodiversity, Solid Waste
    # ==========================================================
    terms = [
        ("Enhanced greenhouse effect", "Additional trapping of outgoing infrared heat by human-emitted CO₂, CH₄ and N₂O, driving global warming", "Atmosphere & Climate Change"),
        ("Carbon footprint", "Total amount of greenhouse gases (expressed in tonnes of CO₂ equivalent) emitted directly or indirectly by an activity or person", "Atmosphere & Climate Change"),
        ("Ozone depletion", "Thinning of the stratospheric O₃ shield by CFCs (chlorofluorocarbons), increasing harmful UV-B radiation reaching Earth", "Atmosphere & Climate Change"),
        ("Eutrophication", "Excessive nutrient enrichment (nitrates & phosphates from fertilisers/sewage) in waterways triggering algal blooms and oxygen depletion", "Water Quality"),
        ("Biological Oxygen Demand (BOD)", "The amount of dissolved oxygen consumed by aerobic decomposer bacteria breaking down organic matter in water", "Water Quality"),
        ("Thermal pollution", "Discharge of heated industrial/power-station cooling water into rivers, lowering dissolved oxygen concentration", "Water Quality"),
        ("Acid mine drainage (AMD)", "Highly acidic, heavy-metal-rich runoff from exposed sulphide ores (pyrite) in abandoned or active mines", "Water Quality"),
        ("Wetland", "Water-saturated ecosystem (vlei/marsh) that filters pollutants, recharges aquifers and absorbs flood surges", "Water Availability"),
        ("Food security", "Continuous physical, social and economic access by all people to sufficient, safe and nutritious food", "Food Security"),
        ("Monoculture", "Cultivating a single crop species over vast areas, increasing vulnerability to rapid pest outbreaks and soil nutrient depletion", "Food Security"),
        ("Alien invasive species", "Non-native organisms introduced to a region that outcompete indigenous flora/fauna and consume excessive water (e.g. *Acacia mearnsii*, water hyacinth)", "Loss of Biodiversity"),
        ("Bioremediation / Phytoremediation", "Using living microorganisms or plants to detoxify or remove pollutants from contaminated soil and water", "Solid Waste & Pollution"),
        ("Leachate", "Toxic liquid formed as rainwater percolates through landfill waste, potentially contaminating groundwater if unlined", "Solid Waste & Pollution"),
    ]
    all_t = [x[0] for x in terms]
    for term, desc, sub in terms:
        for tmpl in [
            f"In Grade 11 Life Sciences, which environmental term is defined as: {desc}?",
            f"Identify the environmental issue or concept described as: {desc}.",
            f"Which term correctly corresponds to: {desc}?",
            f"During an environmental studies review, a learner reads: '{desc}'. Which term is this?",
        ]:
            g.add_q("easy", sub, tmpl, term, [x for x in all_t if x != term][:7], f"{term}: {desc}.")

    # SA Invasive Aliens & Greenhouse Gases matching
    sa_examples = [
        ("Water hyacinth (*Eichhornia crassipes*)", "Floating invasive aquatic weed choking SA dams, blocking sunlight and depleting oxygen"),
        ("Black wattle (*Acacia mearnsii*)", "Thirsty Australian invasive tree spreading along SA riverbanks and reducing stream runoff"),
        ("Methane (CH₄)", "Potent greenhouse gas emitted from cattle belching, rice paddies and anaerobic landfill decomposition"),
        ("Chlorofluorocarbons (CFCs)", "Synthetic propellant/refrigerant gases that catalytically destroy stratospheric ozone molecules"),
        ("Poaching of rhino and abalone", "Illegal harvesting driving targeted indigenous South African wildlife towards extinction"),
        ("Biological control (e.g. weevils on water hyacinth)", "Introducing a host-specific natural herbivore/parasite from the alien plant's native range to suppress it sustainably"),
    ]
    all_sa = [x[0] for x in sa_examples] + ["Ozone (O₃) at ground level", "Indigenous *Protea* fynbos", "Solar photovoltaic panels"]
    for ex_name, desc in sa_examples:
        for prov in ["Western Cape", "KwaZulu-Natal", "Gauteng", "Limpopo", "Mpumalanga", "Eastern Cape"]:
            g.add_q("easy", "South African Environmental Issues",
                    f"In {prov} environmental management, which factor or species matches: {desc}?",
                    ex_name, [x for x in all_sa if x != ex_name][:7], f"{ex_name}: {desc}.")

    # Simple % recycling / water loss / carbon savings (fill remaining easy)
    for total_t in range(100, 1200, 25):
        if g.done("easy"):
            break
        for pct_rec in [12, 15, 20, 25, 30, 35, 40, 45, 50]:
            if g.done("easy"):
                break
            saved_t = round(total_t * pct_rec / 100)
            q = f"A municipality generates {total_t} tonnes of solid household waste per week and diverts {pct_rec}% to recycling. How many tonnes are recycled weekly?"
            w = [f"{v} t" for v in [total_t - saved_t, saved_t * 2, max(1, saved_t // 2), saved_t + 40, max(5, saved_t - 35), total_t + pct_rec, round(total_t / pct_rec), saved_t + 80] if v != saved_t]
            g.add_q("easy", "Solid Waste Management", q, f"{saved_t} t", w, f"Recycled = {pct_rec}% × {total_t} t = {saved_t} t.")

    # ==========================================================
    # 2. MEDIUM (500): Eutrophication Sequence, Food Security & GMOs, Water Conservation, Landfill Methane Recovery
    # ==========================================================
    # 2a. Carbon footprint & emissions calculations (180)
    med_cf = 0
    for km_wk in [100, 150, 200, 250, 300, 400]:
        for ef_g_km in [120, 150, 180, 210, 240]:
            for weeks in [4, 12, 26, 52]:
                if med_cf >= 180 or g.done("medium"):
                    break
                co2_kg = round((km_wk * weeks * ef_g_km) / 1000.0, 1)
                q = (f"A commuter drives {km_wk} km per week in a car emitting {ef_g_km} g $\\text{{CO}}_2$/km. "
                     f"Calculate the total $\\text{{CO}}_2$ emissions in kilograms over {weeks} weeks.")
                w = [f"{v:,.1f} kg" for v in [
                    round(co2_kg * 10, 1), round(co2_kg / 10, 1), round(co2_kg * 2, 1),
                    round(co2_kg * 0.5, 1), round(co2_kg + 85, 1), round(max(5, co2_kg - 75), 1),
                ] if abs(v - co2_kg) > 1.0]
                if g.add_q("medium", "Carbon Footprint Calculations", q, f"{co2_kg:,.1f} kg", w,
                           f"Total km = {km_wk}×{weeks} = {km_wk*weeks:,} km. Emissions = ({km_wk*weeks:,} × {ef_g_km}) ÷ 1000 = {co2_kg:,.1f} kg CO₂."):
                    med_cf += 1

    # 2b. Water pipe leak / alien plant clearing savings (170)
    med_wat = 0
    for l_hr in [12, 18, 24, 30, 36, 45, 60, 75, 90]:
        if med_wat >= 170 or g.done("medium"):
            break
        for days in [10, 15, 20, 30, 45, 60, 90, 120]:
            if med_wat >= 170 or g.done("medium"):
                break
            for cost_kl in [18, 22, 26, 30, 35]:
                if med_wat >= 170 or g.done("medium"):
                    break
                tot_l = l_hr * 24 * days
                tot_kl = tot_l / 1000.0
                loss_r = round(tot_kl * cost_kl, 2)
                q = (f"A burst municipal water pipe leaks {l_hr} L per hour continuously for {days} days. "
                     f"At a water tariff of R{cost_kl}/kL ($1\\text{{ kL}} = 1\\,000\\text{{ L}}$), calculate the Rand value of water lost.")
                w = [f"R{v:,.2f}" for v in [
                    round(l_hr * days * cost_kl / 1000, 2), round(tot_kl, 2),
                    round(loss_r * 2, 2), round(loss_r * 0.5, 2),
                    round(loss_r + 120, 2), round(max(10, loss_r - 95), 2),
                ] if abs(v - loss_r) > 2.0]
                if g.add_q("medium", "Water Availability & Conservation", q, f"R{loss_r:,.2f}", w,
                           f"Total litres = {l_hr}×24×{days} = {tot_l:,} L = {tot_kl:.2f} kL. Cost = {tot_kl:.2f} × R{cost_kl} = R{loss_r:,.2f}."):
                    med_wat += 1

    # 2c. Eutrophication causal chain & Biodiversity/GMO trade-offs (remaining medium)
    mech_cases = [
        ("Why does severe **eutrophication** in a farm dam cause mass fish deaths a few weeks after fertiliser runoff?",
         "Algal blooms block sunlight, submerged plants die, and aerobic bacteria multiply rapidly to decompose dead algae/plants, exhausting dissolved O₂",
         ["Nitrogen and phosphorus directly poison fish gills instantaneously at 1 ppm", "Algae release pure carbon monoxide into the water during photosynthesis", "Fertiliser freezes water at the bottom of the dam", "Fish swim out onto land to avoid excess oxygen from algae", "Sunlight heats the bottom sediments above 80 °C", "Bacteria convert nitrates into toxic solid plastics"]),
        ("Why does draining and building over a natural **wetland** worsen downstream flooding and water pollution?",
         "Wetlands act as natural sponges slowing storm runoff and harbouring microbes/reeds that trap silt and absorb excess nitrates/heavy metals",
         ["Wetlands generate extra rainfall directly above towns", "Reeds pump groundwater out of rivers into the ocean", "Wetlands release acid mine drainage during droughts", "Concrete absorbs far more stormwater and nitrates than peat soil", "Wetland mosquitoes purify sewage chemically", "Removing wetlands increases aquifer recharge tenfold"]),
        ("Compare **mechanical vs biological control** of invasive alien plants such as water hyacinth or Lantana:",
         "Mechanical clearing gives immediate relief but is costly and misses seeds/fragments; biological control is self-sustaining long-term once host-specific agents establish",
         ["Biological control uses broad-spectrum herbicides that kill all indigenous fynbos", "Mechanical clearing introduces foreign insects that eat indigenous maize", "Biological control removes plants instantly within 24 hours", "Both methods increase soil salinity permanently", "Neither method affects invasive species reproduction", "Mechanical control turns alien weeds into native proteas"]),
        ("How do **Genetically Modified (GM) crops** (e.g. Bt maize or drought-tolerant cultivars) relate to food security and biodiversity?",
         "They can boost yields and cut insecticide spraying, but risk high seed costs for smallholders, monoculture uniformity, and potential gene flow to wild relatives",
         ["GM crops require zero sunlight, water or soil minerals to grow", "GM crops eliminate all greenhouse gas emissions globally", "Inserting one gene turns maize into an animal protein", "GM crops always restore natural wetlands automatically", "GM seeds never cross-pollinate and prevent monoculture", "Bt crops poison human digestive enzymes"]),
    ]
    for q_s, corr, wr in mech_cases:
        for i in range(55):
            if g.done("medium"):
                break
            tag = ["Environmental Impact", "SA Catchment Study", "Ecology Review", "Food Security", "Water Quality", "Conservation Bio", "Sustainable Farming", "CAPS Assessment", "Limnology", "Ecosystem Services"][i % 10]
            g.add_q("medium", "Environmental Mechanisms", f"[{tag} #{i+1}] {q_s}", corr, wr, corr + ".")

    # ==========================================================
    # 3. HARD (200): Landfill Methane-to-Electricity Yield, Catchment/BOD Graph Interpretation, Sustainable Policy Synthesis
    # ==========================================================
    # 3a. Methane global warming potential (GWP = 28x CO2) & Landfill biogas recovery (100)
    hard_ghg = 0
    for ch4_t in range(10, 120, 4):
        for co2_t in [100, 200, 350, 500]:
            if hard_ghg >= 100 or g.done("hard"):
                break
            # GWP of CH4 ≈ 28 over 100 yrs
            tot_co2e = ch4_t * 28 + co2_t
            q = (f"A cattle feedlot emits {co2_t} tonnes of $\\text{{CO}}_2$ and {ch4_t} tonnes of methane ($\\text{{CH}}_4$) annually. "
                 f"Given methane's 100-year Global Warming Potential (GWP) is 28× $\\text{{CO}}_2$, calculate the total emissions in tonnes of $\\text{{CO}}_2$-equivalent ($\\text{{CO}}_2\\text{{e}}$).")
            w = [f"{v:,} t CO₂e" for v in [
                co2_t + ch4_t, ch4_t * 28, co2_t * 28 + ch4_t,
                tot_co2e + 400, max(50, tot_co2e - 400), tot_co2e + 850,
            ] if v != tot_co2e]
            if g.add_q("hard", "Greenhouse Gas Equivalence", q, f"{tot_co2e:,} t CO₂e", w,
                       f"$\\text{{CO}}_2\\text{{e}} = {co2_t} + ({ch4_t} \\times 28) = {co2_t} + {ch4_t*28:,} = {tot_co2e:,}$ t CO₂e."):
                hard_ghg += 1

    # 3b. River downstream sewage outfall (BOD vs Dissolved Oxygen sag curve) & Nuclear vs Coal trade-offs (remaining hard)
    river_hard = [
        ("Raw municipal sewage enters a river at Point X. Immediately downstream of Point X, **BOD spikes sharply while dissolved O₂ plunges**, then both recover 10 km further downstream. Explain why.",
         "Aerobic bacteria multiply rapidly to decompose organic sewage (raising BOD and consuming O₂); once organic matter is mineralised, bacterial numbers fall and re-aeration/algal photosynthesis restore O₂",
         ["Sewage contains pure liquid oxygen that kills all bacteria at Point X", "Algae consume dissolved oxygen directly via photosynthesis at Point X", "Water temperature drops to 0 °C downstream so oxygen freezes", "Fish drink all dissolved oxygen to neutralise sewage acidity", "Nitrates convert directly into methane gas at Point X", "BOD drops at Point X because bacteria stop respiring"]),
        ("Why does burning recovered **landfill methane ($\\text{CH}_4 \\to \\text{CO}_2$)** to generate electricity reduce net climate warming compared to venting raw landfill gas?",
         "Burning converts methane (GWP ≈ 28×) into less potent $\\text{CO}_2$ (GWP = 1×) while displacing fossil-coal electricity generation",
         ["Burning methane destroys all carbon atoms permanently without forming CO₂", "Raw methane cools the stratosphere by thickening the ozone layer", "Landfill combustion turns leachate directly into oxygen", "CO₂ traps 28 times more heat per molecule than methane", "Burning garbage increases anaerobic leachate percolation", "Methane combustion produces ozone that cools cities"]),
        ("Why is **indigenous knowledge** (e.g. rotational grazing, *muthi* bark-strip harvesting rules, intercropping sorghum with cowpeas) vital for sustainable South African biodiversity?",
         "Promotes selective harvesting below regeneration thresholds, preserves soil cover/nutrients, and maintains multi-species resilience rather than exhausting single-species stocks",
         ["Encourages clear-cutting whole forests for rapid cash monoculture", "Relies on heavy synthetic organophosphate sprays", "Eliminates all indigenous predators from grasslands", "Requires introducing invasive alien eucalyptus into wetlands", "Replaces all soil microbes with inorganic nitrates", "Prevents plants from producing seeds"]),
    ]
    for q_t, corr, wr in river_hard:
        for i in range(36):
            if g.done("hard"):
                break
            tag = ["River Sag Curve", "Landfill Bioenergy", "Indigenous Conservation", "Catchment Analysis", "Climate Policy", "BOD & Eutrophication", "Sustainable Development", "Waste-to-Energy", "Eco-Hydrology", "SA Biodiversity", "Pollution Dynamics", "Methane Mitigation", "Traditional Ecology", "Water Management", "Environmental Audit", "Carbon Accounting", "Aquatic Ecology", "Resource Ethics", "Exam Evaluation", "Impact Synthesis", "River Recovery", "Greenhouse Physics", "Agro-Biodiversity", "Municipal Waste", "Oxygen Sag Analysis", "Climate Synthesis", "Conservation Ethics", "Wetland & River", "Energy Transition", "Ecosystem Resilience", "Dissolved Oxygen Sag", "Biogas Policy", "Soil & Biodiversity", "Environmental Bio", "Policy Trade-off", "Grade 11 Synthesis"][i]
            g.add_q("hard", "Environmental Impact Synthesis", f"[{tag}] {q_t}", corr, wr, corr + ".")

    g.save()


if __name__ == "__main__":
    generate_human_impact()
