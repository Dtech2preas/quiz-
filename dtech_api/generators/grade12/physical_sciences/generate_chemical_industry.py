"""Grade 12 Physical Sciences (Paper 2) — Chemical Industry generator."""

from __future__ import annotations

import json
import math
import os
import random
import time

from _physci_common import (
    VM_STP,
    get_target_counts,
    make_adder,
    phys_numeric_distractors,
    run_balanced_builders,
)

TOPIC_LABEL = "Chemical Industry"

NITROGEN_FERTILIZERS = [
    ("ammonium nitrate", r"\text{NH}_4\text{NO}_3", 28.0, 80.0),
    ("ammonium sulfate", r"(\text{NH}_4)_2\text{SO}_4", 28.0, 132.0),
    ("urea", r"\text{CO(NH}_2)_2", 28.0, 60.0),
    ("ammonium phosphate", r"(\text{NH}_4)_3\text{PO}_4", 42.0, 149.0),
    ("potassium nitrate", r"\text{KNO}_3", 14.0, 101.0),
    ("ammonia", r"\text{NH}_3", 14.0, 17.0),
]


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 2")

    # ---------------- EASY ----------------
    def b_easy_npk_label(r: random.Random) -> bool:
        a = r.randint(1, 7)
        b = r.randint(1, 6)
        c = r.randint(1, 5)
        pct_tot = r.randint(18, 46)
        mode = r.choice(["filler", "pct_n", "pct_p", "pct_k"])
        s = a + b + c
        if mode == "filler":
            filler = 100 - pct_tot
            ans, wrongs = phys_numeric_distractors(
                filler, unit=r"\%", decimals=1,
                custom_vals=[float(pct_tot), float(a + b + c), 100.0 - a, float(100 - a - b - c)],
            )
            q = (
                f"A bag of commercial fertilizer is labelled with the NPK ratio ${a} : {b} : {c}\\;({pct_tot})$. "
                f"What percentage of the fertilizer mass consists of inert filler material?"
            )
            exp = f"Active nutrients make up ${pct_tot}\\%$, so inert filler is $100\\% - {pct_tot}\\% = {filler:.1f}\\%$."
        else:
            idx, name = {"pct_n": (a, "nitrogen"), "pct_p": (b, "phosphorus"), "pct_k": (c, "potassium")}[mode]
            pct_elem = (idx / s) * pct_tot
            ans, wrongs = phys_numeric_distractors(
                pct_elem, unit=r"\%", decimals=2,
                custom_vals=[(idx / s) * 100.0, float(pct_tot), (idx / 100.0) * pct_tot, pct_elem * 2.0],
            )
            q = (
                f"A commercial fertilizer bag carries the label ${a} : {b} : {c}\\;({pct_tot})$. "
                f"Calculate the percentage by mass of pure {name} in the bag."
            )
            exp = f"Sum of ratio parts $= {a}+{b}+{c} = {s}$. $\\%\\text{{ {name}}} = \\frac{{{idx}}}{{{s}}} \\times {pct_tot}\\% = {pct_elem:.2f}\\%$."
        return add_q("easy", "NPK Ratio Decoding", q, ans, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_processes_catalysts(r: random.Random) -> bool:
        facts = [
            ("Haber process (synthesis of ammonia, NH₃)", "catalyst used", "Finely divided iron (Fe) or iron oxide",
             ["Vanadium(V) oxide (V₂O₅)", "Platinum-rhodium gauze (Pt)", "Concentrated sulfuric acid (H₂SO₄)", "Manganese(IV) oxide (MnO₂)", "Copper(II) sulfate (CuSO₄)"]),
            ("Ostwald process (catalytic oxidation of NH₃ to NO)", "catalyst used", "Platinum / rhodium (Pt/Rh) gauze",
             ["Finely divided iron (Fe)", "Vanadium(V) oxide (V₂O₅)", "Nickel (Ni) powder", "Concentrated nitric acid", "Sodium hydroxide"]),
            ("Contact process (oxidation of SO₂ to SO₃)", "catalyst used", "Vanadium(V) oxide (V₂O₅)",
             ["Finely divided iron (Fe)", "Platinum (Pt)", "Iron(II) sulfate", "Molten cryolite", "Aluminium oxide"]),
            ("Haber process", "industrial source of pure N₂ gas", "Fractional distillation of liquid air",
             ["Electrolysis of concentrated brine", "Roasting iron pyrites in oxygen", "Decomposition of limestone", "Steam reforming of natural gas", "Dry distillation of wood"]),
            ("Haber process", "industrial source of H₂ gas in South Africa", "Coal gasification or steam reforming of methane",
             ["Fractional distillation of liquid air", "Dissolving copper in nitric acid", "Burning sulfur in oxygen", "Decomposition of potassium chlorate", "Heating sodium carbonate"]),
            ("Contact process", "reason SO₃ is absorbed in conc. H₂SO₄ rather than pure water", "Direct reaction with water is violently exothermic and forms corrosive acid mist",
             ["SO₃ is completely insoluble in pure liquid water", "Pure water oxidises SO₃ back into SO₂", "H₂SO₄ neutralises SO₃ into harmless water", "Water destroys the platinum catalyst inside the tank", "Oleum cannot conduct electricity"]),
        ]
        proc, aspect, ans, wrongs = r.choice(facts)
        ctx = r.choice(["In industrial fertilizer manufacturing", "In South Africa's chemical industry", "In a continuous-flow chemical plant"])
        q = f"{ctx}, for the {proc}, identify the correct {aspect}."
        exp = f"The standard DBE CAPS industrial chemistry specification identifies '{ans}' as the {aspect} for the {proc}."
        return add_q("easy", "Industrial Processes and Catalysts", q, ans, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_nutrients_fertilizers(r: random.Random) -> bool:
        data = [
            ("Nitrogen (N)", "promotes rapid vegetative leaf and stem growth and chlorophyll production", "yellowing of older leaves (chlorosis) and stunted shoot growth", "root crops only without leaves"),
            ("Phosphorus (P)", "stimulates strong root development, early seedling growth, and flowering/seed set", "purplish discolouration of leaves and weak, poorly branched roots", "excessive tall leafy growth"),
            ("Potassium (K)", "strengthens cell walls, regulates stomata/water balance, and improves disease and frost resistance", "scorched or brown leaf margins and poor fruit/flower quality", "dark green lush leaves"),
        ]
        nut, func, defic, _ = r.choice(data)
        if r.random() < 0.5:
            crop = r.choice(["maize", "wheat", "tomato", "spinach", "sunflower"])
            q = f"A farmer observes {defic} in {crop} seedlings. Which primary plant nutrient is most likely deficient?"
            ans = nut
            all_n = ["Nitrogen (N)", "Phosphorus (P)", "Potassium (K)", "Calcium (Ca)", "Magnesium (Mg)", "Sulfur (S)"]
            wrongs = [x for x in all_n if x != nut]
            exp = f"{nut} deficiency specifically causes {defic}, because {nut.split()[0]} {func}."
        else:
            q = f"Which biological function in plants is primarily promoted by {nut} in NPK fertilizers?"
            ans = f"It {func}."
            wrongs = [f"It {d[1]}." for d in data if d[0] != nut] + [
                "It acts as an inert filler to prevent root burn.",
                "It absorbs atmospheric nitrogen directly without bacteria.",
                "It stops photosynthesis during bright daylight.",
            ]
            exp = f"In CAPS curriculum, {nut} {func}."
        return add_q("easy", "Primary Plant Nutrients", q, ans, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_pct_nitrogen_salt(r: random.Random) -> bool:
        name, form, m_n, mm = r.choice(NITROGEN_FERTILIZERS)
        pct_n = (m_n / mm) * 100.0
        ans, wrongs = phys_numeric_distractors(
            pct_n, unit=r"\%", decimals=2,
            custom_vals=[(14.0 / mm) * 100.0 if m_n > 14 else (28.0 / mm) * 100.0, 100.0 - pct_n, pct_n * 0.5, min(95.0, pct_n * 1.4)],
        )
        q = f"Calculate the percentage by mass of nitrogen in pure {name} (${form}$, $M = {mm:.1f}\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$)."
        exp = f"Total mass of N per mole $= {m_n:.1f}\\text{{ g}}$. $\\%\\text{{N}} = \\frac{{{m_n:.1f}}}{{{mm:.1f}}} \\times 100\\% = {pct_n:.2f}\\%$."
        return add_q("easy", "Percentage Nitrogen in Salts", q, ans, wrongs, exp, "Routine Procedures")

    # ---------------- MEDIUM ----------------
    def b_med_bag_mass(r: random.Random) -> bool:
        a = r.randint(1, 6)
        b = r.randint(1, 6)
        c = r.randint(1, 5)
        pct_tot = r.randint(18, 45)
        bag_kg = r.choice([25, 40, 50, 75, 100])
        s = a + b + c
        target = r.choice(["N", "P", "K", "filler"])
        if target == "filler":
            mass_kg = bag_kg * ((100 - pct_tot) / 100.0)
            t_lbl = "inert filler material"
            custom = [bag_kg * (pct_tot / 100.0), float(100 - pct_tot), mass_kg * 0.5, float(bag_kg)]
        else:
            idx, t_lbl = {"N": (a, "pure nitrogen (N)"), "P": (b, "pure phosphorus (P)"), "K": (c, "pure potassium (K)")}[target]
            mass_kg = bag_kg * (pct_tot / 100.0) * (idx / s)
            custom = [bag_kg * (idx / s), (idx / s) * pct_tot, bag_kg * (pct_tot / 100.0), mass_kg * 2.0]
        ans, wrongs = phys_numeric_distractors(mass_kg, unit=r"\text{ kg}", decimals=2, custom_vals=custom)
        q = (
            f"A ${bag_kg}\\text{{ kg}}$ bag of fertilizer is marked ${a} : {b} : {c}\\;({pct_tot})$. "
            f"Calculate the mass of {t_lbl} in this bag."
        )
        exp = (
            f"Active nutrient mass $= {bag_kg} \\times {pct_tot/100:.2f} = {bag_kg*pct_tot/100:.2f}\\text{{ kg}}$; "
            f"thus mass of {t_lbl} $= {mass_kg:.2f}\\text{{ kg}}$."
        )
        return add_q("medium", "Fertilizer Bag Mass Calculations", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_deduce_npk_pct(r: random.Random) -> bool:
        a = r.randint(2, 6)
        b = r.randint(1, 5)
        c = r.randint(1, 4)
        s = a + b + c
        pct_true = r.randint(20, 42)
        bag_kg = r.choice([40, 50, 80, 100])
        m_n = round(bag_kg * (pct_true / 100.0) * (a / s), 2)
        m_tot_act = m_n * (s / a)
        pct_calc = (m_tot_act / bag_kg) * 100.0
        ans, wrongs = phys_numeric_distractors(
            pct_calc, unit=r"\%", decimals=1,
            custom_vals=[(m_n / bag_kg) * 100.0, 100.0 - pct_calc, pct_calc * 0.5, float(s)],
        )
        q = (
            f"A ${bag_kg}\\text{{ kg}}$ bag of NPK fertilizer has the ratio ${a} : {b} : {c}\\;(X)$ and contains ${m_n:.2f}\\text{{ kg}}$ of pure nitrogen. "
            f"Determine the missing total nutrient percentage $X$ on the label."
        )
        exp = (
            f"Nitrogen accounts for $\\frac{{{a}}}{{{s}}}$ of total nutrients, so total active nutrients $= {m_n:.2f} \\times \\frac{{{s}}}{{{a}}} = {m_tot_act:.2f}\\text{{ kg}}$. "
            f"$X = \\frac{{{m_tot_act:.2f}}}{{{bag_kg}}} \\times 100\\% = {pct_calc:.1f}\\%$."
        )
        return add_q("medium", "Deducing NPK Percentage Label", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_conditions_le_chat(r: random.Random) -> bool:
        scenarios = [
            (
                "Haber process ($\\text{N}_2 + 3\\text{H}_2 \\rightleftharpoons 2\\text{NH}_3$, $\\Delta H = -92\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$)",
                "Why is an intermediate compromise temperature of around $450^\\circ\\text{C}$ used instead of room temperature?",
                "At room temperature equilibrium favours NH₃, but the reaction rate is far too slow to be economical.",
                [
                    "The forward Haber reaction is endothermic, so higher temperature increases Kc.",
                    "The iron catalyst decomposes below 400 °C.",
                    "Hydrogen freezes into a solid below 400 °C.",
                    "Lower temperature increases the yield of N₂ and H₂ reactants.",
                    "Ammonia decomposes completely if cooled below 450 °C.",
                ],
                "N₂(g) + 3H₂(g) ⇌ 2NH₃(g)",
                "Low temperature increases equilibrium yield (exothermic) but gives an unacceptably slow rate; 450 °C balances rate and yield.",
            ),
            (
                "Haber process ($\\text{N}_2 + 3\\text{H}_2 \\rightleftharpoons 2\\text{NH}_3$, $4\\text{ mol gas} \\rightleftharpoons 2\\text{ mol gas}$)",
                "Why is a high pressure of $200\\text{ atm}$ employed instead of atmospheric pressure ($1\\text{ atm}$), even though $1000\\text{ atm}$ would give a higher yield?",
                "High pressure shifts equilibrium to the fewer-gas-moles side (NH₃), while above 200 atm thick-walled equipment costs become prohibitive.",
                [
                    "Pressure increases the equilibrium constant Kc for gases only up to 200 atm.",
                    "Higher pressure slows down the reverse reaction to zero.",
                    "At 1000 atm nitrogen gas reacts with iron to form solid FeN.",
                    "High pressure decreases the reaction rate by crowding molecules.",
                    "200 atm converts the reaction from exothermic to endothermic.",
                ],
                "N₂(g) + 3H₂(g) ⇌ 2NH₃(g)",
                "Compromising at ~200 atm boosts both rate and NH₃ yield without excessive high-pressure vessel costs.",
            ),
            (
                "Contact process ($2\\text{SO}_2 + \\text{O}_2 \\rightleftharpoons 2\\text{SO}_3$, $\\Delta H = -198\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$)",
                "Why does the Contact process operate at only $1\\text{–}2\\text{ atm}$ rather than $200\\text{ atm}$ like the Haber process?",
                "The conversion to SO₃ is already over 99% at 1–2 atm with excess O₂ and V₂O₅ catalyst, so high-pressure equipment is unnecessary.",
                [
                    "Higher pressure shifts the Contact equilibrium towards SO₂ and O₂.",
                    "SO₃ turns into liquid nitrogen above 5 atm.",
                    "V₂O₅ catalyst stops working above 2 atm.",
                    "There are more gas moles on the product side than the reactant side.",
                    "Higher pressure lowers the forward reaction rate.",
                ],
                "2SO₂(g) + O₂(g) ⇌ 2SO₃(g)",
                "With ~99% yield already achieved at low pressure, spending heavily on 200 atm compressors is uneconomical.",
            ),
        ]
        proc, q_end, ans, wrongs, rxn_svg, exp = r.choice(scenarios)
        diag = {"type": "dynamic_equilibrium_box", "config": {"reaction": rxn_svg}} if r.random() < 0.5 else None
        q = f"Regarding the industrial {proc}: {q_end[0].lower() + q_end[1:]}"
        return add_q("medium", "Industrial Reaction Compromises", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_med_eutrophication(r: random.Random) -> bool:
        variant = r.choice(["cause_o2_drop", "algal_effect", "fertilizer_pair"])
        if variant == "cause_o2_drop":
            q = (
                "Excessive rainfall washes nitrogen- and phosphate-rich fertilizers into a dam, triggering eutrophication. "
                "What directly causes the dissolved oxygen concentration in the water to plummet, killing fish?"
            )
            ans = "Aerobic bacteria consume dissolved oxygen rapidly while decomposing dead algae and submerged aquatic plants."
            wrongs = [
                "Fertilizer nitrates react directly with oxygen gas to form solid rocks.",
                "Algae absorb all dissolved oxygen during photosynthesis in bright sunlight.",
                "Phosphorus blocks water molecules from dissolving atmospheric oxygen.",
                "Fish breathe faster because ammonium ions act as catalysts.",
                "Sunlight heats the surface water until nitrogen boils out.",
            ]
            exp = "After dense algal blooms block sunlight and aquatic plants/algae die, aerobic decomposers (bacteria) deplete dissolved oxygen."
        elif variant == "algal_effect":
            q = "During eutrophication of a river, how does a dense surface algal bloom harm submerged water plants below the surface?"
            ans = "It blocks sunlight from penetrating the water, halting photosynthesis so submerged plants die."
            wrongs = [
                "It turns the river strongly alkaline above pH 14.",
                "It precipitates all dissolved nitrates immediately.",
                "It converts carbon dioxide directly into sulfuric acid.",
                "It freezes the top layer of river water.",
                "It removes all bacteria from the ecosystem.",
            ]
            exp = "Thick surface algae block sunlight, preventing underwater photosynthesis and causing submerged plant death."
        else:
            q = "In the production of ammonium nitrate and ammonium sulfate fertilizers, which industrial pair of reactants is neutralised to form each salt respectively?"
            ans = "Ammonia + nitric acid (gives NH₄NO₃); ammonia + sulfuric acid (gives (NH₄)₂SO₄)"
            wrongs = [
                "Nitrogen + oxygen (gives NH₄NO₃); sulfur + water (gives (NH₄)₂SO₄)",
                "Ammonia + sulfuric acid (gives NH₄NO₃); ammonia + nitric acid (gives (NH₄)₂SO₄)",
                "Urea + hydrochloric acid (gives NH₄NO₃); ammonium + water (gives (NH₄)₂SO₄)",
                "Potassium hydroxide + nitric acid (gives NH₄NO₃); calcium carbonate + ammonia (gives (NH₄)₂SO₄)",
                "Ammonia + carbon dioxide (gives NH₄NO₃); oleum + nitrogen (gives (NH₄)₂SO₄)",
            ]
            exp = "$\\text{NH}_3 + \\text{HNO}_3 \\to \\text{NH}_4\\text{NO}_3$ and $2\\text{NH}_3 + \\text{H}_2\\text{SO}_4 \\to (\\text{NH}_4)_2\\text{SO}_4$."
        return add_q("medium", "Eutrophication and Fertilizer Synthesis", q, ans, wrongs, exp, "Knowledge / Comprehension")

    # ---------------- HARD ----------------
    def b_hard_industrial_stoich(r: random.Random) -> bool:
        proc = r.choice(["haber", "contact_h2so4", "amm_sulfate", "amm_nitrate"])
        pct_yield = r.randint(60, 95)
        diag = {"type": "dynamic_equilibrium_box", "config": {"reaction": "N₂(g) + 3H₂(g) ⇌ 2NH₃(g)"}} if (proc == "haber" and r.random() < 0.4) else None
        if proc == "haber":
            # N2 + 3H2 -> 2NH3: given kg of N2 or m^3 of H2 at STP -> kg NH3
            m_n2 = round(r.uniform(14.0, 280.0), 1)
            n_n2 = (m_n2 * 1000.0) / 28.0
            m_nh3_theo_kg = (2.0 * n_n2 * 17.0) / 1000.0
            m_act = m_nh3_theo_kg * (pct_yield / 100.0)
            ans, wrongs = phys_numeric_distractors(
                m_act, unit=r"\text{ kg}", decimals=2,
                custom_vals=[m_nh3_theo_kg, m_nh3_theo_kg * 0.5 * (pct_yield / 100.0), m_act * 2.0, m_act / (pct_yield / 100.0)],
            )
            q = (
                f"In a Haber plant, ${m_n2:.1f}\\text{{ kg}}$ of $\\text{{N}}_2(\\text{{g}})$ ($M = 28\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$) reacts with excess $\\text{{H}}_2(\\text{{g}})$ "
                f"($\\text{{N}}_2 + 3\\text{{H}}_2 \\rightleftharpoons 2\\text{{NH}}_3$). If the percentage yield is ${pct_yield}\\%$, calculate the mass of $\\text{{NH}}_3$ ($M = 17\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$) produced."
            )
            exp = f"Theoretical $\\text{{NH}}_3 = {m_n2:.1f} \\times \\frac{{2(17)}}{{28}} = {m_nh3_theo_kg:.2f}\\text{{ kg}}$; at ${pct_yield}\\%$ yield, $m = {m_act:.2f}\\text{{ kg}}$."
        elif proc == "contact_h2so4":
            m_s = round(r.uniform(16.0, 320.0), 1)
            m_theo = m_s * (98.0 / 32.0)
            m_act = m_theo * (pct_yield / 100.0)
            ans, wrongs = phys_numeric_distractors(
                m_act, unit=r"\text{ kg}", decimals=2,
                custom_vals=[m_theo, m_s * (64.0 / 32.0) * (pct_yield / 100.0), m_s * (32.0 / 98.0), m_act * 0.5],
            )
            q = (
                f"In the Contact process, ${m_s:.1f}\\text{{ kg}}$ of pure sulfur ($M = 32\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$) is converted via $\\text{{SO}}_2$ and $\\text{{SO}}_3$ into sulfuric acid ($\\text{{H}}_2\\text{{SO}}_4$, $M = 98\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$). "
                f"With an overall conversion yield of ${pct_yield}\\%$, calculate the mass of $\\text{{H}}_2\\text{{SO}}_4$ obtained."
            )
            exp = f"Each mole of S yields 1 mol $\\text{{H}}_2\\text{{SO}}_4$: theoretical $= {m_s:.1f}\\times\\frac{{98}}{{32}} = {m_theo:.2f}\\text{{ kg}}$; at ${pct_yield}\\%$, $m = {m_act:.2f}\\text{{ kg}}$."
        elif proc == "amm_sulfate":
            m_h2so4 = round(r.uniform(24.5, 294.0), 1)
            m_theo = m_h2so4 * (132.0 / 98.0)
            m_act = m_theo * (pct_yield / 100.0)
            ans, wrongs = phys_numeric_distractors(
                m_act, unit=r"\text{ kg}", decimals=2,
                custom_vals=[m_theo, m_h2so4 * (98.0 / 132.0), m_act * 0.5, m_act * 2.0],
            )
            q = (
                f"${m_h2so4:.1f}\\text{{ kg}}$ of $\\text{{H}}_2\\text{{SO}}_4$ ($M = 98\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$) reacts with excess $\\text{{NH}}_3$ to produce ammonium sulfate ($(\\text{{NH}}_4)_2\\text{{SO}}_4$, $M = 132\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$) at ${pct_yield}\\%$ yield. "
                f"Calculate the actual mass of $(\\text{{NH}}_4)_2\\text{{SO}}_4$ formed."
            )
            exp = f"$2\\text{{NH}}_3 + \\text{{H}}_2\\text{{SO}}_4 \\to (\\text{{NH}}_4)_2\\text{{SO}}_4$ (1:1 salt to acid): $m = {m_h2so4:.1f}\\times\\frac{{132}}{{98}}\\times\\frac{{{pct_yield}}}{{100}} = {m_act:.2f}\\text{{ kg}}$."
        else:
            m_nh3 = round(r.uniform(17.0, 255.0), 1)
            m_theo = m_nh3 * (80.0 / 17.0)
            m_act = m_theo * (pct_yield / 100.0)
            ans, wrongs = phys_numeric_distractors(
                m_act, unit=r"\text{ kg}", decimals=2,
                custom_vals=[m_theo, m_nh3 * (63.0 / 17.0) * (pct_yield / 100.0), m_act * 0.5, m_act * 2.0],
            )
            q = (
                f"${m_nh3:.1f}\\text{{ kg}}$ of $\\text{{NH}}_3$ ($M = 17\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$) reacts completely with excess $\\text{{HNO}}_3$ to produce $\\text{{NH}}_4\\text{{NO}}_3$ ($M = 80\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$). "
                f"If the yield is ${pct_yield}\\%$, calculate the mass of $\\text{{NH}}_4\\text{{NO}}_3$ obtained."
            )
            exp = f"$\\text{{NH}}_3 + \\text{{HNO}}_3 \\to \\text{{NH}}_4\\text{{NO}}_3$: $m = {m_nh3:.1f}\\times\\frac{{80}}{{17}}\\times\\frac{{{pct_yield}}}{{100}} = {m_act:.2f}\\text{{ kg}}$."
        return add_q("hard", "Industrial Stoichiometry and Yield", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    def b_hard_farm_dosage(r: random.Random) -> bool:
        a = r.randint(2, 6)
        b = r.randint(1, 5)
        c = r.randint(1, 4)
        s = a + b + c
        pct_tot = r.randint(22, 42)
        bag_kg = r.choice([25, 50])
        req_n_per_ha = r.randint(45, 140)
        area_ha = round(r.uniform(2.5, 18.0), 1)
        tot_n_needed = req_n_per_ha * area_ha
        n_per_bag = bag_kg * (pct_tot / 100.0) * (a / s)
        exact_bags = tot_n_needed / n_per_bag
        n_bags = math.ceil(exact_bags)
        ans, wrongs = phys_numeric_distractors(
            n_bags, unit=r"\text{ bags}", decimals=0,
            custom_vals=[math.ceil(tot_n_needed / bag_kg), math.ceil(tot_n_needed / (bag_kg * pct_tot / 100.0)), n_bags * 2, max(1, n_bags // 2)],
        )
        q = (
            f"A farmer needs ${req_n_per_ha}\\text{{ kg}}$ of pure nitrogen per hectare across a ${area_ha:.1f}\\text{{ ha}}$ maize field. "
            f"Fertilizer is sold in ${bag_kg}\\text{{ kg}}$ bags labelled ${a} : {b} : {c}\\;({pct_tot})$. "
            f"Calculate the minimum whole number of bags required."
        )
        exp = (
            f"Total N needed $= {req_n_per_ha} \\times {area_ha:.1f} = {tot_n_needed:.1f}\\text{{ kg}}$. "
            f"Each bag supplies ${bag_kg}\\times {pct_tot/100:.2f}\\times \\frac{{{a}}}{{{s}}} = {n_per_bag:.2f}\\text{{ kg N}}$. "
            f"Bags $= \\lceil {exact_bags:.2f} \\rceil = {n_bags}\\text{{ bags}}$."
        )
        return add_q("hard", "Agricultural Fertilizer Dosage", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_compare_bags_cost(r: random.Random) -> bool:
        a1, b1, c1 = r.randint(2, 5), r.randint(1, 4), r.randint(1, 3)
        pct1 = r.randint(24, 40)
        m1 = r.choice([40, 50])
        a2, b2, c2 = r.randint(1, 4), r.randint(2, 5), r.randint(1, 4)
        pct2 = r.randint(20, 38)
        m2 = r.choice([25, 50])
        n1 = m1 * (pct1 / 100.0) * (a1 / (a1 + b1 + c1))
        n2 = m2 * (pct2 / 100.0) * (a2 / (a2 + b2 + c2))
        diff = abs(n1 - n2)
        if diff < 0.8:
            return False
        ans, wrongs = phys_numeric_distractors(
            diff, unit=r"\text{ kg}", decimals=2,
            custom_vals=[n1, n2, n1 + n2, diff * 2.0],
        )
        q = (
            f"Compare two bags of fertilizer: Bag A is ${m1}\\text{{ kg}}$ labelled ${a1} : {b1} : {c1}\\;({pct1})$ "
            f"and Bag B is ${m2}\\text{{ kg}}$ labelled ${a2} : {b2} : {c2}\\;({pct2})$. "
            f"Calculate the difference in mass of pure nitrogen contained in the two bags."
        )
        exp = f"$m_N(\\text{{A}}) = {n1:.2f}\\text{{ kg}}$ and $m_N(\\text{{B}}) = {n2:.2f}\\text{{ kg}}$, so the difference is $|{n1:.2f} - {n2:.2f}| = {diff:.2f}\\text{{ kg}}$."
        return add_q("hard", "Comparing Fertilizer Nutrient Content", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_multistep_ostwald_ammonium(r: random.Random) -> bool:
        # Step 1: 4NH3 + 5O2 -> 4NO + 6H2O -> HNO3 (1 mol NH3 -> 1 mol HNO3) with yield Y%
        # Step 2: NH3 + HNO3 -> NH4NO3 (reacting with fresh NH3)
        m_nh3_init = round(r.uniform(34.0, 340.0), 1)
        pct_ost = r.randint(65, 92)
        n_nh3 = (m_nh3_init * 1000.0) / 17.0
        n_hno3 = n_nh3 * (pct_ost / 100.0)
        m_salt_kg = (n_hno3 * 80.0) / 1000.0
        ans, wrongs = phys_numeric_distractors(
            m_salt_kg, unit=r"\text{ kg}", decimals=2,
            custom_vals=[(n_nh3 * 80.0) / 1000.0, (n_hno3 * 63.0) / 1000.0, m_salt_kg * 0.5, m_nh3_init],
        )
        q = (
            f"In a fertilizer plant, ${m_nh3_init:.1f}\\text{{ kg}}$ of $\\text{{NH}}_3$ ($M = 17\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$) is oxidised via the Ostwald process to nitric acid ($\\text{{HNO}}_3$) "
            f"at an overall conversion yield of ${pct_ost}\\%$. All $\\text{{HNO}}_3$ produced is then completely neutralised with additional fresh ammonia "
            f"($\\text{{NH}}_3 + \\text{{HNO}}_3 \\to \\text{{NH}}_4\\text{{NO}}_3$). Calculate the mass of $\\text{{NH}}_4\\text{{NO}}_3$ ($M = 80\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$) produced."
        )
        exp = (
            f"$n(\\text{{NH}}_3) = \\frac{{{m_nh3_init*1000:.0f}}}{{17}} = {n_nh3:.1f}\\text{{ mol}} \\implies "
            f"n(\\text{{HNO}}_3) = {pct_ost}\\% \\times {n_nh3:.1f} = {n_hno3:.1f}\\text{{ mol}}$. "
            f"By 1:1 neutralisation, $m(\\text{{NH}}_4\\text{{NO}}_3) = {n_hno3:.1f} \\times 80\\text{{ g}} = {m_salt_kg:.2f}\\text{{ kg}}$."
        )
        return add_q("hard", "Multi-Step Ostwald to Nitrate Stoichiometry", q, ans, wrongs, exp, "Higher-Order Reasoning")

    builders = {
        "easy": [b_easy_npk_label, b_easy_npk_label, b_easy_npk_label, b_easy_pct_nitrogen_salt, b_easy_pct_nitrogen_salt, b_easy_processes_catalysts, b_easy_nutrients_fertilizers],
        "medium": [b_med_bag_mass, b_med_bag_mass, b_med_bag_mass, b_med_deduce_npk_pct, b_med_deduce_npk_pct, b_med_conditions_le_chat, b_med_eutrophication],
        "hard": [b_hard_industrial_stoich, b_hard_farm_dosage, b_hard_compare_bags_cost, b_hard_multistep_ostwald_ammonium],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../paper2_chemical_industry.json"))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
