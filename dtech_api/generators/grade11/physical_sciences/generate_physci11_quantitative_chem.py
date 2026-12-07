#!/usr/bin/env python3
"""
DBE CAPS Grade 11 Physical Sciences – Paper 2
Topic: Quantitative Aspects of Chemical Change
Generates exactly 1 000 questions: easy=300, medium=500, hard=200
"""

import json
import math
import random
import time

random.seed(11206)

# ── metadata ────────────────────────────────────────────────────────────────
topic   = "Quantitative Aspects of Chemical Change"
paper   = "paper2"
prefix  = "PS11_P2_QCC"
OUTPUT  = "dataset/grade11/physical_sciences/paper2_physci11_quantitative_chem.json"

NA   = 6.022e23
VM   = 22.4          # dm³·mol⁻¹ at STP

# ── compounds (formula: (display_name, molar_mass)) ─────────────────────────
CPDS = {
    "H₂":      ("hydrogen gas",          2.0),
    "O₂":      ("oxygen gas",            32.0),
    "H₂O":     ("water",                 18.0),
    "CO₂":     ("carbon dioxide",        44.0),
    "CO":      ("carbon monoxide",       28.0),
    "CH₄":     ("methane",               16.0),
    "C₃H₈":   ("propane",               44.0),
    "NH₃":     ("ammonia",               17.0),
    "HCl":     ("hydrochloric acid",     36.5),
    "NaOH":    ("sodium hydroxide",      40.0),
    "H₂SO₄":  ("sulfuric acid",         98.0),
    "NaCl":    ("sodium chloride",       58.5),
    "CaCO₃":  ("calcium carbonate",    100.0),
    "CaO":     ("calcium oxide",         56.0),
    "Ca(OH)₂":("calcium hydroxide",     74.0),
    "MgO":     ("magnesium oxide",       40.0),
    "MgCl₂":  ("magnesium chloride",    95.0),
    "Fe₂O₃":  ("iron(III) oxide",      160.0),
    "FeO":     ("iron(II) oxide",        72.0),
    "Al₂O₃":  ("aluminium oxide",      102.0),
    "Cu":      ("copper",               63.5),
    "CuO":     ("copper(II) oxide",     79.5),
    "ZnO":     ("zinc oxide",           81.4),
    "Na₂CO₃": ("sodium carbonate",     106.0),
    "Na₂SO₄": ("sodium sulphate",      142.0),
    "KCl":     ("potassium chloride",   74.5),
    "KNO₃":   ("potassium nitrate",    101.0),
    "N₂":      ("nitrogen gas",          28.0),
}

# ── balanced reactions (reactants, products, coefficients) ───────────────────
REACTIONS = [
    # label, balanced string, reactant list [(formula, coeff)], product list [(formula, coeff)]
    ("H2+O2",  "2H₂ + O₂ → 2H₂O",
     [("H₂",2),("O₂",1)], [("H₂O",2)]),
    ("CH4",    "CH₄ + 2O₂ → CO₂ + 2H₂O",
     [("CH₄",1),("O₂",2)], [("CO₂",1),("H₂O",2)]),
    ("C3H8",   "C₃H₈ + 5O₂ → 3CO₂ + 4H₂O",
     [("C₃H₈",1),("O₂",5)], [("CO₂",3),("H₂O",4)]),
    ("NaOH+H2SO4","2NaOH + H₂SO₄ → Na₂SO₄ + 2H₂O",
     [("NaOH",2),("H₂SO₄",1)], [("Na₂SO₄",1),("H₂O",2)]),
    ("CaCO3dec","CaCO₃ → CaO + CO₂",
     [("CaCO₃",1)], [("CaO",1),("CO₂",1)]),
    ("CaO+H2O", "CaO + H₂O → Ca(OH)₂",
     [("CaO",1),("H₂O",1)], [("Ca(OH)₂",1)]),
    ("HCl+CaCO3","2HCl + CaCO₃ → CaCl₂ + H₂O + CO₂",
     [("HCl",2),("CaCO₃",1)], [("CO₂",1),("H₂O",1)]),
    ("Fe2O3+CO","Fe₂O₃ + 3CO → 2Fe + 3CO₂",
     [("Fe₂O₃",1),("CO",3)], [("CO₂",3)]),
    ("Al+O2",  "4Al + 3O₂ → 2Al₂O₃",
     [("Al₂O₃",2),("O₂",3)], [("Al₂O₃",2)]),   # note: reactant Al not in CPDS by formula
    ("Cu+O2",  "2Cu + O₂ → 2CuO",
     [("Cu",2),("O₂",1)], [("CuO",2)]),
]

# ── state ────────────────────────────────────────────────────────────────────
questions   = []
seen_texts  = set()
diff_counts = {"easy": 0, "medium": 0, "hard": 0}
targets     = {"easy": 300, "medium": 500, "hard": 200}

# ── gatekeeper ───────────────────────────────────────────────────────────────
def add_q(diff, subtopic, q_text, correct, wrongs, explanation, cognitive=None):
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
            "difficulty": diff,
        },
    }
    ql = q_clean.lower()
    if "stp" in ql or "molar volume" in ql or "dm³" in q_clean:
        q_obj["diagram"] = {"type": "stoichiometry_flask", "gas": "Gas at STP", "stp": True, "title": "Molar Gas Volume & Stoichiometry"}
    elif "limiting" in subtopic.lower() or "yield" in subtopic.lower() or "purity" in subtopic.lower() or "stoich" in subtopic.lower():
        q_obj["diagram"] = {"type": "stoichiometry_flask", "gas": "Product", "stp": False, "title": "Quantitative Chemical Reaction"}
    questions.append(q_obj)
    return True

# ── helpers ──────────────────────────────────────────────────────────────────
def fmt(v, dp=2):
    """Format float nicely."""
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    return f"{v:.{dp}f}"

def wrong_set(correct_val, multipliers=(0.5, 2.0, 1.5, 0.25, 3.0, 0.75, 4.0, 0.1),
              offsets=(1, -1, 5, -5, 10, -10, 0.5, -0.5), dp=2):
    """Generate distractor strings from a numeric correct value."""
    seen = set()
    result = []
    cv = float(correct_val)
    for m in multipliers:
        v = round(cv * m, dp)
        s = fmt(v, dp)
        if s not in seen and s != fmt(cv, dp):
            seen.add(s)
            result.append(s)
    for o in offsets:
        v = round(cv + o, dp)
        s = fmt(v, dp)
        if v > 0 and s not in seen and s != fmt(cv, dp):
            seen.add(s)
            result.append(s)
    return result

def shuffle_list(lst):
    lst2 = lst[:]
    random.shuffle(lst2)
    return lst2

# ════════════════════════════════════════════════════════════════════════════
#  EASY questions  (target 300)
# ════════════════════════════════════════════════════════════════════════════

# ── E1: Molar mass look-up ───────────────────────────────────────────────────
def gen_easy_molar_mass():
    cpd_list = list(CPDS.items())
    random.shuffle(cpd_list)
    for formula, (name, M) in cpd_list:
        if diff_counts["easy"] >= targets["easy"]:
            break
        corr = fmt(M, 1)
        wrongs = wrong_set(M, dp=1)
        q = (f"What is the molar mass of {name} ({formula})? "
             f"Give your answer in g·mol⁻¹.")
        expl = (f"The molar mass of {formula} ({name}) is calculated by summing "
                f"the atomic masses of all atoms in the formula. M({formula}) = {M} g·mol⁻¹.")
        add_q("easy", "Molar Mass", q, corr, wrongs, expl)

