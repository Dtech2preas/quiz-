"""CAPS Grade 12 Technical Sciences — Paper 1: Electromagnetism, Faraday's Law, Transformers & AC."""

from __future__ import annotations

import json
import math
import os
import random
import sys
from typing import Any, Dict, List

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from _techsci_common import (  # noqa: E402
    expr_distractors,
    fmt_num,
    get_target_counts,
    make_adder,
    numeric_distractors,
    run_balanced_builders,
    sci_distractors,
)


def generate() -> List[Dict[str, Any]]:
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions: List[Dict[str, Any]] = []
    seen_texts: set = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}

    add_q = make_adder(
        questions, seen_texts, counts, targets, "Electromagnetism", "Paper 1"
    )

    # ---------------- EASY ----------------
    def b_easy_magnetic_flux(r: random.Random) -> bool:
        b_t = round(r.uniform(0.15, 2.40), 2)
        area_cm2 = r.randint(25, 480)
        area_m2 = area_cm2 * 1e-4
        ang = r.choice([0, 25, 30, 35, 45, 60])
        flux = b_t * area_m2 * math.cos(math.radians(ang))
        corr, wrongs = sci_distractors(
            flux,
            unit="\\text{ Wb}",
            decimals=2,
            custom_vals=[b_t * area_cm2 * math.cos(math.radians(ang)), b_t * area_m2 * math.sin(math.radians(ang if ang else 30)), flux * 0.5],
        )
        return add_q(
            "easy",
            "Magnetic Flux",
            f"A flat coil of cross-sectional area ${area_cm2}\\text{{ cm}}^2$ sits in a uniform magnetic field of $B = {fmt_num(b_t, 2)}$ T such that the normal to the coil makes an angle of ${ang}^\\circ$ with the field lines. Calculate the magnetic flux $\\Phi$ through the coil.",
            corr,
            wrongs,
            f"$\\Phi = BA\\cos\\theta = {fmt_num(b_t, 2)} \\times ({area_cm2} \\times 10^{{-4}}) \\times \\cos({ang}^\\circ) = {corr}$.",
            "Routine Procedures",
        )

    def b_easy_ideal_transformer_v(r: random.Random) -> bool:
        vp = r.choice([110, 120, 220, 230, 240, 400, 1100])
        np_t = r.randrange(200, 2400, 100)
        ns_t = r.randrange(50, 1200, 50)
        if np_t == ns_t:
            ns_t += 100
        vs = round(vp * (ns_t / np_t), 2)
        wrong_flip = round(vp * (np_t / ns_t), 2)
        corr, wrongs = numeric_distractors(
            vs,
            decimals=2,
            unit="V",
            custom_vals=[wrong_flip, round(vs * 2.0, 2), round(vs / 2.0, 2)],
            allow_negative=False,
        )
        t_type = "step_up" if ns_t > np_t else "step_down"
        diag = {
            "type": "transformer_circuit",
            "config": {
                "type": t_type,
                "vp": vp,
                "vs": "?",
                "np": np_t,
                "ns": ns_t,
                "title": "Ideal Transformer Circuit",
            },
        }
        return add_q(
            "easy",
            "Ideal Transformers",
            f"An ideal transformer has $N_p = {np_t}$ primary turns and $N_s = {ns_t}$ secondary turns. If the primary AC voltage is $V_p = {vp}$ V, calculate the secondary voltage $V_s$ (to 2 d.p.).",
            corr,
            wrongs,
            f"$\\dfrac{{V_s}}{{V_p}} = \\dfrac{{N_s}}{{N_p}} \\implies V_s = {vp} \\times \\dfrac{{{ns_t}}}{{{np_t}}} = {corr}$.",
            "Routine Procedures",
            diagram=diag,
        )

    def b_easy_ac_vrms(r: random.Random) -> bool:
        vmax = r.randint(60, 420)
        vrms = round(vmax / math.sqrt(2.0), 2)
        wrong_mul = round(vmax * math.sqrt(2.0), 2)
        corr, wrongs = numeric_distractors(
            vrms,
            decimals=2,
            unit="V",
            custom_vals=[wrong_mul, round(vmax / 2.0, 2), float(vmax)],
            allow_negative=False,
        )
        diag = {
            "type": "ac_wave_graph",
            "config": {
                "vmax": vmax,
                "show_rms": False,
                "title": "AC Generator Voltage Waveform",
            },
        }
        return add_q(
            "easy",
            "Alternating Current (RMS)",
            f"An AC generator produces a sinusoidal voltage with peak value $V_{{\\max}} = {vmax}$ V. Calculate the root-mean-square voltage $V_{{\\text{{rms}}}}$ (to 2 d.p.).",
            corr,
            wrongs,
            f"$V_{{\\text{{rms}}}} = \\dfrac{{V_{{\\max}}}}{{\\sqrt{{2}}}} = \\dfrac{{{vmax}}}{{\\sqrt{{2}}}} = {corr}$.",
            "Knowledge",
            diagram=diag,
        )

    def b_easy_generator_motor_type(r: random.Random) -> bool:
        is_dc = r.random() < 0.5
        freq_hz = r.choice([25, 40, 50, 60, 100])
        if is_dc:
            ans = "Split-ring commutator producing DC output"
            q_txt = f"Examine the generator armature rotating at {freq_hz} Hz fitted with a split-ring commutator. What component and output type does this produce?"
            exp = "A split-ring commutator reverses coil connections every half-turn, producing direct current (DC)."
        else:
            ans = "Slip rings producing alternating AC output"
            q_txt = f"An armature rotating at {freq_hz} Hz is connected to carbon brushes via continuous slip rings. What component and output type does this represent?"
            exp = "Continuous slip rings preserve alternating polarity each half-cycle, producing alternating current (AC)."
        cands = [
            "Split-ring commutator producing DC output",
            "Slip rings producing alternating AC output",
            "Step-up iron core doubling input frequency",
            "Diode bridge converting torque into heat",
            "Carbon stator eliminating flux changes",
            "Electrolytic bath storing chemical energy",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        diag = {
            "type": "generator_motor",
            "config": {
                "type": "dc" if is_dc else "ac",
                "show_rotation": True,
                "loop_label": "ABCD",
                "title": "Rotating Armature Coil Assembly",
            },
        }
        return add_q(
            "easy",
            "AC & DC Generators",
            q_txt,
            corr,
            wrongs,
            exp,
            "Knowledge",
            diagram=diag,
        )

    # ---------------- MEDIUM ----------------
    def b_med_faraday_emf(r: random.Random) -> bool:
        turns = r.randint(50, 650)
        area_cm2 = r.randint(30, 320)
        b1 = round(r.uniform(0.1, 0.5), 2)
        b2 = round(b1 + r.uniform(0.3, 1.8), 2)
        dt = round(r.uniform(0.02, 0.35), 2)
        dphi = (b2 - b1) * (area_cm2 * 1e-4)
        emf = round((turns * dphi) / dt, 2)
        corr, wrongs = numeric_distractors(
            emf,
            decimals=2,
            unit="V",
            custom_vals=[round(emf / turns, 3), round((turns * dphi) * dt, 2), round(emf * 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Faraday's Law of Induction",
            f"A coil of ${turns}$ turns and area ${area_cm2}\\text{{ cm}}^2$ sits perpendicular to a magnetic field that increases uniformly from ${fmt_num(b1, 2)}$ T to ${fmt_num(b2, 2)}$ T in ${fmt_num(dt, 2)}$ s. Calculate the magnitude of the induced EMF (to 2 d.p.).",
            corr,
            wrongs,
            f"$\\Delta\\Phi = ({fmt_num(b2-b1, 2)})({area_cm2}\\times 10^{{-4}}) = {dphi:.5f}$ Wb. $|\\varepsilon| = N|\\Delta\\Phi|/\\Delta t = {corr}$.",
            "Routine Procedures",
        )

    def b_med_transformer_current(r: random.Random) -> bool:
        vp = r.choice([220, 230, 240, 400, 1100, 2200])
        np_t = r.randrange(300, 2400, 100)
        ns_t = r.randrange(40, 600, 20)
        i_s = round(r.uniform(1.5, 16.0), 2)
        i_p = round(i_s * (ns_t / np_t), 2)
        wrong_flip = round(i_s * (np_t / ns_t), 2)
        corr, wrongs = numeric_distractors(
            i_p,
            decimals=2,
            unit="A",
            custom_vals=[wrong_flip, round(i_p * 2.0, 2), round(i_p / 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Transformer Current & Power",
            f"An ideal transformer supplied at ${vp}$ V has $N_p = {np_t}$ primary turns and $N_s = {ns_t}$ secondary turns. If the secondary load draws ${fmt_num(i_s, 2)}$ A, calculate the primary current $I_p$ (to 2 d.p.).",
            corr,
            wrongs,
            f"For an ideal transformer, $I_p/I_s = N_s/N_p \\implies I_p = {fmt_num(i_s, 2)} \\times \\frac{{{ns_t}}}{{{np_t}}} = {corr}$.",
            "Routine Procedures",
        )

    def b_med_ac_average_power(r: random.Random) -> bool:
        vmax = r.randint(120, 360)
        imax = round(r.uniform(2.0, 14.0), 1)
        p_avg = round((vmax * imax) / 2.0, 1)
        wrong_peak = round(vmax * imax, 1)
        wrong_sqrt2 = round((vmax * imax) / math.sqrt(2.0), 1)
        corr, wrongs = numeric_distractors(
            p_avg,
            decimals=1,
            unit="W",
            custom_vals=[wrong_peak, wrong_sqrt2, round(p_avg / 2.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "AC Power",
            f"A resistive AC heater receives a peak voltage of $V_{{\\max}} = {vmax}$ V and a peak current of $I_{{\\max}} = {fmt_num(imax, 1)}$ A. Calculate the average power dissipated (to 1 d.p.).",
            corr,
            wrongs,
            f"$P_{{\\text{{avg}}}} = V_{{\\text{{rms}}}} I_{{\\text{{rms}}}} = \\frac{{V_{{\\max}}}}{{\\sqrt{{2}}}}\\cdot\\frac{{I_{{\\max}}}}{{\\sqrt{{2}}}} = \\frac{{V_{{\\max}} I_{{\\max}}}}{{2}} = {corr}$.",
            "Complex Procedures",
        )

    def b_med_ac_frequency_period(r: random.Random) -> bool:
        t_ms = r.choice([8, 10, 12.5, 16, 20, 25, 40, 50])
        freq = round(1000.0 / t_ms, 1)
        corr, wrongs = numeric_distractors(
            freq,
            decimals=1,
            unit="Hz",
            custom_vals=[round(1.0 / t_ms, 3), round(freq * 2.0, 1), round(freq / 2.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "AC Waveforms",
            f"An oscilloscope displays an AC generator signal with a period of $T = {t_ms}$ ms. Calculate the frequency of the alternating current (to 1 d.p.).",
            corr,
            wrongs,
            f"$f = 1/T = 1 / ({t_ms} \\times 10^{{-3}}) = {corr}$.",
            "Knowledge",
        )

    # ---------------- HARD ----------------
    def b_hard_transformer_efficiency(r: random.Random) -> bool:
        vp = r.choice([220, 230, 240, 400])
        vs = r.choice([12, 24, 36, 48])
        i_s = round(r.uniform(3.0, 15.0), 1)
        eff = r.randint(78, 95)
        p_out = vs * i_s
        p_in = p_out / (eff / 100.0)
        i_p = round(p_in / vp, 2)
        wrong_ideal = round(p_out / vp, 2)
        corr, wrongs = numeric_distractors(
            i_p,
            decimals=2,
            unit="A",
            custom_vals=[wrong_ideal, round((p_out * (eff / 100.0)) / vp, 2), round(i_p * 2.0, 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Non-Ideal Transformers",
            f"A step-down transformer steps ${vp}$ V down to ${vs}$ V at ${eff}\\%$ efficiency while delivering ${fmt_num(i_s, 1)}$ A to a secondary load. Calculate the primary input current $I_p$ (to 2 d.p.).",
            corr,
            wrongs,
            f"$P_{{\\text{{out}}}} = {vs} \\times {fmt_num(i_s, 1)} = {fmt_num(p_out, 1)}$ W. $P_{{\\text{{in}}}} = P_{{\\text{{out}}}}/({eff}/100) = {fmt_num(p_in, 1)}$ W, so $I_p = P_{{\\text{{in}}}}/{vp} = {corr}$.",
            "Problem Solving",
        )

    def b_hard_faraday_solve_time(r: random.Random) -> bool:
        turns = r.randint(80, 500)
        area_cm2 = r.randint(40, 250)
        db = round(r.uniform(0.4, 2.0), 2)
        dt_true = round(r.uniform(0.05, 0.45), 2)
        emf_target = round((turns * db * area_cm2 * 1e-4) / dt_true, 2)
        dt_calc = round((turns * db * area_cm2 * 1e-4) / emf_target, 3)
        corr, wrongs = numeric_distractors(
            dt_calc,
            decimals=3,
            unit="s",
            custom_vals=[round(dt_calc * 10.0, 3), round(dt_calc * 2.0, 3), round(dt_calc / 2.0, 3)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Faraday's Law of Induction",
            f"A {turns}-turn coil of area ${area_cm2}\\text{{ cm}}^2$ is perpendicular to a magnetic field that collapses by $\\Delta B = {fmt_num(db, 2)}$ T, inducing an average EMF of ${fmt_num(emf_target, 2)}$ V. Calculate the collapse time interval $\\Delta t$ (to 3 d.p.).",
            corr,
            wrongs,
            f"$\\Delta t = \\dfrac{{N \\cdot \\Delta B \\cdot A}}{{|\\varepsilon|}} = {corr}$.",
            "Complex Procedures",
        )

    def b_hard_ac_rms_power_resistor(r: random.Random) -> bool:
        vmax = r.randint(150, 340)
        res = r.randint(12, 85)
        vrms = vmax / math.sqrt(2.0)
        p_avg = round((vrms * vrms) / res, 1)
        wrong_vmax = round((vmax * vmax) / res, 1)
        corr, wrongs = numeric_distractors(
            p_avg,
            decimals=1,
            unit="W",
            custom_vals=[wrong_vmax, round(p_avg / 2.0, 1), round(p_avg * 1.5, 1)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "AC Power & Resistance",
            f"An AC voltage of peak value $V_{{\\max}} = {vmax}$ V is applied across a ${res}\\,\\Omega$ heating element. Calculate the average power dissipated by the element (to 1 d.p.).",
            corr,
            wrongs,
            f"$P_{{\\text{{avg}}}} = \\dfrac{{V_{{\\text{{rms}}}}^2}}{{R}} = \\dfrac{{V_{{\\max}}^2}}{{2R}} = \\dfrac{{{vmax}^2}}{{2({res})}} = {corr}$.",
            "Complex Procedures",
        )

    builders = {
        "easy": [b_easy_magnetic_flux, b_easy_ideal_transformer_v, b_easy_ac_vrms, b_easy_generator_motor_type],
        "medium": [b_med_faraday_emf, b_med_transformer_current, b_med_ac_average_power, b_med_ac_frequency_period],
        "hard": [b_hard_transformer_efficiency, b_hard_faraday_solve_time, b_hard_ac_rms_power_resistor],
    }

    run_balanced_builders(builders, targets, counts, rng)
    return questions


def main() -> None:
    qs = generate()
    out_file = os.path.join(_HERE, "paper1_electromagnetism.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(qs)} Tech Sci Electromagnetism questions -> {out_file}")


if __name__ == "__main__":
    main()
