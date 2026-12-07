"""Grade 12 Life Sciences (Paper 1) — Human Reproduction generator."""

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

TOPIC_LABEL = "Human Reproduction"

ANATOMY_REPRO = [
    ("Seminiferous tubules", "site inside the testes where meiosis (spermatogenesis) produces haploid spermatozoa", "male"),
    ("Leydig (interstitial) cells", "cells between seminiferous tubules that secrete testosterone", "male"),
    ("Epididymis", "coiled tube where immature sperm are stored and mature until ejaculation", "male"),
    ("Prostate gland", "gland secreting an alkaline fluid that neutralises acidic vaginal/urethral conditions and activates sperm motility", "male"),
    ("Acrosome of a sperm", "cap-like organelle containing hydrolytic enzymes to digest the zona pellucida of the ovum", "male"),
    ("Middle piece of a sperm", "region packed with spiralled mitochondria supplying ATP for flagellum movement", "male"),
    ("Fallopian tube (oviduct)", "site where fertilisation normally occurs and ciliated epithelium moves the zygote towards the uterus", "female"),
    ("Endometrium", "vascularised inner lining of the uterus that thickens for implantation of the blastocyst", "female"),
    ("Graafian follicle", "mature ovarian follicle that secretes oestrogen and ruptures during ovulation to release a secondary oocyte", "female"),
    ("Corpus luteum", "yellow endocrine structure formed from the ruptured follicle that secretes progesterone to maintain the endometrium", "female"),
]


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 1")

    # ---------------- EASY ----------------
    def b_easy_anatomy_role(r: random.Random) -> bool:
        struct, func, _ = r.choice(ANATOMY_REPRO)
        s_inline = struct if struct.startswith(("Leydig", "Graafian")) else struct.lower()
        is_pl = struct.endswith("s")
        all_names = [a[0] for a in ANATOMY_REPRO]
        wrongs = [x for x in all_names if x != struct]
        if r.random() < 0.5:
            q = f"Identify the human reproductive structure described as: '{func}'."
            ans = struct
            exp = f"{struct} {'are' if is_pl else 'is'} the {func}."
        else:
            q = f"What is the primary biological function of the {s_inline} in human reproduction?"
            ans = func[0].upper() + func[1:]
            wrongs = [a[1][0].upper() + a[1][1:] for a in ANATOMY_REPRO if a[0] != struct]
            exp = f"The {s_inline} {'serve' if is_pl else 'serves'} as the {func}."
        return add_q("easy", "Reproductive Anatomy and Gametes", q, ans, wrongs, exp, "Knowledge / Comprehension")

    def b_easy_cycle_ovulation_day(r: random.Random) -> bool:
        cycle_len = r.randint(24, 36)
        ovul_day = cycle_len - 14
        diag = {"type": "menstrual_cycle", "config": {"highlight_hormone": r.choice(["LH", "Progesterone"]), "hide_hormone_names": True}} if r.random() < 0.4 else None
        if r.random() < 0.6:
            ans, wrongs = bio_numeric_distractors(
                ovul_day, unit="Day", decimals=0,
                custom_vals=[cycle_len // 2, 14, ovul_day + 3, ovul_day - 3, cycle_len - 7],
            )
            ans = f"Day {ovul_day}"
            wrongs = [f"Day {int(float(w.split()[0]))}" for w in wrongs]
            q = (
                f"Assuming a constant 14-day luteal phase, on which day of a regular ${cycle_len}$-day menstrual cycle "
                f"is ovulation expected to occur?"
            )
            exp = f"Because the luteal phase after ovulation is consistently 14 days, ovulation occurs on Day ${cycle_len} - 14 = \\text{{Day }}{ovul_day}$."
        else:
            start_day = ovul_day - 3
            end_day = ovul_day + 2
            ans = f"Days {start_day} to {end_day}"
            wrongs = [
                "Days 1 to 5",
                f"Days {cycle_len - 5} to {cycle_len}",
                f"Days 14 to {cycle_len}",
                f"Days {max(1, ovul_day - 9)} to {max(3, ovul_day - 6)}",
                "Days 2 to 7",
            ]
            q = (
                f"In a regular ${cycle_len}$-day menstrual cycle where ovulation happens on Day ${ovul_day}$ "
                f"(sperm survive ~3 days, ovum survives ~24–48 hours), which window represents the highest fertile period?"
            )
            exp = f"Fertilisation is most likely during the few days surrounding Day {ovul_day} (Days {start_day} to {end_day})."
        return add_q("easy", "Menstrual Cycle Timing", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_easy_hormone_match(r: random.Random) -> bool:
        horm_data = [
            ("FSH (Follicle Stimulating Hormone)", "Anterior pituitary (hypophysis)", "stimulates growth and maturation of the Graafian follicle inside the ovary"),
            ("Oestrogen", "Graafian follicle", "promotes thickening/vascularisation of the endometrium and triggers the pre-ovulatory LH surge"),
            ("LH (Luteinising Hormone)", "Anterior pituitary (hypophysis)", "triggers ovulation on Day 14 and converts the ruptured follicle into the corpus luteum"),
            ("Progesterone", "Corpus luteum (and later placenta)", "maintains the secretory endometrium for implantation and inhibits FSH/LH via negative feedback"),
            ("Testosterone", "Leydig (interstitial) cells of testes", "stimulates spermatogenesis and development of male secondary sexual characteristics"),
        ]
        horm, gland, role = r.choice(horm_data)
        diag = {"type": "menstrual_cycle", "config": {"highlight_hormone": "all", "hide_hormone_names": True}} if (horm != "Testosterone" and r.random() < 0.45) else None
        if r.random() < 0.55:
            q = f"Which reproductive hormone is secreted by the {gland} and {role}?"
            ans = horm
            wrongs = [h[0] for h in horm_data if h[0] != horm] + ["Adrenaline", "Insulin"]
            exp = f"{horm} is secreted by the {gland} and {role}."
        else:
            q = f"Refer to the hormonal control of reproduction: what is the primary source and function of {horm}?"
            ans = f"Secreted by {gland}; {role}."
            wrongs = [f"Secreted by {h[1]}; {h[2]}." for h in horm_data if h[0] != horm] + ["Secreted by the adrenal medulla; lowers blood glucose."]
            exp = f"{horm} is produced by {gland} and {role}."
        return add_q("easy", "Reproductive Hormones", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_easy_sperm_volume_calc(r: random.Random) -> bool:
        vol_ml = round(r.uniform(1.5, 6.0), 1)
        conc_m = r.randint(18, 120)
        tot_m = round(vol_ml * conc_m, 1)
        q = (
            f"A healthy human semen sample has a total volume of ${vol_ml:.1f}\\text{{ mL}}$ and a sperm concentration of "
            f"${conc_m}\\text{{ million sperm/mL}}$. Calculate the total number of sperm cells in this ejaculate (in millions)."
        )
        ans, wrongs = bio_numeric_distractors(
            tot_m, unit=" million", decimals=1,
            custom_vals=[conc_m / vol_ml, tot_m * 0.5, tot_m * 2.0, float(conc_m), tot_m + conc_m],
        )
        exp = f"Total sperm $= \\text{{volume}} \\times \\text{{concentration}} = {vol_ml:.1f} \\times {conc_m} = {tot_m:.1f}\\text{{ million}}$."
        return add_q("easy", "Gametogenesis Data", q, ans, wrongs, exp, "Routine Procedures")

    def b_easy_gestation_days_pct(r: random.Random) -> bool:
        total_days = r.choice([266, 280])
        elapsed_wk = r.randint(6, 34)
        elapsed_days = elapsed_wk * 7
        rem_days = total_days - elapsed_days
        if r.random() < 0.55:
            q = (
                f"Taking full human gestation from last menstrual period/fertilisation as ${total_days}$ days, "
                f"how many days of pregnancy remain after exactly ${elapsed_wk}$ completed weeks?"
            )
            ans, wrongs = bio_numeric_distractors(
                rem_days, unit=" days", decimals=0,
                custom_vals=[elapsed_days, total_days - elapsed_wk, rem_days + 14, abs(rem_days - 28), rem_days * 0.5],
            )
            exp = f"Elapsed $= {elapsed_wk} \\times 7 = {elapsed_days}$ days. Remaining $= {total_days} - {elapsed_days} = {rem_days}$ days."
        else:
            pct_done = round((elapsed_days / total_days) * 100.0, 1)
            q = (
                f"Assuming a ${total_days}$-day human gestation period, calculate the percentage of gestation completed "
                f"by the end of week ${elapsed_wk}$ (${elapsed_days}$ days)."
            )
            ans, wrongs = bio_numeric_distractors(
                pct_done, unit="%", decimals=1,
                custom_vals=[round(rem_days / total_days * 100.0, 1), round(elapsed_wk / total_days * 100.0, 1), pct_done * 0.5, min(99.0, pct_done + 15.0)],
            )
            exp = f"Percentage $= ({elapsed_days}/{total_days}) \\times 100 = {pct_done}\\%$."
        return add_q("easy", "Gestation Timeline", q, ans, wrongs, exp, "Routine Procedures")

    # ---------------- MEDIUM ----------------
    def b_med_sperm_motility(r: random.Random) -> bool:
        vol_ml = round(r.uniform(1.5, 6.8), 2)
        conc_m = r.randint(15, 180)
        pct_motile = r.randint(35, 82)
        tot_motile_m = vol_ml * conc_m * (pct_motile / 100.0)
        ans, wrongs = bio_numeric_distractors(
            tot_motile_m, unit="million sperm", decimals=1,
            custom_vals=[vol_ml * conc_m, conc_m * (pct_motile / 100.0), tot_motile_m * 0.5, tot_motile_m * 2.0],
        )
        q = (
            f"A semen analysis measures an ejaculate volume of ${vol_ml:.2f}\\text{{ mL}}$, a sperm concentration of ${conc_m}\\text{{ million sperm/mL}}$, "
            f"and ${pct_motile}\\%$ forward motility. Calculate the total number of motile sperm in this ejaculate (in millions)."
        )
        exp = f"Total sperm $= {vol_ml:.2f} \\times {conc_m} = {vol_ml*conc_m:.2f}\\text{{ million}}$; motile sperm $= {vol_ml*conc_m:.2f} \\times {pct_motile/100:.2f} = {tot_motile_m:.1f}$ million."
        return add_q("medium", "Sperm Count and Motility Data", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_menstrual_graph_data(r: random.Random) -> bool:
        cycle_len = 28
        ov_day = 14
        lut_day = r.randint(20, 22)
        diag = {"type": "menstrual_cycle", "highlight_hormone": "all", "hide_hormone_names": True}
        variant = r.choice(["lh_surge", "high_prog_feedback", "prog_drop_mens", "placenta_takeover"])
        if variant == "lh_surge":
            lh_iu = r.randint(35, 75)
            base_lh = r.randint(4, 10)
            q = (
                f"In a ${cycle_len}$-day menstrual cycle graph, Hormone A rises sharply from ${base_lh}\\text{{ IU/L}}$ to a peak of ${lh_iu}\\text{{ IU/L}}$ around Day ${ov_day - 1}$–${ov_day}$. "
                f"Identify Hormone A and state the event it triggers immediately afterward."
            )
            ans = f"LH (Luteinising Hormone); it triggers ovulation of the secondary oocyte around Day {ov_day}."
            wrongs = [
                "Progesterone; it triggers shedding of the endometrium.",
                "FSH; it stops all follicle development permanently.",
                "Oestrogen; it destroys the corpus luteum immediately.",
                "Testosterone; it stimulates progesterone breakdown.",
                "Oxytocin; it initiates menstruation on Day 14.",
            ]
            exp = f"The steep mid-cycle peak (Hormone A) is the LH surge triggered by high oestrogen, causing ovulation around Day {ov_day}."
        elif variant == "high_prog_feedback":
            prog_val = round(r.uniform(28.0, 62.0), 1)
            q = (
                f"On Day ${lut_day}$ of a ${cycle_len}$-day cycle (no fertilisation yet), blood progesterone (Hormone D) peaks at ${prog_val:.1f}\\text{{ nmol/L}}$. "
                f"What negative feedback effect does this high progesterone level exert on pituitary FSH and LH secretion?"
            )
            ans = "It inhibits pituitary FSH and LH secretion so no new follicles mature or ovulate."
            wrongs = [
                "It strongly stimulates FSH and LH to trigger a second ovulation on Day 21.",
                "It dissolves the endometrium immediately during the luteal phase.",
                "It triggers Graafian follicle rupture within 24 hours.",
                "It suppresses placenta formation during fertilisation.",
                "It acts directly on Leydig cells to increase sperm production.",
            ]
            exp = "High luteal progesterone exerts negative feedback on the pituitary/hypothalamus, suppressing FSH and LH."
        elif variant == "prog_drop_mens":
            q = (
                f"Towards Day ${cycle_len - 1}$–${cycle_len}$ when fertilisation has NOT occurred, the corpus luteum degenerates. "
                f"How does this directly trigger menstruation?"
            )
            ans = "Progesterone and oestrogen levels drop sharply, causing the thickened endometrium to break down and shed."
            wrongs = [
                "LH spikes dramatically, tearing the ovarian wall.",
                "FSH dissolves the placenta inside the Fallopian tube.",
                "High progesterone contracts the cervix to retain all blood.",
                "Testosterone levels rise and reverse oogenesis.",
                "Chorionic villi detach from the pituitary gland.",
            ]
            exp = "Degeneration of the corpus luteum removes progesterone support for the endometrium, initiating menstrual shedding."
        else:
            wk = r.randint(10, 20)
            q = (
                f"When fertilisation and implantation occur, by week ${wk}$ of gestation why does menstruation NOT take place even if the corpus luteum regresses?"
            )
            ans = "The fully developed placenta secretes high progesterone (and oestrogen) to maintain the endometrium throughout pregnancy."
            wrongs = [
                "The pituitary gland secretes FSH continuously to thicken the placenta.",
                "The Fallopian tube takes over hormone production.",
                "Endometrial blood vessels dissolve permanently after implantation.",
                "Amniotic fluid neutralises all progesterone in maternal blood.",
                "Ovulation happens every 28 days while pregnant.",
            ]
            exp = "After the first trimester, the placenta assumes progesterone production to sustain the endometrium."
        return add_q("medium", "Hormonal Regulation of Menstrual Cycle", q, ans, wrongs, exp, "Higher-Order Reasoning", diag)

    def b_med_placenta_umbilical(r: random.Random) -> bool:
        vessel = r.choice(["umbilical artery", "umbilical vein"])
        temp_c = round(r.uniform(36.6, 37.3), 1)
        if vessel == "umbilical artery":
            q = (
                f"In a human fetus at body temperature ${temp_c:.1f}^\\circ\\text{{C}}$, compare the blood carried in the {vessel} "
                f"from the fetus to the placenta with maternal blood entering the intervillous spaces."
            )
            ans = "The umbilical artery carries deoxygenated fetal blood rich in CO₂ and urea towards the placenta."
            wrongs = [
                "The umbilical artery carries oxygenated blood rich in glucose and amino acids to the fetus.",
                "Maternal and fetal red blood cells mix directly inside the umbilical artery.",
                "The umbilical artery transports sperm to the corpus luteum.",
                "The umbilical artery carries digestive enzymes from maternal stomach to fetus.",
                "Blood inside the umbilical artery contains zero nitrogenous waste.",
            ]
            exp = "Umbilical arteries carry fetal waste-laden, deoxygenated blood from the fetus to the placenta for exchange."
        else:
            q = f"What is the composition and direction of blood flowing through the human {vessel}?"
            ans = "Oxygenated blood rich in dissolved glucose, amino acids, and antibodies flowing from the placenta to the fetus."
            wrongs = [
                "Deoxygenated blood rich in urea flowing from the fetus to the placenta.",
                "Pure maternal blood mixed with amniotic fluid.",
                "Oxygenated blood flowing from the fetus into the maternal aorta.",
                "Only white blood cells and digestive bile flowing from uterus to placenta.",
                "Unoxygenated blood carrying CO₂ into the fetal lungs.",
            ]
            exp = "The umbilical vein delivers oxygenated, nutrient-rich blood from the placenta to the developing fetus."
        return add_q("medium", "Placenta and Umbilical Circulation", q, ans, wrongs, exp, "Knowledge / Comprehension")

    # ---------------- HARD ----------------
    def b_hard_who_threshold_drop(r: random.Random) -> bool:
        init_conc = round(r.uniform(32.0, 78.0), 1)
        drop_pct = r.randint(35, 75)
        new_conc = init_conc * (1.0 - drop_pct / 100.0)
        who_thresh = 15.0
        below_thresh = new_conc < who_thresh
        if r.random() < 0.5:
            ans, wrongs = bio_numeric_distractors(
                new_conc, unit="million/mL", decimals=2,
                custom_vals=[init_conc * (drop_pct / 100.0), init_conc, new_conc * 2.0, new_conc * 0.5],
            )
            q = (
                f"A patient initially had a healthy sperm concentration of ${init_conc:.1f}\\text{{ million/mL}}$. "
                f"Following testicular hyperthermia, his count decreased by ${drop_pct}\\%$. Calculate his new sperm concentration."
            )
            exp = f"New concentration $= {init_conc:.1f} \\times (1 - {drop_pct/100:.2f}) = {new_conc:.2f}\\text{{ million/mL}}$ ({'below' if below_thresh else 'above'} WHO $15\\text{{ million/mL}}$ reference)."
        else:
            pct_change_to_thresh = ((new_conc - who_thresh) / who_thresh) * 100.0
            q = (
                f"A patient initially had a sperm concentration of ${init_conc:.1f}\\text{{ million/mL}}$, which decreased by "
                f"${drop_pct}\\%$ after fever. Calculate the resulting sperm concentration and classify it against the $15\\text{{ million/mL}}$ WHO threshold."
            )
            ans = f"{new_conc:.2f} million/mL — {'subfertile, below' if below_thresh else 'adequate, above'} the 15 million/mL WHO threshold"
            opp = "adequate, above" if below_thresh else "subfertile, below"
            wrongs = [
                f"{new_conc:.2f} million/mL — {opp} the 15 million/mL WHO threshold",
                f"{init_conc * (drop_pct/100):.2f} million/mL — {'subfertile, below' if (init_conc*(drop_pct/100)) < 15 else 'adequate, above'} the 15 million/mL WHO threshold",
                f"{new_conc * 2:.2f} million/mL — adequate, above the 15 million/mL WHO threshold",
                "0.00 million/mL — complete azoospermia",
                f"{init_conc:.2f} million/mL — unchanged baseline fertility",
            ]
            exp = f"Concentration drops to ${new_conc:.2f}\\text{{ million/mL}}$, which is {'below' if below_thresh else 'above'} $15\\text{{ million/mL}}$."
        return add_q("hard", "Clinical Fertility Data Interpretation", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_implantation_timeline(r: random.Random) -> bool:
        cycle_len = r.randint(26, 32)
        ov_day = cycle_len - 14
        fert_day = ov_day + r.choice([0, 1])
        imp_offset = r.randint(6, 9)
        imp_day = fert_day + imp_offset
        gest_days_post_imp = r.randint(180, 266) - imp_offset
        q = (
            f"In a ${cycle_len}$-day menstrual cycle, ovulation takes place on Day ${ov_day}$, fertilisation occurs on Day ${fert_day}$, "
            f"and implantation of the blastocyst into the endometrium occurs ${imp_offset}$ days after fertilisation. "
            f"On which cycle day does implantation happen, and what stage implants?"
        )
        ans = f"Day {imp_day}; a hollow ball of cells called a blastocyst"
        wrongs = [
            f"Day {fert_day}; an unfertilised primary oocyte",
            f"Day {imp_day + 7}; a solid 4-cell morula only",
            f"Day {ov_day}; a single diploid zygote",
            f"Day {imp_day}; a fully formed 12-week fetus",
            f"Day {ov_day - 4}; a ruptured Graafian follicle",
        ]
        exp = f"Fertilisation (${fert_day}$) $+ {imp_offset}$ days $= \\text{{Day }}{imp_day}$; the embryo implants at the blastocyst stage."
        return add_q("hard", "Early Embryonic Development Timeline", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_contraceptive_pill(r: random.Random) -> bool:
        dose_ee = round(r.uniform(0.015, 0.055), 3)
        dose_prog = round(r.uniform(0.10, 0.30), 2)
        q = (
            f"A combined oral contraceptive pill supplies ${dose_ee:.3f}\\text{{ mg}}$ of synthetic oestrogen plus ${dose_prog:.2f}\\text{{ mg}}$ progestin daily for 21 days. "
            f"Explain the exact endocrine mechanism by which this prevents pregnancy."
        )
        ans = "Constant elevated oestrogen and progesterone exert negative feedback on the pituitary gland, inhibiting FSH and LH so no follicle matures and ovulation is prevented."
        wrongs = [
            "The pill triggers a daily LH surge that forces immature sperm to die in the uterus.",
            "The synthetic hormones dissolve the placenta after implantation each month.",
            "The pill increases pituitary FSH tenfold so ovaries produce defective polar bodies only.",
            "Synthetic progesterone destroys the endometrium permanently after day 2.",
            "The pill kills sperm inside the seminiferous tubules via negative feedback.",
        ]
        exp = "Exogenous oestrogen/progesterone maintain negative feedback suppression of FSH and LH, halting follicular maturation and ovulation."
        return add_q("hard", "Endocrine Mechanism of Contraception", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_twins_placenta(r: random.Random) -> bool:
        twin_t = r.choice(["identical (monozygotic)", "non-identical (dizygotic / fraternal)"])
        if "monozygotic" in twin_t:
            q = "How are identical (monozygotic) twins formed, and why must they share identical chromosomal sex?"
            ans = "One ovum is fertilised by one sperm to form a single zygote that splits into two embryos; because both inherit identical DNA from one zygote, they are the same sex."
            wrongs = [
                "Two separate ova are fertilised by two different sperm; one inherits X and the other Y.",
                "One ovum is fertilised simultaneously by two sperm (polyploidy).",
                "A blastocyst fuses with a polar body inside the uterus.",
                "Two ova fuse before meiosis I to form a diploid zygote.",
                "The mother ovulates one X ovum and one Y ovum in the same cycle.",
            ]
            exp = "Monozygotic twins originate from mitotic division of a single fertilised zygote, producing genetically identical twins of the same sex."
        else:
            q = (
                f"A mother conceives {twin_t} twins after two separate follicles ovulate in the same cycle (double ovulation). "
                f"How many zygotes, sperm, and ova are involved, and how many placentae normally form?"
            )
            ans = "2 ova + 2 sperm → 2 genetically distinct zygotes; typically 2 separate placentae and amniotic sacs."
            wrongs = [
                "1 ovum + 1 sperm → 1 zygote that splits; always 1 shared placenta.",
                "1 ovum + 2 sperm → 2 zygotes sharing identical mitochondrial and nuclear DNA.",
                "2 ova + 1 sperm → 1 triploid zygote dividing into twins.",
                "2 polar bodies + 2 sperm → identical cloned twins.",
                "1 morula + 2 sperm → always same-sex clones.",
            ]
            exp = "Dizygotic twins result from two separate fertilisations (2 ova, 2 sperm), forming two genetically distinct embryos with separate placentae."
        return add_q("hard", "Twins and Placentation", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_twin_concordance_calc(r: random.Random) -> bool:
        n_births = r.randint(1200, 9800)
        mz_rate = round(r.uniform(3.2, 4.4), 1)
        dz_rate = round(r.uniform(7.5, 16.5), 1)
        mz_cnt = round((n_births / 1000.0) * mz_rate, 1)
        dz_cnt = round((n_births / 1000.0) * dz_rate, 1)
        if r.random() < 0.5:
            q = (
                f"In a regional maternity registry recording ${n_births}$ births, monozygotic twins occur at ${mz_rate}$ per $1\\,000$ births "
                f"and dizygotic twins at ${dz_rate}$ per $1\\,000$ births. How many dizygotic (two-zygote) twin pairs are expected (to 1 decimal place)?"
            )
            ans, wrongs = bio_numeric_distractors(
                dz_cnt, unit=" pairs", decimals=1,
                custom_vals=[mz_cnt, round(mz_cnt + dz_cnt, 1), round(dz_cnt * 2.0, 1), round(dz_cnt * 0.5, 1)],
            )
            exp = f"Dizygotic pairs $= ({n_births}/1000) \\times {dz_rate} = {dz_cnt:.1f}$ pairs."
        else:
            tot_cnt = round(mz_cnt + dz_cnt, 1)
            q = (
                f"Out of ${n_births}$ births in a clinic survey, monozygotic twins occur at ${mz_rate}$ per $1\\,000$ births "
                f"and dizygotic twins at ${dz_rate}$ per $1\\,000$ births. Calculate the total expected number of twin deliveries (both types combined, to 1 decimal place)."
            )
            ans, wrongs = bio_numeric_distractors(
                tot_cnt, unit=" pairs", decimals=1,
                custom_vals=[mz_cnt, dz_cnt, round(tot_cnt * 2.0, 1), round(tot_cnt * 0.5, 1)],
            )
            exp = f"Combined twin rate $= {mz_rate} + {dz_rate} = {mz_rate+dz_rate:.1f}$ per $1\\,000$, giving $({n_births}/1000) \\times {mz_rate+dz_rate:.1f} = {tot_cnt:.1f}$ pairs."
        return add_q("hard", "Twin Epidemiology Calculations", q, ans, wrongs, exp, "Higher-Order Reasoning")

    builders = {
        "easy": [
            b_easy_anatomy_role,
            b_easy_cycle_ovulation_day,
            b_easy_hormone_match,
            b_easy_sperm_volume_calc,
            b_easy_sperm_volume_calc,
            b_easy_sperm_volume_calc,
            b_easy_sperm_volume_calc,
            b_easy_gestation_days_pct,
            b_easy_gestation_days_pct,
            b_easy_gestation_days_pct,
        ],
        "medium": [
            b_med_sperm_motility,
            b_med_sperm_motility,
            b_med_sperm_motility,
            b_med_sperm_motility,
            b_med_menstrual_graph_data,
            b_med_placenta_umbilical,
        ],
        "hard": [
            b_hard_who_threshold_drop,
            b_hard_who_threshold_drop,
            b_hard_implantation_timeline,
            b_hard_contraceptive_pill,
            b_hard_twins_placenta,
            b_hard_twin_concordance_calc,
            b_hard_twin_concordance_calc,
            b_hard_twin_concordance_calc,
        ],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/life_sciences/paper1_life_human_reproduction.json"))
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