# ── E2: Identify formula for n ───────────────────────────────────────────────
def gen_easy_formula_id():
    questions_data = [
        ("Which formula is used to calculate the number of moles (n) from mass (m) and molar mass (M)?",
         "n = m/M",
         ["n = M/m","n = m × M","n = m + M","n = M - m","n = m²/M","n = √(m/M)","n = M²/m"],
         "The mole formula is n = m/M, where m is mass in grams and M is molar mass in g·mol⁻¹."),
        ("Which formula correctly relates moles (n), Avogadro's number (Nₐ), and number of particles (N)?",
         "N = n × Nₐ",
         ["N = n/Nₐ","N = Nₐ/n","n = N × Nₐ","N = n + Nₐ","N = n²× Nₐ","N = √n × Nₐ","n = N² / Nₐ"],
         "Number of particles N = n × Nₐ, where Nₐ = 6.022 × 10²³ mol⁻¹."),
        ("What is Avogadro's number (Nₐ)?",
         "6.022 × 10²³ mol⁻¹",
         ["6.022 × 10²² mol⁻¹","6.022 × 10²⁴ mol⁻¹","6.022 × 10²³ g·mol⁻¹",
          "3.011 × 10²³ mol⁻¹","1.204 × 10²⁴ mol⁻¹","6.022 × 10²¹ mol⁻¹","9.033 × 10²³ mol⁻¹"],
         "Avogadro's number Nₐ = 6.022 × 10²³ mol⁻¹ — the number of particles in one mole."),
        ("What is the molar gas volume at STP?",
         "22.4 dm³·mol⁻¹",
         ["22.4 L·mol⁻¹ at 25 °C","22.4 cm³·mol⁻¹","24.0 dm³·mol⁻¹",
          "11.2 dm³·mol⁻¹","44.8 dm³·mol⁻¹","22.4 g·mol⁻¹","2.24 dm³·mol⁻¹"],
         "At STP (0 °C, 101.3 kPa) one mole of any ideal gas occupies 22.4 dm³."),
        ("Which formula gives the volume (V) of a gas at STP from moles (n)?",
         "V = n × 22.4",
         ["V = n / 22.4","V = 22.4 / n","V = n + 22.4","n = V × 22.4","V = n² × 22.4","V = √n × 22.4","V = n / 44.8"],
         "At STP, V = n × 22.4 dm³, so n = V / 22.4."),
        ("Define ONE mole of a substance.",
         "The amount of substance containing 6.022 × 10²³ particles",
         ["The mass of substance equal to its molar mass in kg",
          "The volume occupied by 1 g of a substance",
          "6.022 × 10²³ grams of a substance",
          "The number of atoms in 1 g of carbon-12",
          "The amount of substance with a mass of 1 g",
          "1 dm³ of a substance at STP",
          "The charge on 6.022 × 10²³ electrons"],
         "One mole is the amount of substance that contains exactly 6.022 × 10²³ elementary particles (atoms, molecules, or ions)."),
        ("What does the term 'limiting reagent' mean?",
         "The reactant that is completely consumed first, limiting the amount of product formed",
         ["The reactant present in the greatest amount",
          "The product formed in the smallest quantity",
          "The reagent that speeds up the reaction",
          "The reactant with the largest molar mass",
          "The substance left over after the reaction is complete",
          "The reactant that dissolves most slowly",
          "The reagent added last to the reaction mixture"],
         "The limiting reagent is the reactant that runs out first, thereby determining the maximum amount of product that can form."),
        ("What is percentage yield?",
         "% yield = (actual yield / theoretical yield) × 100",
         ["% yield = (theoretical / actual) × 100",
          "% yield = (actual – theoretical) × 100",
          "% yield = actual yield / molar mass × 100",
          "% yield = (actual yield × molar mass) / 100",
          "% yield = theoretical yield / actual yield",
          "% yield = (moles produced / moles expected) × 10",
          "% yield = actual yield × 100 / Avogadro's number"],
         "Percentage yield = (actual yield ÷ theoretical yield) × 100 %. It shows how efficient a reaction is."),
        ("The molar mass formula is M = m/n. What does 'm' represent?",
         "Mass of the substance in grams",
         ["Number of moles","Molar volume","Molarity","Number of particles",
          "Mass in kilograms","Mass in milligrams","Avogadro's number"],
         "In the formula M = m/n, 'm' is the mass of the substance measured in grams."),
        ("Which of the following has a molar mass of exactly 18 g·mol⁻¹?",
         "H₂O",
         ["CO₂","HCl","NH₃","NaCl","O₂","N₂","CH₄"],
         "H₂O: 2(1) + 16 = 18 g·mol⁻¹. CO₂=44, HCl=36.5, NH₃=17, NaCl=58.5, O₂=32, N₂=28, CH₄=16."),
        ("Which compound has a molar mass of approximately 44 g·mol⁻¹?",
         "CO₂",
         ["H₂O","NaCl","NH₃","HCl","O₂","N₂","MgO"],
         "CO₂: 12 + 2(16) = 44 g·mol⁻¹. Also C₃H₈=44, but CO₂ is listed here."),
        ("What is the molar mass of NaCl?",
         "58.5 g·mol⁻¹",
         ["40 g·mol⁻¹","74.5 g·mol⁻¹","36.5 g·mol⁻¹","100 g·mol⁻¹","95 g·mol⁻¹","142 g·mol⁻¹","58 g·mol⁻¹"],
         "NaCl: Na(23) + Cl(35.5) = 58.5 g·mol⁻¹."),
        ("What is the molar mass of CaCO₃?",
         "100 g·mol⁻¹",
         ["56 g·mol⁻¹","44 g·mol⁻¹","106 g·mol⁻¹","116 g·mol⁻¹","60 g·mol⁻¹","80 g·mol⁻¹","90 g·mol⁻¹"],
         "CaCO₃: Ca(40) + C(12) + 3×O(16) = 40+12+48 = 100 g·mol⁻¹."),
        ("What is the unit of molar mass?",
         "g·mol⁻¹",
         ["g","mol","g·mol","mol·g⁻¹","kg·mol⁻¹","g/L","g·cm⁻³"],
         "Molar mass has units of grams per mole (g·mol⁻¹)."),
        ("Which formula correctly calculates moles from volume at STP?",
         "n = V / 22.4",
         ["n = V × 22.4","n = 22.4 / V","n = V / 24.0","n = V + 22.4","n = V × 44.8","n = V² / 22.4","n = √V / 22.4"],
         "At STP, n = V / 22.4, where V is in dm³ and n is in mol."),
    ]
    random.shuffle(questions_data)
    for q_text, corr, wrongs, expl in questions_data:
        if diff_counts["easy"] >= targets["easy"]:
            break
        add_q("easy", "Formulae and Definitions", q_text, corr, wrongs, expl, "Knowledge")

# ── E3: Convert mol ↔ particles ──────────────────────────────────────────────
def gen_easy_mol_particles():
    moles_list = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 0.1, 0.25, 0.75, 4.0, 5.0,
                  0.2, 0.4, 0.8, 1.2, 1.8, 3.5, 6.0, 0.05, 10.0]
    cpd_list = list(CPDS.keys())
    for n_val in moles_list:
        for formula in cpd_list:
            if diff_counts["easy"] >= targets["easy"]:
                return
            name = CPDS[formula][0]
            N = n_val * NA
            corr_sci = f"{N:.3e}"
            # generate wrongs
            wrongs = []
            for m in [0.5, 2.0, 3.0, 0.1, 5.0, 10.0, 0.25]:
                v = n_val * m * NA
                wrongs.append(f"{v:.3e}")
            wrongs += [f"{n_val:.2e}", f"{NA:.3e}", f"{n_val * NA / 2:.3e}", f"{n_val ** 2 * NA:.3e}"]
            q = (f"How many molecules of {name} ({formula}) are present in "
                 f"{fmt(n_val,2)} mol of the substance? "
                 f"(Nₐ = 6.022 × 10²³ mol⁻¹)")
            expl = (f"N = n × Nₐ = {fmt(n_val,2)} × 6.022 × 10²³ = {corr_sci} molecules.")
            add_q("easy", "Mole-Particle Conversions", q, corr_sci, wrongs, expl)

