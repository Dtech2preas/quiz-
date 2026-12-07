"""Grade 12 Life Sciences (Paper 1) — Responding to the Environment (Humans) generator."""

from __future__ import annotations

import json
import os
import random
import time

from _life_common import (
    bio_numeric_distractors,
    get_target_counts,
    make_adder,
    run_balanced_builders,
)

TOPIC_LABEL = "Responding to the Environment (Humans)"

EYE_PARTS = [
    ("A (Cornea)", "is the transparent curved front part that refracts light entering the eye"),
    ("B (Iris & Pupil)", "is the pigmented muscular ring and opening that regulates the light intensity entering the eye"),
    ("C (Ciliary Body)", "contains muscles that contract or relax to alter lens convexity during accommodation"),
    ("D (Lens)", "is the elastic biconvex transparent structure that refracts light rays onto the retina"),
    ("E (Retina)", "is the innermost light-sensitive layer containing rods and cones that convert light stimuli into nerve impulses"),
    ("F (Optic Nerve)", "is the nerve carrying visual impulses from the retina to the cerebrum"),
]

EAR_PARTS = [
    ("A (Pinna)", "is the outer cartilaginous flap that traps and directs sound waves into the auditory canal"),
    ("B (Tympanum)", "is the membranous eardrum that vibrates when struck by sound waves"),
    ("C (Ossicles)", "is the chain of three small bones (hammer, anvil, stirrup) that amplify and transmit vibrations to the oval window"),
    ("D (Semicircular Canals)", "are the three fluid-filled canals arranged at right angles containing cristae that detect changes in head rotation/balance"),
    ("E (Cochlea)", "is the coiled, fluid-filled structure containing the Organ of Corti that converts pressure waves into auditory impulses"),
]

