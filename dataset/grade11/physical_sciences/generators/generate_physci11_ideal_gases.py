#!/usr/bin/env python3
"""
DBE CAPS Grade 11 Physical Sciences: Ideal Gases & Thermal Properties (Paper 2 Chemistry)
Generates 1,000 multi-step DBE-aligned questions with pure-SVG diagrams.
Coverage:
- Kinetic Molecular Theory (KMT) & Postulates
- Boyle's Law (P1*V1 = P2*V2, isotherms, P vs 1/V)
- Charles's Law (V1/T1 = V2/T2, absolute zero 0 K / -273 °C)
- Gay-Lussac's Law (P1/T1 = P2/T2)
- Combined Gas Law ((P1*V1)/T1 = (P2*V2)/T2)
- Ideal Gas Equation (PV = nRT, R = 8.314 J/(mol*K), molar mass M = mRT/(PV))
- Real gas deviations at high pressure & low temperature
Diagram Engines:
- gas_law_graph (boyle_pv, boyle_p_inv_v, charles_v_t, gay_lussac_p_t, real_gas_deviation)
- gas_syringe_rate
- dynamic_equilibrium_box
"""

import json
import math
import random

random.seed(42)

R_CONST = 8.314 # J/(mol*K)

def add_q(pool, q_dict):
    c = q_dict["correct_answer"]
    w = q_dict["wrong_answers"]
    clean_w = []
    for item in w:
        s = str(item).strip()
        if s != str(c).strip() and s not in clean_w:
            clean_w.append(s)
    extra_fallbacks = [
        "101.3 kPa", "202.6 kPa", "150.0 kPa", "25.0 dm³", "50.0 dm³",
        "273 K", "300 K", "373 K", "44.0 g·mol⁻¹", "28.0 g·mol⁻¹",
        "High pressure and low temperature", "Low pressure and high temperature",
        "Intermolecular forces become significant", "Particle volume is negligible"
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
            # Boyle's law definition
            add_q(easy, {
                "question": "Which statement correctly states Boyle's law?",
                "correct_answer": "The volume of a fixed mass of gas is inversely proportional to the pressure applied to it, provided the temperature remains constant",
                "wrong_answers": [
                    "The volume of a fixed mass of gas is directly proportional to the temperature at constant pressure",
                    "The pressure of a fixed mass of gas is directly proportional to its temperature at constant volume",
                    "Equal volumes of gases at the same temperature and pressure contain equal numbers of molecules",
                    "The product of pressure and volume is directly proportional to the absolute temperature",
                    "The rate of effusion of a gas is inversely proportional to the square root of its molar mass",
                    "The total pressure of a gas mixture equals the sum of the partial pressures"
                ],
                "explanation": "Boyle's law states that for a fixed amount of gas at constant temperature, pressure is inversely proportional to volume: P ∝ 1/V (or P₁V₁ = P₂V₂).",
                "difficulty": "easy",
                "taxonomy": "Knowledge",
                "diagram": {
                    "type": "gas_law_graph",
                    "law": "boyle_pv",
                    "title": "Boyle's Law: P vs V",
                    "x_axis": "Volume V (dm³)",
                    "y_axis": "Pressure P (kPa)"
                }
            })

        elif choice == 2:
            # Charles's law definition
            add_q(easy, {
                "question": "Which statement correctly states Charles's law?",
                "correct_answer": "The volume of a fixed mass of gas is directly proportional to its absolute temperature (in Kelvin), provided the pressure remains constant",
                "wrong_answers": [
                    "The volume of a fixed mass of gas is inversely proportional to its temperature at constant pressure",
                    "The pressure of a gas is directly proportional to its volume at constant temperature",
                    "The volume of a gas decreases linearly with temperature measured in degrees Fahrenheit",
                    "The mass of gas is directly proportional to the density of the gas at standard pressure",
                    "All gases condense into liquids at exactly zero degrees Celsius",
                    "The product of pressure and temperature remains constant for a closed system"
                ],
                "explanation": "Charles's law states that for a fixed amount of gas at constant pressure, volume is directly proportional to absolute temperature: V ∝ T (or V₁/T₁ = V₂/T₂), where T is measured in Kelvin.",
                "difficulty": "easy",
                "taxonomy": "Knowledge",
                "diagram": {
                    "type": "gas_law_graph",
                    "law": "charles_v_t",
                    "title": "Charles's Law: V vs T",
                    "x_axis": "Temperature T (°C)",
                    "y_axis": "Volume V (dm³)"
                }
            })

        elif choice == 3:
            # Gay-Lussac's (Pressure) law definition
            add_q(easy, {
                "question": "Which statement correctly states Gay-Lussac's (Amontons') law of pressure-temperature?",
                "correct_answer": "The pressure of a fixed mass of gas is directly proportional to its absolute temperature (in Kelvin), provided the volume remains constant",
                "wrong_answers": [
                    "The pressure of a fixed mass of gas is inversely proportional to its temperature at constant volume",
                    "The volume of a gas increases exponentially with pressure at constant temperature",
                    "The density of an ideal gas is independent of temperature and pressure",
                    "At constant pressure, gas molecules move with constant velocity regardless of temperature",
                    "Pressure times volume is constant only when temperature is measured in degrees Celsius",
                    "Gas pressure is determined solely by intermolecular forces of attraction"
                ],
                "explanation": "Gay-Lussac's law states that for a fixed mass of gas at constant volume, pressure is directly proportional to temperature in Kelvin: P ∝ T (or P₁/T₁ = P₂/T₂).",
                "difficulty": "easy",
                "taxonomy": "Knowledge",
                "diagram": {
                    "type": "gas_law_graph",
                    "law": "gay_lussac_p_t",
                    "title": "Gay-Lussac's Law: P vs T",
                    "x_axis": "Temperature T (K)",
                    "y_axis": "Pressure P (kPa)"
                }
            })

        elif choice == 4:
            # Postulate of KMT: Elastic collisions
            add_q(easy, {
                "question": "According to the Kinetic Molecular Theory of gases, collisions between gas molecules and container walls are described as:",
                "correct_answer": "Perfect collisions that are completely elastic, with no loss of total kinetic energy",
                "wrong_answers": [
                    "Inelastic collisions where kinetic energy is permanently lost as sound and heat",
                    "Adhesive collisions where gas molecules stick to container walls temporarily",
                    "Chemical collisions that alter the electronic configuration of colliding molecules",
                    "Frictional collisions that cause the gas to cool down spontaneously over time",
                    "Gravitational collisions governed by Newton's law of universal gravitation",
                    "Repulsive collisions that always double the velocity of the colliding particles"
                ],
                "explanation": "KMT postulates that collisions between gas particles and with the container walls are perfectly elastic; no net kinetic energy is lost during collisions at constant temperature.",
                "difficulty": "easy",
                "taxonomy": "Knowledge",
                "diagram": {
                    "type": "dynamic_equilibrium_box",
                    "reaction": "Elastic Collisions of Gas Particles"
                }
            })

        elif choice == 5:
            # Temperature and average kinetic energy
            add_q(easy, {
                "question": "In the Kinetic Molecular Theory of gases, what is absolute temperature a direct measure of?",
                "correct_answer": "The average kinetic energy of the gas particles",
                "wrong_answers": [
                    "The total potential energy stored in intramolecular covalent bonds",
                    "The strength of the London dispersion forces between molecules",
                    "The total number of moles of gas present in the container",
                    "The volume occupied by the individual atomic nuclei",
                    "The electric charge of the outer valence electrons",
                    "The atmospheric pressure exerted on the outside of the container"
                ],
                "explanation": "Temperature is directly proportional to the average translational kinetic energy of gas molecules: Ek_avg = (3/2)·k_B·T.",
                "difficulty": "easy",
                "taxonomy": "Knowledge",
                "diagram": {
                    "type": "gas_law_graph",
                    "law": "gay_lussac_p_t",
                    "title": "Kinetic Energy ∝ Absolute Temperature",
                    "x_axis": "Temperature T (K)",
                    "y_axis": "Average Kinetic Energy"
                }
            })

        elif choice == 6:
            # Real gas deviation conditions
            add_q(easy, {
                "question": "Under which conditions does a real gas deviate MOST significantly from ideal gas behavior?",
                "correct_answer": "At high pressure and low temperature",
                "wrong_answers": [
                    "At low pressure and high temperature",
                    "At standard temperature and pressure (0°C, 101.3 kPa)",
                    "At very high temperature and low volume",
                    "At zero pressure and infinite temperature",
                    "When the gas is placed in an open container",
                    "Under vacuum conditions with zero collisions"
                ],
                "explanation": "Real gases deviate from ideal behavior at high pressure (particles are squeezed close together, molecular volume becomes significant) and low temperature (particles move slowly, intermolecular attractive forces become significant).",
                "difficulty": "easy",
                "taxonomy": "Comprehension",
                "diagram": {
                    "type": "gas_law_graph",
                    "law": "real_gas_deviation",
                    "title": "Deviations of Real Gases from Ideal Behavior",
                    "x_axis": "Pressure P (kPa)",
                    "y_axis": "PV / nRT"
                }
            })

        elif choice == 7:
            # Absolute Zero definition
            add_q(easy, {
                "question": "What is the physical significance of absolute zero (-273.15 °C or 0 K)?",
                "correct_answer": "The theoretical temperature at which all molecular kinetic motion ceases and the volume of an ideal gas extrapolates to zero",
                "wrong_answers": [
                    "The temperature at which liquid water freezes at standard pressure",
                    "The boiling point of liquid nitrogen under room conditions",
                    "The lowest temperature recorded naturally on the Earth's surface",
                    "The point where real gases turn into supercritical plasma",
                    "The critical temperature at which carbon dioxide liquefies",
                    "The temperature where gas pressure doubles instantaneously"
                ],
                "explanation": "Absolute zero (0 K or -273.15 °C) is the theoretical lower limit of thermodynamic temperature, where particles have minimum thermal motion and ideal gas volume would contract to zero.",
                "difficulty": "easy",
                "taxonomy": "Knowledge",
                "diagram": {
                    "type": "gas_law_graph",
                    "law": "charles_v_t",
                    "title": "Charles's Law Extrapolation to 0 K",
                    "x_axis": "Temperature T (°C)",
                    "y_axis": "Volume V (dm³)"
                }
            })

        elif choice == 8:
            # Boyle's law simple calculation: P1*V1 = P2*V2
            p1 = random.choice([100.0, 120.0, 150.0, 200.0])
            v1 = random.choice([10.0, 20.0, 30.0, 40.0])
            v2 = random.choice([5.0, 8.0, 15.0, 25.0])
            p2 = round((p1 * v1) / v2, 1)

            c_ans = f"{p2} kPa"
            w_ans = [
                f"{round(p2 * 2.0, 1)} kPa",
                f"{round(p2 / 2.0, 1)} kPa",
                f"{round(p2 + 45.0, 1)} kPa",
                f"{round(p2 - 35.0, 1)} kPa",
                f"{round(p1, 1)} kPa",
                f"{round(p2 * 1.5, 1)} kPa"
            ]

            add_q(easy, {
                "question": f"A sample of gas occupies a volume of {v1} dm³ at a pressure of {p1} kPa. If the temperature remains constant, what is the new pressure when the gas is compressed to {v2} dm³?",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Apply Boyle's law at constant temperature:\nP₁ · V₁ = P₂ · V₂\nP₂ = (P₁ · V₁) / V₂ = ({p1} · {v1}) / {v2} = {c_ans}.",
                "difficulty": "easy",
                "taxonomy": "Application",
                "diagram": {
                    "type": "gas_law_graph",
                    "law": "boyle_pv",
                    "title": f"Boyle's Compression: {v1} dm³ → {v2} dm³",
                    "x_axis": "Volume V (dm³)",
                    "y_axis": "Pressure P (kPa)"
                }
            })

        elif choice == 9:
            # Charles's law simple calculation: V1/T1 = V2/T2
            v1 = random.choice([12.0, 15.0, 20.0, 24.0])
            t1_c = random.choice([20.0, 25.0, 27.0])
            t1_k = round(t1_c + 273.15, 1)
            t2_c = random.choice([60.0, 75.0, 87.0])
            t2_k = round(t2_c + 273.15, 1)

            v2 = round((v1 * t2_k) / t1_k, 2)

            c_ans = f"{v2} dm³"
            w_ans = [
                f"{round(v1 * (t2_c / t1_c), 2)} dm³", # common error: using Celsius directly!
                f"{round(v2 * 1.5, 2)} dm³",
                f"{round(v2 * 0.7, 2)} dm³",
                f"{round(v2 + 8.5, 2)} dm³",
                f"{round(v2 - 5.2, 2)} dm³",
                f"{v1} dm³"
            ]

            add_q(easy, {
                "question": f"A balloon contains {v1} dm³ of gas at {t1_c} °C. What will its volume be if it is heated to {t2_c} °C at constant pressure?",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Convert temperatures to Kelvin:\nT₁ = {t1_c} + 273 = {int(round(t1_k))} K\nT₂ = {t2_c} + 273 = {int(round(t2_k))} K\nStep 2: Apply Charles's law:\nV₁ / T₁ = V₂ / T₂\nV₂ = (V₁ · T₂) / T₁ = ({v1} · {int(round(t2_k))}) / {int(round(t1_k))} = {c_ans}.",
                "difficulty": "easy",
                "taxonomy": "Application",
                "diagram": {
                    "type": "gas_law_graph",
                    "law": "charles_v_t",
                    "title": f"Charles Expansion: {t1_c}°C → {t2_c}°C",
                    "x_axis": "Temperature T (°C)",
                    "y_axis": "Volume V (dm³)"
                }
            })

        elif choice == 10:
            # Ideal gas equation: which gas behaves closest to ideal?
            add_q(easy, {
                "question": "Which of the following real gases behaves most like an ideal gas under identical standard conditions?",
                "correct_answer": "Helium (He)",
                "wrong_answers": [
                    "Carbon dioxide (CO₂)",
                    "Ammonia (NH₃)",
                    "Water vapour (H₂O)",
                    "Sulfur dioxide (SO₂)",
                    "Chlorine gas (Cl₂)",
                    "Hydrogen chloride (HCl)"
                ],
                "explanation": "Helium is a monatomic noble gas with an extremely small atomic radius and only very weak London dispersion forces. Therefore, it exhibits minimal particle volume and negligible intermolecular attraction, behaving closest to an ideal gas.",
                "difficulty": "easy",
                "taxonomy": "Knowledge",
                "diagram": {
                    "type": "gas_law_graph",
                    "law": "real_gas_deviation",
                    "title": "Deviation of Gases from Ideality",
                    "x_axis": "Pressure P (kPa)",
                    "y_axis": "PV / nRT"
                }
            })

    return easy[:count]

def generate_medium(count=500):
    medium = []

    while len(medium) < count:
        choice = random.randint(1, 10)

        if choice == 1:
            # Ideal Gas Equation: PV = nRT -> calculate n
            # P in kPa -> Pa, V in dm3 -> m3, T in °C -> K
            p_kpa = random.choice([100.0, 150.0, 200.0, 250.0])
            v_dm3 = random.choice([15.0, 20.0, 25.0, 30.0, 40.0])
            t_c = random.choice([20.0, 25.0, 30.0, 45.0])
            t_k = t_c + 273.15

            # n = (P * V) / (R * T)
            # P*V in kPa * dm3 = Pa * m3 = Joules!
            n_mol = round((p_kpa * 1e3 * v_dm3 * 1e-3) / (R_CONST * t_k), 3)

            c_ans = f"{n_mol:.3f} mol"
            w_ans = [
                f"{n_mol * 2.0:.3f} mol",
                f"{n_mol / 2.0:.3f} mol",
                f"{round((p_kpa * v_dm3) / (R_CONST * t_c), 3):.3f} mol", # used °C
                f"{n_mol + 0.45:.3f} mol",
                f"{n_mol - 0.25:.3f} mol",
                f"{n_mol * 10.0:.3f} mol"
            ]

            add_q(medium, {
                "question": f"Calculate the number of moles of an ideal gas contained in a sealed {v_dm3} dm³ cylinder at a pressure of {p_kpa} kPa and a temperature of {t_c} °C. (R = 8.314 J·mol⁻¹·K⁻¹)",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Convert units to SI:\nP = {p_kpa} kPa = {p_kpa * 1000} Pa\nV = {v_dm3} dm³ = {v_dm3 * 0.001} m³\nT = {t_c} + 273.15 = {round(t_k, 2)} K\nStep 2: Apply PV = nRT:\nn = (P · V) / (R · T) = ({p_kpa * 1000} · {v_dm3 * 0.001}) / (8.314 · {round(t_k, 2)}) = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "dynamic_equilibrium_box",
                    "reaction": f"P = {p_kpa} kPa, V = {v_dm3} dm³, T = {t_c}°C"
                }
            })

        elif choice == 2:
            # Ideal Gas Equation: Calculate Pressure P = nRT / V
            n_mol = random.choice([0.5, 1.0, 1.5, 2.0])
            v_dm3 = random.choice([10.0, 15.0, 20.0, 25.0])
            t_c = random.choice([25.0, 50.0, 100.0])
            t_k = t_c + 273.15

            p_pa = (n_mol * R_CONST * t_k) / (v_dm3 * 1e-3)
            p_kpa = round(p_pa / 1e3, 1)

            c_ans = f"{p_kpa} kPa"
            w_ans = [
                f"{round(p_kpa * 2.0, 1)} kPa",
                f"{round(p_kpa / 2.0, 1)} kPa",
                f"{round(p_kpa + 55.0, 1)} kPa",
                f"{round(p_kpa - 40.0, 1)} kPa",
                f"{round((n_mol * R_CONST * t_c) / (v_dm3 * 1e-3) / 1e3, 1)} kPa", # used °C
                f"{round(p_kpa * 1.5, 1)} kPa"
            ]

            add_q(medium, {
                "question": f"What pressure (in kPa) will {n_mol} moles of nitrogen gas exert when confined to a {v_dm3} dm³ rigid container at {t_c} °C? (R = 8.314 J·mol⁻¹·K⁻¹)",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Convert units:\nV = {v_dm3} dm³ = {v_dm3 * 0.001} m³\nT = {t_c} + 273.15 = {round(t_k, 2)} K\nStep 2: Solve for P in PV = nRT:\nP = (n · R · T) / V = ({n_mol} · 8.314 · {round(t_k, 2)}) / ({v_dm3 * 0.001}) = {round(p_pa, 0)} Pa = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "gas_syringe_rate",
                    "gas": f"N₂ gas: {n_mol} mol at {t_c}°C"
                }
            })

        elif choice == 3:
            # Combined Gas Law: (P1*V1)/T1 = (P2*V2)/T2
            p1 = random.choice([100.0, 120.0, 150.0])
            v1 = random.choice([20.0, 30.0, 40.0])
            t1_c = 27.0
            t1_k = 300.0

            p2 = random.choice([200.0, 250.0, 300.0])
            t2_c = 127.0
            t2_k = 400.0

            # V2 = (P1 * V1 * T2) / (P2 * T1)
            v2 = round((p1 * v1 * t2_k) / (p2 * t1_k), 2)

            c_ans = f"{v2} dm³"
            w_ans = [
                f"{round((p1 * v1 * t2_c) / (p2 * t1_c), 2)} dm³", # used °C
                f"{round(v2 * 1.5, 2)} dm³",
                f"{round(v2 * 0.7, 2)} dm³",
                f"{round(v2 + 6.5, 2)} dm³",
                f"{round(v2 - 4.2, 2)} dm³",
                f"{v1} dm³"
            ]

            add_q(medium, {
                "question": f"A sample of gas occupies {v1} dm³ at {p1} kPa and {t1_c} °C. The gas is transferred to a new vessel where the pressure is increased to {p2} kPa and the temperature is raised to {t2_c} °C. Calculate the new volume occupied by the gas.",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Convert temperatures to Kelvin:\nT₁ = {t1_c} + 273 = {int(t1_k)} K\nT₂ = {t2_c} + 273 = {int(t2_k)} K\nStep 2: Apply the combined gas law:\n(P₁ · V₁) / T₁ = (P₂ · V₂) / T₂\nV₂ = (P₁ · V₁ · T₂) / (P₂ · T₁) = ({p1} · {v1} · {int(t2_k)}) / ({p2} · {int(t1_k)}) = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "gas_law_graph",
                    "law": "boyle_pv",
                    "title": "Combined Gas Law Transition",
                    "x_axis": "Volume V (dm³)",
                    "y_axis": "Pressure P (kPa)"
                }
            })

        elif choice == 4:
            # Gay-Lussac's Law: P1/T1 = P2/T2
            p1 = random.choice([150.0, 180.0, 200.0, 220.0])
            t1_c = random.choice([20.0, 25.0, 30.0])
            t1_k = t1_c + 273.15
            t2_c = random.choice([60.0, 80.0, 100.0])
            t2_k = t2_c + 273.15

            p2 = round((p1 * t2_k) / t1_k, 1)

            c_ans = f"{p2} kPa"
            w_ans = [
                f"{round(p1 * (t2_c / t1_c), 1)} kPa", # used °C
                f"{round(p2 * 1.4, 1)} kPa",
                f"{round(p2 * 0.75, 1)} kPa",
                f"{round(p2 + 35.0, 1)} kPa",
                f"{round(p2 - 25.0, 1)} kPa",
                f"{p1} kPa"
            ]

            add_q(medium, {
                "question": f"A rigid steel gas cylinder containing oxygen at {t1_c} °C registers a pressure of {p1} kPa. If the cylinder is left in direct sunlight and heats up to {t2_c} °C, what is the new pressure inside the cylinder?",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Because the cylinder is rigid, volume is constant (Gay-Lussac's law):\nConvert temperatures to Kelvin:\nT₁ = {t1_c} + 273 = {int(round(t1_k))} K\nT₂ = {t2_c} + 273 = {int(round(t2_k))} K\nP₂ = (P₁ · T₂) / T₁ = ({p1} · {int(round(t2_k))}) / {int(round(t1_k))} = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "gas_law_graph",
                    "law": "gay_lussac_p_t",
                    "title": f"Gay-Lussac Heating: {t1_c}°C → {t2_c}°C",
                    "x_axis": "Temperature T (K)",
                    "y_axis": "Pressure P (kPa)"
                }
            })

        elif choice == 5:
            # Boyle's Law: P vs 1/V graph analysis
            add_q(medium, {
                "question": "A learner plots pressure (P on the vertical axis) versus the inverse of volume (1/V on the horizontal axis) for a fixed mass of gas at constant temperature T. What does the gradient (slope) of this linear graph represent?",
                "correct_answer": "The product n·R·T (Boyle's constant k)",
                "wrong_answers": [
                    "The universal gas constant R alone",
                    "The atmospheric pressure Patm",
                    "The molar mass of the gas M",
                    "The absolute zero temperature -273 °C",
                    "The density of the gas at standard pressure",
                    "The acceleration due to gravity g"
                ],
                "explanation": "From the ideal gas equation: P = (nRT) · (1/V). When P is plotted against (1/V), the relationship is of the form y = m·x, where the gradient m = n·R·T (Boyle's proportionality constant k).",
                "difficulty": "medium",
                "taxonomy": "Analysis",
                "diagram": {
                    "type": "gas_law_graph",
                    "law": "boyle_p_inv_v",
                    "title": "Boyle's Law: Linear P vs 1/V",
                    "x_axis": "1 / V (dm⁻³)",
                    "y_axis": "Pressure P (kPa)"
                }
            })

        elif choice == 6:
            # Molar Mass from Ideal Gas Law: M = mRT / (PV)
            m_g = random.choice([2.50, 3.20, 4.40, 5.80])
            p_kpa = 101.3
            v_dm3 = random.choice([1.80, 2.20, 2.50, 3.00])
            t_c = 25.0
            t_k = 298.15

            # M = (m * R * T) / (P * V)
            # m in g, P in kPa, V in dm3: (m * R * T) / (P_kpa * V_dm3) directly gives g/mol!
            M_val = round((m_g * R_CONST * t_k) / (p_kpa * v_dm3), 1)

            c_ans = f"{M_val} g·mol⁻¹"
            w_ans = [
                f"{round(M_val * 1.5, 1)} g·mol⁻¹",
                f"{round(M_val * 0.65, 1)} g·mol⁻¹",
                f"{round(M_val + 14.0, 1)} g·mol⁻¹",
                f"{round(M_val - 12.0, 1)} g·mol⁻¹",
                f"{round(m_g * 22.4, 1)} g·mol⁻¹",
                f"{round(M_val * 2.0, 1)} g·mol⁻¹"
            ]

            add_q(medium, {
                "question": f"A {m_g} g sample of an unknown volatile liquid is vaporized inside a syringe. The vapour occupies a volume of {v_dm3} dm³ at {p_kpa} kPa and {t_c} °C. Calculate the molar mass of the substance. (R = 8.314 J·mol⁻¹·K⁻¹)",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Convert units to SI: P = 101.3 × 10³ Pa, V = {v_dm3} × 10⁻³ m³, T = 298.15 K, m = {m_g} g\nStep 2: Use PV = (m/M)RT ⇒ M = (m · R · T) / (P · V)\nM = ({m_g} · 8.314 · 298.15) / (101.3 × 10³ · {v_dm3} × 10⁻³) = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "gas_syringe_rate",
                    "gas": f"Vapour: {m_g}g in {v_dm3} dm³"
                }
            })

        elif choice == 7:
            # Gas Density calculation: rho = m/V = (P*M) / (RT)
            # CO2: M = 44.01 g/mol
            p_kpa = random.choice([101.3, 150.0, 200.0])
            t_c = 25.0
            t_k = 298.15
            M_co2 = 44.01 # g/mol

            # rho = (P_Pa * M_kg/mol) / (R * T) in kg/m3 or g/dm3 (1 kg/m3 = 1 g/dm3)
            # rho = (P_kpa * 1000 * 44.01 * 0.001) / (8.314 * 298.15) = (P_kpa * 44.01) / (8.314 * 298.15)
            rho = round((p_kpa * M_co2) / (R_CONST * t_k), 2)

            c_ans = f"{rho} g·dm⁻³"
            w_ans = [
                f"{round(rho * 1.5, 2)} g·dm⁻³",
                f"{round(rho * 0.65, 2)} g·dm⁻³",
                f"{round(rho + 1.25, 2)} g·dm⁻³",
                f"{round(rho - 0.85, 2)} g·dm⁻³",
                f"{round(M_co2 / 22.4, 2)} g·dm⁻³", # at STP
                f"{round(rho * 2.0, 2)} g·dm⁻³"
            ]

            add_q(medium, {
                "question": f"Calculate the density (in g·dm⁻³) of carbon dioxide gas (CO₂, M = 44.01 g·mol⁻¹) at a pressure of {p_kpa} kPa and a temperature of {t_c} °C. (R = 8.314 J·mol⁻¹·K⁻¹)",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"From the ideal gas equation: PV = (m/M)RT\nDensity ρ = m / V = (P · M) / (R · T)\nConvert units: P = {p_kpa} × 10³ Pa, M = 0.04401 kg·mol⁻¹, T = {t_k} K\nρ = ({p_kpa * 1000} · 0.04401) / (8.314 · {t_k}) = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "dynamic_equilibrium_box",
                    "reaction": f"CO₂ gas density at {p_kpa} kPa, {t_c}°C"
                }
            })

        elif choice == 8:
            # Volume change when pressure doubles and temperature halves
            add_q(medium, {
                "question": "A fixed mass of an ideal gas initially occupies volume V. What will the new volume be if the absolute temperature is halved and the pressure is doubled simultaneously?",
                "correct_answer": "The new volume will be 1/4 of the original volume (V / 4)",
                "wrong_answers": [
                    "The new volume will remain unchanged (V)",
                    "The new volume will be 1/2 of the original volume (V / 2)",
                    "The new volume will double (2V)",
                    "The new volume will quadruple (4V)",
                    "The new volume will be 1/8 of the original volume (V / 8)",
                    "The new volume depends on the molar mass of the gas"
                ],
                "explanation": "From the combined gas law: V₂ = V₁ · (P₁ / P₂) · (T₂ / T₁)\nGiven P₂ = 2P₁ and T₂ = T₁ / 2:\nV₂ = V₁ · (1/2) · (1/2) = V₁ / 4.",
                "difficulty": "medium",
                "taxonomy": "Comprehension",
                "diagram": {
                    "type": "gas_law_graph",
                    "law": "boyle_pv",
                    "title": "Simultaneous P & T Changes",
                    "x_axis": "Volume V (dm³)",
                    "y_axis": "Pressure P (kPa)"
                }
            })

        elif choice == 9:
            # Graph identification: Isotherm curve
            add_q(medium, {
                "question": "A graph of pressure (P) versus volume (V) for a fixed mass of gas at constant temperature produces a smooth curve called an:",
                "correct_answer": "Isotherm (rectangular hyperbola)",
                "wrong_answers": [
                    "Isobar (horizontal straight line)",
                    "Isochore (vertical straight line)",
                    "Adiabat (exponential decay)",
                    "Parabola passing through the origin",
                    "Ellipse centered at STP",
                    "Linear regression line"
                ],
                "explanation": "A curve on a P-V diagram representing a process occurring at constant temperature is called an isotherm. Because P · V = constant, it forms a rectangular hyperbola.",
                "difficulty": "medium",
                "taxonomy": "Knowledge",
                "diagram": {
                    "type": "gas_law_graph",
                    "law": "boyle_pv",
                    "title": "Boyle's Isotherm (T = const)",
                    "x_axis": "Volume V (dm³)",
                    "y_axis": "Pressure P (kPa)"
                }
            })

        elif choice == 10:
            # Real Gas: Van der Waals correction factors
            add_q(medium, {
                "question": "In the Van der Waals equation for real gases, what physical corrections are made to the ideal gas law PV = nRT?",
                "correct_answer": "A correction factor (a·n²/V²) is added to pressure for intermolecular attractions, and (n·b) is subtracted from volume for the finite volume of particles",
                "wrong_answers": [
                    "A correction factor is added to temperature for the speed of light",
                    "Volume is doubled to account for empty vacuum space between molecules",
                    "Pressure is divided by Avogadro's number to get single particle collision force",
                    "Temperature is converted from Kelvin to Celsius for real chemical reactions",
                    "The gas constant R is multiplied by the molar mass of the gas",
                    "No corrections are needed because all gases behave ideally at room temperature"
                ],
                "explanation": "Real gas molecules possess finite volume (taking up space, hence V_eff = V - nb) and exert intermolecular attractions on each other (reducing wall collision force, hence P_eff = P + an²/V²).",
                "difficulty": "medium",
                "taxonomy": "Comprehension",
                "diagram": {
                    "type": "gas_law_graph",
                    "law": "real_gas_deviation",
                    "title": "Real Gas Corrections (Van der Waals)",
                    "x_axis": "Pressure P (kPa)",
                    "y_axis": "PV / nRT"
                }
            })

    return medium[:count]

