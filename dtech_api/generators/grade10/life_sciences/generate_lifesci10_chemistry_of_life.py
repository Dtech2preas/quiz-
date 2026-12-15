"""Grade 10 Life Sciences — Chemistry of Life (Paper 1, Term 1)."""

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
    filename="paper1_lifesci10_chemistry_of_life.json",
    prefix="lifesci10_chem",
    topic_name="Chemistry of Life",
    paper="Paper 1",
    term=1,
    default_seed=301,
)

# ---------------------------------------------------------------------------
# EASY (Knowing Science / Understanding Science)
# ---------------------------------------------------------------------------


def _cap_first(s: str) -> str:
    return s[:1].upper() + s[1:] if s else s


@bank.archetype("easy", "Organic Compounds", KNOW)
def easy_organic_monomers(rng):
    cases = [
        ("proteins", "amino acids", ["monosaccharides (glucose)", "fatty acids and glycerol", "nucleotides", "mineral salts", "water molecules", "vitamins"]),
        ("starch and glycogen (polysaccharides)", "monosaccharides (glucose)", ["amino acids", "fatty acids and glycerol", "nucleotides", "mineral ions", "enzymes", "cellulose"]),
        ("lipids (fats and oils)", "one glycerol and three fatty acid molecules", ["amino acids", "monosaccharides (glucose)", "nucleotides", "polypeptide chains", "disaccharides", "mineral salts"]),
        ("nucleic acids (DNA and RNA)", "nucleotides", ["amino acids", "monosaccharides (glucose)", "fatty acids and glycerol", "disaccharides", "triglycerides", "enzymes"]),
    ]
    poly, mono, wrongs = rng.choice(cases)
    ctx = rng.choice(["What are the basic building blocks (monomers) of", "Name the monomers that join together to form", "In living organisms, what subunits make up"])
    return {
        "q": f"{ctx} {poly}?",
        "a": _cap_first(mono),
        "wrongs": [_cap_first(w) for w in wrongs],
        "memo": memo(
            f"Given: Macromolecule = {poly}.",
            "CAPS Organic Chemistry of Life: Polymers are built from specific monomers.",
            f"Match: {_cap_first(poly)} are built from {mono}.",
            f"Answer: {mono}.",
        ),
    }


@bank.archetype("easy", "Food Tests", KNOW)
def easy_food_tests(rng):
    tests = [
        ("starch", "iodine solution", "changes from yellow-brown to blue-black", ["turns brick-red when heated", "turns violet/purple", "forms a translucent grease spot", "turns milky white emulsion", "stays clear blue", "releases oxygen gas"]),
        ("reducing sugars (such as glucose)", "heated Benedict's solution", "changes from blue to brick-red/orange", ["turns blue-black", "turns violet/purple", "forms a milky white emulsion", "stays yellow-brown", "turns bright green only in cold water", "forms a silver mirror"]),
        ("proteins", "Biuret reagent (sodium hydroxide and copper(II) sulphate)", "changes from blue to violet/purple", ["turns blue-black", "turns brick-red when heated", "forms a translucent spot on filter paper", "turns milky white", "remains yellow-brown", "effervesces vigorously"]),
        ("lipids (fats/oils)", "ethanol followed by water (emulsion test)", "forms a cloudy/milky white emulsion", ["turns blue-black", "turns violet/purple", "turns brick-red", "turns bright green", "forms a dark brown precipitate", "turns pink"]),
    ]
    nutrient, reagent, result, wrongs = rng.choice(tests)
    ctx = rng.choice(["When testing a food sample for", "In a Grade 10 practical investigation for", "A learner tests an extract for"])
    return {
        "q": f"{ctx} {nutrient} using {reagent}, what positive colour change or observation is expected?",
        "a": result.capitalize() + ".",
        "wrongs": [w.capitalize() + "." for w in wrongs],
        "memo": memo(
            f"Given: Food test for {nutrient} with {reagent}.",
            "Standard DBE food tests: Iodine → starch (blue-black); Benedict's + heat → reducing sugar (brick-red); Biuret → protein (violet); Ethanol → lipid (milky emulsion).",
            f"Observe: {result}.",
            f"Answer: {result.capitalize()}.",
        ),
    }


