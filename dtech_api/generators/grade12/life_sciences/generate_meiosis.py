"""Grade 12 Life Sciences (Paper 1 & Paper 2) — Meiosis generator."""

from __future__ import annotations

import json
import os
import random
import time

from _life_common import (
    SPECIES_CHROMOSOMES,
    bio_numeric_distractors,
    get_target_counts,
    make_adder,
    run_balanced_builders,
)

TOPIC_LABEL = "Meiosis"


def _build_paper_pool(paper_tag: str, rng: random.Random):
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper=paper_tag)

    # ---------------- EASY ----------------
    def b_easy_haploid_diploid(r: random.Random) -> bool:
        common, sci, two_n = r.choice(SPECIES_CHROMOSOMES)
        n_hap = two_n // 2
        if r.random() < 0.6:
            cell_t = r.choice(["sperm cell", "mature ovum", "pollen grain", "haploid gamete"])
            ans, wrongs = bio_numeric_distractors(
                n_hap, unit="chromosomes", decimals=0,
                custom_vals=[two_n, two_n * 2, max(1, n_hap // 2), n_hap + 2, max(1, n_hap - 1)],
            )
            q = f"In the {common.lower()} ({sci}), a somatic skin/leaf cell has a diploid number of $2n = {two_n}$ chromosomes. How many chromosomes are present in a normal {cell_t}?"
            exp = f"Meiosis halves the chromosome number from diploid ($2n = {two_n}$) to haploid ($n = {n_hap}$)."
        else:
            ans, wrongs = bio_numeric_distractors(
                two_n, unit="chromosomes", decimals=0,
                custom_vals=[n_hap, two_n * 2, n_hap + 1, two_n + 2, max(2, two_n - 2)],
            )
            q = f"Each normal gamete of {common.lower()} ({sci}) contains $n = {n_hap}$ chromosomes. What is the diploid chromosome number in a zygote immediately after fertilisation?"
            exp = f"Fertilisation fuses two haploid ($n = {n_hap}$) gametes to restore the diploid chromosome number $2n = {two_n}$."
        return add_q("easy", "Haploid and Diploid Counts", q, ans, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_chromatid_bivalent(r: random.Random) -> bool:
        common, _, two_n = r.choice(SPECIES_CHROMOSOMES)
        n_hap = two_n // 2
        stage = r.choice(["prophase1_chromatid", "metaphase1_bivalent", "metaphase2_chrom"])
        diag = {"type": "meiosis_stages", "config": {"stage": "prophase_1" if "prophase" in stage else "metaphase_1", "hide_stage_name": True}} if r.random() < 0.35 else None
        if stage == "prophase1_chromatid":
            val = two_n * 2
            unit = "chromatids"
            custom = [two_n, n_hap, two_n * 4, n_hap * 3]
            exp = f"After DNA replication, each of the {two_n} chromosomes consists of 2 sister chromatids: $2 \\times {two_n} = {val}$ chromatids."
            q = f"A primary meiocyte of {common.lower()} ($2n = {two_n}$) enters Prophase I after DNA replication. How many chromatids are inside the cell?"
        elif stage == "metaphase1_bivalent":
            val = n_hap
            unit = "bivalents"
            custom = [two_n, two_n * 2, n_hap * 2, max(1, n_hap // 2)]
            exp = f"Each bivalent (tetrad) consists of 1 pair of homologous chromosomes: $\\frac{{{two_n}}}{{2}} = {val}$ bivalents."
            q = f"How many homologous bivalents (tetrads) align along the equator during Metaphase I in a {common.lower()} cell ($2n = {two_n}$)?"
        else:
            val = n_hap
            unit = "chromosomes"
            custom = [two_n, two_n * 2, n_hap // 2 + 1, n_hap + 2]
            exp = f"Meiosis I halves the chromosome number, so each secondary cell in Metaphase II has $n = {val}$ replicated chromosomes."
            q = f"Following Meiosis I in {common.lower()} ($2n = {two_n}$), how many chromosomes align in a single row at the equator during Metaphase II?"
        ans, wrongs = bio_numeric_distractors(val, unit=unit, decimals=0, custom_vals=custom)
        return add_q("easy", "Chromatids and Bivalents", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_easy_stage_id(r: random.Random) -> bool:
        stages_info = [
            ("Prophase I", "prophase_1", "Homologous chromosomes pair up (synapsis) and non-sister chromatids exchange genetic material at chiasmata."),
            ("Metaphase I", "metaphase_1", "Bivalents (homologous chromosome pairs) align along the cell equator in a double row, creating independent assortment."),
            ("Anaphase I", "anaphase_1", "Whole homologous chromosomes separate and move to opposite poles while sister chromatids remain joined at centromeres."),
            ("Anaphase II", "anaphase_1", "Centromeres split and single sister chromatids are pulled to opposite poles as daughter chromosomes."),
        ]
        corr, svg_stage, desc = r.choice(stages_info)
        ctx = r.choice(["In a mammalian ovary", "Inside a plant anther", "In a human seminiferous tubule", "In a primary oocyte"])
        diag = {"type": "meiosis_stages", "config": {"stage": svg_stage, "hide_stage_name": True}} if svg_stage in ("prophase_1", "metaphase_1") and r.random() < 0.45 else None
        all_p = ["Prophase I", "Metaphase I", "Anaphase I", "Telophase I", "Prophase II", "Metaphase II", "Anaphase II", "Telophase II"]
        wrongs = [x for x in all_p if x != corr]
        q = f"{ctx}, during which phase of meiosis does this key event occur: '{desc}'?"
        exp = f"{desc} This is the hallmark of {corr}."
        return add_q("easy", "Meiosis Phases Identification", q, corr, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_easy_multi_cell_chrom(r: random.Random) -> bool:
        common, _, two_n = r.choice(SPECIES_CHROMOSOMES)
        n_hap = two_n // 2
        k_cells = r.randint(3, 180)
        if r.random() < 0.5:
            tot = k_cells * n_hap
            ans, wrongs = bio_numeric_distractors(tot, unit="chromosomes", decimals=0, custom_vals=[k_cells * two_n, n_hap, two_n, tot + k_cells])
            q = f"In {common.lower()} ($2n = {two_n}$), calculate the total number of chromosomes across ${k_cells}$ normal haploid gametes."
            exp = f"Each gamete contains $n = {n_hap}$ chromosomes, so ${k_cells} \\times {n_hap} = {tot}$ chromosomes."
        else:
            tot_cells = k_cells * 4
            ans, wrongs = bio_numeric_distractors(tot_cells, unit="haploid cells", decimals=0, custom_vals=[k_cells * 2, k_cells, k_cells * 8, tot_cells - k_cells])
            q = f"If ${k_cells}$ diploid primary meiocytes of {common.lower()} ($2n = {two_n}$) complete both Meiosis I and Meiosis II, how many haploid daughter cells are formed?"
            exp = f"Each diploid parent cell produces 4 haploid daughter cells: ${k_cells} \\times 4 = {tot_cells}$ haploid cells."
        return add_q("easy", "Gamete Multiplication and Chromosome Sums", q, ans, wrongs, exp, "Routine Procedures")

    # ---------------- MEDIUM ----------------
    def b_med_dna_mass(r: random.Random) -> bool:
        common, _, two_n = r.choice(SPECIES_CHROMOSOMES)
        base_dna = round(r.uniform(2.4, 18.0), 1)
        g2_p1 = round(base_dna * 2.0, 1)
        after_m1 = round(base_dna, 1)
        gamete = round(base_dna / 2.0, 2)
        target = r.choice([
            ("Prophase I (after S-phase replication)", g2_p1),
            ("Telophase I (inside each newly formed daughter nucleus)", after_m1),
            ("each mature haploid gamete after Telophase II", gamete),
        ])
        ans, wrongs = bio_numeric_distractors(
            target[1], unit="pg", decimals=2,
            custom_vals=[base_dna, g2_p1, gamete, base_dna * 4.0, round(gamete / 2.0, 2)],
        )
        q = (
            f"An unreplicated diploid cell of {common.lower()} ($2n = {two_n}$) in G1 phase contains ${base_dna:.1f}\\text{{ pg}}$ of nuclear DNA. "
            f"Calculate the mass of nuclear DNA present in {target[0]}."
        )
        exp = f"S-phase doubles G1 DNA to ${g2_p1:.1f}\\text{{ pg}}$; Meiosis I halves it back to ${after_m1:.1f}\\text{{ pg}}$; Meiosis II halves it to ${gamete:.2f}\\text{{ pg}}$ per gamete."
        return add_q("medium", "DNA Mass Changes During Meiosis", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_gametogenesis_stoich(r: random.Random) -> bool:
        n_primary = r.randint(15, 1200)
        if paper_tag == "Paper 1" or r.random() < 0.55:
            is_male = r.random() < 0.5
            if is_male:
                sperm = n_primary * 4
                ans, wrongs = bio_numeric_distractors(sperm, unit="spermatozoa", decimals=0, custom_vals=[n_primary, n_primary * 2, n_primary * 8, sperm - n_primary])
                q = f"If ${n_primary}$ diploid primary spermatocytes complete spermatogenesis in the testes, how many functional haploid spermatozoa are produced?"
                exp = f"Each primary spermatocyte yields 4 viable sperm cells: ${n_primary} \\times 4 = {sperm}$ spermatozoa."
            else:
                if r.random() < 0.5:
                    polar = n_primary * 3
                    ans, wrongs = bio_numeric_distractors(polar, unit="polar bodies", decimals=0, custom_vals=[n_primary, n_primary * 4, n_primary * 2, polar + n_primary])
                    q = f"During oogenesis in the ovaries, ${n_primary}$ primary oocytes complete meiosis. How many non-functional polar bodies are formed alongside the functional ova?"
                    exp = f"Each primary oocyte produces 1 functional ovum and 3 polar bodies: ${n_primary} \\times 3 = {polar}$ polar bodies."
                else:
                    ova = n_primary
                    ans, wrongs = bio_numeric_distractors(ova, unit="functional ova", decimals=0, custom_vals=[n_primary * 4, n_primary * 3, n_primary * 2, max(1, n_primary // 2)])
                    q = f"How many functional haploid ova are produced when ${n_primary}$ diploid primary oocytes undergo complete oogenesis?"
                    exp = f"Due to unequal cytokinesis, each primary oocyte yields only 1 functional ovum (plus 3 polar bodies): ${ova}$ functional ova."
            return add_q("medium", "Gametogenesis Stoichiometry", q, ans, wrongs, exp, "Routine Procedures")

        # Paper 2 emphasis: Karyotype autosomes & independent assortment 2^n
        common, _, two_n = r.choice([s for s in SPECIES_CHROMOSOMES if 6 <= s[2] <= 32])
        n_hap = two_n // 2
        combos = 2 ** n_hap
        ans, wrongs = bio_numeric_distractors(
            combos, unit="combinations", decimals=0,
            custom_vals=[2 * n_hap, 2 ** two_n if two_n <= 20 else combos * 4, n_hap ** 2, two_n ** 2],
        )
        q = (
            f"In {common.lower()} ($2n = {two_n}$), ignoring crossing over, how many genetically different haploid gametes can arise solely from independent assortment ($2^n$)?"
        )
        exp = f"With $n = {n_hap}$ homologous pairs, random alignment yields $2^{{{n_hap}}} = {combos}$ chromosomal combinations."
        return add_q("medium", "Independent Assortment Diversity", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_karyotype_autosomes(r: random.Random) -> bool:
        common, _, two_n = r.choice([s for s in SPECIES_CHROMOSOMES if s[2] >= 12])
        n_hap = two_n // 2
        ask_gamete = r.random() < 0.5
        k_cells = r.randint(2, 85) if r.random() < 0.75 else 1
        diag = {"type": "karyotype_chart", "config": {"condition": "normal", "sex": r.choice(["male", "female"]), "hide_sex_label": True}} if (two_n == 46 and k_cells == 1 and r.random() < 0.5) else None
        if ask_gamete:
            auto = (n_hap - 1) * k_cells
            custom = [two_n - 2, n_hap * k_cells, two_n * k_cells, auto + 2 * k_cells]
            cell_txt = f"${k_cells}$ normal ova" if k_cells > 1 else "a single normal ovum"
            q = f"In a mammal species ({common.lower()}) with diploid number $2n = {two_n}$ (including 1 pair of sex chromosomes), how many AUTOSOMES in total are present across {cell_txt}?"
            exp = f"One haploid ovum has $n - 1 = {n_hap - 1}$ autosomes; across ${k_cells}$ ova total $= {auto}$ autosomes."
        else:
            auto = (two_n - 2) * k_cells
            custom = [two_n * k_cells, (n_hap - 1) * k_cells, n_hap * k_cells, auto + k_cells]
            cell_txt = f"${k_cells}$ normal somatic skin cells" if k_cells > 1 else "a normal somatic body cell"
            q = f"In {common.lower()} ($2n = {two_n}$ chromosomes including one sex-chromosome pair), how many AUTOSOMES in total are present in {cell_txt}?"
            exp = f"One somatic cell contains ${two_n} - 2 = {two_n - 2}$ autosomes; total across ${k_cells}$ cell(s) $= {auto}$ autosomes."
        ans, wrongs = bio_numeric_distractors(auto, unit="autosomes", decimals=0, custom_vals=custom)
        return add_q("medium", "Autosomes and Gonosomes", q, ans, wrongs, exp, "Routine Procedures", diag)

    # ---------------- HARD ----------------
    def b_hard_nondisjunction_zygote(r: random.Random) -> bool:
        common, _, two_n = r.choice(SPECIES_CHROMOSOMES)
        n_hap = two_n // 2
        ana_stage = r.choice(["Anaphase I", "Anaphase II"])
        gain_or_loss = r.choice([(+1, "trisomic"), (-1, "monosomic")])
        delta, label = gain_or_loss
        abn_gamete = n_hap + delta
        zygote = abn_gamete + n_hap
        if r.random() < 0.5:
            ans, wrongs = bio_numeric_distractors(
                zygote, unit="chromosomes", decimals=0,
                custom_vals=[two_n, abn_gamete, two_n - delta, two_n + 2 * delta, n_hap],
            )
            q = (
                f"During meiosis in {common.lower()} ($2n = {two_n}$), non-disjunction of one chromosome pair occurs in {ana_stage}, "
                f"forming an abnormal gamete with ${abn_gamete}$ chromosomes. If this gamete is fertilised by a normal haploid gamete, "
                f"how many chromosomes will the resulting {label} zygote contain?"
            )
            exp = f"Normal gamete has $n = {n_hap}$ chromosomes; total in zygote $= {abn_gamete} + {n_hap} = {zygote}$ chromosomes."
        else:
            # Probability / fraction of abnormal gametes in Anaphase I vs Anaphase II
            q = (
                f"During meiosis in {common.lower()} ($2n = {two_n}$), non-disjunction of one homologous pair/chromatid pair occurs in {ana_stage}. "
                f"What chromosomal outcome is expected across the four resulting gametes?"
            )
            if ana_stage == "Anaphase I":
                ans = "100% abnormal (50% with n+1 and 50% with n-1)"
                wrongs = [
                    "50% normal, 25% with n+1, 25% with n-1",
                    "25% abnormal and 75% normal",
                    "100% with n+1 chromosomes only",
                    "50% diploid (2n) and 50% haploid (n)",
                    "All gametes lack a nucleus",
                ]
                exp = "Non-disjunction in Anaphase I disrupts both Meiosis I daughter cells, making all 4 gametes aneuploid."
            else:
                ans = "50% normal (n), 25% with n+1, and 25% with n-1"
                wrongs = [
                    "100% abnormal (50% n+1, 50% n-1)",
                    "75% normal and 25% abnormal",
                    "50% with 2n and 50% with 0",
                    "100% normal because sister chromatids already separated",
                    "25% normal and 75% with n+1",
                ]
                exp = "Anaphase II non-disjunction in one secondary cell leaves the other cell normal, giving 2 normal (n), 1 (n+1), and 1 (n-1)."
        return add_q("hard", "Non-Disjunction and Aneuploidy", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_trisomy21_karyotype(r: random.Random) -> bool:
        sex = r.choice(["male", "female"])
        diag = {"type": "karyotype_chart", "config": {"condition": "down_syndrome", "sex": sex, "hide_sex_label": True}}
        variant = r.choice(["total_chr", "autosomes_count", "cause_site"])
        if variant == "total_chr" and r.random() < 0.35:
            q = (
                f"The human karyotype shown belongs to a {sex} individual with an extra chromosome at pair 21. "
                f"Identify the total number of chromosomes and the specific condition."
            )
            ans = "47 chromosomes; Down syndrome (Trisomy 21)"
            wrongs = [
                "45 chromosomes; Turner syndrome",
                "46 chromosomes; Normal diploid karyotype",
                "48 chromosomes; Tetrasomy 21",
                "47 chromosomes; Klinefelter syndrome (XXY)",
                "24 chromosomes; Haploid trisomy",
            ]
            exp = "Three copies of chromosome 21 plus normal pairs 1–20, 22, and pair 23 total 47 chromosomes (Down syndrome)."
        elif variant == "cause_site" and r.random() < 0.35:
            parent = r.choice(["maternal oogenesis", "paternal spermatogenesis"])
            q = f"What chromosomal error during {parent} produces a gamete that causes Down syndrome upon normal fertilisation?"
            ans = "Non-disjunction of chromosome pair 21, producing a gamete with 24 chromosomes (23 autosomes + 1 sex chromosome)"
            wrongs = [
                "Crossing over between chromosome 21 and the X chromosome in Metaphase II",
                "Deletion of the entire chromosome 21 during S-phase replication",
                "Fertilisation of a normal 23-chromosome ovum by two haploid sperm",
                "Failure of cytokinesis producing a tetraploid 4n zygote",
                "Normal segregation producing 22 chromosomes in every gamete",
            ]
            exp = "Non-disjunction places two copies of chromosome 21 into one gamete (n=24); fusion with a normal (n=23) gamete yields 47 chromosomes."
        else:
            k_cells = r.randint(3, 180)
            ans, wrongs = bio_numeric_distractors(
                45 * k_cells, unit="autosomes", decimals=0,
                custom_vals=[44 * k_cells, 47 * k_cells, 46 * k_cells, 23 * k_cells, 22 * k_cells],
            )
            q = (
                f"Each somatic cell of an individual with Down syndrome (Trisomy 21) contains an extra autosome at pair 21. "
                f"Across ${k_cells}$ dividing epithelial cells (prior to S-phase), how many total AUTOSOMES are present?"
            )
            exp = f"One Trisomy 21 somatic cell has $45$ autosomes (+ 2 gonosomes = 47): ${k_cells} \\times 45 = {45*k_cells}$ autosomes."
        return add_q("hard", "Karyotype and Trisomy 21", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    def b_hard_recomb_freq(r: random.Random) -> bool:
        n_meiocytes = r.randint(100, 1200)
        # Every meiocyte with a crossover between A and B produces 2 parental + 2 recombinant chromatids (50% recombinant)
        pct_cross = r.choice([8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36, 38, 40, 44, 48])
        # % recombinant gametes = pct_cross / 2
        pct_recomb = pct_cross / 2.0
        n_recomb = int(round(n_meiocytes * 4 * (pct_recomb / 100.0)))
        ans, wrongs = bio_numeric_distractors(
            n_recomb, unit="recombinant gametes", decimals=0,
            custom_vals=[n_meiocytes * 4 * (pct_cross / 100.0), n_meiocytes * (pct_cross / 100.0), n_recomb * 2, n_recomb // 2],
        )
        q = (
            f"In ${n_meiocytes}$ primary meiocytes undergoing meiosis (producing ${4*n_meiocytes}$ gametes total), "
            f"crossing over occurs between two linked genes in ${pct_cross}\\%$ of the primary meiocytes (producing 50% recombinant chromatids per crossover meiocyte). "
            f"How many recombinant gametes are formed?"
        )
        exp = f"Only half of the 4 chromatids per crossover meiocyte are recombinant ($\\frac{{{pct_cross}\\%}}{{2}} = {pct_recomb:.0f}\\%$ overall): ${pct_recomb/100:.2f} \\times {4*n_meiocytes} = {n_recomb}$ recombinant gametes."
        return add_q("hard", "Crossing Over Recombination Quantitative Analysis", q, ans, wrongs, exp, "Higher-Order Reasoning")

    builders = {
        "easy": [b_easy_haploid_diploid, b_easy_multi_cell_chrom, b_easy_multi_cell_chrom, b_easy_multi_cell_chrom, b_easy_multi_cell_chrom, b_easy_chromatid_bivalent, b_easy_stage_id],
        "medium": [b_med_dna_mass, b_med_dna_mass, b_med_dna_mass, b_med_gametogenesis_stoich, b_med_gametogenesis_stoich, b_med_gametogenesis_stoich, b_med_karyotype_autosomes, b_med_karyotype_autosomes],
        "hard": [b_hard_nondisjunction_zygote, b_hard_trisomy21_karyotype, b_hard_trisomy21_karyotype, b_hard_recomb_freq, b_hard_recomb_freq, b_hard_recomb_freq],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


def generate_meiosis():
    t0 = time.time()
    rng_root = random.Random(random.getrandbits(64))
    out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/life_sciences"))
    os.makedirs(out_dir, exist_ok=True)
    for paper_code, paper_label in (("paper1", "Paper 1"), ("paper2", "Paper 2")):
        sub_rng = random.Random(rng_root.getrandbits(64))
        qs = _build_paper_pool(paper_label, sub_rng)
        output_path = os.path.join(out_dir, f"{paper_code}_life_meiosis.json")
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(qs, f, indent=2, ensure_ascii=False)
        diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
        print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")


if __name__ == "__main__":
    generate_meiosis()
