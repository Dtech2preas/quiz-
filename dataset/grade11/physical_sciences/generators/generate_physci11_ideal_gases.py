#!/usr/bin/env python3
"""
DBE CAPS Grade 11 Physical Sciences: Ideal Gases & Thermal Properties (Paper 2 Chemistry)
Full parametric generator — Grade 12-style gatekeeper pattern.
Targets: easy=300, medium=500, hard=200  (total=1000)
"""

import json
import math
import random
import time

random.seed(11205)

R_CONST = 8.314  # J·mol⁻¹·K⁻¹

topic  = "Ideal Gases and Thermal Properties"
paper  = "paper2"
prefix = "PS11_P2_GAS"

targets     = {"easy": 300, "medium": 500, "hard": 200}
diff_counts = {"easy": 0,   "medium": 0,   "hard": 0}
seen_texts  = set()
questions   = []

def infer_diagram(subtopic, q_text):
    st = subtopic.lower()
    qt = q_text.lower()
    if "boyle" in st or "boyle" in qt:
        if "1/v" in qt:
            return {"type": "gas_law_graph", "law": "boyle_p_inv_v", "title": "Boyle's Law: P vs 1/V", "x_axis": "1/V (dm⁻³)", "y_axis": "Pressure P (kPa)"}
        return {"type": "gas_law_graph", "law": "boyle_pv", "title": "Boyle's Law: P vs V", "x_axis": "Volume V (dm³)", "y_axis": "Pressure P (kPa)"}
    if "charles" in st or "charles" in qt:
        return {"type": "gas_law_graph", "law": "charles_v_t", "title": "Charles's Law: V vs T", "x_axis": "Temperature T", "y_axis": "Volume V (dm³)"}
    if "gay-lussac" in st or "gay-lussac" in qt:
        return {"type": "gas_law_graph", "law": "gay_lussac_p_t", "title": "Gay-Lussac's Law: P vs T", "x_axis": "Temperature T (K)", "y_axis": "Pressure P (kPa)"}
    if "real gas" in st or "real gas" in qt or "deviat" in qt:
        return {"type": "gas_law_graph", "law": "real_gas_deviation", "title": "Real Gas Deviation (PV/nRT vs P)", "x_axis": "Pressure P", "y_axis": "PV/nRT"}
    return None

def add_q(diff, subtopic, q_text, correct, wrongs, explanation, cognitive=None, diagram=None):
    if diff_counts[diff] >= targets[diff]:
        return False
    q_clean = q_text.strip()
    if q_clean in seen_texts:
        return False
    corr = str(correct).strip()
    clean_wrongs = []
    w_seen = set()
    for w in wrongs:
        ws = str(w).strip()
        if ws and ws != corr and ws not in w_seen:
            w_seen.add(ws)
            clean_wrongs.append(ws)
    if len(clean_wrongs) < 6:
        return False
    seen_texts.add(q_clean)
    diff_counts[diff] += 1
    cog = cognitive or ("Knowledge" if diff == "easy" else ("Application" if diff == "medium" else "Analysis"))
    q_obj = {
        "id": f"{prefix}_{len(questions)+1:04d}",
        "topic": topic,
        "subtopic": subtopic,
        "paper": paper,
        "difficulty": diff,
        "question": q_clean,
        "correct_answer": corr,
        "wrong_answers_pool": clean_wrongs[:8],
        "explanation": explanation.strip(),
        "tags": {
            "grade": "11",
            "subject": "Physical Sciences",
            "paper": paper,
            "topic": topic,
            "subtopic": subtopic,
            "cognitive_level": cog,
            "difficulty": diff
        }
    }
    diag = diagram if diagram is not None else infer_diagram(subtopic, q_clean)
    if diag is not None:
        q_obj["diagram"] = diag
    questions.append(q_obj)
    return True


# ─────────────────────────────────────────────
#  SHARED PARAMETER POOLS
# ─────────────────────────────────────────────
PRESSURES   = [50, 75, 80, 100, 101.3, 120, 150, 200, 250, 300, 400, 500]  # kPa
VOLUMES     = [2, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50]              # dm³
TEMPS_C     = [0, 17, 25, 27, 50, 77, 100, 127, 200, 227, 300, 327]        # °C
MOLES_LIST  = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
CONTEXTS    = ["balloon", "sealed cylinder", "gas syringe",
               "weather balloon", "car tyre", "diving tank"]


# ═══════════════════════════════════════════════════════════════
#  EASY SECTION — 300 questions
# ═══════════════════════════════════════════════════════════════

