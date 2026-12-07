#!/usr/bin/env python3
"""
DBE CAPS Grade 11 Physical Sciences: Waves, Sound & Light (Paper 1)
Parametric generator — 1 000 questions: easy=300, medium=500, hard=200
"""

import json
import math
import random
import time

random.seed(11204)
t_start = time.time()

# ── constants ────────────────────────────────────────────────────────────────
C = 3.00e8          # speed of light in vacuum
V_SOUND_AIR = 343   # m/s
V_SOUND_WATER = 1480

MEDIA = {
    "Air":          1.00,
    "Water":        1.33,
    "Ethanol":      1.36,
    "Perspex":      1.49,
    "Crown Glass":  1.52,
    "Flint Glass":  1.66,
    "Diamond":      2.42,
}
MEDIA_LIST = list(MEDIA.items())   # [(name, n), ...]

ANGLES = [20, 25, 30, 35, 40, 45, 50, 55, 60, 65]
FREQS  = [4.0e14, 5.0e14, 5.5e14, 6.0e14, 6.5e14, 7.0e14]

# ── bookkeeping ───────────────────────────────────────────────────────────────
topic   = "Waves, Sound and Light"
paper   = "paper1"
prefix  = "PS11_P1_WSL"

targets     = {"easy": 300, "medium": 500, "hard": 200}
diff_counts = {"easy": 0, "medium": 0, "hard": 0}
seen_texts  = set()
questions   = []

# ── gatekeeper ────────────────────────────────────────────────────────────────
def infer_diagram(subtopic, q_text):
    st = subtopic.lower()
    qt = q_text.lower()
    if "total internal reflection" in st or "tir" in qt:
        return {"type": "snell_refraction", "mode": "incident_only", "medium1": "Dense Medium (n₁)", "medium2": "Less Dense (n₂)"}
    if "critical angle" in st:
        return {"type": "snell_refraction", "mode": "critical", "medium1": "Dense Medium (n₁)", "medium2": "Less Dense (n₂)"}
    if "snell" in st or "refract" in st:
        return {"type": "snell_refraction", "mode": "refraction"}
    if "diffract" in st or "grating" in st or "slit" in qt:
        return {"type": "single_slit_diffraction"}
    if "lens" in st:
        lens_type = "concave" if ("concave" in qt or "diverging" in qt) else "convex"
        pos = "beyond_2F"
        if "inside" in qt or "within f" in qt or "between f and" in qt:
            pos = "inside_F" if "inside" in qt or "within" in qt else "between_F_and_2F"
        elif "at 2f" in qt:
            pos = "at_2F"
        return {"type": "lens_ray_diagram", "lens_type": lens_type, "object_pos": pos, "show_image": False}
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
    cog = cognitive or ("Knowledge" if diff == "easy" else
                        ("Application" if diff == "medium" else "Analysis"))
    q_obj = {
        "id": f"{prefix}_{len(questions)+1:04d}",
        "topic": topic, "subtopic": subtopic, "paper": paper, "difficulty": diff,
        "question": q_clean, "correct_answer": corr,
        "wrong_answers_pool": clean_wrongs[:8],
        "explanation": explanation.strip(),
        "tags": {
            "grade": "11", "subject": "Physical Sciences", "paper": paper,
            "topic": topic, "subtopic": subtopic, "cognitive_level": cog,
            "difficulty": diff,
        }
    }
    diag = diagram if diagram is not None else infer_diagram(subtopic, q_clean)
    if diag is not None:
        q_obj["diagram"] = diag
    questions.append(q_obj)
    return True

# ═══════════════════════════════════════════════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════════════════════════════════════════════

def fmt(x, dp=2):
    """Round to dp decimal places and return string."""
    return f"{round(x, dp)}"

def fmt_sci(x, dp=2):
    return f"{x:.{dp}e}"

def perturb(val, pct=0.08, n=8):
    """Generate n distinct wrong numeric answers near val (±pct)."""
    wrongs = set()
    attempts = 0
    while len(wrongs) < n and attempts < 300:
        attempts += 1
        factor = random.uniform(1 - pct, 1 + pct)
        while abs(factor - 1) < 0.01:
            factor = random.uniform(1 - pct, 1 + pct)
        w = round(val * factor, 2)
        if str(w) != str(round(val, 2)):
            wrongs.add(str(w))
    return list(wrongs)

def perturb_angle(val, n=8):
    wrongs = set()
    attempts = 0
    offsets = [-15, -12, -10, -8, -6, -5, 5, 6, 8, 10, 12, 15,
               -4, 4, -3, 3, -7, 7, -9, 9, -11, 11]
    random.shuffle(offsets)
    for off in offsets:
        w = round(val + off, 1)
        if w > 0 and w < 90 and str(w) != str(round(val, 1)):
            wrongs.add(f"{w}°")
        if len(wrongs) >= n:
            break
    while len(wrongs) < n and attempts < 200:
        attempts += 1
        off = random.choice([-20, -18, -16, -14, 14, 16, 18, 20])
        w = round(val + off, 1)
        if w > 0 and w < 90:
            wrongs.add(f"{w}°")
    return list(wrongs)

# ═══════════════════════════════════════════════════════════════════════════════
#  EASY QUESTIONS  (target: 300)
# ═══════════════════════════════════════════════════════════════════════════════

# -- E1: Definitions & conceptual (loop over many variants) ------------------

