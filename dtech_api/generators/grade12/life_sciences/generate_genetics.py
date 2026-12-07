"""Grade 12 Life Sciences (Paper 2) — Genetics and Inheritance generator."""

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

TOPIC_LABEL = "Genetics and Inheritance"

MONOHYBRID_TRAITS = [
    ("pea stem height", "Tall", "Dwarf", "T", "t"),
    ("pea seed shape", "Round", "Wrinkled", "R", "r"),
    ("pea pod colour", "Green", "Yellow", "G", "g"),
    ("coat colour in mice", "Black", "White", "B", "b"),
    ("wing length in fruit flies", "Long wings", "Vestigial wings", "L", "l"),
    ("human tongue rolling", "Roller", "Non-roller", "R", "r"),
    ("human earlobe attachment", "Free earlobes", "Attached earlobes", "E", "e"),
    ("horn condition in cattle", "Polled", "Horned", "P", "p"),
    ("flower colour in sweet peas", "Purple", "White", "P", "p"),
    ("seed coat colour in beans", "Dark", "Light", "D", "d"),
    ("stem hairiness in tomatoes", "Hairy", "Smooth", "H", "h"),
    ("beak colour in finches", "Black", "Yellow", "B", "b"),
]

ABO_BLOODS = {
    ("I^A I^A", "I^A I^A"): (["A"], {"A": 1.0, "B": 0.0, "AB": 0.0, "O": 0.0}),
    ("I^A i", "I^A i"): (["A", "O"], {"A": 0.75, "B": 0.0, "AB": 0.0, "O": 0.25}),
    ("I^B i", "I^B i"): (["B", "O"], {"A": 0.0, "B": 0.75, "AB": 0.0, "O": 0.25}),
    ("I^A i", "I^B i"): (["A", "B", "AB", "O"], {"A": 0.25, "B": 0.25, "AB": 0.25, "O": 0.25}),
    ("I^A I^B", "ii"): (["A", "B"], {"A": 0.50, "B": 0.50, "AB": 0.0, "O": 0.0}),
    ("I^A I^B", "I^A i"): (["A", "B", "AB"], {"A": 0.50, "B": 0.25, "AB": 0.25, "O": 0.0}),
    ("I^A I^B", "I^B i"): (["A", "B", "AB"], {"A": 0.25, "B": 0.50, "AB": 0.25, "O": 0.0}),
    ("I^A I^B", "I^A I^B"): (["A", "B", "AB"], {"A": 0.25, "B": 0.25, "AB": 0.50, "O": 0.0}),
    ("I^A i", "ii"): (["A", "O"], {"A": 0.50, "B": 0.0, "AB": 0.0, "O": 0.50}),
    ("I^B i", "ii"): (["B", "O"], {"A": 0.0, "B": 0.50, "AB": 0.0, "O": 0.50}),
}


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 2")

    # ---------------- EASY ----------------
    def b_easy_monohybrid_pct(r: random.Random) -> bool:
        trait, dom_p, rec_p, D, d = r.choice(MONOHYBRID_TRAITS)
        crosses = [
            (f"{D}{d}", f"{D}{d}", "both heterozygous", 75.0, 25.0),
            (f"{D}{d}", f"{d}{d}", "heterozygous crossed with homozygous recessive", 50.0, 50.0),
            (f"{D}{D}", f"{d}{d}", "homozygous dominant crossed with homozygous recessive", 100.0, 0.0),
            (f"{D}{D}", f"{D}{d}", "homozygous dominant crossed with heterozygous", 100.0, 0.0),
        ]
        g1, g2, desc, pct_dom, pct_rec = r.choice(crosses)
        ask_dom = r.random() < 0.5
        target_p = dom_p if ask_dom else rec_p
        val = pct_dom if ask_dom else pct_rec
        diag = {
            "type": "monohybrid_mendel",
            "config": {"trait": trait.title(), "p1": [g1[0], g1[1]], "p2": [g2[0], g2[1]], "hide_offspring": True},
        } if r.random() < 0.35 else None
        n_prog = r.randint(5, 1000) * 4
        if r.random() < 0.90:
            exp_cnt = round(n_prog * (val / 100.0), 0)
            ans, wrongs = bio_numeric_distractors(
                exp_cnt, unit="offspring", decimals=0,
                custom_vals=[n_prog - exp_cnt, n_prog * 0.25, n_prog * 0.5, n_prog * 0.75, float(n_prog)],
            )
            q = (
                f"In {trait}, {dom_p} (${D}$) is completely dominant over {rec_p} (${d}$). "
                f"From a cross ${g1} \\times {g2}$ ({desc}) producing ${n_prog}$ offspring, how many are expected to show the {target_p.lower()} phenotype?"
            )
            exp = f"From ${g1} \\times {g2}$, ${val:.0f}\\%$ exhibit {target_p.lower()}: ${val/100:.2f} \\times {n_prog} = {exp_cnt:.0f}$ offspring."
        else:
            ans, wrongs = bio_numeric_distractors(val, unit="%", decimals=0, custom_vals=[0, 25, 50, 75, 100, 33, 67])
            q = (
                f"In {trait}, {dom_p} (${D}$) is completely dominant over {rec_p} (${d}$). "
                f"What percentage of offspring from ${g1} \\times {g2}$ ({desc}) will show the {target_p.lower()} phenotype?"
            )
            exp = f"Punnett square of ${g1} \\times {g2}$ gives ${val:.0f}\\%$ {target_p.lower()}."
        return add_q("easy", "Monohybrid Crosses", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_easy_abo_blood(r: random.Random) -> bool:
        (p1, p2), (possible_groups, probs) = r.choice(list(ABO_BLOODS.items()))
        target_g = r.choice(["A", "B", "AB", "O"])
        prob_pct = probs[target_g] * 100.0
        n_fam = r.randint(1, 5)
        diag = {
            "type": "punnett_square",
            "config": {"p1": p1.split(" ") if " " in p1 else [p1[0:2], p1[2:]], "p2": p2.split(" ") if " " in p2 else [p2[0:2], p2[2:]], "cross_label": f"{p1} × {p2}", "hide_offspring": True},
        } if r.random() < 0.35 else None
        n_births = r.randint(24, 3500)
        if probs[target_g] > 0 and r.random() < 0.90:
            exp_cnt = round(n_births * probs[target_g], 0)
            ans, wrongs = bio_numeric_distractors(
                exp_cnt, unit="children", decimals=0,
                custom_vals=[n_births - exp_cnt, n_births * 0.25, n_births * 0.5, n_births * 0.75, float(n_births)],
            )
            q = (
                f"Across ${n_births}$ births to couples with ABO blood genotypes ${p1}$ and ${p2}$, "
                f"how many children are expected to have blood group {target_g}?"
            )
            exp = f"Crossing ${p1} \\times {p2}$ gives probability ${prob_pct:.0f}\\%$ for group {target_g}: ${probs[target_g]:.2f} \\times {n_births} = {exp_cnt:.0f}$ children."
        else:
            ans, wrongs = bio_numeric_distractors(prob_pct, unit="%", decimals=0, custom_vals=[0, 25, 50, 75, 100, 12.5, 33])
            q = (
                f"In a family with ${n_births % 5 + 1}$ children, one parent has blood genotype ${p1}$ and the other has ${p2}$. "
                f"What is the probability that their next child will have blood group {target_g}?"
            )
            exp = f"Crossing ${p1} \\times {p2}$ produces blood group {target_g} with probability ${prob_pct:.0f}\\%$."
        return add_q("easy", "ABO Multiple Alleles", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_easy_incomplete_codom(r: random.Random) -> bool:
        mode = r.choice(["incomplete", "codominance"])
        if mode == "incomplete":
            sp = r.choice([("snapdragon", "Red (RR)", "Pink (RW)", "White (WW)"), ("four-o'clock", "Red (RR)", "Pink (RW)", "White (WW)")])
            cross = r.choice([
                ("RR", "WW", 0, 100, 0),
                ("RW", "RW", 25, 50, 25),
                ("RR", "RW", 50, 50, 0),
                ("WW", "RW", 0, 50, 50),
            ])
            g1, g2, p_r, p_p, p_w = cross
            ask = r.choice([(sp[1], p_r), (sp[2], p_p), (sp[3], p_w)])
            n_plants = r.randint(24, 2400)
            cnt = round(n_plants * (ask[1] / 100.0), 0)
            ans, wrongs = bio_numeric_distractors(cnt, unit="plants", decimals=0, custom_vals=[n_plants * 0.25, n_plants * 0.5, n_plants * 0.75, float(n_plants), n_plants - cnt])
            q = (
                f"In {sp[0]} plants showing incomplete dominance, a cross ${g1} \\times {g2}$ yields ${n_plants}$ offspring. "
                f"How many offspring are expected to be {ask[0]}?"
            )
            exp = f"${g1} \\times {g2}$ gives ${ask[1]}\\%$ {ask[0]}: ${ask[1]/100:.2f} \\times {n_plants} = {cnt:.0f}$ plants."
        else:
            cross = r.choice([
                ("C^RC^R", "C^WC^W", 0, 100, 0),
                ("C^RC^W", "C^RC^W", 25, 50, 25),
                ("C^RC^R", "C^RC^W", 50, 50, 0),
            ])
            g1, g2, p_r, p_roan, p_w = cross
            ask = r.choice([("Red coat", p_r), ("Roan (spotted red & white)", p_roan), ("White coat", p_w)])
            n_calves = r.randint(16, 2400)
            cnt = round(n_calves * (ask[1] / 100.0), 0)
            ans, wrongs = bio_numeric_distractors(cnt, unit="calves", decimals=0, custom_vals=[n_calves * 0.25, n_calves * 0.5, n_calves * 0.75, float(n_calves), n_calves - cnt])
            q = (
                f"Coat colour in Shorthorn cattle shows codominance ($C^R$ red, $C^W$ white, $C^RC^W$ roan). "
                f"If ${n_calves}$ calves result from ${g1} \\times {g2}$, how many calves are expected to have {ask[0]}?"
            )
            exp = f"${g1} \\times {g2}$ produces ${ask[1]}\\%$ {ask[0]}: ${ask[1]/100:.2f} \\times {n_calves} = {cnt:.0f}$ calves."
        diag = {"type": "incomplete_codominance", "config": {"mode": mode, "hide_f1": True, "hide_title": True}} if r.random() < 0.35 else None
        return add_q("easy", "Incomplete Dominance and Codominance", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_easy_sex_det(r: random.Random) -> bool:
        n_sons = r.randint(1, 10)
        diag = {"type": "sex_determination", "config": {"hide_offspring": True}} if r.random() < 0.45 else None
        target_sex = r.choice(["baby boy (XY)", "baby girl (XX)"])
        if r.random() < 0.90:
            n_births = r.randint(40, 4000)
            exp_cnt = round(n_births * 0.5, 0)
            ans, wrongs = bio_numeric_distractors(
                exp_cnt, unit="babies", decimals=0,
                custom_vals=[n_births * 0.25, n_births * 0.75, float(n_births), n_births * 0.33, n_births * 0.125],
            )
            q = f"Across ${n_births}$ independent single-fetus births in a regional hospital, how many newborn infants are statistically expected to be a {target_sex}?"
            exp = f"Human sex determination is a $1:1$ ($50\\%$) cross $XX \\times XY$, giving $0.50 \\times {n_births} = {exp_cnt:.0f}$ babies."
            return add_q("easy", "Sex Determination", q, ans, wrongs, exp, "Routine Procedures", diag)
        ans = "50%"
        wrongs = ["25%", "75%", "100%", "0%", "12.5%", "33%"]
        q = (
            f"A human couple already has ${n_sons}$ {'boy' if n_sons == 1 else 'boys'}. "
            f"What is the biological probability that their next child will be a {target_sex}?"
        )
        exp = "Each fertilisation is an independent event: the father produces 50% X-bearing sperm and 50% Y-bearing sperm, giving a constant 50% chance."
        return add_q("easy", "Sex Determination", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    # ---------------- MEDIUM ----------------
    def b_med_xlinked_recessive(r: random.Random) -> bool:
        cond, allele_d, allele_r = r.choice([
            ("haemophilia", "X^H", "X^h"),
            ("red-green colour blindness", "X^D", "X^d"),
        ])
        cases = [
            (f"{allele_d}{allele_r}", f"{allele_d}Y", "carrier mother and unaffected father",
             [("child with " + cond, 25.0), ("son with " + cond, 50.0), ("carrier daughter", 25.0), ("unaffected son", 25.0)]),
            (f"{allele_d}{allele_r}", f"{allele_r}Y", "carrier mother and affected father",
             [("child with " + cond, 50.0), ("affected daughter", 25.0), ("unaffected daughter (carrier)", 25.0), ("affected son", 50.0)]),
            (f"{allele_r}{allele_r}", f"{allele_d}Y", "affected mother and unaffected father",
             [("affected son (out of all children)", 50.0), ("carrier daughter (out of all children)", 50.0), ("affected daughter", 0.0)]),
            (f"{allele_d}{allele_d}", f"{allele_r}Y", "homozygous unaffected mother and affected father",
             [("affected child", 0.0), ("carrier daughter (out of all children)", 50.0), ("affected son", 0.0)]),
        ]
        m_g, f_g, desc, targets_list = r.choice(cases)
        tgt_desc, pct = r.choice(targets_list)
        if r.random() < 0.90 and pct > 0:
            n_boys_or_kids = r.randint(24, 3500)
            expected = round(n_boys_or_kids * (pct / 100.0), 0)
            ans, wrongs = bio_numeric_distractors(
                expected, unit="offspring", decimals=0,
                custom_vals=[n_boys_or_kids * 0.25, n_boys_or_kids * 0.5, n_boys_or_kids * 0.75, n_boys_or_kids - expected, float(n_boys_or_kids)],
            )
            q = (
                f"In a genetic survey of X-linked recessive {cond} (${m_g} \\times {f_g}$, {desc}) over ${n_boys_or_kids}$ births, "
                f"how many individuals are expected to be: {tgt_desc}?"
            )
            exp = f"The probability is ${pct:.0f}\\%$, giving ${pct/100:.2f} \\times {n_boys_or_kids} = {expected:.0f}$ individuals."
        else:
            ans, wrongs = bio_numeric_distractors(pct, unit="%", decimals=0, custom_vals=[0, 25, 50, 75, 100, 12.5])
            art = "an" if tgt_desc[0].lower() in "aeiou" else "a"
            q = (
                f"Consider X-linked recessive {cond} in a cross between a {desc} (${m_g} \\times {f_g}$). "
                f"What is the probability of obtaining {art} {tgt_desc}?"
            )
            exp = f"Setting up the Punnett grid for ${m_g} \\times {f_g}$ gives ${pct:.0f}\\%$ for {tgt_desc}."
        return add_q("medium", "Sex-Linked Inheritance", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_dihybrid_ratios(r: random.Random) -> bool:
        n_prog = r.randint(10, 450) * 16
        cross_type = r.choice(["double_het", "test_cross"])
        diag = {"type": "dihybrid_cross", "config": {"p1": ["RY", "Ry", "rY", "ry"], "p2": ["RY", "Ry", "rY", "ry"]}} if (cross_type == "double_het" and r.random() < 0.45) else None
        if cross_type == "double_het":
            targets_d = [
                ("both dominant traits (e.g. Round Yellow)", 9.0 / 16.0),
                ("first trait dominant, second trait recessive (e.g. Round Green)", 3.0 / 16.0),
                ("first trait recessive, second trait dominant (e.g. Wrinkled Yellow)", 3.0 / 16.0),
                ("double homozygous recessive (e.g. Wrinkled Green)", 1.0 / 16.0),
            ]
            desc_t, frac = r.choice(targets_d)
            exp_cnt = n_prog * frac
            ans, wrongs = bio_numeric_distractors(
                exp_cnt, unit="plants", decimals=0,
                custom_vals=[n_prog * 9 / 16, n_prog * 3 / 16, n_prog * 1 / 16, n_prog * 0.25, n_prog * 0.5],
            )
            q = (
                f"In a classic Mendelian dihybrid cross ($RrYy \\times RrYy$) obeying independent assortment, "
                f"${n_prog}$ F2 pea plants are grown. How many plants are expected to display {desc_t}?"
            )
            exp = f"The 9:3:3:1 dihybrid F2 ratio gives fraction $\\frac{{{int(frac*16)}}}{{16}}$, so $\\frac{{{int(frac*16)}}}{{16}} \\times {n_prog} = {exp_cnt:.0f}$ plants."
        else:
            exp_cnt = n_prog * 0.25
            ans, wrongs = bio_numeric_distractors(
                exp_cnt, unit="plants", decimals=0,
                custom_vals=[n_prog * 0.5, n_prog * 9 / 16, n_prog * 1 / 16, n_prog * 0.75, float(n_prog)],
            )
            q = (
                f"A double-heterozygous F1 pea plant ($RrYy$) is test-crossed with a homozygous recessive plant ($rryy$), producing ${n_prog}$ offspring. "
                f"How many offspring are expected to be double recessive (wrinkled green, $rryy$)?"
            )
            exp = f"$RrYy \\times rryy$ gives a $1:1:1:1$ phenotypic ratio ($25\\%$ each): $0.25 \\times {n_prog} = {exp_cnt:.0f}$ plants."
        return add_q("medium", "Dihybrid Crosses", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_pedigree_deduce(r: random.Random) -> bool:
        trait = r.choice(["cystic fibrosis", "albinism", "Tay-Sachs disease", "sickle-cell trait", "attached earlobes"])
        # Autosomal recessive: I-1 and I-2 unaffected, child II-2 affected -> both parents Aa; OR I-1 affected, I-2 unaffected
        n_fam = r.randint(15, 1200)
        mode = r.choice(["both_unaff_child_aff", "one_aff_dominant"])
        if mode == "both_unaff_child_aff":
            diag = {"type": "pedigree", "config": {"affected": ["II-2"]}}
            exp_aff = round(n_fam * 0.25, 1)
            if r.random() < 0.72:
                ans, wrongs = bio_numeric_distractors(
                    exp_aff, unit="children", decimals=1,
                    custom_vals=[n_fam * 0.5, n_fam * 0.75, float(n_fam), n_fam * 0.125],
                )
                q = (
                    f"Across ${n_fam}$ children born to carrier parents (like I-1 and I-2 in the pedigree who have affected child II-2) "
                    f"for autosomal recessive {trait}, how many are expected to inherit the condition?"
                )
                exp = f"Both parents are heterozygous carriers ($Aa \\times Aa$), giving $25\\%$ affected: $0.25 \\times {n_fam} = {exp_aff:.1f}$ children."
                return add_q("medium", "Pedigree Analysis", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)
            q = (
                f"In the pedigree for autosomal recessive {trait}, unaffected parents I-1 and I-2 have an affected son II-2. "
                f"What are the genotypes of I-1, I-2, and the probability that their next child (II-5) is ALSO affected?"
            )
            ans = "Both parents are heterozygous (Aa); probability is 25%"
            wrongs = [
                "Both parents are homozygous recessive (aa); probability is 100%",
                "One parent is AA and one is Aa; probability is 50%",
                "Both parents are homozygous dominant (AA); probability is 0%",
                "Both parents are Aa; probability is 75%",
                "Mother is X^A X^a and father is X^a Y; probability is 50%",
            ]
            exp = "Two unaffected parents producing an affected recessive child MUST both be heterozygous carriers ($Aa \\times Aa$), giving 25% $aa$."
        else:
            diag = {"type": "pedigree", "config": {"affected": ["I-1", "II-2", "III-1"]}}
            q = (
                "In the pedigree shown, affected male I-1 and unaffected female I-2 produce affected son II-2 and unaffected children II-1 and II-4. "
                "If the condition is autosomal dominant (A = affected, a = unaffected), what MUST the genotype of I-1 be?"
            )
            ans = "Heterozygous (Aa)"
            wrongs = [
                "Homozygous dominant (AA)",
                "Homozygous recessive (aa)",
                "Hemizygous recessive (X^a Y)",
                "Co-dominant heterozygous (AB)",
                "Cannot be determined without DNA profiling",
            ]
            exp = "Because I-1 has unaffected children (II-1, II-4 = $aa$), I-1 must carry a recessive $a$ allele and therefore be heterozygous $Aa$."
        return add_q("medium", "Pedigree Analysis", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    def b_med_monohybrid_backsolve(r: random.Random) -> bool:
        trait, dom_p, rec_p, D, d = r.choice(MONOHYBRID_TRAITS)
        k = r.randint(15, 95)
        n_dom = 3 * k + r.randint(-2, 2)
        n_rec = k
        tot = n_dom + n_rec
        q = (
            f"Two plants showing the dominant {dom_p.lower()} phenotype in {trait} are crossed and yield ${n_dom}$ {dom_p.lower()} offspring "
            f"and ${n_rec}$ {rec_p.lower()} offspring (total ${tot}$). Deduce the genotypes of the two parent plants."
        )
        ans = f"Both parents are heterozygous ({D}{d} × {D}{d})"
        wrongs = [
            f"One parent is {D}{D} and the other is {D}{d}",
            f"One parent is {D}{d} and the other is {d}{d}",
            f"Both parents are homozygous dominant ({D}{D} × {D}{D})",
            f"Both parents are homozygous recessive ({d}{d} × {d}{d})",
            f"One parent is {D}{D} and the other is {d}{d}",
        ]
        exp = f"The offspring ratio is roughly $3:1$ (${n_dom}:{n_rec}$), which only occurs when crossing two heterozygotes (${D}{d} \\times {D}{d}$)."
        return add_q("medium", "Deducing Parental Genotypes", q, ans, wrongs, exp, "Higher-Order Reasoning")

    # ---------------- HARD ----------------
    def b_hard_pedigree_multigen(r: random.Random) -> bool:
        cond = r.choice(["phenylketonuria (PKU)", "cystic fibrosis", "albinism", "galactosaemia", "thalassaemia"])
        n_sibs = r.randint(2, 6)
        # III-1 is affected (aa) -> parents II-2 (affected? No let's vary pedigree!)
        # Case: I-1 & I-2 unaffected, II-1 affected (aa) => II-2 is unaffected sibling of II-1 -> prob II-2 is carrier (Aa) = 2/3!
        # Or II-2 is affected (aa) and II-3 is unaffected carrier (Aa) -> prob III-1 affected = 50% (already shown!), prob III-3 = 50%
        mode = r.choice(["affected_plus_carrier", "both_unaff_sib_carrier"])
        if r.random() < 0.72:
            n_fam = r.randint(36, 960)
            if mode == "affected_plus_carrier":
                diag = {"type": "pedigree", "config": {"affected": ["I-1", "II-2", "III-1"]}}
                exp_aff = round(n_fam * 0.5, 1)
                ans, wrongs = bio_numeric_distractors(
                    exp_aff, unit="children", decimals=1,
                    custom_vals=[n_fam * 0.25, n_fam * 0.75, n_fam * 2 / 3, float(n_fam)],
                )
                q = (
                    f"Across ${n_fam}$ births recorded in pedigrees for autosomal recessive {cond} where one parent is affected ($aa$) "
                    f"and the unaffected partner already has an affected child ($Aa$), how many children are expected to have {cond}?"
                )
                exp = f"Crossing $aa \\times Aa$ gives a $50\\%$ chance per birth: $0.50 \\times {n_fam} = {exp_aff:.1f}$ children."
            else:
                diag = {"type": "pedigree", "config": {"affected": ["II-1"]}}
                exp_car = round(n_fam * (2.0 / 3.0), 1)
                ans, wrongs = bio_numeric_distractors(
                    exp_car, unit="carriers", decimals=1,
                    custom_vals=[n_fam * 0.5, n_fam * 0.25, n_fam * 0.75, float(n_fam)],
                )
                q = (
                    f"In a screening study of ${n_fam}$ phenotypically unaffected siblings whose unaffected parents ($Aa \\times Aa$) previously had a child with autosomal recessive {cond}, "
                    f"how many of these unaffected siblings are statistically expected to be heterozygous carriers ($Aa$)?"
                )
                exp = f"Among unaffected offspring of $Aa \\times Aa$ ($1 AA : 2 Aa$), $2/3$ are carriers: $(2/3) \\times {n_fam} = {exp_car:.1f}$ carriers."
            return add_q("hard", "Multi-Generation Pedigree Probability", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)
        if mode == "affected_plus_carrier":
            diag = {"type": "pedigree", "affected": ["I-1", "II-2", "III-1"]}
            q = (
                f"The pedigree traces autosomal recessive {cond} (A = normal, a = affected). "
                f"Individual II-2 is affected, II-3 is unaffected, and their first child III-1 is affected while III-2 is unaffected. "
                f"What is the exact percentage chance that their {n_sibs + 1}th child will also have {cond}?"
            )
            ans = "50%"
            wrongs = ["25%", "75%", "100%", "0%", "12.5%", "33%"]
            exp = "II-2 is $aa$ and II-3 is an obligate carrier $Aa$ (since III-1 is $aa$). Crossing $aa \\times Aa$ gives a 50% chance per pregnancy."
        else:
            diag = {"type": "pedigree", "affected": ["II-1"]}
            q = (
                f"In a pedigree for autosomal recessive {cond}, unaffected parents I-1 and I-2 have an affected child II-1 and an unaffected daughter II-4. "
                f"What is the probability that unaffected daughter II-4 is a heterozygous carrier (Aa)?"
            )
            ans = "2/3 (66.7%)"
            wrongs = ["1/2 (50.0%)", "1/4 (25.0%)", "3/4 (75.0%)", "100%", "1/3 (33.3%)"]
            exp = "Parents are $Aa \\times Aa$, yielding $1 AA : 2 Aa : 1 aa$. Given II-4 is NOT $aa$, 2 of the remaining 3 genotypes ($AA, Aa, Aa$) are carriers: $2/3$."
        return add_q("hard", "Multi-Generation Pedigree Probability", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    def b_hard_combined_prob(r: random.Random) -> bool:
        (p1, p2), (_, abo_probs) = r.choice([p for p in ABO_BLOODS.items() if p[0] != ("I^A I^A", "I^A I^A")])
        bg = r.choice([g for g, v in abo_probs.items() if v > 0])
        p_bg = abo_probs[bg]
        x_cases = [
            ("carrier mother (X^H X^h) and unaffected father (X^H Y)", "haemophilic boy (X^h Y)", 0.25),
            ("carrier mother (X^H X^h) and affected father (X^h Y)", "affected girl (X^h X^h)", 0.25),
            ("carrier mother (X^H X^h) and unaffected father (X^H Y)", "unaffected girl (XX)", 0.50),
        ]
        x_desc, x_tgt, p_x = r.choice(x_cases)
        art_xt = "an" if x_tgt[0].lower() in "aeiou" else "a"
        comb_pct = p_bg * p_x * 100.0
        if r.random() < 0.70:
            n_fam = r.randint(48, 960)
            exp_cnt = round(n_fam * p_bg * p_x, 1)
            ans, wrongs = bio_numeric_distractors(
                exp_cnt, unit="children", decimals=1,
                custom_vals=[n_fam * p_bg, n_fam * p_x, n_fam * 0.25, n_fam * 0.5, float(n_fam)],
            )
            q = (
                f"In a genetic cohort of ${n_fam}$ children born to couples with ABO blood genotypes ${p1}$ and ${p2}$ and X-linked haemophilia parents ({x_desc}), "
                f"how many children are expected to have BOTH blood group {bg} AND be {art_xt} {x_tgt}?"
            )
            exp = f"Joint probability $= ({p_bg:.2f})({p_x:.2f}) = {p_bg*p_x:.4f}$, giving ${p_bg*p_x:.4f} \\times {n_fam} = {exp_cnt:.1f}$ children."
            return add_q("hard", "Combined Two-Locus Probability", q, ans, wrongs, exp, "Higher-Order Reasoning")
        ans, wrongs = bio_numeric_distractors(
            comb_pct, unit="%", decimals=2,
            custom_vals=[p_bg * 100.0, p_x * 100.0, (p_bg + p_x) * 100.0, 50.0, 25.0, comb_pct * 2.0],
        )
        q = (
            f"A couple have ABO blood genotypes ${p1}$ and ${p2}$, and for X-linked haemophilia are a {x_desc}. "
            f"Assuming independent assortment, calculate the percentage probability that a child conceived by them will have BOTH blood group {bg} AND be {art_xt} {x_tgt}."
        )
        exp = f"By the product rule for independent genes: $P = P(\\text{{group {bg}}}) \\times P(\\text{{{x_tgt}}}) = ({p_bg:.2f})({p_x:.2f}) = {comb_pct:.2f}\\%$."
        return add_q("hard", "Combined Two-Locus Probability", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_gm_yield_comparison(r: random.Random) -> bool:
        area_ha = round(r.uniform(12.0, 85.0), 1)
        conv_yield = round(r.uniform(3.2, 6.0), 2)
        gain_pct = r.randint(15, 42)
        gm_yield = conv_yield * (1.0 + gain_pct / 100.0)
        extra_tonnes = (gm_yield - conv_yield) * area_ha
        ans, wrongs = bio_numeric_distractors(
            extra_tonnes, unit="tonnes", decimals=2,
            custom_vals=[gm_yield * area_ha, conv_yield * area_ha, extra_tonnes * 0.5, extra_tonnes * 2.0],
        )
        crop = r.choice(["Bt maize", "herbicide-tolerant soya", "pest-resistant cotton"])
        q = (
            f"A South African farm of ${area_ha:.1f}\\text{{ hectares}}$ switches from a conventional variety yielding ${conv_yield:.2f}\\text{{ tonnes/ha}}$ "
            f"to genetically modified {crop}, which increases yield per hectare by ${gain_pct}\\%$. "
            f"Calculate the total additional harvest gained across the entire farm in tonnes."
        )
        exp = f"Gain per hectare $= {conv_yield:.2f} \\times {gain_pct/100:.2f} = {gm_yield - conv_yield:.3f}\\text{{ t/ha}}$; total extra $= {area_ha:.1f} \\times {gm_yield - conv_yield:.3f} = {extra_tonnes:.2f}\\text{{ tonnes}}$."
        return add_q("hard", "Biotechnology Crop Yield Analysis", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_dihybrid_partial(r: random.Random) -> bool:
        # Di-hybrid where one locus is incomplete dominance (1:2:1) and one is complete dominance (3:1)
        n_prog = r.randint(10, 600) * 16
        frac_opts = [
            ("tall (T_) with pink flowers (RW)", 3.0 / 4.0 * 2.0 / 4.0, "3/4 × 2/4 = 6/16"),
            ("dwarf (tt) with pink flowers (RW)", 1.0 / 4.0 * 2.0 / 4.0, "1/4 × 2/4 = 2/16"),
            ("tall (T_) with red flowers (RR)", 3.0 / 4.0 * 1.0 / 4.0, "3/4 × 1/4 = 3/16"),
            ("dwarf (tt) with white flowers (WW)", 1.0 / 4.0 * 1.0 / 4.0, "1/4 × 1/4 = 1/16"),
        ]
        desc, frac, frac_txt = r.choice(frac_opts)
        exp_cnt = n_prog * frac
        ans, wrongs = bio_numeric_distractors(
            exp_cnt, unit="plants", decimals=0,
            custom_vals=[n_prog * 9 / 16, n_prog * 3 / 16, n_prog * 6 / 16, n_prog * 1 / 16, n_prog * 2 / 16],
        )
        q = (
            f"In garden plants, tall ($T$) is completely dominant over dwarf ($t$), while flower colour shows incomplete dominance ($RR$ red, $RW$ pink, $WW$ white). "
            f"From a cross $TtRW \\times TtRW$ yielding ${n_prog}$ seedlings, how many seedlings are expected to be {desc}?"
        )
        exp = f"Multiplying independent locus probabilities gives ${frac_txt}$, so ${frac:.4f} \\times {n_prog} = {exp_cnt:.0f}$ plants."
        return add_q("hard", "Non-Mendelian Dihybrid Crosses", q, ans, wrongs, exp, "Higher-Order Reasoning")

    builders = {
        "easy": [b_easy_monohybrid_pct, b_easy_monohybrid_pct, b_easy_abo_blood, b_easy_abo_blood, b_easy_incomplete_codom, b_easy_incomplete_codom, b_easy_sex_det, b_easy_sex_det],
        "medium": [b_med_xlinked_recessive, b_med_xlinked_recessive, b_med_xlinked_recessive, b_med_dihybrid_ratios, b_med_dihybrid_ratios, b_med_dihybrid_ratios, b_med_monohybrid_backsolve, b_med_monohybrid_backsolve, b_med_pedigree_deduce],
        "hard": [b_hard_pedigree_multigen, b_hard_combined_prob, b_hard_combined_prob, b_hard_combined_prob, b_hard_gm_yield_comparison, b_hard_gm_yield_comparison, b_hard_dihybrid_partial, b_hard_dihybrid_partial],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/life_sciences/paper2_life_genetics.json"))
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
