import json
import math
import os
import random
import time


def generate_physci11_magnetism():
    t0 = time.time()
    random.seed(11105)
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../paper1_physci11_magnetism.json"))

    questions = []
    seen_texts = set()
    diff_counts = {"easy": 0, "medium": 0, "hard": 0}
    targets = {"easy": 300, "medium": 500, "hard": 200}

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
            "id": f"PS11_P1_MAG_{len(questions)+1:04d}",
            "topic": "Electromagnetism",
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
                "topic": "Electromagnetism",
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
    # 1. EASY (300): Definitions, Units, Right-Hand Rule, Solenoid Factors, Flux Basics
    # ==========================================================
    mag_terms = [
        ("Magnetic flux (Φ)", "The product of the strength of the magnetic field and the surface area perpendicular to the field lines",
         ["The rate of change of magnetic field over time", "The electrostatic potential energy per unit area", "The mechanical force on a moving charge", "The ratio of current to coil turns", "The power dissipated by a magnetic field", "The angle between a wire and magnetic north"]),
        ("Faraday's Law of Electromagnetic Induction", "The magnitude of the induced emf across a circuit is directly proportional to the rate of change of magnetic flux linkage over time",
         ["The induced current always flows in the direction of the magnetic field", "Magnetic flux through any closed loop is always constant", "The force on a wire is independent of field strength", "Electric current generates a curl-free magnetic field", "Potential difference across a coil is proportional to temperature", "Induced current reinforces the original flux change"]),
        ("Lenz's Law", "The direction of the induced current is always such that its magnetic field opposes the change in magnetic flux that produced it",
         ["The induced current flows in the same direction as the magnetic field", "The induced emf is proportional to coil resistance", "Like magnetic poles attract while opposite poles repel", "Magnetic flux decreases linearly with speed", "Induced current assists the applied field change", "Field lines cross at 90° inside a solenoid"]),
        ("Magnetic field (B)", "A region in space where a magnetic material, moving electric charge, or magnet experiences a magnetic force",
         ["The rate of flow of charge through a cross-section", "A region where stationary charges experience force", "Potential energy stored inside a capacitor", "Ratio of emf to current in an inductor", "Total flux linkage per second across an open circuit", "A gravitational field from planetary spin"]),
        ("Solenoid", "A cylindrical coil of insulated wire consisting of many turns that generates a uniform magnetic field when current flows through it",
         ["A straight single wire carrying alternating current", "Parallel plates separated by a dielectric", "A device used to step up DC voltage", "A permanent horseshoe magnet", "A variable resistor", "A semiconductor diode"]),
    ]
    for term, definition, wrongs in mag_terms:
        add_q("easy", "Electromagnetism Definitions", f"In Grade 11 Physical Sciences, what is defined as: '{definition}'?", term, wrongs, f"{term}: {definition}.", "Knowledge", {"type": "magnetic_field_wire", "wire_type": "solenoid"})
        add_q("easy", "Electromagnetism Definitions", f"Which physical concept or law corresponds to: '{definition}'?", term, [d[0] for d in mag_terms if d[0] != term] + ["Ohm's Law", "Coulomb's Law"], f"This defines {term}.", "Knowledge", {"type": "magnetic_field_wire", "wire_type": "wire"})

    easy_extras = [
        ("What is the SI unit of magnetic flux (Φ)?", "Weber (Wb)", ["Tesla (T)", "Volt (V)", "Henry (H)", "Joule (J)", "Watt (W)", "Ampere (A)"], "Magnetic flux is measured in Webers (Wb)."),
        ("What is the SI unit of magnetic field strength / flux density (B)?", "Tesla (T)", ["Weber (Wb)", "Volt (V)", "Ohm (Ω)", "Newton (N)", "Farad (F)", "Coulomb (C)"], "Magnetic field strength is measured in Teslas (T)."),
        ("Which rule determines the direction of concentric magnetic field lines around a straight current-carrying wire?", "Right-hand thumb rule", ["Left-hand motor rule", "Right-hand palm rule only", "Lenz's rule", "Newton's third rule", "Snell's rule", "Coulomb's rule"], "Point right thumb along conventional current; curled fingers show magnetic field direction."),
        ("What is the formula for magnetic flux through a planar loop?", "Φ = B · A · cos(θ)", ["Φ = B · A · sin(θ)", "Φ = B / (A · cos(θ))", "Φ = B · A²", "Φ = B · A / t", "Φ = N · B · A", "Φ = B · I · L"], "$\\Phi = B A \\cos\\theta$, where $\\theta$ is the angle between $B$ and the normal to the loop."),
        ("At what angle $\\theta$ (between $\\vec{B}$ and the normal to a coil) is the magnetic flux through the coil a **maximum**?", "0° (field perpendicular to the coil surface)", ["90° (field parallel to the coil surface)", "45°", "60°", "180° gives zero flux", "30°", "270°"], "Since $\\cos 0^\\circ = 1$, flux is maximum when $\\vec{B}$ is perpendicular to the coil plane ($\\theta = 0^\\circ$)."),
        ("At what angle $\\theta$ (between $\\vec{B}$ and the normal to a coil) is the magnetic flux through the coil **zero**?", "90° (field parallel to the coil surface)", ["0°", "45°", "30°", "60°", "180°", "360°"], "Since $\\cos 90^\\circ = 0$, no field lines pass through the area when $\\vec{B}$ is parallel to the coil plane."),
    ]
    for q, ans, wrongs, expl in easy_extras:
        add_q("easy", "Magnetism Fundamentals", q, ans, wrongs, expl, "Knowledge", {"type": "magnetic_field_wire", "wire_type": "solenoid"})

    # Solenoid & current direction qualitative variations + simple Φ = B * A (280)
    for b_val in [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.2, 1.5, 2.0, 2.5]:
        for area_m2 in [0.02, 0.03, 0.04, 0.05, 0.06, 0.08, 0.10, 0.12, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50]:
            if diff_counts["easy"] >= 220:
                break
            phi = b_val * area_m2
            q = f"A flat loop of area ${area_m2:.2f}\\text{{ m}}^2$ is perpendicular to a uniform ${b_val:.1f}\\text{{ T}}$ magnetic field ($\\theta = 0^\\circ$). Calculate the magnetic flux $\\Phi$."
            corr = f"{phi:.3f} Wb"
            cands = [phi * 10, phi / 10, phi * 2, phi * 0.5, b_val / area_m2, b_val + area_m2, phi + 0.05, phi + 0.12]
            wrongs = [f"{v:.3f} Wb" for v in cands if abs(v - phi) > 0.002]
            add_q("easy", "Magnetic Flux Basics", q, corr, wrongs, f"$\\Phi = BA\\cos 0^\\circ = ({b_val:.1f})({area_m2:.2f}) = {phi:.3f}\\text{{ Wb}}$.",
                  diagram={"type": "magnetic_field_wire", "wire_type": "solenoid"})

    # Right-hand rule direction questions across currents (30)
    for cur in [1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50]:
        if diff_counts["easy"] >= targets["easy"]:
            break
        add_q("easy", "Right-Hand Rule",
              f"A vertical wire carries a ${cur}\\text{{ A}}$ conventional current straight UPWARDS. Viewed from above, what is the direction of the magnetic field lines?",
              "Anticlockwise", ["Clockwise", "Vertically upwards", "Vertically downwards", "Radially outwards", "Radially inwards", "Parallel to the wire"],
              "Thumb points upwards; curled fingers point anticlockwise.", diagram={"type": "magnetic_field_wire", "wire_type": "wire"})
        add_q("easy", "Right-Hand Rule",
              f"A vertical conductor carries a ${cur}\\text{{ A}}$ conventional current straight DOWNWARDS. Viewed from above, what is the direction of the magnetic field lines?",
              "Clockwise", ["Anticlockwise", "Vertically upwards", "Vertically downwards", "Radially outwards", "Radially inwards", "Opposite to the wire"],
              "Thumb points downwards; curled fingers point clockwise.", diagram={"type": "magnetic_field_wire", "wire_type": "wire"})

    # Induced emf factors (proportionality & direction)
    for factor_name, change, effect, expl in [
        ("number of turns $N$", "doubled", "doubles", "Since $\\varepsilon = N\\frac{\\Delta\\Phi}{\\Delta t}$, doubling $N$ doubles $\\varepsilon$."),
        ("number of turns $N$", "tripled", "triples", "Since $\\varepsilon \\propto N$, tripling $N$ triples $\\varepsilon$."),
        ("time interval $\\Delta t$ for the same flux change", "halved", "doubles", "Faster flux change ($\\Delta t$ halved) doubles $\\Delta\\Phi/\\Delta t$ and thus doubles $\\varepsilon$."),
        ("time interval $\\Delta t$ for the same flux change", "doubled", "halves", "Slower flux change ($\\Delta t$ doubled) halves the rate $\\Delta\\Phi/\\Delta t$."),
        ("rate of change of magnetic flux $\\Delta\\Phi/\\Delta t$", "quadrupled", "quadruples", "$\\varepsilon$ is directly proportional to $\\Delta\\Phi/\\Delta t$."),
    ]:
        for ctx in ["in a closed copper coil", "in a 200-turn solenoid", "in an electromagnetic generator coil", "in a physics induction demonstration", "in a circular wire loop", "in a rectangular armature", "when moving a bar magnet", "when switching off an electromagnet", "during a Faraday's Law practical", "in an induction circuit", "in a laboratory transformer coil", "in a rotating loop", "near a strong neodymium magnet", "in a secondary winding", "in an aluminium ring", "in a coil of fixed area", "during uniform field variation", "in a stationary detector coil"]:
            if diff_counts["easy"] >= targets["easy"]:
                break
            q = f"If the {factor_name} {ctx} is {change} while all other factors remain constant, what happens to the magnitude of the induced emf?"
            all_eff = ["doubles", "halves", "triples", "quadruples", "remains unchanged", "drops to zero", "decreases by a factor of 4"]
            add_q("easy", "Faraday's Law Proportionality", q, f"It {effect}", [f"It {e}" for e in all_eff if e != effect], expl,
                  diagram={"type": "magnetic_field_wire", "wire_type": "solenoid"})

    # ==========================================================
    # 2. MEDIUM (500): Magnetic Flux with cm²/angles, Faraday's Law, Induced Current, Right-Hand Rule
    # ==========================================================
    # 2a. Magnetic flux with cm² conversion & cos(theta) (160)
    med_flux = 0
    for b_t in [0.2, 0.4, 0.5, 0.8, 1.2, 1.5, 2.0]:
        for a_cm2 in [50, 100, 200, 400, 500]:
            for ang in [0, 30, 45, 60]:
                if med_flux >= 160 or diff_counts["medium"] >= targets["medium"]:
                    break
                a_m2 = a_cm2 / 10000.0
                phi = b_t * a_m2 * math.cos(math.radians(ang))
                q_text = f"A flat coil of area ${a_cm2}\\text{{ cm}}^2$ sits in a uniform ${b_t}\\text{{ T}}$ magnetic field such that the normal to the coil makes an angle of ${ang}^\\circ$ with the field. Calculate the magnetic flux."
                corr = f"{phi:.4f} Wb"
                wrongs = [
                    f"{phi * 10:.4f} Wb", f"{phi / 10:.4f} Wb", f"{phi * 2:.4f} Wb",
                    f"{phi * 0.5:.4f} Wb", f"{b_t * a_cm2:.4f} Wb",
                    f"{b_t * a_m2 * math.sin(math.radians(ang)) if ang != 0 else b_t * a_m2 * 1.5:.4f} Wb",
                ]
                expl = f"$A = {a_m2}\\text{{ m}}^2$. $\\Phi = BA\\cos {ang}^\\circ = ({b_t})({a_m2})\\cos {ang}^\\circ = {phi:.4f}\\text{{ Wb}}$."
                if add_q("medium", "Magnetic Flux Calculations", q_text, corr, wrongs, expl,
                         diagram={"type": "magnetic_field_wire", "wire_type": "solenoid"}):
                    med_flux += 1

    # 2b. Faraday's Law ε = N ΔΦ / Δt (180)
    med_far = 0
    for n_turns in [50, 100, 150, 200, 300, 500, 800, 1000]:
        for d_phi in [0.02, 0.04, 0.05, 0.08, 0.10, 0.15, 0.20]:
            for dt in [0.01, 0.02, 0.04, 0.05, 0.10]:
                if med_far >= 180 or diff_counts["medium"] >= targets["medium"]:
                    break
                emf_val = n_turns * (d_phi / dt)
                q_text = f"A coil of ${n_turns}$ turns experiences a magnetic flux change of ${d_phi:.2f}\\text{{ Wb}}$ in ${dt:.2f}\\text{{ s}}$. Calculate the magnitude of the average induced emf."
                corr = f"{emf_val:.1f} V"
                wrongs = [f"{emf_val * 10:.1f} V", f"{emf_val / 10:.1f} V", f"{emf_val * 2:.1f} V", f"{emf_val * 0.5:.1f} V", f"{d_phi / dt:.1f} V", f"{n_turns * d_phi:.1f} V"]
                expl = f"$\\varepsilon = N\\frac{{\\Delta\\Phi}}{{\\Delta t}} = {n_turns}\\times\\frac{{{d_phi:.2f}}}{{{dt:.2f}}} = {emf_val:.1f}\\text{{ V}}$."
                if add_q("medium", "Faraday's Law Calculations", q_text, corr, wrongs, expl,
                         diagram={"type": "magnetic_field_wire", "wire_type": "solenoid"}):
                    med_far += 1

    # 2c. Induced current I = ε / R in a closed coil (remaining medium)
    for n_turns in [50, 100, 200, 400, 500]:
        for r_ohm in [2, 4, 5, 8, 10]:
            for d_phi in [0.04, 0.08, 0.12, 0.20]:
                for dt in [0.02, 0.05, 0.10]:
                    if diff_counts["medium"] >= targets["medium"]:
                        break
                    emf_v = n_turns * d_phi / dt
                    i_ind = emf_v / r_ohm
                    q_text = f"A closed {n_turns}-turn coil of total resistance ${r_ohm}\\,\\Omega$ undergoes a flux change of ${d_phi:.2f}\\text{{ Wb}}$ in ${dt:.2f}\\text{{ s}}$. Calculate the induced current."
                    corr = f"{i_ind:.2f} A"
                    wrongs = [f"{emf_v:.2f} A", f"{i_ind * 2:.2f} A", f"{i_ind * 0.5:.2f} A", f"{emf_v * r_ohm:.2f} A", f"{i_ind + 5.0:.2f} A", f"{max(0.1, i_ind - 2.0):.2f} A"]
                    add_q("medium", "Induced Current", q_text, corr, wrongs,
                          f"$\\varepsilon = {n_turns}\\times\\frac{{{d_phi:.2f}}}{{{dt:.2f}}} = {emf_v:.1f}\\text{{ V}}$; $I = \\frac{{\\varepsilon}}{{R}} = \\frac{{{emf_v:.1f}}}{{{r_ohm}}} = {i_ind:.2f}\\text{{ A}}$.",
                          diagram={"type": "magnetic_field_wire", "wire_type": "solenoid"})

    # ==========================================================
    # 3. HARD (200): Changing B in Circular Coil, Plane-to-Field Angle (90-α), Rotating Coil, Lenz's Law Scenarios
    # ==========================================================
    # 3a. Circular coil with changing magnetic field B1 -> B2 (70)
    hard_b = 0
    for n_turns in [100, 150, 200, 300, 400]:
        for r_cm in [5, 8, 10, 12, 15]:
            for b1, b2 in [(0.1, 0.6), (0.2, 0.8), (0.8, 0.2), (0.0, 0.5), (0.3, 1.1)]:
                for dt in [0.05, 0.10, 0.20]:
                    if hard_b >= 70 or diff_counts["hard"] >= targets["hard"]:
                        break
                    area = math.pi * ((r_cm / 100.0) ** 2)
                    emf_v = n_turns * area * abs(b2 - b1) / dt
                    q_text = (f"A circular coil of ${n_turns}$ turns and radius ${r_cm}\\text{{ cm}}$ lies perpendicular to a magnetic field "
                              f"that changes uniformly from ${b1:.1f}\\text{{ T}}$ to ${b2:.1f}\\text{{ T}}$ in ${dt:.2f}\\text{{ s}}$. "
                              f"Calculate the magnitude of the induced emf.")
                    corr = f"{emf_v:.2f} V"
                    wrongs = [
                        f"{emf_v * 2:.2f} V", f"{emf_v * 0.5:.2f} V",
                        f"{emf_v / n_turns:.2f} V", f"{n_turns * (r_cm/100.0) * abs(b2 - b1) / dt:.2f} V",
                        f"{emf_v * 10:.2f} V", f"{emf_v + 4.5:.2f} V",
                    ]
                    expl = f"$A = \\pi({r_cm/100:.2f})^2 = {area:.5f}\\text{{ m}}^2$. $\\varepsilon = N A \\frac{{|\\Delta B|}}{{\\Delta t}} = {emf_v:.2f}\\text{{ V}}$."
                    if add_q("hard", "Flux-Time Rate Analysis", q_text, corr, wrongs, expl,
                             diagram={"type": "magnetic_field_wire", "wire_type": "solenoid"}):
                        hard_b += 1

    # 3b. Plane of coil makes angle alpha with B -> normal angle = 90 - alpha (70)
    hard_ang = 0
    for b_t in [0.4, 0.5, 0.6, 0.8, 1.0, 1.2]:
        for r_cm in [6, 8, 10, 12, 15]:
            for alpha in [20, 25, 30, 35, 40, 50]:
                if hard_ang >= 70 or diff_counts["hard"] >= targets["hard"]:
                    break
                area = math.pi * ((r_cm / 100.0) ** 2)
                theta_norm = 90 - alpha
                phi = b_t * area * math.cos(math.radians(theta_norm))
                wrong_sin = b_t * area * math.cos(math.radians(alpha))
                q_text = (f"A circular loop of radius ${r_cm}\\text{{ cm}}$ is placed in a ${b_t:.1f}\\text{{ T}}$ magnetic field such that "
                          f"the **plane** of the loop makes an angle of ${alpha}^\\circ$ with the field lines. Calculate the magnetic flux through the loop.")
                corr = f"{phi:.4f} Wb"
                wrongs = [
                    f"{wrong_sin:.4f} Wb", f"{b_t * area:.4f} Wb",
                    f"{phi * 2:.4f} Wb", f"{phi * 0.5:.4f} Wb",
                    f"{phi * 10:.4f} Wb", f"{phi / 10:.4f} Wb",
                ]
                expl = f"Angle with the normal is $\\theta = 90^\\circ - {alpha}^\\circ = {theta_norm}^\\circ$. $A = \\pi({r_cm/100:.2f})^2 = {area:.4f}\\text{{ m}}^2$, so $\\Phi = BA\\cos {theta_norm}^\\circ = {phi:.4f}\\text{{ Wb}}$."
                if add_q("hard", "Angled Magnetic Flux", q_text, corr, wrongs, expl,
                         diagram={"type": "magnetic_field_wire", "wire_type": "solenoid"}):
                    hard_ang += 1

    # 3c. Lenz's Law pole/force & rotating 180° coil emf (remaining hard)
    lenz_cases = [
        ("North pole", "towards", "left", "North pole", "repulsive", "oppose the approaching North pole"),
        ("North pole", "away from", "left", "South pole", "attractive", "oppose the receding North pole"),
        ("South pole", "towards", "left", "South pole", "repulsive", "oppose the approaching South pole"),
        ("South pole", "away from", "left", "North pole", "attractive", "oppose the receding South pole"),
        ("North pole", "towards", "right", "North pole", "repulsive", "oppose the approaching North pole"),
        ("South pole", "away from", "right", "North pole", "attractive", "oppose the receding South pole"),
    ]
    for pole, motion, end_side, ind_pole, force_type, reason in lenz_cases:
        for speed_desc in ["rapidly", "at a steady speed", "slowly", "suddenly"]:
            if diff_counts["hard"] >= 155:
                break
            other_pole = "South pole" if ind_pole == "North pole" else "North pole"
            other_force = "attractive" if force_type == "repulsive" else "repulsive"
            art_f = "an" if force_type[0].lower() in "aeiou" else "a"
            art_o = "an" if other_force[0].lower() in "aeiou" else "a"
            q = f"A magnet's {pole} is moved {motion} the {end_side} end of a closed solenoid {speed_desc}. According to Lenz's Law, what pole is induced at that end and what magnetic force acts on the magnet?"
            corr = f"{ind_pole} induced, causing {art_f} {force_type} force"
            wrongs = [
                f"{other_pole} induced, causing {art_o} {other_force} force",
                f"{other_pole} induced, causing {art_f} {force_type} force",
                f"{ind_pole} induced, causing {art_o} {other_force} force",
                "No pole is induced unless the solenoid carries a battery",
                "Neutral magnetic monopole induced with zero force",
                f"{ind_pole} induced with zero net force",
            ]
            add_q("hard", "Lenz's Law Application", q, corr, wrongs, f"By Lenz's Law, the induced field must {reason}: {corr}.",
                  diagram={"type": "magnetic_field_wire", "wire_type": "solenoid"})

    # Coil flipped 180° (ΔΦ = 2BA) (remaining hard)
    for n_turns in [100, 200, 250, 500]:
        for b_t in [0.2, 0.4, 0.5, 0.8]:
            for a_cm2 in [100, 200, 400]:
                for dt in [0.02, 0.04, 0.05, 0.10]:
                    if diff_counts["hard"] >= targets["hard"]:
                        break
                    a_m2 = a_cm2 / 10000.0
                    emf_flip = n_turns * (2 * b_t * a_m2) / dt
                    q = (f"A {n_turns}-turn coil of area ${a_cm2}\\text{{ cm}}^2$ starts perpendicular to a ${b_t:.1f}\\text{{ T}}$ field "
                         f"and is flipped by $180^\\circ$ in ${dt:.2f}\\text{{ s}}$. Calculate the magnitude of the average induced emf.")
                    corr = f"{emf_flip:.1f} V"
                    wrongs = [
                        f"{emf_flip / 2:.1f} V", "0.0 V", f"{emf_flip * 2:.1f} V",
                        f"{emf_flip / 10:.1f} V", f"{emf_flip * 10:.1f} V", f"{emf_flip + 5.0:.1f} V",
                    ]
                    expl = f"Flipping $180^\\circ$ reverses $\\Phi$ from $+BA$ to $-BA$, so $|\\Delta\\Phi| = 2BA = {2*b_t*a_m2:.4f}\\text{{ Wb}}$. $\\varepsilon = {n_turns}\\frac{{{2*b_t*a_m2:.4f}}}{{{dt:.2f}}} = {emf_flip:.1f}\\text{{ V}}$."
                    add_q("hard", "Rotating Coil Induction", q, corr, wrongs, expl,
                          diagram={"type": "magnetic_field_wire", "wire_type": "solenoid"})

    assert diff_counts == targets, f"Counts do not match: {diff_counts}"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(questions)} Qs for Grade 11 Physical Sciences: Magnetism ({diff_counts}) in {time.time()-t0:.2f}s")


if __name__ == "__main__":
    generate_physci11_magnetism()