BRAIN_REGIONS = [
    ("Cerebrum", "controls voluntary muscle actions, memory, reasoning, and interprets sensory impulses (sight, hearing, taste)"),
    ("Cerebellum", "coordinates all voluntary muscular movements and maintains posture and balance"),
    ("Medulla oblongata", "regulates involuntary vital autonomic reflexes such as breathing rate and heart rate"),
    ("Hypothalamus", "acts as the control centre for body temperature, osmoregulation, thirst, hunger, and sleep"),
    ("Corpus callosum", "is the thick band of myelinated nerve fibres connecting left and right cerebral hemispheres for communication"),
]


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 1")

    # ---------------- EASY ----------------
    def b_easy_eye_ear_parts(r: random.Random) -> bool:
        if r.random() < 0.5:
            part_lbl, func = r.choice(EYE_PARTS)
            letter = part_lbl.split(" ")[0]
            name = part_lbl.split("(", 1)[1].rstrip(")")
            diag = {"type": "eye_anatomy", "config": {"show_names": False}}
            all_names = [x[0].split("(", 1)[1].rstrip(")") for x in EYE_PARTS] + ["Choroid", "Sclera"]
            wrongs = [x for x in all_names if x != name][:6]
            q = f"On the human eye diagram shown, identify structure {letter}, which {func}."
            exp = f"Structure {letter} is the {name.lower()}, which {func}."
        else:
            part_lbl, func = r.choice(EAR_PARTS)
            letter = part_lbl.split(" ")[0]
            name = part_lbl.split("(", 1)[1].rstrip(")")
            diag = {"type": "ear_anatomy", "config": {"show_names": False}}
            all_names = [x[0].split("(", 1)[1].rstrip(")") for x in EAR_PARTS] + ["Oval window", "Eustachian tube", "Round window"]
            wrongs = [x for x in all_names if x != name][:6]
            q = f"On the human ear diagram shown, identify structure {letter}, which {func}."
            exp = f"Structure {letter} is the {name.lower()}, which {func}."
        return add_q("easy", "Eye and Ear Anatomy", q, name, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_easy_reflex_pathway(r: random.Random) -> bool:
        diag = {"type": "reflex_arc", "config": {"hide_labels": True}}
        stim = r.choice(["touching a hot stove", "stepping on a sharp thorn", "a bright flash into the eye", "pinprick on a fingertip"])
        if r.random() < 0.5:
            q = (
                f"In a rapid withdrawal reflex after {stim} (shown in the spinal reflex arc diagram), "
                f"which sequence shows the correct direction of the nerve impulse from A to E?"
            )
            ans = "Receptor (A) → Sensory neuron (B) → Interneuron (C) → Motor neuron (D) → Effector (E)"
            wrongs = [
                "Effector (E) → Motor neuron (D) → Interneuron (C) → Sensory neuron (B) → Receptor (A)",
                "Receptor (A) → Motor neuron (D) → Interneuron (C) → Sensory neuron (B) → Effector (E)",
                "Sensory neuron (B) → Receptor (A) → Effector (E) → Motor neuron (D)",
                "Receptor (A) → Interneuron (C) → Motor neuron (D) → Cerebrum → Effector (E)",
                "Motor neuron (D) → Sensory neuron (B) → Receptor (A) → Effector (E)",
            ]
            exp = "A reflex arc conducts impulses unidirectionally from receptor → sensory neuron → spinal interneuron → motor neuron → effector."
        else:
            q = "Which structural feature of a motor neuron dramatically increases the speed of nerve impulse conduction along its axon?"
            ans = "The insulating myelin sheath (allowing saltatory conduction between nodes of Ranvier)"
            wrongs = [
                "Numerous synaptic vesicles inside the cell body",
                "Large vacuoles storing glucose around the dendrites",
                "Absence of a nucleus in the axon terminal",
                "Thick cellulose walls surrounding the Schwann cells",
                "Direct contact between receptor and effector without neurons",
            ]
            exp = "The fatty myelin sheath insulates the axon so impulses jump rapidly between nodes of Ranvier."
        return add_q("easy", "Reflex Arc and Neurons", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_easy_brain_regions(r: random.Random) -> bool:
        reg, func = r.choice(BRAIN_REGIONS)
        all_r = [b[0] for b in BRAIN_REGIONS] + ["Spinal cord", "Pituitary gland"]
        wrongs = [x for x in all_r if x != reg][:6]
        ctx = r.choice(["In human neurobiology", "During a clinical neurological exam", "Studying the human central nervous system"])
        q = f"{ctx}, which brain region {func}?"
        exp = f"The {reg.lower()} {func}."
        return add_q("easy", "Human Brain Functions", q, reg, wrongs, exp, "Knowledge / Comprehension")

    # ---------------- MEDIUM ----------------
    def b_med_conduction_speed(r: random.Random) -> bool:
        dist_m = round(r.uniform(0.45, 1.85), 2)
        myelinated = r.random() < 0.6
        if myelinated:
            v_ms = round(r.uniform(55.0, 120.0), 1)
            t_ms = (dist_m / v_ms) * 1000.0
            kind = "myelinated human sciatic axon"
        else:
            v_ms = round(r.uniform(0.8, 3.2), 1)
            t_ms = (dist_m / v_ms) * 1000.0
            kind = "unmyelinated autonomic C-fibre"
        diag = {"type": "reflex_arc", "config": {"hide_labels": True}} if r.random() < 0.3 else None
        ans, wrongs = bio_numeric_distractors(
            t_ms, unit="ms", decimals=2,
            custom_vals=[dist_m / v_ms, (v_ms / dist_m) * 100.0, t_ms * 2.0, t_ms * 0.5],
        )
        q = (
            f"A nerve impulse travels along a ${dist_m:.2f}\\text{{ m}}$ {kind} at a conduction speed of ${v_ms:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. "
            f"Calculate the conduction time along this axon in milliseconds (ms)."
        )
        exp = f"$t = \\frac{{d}}{{v}} = \\frac{{{dist_m:.2f}}}{{{v_ms:.1f}}} = {dist_m/v_ms:.5f}\\text{{ s}} = {t_ms:.2f}\\text{{ ms}}$."
        return add_q("medium", "Nerve Impulse Conduction Time", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_accommodation_pupil(r: random.Random) -> bool:
        mode = r.choice(["near_view", "far_view", "bright_light", "dim_light"])
        diag = {"type": "eye_anatomy", "config": {"show_names": False}}
        if mode == "near_view":
            dist_cm = r.randint(25, 65)
            q = (
                f"A learner reads fine print at a distance of ${dist_cm}\\text{{ cm}}$ (near vision, under $6\\text{{ m}}$). "
                f"Describe the eye accommodation changes in the ciliary muscles, suspensory ligaments, and lens."
            )
            ans = "Ciliary muscles contract → suspensory ligaments slacken → lens becomes more convex (rounder), increasing refraction onto the retina."
            wrongs = [
                "Ciliary muscles relax → suspensory ligaments tighten → lens becomes flatter and thinner.",
                "Radial iris muscles contract → pupil dilates → cornea becomes opaque.",
                "Ciliary muscles contract → suspensory ligaments tighten → lens flattens completely.",
                "Suspensory ligaments dissolve → retina moves backwards toward the optic nerve.",
                "Circular iris muscles relax → lens curvature decreases to zero.",
            ]
            exp = "For near objects (< 6 m), ciliary muscles contract, slackening suspensory ligaments so the elastic lens bulges (more convex) for stronger refraction."
        elif mode == "far_view":
            dist_m = r.randint(25, 180)
            q = f"A hiker focuses on a mountain peak ${dist_m}\\text{{ m}}$ away (distant vision, over $6\\text{{ m}}$). What happens during eye accommodation?"
            ans = "Ciliary muscles relax → suspensory ligaments become taut (tight) → lens is pulled flatter (less convex) for weaker refraction."
            wrongs = [
                "Ciliary muscles contract → suspensory ligaments slacken → lens becomes thicker and more convex.",
                "Circular iris muscles contract → pupil constricts to prevent accommodation.",
                "Ciliary muscles relax → suspensory ligaments slacken → lens swells outwards.",
                "Optic nerve contracts → pulls the cornea closer to the fovea.",
                "Lens becomes thicker while suspensory ligaments tighten simultaneously.",
            ]
            exp = "For distant vision (> 6 m), ciliary muscles relax and suspensory ligaments pull the lens flatter."
        elif mode == "bright_light":
            lux = r.randint(8000, 45000)
            q = f"A person steps into bright sunlight (${lux}\\text{{ lux}}$). Which pupillary mechanism protects the retina?"
            ans = "Circular muscles of the iris contract and radial muscles relax → pupil constricts (narrows), admitting less light."
            wrongs = [
                "Radial muscles of the iris contract and circular muscles relax → pupil dilates (widens).",
                "Both circular and radial iris muscles relax simultaneously → pupil closes completely.",
                "Ciliary muscles contract → suspensory ligaments pull the pupil shut.",
                "Lens flattens to reflect all bright light away from the cornea.",
                "Rods rapidly convert into cones inside the fovea.",
            ]
            exp = "In bright light, circular iris muscles contract to constrict the pupil and prevent retinal overstimulation."
        else:
            lux = round(r.uniform(0.5, 4.5), 1)
            q = f"A person enters a dimly lit room (${lux}\\text{{ lux}}$). How does the iris adjust the pupil?"
            ans = "Radial muscles of the iris contract and circular muscles relax → pupil dilates (widens), letting more light reach the retina."
            wrongs = [
                "Circular muscles contract and radial muscles relax → pupil constricts.",
                "Ciliary muscles slacken → pupil becomes convex.",
                "Radial muscles relax → pupil narrows to sharpen night focus.",
                "Optic nerve triggers corneal thickening to trap dim photons.",
                "Iris pigments dissolve completely in darkness.",
            ]
            exp = "In dim light, radial iris muscles contract to dilate the pupil and maximise light entry."
        return add_q("medium", "Eye Accommodation and Pupillary Mechanism", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_med_sensory_disorders(r: random.Random) -> bool:
        cases = [
            ("short-sightedness (myopia), where distant objects focus IN FRONT of the retina", "Spectacles with diverging (biconcave) lenses", ["Converging (biconvex) lenses", "Cylindrical lenses only", "Surgical removal of the fovea", "Antibiotic eardrops", "Complete darkness therapy"]),
            ("long-sightedness (hypermetropia), where near objects focus BEHIND the retina", "Spectacles with converging (biconvex) lenses", ["Diverging (biconcave) lenses", "Plain window glass", "Grommet insertion in the tympanum", "Removing the cornea", "Lowering ciliary muscle strength"]),
            ("cataracts (clouding/opacity of the natural eye lens)", "Surgical replacement of the cloudy lens with an artificial synthetic intraocular lens", ["Biconcave glasses only", "Grommet drainage tubes", "Cochlear implant surgery", "Eustachian tube inflation", "Vitamin C eye drops to melt the iris"]),
            ("middle-ear infection (otitis media) causing fluid buildup behind the tympanic membrane", "Grommets inserted into the tympanic membrane to drain fluid and equalise pressure, plus antibiotics", ["Biconcave corrective spectacles", "Destroying the cochlea to prevent vibrations", "Cutting the auditory nerve", "Replacing the semicircular canals", "Surgically fusing the three ossicles"]),
        ]
        defect, ans, wrongs = r.choice(cases)
        age = r.randint(12, 88)
        role = r.choice(["learner", "driver", "teacher", "marathon athlete", "pensioner", "musician", "nurse"])
        diag = {"type": "ear_anatomy" if "ear" in defect else "eye_anatomy", "config": {"show_names": False}} if r.random() < 0.35 else None
        q = f"A ${age}$-year-old {role} is diagnosed with {defect}. What is the appropriate corrective treatment?"
        exp = f"{defect[0].upper() + defect[1:]} is corrected using {ans.lower()}."
        return add_q("medium", "Visual and Hearing Disorders", q, ans, wrongs, exp, "Routine Procedures", diag)

    # ---------------- HARD ----------------
    def b_hard_reflex_latency(r: random.Random) -> bool:
        d_sens = round(r.uniform(0.55, 1.35), 2)
        v_sens = round(r.uniform(45.0, 95.0), 1)
        d_mot = round(r.uniform(0.45, 1.25), 2)
        v_mot = round(r.uniform(55.0, 110.0), 1)
        n_syn = r.choice([2, 3, 4])
        t_syn = round(r.uniform(0.6, 1.4), 1)
        tot_ms = (d_sens / v_sens) * 1000.0 + (d_mot / v_mot) * 1000.0 + n_syn * t_syn
        no_syn = (d_sens / v_sens + d_mot / v_mot) * 1000.0
        diag = {"type": "reflex_arc", "config": {"hide_labels": True}} if r.random() < 0.4 else None
        ans, wrongs = bio_numeric_distractors(
            tot_ms, unit="ms", decimals=2,
            custom_vals=[no_syn, (d_sens / v_sens) * 1000.0 + t_syn, tot_ms * 2.0, tot_ms * 0.5],
        )
        q = (
            f"In a human withdrawal reflex arc, a sensory impulse travels ${d_sens:.2f}\\text{{ m}}$ at ${v_sens:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, "
            f"crosses ${n_syn}$ synapses in the spinal cord (each adding a synaptic delay of ${t_syn:.1f}\\text{{ ms}}$), "
            f"and returns along a ${d_mot:.2f}\\text{{ m}}$ motor axon at ${v_mot:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$. "
            f"Calculate the total neural reflex latency in milliseconds."
        )
        exp = (
            f"Sensory $= {d_sens/v_sens*1000:.2f}\\text{{ ms}}$, synapses $= {n_syn}\\times {t_syn:.1f} = {n_syn*t_syn:.1f}\\text{{ ms}}$, "
            f"motor $= {d_mot/v_mot*1000:.2f}\\text{{ ms}}$. Total $= {tot_ms:.2f}\\text{{ ms}}$."
        )
        return add_q("hard", "Multi-Segment Reflex Arc Latency", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    def b_hard_reaction_braking_distance(r: random.Random) -> bool:
        t_sober = r.randint(240, 420)
        inc_pct = r.randint(35, 95)
        t_impaired_ms = t_sober * (1.0 + inc_pct / 100.0)
        speed_ms = round(r.uniform(16.0, 34.0), 1)
        extra_d = speed_ms * ((t_impaired_ms - t_sober) / 1000.0)
        ans, wrongs = bio_numeric_distractors(
            extra_d, unit="m", decimals=2,
            custom_vals=[speed_ms * (t_impaired_ms / 1000.0), speed_ms * (t_sober / 1000.0), extra_d * 2.0, extra_d * 0.5],
        )
        q = (
            f"A sober driver has a visual reaction time of ${t_sober}\\text{{ ms}}$. Alcohol slows nervous synapse transmission, increasing reaction time by ${inc_pct}\\%$. "
            f"If the car travels at ${speed_ms:.1f}\\text{{ m}}\\cdot\\text{{s}}^{{-1}}$, how many EXTRA metres does the car travel during reaction time alone before the driver touches the brake pedal (to 2 decimal places)?"
        )
        exp = f"Extra delay $\\Delta t = {t_sober} \\times {inc_pct/100:.2f} = {t_impaired_ms - t_sober:.2f}\\text{{ ms}} = {(t_impaired_ms - t_sober)/1000:.5f}\\text{{ s}}$, giving $\\Delta d = {speed_ms:.1f} \\times {(t_impaired_ms-t_sober)/1000:.5f} = {extra_d:.2f}\\text{{ m}}$."
        return add_q("hard", "Reaction Time and Road Safety Data", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_ossicle_amplification(r: random.Random) -> bool:
        a_tymp = round(r.uniform(50.0, 75.0), 1)
        a_oval = round(r.uniform(2.5, 4.2), 1)
        lever = round(r.uniform(1.2, 1.5), 2)
        total_amp = (a_tymp / a_oval) * lever
        diag = {"type": "ear_anatomy", "config": {"show_names": False}} if r.random() < 0.4 else None
        ans, wrongs = bio_numeric_distractors(
            total_amp, unit="times", decimals=1,
            custom_vals=[a_tymp / a_oval, a_oval / a_tymp, total_amp * 2.0, total_amp * 0.5],
        )
        q = (
            f"The human tympanic membrane has an effective area of ${a_tymp:.1f}\\text{{ mm}}^2$, whereas the oval window has an area of ${a_oval:.1f}\\text{{ mm}}^2$. "
            f"Together, the ossicles provide an additional mechanical lever force amplification of ${lever:.2f}\\times$. "
            f"Calculate the total sound pressure amplification factor ($P = F/A$) achieved at the oval window."
        )
        exp = f"Area ratio $= \\frac{{{a_tymp:.1f}}}{{{a_oval:.1f}}} = {a_tymp/a_oval:.2f}$; total pressure amplification $= {a_tymp/a_oval:.2f} \\times {lever:.2f} = {total_amp:.1f}$ times."
        return add_q("hard", "Middle Ear Sound Pressure Amplification", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    def b_easy_reaction_ruler_calc(r: random.Random) -> bool:
        trials = [r.randint(14, 34) for _ in range(3)]
        mean_cm = round(sum(trials) / 3.0, 2)
        stim = r.choice(["a visual ruler drop", "an auditory beep click", "a tactile tap cue"])
        subject = r.choice(["athlete", "learner", "driver", "cyclist", "goalkeeper"])
        art = "an" if subject[0].lower() in "aeiou" else "a"
        q = (
            f"During a Life Sciences practical investigating {stim}, {art} {subject} catches a falling metre stick at "
            f"${trials[0]}\\text{{ cm}}$, ${trials[1]}\\text{{ cm}}$, and ${trials[2]}\\text{{ cm}}$ across three trials. "
            f"Calculate the mean drop distance in $\\text{{cm}}$ (to 2 decimal places)."
        )
        ans, wrongs = bio_numeric_distractors(
            mean_cm, unit=" cm", decimals=2,
            custom_vals=[sum(trials), round(max(trials) - min(trials), 2), round(mean_cm * 1.5, 2), round(mean_cm * 0.5, 2)],
        )
        exp = f"Mean = $({trials[0]} + {trials[1]} + {trials[2]}) / 3 = {mean_cm:.2f}\\text{{ cm}}$."
        return add_q("easy", "Reaction Time Practical", q, ans, wrongs, exp, "Routine Procedures")

    def b_easy_pupil_diameter_pct(r: random.Random) -> bool:
        d_bright = round(r.uniform(2.0, 3.2), 1)
        d_dim = round(r.uniform(5.2, 7.8), 1)
        inc_pct = round(((d_dim - d_bright) / d_bright) * 100.0, 1)
        diag = {"type": "eye_anatomy", "config": {"show_names": False}} if r.random() < 0.35 else None
        q = (
            f"When a person walks from bright sunlight into a dimly lit room, their pupil dilates from a diameter of "
            f"${d_bright:.1f}\\text{{ mm}}$ to ${d_dim:.1f}\\text{{ mm}}$. "
            f"Calculate the percentage increase in pupil diameter."
        )
        ans, wrongs = bio_numeric_distractors(
            inc_pct, unit="%", decimals=1,
            custom_vals=[((d_dim - d_bright) / d_dim) * 100.0, d_dim - d_bright, inc_pct * 0.5, (d_dim / d_bright) * 100.0],
        )
        exp = f"Increase = ${d_dim:.1f} - {d_bright:.1f} = {d_dim - d_bright:.1f}\\text{{ mm}}$; $\\%\\text{{ increase}} = \\frac{{{d_dim - d_bright:.1f}}}{{{d_bright:.1f}}} \\times 100 = {inc_pct:.1f}\\%$."
        return add_q("easy", "Pupillary Mechanism Data", q, ans, wrongs, exp, "Routine Procedures", diag)

    builders = {
        "easy": [
            b_easy_eye_ear_parts,
            b_easy_reflex_pathway,
            b_easy_brain_regions,
            b_easy_reaction_ruler_calc,
            b_easy_reaction_ruler_calc,
            b_easy_reaction_ruler_calc,
            b_easy_pupil_diameter_pct,
            b_easy_pupil_diameter_pct,
            b_easy_pupil_diameter_pct,
        ],
        "medium": [b_med_conduction_speed, b_med_conduction_speed, b_med_conduction_speed, b_med_accommodation_pupil, b_med_sensory_disorders],
        "hard": [b_hard_reflex_latency, b_hard_reaction_braking_distance, b_hard_ossicle_amplification],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/life_sciences/paper1_life_environment_humans.json"))
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