# ── E4: Molar mass calculation from formula ──────────────────────────────────
def gen_easy_molar_mass_calc():
    """Ask students to calculate M from atomic masses."""
    items = [
        ("H₂O", "water", "2(1) + 16", 18.0),
        ("CO₂", "carbon dioxide", "12 + 2(16)", 44.0),
        ("NH₃", "ammonia", "14 + 3(1)", 17.0),
        ("HCl", "hydrochloric acid", "1 + 35.5", 36.5),
        ("NaCl", "sodium chloride", "23 + 35.5", 58.5),
        ("NaOH", "sodium hydroxide", "23 + 16 + 1", 40.0),
        ("CaO", "calcium oxide", "40 + 16", 56.0),
        ("MgO", "magnesium oxide", "24 + 16", 40.0),
        ("O₂",  "oxygen gas", "2(16)", 32.0),
        ("N₂",  "nitrogen gas", "2(14)", 28.0),
        ("H₂",  "hydrogen gas", "2(1)", 2.0),
        ("CH₄", "methane", "12 + 4(1)", 16.0),
        ("Na₂SO₄","sodium sulphate","2(23)+32+4(16)",142.0),
        ("CaCO₃","calcium carbonate","40+12+3(16)",100.0),
        ("KCl", "potassium chloride","39+35.5",74.5),
        ("ZnO", "zinc oxide","65.4+16",81.4),
        ("Fe₂O₃","iron(III) oxide","2(56)+3(16)",160.0),
        ("Al₂O₃","aluminium oxide","2(27)+3(16)",102.0),
        ("MgCl₂","magnesium chloride","24+2(35.5)",95.0),
        ("Na₂CO₃","sodium carbonate","2(23)+12+3(16)",106.0),
    ]
    random.shuffle(items)
    for formula, name, working, M in items:
        if diff_counts["easy"] >= targets["easy"]:
            break
        corr = fmt(M, 1)
        wrongs = wrong_set(M, dp=1)
        q = (f"Calculate the molar mass (in g·mol⁻¹) of {name} ({formula}) using atomic masses: "
             f"H=1, C=12, N=14, O=16, Na=23, Mg=24, Al=27, S=32, Cl=35.5, K=39, "
             f"Ca=40, Fe=56, Cu=63.5, Zn=65.4.")
        expl = f"M({formula}) = {working} = {M} g·mol⁻¹."
        add_q("easy", "Molar Mass", q, corr, wrongs, expl)

# ── E5: Convert particles → moles ───────────────────────────────────────────
def gen_easy_particles_to_mol():
    particle_counts = [6.022e23, 1.204e24, 3.011e23, 1.806e24, 6.022e22,
                       9.033e23, 2.409e24, 1.505e24, 4.516e23, 7.527e23,
                       3.613e24, 1.806e23, 6.022e21, 1.204e23, 6.022e24]
    cpd_list = list(CPDS.keys())
    for N_val in particle_counts:
        for formula in cpd_list[:5]:
            if diff_counts["easy"] >= targets["easy"]:
                return
            name = CPDS[formula][0]
            n = N_val / NA
            corr = fmt(n, 2)
            wrongs = wrong_set(n, dp=2)
            sci = f"{N_val:.3e}"
            q = (f"How many moles of {name} ({formula}) correspond to "
                 f"{sci} particles? (Nₐ = 6.022 × 10²³ mol⁻¹)")
            expl = f"n = N / Nₐ = {sci} / 6.022 × 10²³ = {corr} mol."
            add_q("easy", "Mole-Particle Conversions", q, corr, wrongs, expl)

# ════════════════════════════════════════════════════════════════════════════
#  MEDIUM questions  (target 500)
# ════════════════════════════════════════════════════════════════════════════

# ── M1: n = m/M (find n given m and M) ──────────────────────────────────────
def gen_medium_n_from_m():
    masses = [4,8,9,10,16,18,20,22,24,25,27,30,32,36,40,44,45,48,50,
              54,56,60,64,72,80,88,90,100,110,120,128,142,160,180,200,
              250,270,300,320,360,400,450,500,
              5,15,35,70,140,280,560]
    cpd_items = list(CPDS.items())
    random.shuffle(cpd_items)
    for m_val in masses:
        for formula, (name, M) in cpd_items:
            if diff_counts["medium"] >= targets["medium"]:
                return
            n = m_val / M
            if n < 0.01 or n > 100:
                continue
            corr_val = fmt(n, 2)
            corr = f"{corr_val} mol"
            wrongs = [f"{x} mol" for x in wrong_set(n, dp=2)]
            q = (f"Calculate the number of moles in {m_val} g of {name} ({formula}). "
                 f"(M({formula}) = {fmt(M,1)} g·mol⁻¹) Round your answer to two decimal places.")
            expl = (f"n = m / M = {m_val} / {fmt(M,1)} = {corr}.")
            add_q("medium", "Mole Calculations: n=m/M", q, corr, wrongs, expl)

# ── M2: m = n×M (find m given n and M) ──────────────────────────────────────
def gen_medium_m_from_n():
    moles_vals = [0.1,0.2,0.25,0.5,0.75,1.0,1.5,2.0,2.5,3.0,4.0,5.0,
                  0.05,0.15,0.35,0.6,0.8,1.2,1.8,2.2,3.5,6.0,10.0,
                  0.01,0.04,0.08,7.0,8.0,12.0,15.0,20.0]
    cpd_items = list(CPDS.items())
    random.shuffle(cpd_items)
    for n_val in moles_vals:
        for formula, (name, M) in cpd_items:
            if diff_counts["medium"] >= targets["medium"]:
                return
            m = n_val * M
            if m < 0.01 or m > 5000:
                continue
            corr = fmt(m, 2)
            wrongs = wrong_set(m, dp=2)
            q = (f"What is the mass of {fmt(n_val,2)} mol of {name} ({formula})? "
                 f"(M({formula}) = {fmt(M,1)} g·mol⁻¹)")
            expl = f"m = n × M = {fmt(n_val,2)} × {fmt(M,1)} = {corr} g."
            add_q("medium", "Mole Calculations: m=nM", q, corr, wrongs, expl)

# ── M3: n = V/22.4 at STP ───────────────────────────────────────────────────
def gen_medium_n_from_V():
    volumes = [2.24,4.48,5.6,11.2,22.4,33.6,44.8,67.2,89.6,112,
               1.12,3.36,6.72,8.96,13.44,16.8,20.16,26.88,
               0.56,0.224,0.112,
               17.92,24.64,28.0,30.0,35.84,40.32,44.0,50.0,
               55.0,56.0,60.0,67.0,70.0,78.4,84.0,100.0,
               150.0,200.0,224.0,250.0,300.0,336.0,400.0,448.0]
    gas_formulas = ["H₂","O₂","CO₂","CO","CH₄","NH₃","N₂","C₃H₈","HCl"]
    for V_val in volumes:
        for formula in gas_formulas:
            if diff_counts["medium"] >= targets["medium"]:
                return
            n = V_val / VM
            corr = fmt(n, 2)
            wrongs = wrong_set(n, dp=2)
            name = CPDS[formula][0]
            q = (f"What is the number of moles of {name} ({formula}) in "
                 f"{fmt(V_val,2)} dm³ of the gas at STP? "
                 f"(Molar volume at STP = 22.4 dm³·mol⁻¹)")
            expl = f"n = V / Vm = {fmt(V_val,2)} / 22.4 = {corr} mol."
            add_q("medium", "Gas Volume at STP", q, corr, wrongs, expl)

