#!/usr/bin/env python3
"""
DBE CAPS Grade 11 Physical Sciences: Quantitative Chemistry (Paper 2 Chemistry)
Generates 1,000 multi-step DBE-aligned questions with pure-SVG diagrams.
Coverage:
- Mole calculations (n = m/M, n = N/NA, n = V/Vm at STP)
- Molar concentration (c = n/V = m/(M*V))
- Stoichiometric mole ratios in balanced chemical equations
- Limiting & excess reactants (identifying limiting reagent, leftover mass)
- Percentage purity and percentage yield
- Empirical and molecular formulae
- Gas collection & stoichiometry at STP
Diagram Engines:
- gas_syringe_rate
- titration_curve
- dynamic_equilibrium_box
"""

import json
import math
import random

random.seed(42)

NA = 6.022e23
VM_STP = 22.4  # dm3/mol

# Standard compounds with molar masses (g/mol)
COMPOUNDS = {
    "H2O": {"name": "water", "M": 18.02},
    "CO2": {"name": "carbon dioxide", "M": 44.01},
    "NaCl": {"name": "sodium chloride", "M": 58.44},
    "NaOH": {"name": "sodium hydroxide", "M": 40.00},
    "HCl": {"name": "hydrochloric acid", "M": 36.46},
    "H2SO4": {"name": "sulfuric acid", "M": 98.08},
    "HNO3": {"name": "nitric acid", "M": 63.01},
    "CaCO3": {"name": "calcium carbonate", "M": 100.09},
    "CaO": {"name": "calcium oxide", "M": 56.08},
    "MgCl2": {"name": "magnesium chloride", "M": 95.21},
    "Mg": {"name": "magnesium", "M": 24.31},
    "O2": {"name": "oxygen gas", "M": 32.00},
    "H2": {"name": "hydrogen gas", "M": 2.02},
    "N2": {"name": "nitrogen gas", "M": 28.02},
    "NH3": {"name": "ammonia", "M": 17.03},
    "CH4": {"name": "methane", "M": 16.04},
    "CuSO4": {"name": "copper(II) sulfate", "M": 159.61},
    "Na2CO3": {"name": "sodium carbonate", "M": 105.99},
    "KClO3": {"name": "potassium chlorate", "M": 122.55},
    "KCl": {"name": "potassium chloride", "M": 74.55}
}

def add_q(pool, q_dict):
    c = q_dict["correct_answer"]
    w = q_dict["wrong_answers"]
    clean_w = []
    for item in w:
        s = str(item).strip()
        if s != str(c).strip() and s not in clean_w:
            clean_w.append(s)
    extra_fallbacks = [
        "0.25 mol", "0.50 mol", "1.00 mol", "2.50 mol", "0.10 mol·dm⁻³",
        "0.20 mol·dm⁻³", "0.50 mol·dm⁻³", "1.50 mol·dm⁻³", "22.4 dm³",
        "11.2 dm³", "44.8 dm³", "80.0%", "75.0%", "88.5%", "65.0%",
        "Magnesium is the limiting reactant", "Oxygen is in excess",
        "6.02 × 10²³ particles", "3.01 × 10²³ particles", "1.20 × 10²⁴ particles"
    ]
    for fb in extra_fallbacks:
        if len(clean_w) >= 6:
            break
        if fb != str(c).strip() and fb not in clean_w:
            clean_w.append(fb)

    q_dict["wrong_answers"] = clean_w[:6]
    pool.append(q_dict)

