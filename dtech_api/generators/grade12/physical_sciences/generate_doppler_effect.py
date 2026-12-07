"""Grade 12 Physical Sciences (Paper 1) — Doppler Effect generator."""

from __future__ import annotations

import json
import math
import os
import random
import time

from _physci_common import (
    V_SOUND_AIR,
    get_target_counts,
    make_adder,
    phys_numeric_distractors,
    run_balanced_builders,
)

TOPIC_LABEL = "Doppler Effect"
SOURCES = ["ambulance siren", "police car siren", "fire engine siren", "train horn", "warning buzzer"]


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 1")

    # ---------------- EASY ----------------
    def b_easy_wave_eq(r: random.Random) -> bool:
        f = r.randint(180, 1200)
        lam = V_SOUND_AIR / f
        ans, wrongs = phys_numeric_distractors(
            lam, unit=r"\text{ m}", decimals=2,
            custom_vals=[f / V_SOUND_AIR, V_SOUND_AIR * f, 2.0 * lam, 0.5 * lam],
        )
        q = (
            f"A stationary {r.choice(SOURCES)} emits sound waves of frequency ${f}\\text{{ Hz}}$ into air where the speed of sound is $340\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. "
            f"Calculate the wavelength of the sound waves."
        )
        exp = f"$v = f\\lambda \\implies \\lambda = \\frac{{340}}{{{f}}} = {lam:.2f}\\text{{ m}}$."
        return add_q("easy", "Wave Speed and Wavelength", q, ans, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_approach_src(r: random.Random) -> bool:
        fs = r.randint(350, 1100)
        vs = r.randint(12, 42)
        fl = (V_SOUND_AIR / (V_SOUND_AIR - vs)) * fs
        fl_recede = (V_SOUND_AIR / (V_SOUND_AIR + vs)) * fs
        fl_wrong_num = ((V_SOUND_AIR + vs) / V_SOUND_AIR) * fs
        diag = {"type": "doppler_wave", "config": {"dir": "right", "hide_hints": True}} if r.random() < 0.45 else None
        ans, wrongs = phys_numeric_distractors(
            fl, unit=r"\text{ Hz}", decimals=2,
            custom_vals=[fl_recede, ((V_SOUND_AIR - vs) / V_SOUND_AIR) * fs, fl_wrong_num, float(fs)],
        )
        q = (
            f"An {r.choice(SOURCES)} emitting sound at ${fs}\\text{{ Hz}}$ moves at ${vs}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ directly towards a stationary listener. "
            f"Take the speed of sound in air as $340\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. Calculate the frequency heard by the listener."
        )
        exp = f"$f_L = \\frac{{v}}{{v - v_s}} f_S = \\frac{{340}}{{340 - {vs}}}({fs}) = {fl:.2f}\\text{{ Hz}}$."
        return add_q("easy", "Moving Source Approaching", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_easy_recede_src(r: random.Random) -> bool:
        fs = r.randint(350, 1100)
        vs = r.randint(12, 42)
        fl = (V_SOUND_AIR / (V_SOUND_AIR + vs)) * fs
        fl_app = (V_SOUND_AIR / (V_SOUND_AIR - vs)) * fs
        diag = {"type": "doppler_wave", "config": {"dir": "right", "hide_hints": True}} if r.random() < 0.45 else None
        ans, wrongs = phys_numeric_distractors(
            fl, unit=r"\text{ Hz}", decimals=2,
            custom_vals=[fl_app, ((V_SOUND_AIR - vs) / V_SOUND_AIR) * fs, ((V_SOUND_AIR + vs) / V_SOUND_AIR) * fs, float(fs)],
        )
        q = (
            f"A {r.choice(SOURCES)} emitting a constant frequency of ${fs}\\text{{ Hz}}$ drives directly away from a stationary observer at ${vs}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. "
            f"Taking $v_{{\\text{{sound}}}} = 340\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, calculate the frequency heard by the observer."
        )
        exp = f"$f_L = \\frac{{v}}{{v + v_s}} f_S = \\frac{{340}}{{340 + {vs}}}({fs}) = {fl:.2f}\\text{{ Hz}}$."
        return add_q("easy", "Moving Source Receding", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_easy_redshift_ultrasound(r: random.Random) -> bool:
        shift = r.choice(["red", "blue"])
        galaxy = r.choice(["Galaxy A", "star system NGC-404", "a distant quasar Q12", "the Andromeda spiral galaxy", "Galaxy M87", "a distant star cluster"])
        diag = {"type": "red_blue_shift", "config": {"shift": shift, "hide_label": True}}
        if shift == "red":
            q = (
                f"The absorption spectrum of {galaxy} is compared with a stationary laboratory reference spectrum as shown. "
                f"What does the shift of the spectral lines toward the red end indicate about {galaxy}?"
            )
            ans = "It is moving away from Earth and the observed wavelength has increased."
            wrongs = [
                "It is moving towards Earth and the observed frequency has increased.",
                "It is moving away from Earth and the observed wavelength has decreased.",
                "It is stationary relative to Earth and emitting cooler light.",
                "It is moving towards Earth and the observed wavelength has increased.",
                "Its speed of light in vacuum has decreased below $3.0 \\times 10^8\\text{ m}\\cdot\\text{s}^{-1}$.",
            ]
            exp = "Redshift means observed wavelengths are longer (lower frequency), indicating the astronomical source is receding from Earth."
        else:
            q = (
                f"The absorption spectrum of {galaxy} is compared with a stationary laboratory reference spectrum as shown. "
                f"What does the shift of the spectral lines toward the blue end indicate about {galaxy}?"
            )
            ans = "It is moving towards Earth and the observed frequency has increased."
            wrongs = [
                "It is moving away from Earth and the observed wavelength has increased.",
                "It is moving towards Earth and the observed wavelength has increased.",
                "It is moving away from Earth and the observed frequency has decreased.",
                "It is stationary and absorbing only ultraviolet radiation.",
                "Its speed exceeds the speed of sound in air.",
            ]
            exp = "Blueshift means observed wavelengths are shorter (higher frequency), indicating the astronomical source is approaching Earth."
        return add_q("easy", "Redshift and Blueshift", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    # ---------------- MEDIUM ----------------
    def b_med_solve_vs(r: random.Random) -> bool:
        fs = r.randint(400, 1000)
        vs = round(r.uniform(14.0, 44.0), 1)
        approach = r.random() < 0.5
        if approach:
            fl = round((V_SOUND_AIR / (V_SOUND_AIR - vs)) * fs, 2)
            vs_calc = V_SOUND_AIR * (1.0 - fs / fl)
            wrong1 = V_SOUND_AIR * (fl / fs - 1.0)
            q_dir = "towards"
            formula_txt = r"f_L = \frac{v}{v - v_s} f_S"
        else:
            fl = round((V_SOUND_AIR / (V_SOUND_AIR + vs)) * fs, 2)
            vs_calc = V_SOUND_AIR * (fs / fl - 1.0)
            wrong1 = V_SOUND_AIR * (1.0 - fl / fs)
            q_dir = "away from"
            formula_txt = r"f_L = \frac{v}{v + v_s} f_S"
        use_kmh = r.random() < 0.35
        if use_kmh:
            ans_val = vs_calc * 3.6
            unit = r"\text{ km}\cdot\text{h}^{-1}"
            custom = [vs_calc, abs(wrong1) * 3.6, vs_calc / 3.6, ans_val * 0.5]
        else:
            ans_val = vs_calc
            unit = r"\text{ m}\cdot\text{s}^{-1}"
            custom = [abs(wrong1), vs_calc * 3.6, vs_calc * 0.5, vs_calc * 2.0]
        ans, wrongs = phys_numeric_distractors(ans_val, unit=unit, decimals=2, custom_vals=custom)
        q = (
            f"A {r.choice(SOURCES)} emits sound of frequency ${fs}\\text{{ Hz}}$ as it travels {q_dir} a stationary listener. "
            f"The listener detects a frequency of ${fl:.2f}\\text{{ Hz}}$. Taking the speed of sound as $340\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, "
            f"calculate the speed of the source in {'km·h⁻¹' if use_kmh else 'm·s⁻¹'}."
        )
        exp = f"Using ${formula_txt}$ with $v = 340\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, $v_s = {vs_calc:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}${f' $= {ans_val:.2f}\\text{{ km}}\\cdot\\text{{h}}^{{-1}}$' if use_kmh else ''}."
        return add_q("medium", "Solving for Source Speed", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_moving_listener(r: random.Random) -> bool:
        fs = r.randint(420, 980)
        vl = round(r.uniform(10.0, 36.0), 1)
        approach = r.random() < 0.55
        if approach:
            fl = ((V_SOUND_AIR + vl) / V_SOUND_AIR) * fs
            wrong_src_formula = (V_SOUND_AIR / (V_SOUND_AIR - vl)) * fs
            opp = ((V_SOUND_AIR - vl) / V_SOUND_AIR) * fs
            desc = "runs directly towards"
        else:
            fl = ((V_SOUND_AIR - vl) / V_SOUND_AIR) * fs
            wrong_src_formula = (V_SOUND_AIR / (V_SOUND_AIR + vl)) * fs
            opp = ((V_SOUND_AIR + vl) / V_SOUND_AIR) * fs
            desc = "moves directly away from"
        ans, wrongs = phys_numeric_distractors(
            fl, unit=r"\text{ Hz}", decimals=2,
            custom_vals=[wrong_src_formula, opp, float(fs), fl * 1.1],
        )
        q = (
            f"A cyclist travelling at ${vl:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ {desc} a stationary {r.choice(SOURCES)} emitting a ${fs}\\text{{ Hz}}$ sound. "
            f"If the speed of sound in air is $340\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, calculate the frequency heard by the cyclist."
        )
        exp = f"$f_L = \\frac{{v {'+' if approach else '-'} v_L}}{{v}} f_S = \\frac{{340 {'+' if approach else '-'} {vl:.1f}}}{{340}}({fs}) = {fl:.2f}\\text{{ Hz}}$."
        return add_q("medium", "Moving Listener Doppler Formula", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_wavelength_shift(r: random.Random) -> bool:
        fs = r.randint(360, 880)
        vs = r.randint(18, 48)
        in_front = r.random() < 0.55
        fl = (V_SOUND_AIR / (V_SOUND_AIR - vs if in_front else V_SOUND_AIR + vs)) * fs
        lam_obs = V_SOUND_AIR / fl
        lam_true = V_SOUND_AIR / fs
        lam_opp = (V_SOUND_AIR + vs if in_front else V_SOUND_AIR - vs) / fs
        diag = {"type": "doppler_wave", "config": {"dir": "right", "hide_hints": True}} if r.random() < 0.4 else None
        ans, wrongs = phys_numeric_distractors(
            lam_obs, unit=r"\text{ m}", decimals=3,
            custom_vals=[lam_true, lam_opp, (V_SOUND_AIR - vs) / (fs * 2.0), fl / V_SOUND_AIR],
        )
        pos_txt = "directly ahead of" if in_front else "directly behind"
        q = (
            f"A {r.choice(SOURCES)} emits sound at ${fs}\\text{{ Hz}}$ while moving at ${vs}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ along a straight road. "
            f"Taking $v_{{\\text{{sound}}}} = 340\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, calculate the observed wavelength of the sound waves {pos_txt} the moving source."
        )
        exp = f"$\\lambda_{{\\text{{obs}}}} = \\frac{{v {'-' if in_front else '+'} v_s}}{{f_S}} = \\frac{{340 {'-' if in_front else '+'} {vs}}}{{{fs}}} = {lam_obs:.3f}\\text{{ m}}$."
        return add_q("medium", "Observed Wavelength Change", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_solve_fs(r: random.Random) -> bool:
        vs = r.randint(15, 42)
        fl = round(r.uniform(450.0, 1250.0), 1)
        approach = r.random() < 0.5
        if approach:
            fs = fl * (V_SOUND_AIR - vs) / V_SOUND_AIR
            wrong_opp = fl * (V_SOUND_AIR + vs) / V_SOUND_AIR
            wrong_div = fl * V_SOUND_AIR / (V_SOUND_AIR - vs)
        else:
            fs = fl * (V_SOUND_AIR + vs) / V_SOUND_AIR
            wrong_opp = fl * (V_SOUND_AIR - vs) / V_SOUND_AIR
            wrong_div = fl * V_SOUND_AIR / (V_SOUND_AIR + vs)
        ans, wrongs = phys_numeric_distractors(
            fs, unit=r"\text{ Hz}", decimals=2,
            custom_vals=[wrong_opp, wrong_div, fl, fs * 0.5],
        )
        q = (
            f"A {r.choice(SOURCES)} moves {'towards' if approach else 'away from'} a stationary observer at ${vs}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. "
            f"The observer records a frequency of ${fl:.1f}\\text{{ Hz}}$. Taking $v_{{\\text{{sound}}}} = 340\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, "
            f"calculate the actual frequency emitted by the siren."
        )
        exp = f"$f_S = f_L \\frac{{v {'-' if approach else '+'} v_s}}{{v}} = ({fl:.1f})\\frac{{340 {'-' if approach else '+'} {vs}}}{{340}} = {fs:.2f}\\text{{ Hz}}$."
        return add_q("medium", "Solving for Source Frequency", q, ans, wrongs, exp, "Routine Procedures")

    # ---------------- HARD ----------------
    def b_hard_passby_ratio(r: random.Random) -> bool:
        fs = r.randint(420, 960)
        vs = round(r.uniform(16.0, 42.0), 1)
        f_app = round((V_SOUND_AIR / (V_SOUND_AIR - vs)) * fs, 1)
        f_rec = round((V_SOUND_AIR / (V_SOUND_AIR + vs)) * fs, 1)
        vs_calc = V_SOUND_AIR * (f_app - f_rec) / (f_app + f_rec)
        fs_calc = (2.0 * f_app * f_rec) / (f_app + f_rec)
        if r.random() < 0.5:
            ans, wrongs = phys_numeric_distractors(
                vs_calc, unit=r"\text{ m}\cdot\text{s}^{-1}", decimals=2,
                custom_vals=[V_SOUND_AIR * (f_app - f_rec) / f_app, V_SOUND_AIR * (f_app + f_rec) / (f_app - f_rec) * 0.05, vs_calc * 2.0, vs_calc * 0.5],
            )
            q = (
                f"A {r.choice(SOURCES)} passes a stationary pedestrian at constant speed. The pedestrian hears ${f_app:.1f}\\text{{ Hz}}$ as the vehicle approaches "
                f"and ${f_rec:.1f}\\text{{ Hz}}$ after it passes. Taking $v_{{\\text{{sound}}}} = 340\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, calculate the speed of the vehicle."
            )
            exp = (
                f"$\\frac{{f_{{\\text{{app}}}}}}{{f_{{\\text{{rec}}}}}} = \\frac{{v + v_s}}{{v - v_s}} \\implies v_s = v\\frac{{f_{{\\text{{app}}}} - f_{{\\text{{rec}}}}}}{{f_{{\\text{{app}}}} + f_{{\\text{{rec}}}}}} = {vs_calc:.2f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$."
            )
        else:
            ans, wrongs = phys_numeric_distractors(
                fs_calc, unit=r"\text{ Hz}", decimals=2,
                custom_vals=[0.5 * (f_app + f_rec), math.sqrt(f_app * f_rec), f_app - f_rec, fs_calc * 0.5],
            )
            q = (
                f"A stationary observer records a frequency of ${f_app:.1f}\\text{{ Hz}}$ as an ambulance approaches at constant speed and ${f_rec:.1f}\\text{{ Hz}}$ as it recedes. "
                f"Calculate the true frequency emitted by the ambulance siren."
            )
            exp = (
                f"Since $\\frac{{1}}{{f_{{\\text{{app}}}}}} + \\frac{{1}}{{f_{{\\text{{rec}}}}}} = \\frac{{2}}{{f_S}}$, "
                f"$f_S = \\frac{{2 f_{{\\text{{app}}}} f_{{\\text{{rec}}}}}}{{f_{{\\text{{app}}}} + f_{{\\text{{rec}}}}}} = {fs_calc:.2f}\\text{{ Hz}}$."
            )
        return add_q("hard", "Pass-By Frequency Pair Analysis", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_freq_diff(r: random.Random) -> bool:
        fs = r.randint(450, 950)
        vs = r.randint(15, 45)
        f_app = (V_SOUND_AIR / (V_SOUND_AIR - vs)) * fs
        f_rec = (V_SOUND_AIR / (V_SOUND_AIR + vs)) * fs
        df = f_app - f_rec
        ans, wrongs = phys_numeric_distractors(
            df, unit=r"\text{ Hz}", decimals=2,
            custom_vals=[f_app - fs, fs - f_rec, f_app, f_rec, 2.0 * (f_app - fs)],
        )
        q = (
            f"A train sounding a ${fs}\\text{{ Hz}}$ horn passes a stationary railway crossing at ${vs}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. "
            f"Taking $v_{{\\text{{sound}}}} = 340\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, calculate the total change in observed frequency as the train passes from approaching to receding."
        )
        exp = f"$f_{{\\text{{app}}}} = {f_app:.2f}\\text{{ Hz}}$, $f_{{\\text{{rec}}}} = {f_rec:.2f}\\text{{ Hz}}$, so $\\Delta f = {f_app:.2f} - {f_rec:.2f} = {df:.2f}\\text{{ Hz}}$."
        return add_q("hard", "Pass-By Frequency Drop", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_both_moving(r: random.Random) -> bool:
        fs = r.randint(400, 900)
        vs = r.randint(14, 34)
        vl = r.randint(8, 26)
        same_approach = r.random() < 0.55
        if same_approach:
            fl = ((V_SOUND_AIR + vl) / (V_SOUND_AIR - vs)) * fs
            wrong_opp = ((V_SOUND_AIR - vl) / (V_SOUND_AIR + vs)) * fs
            desc = "Two vehicles travel towards each other along a straight highway."
            q_det = f"Car A moves at ${vs}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ while sounding a ${fs}\\text{{ Hz}}$ horn, and Car B approaches at ${vl}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$."
        else:
            fl = ((V_SOUND_AIR - vl) / (V_SOUND_AIR + vs)) * fs
            wrong_opp = ((V_SOUND_AIR + vl) / (V_SOUND_AIR - vs)) * fs
            desc = "Two vehicles move directly away from each other after passing."
            q_det = f"Car A moves away at ${vs}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ sounding a ${fs}\\text{{ Hz}}$ horn, while Car B moves away in the opposite direction at ${vl}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$."
        ans, wrongs = phys_numeric_distractors(
            fl, unit=r"\text{ Hz}", decimals=2,
            custom_vals=[wrong_opp, (V_SOUND_AIR / (V_SOUND_AIR - vs)) * fs, ((V_SOUND_AIR + vl) / V_SOUND_AIR) * fs],
        )
        q = f"{desc} {q_det} Taking $v_{{\\text{{sound}}}} = 340\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, calculate the frequency heard by the driver of Car B."
        exp = f"$f_L = \\frac{{v {'+' if same_approach else '-'} v_L}}{{v {'-' if same_approach else '+'} v_S}} f_S = {fl:.2f}\\text{{ Hz}}$."
        return add_q("hard", "Moving Source and Moving Listener", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_sound_speed(r: random.Random) -> bool:
        v_med = r.choice([326, 331, 334, 343, 348, 352, 1480, 1500, 1520])
        fs = r.randint(500, 1200)
        vs = r.randint(15, 38) if v_med < 500 else r.randint(25, 65)
        f_app = round((v_med / (v_med - vs)) * fs, 2)
        v_calc = (f_app * vs) / (f_app - fs)
        ans, wrongs = phys_numeric_distractors(
            v_calc, unit=r"\text{ m}\cdot\text{s}^{-1}", decimals=1,
            custom_vals=[v_calc * 0.5, (fs * vs) / (f_app - fs), 340.0, (f_app * vs) / (f_app + fs)],
        )
        medium = "cold air" if v_med < 340 else ("warm air" if v_med < 500 else "seawater")
        q = (
            f"A source emitting sound at ${fs}\\text{{ Hz}}$ moves through {medium} at ${vs}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$ directly towards a stationary detector. "
            f"If the detector measures a frequency of ${f_app:.2f}\\text{{ Hz}}$, calculate the speed of sound in this medium."
        )
        exp = f"$f_L(v - v_s) = f_S v \\implies v = \\frac{{f_L v_s}}{{f_L - f_S}} = {v_calc:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$."
        return add_q("hard", "Determining Speed of Sound", q, ans, wrongs, exp, "Higher-Order Reasoning")

    builders = {
        "easy": [b_easy_wave_eq, b_easy_approach_src, b_easy_recede_src, b_easy_redshift_ultrasound],
        "medium": [b_med_solve_vs, b_med_moving_listener, b_med_wavelength_shift, b_med_solve_fs],
        "hard": [b_hard_passby_ratio, b_hard_freq_diff, b_hard_both_moving, b_hard_sound_speed],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../paper1_doppler_effect.json"))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