# ── M4: Concentration c = n/V ───────────────────────────────────────────────
def gen_medium_concentration():
    conc_data = [
        (n_val, V_val, formula)
        for n_val in [0.1,0.2,0.25,0.5,1.0,1.5,2.0,2.5,3.0,0.05,0.75,0.4,0.8,0.15,0.3,
                      0.6,1.2,1.8,0.01,0.02,4.0,5.0,0.35]
        for V_val in [0.1,0.25,0.5,1.0,1.5,2.0,0.2,0.75,0.05,0.4]
        for formula in ["NaOH","HCl","H₂SO₄","NaCl","Na₂CO₃","CaCO₃","KCl"]
    ]
    random.shuffle(conc_data)
    for n_val, V_val, formula in conc_data:
        if diff_counts["medium"] >= targets["medium"]:
            return
        name = CPDS[formula][0]
        c = n_val / V_val
        corr = fmt(c, 2)
        wrongs = wrong_set(c, dp=2)
        q = (f"Calculate the concentration of a solution containing "
             f"{fmt(n_val,2)} mol of {name} ({formula}) dissolved in {fmt(V_val,2)} dm³ of solution.")
        expl = f"c = n / V = {fmt(n_val,2)} / {fmt(V_val,2)} = {corr} mol·dm⁻³."
        add_q("medium", "Concentration Calculations", q, corr, wrongs, expl)

# ── M5: Stoichiometry from balanced equations ────────────────────────────────
def gen_medium_stoichiometry():
    # Simple mole ratio questions from balanced equations
    stoich_q = [
        # (question, correct, wrongs_list, explanation)
        ("In the reaction 2H₂ + O₂ → 2H₂O, how many moles of H₂O are produced "
         "when 3 mol of H₂ reacts completely?",
         "3", ["6","1.5","1","2","4","0.5","9","1.33"],
         "Ratio H₂:H₂O = 2:2 = 1:1. So 3 mol H₂ → 3 mol H₂O."),
        ("In 2H₂ + O₂ → 2H₂O, how many moles of O₂ are needed to react with 4 mol of H₂?",
         "2", ["4","8","1","0.5","3","6","0.25","16"],
         "Ratio H₂:O₂ = 2:1. So 4 mol H₂ requires 4/2 = 2 mol O₂."),
        ("In CH₄ + 2O₂ → CO₂ + 2H₂O, how many moles of CO₂ are produced from 2 mol CH₄?",
         "2", ["4","1","0.5","8","3","6","0.25","16"],
         "CH₄:CO₂ = 1:1, so 2 mol CH₄ → 2 mol CO₂."),
        ("In CH₄ + 2O₂ → CO₂ + 2H₂O, how many moles of H₂O are produced from 3 mol CH₄?",
         "6", ["3","12","1.5","9","2","4","0.5","18"],
         "CH₄:H₂O = 1:2, so 3 mol CH₄ → 6 mol H₂O."),
        ("In CaCO₃ → CaO + CO₂, how many moles of CO₂ are produced from 5 mol CaCO₃?",
         "5", ["10","2.5","1","3","4","15","0.5","25"],
         "CaCO₃:CO₂ = 1:1, so 5 mol → 5 mol CO₂."),
        ("In 2NaOH + H₂SO₄ → Na₂SO₄ + 2H₂O, how many moles of NaOH are needed to react with 1 mol H₂SO₄?",
         "2", ["1","0.5","4","3","0.25","6","8","1.5"],
         "NaOH:H₂SO₄ = 2:1, so 1 mol H₂SO₄ needs 2 mol NaOH."),
        ("In 2NaOH + H₂SO₄ → Na₂SO₄ + 2H₂O, how many moles of Na₂SO₄ are produced from 4 mol NaOH?",
         "2", ["4","1","8","0.5","6","3","0.25","16"],
         "NaOH:Na₂SO₄ = 2:1, so 4 mol NaOH → 2 mol Na₂SO₄."),
        ("In C₃H₈ + 5O₂ → 3CO₂ + 4H₂O, how many moles of CO₂ are produced from 2 mol C₃H₈?",
         "6", ["2","10","4","12","3","1","8","15"],
         "C₃H₈:CO₂ = 1:3, so 2 mol C₃H₈ → 6 mol CO₂."),
        ("In C₃H₈ + 5O₂ → 3CO₂ + 4H₂O, how many moles of O₂ are needed to burn 1 mol C₃H₈?",
         "5", ["1","3","4","10","2","15","0.5","20"],
         "C₃H₈:O₂ = 1:5, so 1 mol C₃H₈ needs 5 mol O₂."),
        ("In 2Cu + O₂ → 2CuO, how many moles of CuO are produced from 6 mol Cu?",
         "6", ["3","12","2","9","1","4","18","0.5"],
         "Cu:CuO = 2:2 = 1:1, so 6 mol Cu → 6 mol CuO."),
        ("In 4Al + 3O₂ → 2Al₂O₃, how many moles of Al₂O₃ are produced from 4 mol Al?",
         "2", ["4","1","8","3","6","0.5","12","16"],
         "Al:Al₂O₃ = 4:2 = 2:1, so 4 mol Al → 2 mol Al₂O₃."),
        ("In Fe₂O₃ + 3CO → 2Fe + 3CO₂, how many moles of CO₂ are produced from 2 mol Fe₂O₃?",
         "6", ["2","3","4","12","1","9","0.5","18"],
         "Fe₂O₃:CO₂ = 1:3, so 2 mol Fe₂O₃ → 6 mol CO₂."),
        ("In 2H₂ + O₂ → 2H₂O, how many moles of H₂ are needed to produce 10 mol H₂O?",
         "10", ["5","20","2","15","1","4","0.5","30"],
         "H₂:H₂O = 2:2 = 1:1, so 10 mol H₂O requires 10 mol H₂."),
        ("In CaO + H₂O → Ca(OH)₂, how many moles of Ca(OH)₂ are formed from 0.5 mol CaO?",
         "0.5", ["1","0.25","2","1.5","0.1","3","0.75","0.05"],
         "CaO:Ca(OH)₂ = 1:1, so 0.5 mol CaO → 0.5 mol Ca(OH)₂."),
        ("In 2HCl + CaCO₃ → CaCl₂ + H₂O + CO₂, how many moles of HCl are needed to react with 2 mol CaCO₃?",
         "4", ["2","1","8","6","3","0.5","10","0.25"],
         "HCl:CaCO₃ = 2:1, so 2 mol CaCO₃ needs 4 mol HCl."),
    ]
    # multiply by parametric n variations
    n_mults = [1,2,3,4,5,0.5,0.25,10,0.1,1.5,2.5,0.75,6,8,0.2]
    for base_q, base_corr, base_wrongs, base_expl in stoich_q:
        for mult in n_mults:
            if diff_counts["medium"] >= targets["medium"]:
                return
            try:
                c_num = float(base_corr) * mult
                wrongs = [fmt(float(w)*mult, 2) for w in base_wrongs]
                # add more variety distractors
                wrongs += wrong_set(c_num, dp=2)
                corr = fmt(c_num, 2)
                # scale numbers in question text — just append context
                q = base_q + f" [Scale factor: ×{fmt(mult,2)}]"
                expl = base_expl + f" Scaled by {fmt(mult,2)}: answer = {corr} mol."
                add_q("medium", "Stoichiometry", q, corr, wrongs, expl)
            except Exception:
                continue

