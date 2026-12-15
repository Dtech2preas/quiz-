"""Grade 10 Physical Sciences — Matter and Materials (Paper 2, Term 2)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phys10_common import (  # noqa: E402
    APP,
    COMP,
    EVAL,
    REC,
    Phys10Bank,
    fmt_num,
    fmt_qty,
    memo,
    numeric_distractors,
)

bank = Phys10Bank(
    filename="paper2_physci10_matter_materials.json",
    prefix="physci10_matter",
    topic_name="Matter and Materials",
    paper="Paper 2",
    term=2,
    default_seed=201,
)

PURE_ELEMENTS = ["copper wire", "oxygen gas", "iron filings", "pure gold", "liquid mercury", "aluminium foil", "sulphur powder", "neon gas"]
PURE_COMPOUNDS = ["distilled water", "table salt (NaCl)", "carbon dioxide gas", "sucrose (table sugar)", "calcium carbonate", "ammonia gas"]
HOMOG_MIXTURES = ["salt water", "filtered air", "brass alloy", "vinegar solution", "steel", "clear sugar syrup"]
HETEROG_MIXTURES = ["sand and water", "oil and water", "granite rock", "iron filings and sulphur", "muddy river water", "chalk suspension"]

# ---------------------------------------------------------------------------
# EASY (Recall / Comprehension)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Classification of Matter", REC)
def easy_classify_matter(rng):
    cat = rng.choice(["element", "compound", "homogeneous", "heterogeneous"])
    if cat == "element":
        item = rng.choice(PURE_ELEMENTS)
        ans = "Pure substance (element)"
        wrongs = ["Pure substance (compound)", "Homogeneous mixture", "Heterogeneous mixture", "Aqueous solution", "Suspension", "Colloid"]
    elif cat == "compound":
        item = rng.choice(PURE_COMPOUNDS)
        ans = "Pure substance (compound)"
        wrongs = ["Pure substance (element)", "Homogeneous mixture", "Heterogeneous mixture", "Mechanical mixture", "Alloy", "Suspension"]
    elif cat == "homogeneous":
        item = rng.choice(HOMOG_MIXTURES)
        ans = "Homogeneous mixture"
        wrongs = ["Heterogeneous mixture", "Pure substance (element)", "Pure substance (compound)", "Chemical compound", "Diatomic element", "Suspension"]
    else:
        item = rng.choice(HETEROG_MIXTURES)
        ans = "Heterogeneous mixture"
        wrongs = ["Homogeneous mixture", "Pure substance (element)", "Pure substance (compound)", "Solution", "Alloy", "Chemical element"]
    q_txt = rng.choice([
        f"In a Grade 10 chemistry practical, how is {item} classified?",
        f"When classifying laboratory samples, how is {item} classified?",
        f"A learner examines a sample of {item}. How is it classified?",
    ])
    return {
        "q": q_txt,
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Given: Sample = {item}.",
            "Classification: Elements contain one type of atom; compounds contain chemically bonded atoms in fixed ratios; homogeneous mixtures are uniform; heterogeneous mixtures have visibly distinct phases.",
            f"Classify: {item} is a {ans.lower()}.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("easy", "Separation of Mixtures", REC)
def easy_separation_technique(rng):
    cases = [
        ("sand and water", "Filtration", "Sand is insoluble and trapped by filter paper while water passes through as filtrate."),
        ("pure water from seawater (salt water)", "Simple distillation", "Water evaporates at its boiling point and condenses, leaving dissolved salt behind."),
        ("iron filings from sulphur powder", "Magnetic separation", "Iron is ferromagnetic and is attracted to a magnet, leaving sulphur behind."),
        ("coloured dyes in black ink", "Paper chromatography", "Different dye components travel at different rates up the chromatography paper."),
        ("cooking oil and water", "Separating funnel (decanting)", "Immiscible liquids form two distinct layers of different densities."),
        ("ethanol and water (miscible liquids with different boiling points)", "Fractional distillation", "Miscible liquids with different boiling points separate using a fractionating column."),
    ]
    mix, ans, why = rng.choice(cases)
    all_methods = ["Filtration", "Simple distillation", "Magnetic separation", "Paper chromatography", "Separating funnel (decanting)", "Fractional distillation", "Evaporation to dryness"]
    wrongs = [m for m in all_methods if m != ans]
    ctx = rng.choice(["Which separation technique is most suitable to separate", "In the laboratory, which method best separates", "Which method is used to obtain a pure component from"])
    return {
        "q": f"{ctx} {mix}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Mixture of {mix}.",
            "Principle: Separation exploits differences in physical properties (solubility, boiling point, magnetism, density).",
            f"Reason: {why}",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("easy", "States of Matter and KMT", COMP)
def easy_kmt_states_and_phase_changes(rng):
    transitions = [
        ("solid directly to gas", "Sublimation", "Particles gain enough kinetic energy to break free directly from the solid lattice into the gas phase."),
        ("gas directly to solid", "Deposition", "Gas particles lose kinetic energy and lock directly into a solid lattice."),
        ("liquid to gas below the boiling point at the surface", "Evaporation", "High-energy surface particles escape from the liquid into the gas phase."),
        ("gas to liquid", "Condensation", "Gas particles lose kinetic energy and move closer together into a liquid."),
        ("liquid to solid", "Freezing (solidification)", "Liquid particles slow down and lock into fixed vibrating positions."),
        ("solid to liquid", "Melting", "Particles gain kinetic energy and overcome fixed lattice positions to slide past each other."),
    ]
    change, ans, why = rng.choice(transitions)
    all_names = ["Sublimation", "Deposition", "Evaporation", "Condensation", "Freezing (solidification)", "Melting", "Boiling"]
    wrongs = [n for n in all_names if n != ans]
    ctx = rng.choice(["What is the phase change called when a substance changes from", "Identify the phase transition from", "Name the physical process in which matter changes from"])
    return {
        "q": f"{ctx} {change}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Phase change from {change}.",
            "Kinetic Molecular Theory (KMT): Phase changes involve energy transfer and changes in particle arrangement.",
            f"Explain: {why}",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("easy", "Metals, Metalloids and Non-metals", REC)
def easy_metals_nonmetals_metalloids(rng):
    items = [
        ("ductile, malleable, and a good conductor of both heat and electricity", "Metal"),
        ("brittle as a solid, dull, and a poor conductor of electricity", "Non-metal"),
        ("a semiconductor whose electrical conductivity increases when heated (such as silicon)", "Metalloid (semi-metal)"),
    ]
    desc, ans = rng.choice(items)
    wrongs = [
        "Metal", "Non-metal", "Metalloid (semi-metal)", "Noble gas", "Ionic crystal", "Insulator polymer", "Halogen gas",
    ]
    wrongs = [w for w in wrongs if w != ans]
    ctx = rng.choice(["An element is observed to be", "A newly tested pure element is", "In a materials lab, a sample is"])
    return {
        "q": f"{ctx} {desc}. How is this element classified?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Properties are {desc}.",
            "Classification: Metals conduct well and are malleable/ductile; non-metals are poor conductors and brittle; metalloids are semiconductors.",
            "Match: The described properties belong to a {ans.lower()}."
            .replace("{ans.lower()}", ans.lower()),
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("easy", "States of Matter and KMT", REC, weight=3.0)
def easy_temp_phase_identify(rng):
    tm = rng.randint(-35, 55)
    tb = tm + rng.randint(40, 130)
    choice = rng.choice(["solid", "liquid", "gas"])
    if choice == "solid":
        t_val = tm - rng.randint(5, 30)
        ans = "Solid"
    elif choice == "liquid":
        t_val = tm + rng.randint(5, max(6, (tb - tm) - 5))
        ans = "Liquid"
    else:
        t_val = tb + rng.randint(5, 40)
        ans = "Gas"
    sub = rng.choice(["sample A", "substance P", "compound M", "material K", "liquid-solid sample Z"])
    return {
        "q": f"A pure {sub} melts at ${tm}^\\circ\\text{{C}}$ and boils at ${tb}^\\circ\\text{{C}}$. What is its state of matter at ${t_val}^\\circ\\text{{C}}$?",
        "a": ans,
        "wrongs": [
            x for x in ["Solid", "Liquid", "Gas", "Solid-liquid equilibrium", "Liquid-gas equilibrium", "Plasma", "Aqueous solution"]
            if x != ans
        ][:6],
        "memo": memo(
            f"Given: $T_m = {tm}^\\circ\\text{{C}}$, $T_b = {tb}^\\circ\\text{{C}}$, $T = {t_val}^\\circ\\text{{C}}$.",
            "Rule: Below $T_m$ is solid; between $T_m$ and $T_b$ is liquid; above $T_b$ is gas.",
            f"Compare: $T = {t_val}^\\circ\\text{{C}}$ corresponds to {ans.lower()}.",
            f"Answer: {ans}.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Comprehension / Analysis & Application)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Heating and Cooling Curves", APP, visual=True, weight=2.5)
def med_heating_curve_state_at_temp(rng):
    tm = rng.randint(-40, 60)
    tb = tm + rng.randint(40, 140)
    t_start = tm - rng.randint(15, 30)
    t_end = tb + rng.randint(15, 30)
    mode = rng.choice(["solid", "liquid", "gas"])
    if mode == "solid":
        t_test = tm - rng.randint(5, 25)
        ans = "Solid"
    elif mode == "liquid":
        t_test = tm + rng.randint(5, max(6, (tb - tm) - 5))
        ans = "Liquid"
    else:
        t_test = tb + rng.randint(5, 35)
        ans = "Gas"
    return {
        "q": f"A pure substance has a melting point of ${tm}^\\circ\\text{{C}}$ and a boiling point of ${tb}^\\circ\\text{{C}}$. In what phase (state of matter) does this substance exist at ${t_test}^\\circ\\text{{C}}$?",
        "a": ans,
        "wrongs": [
            x for x in ["Solid", "Liquid", "Gas", "Solid and liquid mixture", "Liquid and gas mixture", "Plasma", "Supercritical fluid"]
            if x != ans
        ],
        "memo": memo(
            f"Given: $T_m = {tm}^\\circ\\text{{C}}$, $T_b = {tb}^\\circ\\text{{C}}$, test temperature $T = {t_test}^\\circ\\text{{C}}$.",
            "Rule: Solid for $T < T_m$; liquid for $T_m < T < T_b$; gas for $T > T_b$.",
            f"Compare: $T = {t_test}^\\circ\\text{{C}}$ falls in the {ans.lower()} region.",
            f"Answer: {ans}.",
        ),
        "diagram": {
            "type": "heating_cooling_curve",
            "mode": "heating",
            "tm": tm,
            "tb": tb,
            "t_start": t_start,
            "t_end": t_end,
            "title": f"Heating Curve (Tm = {tm}°C, Tb = {tb}°C)",
        },
    }


@bank.archetype("medium", "Heating and Cooling Curves", COMP, visual=True, weight=2.0)
def med_plateau_energy_kmt(rng):
    tm = rng.randint(-15, 45)
    tb = tm + rng.randint(50, 110)
    is_heating = rng.choice([True, False])
    if is_heating:
        seg, proc = rng.choice([("BC (melting)", "melting"), ("DE (boiling)", "boiling")])
        ans = "Average kinetic energy remains constant while potential energy increases."
        wrongs = [
            "Average kinetic energy increases while potential energy remains constant.",
            "Both kinetic energy and potential energy remain constant.",
            "Average kinetic energy decreases while potential energy increases.",
            "Both kinetic energy and potential energy increase.",
            "Potential energy decreases as particles move further apart.",
            "Temperature increases rapidly even though the graph is flat.",
        ]
        mode_str = "heating"
    else:
        seg, proc = rng.choice([("BC (condensing)", "condensation"), ("DE (freezing)", "freezing")])
        ans = "Average kinetic energy remains constant while potential energy decreases."
        wrongs = [
            "Average kinetic energy decreases while potential energy remains constant.",
            "Both kinetic energy and potential energy decrease.",
            "Average kinetic energy increases while potential energy decreases.",
            "Both kinetic energy and potential energy remain constant.",
            "Potential energy increases as particles move closer together.",
            "Temperature drops rapidly during the flat section.",
        ]
        mode_str = "cooling"
    return {
        "q": f"On a {mode_str} curve for a pure substance ($T_m = {tm}^\\circ\\text{{C}}$, $T_b = {tb}^\\circ\\text{{C}}$), segment {seg} is horizontal (temperature remains constant). What happens to the average kinetic energy and potential energy of the particles during {proc}?",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Given: Horizontal plateau {seg} during {proc}.",
            "KMT rule: Temperature measures average kinetic energy ($E_k$), so constant temperature means constant average $E_k$; absorbed/released energy changes potential energy ($E_p$).",
            f"Apply: {ans}",
            f"Answer: {ans}",
        ),
        "diagram": {
            "type": "heating_cooling_curve",
            "mode": mode_str,
            "tm": tm,
            "tb": tb,
            "t_start": tm - 20 if is_heating else tb + 20,
            "t_end": tb + 20 if is_heating else tm - 20,
            "title": f"{mode_str.capitalize()} Curve",
        },
    }


@bank.archetype("medium", "States of Matter and KMT", COMP)
def med_kmt_diffusion_temperature(rng):
    t1 = rng.randint(10, 25)
    t2 = t1 + rng.randint(30, 60)
    gas = rng.choice(["bromine vapour", "ammonia gas", "perfume vapour", "potassium permanganate in water"])
    return {
        "q": f"A sample of {gas} diffuses faster at ${t2}^\\circ\\text{{C}}$ than at ${t1}^\\circ\\text{{C}}$. How does the Kinetic Molecular Theory explain this observation?",
        "a": "At higher temperature, particles have greater average kinetic energy and move faster.",
        "wrongs": [
            "At higher temperature, particles shrink in size and pass through gaps easily.",
            "At higher temperature, the mass of each particle decreases.",
            "At higher temperature, particles stop colliding with one another.",
            "Higher temperature reduces the spaces between particles.",
            "Diffusion only occurs above $50^\\circ\\text{C}$.",
            "At higher temperature, potential energy converts into particle mass.",
        ],
        "memo": memo(
            f"Given: Diffusion of {gas} at ${t2}^\\circ\\text{{C}}$ vs ${t1}^\\circ\\text{{C}}$.",
            "KMT postulate: Average kinetic energy of particles is directly proportional to temperature.",
            f"Explain: Higher temperature at ${t2}^\\circ\\text{{C}}$ means higher average particle speed, so diffusion is faster.",
            "Answer: At higher temperature, particles have greater average kinetic energy and move faster.",
        ),
    }


@bank.archetype("medium", "Separation of Mixtures", APP)
def med_density_or_bp_choice(rng):
    bp1 = rng.randint(56, 82)
    bp2 = bp1 + rng.randint(25, 50)
    liq1 = rng.choice(["acetone", "methanol", "ethanol"])
    return {
        "q": f"A homogeneous liquid mixture contains {liq1} (boiling point ${bp1}^\\circ\\text{{C}}$) and water (boiling point $100^\\circ\\text{{C}}$), which mix completely. Which component distils over first when the mixture is heated slowly in fractional distillation?",
        "a": f"{liq1.capitalize()}, because it has the lower boiling point (${bp1}^\\circ\\text{{C}}$).",
        "wrongs": [
            f"Water, because it has the higher boiling point ($100^\\circ\\text{{C}}$).",
            f"{liq1.capitalize()}, because it has a higher density than water.",
            "Both distil over in equal amounts at $80^\\circ\\text{C}$.",
            "Neither can be separated because they form a homogeneous mixture.",
            "Water, because water molecules are smaller.",
            f"{liq1.capitalize()}, because it freezes before water.",
        ],
        "memo": memo(
            f"Given: Miscible mixture of {liq1} ($T_b = {bp1}^\\circ\\text{{C}}$) and water ($T_b = 100^\\circ\\text{{C}}$).",
            "Distillation principle: The component with the lower boiling point vaporises first.",
            f"Compare: ${bp1}^\\circ\\text{{C}} < 100^\\circ\\text{{C}}$.",
            f"Answer: {liq1.capitalize()} distils over first.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Analysis & Application / Evaluation & Synthesis)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Heating and Cooling Curves", EVAL, visual=True, weight=2.0)
def hard_two_substance_phase_comparison(rng):
    tm_a = rng.randint(-30, 10)
    tb_a = tm_a + rng.randint(45, 90)
    tm_b = tb_a + rng.randint(15, 40)
    tb_b = tm_b + rng.randint(60, 120)
    t_room = rng.randint(tm_a + 10, tb_a - 5)
    # At t_room: A is liquid, B is solid!
    return {
        "q": f"Substance X has $T_m = {tm_a}^\\circ\\text{{C}}$ and $T_b = {tb_a}^\\circ\\text{{C}}$. Substance Y has $T_m = {tm_b}^\\circ\\text{{C}}$ and $T_b = {tb_b}^\\circ\\text{{C}}$. What are the physical states of X and Y at ${t_room}^\\circ\\text{{C}}$?",
        "a": "X is a liquid and Y is a solid.",
        "wrongs": [
            "X is a solid and Y is a liquid.",
            "X is a gas and Y is a liquid.",
            "Both X and Y are liquids.",
            "Both X and Y are solids.",
            "X is a liquid and Y is a gas.",
            "X is a gas and Y is a solid.",
        ],
        "memo": memo(
            f"Given: $T = {t_room}^\\circ\\text{{C}}$; X ($T_m = {tm_a}^\\circ\\text{{C}}, T_b = {tb_a}^\\circ\\text{{C}}$); Y ($T_m = {tm_b}^\\circ\\text{{C}}, T_b = {tb_b}^\\circ\\text{{C}}$).",
            "Rule: Solid if $T < T_m$; liquid if $T_m < T < T_b$; gas if $T > T_b$.",
            f"Check: For X, ${tm_a} < {t_room} < {tb_a}$ (liquid). For Y, ${t_room} < {tm_b}$ (solid).",
            "Answer: X is a liquid and Y is a solid.",
        ),
        "diagram": {
            "type": "heating_cooling_curve",
            "mode": "heating",
            "tm": tm_a,
            "tb": tb_a,
            "t_start": tm_a - 20,
            "t_end": tb_a + 20,
            "title": f"Heating Curve for X (Tm={tm_a}°C, Tb={tb_a}°C)",
        },
    }


@bank.archetype("hard", "Separation of Mixtures", EVAL)
def hard_three_component_separation_plan(rng):
    plans = [
        (
            "iron filings, fine sand, and table salt (NaCl)",
            "1. Use a magnet to remove iron filings; 2. Add water to dissolve salt and filter off sand; 3. Evaporate the filtrate to recover salt.",
            [
                "1. Add water and filter off iron and salt; 2. Use chromatography to separate sand.",
                "1. Heat the dry mixture to melt the sand; 2. Filter out iron filings.",
                "1. Use a separating funnel to remove iron; 2. Distil the sand.",
                "1. Dissolve iron in water; 2. Filter off salt; 3. Evaporate sand.",
                "1. Filter the dry mixture first; 2. Use a magnet on the filtrate.",
                "1. Centrifuge the dry solids; 2. Decant salt from sand.",
            ],
        ),
        (
            "sawdust (floats in water), chalk powder (sinks, insoluble), and dissolved sugar",
            "1. Skim/decant floating sawdust; 2. Filter off insoluble chalk powder; 3. Crystallise or gently evaporate water to recover sugar.",
            [
                "1. Use a magnet to remove sawdust; 2. Boil off chalk powder.",
                "1. Filter out dissolved sugar first; 2. Distil sawdust.",
                "1. Evaporate water first; 2. Use a separating funnel for chalk.",
                "1. Use paper chromatography to separate sawdust and chalk.",
                "1. Add oil so sugar dissolves in oil; 2. Decant chalk.",
                "1. Freeze the mixture and pick out sugar crystals.",
            ],
        ),
    ]
    mix, ans, wrongs = rng.choice(plans)
    ctx = rng.choice(["A chemistry team must recover all three components from a mixture of", "Design the correct step-by-step separation sequence for"])
    return {
        "q": f"{ctx} {mix}. Which sequence works?",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Given: 3-component mixture ({mix}).",
            "Strategy: Remove unique insoluble/magnetic/floating components first, then dissolve/filter, then evaporate/distil.",
            f"Sequence: {ans}",
            f"Answer: {ans}",
        ),
    }


@bank.archetype("hard", "Heating and Cooling Curves", APP, weight=3.0)
def hard_heating_time_proportionality(rng):
    # Constant power heater: mass m1 takes t1 min to heat from T1 to T2 in liquid phase;
    # how long for mass m2 (or twice the temp rise)?
    m1 = rng.choice([100, 150, 200, 250, 300])
    t1 = rng.choice([2, 3, 4, 5, 6])
    k_m = rng.choice([2, 3, 4])
    m2 = m1 * k_m
    dt = rng.choice([20, 25, 30, 40, 50])
    t2 = t1 * k_m
    return {
        "q": f"An electric heater supplies thermal energy at a constant rate to raise the temperature of ${m1}\\text{{ g}}$ of pure water by ${dt}^\\circ\\text{{C}}$ in ${t1}\\text{{ minutes}}$. Assuming no heat loss to the surroundings, how long will the same heater take to raise ${m2}\\text{{ g}}$ of pure water by the same ${dt}^\\circ\\text{{C}}$?",
        "a": fmt_qty(t2, "minutes", dp=1),
        "wrongs": numeric_distractors(t2, "minutes", rng, extras=[t1, t1 / k_m, t2 * 2, t2 / 2.0, t1 + k_m], dp=1),
        "memo": memo(
            f"Given: $m_1 = {m1}\\text{{ g}}$ takes $t_1 = {t1}\\text{{ min}}$; $m_2 = {m2}\\text{{ g}} = {k_m}m_1$ for the same $\\Delta T = {dt}^\\circ\\text{{C}}$.",
            "Proportionality: At constant heating rate, time required is directly proportional to mass ($t \\propto m$).",
            f"Calculate: $t_2 = {k_m} \\times {t1}$.",
            f"Answer: ${t2}\\text{{ minutes}}$.",
        ),
    }


@bank.archetype("hard", "States of Matter and KMT", EVAL, weight=2.0)
def hard_kmt_slope_comparison(rng):
    tm = rng.randint(0, 30)
    tb = tm + rng.randint(60, 100)
    slope_ab = rng.choice([2, 3, 4, 5])
    slope_cd = rng.choice([1, 2])
    if slope_cd >= slope_ab:
        slope_cd = slope_ab - 1
    return {
        "q": f"On a heating curve for a pure substance ($T_m = {tm}^\\circ\\text{{C}}$, $T_b = {tb}^\\circ\\text{{C}}$) heated at a constant rate, the solid region warms at ${slope_ab}^\\circ\\text{{C}}\\cdot\\text{{min}}^{{-1}}$ whereas the liquid region warms at ${slope_cd}^\\circ\\text{{C}}\\cdot\\text{{min}}^{{-1}}$. Why is the liquid-phase slope less steep?",
        "a": "The liquid phase requires more energy per gram to raise its temperature by $1^\\circ\\text{C}$ (higher specific heat capacity).",
        "wrongs": [
            "The heater automatically supplies less power once the substance melts.",
            "Liquid particles have lower kinetic energy than solid particles at the same temperature.",
            "The boiling point is lower than the melting point.",
            "Particles in a liquid are stationary and cannot absorb thermal energy.",
            "Potential energy decreases as the liquid warms up.",
            "The mass of the substance doubles when it melts.",
        ],
        "memo": memo(
            f"Given: Heating rate constant; solid slope ${slope_ab}^\\circ\\text{{C}}\\cdot\\text{{min}}^{{-1}} >$ liquid slope ${slope_cd}^\\circ\\text{{C}}\\cdot\\text{{min}}^{{-1}}$.",
            "Analysis: A smaller temperature rise per minute at constant power means more energy is needed per $1^\\circ\\text{C}$ rise.",
            "Reason: The liquid phase has a higher specific heat capacity than the solid phase.",
            "Answer: The liquid phase requires more energy per gram to raise its temperature by $1^\\circ\\text{C}$ (higher specific heat capacity).",
        ),
    }


if __name__ == "__main__":
    bank.save()
