import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from agrisci11_common import AgriSci11BankBuilder


def generate_agrisci11_soil_science():
    random.seed(11402)
    b = AgriSci11BankBuilder(
        "paper1_soil_science.json",
        "AGRI11_P1_SOIL",
        "Soil Science",
        "paper1",
    )

    # 1. EASY (300): Soil Horizons (with soil_profile diagram), Texture Fractions, Soil Organisms & Cycles
    horizons = [
        ("O", "surface organic layer composed of decomposing leaf litter and plant residue"),
        ("A", "dark humus-rich topsoil horizon with maximum root growth and biological activity"),
        ("B", "subsoil horizon where leached clay, iron oxides and aluminium accumulate (illuviation)"),
        ("C", "partially weathered parent material lacking organic humus accumulation"),
        ("R", "unweathered solid parent bedrock beneath the soil profile"),
    ]
    all_hz = ["O horizon", "A horizon", "B horizon", "C horizon", "R horizon", "E eluvial horizon", "G gley horizon"]
    for code, desc in horizons:
        for stem in [
            f"In the vertical soil profile diagram, which master horizon is the {desc}?",
            f"Identify the soil horizon characterised as the {desc}:",
            f"During a soil pit inspection, an agronomist highlights the {desc}. Which horizon is this?",
        ]:
            b.add_q("easy", "Soil Profiles and Horizons", stem, f"{code} horizon", [h for h in all_hz if h != f"{code} horizon"],
                    f"The {code} horizon is the {desc}.",
                    diagram={"type": "soil_profile", "highlight": code, "title": "Soil Profile Identification"})

    # Soil particle diameter classes & properties
    soil_facts = [
        ("Clay (< 0.002 mm)", "Which mineral soil fraction has the smallest particle size (< 0.002 mm) and highest water-holding capacity?",
         ["Sand (0.05–2.0 mm)", "Silt (0.002–0.05 mm)", "Gravel (> 2.0 mm)", "Coarse quartz", "Pebble fraction", "Humus polymer"],
         "Clay particles (< 0.002 mm) are colloidal, giving huge surface area and high water/nutrient retention."),
        ("Sand (0.05–2.0 mm)", "Which mineral soil fraction has the largest particle diameter (0.05–2.0 mm), promoting rapid drainage and aeration?",
         ["Clay (< 0.002 mm)", "Silt (0.002–0.05 mm)", "Organic colloid", "Sesquioxide", "Montmorillonite", "Kaolinite"],
         "Sand has large macropores between coarse grains, enabling rapid drainage and good aeration."),
        ("Loam", "Which balanced soil texture class combines moderate amounts of sand, silt and clay, ideal for most field crops?",
         ["Pure heavy clay", "Coarse dune sand", "Silty clay", "Gravelly regolith", "Sodic hardpan", "Peat bog"],
         "Loam balances drainage/aeration from sand with nutrient/water retention from clay and silt."),
        ("Rhizobium bacteria", "Which symbiotic soil microorganisms inhabit root nodules of legumes to fix atmospheric nitrogen ($\\text{N}_2$) into ammonium?",
         ["Denitrifying bacteria", "Nematodes", "Mycorrhizal fungi", "Earthworms", "Saprophytic actinomycetes", "Termites"],
         "Rhizobium forms mutualistic nodules on legume roots and converts atmospheric $\\text{N}_2$ into plant-available nitrogen."),
        ("Nitrification", "What is the two-step aerobic bacterial conversion of ammonium ($\\text{NH}_4^+$) to nitrite ($\\text{NO}_2^-$) and then nitrate ($\\text{NO}_3^-$)?",
         ["Denitrification", "Ammonification", "Nitrogen fixation", "Leaching", "Volatilisation", "Mineralisation"],
         "Nitrosomonas oxidises $\\text{NH}_4^+ \\to \\text{NO}_2^-$ and Nitrobacter oxidises $\\text{NO}_2^- \\to \\text{NO}_3^-$."),
        ("Denitrification", "Under waterlogged anaerobic soil conditions, which process converts soil nitrates ($\\text{NO}_3^-$) into nitrogen gas ($\\text{N}_2$) lost to the atmosphere?",
         ["Nitrification", "Nitrogen fixation", "Ammonification", "Humification", "Immobilisation", "Chelation"],
         "Anaerobic bacteria reduce nitrates back to gaseous $\\text{N}_2$ / $\\text{N}_2\\text{O}$ when oxygen is depleted."),
        ("Cation Exchange Capacity (CEC)", "What term describes the total capacity of negatively charged clay and humus colloids to adsorb and exchange positively charged nutrient ions?",
         ["Soil bulk density", "Permanent wilting point", "Hydraulic conductivity", "Base saturation percentage", "Osmotic potential", "Capillary rise"],
         "CEC measures how many exchangeable cations ($\text{Ca}^{2+}, \text{Mg}^{2+}, \text{K}^+, \text{NH}_4^+$) a soil can hold."),
    ]
    for ans, q, wr, expl in soil_facts:
        b.add_q("easy", "Soil Colloids & Microbiology", q, ans, wr, expl)

    # Simple missing percentage in Sand + Silt + Clay = 100% (using soil_texture_triangle!)
    for sand in range(10, 82, 3):
        if b.done("easy"):
            break
        for clay in range(8, 62, 3):
            if b.done("easy"):
                break
            silt = 100 - sand - clay
            if silt < 4:
                continue
            q = f"A mechanical soil sieve analysis determines that a topsoil sample contains {sand}% sand and {clay}% clay. Calculate the percentage of silt."
            cands = [100 - sand, 100 - clay, abs(sand - clay), silt + 5, max(1, silt - 5), silt + 10, max(1, silt - 10), silt + 15]
            w = [f"{v}%" for v in cands if v != silt]
            b.add_q("easy", "Soil Texture Fractions", q, f"{silt}%", w,
                    f"Sand + Silt + Clay = 100%. Silt = 100% − ({sand}% + {clay}%) = {silt}%.",
                    diagram={"type": "soil_texture_triangle", "sand": sand, "silt": silt, "clay": clay, "title": "Soil Texture Analysis"})

    # 2. MEDIUM (500): Bulk Density (ρb = m/V), Soil Porosity (1 - ρb/ρp)*100, Plant Available Water (FC - PWP), Colloid Comparison
    # 2a. Bulk density calculations (160)
    med_bd = 0
    for vol_cm3 in [100, 150, 200, 250, 400, 500]:
        for rho_true in [1.10, 1.15, 1.20, 1.25, 1.30, 1.35, 1.40, 1.45, 1.50, 1.55, 1.60, 1.65]:
            if med_bd >= 160 or b.done("medium"):
                break
            mass_g = round(vol_cm3 * rho_true, 1)
            q = f"An undisturbed oven-dry soil core has a volume of {vol_cm3} $\\text{{cm}}^3$ and a dry mass of {mass_g:.1f} g. Calculate the soil bulk density ($\\rho_b$) in $\\text{{g}}\\cdot\\text{{cm}}^{{-3}}$."
            corr = f"{rho_true:.2f} g·cm⁻³"
            w = [f"{v:.2f} g·cm⁻³" for v in [
                round(vol_cm3 / mass_g, 2), round(rho_true * 2, 2), round(rho_true * 0.5, 2),
                round(rho_true + 0.25, 2), round(max(0.2, rho_true - 0.25), 2), round(rho_true + 0.45, 2),
            ] if abs(v - rho_true) > 0.02]
            if b.add_q("medium", "Soil Bulk Density", q, corr, w,
                       f"$\\rho_b = \\frac{{m_{{\\text{{dry}}}}}}{{V_{{\\text{{total}}}}}} = \\frac{{{mass_g:.1f}}}{{{vol_cm3}}} = {rho_true:.2f}\\text{{ g}}\\cdot\\text{{cm}}^{{-3}}$."):
                med_bd += 1

    # 2b. Soil porosity % = (1 - bulk_density / particle_density) * 100 (160)
    med_por = 0
    for bd in [1.06, 1.12, 1.18, 1.25, 1.32, 1.38, 1.45, 1.52, 1.60, 1.68, 1.75]:
        for pd in [2.60, 2.65, 2.70]:
            for ctx in ["clay loam", "sandy loam", "silty clay", "compacted headland", "tilled seedbed"]:
                if med_por >= 160 or b.done("medium"):
                    break
                por = round((1.0 - bd / pd) * 100.0, 1)
                q = f"A {ctx} soil has a bulk density of {bd:.2f} $\\text{{g}}\\cdot\\text{{cm}}^{{-3}}$ and a particle density of {pd:.2f} $\\text{{g}}\\cdot\\text{{cm}}^{{-3}}$. Calculate the total percentage pore space (porosity)."
                w = [f"{v:.1f}%" for v in [
                    round((bd / pd) * 100, 1), round(por + 8.0, 1), round(max(5.0, por - 8.0), 1),
                    round(por + 14.0, 1), round(max(5.0, por - 14.0), 1), round((pd - bd) * 100 / bd, 1),
                ] if abs(v - por) > 0.3]
                if b.add_q("medium", "Soil Porosity & Aeration", q, f"{por:.1f}%", w,
                           f"Porosity = $(1 - \\frac{{{bd:.2f}}}{{{pd:.2f}}}) \\times 100 = {por:.1f}\\%$."):
                    med_por += 1

    # 2c. Plant-available water (PAW = FC - PWP) (remaining medium)
    for fc in range(24, 48, 2):
        for pwp in range(8, 22, 2):
            for depth_m in [0.5, 0.8, 1.0, 1.2]:
                if b.done("medium"):
                    break
                if fc <= pwp + 4:
                    continue
                paw_pct = fc - pwp
                # In mm per depth: (FC - PWP)% * depth_mm / 100 -> assume volumetric water %
                paw_mm = round((paw_pct / 100.0) * (depth_m * 1000.0), 1)
                q = (f"A soil profile {depth_m:.1f} m deep has a volumetric Field Capacity of {fc}% and a Permanent Wilting Point of {pwp}%. "
                     f"Calculate the total plant-available water (in mm) stored in this root zone.")
                w = [f"{v:.1f} mm" for v in [
                    round((fc / 100.0) * depth_m * 1000, 1), round((pwp / 100.0) * depth_m * 1000, 1),
                    round(paw_mm * 2, 1), round(paw_mm * 0.5, 1), round(paw_mm + 35, 1), round(max(5, paw_mm - 35), 1),
                ] if abs(v - paw_mm) > 0.5]
                b.add_q("medium", "Soil Moisture Constants", q, f"{paw_mm:.1f} mm", w,
                        f"PAW % = {fc}% − {pwp}% = {paw_pct}%. In {depth_m*1000:.0f} mm soil: {paw_pct}% × {depth_m*1000:.0f} mm = {paw_mm:.1f} mm.")

    # 3. HARD (200): Base Saturation % & CEC Analysis, Exchangeable Sodium Percentage (ESP) Sodic/Saline Classification
    # 3a. Base saturation percentage = (sum of basic cations / CEC) * 100 (100)
    hard_bs = 0
    for ca in [4.0, 6.0, 8.0, 10.0, 12.0]:
        for mg in [1.5, 2.5, 3.5]:
            for k in [0.4, 0.8, 1.2]:
                for na in [0.2, 0.5]:
                    for h_al in [2.0, 4.0, 6.0, 8.0]:
                        if hard_bs >= 100 or b.done("hard"):
                            break
                        bases = ca + mg + k + na
                        cec = bases + h_al
                        bs_pct = round((bases / cec) * 100.0, 1)
                        q = (f"A soil analysis gives exchangeable cations (cmol(+)/kg): $\\text{{Ca}}^{{2+}}={ca}$, $\\text{{Mg}}^{{2+}}={mg}$, "
                             f"$\\text{{K}}^+={k}$, $\\text{{Na}}^+={na}$, and acidic cations ($\\text{{H}}^+ + \\text{{Al}}^{{3+}}$) $= {h_al}$. "
                             f"Calculate the percentage base saturation (to 1 d.p.).")
                        w = [f"{v:.1f}%" for v in [
                            round(100 - bs_pct, 1), round((ca / cec) * 100, 1), round((bases / h_al) * 10, 1),
                            min(99.9, bs_pct + 9.5), max(1.0, bs_pct - 9.5), round(bs_pct * 0.5, 1),
                        ] if abs(v - bs_pct) > 0.3]
                        if b.add_q("hard", "CEC and Base Saturation", q, f"{bs_pct:.1f}%", w,
                                   f"Basic cations = {bases:.1f}; Total CEC = {bases:.1f} + {h_al:.1f} = {cec:.1f}. Base Saturation = ({bases:.1f}/{cec:.1f})×100 = {bs_pct:.1f}%."):
                            hard_bs += 1

    # 3b. ESP = (Exch Na+ / CEC) * 100 and saline vs sodic diagnosis (remaining hard)
    for cec in [10, 15, 20, 25, 30, 40]:
        for na in [0.6, 1.0, 1.8, 2.4, 3.2, 4.5, 6.0, 7.5]:
            for ec in [1.5, 2.5, 5.5, 6.8]:
                if b.done("hard"):
                    break
                esp = round((na / cec) * 100.0, 1)
                if esp >= 15.0 and ec < 4.0:
                    cls = f"Sodic soil (ESP = {esp:.1f}% ≥ 15%, EC < 4 dS/m — treat with gypsum)"
                elif esp < 15.0 and ec >= 4.0:
                    cls = f"Saline soil (ESP = {esp:.1f}% < 15%, EC ≥ 4 dS/m — leach with clean water)"
                elif esp >= 15.0 and ec >= 4.0:
                    cls = f"Saline-sodic soil (ESP = {esp:.1f}% ≥ 15% and EC ≥ 4 dS/m)"
                else:
                    cls = f"Normal non-saline, non-sodic soil (ESP = {esp:.1f}% < 15%, EC < 4 dS/m)"
                q = (f"An arid-region soil sample has CEC = {cec} cmol(+)/kg, exchangeable $\\text{{Na}}^+ = {na}$ cmol(+)/kg, "
                     f"and electrical conductivity $EC_e = {ec}$ dS/m. Calculate the ESP and classify the salt-affected soil.")
                w = [
                    f"Sodic soil (ESP = {esp:.1f}% ≥ 15%, EC < 4 dS/m — treat with gypsum)",
                    f"Saline soil (ESP = {esp:.1f}% < 15%, EC ≥ 4 dS/m — leach with clean water)",
                    f"Saline-sodic soil (ESP = {esp:.1f}% ≥ 15% and EC ≥ 4 dS/m)",
                    f"Normal non-saline, non-sodic soil (ESP = {esp:.1f}% < 15%, EC < 4 dS/m)",
                    f"Acidic humic soil (ESP = {esp * 2:.1f}%)",
                    f"Sodic soil (ESP = {round(esp * 0.5, 1):.1f}%)",
                    f"Calcareous alkaline peat (ESP = {round(esp + 12.0, 1):.1f}%)",
                ]
                w = [x for x in w if x != cls]
                b.add_q("hard", "Soil Salinity and Sodicity", q, cls, w,
                        f"ESP = ({na}/{cec}) × 100 = {esp:.1f}%. Thresholds: ESP ≥ 15% indicates sodicity; EC ≥ 4 dS/m indicates salinity.")

    b.save()


if __name__ == "__main__":
    generate_agrisci11_soil_science()
