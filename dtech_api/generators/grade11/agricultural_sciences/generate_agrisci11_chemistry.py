import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from agrisci11_common import AgriSci11BankBuilder


def generate_agrisci11_chemistry():
    random.seed(11401)
    b = AgriSci11BankBuilder(
        "paper1_agri_chemistry.json",
        "AGRI11_P1_CHEM",
        "Basic Agricultural Chemistry",
        "paper1",
    )

    # 1. EASY (300): Atomic Structure, Chemical Bonding, Carbohydrates/Proteins/Lipids, Soil pH & Liming
    elements = [
        ("Carbon (C)", 6, 12, "forms the backbone of all organic biomolecules"),
        ("Nitrogen (N)", 7, 14, "is essential for amino acids, proteins and chlorophyll"),
        ("Oxygen (O)", 8, 16, "is required for cellular respiration and water formation"),
        ("Phosphorus (P)", 15, 31, "is a key component of ATP and nucleic acids"),
        ("Potassium (K)", 19, 39, "regulates stomatal opening and water balance"),
        ("Calcium (Ca)", 20, 40, "strengthens plant cell walls and neutralises soil acidity"),
        ("Magnesium (Mg)", 12, 24, "forms the central atom of the chlorophyll molecule"),
        ("Sulphur (S)", 16, 32, "is needed for sulphur-containing amino acids"),
        ("Sodium (Na)", 11, 23, "causes soil dispersion when exchangeable levels are excessive"),
        ("Chlorine (Cl)", 17, 35, "acts as a micronutrient cofactor in photosynthesis"),
    ]
    for el, z, a, role in elements:
        neutrons = a - z
        for stem, ans, wr, expl in [
            (f"How many protons are present in the nucleus of an atom of {el} (atomic number {z}, mass number {a})?", str(z),
             [str(x) for x in [neutrons, a, a + z, z + 2, max(1, z - 2), z + 4] if x != z], f"Atomic number Z = {z} equals the number of protons."),
            (f"Calculate the number of neutrons in the nucleus of {el} (Z = {z}, A = {a}).", str(neutrons),
             [str(x) for x in [z, a, a + z, neutrons + 2, max(1, neutrons - 2), neutrons + 4] if x != neutrons], f"Neutrons = A − Z = {a} − {z} = {neutrons}."),
            (f"Which agricultural element (Z = {z}) {role}?", el,
             [e[0] for e in elements if e[0] != el][:7], f"{el} {role}."),
        ]:
            b.add_q("easy", "Atomic Structure & Elements", stem, ans, wr, expl)

    # Biomolecules & Chemical Bonding definitions
    bio_terms = [
        ("Monosaccharide", "Simplest carbohydrate unit (e.g. glucose, fructose) that cannot be hydrolysed further", "Carbohydrates"),
        ("Disaccharide", "Carbohydrate formed by condensation of two monosaccharides (e.g. sucrose, maltose, lactose)", "Carbohydrates"),
        ("Polysaccharide", "Complex carbohydrate polymer of many glucose monomers (e.g. starch, cellulose, glycogen)", "Carbohydrates"),
        ("Cellulose", "Structural polysaccharide forming plant cell walls, digested by ruminant microbes", "Carbohydrates"),
        ("Peptide bond", "Covalent bond linking the carboxyl group of one amino acid to the amino group of the next", "Proteins & Amino Acids"),
        ("Essential amino acid", "Amino acid that non-ruminant livestock cannot synthesise and must obtain from feed", "Proteins & Amino Acids"),
        ("Triglyceride", "Lipid ester composed of one glycerol molecule bonded to three fatty acid chains", "Lipids & Fats"),
        ("Saturated fatty acid", "Fatty acid containing only single C–C bonds, typically solid at room temperature (fats)", "Lipids & Fats"),
        ("Unsaturated fatty acid", "Fatty acid containing one or more C=C double bonds, typically liquid plant oils", "Lipids & Fats"),
        ("Ionic bond", "Electrostatic attraction formed by electron transfer between a metal and a non-metal", "Chemical Bonding"),
        ("Covalent bond", "Chemical bond formed by the sharing of electron pairs between non-metal atoms", "Chemical Bonding"),
        ("Hydrogen bond", "Weak dipole attraction between H (bonded to N, O or F) and an electronegative atom", "Chemical Bonding"),
        ("Alkane", "Saturated hydrocarbon containing only C–C single bonds with general formula CnH2n+2", "Organic Compounds"),
        ("Alcohol", "Organic compound containing a hydroxyl (–OH) functional group", "Organic Compounds"),
        ("Carboxylic acid", "Organic acid containing the –COOH functional group (e.g. ethanoic/acetic acid)", "Organic Compounds"),
    ]
    all_bio = [x[0] for x in bio_terms]
    for term, desc, sub in bio_terms:
        for tmpl in [
            f"In Grade 11 Agricultural Chemistry, which term is defined as: {desc}?",
            f"Identify the biochemical or chemical concept described as: {desc}.",
        ]:
            b.add_q("easy", sub, tmpl, term, [t for t in all_bio if t != term][:7], f"{term}: {desc}.")

    # pH scale classification (acidic / neutral / alkaline & soil amendment choice)
    for ph_x10 in range(35, 96, 2):
        if b.done("easy"):
            break
        ph = ph_x10 / 10.0
        if ph < 6.5:
            cls = "Acidic soil (apply agricultural lime such as CaCO₃)"
        elif ph <= 7.5:
            cls = "Neutral soil (optimal for most field crops)"
        else:
            cls = "Alkaline soil (apply gypsum or elemental sulphur if sodic)"
        all_cls = [
            "Acidic soil (apply agricultural lime such as CaCO₃)",
            "Neutral soil (optimal for most field crops)",
            "Alkaline soil (apply gypsum or elemental sulphur if sodic)",
            "Saline-neutral soil requiring heavy CaCO₃",
            "Pure organic peat with pH > 12",
            "Strongly basic soil corrected by calcitic lime",
            "Strongly acidic soil corrected by adding NaOH",
        ]
        for crop in ["maize", "wheat", "lucerne", "soybean", "sugarcane", "pasture grass", "citrus", "potatoes", "apples", "peaches", "tobacco", "cotton"]:
            if b.done("easy"):
                break
            q = f"A soil test from a {crop} field measures a soil pH of {ph:.1f}. How is this soil classified and managed?"
            b.add_q("easy", "Acids, Bases and Soil pH", q, cls, [c for c in all_cls if c != cls],
                    f"A pH of {ph:.1f} is classified as: {cls}.")

    # 2. MEDIUM (500): Protein Crude Content (%N * 6.25), Hydrocarbon Formulas, Soil pH Logarithmic Ratios, Liming Amendments
    # 2a. Crude protein calculation (%CP = %N * 6.25) (150)
    med_cp = 0
    for pct_n_x10 in range(12, 68, 2):
        for feed in ["lucerne hay", "soybean meal", "maize silage", "kikuyu pasture", "sunflower oilcake", "fishmeal", "urea-treated straw"]:
            if med_cp >= 150 or b.done("medium"):
                break
            pct_n = pct_n_x10 / 10.0
            cp = round(pct_n * 6.25, 2)
            q = (f"A feed laboratory measures the nitrogen content of {feed} as {pct_n:.1f}%. "
                 f"Using the standard agricultural conversion factor of 6.25, calculate the percentage crude protein.")
            w = [f"{v:.2f}%" for v in [
                round(pct_n / 6.25, 2), round(pct_n * 5.25, 2), round(pct_n * 10, 2),
                round(cp + 4.5, 2), round(max(1.0, cp - 4.5), 2), round(cp * 1.5, 2),
            ] if abs(v - cp) > 0.1]
            if b.add_q("medium", "Proteins & Feed Chemistry", q, f"{cp:.2f}%", w,
                       f"Crude Protein % = %Nitrogen × 6.25 = {pct_n:.1f} × 6.25 = {cp:.2f}%."):
                med_cp += 1

    # 2b. Logarithmic pH H+ concentration factor (10^(ΔpH)) (140)
    med_ph = 0
    for ph_lo in [4.0, 4.5, 5.0, 5.5, 6.0]:
        for diff_ph in [1, 2, 3, 4]:
            for crop, setting in [("maize", "field"), ("wheat", "field"), ("apples", "orchard"), ("tea", "plantation"), ("blueberries", "berry block"), ("lucerne", "pasture"), ("sorghum", "field"), ("tomatoes", "plot")]:
                if med_ph >= 140 or b.done("medium"):
                    break
                ph_hi = ph_lo + diff_ph
                factor = 10 ** diff_ph
                q = f"Soil A in a {crop} {setting} has pH {ph_lo:.1f}, while Soil B has pH {ph_hi:.1f}. How many times higher is the hydrogen ion ($\\text{{H}}^+$) concentration in Soil A compared to Soil B?"
                w = [f"{v:,} times" for v in [diff_ph, diff_ph * 10, 2 ** diff_ph, factor * 10, max(2, factor // 10), factor + 50] if v != factor]
                if b.add_q("medium", "Acids, Bases and Soil pH", q, f"{factor:,} times", w,
                           f"Each 1-unit drop on the pH scale increases $[\\text{{H}}^+]$ by a factor of 10: $10^{{{diff_ph}}} = {factor:,}$ times."):
                    med_ph += 1

    # 2c. Hydrocarbon Alkane / Alkene molecular formula & molar mass (110)
    med_hc = 0
    for n_c in range(1, 13):
        for series, h_cnt, desc in [("alkane", 2 * n_c + 2, "saturated"), ("alkene", 2 * n_c, "unsaturated")]:
            if series == "alkene" and n_c == 1:
                continue
            mm = 12 * n_c + h_cnt
            for ask in ["formula", "molar_mass"]:
                if med_hc >= 110 or b.done("medium"):
                    break
                if ask == "formula":
                    _sub = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
                    def _hc_sub(cc: int, hh: int) -> str:
                        cp = "C" if cc == 1 else f"C{str(cc).translate(_sub)}"
                        hp = "H" if hh == 1 else f"H{str(hh).translate(_sub)}"
                        return f"{cp}{hp}"
                    corr = _hc_sub(n_c, h_cnt)
                    w = [_hc_sub(n_c, h_cnt + o) for o in [-4, -2, -1, 1, 2, 4, 6] if h_cnt + o > 0]
                    q = f"What is the molecular formula of a straight-chain {series} ({desc} hydrocarbon) containing {n_c} carbon atom(s)?"
                    expl = f"For an {series}, H atoms = {'2n + 2' if series == 'alkane' else '2n'} = {h_cnt}, giving {corr}."
                else:
                    corr = f"{mm} g·mol⁻¹"
                    w = [f"{mm + o} g·mol⁻¹" for o in [-12, -4, -2, 2, 4, 12, 16] if mm + o > 0]
                    q = f"Calculate the molar mass of the {series} $\\text{{C}}_{{{n_c}}}\\text{{H}}_{{{h_cnt}}}$ ($M(\\text{{C}})=12$, $M(\\text{{H}})=1\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$)."
                    expl = f"$M = ({n_c} \\times 12) + ({h_cnt} \\times 1) = {mm}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$."
                if b.add_q("medium", "Organic Compounds", q, corr, w, expl):
                    med_hc += 1

    # 2d. Liming neutralising value & Mg/Ca supply comparison (remaining medium)
    for ca_pct, mg_pct, lime_type in [(36, 1, "Calcitic lime (CaCO₃)"), (22, 12, "Dolomitic lime (CaMg(CO₃)₂)"), (38, 0, "Pure agricultural limestone")]:
        if b.done("medium"):
            break
        for tons in range(2, 85):
            if b.done("medium"):
                break
            kg_ca = tons * 1000 * (ca_pct / 100)
            q = f"A farmer applies {tons} tonnes of {lime_type} containing {ca_pct}% elemental calcium. How many kilograms of elemental Ca are applied?"
            cands = [kg_ca * 10, kg_ca / 10, kg_ca * 2, kg_ca * 0.5, tons * ca_pct, kg_ca + 250, max(10, kg_ca - 250), kg_ca + 500]
            w = [f"{v:,.0f} kg" for v in cands if abs(v - kg_ca) > 1]
            b.add_q("medium", "Soil Acidity Reclamation", q, f"{kg_ca:,.0f} kg", w,
                    f"{tons} t = {tons*1000:,} kg. Elemental Ca = {ca_pct}% × {tons*1000:,} kg = {kg_ca:,.0f} kg.")

    # 3. HARD (200): Liming Requirement Calculations (ton/ha * area * purity) & Carbohydrate Energy Yield
    # 3a. Agricultural lime application with CCE / purity factor (100)
    hard_lime = 0
    for target_ca_ha in [1.5, 2.0, 2.5, 3.0, 3.5, 4.0]:
        for area_ha in [10, 15, 20, 25, 30, 40]:
            for purity in [75, 80, 85, 90]:
                if hard_lime >= 100 or b.done("hard"):
                    break
                pure_tons = target_ca_ha * area_ha
                actual_tons = round(pure_tons / (purity / 100.0), 2)
                q = (f"A soil recommendation requires {target_ca_ha:.1f} t/ha of pure $\\text{{CaCO}}_3$ across a {area_ha}-hectare maize block. "
                     f"If the available agricultural lime has a purity (neutralising value) of {purity}%, calculate the total tonnes of commercial lime needed (rounded to 2 decimal places).")
                w = [f"{v:.2f} t" for v in [
                    pure_tons, round(pure_tons * (purity / 100.0), 2), round(actual_tons * 1.2, 2),
                    round(actual_tons * 0.8, 2), round(actual_tons + 8.5, 2), round(max(1.0, actual_tons - 7.5), 2),
                ] if abs(v - actual_tons) > 0.2]
                if b.add_q("hard", "Liming Calculations", q, f"{actual_tons:.2f} t", w,
                           f"Pure lime needed = {target_ca_ha:.1f} × {area_ha} = {pure_tons:.1f} t. Adjusting for {purity}% purity: {pure_tons:.1f} ÷ {purity/100:.2f} = {actual_tons:.2f} t."):
                    hard_lime += 1

    # 3b. Feed ration metabolisable energy calculation (Carbs 17 kJ/g, Protein 17 kJ/g, Fat 38 kJ/g) (remaining hard)
    for carb_g in [40, 50, 55, 60, 65]:
        for prot_g in [12, 16, 20, 24]:
            for fat_g in [4, 6, 8, 10, 12]:
                if b.done("hard"):
                    break
                e_kj = carb_g * 17 + prot_g * 17 + fat_g * 38
                q = (f"A 100 g sample of dairy concentrate contains {carb_g} g carbohydrates, {prot_g} g crude protein, and {fat_g} g crude fat. "
                     f"Using 17 kJ/g for carbohydrates and protein and 38 kJ/g for fats, calculate the total energy value per 100 g.")
                w = [f"{v:,} kJ" for v in [
                    (carb_g + prot_g + fat_g) * 17, (carb_g + prot_g) * 38 + fat_g * 17,
                    e_kj + 150, max(100, e_kj - 150), e_kj + 300, max(100, e_kj - 250), e_kj * 2,
                ] if v != e_kj]
                b.add_q("hard", "Biomolecule Energy Analysis", q, f"{e_kj:,} kJ", w,
                        f"Energy = ({carb_g}×17) + ({prot_g}×17) + ({fat_g}×38) = {carb_g*17} + {prot_g*17} + {fat_g*38} = {e_kj:,} kJ.")

    b.save()


if __name__ == "__main__":
    generate_agrisci11_chemistry()