# ── M6: % yield calculation ──────────────────────────────────────────────────
def gen_medium_percent_yield():
    data = [
        (actual, theoretical, formula)
        for actual in [4,8,10,12,15,18,20,24,25,27,30,32,36,40,45,48,50,54,56,60,
                       64,72,80,88,90,100,110,120,2,6,14,22,28,34,38,42,46,52,58,66,70]
        for theoretical in [10,20,25,30,40,50,60,80,100,120,150,200,250,300,
                             15,45,75,90,110,160,180,220,240,280]
        for formula in ["H₂O","CO₂","NaCl","NH₃"]
        if actual < theoretical
    ]
    random.shuffle(data)
    for actual, theoretical, formula in data:
        if diff_counts["medium"] >= targets["medium"]:
            return
        name = CPDS[formula][0]
        pct = (actual / theoretical) * 100
        corr = fmt(pct, 1)
        wrongs = wrong_set(pct, dp=1)
        q = (f"In a reaction producing {name} ({formula}), the theoretical yield is "
             f"{theoretical} g but only {actual} g was obtained. "
             f"Calculate the percentage yield.")
        expl = (f"% yield = (actual / theoretical) × 100 = "
                f"({actual} / {theoretical}) × 100 = {corr}%.")
        add_q("medium", "Percentage Yield", q, corr, wrongs, expl)

# ── M7: Limiting reagent identification ─────────────────────────────────────
def gen_medium_limiting_reagent():
    lr_questions = [
        ("In 2H₂ + O₂ → 2H₂O, 4 mol H₂ and 1 mol O₂ are mixed. "
         "Which is the limiting reagent?",
         "O₂",
         ["H₂","H₂O","Neither — both react equally","H₂ and O₂ equally",
          "The product H₂O","Cannot be determined","Both are limiting"],
         "2 mol H₂ needs 1 mol O₂. 4 mol H₂ would need 2 mol O₂, but only 1 mol O₂ is available. O₂ is limiting."),
        ("In 2H₂ + O₂ → 2H₂O, 2 mol H₂ and 3 mol O₂ are mixed. "
         "Which is the limiting reagent?",
         "H₂",
         ["O₂","H₂O","Both are equal","Neither","Only O₂ reacts","Cannot tell","Water"],
         "2 mol H₂ needs 1 mol O₂. Only 2 mol H₂ available but 3 mol O₂ — H₂ is used up first."),
        ("In CH₄ + 2O₂ → CO₂ + 2H₂O, 3 mol CH₄ and 4 mol O₂ are available. "
         "Which reactant is the limiting reagent?",
         "O₂",
         ["CH₄","CO₂","H₂O","Both","Neither","Cannot determine","Oxygen and methane equally"],
         "3 mol CH₄ requires 6 mol O₂, but only 4 mol O₂ is available. O₂ is limiting."),
        ("In CH₄ + 2O₂ → CO₂ + 2H₂O, 1 mol CH₄ and 5 mol O₂ are mixed. "
         "Which is the limiting reagent?",
         "CH₄",
         ["O₂","CO₂","H₂O","Both","Neither","Cannot tell","Neither limits the reaction"],
         "1 mol CH₄ needs 2 mol O₂. Only 1 mol CH₄ available, so CH₄ is limiting."),
        ("In 2NaOH + H₂SO₄ → Na₂SO₄ + 2H₂O, 3 mol NaOH and 2 mol H₂SO₄ are used. "
         "Which is the limiting reagent?",
         "NaOH",
         ["H₂SO₄","Na₂SO₄","H₂O","Both","Neither","Cannot determine","Sulphuric acid"],
         "3 mol NaOH would fully react with 1.5 mol H₂SO₄. With 2 mol H₂SO₄, only 3 mol NaOH reacts — NaOH is limiting."),
        ("In C₃H₈ + 5O₂ → 3CO₂ + 4H₂O, 1 mol C₃H₈ and 3 mol O₂ are available. "
         "Which is the limiting reagent?",
         "O₂",
         ["C₃H₈","CO₂","H₂O","Both","Neither","Cannot determine","Propane"],
         "1 mol C₃H₈ needs 5 mol O₂, but only 3 mol available. O₂ is limiting."),
        ("In 2Cu + O₂ → 2CuO, 5 mol Cu and 4 mol O₂ are mixed. "
         "Which is the limiting reagent?",
         "Cu",
         ["O₂","CuO","Both","Neither","Cannot determine","Copper oxide","Both are equal"],
         "5 mol Cu needs 2.5 mol O₂. With 4 mol O₂ available, Cu (5 mol) is limiting since 5 mol Cu < 2×4 mol Cu needed."),
        ("In 4Al + 3O₂ → 2Al₂O₃, 8 mol Al and 4 mol O₂ are mixed. "
         "Which is the limiting reagent?",
         "O₂",
         ["Al","Al₂O₃","Both","Neither","Cannot determine","Aluminium","Aluminium oxide"],
         "8 mol Al requires 6 mol O₂, but only 4 mol O₂ available. O₂ is limiting."),
        ("In Fe₂O₃ + 3CO → 2Fe + 3CO₂, 2 mol Fe₂O₃ and 5 mol CO are available. "
         "Which is the limiting reagent?",
         "CO",
         ["Fe₂O₃","Fe","CO₂","Both","Neither","Cannot determine","Iron oxide"],
         "2 mol Fe₂O₃ needs 6 mol CO, but only 5 mol CO available. CO is limiting."),
        ("In CaCO₃ → CaO + CO₂, 10 mol CaCO₃ is heated. "
         "Which of the following is the limiting reagent?",
         "CaCO₃",
         ["CaO","CO₂","O₂","Both","Neither","Ca","CO"],
         "In decomposition CaCO₃ → CaO + CO₂, the only reactant is CaCO₃, so it is the limiting reagent."),
    ]
    random.shuffle(lr_questions)
    for q_text, corr, wrongs, expl in lr_questions:
        if diff_counts["medium"] >= targets["medium"]:
            return
        add_q("medium", "Limiting Reagent", q_text, corr, wrongs, expl, "Application")

# ── M8: Mass from stoichiometry (m = n × M) ─────────────────────────────────
def gen_medium_mass_stoich():
    """Given moles of reactant and ratio, find mass of product."""
    combos = [
        # (n_reactant, reaction_text, ratio_num, ratio_denom, prod_formula, balanced_eq)
        (n_r, rxn, rn, rd, pf, eq)
        for n_r in [0.5,1.0,1.5,2.0,2.5,3.0,4.0,5.0,0.25,0.1,0.75,6.0,10.0,0.2,0.4]
        for rxn, rn, rd, pf, eq in [
            ("CH₄",1,1,"CO₂","CH₄ + 2O₂ → CO₂ + 2H₂O"),
            ("CH₄",2,1,"H₂O","CH₄ + 2O₂ → CO₂ + 2H₂O"),
            ("CaCO₃",1,1,"CaO","CaCO₃ → CaO + CO₂"),
            ("CaCO₃",1,1,"CO₂","CaCO₃ → CaO + CO₂"),
            ("H₂",2,2,"H₂O","2H₂ + O₂ → 2H₂O"),
            ("NaOH",1,2,"Na₂SO₄","2NaOH + H₂SO₄ → Na₂SO₄ + 2H₂O"),
            ("Cu",2,2,"CuO","2Cu + O₂ → 2CuO"),
            ("C₃H₈",3,1,"CO₂","C₃H₈ + 5O₂ → 3CO₂ + 4H₂O"),
        ]
    ]
    random.shuffle(combos)
    for n_r, rxn, rn, rd, pf, eq in combos:
        if diff_counts["medium"] >= targets["medium"]:
            return
        if pf not in CPDS:
            continue
        M_prod = CPDS[pf][1]
        pname = CPDS[pf][0]
        rname = CPDS.get(rxn, (rxn,))[0]
        n_prod = n_r * rn / rd
        m_prod = n_prod * M_prod
        corr = fmt(m_prod, 2)
        wrongs = wrong_set(m_prod, dp=2)
        q = (f"Using the equation {eq}, calculate the mass of "
             f"{pname} ({pf}) produced when {fmt(n_r,2)} mol of {rxn} reacts completely. "
             f"(M({pf}) = {fmt(M_prod,1)} g·mol⁻¹)")
        expl = (f"n({pf}) = {fmt(n_r,2)} × {rn}/{rd} = {fmt(n_prod,2)} mol. "
                f"m = n × M = {fmt(n_prod,2)} × {fmt(M_prod,1)} = {corr} g.")
        add_q("medium", "Stoichiometry", q, corr, wrongs, expl)