def generate_hard(count=200):
    hard = []

    while len(hard) < count:
        choice = random.randint(1, 6)

        if choice == 1:
            # Multi-step: Gas mixture with Dalton's law of partial pressures and PV = nRT
            # 2 gases in a container: n1 mol N2 + n2 mol O2
            n_n2 = random.choice([0.6, 0.8, 1.0, 1.2])
            n_o2 = random.choice([0.2, 0.3, 0.4, 0.5])
            n_tot = round(n_n2 + n_o2, 2)
            v_dm3 = random.choice([10.0, 15.0, 20.0])
            t_c = 25.0
            t_k = 298.15

            p_tot_pa = (n_tot * R_CONST * t_k) / (v_dm3 * 1e-3)
            p_tot_kpa = round(p_tot_pa / 1e3, 1)

            # Partial pressure of N2: P_N2 = (n_N2 / n_tot) * P_tot
            p_n2_kpa = round((n_n2 / n_tot) * p_tot_kpa, 1)
            p_o2_kpa = round(p_tot_kpa - p_n2_kpa, 1)

            c_ans = f"P_tot = {p_tot_kpa} kPa (P(N₂) = {p_n2_kpa} kPa, P(O₂) = {p_o2_kpa} kPa)"
            w_ans = [
                f"P_tot = {round(p_tot_kpa * 1.5, 1)} kPa (P(N₂) = {round(p_n2_kpa * 1.5, 1)} kPa)",
                f"P_tot = {round(p_tot_kpa * 0.7, 1)} kPa (P(N₂) = {round(p_n2_kpa * 0.7, 1)} kPa)",
                f"P_tot = {p_n2_kpa} kPa (only N₂ exerts pressure)",
                f"P_tot = {round(p_tot_kpa + 50.0, 1)} kPa",
                f"P_tot = {round(p_tot_kpa - 35.0, 1)} kPa",
                f"P_tot = {round(p_tot_kpa * 2.0, 1)} kPa"
            ]

            add_q(hard, {
                "question": f"A gas mixture containing {n_n2} mol of N₂ and {n_o2} mol of O₂ is sealed in a {v_dm3} dm³ container at {t_c} °C. Calculate the total pressure and the partial pressure exerted by each gas. (R = 8.314 J·mol⁻¹·K⁻¹)",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Total moles = {n_n2} + {n_o2} = {n_tot} mol\nStep 2: Total pressure from PV = n_tot·RT:\nP_tot = ({n_tot} · 8.314 · 298.15) / ({v_dm3} × 10⁻³) = {p_tot_kpa} kPa\nStep 3: Dalton's law of partial pressures:\nP(N₂) = (n(N₂) / n_tot) · P_tot = ({n_n2} / {n_tot}) · {p_tot_kpa} = {p_n2_kpa} kPa\nP(O₂) = P_tot - P(N₂) = {p_o2_kpa} kPa.",
                "difficulty": "hard",
                "taxonomy": "Analysis",
                "diagram": {
                    "type": "dynamic_equilibrium_box",
                    "reaction": f"Mixture: {n_n2} mol N₂ + {n_o2} mol O₂"
                }
            })

        elif choice == 2:
            # Multi-step: Gas reaction stoichiometry at non-STP conditions using PV = nRT
            # Mg(s) + 2HCl(aq) -> MgCl2(aq) + H2(g)
            m_mg = random.choice([1.215, 2.431, 3.646])
            n_mg = m_mg / 24.31
            n_h2 = n_mg
            p_kpa = random.choice([95.0, 100.0, 105.0])
            t_c = random.choice([20.0, 25.0, 30.0])
            t_k = t_c + 273.15

            # V = nRT / P (m3 -> dm3)
            v_m3 = (n_h2 * R_CONST * t_k) / (p_kpa * 1e3)
            v_dm3 = round(v_m3 * 1e3, 2)

            c_ans = f"{v_dm3} dm³"
            w_ans = [
                f"{round(n_h2 * 22.4, 2)} dm³ (STP volume, incorrect)",
                f"{round(v_dm3 * 1.5, 2)} dm³",
                f"{round(v_dm3 * 0.65, 2)} dm³",
                f"{round(v_dm3 + 1.8, 2)} dm³",
                f"{round(v_dm3 - 1.2, 2)} dm³",
                f"{round(m_mg * 2.0, 2)} dm³"
            ]

            add_q(hard, {
                "question": f"A chemist reacts {m_mg} g of pure magnesium ribbon with excess hydrochloric acid:\nMg(s) + 2HCl(aq) → MgCl₂(aq) + H₂(g)\nThe hydrogen gas produced is collected in a gas syringe at an ambient temperature of {t_c} °C and atmospheric pressure of {p_kpa} kPa. Calculate the volume of H₂ gas collected. (M(Mg) = 24.31 g·mol⁻¹, R = 8.314 J·mol⁻¹·K⁻¹)",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Calculate moles of Mg reacted: n(Mg) = {m_mg} / 24.31 = {round(n_mg, 4)} mol\nStep 2: Mole ratio Mg : H₂ = 1 : 1, so n(H₂) = {round(n_h2, 4)} mol\nStep 3: Calculate volume at non-STP conditions using V = nRT / P:\nV = ({round(n_h2, 4)} · 8.314 · {round(t_k, 2)}) / ({p_kpa} × 10³) = {round(v_m3, 5)} m³ = {c_ans}.",
                "difficulty": "hard",
                "taxonomy": "Analysis",
                "diagram": {
                    "type": "gas_syringe_rate",
                    "gas": f"H₂ collected at {p_kpa} kPa, {t_c}°C"
                }
            })

        elif choice == 3:
            # Multi-step: Connecting two flasks with stopcock opened
            # Flask A: V_A, P_A; Flask B: V_B, P_B (both at same T)
            # P_final * (V_A + V_B) = P_A * V_A + P_B * V_B
            v_a = random.choice([2.0, 3.0, 4.0])
            p_a = random.choice([150.0, 200.0, 250.0])
            v_b = random.choice([3.0, 4.0, 5.0])
            p_b = random.choice([300.0, 350.0, 400.0])

            v_tot = v_a + v_b
            p_final = round(((p_a * v_a) + (p_b * v_b)) / v_tot, 1)

            c_ans = f"{p_final} kPa"
            w_ans = [
                f"{round(p_a + p_b, 1)} kPa",
                f"{round((p_a + p_b) / 2.0, 1)} kPa",
                f"{round(p_final * 1.4, 1)} kPa",
                f"{round(p_final * 0.7, 1)} kPa",
                f"{round(p_final + 35.0, 1)} kPa",
                f"{round(p_final - 28.0, 1)} kPa"
            ]

            add_q(hard, {
                "question": f"Two rigid glass bulbs are connected by a valve of negligible volume. Bulb A has a volume of {v_a} dm³ and contains helium at {p_a} kPa. Bulb B has a volume of {v_b} dm³ and contains argon at {p_b} kPa. When the valve is opened and the gases mix at constant temperature, what is the final pressure of the mixture?",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Using Boyle's law for the total system (total P·V is conserved at constant temperature):\nP_final · V_total = P_A · V_A + P_B · V_B\nV_total = {v_a} + {v_b} = {v_tot} dm³\nP_final = ({p_a} · {v_a} + {p_b} · {v_b}) / {v_tot} = ({p_a * v_a} + {p_b * v_b}) / {v_tot} = {c_ans}.",
                "difficulty": "hard",
                "taxonomy": "Analysis",
                "diagram": {
                    "type": "dynamic_equilibrium_box",
                    "reaction": f"Bulb A ({v_a} dm³) + Bulb B ({v_b} dm³)"
                }
            })

        elif choice == 4:
            # Multi-step: Temperature required to double volume and triple pressure
            # P2 = 3*P1, V2 = 2*V1 => T2 = (P2*V2 / P1*V1) * T1 = 6 * T1
            t1_c = random.choice([25.0, 27.0, 50.0])
            t1_k = round(t1_c + 273.15, 1)
            t2_k = round(6.0 * t1_k, 1)
            t2_c = round(t2_k - 273.15, 1)

            c_ans = f"{t2_c} °C ({int(t2_k)} K)"
            w_ans = [
                f"{round(6.0 * t1_c, 1)} °C (multiplied Celsius directly)",
                f"{round(t2_c * 1.5, 1)} °C",
                f"{round(t2_c * 0.65, 1)} °C",
                f"{round(t2_c + 150.0, 1)} °C",
                f"{round(t2_c - 120.0, 1)} °C",
                f"{round(2.0 * t1_k, 1)} K"
            ]

            add_q(hard, {
                "question": f"A sample of gas is initially at {t1_c} °C. To what temperature (in °C) must the gas be heated so that its volume doubles (V₂ = 2V₁) and its pressure triples (P₂ = 3P₁) simultaneously?",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Convert initial temperature to Kelvin: T₁ = {t1_c} + 273.15 = {t1_k} K\nStep 2: From combined gas law: (P₁ · V₁) / T₁ = (P₂ · V₂) / T₂\nT₂ = T₁ · (P₂ / P₁) · (V₂ / V₁) = {t1_k} · 3 · 2 = 6 · {t1_k} = {t2_k} K\nStep 3: Convert back to Celsius: T₂ = {t2_k} - 273.15 = {c_ans}.",
                "difficulty": "hard",
                "taxonomy": "Analysis",
                "diagram": {
                    "type": "gas_law_graph",
                    "law": "charles_v_t",
                    "title": "Combined Law: Volume ×2, Pressure ×3",
                    "x_axis": "Temperature T (°C)",
                    "y_axis": "Volume V (dm³)"
                }
            })

        elif choice == 5:
            # Multi-step: Leaking cylinder / escaped mass of gas
            # Rigid cylinder volume V at T. P drops from P1 to P2. Calculate mass of gas escaped.
            v_dm3 = random.choice([25.0, 30.0, 40.0, 50.0])
            p1_kpa = random.choice([800.0, 1000.0, 1200.0])
            p2_kpa = random.choice([300.0, 400.0, 500.0])
            molar_mass = 32.00 # Oxygen gas O2
            t_k = 293.15 # 20 °C

            delta_p_pa = (p1_kpa - p2_kpa) * 1e3
            v_m3 = v_dm3 * 1e-3
            # delta_n = delta_P * V / (R * T)
            delta_n = (delta_p_pa * v_m3) / (R_CONST * t_k)
            escaped_mass_g = round(delta_n * molar_mass, 1)

            c_ans = f"{escaped_mass_g} g of O₂"
            w_ans = [
                f"{round(escaped_mass_g * 1.5, 1)} g of O₂",
                f"{round(escaped_mass_g * 0.65, 1)} g of O₂",
                f"{round(escaped_mass_g + 25.0, 1)} g of O₂",
                f"{round(escaped_mass_g - 18.0, 1)} g of O₂",
                f"{round(delta_n, 2)} g of O₂ (reported in moles instead of grams)",
                f"{round(escaped_mass_g * 2.0, 1)} g of O₂"
            ]

            add_q(hard, {
                "question": f"A rigid {v_dm3} dm³ tank contains oxygen gas (O₂, M = 32.00 g·mol⁻¹) at {p1_kpa} kPa and 20 °C. Due to a faulty valve, oxygen leaks out until the pressure falls to {p2_kpa} kPa at the same temperature. What mass of oxygen gas has escaped? (R = 8.314 J·mol⁻¹·K⁻¹)",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Volume and temperature remain constant. Pressure change ΔP = {p1_kpa} - {p2_kpa} = {p1_kpa - p2_kpa} kPa = {delta_p_pa} Pa.\nStep 2: Moles of escaped gas: Δn = (ΔP · V) / (R · T) = ({delta_p_pa} · {v_m3}) / (8.314 · 293.15) = {round(delta_n, 3)} mol\nStep 3: Mass of escaped gas: m = Δn · M = {round(delta_n, 3)} · 32.00 = {c_ans}.",
                "difficulty": "hard",
                "taxonomy": "Analysis",
                "diagram": {
                    "type": "gas_syringe_rate",
                    "gas": f"Tank leakage: {p1_kpa} kPa → {p2_kpa} kPa"
                }
            })

        elif choice == 6:
            # Multi-step: Compressibility factor Z = PV / nRT
            # If Z < 1, attractive forces dominate; if Z > 1, particle volume dominates
            scenario = random.choice([
                {"Z": 0.82, "interp": "Z < 1: Intermolecular attractive forces dominate, causing gas to be more compressible than an ideal gas"},
                {"Z": 1.28, "interp": "Z > 1: Molecular volume dominates, making gas less compressible than an ideal gas"},
                {"Z": 0.74, "interp": "Z < 1: Intermolecular attractive forces dominate, causing gas to be more compressible than an ideal gas"},
                {"Z": 1.45, "interp": "Z > 1: Molecular volume dominates, making gas less compressible than an ideal gas"}
            ])

            c_ans = scenario["interp"]
            w_ans = [
                "The gas is behaving as a perfectly ideal gas with zero intermolecular forces",
                "Z < 1 indicates that the gas particles have zero kinetic energy at absolute zero",
                "Z > 1 indicates that the gas has undergone spontaneous nuclear fusion",
                "Compressibility factor is independent of pressure and reflects only atmospheric temperature",
                "The gas has completely condensed into a crystalline solid",
                "The number of moles has tripled due to chemical dissociation"
            ]

            add_q(hard, {
                "question": f"At high pressure, a gas sample exhibits a compressibility factor of Z = (PV / nRT) = {scenario['Z']}. What does this value indicate regarding the intermolecular behavior of the real gas compared to an ideal gas?",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"The compressibility factor Z = PV / (nRT) measures deviation from ideality:\n- For an ideal gas, Z = 1.0\n- If Z < 1, intermolecular attractive forces dominate, pulling molecules together and making the measured volume smaller than ideal.\n- If Z > 1, the finite repulsive volume of the particles dominates, making the gas less compressible than ideal.",
                "difficulty": "hard",
                "taxonomy": "Analysis",
                "diagram": {
                    "type": "gas_law_graph",
                    "law": "real_gas_deviation",
                    "title": f"Compressibility Factor Z = {scenario['Z']}",
                    "x_axis": "Pressure P (kPa)",
                    "y_axis": "PV / nRT"
                }
            })

    return hard[:count]

def main():
    print("Generating Grade 11 Physical Sciences: Ideal Gases & Thermal Properties (Chemistry P2)...")
    easy = generate_easy(300)
    print(f"Ideal Gases Easy created: {len(easy)}")
    medium = generate_medium(500)
    print(f"Ideal Gases Medium created: {len(medium)}")
    hard = generate_hard(200)
    print(f"Ideal Gases Hard created: {len(hard)}")

    all_questions = easy + medium + hard
    random.shuffle(all_questions)

    # Assign IDs
    for idx, q in enumerate(all_questions, 1):
        q["id"] = f"g11_p2_gas_{idx:04d}"

    out_path = "/data/data/com.termux/files/home/quiz-/dataset/grade11/physical_sciences/paper2_physci11_ideal_gases.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(all_questions, f, indent=2, ensure_ascii=False)

    print(f"SUCCESS: {out_path} generated with {len(all_questions)} questions.")

if __name__ == "__main__":
    main()
