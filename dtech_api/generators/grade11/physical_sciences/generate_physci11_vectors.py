import json
import math
import os
import random
import time


def generate_physci11_vectors():
    t0 = time.time()
    random.seed(11101)
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../paper1_physci11_vectors.json"))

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
            "id": f"PS11_P1_VEC_{len(questions)+1:04d}",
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
                "difficulty": diff,
            },
        }
        if diagram:
            q_obj["diagram"] = diagram
        questions.append(q_obj)
        return True

    # ==========================================================
    # 1. EASY (300): Terminology, Vector vs Scalar, 1D Collinear Resultants, Pythagorean Triples
    # ==========================================================
    vector_terms = [
        ("Vector quantity", "A physical quantity that has both magnitude and direction",
         ["A physical quantity that has magnitude only", "The rate of change of position", "A quantity measured strictly in Newtons", "The product of mass and velocity", "A quantity without units", "A scalar with positive sign"]),
        ("Scalar quantity", "A physical quantity that has magnitude only and no direction",
         ["A physical quantity that has both magnitude and direction", "A quantity represented by an arrow in space", "A force acting on an object", "The vector sum of two quantities", "A quantity measured in degrees", "The rate of change of velocity"]),
        ("Resultant vector", "The single vector which has the same effect as the original vectors acting together",
         ["The vector that cancels out all other vectors to zero", "The perpendicular component of a force", "The largest individual vector in a system", "The vector acting at 90 degrees to motion", "The product of two perpendicular vectors", "The average of all acting vectors"]),
        ("Equilibrant vector", "The single vector that balances two or more concurrent forces, having the same magnitude as the resultant but acting in the opposite direction",
         ["The vector sum of all concurrent forces", "The component of force parallel to the surface", "The force of gravity acting on a body", "The resultant of normal force and friction", "The vector perpendicular to the resultant", "A vector with zero magnitude"]),
        ("Component of a vector", "The effective value or projection of a vector along a specific coordinate axis",
         ["The magnitude of the resultant vector", "The equilibrant divided by mass", "The hypotenuse of the vector triangle", "The vector that acts strictly vertically", "A scalar quantity having no direction", "The scalar product of two vectors"]),
        ("Closed vector triangle", "A geometric triangle formed by three concurrent coplanar forces when an object is in static equilibrium (net force = 0)",
         ["A triangle where forces are perpendicular to each other", "A diagram showing non-zero resultant acceleration", "A representation where forces add up to twice the resultant", "A right-angled triangle showing circular motion", "A triangle of velocity and acceleration vectors", "A vector polygon with open endpoints"]),
    ]
    all_vec_term_names = [d[0] for d in vector_terms] + ["Normal force", "Friction vector", "Unit vector"]
    for term, definition, wrongs in vector_terms:
        add_q("easy", "Vector Terminology", f"In Grade 11 Physical Sciences, what is defined as: '{definition}'?", term, [t for t in all_vec_term_names if t != term], f"{term} is defined as: {definition}.", "Knowledge")
        add_q("easy", "Vector Terminology", f"Which statement accurately defines '{term}'?", definition, wrongs, f"{term} means {definition}.", "Knowledge")

    # Vector vs Scalar classification
    vec_list = ["Force", "Velocity", "Acceleration", "Weight", "Displacement", "Electric field", "Momentum", "Impulse"]
    sca_list = ["Mass", "Time", "Speed", "Distance", "Temperature", "Energy", "Work", "Power"]
    for vq in vec_list:
        wr = random.sample(sca_list, 6)
        add_q("easy", "Vectors vs Scalars", f"Which of the following physical quantities is a **vector** quantity?", vq, wr, f"{vq} requires both magnitude and direction.")
    for sq in sca_list:
        wr = random.sample(vec_list, 6)
        add_q("easy", "Vectors vs Scalars", f"Which of the following physical quantities is a **scalar** quantity?", sq, wr, f"{sq} has magnitude only and no direction.")

    # 1D collinear forces (same direction & opposite direction) (150)
    for f1 in range(10, 85, 5):
        for f2 in range(5, 65, 5):
            if diff_counts["easy"] >= 165:
                break
            if f1 == f2:
                continue
            r_same = f1 + f2
            q1 = f"Two horizontal forces of ${f1}\\text{{ N}}$ East and ${f2}\\text{{ N}}$ East act simultaneously on a crate. Calculate the magnitude and direction of the resultant force."
            w1 = [f"{abs(f1 - f2)} N East", f"{r_same} N West", f"{abs(f1 - f2)} N West", f"{r_same + 5} N East", f"{max(1, r_same - 5)} N East", f"{round(math.sqrt(f1*f1 + f2*f2), 1)} N East"]
            add_q("easy", "Collinear Resultants", q1, f"{r_same} N East", w1, f"Forces in the same direction add: $R = {f1} + {f2} = {r_same}\\text{{ N}}$ East.", diagram={"type": "free_body", "mass": 5, "fapp": f1, "angle": 0})

            if diff_counts["easy"] >= 165:
                break
            r_opp = abs(f1 - f2)
            dir_r = "East" if f1 > f2 else "West"
            opp_d = "West" if dir_r == "East" else "East"
            q2 = f"A force of ${f1}\\text{{ N}}$ East and a force of ${f2}\\text{{ N}}$ West act on a block. Determine the net force acting on the block."
            w2 = [f"{f1 + f2} N {dir_r}", f"{r_opp} N {opp_d}", f"{f1 + f2} N {opp_d}", f"{r_opp + 5} N {dir_r}", f"{max(1, r_opp - 2)} N {dir_r}", f"{round(math.sqrt(f1*f1 + f2*f2), 1)} N {dir_r}"]
            add_q("easy", "Collinear Resultants", q2, f"{r_opp} N {dir_r}", w2, f"Take East as positive: $R = {f1} - {f2} = {f1 - f2:+d}\\text{{ N}}$, i.e. ${r_opp}\\text{{ N}}$ {dir_r}.", diagram={"type": "free_body", "mass": 5, "fapp": f1, "angle": 0})

    # Clean perpendicular Pythagorean triple resultants (remaining easy)
    triples = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15), (7, 24, 25)]
    for a, b_s, c in triples:
        for mult in range(1, 30):
            if diff_counts["easy"] >= targets["easy"]:
                break
            fa, fb, fc = a * mult, b_s * mult, c * mult
            q = f"Two perpendicular forces of ${fa}\\text{{ N}}$ North and ${fb}\\text{{ N}}$ East act concurrently on a point. What is the magnitude of the resultant force?"
            wrongs = [f"{fa + fb} N", f"{abs(fb - fa)} N", f"{fc + 2} N", f"{max(1, fc - 2)} N", f"{fc * 2} N", f"{fa * fb} N", f"{(fa + fb)//2} N"]
            add_q("easy", "Perpendicular Resultants", q, f"{fc} N", wrongs, f"$R = \\sqrt{{{fa}^2 + {fb}^2}} = {fc}\\text{{ N}}$.", diagram={"type": "analytical_geometry", "shape": "segment", "p1": "(0; 0)", "p2": f"({fb}; {fa})"})

    # ==========================================================
    # 2. MEDIUM (500): Component Resolution, Inclined Weight Components, Perpendicular Magnitude & Bearing, Equilibrant
    # ==========================================================
    # 2a. Component Resolution Fx & Fy (180)
    med_comp = 0
    for f in [20, 35, 50, 65, 80, 100, 120, 150, 180, 200, 240]:
        for ang in [15, 25, 30, 35, 40, 45, 50, 60, 70, 75]:
            if med_comp >= 180 or diff_counts["medium"] >= targets["medium"]:
                break
            rad = math.radians(ang)
            fx, fy = f * math.cos(rad), f * math.sin(rad)
            q1 = f"A force of ${f}\\text{{ N}}$ acts at an angle of ${ang}^\\circ$ above the horizontal. Calculate the magnitude of its horizontal component ($F_x$)."
            w1 = [f"{fy:.1f} N", f"{f:.1f} N", f"{f * 1.2:.1f} N", f"{fx * 1.3:.1f} N", f"{fx * 0.7:.1f} N", f"{f / 2:.1f} N"]
            if add_q("medium", "Component Resolution", q1, f"{fx:.1f} N", w1, f"$F_x = F\\cos\\theta = {f}\\cos {ang}^\\circ = {fx:.1f}\\text{{ N}}$.",
                     diagram={"type": "free_body", "mass": 10, "fapp": f, "angle": ang}):
                med_comp += 1
            if med_comp >= 180 or diff_counts["medium"] >= targets["medium"]:
                break
            q2 = f"A pulling force of ${f}\\text{{ N}}$ is applied at ${ang}^\\circ$ above the horizontal. Determine the magnitude of its vertical component ($F_y$)."
            w2 = [f"{fx:.1f} N", f"{f:.1f} N", f"{f * 0.8:.1f} N", f"{fy * 1.4:.1f} N", f"{fy * 0.6:.1f} N", f"{f / 2:.1f} N"]
            if add_q("medium", "Component Resolution", q2, f"{fy:.1f} N", w2, f"$F_y = F\\sin\\theta = {f}\\sin {ang}^\\circ = {fy:.1f}\\text{{ N}}$.",
                     diagram={"type": "free_body", "mass": 10, "fapp": f, "angle": ang}):
                med_comp += 1

    # 2b. Weight components on an inclined plane (120)
    med_inc = 0
    for mass in [4, 5, 8, 10, 12, 15, 20, 25]:
        for ang in [15, 20, 25, 30, 35, 40, 45, 50]:
            if med_inc >= 120 or diff_counts["medium"] >= targets["medium"]:
                break
            w = mass * 9.8
            w_par = w * math.sin(math.radians(ang))
            w_perp = w * math.cos(math.radians(ang))
            q1 = f"A ${mass}\\text{{ kg}}$ block rests on a slope inclined at ${ang}^\\circ$ to the horizontal. Calculate the component of gravitational force parallel to the slope ($F_{{g\\parallel}}$)."
            w1 = [f"{w_perp:.1f} N", f"{w:.1f} N", f"{w_par * 1.5:.1f} N", f"{w_par * 0.5:.1f} N", f"{mass * math.sin(math.radians(ang)):.1f} N", f"{w_par + 12:.1f} N"]
            diag = {"type": "inclined_plane", "mass": mass, "angle": ang, "friction": True}
            if add_q("medium", "Inclined Plane Components", q1, f"{w_par:.1f} N", w1,
                     f"$F_{{g\\parallel}} = mg\\sin\\theta = ({mass})(9.8)\\sin {ang}^\\circ = {w_par:.1f}\\text{{ N}}$.", diagram=diag):
                med_inc += 1
            if med_inc >= 120 or diff_counts["medium"] >= targets["medium"]:
                break
            q2 = f"A ${mass}\\text{{ kg}}$ crate sits on a ramp inclined at ${ang}^\\circ$. Calculate the magnitude of the normal force ($N$) if no other vertical forces act."
            w2 = [f"{w_par:.1f} N", f"{w:.1f} N", f"{w_perp * 1.3:.1f} N", f"{w_perp * 0.7:.1f} N", f"{mass * math.cos(math.radians(ang)):.1f} N", f"{w_perp + 15:.1f} N"]
            if add_q("medium", "Inclined Plane Components", q2, f"{w_perp:.1f} N", w2,
                     f"$N = F_{{g\\perp}} = mg\\cos\\theta = ({mass})(9.8)\\cos {ang}^\\circ = {w_perp:.1f}\\text{{ N}}$.", diagram=diag):
                med_inc += 1

    # 2c. Perpendicular resultant magnitude & compass direction (100)
    med_perp = 0
    for n_m in [10, 20, 30, 40, 50, 60, 70]:
        for e_m in [15, 25, 35, 45, 55, 75, 85]:
            if med_perp >= 100 or diff_counts["medium"] >= targets["medium"]:
                break
            r_val = math.sqrt(n_m**2 + e_m**2)
            q_text = f"An object undergoes two perpendicular displacements: ${n_m}\\text{{ m}}$ North and ${e_m}\\text{{ m}}$ East. Calculate the magnitude of the resultant displacement."
            ans_str = f"{r_val:.1f} m"
            wrongs = [f"{n_m + e_m:.1f} m", f"{abs(e_m - n_m):.1f} m", f"{r_val * 1.3:.1f} m", f"{r_val * 0.75:.1f} m", f"{math.sqrt(n_m * e_m):.1f} m", f"{(n_m + e_m) / 2:.1f} m"]
            expl = f"$R = \\sqrt{{{n_m}^2 + {e_m}^2}} = {r_val:.1f}\\text{{ m}}$."
            if add_q("medium", "Perpendicular Resultants", q_text, ans_str, wrongs, expl,
                     diagram={"type": "analytical_geometry", "shape": "segment", "p1": "(0; 0)", "p2": f"({e_m}; {n_m})"}):
                med_perp += 1

    # 2d. Equilibrant force (remaining medium)
    for f1 in [15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100, 120]:
        for f2 in [25, 35, 45, 55, 65, 75, 85, 95, 105, 115, 125]:
            if diff_counts["medium"] >= targets["medium"]:
                break
            r_val = math.sqrt(f1**2 + f2**2)
            theta = math.degrees(math.atan2(f2, f1))
            eq_dir = (theta + 180.0) % 360.0
            q_text = f"Two perpendicular forces $F_1 = {f1}\\text{{ N}}$ ($0^\\circ$) and $F_2 = {f2}\\text{{ N}}$ ($90^\\circ$) act on a point mass. What is the magnitude of the equilibrant force?"
            ans_str = f"{r_val:.1f} N"
            wrongs = [f"{f1 + f2:.1f} N", f"{abs(f2 - f1):.1f} N", f"{r_val * 1.5:.1f} N", f"{r_val * 0.7:.1f} N", f"{r_val / 2:.1f} N", "0.0 N", f"{r_val + 14.0:.1f} N"]
            expl = f"The equilibrant has the same magnitude as the resultant: $R = \\sqrt{{{f1}^2 + {f2}^2}} = {r_val:.1f}\\text{{ N}}$ (directed at ${eq_dir:.1f}^\\circ$)."
            add_q("medium", "Equilibrant Force", q_text, ans_str, wrongs, expl, diagram={"type": "free_body", "mass": 5, "fapp": f1})

    # 2e. Extra resultant displacement pairs if medium still needed
    for n_m in range(12, 95, 7):
        for e_m in range(14, 98, 7):
            if diff_counts["medium"] >= targets["medium"]:
                break
            r_val = math.sqrt(n_m**2 + e_m**2)
            q_text = f"A drone flies ${n_m}\\text{{ m}}$ North and then ${e_m}\\text{{ m}}$ West. Calculate the magnitude of its resultant displacement."
            wrongs = [f"{n_m + e_m:.1f} m", f"{abs(e_m - n_m):.1f} m", f"{r_val * 1.3:.1f} m", f"{r_val * 0.75:.1f} m", f"{r_val + 9.5:.1f} m", f"{max(1.0, r_val - 8.5):.1f} m", f"{(n_m + e_m)/2:.1f} m"]
            add_q("medium", "Perpendicular Resultants", q_text, f"{r_val:.1f} m", wrongs,
                  f"$R = \\sqrt{{{n_m}^2 + {e_m}^2}} = {r_val:.1f}\\text{{ m}}$.",
                  diagram={"type": "analytical_geometry", "shape": "segment", "p1": "(0; 0)", "p2": f"({-e_m}; {n_m})"})

    # ==========================================================
    # 3. HARD (200): Non-Perpendicular Component Addition, 3-Force Equilibrium Cables, Resultant Compass Bearing
    # ==========================================================
    # 3a. Non-perpendicular 2-vector addition via components (70)
    hard_add = 0
    for f1 in [40, 60, 80, 100, 120]:
        for f2 in [50, 70, 90, 110]:
            for ang in [30, 45, 60, 120]:
                if hard_add >= 70 or diff_counts["hard"] >= targets["hard"]:
                    break
                rx = f1 + f2 * math.cos(math.radians(ang))
                ry = f2 * math.sin(math.radians(ang))
                r_mag = math.sqrt(rx * rx + ry * ry)
                q = (f"Two forces act concurrently on a point: $F_1 = {f1}\\text{{ N}}$ horizontally right ($0^\\circ$), "
                     f"and $F_2 = {f2}\\text{{ N}}$ at ${ang}^\\circ$ above the positive $x$-axis. Calculate the magnitude of the resultant force.")
                wrongs = [
                    f"{f1 + f2:.1f} N",
                    f"{abs(f1 - f2):.1f} N",
                    f"{math.sqrt(f1*f1 + f2*f2):.1f} N",
                    f"{r_mag * 1.25:.1f} N",
                    f"{r_mag * 0.75:.1f} N",
                    f"{abs(rx):.1f} N",
                ]
                expl = f"$R_x = {f1} + {f2}\\cos {ang}^\\circ = {rx:.2f}\\text{{ N}}$, $R_y = {f2}\\sin {ang}^\\circ = {ry:.2f}\\text{{ N}}$, $R = \\sqrt{{R_x^2 + R_y^2}} = {r_mag:.1f}\\text{{ N}}$."
                if add_q("hard", "Non-Perpendicular Vector Addition", q, f"{r_mag:.1f} N", wrongs, expl,
                         diagram={"type": "free_body", "mass": 8, "fapp": f2, "angle": ang}):
                    hard_add += 1

    # 3b. Hanging mass in equilibrium with horizontal cable + angled cable (70)
    hard_eq = 0
    for mass in [4, 5, 6, 8, 10, 12, 15, 20, 25]:
        for ang in [25, 30, 35, 40, 45, 50, 55, 60]:
            if hard_eq >= 70 or diff_counts["hard"] >= targets["hard"]:
                break
            w = mass * 9.8
            t2 = w / math.sin(math.radians(ang))
            t1 = t2 * math.cos(math.radians(ang))
            q = (f"A ${mass}\\text{{ kg}}$ mass hangs in static equilibrium suspended by two light cables: "
                 f"Cable 1 pulls horizontally to the left, and Cable 2 pulls upwards and right at ${ang}^\\circ$ to the ceiling. "
                 f"Calculate the tension $T_2$ in Cable 2.")
            wrongs = [
                f"{w:.1f} N",
                f"{t1:.1f} N",
                f"{w * math.sin(math.radians(ang)):.1f} N",
                f"{w / math.cos(math.radians(ang)):.1f} N",
                f"{t2 * 1.3:.1f} N",
                f"{t2 * 0.7:.1f} N",
            ]
            expl = f"$W = ({mass})(9.8) = {w:.1f}\\text{{ N}}$. Vertical equilibrium: $T_2\\sin {ang}^\\circ = {w:.1f} \\Rightarrow T_2 = {t2:.1f}\\text{{ N}}$."
            if add_q("hard", "Three Forces in Equilibrium", q, f"{t2:.1f} N", wrongs, expl,
                     diagram={"type": "free_body", "mass": mass, "fapp": round(t2), "angle": ang}):
                hard_eq += 1

    # 3c. Compass bearing of 2-component vector in all 4 quadrants (remaining hard)
    for fx in [18, 25, 32, 35, 40, 48, 55, 65, 70, 85]:
        for fy in [15, 20, 28, 30, 42, 45, 52, 60, 75]:
            for ns, ew in [("North", "East"), ("South", "East"), ("South", "West"), ("North", "West")]:
                if diff_counts["hard"] >= targets["hard"]:
                    break
                if fx == fy:
                    continue
                vx = fx if ew == "East" else -fx
                vy = fy if ns == "North" else -fy
                bearing = math.degrees(math.atan2(vx, vy)) % 360.0
                q = f"Two perpendicular forces act on a boat: ${fx}\\text{{ N}}$ {ew} and ${fy}\\text{{ N}}$ {ns}. Calculate the compass bearing (measured clockwise from North) of the resultant force."
                corr = f"{bearing:05.1f}°"
                cands = [
                    (360.0 - bearing) % 360.0,
                    (bearing + 90.0) % 360.0,
                    (bearing + 180.0) % 360.0,
                    math.degrees(math.atan2(fy, fx)),
                    90.0 - math.degrees(math.atan2(fy, fx)),
                    (bearing + 45.0) % 360.0,
                    (bearing + 135.0) % 360.0,
                ]
                wrongs = [f"{v:05.1f}°" for v in cands if abs(v - bearing) > 0.5]
                expl = f"With East $+x$ and North $+y$, $\\vec{{R}} = ({vx}; {vy})\\text{{ N}}$, giving compass bearing ${bearing:05.1f}^\\circ$ clockwise from North."
                add_q("hard", "Direction and Compass Bearing", q, corr, wrongs, expl,
                      diagram={"type": "analytical_geometry", "mode": "compass_vector", "vx": vx, "vy": vy, "vector_label": f"R({vx}; {vy}) N"})

    assert diff_counts == targets, f"Counts do not match: {diff_counts}"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(questions)} Qs for Grade 11 Physical Sciences: Vectors ({diff_counts}) in {time.time()-t0:.2f}s")


if __name__ == "__main__":
    generate_physci11_vectors()