def generate_easy(count=300):
    easy = []

    while len(easy) < count:
        choice = random.randint(1, 10)

        if choice == 1:
            # Definition of a Mole
            add_q(easy, {
                "question": "Which statement correctly defines a mole according to the SI system?",
                "correct_answer": "The amount of substance that contains the same number of elementary particles as there are atoms in exactly 12 grams of carbon-12 (6.02 × 10²³ particles)",
                "wrong_answers": [
                    "The mass of 1 dm³ of any gaseous substance at standard temperature and pressure",
                    "The number of molecules present in exactly 1 gram of pure hydrogen gas",
                    "The concentration of solute present in exactly 1 litre of aqueous solution",
                    "The total number of protons and neutrons contained in a neutral atomic nucleus",
                    "The volume occupied by 1 gram of liquid water at 4°C",
                    "The electric charge carried by one Faraday of electrons"
                ],
                "explanation": "In South African CAPS, one mole is defined as the amount of matter that contains the same number of elementary particles (atoms, molecules, formula units) as there are carbon atoms in 12 g of carbon-12, equal to Avogadro's number (6.02 × 10²³).",
                "difficulty": "easy",
                "taxonomy": "Knowledge",
                "diagram": {
                    "type": "dynamic_equilibrium_box",
                    "reaction": "1 mole = 6.02 × 10²³ particles"
                }
            })

        elif choice == 2:
            # Molar gas volume at STP
            add_q(easy, {
                "question": "What is the molar volume (Vm) of ANY ideal gas at Standard Temperature and Pressure (STP: 0°C and 101.3 kPa)?",
                "correct_answer": "22.4 dm³·mol⁻¹",
                "wrong_answers": [
                    "24.0 dm³·mol⁻¹",
                    "22.4 cm³·mol⁻¹",
                    "100.0 dm³·mol⁻¹",
                    "1.0 dm³·mol⁻¹",
                    "8.314 dm³·mol⁻¹",
                    "273.15 dm³·mol⁻¹"
                ],
                "explanation": "Avogadro's law states that equal volumes of gases at the same temperature and pressure contain equal numbers of molecules. At STP (0°C, 101.3 kPa), one mole of any gas occupies exactly 22.4 dm³ (or litres).",
                "difficulty": "easy",
                "taxonomy": "Knowledge",
                "diagram": {
                    "type": "gas_syringe_rate",
                    "gas": "Gas at STP (Vm = 22.4 dm³/mol)"
                }
            })

        elif choice == 3:
            # Definition of Molar Concentration
            add_q(easy, {
                "question": "Which formula correctly represents molar concentration 'c' in terms of moles of solute 'n' and volume of solution 'V' in dm³?",
                "correct_answer": "c = n / V (measured in mol·dm⁻³)",
                "wrong_answers": [
                    "c = n · V (measured in mol·dm³)",
                    "c = V / n (measured in dm³·mol⁻¹)",
                    "c = m · M / V (measured in g·mol·dm⁻³)",
                    "c = n / m (measured in mol·kg⁻¹)",
                    "c = V / m (measured in dm³·g⁻¹)",
                    "c = n · M · V (measured in g·dm³)"
                ],
                "explanation": "Molar concentration (molarity) is the amount of solute per unit volume of solution: c = n / V, with units mol·dm⁻³ (where 1 dm³ = 1 000 cm³ = 1 L).",
                "difficulty": "easy",
                "taxonomy": "Knowledge",
                "diagram": {
                    "type": "titration_curve",
                    "eq_vol": 25,
                    "eq_ph": "7.0",
                    "show_eq_values": False
                }
            })

        elif choice == 4:
            # Standard Solution definition
            add_q(easy, {
                "question": "What is a 'standard solution' in analytical chemistry?",
                "correct_answer": "A solution whose concentration is precisely known",
                "wrong_answers": [
                    "A saturated solution containing undissolved solute at equilibrium",
                    "A neutral solution with a pH of exactly 7.0 at 25°C",
                    "A solution prepared at standard temperature and pressure (STP)",
                    "A pure distilled water solution containing no dissolved ions",
                    "A dilute solution containing exactly 1% solute by mass",
                    "A buffer solution that completely resists changes in pH"
                ],
                "explanation": "A standard solution is defined in DBE CAPS as a solution of known concentration, prepared by dissolving a primary standard of known mass into a volumetric flask.",
                "difficulty": "easy",
                "taxonomy": "Knowledge",
                "diagram": {
                    "type": "titration_curve",
                    "eq_vol": 25,
                    "eq_ph": "7.0",
                    "show_eq_values": False
                }
            })

        elif choice == 5:
            # Definition of Limiting Reagent
            add_q(easy, {
                "question": "What is meant by the 'limiting reactant' (limiting reagent) in a chemical reaction?",
                "correct_answer": "The reactant that is completely consumed first, thereby determining the maximum amount of product that can be formed",
                "wrong_answers": [
                    "The reactant that has the lowest molar mass in the balanced chemical equation",
                    "The reactant that is left over in the reaction vessel when the reaction ceases",
                    "The reactant that provides the activation energy for the forward reaction",
                    "The reactant present in the greatest stoichiometric amount by mass",
                    "The solid catalyst that speeds up the reaction without being consumed",
                    "The solvent that dissolves the reactants during aqueous precipitation"
                ],
                "explanation": "The limiting reactant is the substance that is completely used up first during the reaction. Once it is exhausted, the reaction stops, limiting the theoretical yield of products.",
                "difficulty": "easy",
                "taxonomy": "Knowledge",
                "diagram": {
                    "type": "dynamic_equilibrium_box",
                    "reaction": "A + B → Products (Limiting Reactant Concept)"
                }
            })

        elif choice == 6:
            # Definition of Percentage Yield
            add_q(easy, {
                "question": "Which formula correctly calculates the percentage yield of a chemical reaction?",
                "correct_answer": "Percentage yield = (Actual yield / Theoretical yield) × 100%",
                "wrong_answers": [
                    "Percentage yield = (Theoretical yield / Actual yield) × 100%",
                    "Percentage yield = (Mass of pure substance / Total mass of sample) × 100%",
                    "Percentage yield = (Limiting reactant mass / Excess reactant mass) × 100%",
                    "Percentage yield = (Molar mass of product / Molar mass of reactant) × 100%",
                    "Percentage yield = (Actual volume / 22.4 dm³) × 100%",
                    "Percentage yield = (Moles of product / Total moles in vessel) × 100%"
                ],
                "explanation": "Percentage yield compares the actual experimental yield recovered in the laboratory to the stoichiometric theoretical yield calculated from the balanced equation: % yield = (actual / theoretical) × 100%.",
                "difficulty": "easy",
                "taxonomy": "Knowledge",
                "diagram": {
                    "type": "gas_syringe_rate",
                    "gas": "Theoretical vs Actual Yield"
                }
            })

        elif choice == 7:
            # Empirical Formula definition
            add_q(easy, {
                "question": "What is the difference between an empirical formula and a molecular formula?",
                "correct_answer": "The empirical formula gives the simplest whole-number ratio of atoms of each element in a compound, while the molecular formula gives the actual number of atoms of each element in a molecule",
                "wrong_answers": [
                    "The empirical formula gives the actual mass of the molecule, while the molecular formula gives the volume",
                    "The empirical formula applies only to gases, while the molecular formula applies only to solids",
                    "The empirical formula shows the 3D bond angles, while the molecular formula shows the structural arrangement",
                    "The empirical formula gives the percentage composition by mass, while the molecular formula gives the atomic number",
                    "The molecular formula is always smaller than the empirical formula",
                    "There is no difference; both terms denote the exact same chemical representation"
                ],
                "explanation": "An empirical formula represents the simplest whole-number atom ratio (e.g. CH for benzene), whereas the molecular formula represents the actual composition of a molecule (e.g. C₆H₆).",
                "difficulty": "easy",
                "taxonomy": "Knowledge",
                "diagram": {
                    "type": "dynamic_equilibrium_box",
                    "reaction": "Empirical vs Molecular Ratio"
                }
            })

        elif choice == 8:
            # Simple mole calculation: n = m / M
            comp_key = random.choice(["NaOH", "CaCO3", "CO2", "H2O", "CH4", "NaCl"])
            comp = COMPOUNDS[comp_key]
            n_target = random.choice([0.1, 0.2, 0.5, 1.0, 2.0, 3.0])
            m_val = round(n_target * comp["M"], 2)

            c_ans = f"{n_target} mol"
            w_ans = [
                f"{round(n_target * 2.0, 2)} mol",
                f"{round(n_target * 0.5, 2)} mol",
                f"{round(n_target + 0.35, 2)} mol",
                f"{round(n_target - 0.25, 2)} mol" if n_target > 0.3 else f"{round(n_target + 1.2, 2)} mol",
                f"{round(m_val, 1)} mol",
                f"{round(comp['M'], 1)} mol"
            ]

            add_q(easy, {
                "question": f"Calculate the number of moles in a {m_val} g sample of {comp['name']} ({comp_key}). (Molar mass = {comp['M']} g·mol⁻¹)",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Using the mole formula:\nn = m / M = {m_val} g / {comp['M']} g·mol⁻¹ = {c_ans}.",
                "difficulty": "easy",
                "taxonomy": "Comprehension",
                "diagram": {
                    "type": "dynamic_equilibrium_box",
                    "reaction": f"{m_val} g {comp_key} (M = {comp['M']} g/mol)"
                }
            })

        elif choice == 9:
            # Simple gas volume at STP: V = n * Vm
            n_mol = random.choice([0.5, 1.5, 2.0, 2.5, 3.0])
            v_val = round(n_mol * VM_STP, 2)

            c_ans = f"{v_val} dm³"
            w_ans = [
                f"{round(v_val / 2.0, 2)} dm³",
                f"{round(v_val * 2.0, 2)} dm³",
                f"{round(v_val + 11.2, 2)} dm³",
                f"{round(v_val - 5.6, 2)} dm³",
                f"{round(n_mol * 24.0, 2)} dm³",
                f"{round(n_mol, 1)} dm³"
            ]

            add_q(easy, {
                "question": f"What volume will {n_mol} moles of carbon dioxide gas (CO₂) occupy at STP? (Vm = 22.4 dm³·mol⁻¹)",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Using the molar gas volume formula at STP:\nV = n · Vm = {n_mol} mol · 22.4 dm³·mol⁻¹ = {c_ans}.",
                "difficulty": "easy",
                "taxonomy": "Comprehension",
                "diagram": {
                    "type": "gas_syringe_rate",
                    "gas": f"CO₂ gas: {v_val} dm³ at STP"
                }
            })

        elif choice == 10:
            # Simple Avogadro number calculation: N = n * NA
            n_mol = random.choice([0.5, 2.0, 3.0, 0.25])
            N_val = round(n_mol * 6.02, 2)

            c_ans = f"{N_val} × 10²³ particles"
            w_ans = [
                f"{round(N_val * 2.0, 2)} × 10²³ particles",
                f"{round(N_val / 2.0, 2)} × 10²³ particles",
                "6.02 × 10²³ particles",
                f"{round(N_val + 3.01, 2)} × 10²³ particles",
                f"{round(N_val, 2)} × 10²² particles",
                f"{round(n_mol, 2)} × 10²³ particles"
            ]

            add_q(easy, {
                "question": f"How many molecules are present in a sample containing {n_mol} moles of water (H₂O)? (NA = 6.02 × 10²³ mol⁻¹)",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Number of particles: N = n · NA = {n_mol} · (6.02 × 10²³ mol⁻¹) = {c_ans}.",
                "difficulty": "easy",
                "taxonomy": "Comprehension",
                "diagram": {
                    "type": "dynamic_equilibrium_box",
                    "reaction": f"{n_mol} mol H₂O molecules"
                }
            })

    return easy[:count]