@bank.archetype("easy", "Inorganic Compounds and Minerals", KNOW)
def easy_mineral_deficiencies(rng):
    minerals = [
        ("iron ($\\text{Fe}$)", "component of haemoglobin in red blood cells", "anaemia", ["goitre", "rickets", "kwashiorkor", "scurvy", "osteoporosis", "chlorosis"]),
        ("calcium ($\\text{Ca}$)", "strength of bones and teeth", "rickets in children / osteoporosis in adults", ["anaemia", "goitre", "scurvy", "kwashiorkor", "chlorosis", "beriberi"]),
        ("iodine ($\\text{I}$)", "production of thyroxine hormone by the thyroid gland", "goitre", ["anaemia", "rickets", "scurvy", "kwashiorkor", "osteoporosis", "night blindness"]),
        ("magnesium ($\\text{Mg}$)", "central atom in chlorophyll molecules in plants", "chlorosis (yellowing of leaves)", ["anaemia", "goitre", "rickets", "scurvy", "wilting only at night", "root rot"]),
        ("nitrogen ($\\text{N}$)", "synthesis of amino acids, proteins, and chlorophyll", "stunted growth and yellowing of older leaves", ["anaemia", "goitre", "rickets", "scurvy", "excessive fruit growth", "thickening of bark"]),
    ]
    min_name, func, defic, wrongs = rng.choice(minerals)
    if rng.choice([True, False]):
        return {
            "q": f"Which deficiency disease or symptom is caused by a lack of {min_name}, which is required for {func}?",
            "a": defic.capitalize(),
            "wrongs": [w.capitalize() for w in wrongs],
            "memo": memo(
                f"Given: Mineral = {min_name}, function = {func}.",
                "Mineral nutrition: Each essential macro- or micro-element has a specific role and deficiency symptom.",
                f"Match: Lack of {min_name} causes {defic}.",
                f"Answer: {defic.capitalize()}.",
            ),
        }
    return {
        "q": f"A deficiency of which mineral nutrient causes {defic}?",
        "a": _cap_first(min_name),
        "wrongs": [_cap_first(m[0]) for m in minerals if m[0] != min_name] + ["Potassium ($\\text{K}$)", "Sodium ($\\text{Na}$)", "Zinc ($\\text{Zn}$)"],
        "memo": memo(
            f"Given: Deficiency symptom = {defic}.",
            f"Role: {min_name.capitalize()} is needed for {func}.",
            f"Match: {defic.capitalize()} results from insufficient {min_name}.",
            f"Answer: {min_name.capitalize()}.",
        ),
    }