def gen_easy():
    """Generate all 300 easy questions."""

    # ── 1. KMT Postulates (12 unique wordings) ──────────────────
    kmt_items = [
        ("Gas particles are in constant, rapid, random motion.",
         "Gas particles are stationary and vibrate only at their fixed lattice positions.",
         "Collisions between gas particles are perfectly elastic — no net kinetic energy is lost.",
         "Gas particles possess potential energy due to intermolecular bonds.",
         "Gas pressure arises from the weight of gas particles pressing down.",
         "Gas particles obey Ohm's law at high temperatures.",
         "Gas volume is defined solely by the mass of its constituent particles.",
         "Gas particles slow down and stop when the container is sealed.",
         "Temperature of a gas is measured by the number of collisions per minute."),
        ("Collisions between gas particles and container walls are perfectly elastic.",
         "Collisions transfer permanent kinetic energy to the container walls.",
         "Gas particles stick to container walls upon each collision.",
         "Kinetic energy is irreversibly lost as heat in every gas collision.",
         "Gas molecules bond permanently when they collide at high speeds.",
         "Gas pressure decreases with every elastic collision.",
         "Elastic collisions cause gas molecules to become charged ions.",
         "Only monatomic gases undergo elastic collisions.",
         "Collisions only occur between particles of identical molar mass."),
        ("The volume of individual gas particles is negligible compared with the total volume of the gas.",
         "Gas particles occupy a volume equal to the volume of the container.",
         "Gas particles expand to fill exactly half the container volume.",
         "The particle volume equals nRT at standard conditions.",
         "Gas particles shrink in volume as pressure increases.",
         "Volume of gas particles is proportional to their molar mass.",
         "Gas particle volume is constant regardless of temperature.",
         "Only noble gas atoms have negligible volume.",
         "Particle volume equals one mole at STP."),
        ("There are no intermolecular forces between ideal gas particles (except during instantaneous collisions).",
         "Ideal gas particles experience strong permanent dipole–dipole forces.",
         "Attractive forces between gas particles increase linearly with temperature.",
         "Intermolecular forces in an ideal gas are proportional to pressure.",
         "Hydrogen bonding between gas particles keeps them in a fixed arrangement.",
         "Ideal gas particles are always bonded in diatomic pairs.",
         "Repulsive forces between ideal gas particles cause container expansion.",
         "Van der Waals forces dominate ideal gas behaviour.",
         "Ideal gas particles have permanent magnetic attraction to the container."),
        ("The average kinetic energy of ideal gas particles is directly proportional to absolute temperature (in Kelvin).",
         "The average kinetic energy of gas particles is inversely proportional to temperature.",
         "Kinetic energy of gas particles depends on their colour and atomic number.",
         "All gas particles at the same temperature have exactly the same speed.",
         "Kinetic energy of gas particles is proportional to pressure alone.",
         "Gas particles have zero kinetic energy at room temperature.",
         "Kinetic energy of gas particles is proportional to the square of the volume.",
         "Average kinetic energy is determined by atmospheric pressure only.",
         "Kinetic energy of gas particles is a fixed constant independent of conditions."),
        ("Pressure of a gas is caused by collisions of gas particles with the walls of the container.",
         "Pressure of a gas is caused by gravity pulling gas particles downward.",
         "Gas pressure is caused by intermolecular attraction between particles.",
         "Pressure results from chemical reactions occurring on the container walls.",
         "Gas pressure is caused by the expansion of molecules due to heat.",
         "Pressure arises from photons of light hitting the container walls.",
         "Gas pressure is caused by static electric charge on the molecules.",
         "Pressure results from collisions between gas particles themselves only.",
         "Gas pressure increases when particles are removed from the container."),
        ("An ideal gas obeys all gas laws under all conditions of temperature and pressure.",
         "An ideal gas only obeys gas laws at temperatures below –100 °C.",
         "An ideal gas obeys gas laws only at pressures above 500 kPa.",
         "An ideal gas condenses to a liquid at temperatures above 300 K.",
         "Ideal gases obey gas laws only in the presence of a catalyst.",
         "An ideal gas obeys only Boyle's law, not Charles's law.",
         "An ideal gas only exists in a vacuum.",
         "Ideal gases obey gas laws only when mixed with noble gases.",
         "An ideal gas obeys special relativistic corrections at high speeds."),
        ("Gas particles in a mixture each exert their own partial pressure independently of the other gases.",
         "In a mixture, gas particles interact and their pressures cancel out.",
         "Only the heaviest gas exerts pressure in a mixture.",
         "In a gas mixture, particles share kinetic energy until all move at the same speed.",
         "Gas mixtures exert only the pressure of the most abundant gas.",
         "Partial pressure of a gas is proportional to the square of its mole fraction.",
         "Gas mixtures always condense faster than pure gases.",
         "In a mixture, gas pressure depends on the total molar mass only.",
         "Only polar molecules exert partial pressure in gas mixtures."),
    ]

    kmt_postulate_q = [
        "According to the Kinetic Molecular Theory, which statement about ideal gas particles is correct?",
        "Which of the following is a postulate of the Kinetic Molecular Theory (KMT) of ideal gases?",
        "The Kinetic Molecular Theory of gases states that:",
        "Which statement is consistent with KMT assumptions about ideal gas behaviour?",
        "Which of the following correctly describes an assumption of the Kinetic Molecular Theory?",
    ]
    subtopic_kmt = "KMT Postulates"

    for idx, (correct, *wrongs_list) in enumerate(kmt_items):
        q_stem = kmt_postulate_q[idx % len(kmt_postulate_q)]
        # pad wrongs if fewer than 8
        while len(wrongs_list) < 8:
            wrongs_list.append(f"Gas particles travel in straight lines only when pressure exceeds {100 + idx*10} kPa.")
        add_q("easy", subtopic_kmt, q_stem + f" [KMT-{idx+1}]", correct, wrongs_list[:8],
              f"KMT postulate: {correct}", "Knowledge")

    # ── 2. Law definitions / constant variable (Boyle, Charles, Gay-Lussac) ──
    law_defs = [
        # (q_text, correct, wrongs×8, explanation)
        ("Boyle's law describes the relationship between pressure and volume at constant temperature. "
         "Which mathematical expression correctly represents Boyle's law?",
         "P₁V₁ = P₂V₂ (pressure inversely proportional to volume at constant T)",
         [
             "V₁/T₁ = V₂/T₂ (volume proportional to temperature at constant P)",
             "P₁/T₁ = P₂/T₂ (pressure proportional to temperature at constant V)",
             "P₁V₁/T₁ = P₂V₂/T₂ (combined gas law)",
             "PV = nRT (ideal gas equation)",
             "P = ρgh (hydrostatic pressure formula)",
             "P ∝ T at constant V (Gay-Lussac's law)",
             "V ∝ T² at constant P (incorrect relationship)",
             "P ∝ 1/T at constant V (incorrect relationship)",
         ],
         "Boyle's law: at constant temperature, P·V = constant, so P₁V₁ = P₂V₂."),
        ("Charles's law describes the relationship between volume and temperature at constant pressure. "
         "Which expression correctly represents Charles's law?",
         "V₁/T₁ = V₂/T₂ (volume directly proportional to absolute temperature at constant P)",
         [
             "P₁V₁ = P₂V₂ (Boyle's law — constant T)",
             "P₁/T₁ = P₂/T₂ (Gay-Lussac's law — constant V)",
             "V₁·T₁ = V₂·T₂ (inverted relationship — incorrect)",
             "PV = nRT (ideal gas equation)",
             "V ∝ 1/T (inverse — incorrect for constant P)",
             "V = P·n·R (dimensionally incorrect)",
             "P₁V₁/T₁ = P₂V₂/T₂ (combined gas law)",
             "V₁/T₁² = V₂/T₂² (incorrect exponent)",
         ],
         "Charles's law: at constant pressure, V/T = constant, so V₁/T₁ = V₂/T₂ (T in Kelvin)."),
        ("Gay-Lussac's law describes the relationship between pressure and temperature at constant volume. "
         "Which expression correctly represents Gay-Lussac's law?",
         "P₁/T₁ = P₂/T₂ (pressure directly proportional to absolute temperature at constant V)",
         [
             "P₁V₁ = P₂V₂ (Boyle's law — constant T)",
             "V₁/T₁ = V₂/T₂ (Charles's law — constant P)",
             "P₁·T₁ = P₂·T₂ (inverted — incorrect)",
             "PV = nRT (ideal gas equation)",
             "P ∝ V at constant T (incorrect — Boyle says P ∝ 1/V)",
             "P = nRT/V² (incorrect formula)",
             "P₁V₁/T₁ = P₂V₂/T₂ (combined gas law)",
             "P₁/T₁² = P₂/T₂² (incorrect exponent)",
         ],
         "Gay-Lussac's law: at constant volume, P/T = constant, so P₁/T₁ = P₂/T₂ (T in Kelvin)."),
        ("In Boyle's law experiment, which variable is kept constant while observing the pressure-volume relationship?",
         "Temperature (T) — the experiment is performed isothermally",
         [
             "Volume (V) — volume is constant in Gay-Lussac's law, not Boyle's",
             "Pressure (P) — pressure is the independent variable being changed",
             "Number of moles (n) — this is kept constant in all gas law experiments",
             "Atmospheric humidity — humidity has no defined role in gas law experiments",
             "Molar mass (M) — molar mass does not change during gas law experiments",
             "The universal gas constant (R) — R is always constant",
             "Density of the gas — density changes when volume changes",
             "Gravitational acceleration (g) — irrelevant to gas law experiments",
         ],
         "Boyle's law: P ∝ 1/V at CONSTANT temperature. The variable held fixed is temperature T."),
        ("In Charles's law experiment, which variable is kept constant while volume and temperature change?",
         "Pressure (P) — the experiment is performed isobarically (at constant pressure)",
         [
             "Temperature (T) — temperature is the independent variable being changed",
             "Volume (V) — volume is what is being measured, not held constant",
             "Number of moles (n) — this is kept constant in all gas law experiments but is not the focus",
             "Density — density changes as volume changes at constant mass",
             "Atmospheric pressure only at sea level — this is not a fixed experimental variable",
             "Kinetic energy — kinetic energy changes with temperature",
             "Mean free path — mean free path changes with volume and pressure",
             "Avogadro's number — this is a universal constant, not an experimental variable",
         ],
         "Charles's law: V ∝ T at CONSTANT pressure. The variable held fixed is pressure P."),
        ("In Gay-Lussac's law experiment, which variable is kept constant while pressure and temperature change?",
         "Volume (V) — the experiment uses a rigid container (isochoric process)",
         [
             "Pressure (P) — pressure is the dependent variable being measured",
             "Temperature (T) — temperature is the independent variable being changed",
             "Molar mass (M) — molar mass is a fixed property of the gas sample",
             "Atmospheric pressure — atmospheric pressure is not controlled in a rigid container",
             "Number of collisions per second — this is a microscopic quantity, not an experimental variable",
             "Density of the gas — density changes with temperature in a rigid container",
             "Mean speed of molecules — mean speed changes with temperature",
             "Heat capacity of the gas — heat capacity is a property of the substance",
         ],
         "Gay-Lussac's law: P ∝ T at CONSTANT volume. The rigid container keeps V fixed."),
    ]

    for q_text, correct, wrongs, expl in law_defs:
        add_q("easy", "Gas Law Definitions", q_text, correct, wrongs, expl, "Knowledge")

    # ── 3. Kelvin ↔ Celsius conversion questions ─────────────────
    subtopic_conv = "Kelvin-Celsius Conversion"
    # Many temps: use TEMPS_C list
    for tc in TEMPS_C:
        tk = tc + 273
        # Convert °C → K
        wrongs_c2k = [
            f"{tc + 100} K", f"{tc - 273} K", f"{tc} K",
            f"{tc + 300} K", f"{tc + 200} K", f"{tc * 2 + 273} K",
            f"{abs(tc - 150)} K", f"{tc + 373} K",
        ]
        add_q("easy", subtopic_conv,
              f"Convert {tc} °C to Kelvin. What is the temperature in Kelvin?",
              f"{tk} K", wrongs_c2k,
              f"T(K) = T(°C) + 273\nT = {tc} + 273 = {tk} K", "Knowledge")

        # Convert K → °C
        wrongs_k2c = [
            f"{tk - 100} °C", f"{tk + 273} °C", f"{tk} °C",
            f"{tk - 373} °C", f"{tk * 2 - 273} °C", f"{tk - 200} °C",
            f"{tc + 100} °C", f"{tc - 100} °C",
        ]
        add_q("easy", subtopic_conv,
              f"Convert {tk} K to degrees Celsius. What is the temperature in °C?",
              f"{tc} °C", wrongs_k2c,
              f"T(°C) = T(K) − 273\nT = {tk} − 273 = {tc} °C", "Knowledge")

    # ── 4. STP conditions ────────────────────────────────────────
    stp_qs = [
        ("What is the standard temperature (in Kelvin) at STP (Standard Temperature and Pressure)?",
         "273 K (0 °C)",
         ["300 K (27 °C)", "298 K (25 °C)", "373 K (100 °C)", "250 K (−23 °C)",
          "310 K (37 °C)", "293 K (20 °C)", "0 K (absolute zero)", "303 K (30 °C)"],
         "STP is defined as 0 °C (273 K) and 101.3 kPa (1 atm)."),
        ("What is the standard pressure at STP (Standard Temperature and Pressure)?",
         "101.3 kPa (1 atm)",
         ["100 kPa", "0 kPa", "150 kPa", "200 kPa", "50 kPa",
          "1013 kPa", "10.13 kPa", "101.3 Pa"],
         "STP: 101.3 kPa (1 atmosphere) and 0 °C (273 K)."),
        ("At STP, what volume does exactly 1 mole of an ideal gas occupy?",
         "22.4 dm³ (22.4 L)",
         ["24.0 dm³", "1.0 dm³", "11.2 dm³", "44.8 dm³",
          "22.4 m³", "8.314 dm³", "10.0 dm³", "100.0 dm³"],
         "1 mole of ideal gas at STP (0 °C, 101.3 kPa) occupies 22.4 dm³ (22.4 L) — the molar volume."),
        ("Which temperature in Celsius corresponds exactly to Standard Temperature (STP)?",
         "0 °C",
         ["25 °C", "27 °C", "−273 °C", "100 °C",
          "20 °C", "15 °C", "37 °C", "−100 °C"],
         "Standard Temperature = 0 °C = 273 K."),
        ("Absolute zero is the lowest possible temperature. What is absolute zero in Celsius?",
         "−273 °C",
         ["0 °C", "−100 °C", "−200 °C", "−373 °C",
          "−173 °C", "273 °C", "−150 °C", "−320 °C"],
         "Absolute zero = 0 K = −273 °C. At this temperature, all molecular motion theoretically ceases."),
        ("What is absolute zero on the Kelvin scale?",
         "0 K",
         ["−273 K", "273 K", "1 K", "−273.15 K",
          "100 K", "−100 K", "373 K", "298 K"],
         "0 K is absolute zero — the theoretical lowest temperature, equivalent to −273 °C."),
    ]
    for q_text, correct, wrongs, expl in stp_qs:
        add_q("easy", "STP and Absolute Zero", q_text, correct, wrongs, expl, "Knowledge")

    # ── 5. Boyle's law: identify graph shape ────────────────────
    graph_qs = [
        ("A graph of pressure (P) versus volume (V) for a fixed mass of gas at constant temperature produces a:",
         "Rectangular hyperbola (P decreases as V increases — inverse relationship)",
         ["Straight line through the origin (direct proportionality)",
          "Parabola opening upward",
          "Straight horizontal line (isobar)",
          "Straight vertical line (isochore)",
          "Exponential growth curve",
          "Sinusoidal wave",
          "Circle centred at the origin",
          "Straight line with negative gradient through the y-intercept"],
         "Boyle's law: P ∝ 1/V at constant T, producing a rectangular hyperbola on a P-V graph."),
        ("A graph of pressure (P) versus 1/volume (1/V) for a fixed mass of gas at constant temperature produces a:",
         "Straight line through the origin (gradient = nRT = Boyle's constant)",
         ["Rectangular hyperbola",
          "Parabola",
          "Curved exponential decay",
          "Horizontal line",
          "Vertical line",
          "Circle",
          "Ellipse",
          "Sinusoidal curve"],
         "P = (nRT) × (1/V). Plotting P vs 1/V gives y = mx with gradient m = nRT — a straight line through the origin."),
        ("A graph of volume (V) versus temperature (T in Kelvin) for a fixed mass of gas at constant pressure shows a:",
         "Straight line with a positive gradient that passes through the origin when extrapolated to 0 K",
         ["Rectangular hyperbola",
          "Straight line with a negative gradient",
          "Horizontal line at constant volume",
          "Parabola opening downward",
          "Curved exponential growth",
          "Circle",
          "Vertical line at 273 K",
          "Sinusoidal curve"],
         "Charles's law: V ∝ T (K) at constant P. The V-T(K) graph is a straight line through the origin."),
        ("A graph of pressure (P) versus temperature (T in Kelvin) for a fixed mass of gas at constant volume shows a:",
         "Straight line with a positive gradient that passes through the origin when extrapolated to 0 K",
         ["Rectangular hyperbola",
          "Straight line with a negative gradient",
          "Horizontal line",
          "Parabola",
          "Curved exponential growth",
          "Circle",
          "Vertical line",
          "Sinusoidal wave"],
         "Gay-Lussac's law: P ∝ T (K) at constant V. The P-T(K) graph is a straight line through the origin."),
        ("On a pressure-volume graph for Boyle's law, which of the following correctly describes how the graph changes when the same experiment is repeated at a HIGHER temperature?",
         "A new, higher isotherm is produced — the hyperbola shifts away from the origin",
         ["The hyperbola shifts toward the origin (lower isotherm)",
          "The graph changes to a straight line",
          "The shape changes from a hyperbola to a parabola",
          "The graph remains unchanged because Boyle's law is independent of temperature",
          "The graph becomes a horizontal line",
          "The graph becomes a vertical line",
          "The graph becomes an S-shaped curve",
          "The axes interchange — pressure and volume swap"],
         "At higher T, PV = nRT gives a larger constant. The hyperbola moves further from the origin (higher isotherm)."),
    ]
    for q_text, correct, wrongs, expl in graph_qs:
        add_q("easy", "Gas Law Graphs", q_text, correct, wrongs, expl, "Knowledge")

    # ── 6. Ideal vs real gas behaviour ──────────────────────────
    ideal_qs = [
        ("Which conditions make a real gas behave MOST like an ideal gas?",
         "Low pressure and high temperature",
         ["High pressure and low temperature",
          "High pressure and high temperature",
          "Low pressure and low temperature",
          "Standard temperature and pressure (0 °C, 101.3 kPa)",
          "Very high pressure and very high temperature",
          "Any conditions — all gases are ideal",
          "Only at absolute zero (0 K)",
          "Only in a vacuum with no other gas present"],
         "At low P and high T, gas particles are far apart and move rapidly — intermolecular forces and particle volume become negligible, approaching ideal behaviour."),
        ("Under which conditions does a real gas deviate MOST significantly from ideal gas behaviour?",
         "High pressure and low temperature",
         ["Low pressure and high temperature",
          "Standard temperature and pressure",
          "Zero pressure and infinite temperature",
          "When the container is open to the atmosphere",
          "Only at absolute zero",
          "Only when mixed with noble gases",
          "When the container is a perfect sphere",
          "Only above 1000 kPa at any temperature"],
         "At high P, particles are close together (molecular volume matters). At low T, particles move slowly (intermolecular attractions dominate). Both cause deviation from ideal behaviour."),
        ("Which of the following real gases behaves MOST like an ideal gas under identical conditions?",
         "Helium (He) — monatomic, very small, almost no intermolecular forces",
         ["Carbon dioxide (CO₂) — polar molecule with significant London dispersion forces",
          "Ammonia (NH₃) — forms strong hydrogen bonds",
          "Water vapour (H₂O) — forms very strong hydrogen bonds",
          "Sulfur dioxide (SO₂) — polar molecule with strong dipole forces",
          "Chlorine gas (Cl₂) — large, polarisable molecule",
          "Hydrogen chloride (HCl) — polar molecule",
          "Methane (CH₄) — larger molecule with significant dispersion forces"],
         "He is a monatomic noble gas with an extremely small atomic radius and negligible intermolecular forces — it approximates ideal gas behaviour most closely."),
        ("Which TWO assumptions of an ideal gas are violated by real gas molecules?",
         "Real gas molecules have finite (non-zero) volume AND experience intermolecular attractions",
         ["Real gas molecules travel in curved paths AND are charged particles",
          "Real gas molecules have zero kinetic energy AND no collisions occur",
          "Real gas molecules obey Newton's first law AND are always in equilibrium",
          "Real gas molecules have infinite speed AND zero mass",
          "Real gas molecules always condense AND never expand",
          "Real gas molecules are always in liquid phase AND have no pressure",
          "Real gas molecules repel each other at all distances AND have no mass",
          "Real gas molecules absorb light AND emit radiation at all temperatures"],
         "The two main deviations of real gases: (1) particles have finite volume (ideal assumes negligible), (2) particles exert intermolecular forces (ideal assumes none)."),
        ("On a PV/(nRT) versus P graph, what value of PV/(nRT) indicates perfectly ideal gas behaviour?",
         "PV/(nRT) = 1 for all pressures",
         ["PV/(nRT) = 0",
          "PV/(nRT) = 8.314",
          "PV/(nRT) = 273",
          "PV/(nRT) = 101.3",
          "PV/(nRT) = ∞",
          "PV/(nRT) = −1",
          "PV/(nRT) = 22.4",
          "PV/(nRT) = 0.5"],
         "For an ideal gas, PV = nRT exactly, so PV/(nRT) = 1. Deviations above or below 1 indicate non-ideal behaviour."),
    ]
    for q_text, correct, wrongs, expl in ideal_qs:
        add_q("easy", "Ideal vs Real Gas Behaviour", q_text, correct, wrongs, expl, "Knowledge")

    # ── 7. Boyle's Law simple numerical (many combos) ───────────
    subtopic_boyle = "Boyle's Law Calculations"
    boyle_combos = [
        (p1, v1, v2)
        for p1 in [100.0, 120.0, 150.0, 200.0, 250.0, 300.0]
        for v1 in [10.0, 15.0, 20.0, 25.0, 30.0, 40.0]
        for v2 in [5.0, 8.0, 12.0, 18.0]
        if v2 < v1
    ]
    random.shuffle(boyle_combos)
    for p1, v1, v2 in boyle_combos:
        p2 = round((p1 * v1) / v2, 1)
        if p2 <= 0:
            continue
        ctx = random.choice(CONTEXTS)
        q = (f"A gas in a {ctx} occupies {v1} dm³ at {p1} kPa. The temperature stays constant. "
             f"What is the new pressure when the gas is compressed to {v2} dm³?")
        correct = f"{p2} kPa"
        wrongs = [
            f"{round(p2 * 2.0, 1)} kPa",
            f"{round(p2 / 2.0, 1)} kPa",
            f"{round(p2 + 50.0, 1)} kPa",
            f"{round(p2 - 30.0, 1)} kPa",
            f"{round(p1, 1)} kPa",
            f"{round(p2 * 1.5, 1)} kPa",
            f"{round((p1 * v2) / v1, 1)} kPa",
            f"{round(p2 * 0.75, 1)} kPa",
        ]
        expl = (f"Boyle's law (constant T): P₁V₁ = P₂V₂\n"
                f"P₂ = (P₁ × V₁) / V₂ = ({p1} × {v1}) / {v2} = {p2} kPa")
        add_q("easy", subtopic_boyle, q, correct, wrongs, expl, "Application")
        if diff_counts["easy"] >= targets["easy"]:
            return

    # ── 8. Charles's Law simple numerical ───────────────────────
    subtopic_charles = "Charles's Law Calculations"
    charles_combos = [
        (v1, t1c, t2c)
        for v1 in [5.0, 8.0, 10.0, 12.0, 15.0, 20.0, 25.0]
        for t1c in [0, 17, 25, 27]
        for t2c in [50, 77, 100, 127, 200, 227]
        if t2c > t1c
    ]
    random.shuffle(charles_combos)
    for v1, t1c, t2c in charles_combos:
        t1k = t1c + 273
        t2k = t2c + 273
        v2 = round((v1 * t2k) / t1k, 2)
        ctx = random.choice(CONTEXTS)
        q = (f"A {ctx} contains {v1} dm³ of gas at {t1c} °C. "
             f"The pressure remains constant. What volume will the gas occupy at {t2c} °C?")
        correct = f"{v2} dm³"
        # Common error: use Celsius directly
        wrong_celsius = round(v1 * t2c / max(t1c, 1), 2) if t1c != 0 else round(v1 * t2c / 25.0, 2)
        wrongs = [
            f"{wrong_celsius} dm³",
            f"{round(v2 * 1.5, 2)} dm³",
            f"{round(v2 * 0.7, 2)} dm³",
            f"{round(v2 + 5.0, 2)} dm³",
            f"{round(v2 - 3.0, 2)} dm³",
            f"{v1} dm³",
            f"{round(v2 * 2.0, 2)} dm³",
            f"{round(v2 / 1.4, 2)} dm³",
        ]
        expl = (f"Charles's law (constant P): V₁/T₁ = V₂/T₂ (T in Kelvin)\n"
                f"T₁ = {t1c} + 273 = {t1k} K, T₂ = {t2c} + 273 = {t2k} K\n"
                f"V₂ = V₁ × T₂/T₁ = {v1} × {t2k}/{t1k} = {v2} dm³")
        add_q("easy", subtopic_charles, q, correct, wrongs, expl, "Application")
        if diff_counts["easy"] >= targets["easy"]:
            return