def generate_medium(count=500):
    medium = []

    while len(medium) < count:
        choice = random.randint(1, 10)

        if choice == 1:
            # Solution concentration calculation: c = m / (M * V)
            # Solute: NaOH (M=40) or NaCl (M=58.44) or Na2CO3 (M=106)
            comp_key = random.choice(["NaOH", "NaCl", "Na2CO3"])
            comp = COMPOUNDS[comp_key]
            v_cm3 = random.choice([250, 500, 750, 1000])
            v_dm3 = v_cm3 / 1000.0
            c_target = random.choice([0.10, 0.20, 0.25, 0.50, 1.00])
            m_solute = round(c_target * comp["M"] * v_dm3, 2)

            c_ans = f"{c_target:.2f} mol·dm⁻³"
            w_ans = [
                f"{c_target * 2.0:.2f} mol·dm⁻³",
                f"{c_target / 2.0:.2f} mol·dm⁻³",
                f"{c_target * 10.0:.2f} mol·dm⁻³",
                f"{c_target * 0.1:.2f} mol·dm⁻³",
                f"{c_target + 0.35:.2f} mol·dm⁻³",
                f"{m_solute:.2f} mol·dm⁻³"
            ]

            add_q(medium, {
                "question": f"A chemist dissolves {m_solute} g of pure {comp['name']} ({comp_key}, M = {comp['M']} g·mol⁻¹) in distilled water to make exactly {v_cm3} cm³ of solution. What is the molar concentration of the solution?",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Convert volume to dm³: V = {v_cm3} cm³ / 1 000 = {v_dm3} dm³\nStep 2: Calculate moles of solute: n = m / M = {m_solute} / {comp['M']} = {round(m_solute / comp['M'], 4)} mol\nStep 3: Calculate concentration: c = n / V = {round(m_solute / comp['M'], 4)} / {v_dm3} = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "titration_curve",
                    "eq_vol": 25,
                    "eq_ph": "7.0",
                    "show_eq_values": False
                }
            })

        elif choice == 2:
            # Stoichiometry: Reaction of Magnesium with Hydrochloric Acid
            # Mg + 2HCl -> MgCl2 + H2(g)
            # Given mass of Mg, find volume of H2 at STP
            m_mg = random.choice([1.20, 2.43, 3.65, 4.86, 6.08])
            n_mg = m_mg / 24.31
            n_h2 = n_mg # 1:1 ratio
            v_h2 = round(n_h2 * VM_STP, 2)

            c_ans = f"{v_h2} dm³"
            w_ans = [
                f"{round(v_h2 * 2.0, 2)} dm³",
                f"{round(v_h2 / 2.0, 2)} dm³",
                f"{round(v_h2 + 2.5, 2)} dm³",
                f"{round(v_h2 - 1.8, 2)} dm³",
                f"{round(m_mg * VM_STP, 2)} dm³",
                f"{round(v_h2 * 1.5, 2)} dm³"
            ]

            add_q(medium, {
                "question": f"Magnesium reacts completely with excess dilute hydrochloric acid according to the balanced equation:\nMg(s) + 2HCl(aq) → MgCl₂(aq) + H₂(g)\nCalculate the volume of hydrogen gas (H₂) collected in a gas syringe at STP when {m_mg} g of magnesium ribbon is consumed. (M(Mg) = 24.31 g·mol⁻¹, Vm = 22.4 dm³·mol⁻¹)",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Moles of Mg consumed: n(Mg) = m / M = {m_mg} g / 24.31 g·mol⁻¹ = {round(n_mg, 4)} mol\nStep 2: Mole ratio from balanced equation: Mg : H₂ = 1 : 1, so n(H₂) = {round(n_h2, 4)} mol\nStep 3: Volume of H₂ at STP: V = n · Vm = {round(n_h2, 4)} · 22.4 dm³·mol⁻¹ = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "gas_syringe_rate",
                    "gas": f"H₂ gas: {v_h2} dm³"
                }
            })

        elif choice == 3:
            # Stoichiometry: Decomposition of Calcium Carbonate
            # CaCO3(s) -> CaO(s) + CO2(g)
            # Given mass of CaCO3, find mass of CaO formed
            m_caco3 = random.choice([25.0, 50.0, 75.0, 100.0, 150.0])
            n_caco3 = m_caco3 / 100.09
            n_cao = n_caco3 # 1:1 ratio
            m_cao = round(n_cao * 56.08, 2)

            c_ans = f"{m_cao} g"
            w_ans = [
                f"{round(m_cao * 1.5, 2)} g",
                f"{round(m_cao * 0.7, 2)} g",
                f"{round(m_caco3 - m_cao, 2)} g", # mass of CO2
                f"{round(m_cao + 15.0, 2)} g",
                f"{round(m_cao - 12.0, 2)} g",
                f"{round(m_caco3, 2)} g"
            ]

            add_q(medium, {
                "question": f"Calcium carbonate decomposes upon strong heating according to the equation:\nCaCO₃(s) → CaO(s) + CO₂(g)\nCalculate the theoretical mass of calcium oxide (CaO) produced when {m_caco3} g of pure CaCO₃ is completely decomposed. (M(CaCO₃) = 100.09 g·mol⁻¹, M(CaO) = 56.08 g·mol⁻¹)",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Calculate moles of CaCO₃: n = {m_caco3} / 100.09 = {round(n_caco3, 4)} mol\nStep 2: Mole ratio CaCO₃ : CaO = 1 : 1, so n(CaO) = {round(n_cao, 4)} mol\nStep 3: Theoretical mass of CaO: m = n · M = {round(n_cao, 4)} · 56.08 = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "gas_syringe_rate",
                    "gas": f"CO₂ gas evolved from {m_caco3}g CaCO₃"
                }
            })

        elif choice == 4:
            # Limiting Reagent: Haber process N2 + 3H2 -> 2NH3
            n_n2 = random.choice([2.0, 3.0, 4.0, 5.0])
            n_h2 = random.choice([3.0, 6.0, 9.0, 12.0])

            # Required H2 is 3 * n_N2
            req_h2 = 3.0 * n_n2
            if n_h2 < req_h2:
                limiting = "H₂ (hydrogen)"
                excess = "N₂ (nitrogen)"
                n_nh3 = round((n_h2 / 3.0) * 2.0, 2)
            else:
                limiting = "N₂ (nitrogen)"
                excess = "H₂ (hydrogen)"
                n_nh3 = round(n_n2 * 2.0, 2)

            c_ans = f"Limiting reactant is {limiting}, producing {n_nh3} mol NH₃"
            w_ans = [
                f"Limiting reactant is {excess}, producing {n_nh3} mol NH₃",
                f"Limiting reactant is {limiting}, producing {round(n_nh3 * 1.5, 2)} mol NH₃",
                f"Limiting reactant is {excess}, producing {round(n_nh3 * 0.7, 2)} mol NH₃",
                f"Both reactants are in exact stoichiometric ratio, producing {round(n_nh3 * 2.0, 2)} mol NH₃",
                f"Limiting reactant is {limiting}, producing {round(n_n2 + n_h2, 2)} mol NH₃",
                f"Neither reactant limits the reaction because NH₃ is in dynamic equilibrium"
            ]

            add_q(medium, {
                "question": f"In the Haber process, nitrogen and hydrogen react according to:\nN₂(g) + 3H₂(g) → 2NH₃(g)\nIf {n_n2} moles of N₂ are mixed with {n_h2} moles of H₂ in a sealed reactor, identify the limiting reactant and calculate the maximum moles of ammonia (NH₃) that can be formed.",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Check stoichiometric requirements:\nAccording to the equation, 1 mol N₂ requires 3 mol H₂.\nFor {n_n2} mol N₂, required H₂ = {n_n2} × 3 = {req_h2} mol H₂.\nAvailable H₂ = {n_h2} mol. Therefore, the limiting reactant is {limiting}.\nStep 2: Calculate NH₃ produced from limiting reactant: {n_nh3} mol.",
                "difficulty": "medium",
                "taxonomy": "Analysis",
                "diagram": {
                    "type": "dynamic_equilibrium_box",
                    "reaction": f"{n_n2} mol N₂ + {n_h2} mol H₂ → NH₃"
                }
            })

        elif choice == 5:
            # Percentage Yield calculation
            theo_mass = random.choice([40.0, 50.0, 60.0, 80.0, 100.0])
            pct = random.choice([70.0, 75.0, 80.0, 85.0, 90.0])
            actual_mass = round(theo_mass * (pct / 100.0), 2)

            c_ans = f"{pct:.1f}%"
            w_ans = [
                f"{100.0 - pct:.1f}%",
                f"{pct + 12.5:.1f}%",
                f"{pct - 15.0:.1f}%",
                f"{round((theo_mass / actual_mass) * 100.0, 1)}%",
                f"{pct * 0.8:.1f}%",
                f"{pct + 5.0:.1f}%"
            ]

            add_q(medium, {
                "question": f"In an industrial chemical synthesis, the theoretical yield of product calculated from stoichiometry is {theo_mass} g. After purifying and drying the precipitate, the actual yield obtained in the laboratory is {actual_mass} g. What is the percentage yield of the process?",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Percentage yield formula:\n% yield = (Actual yield / Theoretical yield) × 100%\n% yield = ({actual_mass} g / {theo_mass} g) × 100% = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "gas_syringe_rate",
                    "gas": f"Theoretical: {theo_mass}g | Actual: {actual_mass}g"
                }
            })

        elif choice == 6:
            # Percentage Purity calculation
            sample_mass = random.choice([15.0, 20.0, 25.0, 30.0, 50.0])
            pure_mass = round(sample_mass * random.choice([0.75, 0.80, 0.85, 0.90, 0.92]), 2)
            pct_purity = round((pure_mass / sample_mass) * 100.0, 1)

            c_ans = f"{pct_purity:.1f}%"
            w_ans = [
                f"{100.0 - pct_purity:.1f}%",
                f"{pct_purity + 6.5:.1f}%",
                f"{pct_purity - 8.2:.1f}%",
                f"{round(pure_mass, 1)}%",
                f"{pct_purity * 0.75:.1f}%",
                f"{pct_purity + 14.0:.1f}%"
            ]

            add_q(medium, {
                "question": f"An impure {sample_mass} g sample of limestone contains {pure_mass} g of pure calcium carbonate (CaCO₃). What is the percentage purity of the limestone sample?",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Percentage purity is defined as:\n% purity = (Mass of pure substance / Total mass of sample) × 100%\n% purity = ({pure_mass} g / {sample_mass} g) × 100% = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "gas_syringe_rate",
                    "gas": f"Impure CaCO₃ sample ({sample_mass}g)"
                }
            })

        elif choice == 7:
            # Empirical Formula calculation from % composition
            # Example: Hydrocarbon with 80% C, 20% H -> CH3 (M = 15) or 85.7% C, 14.3% H -> CH2
            scenario = random.choice([
                {"c_pct": 80.0, "h_pct": 20.0, "emp": "CH₃", "desc": "80.0% Carbon, 20.0% Hydrogen"},
                {"c_pct": 85.7, "h_pct": 14.3, "emp": "CH₂", "desc": "85.7% Carbon, 14.3% Hydrogen"},
                {"c_pct": 75.0, "h_pct": 25.0, "emp": "CH₄", "desc": "75.0% Carbon, 25.0% Hydrogen"},
                {"c_pct": 92.3, "h_pct": 7.7, "emp": "CH", "desc": "92.3% Carbon, 7.7% Hydrogen"}
            ])

            c_ans = scenario["emp"]
            all_formulas = ["CH", "CH₂", "CH₃", "CH₄", "C₂H₅", "C₃H₈", "C₂H₃"]
            w_ans = [f for f in all_formulas if f != c_ans][:6]

            add_q(medium, {
                "question": f"A gaseous hydrocarbon compound is analyzed and found to consist of {scenario['desc']} by mass. Determine the empirical formula of the hydrocarbon. (Ar: C = 12.01, H = 1.01)",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Assume 100 g sample: m(C) = {scenario['c_pct']} g, m(H) = {scenario['h_pct']} g\nStep 2: Convert to moles: n(C) = {scenario['c_pct']} / 12.01 = {round(scenario['c_pct'] / 12.01, 2)} mol, n(H) = {scenario['h_pct']} / 1.01 = {round(scenario['h_pct'] / 1.01, 2)} mol\nStep 3: Divide by smallest mole value to find simplest whole-number ratio ⇒ {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Analysis",
                "diagram": {
                    "type": "dynamic_equilibrium_box",
                    "reaction": f"Hydrocarbon: {scenario['desc']}"
                }
            })

        elif choice == 8:
            # Combustion of Methane: CH4 + 2O2 -> CO2 + 2H2O
            # Given volume of CH4 at STP, find volume of O2 required
            v_ch4 = random.choice([5.0, 10.0, 15.0, 20.0, 25.0])
            v_o2 = round(v_ch4 * 2.0, 1)

            c_ans = f"{v_o2} dm³"
            w_ans = [
                f"{v_ch4} dm³",
                f"{round(v_ch4 * 4.0, 1)} dm³",
                f"{round(v_ch4 / 2.0, 1)} dm³",
                f"{round(v_o2 + 5.0, 1)} dm³",
                f"{round(v_o2 - 3.5, 1)} dm³",
                f"{round(v_ch4 * 3.0, 1)} dm³"
            ]

            add_q(medium, {
                "question": f"Methane burns completely in oxygen according to the equation:\nCH₄(g) + 2O₂(g) → CO₂(g) + 2H₂O(g)\nWhat volume of pure oxygen gas (O₂) at STP is required for the complete combustion of {v_ch4} dm³ of methane?",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Gay-Lussac's law of combining volumes states that gas volumes react in simple whole-number ratios matching their stoichiometric coefficients at constant T and P.\nMole / volume ratio: CH₄ : O₂ = 1 : 2\nVolume of O₂ required = 2 · V(CH₄) = 2 · {v_ch4} dm³ = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "gas_syringe_rate",
                    "gas": f"Combustion: {v_ch4} dm³ CH₄ + O₂"
                }
            })

        elif choice == 9:
            # Titration stoichiometry: Neutralization of HCl with NaOH
            # HCl + NaOH -> NaCl + H2O (1:1)
            # ca * Va = cb * Vb
            va_cm3 = random.choice([20.0, 25.0, 30.0])
            ca_target = random.choice([0.10, 0.15, 0.20, 0.25])
            cb_val = random.choice([0.10, 0.20, 0.50])
            vb_cm3 = round((ca_target * va_cm3) / cb_val, 1)

            c_ans = f"{vb_cm3} cm³"
            w_ans = [
                f"{round(vb_cm3 * 2.0, 1)} cm³",
                f"{round(vb_cm3 / 2.0, 1)} cm³",
                f"{round(vb_cm3 + 8.5, 1)} cm³",
                f"{round(vb_cm3 - 6.2, 1)} cm³",
                f"{va_cm3} cm³",
                f"{round(vb_cm3 * 1.5, 1)} cm³"
            ]

            add_q(medium, {
                "question": f"In a titration experiment, {va_cm3} cm³ of {ca_target} mol·dm⁻³ hydrochloric acid (HCl) is neutralized by standard {cb_val} mol·dm⁻³ sodium hydroxide (NaOH) solution:\nHCl(aq) + NaOH(aq) → NaCl(aq) + H₂O(l)\nWhat volume of NaOH solution is required to reach the equivalence point?",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"From the balanced equation, mole ratio HCl : NaOH = 1 : 1.\nca · Va = cb · Vb\nVb = (ca · Va) / cb = ({ca_target} · {va_cm3}) / {cb_val} = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "titration_curve",
                    "eq_vol": vb_cm3,
                    "eq_ph": "7.0",
                    "show_eq_values": False
                }
            })

        elif choice == 10:
            # Mass of solute required to make a solution
            comp_key = random.choice(["CuSO4", "H2SO4", "NaCl", "NaOH"])
            comp = COMPOUNDS[comp_key]
            v_cm3 = random.choice([250, 500, 1000])
            c_val = random.choice([0.20, 0.25, 0.50, 1.00])
            m_needed = round(c_val * (v_cm3 / 1000.0) * comp["M"], 2)

            c_ans = f"{m_needed} g"
            w_ans = [
                f"{round(m_needed * 2.0, 2)} g",
                f"{round(m_needed / 2.0, 2)} g",
                f"{round(m_needed * 10.0, 2)} g",
                f"{round(m_needed + 12.5, 2)} g",
                f"{round(m_needed - 8.0, 2)} g",
                f"{round(comp['M'], 2)} g"
            ]

            add_q(medium, {
                "question": f"What mass of solid {comp['name']} ({comp_key}, M = {comp['M']} g·mol⁻¹) is required to prepare exactly {v_cm3} cm³ of a {c_val} mol·dm⁻³ aqueous solution?",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Using the concentration formula:\nm = c · V · M\nConvert volume: V = {v_cm3} cm³ / 1 000 = {v_cm3 / 1000.0} dm³\nm = {c_val} mol·dm⁻³ · {v_cm3 / 1000.0} dm³ · {comp['M']} g·mol⁻¹ = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "titration_curve",
                    "eq_vol": 25,
                    "eq_ph": "7.0",
                    "show_eq_values": False
                }
            })

    return medium[:count]