def gen_easy_definitions():
    subtopic = "Wave Properties and Definitions"

    definition_bank = [
        ("What is the definition of wavelength?",
         "The distance between two consecutive points in phase on a wave (e.g., crest to crest).",
         ["The height of a wave above its rest position",
          "The number of waves passing a point per second",
          "The speed at which the wave travels through a medium",
          "The energy carried by one full wave cycle",
          "Half the distance between a crest and the next trough",
          "The time taken for one complete oscillation",
          "The maximum displacement from equilibrium",
          "The product of frequency and wave speed"],
         "Wavelength (λ) is the distance between two consecutive points that are in phase, such as crest to crest or trough to trough.",
         "Definitions"),

        ("What is the definition of frequency of a wave?",
         "The number of complete wave cycles passing a fixed point per second.",
         ["The distance a wave travels in one second",
          "The maximum displacement of the medium from its rest position",
          "The time taken for one complete wave cycle",
          "The energy transported by the wave per unit time",
          "The ratio of the wave speed to the wavelength",
          "Half the number of oscillations per second",
          "The number of troughs passing per second only",
          "The inverse of the wave's amplitude"],
         "Frequency (f) is defined as the number of complete oscillations (cycles) per second, measured in hertz (Hz).",
         "Definitions"),

        ("What is the definition of amplitude of a wave?",
         "The maximum displacement of the medium from its equilibrium (rest) position.",
         ["The distance between two consecutive crests",
          "The number of waves passing a point per second",
          "The speed at which the wave front moves",
          "The total energy of the wave",
          "The wavelength divided by the frequency",
          "Half the wavelength of the wave",
          "The time for one complete oscillation",
          "The frequency multiplied by the wavelength"],
         "Amplitude (A) is the maximum displacement of a particle in the medium from its equilibrium position. It is related to the energy of the wave.",
         "Definitions"),

        ("What is the definition of wave speed?",
         "The distance travelled by a wave front per unit time.",
         ["The number of complete cycles per second",
          "The maximum displacement from equilibrium",
          "The distance between consecutive crests",
          "The energy transported by the wave per unit time",
          "The ratio of amplitude to frequency",
          "Half the product of wavelength and frequency",
          "The time for the wave to travel one wavelength",
          "The reciprocal of the period of the wave"],
         "Wave speed (v) is the distance the wave front travels per unit time, given by v = fλ.",
         "Definitions"),

        ("What is the definition of refraction of light?",
         "The bending of light as it passes from one medium into another medium with a different optical density.",
         ["The bouncing of light off a surface",
          "The spreading of light around the edges of an obstacle",
          "The splitting of white light into its component colours",
          "The absorption of light by a medium",
          "The increase in speed of light when entering a denser medium",
          "The polarisation of light waves",
          "The scattering of light in all directions",
          "The total blocking of light at a boundary"],
         "Refraction is the change in direction (bending) of a wave as it passes obliquely from one medium to another due to a change in wave speed.",
         "Definitions"),

        ("What is the definition of the refractive index (n) of a medium?",
         "The ratio of the speed of light in a vacuum to the speed of light in that medium: n = c/v.",
         ["The ratio of the speed of light in the medium to the speed in vacuum",
          "The angle of refraction divided by the angle of incidence",
          "The ratio of wavelength in vacuum to wavelength in the medium",
          "The critical angle of the medium expressed in radians",
          "The number of times the medium bends the light ray",
          "The product of the speed of light and the medium's density",
          "The ratio of frequency in vacuum to frequency in the medium",
          "The inverse of the critical angle"],
         "The refractive index n = c/v, where c is the speed of light in a vacuum (3.00 × 10⁸ m·s⁻¹) and v is the speed of light in the medium. It is dimensionless.",
         "Definitions"),

        ("What is the period of a wave?",
         "The time taken for one complete wave cycle (oscillation).",
         ["The distance between two consecutive crests",
          "The number of oscillations per second",
          "The maximum displacement from equilibrium",
          "The speed of propagation of the wave",
          "The energy of one complete wave",
          "Half the wavelength",
          "The reciprocal of the wavelength",
          "The amplitude divided by the frequency"],
         "The period T is the time for one complete oscillation. It is related to frequency by T = 1/f.",
         "Definitions"),

        ("What is total internal reflection (TIR)?",
         "The complete reflection of a light ray back into the denser medium when the angle of incidence exceeds the critical angle.",
         ["The refraction of light at 90° to the normal",
          "The absorption of all light by an opaque medium",
          "The splitting of light into all colours of the spectrum",
          "The reflection of light from a less dense to denser medium",
          "The scattering of light inside a glass block",
          "The polarisation of light at the boundary",
          "The diffraction of light at the glass surface",
          "The equal transmission and reflection at the boundary"],
         "TIR occurs when: (1) light travels from a denser to a less dense medium, and (2) the angle of incidence is greater than the critical angle. All the light is reflected back inside the denser medium.",
         "Definitions"),

        ("What is the critical angle?",
         "The angle of incidence in the denser medium at which the refracted ray travels along the boundary (angle of refraction = 90°).",
         ["The angle at which light is totally absorbed by the medium",
          "The minimum angle for light to pass from a less dense to a denser medium",
          "The angle of refraction when the angle of incidence is 90°",
          "The angle at which light splits into its spectrum",
          "The angle of incidence for maximum brightness",
          "The angle at which diffraction is greatest",
          "The angle formed between incident and reflected rays",
          "The angle at which all light is transmitted"],
         "At the critical angle θ_c, the refracted ray is at 90° to the normal (travels along the boundary). For angles greater than θ_c, TIR occurs. sin θ_c = n₂/n₁.",
         "Definitions"),

        ("Snell's Law states that:",
         "n₁ sin θ₁ = n₂ sin θ₂, where n₁ and n₂ are refractive indices and θ₁ and θ₂ are angles of incidence and refraction.",
         ["n₁ cos θ₁ = n₂ cos θ₂",
          "sin θ₁ / sin θ₂ = v₁ / v₂ (this is incorrect as written here)",
          "n₁ θ₁ = n₂ θ₂",
          "n₁² sin θ₁ = n₂² sin θ₂",
          "n₁ sin θ₂ = n₂ sin θ₁",
          "sin θ₁ × sin θ₂ = n₁ × n₂",
          "n₁ / sin θ₁ = n₂ / sin θ₂",
          "θ₁ / θ₂ = n₂ / n₁"],
         "Snell's Law: n₁ sin θ₁ = n₂ sin θ₂. This relates the angles of incidence and refraction to the refractive indices of the two media.",
         "Definitions"),

        ("What happens to the frequency of light when it passes from air into glass?",
         "The frequency stays the same (remains constant).",
         ["The frequency increases because the medium is denser",
          "The frequency decreases because the wave slows down",
          "The frequency doubles in the denser medium",
          "The frequency halves in the denser medium",
          "The frequency changes in proportion to the refractive index",
          "The frequency increases by a factor equal to the refractive index",
          "The frequency decreases by a factor equal to the refractive index",
          "The frequency becomes zero at the boundary"],
         "When light refracts, its frequency does NOT change. Frequency is a property of the source. Only the speed and wavelength change as the wave enters a new medium.",
         "Refraction Concepts"),

        ("What happens to the speed of light when it passes from air into glass?",
         "The speed decreases because glass is optically denser than air.",
         ["The speed increases because the glass molecules push the light",
          "The speed stays the same as in air",
          "The speed doubles in glass",
          "The speed becomes zero at the boundary",
          "The speed increases in proportion to the refractive index",
          "The speed is the same as in vacuum",
          "The speed triples in glass",
          "The speed decreases to zero inside the glass"],
         "Light slows down when entering a denser medium. If n_glass = 1.52, then v_glass = c/n = 3.00×10⁸/1.52 ≈ 1.97×10⁸ m·s⁻¹.",
         "Refraction Concepts"),

        ("What happens to the wavelength of light when it enters a denser medium?",
         "The wavelength decreases because the speed decreases while frequency stays constant.",
         ["The wavelength increases because the medium is denser",
          "The wavelength stays the same as in the original medium",
          "The wavelength doubles in the denser medium",
          "The wavelength becomes equal to the refractive index",
          "The wavelength increases in proportion to the refractive index",
          "The wavelength quadruples in a denser medium",
          "The wavelength is inversely proportional to the speed squared",
          "The wavelength decreases to zero"],
         "Since v = fλ and f is constant, when v decreases (denser medium), λ must also decrease. λ_medium = λ_vacuum / n.",
         "Refraction Concepts"),

        ("What is the condition for total internal reflection to occur?",
         "Light must travel from a denser to a less dense medium AND the angle of incidence must be greater than the critical angle.",
         ["Light must travel from a less dense to a denser medium",
          "The angle of incidence must be less than the critical angle",
          "Light must strike the boundary at exactly 90°",
          "The two media must have the same refractive index",
          "The angle of incidence must equal the angle of refraction",
          "Light must travel along the boundary (at 90° to the normal)",
          "The refractive index of the second medium must be greater",
          "Light must have a frequency above 7.0 × 10¹⁴ Hz"],
         "TWO conditions must be met: (1) Light travels from denser to less dense medium (n₁ > n₂), and (2) angle of incidence > critical angle (θ_i > θ_c).",
         "Total Internal Reflection"),

        ("A convex (converging) lens is one that:",
         "Converges (brings together) parallel rays of light to a focal point.",
         ["Diverges (spreads out) parallel rays of light",
          "Has equal thickness at the centre and edges",
          "Only works with light travelling from water to air",
          "Always produces virtual images",
          "Cannot form real images",
          "Bends light away from the principal axis",
          "Has a negative focal length",
          "Reflects all incident light"],
         "A convex lens is thicker at the centre than at the edges. It converges parallel light rays to the principal focus (focal point) on the other side.",
         "Lenses"),

        ("A concave (diverging) lens is one that:",
         "Diverges (spreads apart) parallel rays of light so they appear to come from a focal point.",
         ["Converges parallel rays of light to a real focal point",
          "Is thicker at the edges than at the centre — this is correct but not the definition",
          "Always produces real images",
          "Has a positive focal length",
          "Only diverges light that enters from glass",
          "Bends light toward the principal axis",
          "Only works with UV light",
          "Reflects light back along its original path"],
         "A concave (diverging) lens is thicker at the edges than the centre. It diverges light and always produces virtual, upright, diminished images.",
         "Lenses"),

        ("The refractive index of a medium is always:",
         "Greater than or equal to 1 (n ≥ 1).",
         ["Always less than 1",
          "Equal to 1 for all transparent media",
          "Between 0 and 1 for glass",
          "Greater than 3 for all solid media",
          "Equal to the speed of light in that medium",
          "Equal to the wavelength of light in that medium",
          "Less than the refractive index of air",
          "Always a negative number"],
         "Since n = c/v and c is the maximum speed of light, v ≤ c, so n = c/v ≥ 1. For vacuum (and approximately air), n = 1.",
         "Refractive Index"),

        ("Which medium listed below has the HIGHEST refractive index?",
         "Diamond (n = 2.42)",
         ["Air (n = 1.00)",
          "Water (n = 1.33)",
          "Ethanol (n = 1.36)",
          "Perspex (n = 1.49)",
          "Crown Glass (n = 1.52)",
          "Flint Glass (n = 1.66)",
          "Vacuum (n = 1.00)",
          "Ethanol at 0 °C (n = 1.36)"],
         "Diamond has the highest refractive index (n = 2.42) of common optical materials, which is why it has a very small critical angle and exceptional brilliance.",
         "Refractive Index"),

        ("Which medium listed below has the LOWEST refractive index?",
         "Air (n = 1.00)",
         ["Water (n = 1.33)",
          "Ethanol (n = 1.36)",
          "Perspex (n = 1.49)",
          "Crown Glass (n = 1.52)",
          "Flint Glass (n = 1.66)",
          "Diamond (n = 2.42)",
          "Glass in general (n ≈ 1.5)",
          "Perspex at high temperature"],
         "Air has n ≈ 1.00 (essentially the same as vacuum). It has the lowest refractive index of all commonly used optical media.",
         "Refractive Index"),

        ("The speed of sound in air at room temperature is approximately:",
         "343 m·s⁻¹",
         ["3.00 × 10⁸ m·s⁻¹",
          "1 480 m·s⁻¹",
          "150 m·s⁻¹",
          "760 m·s⁻¹",
          "5 100 m·s⁻¹",
          "1 000 m·s⁻¹",
          "200 m·s⁻¹",
          "3 400 m·s⁻¹"],
         "The speed of sound in air at approximately 20 °C is 343 m·s⁻¹. This is much slower than the speed of light (3.00 × 10⁸ m·s⁻¹).",
         "Wave Speed"),

        ("The speed of sound in water is approximately:",
         "1 480 m·s⁻¹",
         ["343 m·s⁻¹",
          "3.00 × 10⁸ m·s⁻¹",
          "760 m·s⁻¹",
          "5 100 m·s⁻¹",
          "200 m·s⁻¹",
          "1 000 m·s⁻¹",
          "2 500 m·s⁻¹",
          "3 400 m·s⁻¹"],
         "Sound travels faster in water (≈ 1 480 m·s⁻¹) than in air (343 m·s⁻¹) because water molecules are more densely packed, allowing faster transmission of pressure waves.",
         "Wave Speed"),

        ("The relationship between wave speed, frequency and wavelength is:",
         "v = f × λ",
         ["v = f / λ",
          "v = λ / f",
          "f = v × λ",
          "λ = v × f",
          "v = f + λ",
          "v = f² × λ",
          "v = √(f × λ)",
          "v = f / λ²"],
         "The wave equation v = fλ relates wave speed (v in m·s⁻¹), frequency (f in Hz) and wavelength (λ in m).",
         "Wave Properties and Definitions"),

        ("When light travels from glass into air, it bends:",
         "Away from the normal (angle of refraction > angle of incidence).",
         ["Toward the normal",
          "Parallel to the boundary surface",
          "Back along the incident ray",
          "Perpendicular to the boundary",
          "In the same direction as in glass",
          "Away from the boundary (into the glass)",
          "At 45° to the normal always",
          "At the critical angle only"],
         "When light goes from denser (glass, n>1) to less dense (air, n=1), it speeds up and bends away from the normal. This is the reverse of going from air to glass.",
         "Refraction Concepts"),

        ("What is an echo?",
         "The reflection of a sound wave off a surface back to the original source.",
         ["The refraction of sound as it enters a new medium",
          "The diffraction of sound around a corner",
          "The absorption of sound by a surface",
          "The constructive interference of two sound waves",
          "The resonance of an air column",
          "The transmission of sound through a wall",
          "The standing wave pattern of a sound in a room",
          "The polarisation of sound waves"],
         "An echo is a sound wave that has been reflected from a surface and returns to the listener. The time delay between the original sound and echo allows us to calculate the distance to the reflecting surface.",
         "Sound and Echoes"),

        ("The formula for calculating distance using echoes or sonar is:",
         "d = v × t / 2  (where t is the total time for the pulse to travel to the reflector and back)",
         ["d = v × t",
          "d = v / t",
          "d = t / v",
          "d = 2 × v × t",
          "d = v × t²",
          "d = √(v × t)",
          "d = v / (2t)",
          "d = t / (2v)"],
         "The sound pulse travels to the reflector (distance d) and back (distance d), so total distance = 2d = v × t. Therefore d = vt/2.",
         "Sound and Echoes"),

        ("Which of the following is a transverse wave?",
         "Light (electromagnetic wave)",
         ["Sound in air",
          "Sound in water",
          "Sound in solids",
          "P-waves (seismic primary waves)",
          "Ultrasound waves in a medium",
          "Compression waves in a spring",
          "Thunder (sound wave)",
          "Infrasound waves"],
         "Light is a transverse wave — the electric and magnetic fields oscillate perpendicular to the direction of propagation. Sound waves are longitudinal (compression/rarefaction).",
         "Wave Properties and Definitions"),

        ("Which of the following is a longitudinal wave?",
         "Sound in air",
         ["Light",
          "X-rays",
          "Radio waves",
          "Microwaves",
          "Gamma rays",
          "Water surface waves (which are transverse)",
          "Ultraviolet waves",
          "Infrared radiation"],
         "Sound is a longitudinal wave — the particles of the medium vibrate parallel to the direction of wave propagation. It travels as compressions and rarefactions.",
         "Wave Properties and Definitions"),

        ("The refractive index formula n = c/v means:",
         "The refractive index equals the speed of light in vacuum divided by the speed of light in the medium.",
         ["The refractive index equals the speed of light in the medium divided by c",
          "The refractive index equals the frequency divided by the wavelength",
          "The refractive index equals the sine of the critical angle",
          "The refractive index equals the angle of incidence divided by the angle of refraction",
          "The refractive index equals the wavelength in vacuum times the frequency",
          "The refractive index equals the product of speed and wavelength",
          "The refractive index equals c times v",
          "The refractive index equals the period times the frequency"],
         "n = c/v where c = 3.00 × 10⁸ m·s⁻¹ (speed of light in vacuum) and v is the speed of light in the specific medium. Since v < c for all real media, n > 1.",
         "Refractive Index"),
    ]

    # Variants on reading n values from a table
    for name, n in MEDIA_LIST:
        q = f"From the table of refractive indices, the refractive index of {name} is:"
        correct = str(n)
        others = [str(m[1]) for m in MEDIA_LIST if m[0] != name]
        extra = ["0.75", "3.14", "0.50", "1.80", "2.00"]
        wrongs = others + extra
        exp = (f"The refractive index of {name} is n = {n}. "
               f"This means light travels at v = c/n = {C/n:.3e} m·s⁻¹ in {name}.")
        add_q("easy", "Refractive Index", q, correct, wrongs, exp)

    # Snell's Law conceptual: which direction does it bend?
    for name1, n1 in MEDIA_LIST:
        for name2, n2 in MEDIA_LIST:
            if name1 == name2:
                continue
            if n2 > n1:
                direction = "toward the normal"
                reason = f"Light slows down (n increases from {n1} to {n2}), so it bends toward the normal."
            else:
                direction = "away from the normal"
                reason = f"Light speeds up (n decreases from {n1} to {n2}), so it bends away from the normal."

            q = (f"A ray of light passes from {name1} (n = {n1}) into {name2} (n = {n2}) "
                 f"at an angle. The refracted ray bends:")
            correct = direction
            wrongs = [
                "toward the normal" if direction == "away from the normal" else "away from the normal",
                "parallel to the boundary surface",
                "perpendicular to the incident ray",
                "back along the original path",
                "at exactly 90° to the boundary",
                "toward the boundary surface",
                "at the same angle as the incident ray",
                "in the direction of decreasing wavelength only",
            ]
            add_q("easy", "Refraction Concepts", q, correct, wrongs, reason)
            if diff_counts["easy"] >= targets["easy"]:
                return

    # Fixed definition bank
    for (q_text, correct, wrongs, exp, subt) in definition_bank:
        add_q("easy", subt, q_text, correct, wrongs, exp, "Knowledge")
        if diff_counts["easy"] >= targets["easy"]:
            return

    # TIR conceptual: does TIR occur?
    for name1, n1 in MEDIA_LIST:
        for name2, n2 in MEDIA_LIST:
            if n1 <= n2:
                continue  # TIR only from denser
            sin_c = n2 / n1
            theta_c = math.degrees(math.asin(sin_c))
            for theta in ANGLES:
                if theta < 10 or theta > 85:
                    continue
                if theta > theta_c:
                    correct = "Yes — total internal reflection occurs."
                    exp = (f"TIR occurs because light travels from {name1} (denser, n={n1}) "
                           f"to {name2} (less dense, n={n2}) and θ={theta}° > θ_c={theta_c:.1f}°.")
                else:
                    correct = "No — the light refracts into the second medium."
                    exp = (f"TIR does NOT occur because θ={theta}° < θ_c={theta_c:.1f}°. "
                           f"The light refracts into {name2}.")
                q = (f"A ray of light travels from {name1} (n = {n1}) to {name2} (n = {n2}) "
                     f"with an angle of incidence of {theta}°. Does total internal reflection occur?")
                wrongs = [
                    "Yes — total internal reflection occurs." if correct.startswith("No") else "No — the light refracts into the second medium.",
                    "Yes — but only if the angle is exactly equal to the critical angle.",
                    "No — TIR can only occur from less dense to denser media.",
                    "Yes — TIR always occurs at any angle when going from denser to less dense.",
                    "No — TIR requires a frequency above 5.0 × 10¹⁴ Hz.",
                    "Yes — but only for monochromatic light.",
                    "No — refraction is impossible at that angle.",
                    "Yes — TIR occurs for all angles when n₁ > n₂.",
                ]
                add_q("easy", "Total Internal Reflection", q, correct, wrongs, exp)
                if diff_counts["easy"] >= targets["easy"]:
                    return

    # Wave type conceptual extras
    concepts = [
        ("Which property of a wave determines its colour (for visible light)?",
         "Frequency",
         ["Amplitude", "Wavelength in the medium", "Wave speed", "Period squared",
          "Refractive index", "Intensity", "Phase", "Polarisation angle"],
         "The colour of light is determined by its frequency (which is constant regardless of medium). Different frequencies correspond to different colours in the visible spectrum.",
         "Wave Properties and Definitions"),
        ("The energy carried by a wave is proportional to:",
         "The square of the amplitude.",
         ["The amplitude", "The frequency", "The wavelength", "The wave speed",
          "The period", "The inverse of the frequency", "The refractive index", "The phase"],
         "The energy of a wave E ∝ A², where A is amplitude. Doubling the amplitude quadruples the energy.",
         "Wave Properties and Definitions"),
        ("Which type of lens is used to correct short-sightedness (myopia)?",
         "Concave (diverging) lens",
         ["Convex (converging) lens", "Plane mirror", "Convex mirror", "Concave mirror",
          "Prism", "Diffraction grating", "Polarising filter", "Bifocal lens with positive power"],
         "Short-sightedness is corrected using a concave lens, which diverges light before it reaches the eye's lens, moving the image back onto the retina.",
         "Lenses"),
        ("Which type of lens is used to correct long-sightedness (hyperopia)?",
         "Convex (converging) lens",
         ["Concave (diverging) lens", "Plane mirror", "Concave mirror", "Convex mirror",
          "Prism", "Diffraction grating", "Cylindrical lens only", "Bifocal concave lens"],
         "Long-sightedness is corrected using a convex (converging) lens, which helps converge light before it reaches the eye, bringing the image onto the retina.",
         "Lenses"),
    ]
    for (q_text, correct, wrongs, exp, subt) in concepts:
        add_q("easy", subt, q_text, correct, wrongs, exp, "Knowledge")
        if diff_counts["easy"] >= targets["easy"]:
            return

    # Speed of light vs speed of sound comparisons
    extra_conceptual = [
        ("The speed of light in vacuum is:", "3.00 × 10⁸ m·s⁻¹",
         ["343 m·s⁻¹", "1 480 m·s⁻¹", "3.00 × 10⁶ m·s⁻¹", "3.00 × 10¹⁰ m·s⁻¹",
          "1.97 × 10⁸ m·s⁻¹", "2.42 × 10⁸ m·s⁻¹", "1.52 × 10⁸ m·s⁻¹", "6.63 × 10⁻³⁴ m·s⁻¹"],
         "The speed of light in vacuum c = 3.00 × 10⁸ m·s⁻¹. This is a universal constant."),
        ("Sound travels FASTEST in:", "Solids",
         ["Gases", "Liquids", "Vacuum", "Air at 0 °C", "Water at 0 °C",
          "Carbon dioxide gas", "Oxygen gas", "Steam"],
         "Sound travels fastest in solids (e.g., ~5 100 m·s⁻¹ in steel) because the particles are most closely packed. Speed order: solids > liquids > gases. Sound cannot travel through vacuum."),
        ("Sound CANNOT travel through:", "Vacuum",
         ["Air", "Water", "Steel", "Wood", "Glass",
          "Concrete", "Bone", "Rubber"],
         "Sound requires a medium (matter) to travel through. In a vacuum there are no particles to transmit the compression waves, so sound cannot propagate."),
    ]
    for (q_text, correct, wrongs, exp) in extra_conceptual:
        wrongs_full = wrongs + ["5 100 m·s⁻¹", "760 m·s⁻¹"]
        add_q("easy", "Wave Speed", q_text, correct, wrongs_full[:8], exp, "Knowledge")
        if diff_counts["easy"] >= targets["easy"]:
            return

    # Lens image type knowledge
    for obj_dist_desc, lens_type, image_desc, exp_text in [
        ("beyond 2F (far from the lens)", "convex",
         "Real, inverted and diminished",
         "Object beyond 2F from a convex lens: image is real, inverted and diminished, formed between F and 2F on the other side."),
        ("at 2F", "convex",
         "Real, inverted and same size as the object",
         "Object at 2F from a convex lens: image is real, inverted and the same size, formed at 2F on the other side."),
        ("between F and 2F", "convex",
         "Real, inverted and magnified",
         "Object between F and 2F from a convex lens: image is real, inverted and magnified, formed beyond 2F on the other side."),
        ("between the lens and F (inside the focal length)", "convex",
         "Virtual, upright and magnified",
         "Object inside F of a convex lens: the image is virtual, upright and magnified (acts like a magnifying glass)."),
        ("at any position", "concave",
         "Virtual, upright and diminished",
         "A concave (diverging) lens always produces a virtual, upright and diminished image regardless of object position."),
    ]:
        q = f"A object is placed {obj_dist_desc} from a {lens_type} lens. The image formed is:"
        correct = image_desc
        wrongs = [
            "Real, inverted and magnified",
            "Virtual, upright and magnified",
            "Virtual, upright and diminished",
            "Real, upright and magnified",
            "Real, inverted and same size",
            "Virtual, inverted and magnified",
            "No image is formed",
            "Real, inverted and diminished",
        ]
        add_q("easy", "Lenses", q, correct, wrongs, exp_text, "Knowledge")
        if diff_counts["easy"] >= targets["easy"]:
            return

    # Additional n-reading questions with phrasing variants
    for name, n in MEDIA_LIST:
        v = C / n
        q = f"If the refractive index of {name} is {n}, what is the speed of light in {name}?"
        correct = f"{v:.2e} m·s⁻¹"
        wrongs = [f"{v*random.uniform(0.85,1.15):.2e} m·s⁻¹" for _ in range(8)]
        exp = f"v = c/n = {C:.2e}/{n} = {v:.3e} m·s⁻¹"
        add_q("easy", "Refractive Index", q, correct, wrongs, exp)
        if diff_counts["easy"] >= targets["easy"]:
            return

