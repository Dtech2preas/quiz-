#!/usr/bin/env python3
"""
DBE CAPS Grade 11 Physical Sciences: Waves, Sound & Light (Physics Paper 1)
Generates 1,000 multi-step DBE-aligned questions with pure-SVG diagrams.
Coverage:
- Snell's Law & Refraction (Calculations of n, theta1, theta2, c/v)
- Total Internal Reflection & Critical Angle (sin theta_c = n2/n1, optical fibres)
- Single-Slit Diffraction & Huygens' Principle (sin theta = lambda / a)
- Geometrical Optics & Lenses (Convex & Concave, ray tracing, lens formula, magnification)
- Wave properties, speed of sound, echoes & sonar
Diagram Engines:
- snell_refraction
- single_slit_diffraction
- lens_ray_diagram
"""

import json
import math
import random

random.seed(42)

C_SPEED = 3.00e8

MEDIA = [
    {"name": "Air", "n": 1.00},
    {"name": "Water", "n": 1.33},
    {"name": "Ethanol", "n": 1.36},
    {"name": "Perspex (Acrylic)", "n": 1.49},
    {"name": "Crown Glass", "n": 1.52},
    {"name": "Flint Glass", "n": 1.66},
    {"name": "Diamond", "n": 2.42}
]

def add_q(pool, q_dict):
    c = q_dict["correct_answer"]
    w = q_dict["wrong_answers"]
    clean_w = []
    for item in w:
        s = str(item).strip()
        if s != str(c).strip() and s not in clean_w:
            clean_w.append(s)
    extra_fallbacks = [
        "Increases by a factor of 2", "Decreases to half its value",
        "Remains constant at 3.00 × 10⁸ m·s⁻¹", "48.6°", "32.4°", "61.2°",
        "Real, inverted and magnified", "Virtual, upright and magnified",
        "Virtual, upright and diminished", "Total internal reflection occurs",
        "Wavelength increases", "Frequency remains constant"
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
            # Definition of Refraction
            add_q(easy, {
                "question": "Which statement correctly defines refraction of light?",
                "correct_answer": "The change in direction of a light wave as it passes from one optical medium to another due to a change in speed",
                "wrong_answers": [
                    "The bouncing back of light waves from a smooth polished surface",
                    "The bending of light waves around the edges of an obstacle or slit",
                    "The splitting of white light into its component spectral colours",
                    "The absorption of light energy when entering an opaque medium",
                    "The cancellation of two coherent light waves arriving out of phase",
                    "The emission of electrons when light shines on a metallic surface"
                ],
                "explanation": "Refraction is defined in CAPS as the bending or change in direction of light when it passes from one medium to another with a different optical density, caused by a change in wave speed.",
                "difficulty": "easy",
                "taxonomy": "Knowledge",
                "diagram": {
                    "type": "snell_refraction",
                    "medium1": "Air (n₁ = 1.00)",
                    "medium2": "Glass (n₂ = 1.52)",
                    "theta1": "45°",
                    "theta2": "28°"
                }
            })

        elif choice == 2:
            # Frequency during refraction
            add_q(easy, {
                "question": "When a beam of monochromatic light passes from air into water, what happens to its frequency, wavelength, and speed?",
                "correct_answer": "Frequency remains constant, wavelength decreases, speed decreases",
                "wrong_answers": [
                    "Frequency increases, wavelength decreases, speed remains constant",
                    "Frequency decreases, wavelength remains constant, speed decreases",
                    "Frequency remains constant, wavelength increases, speed increases",
                    "Frequency decreases, wavelength decreases, speed remains constant",
                    "Frequency increases, wavelength increases, speed increases",
                    "Frequency and wavelength both increase, speed decreases"
                ],
                "explanation": "Frequency is determined exclusively by the source and does not change across a medium boundary. Because water is optically denser than air, the wave speed v decreases. Since v = f·λ, wavelength λ must also decrease proportionally.",
                "difficulty": "easy",
                "taxonomy": "Comprehension",
                "diagram": {
                    "type": "snell_refraction",
                    "medium1": "Air (n₁ = 1.00)",
                    "medium2": "Water (n₂ = 1.33)",
                    "theta1": "50°",
                    "theta2": "35°"
                }
            })

        elif choice == 3:
            # Conditions for TIR
            add_q(easy, {
                "question": "Under which two conditions will total internal reflection (TIR) occur at an optical boundary?",
                "correct_answer": "Light must travel from an optically denser to less dense medium, and the angle of incidence must exceed the critical angle",
                "wrong_answers": [
                    "Light must travel from an optically less dense to denser medium, and incidence angle must be less than critical angle",
                    "Light must travel from an optically denser to less dense medium, and angle of incidence must equal 0°",
                    "Light must strike the boundary along the normal line at exactly 90°",
                    "The two media must possess identical refractive indices",
                    "Light must travel from a transparent to an opaque absorbing medium",
                    "The frequency of the incident light must exceed the threshold frequency"
                ],
                "explanation": "Total internal reflection (TIR) requires: (1) Light propagates in a medium of higher refractive index towards one of lower refractive index (n1 > n2), and (2) The angle of incidence θ1 is strictly greater than the critical angle θc.",
                "difficulty": "easy",
                "taxonomy": "Knowledge",
                "diagram": {
                    "type": "snell_refraction",
                    "medium1": "Glass (n₁ = 1.52)",
                    "medium2": "Air (n₂ = 1.00)",
                    "theta1": "θ₁ > θc",
                    "mode": "tir"
                }
            })

        elif choice == 4:
            # Definition of Critical Angle
            add_q(easy, {
                "question": "What is the critical angle of an optical medium boundary?",
                "correct_answer": "The angle of incidence in the denser medium for which the angle of refraction in the less dense medium is 90°",
                "wrong_answers": [
                    "The angle of incidence at which all light is absorbed by the medium",
                    "The angle of refraction when the incident light ray strikes along the normal",
                    "The minimum angle of incidence required for ordinary refraction to take place",
                    "The angle between the reflected ray and the refracted ray at Brewster's angle",
                    "The angle of incidence in air for which light enters a glass prism unbent",
                    "The focal angle between principal axis and focal length of a lens"
                ],
                "explanation": "The critical angle θc is defined as the angle of incidence in the optically denser medium that results in an angle of refraction of exactly 90° in the less dense medium (skimming along the interface).",
                "difficulty": "easy",
                "taxonomy": "Knowledge",
                "diagram": {
                    "type": "snell_refraction",
                    "medium1": "Water (n₁ = 1.33)",
                    "medium2": "Air (n₂ = 1.00)",
                    "theta1": "θc",
                    "mode": "critical"
                }
            })

        elif choice == 5:
            # Huygens' Principle definition
            add_q(easy, {
                "question": "Which principle states that every point on a wavefront acts as a source of secondary wavelets that spread out in all directions with a speed equal to the speed of wave propagation?",
                "correct_answer": "Huygens' principle",
                "wrong_answers": [
                    "Snell's law",
                    "Doppler principle",
                    "Superposition principle",
                    "Brewster's principle",
                    "Coulomb's principle",
                    "Faraday's principle"
                ],
                "explanation": "Huygens' principle states that every point on a wavefront acts as a point source of secondary spherical wavelets which spread out in the forward direction at the wave speed.",
                "difficulty": "easy",
                "taxonomy": "Knowledge",
                "diagram": {
                    "type": "single_slit_diffraction",
                    "slit_width": "a = 3.0 μm",
                    "wavelength": "λ = 600 nm",
                    "min_label": "Huygens' Wavelets"
                }
            })

        elif choice == 6:
            # Single-slit diffraction condition
            add_q(easy, {
                "question": "What happens to the degree of diffraction when light passes through a slit of width 'a'?",
                "correct_answer": "Diffraction becomes more pronounced (broader spread) when the slit width 'a' is decreased",
                "wrong_answers": [
                    "Diffraction becomes more pronounced when the slit width 'a' is increased significantly",
                    "Diffraction only occurs when the slit width is at least 1 000 times larger than the wavelength",
                    "Decreasing the slit width makes the central maximum narrower and sharper",
                    "The central bright fringe disappears completely if the slit width is decreased",
                    "Diffraction is independent of slit width and depends only on light intensity",
                    "Diffraction only occurs if the light source is polychromatic white light"
                ],
                "explanation": "Degree of diffraction is proportional to λ/a. As slit width 'a' decreases (approaching the order of wavelength λ), the angular spread of the central maximum increases, producing more noticeable diffraction.",
                "difficulty": "easy",
                "taxonomy": "Comprehension",
                "diagram": {
                    "type": "single_slit_diffraction",
                    "slit_width": "a < λ",
                    "wavelength": "λ",
                    "min_label": "Broad Central Max"
                }
            })

        elif choice == 7:
            # Optical fibre application
            add_q(easy, {
                "question": "In an optical fibre, how do the refractive indices of the core and the cladding compare to ensure light transmission?",
                "correct_answer": "The refractive index of the core must be greater than the refractive index of the cladding (n_core > n_cladding)",
                "wrong_answers": [
                    "The refractive index of the core must be less than the cladding (n_core < n_cladding)",
                    "The core and cladding must have identical refractive indices (n_core = n_cladding)",
                    "The cladding must be completely opaque to absorb all reflected rays",
                    "The core must have a refractive index of exactly 1.00 (vacuum)",
                    "The cladding refractive index must be at least double the core refractive index",
                    "The core material must have a critical angle of 90° with respect to cladding"
                ],
                "explanation": "Optical fibres operate on total internal reflection (TIR). For TIR to trap light inside the core, light must attempt to exit into a rarer medium, meaning n_core > n_cladding.",
                "difficulty": "easy",
                "taxonomy": "Knowledge",
                "diagram": {
                    "type": "snell_refraction",
                    "medium1": "Core (n₁ = 1.62)",
                    "medium2": "Cladding (n₂ = 1.48)",
                    "theta1": "θ₁ > θc",
                    "mode": "tir"
                }
            })

        elif choice == 8:
            # Convex lens: Object beyond 2F
            add_q(easy, {
                "question": "An object is placed on the principal axis of a thin convex (converging) lens beyond 2F₁. Which set of characteristics describes the image formed?",
                "correct_answer": "Real, inverted and diminished",
                "wrong_answers": [
                    "Virtual, upright and magnified",
                    "Real, inverted and magnified",
                    "Real, upright and same size",
                    "Virtual, inverted and diminished",
                    "Virtual, upright and diminished",
                    "No image is formed (rays are parallel)"
                ],
                "explanation": "For a convex lens, an object placed beyond 2F produces a real, inverted, and diminished image located between F₂ and 2F₂ on the opposite side of the lens.",
                "difficulty": "easy",
                "taxonomy": "Comprehension",
                "diagram": {
                    "type": "lens_ray_diagram",
                    "lens_type": "convex",
                    "object_pos": "beyond_2F",
                    "show_image": False
                }
            })

        elif choice == 9:
            # Concave lens nature of image
            add_q(easy, {
                "question": "What type of image is always formed by a thin concave (diverging) lens for any real object placed in front of it?",
                "correct_answer": "Virtual, upright and diminished",
                "wrong_answers": [
                    "Real, inverted and magnified",
                    "Real, inverted and diminished",
                    "Virtual, inverted and magnified",
                    "Virtual, upright and magnified",
                    "Real, upright and same size",
                    "No image is ever formed by a concave lens"
                ],
                "explanation": "A concave (diverging) lens always causes incident rays to diverge. Tracing the refracted rays backward always yields a virtual, upright, and diminished image on the same side of the lens as the object.",
                "difficulty": "easy",
                "taxonomy": "Knowledge",
                "diagram": {
                    "type": "lens_ray_diagram",
                    "lens_type": "concave",
                    "object_pos": "beyond_2F",
                    "show_image": False
                }
            })

        elif choice == 10:
            # Magnifying glass case (Object inside F)
            add_q(easy, {
                "question": "Where must an object be placed relative to a converging (convex) lens for it to function as a simple magnifying glass?",
                "correct_answer": "Between the focal point F₁ and the optical centre O (inside the focal length)",
                "wrong_answers": [
                    "At exactly 2F₁ on the principal axis",
                    "Beyond 2F₁ at a great distance",
                    "At the focal point F₁ exactly",
                    "Between F₁ and 2F₁",
                    "At the optical centre O",
                    "On the opposite side of the lens behind 2F₂"
                ],
                "explanation": "When an object is placed inside the focal length (between F₁ and the optical centre O), the refracted rays diverge and their backward extensions intersect, forming a virtual, upright, and magnified image.",
                "difficulty": "easy",
                "taxonomy": "Comprehension",
                "diagram": {
                    "type": "lens_ray_diagram",
                    "lens_type": "convex",
                    "object_pos": "inside_F",
                    "show_image": False
                }
            })

    return easy[:count]

def generate_medium(count=500):
    medium = []
    C_SPEED = 3.00e8

    while len(medium) < count:
        choice = random.randint(1, 10)

        if choice == 1:
            # Snell's Law: Calculate angle of refraction theta2
            # Light from air (n1=1.00) into medium (Water, Glass, Perspex, etc.)
            med = random.choice(MEDIA[1:5])
            theta1_deg = random.choice([30.0, 35.0, 40.0, 45.0, 50.0, 55.0, 60.0])
            theta1_rad = math.radians(theta1_deg)
            sin_t2 = (1.00 * math.sin(theta1_rad)) / med["n"]
            theta2_deg = round(math.degrees(math.asin(sin_t2)), 1)

            c_ans = f"{theta2_deg}°"
            w_ans = [
                f"{round(theta2_deg + 8.5, 1)}°",
                f"{round(theta2_deg - 7.2, 1)}°",
                f"{round(theta1_deg, 1)}°",
                f"{round(90.0 - theta2_deg, 1)}°",
                f"{round(theta2_deg * 1.4, 1)}°",
                f"{round(theta2_deg * 0.7, 1)}°"
            ]

            add_q(medium, {
                "question": f"A ray of light traveling in air (n₁ = 1.00) strikes the flat surface of a block of {med['name']} (n₂ = {med['n']}) at an angle of incidence of {theta1_deg}°. Calculate the angle of refraction θ₂ in the {med['name']}.",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Using Snell's law: n₁·sin(θ₁) = n₂·sin(θ₂)\n1.00·sin({theta1_deg}°) = {med['n']}·sin(θ₂)\nsin(θ₂) = {round(math.sin(theta1_rad), 4)} / {med['n']} = {round(sin_t2, 4)}\nθ₂ = sin⁻¹({round(sin_t2, 4)}) = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "snell_refraction",
                    "medium1": "Air (n₁ = 1.00)",
                    "medium2": f"{med['name']} (n₂ = {med['n']})",
                    "theta1": f"{theta1_deg}°",
                    "theta2": "?"
                }
            })

        elif choice == 2:
            # Snell's Law: Calculate unknown refractive index n2
            med = random.choice(MEDIA[1:6])
            theta1_deg = random.choice([40.0, 45.0, 50.0, 60.0])
            theta1_rad = math.radians(theta1_deg)
            sin_t2 = (1.00 * math.sin(theta1_rad)) / med["n"]
            theta2_deg = round(math.degrees(math.asin(sin_t2)), 1)
            # Recompute n from theta2_deg
            calc_n = round(math.sin(theta1_rad) / math.sin(math.radians(theta2_deg)), 2)

            c_ans = f"{calc_n:.2f}"
            w_ans = [
                f"{calc_n + 0.35:.2f}",
                f"{calc_n - 0.28:.2f}",
                f"{1.00 / calc_n:.2f}",
                f"{calc_n * 1.25:.2f}",
                f"{calc_n * 0.75:.2f}",
                f"{calc_n + 0.60:.2f}"
            ]

            add_q(medium, {
                "question": f"A ray of light in air strikes an unknown transparent medium at an angle of incidence of {theta1_deg}°. The measured angle of refraction is {theta2_deg}°. What is the refractive index of this medium?",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Apply Snell's law: n₁·sin(θ₁) = n₂·sin(θ₂)\nn₂ = n₁·sin(θ₁) / sin(θ₂)\nn₂ = (1.00 · sin({theta1_deg}°)) / sin({theta2_deg}°) = {round(math.sin(theta1_rad), 4)} / {round(math.sin(math.radians(theta2_deg)), 4)} = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "snell_refraction",
                    "medium1": "Air (n₁ = 1.00)",
                    "medium2": "Unknown Medium (n₂ = ?)",
                    "theta1": f"{theta1_deg}°",
                    "theta2": f"{theta2_deg}°"
                }
            })

        elif choice == 3:
            # Critical angle calculation: sin(theta_c) = n2 / n1 (into air n2 = 1.00)
            med = random.choice(MEDIA[1:])
            sin_tc = 1.00 / med["n"]
            tc_deg = round(math.degrees(math.asin(sin_tc)), 1)

            c_ans = f"{tc_deg}°"
            w_ans = [
                f"{round(tc_deg + 11.2, 1)}°",
                f"{round(tc_deg - 8.4, 1)}°",
                f"{round(90.0 - tc_deg, 1)}°",
                f"{round(tc_deg * 1.3, 1)}°",
                f"{round(tc_deg * 0.7, 1)}°",
                f"{round(tc_deg + 18.0, 1)}°"
            ]

            add_q(medium, {
                "question": f"Calculate the critical angle θc for light traveling from {med['name']} (n₁ = {med['n']}) into air (n₂ = 1.00).",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"The critical angle θc is found when θ₂ = 90°:\nn₁·sin(θc) = n₂·sin(90°)\nsin(θc) = n₂ / n₁ = 1.00 / {med['n']} = {round(sin_tc, 4)}\nθc = sin⁻¹({round(sin_tc, 4)}) = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "snell_refraction",
                    "medium1": f"{med['name']} (n₁ = {med['n']})",
                    "medium2": "Air (n₂ = 1.00)",
                    "theta1": "θc = ?",
                    "mode": "critical"
                }
            })

        elif choice == 4:
            # Speed of light in a medium: v = c / n
            med = random.choice(MEDIA[1:])
            v = C_SPEED / med["n"]
            v_val = round(v / 1e8, 2)

            c_ans = f"{v_val:.2f} × 10⁸ m·s⁻¹"
            w_ans = [
                f"{v_val * 1.4:.2f} × 10⁸ m·s⁻¹",
                f"{v_val * 0.7:.2f} × 10⁸ m·s⁻¹",
                "3.00 × 10⁸ m·s⁻¹",
                f"{v_val + 0.85:.2f} × 10⁸ m·s⁻¹",
                f"{v_val - 0.45:.2f} × 10⁸ m·s⁻¹",
                f"{med['n'] * 1.0:.2f} × 10⁸ m·s⁻¹"
            ]

            add_q(medium, {
                "question": f"The refractive index of {med['name']} is {med['n']}. If the speed of light in vacuum is c = 3.00 × 10⁸ m·s⁻¹, calculate the speed of light in {med['name']}.",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Refractive index is defined as n = c / v.\nTherefore, v = c / n = (3.00 × 10⁸ m·s⁻¹) / {med['n']} = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "snell_refraction",
                    "medium1": "Vacuum (c = 3.00 × 10⁸ m·s⁻¹)",
                    "medium2": f"{med['name']} (n = {med['n']})",
                    "theta1": "30°",
                    "theta2": "θ₂"
                }
            })

        elif choice == 5:
            # Single-slit diffraction: Angle of first minimum sin(theta) = lambda / a
            wavelength_nm = random.choice([450, 500, 532, 600, 632, 650, 680])
            lam = wavelength_nm * 1e-9
            slit_width_um = random.choice([2.0, 2.5, 3.0, 4.0, 5.0])
            a_val = slit_width_um * 1e-6

            sin_theta = lam / a_val
            theta_rad = math.asin(sin_theta)
            theta_deg = round(math.degrees(theta_rad), 2)

            c_ans = f"{theta_deg}°"
            w_ans = [
                f"{round(theta_deg * 2.0, 2)}°",
                f"{round(theta_deg * 0.5, 2)}°",
                f"{round(theta_deg + 5.5, 2)}°",
                f"{round(theta_deg - 3.2, 2)}°",
                f"{round(theta_deg * 1.5, 2)}°",
                f"{round(theta_deg * 0.75, 2)}°"
            ]

            add_q(medium, {
                "question": f"Monochromatic light of wavelength λ = {wavelength_nm} nm passes through a single slit of width a = {slit_width_um} μm. Calculate the diffraction angle θ to the first dark fringe (first minimum).",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"The condition for the first dark fringe in single-slit diffraction is:\nsin(θ) = λ / a\nConvert units: λ = {wavelength_nm} × 10⁻⁹ m, a = {slit_width_um} × 10⁻⁶ m\nsin(θ) = ({wavelength_nm} × 10⁻⁹) / ({slit_width_um} × 10⁻⁶) = {round(sin_theta, 5)}\nθ = sin⁻¹({round(sin_theta, 5)}) = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "single_slit_diffraction",
                    "slit_width": f"a = {slit_width_um} μm",
                    "wavelength": f"λ = {wavelength_nm} nm",
                    "min_label": "θ₁ = ?"
                }
            })

        elif choice == 6:
            # Thin Lens equation: 1/f = 1/do + 1/di
            # f > 0 (convex), do > f
            f_cm = random.choice([10.0, 12.0, 15.0, 20.0])
            do_cm = random.choice([25.0, 30.0, 35.0, 40.0])
            # 1/di = 1/f - 1/do = (do - f) / (f * do)
            di_cm = round((f_cm * do_cm) / (do_cm - f_cm), 1)

            c_ans = f"{di_cm} cm"
            w_ans = [
                f"{round(di_cm + 8.4, 1)} cm",
                f"{round(di_cm - 6.2, 1)} cm",
                f"{round(f_cm + do_cm, 1)} cm",
                f"{round(do_cm - f_cm, 1)} cm",
                f"{round(di_cm * 1.5, 1)} cm",
                f"{round(di_cm * 0.6, 1)} cm"
            ]

            add_q(medium, {
                "question": f"An object is positioned {do_cm} cm in front of a thin converging lens of focal length f = {f_cm} cm. Calculate the distance of the image from the lens (di).",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Using the thin lens formula:\n1/f = 1/dₒ + 1/dᵢ\n1/dᵢ = 1/f - 1/dₒ = 1/{f_cm} - 1/{do_cm} = ({do_cm} - {f_cm}) / ({f_cm} · {do_cm}) = {do_cm - f_cm} / {f_cm * do_cm}\ndᵢ = ({f_cm * do_cm}) / {do_cm - f_cm} = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "lens_ray_diagram",
                    "lens_type": "convex",
                    "object_pos": "beyond_2F" if do_cm > 2 * f_cm else "between_F_and_2F",
                    "show_image": False
                }
            })

        elif choice == 7:
            # Magnification calculation: m = -di / do or hi = |m| * ho
            do_cm = random.choice([20.0, 25.0, 30.0, 40.0])
            di_cm = random.choice([30.0, 45.0, 50.0, 60.0])
            ho_cm = random.choice([2.0, 3.0, 4.0, 5.0])
            m = round(di_cm / do_cm, 2)
            hi_cm = round(m * ho_cm, 2)

            c_ans = f"{hi_cm} cm"
            w_ans = [
                f"{round(hi_cm + 3.5, 2)} cm",
                f"{round(hi_cm - 2.1, 2)} cm",
                f"{round(ho_cm / m, 2)} cm",
                f"{round(hi_cm * 1.5, 2)} cm",
                f"{round(hi_cm * 0.65, 2)} cm",
                f"{round(ho_cm * 2.0, 2)} cm"
            ]

            add_q(medium, {
                "question": f"An upright object of height ho = {ho_cm} cm is placed {do_cm} cm from a converging lens. It forms a sharp real inverted image at a distance of {di_cm} cm on the other side of the lens. Calculate the height of the image (hi).",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"The linear magnification is: |m| = dᵢ / dₒ = {di_cm} / {do_cm} = {m}\nImage height: hᵢ = |m| · hₒ = {m} · {ho_cm} cm = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "lens_ray_diagram",
                    "lens_type": "convex",
                    "object_pos": "between_F_and_2F",
                    "show_image": False
                }
            })

        elif choice == 8:
            # Echo & Sonar: d = v * t / 2
            v_sound = random.choice([340, 343, 1500, 1530])
            medium_name = "air" if v_sound < 500 else "seawater"
            t_echo = random.choice([0.4, 0.6, 0.8, 1.2, 1.5, 2.0])
            distance = round((v_sound * t_echo) / 2.0, 1)

            c_ans = f"{distance} m"
            w_ans = [
                f"{round(distance * 2.0, 1)} m",
                f"{round(distance / 2.0, 1)} m",
                f"{round(distance + 85.0, 1)} m",
                f"{round(distance - 45.0, 1)} m",
                f"{round(distance * 1.4, 1)} m",
                f"{round(distance * 0.7, 1)} m"
            ]

            add_q(medium, {
                "question": f"A sound pulse is emitted by a ship's sonar system in {medium_name} (speed of sound = {v_sound} m·s⁻¹). The reflected echo from the seabed is detected {t_echo} s later. What is the depth of the seabed?",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"The sound wave travels to the seabed and back (total distance = 2d).\n2d = v · t\nd = (v · t) / 2 = ({v_sound} · {t_echo}) / 2 = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "single_slit_diffraction",
                    "slit_width": f"Depth = {distance} m",
                    "wavelength": f"v = {v_sound} m/s",
                    "min_label": f"t = {t_echo} s"
                }
            })

        elif choice == 9:
            # Convex lens: Object between F and 2F
            add_q(medium, {
                "question": "An illuminated object is placed between the focal point F₁ and 2F₁ of a thin convex projector lens. Which set of characteristics accurately describes the resulting image?",
                "correct_answer": "Real, inverted, magnified, located beyond 2F₂",
                "wrong_answers": [
                    "Virtual, upright, magnified, located inside F₁",
                    "Real, inverted, diminished, located between F₂ and 2F₂",
                    "Real, inverted, same size, located at 2F₂",
                    "Virtual, inverted, diminished, located beyond 2F₂",
                    "Virtual, upright, diminished, located between F₁ and O",
                    "No image is formed because rays diverge to infinity"
                ],
                "explanation": "When an object is placed between F₁ and 2F₁ of a convex lens, the refracted rays converge beyond 2F₂ to produce a real, inverted, and magnified image (the optical arrangement used in film and slide projectors).",
                "difficulty": "medium",
                "taxonomy": "Comprehension",
                "diagram": {
                    "type": "lens_ray_diagram",
                    "lens_type": "convex",
                    "object_pos": "between_F_and_2F",
                    "show_image": False
                }
            })

        elif choice == 10:
            # Critical angle boundary between two dense media: sin(theta_c) = n2 / n1 (n1 > n2)
            pair = random.choice([
                (MEDIA[5], MEDIA[1]), # Flint glass (1.66) -> Water (1.33)
                (MEDIA[4], MEDIA[1]), # Crown glass (1.52) -> Water (1.33)
                (MEDIA[6], MEDIA[1]), # Diamond (2.42) -> Water (1.33)
                (MEDIA[6], MEDIA[4]), # Diamond (2.42) -> Crown glass (1.52)
                (MEDIA[3], MEDIA[1])  # Perspex (1.49) -> Water (1.33)
            ])
            n1 = pair[0]["n"]
            n2 = pair[1]["n"]
            sin_tc = n2 / n1
            tc_deg = round(math.degrees(math.asin(sin_tc)), 1)

            c_ans = f"{tc_deg}°"
            w_ans = [
                f"{round(tc_deg + 10.5, 1)}°",
                f"{round(tc_deg - 8.2, 1)}°",
                f"{round(90.0 - tc_deg, 1)}°",
                f"{round(tc_deg * 1.25, 1)}°",
                f"{round(tc_deg * 0.75, 1)}°",
                f"{round(tc_deg + 16.0, 1)}°"
            ]

            add_q(medium, {
                "question": f"Calculate the critical angle θc for a light ray attempting to cross from {pair[0]['name']} (n₁ = {n1}) into {pair[1]['name']} (n₂ = {n2}).",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Using the critical angle condition with n₁ > n₂:\nsin(θc) = n₂ / n₁ = {n2} / {n1} = {round(sin_tc, 4)}\nθc = sin⁻¹({round(sin_tc, 4)}) = {c_ans}.",
                "difficulty": "medium",
                "taxonomy": "Application",
                "diagram": {
                    "type": "snell_refraction",
                    "medium1": f"{pair[0]['name']} (n₁ = {n1})",
                    "medium2": f"{pair[1]['name']} (n₂ = {n2})",
                    "theta1": "θc = ?",
                    "mode": "critical"
                }
            })

    return medium[:count]