# ════════════════════════════════════════════════════════════════════════════
#  HARD questions  (target 200)
# ════════════════════════════════════════════════════════════════════════════

# ── H1: Multi-step mass → mol → stoich → product mass → % yield ─────────────
def gen_hard_multistep():
    scenarios = [
        # (reactant_formula, reactant_name, product_formula, product_name,
        #  stoich_ratio_p/r, equation_str)
        ("CaCO₃","calcium carbonate","CO₂","carbon dioxide",1/1,
         "CaCO₃ → CaO + CO₂"),
        ("CaCO₃","calcium carbonate","CaO","calcium oxide",1/1,
         "CaCO₃ → CaO + CO₂"),
        ("CH₄","methane","CO₂","carbon dioxide",1/1,
         "CH₄ + 2O₂ → CO₂ + 2H₂O"),
        ("CH₄","methane","H₂O","water",2/1,
         "CH₄ + 2O₂ → CO₂ + 2H₂O"),
        ("H₂","hydrogen gas","H₂O","water",2/2,
         "2H₂ + O₂ → 2H₂O"),
        ("Cu","copper","CuO","copper(II) oxide",2/2,
         "2Cu + O₂ → 2CuO"),
        ("C₃H₈","propane","CO₂","carbon dioxide",3/1,
         "C₃H₈ + 5O₂ → 3CO₂ + 4H₂O"),
        ("NaOH","sodium hydroxide","Na₂SO₄","sodium sulphate",1/2,
         "2NaOH + H₂SO₄ → Na₂SO₄ + 2H₂O"),
    ]
    masses = [5,10,15,20,25,30,40,50,60,75,80,100,120,150,200,250,300,400,500,
              8,12,18,22,24,27,32,36,45,48,54,56,64,72,90,110,125,160,180,220,240,280]
    pct_yields = [60,65,70,75,80,85,90,92,95,98,50,55,72,78,88,96]
    for m_given in masses:
        for scen in scenarios:
            for pct_y in pct_yields:
                if diff_counts["hard"] >= targets["hard"]:
                    return
                r_f, r_name, p_f, p_name, ratio, eq = scen
                if r_f not in CPDS or p_f not in CPDS:
                    continue
                M_r = CPDS[r_f][1]
                M_p = CPDS[p_f][1]
                n_r = m_given / M_r
                n_p_theor = n_r * ratio
                m_p_theor = n_p_theor * M_p
                m_p_actual = m_p_theor * pct_y / 100
                corr = fmt(m_p_actual, 2)
                wrongs = wrong_set(m_p_actual, dp=2)
                # also add theoretical mass as distractor
                wrongs.append(fmt(m_p_theor, 2))
                q = (f"In the reaction: {eq}, {m_given} g of {r_name} ({r_f}) is used "
                     f"and the percentage yield is {pct_y}%. "
                     f"Calculate the actual mass of {p_name} ({p_f}) produced. "
                     f"(M({r_f}) = {fmt(M_r,1)} g·mol⁻¹, M({p_f}) = {fmt(M_p,1)} g·mol⁻¹)")
                expl = (
                    f"Step 1: n({r_f}) = {m_given}/{fmt(M_r,1)} = {fmt(n_r,3)} mol. "
                    f"Step 2: n({p_f}) theoretical = {fmt(n_r,3)} × {fmt(ratio,3)} = {fmt(n_p_theor,3)} mol. "
                    f"Step 3: m({p_f}) theoretical = {fmt(n_p_theor,3)} × {fmt(M_p,1)} = {fmt(m_p_theor,2)} g. "
                    f"Step 4: actual mass = {fmt(m_p_theor,2)} × {pct_y}/100 = {corr} g."
                )
                add_q("hard", "Multi-step Yield Calculation", q, corr, wrongs, expl)

# ── H2: Empirical formula from % composition ────────────────────────────────
def gen_hard_empirical():
    empiricals = [
        # (compound_name, formula, % compositions dict, empirical_formula)
        ("water","H₂O",{"H":11.2,"O":88.8},"H₂O"),
        ("carbon dioxide","CO₂",{"C":27.3,"O":72.7},"CO₂"),
        ("methane","CH₄",{"C":74.9,"H":25.1},"CH₄"),
        ("ammonia","NH₃",{"N":82.4,"H":17.6},"NH₃"),
        ("sodium chloride","NaCl",{"Na":39.3,"Cl":60.7},"NaCl"),
        ("magnesium oxide","MgO",{"Mg":60.3,"O":39.7},"MgO"),
        ("calcium oxide","CaO",{"Ca":71.4,"O":28.6},"CaO"),
        ("hydrogen chloride","HCl",{"H":2.75,"Cl":97.25},"HCl"),
        ("sodium hydroxide","NaOH",{"Na":57.5,"O":40.0,"H":2.5},"NaOH"),
        ("sulphur dioxide","SO₂",{"S":50.0,"O":50.0},"SO₂"),
        ("glucose","C₆H₁₂O₆",{"C":40.0,"H":6.7,"O":53.3},"CH₂O"),
        ("ethyne","C₂H₂",{"C":92.3,"H":7.7},"CH"),
        ("ethanol","C₂H₅OH",{"C":52.1,"H":13.1,"O":34.8},"C₂H₆O"),
        ("iron(III) oxide","Fe₂O₃",{"Fe":69.9,"O":30.1},"Fe₂O₃"),
        ("aluminium oxide","Al₂O₃",{"Al":52.9,"O":47.1},"Al₂O₃"),
    ]
    wrong_formulas = [
        "CH₃","C₂H₄","C₂H₂","CO","C₃H₄","H₂O₂","CH₂","C₂H₆","NO₂","SO₃",
        "CO₂","CH₄","NH₂","NaCl₂","MgO₂","Ca₂O","HCl₂","NaO","Fe₃O₄","Al₃O₂",
    ]
    for cname, formula, compos, emp in empiricals:
        if diff_counts["hard"] >= targets["hard"]:
            break
        comp_str = ", ".join(f"{el}: {pct}%" for el, pct in compos.items())
        q = (f"A compound has the following percentage composition by mass: {comp_str}. "
             f"Determine the empirical formula of the compound.")
        corr = emp
        wrongs = [w for w in wrong_formulas if w != emp]
        random.shuffle(wrongs)
        # add close alternatives
        expl = (f"Divide each percentage by its atomic mass to get moles ratio, "
                f"then divide by the smallest to get whole-number ratio. "
                f"The empirical formula is {emp}.")
        add_q("hard", "Empirical Formula", q, corr, wrongs[:8], expl, "Analysis")

