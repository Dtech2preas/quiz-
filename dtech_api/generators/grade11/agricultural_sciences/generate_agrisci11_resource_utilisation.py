import math
import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from agrisci11_common import AgriSci11BankBuilder


def generate_agrisci11_resource_utilisation():
    random.seed(11404)
    b = AgriSci11BankBuilder(
        "paper2_resource_utilisation.json",
        "AGRI11_P2_RES",
        "Optimal Agricultural Resource Utilisation",
        "paper2",
    )

    # 1. EASY (300): Irrigation Systems, Tillage, Precision Farming, Hydroponics/Aquaculture, Drainage
    res_terms = [
        ("Drip (micro) irrigation", "Slow, targeted delivery of water directly to the plant root zone via emitters, minimising evaporation loss", "Irrigation Systems"),
        ("Centre-pivot irrigation", "Mechanised overhead sprinkler system rotating around a central water supply point to irrigate circular fields", "Irrigation Systems"),
        ("Flood (furrow) irrigation", "Surface irrigation method where water flows over fields by gravity with higher percolation and evaporation losses", "Irrigation Systems"),
        ("Zero-tillage (no-till)", "Conservation planting directly into undisturbed crop residue stubble without ploughing, reducing erosion and moisture loss", "Soil Cultivation & Tillage"),
        ("Subsoiling (ripping)", "Deep primary tillage using narrow tines to break compacted plough-pans without inverting topsoil", "Soil Cultivation & Tillage"),
        ("Crop rotation", "Sequential cultivation of different crop families (e.g. maize followed by legumes) on the same land to break pest cycles and restore N", "Cropping Systems"),
        ("Monoculture", "Growing the exact same crop species continuously on the same field season after season", "Cropping Systems"),
        ("Intercropping", "Simultaneous cultivation of two or more compatible crops on the same field in alternate rows or strips", "Cropping Systems"),
        ("Precision farming", "Site-specific crop management using GPS, GIS yield maps and variable-rate technology (VRT) to optimise inputs", "Precision Agriculture"),
        ("Hydroponics", "Soilless crop production where plant roots grow in an aerated mineral nutrient solution or inert substrate", "Protected Cultivation"),
        ("Aeroponics", "Soilless cultivation suspending roots in air and misting them periodically with a nutrient solution", "Protected Cultivation"),
        ("Aquaculture", "Controlled farming of aquatic organisms such as tilapia, trout or shellfish in ponds, raceways or tanks", "Aquaculture"),
        ("Subsurface pipe drainage", "Buried perforated pipes installed beneath waterlogged fields to lower the water table and remove excess gravitational water", "Soil Drainage"),
        ("Contour ploughing", "Cultivating and planting across the slope along equal-elevation lines to slow runoff and curb sheet/gully erosion", "Soil Conservation"),
        ("Windbreak (shelterbelt)", "Rows of trees or shrubs planted perpendicular to prevailing winds to reduce wind speed and soil blowing", "Soil Conservation"),
    ]
    all_terms = [x[0] for x in res_terms]
    for term, desc, sub in res_terms:
        for tmpl in [
            f"In Grade 11 Agricultural Sciences, which practice or system is defined as: {desc}?",
            f"Identify the agricultural resource-management method described as: {desc}.",
            f"Which term best matches: {desc}?",
        ]:
            b.add_q("easy", sub, tmpl, term, [t for t in all_terms if t != term][:7], f"{term}: {desc}.")

    # Land Capability Classes I to VIII
    land_classes = [
        ("Class I", "deep, level, well-drained fertile soils suitable for intensive annual cropping with minimal erosion risk"),
        ("Class II", "good arable land with slight limitations such as gentle slope requiring simple conservation tillage"),
        ("Class III", "moderately limited arable land requiring contour bunds, strip cropping and careful drainage"),
        ("Class IV", "severely limited arable land best suited to perennial pastures or occasional rotational cropping"),
        ("Class VI", "non-arable land unsuitable for cultivation, restricted to well-managed grazing or forestry"),
        ("Class VII", "steep or shallow non-arable land suitable only for careful extensive grazing or wildlife"),
        ("Class VIII", "rocky outcrops, wetlands or peaks unsuitable for farming, reserved for watershed conservation"),
    ]
    all_lc = [x[0] for x in land_classes]
    for cls, desc in land_classes:
        for prov in ["Free State", "Mpumalanga", "Limpopo", "KwaZulu-Natal", "Western Cape", "Eastern Cape", "North West", "Gauteng", "Northern Cape"]:
            if b.done("easy"):
                break
            q = f"During a soil survey in {prov}, a land block is described as having {desc}. Which Land Capability Class does this represent?"
            b.add_q("easy", "Soil Surveying & Land Capability", q, cls, [c for c in all_lc if c != cls], f"{cls} land has {desc}.")

    # Simple water volume from depth (mm) over area (ha): 1 mm on 1 ha = 10 m^3
    for mm in range(10, 80, 2):
        if b.done("easy"):
            break
        for ha in [1, 2, 3, 4, 5, 6, 8, 10, 12]:
            if b.done("easy"):
                break
            vol_m3 = mm * 10 * ha
            q = f"An irrigation schedule applies {mm} mm of water across a {ha}-hectare crop block ($1\\text{{ mm}}$ over $1\\text{{ ha}} = 10\\text{{ m}}^3$). Calculate the net volume of water applied in $\\text{{m}}^3$."
            w = [f"{v:,} m³" for v in [mm * ha, mm * 100 * ha, vol_m3 * 2, vol_m3 // 2, vol_m3 + 200, max(20, vol_m3 - 150), mm * 1000] if v != vol_m3]
            b.add_q("easy", "Irrigation Scheduling", q, f"{vol_m3:,} m³", w,
                    f"Volume = {mm} mm × 10 m³/(mm·ha) × {ha} ha = {vol_m3:,} m³.")

    # 2. MEDIUM (500): Gross Irrigation Requirement (Efficiency Adjustment), Centre-Pivot Area, Evapotranspiration Deficit
    # 2a. Gross irrigation volume accounting for application efficiency (180)
    med_irr = 0
    for net_mm in [20, 25, 30, 35, 40, 45, 50]:
        for ha in [4, 5, 8, 10, 12, 15, 20]:
            for eff, sys_name in [(60, "flood"), (75, "sprinkler"), (85, "centre-pivot"), (90, "drip")]:
                if med_irr >= 180 or b.done("medium"):
                    break
                net_m3 = net_mm * 10 * ha
                gross_m3 = round(net_m3 / (eff / 100.0), 1)
                q = (f"A {ha}-ha orchard requires {net_mm} mm of net root-zone water using a {sys_name} system with {eff}% application efficiency. "
                     f"Calculate the **gross** volume of water (in $\\text{{m}}^3$) that must be pumped ($1\\text{{ mm/ha}} = 10\\text{{ m}}^3$).")
                w = [f"{v:,.1f} m³" for v in [
                    net_m3, round(net_m3 * (eff / 100.0), 1), round(gross_m3 * 1.25, 1),
                    round(gross_m3 * 0.75, 1), round(gross_m3 + 500, 1), round(max(50, gross_m3 - 450), 1),
                ] if abs(v - gross_m3) > 2.0]
                if b.add_q("medium", "Irrigation Efficiency", q, f"{gross_m3:,.1f} m³", w,
                           f"Net = {net_mm}×10×{ha} = {net_m3:,} m³. Gross = {net_m3:,} ÷ {eff/100:.2f} = {gross_m3:,.1f} m³."):
                    med_irr += 1

    # 2b. Centre-pivot irrigated circular field area in hectares (1 ha = 10,000 m^2) (160)
    med_piv = 0
    for r_m in range(120, 450, 10):
        for rev_ctx in ["maize", "wheat", "potatoes", "lucerne", "soybeans"]:
            if med_piv >= 160 or b.done("medium"):
                break
            area_ha = round((3.142 * r_m * r_m) / 10000.0, 2)
            q = f"A centre-pivot boom of radius $r = {r_m}$ m irrigates a circular {rev_ctx} field ($\\pi = 3.142$). Calculate the irrigated area in hectares ($1\\text{{ ha}} = 10\\,000\\text{{ m}}^2$)."
            w = [f"{v:.2f} ha" for v in [
                round((2 * 3.142 * r_m) / 100, 2), round(area_ha * 10, 2), round(area_ha / 10, 2),
                round(area_ha * 2, 2), round(area_ha * 0.5, 2), round(area_ha + 6.5, 2), round(max(0.5, area_ha - 5.5), 2),
            ] if abs(v - area_ha) > 0.2]
            if b.add_q("medium", "Centre-Pivot Field Design", q, f"{area_ha:.2f} ha", w,
                       f"Area = $\\pi r^2 = 3.142 \\times {r_m}^2 = {3.142*r_m*r_m:,.0f}\\text{{ m}}^2 \\div 10\\,000 = {area_ha:.2f}$ ha."):
                med_piv += 1

    # 2c. Evapotranspiration (ET) irrigation interval & deficit (remaining medium)
    for paw_mm in [60, 75, 80, 90, 100, 120]:
        for mad_pct in [40, 50, 60]:
            for et_day in [4.0, 5.0, 6.0, 7.5]:
                for crop in ["maize", "soybeans", "wheat", "sunflower", "sugarbeans", "groundnuts"]:
                    if b.done("medium"):
                        break
                    allow_dep = paw_mm * (mad_pct / 100.0)
                    days = round(allow_dep / et_day, 1)
                    q = (f"A {crop} soil profile holds {paw_mm} mm of plant-available water, with irrigation triggered at {mad_pct}% depletion. "
                         f"If daily crop evapotranspiration (ET) is {et_day:.1f} mm/day, after how many days must irrigation be applied?")
                    w = [f"{v:.1f} days" for v in [
                        round(paw_mm / et_day, 1), round(days * 2, 1), round(days * 0.5, 1),
                        round(days + 3.0, 1), round(max(1.0, days - 2.5), 1), round(days + 6.0, 1),
                    ] if abs(v - days) > 0.2]
                    b.add_q("medium", "Irrigation Scheduling", q, f"{days:.1f} days", w,
                            f"Allowable depletion = {mad_pct}% × {paw_mm} = {allow_dep:.1f} mm. Interval = {allow_dep:.1f} ÷ {et_day:.1f} = {days:.1f} days.")

    # 3. HARD (200): Pump Flow Rate & Pumping Duration, Water Savings (Drip vs Flood), Precision VRT Input Savings
    # 3a. Pump runtime hours to deliver gross irrigation volume (100)
    hard_pump = 0
    for ha in [8, 10, 12, 16, 20, 25]:
        for net_mm in [24, 30, 36, 40]:
            for eff in [75, 80, 85]:
                for flow_m3_hr in [40, 50, 60, 80, 100]:
                    if hard_pump >= 100 or b.done("hard"):
                        break
                    gross_m3 = (net_mm * 10 * ha) / (eff / 100.0)
                    hrs = round(gross_m3 / flow_m3_hr, 1)
                    q = (f"A {ha}-ha field needs {net_mm} mm net irrigation via a system with {eff}% efficiency. "
                         f"If the borehole pump delivers {flow_m3_hr} $\\text{{m}}^3$/hour, how many hours must the pump run (rounded to 1 decimal place)?")
                    w = [f"{v:.1f} hours" for v in [
                        round((net_mm * 10 * ha) / flow_m3_hr, 1),
                        round(((net_mm * 10 * ha) * (eff / 100.0)) / flow_m3_hr, 1),
                        round(hrs * 1.5, 1), round(hrs * 0.5, 1),
                        round(hrs + 8.0, 1), round(max(1.0, hrs - 7.0), 1),
                    ] if abs(v - hrs) > 0.3]
                    if b.add_q("hard", "Pump Capacity & Scheduling", q, f"{hrs:.1f} hours", w,
                               f"Gross water = ({net_mm}×10×{ha}) ÷ {eff/100:.2f} = {gross_m3:,.1f} m³. Runtime = {gross_m3:,.1f} ÷ {flow_m3_hr} = {hrs:.1f} hours."):
                        hard_pump += 1

    # 3b. Water & cost savings switching from flood (55% eff) to drip (90% eff) (remaining hard)
    for ha in [10, 15, 20, 25, 30, 40, 50, 60]:
        if b.done("hard"):
            break
        for net_mm in [250, 300, 400, 500, 600, 750, 900]:
            if b.done("hard"):
                break
            for water_r_m3 in [1.50, 2.00, 2.50, 3.00, 3.50]:
                if b.done("hard"):
                    break
                net_m3 = net_mm * 10 * ha
                gross_flood = net_m3 / 0.55
                gross_drip = net_m3 / 0.90
                saved_m3 = round(gross_flood - gross_drip)
                saved_r = round(saved_m3 * water_r_m3, 2)
                q = (f"A {ha}-ha vineyard needs {net_mm} mm net seasonal irrigation. Switching from flood irrigation (55% efficiency) to drip irrigation (90% efficiency) "
                     f"saves water priced at R{water_r_m3:.2f}/m³. Calculate the annual Rand cost saved on water.")
                cands = [
                    round(net_m3 * 0.35 * water_r_m3, 2), round(gross_drip * water_r_m3, 2),
                    round(saved_r * 1.4, 2), round(saved_r * 0.6, 2),
                    round(saved_r + 12000, 2), round(max(500, saved_r - 10000), 2),
                    round(saved_r * 2, 2), round(saved_r * 0.5, 2),
                ]
                w = [f"R{v:,.2f}" for v in cands if abs(v - saved_r) > 50]
                b.add_q("hard", "Water Use Efficiency Economics", q, f"R{saved_r:,.2f}", w,
                        f"Net = {net_m3:,} m³. Flood gross = {gross_flood:,.0f} m³; Drip gross = {gross_drip:,.0f} m³. Saved = {saved_m3:,} m³ × R{water_r_m3:.2f} = R{saved_r:,.2f}.")

    b.save()


if __name__ == "__main__":
    generate_agrisci11_resource_utilisation()
