"""Grade 12 Life Sciences (Paper 2) — Evolution generator."""

from __future__ import annotations

import json
import math
import os
import random
import time

from _life_common import (
    HOMINID_FOSSILS,
    bio_numeric_distractors,
    get_target_counts,
    make_adder,
    run_balanced_builders,
)

TOPIC_LABEL = "Evolution"


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 2")

    # ---------------- EASY ----------------
    def b_easy_hominid_gap(r: random.Random) -> bool:
        # Mix named hominid fossils with parametric stratum/cranial measurements so easy has huge seed diversity
        if r.random() < 0.45:
            f1, f2 = sorted(r.sample(HOMINID_FOSSILS, 2), key=lambda x: x["age_ma"], reverse=True)
            age1, age2 = f1["age_ma"], f2["age_ma"]
            cc1, cc2 = f1["cranial_cc"], f2["cranial_cc"]
            sp1, sp2 = f1["species"], f2["species"]
        else:
            sp1 = r.choice(["an early Australopithecus specimen", "an early hominin fossil", "a Pliocene hominin skull"])
            sp2 = r.choice(["a later Homo fossil", "an early Pleistocene Homo specimen", "a Middle Stone Age Homo skull"])
            age1 = round(r.uniform(2.1, 4.6), 2)
            age2 = round(r.uniform(0.15, 1.95), 2)
            cc1 = r.randint(360, 540)
            cc2 = r.randint(620, 1450)
        if r.random() < 0.5:
            gap_ma = abs(age1 - age2)
            if gap_ma < 0.15:
                return False
            ans, wrongs = bio_numeric_distractors(
                gap_ma, unit="million years", decimals=2,
                custom_vals=[age1 + age2, age1, age2, gap_ma * 2.0, gap_ma * 0.5],
            )
            q = (
                f"Radiometric dating places {sp1} at ${age1:.2f}\\text{{ Ma}}$ "
                f"and {sp2} at ${age2:.2f}\\text{{ Ma}}$. Calculate the time interval between them."
            )
            exp = f"$|{age1:.2f} - {age2:.2f}| = {gap_ma:.2f}$ million years."
        else:
            diff_cc = abs(cc2 - cc1)
            if diff_cc < 40:
                return False
            ans, wrongs = bio_numeric_distractors(
                diff_cc, unit="cm³", decimals=0,
                custom_vals=[cc2 + cc1, cc2, cc1, diff_cc * 2.0],
            )
            q = (
                f"A fossil cranium of {sp1} measures ${cc1}\\text{{ cm}}^3$, "
                f"whereas {sp2} measures ${cc2}\\text{{ cm}}^3$. Calculate the increase in cranial capacity."
            )
            exp = f"$|{cc2} - {cc1}| = {diff_cc}\\text{{ cm}}^3$."
        return add_q("easy", "Hominid Fossil Timeline and Crania", q, ans, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_fossil_population_math(r: random.Random) -> bool:
        n_total = r.randint(80, 650)
        n_var = r.randint(int(n_total * 0.15), int(n_total * 0.85))
        pct = (n_var / n_total) * 100.0
        trait = r.choice(["dark-winged moths", "thick-beaked finches", "herbicide-tolerant weeds", "long-necked tortoises", "penicillin-resistant colonies"])
        ans, wrongs = bio_numeric_distractors(pct, unit="%", decimals=1, custom_vals=[100.0 - pct, pct * 0.5, pct * 2.0, float(n_var)])
        q = (
            f"In a wild population of ${n_total}$ organisms observed by an evolutionary biologist, "
            f"${n_var}$ individuals exhibit the advantageous variant ({trait}). Calculate the percentage of individuals with this phenotype."
        )
        exp = f"$\\% = \\frac{{{n_var}}}{{{n_total}}} \\times 100\\% = {pct:.1f}\\%$."
        return add_q("easy", "Phenotypic Frequency in Populations", q, ans, wrongs, exp, "Routine Procedures")

    def b_easy_bipedal_out_of_africa(r: random.Random) -> bool:
        facts = [
            ("forward (anterior/central) position of the foramen magnum under the skull",
             "Which anatomical skull feature indicates habitual bipedalism in hominids compared to quadrupedal great apes?",
             ["A posterior foramen magnum near the back of the skull", "A large sagittal crest for massive jaw muscles", "Prominent supraorbital brow ridges", "Pronounced prognathism with a large diastema", "A C-shaped spine with elongated narrow pelvis"]),
            ("short, wide, cup-shaped pelvis supporting internal organs upright",
             "How does the pelvis of bipedal Homo sapiens differ from that of a quadrupedal chimpanzee?",
             ["Long, narrow pelvis aligned vertically", "Absence of an acetabulum hip socket", "Pelvis fused directly to the cranium", "Significantly smaller femur neck angle", "C-shaped thoracic cage"]),
            ("S-shaped vertebral column acting as a shock-absorbing spring",
             "Which curvature of the human spine distributes body weight directly above the pelvis for bipedal walking?",
             ["A straight C-shaped arch", "An inverted L-shaped sacral spine", "Complete absence of lumbar vertebrae", "Fused cervical and lumbar ribs", "Horizontal vertebral alignment"]),
            ("Out of Africa hypothesis (mitochondrial DNA and oldest Homo sapiens fossils in Africa)",
             "Which evolutionary model is supported by African hominid fossils and highest genetic diversity in African mtDNA?",
             ["Lamarck's inheritance of acquired characteristics", "Spontaneous generation from non-living soil", "Multi-origin independent creation on each continent", "Fixity of species without descent modification", "Orthogenesis of modern apes into humans"]),
            ("parabolic (U-shaped? No — gently curved parabolic arcade) vs ape rectangular U-shaped dental arcade with smaller canines and no diastema",
             "Which dental trend distinguishes Homo sapiens skulls from earlier African great apes?",
             ["Pronounced diastema gap and large interlocking canines", "Rectangular U-shaped jaw with thick enamel and protruding face", "Twice as many molars as ancestral primates", "Complete absence of incisors in adults", "Large brow ridge above a jutting jaw"]),
        ]
        # Clean answer phrasing without "?"
        if r.random() < 0.5:
            idx = r.randrange(len(facts))
            ans, q_stem, wrongs = facts[idx]
            if idx == 4:
                ans = "Gently curved parabolic dental arcade with smaller canines and no diastema"
            ctx = r.choice(["In hominid evolutionary studies", "Comparing fossil crania in paleoanthropology", "Under CAPS Human Evolution"])
            q = f"{ctx}: {q_stem}"
            exp = f"{ans.capitalize()} is a defining diagnostic feature taught in Grade 12 Human Evolution."
            return add_q("easy", "Bipedalism and Out of Africa Evidence", q, ans.capitalize(), wrongs, exp, "Knowledge / Comprehension")

        # Fossil discoverer / site matching
        hf = r.choice(HOMINID_FOSSILS)
        q = f"In human evolution studies, which fossil site and famous specimen are associated with {hf['species']} (approx. ${hf['age_ma']:.2f}\\text{{ Ma}}$)?"
        ans = f"{hf['specimen']} from {hf['site']}"
        wrongs = [f"{x['specimen']} from {x['site']}" for x in HOMINID_FOSSILS if x["species"] != hf["species"]][:6]
        exp = f"{hf['species']} ({hf['specimen']}) was recovered at {hf['site']} ({hf['discoverer']})."
        return add_q("easy", "Hominid Fossil Record", q, ans, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_lamarck_vs_darwin(r: random.Random) -> bool:
        ex = r.choice([
            ("neck elongation in ancestral giraffes", "stretching necks repeatedly and passing the acquired longer neck to offspring"),
            ("loss of limbs in ancestral snakes", "disuse of legs while slithering through burrows, passed directly to offspring"),
            ("webbed feet in waterbirds", "constantly stretching toes while swimming and inheriting the acquired webbing"),
            ("antibiotic resistance in Staphylococcus", "bacteria deliberately choosing to mutate their plasmids after exposure to penicillin"),
            ("loss of eyes in cave-dwelling fish", "organs shrinking through disuse in darkness and being inherited directly"),
        ])
        phenom, lamarck_claim = ex
        if r.random() < 0.5:
            q = (
                f"To explain {phenom}, an 18th-century naturalist argued that individuals changed through '{lamarck_claim}'. "
                f"Which evolutionary theory and mechanism does this represent, and why is it rejected today?"
            )
            ans = "Lamarckism (use/disuse and inheritance of acquired traits); rejected because somatic changes do not alter gamete DNA."
            wrongs = [
                "Darwinian natural selection; rejected because mutations cannot occur.",
                "Punctuated equilibrium; accepted as the sole driver of speciation.",
                "Allopatric speciation; rejected because alleles never change frequency.",
                "Mendelian independent assortment; rejected because traits cannot pass to F1.",
                "Natural selection; accepted because stretched muscles rewrite gamete genomes.",
            ]
            exp = "Acquired somatic traits cannot modify DNA in gametes (germ cells), so Lamarck's inheritance of acquired characteristics is rejected."
        else:
            q = f"How does Darwin's theory of natural selection accurately explain {phenom}?"
            ans = "Pre-existing genetic variation existed; individuals with advantageous heritable traits survived better and reproduced more."
            wrongs = [
                "Individuals adapted intentionally in response to environmental need and passed on acquired traits.",
                "Every organism mutated identically at the exact instant the environment shifted.",
                "Environmental stress eliminated all DNA variation before reproduction.",
                "Use and disuse enlarged beneficial organs within a single lifetime.",
                "Genes were copied directly from predators into prey.",
            ]
            exp = "Natural selection acts on pre-existing heritable variation: advantageous alleles increase in frequency through differential survival and reproduction."
        return add_q("easy", "Darwinism vs Lamarckism", q, ans, wrongs, exp, "Knowledge / Comprehension")

    # ---------------- MEDIUM ----------------
    def b_med_cranial_pct(r: random.Random) -> bool:
        c1 = r.randint(360, 620)
        c2 = r.randint(c1 + 250, 1480)
        pct_inc = ((c2 - c1) / c1) * 100.0
        ans, wrongs = bio_numeric_distractors(
            pct_inc, unit="%", decimals=2,
            custom_vals=[((c2 - c1) / c2) * 100.0, (c2 / c1) * 100.0, float(c2 - c1), pct_inc * 0.5],
        )
        q = (
            f"During hominid evolution, an earlier specimen had a cranial capacity of ${c1}\\text{{ cm}}^3$, "
            f"whereas a later Homo specimen had a cranial capacity of ${c2}\\text{{ cm}}^3$. "
            f"Calculate the percentage increase in cranial capacity (to 2 decimal places)."
        )
        exp = f"$\\%\\text{{ increase}} = \\frac{{{c2} - {c1}}}{{{c1}}} \\times 100\\% = {pct_inc:.2f}\\%$."
        return add_q("medium", "Cranial Capacity Quantitative Trends", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_selection_shift(r: random.Random) -> bool:
        scenario = r.choice(["moths", "bacteria", "mosquitoes"])
        tot = r.randint(250, 2000)
        if scenario == "moths":
            surv_dark = r.randint(int(tot * 0.55), int(tot * 0.88))
            pct_dark = (surv_dark / tot) * 100.0
            ans, wrongs = bio_numeric_distractors(pct_dark, unit="%", decimals=1, custom_vals=[100.0 - pct_dark, pct_dark * 0.5, float(surv_dark), (tot / surv_dark) * 10.0])
            q = (
                f"In a soot-darkened industrial woodland, ${tot}$ peppered moths (Biston betularia) survive bird predation over one season, "
                f"of which ${surv_dark}$ carry the dark carbonaria phenotype. Calculate the percentage of dark moths in the post-selection population."
            )
            exp = f"$\\%\\text{{ dark}} = \\frac{{{surv_dark}}}{{{tot}}} \\times 100\\% = {pct_dark:.1f}\\%$."
        elif scenario == "bacteria":
            init_r = round(r.uniform(1.0, 6.0), 1)
            final_r = round(r.uniform(62.0, 96.0), 1)
            fold = final_r / init_r
            ans, wrongs = bio_numeric_distractors(
                fold, unit="times higher", decimals=2,
                custom_vals=[final_r - init_r, init_r / final_r, fold * 2.0, fold * 0.5],
            )
            q = (
                f"Before antibiotic treatment, only ${init_r:.1f}\\%$ of bacteria in a culture carried a resistance allele. "
                f"After incomplete antibiotic therapy, resistant bacteria rose to ${final_r:.1f}\\%$ of the population. "
                f"By what factor did the percentage of resistant bacteria increase?"
            )
            exp = f"Factor $= \\frac{{{final_r:.1f}}}{{{init_r:.1f}}} = {fold:.2f}$ times higher."
        else:
            init_n = r.randint(800, 3500)
            pct_kill = r.randint(78, 96)
            surv = round(init_n * (1.0 - pct_kill / 100.0), 0)
            ans, wrongs = bio_numeric_distractors(
                surv, unit="mosquitoes", decimals=0,
                custom_vals=[init_n * (pct_kill / 100.0), surv * 2.0, max(5, surv * 0.5), float(init_n)],
            )
            q = (
                f"A population of ${init_n}$ Anopheles mosquitoes is sprayed with DDT insecticide, which kills ${pct_kill}\\%$ of susceptible individuals "
                f"while DDT-resistant individuals survive to breed. How many resistant mosquitoes remain alive immediately after spraying?"
            )
            exp = f"Surviving fraction $= {100 - pct_kill}\\%$: ${init_n} \\times {(100-pct_kill)/100:.2f} = {surv:.0f}$ mosquitoes."
        diag = {"type": "population_curve", "config": {"mode": "logistic"}} if r.random() < 0.25 else None
        return add_q("medium", "Natural Selection Data Analysis", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_radiometric_age(r: random.Random) -> bool:
        half_life_ky = r.choice([5.73, 57.3, 1250.0])  # C-14 / K-Ar style scaled
        k_halves = r.randint(2, 6)
        n0_mg = round(r.uniform(16.0, 128.0), 1)
        rem_mg = n0_mg / (2 ** k_halves)
        age = half_life_ky * k_halves
        unit = "thousand years" if half_life_ky < 100 else "million years"
        age_disp = age if half_life_ky < 100 else age / 1000.0
        hl_disp = half_life_ky if half_life_ky < 100 else half_life_ky / 1000.0
        ans, wrongs = bio_numeric_distractors(
            age_disp, unit=unit, decimals=2,
            custom_vals=[hl_disp * (k_halves - 1), hl_disp * (k_halves + 1), hl_disp * (2 ** k_halves), age_disp * 0.5],
        )
        q = (
            f"A fossil rock layer originally contained ${n0_mg:.1f}\\text{{ mg}}$ of a radioactive isotope with a half-life of ${hl_disp:.2f}$ {unit}. "
            f"Today only ${rem_mg:.3f}\\text{{ mg}}$ remains undecayed. Calculate the age of this fossil stratum."
        )
        exp = f"Fraction remaining $= \\frac{{{rem_mg:.3f}}}{{{n0_mg:.1f}}} = \\left(\\frac{{1}}{{2}}\\right)^{{{k_halves}}}$, representing ${k_halves}$ half-lives: ${k_halves} \\times {hl_disp:.2f} = {age_disp:.2f}$ {unit}."
        return add_q("medium", "Radiometric Fossil Dating", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_reproductive_isolation(r: random.Random) -> bool:
        iso_cases = [
            ("Two closely related frog species inhabit the same pond, but Species A breeds in early spring while Species B breeds in late autumn.",
             "Temporal isolation (different breeding seasons)",
             ["Mechanical isolation", "Geographic (allopatric) isolation", "Hybrid infertility", "Behavioural isolation only", "Artifical selection"]),
            ("Male fireflies of two sympatric species flash completely distinct light patterns, so females only respond to their own species' courtship signal.",
             "Species-specific courtship behaviour (behavioural isolation)",
             ["Temporal isolation", "Prevention of fertilisation by geographic river barrier", "Post-zygotic hybrid sterility", "Mechanical lock-and-key incompatibility", "Convergent evolution"]),
            ("Orchid pollinators fit only the precise floral tube shape of one orchid species, preventing pollen transfer to another co-occurring orchid.",
             "Mechanical isolation (adapted plant-pollinator reproductive structures)",
             ["Temporal isolation", "Behavioural courtship song isolation", "Hybrid breakdown in F2", "Allopatric geographic isolation", "Polyploid sympatric speciation"]),
            ("A horse ($2n=64$) and a donkey ($2n=62$) mate to produce a viable mule ($2n=63$) that cannot produce functional gametes during meiosis.",
             "Hybrid infertility (post-zygotic reproductive isolation)",
             ["Pre-zygotic temporal isolation", "Behavioural courtship isolation", "Geographic barrier isolation", "Mechanical genital incompatibility", "Sympatric floral adaptation"]),
        ]
        scenario, ans, wrongs = r.choice(iso_cases)
        q = f"Identify the reproductive isolation mechanism illustrated: '{scenario}'"
        exp = f"{ans} prevents interbreeding and maintains separate species gene pools."
        return add_q("medium", "Reproductive Isolation and Speciation", q, ans, wrongs, exp, "Knowledge / Comprehension")

    # ---------------- HARD ----------------
    def b_hard_multigen_resistance(r: random.Random) -> bool:
        n_res_i = r.randint(10, 60)
        n_sus_i = r.randint(800, 2400)
        surv_res = round(r.uniform(0.75, 0.95), 2)
        surv_sus = round(r.uniform(0.10, 0.30), 2)
        gens = r.choice([2, 3])
        r_fin = n_res_i * (surv_res ** gens) * (2 ** gens)
        s_fin = n_sus_i * (surv_sus ** gens) * (2 ** gens)
        pct_r_fin = (r_fin / (r_fin + s_fin)) * 100.0
        ans, wrongs = bio_numeric_distractors(
            pct_r_fin, unit="%", decimals=2,
            custom_vals=[(n_res_i / (n_res_i + n_sus_i)) * 100.0, 100.0 - pct_r_fin, pct_r_fin * 0.5, min(99.5, pct_r_fin * 1.25)],
        )
        q = (
            f"An initial bacterial population contains ${n_res_i}$ antibiotic-resistant cells and ${n_sus_i}$ susceptible cells. "
            f"In each generation exposed to low-dose antibiotic, ${surv_res*100:.0f}\\%$ of resistant cells survive to double, whereas only ${surv_sus*100:.0f}\\%$ of susceptible cells survive to double. "
            f"After ${gens}$ generations, what percentage of the total bacterial population is resistant?"
        )
        exp = (
            f"Resistant after ${gens}$ cycles: ${n_res_i}({2*surv_res:.2f})^{{{gens}}} = {r_fin:.1f}$; "
            f"susceptible: ${n_sus_i}({2*surv_sus:.2f})^{{{gens}}} = {s_fin:.1f}$. "
            f"Resistant share $= \\frac{{{r_fin:.1f}}}{{{r_fin+s_fin:.1f}}} \\times 100\\% = {pct_r_fin:.2f}\\%$."
        )
        return add_q("hard", "Multi-Generation Natural Selection Modeling", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_cranial_rate_ma(r: random.Random) -> bool:
        f1 = r.choice(HOMINID_FOSSILS[:4])
        f2 = r.choice([x for x in HOMINID_FOSSILS[4:] if x["cranial_cc"] > f1["cranial_cc"] and f1["age_ma"] > x["age_ma"]])
        dt = f1["age_ma"] - f2["age_ma"]
        dcc = f2["cranial_cc"] - f1["cranial_cc"]
        rate = dcc / dt
        ans, wrongs = bio_numeric_distractors(
            rate, unit="cm³ per million years", decimals=1,
            custom_vals=[float(dcc), dt * 100.0, rate * 0.5, rate * 2.0],
        )
        q = (
            f"Between {f1['species']} (${f1['age_ma']:.2f}\\text{{ Ma}}$, cranial volume ${f1['cranial_cc']}\\text{{ cm}}^3$) "
            f"and {f2['species']} (${f2['age_ma']:.2f}\\text{{ Ma}}$, cranial volume ${f2['cranial_cc']}\\text{{ cm}}^3$), "
            f"calculate the average rate of cranial capacity expansion in $\\text{{cm}}^3$ per million years (to 1 decimal place)."
        )
        exp = f"$\\text{{Rate}} = \\frac{{{f2['cranial_cc']} - {f1['cranial_cc']}}}{{{f1['age_ma']:.2f} - {f2['age_ma']:.2f}}} = \\frac{{{dcc}}}{{{dt:.2f}}} = {rate:.1f}\\text{{ cm}}^3/\\text{{Ma}}$."
        return add_q("hard", "Rate of Evolutionary Brain Expansion", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_allopatric_speciation(r: random.Random) -> bool:
        barrier = r.choice(["a rising sea channel", "a newly formed mountain range", "a wide river canyon", "glacial retreat"])
        org = r.choice(["finch populations", "ground squirrel populations", "cichlid fish lineages", "proteaceae plant populations"])
        env1, env2 = r.choice([("arid rocky plateau", "humid forest canopy"), ("cold alpine ridge", "warm coastal valley"), ("sandy desert floor", "dense grassland")])
        q = (
            f"An ancestral population of {org} is split into two isolated subpopulations by {barrier}. "
            f"One subpopulation adapts to a {env1} while the other adapts to a {env2}. "
            f"Which complete sequence describes allopatric speciation?"
        )
        ans = "Geographic barrier halts gene flow → different natural selection pressures & independent mutations accumulate → reproductive isolation persists even if reunited."
        wrongs = [
            "Identical mutations occur first → individuals choose new habitats → gene flow doubles between populations.",
            "Lamarckian use-and-disuse changes organs → chromosomes fuse → individuals immediately mate across the barrier.",
            "Geographic barrier increases gene flow → hybrid vigour prevents any divergence.",
            "Reproductive isolation happens before any geographic separation or mutation.",
            "Both subpopulations remain able to interbreed and produce fertile offspring indefinitely.",
        ]
        exp = "Allopatric speciation requires geographic separation stopping gene flow, divergent natural selection/mutations, and permanent reproductive isolation."
        return add_q("hard", "Allopatric Speciation Mechanism", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_mt_dna_divergence(r: random.Random) -> bool:
        mut_rate_pct_per_ma = round(r.uniform(1.8, 3.2), 1)  # % sequence divergence per million years
        diff_pct = round(r.uniform(0.35, 1.45), 2)
        time_ka = (diff_pct / mut_rate_pct_per_ma) * 1000.0
        ans, wrongs = bio_numeric_distractors(
            time_ka, unit="thousand years", decimals=1,
            custom_vals=[(diff_pct * mut_rate_pct_per_ma) * 100.0, time_ka * 2.0, time_ka * 0.5, diff_pct / mut_rate_pct_per_ma],
        )
        q = (
            f"In Out of Africa mitochondrial DNA (mtDNA) molecular clock studies, two modern human lineages differ in their mtDNA sequence by ${diff_pct:.2f}\\%$. "
            f"Using a calibrated molecular clock divergence rate of ${mut_rate_pct_per_ma:.1f}\\%$ per million years, "
            f"estimate the time since their most recent common maternal ancestor in thousand years."
        )
        exp = f"$t = \\frac{{{diff_pct:.2f}\\%}}{{{mut_rate_pct_per_ma:.1f}\\%/\\text{{Ma}}}} = {diff_pct/mut_rate_pct_per_ma:.4f}\\text{{ Ma}} = {time_ka:.1f}$ thousand years."
        return add_q("hard", "Out of Africa Molecular Clock", q, ans, wrongs, exp, "Higher-Order Reasoning")

    builders = {
        "easy": [b_easy_hominid_gap, b_easy_hominid_gap, b_easy_fossil_population_math, b_easy_fossil_population_math, b_easy_bipedal_out_of_africa, b_easy_lamarck_vs_darwin],
        "medium": [b_med_cranial_pct, b_med_cranial_pct, b_med_selection_shift, b_med_selection_shift, b_med_radiometric_age, b_med_reproductive_isolation],
        "hard": [b_hard_multigen_resistance, b_hard_cranial_rate_ma, b_hard_allopatric_speciation, b_hard_mt_dna_divergence],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/life_sciences/paper2_life_evolution.json"))
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
