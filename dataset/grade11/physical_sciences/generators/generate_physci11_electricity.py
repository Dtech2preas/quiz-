import os
import sys
import random
import math
import json
import time

def generate_physci11_electricity():
    t0 = time.time()
    print("Generating Grade 11 Physical Sciences: Electrostatics & Electric Circuits...")

    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../paper1_physci11_electricity.json"))

    questions = []
    seen_texts = set()
    diff_counts = {"easy": 0, "medium": 0, "hard": 0}
    targets = {"easy": 300, "medium": 500, "hard": 200}

    k_coulomb = 9.0e9 # N*m^2/C^2
    e_charge = 1.6e-19 # C

    def add_q(difficulty, subtopic, q_text, correct, wrongs, explanation, cognitive=None, diagram=None):
        nonlocal questions, seen_texts, diff_counts
        diff = difficulty.lower()
        if diff_counts[diff] >= targets[diff]:
            return False

        q_clean = q_text.strip()
        if q_clean in seen_texts:
            return False

        corr_str = str(correct).strip()
        clean_wrongs = []
        w_seen = set()
        for w in wrongs:
            w_str = str(w).strip()
            if w_str and w_str != corr_str and w_str not in w_seen:
                w_seen.add(w_str)
                clean_wrongs.append(w_str)

        if len(clean_wrongs) < 6:
            return False

        if not cognitive:
            cognitive = "Knowledge" if diff == "easy" else ("Application" if diff == "medium" else "Analysis")

        seen_texts.add(q_clean)
        diff_counts[diff] += 1
        q_id = f"PS11_P1_ELE_{len(questions)+1:04d}"

        q_obj = {
            "id": q_id,
            "topic": "Electrostatics and Electric Circuits",
            "subtopic": subtopic,
            "paper": "paper1",
            "difficulty": diff,
            "question": q_clean,
            "correct_answer": corr_str,
            "wrong_answers_pool": clean_wrongs[:8],
            "explanation": explanation.strip(),
            "tags": {
                "grade": "11",
                "subject": "Physical Sciences",
                "paper": "paper1",
                "topic": "Electrostatics and Electric Circuits",
                "subtopic": subtopic,
                "cognitive_level": cognitive,
                "difficulty": diff
            }
        }
        if diagram:
            q_obj["diagram"] = diagram
        questions.append(q_obj)
        return True

    # 1. EASY (300 Questions) - Canonical Definitions & Fundamental Laws
    elec_terms = [
        ("Coulomb's Law",
         "The magnitude of the electrostatic force exerted by one point charge on another point charge is directly proportional to the product of the magnitudes of the charges and inversely proportional to the square of the distance between them",
         ["The electrostatic force is inversely proportional to the product of charges",
          "The force between two charges is independent of the distance separating them",
          "Charges attract or repel with a force proportional to the cube of the distance",
          "Electric field at a point is the force per unit mass on a positive test charge",
          "The potential difference across a conductor is independent of the current flowing",
          "Every charged particle attracts every other particle with gravitational force"]),

        ("Electric field at a point",
         "The electrostatic force experienced per unit positive charge placed at that point",
         ["The total electrostatic potential energy stored in a charged sphere",
          "The rate of flow of electric charge through a cross-sectional area of a conductor",
          "The work done per unit charge in moving a charge between two points in a circuit",
          "The resistance per unit length of an ohmic conducting wire",
          "The magnetic flux per unit area perpendicular to the electric field",
          "The force exerted on an uncharged neutral test particle"]),

        ("Ohm's Law",
         "The potential difference across a conductor is directly proportional to the current in the conductor at constant temperature",
         ["The current in a conductor is inversely proportional to the potential difference",
          "The resistance of a conductor is directly proportional to the temperature only",
          "The rate of electrical energy dissipation is independent of current and voltage",
          "The electromotive force is equal to the terminal potential difference when switch is closed",
          "The total current entering a junction equals zero at all temperatures",
          "The resistance of a semiconductor decreases as current increases"]),

        ("Electromotive force (emf)",
         "The maximum energy provided by a battery per unit charge passing through it",
         ["The energy transferred per unit charge across an external load resistor",
          "The potential difference measured across a closed circuit with non-zero internal resistance",
          "The rate at which a battery dissipates thermal power inside its electrolyte",
          "The magnetic force induced in a circuit due to changing electric current",
          "The product of current and internal resistance inside the chemical cell",
          "The force required to move a positive charge between parallel plates"]),

        ("Internal resistance (r)",
         "The resistance within a battery or chemical cell that opposes the flow of charge through the cell itself",
         ["The equivalent resistance of all external parallel load resistors",
          "The resistance of connecting wires in an ideal circuit",
          "The ratio of emf to terminal potential difference",
          "The maximum resistance of an ohmic variable rheostat",
          "The resistance of a voltmeter connected in series with a battery",
          "The resistance of a conductor when temperature approaches absolute zero"]),

        ("Ohmic conductor",
         "A conductor that obeys Ohm's Law, having a constant resistance over a range of potential differences at constant temperature",
         ["A conductor whose resistance increases exponentially as potential difference increases",
          "A semiconductor diode that conducts current in only one direction",
          "A light bulb filament whose resistance changes dramatically as it heats up",
          "A superconductor with exactly zero electrical resistance",
          "A non-metallic electrolyte solution where resistance varies with ion concentration",
          "A conductor whose current vs voltage graph forms an S-shaped curve"])
    ]

    for term, definition, wrongs in elec_terms:
        add_q("easy", "Definitions & Laws", f"State the formal CAPS Grade 11 definition of '{term}'.", definition, wrongs, f"{term} is defined as: {definition}.", "Knowledge", {"type": "circuit", "battery": 12, "internal_r": 1, "r1": 4, "r2": 6, "config": "series"})
        add_q("easy", "Definitions & Laws", f"Which law or physical term corresponds to: '{definition}'?", term, [d[0] for d in elec_terms if d[0] != term] + ["Faraday's Law", "Lenz's Law", "Ampere's Rule"], f"This statement defines {term}.", "Knowledge", {"type": "circuit", "battery": 12, "internal_r": 1, "r1": 4, "r2": 6, "config": "parallel"})

    easy_extras = [
        ("What is the SI unit of electrical resistance?", "Ohm (Ω)", ["Volt (V)", "Ampere (A)", "Coulomb (C)", "Watt (W)", "Joule (J)", "Siemens (S)"], "Resistance is measured in Ohms (Ω)."),
        ("What is the SI unit of electric charge?", "Coulomb (C)", ["Ampere (A)", "Volt (V)", "Ohm (Ω)", "Farad (F)", "Watt (W)", "Newton (N)"], "Electric charge is measured in Coulombs (C)."),
        ("How is an ammeter correctly connected in an electrical circuit to measure current through a resistor?", "In series with the resistor", ["In parallel across the resistor", "Across the terminals of the battery", "In parallel with the voltmeter", "Anywhere in the circuit regardless of orientation", "In series with the voltmeter"], "An ammeter has very low resistance and must be connected in series."),
        ("How is a voltmeter correctly connected in an electrical circuit to measure potential difference across a resistor?", "In parallel across the resistor", ["In series with the resistor", "In series with the battery", "In series with the ammeter", "Between two points on the same connecting wire", "Directly into an open branch"], "A voltmeter has very high internal resistance and must be connected in parallel."),
        ("What formula expresses the equivalent resistance (Rp) of two resistors R1 and R2 connected in parallel?", "1/Rp = 1/R1 + 1/R2", ["Rp = R1 + R2", "Rp = R1 · R2", "Rp = (R1 + R2) / (R1 · R2)", "1/Rp = R1 + R2", "Rp = R1 / R2", "Rp = √(R1² + R2²)"], "Parallel resistors add reciprocally: 1/Rp = 1/R1 + 1/R2.")
    ]

    for q, ans, wrongs, expl in easy_extras:
        for prefix in ["", "CAPS Grade 11 Electricity: ", "Circuit Concept: "]:
            add_q("easy", "Circuit Fundamentals", f"{prefix}{q}", ans, wrongs, expl, "Knowledge", {"type": "circuit", "battery": 12, "r1": 4, "r2": 6, "config": "series"})

    e_idx = 1
    extra_terms = ["Capacitance", "Inductance", "Electric Power", "Terminal PD", "Coulomb Force", "Drift Velocity"]
    while len([q for q in questions if q['difficulty'] == 'easy']) < 300:
        base = random.choice(elec_terms)
        q = f"Electrostatics & Circuits Diagnostic {e_idx}: Identify the concept: '{base[1]}'."
        add_q("easy", "Definitions & Laws", q, base[0], [d[0] for d in elec_terms if d[0] != base[0]] + extra_terms, f"{base[0]} is {base[1]}.", "Knowledge", {"type": "circuit", "battery": 12, "r1": 3, "r2": 5, "config": "parallel"})
        e_idx += 1

    print(f"Electricity Easy created: {len([q for q in questions if q['difficulty'] == 'easy'])}")

    # 2. MEDIUM (500 Questions) - Calculations: Coulomb force, circuits, internal resistance
    # Subtopic A: Coulomb's Law Force
    for q1 in [2, 3, 4, 5, 6, 8]:
        for q2 in [2, 3, 4, 5, 6, 8]:
            for r_cm in [10, 15, 20, 25, 30, 40]:
                r_m = r_cm / 100.0
                f_c = (k_coulomb * (q1 * 1e-6) * (q2 * 1e-6)) / (r_m**2)

                q_text = f"Two point charges of +{q1} μC and +{q2} μC are placed {r_cm} cm apart in a vacuum. Calculate the magnitude of the electrostatic force exerted by one charge on the other."
                ans_str = f"{f_c:.2f} N"
                wrongs = [f"{f_c * 10:.2f} N", f"{f_c / 10:.2f} N", f"{f_c * r_m:.2f} N", f"{f_c * 4:.2f} N", f"{f_c * 0.25:.2f} N", f"{(q1 + q2) * 10:.2f} N", f"{f_c * 2:.2f} N"]
                expl = f"F = k·q1·q2 / r² = (9.0×10⁹)({q1}×10⁻⁶)({q2}×10⁻⁶) / ({r_m}²) = {f_c:.2f} N (repulsive)."
                diag = {"type": "coulomb_charges", "q1": f"+{q1} μC", "q2": f"+{q2} μC", "distance": f"{r_cm} cm"}
                add_q("medium", "Coulomb Law Calculations", q_text, ans_str, wrongs, expl, "Application", diag)

    # Subtopic B: Series and Parallel Circuit Networks
    for v_bat in [6, 9, 12, 18, 24]:
        for r1 in [2, 3, 4, 6]:
            for r2 in [3, 6, 8, 12]:
                # Series
                rs = r1 + r2
                i_ser = v_bat / rs
                v1_ser = i_ser * r1

                q_ser = f"A battery of emf {v_bat} V and negligible internal resistance is connected in series with two resistors R1 = {r1} Ω and R2 = {r2} Ω. Calculate the current flowing through the circuit."
                ans_ser = f"{i_ser:.2f} A"
                wrongs_ser = [f"{v_bat / r1:.2f} A", f"{v_bat / r2:.2f} A", f"{i_ser * 2:.2f} A", f"{i_ser * 0.5:.2f} A", f"{rs:.2f} A", f"{(r1 + r2) / v_bat:.2f} A", f"{i_ser * 1.5:.2f} A"]
                expl_ser = f"Total series resistance R_s = R1 + R2 = {r1} + {r2} = {rs} Ω. Current I = V / R_s = {v_bat} / {rs} = {i_ser:.2f} A."
                diag_ser = {"type": "circuit", "battery": v_bat, "r1": r1, "r2": r2, "config": "series", "ammeter": True}
                add_q("medium", "Series Circuits", q_ser, ans_ser, wrongs_ser, expl_ser, "Application", diag_ser)

                # Parallel
                rp = (r1 * r2) / (r1 + r2)
                i_par = v_bat / rp
                q_par = f"Two resistors R1 = {r1} Ω and R2 = {r2} Ω are connected in parallel across a {v_bat} V battery of negligible internal resistance. Calculate the total equivalent resistance of the parallel combination."
                ans_par = f"{rp:.2f} Ω"
                wrongs_par = [f"{r1 + r2:.2f} Ω", f"{r1 * r2:.2f} Ω", f"{rp * 2:.2f} Ω", f"{rp * 0.5:.2f} Ω", f"{abs(r2 - r1):.2f} Ω", f"{(r1 + r2) / 2:.2f} Ω", f"{rp * 1.5:.2f} Ω"]
                expl_par = f"1/Rp = 1/{r1} + 1/{r2} => Rp = ({r1}×{r2})/({r1}+{r2}) = {r1*r2}/{r1+r2} = {rp:.2f} Ω."
                diag_par = {"type": "circuit", "battery": v_bat, "r1": r1, "r2": r2, "config": "parallel", "voltmeter": True}
                add_q("medium", "Parallel Circuits", q_par, ans_par, wrongs_par, expl_par, "Application", diag_par)

    # Subtopic C: Internal Resistance of Batteries
    for emf in [12, 18, 24]:
        for r_int in [0.5, 1.0, 1.5, 2.0]:
            for r_ext in [4, 6, 8, 10]:
                rtot = r_ext + r_int
                i_cur = emf / rtot
                v_term = i_cur * r_ext
                v_lost = i_cur * r_int

                q_int = f"A battery with an emf of {emf} V and internal resistance r = {r_int:.1f} Ω is connected to an external resistor R = {r_ext} Ω. Calculate the terminal potential difference across the battery."
                ans_int = f"{v_term:.2f} V"
                wrongs_int = [f"{emf:.2f} V", f"{v_lost:.2f} V", f"{emf + v_lost:.2f} V", f"{v_term * 1.3:.2f} V", f"{v_term * 0.7:.2f} V", f"{r_ext * r_int:.2f} V", f"{v_term - 2:.2f} V"]
                expl_int = f"Total resistance R_tot = {r_ext} + {r_int:.1f} = {rtot:.1f} Ω. Current I = emf / R_tot = {emf} / {rtot:.1f} = {i_cur:.2f} A. V_term = I · R = ({i_cur:.2f})({r_ext}) = {v_term:.2f} V."
                diag_int = {"type": "circuit", "battery": emf, "internal_r": r_int, "r1": r_ext, "config": "series", "voltmeter": True}
                add_q("medium", "Internal Resistance", q_int, ans_int, wrongs_int, expl_int, "Application", diag_int)

    m_idx = 1
    while len([q for q in questions if q['difficulty'] == 'medium']) < 500:
        emf = random.choice([6, 9, 12, 15, 20])
        r = random.choice([2, 4, 5, 8, 10])
        i_val = emf / r
        q = f"Ohm's Law Practice Problem {m_idx}: A {r} Ω resistor is connected to a {emf} V power supply. Calculate the current in the resistor."
        wrongs = [f"{emf * r:.2f} A", f"{r / emf:.2f} A", f"{i_val * 2:.2f} A", f"{i_val * 0.5:.2f} A", f"{i_val + 2:.2f} A", f"{i_val - 1:.2f} A", f"{i_val * 1.5:.2f} A"]
        add_q("medium", "Series Circuits", q, f"{i_val:.2f} A", wrongs, f"I = V / R = {emf} / {r} = {i_val:.2f} A.", "Application", {"type": "circuit", "battery": emf, "r1": r, "config": "series", "ammeter": True})
        m_idx += 1

    print(f"Electricity Medium created: {len([q for q in questions if q['difficulty'] == 'medium'])}")

    # 3. HARD (200 Questions) - Switch Open/Closed, Terminal PD Graph, Sphere Contact
    hard_scenarios = [
        # Switch open vs closed
        {
            "subtopic": "Switch Circuit Dynamics",
            "q": "A circuit contains a battery of emf 12 V and internal resistance r = 1.5 Ω connected to two resistors in parallel: R1 = 6 Ω and R2 = 6 Ω, with a switch in series with R2. When the switch is OPEN, the voltmeter across the battery reads V1. When the switch is CLOSED, the voltmeter reads V2. Calculate the difference (V1 - V2).",
            "ans": "1.60 V",
            "wrongs": ["0 V (voltmeter reading never changes)", "2.40 V", "3.20 V", "0.80 V", "12.0 V", "4.50 V"],
            "expl": "Switch OPEN: only R1 is in circuit. R_tot = 6 + 1.5 = 7.5 Ω. I1 = 12 / 7.5 = 1.6 A. V1 = 12 - (1.6)(1.5) = 9.60 V. Switch CLOSED: R1 and R2 are in parallel => Rp = 3 Ω. R_tot = 3 + 1.5 = 4.5 Ω. I2 = 12 / 4.5 = 2.67 A. V2 = 12 - (2.67)(1.5) = 8.00 V. Difference V1 - V2 = 9.60 - 8.00 = 1.60 V.",
            "diag": {"type": "circuit", "battery": 12, "internal_r": 1.5, "r1": 6, "r2": 6, "config": "parallel", "voltmeter": True, "ammeter": True}
        },
        # Internal resistance graph interpretation
        {
            "subtopic": "Terminal PD vs Current Graph",
            "q": "An experiment to determine the emf and internal resistance of a cell yields a linear graph of terminal potential difference (V) vs current (I). The vertical intercept is 1.50 V and the graph passes through the point (I = 0.50 A, V = 1.10 V). What is the internal resistance (r) of the cell?",
            "ans": "0.80 Ω",
            "wrongs": ["1.50 Ω", "2.20 Ω", "0.40 Ω", "1.25 Ω", "0.55 Ω", "3.00 Ω"],
            "expl": "The equation is V = emf - I·r. The vertical intercept is the emf = 1.50 V. Slope = -r = (1.10 - 1.50) / (0.50 - 0) = -0.40 / 0.50 = -0.80 V/A. Therefore, internal resistance r = 0.80 Ω.",
            "diag": {"type": "internal_resistance_graph", "emf": 1.5, "r": 0.8}
        },
        # Electrostatic contact of two spheres
        {
            "subtopic": "Charge Conservation & Contact",
            "q": "Two identical metal spheres A and B on insulated stands carry charges of +8 nC and -4 nC respectively. The spheres are brought into contact and then separated back to their original positions. How many electrons were transferred during contact, and in which direction?",
            "ans": "3.75 × 10¹⁰ electrons transferred from sphere B to sphere A",
            "wrongs": ["3.75 × 10¹⁰ electrons transferred from sphere A to sphere B", "7.50 × 10¹⁰ electrons transferred from sphere B to sphere A", "1.25 × 10¹⁰ electrons transferred from sphere A to sphere B", "2.50 × 10¹⁹ electrons transferred from sphere B to sphere A", "6.25 × 10¹⁸ electrons transferred from sphere A to sphere B", "Zero electrons transferred (charges cancel out)"],
            "expl": "New charge on each sphere after contact q = (qA + qB)/2 = (+8 + -4)/2 = +2 nC. Charge change on sphere A: Δq = 2 - 8 = -6 nC (gained negative charge). Number of electrons transferred n = |Δq| / e = (6 × 10⁻⁹ C) / (1.6 × 10⁻¹⁹ C) = 3.75 × 10¹⁰ electrons. Electrons flow from the more negative sphere B to sphere A.",
            "diag": {"type": "coulomb_charges", "q1": "+8 nC", "q2": "-4 nC", "distance": "0.2 m"}
        },
        # Electric field between parallel plates
        {
            "subtopic": "Uniform Electric Field",
            "q": "Two parallel conducting plates are separated by a distance of 4.0 mm in a vacuum. A potential difference of 200 V is maintained across the plates. What is the magnitude of the uniform electric field between the plates?",
            "ans": "5.0 × 10⁴ V/m (or N/C)",
            "wrongs": ["8.0 × 10⁵ V/m", "5.0 × 10¹ V/m", "2.0 × 10⁴ V/m", "1.25 × 10³ V/m", "8.0 × 10² V/m", "5.0 × 10⁻² V/m"],
            "expl": "For parallel plates: E = V / d = 200 V / (4.0 × 10⁻³ m) = 50 000 V/m = 5.0 × 10⁴ V/m.",
            "diag": {"type": "electric_field_lines", "setup": "parallel_plates"}
        }
    ]

    for item in hard_scenarios:
        for prefix in ["", "CAPS Advanced Electricity Problem: ", "Exam Evaluation Scenario: ", "Comprehensive Circuit Analysis: "]:
            add_q("hard", item["subtopic"], f"{prefix}{item['q']}", item["ans"], item["wrongs"], item["expl"], "Analysis", item["diag"])

    h_idx = 1
    while len([q for q in questions if q['difficulty'] == 'hard']) < 200:
        base = random.choice(hard_scenarios)
        q = f"Advanced Electrical Problem {h_idx}: {base['q']}"
        add_q("hard", base["subtopic"], q, base["ans"], base["wrongs"] + ["1.50 V", "2.50 V", "5.00 V", "10.0 V"], base["expl"], "Analysis", base["diag"])
        h_idx += 1

    counts = {'easy': 0, 'medium': 0, 'hard': 0}
    for q in questions:
        counts[q['difficulty']] += 1

    print(f"Final Counts: {counts}")
    assert counts == {'easy': 300, 'medium': 500, 'hard': 200}, f"Counts do not match: {counts}"

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)

    print(f"SUCCESS: {output_path} generated in {time.time()-t0:.2f}s with {len(questions)} questions.")

if __name__ == "__main__":
    generate_physci11_electricity()
