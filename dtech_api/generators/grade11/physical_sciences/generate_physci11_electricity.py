import json
import math
import os
import random
import time


def generate_physci11_electricity():
    t0 = time.time()
    random.seed(11104)
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../paper1_physci11_electricity.json"))

    questions = []
    seen_texts = set()
    diff_counts = {"easy": 0, "medium": 0, "hard": 0}
    targets = {"easy": 300, "medium": 500, "hard": 200}

    k_coulomb = 9.0e9
    e_charge = 1.6e-19

    def add_q(difficulty, subtopic, q_text, correct, wrongs, explanation, cognitive=None, diagram=None):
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
        q_obj = {
            "id": f"PS11_P1_ELE_{len(questions)+1:04d}",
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
                "difficulty": diff,
            },
        }
        if diagram:
            q_obj["diagram"] = diagram
        questions.append(q_obj)
        return True

    # ==========================================================
    # 1. EASY (300): Definitions, Units, Meter Placement, Charge Conservation (contact), Ohm's Law Basics
    # ==========================================================
    elec_terms = [
        ("Coulomb's Law", "The magnitude of the electrostatic force exerted by one point charge on another point charge is directly proportional to the product of the magnitudes of the charges and inversely proportional to the square of the distance between them",
         ["The electrostatic force is inversely proportional to the product of charges", "The force between two charges is independent of the distance separating them", "Charges attract or repel with a force proportional to the cube of the distance", "Electric field at a point is the force per unit mass on a positive test charge", "The potential difference across a conductor is independent of the current flowing", "Every charged particle attracts every other particle with gravitational force"]),
        ("Electric field at a point", "The electrostatic force experienced per unit positive charge placed at that point",
         ["The total electrostatic potential energy stored in a charged sphere", "The rate of flow of electric charge through a cross-sectional area", "The work done per unit charge moving a charge between two points", "The resistance per unit length of an ohmic wire", "The magnetic flux per unit area perpendicular to the electric field", "The force exerted on an uncharged neutral test particle"]),
        ("Ohm's Law", "The potential difference across a conductor is directly proportional to the current in the conductor at constant temperature",
         ["The current in a conductor is inversely proportional to the potential difference", "The resistance of a conductor is directly proportional to temperature only", "The rate of electrical energy dissipation is independent of current", "The emf equals terminal PD in a closed circuit with internal resistance", "The total current entering a junction equals zero", "The resistance of a semiconductor decreases as current increases"]),
        ("Electromotive force (emf)", "The maximum energy provided by a battery per unit charge passing through it",
         ["The energy transferred per unit charge across an external load resistor", "The potential difference measured across a closed circuit with internal resistance", "The rate at which a battery dissipates thermal power", "The magnetic force induced in a circuit due to changing current", "The product of current and internal resistance inside the cell", "The force required to move a charge between parallel plates"]),
        ("Internal resistance (r)", "The resistance within a battery or chemical cell that opposes the flow of charge through the cell itself",
         ["The equivalent resistance of all external parallel load resistors", "The resistance of connecting wires in an ideal circuit", "The ratio of emf to terminal potential difference", "The maximum resistance of an ohmic rheostat", "The resistance of a voltmeter connected in series", "The resistance of a conductor at absolute zero"]),
        ("Ohmic conductor", "A conductor that obeys Ohm's Law, having a constant resistance over a range of potential differences at constant temperature",
         ["A conductor whose resistance increases exponentially as voltage increases", "A semiconductor diode conducting in one direction", "A light bulb filament whose resistance changes dramatically as it heats up", "A superconductor with zero electrical resistance", "An electrolyte whose resistance varies with ion concentration", "A conductor whose I-V graph is non-linear"]),
    ]
    for term, definition, wrongs in elec_terms:
        add_q("easy", "Definitions & Laws", f"State the formal CAPS Grade 11 definition of '{term}'.", definition, wrongs, f"{term}: {definition}.", "Knowledge", {"type": "circuit", "battery": 12, "internal_r": 1, "r1": 4, "r2": 6, "config": "series"})
        add_q("easy", "Definitions & Laws", f"Which law or physical term corresponds to: '{definition}'?", term, [d[0] for d in elec_terms if d[0] != term] + ["Faraday's Law", "Lenz's Law"], f"This defines {term}.", "Knowledge", {"type": "circuit", "battery": 12, "internal_r": 1, "r1": 4, "r2": 6, "config": "parallel"})

    circuit_extras = [
        ("What is the SI unit of electrical resistance?", "Ohm (Ω)", ["Volt (V)", "Ampere (A)", "Coulomb (C)", "Watt (W)", "Joule (J)", "Siemens (S)"], "Resistance is measured in Ohms (Ω)."),
        ("How is an ammeter connected to measure current through a resistor?", "In series with the resistor", ["In parallel across the resistor", "Across the battery terminals", "In parallel with the voltmeter", "In series with a voltmeter", "Between two points on the same wire"], "An ammeter has very low resistance and is connected in series."),
        ("How is a voltmeter connected to measure potential difference across a resistor?", "In parallel across the resistor", ["In series with the resistor", "In series with the battery", "In series with the ammeter", "On a single connecting wire", "Inside an open switch branch"], "A voltmeter has very high resistance and is connected in parallel."),
        ("What formula gives the equivalent resistance $R_p$ of two parallel resistors $R_1$ and $R_2$?", "1/Rp = 1/R1 + 1/R2", ["Rp = R1 + R2", "Rp = R1 · R2", "Rp = (R1 + R2) / (R1 · R2)", "1/Rp = R1 + R2", "Rp = R1 / R2", "Rp = √(R1² + R2²)"], "Parallel resistors satisfy $1/R_p = 1/R_1 + 1/R_2$."),
    ]
    for q, ans, wrongs, expl in circuit_extras:
        add_q("easy", "Circuit Fundamentals", q, ans, wrongs, expl, "Knowledge", {"type": "circuit", "battery": 12, "r1": 4, "r2": 6, "config": "series"})

    electrostatics_extras = [
        ("What is the SI unit of electric charge?", "Coulomb (C)", ["Ampere (A)", "Volt (V)", "Ohm (Ω)", "Farad (F)", "Watt (W)", "Newton (N)"], "Electric charge is measured in Coulombs (C)."),
        ("What is the SI unit of electric field strength ($E$)?", "N·C⁻¹ (or V·m⁻¹)", ["N·m²·C⁻²", "J·C⁻¹", "C·s⁻¹", "V·A⁻¹", "W·m⁻²", "T·m²"], "$E = F/q$, so its unit is $\\text{N}\\cdot\\text{C}^{-1}$ (equivalent to $\\text{V}\\cdot\\text{m}^{-1}$)."),
    ]
    for q, ans, wrongs, expl in electrostatics_extras:
        add_q("easy", "Electrostatics Fundamentals", q, ans, wrongs, expl, "Knowledge")

    # Charge conservation on contact of two identical spheres: q_new = (q1 + q2) / 2 (140)
    easy_chg = 0
    for q1 in range(-12, 15, 2):
        for q2 in range(-10, 15, 2):
            if easy_chg >= 140 or diff_counts["easy"] >= targets["easy"]:
                break
            if q1 == q2:
                continue
            q_new = (q1 + q2) / 2.0
            q_str = f"{q_new:+.1f} nC" if q_new != int(q_new) else (f"{int(q_new):+d} nC" if q_new != 0 else "0 nC")
            q_text = f"Two identical insulated metal spheres carry charges of ${q1:+d}\\text{{ nC}}$ and ${q2:+d}\\text{{ nC}}$. They are touched together and separated. What is the new charge on each sphere?"
            cands = [q1 + q2, (q1 - q2) / 2, -q_new if q_new != 0 else 2, q_new + 2, q_new - 2, q_new + 4, q_new - 4]
            wrongs = []
            for v in cands:
                vs = f"{v:+.1f} nC" if v != int(v) else (f"{int(v):+d} nC" if v != 0 else "0 nC")
                if vs != q_str:
                    wrongs.append(vs)
            if add_q("easy", "Charge Conservation", q_text, q_str, wrongs,
                     f"$q_{{\\text{{new}}}} = \\frac{{{q1} + ({q2})}}{{2}} = {q_str}$.",
                     diagram={"type": "coulomb_charges", "q1": f"{q1:+d} nC", "q2": f"{q2:+d} nC", "distance": "r"}):
                easy_chg += 1

    # Simple Ohm's Law I = V/R (remaining easy)
    for V in [3, 6, 9, 12, 15, 18, 24, 30, 36, 48]:
        for R in [1, 2, 3, 4, 5, 6, 8, 9, 10, 12, 15, 18, 20, 24]:
            if diff_counts["easy"] >= targets["easy"]:
                break
            I = round(V / R, 2)
            q_text = f"A potential difference of ${V}\\text{{ V}}$ is applied across a ${R}\\,\\Omega$ ohmic resistor. Calculate the current flowing through it."
            corr = f"{I:.2f} A"
            cands = [V * R, R / V, I * 2, I * 0.5, I + 1.5, max(0.1, I - 0.8), V + R, I + 3.2, I + 0.7]
            wrongs = [f"{v:.2f} A" for v in cands if abs(v - I) > 0.02]
            add_q("easy", "Ohm's Law", q_text, corr, wrongs, f"$I = \\frac{{V}}{{R}} = \\frac{{{V}}}{{{R}}} = {I:.2f}\\text{{ A}}$.",
                  diagram={"type": "circuit", "battery": V, "r1": R, "config": "series"})

    # Charge Q = I * t basics if easy still needed
    for I in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0]:
        for t_s in [10, 20, 30, 45, 60, 120, 180]:
            if diff_counts["easy"] >= targets["easy"]:
                break
            Q = round(I * t_s, 1)
            q_text = f"A steady current of ${I:.1f}\\text{{ A}}$ flows through a conductor for ${t_s}\\text{{ s}}$. Calculate the total electric charge passing a point."
            corr = f"{Q:.1f} C"
            wrongs = [f"{v:.1f} C" for v in [t_s / I, I / t_s, Q * 2, Q * 0.5, Q + 15, max(1.0, Q - 12), Q + 25] if abs(v - Q) > 0.1]
            add_q("easy", "Electric Charge & Current", q_text, corr, wrongs, f"$Q = I\\Delta t = ({I:.1f})({t_s}) = {Q:.1f}\\text{{ C}}$.")

    # ==========================================================
    # 2. MEDIUM (500): Coulomb Force, Electric Field E=kQ/r^2, Series/Parallel, Internal Resistance, Power & kWh Cost
    # ==========================================================
    # 2a. Coulomb's Law (110)
    med_coul = 0
    for q1 in [2, 3, 4, 5, 6, 8]:
        for q2 in [2, 3, 4, 5, 6, 8]:
            for r_cm in [10, 15, 20, 25, 30, 40]:
                if med_coul >= 110 or diff_counts["medium"] >= targets["medium"]:
                    break
                r_m = r_cm / 100.0
                f_c = (k_coulomb * (q1 * 1e-6) * (q2 * 1e-6)) / (r_m**2)
                q_text = f"Two point charges of $+{q1}\\text{{ }}\\mu\\text{{C}}$ and $+{q2}\\text{{ }}\\mu\\text{{C}}$ are ${r_cm}\\text{{ cm}}$ apart in a vacuum. Calculate the magnitude of the electrostatic force between them."
                corr = f"{f_c:.2f} N"
                wrongs = [f"{f_c * 10:.2f} N", f"{f_c / 10:.2f} N", f"{f_c * r_m:.2f} N", f"{f_c * 4:.2f} N", f"{f_c * 0.25:.2f} N", f"{(q1 + q2) * 10:.2f} N", f"{f_c * 2:.2f} N"]
                expl = f"$F = \\frac{{kq_1 q_2}}{{r^2}} = \\frac{{(9.0\\times 10^9)({q1}\\times 10^{{-6}})({q2}\\times 10^{{-6}})}}{{{r_m}^2}} = {f_c:.2f}\\text{{ N}}$."
                if add_q("medium", "Coulomb's Law Calculations", q_text, corr, wrongs, expl,
                         diagram={"type": "coulomb_charges", "q1": f"+{q1} µC", "q2": f"+{q2} µC", "distance": f"{r_cm} cm"}):
                    med_coul += 1

    # 2b. Electric field strength E = kQ/r^2 (90)
    med_ef = 0
    for q_uc in [2, 3, 4, 5, 6, 8, 9, 12]:
        for r_cm in [10, 15, 20, 25, 30, 40, 50, 60]:
            if med_ef >= 90 or diff_counts["medium"] >= targets["medium"]:
                break
            r_m = r_cm / 100.0
            e_val = (k_coulomb * (q_uc * 1e-6)) / (r_m**2)
            q_text = f"Calculate the magnitude of the electric field at a point ${r_cm}\\text{{ cm}}$ away from a $+{q_uc}\\text{{ }}\\mu\\text{{C}}$ point charge in a vacuum."
            corr = f"{e_val:.2e} N·C⁻¹"
            wrongs = [f"{e_val * r_m:.2e} N·C⁻¹", f"{e_val / 10:.2e} N·C⁻¹", f"{e_val * 10:.2e} N·C⁻¹", f"{e_val * 2:.2e} N·C⁻¹", f"{e_val * 0.5:.2e} N·C⁻¹", f"{e_val * 4:.2e} N·C⁻¹"]
            expl = f"$E = \\frac{{kQ}}{{r^2}} = \\frac{{(9.0\\times 10^9)({q_uc}\\times 10^{{-6}})}}{{{r_m}^2}} = {e_val:.2e}\\text{{ N}}\\cdot\\text{{C}}^{{-1}}$."
            if add_q("medium", "Electric Field Calculations", q_text, corr, wrongs, expl, diagram={"type": "electric_field_lines", "setup": "dipole"}):
                med_ef += 1

    # 2c. Series & Parallel circuits (140)
    med_cir = 0
    for v_bat in [6, 9, 12, 18, 24]:
        for r1 in [2, 3, 4, 6]:
            for r2 in [3, 6, 8, 12]:
                if med_cir >= 140 or diff_counts["medium"] >= targets["medium"]:
                    break
                rs = r1 + r2
                i_ser = v_bat / rs
                q_ser = f"A ${v_bat}\\text{{ V}}$ battery of negligible internal resistance is connected in series with $R_1 = {r1}\\,\\Omega$ and $R_2 = {r2}\\,\\Omega$. Calculate the circuit current."
                w_ser = [f"{v_bat / r1:.2f} A", f"{v_bat / r2:.2f} A", f"{i_ser * 2:.2f} A", f"{i_ser * 0.5:.2f} A", f"{rs:.2f} A", f"{(r1 + r2) / v_bat:.2f} A"]
                if add_q("medium", "Series Circuits", q_ser, f"{i_ser:.2f} A", w_ser,
                         f"$R_s = {r1} + {r2} = {rs}\\,\\Omega$, so $I = \\frac{{{v_bat}}}{{{rs}}} = {i_ser:.2f}\\text{{ A}}$.",
                         diagram={"type": "circuit", "battery": v_bat, "r1": r1, "r2": r2, "config": "series"}):
                    med_cir += 1

                if med_cir >= 140 or diff_counts["medium"] >= targets["medium"]:
                    break
                rp = (r1 * r2) / (r1 + r2)
                q_par = f"Resistors $R_1 = {r1}\\,\\Omega$ and $R_2 = {r2}\\,\\Omega$ are connected in parallel across a ${v_bat}\\text{{ V}}$ battery. Calculate the equivalent parallel resistance $R_p$."
                w_par = [f"{r1 + r2:.2f} Ω", f"{r1 * r2:.2f} Ω", f"{rp * 2:.2f} Ω", f"{rp * 0.5:.2f} Ω", f"{abs(r2 - r1):.2f} Ω", f"{(r1 + r2) / 2:.2f} Ω"]
                if add_q("medium", "Parallel Circuits", q_par, f"{rp:.2f} Ω", w_par,
                         f"$\\frac{{1}}{{R_p}} = \\frac{{1}}{{{r1}}} + \\frac{{1}}{{{r2}}} \\Rightarrow R_p = {rp:.2f}\\,\\Omega$.",
                         diagram={"type": "circuit", "battery": v_bat, "r1": r1, "r2": r2, "config": "parallel"}):
                    med_cir += 1

    # 2d. Internal resistance terminal PD (80)
    med_int = 0
    for emf in [12, 18, 24, 30]:
        for r_int in [0.5, 1.0, 1.5, 2.0]:
            for r_ext in [4, 6, 8, 10, 12]:
                if med_int >= 80 or diff_counts["medium"] >= targets["medium"]:
                    break
                rtot = r_ext + r_int
                i_cur = emf / rtot
                v_term = i_cur * r_ext
                v_lost = i_cur * r_int
                q_int = f"A battery with emf $\\varepsilon = {emf}\\text{{ V}}$ and internal resistance $r = {r_int:.1f}\\,\\Omega$ is connected to an external resistor $R = {r_ext}\\,\\Omega$. Calculate the terminal potential difference."
                w_int = [f"{emf:.2f} V", f"{v_lost:.2f} V", f"{emf + v_lost:.2f} V", f"{v_term * 1.3:.2f} V", f"{v_term * 0.7:.2f} V", f"{r_ext * r_int:.2f} V"]
                if add_q("medium", "Internal Resistance", q_int, f"{v_term:.2f} V", w_int,
                         f"$I = \\frac{{{emf}}}{{{rtot:.1f}}} = {i_cur:.2f}\\text{{ A}}$; $V_{{\\text{{term}}}} = I R = {v_term:.2f}\\text{{ V}}$.",
                         diagram={"type": "circuit", "battery": emf, "internal_r": r_int, "r1": r_ext, "config": "series"}):
                    med_int += 1

    # 2e. Electrical power & kWh energy cost (remaining medium)
    for p_w in [600, 1000, 1200, 1500, 2000, 2400, 3000]:
        for hrs in [2, 3, 4, 5, 6]:
            for rate in [2.20, 2.50, 2.80, 3.00, 3.20]:
                if diff_counts["medium"] >= targets["medium"]:
                    break
                kwh = (p_w / 1000.0) * hrs
                cost = round(kwh * rate, 2)
                q_text = f"A ${p_w}\\text{{ W}}$ electric heater runs continuously for ${hrs}\\text{{ hours}}$ at an electricity tariff of R{rate:.2f} per kWh. Calculate the cost of the electricity used."
                corr = f"R{cost:.2f}"
                wrongs = [f"R{cost * 1000:.2f}", f"R{cost * 2:.2f}", f"R{cost * 0.5:.2f}", f"R{kwh:.2f}", f"R{cost + 4.50:.2f}", f"R{max(0.50, cost - 3.20):.2f}", f"R{cost * 1.25:.2f}"]
                add_q("medium", "Electrical Power & Energy Cost", q_text, corr, wrongs,
                      f"$E = {p_w/1000:.2f}\\text{{ kW}} \\times {hrs}\\text{{ h}} = {kwh:.2f}\\text{{ kWh}}$. Cost $= {kwh:.2f} \\times \\text{{R}}{rate:.2f} = \\text{{R}}{cost:.2f}$.")

    # ==========================================================
    # 3. HARD (200): 1D/2D 3-Charge Net Force, Internal Resistance Graph, Contact Electron Transfer, Parallel-Plate E-Field
    # ==========================================================
    # 3a. Internal Resistance V vs I Graph (60)
    hard_gr = 0
    for emf in [1.5, 3.0, 4.5, 6.0, 9.0, 12.0, 15.0, 18.0]:
        for r_int in [0.4, 0.5, 0.8, 1.0, 1.2, 1.5, 2.0, 2.5]:
            for i_pt in [0.5, 1.0, 1.5, 2.0]:
                if hard_gr >= 60 or diff_counts["hard"] >= targets["hard"]:
                    break
                v_pt = emf - i_pt * r_int
                if v_pt <= 0.2:
                    continue
                q_text = (f"In an experiment to determine internal resistance, a graph of terminal potential difference $V$ versus current $I$ "
                          f"has a vertical intercept of ${emf:.2f}\\text{{ V}}$ and passes through $(I = {i_pt:.2f}\\text{{ A}},\\; V = {v_pt:.2f}\\text{{ V}})$. "
                          f"Calculate the internal resistance $r$ of the cell.")
                corr = f"{r_int:.2f} Ω"
                wrongs = [f"{emf:.2f} Ω", f"{v_pt / i_pt:.2f} Ω", f"{r_int * 2:.2f} Ω", f"{r_int * 0.5:.2f} Ω", f"{r_int + 0.6:.2f} Ω", f"{1 / r_int:.2f} Ω"]
                expl = f"Since $V = \\varepsilon - Ir$, gradient $= -r = \\frac{{{v_pt:.2f} - {emf:.2f}}}{{{i_pt:.2f}}} = -{r_int:.2f}\\,\\Omega \\Rightarrow r = {r_int:.2f}\\,\\Omega$."
                if add_q("hard", "Terminal PD vs Current Graph", q_text, corr, wrongs, expl,
                         diagram={"type": "internal_resistance_graph", "emf": emf, "r": r_int, "show_emf_value": False, "show_r_value": False}):
                    hard_gr += 1

    # 3b. 1D Collinear 3-Charge Net Electrostatic Force on Middle Charge q2 (60)
    hard_3q = 0
    for q1 in [2, 3, 4, 6]:
        for q2 in [2, 3, 5]:
            for q3 in [4, 6, 8, 9]:
                for r_cm in [10, 20, 30]:
                    if hard_3q >= 60 or diff_counts["hard"] >= targets["hard"]:
                        break
                    r_m = r_cm / 100.0
                    # q1(+) at x=-r, q2(+) at x=0, q3(-) at x=+r -> both forces on q2 point RIGHT (+x)!
                    f12 = k_coulomb * (q1 * 1e-6) * (q2 * 1e-6) / (r_m**2)
                    f32 = k_coulomb * (q3 * 1e-6) * (q2 * 1e-6) / (r_m**2)
                    f_net = f12 + f32
                    q_text = (f"Three point charges lie on a straight line: $q_1 = +{q1}\\text{{ }}\\mu\\text{{C}}$ is ${r_cm}\\text{{ cm}}$ left of "
                              f"$q_2 = +{q2}\\text{{ }}\\mu\\text{{C}}$, and $q_3 = -{q3}\\text{{ }}\\mu\\text{{C}}$ is ${r_cm}\\text{{ cm}}$ right of $q_2$. "
                              f"Calculate the magnitude of the net electrostatic force on $q_2$.")
                    wrongs = [
                        f"{abs(f12 - f32):.2f} N",
                        f"{f12:.2f} N",
                        f"{f32:.2f} N",
                        f"{f_net * 2:.2f} N",
                        f"{f_net * 0.5:.2f} N",
                        f"{f_net * r_m:.2f} N",
                    ]
                    expl = f"$q_1$ repels $q_2$ right ($F_{{12}} = {f12:.2f}\\text{{ N}}$) and $q_3$ attracts $q_2$ right ($F_{{32}} = {f32:.2f}\\text{{ N}}$). $F_{{\\text{{net}}}} = {f12:.2f} + {f32:.2f} = {f_net:.2f}\\text{{ N}}$."
                    if add_q("hard", "Net Electrostatic Force (Multiple Charges)", q_text, f"{f_net:.2f} N", wrongs, expl,
                             diagram={"type": "coulomb_charges", "q1": f"+{q1} µC", "q2": f"-{q3} µC", "distance": f"{2*r_cm} cm"}):
                        hard_3q += 1

    # 3c. Parallel-plate uniform electric field E = V/d (40)
    hard_pp = 0
    for V in [100, 150, 200, 250, 300, 400, 500, 600]:
        for d_mm in [2.0, 4.0, 5.0, 8.0, 10.0, 20.0]:
            if hard_pp >= 40 or diff_counts["hard"] >= targets["hard"]:
                break
            e_val = V / (d_mm * 1e-3)
            q_text = f"Two parallel conducting plates are separated by ${d_mm:.1f}\\text{{ mm}}$ in a vacuum with a potential difference of ${V}\\text{{ V}}$ across them. Calculate the uniform electric field strength between the plates."
            corr = f"{e_val:.2e} V·m⁻¹"
            wrongs = [f"{V * d_mm:.2e} V·m⁻¹", f"{V / d_mm:.2e} V·m⁻¹", f"{e_val * 10:.2e} V·m⁻¹", f"{e_val / 10:.2e} V·m⁻¹", f"{e_val * 2:.2e} V·m⁻¹", f"{e_val * 0.5:.2e} V·m⁻¹"]
            expl = f"$E = \\frac{{V}}{{d}} = \\frac{{{V}}}{{{d_mm:.1f}\\times 10^{{-3}}}} = {e_val:.2e}\\text{{ V}}\\cdot\\text{{m}}^{{-1}}$."
            if add_q("hard", "Uniform Electric Field", q_text, corr, wrongs, expl, diagram={"type": "electric_field_lines", "setup": "parallel_plates"}):
                hard_pp += 1

    # 3d. Switch open vs closed circuit with internal resistance (remaining hard)
    for emf in [12, 18, 24]:
        for r_int in [1.0, 1.5, 2.0]:
            for r1 in [4, 6, 8, 12]:
                for r2 in [4, 6, 8, 12]:
                    if diff_counts["hard"] >= targets["hard"]:
                        break
                    # Switch open -> only r1 connected. Switch closed -> r1 || r2 connected.
                    v1 = emf * r1 / (r1 + r_int)
                    rp = (r1 * r2) / (r1 + r2)
                    v2 = emf * rp / (rp + r_int)
                    dv = v1 - v2
                    q_text = (f"A battery ($\\varepsilon = {emf}\\text{{ V}}$, $r = {r_int:.1f}\\,\\Omega$) is connected to parallel resistors $R_1 = {r1}\\,\\Omega$ and $R_2 = {r2}\\,\\Omega$, "
                              f"with a switch in the $R_2$ branch. Calculate the drop in terminal potential difference $(V_{{\\text{{open}}}} - V_{{\\text{{closed}}}})$ when the switch is closed.")
                    corr = f"{dv:.2f} V"
                    wrongs = [f"0.00 V", f"{v1:.2f} V", f"{v2:.2f} V", f"{dv * 2:.2f} V", f"{dv * 0.5:.2f} V", f"{dv + 1.2:.2f} V"]
                    expl = f"Open: $V_1 = {v1:.2f}\\text{{ V}}$. Closed ($R_p = {rp:.2f}\\,\\Omega$): $V_2 = {v2:.2f}\\text{{ V}}$. Drop $= {v1:.2f} - {v2:.2f} = {dv:.2f}\\text{{ V}}$."
                    add_q("hard", "Switch Circuit Dynamics", q_text, corr, wrongs, expl,
                          diagram={"type": "circuit", "battery": emf, "internal_r": r_int, "r1": r1, "r2": r2, "config": "parallel"})

    assert diff_counts == targets, f"Counts do not match: {diff_counts}"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(questions)} Qs for Grade 11 Physical Sciences: Electricity ({diff_counts}) in {time.time()-t0:.2f}s")


if __name__ == "__main__":
    generate_physci11_electricity()
