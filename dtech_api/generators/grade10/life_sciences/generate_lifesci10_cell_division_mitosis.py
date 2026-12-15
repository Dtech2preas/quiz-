"""Grade 10 Life Sciences — Cell Division: Mitosis (Paper 1, Term 1)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lifesci10_common import (  # noqa: E402
    APP,
    EVAL,
    KNOW,
    UND,
    LifeSci10Bank,
    fmt_fixed,
    fmt_num,
    memo,
    numeric_distractors,
)

bank = LifeSci10Bank(
    filename="paper1_lifesci10_cell_division_mitosis.json",
    prefix="lifesci10_mito",
    topic_name="Cell Division: Mitosis",
    paper="Paper 1",
    term=1,
    default_seed=303,
)

# ---------------------------------------------------------------------------
# EASY (Knowing Science / Understanding Science)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Phases of Mitosis", KNOW)
def easy_pmat_phase_identification(rng):
    phases = [
        ("Prophase", "chromatin network condenses into visible chromosomes, the nuclear membrane disappears, and spindle fibres begin to form"),
        ("Metaphase", "chromosomes line up singly along the equator (middle) of the cell, attached to spindle fibres"),
        ("Anaphase", "centromeres split and identical sister chromatids are pulled to opposite poles of the cell"),
        ("Telophase", "nuclear membranes reform around the two daughter nuclei and chromosomes uncoil back into chromatin"),
        ("Interphase", "DNA replicates and the cell grows and carries out normal metabolic functions before mitosis begins"),
    ]
    ans, desc = rng.choice(phases)
    wrongs = [p[0] for p in phases if p[0] != ans] + ["Cytokinesis", "G0 resting phase"]
    ctx = rng.choice(["During which stage of the cell cycle/mitosis does", "Which phase is the stage in which", "Which mitotic stage is characterised by the fact that"])
    return {
        "q": f"{ctx} {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Event = {desc}.",
            "Cell cycle stages: Interphase (DNA replication) → Prophase (condense) → Metaphase (equator) → Anaphase (poles) → Telophase (two nuclei).",
            f"Match: This describes {ans}.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("easy", "Chromosome Number Conservation", KNOW, weight=4.0)
def easy_daughter_chromosome_count(rng):
    two_n = rng.randrange(4, 98, 2)
    org = rng.choice(["plant root cell", "animal skin cell", "fungal hypha cell", "mammalian liver cell", "insect wing cell", "amphibian embryo cell", "flowering-plant leaf cell", "fish fin cell"])
    art = "An" if org[0].lower() in "aeiou" else "A"
    return {
        "q": f"{art} {org} has a diploid chromosome number of $2n = {two_n}$. After one complete round of mitosis, how many chromosomes are present in each of the two daughter cells?",
        "a": f"${two_n}$",
        "wrongs": numeric_distractors(two_n, "", rng, extras=[two_n // 2, two_n * 2, two_n + 2, max(2, two_n - 2), 4], dp=0),
        "memo": memo(
            f"Given: Parent {org} has $2n = {two_n}$ chromosomes.",
            "Principle of mitosis: Mitosis produces two genetically identical daughter cells with the same chromosome number ($2n \\to 2n$).",
            f"Apply: Each daughter cell receives ${two_n}$ chromosomes.",
            f"Answer: ${two_n}$.",
        ),
    }


@bank.archetype("easy", "Biological Importance of Mitosis", KNOW)
def easy_importance_of_mitosis(rng):
    roles = [
        ("growth of a multicellular organism from a zygote", "Mitosis produces genetically identical new cells, increasing cell number without changing chromosome number."),
        ("repair and replacement of damaged or worn-out tissue (such as skin)", "Mitosis generates exact replacements for lost or injured somatic cells."),
        ("asexual reproduction in unicellular organisms and vegetative propagation in plants", "Mitosis produces genetically identical offspring from a single parent."),
    ]
    role, why = rng.choice(roles)
    return {
        "q": f"Why is mitosis essential for {role}?",
        "a": why,
        "wrongs": [
            "Mitosis halves the chromosome number in every new cell.",
            "Mitosis creates genetic variation by shuffling chromosomes randomly.",
            "Mitosis converts plant cells into animal cells.",
            "Mitosis destroys old DNA without copying it first.",
            "Mitosis only occurs in dead tissue.",
            "Mitosis fuses two cells into a single cell.",
        ],
        "memo": memo(
            f"Given: Biological role = {role}.",
            "CAPS Mitosis: Mitosis maintains genetic stability ($2n \\to 2n$).",
            f"Explain: {why}",
            f"Answer: {why}",
        ),
    }


@bank.archetype("easy", "Cytokinesis and Cancer", UND)
def easy_plant_vs_animal_cytokinesis(rng):
    is_plant = rng.choice([True, False])
    if is_plant:
        return {
            "q": "How does cytokinesis (cytoplasmic division) differ in a plant cell compared to an animal cell?",
            "a": "A cell plate forms across the equator and develops into a new cell wall, rather than pinching inward with a cleavage furrow.",
            "wrongs": [
                "Plant cells form a cleavage furrow that pinches the cell wall inward.",
                "Plant cells do not undergo cytokinesis after telophase.",
                "Plant cells use centrioles to pull the cell wall apart.",
                "Animal cells form a cellulose cell plate at the equator.",
                "Plant cells dissolve their cell wall completely during interphase.",
                "Cytokinesis happens before DNA replication in plant cells.",
            ],
            "memo": memo(
                "Given: Cytokinesis in plant vs animal cells.",
                "Rule: Rigid plant cell walls cannot pinch inward, so a cell plate forms from the centre outward.",
                "Apply: Animal cells pinch via a cleavage furrow; plant cells form a cell plate.",
                "Answer: A cell plate forms across the equator and develops into a new cell wall.",
            ),
        }
    return {
        "q": "What defines cancer at the cellular level?",
        "a": "Uncontrolled mitosis caused by mutations in genes that regulate the cell cycle, forming abnormal masses called tumours.",
        "wrongs": [
            "Complete stoppage of all mitosis in the body.",
            "Cells dividing too slowly during childhood growth.",
            "Normal repair of a skin cut by mitosis.",
            "Cells doubling their chromosome number every hour without dividing.",
            "A bacterial infection that dissolves cell walls.",
            "Controlled apoptosis of worn-out red blood cells.",
        ],
        "memo": memo(
            "Given: Definition of cancer.",
            "Concept: Cancer arises when cell-cycle checkpoints fail, leading to uncontrolled mitotic division.",
            "Apply: Abnormal cells form tumours and may spread (metastasis).",
            "Answer: Uncontrolled mitosis caused by mutations in cell-cycle regulation.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Understanding Science / Applying Scientific Knowledge)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Cell Cycle Calculations", APP, weight=4.0)
def med_exponential_cell_count(rng):
    n0 = rng.randint(1, 25)
    k = rng.randint(2, 9)
    n_final = n0 * (2 ** k)
    return {
        "q": f"Starting with ${n0}$ somatic cell(s), how many cells are present after ${k}$ consecutive rounds of mitosis (assuming all cells survive and divide)?",
        "a": f"${n_final}$",
        "wrongs": numeric_distractors(n_final, "", rng, extras=[n0 * 2 * k, n0 + 2 * k, n0 * (2 ** (k - 1)), n0 * (2 ** (k + 1)), n0 + k], dp=0),
        "memo": memo(
            f"Given: Initial cells $N_0 = {n0}$, divisions $k = {k}$.",
            "Formula: Each mitosis doubles the cell count, so $N = N_0 \\times 2^k$.",
            f"Substitute: $N = {n0} \\times 2^{{{k}}}$.",
            f"Answer: ${n_final}$ cells.",
        ),
    }


@bank.archetype("medium", "Cell Cycle Calculations", APP, weight=3.5)
def med_cell_cycle_time_percentage(rng):
    tot_h = rng.randint(8, 48)
    inter_pct = rng.choice([70, 72, 75, 78, 80, 82, 85, 88, 90])
    mito_pct = 100 - inter_pct
    ask_mito = rng.choice([True, False])
    ans_h = tot_h * (mito_pct / 100.0 if ask_mito else inter_pct / 100.0)
    phase_name = "mitosis (M-phase)" if ask_mito else "interphase"
    return {
        "q": f"A mammalian cell completes one full cell cycle in ${tot_h}\\text{{ hours}}$. If interphase occupies ${inter_pct}\\%$ of the cycle, how many hours does {phase_name} take?",
        "a": f"${fmt_num(ans_h, 2)}\\text{{ hours}}$",
        "wrongs": numeric_distractors(ans_h, "hours", rng, extras=[tot_h - ans_h, tot_h, ans_h * 2, ans_h / 2.0, tot_h / 4.0], dp=2),
        "memo": memo(
            f"Given: Total cycle $= {tot_h}\\text{{ h}}$, interphase $= {inter_pct}\\%$, mitosis $= {mito_pct}\\%$.",
            f"Calculate: $\\text{{Time}} = {tot_h} \\times \\frac{{{mito_pct if ask_mito else inter_pct}}}{{100}}$.",
            f"Evaluate: ${fmt_num(ans_h, 2)}\\text{{ hours}}$.",
            f"Answer: ${fmt_num(ans_h, 2)}\\text{{ hours}}$.",
        ),
    }


@bank.archetype("medium", "Chromosome Number Conservation", APP, weight=2.5)
def med_chromatid_count_prophase_metaphase(rng):
    two_n = rng.randrange(8, 52, 2)
    chromatids = two_n * 2
    stage = rng.choice(["prophase", "metaphase"])
    return {
        "q": f"A somatic cell with $2n = {two_n}$ chromosomes has completed DNA replication during interphase and is now in {stage} of mitosis. How many chromatids are present in this cell?",
        "a": f"${chromatids}$",
        "wrongs": numeric_distractors(chromatids, "", rng, extras=[two_n, two_n // 2, chromatids * 2, two_n + 2, chromatids + 4], dp=0),
        "memo": memo(
            f"Given: $2n = {two_n}$ chromosomes, replicated before {stage}.",
            "Rule: Each replicated chromosome consists of $2$ sister chromatids joined at a centromere.",
            f"Calculate: $2 \\times {two_n}$.",
            f"Answer: ${chromatids}$ chromatids.",
        ),
    }


@bank.archetype("medium", "Cytokinesis and Cancer", UND)
def med_carcinogens_and_treatments(rng):
    cases = [
        ("ultraviolet (UV) radiation from sunlight", "skin cancer (melanoma)", "Damages DNA in skin cells, causing mutations in cell-cycle control genes."),
        ("tobacco smoke chemicals (tar/nicotine)", "lung cancer", "Chemical carcinogens mutate DNA in bronchial epithelial cells."),
        ("chemotherapy and radiotherapy", "destroying rapidly dividing cancer cells", "Targets fast-dividing cells by damaging their DNA or mitotic spindle formation."),
    ]
    agent, outcome, why = rng.choice(cases)
    return {
        "q": f"In cancer biology, how is {agent} linked to {outcome}?",
        "a": why,
        "wrongs": [
            "It permanently freezes interphase so no cells ever divide again.",
            "It increases haemoglobin production in red blood cells.",
            "It converts all tumours into healthy muscle tissue.",
            "It prevents water from entering plant vacuoles.",
            "It stimulates normal bone growth.",
            "It eliminates all bacteria from the bloodstream.",
        ],
        "memo": memo(
            f"Given: {agent.capitalize()} and {outcome}.",
            "Concept: Carcinogens induce DNA mutations leading to uncontrolled mitosis; treatments target rapidly dividing cells.",
            f"Explain: {why}",
            f"Answer: {why}",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Applying Scientific Knowledge / Evaluating, Analysing & Synthesising)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Cell Cycle Calculations", APP, weight=3.5)
def hard_mitotic_index_calc(rng):
    n_tot = rng.choice([100, 120, 150, 200, 250, 300, 400, 500])
    n_div = rng.randint(12, int(n_tot * 0.45))
    mi_pct = (n_div / n_tot) * 100.0
    return {
        "q": f"In an onion root-tip squash viewed under a microscope, a learner counts ${n_tot}$ total cells, of which ${n_div}$ are visibly undergoing mitosis (prophase, metaphase, anaphase, or telophase). Calculate the mitotic index as a percentage.",
        "a": f"${fmt_fixed(mi_pct, 1)}\\%$",
        "wrongs": [
            f"${fmt_fixed(100.0 - mi_pct, 1)}\\%$",
            f"${fmt_fixed(mi_pct / 2.0, 1)}\\%$",
            f"${fmt_fixed(min(99.0, mi_pct * 2.0), 1)}\\%$",
            f"${fmt_fixed((n_tot / n_div), 1)}\\%$",
            f"${fmt_fixed(max(1.0, mi_pct - 8.0), 1)}\\%$",
            f"${fmt_fixed(min(99.0, mi_pct + 9.0), 1)}\\%$",
        ],
        "memo": memo(
            f"Given: Cells in mitosis $= {n_div}$, total cells $= {n_tot}$.",
            "Formula: $\\text{Mitotic index} = \\frac{\\text{Cells in mitosis}}{\\text{Total cells}} \\times 100\\%$.",
            f"Substitute: $\\frac{{{n_div}}}{{{n_tot}}} \\times 100\\%$.",
            f"Answer: ${fmt_fixed(mi_pct, 1)}\\%$.",
        ),
    }


@bank.archetype("hard", "Cell Cycle Calculations", APP, weight=3.0)
def hard_time_to_reach_cell_count(rng):
    doubling_min = rng.choice([20, 30, 40, 45, 60, 90, 120])
    k = rng.randint(3, 7)
    n_target = 2 ** k
    tot_min = k * doubling_min
    return {
        "q": f"A single cell divides by mitosis every ${doubling_min}\\text{{ minutes}}$. How many minutes does it take for $1$ cell to multiply into ${n_target}$ cells?",
        "a": f"${tot_min}\\text{{ minutes}}$",
        "wrongs": numeric_distractors(tot_min, "minutes", rng, extras=[(k - 1) * doubling_min, (k + 1) * doubling_min, n_target * doubling_min, tot_min * 2, tot_min / 2.0], dp=0),
        "memo": memo(
            f"Given: $N_0 = 1$, $N = {n_target} = 2^{{{k}}}$, doubling time $= {doubling_min}\\text{{ min}}$.",
            "Steps: Find $k$ from $2^k = N$, then $\\text{Time} = k \\times \\text{doubling time}$.",
            f"Calculate: $k = {k}$ divisions, $\\text{{Time}} = {k} \\times {doubling_min}$.",
            f"Answer: ${tot_min}\\text{{ minutes}}$.",
        ),
    }


@bank.archetype("hard", "Phases of Mitosis", EVAL)
def hard_dna_mass_during_cell_cycle(rng):
    dna_g1 = rng.choice([4, 6, 8, 10, 12, 16, 20])
    dna_g2 = dna_g1 * 2
    ask_stage = rng.choice(["metaphase (before centromere split)", "telophase (after cytokinesis in each daughter cell)"])
    ans = dna_g2 if "metaphase" in ask_stage else dna_g1
    return {
        "q": f"A cell in the G1 stage of interphase (before DNA replication) contains ${dna_g1}\\text{{ pg}}$ of DNA. How much DNA is present in the cell during {ask_stage}?",
        "a": f"${ans}\\text{{ pg}}$",
        "wrongs": numeric_distractors(ans, "pg", rng, extras=[dna_g1 // 2, dna_g2 * 2, dna_g2 if ans == dna_g1 else dna_g1, ans + 4, max(1, ans - 2)], dp=0),
        "memo": memo(
            f"Given: G1 DNA mass $= {dna_g1}\\text{{ pg}}$.",
            "DNA cycle: S-phase doubles DNA to $2 \\times$ (${dna_g2}\\text{ pg}$); cytokinesis splits it equally back to ${dna_g1}\\text{ pg}$ per daughter cell.".replace("${dna_g2}", f"${dna_g2}").replace("${dna_g1}", f"${dna_g1}"),
            f"Evaluate: At {ask_stage}, DNA $= {ans}\\text{{ pg}}$.",
            f"Answer: ${ans}\\text{{ pg}}$.",
        ),
    }


@bank.archetype("hard", "Cytokinesis and Cancer", EVAL)
def hard_drug_blocking_spindle_fibres(rng):
    drug = rng.choice(["colchicine", "vincristine", "taxol"])
    return {
        "q": f"A chemical {drug} prevents spindle fibres from attaching to centromeres during mitosis. In which stage will treated dividing cells become arrested, and why?",
        "a": "Metaphase/Anaphase transition, because chromatids cannot be pulled to opposite poles without functional spindle fibres.",
        "wrongs": [
            "Interphase, because DNA cannot replicate without spindle fibres.",
            "Cytokinesis only, because spindle fibres build the cell wall.",
            "G1 phase, because mitochondria stop producing ATP.",
            "Before prophase, because chromatin cannot condense without spindle fibres.",
            "Telophase, because nuclear membranes cannot dissolve.",
            "Cells will divide twice as fast without spindle fibres.",
        ],
        "memo": memo(
            f"Given: {drug} blocks spindle-fibre attachment to centromeres.",
            "Mitosis mechanics: Spindle fibres align chromosomes at metaphase and pull sister chromatids apart in anaphase.",
            "Consequence: Cells stall at metaphase/anaphase and fail to separate chromatids.",
            "Answer: Metaphase/Anaphase transition, because chromatids cannot be pulled to opposite poles.",
        ),
    }


if __name__ == "__main__":
    bank.save()