def generate_hard(count=200):
    hard = []

    while len(hard) < count:
        choice = random.randint(1, 6)

        if choice == 1:
            # Multi-step: Refraction through a rectangular glass block and lateral displacement
            # Light enters glass from air at theta1, refracts to theta2, emerges back into air
            t_mm = random.choice([20.0, 25.0, 30.0, 35.0, 40.0])
            t_m = t_mm * 1e-3
            theta1_deg = random.choice([35.0, 45.0, 50.0, 60.0])
            theta1_rad = math.radians(theta1_deg)
            n_glass = 1.52
            sin_t2 = (1.00 * math.sin(theta1_rad)) / n_glass
            theta2_rad = math.asin(sin_t2)
            theta2_deg = math.degrees(theta2_rad)

            # Lateral displacement d = t * sin(theta1 - theta2) / cos(theta2)
            d_m = (t_m * math.sin(theta1_rad - theta2_rad)) / math.cos(theta2_rad)
            d_mm = round(d_m * 1e3, 2)

            c_ans = f"{d_mm} mm"
            w_ans = [
                f"{round(d_mm * 1.6, 2)} mm",
                f"{round(d_mm * 0.6, 2)} mm",
                f"{round(d_mm + 5.2, 2)} mm",
                f"{round(d_mm - 3.8, 2)} mm",
                f"{round(t_mm * math.sin(theta1_rad), 2)} mm",
                f"{round(d_mm * 2.2, 2)} mm"
            ]

            add_q(hard, {
                "question": f"A laser beam strikes a parallel-faced glass block of thickness t = {t_mm} mm (n = {n_glass}) at an angle of incidence of {theta1_deg}°. Calculate the lateral displacement (perpendicular shift) 'd' of the emerging beam relative to the original incident path.",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Find angle of refraction in glass:\nsin(θ₂) = sin({theta1_deg}°) / {n_glass} = {round(sin_t2, 4)} ⇒ θ₂ = {round(theta2_deg, 2)}°\nStep 2: Calculate lateral displacement using:\nd = t · sin(θ₁ - θ₂) / cos(θ₂)\nd = {t_mm} · sin({round(theta1_deg - theta2_deg, 2)}°) / cos({round(theta2_deg, 2)}°) = {c_ans}.",
                "difficulty": "hard",
                "taxonomy": "Analysis",
                "diagram": {
                    "type": "snell_refraction",
                    "medium1": "Air (n₁ = 1.00)",
                    "medium2": f"Glass Block (t = {t_mm} mm)",
                    "theta1": f"{theta1_deg}°",
                    "theta2": f"{round(theta2_deg, 1)}°"
                }
            })

        elif choice == 2:
            # Multi-step: Single-slit central maximum linear width on a distant screen
            # y = L * tan(theta1) ~ L * sin(theta1) = L * (lambda / a). Linear width W = 2y = 2*L*lambda / a
            wavelength_nm = random.choice([532, 633, 650, 680])
            lam = wavelength_nm * 1e-9
            slit_um = random.choice([25.0, 30.0, 40.0, 50.0])
            a_val = slit_um * 1e-6
            L_m = random.choice([1.2, 1.5, 1.8, 2.0, 2.5])

            W_m = (2.0 * L_m * lam) / a_val
            W_cm = round(W_m * 1e2, 2)

            c_ans = f"{W_cm} cm"
            w_ans = [
                f"{round(W_cm / 2.0, 2)} cm", # half width (y only)
                f"{round(W_cm * 2.0, 2)} cm",
                f"{round(W_cm + 3.2, 2)} cm",
                f"{round(W_cm - 2.1, 2)} cm",
                f"{round(W_cm * 1.5, 2)} cm",
                f"{round(W_cm * 0.4, 2)} cm"
            ]

            add_q(hard, {
                "question": f"A laser with wavelength λ = {wavelength_nm} nm is directed through a narrow single slit of width a = {slit_um} μm onto a screen placed L = {L_m} m away. Calculate the total linear width (from first minimum on one side to first minimum on the other side) of the central bright diffraction maximum.",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: First minimum occurs at sin(θ) = λ / a\nFor small angles: sin(θ) ≈ tan(θ) = y / L ⇒ y = L · λ / a (distance from center to first minimum)\nStep 2: Total width of central maximum: W = 2y = 2 · L · λ / a\nW = 2 · {L_m} · ({wavelength_nm} × 10⁻⁹) / ({slit_um} × 10⁻⁶) = {round(W_m, 4)} m = {c_ans}.",
                "difficulty": "hard",
                "taxonomy": "Analysis",
                "diagram": {
                    "type": "single_slit_diffraction",
                    "slit_width": f"a = {slit_um} μm",
                    "wavelength": f"λ = {wavelength_nm} nm",
                    "min_label": f"L = {L_m} m"
                }
            })

        elif choice == 3:
            # Multi-step: Virtual image in a diverging (concave) lens
            # f < 0, do > 0. 1/di = 1/f - 1/do. di is negative (virtual)
            f_cm = random.choice([-15.0, -20.0, -25.0, -30.0])
            do_cm = random.choice([20.0, 25.0, 30.0, 40.0])
            # 1/di = 1/f - 1/do = (do - f)/(f*do)
            di_cm = round((f_cm * do_cm) / (do_cm - f_cm), 1) # negative
            mag = round(abs(di_cm) / do_cm, 2)

            c_ans = f"di = {di_cm} cm (virtual, upright, m = {mag})"
            w_ans = [
                f"di = {abs(di_cm)} cm (real, inverted, m = {mag})",
                f"di = {round(di_cm * 1.5, 1)} cm (virtual, upright, m = {round(mag * 1.5, 2)})",
                f"di = {round(di_cm * 0.7, 1)} cm (virtual, upright, m = {round(mag * 0.7, 2)})",
                f"di = {round(f_cm, 1)} cm (at focal point exactly)",
                f"di = -{do_cm} cm (same distance as object)",
                f"No image formed (rays diverge to infinity)"
            ]

            add_q(hard, {
                "question": f"An object is positioned {do_cm} cm in front of a concave (diverging) lens of focal length f = {f_cm} cm. Determine the image distance di and describe the image characteristics.",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Using the thin lens formula with focal length negative for a diverging lens (f = {f_cm} cm):\n1/dᵢ = 1/f - 1/dₒ = 1/({f_cm}) - 1/{do_cm}\ndᵢ = ({f_cm} · {do_cm}) / ({do_cm} - ({f_cm})) = {di_cm} cm.\nThe negative sign confirms a virtual, upright image on the same side as the object, with magnification m = |dᵢ| / dₒ = {mag}.",
                "difficulty": "hard",
                "taxonomy": "Analysis",
                "diagram": {
                    "type": "lens_ray_diagram",
                    "lens_type": "concave",
                    "object_pos": "beyond_2F",
                    "show_image": False
                }
            })

        elif choice == 4:
            # Multi-step: Total Internal Reflection inside an isosceles 45-45-90 glass prism (Periscope prism)
            n_prism = random.choice([1.49, 1.52, 1.55, 1.60])
            sin_tc = 1.00 / n_prism
            tc_deg = round(math.degrees(math.asin(sin_tc)), 1)

            c_ans = f"TIR occurs because angle of incidence (45.0°) > critical angle ({tc_deg}°)"
            w_ans = [
                f"Refraction occurs because angle of incidence (45.0°) < critical angle ({tc_deg}°)",
                f"Light is completely absorbed because 45.0° equals Brewster's angle",
                f"TIR does not occur because light travels from rarer to denser medium",
                f"Light splits into spectrum because 45.0° exceeds the dispersion angle",
                f"Partial reflection occurs with 50% transmission into air",
                f"TIR only occurs if the angle of incidence is exactly 90.0°"
            ]

            add_q(hard, {
                "question": f"A ray of light enters normally (at 90° to the face) into a 45°-45°-90° glass prism (n = {n_prism}) and strikes the interior hypotenuse face at an angle of 45.0° to the normal. Will total internal reflection occur?",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Calculate the critical angle at the glass-air interface:\nsin(θc) = 1.00 / {n_prism} = {round(sin_tc, 4)} ⇒ θc = {tc_deg}°.\nStep 2: Compare incidence angle with critical angle:\nThe angle of incidence at the hypotenuse is θ₁ = 45.0°.\nSince 45.0° > {tc_deg}° and light travels from denser (glass) to rarer (air) medium, total internal reflection occurs, turning the ray through 90°.",
                "difficulty": "hard",
                "taxonomy": "Analysis",
                "diagram": {
                    "type": "snell_refraction",
                    "medium1": f"Glass Prism (n = {n_prism})",
                    "medium2": "Air (n = 1.00)",
                    "theta1": "45.0°",
                    "mode": "tir"
                }
            })

        elif choice == 5:
            # Multi-step: Two-lens optical system (Objective + Eyepiece magnification)
            f_obj_cm = random.choice([1.0, 1.5, 2.0])
            f_eye_cm = random.choice([5.0, 6.0, 8.0])
            L_tube_cm = random.choice([16.0, 18.0, 20.0])
            # Compound microscope magnification M approx = -(L / f_obj) * (25 / f_eye)
            M_val = round((L_tube_cm / f_obj_cm) * (25.0 / f_eye_cm), 1)

            c_ans = f"Total magnification = -{M_val}×"
            w_ans = [
                f"Total magnification = -{round(M_val * 1.5, 1)}×",
                f"Total magnification = -{round(M_val * 0.6, 1)}×",
                f"Total magnification = -{round(M_val + 35.0, 1)}×",
                f"Total magnification = -{round(M_val - 28.0, 1)}×",
                f"Total magnification = -{round(f_eye_cm / f_obj_cm, 1)}×",
                f"Total magnification = +{round(M_val, 1)}× (upright)"
            ]

            add_q(hard, {
                "question": f"A compound microscope consists of an objective lens of focal length f_obj = {f_obj_cm} cm and an eyepiece of focal length f_eye = {f_eye_cm} cm separated by tube length L = {L_tube_cm} cm. Taking the near point of the human eye as D = 25 cm, calculate the overall angular magnification of the microscope.",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"The total magnification of a compound microscope is given by:\nM = M_objective · M_eyepiece ≈ -(L / f_obj) · (D / f_eye)\nM = -({L_tube_cm} / {f_obj_cm}) · (25 / {f_eye_cm}) = -({round(L_tube_cm / f_obj_cm, 2)}) · ({round(25.0 / f_eye_cm, 2)}) = {c_ans}.",
                "difficulty": "hard",
                "taxonomy": "Analysis",
                "diagram": {
                    "type": "lens_ray_diagram",
                    "lens_type": "convex",
                    "object_pos": "between_F_and_2F",
                    "show_image": False
                }
            })

        elif choice == 6:
            # Multi-step: Refractive index and wavelength shift across media
            # f is constant, v = c/n, lambda_medium = lambda_vacuum / n
            lam_vac_nm = random.choice([500, 550, 600, 650])
            med = random.choice(MEDIA[1:5])
            lam_med_nm = round(lam_vac_nm / med["n"], 1)
            freq_hz = round(C_SPEED / (lam_vac_nm * 1e-9) / 1e14, 2)

            c_ans = f"λ_medium = {lam_med_nm} nm, f = {freq_hz} × 10¹⁴ Hz (unchanged)"
            w_ans = [
                f"λ_medium = {lam_vac_nm} nm, f = {round(freq_hz / med['n'], 2)} × 10¹⁴ Hz",
                f"λ_medium = {round(lam_vac_nm * med['n'], 1)} nm, f = {freq_hz} × 10¹⁴ Hz",
                f"λ_medium = {lam_med_nm} nm, f = {round(freq_hz * med['n'], 2)} × 10¹⁴ Hz",
                f"λ_medium = {round(lam_med_nm * 1.3, 1)} nm, f = {freq_hz} × 10¹⁴ Hz",
                f"λ_medium = {round(lam_med_nm * 0.7, 1)} nm, f = {freq_hz} × 10¹⁴ Hz",
                f"λ_medium = {lam_vac_nm} nm, f = {freq_hz} × 10¹⁴ Hz (neither changes)"
            ]

            add_q(hard, {
                "question": f"A laser emits light of wavelength λ = {lam_vac_nm} nm in vacuum. The beam passes into a tank of {med['name']} (n = {med['n']}). What are the wavelength and frequency of the light inside the {med['name']}?",
                "correct_answer": c_ans,
                "wrong_answers": w_ans,
                "explanation": f"Step 1: Calculate wave frequency in vacuum: f = c / λ = (3.00 × 10⁸ m·s⁻¹) / ({lam_vac_nm} × 10⁻⁹ m) = {freq_hz} × 10¹⁴ Hz.\nStep 2: Frequency is invariant across optical media, so f remains {freq_hz} × 10¹⁴ Hz.\nStep 3: In the medium: λ_medium = λ_vacuum / n = {lam_vac_nm} nm / {med['n']} = {lam_med_nm} nm.",
                "difficulty": "hard",
                "taxonomy": "Analysis",
                "diagram": {
                    "type": "snell_refraction",
                    "medium1": "Vacuum (n₁ = 1.00)",
                    "medium2": f"{med['name']} (n₂ = {med['n']})",
                    "theta1": "45°",
                    "theta2": "θ₂"
                }
            })

    return hard[:count]

def main():
    print("Generating Grade 11 Physical Sciences: Waves, Sound & Light (Physics P1)...")
    easy = generate_easy(300)
    print(f"Waves Easy created: {len(easy)}")
    medium = generate_medium(500)
    print(f"Waves Medium created: {len(medium)}")
    hard = generate_hard(200)
    print(f"Waves Hard created: {len(hard)}")

    all_questions = easy + medium + hard
    random.shuffle(all_questions)

    # Assign IDs
    for idx, q in enumerate(all_questions, 1):
        q["id"] = f"g11_p1_waves_{idx:04d}"

    out_path = "/data/data/com.termux/files/home/quiz-/dataset/grade11/physical_sciences/paper1_physci11_waves_sound_light.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(all_questions, f, indent=2, ensure_ascii=False)

    print(f"SUCCESS: {out_path} generated with {len(all_questions)} questions.")

if __name__ == "__main__":
    main()
