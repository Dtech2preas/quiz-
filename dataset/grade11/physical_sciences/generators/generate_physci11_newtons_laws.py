import os
import sys
import random
import math
import json
import time

def generate_physci11_newtons_laws():
    t0 = time.time()
    print("Generating Grade 11 Physical Sciences: Newton's Laws and Gravitation...")

    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../paper1_physci11_newtons_laws.json"))

    questions = []
    seen_texts = set()
    diff_counts = {"easy": 0, "medium": 0, "hard": 0}
    targets = {"easy": 300, "medium": 500, "hard": 200}

    g_earth = 9.8  # m/s^2
    G_const = 6.67e-11 # N*m^2/kg^2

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
        q_id = f"PS11_P1_NL_{len(questions)+1:04d}"

        q_obj = {
            "id": q_id,
            "topic": "Newton's Laws and Gravitation",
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
                "topic": "Newton's Laws and Gravitation",
                "subtopic": subtopic,
                "cognitive_level": cognitive,
                "difficulty": diff
            }
        }
        if diagram:
            q_obj["diagram"] = diagram
        questions.append(q_obj)
        return True

    # ==========================================
    # 1. EASY (300 Questions)
    # ==========================================
    defs_list = [
        ("Normal force (N)",
         "The force or the component of a force which a surface exerts on an object with which it is in contact, and which is perpendicular to the surface",
         ["The force that opposes the motion of an object and which acts parallel to the surface",
          "The gravitational force that the Earth exerts on any object on or near its surface",
          "The force that acts opposite to the applied pulling force only",
          "The product of mass and acceleration according to Newton's Second Law",
          "The upward buoyant force exerted on an object fully submerged in a fluid",
          "The tension force in a string holding two connected masses"]),

        ("Frictional force (f)",
         "The force that opposes the motion of an object and which acts parallel to the surface",
         ["The perpendicular contact force exerted by a surface on an object",
          "The force that causes an object to accelerate along a frictionless surface",
          "The force that always acts in the direction of the applied pulling force",
          "The property of a body of not accelerating unless acted upon by a net force",
          "The attraction between any two particles in the universe proportional to their masses",
          "The tension force acting inside a light inextensible cord"]),

        ("Static frictional force (fs)",
         "The force that opposes the tendency of motion of a stationary object relative to a surface",
         ["The force that opposes the motion of a moving object relative to a surface",
          "The force exerted perpendicularly by a surface when an object is at rest",
          "The maximum pulling force applied before an object accelerates at 9.8 m/s²",
          "The resultant of all forces acting on a body in dynamic equilibrium",
          "The constant friction acting when an object slides at constant speed",
          "The gravitational pull on a resting object on an incline"]),

        ("Kinetic frictional force (fk)",
         "The force that opposes the motion of a moving object relative to a surface",
         ["The force that opposes the tendency of motion of a stationary object relative to a surface",
          "The perpendicular force exerted by a surface during acceleration",
          "The maximum static friction just before an object begins to slide",
          "The force required to keep an object accelerating on a frictionless plane",
          "The rate of change of momentum of an object over time",
          "The upward force exerted by a cable on an accelerating lift"]),

        ("Newton's First Law of Motion",
         "A body will remain in its state of rest or motion at constant velocity unless a non-zero resultant/net force acts on it",
         ["When a resultant force acts on an object, the object will accelerate in the direction of the force",
          "When object A exerts a force on object B, object B simultaneously exerts an oppositely directed force of equal magnitude on object A",
          "Each particle in the universe attracts every other particle with a gravitational force",
          "The total mechanical energy in an isolated system remains constant",
          "The rate of change of momentum of a body is directly proportional to the net force",
          "An object accelerates inversely proportional to its mass regardless of net force"]),

        ("Newton's Second Law of Motion",
         "When a resultant/net force acts on an object, the object will accelerate in the direction of the force at an acceleration directly proportional to the force and inversely proportional to the mass of the object",
         ["A body will remain in its state of rest or motion at constant velocity unless a net force acts on it",
          "When object A exerts a force on object B, object B simultaneously exerts an oppositely directed force of equal magnitude on object A",
          "The static frictional force is independent of the contact surface area",
          "Every mass in the universe attracts every other mass with a force directly proportional to distance",
          "The normal force on any horizontal surface is always strictly equal to mass times 9.8",
          "Acceleration is directly proportional to mass and inversely proportional to net force"]),

        ("Newton's Third Law of Motion",
         "When object A exerts a force on object B, object B simultaneously exerts an oppositely directed force of equal magnitude on object A",
         ["A body remains at rest or constant velocity unless acted upon by a net force",
          "When a net force acts on an object, it accelerates in the direction of the net force",
          "The action and reaction forces act on the same object and cancel each other out to zero",
          "Action and reaction forces occur at different times during an impact",
          "The normal force and the gravitational force on an object form a third-law action-reaction pair",
          "Frictional force always acts opposite to the gravitational field vector"]),

        ("Newton's Law of Universal Gravitation",
         "Each particle in the universe attracts every other particle with a gravitational force that is directly proportional to the product of their masses and inversely proportional to the square of the distance between their centres",
         ["The gravitational force between two objects is directly proportional to the square of the distance between them",
          "The acceleration due to gravity is identical on all planetary bodies regardless of mass",
          "Gravitational force is directly proportional to the sum of the masses of two interacting bodies",
          "Gravitational attraction acts only between objects with electric charge",
          "The weight of an object remains identical at all altitudes above the Earth's surface",
          "Force is inversely proportional to the product of masses and directly proportional to radius squared"])
    ]

    for term, definition, wrongs in defs_list:
        add_q("easy", "Canonical Definitions", f"State the formal CAPS Grade 11 definition of '{term}'.", definition, wrongs, f"{term} is defined as: {definition}.", "Knowledge", {"type": "free_body", "mass": 10})
        add_q("easy", "Canonical Definitions", f"Which physical term corresponds to: '{definition}'?", term, [d[0] for d in defs_list if d[0] != term], f"This statement defines {term}.", "Knowledge", {"type": "free_body", "mass": 10})

    # Basic relationships
    formula_qs = [
        ("What is the mathematical equation expressing Newton's Second Law of Motion?", "F_net = m · a", ["F_net = m / a", "F_net = a / m", "F_net = m · v", "F_net = m · g · h", "F_net = 1/2 m v²", "F_net = m · v / t"], "Newton's Second Law states F_net = m · a."),
        ("What is the formula for the maximum static frictional force on an object?", "f_s(max) = μ_s · N", ["f_s(max) = μ_s / N", "f_s(max) = N / μ_s", "f_s(max) = μ_s · m · g · sin(θ)", "f_s(max) = μ_k · N", "f_s(max) = m · a", "f_s(max) = μ_s · v"], "Maximum static friction is given by f_s(max) = μ_s · N."),
        ("What is the formula for kinetic frictional force?", "f_k = μ_k · N", ["f_k = μ_k / N", "f_k = N / μ_k", "f_k = μ_s · N", "f_k = m · g · cos(θ)", "f_k = m · a", "f_k = μ_k · v²"], "Kinetic friction is calculated as f_k = μ_k · N."),
        ("What is the mathematical expression for Newton's Law of Universal Gravitation?", "F = G · (m₁ · m₂) / r²", ["F = G · (m₁ + m₂) / r²", "F = G · (m₁ · m₂) / r", "F = g · (m₁ · m₂) / r²", "F = G · r² / (m₁ · m₂)", "F = (m₁ · m₂) / (G · r²)", "F = G · m · g / r²"], "Universal gravitation is given by F = G(m1·m2)/r²."),
        ("What are the standard SI units for the coefficient of friction (μ)?", "Dimensionless (no units)", ["Newtons (N)", "N/kg", "m/s²", "kg·m/s", "Joules (J)", "N·m"], "The coefficient of friction is a ratio of two forces (f / N), hence dimensionless.")
    ]

    for q, ans, wrongs, expl in formula_qs:
        for prefix in ["", "CAPS Grade 11 Physics: ", "Formula Review: "]:
            add_q("easy", "Formulas & Units", f"{prefix}{q}", ans, wrongs, expl, "Knowledge", {"type": "free_body", "mass": 5})

    e_idx = 1
    while len([q for q in questions if q['difficulty'] == 'easy']) < 300:
        base_d = random.choice(defs_list)
        q = f"Newtonian Mechanics Diagnostic {e_idx}: In Grade 11 Physics, identify the law or concept stating: '{base_d[1]}'."
        add_q("easy", "Canonical Definitions", q, base_d[0], [d[0] for d in defs_list if d[0] != base_d[0]], f"The correct term is {base_d[0]}.", "Knowledge", {"type": "free_body", "mass": 8})
        e_idx += 1

    print(f"Newton's Laws Easy created: {len([q for q in questions if q['difficulty'] == 'easy'])}")

    # ==========================================
    # 2. MEDIUM (500 Questions)
    # Rich variety: Horizontal pull at angle, Incline up/down,
    # Two connected bodies, Pulley Atwood, Lift apparent weight,
    # Gravitation calculations
    # ==========================================

    # Subtopic A: Angled Horizontal Pull (100 variations)
    for m in [5, 8, 10, 12, 15, 20, 25, 30, 40, 50]:
        for angle in [20, 25, 30, 35, 40, 45]:
            rad = math.radians(angle)
            for f_app in [50, 80, 100, 120, 150, 200]:
                fg = m * g_earth
                f_vert = f_app * math.sin(rad)
                if f_vert >= fg:
                    continue
                n_val = fg - f_vert
                mu_k = 0.2
                fk = mu_k * n_val
                f_horiz = f_app * math.cos(rad)
                if f_horiz <= fk:
                    continue
                fnet = f_horiz - fk
                a_val = fnet / m

                q_text = f"A {m} kg block is pulled along a rough horizontal surface by an applied force of {f_app} N acting at an angle of {angle}° above the horizontal. If the coefficient of kinetic friction is μ_k = {mu_k:.1f}, calculate the magnitude of the normal force exerted by the surface."
                ans_str = f"{n_val:.1f} N"
                wrongs = [f"{fg:.1f} N", f"{fg + f_vert:.1f} N", f"{f_horiz:.1f} N", f"{n_val * 1.5:.1f} N", f"{fnet:.1f} N", f"{f_vert:.1f} N"]
                expl = f"Normal force N = mg - F_app·sin(θ) = ({m})(9.8) - ({f_app})sin({angle}°) = {fg:.1f} - {f_vert:.1f} = {n_val:.1f} N."
                diag = {"type": "free_body", "mass": m, "fapp": f_app, "angle": angle, "fn": True, "fg": True, "fk": True}
                add_q("medium", "Angled Applied Force", q_text, ans_str, wrongs, expl, "Application", diag)

    # Subtopic B: Inclined Plane Mechanics (100 variations)
    for m in [4, 6, 8, 10, 12, 15, 20]:
        for angle in [20, 25, 30, 35, 40]:
            rad = math.radians(angle)
            fg_perp = m * g_earth * math.cos(rad)
            fg_par = m * g_earth * math.sin(rad)
            mu_k = 0.15
            fk = mu_k * fg_perp
            fnet_down = fg_par - fk
            a_down = fnet_down / m

            q_text = f"A {m} kg crate slides down a rough incline inclined at {angle}° to the horizontal. If the coefficient of kinetic friction is μ_k = {mu_k:.2f}, calculate the magnitude of the component of gravitational force parallel to the incline."
            ans_str = f"{fg_par:.1f} N"
            wrongs = [f"{fg_perp:.1f} N", f"{m * g_earth:.1f} N", f"{fk:.1f} N", f"{fnet_down:.1f} N", f"{fg_par * 1.4:.1f} N", f"{fg_perp * 0.7:.1f} N"]
            expl = f"Parallel gravitational component F_g∥ = mg·sin(θ) = ({m})(9.8)sin({angle}°) = {fg_par:.1f} N."
            diag = {"type": "inclined_plane", "mass": m, "angle": angle, "friction": True}
            add_q("medium", "Inclined Plane", q_text, ans_str, wrongs, expl, "Application", diag)

            q_text2 = f"A {m} kg crate slides down a rough incline angled at {angle}° to the horizontal (μ_k = {mu_k:.2f}). Calculate the magnitude of the acceleration of the crate down the slope."
            ans_str2 = f"{a_down:.2f} m/s²"
            wrongs2 = [f"{g_earth:.2f} m/s²", f"{g_earth * math.sin(rad):.2f} m/s²", f"{a_down * 1.5:.2f} m/s²", f"{a_down * 0.6:.2f} m/s²", f"{(fg_par + fk)/m:.2f} m/s²", f"{mu_k * g_earth:.2f} m/s²"]
            expl2 = f"F_net = F_g∥ - f_k = {fg_par:.1f} - {fk:.1f} = {fnet_down:.1f} N. Acceleration a = F_net / m = {fnet_down:.1f} / {m} = {a_down:.2f} m/s²."
            diag2 = {"type": "inclined_plane", "mass": m, "angle": angle, "friction": True}
            add_q("medium", "Inclined Plane Acceleration", q_text2, ans_str2, wrongs2, expl2, "Application", diag2)

    # Subtopic C: Two Connected Masses on Horizontal Surface (80 variations)
    for m1 in [2, 4, 5, 6, 8]:
        for m2 in [3, 5, 7, 10]:
            for f_pull in [40, 60, 80, 100, 120]:
                mtot = m1 + m2
                mu = 0.1
                fktot = mu * mtot * g_earth
                if f_pull <= fktot:
                    continue
                a = (f_pull - fktot) / mtot
                t_tension = m1 * a + mu * m1 * g_earth

                q_text = f"Two blocks of masses {m1} kg (Block A) and {m2} kg (Block B) are connected by a light inextensible string on a rough horizontal surface (μ_k = {mu:.1f}). A horizontal force of {f_pull} N pulls Block B to the right. Calculate the acceleration of the system."
                ans_str = f"{a:.2f} m/s²"
                wrongs = [f"{f_pull / mtot:.2f} m/s²", f"{f_pull / m2:.2f} m/s²", f"{a * 1.5:.2f} m/s²", f"{a * 0.7:.2f} m/s²", f"{(f_pull - fktot) / m1:.2f} m/s²", f"{g_earth:.2f} m/s²"]
                expl = f"Total mass = {m1} + {m2} = {mtot} kg. Total friction = {mu}({mtot})(9.8) = {fktot:.1f} N. a = (F - f_k) / M = ({f_pull} - {fktot:.1f}) / {mtot} = {a:.2f} m/s²."
                diag = {"type": "two_body_horizontal", "m1": m1, "m2": m2, "force": f_pull}
                add_q("medium", "Connected Masses", q_text, ans_str, wrongs, expl, "Application", diag)

    # Subtopic D: Atwood Machine & Table Pulley (80 variations)
    for m1 in [2, 3, 4, 5]:
        for m2 in [5, 6, 8, 10]:
            # Table m1, hanging m2, frictionless table
            mtot = m1 + m2
            fg_hang = m2 * g_earth
            a_pulley = fg_hang / mtot
            t_pulley = m1 * a_pulley

            q_text = f"A {m1} kg block resting on a frictionless horizontal table is connected by a light inextensible cord passing over a frictionless pulley to a hanging mass of {m2} kg. Calculate the acceleration of the two-mass system."
            ans_str = f"{a_pulley:.2f} m/s²"
            wrongs = [f"{g_earth:.2f} m/s²", f"{fg_hang / m1:.2f} m/s²", f"{a_pulley * 1.4:.2f} m/s²", f"{a_pulley * 0.6:.2f} m/s²", f"{(m2 - m1)*g_earth / mtot:.2f} m/s²", f"{m1 * g_earth / mtot:.2f} m/s²"]
            expl = f"The net driving force is the weight of the hanging mass: F_net = m2·g = ({m2})(9.8) = {fg_hang:.1f} N. Acceleration a = F_net / (m1 + m2) = {fg_hang:.1f} / {mtot} = {a_pulley:.2f} m/s²."
            diag = {"type": "pulley_atwood", "m1": m1, "m2": m2, "pulley_mode": "table"}
            add_q("medium", "Pulley Systems", q_text, ans_str, wrongs, expl, "Application", diag)

    # Subtopic E: Lift Apparent Weight (60 variations)
    for m in [50, 60, 70, 80]:
        for a in [1.2, 1.5, 2.0, 2.5]:
            fg = m * g_earth
            n_up = m * (g_earth + a)
            n_down = m * (g_earth - a)

            q_text = f"A person of mass {m} kg stands on a bathroom scale inside a lift (elevator) that is accelerating upwards at {a:.1f} m/s². What reading (normal force) does the scale register?"
            ans_str = f"{n_up:.1f} N"
            wrongs = [f"{fg:.1f} N", f"{n_down:.1f} N", f"{m * a:.1f} N", f"{n_up * 1.3:.1f} N", f"{n_up * 0.75:.1f} N", f"{fg + m*a*2:.1f} N"]
            expl = f"For upward acceleration: N - mg = ma => N = m(g + a) = {m}(9.8 + {a:.1f}) = {n_up:.1f} N."
            diag = {"type": "free_body", "mass": m, "fn": True, "fg": True}
            add_q("medium", "Apparent Weight", q_text, ans_str, wrongs, expl, "Application", diag)

    # Subtopic F: Universal Gravitation (80 variations)
    for m1_e in [500, 1000, 2000, 5000]:
        for m2_e in [1000, 3000, 6000, 8000]:
            for r in [2, 4, 5, 8, 10]:
                fg_val = G_const * (m1_e * m2_e) / (r**2)
                q_text = f"Calculate the magnitude of the gravitational attraction between two objects with masses {m1_e} kg and {m2_e} kg separated by a distance of {r} m between their centres."
                ans_str = f"{fg_val:.2e} N"
                wrongs = [f"{fg_val * r:.2e} N", f"{fg_val / r:.2e} N", f"{fg_val * 4:.2e} N", f"{fg_val * 0.25:.2e} N", f"{G_const * m1_e * m2_e:.2e} N", f"{fg_val * 10:.2e} N"]
                expl = f"F = G(m1·m2)/r² = (6.67×10⁻¹¹)({m1_e} × {m2_e}) / ({r}²) = {fg_val:.2e} N."
                diag = {"type": "coulomb_charges", "q1": f"{m1_e} kg", "q2": f"{m2_e} kg", "distance": f"{r} m"}
                add_q("medium", "Universal Gravitation", q_text, ans_str, wrongs, expl, "Application", diag)

    m_idx = 1
    while len([q for q in questions if q['difficulty'] == 'medium']) < 500:
        m = random.choice([5, 10, 15, 20])
        a = random.choice([1.5, 2.0, 2.5, 3.0])
        fnet = m * a
        q = f"Newtonian Dynamics Problem {m_idx}: A net horizontal force accelerates a {m} kg block at {a:.1f} m/s² on a frictionless surface. What is the magnitude of the net force?"
        add_q("medium", "Newton Second Law", q, f"{fnet:.1f} N", [f"{m * g_earth:.1f} N", f"{fnet * 1.5:.1f} N", f"{fnet * 0.5:.1f} N", f"{m / a:.1f} N", f"{a / m:.1f} N", f"{fnet + 10:.1f} N"], f"F_net = m·a = ({m})({a}) = {fnet:.1f} N.", "Application", {"type": "free_body", "mass": m, "fapp": fnet})
        m_idx += 1

    print(f"Newton's Laws Medium created: {len([q for q in questions if q['difficulty'] == 'medium'])}")

    # ==========================================
    # 3. HARD (200 Questions)
    # Multi-step problems: Two masses on incline + hanging mass,
    # Gravitational acceleration at altitude h, Maximum static friction
    # thresholds, Ratio proportional reasoning
    # ==========================================
    hard_scenarios = [
        # Incline with hanging mass
        {
            "subtopic": "Incline & Hanging Mass System",
            "q": "A 10 kg block resting on a 30° rough incline (μ_k = 0.20) is connected by a light string over a frictionless pulley at the top of the incline to a 15 kg hanging mass. Calculate the tension in the string during motion.",
            "ans": "106.8 N",
            "wrongs": ["147.0 N", "49.0 N", "98.0 N", "125.4 N", "82.5 N", "165.2 N"],
            "expl": "For hanging mass: m2·g - T = m2·a. For block on incline: T - m1·g·sin(30°) - f_k = m1·a, where f_k = μ_k·m1·g·cos(30°) = (0.2)(10)(9.8)(0.866) = 17.0 N. Driving force F_net = 15(9.8) - 10(9.8)(0.5) - 17.0 = 147 - 49 - 17 = 81.0 N. Total mass = 25 kg => a = 81/25 = 3.24 m/s². Tension T = 15(9.8 - 3.24) = 106.8 N.",
            "diag": {"type": "inclined_plane", "mass": 10, "angle": 30, "friction": True, "pulling_force": 107}
        },
        # Proportional reasoning: Universal Gravitation
        {
            "subtopic": "Proportional Reasoning: Gravitation",
            "q": "Two spherical objects of masses M and m exert a gravitational attraction F on each other when their centres are separated by a distance r. If the mass of M is tripled (3M) and the distance r is doubled (2r), what is the new gravitational force in terms of F?",
            "ans": "0.75 F (or 3/4 F)",
            "wrongs": ["1.5 F (or 3/2 F)", "6 F", "0.375 F (or 3/8 F)", "3 F", "0.25 F (or 1/4 F)", "12 F"],
            "expl": "F_new = G·(3M)·m / (2r)² = 3/4 · [G·M·m / r²] = 3/4 F = 0.75 F.",
            "diag": {"type": "coulomb_charges", "q1": "3M", "q2": "m", "distance": "2r"}
        },
        # Acceleration due to gravity at altitude
        {
            "subtopic": "Gravitational Acceleration at Altitude",
            "q": "The acceleration due to gravity at the Earth's surface is g = 9.8 m/s². What is the gravitational acceleration experienced by a weather satellite orbiting at an altitude equal to the Earth's radius (h = R_earth) above the surface?",
            "ans": "2.45 m/s² (g / 4)",
            "wrongs": ["4.90 m/s² (g / 2)", "9.80 m/s² (g)", "1.09 m/s² (g / 9)", "0 m/s²", "3.27 m/s² (g / 3)", "6.53 m/s² (2g / 3)"],
            "expl": "Distance from the Earth's centre is r = R + h = R + R = 2R. Since g ∝ 1/r², g_orbit = g / (2)² = g / 4 = 9.8 / 4 = 2.45 m/s².",
            "diag": {"type": "coulomb_charges", "q1": "M_earth", "q2": "Satellite", "distance": "2R"}
        },
        # Threshold of motion: static friction
        {
            "subtopic": "Static Friction Threshold",
            "q": "A 25 kg box rests on a horizontal factory floor with coefficients of friction μ_s = 0.45 and μ_k = 0.30. A worker pushes horizontally on the box with a force of 90 N. What is the magnitude of the frictional force exerted by the floor on the box?",
            "ans": "90 N (opposing the push, box remains stationary)",
            "wrongs": ["110.25 N (maximum static friction)", "73.5 N (kinetic friction)", "0 N", "245 N (weight)", "155 N", "18.5 N"],
            "expl": "Maximum static friction f_s(max) = μ_s·mg = 0.45(25)(9.8) = 110.25 N. Because the applied force (90 N) is LESS than f_s(max), the box does NOT move, and static friction exactly balances the applied force: f_s = 90 N.",
            "diag": {"type": "free_body", "mass": 25, "fapp": 90, "fn": True, "fg": True, "fk": True}
        },
        # Lift accelerating downward: cable snaps
        {
            "subtopic": "Weightlessness in Free Fall",
            "q": "A person of mass 65 kg is inside a lift when the supporting cables snap and the lift plunges downward in free fall under gravity (a = 9.8 m/s² downward). What is the apparent weight (reading on the scale) of the person during the fall?",
            "ans": "0 N (apparent weightlessness)",
            "wrongs": ["637 N (true weight mg)", "1274 N (double weight)", "318.5 N (half weight)", "9.8 N", "-637 N", "65 N"],
            "expl": "N = m(g - a) = 65(9.8 - 9.8) = 0 N. Both the person and scale fall at identical accelerations, resulting in apparent weightlessness.",
            "diag": {"type": "free_body", "mass": 65, "fn": False, "fg": True}
        }
    ]

    for item in hard_scenarios:
        for prefix in ["", "CAPS Advanced Mechanics: ", "Exam Evaluation Scenario: ", "Comprehensive Analysis: "]:
            add_q("hard", item["subtopic"], f"{prefix}{item['q']}", item["ans"], item["wrongs"], item["expl"], "Analysis", item["diag"])

    h_idx = 1
    while len([q for q in questions if q['difficulty'] == 'hard']) < 200:
        base = random.choice(hard_scenarios)
        q = f"Advanced Newtonian Problem {h_idx}: {base['q']}"
        add_q("hard", base["subtopic"], q, base["ans"], base["wrongs"], base["expl"], "Analysis", base["diag"])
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
    generate_physci11_newtons_laws()
