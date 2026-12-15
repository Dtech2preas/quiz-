"""Grade 10 Physical Sciences — Electromagnetic Radiation (Paper 1, Term 1)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phys10_common import (  # noqa: E402
    APP,
    COMP,
    C_LIGHT,
    EVAL,
    H_PLANCK,
    REC,
    Phys10Bank,
    fmt_num,
    fmt_qty,
    fmt_sci,
    fmt_sci_qty,
    memo,
    numeric_distractors,
)

bank = Phys10Bank(
    filename="paper1_physci10_electromagnetic_radiation.json",
    prefix="physci10_em",
    topic_name="Electromagnetic Radiation",
    paper="Paper 1",
    term=1,
    default_seed=102,
)

EM_BANDS = [
    ("Radio waves", "lowest frequency and longest wavelength", "broadcasting and telecommunications"),
    ("Microwaves", "higher frequency than radio waves", "satellite communication and heating food"),
    ("Infrared", "felt as heat", "thermal imaging and remote controls"),
    ("Visible light", "detected by the human eye", "vision and optical fibre communication"),
    ("Ultraviolet", "higher energy than visible light", "sterilising medical equipment and causing sunburn"),
    ("X-rays", "high-frequency penetrating radiation", "medical bone imaging and airport security"),
    ("Gamma rays", "highest frequency and shortest wavelength", "sterilising food and treating cancer"),
]

# ---------------------------------------------------------------------------
# EASY (Recall / Comprehension)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "EM Spectrum Ordering", REC)
def easy_em_ordering(rng):
    i, j = sorted(rng.sample(range(len(EM_BANDS)), 2))
    low_band = EM_BANDS[i][0]
    high_band = EM_BANDS[j][0]
    ask_prop = rng.choice(["higher frequency", "shorter wavelength", "greater photon energy"])
    return {
        "q": f"Consider two regions of the electromagnetic spectrum: {low_band} and {high_band}. Which of the two has a {ask_prop} in a vacuum?",
        "a": f"{high_band}",
        "wrongs": [b[0] for b in EM_BANDS if b[0] != high_band][:6],
        "memo": memo(
            f"Given: {low_band} vs {high_band} in the EM spectrum.",
            "Spectrum order (increasing frequency & energy, decreasing wavelength): Radio -> Microwave -> Infrared -> Visible -> UV -> X-rays -> Gamma rays.",
            f"Compare: {high_band} lies higher up the spectrum than {low_band}.",
            f"Answer: {high_band} has the {ask_prop}.",
        ),
    }


@bank.archetype("easy", "Uses and Dangers of EM Radiation", REC)
def easy_em_uses(rng):
    idx = rng.randrange(len(EM_BANDS))
    name, prop, use = EM_BANDS[idx]
    wrongs = [b[0] for b in EM_BANDS if b[0] != name]
    return {
        "q": f"Which region of the electromagnetic spectrum ({prop}) is primarily used for {use}?",
        "a": name,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Application is {use}.",
            "CAPS EM Radiation: Each region has characteristic properties and applications.",
            f"Match: {name} is characterised as {prop} and used for {use}.",
            f"Answer: {name}.",
        ),
    }


@bank.archetype("easy", "Wave Equation in Vacuum", COMP, weight=4.0)
def easy_c_f_lambda(rng):
    find_f = rng.choice([True, False])
    if find_f:
        lam = round(rng.uniform(0.1, 95.0), 2)
        f = C_LIGHT / lam
        src = rng.choice(["radio signal", "electromagnetic wave", "radar pulse", "microwave beam", "telemetry signal"])
        return {
            "q": f"A {src} travels through a vacuum ($c = 3.0 \\times 10^{{8}}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$) with a wavelength of $\\lambda = {fmt_num(lam)}\\text{{ m}}$. Calculate its frequency.",
            "a": fmt_sci_qty(f, "Hz", sig=3),
            "wrongs": numeric_distractors(f, "Hz", rng, extras=[C_LIGHT * lam, lam / C_LIGHT, f * 10, f / 10], sci=True, sig=3),
            "memo": memo(
                f"Given: $c = 3.0 \\times 10^{{8}}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, $\\lambda = {fmt_num(lam)}\\text{{ m}}$.",
                "Formula: $c = f\\lambda \\Rightarrow f = \\frac{c}{\\lambda}$.",
                f"Substitute: $f = \\frac{{3.0 \\times 10^{{8}}}}{{{fmt_num(lam)}}}$.",
                f"Answer: $f = {fmt_sci(f, 3)}\\text{{ Hz}}$.",
            ),
        }
    f_mhz = round(rng.uniform(10.0, 950.0), 1)
    f_hz = f_mhz * 1e6
    lam = C_LIGHT / f_hz
    return {
        "q": f"A radio station broadcasts electromagnetic waves at a frequency of $f = {fmt_num(f_mhz, 1)}\\text{{ MHz}}$ ($1\\text{{ MHz}} = 10^{{6}}\\text{{ Hz}}$). Using $c = 3.0 \\times 10^{{8}}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, calculate the wavelength in metres.",
        "a": fmt_qty(lam, "m", dp=2),
        "wrongs": numeric_distractors(lam, "m", rng, extras=[lam * 10, lam / 10, lam * 100, f_mhz / 3.0], dp=2),
        "memo": memo(
            f"Given: $f = {fmt_num(f_mhz, 1)} \\times 10^{{6}}\\text{{ Hz}}$, $c = 3.0 \\times 10^{{8}}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
            "Formula: $\\lambda = \\frac{c}{f}$.",
            f"Substitute: $\\lambda = \\frac{{3.0 \\times 10^{{8}}}}{{{fmt_num(f_mhz, 1)} \\times 10^{{6}}}}$.",
            f"Answer: $\\lambda = {fmt_num(lam)}\\text{{ m}}$.",
        ),
    }


@bank.archetype("easy", "Dual Nature of EM Radiation", REC)
def easy_dual_nature(rng):
    prompts = [
        (
            "What is meant by the wave-particle duality of electromagnetic radiation?",
            "Electromagnetic radiation exhibits wave properties (such as interference) as well as particle properties (discrete packets of energy called photons).",
            [
                "Electromagnetic radiation requires a solid medium to travel as a wave.",
                "Electromagnetic radiation alternates between longitudinal and transverse waves.",
                "Electromagnetic radiation consists of electrons and protons travelling together.",
                "Electromagnetic waves change speed in a vacuum depending on their frequency.",
                "Photons only exist for radio waves and not for visible light.",
                "Electromagnetic radiation cannot transfer energy across empty space.",
            ],
        ),
        (
            "All electromagnetic waves travel through a vacuum at the same speed ($c = 3.0 \\times 10^{{8}}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$). Which quantity determines the energy of a single photon?",
            "Its frequency (or wavelength).",
            [
                "Its amplitude only.",
                "Its speed in a vacuum.",
                "Its mass.",
                "Its electric charge.",
                "The distance from the source.",
                "The medium's density in a vacuum.",
            ],
        ),
    ]
    q_txt, ans_txt, wrongs = rng.choice(prompts)
    return {
        "q": q_txt,
        "a": ans_txt,
        "wrongs": wrongs,
        "memo": memo(
            "Concept: Dual nature of electromagnetic radiation (CAPS Grade 10).",
            "Key relation: $E = hf = \\frac{hc}{\\lambda}$, and all EM waves travel at $c = 3.0 \\times 10^{8}\\text{ m}\\cdot\\text{s}^{-1}$ in a vacuum.",
            "Apply: Photons are massless packets of energy whose energy depends directly on frequency $f$.",
            f"Answer: {ans_txt}",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Comprehension / Analysis & Application)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Photon Energy", APP, weight=3.0)
def med_photon_energy_from_f(rng):
    mant = round(rng.uniform(1.1, 9.8), 2)
    exp = rng.choice([14, 15, 16, 17, 18, 19])
    f = mant * (10 ** exp)
    E = H_PLANCK * f
    f_str = fmt_sci(f, sig=3)
    return {
        "q": f"Calculate the energy of a photon of electromagnetic radiation with frequency $f = {f_str}\\text{{ Hz}}$ (Planck's constant $h = 6.63 \\times 10^{{-34}}\\text{{ J}}\\cdot\\text{{s}}$).",
        "a": fmt_sci_qty(E, "J", sig=3),
        "wrongs": numeric_distractors(E, "J", rng, extras=[H_PLANCK / f, f / H_PLANCK, E * 10, E / 10, E * 2], sci=True, sig=3),
        "memo": memo(
            f"Given: $f = {f_str}\\text{{ Hz}}$, $h = 6.63 \\times 10^{{-34}}\\text{{ J}}\\cdot\\text{{s}}$.",
            "Formula: $E = hf$.",
            f"Substitute: $E = (6.63 \\times 10^{{-34}})({f_str})$.",
            f"Answer: $E = {fmt_sci(E, 3)}\\text{{ J}}$.",
        ),
    }


@bank.archetype("medium", "Wave Equation in Vacuum", APP, weight=3.0)
def med_c_f_lambda_prefixes(rng):
    unit_choice = rng.choice(["nm", "um", "GHz"])
    if unit_choice == "nm":
        lam_nm = rng.randint(150, 790)
        lam = lam_nm * 1e-9
        f = C_LIGHT / lam
        return {
            "q": f"A laser emits light of wavelength $\\lambda = {lam_nm}\\text{{ nm}}$ ($1\\text{{ nm}} = 10^{{-9}}\\text{{ m}}$). Calculate the frequency of this light in a vacuum ($c = 3.0 \\times 10^{{8}}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$).",
            "a": fmt_sci_qty(f, "Hz", sig=3),
            "wrongs": numeric_distractors(f, "Hz", rng, extras=[f * 1e-3, f * 1e3, C_LIGHT * lam, f * 2], sci=True, sig=3),
            "memo": memo(
                f"Given: $\\lambda = {lam_nm} \\times 10^{{-9}}\\text{{ m}}$, $c = 3.0 \\times 10^{{8}}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
                "Formula: $f = \\frac{c}{\\lambda}$.",
                f"Substitute: $f = \\frac{{3.0 \\times 10^{{8}}}}{{{lam_nm} \\times 10^{{-9}}}}$.",
                f"Answer: $f = {fmt_sci(f, 3)}\\text{{ Hz}}$.",
            ),
        }
    if unit_choice == "um":
        lam_um = round(rng.uniform(1.1, 35.0), 1)
        lam = lam_um * 1e-6
        f = C_LIGHT / lam
        return {
            "q": f"An infrared sensor detects radiation of wavelength $\\lambda = {fmt_num(lam_um)}\\text{{ }}\\mu\\text{{m}}$ ($1\\text{{ }}\\mu\\text{{m}} = 10^{{-6}}\\text{{ m}}$). Calculate its frequency ($c = 3.0 \\times 10^{{8}}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$).",
            "a": fmt_sci_qty(f, "Hz", sig=3),
            "wrongs": numeric_distractors(f, "Hz", rng, extras=[f * 1e-3, f * 1e3, f * 2, f / 2], sci=True, sig=3),
            "memo": memo(
                f"Given: $\\lambda = {fmt_num(lam_um)} \\times 10^{{-6}}\\text{{ m}}$, $c = 3.0 \\times 10^{{8}}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
                "Formula: $f = \\frac{c}{\\lambda}$.",
                f"Substitute: $f = \\frac{{3.0 \\times 10^{{8}}}}{{{fmt_num(lam_um)} \\times 10^{{-6}}}}$.",
                f"Answer: $f = {fmt_sci(f, 3)}\\text{{ Hz}}$.",
            ),
        }
    f_ghz = round(rng.uniform(1.1, 45.0), 1)
    f = f_ghz * 1e9
    lam = C_LIGHT / f
    return {
        "q": f"A Wi-Fi router operates at a frequency of ${fmt_num(f_ghz)}\\text{{ GHz}}$ ($1\\text{{ GHz}} = 10^{{9}}\\text{{ Hz}}$). Calculate the wavelength of this microwave signal in air ($c = 3.0 \\times 10^{{8}}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$).",
        "a": fmt_qty(lam, "m", dp=4),
        "wrongs": numeric_distractors(lam, "m", rng, extras=[lam * 10, lam / 10, lam * 100, lam * 2], dp=4),
        "memo": memo(
            f"Given: $f = {fmt_num(f_ghz)} \\times 10^{{9}}\\text{{ Hz}}$, $c = 3.0 \\times 10^{{8}}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
            "Formula: $\\lambda = \\frac{c}{f}$.",
            f"Substitute: $\\lambda = \\frac{{3.0 \\times 10^{{8}}}}{{{fmt_num(f_ghz)} \\times 10^{{9}}}}$.",
            f"Answer: $\\lambda = {fmt_num(lam, 4)}\\text{{ m}}$.",
        ),
    }


@bank.archetype("medium", "Photon Energy", APP, weight=3.0)
def med_wavelength_from_photon_energy(rng):
    mant = round(rng.uniform(1.2, 9.8), 2)
    exp = rng.choice([-19, -18, -17, -16, -15])
    E = mant * (10 ** exp)
    lam = (H_PLANCK * C_LIGHT) / E
    E_str = fmt_sci(E, sig=3)
    return {
        "q": f"A photon has an energy of $E = {E_str}\\text{{ J}}$. Using $h = 6.63 \\times 10^{{-34}}\\text{{ J}}\\cdot\\text{{s}}$ and $c = 3.0 \\times 10^{{8}}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, calculate its wavelength in metres.",
        "a": fmt_sci_qty(lam, "m", sig=3),
        "wrongs": numeric_distractors(lam, "m", rng, extras=[E / H_PLANCK, lam * 10, lam / 10, lam * 2], sci=True, sig=3),
        "memo": memo(
            f"Given: $E = {E_str}\\text{{ J}}$, $h = 6.63 \\times 10^{{-34}}\\text{{ J}}\\cdot\\text{{s}}$, $c = 3.0 \\times 10^{{8}}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
            "Formula: $E = \\frac{hc}{\\lambda} \\Rightarrow \\lambda = \\frac{hc}{E}$.",
            f"Substitute: $\\lambda = \\frac{{(6.63 \\times 10^{{-34}})(3.0 \\times 10^{{8}})}}{{{E_str}}}$.",
            f"Answer: $\\lambda = {fmt_sci(lam, 3)}\\text{{ m}}$.",
        ),
    }


@bank.archetype("medium", "Uses and Dangers of EM Radiation", COMP)
def med_penetrating_ability(rng):
    pairs = [
        ("X-rays", "infrared radiation", "X-rays have much higher frequency and photon energy, giving them greater penetrating ability."),
        ("Gamma rays", "ultraviolet radiation", "Gamma rays have much higher frequency and photon energy, giving them greater penetrating ability."),
        ("Ultraviolet radiation", "radio waves", "Ultraviolet radiation has much higher frequency and photon energy, so it can ionise/damage skin cells."),
        ("X-rays", "visible light", "X-rays have shorter wavelength and higher photon energy, allowing them to pass through soft tissue."),
    ]
    high, low, reason = rng.choice(pairs)
    context = rng.choice(["medical and safety", "biological", "radiation protection"])
    high_pl = high.lower().endswith("s") or "waves" in high.lower()
    low_pl = low.lower().endswith("s") or "waves" in low.lower()
    return {
        "q": f"In {context} applications, why {'are' if high_pl else 'is'} {high.lower()} more penetrating and potentially more hazardous to living tissue than {low.lower()}?",
        "a": reason,
        "wrongs": [
            f"{high} {'travel' if high_pl else 'travels'} much faster in a vacuum than {low.lower()}.",
            f"{high} {'have' if high_pl else 'has'} a longer wavelength, allowing them to pass around atoms.",
            f"{low.capitalize()} {'carry' if low_pl else 'carries'} more energy per photon than {high.lower()}.",
            f"{high} {'are' if high_pl else 'is'} {'longitudinal waves' if high_pl else 'a longitudinal wave'} whereas {low.lower()} {'are' if low_pl else 'is'} transverse.",
            f"{high} {'have' if high_pl else 'has'} a smaller amplitude than {low.lower()}.",
            f"All electromagnetic waves have the same photon energy regardless of frequency.",
        ],
        "memo": memo(
            f"Given: Comparing {high} and {low}.",
            "Principle: Photon energy $E = hf$; higher frequency means greater energy and penetrating ability.",
            f"Compare: {high} {'have' if high_pl else 'has'} higher frequency than {low}.",
            f"Answer: {reason}",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Analysis & Application / Evaluation & Synthesis)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Photon Energy", APP)
def hard_photon_energy_from_nm(rng):
    lam_nm = rng.randrange(120, 760, 15)
    lam = lam_nm * 1e-9
    E = (H_PLANCK * C_LIGHT) / lam
    return {
        "q": f"A beam of electromagnetic radiation has a wavelength of $\\lambda = {lam_nm}\\text{{ nm}}$ ($1\\text{{ nm}} = 10^{{-9}}\\text{{ m}}$). Calculate the energy of a single photon in this beam ($h = 6.63 \\times 10^{{-34}}\\text{{ J}}\\cdot\\text{{s}}$, $c = 3.0 \\times 10^{{8}}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$).",
        "a": fmt_sci_qty(E, "J", sig=3),
        "wrongs": numeric_distractors(E, "J", rng, extras=[E * 1e-9, E * 1e9, H_PLANCK * lam, E * 2], sci=True, sig=3),
        "memo": memo(
            f"Given: $\\lambda = {lam_nm} \\times 10^{{-9}}\\text{{ m}}$, $h = 6.63 \\times 10^{{-34}}\\text{{ J}}\\cdot\\text{{s}}$, $c = 3.0 \\times 10^{{8}}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$.",
            "Formula: $E = \\frac{hc}{\\lambda}$.",
            f"Substitute: $E = \\frac{{(6.63 \\times 10^{{-34}})(3.0 \\times 10^{{8}})}}{{{lam_nm} \\times 10^{{-9}}}}$.",
            f"Answer: $E = {fmt_sci(E, 3)}\\text{{ J}}$.",
        ),
    }


@bank.archetype("hard", "Photon Energy", EVAL)
def hard_photon_energy_ratio(rng):
    lam1 = rng.randrange(200, 450, 25)
    k = rng.choice([2, 3, 4, 5])
    lam2 = lam1 * k
    return {
        "q": f"Photon A has a wavelength of ${lam1}\\text{{ nm}}$ and Photon B has a wavelength of ${lam2}\\text{{ nm}}$. Calculate the ratio of their photon energies $E_A : E_B$.",
        "a": f"${k} : 1$",
        "wrongs": [
            f"$1 : {k}$",
            f"${k * k} : 1$",
            f"$1 : {k * k}$",
            "$1 : 1$",
            f"${k + 1} : 1$",
            f"$1 : {k + 1}$",
        ],
        "memo": memo(
            f"Given: $\\lambda_A = {lam1}\\text{{ nm}}$, $\\lambda_B = {lam2}\\text{{ nm}} = {k}\\lambda_A$.",
            "Formula: $E = \\frac{hc}{\\lambda} \\Rightarrow E \\propto \\frac{1}{\\lambda}$.",
            f"Ratio: $\\frac{{E_A}}{{E_B}} = \\frac{{\\lambda_B}}{{\\lambda_A}} = \\frac{{{lam2}}}{{{lam1}}} = {k}$.",
            f"Answer: $E_A : E_B = {k} : 1$.",
        ),
    }


@bank.archetype("hard", "Photon Energy", APP)
def hard_number_of_photons(rng):
    mant_f = rng.choice([2.0, 2.5, 4.0, 5.0, 6.0, 8.0])
    exp_f = rng.choice([14, 15])
    f = mant_f * (10 ** exp_f)
    E_one = H_PLANCK * f
    n_mant = rng.choice([2.0, 3.0, 4.0, 5.0, 6.0, 8.0])
    n_exp = rng.choice([18, 19, 20])
    n_true = n_mant * (10 ** n_exp)
    E_tot = round(n_true * E_one, 3)
    n_calc = E_tot / E_one
    f_str = fmt_sci(f, 2)
    return {
        "q": f"A laser pulse of frequency $f = {f_str}\\text{{ Hz}}$ delivers a total energy of ${fmt_num(E_tot, 3)}\\text{{ J}}$. Calculate the number of photons emitted in this pulse ($h = 6.63 \\times 10^{{-34}}\\text{{ J}}\\cdot\\text{{s}}$).",
        "a": fmt_sci_qty(n_calc, "photons", sig=3),
        "wrongs": numeric_distractors(n_calc, "photons", rng, extras=[E_one, n_calc * 10, n_calc / 10, n_calc * 2], sci=True, sig=3),
        "memo": memo(
            f"Given: $f = {f_str}\\text{{ Hz}}$, $E_{{\\text{{total}}}} = {fmt_num(E_tot, 3)}\\text{{ J}}$.",
            "Formulas: $E_{{\\text{{photon}}}} = hf$ and $N = \\frac{E_{{\\text{{total}}}}}{E_{{\\text{{photon}}}}}$.",
            f"Substitute: $E_{{\\text{{photon}}}} = {fmt_sci(E_one, 3)}\\text{{ J}}$, $N = \\frac{{{fmt_num(E_tot, 3)}}}{{{fmt_sci(E_one, 3)}}}$.",
            f"Answer: $N = {fmt_sci(n_calc, 3)}\\text{{ photons}}$.",
        ),
    }


@bank.archetype("hard", "EM Spectrum Ordering", EVAL)
def hard_identify_band_from_energy(rng):
    # Visible light ~ 3.0e-19 to 5.0e-19 J; Radio ~ 1e-26; Gamma ~ > 1e-13
    choices = [
        ("Radio waves", 1.5, -26),
        ("Microwaves", 2.0, -24),
        ("Visible light", 3.8, -19),
        ("X-rays", 5.0, -15),
        ("Gamma rays", 2.0, -12),
    ]
    band, mant, exp = rng.choice(choices)
    # Vary mantissa slightly
    mant_v = round(mant * rng.choice([0.9, 1.0, 1.1, 1.2]), 2)
    E = mant_v * (10 ** exp)
    f = E / H_PLANCK
    E_str = fmt_sci(E, 2)
    return {
        "q": f"A single photon of an unknown electromagnetic wave carries energy $E = {E_str}\\text{{ J}}$. Calculate its frequency ($h = 6.63 \\times 10^{{-34}}\\text{{ J}}\\cdot\\text{{s}}$) and identify the region of the EM spectrum.",
        "a": f"{band} ($f = {fmt_sci(f, 2)}\\text{{ Hz}}$)",
        "wrongs": [
            f"{b[0]} ($f = {fmt_sci(f, 2)}\\text{{ Hz}}$)"
            for b in choices if b[0] != band
        ] + [
            f"{band} ($f = {fmt_sci(f * 10, 2)}\\text{{ Hz}}$)",
            f"{band} ($f = {fmt_sci(f / 10, 2)}\\text{{ Hz}}$)",
        ],
        "memo": memo(
            f"Given: $E = {E_str}\\text{{ J}}$, $h = 6.63 \\times 10^{{-34}}\\text{{ J}}\\cdot\\text{{s}}$.",
            "Formula: $f = \\frac{E}{h}$.",
            f"Calculate: $f = \\frac{{{E_str}}}{{6.63 \\times 10^{{-34}}}} = {fmt_sci(f, 2)}\\text{{ Hz}}$, which lies in the {band.lower()} band.",
            f"Answer: {band} ($f = {fmt_sci(f, 2)}\\text{{ Hz}}$).",
        ),
    }


if __name__ == "__main__":
    bank.save()