@bank.archetype("easy", "Organic Compounds", UND, weight=3.5)
def easy_food_label_mass_calc(rng):
    # Energy values: carb = 17 kJ/g, protein = 17 kJ/g, fat = 38 kJ/g
    carb_g = rng.randint(5, 60)
    prot_g = rng.randint(2, 35)
    fat_g = rng.randint(1, 30)
    tot_kj = carb_g * 17 + prot_g * 17 + fat_g * 38
    food = rng.choice(["cereal bar", "milkshake", "energy biscuit", "yoghurt cup", "peanut snack", "protein shake"])
    return {
        "q": f"A {food} contains ${carb_g}\\text{{ g}}$ of carbohydrates ($17\\text{{ kJ}}\\cdot\\text{{g}}^{{-1}}$), ${prot_g}\\text{{ g}}$ of protein ($17\\text{{ kJ}}\\cdot\\text{{g}}^{{-1}}$), and ${fat_g}\\text{{ g}}$ of fat ($38\\text{{ kJ}}\\cdot\\text{{g}}^{{-1}}$). Calculate the total energy content in $\\text{{kJ}}$.",
        "a": fmt_qty(tot_kj, "kJ", dp=0),
        "wrongs": numeric_distractors(tot_kj, "kJ", rng, extras=[(carb_g + prot_g + fat_g) * 17, (carb_g + prot_g + fat_g) * 38, tot_kj - fat_g * 21, tot_kj * 2, tot_kj / 2.0], dp=0),
        "memo": memo(
            f"Given: Carb $= {carb_g}\\text{{ g}}$, Protein $= {prot_g}\\text{{ g}}$, Fat $= {fat_g}\\text{{ g}}$.",
            "Formula: $E = 17(\\text{carb}) + 17(\\text{protein}) + 38(\\text{fat})$.",
            f"Substitute: $E = 17({carb_g}) + 17({prot_g}) + 38({fat_g})$.",
            f"Answer: $E = {tot_kj}\\text{{ kJ}}$.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Understanding Science / Applying Scientific Knowledge)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Enzymes", APP, weight=3.5)
def med_enzyme_rate_calc(rng):
    sub_mass = rng.randint(20, 120)
    t_min = rng.choice([2, 4, 5, 6, 8, 10, 12, 15, 20])
    rate = sub_mass / t_min
    enz = rng.choice(["catalase", "amylase", "pepsin", "lipase"])
    temp = rng.randint(35, 40)
    return {
        "q": f"In an investigation at ${temp}^\\circ\\text{{C}}$, the enzyme {enz} breaks down ${sub_mass}\\text{{ mg}}$ of substrate completely in ${t_min}\\text{{ minutes}}$. Calculate the average rate of enzyme reaction in $\\text{{mg}}\\cdot\\text{{min}}^{{-1}}$.",
        "a": fmt_qty(rate, "mg\\cdot min^{-1}", dp=2),
        "wrongs": numeric_distractors(rate, "mg\\cdot min^{-1}", rng, extras=[sub_mass * t_min, t_min / sub_mass, rate * 2, rate / 2.0], dp=2),
        "memo": memo(
            f"Given: Substrate broken down $= {sub_mass}\\text{{ mg}}$, time $= {t_min}\\text{{ min}}$.",
            "Formula: $\\text{Rate} = \\frac{\\text{Mass of substrate}}{\\text{Time}}$.",
            f"Substitute: $\\text{{Rate}} = \\frac{{{sub_mass}}}{{{t_min}}}$.",
            f"Answer: ${fmt_num(rate, 2)}\\text{{ mg}}\\cdot\\text{{min}}^{{-1}}$.",
        ),
    }


@bank.archetype("medium", "Organic Compounds", APP, weight=3.0)
def med_nutrition_percentage_energy(rng):
    carb_g = rng.randint(10, 50)
    prot_g = rng.randint(5, 30)
    fat_g = rng.randint(4, 25)
    e_carb = carb_g * 17
    e_prot = prot_g * 17
    e_fat = fat_g * 38
    tot = e_carb + e_prot + e_fat
    target = rng.choice(["fat", "carbohydrate", "protein"])
    e_target = e_fat if target == "fat" else (e_carb if target == "carbohydrate" else e_prot)
    pct = (e_target / tot) * 100.0
    return {
        "q": f"A food portion contains ${carb_g}\\text{{ g}}$ carbohydrate ($17\\text{{ kJ}}\\cdot\\text{{g}}^{{-1}}$), ${prot_g}\\text{{ g}}$ protein ($17\\text{{ kJ}}\\cdot\\text{{g}}^{{-1}}$), and ${fat_g}\\text{{ g}}$ fat ($38\\text{{ kJ}}\\cdot\\text{{g}}^{{-1}}$). What percentage of the total energy comes from {target}?",
        "a": f"${fmt_num(pct, 1)}\\%$",
        "wrongs": [
            f"${fmt_num(100.0 - pct, 1)}\\%$",
            f"${fmt_num(pct / 2.0, 1)}\\%$",
            f"${fmt_num(min(98.0, pct * 1.4), 1)}\\%$",
            f"${fmt_num((fat_g if target == 'fat' else (carb_g if target == 'carbohydrate' else prot_g)) / (carb_g + prot_g + fat_g) * 100.0, 1)}\\%$",
            f"${fmt_num(max(1.0, pct - 12.0), 1)}\\%$",
            f"${fmt_num(min(99.0, pct + 14.0), 1)}\\%$",
        ],
        "memo": memo(
            f"Given: Total $E = 17({carb_g}) + 17({prot_g}) + 38({fat_g}) = {tot}\\text{{ kJ}}$; {target} energy $= {e_target}\\text{{ kJ}}$.",
            "Formula: $\\%E = \\frac{E_{\\text{component}}}{E_{\\text{total}}} \\times 100\\%$.",
            f"Substitute: $\\%E = \\frac{{{e_target}}}{{{tot}}} \\times 100\\%$.",
            f"Answer: ${fmt_num(pct, 1)}\\%$.",
        ),
    }


@bank.archetype("medium", "Enzymes", UND)
def med_enzyme_lock_and_key_denaturation(rng):
    cases = [
        (
            "An enzyme with an optimum temperature of $37^\\circ\\text{C}$ is heated to $80^\\circ\\text{C}$ and then cooled back to $37^\\circ\\text{C}$. What happens to its activity?",
            "Activity remains zero because high heat permanently denatured the enzyme's 3D active site.",
            [
                "Activity returns to maximum as soon as it cools back to $37^\\circ\\text{C}$.",
                "Activity doubles because the molecules absorbed extra kinetic energy.",
                "The enzyme becomes a carbohydrate and loses its nitrogen.",
                "The substrate denatures while the enzyme stays intact.",
                "Activity only slows down temporarily as it did at $5^\\circ\\text{C}$.",
                "The active site expands to accept any substrate.",
            ],
        ),
        (
            "An enzyme works best at $37^\\circ\\text{C}$ and is cooled to $2^\\circ\\text{C}$ for 30 minutes, then warmed back to $37^\\circ\\text{C}$. What happens to its activity?",
            "Activity is very low at $2^\\circ\\text{C}$ due to fewer collisions, but recovers fully at $37^\\circ\\text{C}$ because cold does not denature the enzyme.",
            [
                "The enzyme is permanently denatured by the cold.",
                "Activity is highest at $2^\\circ\\text{C}$ and drops at $37^\\circ\\text{C}$.",
                "The active site is destroyed below $10^\\circ\\text{C}$.",
                "Activity stays zero after warming back up.",
                "The enzyme turns into a lipid at $2^\\circ\\text{C}$.",
                "Cold temperatures break peptide bonds permanently.",
            ],
        ),
    ]
    q_txt, a_txt, wrongs = rng.choice(cases)
    return {
        "q": q_txt,
        "a": a_txt,
        "wrongs": wrongs,
        "memo": memo(
            "Concept: Effect of temperature on enzyme structure and reaction rate.",
            "Rule: Extreme heat breaks bonds holding the active site (irreversible denaturation); low temperature only reduces kinetic energy (reversible).",
            f"Apply: {a_txt}",
            f"Answer: {a_txt}",
        ),
    }


@bank.archetype("medium", "Inorganic Compounds and Minerals", UND)
def med_eutrophication_fertilisers(rng):
    crop = rng.choice(["maize", "sugarcane", "wheat", "vegetables"])
    return {
        "q": f"Excessive nitrogen- and phosphate-rich fertiliser washes off a {crop} farm into a nearby dam. Explain the sequence of events that causes fish deaths (eutrophication).",
        "a": "Algal bloom blocks sunlight -> submerged plants die -> decomposer bacteria multiply and consume dissolved oxygen -> fish suffocate.",
        "wrongs": [
            "Algae produce toxic carbon monoxide -> water freezes -> fish die.",
            "Fertilisers directly dissolve fish scales -> water evaporates -> algae die.",
            "Submerged plants grow faster -> release excess oxygen -> fish are poisoned by oxygen.",
            "Bacteria turn nitrogen into solid rock -> dam dries up.",
            "Phosphates lower water pH to zero -> algae cannot grow.",
            "Fish eat too much fertiliser and sink to the bottom.",
        ],
        "memo": memo(
            f"Given: Excess N and P fertiliser runoff from {crop} fields into a dam.",
            "Eutrophication sequence: Nutrient enrichment -> algal bloom -> light blocked -> plant death -> aerobic bacterial decomposition -> oxygen depletion.",
            "Consequence: Aquatic animals suffocate due to lack of dissolved oxygen.",
            "Answer: Algal bloom blocks sunlight -> submerged plants die -> decomposer bacteria multiply and consume dissolved oxygen -> fish suffocate.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Applying Scientific Knowledge / Evaluating, Analysing & Synthesising)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Enzymes", EVAL, weight=3.0)
def hard_enzyme_temp_data_optimum(rng):
    opt = rng.choice([35, 37, 40, 42, 45])
    temps = [15, 25, opt, 55, 70]
    r1 = rng.randint(4, 10)
    r2 = r1 + rng.randint(6, 12)
    r3 = r2 + rng.randint(10, 20)
    r4 = rng.randint(2, r1)
    r5 = 0
    rates = [r1, r2, r3, r4, r5]
    table_str = ", ".join(f"${t}^\\circ\\text{{C}} \\to {r}\\text{{ mg}}\\cdot\\text{{min}}^{{-1}}$" for t, r in zip(temps, rates))
    return {
        "q": f"An experiment measures the rate of an enzyme-catalysed reaction across five temperatures: {table_str}. Which temperature is closest to the enzyme's optimum, and why does the rate drop to $0$ at $70^\\circ\\text{{C}}$?",
        "a": f"Optimum is ${opt}^\\circ\\text{{C}}$; at $70^\\circ\\text{{C}}$ the enzyme is denatured and its active site changes shape.",
        "wrongs": [
            f"Optimum is $25^\\circ\\text{{C}}$; at $70^\\circ\\text{{C}}$ all substrate has evaporated.",
            f"Optimum is ${opt}^\\circ\\text{{C}}$; at $70^\\circ\\text{{C}}$ the enzyme is frozen.",
            "Optimum is $55^\\circ\\text{C}$; at $70^\\circ\\text{C}$ the enzyme runs out of energy.",
            f"Optimum is ${opt}^\\circ\\text{{C}}$; at $70^\\circ\\text{{C}}$ the reaction reverses direction.",
            "Optimum is $70^\\circ\\text{C}$ because kinetic energy is highest.",
            f"Optimum is $15^\\circ\\text{{C}}$; at $70^\\circ\\text{{C}}$ the pH drops to 1.",
        ],
        "memo": memo(
            f"Given: Rates {table_str}.",
            "Analysis: Optimum temperature corresponds to the peak reaction rate; zero rate at high temperature indicates denaturation.",
            f"Read data: Peak rate is ${r3}\\text{{ mg}}\\cdot\\text{{min}}^{{-1}}$ at ${opt}^\\circ\\text{{C}}$; $0$ at $70^\\circ\\text{{C}}$ due to denaturation.",
            f"Answer: Optimum is ${opt}^\\circ\\text{{C}}$; at $70^\\circ\\text{{C}}$ the enzyme is denatured.",
        ),
    }


@bank.archetype("hard", "Food Tests", EVAL, weight=2.5)
def hard_unknown_food_sample_matrix(rng):
    # Test results for unknown sample: Iodine, Benedict's, Biuret
    combos = [
        ("blue-black", "blue (no change)", "violet", "Starch and protein, but no reducing sugar"),
        ("yellow-brown (no change)", "brick-red", "violet", "Reducing sugar and protein, but no starch"),
        ("blue-black", "brick-red", "blue (no change)", "Starch and reducing sugar, but no protein"),
        ("yellow-brown (no change)", "blue (no change)", "violet", "Protein only (no starch or reducing sugar)"),
        ("blue-black", "blue (no change)", "blue (no change)", "Starch only (no reducing sugar or protein)"),
    ]
    iod, ben, biu, ans = rng.choice(combos)
    sample = rng.choice(["Sample A", "Sample B", "Food extract X", "Milk substitute Y", "Seed extract Z"])
    all_ans = [c[3] for c in combos if c[3] != ans] + ["All three: starch, reducing sugar, and protein", "Neither starch, reducing sugar, nor protein"]
    return {
        "q": f"A learner tests {sample} with three reagents: Iodine -> {iod}; heated Benedict's -> {ben}; Biuret -> {biu}. Which nutrients are present in {sample}?",
        "a": ans,
        "wrongs": all_ans[:6],
        "memo": memo(
            f"Given: Iodine ({iod}), Benedict's ({ben}), Biuret ({biu}).",
            "Interpretation: Blue-black iodine = starch; brick-red Benedict's = reducing sugar; violet Biuret = protein.",
            f"Conclude: {ans}.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("hard", "Enzymes", APP, weight=3.0)
def hard_enzyme_mass_remaining(rng):
    m0 = rng.randint(40, 200)
    rate = rng.randint(3, 12)
    t = rng.randint(2, max(3, (m0 // rate) - 1))
    rem = m0 - rate * t
    if rem <= 0:
        return None
    return {
        "q": f"An enzyme breaks down starch at a constant rate of ${rate}\\text{{ mg}}\\cdot\\text{{min}}^{{-1}}$ at its optimum pH. If the reaction starts with ${m0}\\text{{ mg}}$ of starch, how much starch remains after ${t}\\text{{ minutes}}$?",
        "a": fmt_qty(rem, "mg", dp=0),
        "wrongs": numeric_distractors(rem, "mg", rng, extras=[rate * t, m0 + rate * t, m0 / t, rem * 2, rem / 2.0], dp=0),
        "memo": memo(
            f"Given: Initial starch $= {m0}\\text{{ mg}}$, rate $= {rate}\\text{{ mg}}\\cdot\\text{{min}}^{{-1}}$, $t = {t}\\text{{ min}}$.",
            "Formula: $\\text{Remaining} = m_0 - (\\text{rate} \\times t)$.",
            f"Calculate: Used $= {rate} \\times {t} = {rate * t}\\text{{ mg}}$; Remaining $= {m0} - {rate * t}$.",
            f"Answer: ${rem}\\text{{ mg}}$.",
        ),
    }


@bank.archetype("hard", "Organic Compounds", EVAL)
def hard_water_and_vitamins_synthesis(rng):
    vits = [
        ("Vitamin C", "citrus fruits and guavas", "scurvy (bleeding gums and poor wound healing)"),
        ("Vitamin D", "sunlight exposure and oily fish", "rickets (soft, deformed bones)"),
        ("Vitamin A", "carrots and leafy greens", "night blindness"),
    ]
    vit, src, sym = rng.choice(vits)
    return {
        "q": f"A patient presents with {sym}. Which vitamin is deficient, and which dietary/environmental source helps prevent this condition?",
        "a": f"{vit}, obtained from {src}.",
        "wrongs": [
            f"{v[0]}, obtained from {v[1]}." for v in vits if v[0] != vit
        ] + [
            f"{vit}, obtained from refined table sugar.",
            "Vitamin K, obtained from distilled water.",
            "Iron, obtained from citrus fruits only.",
            "Cellulose, obtained from milk.",
        ],
        "memo": memo(
            f"Given: Deficiency symptom = {sym}.",
            "Vitamins: Essential organic micronutrients required in small quantities.",
            f"Match: {sym.capitalize()} is caused by {vit} deficiency; sources include {src}.",
            f"Answer: {vit}, obtained from {src}.",
        ),
    }


if __name__ == "__main__":
    bank.save()
