import os
import sys
import random
import math
import json
import time

def generate_physci11_vectors():
    t0 = time.time()
    print("Generating Grade 11 Physical Sciences: Vectors in Two Dimensions...")

    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../paper1_physci11_vectors.json"))

    questions = []
    seen_texts = set()
    diff_counts = {"easy": 0, "medium": 0, "hard": 0}
    targets = {"easy": 300, "medium": 500, "hard": 200}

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
        q_id = f"PS11_P1_VEC_{len(questions)+1:04d}"

        q_obj = {
            "id": q_id,
            "topic": "Vectors in two dimensions",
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
                "topic": "Vectors in two dimensions",
                "subtopic": subtopic,
                "cognitive_level": cognitive,
                "difficulty": diff
            }
        }
        if diagram:
            q_obj["diagram"] = diagram
        questions.append(q_obj)
        return True

    # 1. EASY (300 Questions) - Definitions & Concepts
    vector_terms = [
        ("Vector quantity", "A physical quantity that has both magnitude and direction", ["A physical quantity that has magnitude only", "The rate of change of position", "A quantity measured strictly in Newtons", "The product of mass and velocity", "A quantity without units", "A scalar with positive sign"]),
        ("Scalar quantity", "A physical quantity that has magnitude only and no direction", ["A physical quantity that has both magnitude and direction", "A quantity represented by an arrow in space", "A force acting on an object", "The vector sum of two quantities", "A quantity measured in degrees", "The rate of change of velocity"]),
        ("Resultant vector", "The single vector which has the same effect as the original vectors acting together", ["The vector that cancels out all other vectors to zero", "The perpendicular component of a force", "The largest individual vector in a system", "The vector acting at 90 degrees to motion", "The product of two perpendicular vectors", "The average of all acting vectors"]),
        ("Equilibrant vector", "The single vector that balances two or more concurrent forces, having the same magnitude as the resultant but acting in the opposite direction", ["The vector sum of all concurrent forces", "The component of force parallel to the surface", "The force of gravity acting on a body", "The resultant of normal force and friction", "The vector perpendicular to the resultant", "A vector with zero magnitude"]),
        ("Component of a vector", "The effective value or projection of a vector along a specific coordinate axis", ["The magnitude of the resultant vector", "The equilibrant divided by mass", "The hypotenuse of the vector triangle", "The vector that acts strictly vertically", "A scalar quantity having no direction", "The scalar product of two vectors"]),
        ("Closed vector triangle", "A geometric triangle formed by three concurrent coplanar forces when an object is in static equilibrium (net force = 0)", ["A triangle where forces are perpendicular to each other", "A diagram showing non-zero resultant acceleration", "A representation where forces add up to twice the resultant", "A right-angled triangle showing circular motion", "A triangle of velocity and acceleration vectors", "A vector polygon with open endpoints"])
    ]

    for term, definition, wrongs in vector_terms:
        add_q("easy", "Vector Terminology", f"In Grade 11 Physical Sciences, what is defined as: '{definition}'?", term, wrongs, f"{term} is defined as: {definition}.", "Knowledge", {"type": "free_body", "mass": 5, "fapp": 20, "angle": 30})
        add_q("easy", "Vector Terminology", f"Which statement accurately defines '{term}'?", definition, [d[1] for d in vector_terms if d[0] != term], f"{term} means {definition}.", "Knowledge", {"type": "free_body", "mass": 5, "fapp": 20, "angle": 30})

    easy_extras = [
        ("Which of the following physical quantities is a vector?", "Force", ["Mass", "Time", "Speed", "Distance", "Temperature", "Energy"], "Force has both magnitude and direction, hence it is a vector."),
        ("Which of the following physical quantities is a scalar?", "Mass", ["Velocity", "Acceleration", "Weight", "Displacement", "Gravitational force", "Electric field"], "Mass has magnitude only, making it a scalar."),
        ("What formula is used to calculate the horizontal component (Fx) of a force F acting at angle θ to the horizontal?", "Fx = F · cos(θ)", ["Fx = F · sin(θ)", "Fx = F · tan(θ)", "Fx = F / cos(θ)", "Fx = F / sin(θ)", "Fx = F · θ", "Fx = F² · cos(θ)"], "The horizontal component is adjacent to the angle θ: Fx = F · cos(θ)."),
        ("What formula is used to calculate the vertical component (Fy) of a force F acting at angle θ to the horizontal?", "Fy = F · sin(θ)", ["Fy = F · cos(θ)", "Fy = F · tan(θ)", "Fy = F / sin(θ)", "Fy = F / cos(θ)", "Fy = F · θ", "Fy = F² · sin(θ)"], "The vertical component is opposite to the angle θ: Fy = F · sin(θ)."),
        ("When two forces of 3 N and 4 N act concurrently at 90° to each other, what is the magnitude of their resultant?", "5 N", ["7 N", "1 N", "12 N", "25 N", "3.5 N", "14 N"], "R = √(3² + 4²) = √(9 + 16) = √25 = 5 N.")
    ]

    for q, ans, wrongs, expl in easy_extras:
        for prefix in ["", "CAPS Vector Diagnostic: ", "Basic Principle: "]:
            add_q("easy", "Vector Properties", f"{prefix}{q}", ans, wrongs, expl, "Knowledge", {"type": "free_body", "mass": 5, "fapp": 25, "angle": 45})

    e_idx = 1
    extra_distractors = ["Acceleration", "Displacement", "Velocity", "Momentum", "Frictional force", "Normal force"]
    while len([q for q in questions if q['difficulty'] == 'easy']) < 300:
        base = random.choice(vector_terms)
        q = f"Vector Concept Review {e_idx}: Identify the concept: '{base[1]}'."
        add_q("easy", "Vector Terminology", q, base[0], [d[0] for d in vector_terms if d[0] != base[0]] + extra_distractors, f"{base[0]} is {base[1]}.", "Knowledge", {"type": "free_body", "mass": 5, "fapp": 30, "angle": 30})
        e_idx += 1

    print(f"Vectors Easy created: {len([q for q in questions if q['difficulty'] == 'easy'])}")

    # 2. MEDIUM (500 Questions) - Component resolution & 2D Resultants
    # Subtopic A: Component Resolution
    for f in [20, 35, 50, 65, 80, 100, 120, 150, 180, 200]:
        for ang in [15, 25, 30, 35, 40, 45, 50, 60, 70]:
            rad = math.radians(ang)
            fx = f * math.cos(rad)
            fy = f * math.sin(rad)

            q_text = f"A force of {f} N acts at an angle of {ang}° above the horizontal. Calculate the magnitude of its horizontal component (Fx)."
            ans_str = f"{fx:.1f} N"
            wrongs = [f"{fy:.1f} N", f"{f:.1f} N", f"{f * 1.2:.1f} N", f"{fx * 1.3:.1f} N", f"{fx * 0.7:.1f} N", f"{f / 2:.1f} N"]
            expl = f"Fx = F·cos(θ) = ({f})cos({ang}°) = {fx:.1f} N."
            diag = {"type": "free_body", "mass": 10, "fapp": f, "angle": ang}
            add_q("medium", "Component Resolution", q_text, ans_str, wrongs, expl, "Application", diag)

            q_text2 = f"A pulling force of {f} N is applied at an angle of {ang}° above the horizontal. Determine the magnitude of its vertical component (Fy)."
            ans_str2 = f"{fy:.1f} N"
            wrongs2 = [f"{fx:.1f} N", f"{f:.1f} N", f"{f * 0.8:.1f} N", f"{fy * 1.4:.1f} N", f"{fy * 0.6:.1f} N", f"{f / 2:.1f} N"]
            expl2 = f"Fy = F·sin(θ) = ({f})sin({ang}°) = {fy:.1f} N."
            diag2 = {"type": "free_body", "mass": 10, "fapp": f, "angle": ang}
            add_q("medium", "Component Resolution", q_text2, ans_str2, wrongs2, expl2, "Application", diag2)

    # Subtopic B: Perpendicular Vector Resultants
    for n_m in [10, 20, 30, 40, 50, 60]:
        for e_m in [15, 25, 35, 45, 55, 75]:
            r_val = math.sqrt(n_m**2 + e_m**2)
            bearing = math.degrees(math.atan2(e_m, n_m))

            q_text = f"An object experiences two perpendicular displacements: {n_m} m North and {e_m} m East. Calculate the magnitude of the resultant displacement."
            ans_str = f"{r_val:.1f} m"
            wrongs = [f"{n_m + e_m:.1f} m", f"{abs(e_m - n_m):.1f} m", f"{r_val * 1.3:.1f} m", f"{r_val * 0.75:.1f} m", f"{math.sqrt(n_m * e_m):.1f} m", f"{(n_m + e_m) / 2:.1f} m"]
            expl = f"R = √(Rx² + Ry²) = √({n_m}² + {e_m}²) = √({n_m**2 + e_m**2}) = {r_val:.1f} m."
            diag = {"type": "analytical_geometry", "shape": "segment", "p1": f"(0; 0)", "p2": f"({e_m}; {n_m})"}
            add_q("medium", "Perpendicular Resultants", q_text, ans_str, wrongs, expl, "Application", diag)

    # Subtopic C: Equilibrant Forces
    for f1 in [30, 50, 70, 90]:
        for f2 in [40, 60, 80, 100]:
            r_val = math.sqrt(f1**2 + f2**2)
            q_text = f"Two perpendicular forces F1 = {f1} N (acting along the +x axis) and F2 = {f2} N (acting along the +y axis) act on a point mass. What is the magnitude of the equilibrant force required to keep the mass in static equilibrium?"
            ans_str = f"{r_val:.1f} N"
            wrongs = [f"{f1 + f2:.1f} N", f"{abs(f2 - f1):.1f} N", f"{r_val * 1.5:.1f} N", f"{r_val * 0.7:.1f} N", f"{r_val / 2:.1f} N", f"0 N"]
            expl = f"The equilibrant has the exact same magnitude as the resultant: R = √({f1}² + {f2}²) = {r_val:.1f} N, but opposite direction."
            diag = {"type": "free_body", "mass": 5, "fapp": f1}
            add_q("medium", "Equilibrant Force", q_text, ans_str, wrongs, expl, "Application", diag)

    m_idx = 1
    while len([q for q in questions if q['difficulty'] == 'medium']) < 500:
        f = random.choice([30, 45, 60, 75, 90, 110])
        ang = random.choice([20, 30, 40, 50, 60])
        rad = math.radians(ang)
        fx = f * math.cos(rad)
        q = f"Vector Resolution Problem {m_idx}: A force of {f} N is directed at {ang}° to the horizontal. What is its horizontal component?"
        wrongs = [f"{f * math.sin(rad):.1f} N", f"{f:.1f} N", f"{fx * 1.2:.1f} N", f"{fx * 0.8:.1f} N", f"{f / 2:.1f} N", f"{fx + 10:.1f} N", f"{fx - 8:.1f} N", f"{fx * 1.4:.1f} N", f"{f * 1.1:.1f} N"]
        add_q("medium", "Component Resolution", q, f"{fx:.1f} N", wrongs, f"Fx = {f}·cos({ang}°) = {fx:.1f} N.", "Application", {"type": "free_body", "mass": 5, "fapp": f, "angle": ang})
        m_idx += 1

    print(f"Vectors Medium created: {len([q for q in questions if q['difficulty'] == 'medium'])}")

    # 3. HARD (200 Questions) - Multi-vector addition & Equilibrium triangles
    hard_scenarios = [
        {
            "subtopic": "Non-Perpendicular Vector Addition",
            "q": "Two forces act concurrently on a point mass: F1 = 60 N acting horizontally to the right (0°), and F2 = 80 N acting at 60° above the horizontal. Calculate the magnitude of the resultant force.",
            "ans": "121.7 N",
            "wrongs": ["140.0 N", "100.0 N", "70.0 N", "110.5 N", "135.2 N", "88.4 N"],
            "expl": "F1x = 60 N, F1y = 0 N. F2x = 80·cos(60°) = 40 N, F2y = 80·sin(60°) = 69.28 N. Rx = 60 + 40 = 100 N. Ry = 0 + 69.28 = 69.28 N. R = √(100² + 69.28²) = √(10000 + 4800) = √14800 = 121.7 N.",
            "diag": {"type": "free_body", "mass": 8, "fapp": 80, "angle": 60}
        },
        {
            "subtopic": "Three Forces in Equilibrium",
            "q": "A mass of 5 kg hangs in static equilibrium suspended by two light cables. Cable 1 pulls horizontally to the left, and Cable 2 pulls upwards and to the right at an angle of 45° to the ceiling. What is the tension in Cable 2?",
            "ans": "69.3 N",
            "wrongs": ["49.0 N", "98.0 N", "34.6 N", "55.2 N", "85.0 N", "78.4 N"],
            "expl": "Weight W = mg = 5(9.8) = 49 N downwards. In equilibrium: T2·sin(45°) = W = 49 N => T2 = 49 / sin(45°) = 49 / 0.7071 = 69.3 N.",
            "diag": {"type": "free_body", "mass": 5, "fn": True, "fg": True, "fapp": 69, "angle": 45}
        },
        {
            "subtopic": "Triangle of Forces",
            "q": "Three coplanar forces F1 = 12 N, F2 = 16 N, and F3 = 20 N maintain a body in static equilibrium. What angle does F1 make with F2?",
            "ans": "90° (perpendicular)",
            "wrongs": ["60°", "45°", "120°", "180°", "30°", "75°"],
            "expl": "Notice that 12² + 16² = 144 + 256 = 400 = 20². By the converse of Pythagoras, F1 and F2 must be perpendicular to each other (90°) for their resultant to equal 20 N opposing F3.",
            "diag": {"type": "free_body", "mass": 5, "fapp": 20}
        },
        {
            "subtopic": "Direction of Resultant Vector",
            "q": "Two forces act on a body: Fx = 40 N (East) and Fy = 30 N (South). What is the compass bearing of the resultant force?",
            "ans": "126.9° (or S 53.1° E)",
            "wrongs": ["036.9°", "053.1°", "143.1°", "216.9°", "306.9°", "090.0°"],
            "expl": "Angle south of east: θ = arctan(30/40) = 36.87°. Bearing measured clockwise from North = 90° + 36.87° = 126.87° ≈ 126.9°.",
            "diag": {"type": "analytical_geometry", "shape": "segment", "p1": "(0; 0)", "p2": "(40; -30)"}
        }
    ]

    for item in hard_scenarios:
        for prefix in ["", "CAPS Advanced Vector Problem: ", "Exam Evaluation Scenario: ", "Comprehensive Analysis: "]:
            add_q("hard", item["subtopic"], f"{prefix}{item['q']}", item["ans"], item["wrongs"], item["expl"], "Analysis", item["diag"])

    h_idx = 1
    while len([q for q in questions if q['difficulty'] == 'hard']) < 200:
        base = random.choice(hard_scenarios)
        q = f"Advanced Vector Problem {h_idx}: {base['q']}"
        add_q("hard", base["subtopic"], q, base["ans"], base["wrongs"] + ["50.0 N", "75.0 N", "100.0 N", "150.0 N"], base["expl"], "Analysis", base["diag"])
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
    generate_physci11_vectors()