gen_easy_definitions()

# Extra easy fill-up loop if needed
_easy_fill_iter = 0
while diff_counts["easy"] < targets["easy"]:
    _easy_fill_iter += 1
    angle = random.choice(ANGLES)
    name, n = random.choice(MEDIA_LIST)
    v = C / n
    q = (f"[Variant {_easy_fill_iter}] The refractive index of {name} is {n}. "
         f"A light ray strikes the surface at {angle}°. "
         f"Which statement about refraction is CORRECT?")
    correct = f"The speed of light in {name} is v = c/n = {v:.3e} m·s⁻¹."
    wrongs = [
        f"The speed of light in {name} is {v*1.15:.3e} m·s⁻¹.",
        f"The speed of light in {name} is {v*0.85:.3e} m·s⁻¹.",
        f"The speed of light in {name} is {v*1.3:.3e} m·s⁻¹.",
        f"The speed of light in {name} is {v*0.7:.3e} m·s⁻¹.",
        "The frequency of light changes when it enters the medium.",
        "The wavelength stays the same as in vacuum.",
        f"The speed equals {C:.2e} m·s⁻¹ in all media.",
        f"The refractive index of {name} is {1/n:.2f}.",
    ]
    exp = (f"n = c/v → v = c/n = {C:.2e}/{n} = {v:.3e} m·s⁻¹. "
           f"Frequency does not change on refraction; only speed and wavelength change.")
    add_q("easy", "Refractive Index", q, correct, wrongs, exp)

