"""CAPS Grade 12 Technical Sciences — Paper 1: Waves, Sound, Optics (Snell's Law, TIR, Lenses) & EM Radiation."""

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
    C_LIGHT,
    H_PLANCK,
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
        questions, seen_texts, counts, targets, "Waves, Sound & Light", "Paper 1"
    )

    # ---------------- EASY ----------------
    def b_easy_wave_equation(r: random.Random) -> bool:
        freq = r.randint(25, 1800)
        wl = round(r.uniform(0.15, 4.5), 2)
        speed = round(freq * wl, 1)
        corr, wrongs = numeric_distractors(
            speed,
            decimals=1,
            unit="m/s",
            custom_vals=[round(freq / wl, 1), round(wl / freq, 3), round(speed * 2.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Wave Speed & Frequency",
            f"A mechanical wave of frequency ${freq}$ Hz has a wavelength of ${fmt_num(wl, 2)}$ m. Calculate its speed (to 1 d.p.).",
            corr,
            wrongs,
            f"$v = f\\lambda = {freq} \\times {fmt_num(wl, 2)} = {corr}$.",
            "Knowledge",
        )

    def b_easy_echo_sonar(r: random.Random) -> bool:
        speed = r.choice([340, 343, 1480, 1500, 5100])
        medium = {340: "air", 343: "air", 1480: "water", 1500: "seawater", 5100: "steel rail"}[speed]
        time_s = round(r.uniform(0.12, 2.8), 2)
        dist = round((speed * time_s) / 2.0, 1)
        wrong_no2 = round(speed * time_s, 1)
        corr, wrongs = numeric_distractors(
            dist,
            decimals=1,
            unit="m",
            custom_vals=[wrong_no2, round(dist / 2.0, 1), round(dist + 25.0, 1)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Echo & Ultrasonic Testing",
            f"An ultrasonic pulse travelling through {medium} ($v = {speed}$ m/s) reflects off a boundary and returns after ${fmt_num(time_s, 2)}$ s. Calculate the distance to the reflecting boundary.",
            corr,
            wrongs,
            f"Echo travels twice the distance: $d = \\dfrac{{vt}}{{2}} = \\dfrac{{{speed} \\times {fmt_num(time_s, 2)}}}{{2}} = {corr}$.",
            "Routine Procedures",
        )

    def b_easy_refractive_index(r: random.Random) -> bool:
        n_idx = round(r.uniform(1.31, 2.45), 2)
        v = C_LIGHT / n_idx
        corr, wrongs = sci_distractors(
            v,
            unit="\\text{ m/s}",
            decimals=2,
            custom_vals=[C_LIGHT * n_idx, C_LIGHT / (n_idx * 2.0), C_LIGHT],
        )
        return add_q(
            "easy",
            "Refraction & Wave Speed",
            f"Light travels from vacuum ($c = 3.0 \\times 10^8$ m/s) into glass of refractive index $n = {fmt_num(n_idx, 2)}$. Calculate the speed of light inside the glass.",
            corr,
            wrongs,
            f"$v = \\dfrac{{c}}{{n}} = \\dfrac{{3.0 \\times 10^8}}{{{fmt_num(n_idx, 2)}}} =$ {corr}.",
            "Knowledge",
        )

    def b_easy_convex_lens_image(r: random.Random) -> bool:
        cases = [
            ("beyond_2F", "beyond 2F", "Real, inverted and diminished"),
            ("at_2F", "at 2F", "Real, inverted and same size"),
            ("between_F_and_2F", "between F and 2F", "Real, inverted and magnified"),
            ("inside_F", "between the lens and F", "Virtual, upright and magnified"),
        ]
        pos_key, pos_txt, ans = r.choice(cases)
        f_cm = r.randint(5, 85)
        obj_h_mm = round(r.uniform(1.5, 25.0), 1)
        all_opts = [
            "Real, inverted and diminished",
            "Real, inverted and same size",
            "Real, inverted and magnified",
            "Virtual, upright and magnified",
            "Virtual, inverted and diminished",
            "Real, upright and magnified",
            "Virtual, upright and diminished",
        ]
        corr, wrongs = expr_distractors(ans, all_opts)
        diag = {
            "type": "lens_ray_diagram",
            "config": {
                "lens_type": "convex",
                "object_pos": pos_key,
                "show_image": False,
                "title": f"Convex Lens (f = {f_cm} cm)",
            },
        }
        return add_q(
            "easy",
            "Thin Lenses & Optics",
            f"An object of height ${fmt_num(obj_h_mm, 1)}$ mm is placed {pos_txt} of a converging convex lens of focal length $f = {f_cm}$ cm. Describe the image formed.",
            corr,
            wrongs,
            f"For an object placed {pos_txt} from a convex lens, ray tracing gives an image that is: {corr}.",
            "Knowledge",
            diagram=diag,
        )

    def b_easy_wave_period_freq(r: random.Random) -> bool:
        freq = round(r.uniform(12.0, 2400.0), 1)
        period_ms = round((1.0 / freq) * 1000.0, 3)
        corr, wrongs = numeric_distractors(
            period_ms,
            decimals=3,
            unit="ms",
            custom_vals=[round(1.0 / freq, 4), round(period_ms * 2.0, 3), round(period_ms * 0.5, 3)],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Wave Period & Frequency",
            f"An ultrasonic transducer vibrates at a frequency of ${fmt_num(freq, 1)}$ Hz. Calculate its period in milliseconds (to 3 d.p.).",
            corr,
            wrongs,
            f"$T = 1/f = 1/{fmt_num(freq, 1)} = {corr}$.",
            "Knowledge",
        )

    # ---------------- MEDIUM ----------------
    def b_med_snells_law(r: random.Random) -> bool:
        n1 = 1.00
        n2 = round(r.uniform(1.22, 2.42), 3)
        theta1 = r.randint(18, 76)
        sin2 = (n1 * math.sin(math.radians(theta1))) / n2
        theta2 = round(math.degrees(math.asin(sin2)), 1)
        corr, wrongs = numeric_distractors(
            theta2,
            decimals=1,
            unit="°",
            custom_vals=[round(theta1 / n2, 1), round(90.0 - theta2, 1), round(theta2 * 1.4, 1)],
            allow_negative=False,
        )
        diag = {
            "type": "snell_refraction",
            "config": {
                "medium1": "Air (n₁ = 1.00)",
                "medium2": f"Optical glass (n₂ = {fmt_num(n2, 3)})",
                "n1": "1.00",
                "n2": fmt_num(n2, 3),
                "theta1": f"{theta1}°",
                "theta2": "θ₂",
                "mode": "refraction",
                "title": "Refraction at Air-Medium Boundary",
            },
        }
        return add_q(
            "medium",
            "Snell's Law",
            f"A laser ray passes from air ($n_1 = 1.00$) into optical glass ($n_2 = {fmt_num(n2, 3)}$) at an angle of incidence $\\theta_1 = {theta1}^\\circ$. Calculate the angle of refraction $\\theta_2$ (to 1 d.p.).",
            corr,
            wrongs,
            f"$n_1\\sin\\theta_1 = n_2\\sin\\theta_2 \\implies \\sin\\theta_2 = \\frac{{\\sin({theta1}^\\circ)}}{{{fmt_num(n2, 3)}}} \\implies \\theta_2 = {corr}$.",
            "Routine Procedures",
            diagram=diag,
        )

    def b_med_critical_angle(r: random.Random) -> bool:
        n1 = round(r.uniform(1.36, 2.55), 3)
        n2 = round(r.uniform(1.00, 1.32), 2) if r.random() < 0.5 else 1.00
        theta_c = round(math.degrees(math.asin(n2 / n1)), 1)
        corr, wrongs = numeric_distractors(
            theta_c,
            decimals=1,
            unit="°",
            custom_vals=[round(90.0 - theta_c, 1), round(math.degrees(math.acos(n2 / n1)), 1), round(theta_c * 0.5, 1)],
            allow_negative=False,
        )
        diag = {
            "type": "snell_refraction",
            "config": {
                "medium1": f"Core (n₁ = {fmt_num(n1, 3)})",
                "medium2": f"Cladding (n₂ = {fmt_num(n2, 2)})",
                "n1": fmt_num(n1, 3),
                "n2": fmt_num(n2, 2),
                "theta1": "θc",
                "theta2": "90°",
                "mode": "critical",
                "title": "Critical Angle at Core-Cladding Boundary",
            },
        }
        return add_q(
            "medium",
            "Total Internal Reflection",
            f"Light travels inside an optical core ($n_1 = {fmt_num(n1, 3)}$) toward a boundary with cladding ($n_2 = {fmt_num(n2, 2)}$). Calculate the critical angle $\\theta_c$ (to 1 d.p.).",
            corr,
            wrongs,
            f"$\\sin\\theta_c = \\dfrac{{n_2}}{{n_1}} = \\dfrac{{{fmt_num(n2, 2)}}}{{{fmt_num(n1, 3)}}} \\implies \\theta_c = {corr}$.",
            "Routine Procedures",
            diagram=diag,
        )

    def b_med_photon_energy_freq(r: random.Random) -> bool:
        freq_thz = round(r.uniform(15.0, 2400.0), 1)
        freq = freq_thz * 1e12
        energy = H_PLANCK * freq
        corr, wrongs = sci_distractors(
            energy,
            unit="\\text{ J}",
            decimals=2,
            custom_vals=[H_PLANCK * freq_thz, energy * 1e3, energy / 10.0],
        )
        return add_q(
            "medium",
            "Electromagnetic Waves & Photons",
            f"An industrial sensor emits electromagnetic radiation of frequency ${freq_thz}\\text{{ THz}}$ (${freq_thz} \\times 10^{{12}}$ Hz). Calculate the energy of one photon (use $h = 6.63 \\times 10^{{-34}}\\text{{ J}}\\cdot\\text{{s}}$).",
            corr,
            wrongs,
            f"$E = hf = (6.63 \\times 10^{{-34}})({freq_thz} \\times 10^{{12}}) =$ {corr}.",
            "Routine Procedures",
        )

    def b_med_wavelength_from_n_freq(r: random.Random) -> bool:
        wl_nm = r.randint(400, 720)
        n_med = round(r.uniform(1.30, 1.75), 2)
        wl_med = round(wl_nm / n_med, 1)
        wrong_mul = round(wl_nm * n_med, 1)
        corr, wrongs = numeric_distractors(
            wl_med,
            decimals=1,
            unit="nm",
            custom_vals=[wrong_mul, float(wl_nm), round(wl_med * 0.5, 1)],
            allow_negative=False,
        )
        return add_q(
            "medium",
            "Refraction & Wavelength",
            f"Monochromatic laser light of wavelength ${wl_nm}$ nm in air ($n = 1.00$) enters perspex ($n = {fmt_num(n_med, 2)}$). Calculate its new wavelength inside perspex (to 1 d.p.).",
            corr,
            wrongs,
            f"Frequency stays constant, so $\\lambda_{{\\text{{medium}}}} = \\dfrac{{\\lambda_0}}{{n}} = \\dfrac{{{wl_nm}}}{{{fmt_num(n_med, 2)}}} = {corr}$.",
            "Complex Procedures",
        )

    # ---------------- HARD ----------------
    def b_hard_photon_wavelength_hc(r: random.Random) -> bool:
        wl_nm = r.randint(180, 780)
        energy = (H_PLANCK * C_LIGHT) / (wl_nm * 1e-9)
        corr, wrongs = sci_distractors(
            energy,
            unit="\\text{ J}",
            decimals=2,
            custom_vals=[energy * 1e9, (H_PLANCK * wl_nm * 1e-9) / C_LIGHT, energy * 0.1],
        )
        return add_q(
            "hard",
            "Electromagnetic Photon Energy",
            f"A UV curing lamp emits light of wavelength ${wl_nm}$ nm. Calculate the energy per photon ($h = 6.63 \\times 10^{{-34}}\\text{{ J}}\\cdot\\text{{s}}$, $c = 3.0 \\times 10^8\\text{{ m/s}}$).",
            corr,
            wrongs,
            f"$E = \\dfrac{{hc}}{{\\lambda}} = \\dfrac{{(6.63 \\times 10^{{-34}})(3.0 \\times 10^8)}}{{{wl_nm} \\times 10^{{-9}}}} =$ {corr}.",
            "Complex Procedures",
        )

    def b_hard_snell_two_media_unknown_n(r: random.Random) -> bool:
        n1 = round(r.uniform(1.30, 1.55), 2)
        theta1 = r.randint(25, 58)
        theta2 = r.randint(16, theta1 - 5)
        n2 = round(n1 * math.sin(math.radians(theta1)) / math.sin(math.radians(theta2)), 2)
        wrong_flip = round(n1 * math.sin(math.radians(theta2)) / math.sin(math.radians(theta1)), 2)
        corr, wrongs = numeric_distractors(
            n2,
            decimals=2,
            custom_vals=[wrong_flip, round(n2 * 1.5, 2), round(max(1.0, n2 - 0.3), 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Snell's Law",
            f"Light travels from water ($n_1 = {fmt_num(n1, 2)}$) into an unknown transparent oil at $\\theta_1 = {theta1}^\\circ$, refracting to $\\theta_2 = {theta2}^\\circ$. Determine the refractive index $n_2$ of the oil (to 2 d.p.).",
            corr,
            wrongs,
            f"$n_2 = n_1\\dfrac{{\\sin({theta1}^\\circ)}}{{\\sin({theta2}^\\circ)}} = {corr}$.",
            "Problem Solving",
        )

    def b_hard_lens_power_dioptres(r: random.Random) -> bool:
        # Lens power P = 1 / f(m) in dioptres (D), or combine thin lenses / compute focal length from speed/magnification
        f_cm = r.randint(8, 65)
        sign_conv = r.choice([1, -1])
        kind = "converging" if sign_conv > 0 else "diverging"
        power_d = round(sign_conv * (100.0 / f_cm), 2)
        corr, wrongs = numeric_distractors(
            power_d,
            decimals=2,
            unit="D",
            custom_vals=[-power_d, round(sign_conv / f_cm, 3), round(power_d * 2.0, 2)],
            allow_negative=True,
        )
        return add_q(
            "hard",
            "Optical Power of Lenses",
            f"A {kind} glass lens has focal length magnitude $|f| = {f_cm}$ cm. Calculate its optical power in dioptres (D, to 2 d.p., using standard sign convention).",
            corr,
            wrongs,
            f"$f = {'+' if sign_conv > 0 else '-'}{f_cm/100:.2f}$ m. Optical power $P = 1/f = {corr}$.",
            "Complex Procedures",
        )

    builders = {
        "easy": [b_easy_wave_equation, b_easy_echo_sonar, b_easy_refractive_index, b_easy_wave_period_freq, b_easy_convex_lens_image],
        "medium": [b_med_snells_law, b_med_critical_angle, b_med_photon_energy_freq, b_med_wavelength_from_n_freq],
        "hard": [b_hard_photon_wavelength_hc, b_hard_snell_two_media_unknown_n, b_hard_lens_power_dioptres],
    }

    run_balanced_builders(builders, targets, counts, rng)
    return questions


def main() -> None:
    qs = generate()
    out_file = os.path.join(_HERE, "paper1_waves_sound_and_light.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(qs)} Tech Sci Waves questions -> {out_file}")


if __name__ == "__main__":
    main()