# ═══════════════════════════════════════════════════════════════
#  MEDIUM SECTION — 500 questions
# ═══════════════════════════════════════════════════════════════

def gen_medium():
    """Generate all 500 medium questions."""

    # ── 1. Boyle's Law calculations (find V2 or P2) ──────────────
    subtopic_boyle = "Boyle's Law Calculations"
    boyle_params = [
        (p1, v1, p2)
        for p1 in [50.0, 75.0, 100.0, 101.3, 120.0, 150.0, 200.0, 250.0, 300.0]
        for v1 in [2.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 15.0, 20.0, 25.0, 30.0]
        for p2 in [150.0, 200.0, 250.0, 300.0, 400.0, 500.0]
        if p2 != p1 and p2 > p1
    ]
    random.shuffle(boyle_params)

    for p1, v1, p2 in boyle_params:
        v2 = round((p1 * v1) / p2, 3)
        if v2 <= 0:
            continue
        ctx = random.choice(CONTEXTS)
        q = (f"A gas in a {ctx} has a volume of {v1} dm³ at a pressure of {p1} kPa. "
             f"At constant temperature, the pressure is increased to {p2} kPa. "
             f"What is the new volume of the gas?")
        correct = f"{v2} dm³"
        wrongs = [
            f"{round((p2 * v1) / p1, 3)} dm³",
            f"{round(v2 * 2.0, 3)} dm³",
            f"{round(v2 * 0.5, 3)} dm³",
            f"{round(v2 + 2.0, 3)} dm³",
            f"{round(v2 - 1.0, 3)} dm³",
            f"{v1} dm³",
            f"{round(v2 * 1.5, 3)} dm³",
            f"{round(v2 / 1.5, 3)} dm³",
        ]
        expl = (f"Boyle's law (constant T): P₁V₁ = P₂V₂\n"
                f"V₂ = (P₁ × V₁) / P₂ = ({p1} × {v1}) / {p2} = {v2} dm³")
        add_q("medium", subtopic_boyle, q, correct, wrongs, expl, "Application")
        if diff_counts["medium"] >= targets["medium"]:
            return

    # ── 2. Charles's Law calculations (find V2 or T2) ───────────
    subtopic_charles = "Charles's Law Calculations"
    charles_params = [
        (v1, t1c, t2c)
        for v1 in [2.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 15.0, 20.0, 25.0, 30.0, 40.0, 50.0]
        for t1c in [0, 17, 25, 27, 50, 77, 100]
        for t2c in [100, 127, 200, 227, 300, 327]
        if t2c > t1c
    ]
    random.shuffle(charles_params)

    for v1, t1c, t2c in charles_params:
        t1k = t1c + 273
        t2k = t2c + 273
        v2 = round((v1 * t2k) / t1k, 3)
        ctx = random.choice(CONTEXTS)
        q = (f"A {ctx} contains {v1} dm³ of gas at {t1c} °C and constant pressure. "
             f"The gas is heated to {t2c} °C. Calculate the new volume.")
        correct = f"{v2} dm³"
        err_celsius = round(v1 * t2c / max(t1c, 1), 3) if t1c != 0 else round(v1 * 1.5, 3)
        wrongs = [
            f"{err_celsius} dm³",
            f"{round(v2 * 2.0, 3)} dm³",
            f"{round(v2 * 0.5, 3)} dm³",
            f"{round(v2 + 3.0, 3)} dm³",
            f"{round(v2 - 2.0, 3)} dm³",
            f"{v1} dm³",
            f"{round(v2 * 1.3, 3)} dm³",
            f"{round(v2 / 1.3, 3)} dm³",
        ]
        expl = (f"Charles's law (constant P): V₁/T₁ = V₂/T₂\n"
                f"Convert to K: T₁ = {t1c}+273 = {t1k} K, T₂ = {t2c}+273 = {t2k} K\n"
                f"V₂ = V₁ × T₂/T₁ = {v1} × {t2k}/{t1k} = {v2} dm³")
        add_q("medium", subtopic_charles, q, correct, wrongs, expl, "Application")
        if diff_counts["medium"] >= targets["medium"]:
            return

    # ── 3. Gay-Lussac's Law calculations ────────────────────────
    subtopic_gay = "Gay-Lussac's Law Calculations"
    gay_params = [
        (p1, t1c, t2c)
        for p1 in [50.0, 100.0, 101.3, 150.0, 200.0, 250.0, 300.0, 400.0]
        for t1c in [0, 17, 25, 27, 50, 77, 100]
        for t2c in [100, 127, 200, 227, 300, 327]
        if t2c > t1c
    ]
    random.shuffle(gay_params)

    for p1, t1c, t2c in gay_params:
        t1k = t1c + 273
        t2k = t2c + 273
        p2 = round((p1 * t2k) / t1k, 2)
        ctx = random.choice(CONTEXTS)
        q = (f"A rigid {ctx} contains gas at {t1c} °C and {p1} kPa. "
             f"The gas is heated to {t2c} °C at constant volume. "
             f"What is the new pressure inside the {ctx}?")
        correct = f"{p2} kPa"
        err_celsius = round(p1 * t2c / max(t1c, 1), 2) if t1c != 0 else round(p1 * 1.5, 2)
        wrongs = [
            f"{err_celsius} kPa",
            f"{round(p2 * 2.0, 2)} kPa",
            f"{round(p2 * 0.5, 2)} kPa",
            f"{round(p2 + 50.0, 2)} kPa",
            f"{round(p2 - 30.0, 2)} kPa",
            f"{p1} kPa",
            f"{round(p2 * 1.4, 2)} kPa",
            f"{round(p2 / 1.4, 2)} kPa",
        ]
        expl = (f"Gay-Lussac's law (constant V): P₁/T₁ = P₂/T₂\n"
                f"Convert to K: T₁ = {t1c}+273 = {t1k} K, T₂ = {t2c}+273 = {t2k} K\n"
                f"P₂ = P₁ × T₂/T₁ = {p1} × {t2k}/{t1k} = {p2} kPa")
        add_q("medium", subtopic_gay, q, correct, wrongs, expl, "Application")
        if diff_counts["medium"] >= targets["medium"]:
            return

    # ── 4. Combined Gas Law ──────────────────────────────────────
    subtopic_comb = "Combined Gas Law"
    comb_params = [
        (p1, v1, t1c, p2, t2c)
        for p1 in [100.0, 101.3, 120.0, 150.0, 200.0, 250.0]
        for v1 in [5.0, 8.0, 10.0, 15.0, 20.0, 25.0, 30.0]
        for t1c in [0, 17, 25, 27, 50]
        for p2 in [200.0, 250.0, 300.0, 400.0, 500.0]
        for t2c in [100, 127, 200, 227, 300, 327]
        if p2 != p1 and t2c != t1c
    ]
    random.shuffle(comb_params)

    for p1, v1, t1c, p2, t2c in comb_params:
        t1k = t1c + 273
        t2k = t2c + 273
        v2 = round((p1 * v1 * t2k) / (p2 * t1k), 3)
        if v2 <= 0:
            continue
        ctx = random.choice(CONTEXTS)
        q = (f"A {ctx} contains gas at initial conditions: P₁ = {p1} kPa, V₁ = {v1} dm³, T₁ = {t1c} °C. "
             f"The conditions change to P₂ = {p2} kPa and T₂ = {t2c} °C. "
             f"Calculate the new volume V₂ using the combined gas law.")
        correct = f"{v2} dm³"
        err_celsius = round((p1 * v1 * t2c) / (p2 * max(t1c, 1)), 3) if t1c != 0 else round(v2 * 1.3, 3)
        wrongs = [
            f"{err_celsius} dm³",
            f"{round(v2 * 2.0, 3)} dm³",
            f"{round(v2 * 0.5, 3)} dm³",
            f"{round(v2 + 4.0, 3)} dm³",
            f"{round(v2 - 2.0, 3)} dm³",
            f"{v1} dm³",
            f"{round(v2 * 1.5, 3)} dm³",
            f"{round(v2 / 1.5, 3)} dm³",
        ]
        expl = (f"Combined gas law: P₁V₁/T₁ = P₂V₂/T₂\n"
                f"T₁ = {t1c}+273 = {t1k} K, T₂ = {t2c}+273 = {t2k} K\n"
                f"V₂ = (P₁ × V₁ × T₂) / (P₂ × T₁) = ({p1} × {v1} × {t2k}) / ({p2} × {t1k}) = {v2} dm³")
        add_q("medium", subtopic_comb, q, correct, wrongs, expl, "Application")
        if diff_counts["medium"] >= targets["medium"]:
            return

    # ── 5. Kelvin conversion embedded in multi-step problems ─────
    subtopic_kconv = "Kelvin Conversion in Problems"
    kconv_params = [
        (tc, law)
        for tc in TEMPS_C
        for law in ["Boyle", "Charles", "Gay-Lussac", "Combined"]
    ]
    random.shuffle(kconv_params)
    for tc, law in kconv_params:
        tk = tc + 273
        q = (f"A gas law problem requires the temperature to be in Kelvin. "
             f"The initial temperature is given as {tc} °C. "
             f"What value (in Kelvin) should be used in the {law} law equation?")
        correct = f"{tk} K"
        wrongs = [
            f"{tc} K",
            f"{tc + 100} K",
            f"{tc - 273} K",
            f"{tc + 373} K",
            f"{tc * 2 + 273} K",
            f"{abs(tc + 150)} K",
            f"{tc + 200} K",
            f"{tc + 300} K",
        ]
        expl = f"Always convert °C to K using T(K) = T(°C) + 273\nT = {tc} + 273 = {tk} K"
        add_q("medium", subtopic_kconv, q, correct, wrongs, expl, "Application")
        if diff_counts["medium"] >= targets["medium"]:
            return

    # ── 6. P and V changes combined (conceptual) ─────────────────
    conceptual_qs = [
        ("A fixed mass of ideal gas has its pressure doubled and volume halved simultaneously. How does the temperature change?",
         "Temperature remains unchanged (T is constant — Boyle's law conditions P₁V₁ = P₂V₂)",
         ["Temperature doubles", "Temperature halves", "Temperature quadruples",
          "Temperature decreases to one-quarter", "Temperature increases by 273 K",
          "Temperature decreases to absolute zero", "Temperature triples",
          "Temperature increases to 600 K regardless of initial value"],
         "PV = nRT → if P×2 and V×(1/2), then PV = P₁V₁ = P₂V₂ — the product is unchanged so T is unchanged."),
        ("A fixed mass of ideal gas has its absolute temperature doubled at constant volume. What happens to the pressure?",
         "Pressure doubles (P ∝ T at constant V — Gay-Lussac's law)",
         ["Pressure halves", "Pressure remains unchanged", "Pressure quadruples",
          "Pressure decreases to one-quarter", "Pressure increases by 101.3 kPa",
          "Pressure triples", "Pressure decreases by half",
          "Pressure becomes zero at higher temperature"],
         "Gay-Lussac's law: P/T = constant at constant V. If T doubles, P doubles."),
        ("A fixed mass of ideal gas has its absolute temperature tripled at constant pressure. What happens to the volume?",
         "Volume triples (V ∝ T at constant P — Charles's law)",
         ["Volume halves", "Volume remains unchanged", "Volume increases by 273 dm³",
          "Volume decreases to one-third", "Volume doubles only",
          "Volume quadruples", "Volume becomes zero",
          "Volume increases by 22.4 dm³"],
         "Charles's law: V/T = constant at constant P. If T×3, then V×3."),
        ("A fixed mass of ideal gas is compressed to half its volume at constant temperature. What happens to the pressure?",
         "Pressure doubles (P ∝ 1/V at constant T — Boyle's law)",
         ["Pressure halves", "Pressure remains unchanged", "Pressure triples",
          "Pressure decreases to one-quarter", "Pressure increases by 50 kPa",
          "Pressure quadruples", "Pressure becomes zero",
          "Pressure increases by 101.3 kPa"],
         "Boyle's law: PV = constant at constant T. If V×(1/2), then P×2."),
        ("In a gas law experiment, a student uses temperature in degrees Celsius instead of Kelvin. This would lead to:",
         "Incorrect results, because gas law equations require absolute temperature (Kelvin)",
         ["Correct results at temperatures above 0 °C",
          "Correct results only at standard pressure",
          "Correct results when the pressure is 101.3 kPa",
          "No effect, because Celsius and Kelvin differ by only a constant",
          "Correct results only for Boyle's law",
          "Correct results for Charles's law but not Gay-Lussac's",
          "Correct results when the temperature is 27 °C",
          "Correct results for all laws above 100 °C"],
         "Gas laws require absolute temperature in Kelvin. Using °C gives incorrect ratios unless the temperature happens to be 0°C (which still gives T=0, causing a division by zero error in Charles's law)."),
        ("A gas at 27 °C is heated until its volume doubles at constant pressure. What is the final temperature in °C?",
         "327 °C (600 K)",
         ["54 °C (328 K)", "300 °C (573 K)", "600 °C (873 K)",
          "127 °C (400 K)", "27 °C (300 K)", "0 °C (273 K)",
          "227 °C (500 K)", "150 °C (423 K)"],
         "Charles's law: V₁/T₁ = V₂/T₂\nT₁ = 27+273 = 300 K, V₂ = 2V₁\nT₂ = T₁ × (V₂/V₁) = 300 × 2 = 600 K = 327 °C"),
        ("A gas at 27 °C is heated until its pressure doubles at constant volume. What is the final temperature in °C?",
         "327 °C (600 K)",
         ["54 °C", "600 °C", "127 °C", "227 °C",
          "27 °C", "0 °C", "150 °C", "300 °C"],
         "Gay-Lussac: P₁/T₁ = P₂/T₂\nT₁ = 300 K, P₂ = 2P₁ → T₂ = 600 K = 327 °C"),
        ("A gas at 127 °C (400 K) is cooled at constant pressure until its volume is one quarter of the original. What is the final temperature in °C?",
         "−173 °C (100 K)",
         ["−73 °C (200 K)", "−273 °C (0 K)", "27 °C (300 K)",
          "0 °C (273 K)", "50 °C (323 K)", "100 °C (373 K)",
          "−200 °C (73 K)", "−100 °C (173 K)"],
         "Charles's law: V₁/T₁ = V₂/T₂\nT₁ = 400 K, V₂ = V₁/4 → T₂ = 400/4 = 100 K = −173 °C"),
    ]
    for q_text, correct, wrongs, expl in conceptual_qs:
        add_q("medium", "Conceptual Gas Law", q_text, correct, wrongs, expl, "Application")
        if diff_counts["medium"] >= targets["medium"]:
            return

    # ── 7. More Boyle back-calculate P2 (find pressure) ─────────
    boyle_findP = [
        (p1, v1, v2)
        for p1 in [100.0, 101.3, 150.0, 200.0, 250.0, 300.0, 400.0, 500.0]
        for v1 in [5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 40.0, 50.0]
        for v2 in [2.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0]
        if v2 < v1
    ]
    random.shuffle(boyle_findP)
    for p1, v1, v2 in boyle_findP:
        p2 = round((p1 * v1) / v2, 2)
        ctx = random.choice(CONTEXTS)
        q = (f"Gas in a {ctx} is at {p1} kPa with volume {v1} dm³. "
             f"At constant temperature it is compressed to {v2} dm³. "
             f"What is the final pressure?")
        correct = f"{p2} kPa"
        wrongs = [
            f"{round(p2 * 1.5, 2)} kPa",
            f"{round(p2 / 1.5, 2)} kPa",
            f"{round(p2 + 60.0, 2)} kPa",
            f"{round(p2 - 40.0, 2)} kPa",
            f"{round((p1 * v2) / v1, 2)} kPa",
            f"{p1} kPa",
            f"{round(p2 * 2.0, 2)} kPa",
            f"{round(p2 / 2.0, 2)} kPa",
        ]
        expl = (f"Boyle's law: P₁V₁ = P₂V₂\n"
                f"P₂ = (P₁ × V₁)/V₂ = ({p1} × {v1})/{v2} = {p2} kPa")
        add_q("medium", subtopic_boyle, q, correct, wrongs, expl, "Application")
        if diff_counts["medium"] >= targets["medium"]:
            return

    # ── 8. Charles: find T2 ──────────────────────────────────────
    charles_findT = [
        (v1, t1c, v2_factor)
        for v1 in [5.0, 8.0, 10.0, 15.0, 20.0, 25.0]
        for t1c in [0, 25, 27, 50, 77, 100, 127]
        for v2_factor in [1.5, 2.0, 2.5, 3.0, 0.5, 0.75]
    ]
    random.shuffle(charles_findT)
    for v1, t1c, v2_factor in charles_findT:
        t1k = t1c + 273
        v2 = round(v1 * v2_factor, 2)
        t2k = round((v2 * t1k) / v1, 1)
        t2c = round(t2k - 273, 1)
        if t2k <= 0:
            continue
        ctx = random.choice(CONTEXTS)
        q = (f"A {ctx} contains {v1} dm³ of gas at {t1c} °C. "
             f"At constant pressure, the gas expands to {v2} dm³. "
             f"What is the final temperature in °C?")
        correct = f"{t2c} °C"
        wrongs = [
            f"{round(t2c * 2, 1)} °C",
            f"{round(t2c - 100, 1)} °C",
            f"{round(t2c + 100, 1)} °C",
            f"{round(t2k, 1)} °C",
            f"{t1c} °C",
            f"{round(t2c * 0.5, 1)} °C",
            f"{round(t2c - 273, 1)} °C",
            f"{round(t2c + 50, 1)} °C",
        ]
        expl = (f"Charles's law: V₁/T₁ = V₂/T₂\n"
                f"T₁ = {t1c}+273 = {t1k} K\n"
                f"T₂ = (V₂ × T₁)/V₁ = ({v2} × {t1k})/{v1} = {t2k} K = {t2c} °C")
        add_q("medium", subtopic_charles, q, correct, wrongs, expl, "Application")
        if diff_counts["medium"] >= targets["medium"]:
            return

    # ── 9. Gay-Lussac: find T2 ───────────────────────────────────
    gay_findT = [
        (p1, t1c, p2_factor)
        for p1 in [100.0, 150.0, 200.0, 250.0, 300.0, 400.0]
        for t1c in [0, 17, 25, 27, 50, 77, 100, 127]
        for p2_factor in [1.5, 2.0, 2.5, 3.0, 0.5, 0.75]
    ]
    random.shuffle(gay_findT)
    for p1, t1c, p2_factor in gay_findT:
        t1k = t1c + 273
        p2 = round(p1 * p2_factor, 2)
        t2k = round((p2 * t1k) / p1, 1)
        t2c = round(t2k - 273, 1)
        if t2k <= 0:
            continue
        ctx = random.choice(CONTEXTS)
        q = (f"A rigid {ctx} contains gas at {t1c} °C and {p1} kPa. "
             f"The pressure changes to {p2} kPa at constant volume. "
             f"What is the final temperature in °C?")
        correct = f"{t2c} °C"
        wrongs = [
            f"{round(t2c * 2, 1)} °C",
            f"{round(t2c - 100, 1)} °C",
            f"{round(t2c + 100, 1)} °C",
            f"{round(t2k, 1)} °C",
            f"{t1c} °C",
            f"{round(t2c * 0.5, 1)} °C",
            f"{round(t2c + 273, 1)} °C",
            f"{round(t2c + 50, 1)} °C",
        ]
        expl = (f"Gay-Lussac's law: P₁/T₁ = P₂/T₂\n"
                f"T₁ = {t1c}+273 = {t1k} K\n"
                f"T₂ = (P₂ × T₁)/P₁ = ({p2} × {t1k})/{p1} = {t2k} K = {t2c} °C")
        add_q("medium", subtopic_gay, q, correct, wrongs, expl, "Application")
        if diff_counts["medium"] >= targets["medium"]:
            return


