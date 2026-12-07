"""Grade 12 Life Sciences (Paper 1) — Reproduction in Vertebrates generator."""

from __future__ import annotations

import json
import math
import os
import random
import time

from _life_common import (
    bio_numeric_distractors,
    get_target_counts,
    make_adder,
    run_balanced_builders,
)

TOPIC_LABEL = "Reproduction in Vertebrates"

AMNIOTIC_STRUCTURES = [
    ("Amnion", "encloses the amniotic fluid cavity, cushioning the embryo against mechanical shock and preventing desiccation"),
    ("Allantois", "stores nitrogenous metabolic waste products and acts as a gaseous-exchange surface beneath the shell"),
    ("Chorion", "lines the inner shell and collaborates with the allantois to facilitate O₂/CO₂ gaseous exchange"),
    ("Yolk sac", "contains nutrient-rich lipids and proteins that nourish the developing embryo until hatching"),
    ("Calcareous porous shell", "protects the embryo physically while permitting diffusion of respiratory gases"),
    ("Albumen (egg white)", "supplies water and supplementary protein while cushioning the yolk and embryo"),
]

STRATEGIES = [
    ("Ovipary", "eggs are laid outside the female's body and embryonic nutrition comes solely from egg yolk", ["Vivipary", "Ovovivipary", "Parthenogenesis", "External budding", "Asexual binary fission"]),
    ("Ovovivipary", "fertilised eggs develop inside the female's body nourished strictly by egg yolk, hatching internally before live birth", ["Ovipary", "Vivipary", "External fertilisation", "Precocial altriciality", "Metamorphosis"]),
    ("Vivipary", "embryo develops inside the mother's uterus receiving nutrients directly across a placenta", ["Ovipary", "Ovovivipary", "External fertilisation", "Amniotic yolk-only feeding", "Spore formation"]),
    ("Precocial development", "hatchlings emerge well-developed with open eyes, down feathers, and ability to move and feed immediately", ["Altricial development", "Ovovivipary", "External fertilisation", "Metamorphosis", "Polyploidy"]),
    ("Altricial development", "hatchlings are born/hatched blind, naked, and helpless, requiring prolonged parental feeding", ["Precocial development", "Vivipary", "External fertilisation", "Amniotic independence", "Internal yolk feeding"]),
]


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 1")

    # ---------------- EASY ----------------
    def b_easy_amniotic_egg(r: random.Random) -> bool:
        struct, func = r.choice(AMNIOTIC_STRUCTURES)
        sp = r.choice(["reptiles (e.g. crocodiles)", "birds (e.g. ostrich)", "land tortoises", "chameleons", "domestic fowls", "sea turtles"])
        egg_m = round(r.uniform(35.0, 120.0), 1)
        all_names = [s[0] for s in AMNIOTIC_STRUCTURES]
        wrongs = [x for x in all_names if x != struct]
        if r.random() < 0.5:
            q = f"In the amniotic egg of {sp} (egg mass $\\approx {egg_m:.1f}\\text{{ g}}$), which structure {func}?"
            exp = f"In an amniotic egg, the {struct.lower()} {func}."
            ans = struct
        else:
            q = f"What is the primary biological role of the {struct.lower()} in a ${egg_m:.1f}\\text{{ g}}$ amniotic egg of {sp}?"
            ans = func[0].upper() + func[1:]
            wrongs = [s[1][0].upper() + s[1][1:] for s in AMNIOTIC_STRUCTURES if s[0] != struct]
            exp = f"The {struct.lower()} {func}."
        return add_q("easy", "Amniotic Egg Adaptations", q, ans, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_strategy_classification(r: random.Random) -> bool:
        strat, defn, wrongs = r.choice(STRATEGIES)
        examples = {
            "Ovipary": [("African clawed frogs", 500, 2000), ("most bony fish", 200, 5000), ("ostriches", 8, 15), ("Nile crocodiles", 25, 60), ("penguins", 1, 2)],
            "Ovovivipary": [("puff adders (Bitis arietans)", 15, 40), ("sand tiger sharks", 1, 2), ("guppies", 20, 60), ("Cape skinks", 4, 12)],
            "Vivipary": [("humans", 1, 2), ("African elephants", 1, 1), ("lions", 2, 4), ("whales", 1, 1), ("impala", 1, 1)],
            "Precocial development": [("ducklings", 6, 12), ("ostrich chicks", 8, 15), ("guineafowl chicks", 8, 15), ("megapode chicks", 10, 20)],
            "Altricial development": [("newly hatched owls", 2, 5), ("baby sparrows", 3, 5), ("eagle chicks", 1, 2), ("pigeon squabs", 2, 2)],
        }
        ex, lo_off, hi_off = r.choice(examples[strat])
        n_off = r.randint(lo_off, hi_off)
        off_txt = "typically 1 offspring per birth" if lo_off == 1 and hi_off == 1 else f"typical brood/clutch of {n_off}"
        ctx = r.choice([
            "In Southern African zoology", "During a vertebrate biology survey", "In CAPS Grade 12 Life Sciences",
            "In evolutionary reproduction", "In comparative vertebrate studies", "In a field biology assessment",
            "In ecological life-history studies", "In wildlife reproduction", "During biodiversity revision",
            "In animal physiology", "In developmental biology", "In terrestrial and aquatic fauna",
        ])
        q = f"{ctx}, for vertebrates such as {ex} ({off_txt}), {defn}. Identify this reproductive/developmental strategy."
        exp = f"{ex.capitalize()} illustrate {strat.lower()}, where {defn}."
        return add_q("easy", "Vertebrate Reproductive Strategies", q, strat, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_fertilisation_water(r: random.Random) -> bool:
        clutch = r.randint(400, 6500)
        if r.random() < 0.55:
            sp = r.choice(["platanna frog", "tilapia fish", "African bullfrog", "carp"])
            q = (
                f"A female {sp} releases ${clutch}$ unfertilised eggs directly into pond water while the male releases sperm over them. "
                f"Why must these aquatic vertebrates produce such huge numbers of gametes compared to terrestrial mammals?"
            )
            ans = "External fertilisation exposes gametes to predation, water currents, and low collision odds, so high gamete output compensates for heavy mortality."
            wrongs = [
                "Internal fertilisation destroys 99% of embryos before cleavage.",
                "Amphibian eggs have thick calcareous shells that block sperm entry.",
                "External fertilisation provides extensive parental care that feeds every tadpole.",
                "Water prevents mitosis from occurring inside fertilised zygotes.",
                "Every single egg must produce four identical placental fetuses.",
            ]
            exp = "External fertilisation lacks internal protection and suffers severe dilution and predation loss, requiring huge gamete production."
        else:
            q = (
                f"How did internal fertilisation together with the amniotic egg (clutch size ${r.randint(2, 18)}$) enable reptiles and birds to reproduce on dry land?"
            )
            ans = "Internal fertilisation avoids desiccation of gametes, while the fluid-filled amniotic egg provides an enclosed aquatic environment for the embryo."
            wrongs = [
                "Reptile sperm swim across dry air to fertilise unlaid eggs externally.",
                "Amniotic eggs absorb liquid pond water through a waterproof rubber shell.",
                "Internal fertilisation increases gamete number into the millions per mating.",
                "Calcareous shells allow embryos to photosynthesise directly.",
                "Reptiles use placental umbilical cords anchored into soil.",
            ]
            exp = "Internal fertilisation shields gametes inside the female body, and the amnion prevents the terrestrial embryo from drying out."
        return add_q("easy", "External vs Internal Fertilisation", q, ans, wrongs, exp, "Knowledge / Comprehension")

    # ---------------- MEDIUM ----------------
    def b_med_survival_rate(r: random.Random) -> bool:
        n_eggs = r.randint(400, 4800)
        pct_fert = r.randint(55, 92)
        pct_adult = round(r.uniform(1.5, 14.0), 1)
        surv_adults = n_eggs * (pct_fert / 100.0) * (pct_adult / 100.0)
        ans, wrongs = bio_numeric_distractors(
            surv_adults, unit="adults", decimals=1,
            custom_vals=[n_eggs * (pct_fert / 100.0), n_eggs * (pct_adult / 100.0), surv_adults * 2.0, surv_adults * 0.5],
        )
        sp = r.choice(["river frog", "freshwater carp", "sea turtle", "sardine", "salmon"])
        q = (
            f"A female {sp} lays ${n_eggs}$ eggs externally. Of these, ${pct_fert}\\%$ are successfully fertilised, "
            f"and only ${pct_adult:.1f}\\%$ of the fertilised hatchlings survive predation to reach adulthood. "
            f"Calculate the number of surviving adults from this clutch."
        )
        exp = f"$N_{{\\text{{fert}}}} = {n_eggs} \\times {pct_fert/100:.2f} = {n_eggs*pct_fert/100:.0f}$; adults $= {n_eggs*pct_fert/100:.0f} \\times {pct_adult/100:.3f} = {surv_adults:.1f}$."
        return add_q("medium", "Survivorship Calculations", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_parental_care_comparison(r: random.Random) -> bool:
        clutch_fish = r.randint(1500, 6000)
        surv_fish = r.randint(12, 48)
        pct_fish = (surv_fish / clutch_fish) * 100.0
        litter_mam = r.randint(2, 6)
        surv_mam = r.randint(1, litter_mam - 1 if litter_mam > 2 else 1)
        pct_mam = (surv_mam / litter_mam) * 100.0
        ratio = pct_mam / pct_fish
        ans, wrongs = bio_numeric_distractors(
            pct_fish, unit="%", decimals=2,
            custom_vals=[pct_mam, 100.0 - pct_fish, pct_fish * 2.0, pct_fish * 0.5, float(surv_fish)],
        )
        q = (
            f"A bony fish lays ${clutch_fish}$ eggs with zero parental care, and ${surv_fish}$ reach maturity. "
            f"By contrast, a mammal produces ${litter_mam}$ young and ${surv_mam}$ survive with extensive care. "
            f"Calculate the percentage survival rate of the fish offspring."
        )
        exp = f"Fish survival $= \\frac{{{surv_fish}}}{{{clutch_fish}}} \\times 100\\% = {pct_fish:.2f}\\%$ (compared with ${pct_mam:.1f}\\%$ for the mammal, ${ratio:.1f}\\times$ higher)."
        return add_q("medium", "Reproductive Strategy Efficiency", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_egg_water_yolk(r: random.Random) -> bool:
        m_egg = round(r.uniform(45.0, 95.0), 1)
        yolk_pct = r.randint(24, 42)
        used_pct = r.randint(60, 88)
        m_yolk_init = m_egg * (yolk_pct / 100.0)
        m_yolk_rem = m_yolk_init * (1.0 - used_pct / 100.0)
        ans, wrongs = bio_numeric_distractors(
            m_yolk_rem, unit="g", decimals=2,
            custom_vals=[m_yolk_init, m_yolk_init * (used_pct / 100.0), m_egg - m_yolk_init, m_yolk_rem * 2.0],
        )
        bird = r.choice(["guineafowl", "duck", "domestic hen", "eagle", "penguin"])
        inc_days = r.randint(18, 36)
        q = (
            f"A freshly laid ${m_egg:.1f}\\text{{ g}}$ {bird} egg contains ${yolk_pct}\\%$ yolk by mass. "
            f"Over ${inc_days}$ days of incubation, the developing embryo metabolises ${used_pct}\\%$ of the initial yolk mass. "
            f"Calculate the mass of yolk remaining at hatching (to 2 decimal places)."
        )
        exp = f"Initial yolk $= {m_egg:.1f} \\times {yolk_pct/100:.2f} = {m_yolk_init:.2f}\\text{{ g}}$; remaining (${100-used_pct}\\%$) $= {m_yolk_rem:.2f}\\text{{ g}}$."
        return add_q("medium", "Amniotic Egg Nutrition Data", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_precocial_altricial(r: random.Random) -> bool:
        pct_yolk_prec = r.randint(36, 48)
        pct_yolk_alt = r.randint(16, 26)
        diff = pct_yolk_prec - pct_yolk_alt
        ans = f"Precocial species have {diff}% more yolk to fuel longer in-egg brain and muscle development before hatching."
        wrongs = [
            f"Altricial species have {diff}% more yolk so hatchlings can immediately fly away from the nest.",
            "Both species have identical yolk percentages because shell size never varies.",
            "Precocial chicks absorb yolk exclusively through a mammalian placenta.",
            "Altricial chicks require zero parental feeding because of their larger yolk sac.",
            "Precocial chicks hatch naked and blind to conserve albumen.",
        ]
        q = (
            f"Data show ground-nesting birds have eggs averaging ${pct_yolk_prec}\\%$ yolk and mobile, feathered chicks at hatching, "
            f"whereas tree-nesting birds average ${pct_yolk_alt}\\%$ yolk and hatch blind and helpless. "
            f"Explain the relationship between yolk proportion and developmental strategy."
        )
        exp = f"Precocial ground-nesters invest ${diff}\\%$ more energy-dense yolk in the egg so chicks hatch ready to flee predators and forage."
        return add_q("medium", "Precocial vs Altricial Energy Allocation", q, ans, wrongs, exp, "Higher-Order Reasoning")

    # ---------------- HARD ----------------
    def b_hard_replacement_clutch(r: random.Random) -> bool:
        surv_pct = round(r.uniform(0.25, 2.50), 2)
        fert_pct = r.randint(60, 90)
        # Need 2 surviving adults per breeding pair: N * (fert/100) * (surv/100) >= 2
        exact_n = 2.0 / ((fert_pct / 100.0) * (surv_pct / 100.0))
        req_n = math.ceil(exact_n)
        diag = {"type": "population_curve", "config": {"mode": "logistic"}} if r.random() < 0.35 else None
        ans, wrongs = bio_numeric_distractors(
            req_n, unit="eggs", decimals=0,
            custom_vals=[math.ceil(exact_n / 2.0), math.ceil(2.0 / (surv_pct / 100.0)), req_n * 2, math.ceil(exact_n * (fert_pct / 100.0))],
        )
        sp = r.choice(["river trout", "coastal herring", "bullfrog", "salamander"])
        q = (
            f"For a {sp} population to remain stable, each breeding female must leave 2 surviving breeding adults. "
            f"Only ${fert_pct}\\%$ of externally spawned eggs are fertilised, and only ${surv_pct:.2f}\\%$ of fertilised zygotes reach adulthood. "
            f"Calculate the minimum whole number of eggs a female must spawn over her breeding life."
        )
        exp = f"$N \\times {fert_pct/100:.2f} \\times {surv_pct/100:.4f} \\ge 2 \\implies N \\ge {exact_n:.1f}$, so at least ${req_n}$ eggs."
        return add_q("hard", "Reproductive Replacement Thresholds", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    def b_hard_predation_nest(r: random.Random) -> bool:
        n_nests = r.randint(25, 120)
        eggs_per_nest = r.randint(3, 8)
        tot_eggs = n_nests * eggs_per_nest
        hatch_pct = r.randint(65, 92)
        fledge_pct = r.randint(35, 78)
        fledglings = round(tot_eggs * (hatch_pct / 100.0) * (fledge_pct / 100.0), 0)
        mortality_pct = (1.0 - fledglings / tot_eggs) * 100.0
        ans, wrongs = bio_numeric_distractors(
            mortality_pct, unit="%", decimals=1,
            custom_vals=[(fledglings / tot_eggs) * 100.0, 100.0 - hatch_pct, 100.0 - fledge_pct, mortality_pct * 0.5],
        )
        bird = r.choice(["crowned plover", "weaverbird", "African penguin", "cape gannet"])
        q = (
            f"An ecologist monitors ${n_nests}$ nests of {bird}, each holding ${eggs_per_nest}$ eggs (${tot_eggs}$ eggs total). "
            f"${hatch_pct}\\%$ of eggs hatch, and ${fledge_pct}\\%$ of those chicks survive to fledge (${fledglings:.0f}$ fledglings). "
            f"Calculate the overall pre-fledging mortality percentage from laid egg to fledgling."
        )
        exp = f"Overall mortality $= \\left(1 - \\frac{{{fledglings:.0f}}}{{{tot_eggs}}}\\right) \\times 100\\% = {mortality_pct:.1f}\\%$."
        return add_q("hard", "Vertebrate Nest Mortality Analysis", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_allantois_waste(r: random.Random) -> bool:
        species_pair = r.choice([
            ("oviparous bird inside a shelled amniotic egg", "solid insoluble uric acid stored safely in the allantois", "water-soluble urea diffusing across the placenta"),
            ("viviparous mammal developing inside a uterus", "water-soluble urea removed across the placenta into maternal blood", "insoluble uric acid crystals sealed inside an allantois"),
            ("aquatic oviparous frog tadpole", "soluble ammonia diffusing directly into surrounding pond water", "solid uric acid stored in a calcareous shell"),
        ])
        ctx, corr, main_wrong = species_pair
        temp_c = round(r.uniform(18.0, 38.0), 1)
        q = (
            f"Consider embryonic nitrogenous excretion at ${temp_c:.1f}^\\circ\\text{{C}}$ in an {ctx}. "
            f"Why is its specific waste-handling mechanism biologically essential for survival?"
        )
        ans = f"It excretes {corr}, preventing toxic ammonia accumulation around the embryo."
        wrongs = [
            f"It relies on {main_wrong} inside a dry calcareous shell.",
            "It stores gaseous nitrogen inside the chorion to inflate the yolk sac.",
            "It eliminates all cellular respiration so no waste is ever generated.",
            "It converts urea directly into glucose inside the albumen.",
            "It relies on maternal kidney filtration through a porous outer eggshell.",
        ]
        exp = f"An {ctx} relies on {corr} so toxic metabolic wastes do not poison the developing tissues."
        return add_q("hard", "Embryonic Waste and Gas Exchange Adaptation", q, ans, wrongs, exp, "Higher-Order Reasoning")

    builders = {
        "easy": [b_easy_amniotic_egg, b_easy_strategy_classification, b_easy_fertilisation_water],
        "medium": [b_med_survival_rate, b_med_survival_rate, b_med_parental_care_comparison, b_med_egg_water_yolk, b_med_precocial_altricial],
        "hard": [b_hard_replacement_clutch, b_hard_predation_nest, b_hard_allantois_waste],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/life_sciences/paper1_life_reproduction_vertebrates.json"))
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