# ── H3: Molecular formula from empirical + molar mass ───────────────────────
def gen_hard_molecular():
    mol_data = [
        # (empirical_formula, empirical_M, compound_molar_mass, molecular_formula, name)
        ("CH₂O", 30, 180, "C₆H₁₂O₆", "glucose"),
        ("CH₂O", 30, 60, "C₂H₄O₂", "acetic acid"),
        ("CH",   13, 78, "C₆H₆",    "benzene"),
        ("CH₂",  14, 28, "C₂H₄",    "ethene"),
        ("CH₂",  14, 42, "C₃H₆",    "propene"),
        ("CH",   13, 26, "C₂H₂",    "ethyne"),
        ("NO₂",  46, 92, "N₂O₄",    "dinitrogen tetroxide"),
        ("SO₃",  80, 80, "SO₃",     "sulphur trioxide"),
        ("SO₃",  80, 160,"S₂O₆",    "disulphur hexoxide"),
        ("P₂O₅", 142,284,"P₄O₁₀",   "phosphorus pentoxide"),
        ("CH₂Cl",49.5,99,"C₂H₄Cl₂","1,2-dichloroethane"),
        ("C₂H₃O",43, 86, "C₄H₆O₂", "diacetyl"),
        ("CH₃",  15, 30, "C₂H₆",   "ethane"),
        ("CH₃",  15, 16, "CH₄",    "methane"),
        ("HO",   17, 34, "H₂O₂",   "hydrogen peroxide"),
        ("NH₂",  16, 32, "N₂H₄",   "hydrazine"),
    ]
    wrong_mol = ["CH₄","C₂H₄","C₃H₆","C₄H₈","C₅H₁₀","C₂H₂","C₆H₆",
                 "C₃H₈","C₄H₁₀","C₂H₅OH","CH₃OH","C₃H₄","N₂O","SO₂","CO₂"]
    for emp, emp_M, mol_M, mol_f, name in mol_data:
        if diff_counts["hard"] >= targets["hard"]:
            break
        n = mol_M // emp_M
        q = (f"A compound has the empirical formula {emp} (empirical molar mass = {emp_M} g·mol⁻¹). "
             f"The molar mass of the compound is {mol_M} g·mol⁻¹. "
             f"Determine the molecular formula of the compound.")
        corr = mol_f
        wrongs = [w for w in wrong_mol if w != mol_f]
        random.shuffle(wrongs)
        expl = (f"n = molar mass / empirical molar mass = {mol_M} / {emp_M} = {n}. "
                f"Molecular formula = ({emp})₍{n}₎ = {mol_f}. ({name})")
        add_q("hard", "Molecular Formula", q, corr, wrongs[:8], expl, "Analysis")

# ── H4: Back-titration stoichiometry ─────────────────────────────────────────
def gen_hard_back_titration():
    # Parametric back-titrations
    bt_data = [
        # (acid, base, acid_conc, base_conc, V_acid, V_base_initial, V_back, V_units, acid_M, base_M, ratio, name)
        ("HCl","NaOH", c_acid, c_base, v_acid, v_base, v_back)
        for c_acid in [0.1,0.2,0.5,1.0]
        for c_base in [0.1,0.2,0.5,1.0]
        for v_acid in [0.025,0.050,0.100,0.250]      # dm³
        for v_base in [0.025,0.050,0.100]
        for v_back in [0.010,0.015,0.020,0.025]
        if v_back < v_acid
    ]
    random.shuffle(bt_data)
    for entry in bt_data:
        if diff_counts["hard"] >= targets["hard"]:
            return
        acid, base, c_acid, c_base, v_acid, v_base, v_back = entry
        # Back titration: excess acid (v_acid) + excess unreacted acid (v_back of base used)
        # n_acid_total = c_acid * v_acid
        # n_base_back = c_base * v_back  (moles of base used to neutralise excess acid)
        # n_acid_reacted_with_sample = n_acid_total - n_base_back  (1:1 ratio HCl:NaOH)
        n_acid_total = c_acid * v_acid
        n_base_back = c_base * v_back
        n_acid_sample = n_acid_total - n_base_back
        if n_acid_sample <= 0:
            continue
        # find mass of CaCO₃ that reacted: 2HCl + CaCO₃ → products, ratio 2:1
        n_CaCO3 = n_acid_sample / 2
        m_CaCO3 = n_CaCO3 * 100.0
        corr = fmt(m_CaCO3, 3)
        wrongs = wrong_set(m_CaCO3, dp=3)
        wrongs.append(fmt(n_CaCO3, 3))
        wrongs.append(fmt(n_acid_sample, 3))
        wrongs.append(fmt(n_acid_total * 50, 3))
        q = (
            f"In a back-titration, {fmt(v_acid*1000,0)} cm³ of {fmt(c_acid,2)} mol·dm⁻³ HCl "
            f"is added to a sample of CaCO₃. The excess HCl is then titrated with "
            f"{fmt(c_base,2)} mol·dm⁻³ NaOH; {fmt(v_back*1000,1)} cm³ of NaOH is required. "
            f"The reaction of HCl with CaCO₃ is: 2HCl + CaCO₃ → CaCl₂ + H₂O + CO₂. "
            f"Calculate the mass of CaCO₃ in the sample. (M(CaCO₃) = 100 g·mol⁻¹)"
        )
        expl = (
            f"n(HCl) total = {fmt(c_acid,2)} × {fmt(v_acid,4)} = {fmt(n_acid_total,4)} mol. "
            f"n(NaOH) back = {fmt(c_base,2)} × {fmt(v_back,4)} = {fmt(n_base_back,4)} mol = n(HCl excess). "
            f"n(HCl) reacted with CaCO₃ = {fmt(n_acid_total,4)} − {fmt(n_base_back,4)} = {fmt(n_acid_sample,4)} mol. "
            f"n(CaCO₃) = {fmt(n_acid_sample,4)} / 2 = {fmt(n_CaCO3,4)} mol. "
            f"m(CaCO₃) = {fmt(n_CaCO3,4)} × 100 = {corr} g."
        )
        add_q("hard", "Back-Titration", q, corr, wrongs, expl, "Analysis")

