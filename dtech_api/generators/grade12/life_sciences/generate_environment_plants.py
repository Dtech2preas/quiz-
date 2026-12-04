import json
import os
import random
import sys
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _life_common import (
    bio_numeric_distractors,
    get_target_counts,
    make_adder,
    run_balanced_builders,
)

TOPIC_LABEL = "Responding to the Environment (Plants)"
PAPER = "Paper 1"


def generate_questions() -> List[Dict]:
    rng = random.Random(random.getrandbits(64))

    targets = get_target_counts(300, 500, 200)
    questions: List[Dict] = []
    seen_texts = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen_texts, counts, targets, TOPIC_LABEL, PAPER)

    # ── EASY POOL ─────────────────────────────────────────────────────────────
    HORMONES = [
        (
            "Auxins",
            "promoting cell elongation on the shaded side of stems and apical dominance",
            "Phototropism and geotropism stem elongation",
            ["Abscisic acid", "Gibberellins", "Adrenalin", "Aldosterone", "Prolactin", "Insulin"],
        ),
        (
            "Gibberellins",
            "stimulating stem elongation, seed germination, and fruit development",
            "Breaking seed dormancy and bolting of dwarf stems",
            ["Abscisic acid", "Auxins", "Glucagon", "Progesterone", "Thyreotrophin", "ADH"],
        ),
        (
            "Abscisic acid",
            "inducing seed dormancy and promoting stomatal closure during water stress",
            "Inhibiting growth during winter dormancy or drought",
            ["Auxins", "Gibberellins", "Oestrogen", "Thyroxin", "Testosterone", "Growth hormone"],
        ),
    ]

    DEFENCES = [
        ("thorns, spines, or prickles on stems and leaves", "mechanical physical deterrence against large herbivores", "Mechanical defence",
         ["Chemical defence", "Phototropic bending", "Apical dominance", "Hydrotropism", "Seed dormancy"]),
        ("tannins that bind digestive proteins and taste bitter", "making leaves unpalatable and indigestible to browsing mammals", "Chemical defence",
         ["Mechanical defence", "Geotropism", "Parthenocarpy", "Etiolation", "Apical dominance"]),
        ("alkaloids and toxic glycosides inside leaf vacuoles", "poisoning insects and grazing herbivores that ingest the foliage", "Chemical defence",
         ["Mechanical defence", "Negative phototropism", "Seed germination", "Positive geotropism", "Root elongation"]),
        ("thick waxy cuticles and dense trichome hairs", "reducing both transpiration and access by sap-sucking insects", "Structural mechanical barrier",
         ["Systemic hormone release", "Root gravitropism", "Ethylene ripening", "Apical inhibition", "Photoperiodism"]),
    ]

    TROPISMS = [
        ("positive phototropism", "stem tip", "unilateral sunlight", "towards the light source",
         ["negative phototropism", "positive geotropism", "negative geotropism", "hydrotropism", "thigmotropism"]),
        ("positive geotropism", "young radicle root", "gravity", "downwards into the soil",
         ["negative geotropism", "positive phototropism", "negative phototropism", "apical dominance", "seed dormancy"]),
        ("negative geotropism", "young shoot plumule", "gravity", "upwards away from the soil surface",
         ["positive geotropism", "positive phototropism", "negative phototropism", "chemotropism", "dormancy"]),
        ("negative phototropism", "root tip exposed to unilateral light", "unilateral light", "away from the light source",
         ["positive phototropism", "negative geotropism", "positive geotropism", "parthenocarpy", "abscission"]),
    ]

    def b_easy_hormone_role(r: random.Random) -> bool:
        plant = r.choice(["maize seedling", "bean stem", "sunflower shoot", "pea plant", "tomato stem", "citrus twig", "wheat coleoptile"])
        h, role, ex, wrs = r.choice(HORMONES)
        if r.random() < 0.5:
            q = f"In a {plant}, which plant growth substance is directly responsible for {role}?"
            return add_q("easy", "Plant Hormones", q, h, wrs,
                         f"{h} is the CAPS-prescribed plant hormone responsible for {role}.", "Knowledge")
        q = f"What is the primary physiological effect of {h} on a {plant} ({ex.lower()})?"
        other_roles = [x[1].capitalize() for x in HORMONES if x[0] != h] + [
            "Promoting rapid chlorophyll breakdown for root uptake only",
            "Increasing root-hair ATP active transport of atmospheric nitrogen gas",
            "Stimulating mitotic spindle destruction in dormant guard cells",
            "Triggering immediate xylem vessel lignification at the root cap",
        ]
        return add_q("easy", "Plant Hormones", q, role.capitalize(), other_roles,
                     f"According to Grade 12 CAPS Life Sciences, {h} regulates {role}.", "Comprehension")

    def b_easy_tropism_def(r: random.Random) -> bool:
        trop, organ, stim, dir_txt, wrs = r.choice(TROPISMS)
        species = r.choice(["bean", "sunflower", "oat", "maize", "radish", "pea", "lupin"])
        q = (f"A {species} {organ} bends {dir_txt} when exposed to {stim}. "
             f"What is this growth movement called?")
        return add_q("easy", "Tropisms", q, trop.capitalize(), [w.capitalize() for w in wrs],
                     f"Growth of a plant organ in response to {stim} where the {organ} grows {dir_txt} is {trop}.", "Knowledge")

    def b_easy_defence(r: random.Random) -> bool:
        feat, mech, cls, wrs = r.choice(DEFENCES)
        tree = r.choice(["Acacia", "Aloe", "Euphorbia", "Protea", "Stinging nettle", "Wild olive"])
        q = (f"Indigenous {tree} plants develop {feat}, functioning by {mech}. "
             f"How is this plant defence mechanism classified?")
        return add_q("easy", "Plant Defences", q, cls, wrs,
                     f"Developing {feat} provides {mech}, classified as a {cls.lower()}.", "Knowledge")

    def b_easy_stem_elongation_pct(r: random.Random) -> bool:
        # Continuous measurement parameters -> drives high cross-seed uniqueness
        init_mm = round(r.uniform(12.0, 48.0), 1)
        growth_mm = round(r.uniform(3.0, 26.5), 1)
        final_mm = round(init_mm + growth_mm, 1)
        pct = round((growth_mm / init_mm) * 100.0, 1)
        hormone = r.choice(["gibberellin", "auxin"])
        species = r.choice(["pea", "bean", "maize", "oat", "tomato", "barley"])
        q = (f"A {species} stem initially measured ${init_mm}\\text{{ mm}}$. After treatment with {hormone} solution "
             f"for $7$ days, its length reached ${final_mm}\\text{{ mm}}$. "
             f"Calculate the percentage increase in stem length.")
        ans, wrs = bio_numeric_distractors(pct, unit="%", decimals=1, custom_vals=[
            round((growth_mm / final_mm) * 100.0, 1),
            round((final_mm / init_mm) * 100.0, 1),
            round(growth_mm, 1),
            round(pct * 0.5, 1),
            round(pct + 12.0, 1),
        ])
        return add_q("easy", "Hormone Elongation", q, ans, wrs,
                     f"Increase = ${final_mm} - {init_mm} = {growth_mm}\\text{{ mm}}$. Percentage increase = $({growth_mm}/{init_mm}) \\times 100 = {pct}\\%$.",
                     "Routine Procedures")

    def b_easy_shaded_vs_lit_diff(r: random.Random) -> bool:
        lit_mm = round(r.uniform(4.0, 14.0), 1)
        extra = round(r.uniform(4.5, 18.0), 1)
        shaded_mm = round(lit_mm + extra, 1)
        seedling = r.choice(["oat coleoptile", "maize shoot", "sunflower stem", "bean epicotyl"])
        q = (f"A {seedling} illuminated from one side grew by ${lit_mm}\\text{{ mm}}$ on the illuminated side and "
             f"${shaded_mm}\\text{{ mm}}$ on the shaded side over $48$ hours. "
             f"How much greater was cell elongation on the shaded side, and why?")
        ans = f"${round(extra, 1)}\\text{{ mm}}$ more; higher auxin concentration stimulated faster elongation"
        wrs = [
            f"${round(extra, 1)}\\text{{ mm}}$ more; higher auxin concentration inhibited shaded elongation",
            f"${round(lit_mm + shaded_mm, 1)}\\text{{ mm}}$ more; gibberellins migrated to the illuminated side",
            f"${round(extra * 0.5, 1)}\\text{{ mm}}$ more; abscisic acid promoted mitosis on the shaded side",
            f"${round(shaded_mm, 1)}\\text{{ mm}}$ more; light directly destroyed cellulose cell walls",
            f"${round(extra + 2.5, 1)}\\text{{ mm}}$ more; auxins cannot cross phloem sieve plates",
        ]
        return add_q("easy", "Phototropism", q, ans, wrs,
                     f"Difference = ${shaded_mm} - {lit_mm} = {round(extra, 1)}\\text{{ mm}}$. Auxins migrate laterally to the shaded side of a stem, stimulating greater cell elongation there.",
                     "Comprehension")

    # ── MEDIUM POOL ───────────────────────────────────────────────────────────
    COLEOPTILE_EXPS = [
        (
            "tip removed and discarded completely",
            "No upward growth and no bending towards unilateral light",
            "auxins are produced in the apical meristem of the shoot tip",
            [
                "Bending strongly towards the light source within hours",
                "Rapid bending away from the light source",
                "Normal upward straight growth equal to the intact control",
                "Formation of lateral roots directly at the cut stump",
            ],
        ),
        (
            "tip covered with an opaque foil cap",
            "Grows straight upwards without bending towards unilateral light",
            "the shoot tip acts as the photoreceptor detecting the direction of light",
            [
                "Bends sharply towards the unilateral light source",
                "Stops growing completely because photosynthesis stops",
                "Bends away from light due to abscisic acid accumulation",
                "Develops lateral side-branches immediately below the cap",
            ],
        ),
        (
            "tip covered with a transparent glass cap",
            "Grows and bends towards the unilateral light source",
            "light passes through the transparent cap so auxin still migrates to the shaded side",
            [
                "Grows straight up without any bending response",
                "Dies due to total lack of oxygen diffusion",
                "Bends away from light due to negative phototropism",
                "Stops cell division below the zone of elongation",
            ],
        ),
        (
            "tip severed and replaced onto an impermeable mica sheet above the stump",
            "No further bending or stem elongation below the mica sheet",
            "mica is impermeable and blocks downward diffusion of water-soluble auxins",
            [
                "Normal bending towards the light because mica conducts auxins",
                "Rapid bending away from light due to auxin accumulation below the mica",
                "Accelerated elongation because mica stimulates gibberellin secretion",
                "Immediate root formation above the mica barrier",
            ],
        ),
        (
            "tip severed and placed back onto a permeable agar block on the stump",
            "Grows and bends normally towards unilateral light",
            "auxin diffuses cleanly through permeable agar into the zone of elongation",
            [
                "Stops growing because agar permanently absorbs and destroys auxin",
                "Grows straight up with zero phototropic response",
                "Bends away from light because agar reverses auxin polarity",
                "Wilts immediately as xylem water flow halts",
            ],
        ),
        (
            "mica sheet inserted only on the shaded half just below the tip",
            "Fails to bend towards the light source",
            "blocking the shaded side prevents extra auxin from reaching shaded cells",
            [
                "Bends even more sharply towards the light source",
                "Bends straight downwards due to positive geotropism",
                "Bends away from the light because lit cells elongate faster",
                "Stops chlorophyll synthesis throughout the entire seedling",
            ],
        ),
    ]

    def b_med_coleoptile(r: random.Random) -> bool:
        treat, obs, reason, wrs = r.choice(COLEOPTILE_EXPS)
        hours = r.randint(24, 72)
        plant = r.choice(["oat coleoptile", "maize seedling", "canary grass shoot", "wheat coleoptile"])
        if r.random() < 0.55:
            q = (f"In a phototropism investigation, a {plant} has its {treat}, and is then exposed "
                 f"to unilateral light for ${hours}$ hours. What result will be observed?")
            return add_q("medium", "Phototropism Investigations", q, obs, wrs,
                         f"Observed result: {obs.lower()}, because {reason}.", "Application")
        q = (f"After ${hours}$ hours in unilateral light, a {plant} with its {treat} shows: "
             f"\"{obs}\". Which conclusion is scientifically valid?")
        correct = reason.capitalize()
        w_conc = [
            "Roots supply auxins upwards through xylem transpiration",
            "Light destroys chlorophyll faster on the shaded side of the stem",
            "Abscisic acid travels upwards from soil to bend the apical tip",
            "Unilateral light causes equal mitosis on both illuminated and shaded sides",
            "Cellulose microfibrils melt on the shaded epidermis when cooled",
        ]
        return add_q("medium", "Phototropism Investigations", q, correct, w_conc,
                     f"This experimental setup demonstrates that {reason}.", "Analysis")

    def b_med_clinostat_geotropism(r: random.Random) -> bool:
        wound = r.choice(["switched ON and rotating slowly continuously", "switched OFF and kept stationary horizontally"])
        organ = r.choice(["radicle (young root)", "plumule (young stem)"])
        dark_h = r.randint(24, 60)
        if "ON" in wound:
            obs = "Grows straight horizontally with no downward or upward curvature"
            reason = "continuous rotation exposes all sides equally to gravity so auxin remains uniformly distributed"
            wrs = [
                "Radicle bends sharply downwards while the plumule bends sharply upwards",
                "Both radicle and plumule bend downwards towards the centre of the cork disc",
                "Plumule bends towards the motor and radicle bends upwards",
                "Auxins migrate to the top side only, stopping all growth",
                "Seedling dies because rotation stops cellular respiration",
            ]
        else:
            if "radicle" in organ:
                obs = "Grows downwards towards gravity (positive geotropism)"
                reason = "high auxin accumulates on the lower side of the root, inhibiting cell elongation there so the upper side grows faster"
                wrs = [
                    "Grows upwards because high auxin stimulates lower root cells faster",
                    "Grows straight horizontally because roots ignore gravitational stimuli",
                    "Grows upwards because abscisic acid stimulates lower root cortex cells",
                    "Stops growing completely because gravity destroys root-cap auxins",
                    "Curls into a spiral away from moist cotton wool",
                ]
            else:
                obs = "Grows upwards away from gravity (negative geotropism)"
                reason = "high auxin accumulates on the lower side of the stem, stimulating faster cell elongation there than on the upper side"
                wrs = [
                    "Grows downwards because high auxin inhibits stem cell elongation",
                    "Grows straight horizontally because light is absent in the dark box",
                    "Grows downwards due to positive geotropism of chlorophyllous stems",
                    "Stops elongating because auxins only work in bright sunlight",
                    "Bends sideways towards the clinostat spindle",
                ]
        q = (f"A germinating bean seedling is pinned horizontally onto a clinostat cork disc inside a light-tight dark box "
             f"with the clinostat motor {wound} for ${dark_h}$ hours. How will the {organ} respond?")
        return add_q("medium", "Geotropism & Clinostat", q, obs, wrs,
                     f"Result: {obs}. Mechanism: {reason}.", "Application")

    def b_med_shaded_lit_ratio_calc(r: random.Random) -> bool:
        # Arbitrary auxin percentages or cell lengths with random numbers
        total_aux = r.randint(100, 360)
        shaded_pct = r.randint(58, 78)
        lit_pct = 100 - shaded_pct
        shaded_units = round(total_aux * shaded_pct / 100.0, 1)
        lit_units = round(total_aux - shaded_units, 1)
        ratio_val = round(shaded_units / lit_units, 2)
        plant = r.choice(["coleoptile", "young dicot shoot", "sunflower hypocotyl", "pea epicotyl"])
        q = (f"In a phototropism assay on a {plant}, the shoot tip produces ${total_aux}$ arbitrary units of auxin. "
             f"Under unilateral light, ${shaded_pct}\\%$ redistributes to the shaded side and ${lit_pct}\\%$ remains on the illuminated side. "
             f"Calculate the ratio of shaded-side auxin to illuminated-side auxin (expressed as a decimal to 2 decimal places).")
        ans, wrs = bio_numeric_distractors(ratio_val, unit="", decimals=2, custom_vals=[
            round(lit_units / shaded_units, 2),
            round(shaded_pct / 100.0, 2),
            round(shaded_units - lit_units, 2),
            round(ratio_val + 0.45, 2),
            round(ratio_val * 0.5, 2),
        ])
        return add_q("medium", "Auxin Redistribution", q, ans, wrs,
                     f"Shaded auxin = ${shaded_units}$, illuminated auxin = ${lit_units}$. Ratio = ${shaded_units}/{lit_units} = {ratio_val}$.",
                     "Routine Procedures")

    def b_med_stem_vs_root_auxin_conc(r: random.Random) -> bool:
        # DBE classic: lower side of stem stimulated by high auxin; lower side of root inhibited by high auxin
        conc_high = r.choice(["10^{-4}", "10^{-3}", "5 \\times 10^{-4}", "10^{-2}"])
        low_mm_stem = round(r.uniform(6.0, 14.0), 1)
        up_mm_stem = round(r.uniform(2.0, 5.2), 1)
        low_mm_root = round(r.uniform(1.2, 3.0), 1)
        up_mm_root = round(r.uniform(5.5, 11.0), 1)
        if r.random() < 0.5:
            q = (f"When a horizontal seedling accumulates ${conc_high}\\text{{ ppm}}$ auxin on the lower side, "
                 f"the stem lower side grows ${low_mm_stem}\\text{{ mm}}$ while its upper side grows ${up_mm_stem}\\text{{ mm}}$; "
                 f"meanwhile the root lower side grows ${low_mm_root}\\text{{ mm}}$ while its upper side grows ${up_mm_root}\\text{{ mm}}$. "
                 f"Explain why the SAME high auxin concentration produces opposite bending in stems and roots.")
            ans = "High auxin stimulates stem cell elongation but inhibits root cell elongation"
            wrs = [
                "High auxin inhibits stem cell elongation but stimulates root cell elongation",
                "Auxin travels upwards in stems by gravity and downwards in roots by light",
                "Root cells contain gibberellins only, whereas stems contain abscisic acid only",
                "Stem upper side grows faster than lower side, pushing the stem upwards",
                "Root lower side grows faster than upper side, bending the root downwards",
            ]
        else:
            stem_diff_pct = round(((low_mm_stem - up_mm_stem) / up_mm_stem) * 100.0, 1)
            q = (f"In a horizontal stem placed in the dark, auxin accumulates on the lower side (${conc_high}\\text{{ ppm}}$), "
                 f"causing the upper side to grow ${up_mm_stem}\\text{{ mm}}$ and the lower side to grow ${low_mm_stem}\\text{{ mm}}$. "
                 f"By what percentage does lower-side elongation exceed upper-side elongation?")
            ans, wrs = bio_numeric_distractors(stem_diff_pct, unit="%", decimals=1, custom_vals=[
                round(((low_mm_stem - up_mm_stem) / low_mm_stem) * 100.0, 1),
                round((low_mm_stem / up_mm_stem) * 100.0, 1),
                round(low_mm_stem - up_mm_stem, 1),
                round(stem_diff_pct * 0.5, 1),
            ])
        return add_q("medium", "Geotropism Mechanism", q, ans, wrs,
                     "Stems have a higher optimal auxin threshold than roots: high auxin on the lower side stimulates stem elongation (upward bend) but inhibits root elongation (downward bend).",
                     "Analysis")

    def b_med_apical_dominance_qual(r: random.Random) -> bool:
        shrub = r.choice(["rose bush", "tea plant", "hedge shrub", "privet hedge", "chrysanthemum", "basil plant"])
        if r.random() < 0.5:
            q = (f"A gardener prunes the terminal apical buds off a {shrub} to encourage a denser, bushier shape. "
                 f"Why do lateral buds grow rapidly after pruning?")
            ans = "Removing the apical bud eliminates apical dominance by lowering auxin inhibition on lateral buds"
            wrs = [
                "Pruning injects gibberellins directly from the air into root nodules",
                "Abscisic acid rises rapidly from the roots to trigger lateral mitosis",
                "Pruning halts transpiration so sugar concentrates in the lateral stomata",
                "Auxins migrate from lateral buds into the pruned stump to close the wound",
                "Eliminating the apical bud stops phototropism so leaves turn horizontal",
            ]
        else:
            q = (f"Why do commercial herbicides containing high synthetic concentrations of 2,4-D (synthetic auxin) "
                 f"selectively kill broad-leaved dicotyledonous weeds in a grass lawn?")
            ans = "Excessively high auxin concentrations overstimulate abnormal disordered growth and metabolic exhaustion in dicot weeds"
            wrs = [
                "Synthetic auxins permanently close dicot stomata for 12 months while opening monocot stomata",
                "Grass leaves contain thorns that physically block liquid 2,4-D droplets",
                "2,4-D converts broadleaf chlorophyll into toxic abscisic acid crystals immediately",
                "Monocot roots digest synthetic auxins into atmospheric oxygen",
                "High auxin lowers soil pH strictly beneath dicot weeds without touching grasses",
            ]
        return add_q("medium", "Apical Dominance & Weedkillers", q, ans, wrs,
                     "Apical auxins suppress lateral bud outgrowth (apical dominance); artificially extreme auxin concentrations act as selective dicot weedkillers.",
                     "Application")

    # ── HARD POOL ─────────────────────────────────────────────────────────────
    def b_hard_auxin_dose_response_math(r: random.Random) -> bool:
        # Stem vs root % stimulation / inhibition calculation at specific ppm
        base_mm = round(r.uniform(10.0, 25.0), 1)
        stim_pct = r.randint(35, 115)
        inhib_pct = r.randint(25, 65)
        stem_final = round(base_mm * (1.0 + stim_pct / 100.0), 2)
        root_final = round(base_mm * (1.0 - inhib_pct / 100.0), 2)
        ratio_sf_rf = round(stem_final / root_final, 2)
        conc = r.choice([10, 50, 100, 200, 500])
        q = (f"Stem and root segments initially measuring ${base_mm}\\text{{ mm}}$ are immersed in a ${conc}\\text{{ ppm}}$ auxin solution. "
             f"At this concentration, stem elongation is stimulated by ${stim_pct}\\%$ relative to the baseline length, whereas root elongation is inhibited by ${inhib_pct}\\%$. "
             f"Calculate the ratio of final stem segment length to final root segment length (to 2 decimal places).")
        ans, wrs = bio_numeric_distractors(ratio_sf_rf, unit="", decimals=2, custom_vals=[
            round(root_final / stem_final, 2),
            round(stim_pct / inhib_pct, 2),
            round((1.0 + stim_pct / 100.0), 2),
            round(stem_final - root_final, 2),
            round(ratio_sf_rf + 0.65, 2),
        ])
        return add_q("hard", "Dose-Response Analysis", q, ans, wrs,
                     f"Stem length = ${base_mm} \\times (1 + {stim_pct}/100) = {stem_final}\\text{{ mm}}$; root length = ${base_mm} \\times (1 - {inhib_pct}/100) = {root_final}\\text{{ mm}}$. Ratio = ${stem_final}/{root_final} = {ratio_val_str(ratio_sf_rf)}$.",
                     "Analysis")

    def ratio_val_str(x: float) -> str:
        return f"{x:.2f}"

    def b_hard_apical_rate_math(r: random.Random) -> bool:
        days = r.randint(6, 16)
        init_bud = round(r.uniform(2.0, 5.5), 1)
        intact_final = round(init_bud + r.uniform(0.6, 2.2), 1)
        decap_rate = round(r.uniform(1.4, 3.8), 2)
        decap_final = round(init_bud + decap_rate * days, 2)
        decap_auxin_paste_final = round(init_bud + r.uniform(0.7, 2.4), 1)
        intact_rate = round((intact_final - init_bud) / days, 2)
        plant = r.choice(["hibiscus", "coleus", "tomato", "pea", "bean"])
        q = (f"In an apical dominance experiment on {plant} plants over ${days}$ days, lateral buds all start at ${init_bud}\\text{{ mm}}$. "
             f"Group A (intact apical bud) reaches ${intact_final}\\text{{ mm}}$; Group B (apical bud removed, plain lanolin paste) reaches ${decap_final}\\text{{ mm}}$; "
             f"Group C (apical bud removed, auxin-lanolin paste) reaches ${decap_auxin_paste_final}\\text{{ mm}}$. "
             f"Calculate the mean lateral bud growth rate in Group B in $\\text{{mm/day}}$ (to 2 decimal places).")
        ans, wrs = bio_numeric_distractors(decap_rate, unit=" mm/day", decimals=2, custom_vals=[
            round(decap_final / days, 2),
            round(decap_final - init_bud, 2),
            intact_rate,
            round(decap_rate * 0.5, 2),
            round(decap_rate + 0.75, 2),
        ])
        return add_q("hard", "Experimental Calculations", q, ans, wrs,
                     f"Group B net growth = ${decap_final} - {init_bud} = {round(decap_final - init_bud, 2)}\\text{{ mm}}$ over ${days}$ days $\\implies {decap_rate}\\text{{ mm/day}}$. Group C confirms auxin from the apex caused the inhibition.",
                     "Analysis")

    def b_hard_experimental_validity(r: random.Random) -> bool:
        factor = r.choice([
            ("same species, initial coleoptile height, light intensity, and temperature across all groups",
             "valid and fair comparison of the independent variable alone"),
            ("only 1 seedling per treatment group instead of 20 replicates",
             "unreliable results susceptible to individual genetic anomalies"),
            ("an unheated control group while the auxin-paste group sat next to a warm sunny window",
             "confounded variables because temperature and light were not kept constant"),
            ("measuring final stem bending angle from multiple replicates and calculating a mean",
             "improved reliability by reducing random measurement variation"),
        ])
        n_seed = r.randint(10, 40)
        hours = r.randint(24, 72)
        plant = r.choice(["oat coleoptiles", "maize seedlings", "sunflower shoots", "bean radicles"])
        q = (f"A Grade 12 learner investigates auxin effects in {plant} over ${hours}$ hours using {factor[0]} "
             f"(baseline study target: ${n_seed}$ specimens). Which experimental design assessment accurately describes this choice?")
        ans = factor[1].capitalize()
        others = [
            "Proves gibberellins replace auxin completely in root tips",
            "Eliminates the need for any intact untreated control group",
            "Guarantees zero statistical error even with one specimen",
            "Converts dependent variables into independent variables automatically",
            "Increases plant photosynthesis by disabling dark respiration",
        ]
        if "unreliable" not in ans.lower() and "confounded" not in ans.lower():
            others.append("Introduces fatal bias making the data unpublishable")
        else:
            others.append("Valid and fair comparison proving the hypothesis unconditionally")
        return add_q("hard", "Experimental Design", q, ans, others,
                     f"Scientific investigation evaluation: using {factor[0]} directly leads to {factor[1]}.",
                     "Evaluation")

    def b_hard_dormancy_germination_math(r: random.Random) -> bool:
        n_seeds = r.choice([40, 50, 60, 80, 100, 120, 150, 200])
        aba_germ = r.randint(2, max(4, n_seeds // 12))
        ga_germ = r.randint(int(n_seeds * 0.72), int(n_seeds * 0.96))
        ctrl_germ = r.randint(int(n_seeds * 0.35), int(n_seeds * 0.58))
        diff_pct = round(((ga_germ - aba_germ) / n_seeds) * 100.0, 1)
        species = r.choice(["barley", "lettuce", "maize", "wheat", "rooibos", "sorghum"])
        q = (f"Batches of ${n_seeds}$ dormant {species} seeds are soaked for $48$ hours in water (control: ${ctrl_germ}$ germinated), "
             f"gibberellin solution (${ga_germ}$ germinated), or abscisic acid solution (${aba_germ}$ germinated). "
             f"Calculate the percentage-point difference in germination success between the gibberellin and abscisic acid treatments.")
        ans, wrs = bio_numeric_distractors(diff_pct, unit="%", decimals=1, custom_vals=[
            round(((ga_germ - ctrl_germ) / n_seeds) * 100.0, 1),
            round((ga_germ / n_seeds) * 100.0, 1),
            round((aba_germ / n_seeds) * 100.0, 1),
            round(float(ga_germ - aba_germ), 1),
            round(diff_pct * 0.5, 1),
        ])
        return add_q("hard", "Hormonal Antagonism", q, ans, wrs,
                     f"GA germination = ${round(ga_germ/n_seeds*100,1)}\\%$; ABA germination = ${round(aba_germ/n_seeds*100,1)}\\%$. Difference = ${diff_pct}\\%$ (hormonal antagonism).",
                     "Analysis")

    builders = {
        "easy": [
            b_easy_hormone_role,
            b_easy_tropism_def,
            b_easy_defence,
            b_easy_stem_elongation_pct,
            b_easy_stem_elongation_pct,
            b_easy_stem_elongation_pct,
            b_easy_shaded_vs_lit_diff,
            b_easy_shaded_vs_lit_diff,
            b_easy_shaded_vs_lit_diff,
        ],
        "medium": [
            b_med_coleoptile,
            b_med_clinostat_geotropism,
            b_med_clinostat_geotropism,
            b_med_shaded_lit_ratio_calc,
            b_med_shaded_lit_ratio_calc,
            b_med_shaded_lit_ratio_calc,
            b_med_stem_vs_root_auxin_conc,
            b_med_stem_vs_root_auxin_conc,
            b_med_apical_dominance_qual,
        ],
        "hard": [
            b_hard_auxin_dose_response_math,
            b_hard_auxin_dose_response_math,
            b_hard_auxin_dose_response_math,
            b_hard_apical_rate_math,
            b_hard_apical_rate_math,
            b_hard_apical_rate_math,
            b_hard_experimental_validity,
            b_hard_dormancy_germination_math,
            b_hard_dormancy_germination_math,
        ],
    }

    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    qs = generate_questions()
    out_path = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/life_sciences/paper1_life_environment_plants.json")
    )
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(qs, f, indent=2)
    print(f"Generated {len(qs)} questions in {out_path}")