# ═══════════════════════════════════════════════════════════════════════════════
#  MEDIUM QUESTIONS  (target: 500)
# ═══════════════════════════════════════════════════════════════════════════════

def gen_medium():
    subtopics = {
        "snell": "Snell's Law Calculations",
        "critical": "Critical Angle",
        "wave_speed": "Wave Speed Calculations",
        "echo": "Sound and Echoes",
        "ref_index": "Refractive Index from Speed",
        "lens": "Lens Calculations",
    }

    # ── M1: Snell's Law — find θ₂ ────────────────────────────────────────────
    for name1, n1 in MEDIA_LIST:
        for name2, n2 in MEDIA_LIST:
            if name1 == name2:
                continue
            for theta1 in ANGLES:
                sin2 = n1 * math.sin(math.radians(theta1)) / n2
                if abs(sin2) > 1.0:
                    continue
                theta2 = round(math.degrees(math.asin(sin2)), 1)
                q = (f"A ray of light travels from {name1} (n₁ = {n1}) into "
                     f"{name2} (n₂ = {n2}) with an angle of incidence of {theta1}°. "
                     f"Use Snell's Law (n₁ sin θ₁ = n₂ sin θ₂) to calculate the angle of refraction.")
                correct = f"{theta2}°"
                wrongs = perturb_angle(theta2)
                exp = (f"n₁ sin θ₁ = n₂ sin θ₂ → sin θ₂ = ({n1} × sin {theta1}°) / {n2} "
                       f"= {n1 * math.sin(math.radians(theta1)):.4f} / {n2} = {sin2:.4f} → θ₂ = {theta2}°.")
                add_q("medium", subtopics["snell"], q, correct, wrongs, exp)
                if diff_counts["medium"] >= targets["medium"]:
                    return

    # ── M2: Snell's Law — find θ₁ (reverse) ─────────────────────────────────
    for name1, n1 in MEDIA_LIST:
        for name2, n2 in MEDIA_LIST:
            if name1 == name2:
                continue
            for theta2 in ANGLES:
                sin1 = n2 * math.sin(math.radians(theta2)) / n1
                if abs(sin1) > 1.0:
                    continue
                theta1 = round(math.degrees(math.asin(sin1)), 1)
                q = (f"A ray of light travels from {name1} (n₁ = {n1}) into "
                     f"{name2} (n₂ = {n2}). The angle of refraction in {name2} is {theta2}°. "
                     f"Calculate the angle of incidence in {name1}.")
                correct = f"{theta1}°"
                wrongs = perturb_angle(theta1)
                exp = (f"n₁ sin θ₁ = n₂ sin θ₂ → sin θ₁ = ({n2} × sin {theta2}°) / {n1} "
                       f"= {n2 * math.sin(math.radians(theta2)):.4f} / {n1} = {sin1:.4f} → θ₁ = {theta1}°.")
                add_q("medium", subtopics["snell"], q, correct, wrongs, exp)
                if diff_counts["medium"] >= targets["medium"]:
                    return

    # ── M3: Snell's Law — find n₂ ────────────────────────────────────────────
    for name1, n1 in MEDIA_LIST:
        for theta1 in ANGLES:
            for theta2 in ANGLES:
                if theta1 == theta2:
                    continue
                n2_calc = round(n1 * math.sin(math.radians(theta1)) / math.sin(math.radians(theta2)), 2)
                if n2_calc <= 0 or n2_calc > 3:
                    continue
                q = (f"Light travels from {name1} (n₁ = {n1}) into an unknown medium. "
                     f"The angle of incidence is {theta1}° and the angle of refraction is {theta2}°. "
                     f"Calculate the refractive index of the unknown medium.")
                correct = f"{n2_calc}"
                wrongs = perturb(n2_calc)
                exp = (f"n₂ = n₁ sin θ₁ / sin θ₂ = {n1} × sin {theta1}° / sin {theta2}° "
                       f"= {n1 * math.sin(math.radians(theta1)):.4f} / {math.sin(math.radians(theta2)):.4f} = {n2_calc}.")
                add_q("medium", subtopics["snell"], q, correct, wrongs, exp)
                if diff_counts["medium"] >= targets["medium"]:
                    return

    # ── M4: Critical angle calculations ──────────────────────────────────────
    for name1, n1 in MEDIA_LIST:
        for name2, n2 in MEDIA_LIST:
            if n1 <= n2:
                continue
            sin_c = n2 / n1
            theta_c = round(math.degrees(math.asin(sin_c)), 1)
            q = (f"Light travels from {name1} (n₁ = {n1}) to {name2} (n₂ = {n2}). "
                 f"Calculate the critical angle for this boundary.")
            correct = f"{theta_c}°"
            wrongs = perturb_angle(theta_c)
            exp = (f"sin θ_c = n₂/n₁ = {n2}/{n1} = {sin_c:.4f} → θ_c = arcsin({sin_c:.4f}) = {theta_c}°.")
            add_q("medium", subtopics["critical"], q, correct, wrongs, exp)
            if diff_counts["medium"] >= targets["medium"]:
                return

    # ── M5: Wave speed v = fλ ─────────────────────────────────────────────────
    for freq in FREQS:
        for name, n in MEDIA_LIST:
            v = C / n
            lam = v / freq
            lam_nm = lam * 1e9

            # Find λ given f and medium
            q = (f"Light of frequency {freq:.1e} Hz travels through {name} (n = {n}). "
                 f"Calculate the wavelength of light in {name}.")
            correct = f"{lam_nm:.1f} nm"
            wrongs = [f"{lam_nm * r:.1f} nm" for r in [0.80, 0.90, 0.95, 1.05, 1.10, 1.20, 1.30, 1.40]]
            exp = (f"v = c/n = {C:.2e}/{n} = {v:.3e} m·s⁻¹. λ = v/f = {v:.3e}/{freq:.1e} = {lam:.4e} m = {lam_nm:.1f} nm.")
            add_q("medium", subtopics["wave_speed"], q, correct, wrongs, exp)
            if diff_counts["medium"] >= targets["medium"]:
                return

            # Find v given f and λ in that medium
            q2 = (f"Light in {name} (n = {n}) has a wavelength of {lam_nm:.0f} nm. "
                  f"Calculate the speed of light in {name}.")
            correct2 = f"{v:.3e} m·s⁻¹"
            wrongs2 = [f"{v * r:.3e} m·s⁻¹" for r in [0.80, 0.88, 0.95, 1.05, 1.12, 1.20, 1.30, 1.40]]
            exp2 = (f"v = fλ = {freq:.1e} × {lam:.4e} = {v:.3e} m·s⁻¹. "
                    f"Alternatively v = c/n = {C:.2e}/{n} = {v:.3e} m·s⁻¹.")
            add_q("medium", subtopics["wave_speed"], q2, correct2, wrongs2, exp2)
            if diff_counts["medium"] >= targets["medium"]:
                return

    # ── M6: Echo/Sonar distance ───────────────────────────────────────────────
    for v_sound, medium_name in [(V_SOUND_AIR, "air"), (V_SOUND_WATER, "water")]:
        for t_total in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0,
                        0.8, 1.2, 1.6, 2.4, 2.8, 3.2, 3.6, 4.4, 4.8,
                        0.3, 0.6, 0.9, 1.4, 1.8, 2.2, 2.6]:
            d = round(v_sound * t_total / 2, 1)
            if d <= 0:
                continue
            q = (f"A sound pulse is sent out in {medium_name} (speed of sound = {v_sound} m·s⁻¹). "
                 f"The echo returns after {t_total} s. Calculate the distance to the reflecting surface.")
            correct = f"{d} m"
            wrongs = [f"{v_sound * t_total:.1f} m",
                      f"{d * 2:.1f} m",
                      f"{d * 0.5:.1f} m",
                      f"{d * 1.5:.1f} m",
                      f"{round(d * 0.75, 1)} m",
                      f"{round(d * 1.25, 1)} m",
                      f"{round(d * 0.9, 1)} m",
                      f"{round(d * 1.1, 1)} m"]
            exp = f"d = v × t / 2 = {v_sound} × {t_total} / 2 = {v_sound * t_total} / 2 = {d} m."
            add_q("medium", subtopics["echo"], q, correct, wrongs, exp)
            if diff_counts["medium"] >= targets["medium"]:
                return

    # ── M7: Refractive index from speed ──────────────────────────────────────
    for name, n in MEDIA_LIST:
        v = round(C / n, 3e7)
        v_actual = C / n
        for scale in [1.0, 0.98, 1.02]:
            v_given = round(v_actual * scale, -5)
            if v_given <= 0:
                continue
            n_calc = round(C / v_given, 2)
            q = (f"The speed of light in a medium is measured to be {v_given:.3e} m·s⁻¹. "
                 f"Calculate the refractive index of the medium.")
            correct = f"{n_calc}"
            wrongs = perturb(n_calc)
            exp = (f"n = c/v = {C:.2e} / {v_given:.3e} = {n_calc}.")
            add_q("medium", subtopics["ref_index"], q, correct, wrongs, exp)
            if diff_counts["medium"] >= targets["medium"]:
                return

    # ── M8: Lens formula 1/f = 1/v + 1/u ─────────────────────────────────────
    focal_lengths = [10, 15, 20, 25, 30, 40, 50]
    object_distances = [15, 20, 25, 30, 40, 50, 60, 80, 100]
    for f_cm in focal_lengths:
        for u_cm in object_distances:
            if u_cm <= f_cm:
                continue
            # 1/v = 1/f - 1/u
            inv_v = 1/f_cm - 1/u_cm
            if inv_v <= 0:
                continue
            v_cm = round(1/inv_v, 1)
            m = round(v_cm / u_cm, 2)

            q = (f"An object is placed {u_cm} cm from a converging lens with focal length {f_cm} cm. "
                 f"Using the lens formula (1/f = 1/v + 1/u), calculate the image distance v.")
            correct = f"{v_cm} cm"
            wrongs = [f"{v_cm + d} cm" for d in [-15, -10, -7, 7, 10, 15, 20, 25]]
            exp = (f"1/v = 1/f - 1/u = 1/{f_cm} - 1/{u_cm} = {1/f_cm:.4f} - {1/u_cm:.4f} = {inv_v:.4f} → v = {v_cm} cm.")
            add_q("medium", subtopics["lens"], q, correct, wrongs, exp)
            if diff_counts["medium"] >= targets["medium"]:
                return

            q2 = (f"An object is placed {u_cm} cm from a converging lens with focal length {f_cm} cm. "
                  f"Calculate the magnification produced.")
            correct2 = f"{m}"
            wrongs2 = [str(round(m * r, 2)) for r in [0.5, 0.75, 1.5, 2.0, 0.6, 1.3, 1.8, 2.5]]
            exp2 = f"m = v/u = {v_cm}/{u_cm} = {m}. The image is {'magnified' if m > 1 else 'diminished'}."
            add_q("medium", subtopics["lens"], q2, correct2, wrongs2, exp2)
            if diff_counts["medium"] >= targets["medium"]:
                return

    # ── M9: Wave speed with sound ─────────────────────────────────────────────
    sound_contexts = [
        ("sound in air", V_SOUND_AIR),
        ("sound in water", V_SOUND_WATER),
        ("light in vacuum", C),
    ]
    for freq_base in [100, 200, 300, 400, 500, 1000, 2000, 5000, 10000, 20000]:
        for ctx_name, v_ctx in sound_contexts:
            lam = round(v_ctx / freq_base, 4)
            q = (f"A wave of frequency {freq_base} Hz travels as {ctx_name} at {v_ctx} m·s⁻¹. "
                 f"Calculate the wavelength.")
            correct = f"{lam} m"
            wrongs = [f"{round(lam * r, 4)} m" for r in [0.5, 0.7, 0.85, 1.15, 1.3, 1.5, 2.0, 0.4]]
            exp = f"λ = v/f = {v_ctx}/{freq_base} = {lam} m."
            add_q("medium", subtopics["wave_speed"], q, correct, wrongs, exp)
            if diff_counts["medium"] >= targets["medium"]:
                return

