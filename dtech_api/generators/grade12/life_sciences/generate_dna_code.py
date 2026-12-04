"""Grade 12 Life Sciences (Paper 2) — DNA: The Code of Life generator."""

from __future__ import annotations

import json
import os
import random
import time

from _life_common import (
    CODON_TABLE,
    NON_STOP_CODONS,
    bio_numeric_distractors,
    get_target_counts,
    make_adder,
    run_balanced_builders,
)

TOPIC_LABEL = "DNA: The Code of Life"
DNA_BASES = ("A", "T", "G", "C")
COMP_DNA = {"A": "T", "T": "A", "G": "C", "C": "G"}
DNA_TO_MRNA = {"A": "U", "T": "A", "G": "C", "C": "G"}
MRNA_TO_TRNA = {"A": "U", "U": "A", "G": "C", "C": "G"}
MRNA_TO_DNA = {"A": "T", "U": "A", "G": "C", "C": "G"}
ALL_AA = sorted({v for v in CODON_TABLE.values() if v != "STOP"})


def _rand_seq(r: random.Random, length: int) -> str:
    return "".join(r.choice(DNA_BASES) for _ in range(length))


def _mut_seq(r: random.Random, seq: str, n: int = 6) -> list[str]:
    out = []
    seen = {seq}
    comp = {"A": ("T", "G", "C"), "T": ("A", "G", "C"), "G": ("A", "T", "C"), "C": ("A", "T", "G")}
    for _ in range(40):
        lst = list(seq)
        k = r.randint(1, min(3, len(lst)))
        for pos in r.sample(range(len(lst)), k):
            lst[pos] = r.choice(comp[lst[pos]])
        cand = "".join(lst)
        if cand not in seen:
            seen.add(cand)
            out.append(cand)
        if len(out) >= n:
            break
    return out


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 2")

    # ---------------- EASY ----------------
    def b_easy_comp_dna(r: random.Random) -> bool:
        length = r.randint(7, 12)
        seq = _rand_seq(r, length)
        comp = "".join(COMP_DNA[b] for b in seq)
        wrong_mrna = "".join(DNA_TO_MRNA[b] for b in seq)
        wrongs = [wrong_mrna, comp[::-1], seq] + _mut_seq(r, comp, 5)
        diag = None
        if r.random() < 0.35:
            b1 = r.choice([("Adenine (A)", "Thymine (T)", 2), ("Guanine (G)", "Cytosine (C)", 3)])
            diag = {"type": "dna_nucleotide", "config": {"base1": b1[0], "base2": b1[1], "bonds": b1[2], "hide_hints": True}}
        q = (
            f"Determine the complementary DNA base sequence that pairs with the template DNA strand "
            f"$3'\\text{{-}}{seq}\\text{{-}}5'$ during semi-conservative DNA replication."
        )
        exp = f"By complementary base pairing ($\\text{{A}} \\leftrightarrow \\text{{T}}$ and $\\text{{G}} \\leftrightarrow \\text{{C}}$), the complementary strand is {comp}."
        return add_q("easy", "Complementary DNA Replication", q, comp, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_easy_dna_to_mrna(r: random.Random) -> bool:
        length = r.choice([6, 9, 12])
        seq = _rand_seq(r, length)
        mrna = "".join(DNA_TO_MRNA[b] for b in seq)
        wrong_dna = "".join(COMP_DNA[b] for b in seq)
        wrong_t_to_u = seq.replace("T", "U")
        wrongs = [wrong_dna, wrong_t_to_u, mrna[::-1]] + _mut_seq(r, mrna.replace("U", "T"), 3)
        wrongs = [w.replace("T", "U") if r.random() < 0.7 else w for w in wrongs]
        # also replace exact char mutations
        for _ in range(4):
            lst = list(mrna)
            idx = r.randrange(len(lst))
            lst[idx] = r.choice([b for b in ("A", "U", "G", "C") if b != lst[idx]])
            wrongs.append("".join(lst))
        q = f"Write down the mRNA base sequence transcribed from the DNA template strand ${seq}$."
        exp = f"During transcription $\\text{{A}} \\to \\text{{U}}$, $\\text{{T}} \\to \\text{{A}}$, $\\text{{C}} \\to \\text{{G}}$, $\\text{{G}} \\to \\text{{C}}$, yielding {mrna}."
        return add_q("easy", "Transcription (DNA to mRNA)", q, mrna, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_trna_anticodon(r: random.Random) -> bool:
        codons = [r.choice(NON_STOP_CODONS) for _ in range(r.randint(2, 3))]
        mrna_str = "-".join(codons)
        anticodons = "-".join("".join(MRNA_TO_TRNA[b] for b in c) for c in codons)
        dna_like = "-".join("".join(MRNA_TO_DNA[b] for b in c) for c in codons)
        wrongs = [dna_like, mrna_str]
        for _ in range(5):
            alt_c = ["".join(r.choice(("A", "U", "G", "C")) for _ in range(3)) for _ in codons]
            wrongs.append("-".join(alt_c))
        q = f"What sequence of tRNA anticodons pairs with the mRNA codons ${mrna_str}$ during translation at the ribosome?"
        exp = f"Each mRNA codon pairs with its complementary tRNA anticodon ($\\text{{A}} \\leftrightarrow \\text{{U}}$, $\\text{{G}} \\leftrightarrow \\text{{C}}$): {anticodons}."
        return add_q("easy", "tRNA Anticodons", q, anticodons, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_chargaff(r: random.Random) -> bool:
        pct_a = round(r.uniform(14.0, 36.0), 1)
        pct_t = pct_a
        pct_g = round((100.0 - 2.0 * pct_a) / 2.0, 1)
        target_b = r.choice(["G", "C", "T"])
        if target_b == "T":
            val = pct_t
            custom = [pct_g, 100.0 - pct_a, pct_a / 2.0, pct_g * 2.0]
            exp = f"In double-stranded DNA, $\\%\\text{{T}} = \\%\\text{{A}} = {pct_t:.1f}\\%$."
        else:
            val = pct_g
            custom = [pct_a, 100.0 - 2.0 * pct_a, 100.0 - pct_a, (100.0 - pct_a) / 2.0]
            exp = f"$\\%\\text{{T}} = \\%\\text{{A}} = {pct_a:.1f}\\%$, leaving ${100 - 2*pct_a:.1f}\\%$ split equally between G and C, so $\\%\\text{{{target_b}}} = {pct_g:.1f}\\%$."
        ans, wrongs = bio_numeric_distractors(val, unit="%", decimals=1, custom_vals=custom)
        diag = {"type": "dna_nucleotide", "config": {"base1": "A", "base2": "T", "bonds": 2, "hide_hints": True}} if r.random() < 0.35 else None
        org = r.choice(["maize", "human", "yeast", "wheat", "salmon", "fruit fly", "bacterium", "onion"])
        q = (
            f"A double-stranded DNA sample from {org} contains ${pct_a:.1f}\\%$ adenine (A). "
            f"Calculate the percentage of {target_b} ({'thymine' if target_b == 'T' else ('guanine' if target_b == 'G' else 'cytosine')}) bases in this DNA."
        )
        return add_q("easy", "Chargaff Base Composition", q, ans, wrongs, exp, "Routine Procedures", diag)

    # ---------------- MEDIUM ----------------
    def b_med_translate_polypeptide(r: random.Random) -> bool:
        n_codons = r.randint(3, 5)
        mrna_codons = [r.choice(NON_STOP_CODONS) for _ in range(n_codons)]
        dna_codons = ["".join(MRNA_TO_DNA[b] for b in c) for c in mrna_codons]
        aas = [CODON_TABLE[c] for c in mrna_codons]
        ans = "-".join(aas)
        # Subset table shown in prompt (correct codons + 2 decoys) so student can solve cleanly without guessing
        shown_codons = sorted(set(mrna_codons + r.sample(NON_STOP_CODONS, 2)))
        table_txt = "; ".join(f"{c}={CODON_TABLE[c]}" for c in shown_codons)
        # Wrong distractors: reverse order, transcribing DNA->DNA instead of U, or misreading one amino acid
        rev_aas = "-".join(aas[::-1])
        wrongs = [rev_aas]
        for _ in range(7):
            mod = list(aas)
            mod[r.randrange(len(mod))] = r.choice([a for a in ALL_AA if a != mod[0]])
            wrongs.append("-".join(mod))
        dna_str = "-".join(dna_codons)
        q = (
            f"Given the DNA template strand ${dna_str}$ and mRNA genetic code ({table_txt}), "
            f"determine the amino acid sequence formed by transcription and translation."
        )
        exp = f"mRNA codons are ${'-'.join(mrna_codons)}$, which translate using the table to {ans}."
        return add_q("medium", "Transcription and Translation", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_length_stoich(r: random.Random) -> bool:
        n_aa = r.randint(45, 320)
        mode = r.choice(["aa_to_mrna", "aa_to_dna", "mrna_to_aa", "trna_needed"])
        if mode == "aa_to_mrna":
            val = n_aa * 3
            ans, wrongs = bio_numeric_distractors(val, unit="nucleotides", decimals=0, custom_vals=[n_aa, n_aa * 6, n_aa * 2, val + 3])
            q = f"A polypeptide chain contains ${n_aa}$ amino acids. Excluding the stop codon, how many mRNA nucleotides are required to code for this polypeptide?"
            exp = f"Each amino acid is coded by 1 codon (3 nucleotides): ${n_aa} \\times 3 = {val}$ mRNA nucleotides."
        elif mode == "aa_to_dna":
            val = n_aa * 6
            ans, wrongs = bio_numeric_distractors(val, unit="nucleotides", decimals=0, custom_vals=[n_aa * 3, n_aa, val + 6, n_aa * 4])
            q = f"A protein consists of ${n_aa}$ amino acids. Excluding any stop codon, how many total DNA nucleotides (both strands) are needed in the coding region of the gene?"
            exp = f"Coding mRNA needs $3\\times {n_aa} = {n_aa*3}$ bases on the template strand; double-stranded DNA contains $2 \\times {n_aa*3} = {val}$ nucleotides."
        elif mode == "mrna_to_aa":
            bases = n_aa * 3
            val = n_aa
            ans, wrongs = bio_numeric_distractors(val, unit="amino acids", decimals=0, custom_vals=[bases, bases * 2, val + 1, val * 2])
            q = f"An mRNA coding sequence (excluding the stop codon) contains ${bases}$ nitrogenous bases. How many amino acids will the resulting polypeptide contain?"
            exp = f"Each 3 bases form 1 codon coding for 1 amino acid: $\\frac{{{bases}}}{{3}} = {val}$ amino acids."
        else:
            val = n_aa
            ans, wrongs = bio_numeric_distractors(val, unit="tRNA molecules", decimals=0, custom_vals=[n_aa * 3, n_aa * 6, n_aa * 2, n_aa // 3])
            q = f"During synthesis of an enzyme made of ${n_aa}$ amino acids, how many amino-acid-carrying tRNA anticodon cycles must deliver amino acids to the ribosome?"
            exp = f"Each amino acid is brought by 1 tRNA molecule matching its mRNA codon: ${val}$ tRNA molecules."
        return add_q("medium", "Protein Synthesis Stoichiometry", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_hbonds_dna(r: random.Random) -> bool:
        bp = r.choice([100, 150, 200, 250, 300, 400, 500, 600])
        pct_gc_half = r.choice([15, 18, 20, 22, 24, 25, 28, 30, 32, 35])
        n_gc_pairs = int(round(bp * (2.0 * pct_gc_half / 100.0)))
        n_at_pairs = bp - n_gc_pairs
        hbonds = 3 * n_gc_pairs + 2 * n_at_pairs
        diag = {"type": "dna_nucleotide", "config": {"base1": "G", "base2": "C", "bonds": 3, "hide_hints": True}} if r.random() < 0.3 else None
        ans, wrongs = bio_numeric_distractors(
            hbonds, unit="hydrogen bonds", decimals=0,
            custom_vals=[2 * bp, 3 * bp, 2 * n_gc_pairs + 3 * n_at_pairs, hbonds // 2],
        )
        q = (
            f"A double-stranded DNA fragment contains ${bp}$ base pairs (${2*bp}$ nucleotides in total), "
            f"of which ${pct_gc_half}\\%$ of all bases are guanine (G). Given that A=T has 2 hydrogen bonds and G≡C has 3 hydrogen bonds, "
            f"calculate the total number of hydrogen bonds holding the two strands together."
        )
        exp = (
            f"With ${pct_gc_half}\\%$ G, there are ${pct_gc_half}\\%$ C, so ${2*pct_gc_half}\\%$ of base pairs (${n_gc_pairs}$) are G-C (3 H-bonds each) "
            f"and ${n_at_pairs}$ are A-T (2 H-bonds each). Total $= 3({n_gc_pairs}) + 2({n_at_pairs}) = {hbonds}$ hydrogen bonds."
        )
        return add_q("medium", "Hydrogen Bonding Quantitative Analysis", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_dna_profiling(r: random.Random) -> bool:
        # Paternity test: child shares maternal bands from mother, remaining bands MUST come from biological father
        positions = sorted(r.sample(range(1, 15), 8))
        child_bands = sorted(r.sample(positions, 4))
        m_from_mom = child_bands[:2]
        p_from_dad = child_bands[2:]
        mom_extra = r.sample([p for p in positions if p not in child_bands], 2)
        mom_bands = sorted(m_from_mom + mom_extra)

        names = ["Mr Dlamini", "Mr Khumalo", "Mr Naidoo", "Mr Botha", "Mr Mokoena"]
        r.shuffle(names)
        bio_dad = names[0]
        dad_bands = sorted(p_from_dad + r.sample([p for p in positions if p not in p_from_dad], 2))

        wrong_dads = names[1:] + ["None of the males (cannot be determined from DNA)"]
        q = (
            f"In a paternity DNA profile investigation, band positions on an electrophoresis gel are: "
            f"Mother = {mom_bands}, Child = {child_bands}. Possible fathers have bands: "
            f"{bio_dad} = {dad_bands}; {names[1]} = {sorted(r.sample([p for p in positions if p != p_from_dad[0]], 4))}; "
            f"{names[2]} = {sorted(r.sample([p for p in positions if p != p_from_dad[1]], 4))}. "
            f"Who is most likely the biological father of the child?"
        )
        exp = f"After accounting for maternal bands ({m_from_mom}), the remaining child bands ({p_from_dad}) all match {bio_dad}."
        return add_q("medium", "DNA Profiling Paternity", q, bio_dad, wrong_dads, exp, "Higher-Order Reasoning")

    # ---------------- HARD ----------------
    def b_hard_point_mutation(r: random.Random) -> bool:
        mut_type = r.choice(["nonsense", "missense", "silent"])
        c1 = r.choice([c for c in NON_STOP_CODONS if CODON_TABLE[c] not in ("Trp", "Met")])
        aa1 = CODON_TABLE[c1]
        dna1 = "".join(MRNA_TO_DNA[b] for b in c1)
        if mut_type == "nonsense":
            # UAU/UAC -> UAA/UAG, UGG/UGU/UGC -> UGA, AAA/AAG -> UAA/UAG etc.
            stop_pairs = [("UAU", "UAA"), ("UAC", "UAG"), ("UGG", "UGA"), ("UGU", "UGA"), ("UGC", "UGA"), ("AAA", "UAA"), ("AAG", "UAG"), ("GAA", "UAA"), ("GAG", "UAG"), ("CAA", "UAA"), ("CAG", "UAG")]
            orig_c, mut_c = r.choice(stop_pairs)
            dna_orig = "".join(MRNA_TO_DNA[b] for b in orig_c)
            dna_mut = "".join(MRNA_TO_DNA[b] for b in mut_c)
            aa_orig = CODON_TABLE[orig_c]
            prefix_c = r.choice(NON_STOP_CODONS)
            suffix_c = r.choice(NON_STOP_CODONS)
            dna_full_o = "".join(MRNA_TO_DNA[b] for b in prefix_c) + "-" + dna_orig + "-" + "".join(MRNA_TO_DNA[b] for b in suffix_c)
            dna_full_m = "".join(MRNA_TO_DNA[b] for b in prefix_c) + "-" + dna_mut + "-" + "".join(MRNA_TO_DNA[b] for b in suffix_c)
            ans = f"Premature termination (nonsense mutation): {aa_orig} changes to a STOP codon ({mut_c}), cutting the polypeptide short."
            wrongs = [
                f"Silent mutation: {aa_orig} is still inserted so the protein length is unchanged.",
                "Frameshift mutation: all downstream codons shift by one nucleotide.",
                f"Missense mutation: only {aa_orig} changes to Gly while translation continues.",
                "Duplication mutation: the polypeptide doubles in length.",
                "DNA replication halts permanently at the mutated codon.",
            ]
            exp = f"DNA ${dna_orig} \\to {dna_mut}$ transcribes to mRNA ${orig_c} \\to {mut_c}$ (STOP), prematurely terminating translation."
        elif mut_type == "silent":
            # Wobble 3rd-base synonymous codons
            syn_pairs = [c for c in NON_STOP_CODONS if sum(1 for k, v in CODON_TABLE.items() if v == CODON_TABLE[c] and k[:2] == c[:2] and k != c) > 0]
            orig_c = r.choice(syn_pairs)
            mut_c = r.choice([k for k, v in CODON_TABLE.items() if v == CODON_TABLE[orig_c] and k[:2] == orig_c[:2] and k != orig_c])
            dna_orig = "".join(MRNA_TO_DNA[b] for b in orig_c)
            dna_mut = "".join(MRNA_TO_DNA[b] for b in mut_c)
            aa_orig = CODON_TABLE[orig_c]
            prefix_c = r.choice(NON_STOP_CODONS)
            dna_full_o = "".join(MRNA_TO_DNA[b] for b in prefix_c) + "-" + dna_orig
            dna_full_m = "".join(MRNA_TO_DNA[b] for b in prefix_c) + "-" + dna_mut
            ans = f"No change in amino acid sequence (silent mutation): both {orig_c} and {mut_c} code for {aa_orig}."
            wrongs = [
                "Premature STOP codon terminates translation early.",
                f"Missense mutation replaces {aa_orig} with Trp.",
                "Frameshift mutation alters every subsequent amino acid.",
                "The mRNA cannot bind to any tRNA anticodon.",
                "Translation switches from 5' to 3' backwards.",
            ]
            exp = f"Because the genetic code is degenerate, mRNA codons ${orig_c}$ and ${mut_c}$ both code for {aa_orig}."
        else:
            orig_c = r.choice(NON_STOP_CODONS)
            pos_m = r.choice([0, 1])
            mut_c = orig_c[:pos_m] + r.choice([b for b in ("A", "U", "G", "C") if b != orig_c[pos_m]]) + orig_c[pos_m + 1:]
            if CODON_TABLE[mut_c] in (CODON_TABLE[orig_c], "STOP"):
                return False
            dna_orig = "".join(MRNA_TO_DNA[b] for b in orig_c)
            dna_mut = "".join(MRNA_TO_DNA[b] for b in mut_c)
            aa_orig = CODON_TABLE[orig_c]
            aa_mut = CODON_TABLE[mut_c]
            dna_full_o = dna_orig + "-" + "".join(MRNA_TO_DNA[b] for b in r.choice(NON_STOP_CODONS))
            dna_full_m = dna_mut + "-" + dna_full_o.split("-")[1]
            ans = f"Missense substitution: codon {orig_c} ({aa_orig}) mutates to {mut_c}, replacing {aa_orig} with {aa_mut}."
            wrongs = [
                f"Silent mutation: {aa_orig} remains unchanged in the final protein.",
                "Nonsense mutation: translation stops prematurely at the mutated codon.",
                "Frameshift deletion: the reading frame shifts by one base.",
                f"Both amino acids reverse order in the polypeptide.",
                "Transcription produces DNA instead of mRNA at the mutated triplet.",
            ]
            exp = f"DNA ${dna_orig} \\to {dna_mut}$ gives mRNA ${orig_c} \\to {mut_c}$, changing {aa_orig} to {aa_mut}."
        q = (
            f"A point mutation alters a DNA template segment from ${dna_full_o}$ to ${dna_full_m}$ "
            f"(relevant codons: ${orig_c}={CODON_TABLE[orig_c]}$, ${mut_c}={CODON_TABLE[mut_c]}$). Predict the molecular effect on translation."
        )
        return add_q("hard", "Gene Point Mutations", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_frameshift(r: random.Random) -> bool:
        c1, c2, c3 = [r.choice(NON_STOP_CODONS) for _ in range(3)]
        mrna_9 = c1 + c2 + c3
        dna_9 = "".join(MRNA_TO_DNA[b] for b in mrna_9)
        ins_base = r.choice(DNA_BASES)
        # Insert after base 1 of DNA -> shifts frame of codon 1 and codon 2
        dna_mut_10 = dna_9[0] + ins_base + dna_9[1:]
        mrna_mut_10 = "".join(DNA_TO_MRNA[b] for b in dna_mut_10)
        mc1, mc2, mc3 = mrna_mut_10[0:3], mrna_mut_10[3:6], mrna_mut_10[6:9]
        if CODON_TABLE[mc1] == "STOP" or CODON_TABLE[mc2] == "STOP" or CODON_TABLE[mc3] == "STOP":
            return False
        ans = f"{CODON_TABLE[mc1]}-{CODON_TABLE[mc2]}-{CODON_TABLE[mc3]}"
        orig_ans = f"{CODON_TABLE[c1]}-{CODON_TABLE[c2]}-{CODON_TABLE[c3]}"
        if ans == orig_ans:
            return False
        shown = sorted({c1, c2, c3, mc1, mc2, mc3})
        tbl = "; ".join(f"{c}={CODON_TABLE[c]}" for c in shown)
        wrongs = [orig_ans, f"{CODON_TABLE[c1]}-{CODON_TABLE[mc2]}-{CODON_TABLE[c3]}"]
        for _ in range(6):
            wrongs.append(f"{r.choice(ALL_AA)}-{r.choice(ALL_AA)}-{r.choice(ALL_AA)}")
        q = (
            f"An insertion mutation adds the DNA nucleotide {ins_base} immediately after the first base of the template "
            f"${dna_9}$, forming ${dna_mut_10[:9]}$ (for the first 9 bases). Using the codon key ({tbl}), "
            f"determine the resulting 3-amino-acid sequence."
        )
        exp = f"Inserting {ins_base} shifts the reading frame to DNA ${dna_mut_10[:3]}-{dna_mut_10[3:6]}-{dna_mut_10[6:9]}$, transcribing to mRNA ${mc1}-{mc2}-{mc3}$, coding for {ans}."
        return add_q("hard", "Frameshift Mutations", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_reverse_dna_and_sugar_counts(r: random.Random) -> bool:
        if r.random() < 0.5:
            # Reverse engineer DNA template from tRNA anticodons
            ac1, ac2, ac3 = [r.choice(NON_STOP_CODONS) for _ in range(3)]
            # Wait: DNA template is COMPLEMENTARY to mRNA, and tRNA anticodon is COMPLEMENTARY to mRNA!
            # So DNA template has the EXACT SAME sequence as tRNA anticodon except T in place of U!
            dna_t = (ac1 + ac2 + ac3).replace("U", "T")
            mrna_t = "".join(MRNA_TO_TRNA[b] for b in (ac1 + ac2 + ac3))
            comp_dna = "".join(COMP_DNA[b] for b in dna_t)
            wrongs = [mrna_t, comp_dna, dna_t[::-1], comp_dna[::-1]] + _mut_seq(r, dna_t, 4)
            q = (
                f"During translation of a protein, three consecutive tRNA molecules carry anticodons ${ac1}-{ac2}-{ac3}$. "
                f"Deduce the original 9-base DNA template strand sequence that transcribed this mRNA segment."
            )
            exp = f"tRNA anticodons give mRNA ${mrna_t}$; transcribing backwards from mRNA to DNA template yields ${dna_t}$."
            return add_q("hard", "Reverse Mapping DNA from tRNA", q, dna_t, wrongs, exp, "Higher-Order Reasoning")

        n_aa = r.randint(40, 200)
        pct_a = r.choice([18, 20, 22, 24, 26, 28, 30, 32])
        tot_nt = n_aa * 6
        n_c = int(round(tot_nt * ((50 - pct_a) / 100.0)))
        ans, wrongs = bio_numeric_distractors(
            n_c, unit="cytosine nucleotides", decimals=0,
            custom_vals=[tot_nt, n_aa * 3, int(round(tot_nt * pct_a / 100.0)), n_c // 2, n_c * 2],
        )
        q = (
            f"A double-stranded gene segment (excluding the stop codon) codes for a polypeptide of ${n_aa}$ amino acids. "
            f"If ${pct_a}\\%$ of the DNA nucleotides contain adenine, calculate the total number of cytosine nucleotides present across both strands."
        )
        exp = (
            f"Total DNA nucleotides $= 6 \\times {n_aa} = {tot_nt}$. "
            f"Since $\\%\\text{{A}} = \\%\\text{{T}} = {pct_a}\\%$, $\\%\\text{{C}} = 50\\% - {pct_a}\\% = {50 - pct_a}\\%$, giving ${n_c}$ cytosine nucleotides."
        )
        return add_q("hard", "Gene Nucleotide Chargaff Synthesis", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_dna_sugar_phosphate(r: random.Random) -> bool:
        n_aa = r.randint(35, 250)
        tot_nt = n_aa * 6
        ask = r.choice(["deoxyribose", "phosphate", "rungs"])
        if ask == "rungs":
            val = n_aa * 3
            unit = "base pairs"
            custom = [tot_nt, n_aa, val * 2, val + 3]
            exp = f"A double-stranded DNA coding sequence of ${n_aa}$ amino acids spans ${n_aa}\\times 3 = {val}$ complementary base pairs."
        elif ask == "deoxyribose":
            val = tot_nt
            unit = "deoxyribose sugars"
            custom = [n_aa * 3, n_aa, val * 2, val // 3]
            exp = f"Each nucleotide contains 1 deoxyribose sugar; double-stranded DNA has $6 \\times {n_aa} = {val}$ nucleotides and sugars."
        else:
            val = tot_nt
            unit = "phosphate groups"
            custom = [n_aa * 3, n_aa, val * 2, val // 3]
            exp = f"Every nucleotide contains 1 phosphate group, so $6 \\times {n_aa} = {val}$ phosphate groups are present."
        ans, wrongs = bio_numeric_distractors(val, unit=unit, decimals=0, custom_vals=custom)
        q = (
            f"A gene region (excluding introns and stop codon) codes directly for an active peptide of ${n_aa}$ amino acids. "
            f"How many {unit} are present in this double-stranded DNA region?"
        )
        return add_q("hard", "Molecular DNA Structure Counts", q, ans, wrongs, exp, "Higher-Order Reasoning")

    builders = {
        "easy": [b_easy_comp_dna, b_easy_dna_to_mrna, b_easy_trna_anticodon, b_easy_chargaff],
        "medium": [b_med_translate_polypeptide, b_med_length_stoich, b_med_hbonds_dna, b_med_dna_profiling],
        "hard": [b_hard_point_mutation, b_hard_frameshift, b_hard_reverse_dna_and_sugar_counts, b_hard_dna_sugar_phosphate],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/life_sciences/paper2_life_dna_code.json"))
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
