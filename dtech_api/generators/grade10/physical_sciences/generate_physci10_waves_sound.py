"""Grade 10 Physical Sciences — Waves and Sound (Paper 1, Term 1)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phys10_common import (  # noqa: E402
    APP,
    COMP,
    EVAL,
    REC,
    Phys10Bank,
    fmt_num,
    fmt_qty,
    memo,
    numeric_distractors,
)

bank = Phys10Bank(
    filename="paper1_physci10_waves_sound.json",
    prefix="physci10_waves",
    topic_name="Waves and Sound",
    paper="Paper 1",
    term=1,
    default_seed=101,
)

# ---------------------------------------------------------------------------
# EASY (Recall / Comprehension)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Period and Frequency", REC)
def easy_period_frequency(rng):
    find_period = rng.choice([True, False])
    if find_period:
        f = rng.choice([2, 4, 5, 8, 10, 12.5, 16, 20, 25, 40, 50, 80, 100, 125, 200, 250, 400, 500])
        # Vary context so 1000-Q pool never duplicates
        source = rng.choice(["tuning fork", "ripple tank dipper", "vibrating string", "pendulum", "speaker cone", "oscillator"])
        T = 1.0 / f
        dp = 4 if T < 0.01 else (3 if T < 0.1 else 2)
        return {
            "q": f"A {source} completes ${fmt_num(f, 2)}\\text{{ Hz}}$ vibrations (frequency $f = {fmt_num(f, 2)}\\text{{ Hz}}$). Calculate the period $T$ of the wave.",
            "a": fmt_qty(T, "s", dp=dp),
            "wrongs": numeric_distractors(T, "s", rng, extras=[f, T * 2, T / 2, T * 10, T / 10], dp=dp),
            "memo": memo(
                f"Given: $f = {fmt_num(f, 2)}\\text{{ Hz}}$.",
                "Formula: $T = \\frac{1}{f}$.",
                f"Substitute: $T = \\frac{{1}}{{{fmt_num(f, 2)}}}$.",
                f"Answer: $T = {fmt_num(T, dp=dp)}\\text{{ s}}$.",
            ),
        }
    T = rng.choice([0.002, 0.004, 0.005, 0.01, 0.02, 0.025, 0.04, 0.05, 0.08, 0.1, 0.2, 0.25, 0.4, 0.5, 1.25, 2.0, 2.5, 4.0])
    source = rng.choice(["water wave", "sound wave", "transverse pulse train", "spring wave", "oscillating buoy", "vibrating blade"])
    f = 1.0 / T
    return {
        "q": f"A {source} has a period of $T = {fmt_num(T, 3)}\\text{{ s}}$. Calculate the frequency $f$ of the wave.",
        "a": fmt_qty(f, "Hz", dp=2),
        "wrongs": numeric_distractors(f, "Hz", rng, extras=[T, f * 2, f / 2, f * 10, f / 10], dp=2),
        "memo": memo(
            f"Given: $T = {fmt_num(T, 3)}\\text{{ s}}$.",
            "Formula: $f = \\frac{1}{T}$.",
            f"Substitute: $f = \\frac{{1}}{{{fmt_num(T, 3)}}}$.",
            f"Answer: $f = {fmt_num(f, 2)}\\text{{ Hz}}$.",
        ),
    }


@bank.archetype("easy", "Transverse Wave Properties", REC, visual=True)
def easy_wave_speed_basic(rng):
    f = rng.randint(2, 45)
    lam = rng.choice([0.2, 0.25, 0.4, 0.5, 0.6, 0.75, 0.8, 1.0, 1.2, 1.5, 1.6, 2.0, 2.4, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0])
    amp = rng.choice([0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6])
    v = f * lam
    medium = rng.choice(["a stretched rope", "a ripple tank", "a slinky spring", "a guitar string", "deep water", "a taut cable"])
    return {
        "q": f"A transverse wave travels along {medium} with a frequency of ${f}\\text{{ Hz}}$, a wavelength of ${fmt_num(lam)}\\text{{ m}}$, and an amplitude of ${fmt_num(amp)}\\text{{ m}}$. Calculate the speed of the wave.",
        "a": fmt_qty(v, "m\\cdot s^{-1}"),
        "wrongs": numeric_distractors(v, "m\\cdot s^{-1}", rng, extras=[f / lam, lam / f, f * amp, v * 2, v / 2]),
        "memo": memo(
            f"Given: $f = {f}\\text{{ Hz}}$, $\\lambda = {fmt_num(lam)}\\text{{ m}}$.",
            "Formula: $v = f\\lambda$.",
            f"Substitute: $v = ({f})({fmt_num(lam)})$.",
            f"Answer: $v = {fmt_num(v)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
        ),
        "diagram": {
            "type": "transverse_wave",
            "mode": "transverse",
            "cycles": 2.5,
            "amp_label": f"{fmt_num(amp)} m",
            "lambda_label": f"{fmt_num(lam)} m",
            "total_label": f"f = {f} Hz",
        },
    }


@bank.archetype("easy", "Longitudinal Waves and Sound", COMP, visual=True)
def easy_sound_concepts(rng):
    scenario = rng.choice(["pitch", "loudness", "medium", "ultrasound", "compression"])
    if scenario == "pitch":
        f1 = rng.randint(150, 400)
        f2 = f1 + rng.randint(120, 500)
        a1 = rng.choice([0.2, 0.3, 0.4, 0.5])
        return {
            "q": f"Sound wave P has frequency ${f1}\\text{{ Hz}}$ and amplitude ${fmt_num(a1)}\\text{{ mm}}$, while sound wave Q has frequency ${f2}\\text{{ Hz}}$ and amplitude ${fmt_num(a1)}\\text{{ mm}}$. How does the pitch of Q compare to P?",
            "a": "Q has a higher pitch than P because pitch depends on frequency.",
            "wrongs": [
                "Q has a lower pitch than P because frequency and pitch are inversely proportional.",
                "Q has the same pitch as P because both waves have the same amplitude.",
                "Q is louder than P because frequency determines loudness.",
                "Q travels faster in air than P because it has a higher frequency.",
                "Q has a longer wavelength than P in the same air.",
                "Q has a lower pitch because its period is longer.",
            ],
            "memo": memo(
                f"Given: $f_P = {f1}\\text{{ Hz}}$, $f_Q = {f2}\\text{{ Hz}}$, equal amplitudes.",
                "Concept: Pitch of a sound wave is directly determined by its frequency.",
                f"Comparison: Since $f_Q = {f2}\\text{{ Hz}} > f_P = {f1}\\text{{ Hz}}$, Q has a higher frequency.",
                "Answer: Q has a higher pitch than P.",
            ),
        }
    if scenario == "loudness":
        f1 = rng.randint(200, 600)
        a1 = rng.choice([0.2, 0.3, 0.4])
        a2 = round(a1 * rng.choice([2, 3, 4]), 2)
        return {
            "q": f"Two sound waves in air both have a frequency of ${f1}\\text{{ Hz}}$. Wave X has an amplitude of ${fmt_num(a1)}\\text{{ mm}}$ and wave Y has an amplitude of ${fmt_num(a2)}\\text{{ mm}}$. Which statement correctly compares wave Y to wave X?",
            "a": "Wave Y is louder than wave X, with the same pitch.",
            "wrongs": [
                "Wave Y has a higher pitch than wave X, with the same loudness.",
                "Wave Y is softer than wave X because larger amplitude reduces energy.",
                "Wave Y travels faster in air than wave X.",
                "Wave Y has a shorter wavelength than wave X.",
                "Wave Y has a higher frequency than wave X.",
                "Wave Y is both softer and lower-pitched than wave X.",
            ],
            "memo": memo(
                f"Given: $f_X = f_Y = {f1}\\text{{ Hz}}$, $A_Y = {fmt_num(a2)}\\text{{ mm}} > A_X = {fmt_num(a1)}\\text{{ mm}}$.",
                "Concept: Loudness depends on amplitude; pitch depends on frequency.",
                "Comparison: Larger amplitude means louder sound; equal frequency means equal pitch.",
                "Answer: Wave Y is louder than wave X, with the same pitch.",
            ),
        }
    if scenario == "compression":
        lam = rng.choice([0.4, 0.5, 0.6, 0.8, 1.0, 1.2, 1.5, 2.0])
        cycles = rng.choice([2, 3, 4])
        dist = lam * cycles
        return {
            "q": f"In a longitudinal sound wave, the distance spanning ${cycles}$ consecutive compressions (from the 1st to the ${cycles + 1}$st compression) is ${fmt_num(dist)}\\text{{ m}}$. What is the wavelength of this sound wave?",
            "a": fmt_qty(lam, "m"),
            "wrongs": numeric_distractors(lam, "m", rng, extras=[dist, lam / 2, lam * 2, dist / (cycles + 1)]),
            "memo": memo(
                f"Given: Total distance $= {fmt_num(dist)}\\text{{ m}}$ for ${cycles}$ complete wavelengths.",
                "Concept: Distance between two consecutive compressions equals one wavelength $\\lambda$.",
                f"Calculate: $\\lambda = \\frac{{{fmt_num(dist)}}}{{{cycles}}}$.",
                f"Answer: $\\lambda = {fmt_num(lam)}\\text{{ m}}$.",
            ),
            "diagram": {
                "type": "transverse_wave",
                "mode": "longitudinal",
                "cycles": cycles,
                "lambda_label": "λ",
                "total_label": f"{cycles} wavelengths = {fmt_num(dist)} m",
            },
        }
    if scenario == "ultrasound":
        f_khz = rng.choice([25, 30, 40, 50, 80, 100, 120, 200, 500, 1000, 2000])
        return {
            "q": f"A medical scanner emits sound waves of frequency ${f_khz}\\text{{ kHz}}$ ($\\text{{1 kHz}} = 1000\\text{{ Hz}}$). How is this sound classified relative to human hearing ($20\\text{{ Hz}}$ to $20\\text{{ kHz}}$)?",
            "a": "Ultrasound, because its frequency is above 20 kHz.",
            "wrongs": [
                "Infrasound, because its frequency is below 20 Hz.",
                "Audible sound, because all sound below 5 MHz is audible.",
                "Electromagnetic radiation, because it cannot travel in air.",
                "Transverse sound, because high-frequency sound is transverse.",
                "Subsonic sound, because its wavelength is very large.",
            ],
            "memo": memo(
                f"Given: $f = {f_khz}\\text{{ kHz}} > 20\\text{{ kHz}}$.",
                "Definition: Ultrasound has frequencies above the upper limit of human hearing ($20\\text{{ kHz}}$).",
                "Compare: Since the frequency exceeds $20\\text{{ kHz}}$, it is ultrasound.",
                "Answer: Ultrasound, because its frequency is above 20 kHz.",
            ),
        }
    # medium speed comparison
    v_air = rng.randint(330, 346)
    v_water = rng.randint(1450, 1520)
    v_steel = rng.randint(5000, 5900)
    return {
        "q": f"Sound travels at ${v_air}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ in air, ${v_water}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ in water, and ${v_steel}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ in steel. Why does sound travel fastest in steel?",
        "a": "Particles in a solid are packed closest together with strong bonds, transferring vibrations fastest.",
        "wrongs": [
            "Steel has a lower density than air, allowing waves to move freely.",
            "Sound travels as a transverse wave in solids and longitudinal in gases.",
            "Particles in gases have higher kinetic energy, which slows sound down.",
            "Sound does not require a medium in solids.",
            "The frequency of sound increases automatically when entering steel.",
        ],
        "memo": memo(
            f"Given: $v_{{\\text{{air}}}} = {v_air}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, $v_{{\\text{{water}}}} = {v_water}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, $v_{{\\text{{steel}}}} = {v_steel}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
            "Concept: Sound is a mechanical longitudinal wave requiring particle-to-particle collisions.",
            "Reason: Solids have the closest particle spacing and strongest intermolecular restoring forces.",
            "Answer: Particles in a solid are packed closest together with strong bonds, transferring vibrations fastest.",
        ),
    }


@bank.archetype("easy", "Transverse Pulses and Superposition", COMP)
def easy_pulse_superposition(rng):
    a1 = rng.choice([1.2, 1.5, 2.0, 2.4, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0])
    a2 = rng.choice([0.5, 0.8, 1.0, 1.4, 1.6, 2.0, 2.2, 2.8, 3.2])
    if a1 == a2:
        a2 += 0.5
    constructive = rng.choice([True, False])
    if constructive:
        res = a1 + a2
        return {
            "q": f"Two transverse pulses travel in opposite directions along the same taut rope. Both pulses are crests with amplitudes ${fmt_num(a1)}\\text{{ cm}}$ and ${fmt_num(a2)}\\text{{ cm}}$. What is the maximum amplitude when they completely overlap?",
            "a": fmt_qty(res, "cm"),
            "wrongs": numeric_distractors(res, "cm", rng, extras=[abs(a1 - a2), a1, a2, (a1 + a2) / 2, a1 * a2]),
            "memo": memo(
                f"Given: Crest $A_1 = +{fmt_num(a1)}\\text{{ cm}}$, crest $A_2 = +{fmt_num(a2)}\\text{{ cm}}$.",
                "Principle of superposition: Constructive superposition adds amplitudes in the same direction.",
                f"Calculate: $A_{{\\text{{max}}}} = {fmt_num(a1)} + {fmt_num(a2)}$.",
                f"Answer: ${fmt_num(res)}\\text{{ cm}}$.",
            ),
        }
    res = abs(a1 - a2)
    return {
        "q": f"A crest of amplitude ${fmt_num(a1)}\\text{{ cm}}$ and a trough of amplitude ${fmt_num(a2)}\\text{{ cm}}$ travel toward each other on a spring. What is the magnitude of the resultant displacement when they completely overlap?",
        "a": fmt_qty(res, "cm"),
        "wrongs": numeric_distractors(res, "cm", rng, extras=[a1 + a2, a1, a2, (a1 + a2) / 2, res * 2]),
        "memo": memo(
            f"Given: Crest $A_1 = +{fmt_num(a1)}\\text{{ cm}}$, trough $A_2 = -{fmt_num(a2)}\\text{{ cm}}$.",
            "Principle of superposition: Destructive superposition subtracts opposite displacements.",
            f"Calculate: $|A_{{\\text{{res}}}}| = |{fmt_num(a1)} - {fmt_num(a2)}|$.",
            f"Answer: ${fmt_num(res)}\\text{{ cm}}$.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Comprehension / Analysis & Application)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Transverse Wave Properties", APP, visual=True)
def med_multi_crest_wave(rng):
    cycles = rng.choice([2, 2.5, 3, 3.5, 4])
    lam = rng.choice([0.4, 0.5, 0.6, 0.8, 1.0, 1.2, 1.5, 2.0, 2.5])
    total_len = cycles * lam
    t_total = rng.choice([0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0])
    # Number of cycles passing in t_total
    n_waves = rng.choice([4, 5, 6, 8, 10, 12, 15, 20])
    f = n_waves / t_total
    v = f * lam
    amp = rng.choice([0.2, 0.3, 0.4, 0.5])
    return {
        "q": f"A transverse wave pattern of ${fmt_num(cycles, 1)}$ complete wavelengths has a total length of ${fmt_num(total_len)}\\text{{ m}}$ and amplitude ${fmt_num(amp)}\\text{{ m}}$. If ${n_waves}$ complete waves pass a fixed point in ${fmt_num(t_total)}\\text{{ s}}$, calculate the wave speed.",
        "a": fmt_qty(v, "m\\cdot s^{-1}"),
        "wrongs": numeric_distractors(v, "m\\cdot s^{-1}", rng, extras=[f, lam, total_len / t_total, v * 2, v / 2, f / lam]),
        "memo": memo(
            f"Given: ${fmt_num(cycles, 1)}\\lambda = {fmt_num(total_len)}\\text{{ m}}$; ${n_waves}$ waves in $t = {fmt_num(t_total)}\\text{{ s}}$.",
            "Formulas: $\\lambda = \\frac{L}{N_{\\text{cycles}}}$, $f = \\frac{N}{t}$, $v = f\\lambda$.",
            f"Substitute: $\\lambda = \\frac{{{fmt_num(total_len)}}}{{{fmt_num(cycles, 1)}}} = {fmt_num(lam)}\\text{{ m}}$, $f = \\frac{{{n_waves}}}{{{fmt_num(t_total)}}} = {fmt_num(f)}\\text{{ Hz}}$, $v = ({fmt_num(f)})({fmt_num(lam)})$.",
            f"Answer: $v = {fmt_num(v)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
        ),
        "diagram": {
            "type": "transverse_wave",
            "mode": "transverse",
            "cycles": cycles,
            "amp_label": f"{fmt_num(amp)} m",
            "lambda_label": "λ",
            "total_label": f"Total length = {fmt_num(total_len)} m",
        },
    }


@bank.archetype("medium", "Longitudinal Waves and Sound", APP)
def med_echo_distance(rng):
    v_sound = rng.choice([330, 340, 343, 345, 350, 1480, 1500])
    medium = "seawater" if v_sound >= 1400 else "air"
    t_echo = rng.choice([0.4, 0.5, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.4, 2.6, 3.0, 3.2, 3.6, 4.0])
    dist = v_sound * t_echo / 2.0
    if medium == "seawater":
        stem = f"A ship's sonar emits an ultrasound pulse straight down into {medium} where sound travels at ${v_sound}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. The reflected pulse returns after ${fmt_num(t_echo)}\\text{{ s}}$. Calculate the depth of the seabed."
    else:
        stem = f"A learner claps their hands in front of a vertical cliff in {medium} (speed of sound $= {v_sound}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$) and hears the echo ${fmt_num(t_echo)}\\text{{ s}}$ later. Calculate the distance to the cliff."
    return {
        "q": stem,
        "a": fmt_qty(dist, "m"),
        "wrongs": numeric_distractors(dist, "m", rng, extras=[v_sound * t_echo, v_sound / t_echo, dist / 2, dist * 4]),
        "memo": memo(
            f"Given: $v = {v_sound}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, total echo time $t = {fmt_num(t_echo)}\\text{{ s}}$.",
            "Formula: $d = \\frac{v \\times t}{2}$ (sound travels to the reflector and back).",
            f"Substitute: $d = \\frac{{{v_sound} \\times {fmt_num(t_echo)}}}{{2}}$.",
            f"Answer: $d = {fmt_num(dist)}\\text{{ m}}$.",
        ),
    }


@bank.archetype("medium", "Period and Frequency", APP)
def med_find_wavelength_from_v_T(rng):
    v = rng.choice([1.2, 1.5, 1.8, 2.0, 2.4, 3.0, 3.6, 4.0, 4.5, 5.0, 6.0, 8.0, 10.0, 12.0])
    T = rng.choice([0.1, 0.2, 0.25, 0.4, 0.5, 0.6, 0.8, 1.2, 1.5, 2.0])
    lam = v * T
    return {
        "q": f"A transverse wave moves at ${fmt_num(v)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ and a point on the medium takes ${fmt_num(T)}\\text{{ s}}$ to complete one full oscillation. Calculate the wavelength of the wave.",
        "a": fmt_qty(lam, "m"),
        "wrongs": numeric_distractors(lam, "m", rng, extras=[v / T, T / v, lam * 2, lam / 2]),
        "memo": memo(
            f"Given: $v = {fmt_num(v)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, $T = {fmt_num(T)}\\text{{ s}}$.",
            "Formulas: $f = \\frac{1}{T}$ and $v = f\\lambda \\Rightarrow \\lambda = vT$.",
            f"Substitute: $\\lambda = ({fmt_num(v)})({fmt_num(T)})$.",
            f"Answer: $\\lambda = {fmt_num(lam)}\\text{{ m}}$.",
        ),
    }


@bank.archetype("medium", "Transverse Wave Properties", COMP)
def med_wave_comparison_ratio(rng):
    v = rng.choice([340, 344, 1500, 12, 24, 36])
    f1 = rng.choice([100, 120, 150, 200, 250, 300, 400]) if v >= 300 else rng.choice([2, 3, 4, 6, 8, 12])
    k = rng.choice([2, 3, 4, 5])
    f2 = f1 * k
    return {
        "q": f"Two waves travel in the same medium at constant speed ${v}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. Wave A has frequency ${f1}\\text{{ Hz}}$ and Wave B has frequency ${f2}\\text{{ Hz}}$. How does the wavelength $\\lambda_B$ compare to $\\lambda_A$?",
        "a": f"$\\lambda_B = \\frac{{1}}{{{k}}}\\lambda_A$",
        "wrongs": [
            f"$\\lambda_B = {k}\\lambda_A$",
            f"$\\lambda_B = {k * k}\\lambda_A$",
            f"$\\lambda_B = \\frac{{1}}{{{k * k}}}\\lambda_A$",
            "$\\lambda_B = \\lambda_A$",
            f"$\\lambda_B = \\frac{{1}}{{{k + 1}}}\\lambda_A$",
            f"$\\lambda_B = {k + 1}\\lambda_A$",
        ],
        "memo": memo(
            f"Given: Same medium ($v_A = v_B = {v}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$), $f_B = {k}f_A$.",
            "Relationship: Since $v = f\\lambda$ is constant, $\\lambda \\propto \\frac{1}{f}$.",
            f"Ratio: $\\frac{{\\lambda_B}}{{\\lambda_A}} = \\frac{{f_A}}{{f_B}} = \\frac{{1}}{{{k}}}$.",
            f"Answer: $\\lambda_B = \\frac{{1}}{{{k}}}\\lambda_A$.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Analysis & Application / Evaluation & Synthesis)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Transverse Wave Properties", APP, visual=True)
def hard_crest_to_trough_distance(rng):
    # Distance from 1st crest to nth trough = (n - 0.5) * lambda, or crest 1 to trough k
    n_trough = rng.randint(2, 6)
    lam = rng.choice([0.4, 0.6, 0.8, 1.0, 1.2, 1.6, 2.0, 2.4])
    cycles_span = n_trough - 0.5
    dist = cycles_span * lam
    f = rng.choice([2, 4, 5, 8, 10, 12, 15, 20, 25])
    v = f * lam
    return {
        "q": f"On a transverse wave of frequency ${f}\\text{{ Hz}}$, the horizontal distance from the 1st crest to the {n_trough}th trough is ${fmt_num(dist)}\\text{{ m}}$. Calculate the speed of the wave.",
        "a": fmt_qty(v, "m\\cdot s^{-1}"),
        "wrongs": numeric_distractors(
            v, "m\\cdot s^{-1}", rng,
            extras=[f * (dist / n_trough), f * (dist / (n_trough - 1)), f * (dist / (n_trough + 0.5)), v * 2, v / 2],
        ),
        "memo": memo(
            f"Given: Distance from 1st crest to {n_trough}th trough $= {fmt_num(dist)}\\text{{ m}}$, $f = {f}\\text{{ Hz}}$.",
            f"Wave geometry: 1st crest to {n_trough}th trough spans ${fmt_num(cycles_span, 1)}$ wavelengths.",
            f"Calculate: $\\lambda = \\frac{{{fmt_num(dist)}}}{{{fmt_num(cycles_span, 1)}}} = {fmt_num(lam)}\\text{{ m}}$, then $v = f\\lambda = ({f})({fmt_num(lam)})$.",
            f"Answer: $v = {fmt_num(v)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
        ),
        "diagram": {
            "type": "transverse_wave",
            "mode": "transverse",
            "cycles": min(4.5, cycles_span + 0.5),
            "amp_label": "A",
            "lambda_label": "λ",
            "total_label": f"1st crest to {n_trough}th trough = {fmt_num(dist)} m",
        },
    }


@bank.archetype("hard", "Longitudinal Waves and Sound", EVAL)
def hard_two_cliffs_echo(rng):
    v = rng.choice([330, 340, 344])
    t1 = rng.choice([0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8])
    dt = rng.choice([0.4, 0.6, 0.8, 1.0, 1.2, 1.4])
    t2 = round(t1 + dt, 2)
    d1 = v * t1 / 2.0
    d2 = v * t2 / 2.0
    total_width = d1 + d2
    return {
        "q": f"A hiker stands between two parallel vertical cliffs and shouts. She hears the first echo after ${fmt_num(t1)}\\text{{ s}}$ and the second echo ${fmt_num(dt)}\\text{{ s}}$ after the first echo. Taking the speed of sound in air as ${v}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, calculate the total distance between the two cliffs.",
        "a": fmt_qty(total_width, "m"),
        "wrongs": numeric_distractors(
            total_width, "m", rng,
            extras=[v * (t1 + dt) / 2.0, v * (t1 + t2), d2 - d1, d1, d2],
        ),
        "memo": memo(
            f"Given: $t_1 = {fmt_num(t1)}\\text{{ s}}$, $t_2 = {fmt_num(t1)} + {fmt_num(dt)} = {fmt_num(t2)}\\text{{ s}}$, $v = {v}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
            "Formulas: $d_1 = \\frac{vt_1}{2}$ and $d_2 = \\frac{vt_2}{2}$; total width $D = d_1 + d_2$.",
            f"Substitute: $d_1 = {fmt_num(d1)}\\text{{ m}}$, $d_2 = {fmt_num(d2)}\\text{{ m}}$, $D = {fmt_num(d1)} + {fmt_num(d2)}$.",
            f"Answer: $D = {fmt_num(total_width)}\\text{{ m}}$.",
        ),
    }


@bank.archetype("hard", "Period and Frequency", APP)
def hard_waves_passing_time_delay(rng):
    lam = rng.choice([0.4, 0.5, 0.8, 1.2, 1.5, 2.0, 2.5, 3.0])
    v = rng.choice([6.0, 8.0, 10.0, 12.0, 15.0, 18.0, 20.0, 24.0, 30.0])
    f = v / lam
    t_obs = rng.choice([4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 15.0])
    n_waves = f * t_obs
    if abs(n_waves - round(n_waves)) > 1e-6 or n_waves < 5:
        return None
    n_int = int(round(n_waves))
    return {
        "q": f"Water waves of wavelength ${fmt_num(lam)}\\text{{ m}}$ travel across a harbour at ${fmt_num(v)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. How many complete crests pass a stationary buoy in ${fmt_num(t_obs)}\\text{{ s}}$?",
        "a": f"${n_int}$ crests",
        "wrongs": [
            f"${max(1, n_int // 2)}$ crests",
            f"${n_int * 2}$ crests",
            f"${max(1, int(round(lam * t_obs)))}$ crests",
            f"${max(1, int(round(v * t_obs)))}$ crests",
            f"${n_int + 5}$ crests",
            f"${max(1, n_int - 4)}$ crests",
        ],
        "memo": memo(
            f"Given: $\\lambda = {fmt_num(lam)}\\text{{ m}}$, $v = {fmt_num(v)}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, $\\Delta t = {fmt_num(t_obs)}\\text{{ s}}$.",
            "Formulas: $f = \\frac{v}{\\lambda}$ and $N = f\\Delta t$.",
            f"Substitute: $f = \\frac{{{fmt_num(v)}}}{{{fmt_num(lam)}}} = {fmt_num(f)}\\text{{ Hz}}$, $N = ({fmt_num(f)})({fmt_num(t_obs)})$.",
            f"Answer: ${n_int}$ complete crests.",
        ),
    }


@bank.archetype("hard", "Longitudinal Waves and Sound", EVAL)
def hard_echo_moving_or_temp_compare(rng):
    # Comparing echo return times in air vs water for the same distance
    d = rng.choice([340, 510, 680, 850, 1020, 1360, 1700])
    v_air = 340
    v_water = rng.choice([1360, 1530, 1700])
    t_air = 2.0 * d / v_air
    t_water = 2.0 * d / v_water
    diff_t = t_air - t_water
    return {
        "q": f"A sound pulse travels to a reflector ${d}\\text{{ m}}$ away and returns. In air ($v = {v_air}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$) it takes $t_{{\\text{{air}}}}$, while in water ($v = {v_water}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$) over the same round-trip distance it takes $t_{{\\text{{water}}}}$. Calculate the time difference $t_{{\\text{{air}}}} - t_{{\\text{{water}}}}$.",
        "a": fmt_qty(diff_t, "s", dp=2),
        "wrongs": numeric_distractors(
            diff_t, "s", rng,
            extras=[diff_t / 2.0, t_air, t_water, t_air + t_water, diff_t * 2.0],
            dp=2,
        ),
        "memo": memo(
            f"Given: One-way distance $d = {d}\\text{{ m}}$ (round trip $= {2 * d}\\text{{ m}}$), $v_{{\\text{{air}}}} = {v_air}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, $v_{{\\text{{water}}}} = {v_water}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
            "Formula: $t = \\frac{2d}{v}$ for each medium.",
            f"Calculate: $t_{{\\text{{air}}}} = \\frac{{{2 * d}}}{{{v_air}}} = {fmt_num(t_air)}\\text{{ s}}$, $t_{{\\text{{water}}}} = \\frac{{{2 * d}}}{{{v_water}}} = {fmt_num(t_water)}\\text{{ s}}$.",
            f"Answer: $\\Delta t = {fmt_num(t_air)} - {fmt_num(t_water)} = {fmt_num(diff_t)}\\text{{ s}}$.",
        ),
    }


if __name__ == "__main__":
    bank.save()