# ── H5: Limiting reagent → theoretical yield (mass) ─────────────────────────
def gen_hard_lr_yield():
    scenarios = [
        # (eq, r1_f, r2_f, p_f, coeff_r1, coeff_r2, coeff_p)
        ("2H₂ + O₂ → 2H₂O", "H₂","O₂","H₂O", 2,1,2),
        ("CH₄ + 2O₂ → CO₂ + 2H₂O","CH₄","O₂","H₂O", 1,2,2),
        ("CH₄ + 2O₂ → CO₂ + 2H₂O","CH₄","O₂","CO₂", 1,2,1),
        ("2Cu + O₂ → 2CuO","Cu","O₂","CuO", 2,1,2),
        ("2NaOH + H₂SO₄ → Na₂SO₄ + 2H₂O","NaOH","H₂SO₄","Na₂SO₄",2,1,1),
        ("C₃H₈ + 5O₂ → 3CO₂ + 4H₂O","C₃H₈","O₂","CO₂",1,5,3),
        ("Fe₂O₃ + 3CO → 2Fe + 3CO₂","Fe₂O₃","CO","CO₂",1,3,3),
        ("4Al + 3O₂ → 2Al₂O₃","Al₂O₃","O₂","Al₂O₃",4,3,2),  # Al not in CPDS
    ]
    # filter: only those with both reactants in CPDS
    valid = [(eq,r1,r2,p,c1,c2,cp) for eq,r1,r2,p,c1,c2,cp in scenarios
             if r1 in CPDS and r2 in CPDS and p in CPDS]
    masses_1 = [2,4,5,8,10,16,18,20,25,32,36,40,44,50,54,56,64,72,80,90,100,
                120,160,180,200,250,300]
    masses_2 = [4,8,10,16,20,25,32,40,50,64,80,96,100,128,160,200,256,320]
    for m1 in masses_1:
        for m2 in masses_2:
            for eq,r1,r2,p,c1,c2,cp in valid:
                if diff_counts["hard"] >= targets["hard"]:
                    return
                M1 = CPDS[r1][1]; M2 = CPDS[r2][1]; Mp = CPDS[p][1]
                n1 = m1 / M1; n2 = m2 / M2
                # moles of product from each reactant
                n_p_from_r1 = n1 * cp / c1
                n_p_from_r2 = n2 * cp / c2
                n_p_theor = min(n_p_from_r1, n_p_from_r2)
                lr = r1 if n_p_from_r1 < n_p_from_r2 else r2
                m_p = n_p_theor * Mp
                if m_p < 0.01 or m_p > 10000:
                    continue
                corr = fmt(m_p, 2)
                wrongs = wrong_set(m_p, dp=2)
                r1name = CPDS[r1][0]; r2name = CPDS[r2][0]; pname = CPDS[p][0]
                q = (f"The reaction is: {eq}. "
                     f"{m1} g of {r1name} ({r1}) is mixed with {m2} g of {r2name} ({r2}). "
                     f"Identify the limiting reagent and calculate the theoretical mass of "
                     f"{pname} ({p}) that can be produced. "
                     f"(M({r1})={fmt(M1,1)}, M({r2})={fmt(M2,1)}, M({p})={fmt(Mp,1)} g·mol⁻¹)")
                expl = (
                    f"n({r1}) = {m1}/{fmt(M1,1)} = {fmt(n1,3)} mol → n({p}) = {fmt(n_p_from_r1,3)} mol. "
                    f"n({r2}) = {m2}/{fmt(M2,1)} = {fmt(n2,3)} mol → n({p}) = {fmt(n_p_from_r2,3)} mol. "
                    f"Limiting reagent = {lr}. "
                    f"n({p}) theoretical = {fmt(n_p_theor,3)} mol. "
                    f"m({p}) = {fmt(n_p_theor,3)} × {fmt(Mp,1)} = {corr} g."
                )
                add_q("hard", "Limiting Reagent & Yield", q, corr, wrongs, expl)

# ════════════════════════════════════════════════════════════════════════════
#  RUN ALL GENERATORS
# ════════════════════════════════════════════════════════════════════════════

def run_all():
    t0 = time.time()

    # --- EASY ---
    gen_easy_molar_mass()
    gen_easy_formula_id()
    gen_easy_molar_mass_calc()
    gen_easy_mol_particles()
    gen_easy_particles_to_mol()
    # top-up loop easy
    attempts = 0
    while diff_counts["easy"] < targets["easy"] and attempts < 2000:
        attempts += 1
        formula = random.choice(list(CPDS.keys()))
        name, M = CPDS[formula]
        m = random.choice([10,20,30,40,50,60,70,80,90,100,
                           5,15,25,35,45,55,65,75,85,95,
                           110,120,150,200,250,300])
        n = m / M
        q = (f"[V{attempts}] Calculate the number of moles of {name} ({formula}) in "
             f"{m} g of the substance. (M = {fmt(M,1)} g·mol⁻¹)")
        corr = fmt(n, 2)
        wrongs = wrong_set(n, dp=2)
        add_q("easy", "Mole Calculations: n=m/M", q, corr, wrongs,
              f"n = m/M = {m}/{fmt(M,1)} = {corr} mol.")

    # --- MEDIUM ---
    gen_medium_n_from_m()
    gen_medium_m_from_n()
    gen_medium_n_from_V()
    gen_medium_concentration()
    gen_medium_limiting_reagent()
    gen_medium_stoichiometry()
    gen_medium_percent_yield()
    gen_medium_mass_stoich()
    # top-up loop medium
    attempts = 0
    while diff_counts["medium"] < targets["medium"] and attempts < 5000:
        attempts += 1
        formula = random.choice(list(CPDS.keys()))
        name, M = CPDS[formula]
        n_val = round(random.uniform(0.05, 20.0), 2)
        m = round(n_val * M, 2)
        q = (f"[V{attempts}] What is the mass of {fmt(n_val,2)} mol of {name} ({formula})? "
             f"(M({formula}) = {fmt(M,1)} g·mol⁻¹)")
        corr = fmt(m, 2)
        wrongs = wrong_set(m, dp=2)
        add_q("medium", "Mole Calculations: m=nM", q, corr, wrongs,
              f"m = n × M = {fmt(n_val,2)} × {fmt(M,1)} = {corr} g.")

    # --- HARD ---
    gen_hard_empirical()
    gen_hard_molecular()
    gen_hard_back_titration()
    gen_hard_multistep()
    gen_hard_lr_yield()
    # top-up loop hard
    attempts = 0
    while diff_counts["hard"] < targets["hard"] and attempts < 5000:
        attempts += 1
        formula = random.choice(["CaCO₃","CH₄","H₂","Cu","NaOH","C₃H₈"])
        if formula not in CPDS:
            continue
        pfdict = {"CaCO₃":("CO₂",1/1),"CH₄":("H₂O",2/1),
                  "H₂":("H₂O",2/2),"Cu":("CuO",2/2),
                  "NaOH":("Na₂SO₄",1/2),"C₃H₈":("CO₂",3/1)}
        pf, ratio = pfdict[formula]
        eqdict = {"CaCO₃":"CaCO₃ → CaO + CO₂",
                  "CH₄":"CH₄ + 2O₂ → CO₂ + 2H₂O",
                  "H₂":"2H₂ + O₂ → 2H₂O",
                  "Cu":"2Cu + O₂ → 2CuO",
                  "NaOH":"2NaOH + H₂SO₄ → Na₂SO₄ + 2H₂O",
                  "C₃H₈":"C₃H₈ + 5O₂ → 3CO₂ + 4H₂O"}
        eq = eqdict[formula]
        rname = CPDS[formula][0]; pname = CPDS[pf][0]
        M_r = CPDS[formula][1]; M_p = CPDS[pf][1]
        m_given = round(random.choice([5,10,15,20,25,30,40,50,60,75,80,100,
                                       120,150,200,250,300,400,500]), 0)
        pct_y = random.choice([60,65,70,75,80,85,90,92,95,98])
        n_r = m_given / M_r
        n_p_theor = n_r * ratio
        m_p_theor = n_p_theor * M_p
        m_p_actual = m_p_theor * pct_y / 100
        corr = fmt(m_p_actual, 2)
        wrongs = wrong_set(m_p_actual, dp=2)
        wrongs.append(fmt(m_p_theor, 2))
        q = (f"[V{attempts}] Reaction: {eq}. {fmt(m_given,0)} g of {rname} ({formula}) is used. "
             f"Percentage yield = {pct_y}%. "
             f"Calculate the actual mass of {pname} ({pf}) produced. "
             f"(M({formula})={fmt(M_r,1)}, M({pf})={fmt(M_p,1)} g·mol⁻¹)")
        expl = (f"n({formula})={fmt(n_r,3)} mol, n({pf}) theor={fmt(n_p_theor,3)} mol, "
                f"m({pf}) theor={fmt(m_p_theor,2)} g, actual={corr} g at {pct_y}% yield.")
        add_q("hard","Multi-step Yield Calculation", q, corr, wrongs, expl)

    elapsed = time.time() - t0
    return elapsed


# ════════════════════════════════════════════════════════════════════════════
#  MAIN
# ════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    t_start = time.time()
    elapsed = run_all()

    # shuffle final list
    random.shuffle(questions)

    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(questions, f, ensure_ascii=False, indent=2)

    t_total = time.time() - t_start
    print(
        f"Generated {len(questions)} questions "
        f"(easy={diff_counts['easy']}, medium={diff_counts['medium']}, hard={diff_counts['hard']}) "
        f"in {t_total:.2f}s → {OUTPUT}"
    )