def generate_hard(count=200):
    hard = []

    while len(hard) < count:
        choice = random.randint(1, 6)

        if choice == 1:
            # Multi-step: Limiting reactant with excess mass calculation
            # Mg + 2HCl -> MgCl2 + H2
            # Given m(Mg) and V(HCl) at concentration c(HCl)
            m_mg = random.choice([3.00, 4.00, 5.00, 6.00])
            n_mg = m_mg / 24.31
            v_hcl_cm3 = random.choice([200, 250, 300])
            c_hcl = random.choice([1.00, 1.50, 2.00])
            n_hcl = c_hcl * (v_hcl_cm3 / 1000.0)

            # 1 Mg requires 2 HCl
            req_hcl = 2.0 * n_mg
            if n_hcl < req_hcl:
                # HCl is limiting, Mg is excess
                limiting = "HCl"
                excess_n = n_mg - (n_hcl / 2.0)
                excess_m = round(excess_n * 24.31, 2)
                c_ans = f"HCl is limiting reactant; {excess_m} g of Mg remains unreacted"
            else:
                # Mg is limiting, HCl is excess
                limiting = "Mg"
                excess_n = n_hcl - (2.0 * n_mg)
                c_ans = f"Mg is limiting reactant; {round(excess_n, 3)} mol of HCl remains unreacted"

            w_ans = [
                f"Mg is limiting reactant; 0.00 g of Mg remains (stoichiometric ratio)",
                f"HCl is limiting reactant; {round(m_mg * 0.8, 2)} g of Mg remains unreacted",
                f"Neither reactant limits the reaction as both are fully consumed",
                f"HCl is limiting reactant; {round(m_mg * 1.5, 2)} g of Mg remains unreacted",
                f"Mg is limiting reactant; 0.85 mol of HCl remains unreacted",
                f"Hydrogen gas produced acts as the limiting factor"
            ]

            add_q(hard, {
                "question": f"A student reacts {m_mg} g of magnesium ribbon with {v_hcl_cm3} cm³ of {c_hcl} mol·dm⁻³ hydrochloric acid:\nMg(s) + 2HCl(aq) → MgCl₂(aq) + H₂(g)\nIdentify the limiting reactant and calculate the quantity of the excess reactant remaining when the reaction ceases. (M(Mg) = 24.31 g·mol⁻¹)",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Calculate initial moles:\nn(Mg) = {m_mg} / 24.31 = {round(n_mg, 4)} mol\nn(HCl) = c · V = {c_hcl} · ({v_hcl_cm3}/1000) = {round(n_hcl, 4)} mol\nStep 2: Mole ratio Mg : HCl = 1 : 2. Required HCl = 2 · {round(n_mg, 4)} = {round(req_hcl, 4)} mol.\nSince available HCl ({round(n_hcl, 4)} mol) vs required ({round(req_hcl, 4)} mol), {c_ans}.",
                "difficulty": "hard",
                "taxonomy": "Analysis",
                "diagram": {
                    "type": "gas_syringe_rate",
                    "gas": f"{m_mg}g Mg + {v_hcl_cm3}cm³ HCl"
                }
            })

        elif choice == 2:
            # Multi-step: Percentage purity determination via back-titration/gas evolution
            # Impure CaCO3 reacted with excess acid, gas collected at STP
            sample_mass = random.choice([5.00, 6.00, 8.00, 10.00])
            purity_pct = random.choice([72.0, 78.0, 82.0, 85.0, 88.0])
            pure_caco3_mass = sample_mass * (purity_pct / 100.0)
            n_caco3 = pure_caco3_mass / 100.09
            v_co2_dm3 = round(n_caco3 * VM_STP, 2)

            c_ans = f"{purity_pct:.1f}% pure CaCO₃"
            w_ans = [
                f"{100.0 - purity_pct:.1f}% pure CaCO₃",
                f"{purity_pct + 11.5:.1f}% pure CaCO₃",
                f"{purity_pct - 9.4:.1f}% pure CaCO₃",
                f"{round(pure_caco3_mass, 2)}% pure CaCO₃",
                f"{purity_pct * 0.8:.1f}% pure CaCO₃",
                f"{purity_pct + 6.0:.1f}% pure CaCO₃"
            ]

            add_q(hard, {
                "question": f"A {sample_mass} g sample of impure marble chips (CaCO₃) is treated with excess hydrochloric acid:\nCaCO₃(s) + 2HCl(aq) → CaCl₂(aq) + H₂O(l) + CO₂(g)\nThe carbon dioxide gas evolved is collected in a gas syringe and occupies {v_co2_dm3} dm³ at STP. Assuming impurities do not react to produce gas, calculate the percentage purity of the marble chips. (M(CaCO₃) = 100.09 g·mol⁻¹, Vm = 22.4 dm³·mol⁻¹)",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Calculate moles of CO₂ gas collected: n(CO₂) = V / Vm = {v_co2_dm3} / 22.4 = {round(n_caco3, 4)} mol\nStep 2: Mole ratio CaCO₃ : CO₂ = 1 : 1, so n(CaCO₃ pure) = {round(n_caco3, 4)} mol\nStep 3: Mass of pure CaCO₃ = n · M = {round(n_caco3, 4)} · 100.09 = {round(pure_caco3_mass, 2)} g\nStep 4: % purity = (pure mass / sample mass) × 100% = ({round(pure_caco3_mass, 2)} / {sample_mass}) × 100% = {c_ans}.",
                "difficulty": "hard",
                "taxonomy": "Analysis",
                "diagram": {
                    "type": "gas_syringe_rate",
                    "gas": f"CO₂ collected = {v_co2_dm3} dm³ at STP"
                }
            })

        elif choice == 3:
            # Multi-step: Empirical to Molecular Formula with molar mass
            # Example: Glucose C6H12O6 (emp CH2O, M = 180.16)
            # Or Ethanoic acid C2H4O2 (emp CH2O, M = 60.05)
            # Or Benzene C6H6 (emp CH, M = 78.11)
            # Or Butane C4H10 (emp C2H5, M = 58.12)
            comp_data = random.choice([
                {"emp": "CH₂O", "emp_M": 30.03, "mol_M": 180.16, "mol_form": "C₆H₁₂O₆", "name": "Glucose"},
                {"emp": "CH₂O", "emp_M": 30.03, "mol_M": 60.05, "mol_form": "C₂H₄O₂", "name": "Ethanoic acid"},
                {"emp": "CH", "emp_M": 13.02, "mol_M": 78.11, "mol_form": "C₆H₆", "name": "Benzene"},
                {"emp": "C₂H₅", "emp_M": 29.06, "mol_M": 58.12, "mol_form": "C₄H₁₀", "name": "Butane"},
                {"emp": "NO₂", "emp_M": 46.01, "mol_M": 92.02, "mol_form": "N₂O₄", "name": "Dinitrogen tetroxide"}
            ])

            c_ans = comp_data["mol_form"]
            all_forms = ["C₆H₁₂O₆", "C₂H₄O₂", "C₃H₆O₃", "C₆H₆", "C₄H₁₀", "N₂O₄", "C₅H₁₀O₅", "C₈H₁₈"]
            w_ans = [f for f in all_forms if f != c_ans][:6]

            multiplier = int(round(comp_data["mol_M"] / comp_data["emp_M"]))

            add_q(hard, {
                "question": f"A compound has an empirical formula of {comp_data['emp']} and an experimentally determined molar mass of {comp_data['mol_M']} g·mol⁻¹. What is the molecular formula of this compound? (Atomic masses: C = 12.01, H = 1.01, O = 16.00, N = 14.01)",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Calculate the molar mass of the empirical formula ({comp_data['emp']}): M_emp = {comp_data['emp_M']} g·mol⁻¹\nStep 2: Find the ratio multiplier: n = M_molecular / M_empirical = {comp_data['mol_M']} / {comp_data['emp_M']} ≈ {multiplier}\nStep 3: Multiply the subscripts of the empirical formula by {multiplier}: ({comp_data['emp']}) × {multiplier} = {c_ans}.",
                "difficulty": "hard",
                "taxonomy": "Analysis",
                "diagram": {
                    "type": "dynamic_equilibrium_box",
                    "reaction": f"Empirical {comp_data['emp']} → Molecular {c_ans}"
                }
            })

        elif choice == 4:
            # Multi-step: Titration of diprotic acid (H2SO4 + 2NaOH -> Na2SO4 + 2H2O)
            # ca * Va / (cb * Vb) = 1 / 2  => cb = 2 * ca * Va / Vb
            va_cm3 = 25.0
            ca_val = random.choice([0.10, 0.15, 0.20])
            vb_cm3 = random.choice([18.5, 22.0, 24.0, 28.5])
            # cb = 2 * ca * Va / Vb
            cb_val = round((2.0 * ca_val * va_cm3) / vb_cm3, 3)

            c_ans = f"{cb_val:.3f} mol·dm⁻³"
            w_ans = [
                f"{cb_val / 2.0:.3f} mol·dm⁻³", # forgot 2:1 ratio
                f"{cb_val * 2.0:.3f} mol·dm⁻³",
                f"{cb_val + 0.125:.3f} mol·dm⁻³",
                f"{cb_val - 0.085:.3f} mol·dm⁻³",
                f"{ca_val:.3f} mol·dm⁻³",
                f"{cb_val * 1.5:.3f} mol·dm⁻³"
            ]

            add_q(hard, {
                "question": f"A 25.0 cm³ sample of standard {ca_val} mol·dm⁻³ sulfuric acid (H₂SO₄) is completely neutralised by {vb_cm3} cm³ of an unknown sodium hydroxide (NaOH) solution according to:\nH₂SO₄(aq) + 2NaOH(aq) → Na₂SO₄(aq) + 2H₂O(l)\nCalculate the concentration of the sodium hydroxide solution.",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Calculate moles of diprotic acid: n(H₂SO₄) = ca · Va = {ca_val} · (25.0/1000) = {round(ca_val * 0.025, 4)} mol\nStep 2: Stoichiometric ratio H₂SO₄ : NaOH = 1 : 2\nn(NaOH) = 2 · n(H₂SO₄) = 2 · {round(ca_val * 0.025, 4)} = {round(2 * ca_val * 0.025, 4)} mol\nStep 3: Concentration of NaOH: cb = n(NaOH) / Vb = {round(2 * ca_val * 0.025, 4)} / ({vb_cm3}/1000) = {c_ans}.",
                "difficulty": "hard",
                "taxonomy": "Analysis",
                "diagram": {
                    "type": "titration_curve",
                    "eq_vol": vb_cm3,
                    "eq_ph": "7.0",
                    "show_eq_values": False
                }
            })

        elif choice == 5:
            # Multi-step: Gas stoichiometry with percentage yield
            # 2KClO3(s) -> 2KCl(s) + 3O2(g)
            m_kclo3 = random.choice([12.26, 24.51, 36.77, 49.02])
            n_kclo3 = m_kclo3 / 122.55
            n_o2_theo = (n_kclo3 / 2.0) * 3.0
            v_o2_theo = n_o2_theo * VM_STP
            pct_yield = random.choice([75.0, 80.0, 85.0, 90.0])
            actual_v = round(v_o2_theo * (pct_yield / 100.0), 2)

            c_ans = f"{actual_v} dm³"
            w_ans = [
                f"{round(v_o2_theo, 2)} dm³ (theoretical 100%)",
                f"{round(actual_v * 1.5, 2)} dm³",
                f"{round(actual_v * 0.65, 2)} dm³",
                f"{round(actual_v + 3.8, 2)} dm³",
                f"{round(actual_v - 2.5, 2)} dm³",
                f"{round(m_kclo3 / 10.0, 2)} dm³"
            ]

            add_q(hard, {
                "question": f"Potassium chlorate decomposes upon heating according to:\n2KClO₃(s) → 2KCl(s) + 3O₂(g)\nIf {m_kclo3} g of pure KClO₃ is decomposed and the reaction has an experimentally determined percentage yield of {pct_yield}%, what actual volume of oxygen gas (O₂) is collected at STP? (M(KClO₃) = 122.55 g·mol⁻¹, Vm = 22.4 dm³·mol⁻¹)",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Calculate moles of KClO₃: n = {m_kclo3} / 122.55 = {round(n_kclo3, 4)} mol\nStep 2: Theoretical moles of O₂: n(O₂) = ({round(n_kclo3, 4)} / 2) × 3 = {round(n_o2_theo, 4)} mol\nStep 3: Theoretical volume at STP = {round(n_o2_theo, 4)} · 22.4 = {round(v_o2_theo, 2)} dm³\nStep 4: Actual volume = {round(v_o2_theo, 2)} dm³ × ({pct_yield} / 100) = {c_ans}.",
                "difficulty": "hard",
                "taxonomy": "Analysis",
                "diagram": {
                    "type": "gas_syringe_rate",
                    "gas": f"Actual O₂ yield = {actual_v} dm³ ({pct_yield}%)"
                }
            })

        elif choice == 6:
            # Multi-step: Dilution calculation followed by neutralisation
            # c1 * V1 = c2 * V2
            c_conc = random.choice([2.00, 3.00, 4.00, 5.00])
            v_pipette_cm3 = random.choice([10.0, 20.0, 25.0])
            v_flask_cm3 = 250.0
            c_dilute = round((c_conc * v_pipette_cm3) / v_flask_cm3, 3)

            c_ans = f"{c_dilute:.3f} mol·dm⁻³"
            w_ans = [
                f"{round(c_dilute * 10.0, 3)} mol·dm⁻³",
                f"{round(c_dilute / 2.0, 3)} mol·dm⁻³",
                f"{round(c_dilute * 2.0, 3)} mol·dm⁻³",
                f"{round(c_conc, 3)} mol·dm⁻³",
                f"{round(c_dilute + 0.15, 3)} mol·dm⁻³",
                f"{round(c_dilute * 0.5, 3)} mol·dm⁻³"
            ]

            add_q(hard, {
                "question": f"A learner pipettes {v_pipette_cm3} cm³ of concentrated {c_conc} mol·dm⁻³ stock hydrochloric acid (HCl) into a volumetric flask and adds distilled water up to the {v_flask_cm3} cm³ calibration mark. What is the concentration of the diluted solution?",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Using the dilution law (moles of solute remain constant during dilution):\nc₁ · V₁ = c₂ · V₂\nc₂ = (c₁ · V₁) / V₂ = ({c_conc} · {v_pipette_cm3}) / {v_flask_cm3} = {c_ans}.",
                "difficulty": "hard",
                "taxonomy": "Analysis",
                "diagram": {
                    "type": "titration_curve",
                    "eq_vol": 25,
                    "eq_ph": "7.0",
                    "show_eq_values": False
                }
            })

    return hard[:count]

def main():
    print("Generating Grade 11 Physical Sciences: Quantitative Chemistry (Chemistry P2)...")
    easy = generate_easy(300)
    print(f"Chem Quantitative Easy created: {len(easy)}")
    medium = generate_medium(500)
    print(f"Chem Quantitative Medium created: {len(medium)}")
    hard = generate_hard(200)
    print(f"Chem Quantitative Hard created: {len(hard)}")

    all_questions = easy + medium + hard
    random.shuffle(all_questions)

    # Assign IDs
    for idx, q in enumerate(all_questions, 1):
        q["id"] = f"g11_p2_quant_{idx:04d}"

    out_path = "/data/data/com.termux/files/home/quiz-/dataset/grade11/physical_sciences/paper2_physci11_quantitative_chem.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(all_questions, f, indent=2, ensure_ascii=False)

    print(f"SUCCESS: {out_path} generated with {len(all_questions)} questions.")

if __name__ == "__main__":
    main()