# ═══════════════════════════════════════════════════════════════
#  HARD SECTION — 200 questions
# ═══════════════════════════════════════════════════════════════

def gen_hard():
    """Generate all 200 hard questions."""

    # ── 1. PV=nRT: find n ───────────────────────────────────────
    subtopic_ideal = "Ideal Gas Equation PV=nRT"
    find_n_params = [
        (p_kpa, v_dm3, tc)
        for p_kpa in [50.0, 75.0, 100.0, 101.3, 120.0, 150.0, 200.0, 250.0, 300.0, 400.0]
        for v_dm3 in [2.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 15.0, 20.0, 25.0, 30.0]
        for tc in [0, 17, 25, 27, 50, 77, 100, 127, 200, 227, 300, 327]
    ]
    random.shuffle(find_n_params)

    for p_kpa, v_dm3, tc in find_n_params:
        tk = tc + 273
        # n = PV/(RT)  — P in Pa, V in m³
        n = round((p_kpa * 1e3 * v_dm3 * 1e-3) / (R_CONST * tk), 4)
        if n <= 0:
            continue
        ctx = random.choice(CONTEXTS)
        q = (f"An ideal gas is sealed in a {ctx} with volume {v_dm3} dm³ at a pressure of "
             f"{p_kpa} kPa and temperature of {tc} °C. "
             f"Calculate the number of moles of gas present. (R = 8.314 J·mol⁻¹·K⁻¹)")
        correct = f"{n} mol"
        # error: used °C
        n_err = round((p_kpa * 1e3 * v_dm3 * 1e-3) / (R_CONST * max(tc, 1)), 4) if tc != 0 else round(n * 2, 4)
        wrongs = [
            f"{n_err} mol",
            f"{round(n * 2.0, 4)} mol",
            f"{round(n * 0.5, 4)} mol",
            f"{round(n + 0.5, 4)} mol",
            f"{round(n - 0.3, 4)} mol",
            f"{round(n * 10, 4)} mol",
            f"{round(n * 1.5, 4)} mol",
            f"{round(n / 1.5, 4)} mol",
        ]
        expl = (f"PV = nRT → n = PV/(RT)\n"
                f"Convert: P = {p_kpa}×10³ Pa, V = {v_dm3}×10⁻³ m³, T = {tc}+273 = {tk} K\n"
                f"n = ({p_kpa}×10³ × {v_dm3}×10⁻³) / (8.314 × {tk}) = {n} mol")
        add_q("hard", subtopic_ideal, q, correct, wrongs, expl, "Analysis")
        if diff_counts["hard"] >= targets["hard"]:
            return

    # ── 2. PV=nRT: find P ───────────────────────────────────────
    find_P_params = [
        (n_mol, v_dm3, tc)
        for n_mol in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
        for v_dm3 in [2.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 15.0, 20.0, 25.0]
        for tc in [0, 17, 25, 27, 50, 77, 100, 127, 200, 227, 300, 327]
    ]
    random.shuffle(find_P_params)

    for n_mol, v_dm3, tc in find_P_params:
        tk = tc + 273
        p_pa = (n_mol * R_CONST * tk) / (v_dm3 * 1e-3)
        p_kpa = round(p_pa / 1e3, 2)
        if p_kpa <= 0:
            continue
        ctx = random.choice(CONTEXTS)
        gas_names = ["nitrogen", "oxygen", "helium", "argon", "hydrogen", "methane"]
        gas = random.choice(gas_names)
        q = (f"A {ctx} with volume {v_dm3} dm³ contains {n_mol} mol of {gas} gas at {tc} °C. "
             f"Calculate the pressure inside the {ctx}. (R = 8.314 J·mol⁻¹·K⁻¹)")
        correct = f"{p_kpa} kPa"
        p_err = round((n_mol * R_CONST * max(tc, 1)) / (v_dm3 * 1e-3) / 1e3, 2) if tc != 0 else round(p_kpa * 2, 2)
        wrongs = [
            f"{p_err} kPa",
            f"{round(p_kpa * 2.0, 2)} kPa",
            f"{round(p_kpa * 0.5, 2)} kPa",
            f"{round(p_kpa + 100.0, 2)} kPa",
            f"{round(p_kpa - 50.0, 2)} kPa",
            f"{round(p_kpa * 1.5, 2)} kPa",
            f"{round(p_kpa / 1.5, 2)} kPa",
            f"{round(p_kpa * 3.0, 2)} kPa",
        ]
        expl = (f"PV = nRT → P = nRT/V\n"
                f"Convert: V = {v_dm3}×10⁻³ m³, T = {tc}+273 = {tk} K\n"
                f"P = ({n_mol} × 8.314 × {tk}) / ({v_dm3}×10⁻³) = {round(p_pa, 1)} Pa = {p_kpa} kPa")
        add_q("hard", subtopic_ideal, q, correct, wrongs, expl, "Analysis")
        if diff_counts["hard"] >= targets["hard"]:
            return

    # ── 3. PV=nRT: find V ───────────────────────────────────────
    find_V_params = [
        (n_mol, p_kpa, tc)
        for n_mol in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
        for p_kpa in [50.0, 75.0, 100.0, 101.3, 150.0, 200.0, 250.0, 300.0]
        for tc in [0, 25, 27, 50, 100, 127, 200, 227, 300, 327]
    ]
    random.shuffle(find_V_params)

    for n_mol, p_kpa, tc in find_V_params:
        tk = tc + 273
        v_m3 = (n_mol * R_CONST * tk) / (p_kpa * 1e3)
        v_dm3 = round(v_m3 * 1e3, 3)
        if v_dm3 <= 0:
            continue
        ctx = random.choice(CONTEXTS)
        q = (f"A {ctx} contains {n_mol} mol of ideal gas at {p_kpa} kPa and {tc} °C. "
             f"What volume does the gas occupy? (R = 8.314 J·mol⁻¹·K⁻¹)")
        correct = f"{v_dm3} dm³"
        v_err = round((n_mol * R_CONST * max(tc, 1)) / (p_kpa * 1e3) * 1e3, 3) if tc != 0 else round(v_dm3 * 2, 3)
        wrongs = [
            f"{v_err} dm³",
            f"{round(v_dm3 * 2.0, 3)} dm³",
            f"{round(v_dm3 * 0.5, 3)} dm³",
            f"{round(v_dm3 + 5.0, 3)} dm³",
            f"{round(v_dm3 - 2.0, 3)} dm³",
            f"{round(v_dm3 * 1.5, 3)} dm³",
            f"{round(v_dm3 / 1.5, 3)} dm³",
            f"{round(v_dm3 * 3.0, 3)} dm³",
        ]
        expl = (f"PV = nRT → V = nRT/P\n"
                f"T = {tc}+273 = {tk} K, P = {p_kpa}×10³ Pa\n"
                f"V = ({n_mol} × 8.314 × {tk}) / ({p_kpa}×10³) = {round(v_m3, 6)} m³ = {v_dm3} dm³")
        add_q("hard", subtopic_ideal, q, correct, wrongs, expl, "Analysis")
        if diff_counts["hard"] >= targets["hard"]:
            return

    # ── 4. PV=nRT: find T ───────────────────────────────────────
    find_T_params = [
        (n_mol, p_kpa, v_dm3)
        for n_mol in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
        for p_kpa in [100.0, 150.0, 200.0, 250.0, 300.0, 400.0]
        for v_dm3 in [5.0, 8.0, 10.0, 12.0, 15.0, 20.0, 25.0]
    ]
    random.shuffle(find_T_params)

    for n_mol, p_kpa, v_dm3 in find_T_params:
        tk = round((p_kpa * 1e3 * v_dm3 * 1e-3) / (n_mol * R_CONST), 2)
        tc = round(tk - 273, 2)
        if tk <= 0:
            continue
        ctx = random.choice(CONTEXTS)
        q = (f"A {ctx} with {v_dm3} dm³ of ideal gas at {p_kpa} kPa contains {n_mol} mol. "
             f"What is the temperature of the gas in °C? (R = 8.314 J·mol⁻¹·K⁻¹)")
        correct = f"{tc} °C ({tk} K)"
        wrongs = [
            f"{round(tc * 2, 2)} °C ({round(tk * 2, 2)} K)",
            f"{round(tc - 100, 2)} °C ({round(tk - 100, 2)} K)",
            f"{round(tc + 100, 2)} °C ({round(tk + 100, 2)} K)",
            f"{round(tk, 2)} °C (reported in K not °C)",
            f"{round(tc - 273, 2)} °C",
            f"{round(tc * 0.5, 2)} °C",
            f"{round(tc + 50, 2)} °C",
            f"{round(tc - 50, 2)} °C",
        ]
        expl = (f"PV = nRT → T = PV/(nR)\n"
                f"T = ({p_kpa}×10³ × {v_dm3}×10⁻³) / ({n_mol} × 8.314) = {tk} K = {tc} °C")
        add_q("hard", subtopic_ideal, q, correct, wrongs, expl, "Analysis")
        if diff_counts["hard"] >= targets["hard"]:
            return

    # ── 5. Molar mass from PV=nRT: M = mRT/(PV) ─────────────────
    subtopic_molar = "Molar Mass from PV=nRT"
    molar_mass_known = [
        ("CO₂", 44.01), ("O₂", 32.00), ("N₂", 28.02), ("He", 4.00),
        ("Ne", 20.18), ("Ar", 39.95), ("CH₄", 16.04), ("SO₂", 64.07),
        ("NH₃", 17.03), ("H₂S", 34.09), ("Cl₂", 70.90), ("HCl", 36.46),
    ]
    molar_params = [
        (gas_name, M_known, m_g, p_kpa, tc)
        for (gas_name, M_known) in molar_mass_known
        for m_g in [1.0, 2.0, 3.0, 4.0, 5.0, 8.0, 10.0]
        for p_kpa in [100.0, 101.3, 150.0, 200.0]
        for tc in [0, 25, 27, 100, 127, 200]
    ]
    random.shuffle(molar_params)

    for gas_name, M_known, m_g, p_kpa, tc in molar_params:
        tk = tc + 273
        # n = m/M; PV = nRT → V = nRT/P
        n_mol = m_g / M_known
        v_m3 = (n_mol * R_CONST * tk) / (p_kpa * 1e3)
        v_dm3 = round(v_m3 * 1e3, 3)
        if v_dm3 <= 0.01:
            continue
        # Back-calculate M from the round-tripped V
        # M = m * R * T / (P * V)   (consistent units)
        M_calc = round((m_g * R_CONST * tk) / (p_kpa * 1e3 * v_m3), 2)
        if abs(M_calc - M_known) > 1.0:
            continue
        ctx = random.choice(CONTEXTS)
        q = (f"A {m_g} g sample of {gas_name} vapour is placed in a {ctx}. "
             f"At {tc} °C and {p_kpa} kPa, the gas occupies {v_dm3} dm³. "
             f"Calculate the molar mass of the gas. (R = 8.314 J·mol⁻¹·K⁻¹)")
        correct = f"{M_calc} g·mol⁻¹"
        wrongs = [
            f"{round(M_calc * 2, 2)} g·mol⁻¹",
            f"{round(M_calc * 0.5, 2)} g·mol⁻¹",
            f"{round(M_calc + 16, 2)} g·mol⁻¹",
            f"{round(M_calc - 14, 2)} g·mol⁻¹",
            f"{round(m_g * 22.4, 2)} g·mol⁻¹",
            f"{round(M_calc * 1.5, 2)} g·mol⁻¹",
            f"{round(M_calc / 1.5, 2)} g·mol⁻¹",
            f"{round(M_calc + 28, 2)} g·mol⁻¹",
        ]
        expl = (f"PV = (m/M)RT → M = mRT/(PV)\n"
                f"T = {tc}+273 = {tk} K, P = {p_kpa}×10³ Pa, V = {v_dm3}×10⁻³ m³\n"
                f"M = ({m_g} × 8.314 × {tk}) / ({p_kpa}×10³ × {v_dm3}×10⁻³) = {M_calc} g·mol⁻¹")
        add_q("hard", subtopic_molar, q, correct, wrongs, expl, "Analysis")
        if diff_counts["hard"] >= targets["hard"]:
            return

    # ── 6. Density from PV=nRT: ρ = PM/(RT) ─────────────────────
    subtopic_density = "Gas Density from PV=nRT"
    density_params = [
        (gas_name, M_g_mol, p_kpa, tc)
        for (gas_name, M_g_mol) in molar_mass_known
        for p_kpa in [50.0, 75.0, 100.0, 101.3, 150.0, 200.0, 250.0, 300.0, 400.0]
        for tc in [0, 25, 27, 100, 127, 200, 227, 300, 327]
    ]
    random.shuffle(density_params)

    for gas_name, M_g_mol, p_kpa, tc in density_params:
        tk = tc + 273
        # ρ (g/dm³) = PM / (RT) where P in kPa, M in g/mol, R=8.314, T in K
        # Units: (kPa × g/mol) / (J/(mol·K) × K) = (kPa × g) / J = (kPa × g) / (kPa·dm³) = g/dm³  ✓
        rho = round((p_kpa * M_g_mol) / (R_CONST * tk), 4)
        if rho <= 0:
            continue
        ctx = random.choice(CONTEXTS)
        q = (f"Calculate the density (in g·dm⁻³) of {gas_name} (M = {M_g_mol} g·mol⁻¹) "
             f"at {p_kpa} kPa and {tc} °C. (R = 8.314 J·mol⁻¹·K⁻¹)")
        correct = f"{rho} g·dm⁻³"
        wrongs = [
            f"{round(rho * 2.0, 4)} g·dm⁻³",
            f"{round(rho * 0.5, 4)} g·dm⁻³",
            f"{round(rho + 1.0, 4)} g·dm⁻³",
            f"{round(rho - 0.5, 4)} g·dm⁻³",
            f"{round(M_g_mol / 22.4, 4)} g·dm⁻³",
            f"{round(rho * 1.5, 4)} g·dm⁻³",
            f"{round(rho / 1.5, 4)} g·dm⁻³",
            f"{round(rho * 3.0, 4)} g·dm⁻³",
        ]
        expl = (f"From PV = (m/M)RT, density ρ = m/V = PM/(RT)\n"
                f"T = {tc}+273 = {tk} K\n"
                f"ρ = ({p_kpa} × {M_g_mol}) / (8.314 × {tk}) = {rho} g·dm⁻³")
        add_q("hard", subtopic_density, q, correct, wrongs, expl, "Analysis")
        if diff_counts["hard"] >= targets["hard"]:
            return

    # ── 7. Multi-step: combined gas law + PV=nRT ─────────────────
    subtopic_multi = "Multi-step Gas Law Problems"
    multi_params = [
        (p1, v1, t1c, p2, t2c, n_mol)
        for p1 in [100.0, 101.3, 150.0, 200.0]
        for v1 in [5.0, 10.0, 15.0, 20.0]
        for t1c in [25, 27, 50]
        for p2 in [200.0, 300.0, 400.0]
        for t2c in [100, 127, 200]
        for n_mol in [0.5, 1.0, 1.5, 2.0]
        if p2 != p1 and t2c > t1c
    ]
    random.shuffle(multi_params)
    for p1, v1, t1c, p2, t2c, n_mol in multi_params:
        t1k = t1c + 273
        t2k = t2c + 273
        v2 = round((p1 * v1 * t2k) / (p2 * t1k), 3)
        # Additional question: given n, verify PV = nRT at state 1
        p_check = round((n_mol * R_CONST * t1k) / (v1 * 1e-3) / 1e3, 2)
        ctx = random.choice(CONTEXTS)
        q = (f"A {ctx} initially holds {n_mol} mol of ideal gas at {p1} kPa, {v1} dm³ and {t1c} °C. "
             f"The gas is transferred to a new container where P₂ = {p2} kPa and T₂ = {t2c} °C. "
             f"(a) Calculate V₂ using the combined gas law. "
             f"(b) Verify: what pressure does P = nRT/V give at the initial state? (R = 8.314 J·mol⁻¹·K⁻¹)")
        correct = f"V₂ = {v2} dm³; P(verify) = {p_check} kPa"
        wrongs = [
            f"V₂ = {round(v2*2, 3)} dm³; P(verify) = {round(p_check*2, 2)} kPa",
            f"V₂ = {round(v2*0.5, 3)} dm³; P(verify) = {round(p_check*0.5, 2)} kPa",
            f"V₂ = {round((p1*v1*t2c)/(p2*max(t1c,1)), 3)} dm³; P(verify) = {round(p_check+100, 2)} kPa",
            f"V₂ = {round(v2+5, 3)} dm³; P(verify) = {round(p_check-50, 2)} kPa",
            f"V₂ = {round(v2*1.5, 3)} dm³; P(verify) = {round(p_check*1.5, 2)} kPa",
            f"V₂ = {round(v2/1.5, 3)} dm³; P(verify) = {round(p_check/1.5, 2)} kPa",
            f"V₂ = {round(v2+2, 3)} dm³; P(verify) = {round(p_check+30, 2)} kPa",
            f"V₂ = {round(v2-1, 3)} dm³; P(verify) = {round(p_check-30, 2)} kPa",
        ]
        expl = (f"(a) Combined gas law: P₁V₁/T₁ = P₂V₂/T₂\n"
                f"T₁={t1k} K, T₂={t2k} K\n"
                f"V₂ = ({p1}×{v1}×{t2k})/({p2}×{t1k}) = {v2} dm³\n"
                f"(b) PV=nRT: P = nRT/V = ({n_mol}×8.314×{t1k})/({v1}×10⁻³) = {round(p_check*1e3,1)} Pa = {p_check} kPa")
        add_q("hard", subtopic_multi, q, correct, wrongs, expl, "Analysis")
        if diff_counts["hard"] >= targets["hard"]:
            return

    # ── 8. Mass of gas from PV=nRT ───────────────────────────────
    subtopic_mass = "Mass of Gas from PV=nRT"
    mass_params = [
        (gas_name, M_g_mol, p_kpa, v_dm3, tc)
        for (gas_name, M_g_mol) in molar_mass_known
        for p_kpa in [100.0, 101.3, 150.0, 200.0, 250.0, 300.0]
        for v_dm3 in [2.0, 5.0, 8.0, 10.0, 15.0, 20.0, 25.0]
        for tc in [0, 25, 27, 50, 100, 127, 200, 227]
    ]
    random.shuffle(mass_params)
    for gas_name, M_g_mol, p_kpa, v_dm3, tc in mass_params:
        tk = tc + 273
        n = (p_kpa * 1e3 * v_dm3 * 1e-3) / (R_CONST * tk)
        m_g = round(n * M_g_mol, 3)
        if m_g <= 0:
            continue
        ctx = random.choice(CONTEXTS)
        q = (f"A {ctx} holds {gas_name} (M = {M_g_mol} g·mol⁻¹) at {p_kpa} kPa, "
             f"{v_dm3} dm³ and {tc} °C. Calculate the mass of gas in the {ctx}. "
             f"(R = 8.314 J·mol⁻¹·K⁻¹)")
        correct = f"{m_g} g"
        n_err = (p_kpa * 1e3 * v_dm3 * 1e-3) / (R_CONST * max(tc, 1)) if tc != 0 else n * 2
        m_err = round(n_err * M_g_mol, 3)
        wrongs = [
            f"{m_err} g",
            f"{round(m_g * 2.0, 3)} g",
            f"{round(m_g * 0.5, 3)} g",
            f"{round(m_g + M_g_mol, 3)} g",
            f"{round(m_g - M_g_mol * 0.5, 3)} g",
            f"{round(m_g * 1.5, 3)} g",
            f"{round(m_g / 1.5, 3)} g",
            f"{round(n, 4)} g",
        ]
        expl = (f"PV = nRT → n = PV/(RT)\n"
                f"n = ({p_kpa}×10³ × {v_dm3}×10⁻³)/(8.314 × {tk}) = {round(n,6)} mol\n"
                f"m = n × M = {round(n,6)} × {M_g_mol} = {m_g} g")
        add_q("hard", subtopic_mass, q, correct, wrongs, expl, "Analysis")
        if diff_counts["hard"] >= targets["hard"]:
            return


# ═══════════════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════════════

def main():
    t_start = time.time()
    print("Generating Grade 11 Physical Sciences: Ideal Gases & Thermal Properties (Paper 2)...")
    print(f"Targets: {targets}")

    gen_easy()
    print(f"Easy done  : {diff_counts['easy']} / {targets['easy']}")

    gen_medium()
    print(f"Medium done: {diff_counts['medium']} / {targets['medium']}")

    gen_hard()
    print(f"Hard done  : {diff_counts['hard']} / {targets['hard']}")

    total = len(questions)
    out_path = "/data/data/com.termux/files/home/quiz-/dataset/grade11/physical_sciences/paper2_physci11_ideal_gases.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)

    elapsed = round(time.time() - t_start, 2)
    print(f"SUCCESS: {out_path} — {total} questions "
          f"(easy:{diff_counts['easy']}, medium:{diff_counts['medium']}, hard:{diff_counts['hard']}) "
          f"in {elapsed}s")

if __name__ == "__main__":
    main()