gen_medium()

# Extra medium fill loop
_med_fill_iter = 0
while diff_counts["medium"] < targets["medium"]:
    _med_fill_iter += 1
    n1 = random.choice(MEDIA_LIST)
    n2 = random.choice(MEDIA_LIST)
    theta1 = random.choice(ANGLES)
    sin2 = n1[1] * math.sin(math.radians(theta1)) / n2[1]
    if abs(sin2) > 1.0:
        continue
    theta2 = round(math.degrees(math.asin(sin2)), 1)
    q = (f"[V{_med_fill_iter}] Light passes from {n1[0]} (n={n1[1]}) to {n2[0]} (n={n2[1]}) "
         f"at θ₁={theta1}°. Find θ₂ using Snell's Law.")
    correct = f"{theta2}°"
    wrongs = perturb_angle(theta2)
    exp = (f"sin θ₂ = n₁ sin θ₁ / n₂ = {n1[1]} × sin {theta1}° / {n2[1]} = {sin2:.4f} → θ₂ = {theta2}°.")
    add_q("medium", "Snell's Law Calculations", q, correct, wrongs, exp)

# ═══════════════════════════════════════════════════════════════════════════════
#  HARD QUESTIONS  (target: 200)
# ═══════════════════════════════════════════════════════════════════════════════

def gen_hard():
    subtopic_multi = "Multi-step Wave and Optics Problems"
    subtopic_tir = "Total Internal Reflection Analysis"
    subtopic_lens = "Advanced Lens Analysis"
    subtopic_grating = "Diffraction Grating"
    subtopic_compare = "Comparing Media"

    # ── H1: Snell's Law + TIR check (multi-step) ────────────────────────────
    for name1, n1 in MEDIA_LIST:
        for name2, n2 in MEDIA_LIST:
            if n1 <= n2:
                continue  # only denser-to-less-dense for TIR check
            sin_c = n2 / n1
            theta_c = round(math.degrees(math.asin(sin_c)), 1)

            for theta1 in ANGLES:
                sin2 = n1 * math.sin(math.radians(theta1)) / n2
                if sin2 >= 1.0:
                    # TIR occurs
                    occurs = True
                    actual_theta2 = "TIR — no refracted ray"
                else:
                    occurs = False
                    theta2 = round(math.degrees(math.asin(sin2)), 1)
                    actual_theta2 = f"{theta2}°"

                q = (f"Light travels from {name1} (n₁ = {n1}) to {name2} (n₂ = {n2}) "
                     f"with an angle of incidence of {theta1}°. "
                     f"(a) Calculate the critical angle. "
                     f"(b) State whether total internal reflection occurs and find θ₂ if it does not.")
                if occurs:
                    correct = (f"Critical angle = {theta_c}°; θ = {theta1}° > θ_c → TIR occurs; "
                               f"no refracted ray exists.")
                else:
                    correct = (f"Critical angle = {theta_c}°; θ = {theta1}° < θ_c → no TIR; "
                               f"θ₂ = {actual_theta2}.")
                wrongs = [
                    f"Critical angle = {round(theta_c+10, 1)}°; TIR {'does not occur' if occurs else 'occurs'}; θ₂ = {round(theta1*0.8, 1)}°.",
                    f"Critical angle = {round(theta_c-5, 1)}°; TIR {'does not occur' if occurs else 'occurs'}; θ₂ = {round(theta1*1.2, 1)}°.",
                    f"Critical angle = {round(theta_c+5, 1)}°; θ₂ = {round(theta1-10, 1)}°.",
                    f"Critical angle = {round(theta_c-10, 1)}°; θ₂ = {round(theta1+10, 1)}°.",
                    f"TIR always occurs when going from denser to less dense medium at any angle.",
                    f"Critical angle = {round(90-theta_c, 1)}°; TIR occurs at all angles > 0°.",
                    f"θ₂ = {theta1}° (no bending occurs at any boundary).",
                    f"Critical angle = {round(theta_c+15, 1)}°; θ₂ = {round(theta1*1.5, 1) if not occurs else theta1}°.",
                ]
                exp = (f"sin θ_c = n₂/n₁ = {n2}/{n1} = {sin_c:.4f} → θ_c = {theta_c}°. "
                       f"θ_i = {theta1}° {'>' if occurs else '<'} θ_c = {theta_c}° → "
                       f"{'TIR occurs.' if occurs else f'TIR does not occur; sin θ₂ = {n1*math.sin(math.radians(theta1))/n2:.4f} → θ₂ = {actual_theta2}.'}")
                add_q("hard", subtopic_tir, q, correct, wrongs, exp, "Analysis")
                if diff_counts["hard"] >= targets["hard"]:
                    return

    # ── H2: Combined wave property + refractive index ────────────────────────
    for freq in FREQS:
        for name1, n1 in MEDIA_LIST:
            for name2, n2 in MEDIA_LIST:
                if name1 == name2:
                    continue
                v1 = C / n1
                v2 = C / n2
                lam1 = v1 / freq
                lam2 = v2 / freq
                q = (f"Light of frequency {freq:.1e} Hz travels from {name1} (n₁ = {n1}) "
                     f"into {name2} (n₂ = {n2}). "
                     f"Calculate (a) the speed of light in {name2} and "
                     f"(b) the wavelength of light in {name2}.")
                correct = (f"Speed in {name2}: v₂ = {v2:.3e} m·s⁻¹; "
                           f"Wavelength in {name2}: λ₂ = {lam2*1e9:.1f} nm")
                wrongs = [
                    f"Speed in {name2}: v₂ = {v2*1.1:.3e} m·s⁻¹; λ₂ = {lam2*1.1e9:.1f} nm",
                    f"Speed in {name2}: v₂ = {v2*0.9:.3e} m·s⁻¹; λ₂ = {lam2*0.9e9:.1f} nm",
                    f"Speed in {name2}: v₂ = {v1:.3e} m·s⁻¹; λ₂ = {lam1*1e9:.1f} nm",
                    f"Speed in {name2}: v₂ = {C:.2e} m·s⁻¹; λ₂ = {(C/freq)*1e9:.1f} nm",
                    f"Speed in {name2}: v₂ = {v2*1.2:.3e} m·s⁻¹; λ₂ = {lam2*1.2e9:.1f} nm",
                    f"Speed in {name2}: v₂ = {v2*0.8:.3e} m·s⁻¹; λ₂ = {lam2*0.8e9:.1f} nm",
                    f"Speed in {name2}: v₂ = {v2*1.5:.3e} m·s⁻¹; λ₂ = {lam2*1.5e9:.1f} nm",
                    f"Speed in {name2}: v₂ = {v2*0.6:.3e} m·s⁻¹; λ₂ = {lam2*0.6e9:.1f} nm",
                ]
                exp = (f"v₂ = c/n₂ = {C:.2e}/{n2} = {v2:.3e} m·s⁻¹. "
                       f"λ₂ = v₂/f = {v2:.3e}/{freq:.1e} = {lam2:.4e} m = {lam2*1e9:.1f} nm. "
                       f"Note: frequency f = {freq:.1e} Hz is unchanged on refraction.")
                add_q("hard", subtopic_multi, q, correct, wrongs, exp, "Analysis")
                if diff_counts["hard"] >= targets["hard"]:
                    return

    # ── H3: Lens problems with real/virtual image analysis ────────────────────
    focal_lengths_hard = [10, 15, 20, 25, 30]
    object_distances_hard = [5, 8, 12, 18, 25, 30, 35, 50, 60, 100]
    for f_cm in focal_lengths_hard:
        for u_cm in object_distances_hard:
            if u_cm == f_cm:
                continue
            # 1/f = 1/v + 1/u  →  1/v = 1/f - 1/u
            inv_v = 1/f_cm - 1/u_cm
            if inv_v == 0:
                continue
            v_cm = round(1/inv_v, 1)
            m = round(abs(v_cm / u_cm), 2)
            is_real = v_cm > 0
            is_magnified = m > 1
            if is_real:
                nature = "real, inverted"
            else:
                nature = "virtual, upright"
            size = "magnified" if is_magnified else "diminished"
            if m == 1.0:
                size = "same size as object"

            q = (f"An object is placed {u_cm} cm from a converging lens (f = {f_cm} cm). "
                 f"Calculate the image distance and describe the nature of the image "
                 f"(real/virtual, upright/inverted, magnified/diminished).")
            correct = (f"v = {v_cm} cm; image is {nature} and {size} (m = {m})")
            wrongs = [
                f"v = {round(v_cm + 10, 1)} cm; image is real, inverted and magnified",
                f"v = {round(abs(v_cm) * -1 if v_cm > 0 else abs(v_cm), 1)} cm; image is virtual, upright and diminished",
                f"v = {round(v_cm * 1.5, 1)} cm; image is {'virtual, upright' if is_real else 'real, inverted'} and {'magnified' if not is_magnified else 'diminished'}",
                f"v = {round(v_cm * 0.7, 1)} cm; image is real, upright and magnified",
                f"v = {u_cm} cm; image is real, inverted and same size",
                f"v = {f_cm} cm; image is at the focal point (no image formed)",
                f"v = {round(v_cm + 20, 1)} cm; image is virtual, inverted and magnified",
                f"v = {round(v_cm - 15, 1)} cm; image is real, inverted and diminished",
            ]
            exp = (f"1/v = 1/f - 1/u = 1/{f_cm} - 1/{u_cm} = {1/f_cm:.4f} - {1/u_cm:.4f} = {inv_v:.4f} → v = {v_cm} cm. "
                   f"m = v/u = {v_cm}/{u_cm} = {round(v_cm/u_cm, 2)}. "
                   f"|m| = {m} → image is {size}. v {'> 0: real, inverted' if is_real else '< 0: virtual, upright'}.")
            add_q("hard", subtopic_lens, q, correct, wrongs, exp, "Analysis")
            if diff_counts["hard"] >= targets["hard"]:
                return

    # ── H4: Diffraction grating d sinθ = mλ ──────────────────────────────────
    # Lines per mm → d (slit spacing)
    grating_lines = [300, 400, 500, 600, 700, 800]
    orders = [1, 2, 3]
    for lines_per_mm in grating_lines:
        d_m = 1e-3 / lines_per_mm  # slit spacing in metres
        for freq in FREQS:
            lam = C / freq
            for m_order in orders:
                sin_theta = m_order * lam / d_m
                if sin_theta > 1.0:
                    continue
                theta = round(math.degrees(math.asin(sin_theta)), 1)
                q = (f"A diffraction grating has {lines_per_mm} lines per mm. "
                     f"Light of frequency {freq:.1e} Hz is incident normally on the grating. "
                     f"Calculate the angle of the {m_order}{'st' if m_order==1 else ('nd' if m_order==2 else 'rd')} order maximum.")
                correct = f"{theta}°"
                wrongs = perturb_angle(theta)
                exp = (f"d = 1×10⁻³/{lines_per_mm} = {d_m:.3e} m. λ = c/f = {C:.2e}/{freq:.1e} = {lam:.4e} m. "
                       f"d sin θ = mλ → sin θ = {m_order} × {lam:.4e} / {d_m:.3e} = {sin_theta:.4f} → θ = {theta}°.")
                add_q("hard", subtopic_grating, q, correct, wrongs, exp, "Analysis")
                if diff_counts["hard"] >= targets["hard"]:
                    return

    # ── H5: Comparing two media ──────────────────────────────────────────────
    for i, (name_a, n_a) in enumerate(MEDIA_LIST):
        for j, (name_b, n_b) in enumerate(MEDIA_LIST):
            if i >= j:
                continue
            v_a = C / n_a
            v_b = C / n_b
            q = (f"Light travels through {name_a} (n = {n_a}) and {name_b} (n = {n_b}). "
                 f"(a) In which medium does light travel faster? "
                 f"(b) Calculate the ratio of the speed of light in {name_a} to the speed in {name_b}.")
            faster = name_a if n_a < n_b else name_b
            ratio = round(v_a / v_b, 3)
            correct = f"Light travels faster in {faster}; speed ratio v_{name_a}/v_{name_b} = {ratio}"
            wrongs = [
                f"Light travels faster in {name_b if faster==name_a else name_a}; ratio = {ratio}",
                f"Light travels faster in {faster}; ratio = {round(ratio * 1.1, 3)}",
                f"Light travels at the same speed in both media; ratio = 1.000",
                f"Light travels faster in {faster}; ratio = {round(1/ratio, 3)}",
                f"Light travels faster in {name_a if n_a > n_b else name_b}; ratio = {round(ratio * 0.9, 3)}",
                f"Light travels faster in {faster}; ratio = {round(ratio + 0.2, 3)}",
                f"Light travels faster in {faster}; ratio = {round(ratio - 0.2, 3)}",
                f"Light travels faster in {name_b}; ratio = {round(ratio * 1.2, 3)}",
            ]
            exp = (f"Higher n → slower light. n_{name_a}={n_a}, n_{name_b}={n_b}. "
                   f"v_{name_a}={v_a:.3e}, v_{name_b}={v_b:.3e}. "
                   f"Faster in {faster}. Ratio = {v_a:.3e}/{v_b:.3e} = {ratio}.")
            add_q("hard", subtopic_compare, q, correct, wrongs, exp, "Analysis")
            if diff_counts["hard"] >= targets["hard"]:
                return

gen_hard()

# Extra hard fill loop
_hard_fill_iter = 0
while diff_counts["hard"] < targets["hard"]:
    _hard_fill_iter += 1
    pairs = [(m1, m2) for m1 in MEDIA_LIST for m2 in MEDIA_LIST if m1[1] > m2[1]]
    if not pairs:
        break
    (name1, n1), (name2, n2) = random.choice(pairs)
    theta1 = random.choice(ANGLES)
    sin_c = n2 / n1
    theta_c = round(math.degrees(math.asin(sin_c)), 1)
    sin2 = n1 * math.sin(math.radians(theta1)) / n2
    occurs = sin2 >= 1.0
    q = (f"[H{_hard_fill_iter}] A ray travels from {name1} (n={n1}) to {name2} (n={n2}) "
         f"at θ={theta1}°. Critical angle = {theta_c}°. "
         f"Does TIR occur? If not, calculate θ₂.")
    if occurs:
        correct = f"TIR occurs (θ={theta1}° > θ_c={theta_c}°). No refracted ray."
        theta2_str = "N/A"
    else:
        theta2 = round(math.degrees(math.asin(sin2)), 1)
        correct = f"No TIR (θ={theta1}° < θ_c={theta_c}°). θ₂ = {theta2}°."
        theta2_str = str(theta2)
    wrongs = [
        f"TIR occurs at any angle > 0° from denser to less dense.",
        f"θ₂ = {theta1}° (no bending).",
        f"TIR does not occur; θ₂ = {round(theta1*1.3, 1)}°.",
        f"TIR occurs (θ_c = {round(theta_c+10, 1)}°).",
        f"θ₂ = {round(float(theta2_str)*1.2 if theta2_str != 'N/A' else theta1, 1)}°.",
        f"TIR does not occur; θ₂ = {round(theta1*0.7, 1)}°.",
        f"θ₂ = {round(90-theta1, 1)}°.",
        f"TIR occurs because n₁ < n₂.",
    ]
    exp = (f"sin θ_c = {n2}/{n1} = {sin_c:.4f} → θ_c = {theta_c}°. "
           f"θ={theta1}° {'>' if occurs else '<'} {theta_c}° → {'TIR occurs.' if occurs else f'no TIR. θ₂ = arcsin({sin2:.4f}) = {theta2_str}°.'}")
    add_q("hard", "Total Internal Reflection Analysis", q, correct, wrongs, exp, "Analysis")

# ═══════════════════════════════════════════════════════════════════════════════
#  OUTPUT
# ═══════════════════════════════════════════════════════════════════════════════

output_path = "dataset/grade11/physical_sciences/paper1_physci11_waves_sound_light.json"

with open(output_path, "w", encoding="utf-8") as f:
    json.dump(questions, f, ensure_ascii=False, indent=2)

elapsed = time.time() - t_start
print(f"DONE | total={len(questions)} | easy={diff_counts['easy']} | "
      f"medium={diff_counts['medium']} | hard={diff_counts['hard']} | "
      f"file={output_path} | time={elapsed:.2f}s")
