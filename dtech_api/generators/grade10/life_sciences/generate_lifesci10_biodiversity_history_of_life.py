"""Grade 10 Life Sciences — Biodiversity, Classification and History of Life (Paper 2, Term 4)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lifesci10_common import (  # noqa: E402
    APP,
    EVAL,
    KNOW,
    UND,
    LifeSci10Bank,
    fmt_num,
    memo,
    numeric_distractors,
)

bank = LifeSci10Bank(
    filename="paper2_lifesci10_biodiversity_history_of_life.json",
    prefix="lifesci10_bio",
    topic_name="Biodiversity and History of Life",
    paper="Paper 2",
    term=4,
    default_seed=308,
)

# ---------------------------------------------------------------------------
# EASY (Knowing Science / Understanding Science)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Five-Kingdom Classification", KNOW)
def easy_five_kingdoms(rng):
    kingdoms = [
        ("Monera (Prokaryotae)", "unicellular prokaryotic organisms lacking a true membrane-bound nucleus (bacteria)"),
        ("Protista", "mostly unicellular or simple multicellular eukaryotes that are not plants, animals, or fungi (e.g. Amoeba, algae)"),
        ("Fungi", "heterotrophic eukaryotes with chitin cell walls that absorb nutrients via extracellular digestion (e.g. mushrooms, yeast)"),
        ("Plantae", "multicellular autotrophic eukaryotes with cellulose cell walls and chloroplasts"),
        ("Animalia", "multicellular heterotrophic eukaryotes without cell walls that ingest food"),
    ]
    ans, desc = rng.choice(kingdoms)
    wrongs = [k[0] for k in kingdoms if k[0] != ans] + ["Viruses", "Archaea only"]
    ctx = rng.choice(["In Whittaker's Five-Kingdom system, which kingdom consists of", "Which biological kingdom is characterised by"])
    return {
        "q": f"{ctx} {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Characteristics = {desc}.",
            "Five Kingdoms: Monera (prokaryotic), Protista (simple eukaryotic), Fungi (chitin, saprotrophic), Plantae (autotrophic, cellulose), Animalia (heterotrophic, no cell wall).",
            f"Match: {ans}.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("easy", "Geological Time Scale", KNOW, weight=4.0)
def easy_geological_age_difference(rng):
    a1 = rng.randint(15, 220)
    diff = rng.randint(25, 340)
    a2 = a1 + diff
    f1 = rng.choice(["mammal fossil", "bird fossil", "angiosperm leaf", "crocodile tooth"])
    f2 = rng.choice(["trilobite fossil", "early fish fossil", "therapsid skull", "seed-fern impression"])
    art2 = "An" if f2[0].lower() in "aeiou" else "A"
    return {
        "q": f"{art2} {f2} is dated to ${a2}\\text{{ million years ago}}$ (Ma) and a {f1} in a younger layer is dated to ${a1}\\text{{ Ma}}$. How many millions of years older is the {f2} than the {f1}?",
        "a": f"${diff}\\text{{ million years}}$",
        "wrongs": numeric_distractors(diff, "million years", rng, extras=[a1 + a2, a2, a1, diff * 2, diff / 2.0], dp=0),
        "memo": memo(
            f"Given: Older fossil $= {a2}\\text{{ Ma}}$, younger fossil $= {a1}\\text{{ Ma}}$.",
            "Formula: $\\Delta t = t_{\\text{older}} - t_{\\text{younger}}$.",
            f"Calculate: ${a2} - {a1}$.",
            f"Answer: ${diff}\\text{{ million years}}$.",
        ),
    }


@bank.archetype("easy", "Binomial Nomenclature", KNOW)
def easy_binomial_nomenclature(rng):
    species = [
        ("Panthera leo", "lion", "Panthera", "leo"),
        ("Acacia erioloba", "camel thorn tree", "Acacia", "erioloba"),
        ("Protea cynaroides", "king protea", "Protea", "cynaroides"),
        ("Homo sapiens", "modern human", "Homo", "sapiens"),
        ("Zea mays", "maize", "Zea", "mays"),
        ("Spheniscus demersus", "African penguin", "Spheniscus", "demersus"),
    ]
    sci, common, genus, sp_ep = rng.choice(species)
    ask_genus = rng.choice([True, False])
    if ask_genus:
        return {
            "q": f"In Carl Linnaeus's binomial nomenclature, the {common} is named {sci} (italicised). Which part of this scientific name represents the genus?",
            "a": f"{genus} (capitalised first word)",
            "wrongs": [
                f"{sp_ep} (lowercase second word)",
                f"{common.capitalize()}",
                "Both words together represent the genus",
                "Neither word; the family is written first",
                f"{genus.lower()} (must be lowercase)",
                "The kingdom name",
            ],
            "memo": memo(
                f"Given: Scientific name = {sci}.",
                "Binomial rule: First word (capitalised) = Genus; second word (lowercase) = species epithet.",
                f"Identify: {genus} is the genus.",
                f"Answer: {genus} (capitalised first word).",
            ),
        }
    return {
        "q": f"Why do biologists worldwide use Latin binomial names (such as {sci} for the {common}) instead of common names?",
        "a": "To provide a unique, universal scientific name that avoids confusion caused by different local languages and common names.",
        "wrongs": [
            "Because common names are illegal in textbooks.",
            "Because Latin names change every year.",
            "Because binomial names show the age of a fossil.",
            "Because only animals have common names, not plants.",
            "Because Latin is the only language spoken in South Africa.",
            "To hide the genus of the organism.",
        ],
        "memo": memo(
            f"Given: Binomial name {sci} vs common name '{common}'.",
            "Purpose of binomial nomenclature: One universal, unambiguous name per species globally.",
            "Apply: Different regions use different common names for the same organism.",
            "Answer: Provides a unique, universal name avoiding language confusion.",
        ),
    }


@bank.archetype("easy", "Geological Time Scale", KNOW, weight=3.0)
def easy_geological_eras_and_intervals(rng):
    eras = [
        ("Palaeozoic Era", 541, 252, "Cambrian explosion of marine life and early land plants/amphibians"),
        ("Mesozoic Era", 252, 66, "Age of Reptiles (dinosaurs) and first flowering plants/birds"),
        ("Cenozoic Era", 66, 0, "Age of Mammals and modern ecosystems following the K-Pg extinction"),
    ]
    era, start_ma, end_ma, desc = rng.choice(eras)
    dur = start_ma - end_ma
    if rng.choice([True, False]):
        return {
            "q": f"The {era} ({desc}) lasted from ${start_ma}\\text{{ million years ago}}$ (Ma) to ${end_ma}\\text{{ Ma}}$. Calculate the duration of the {era} in millions of years.",
            "a": f"${dur}\\text{{ million years}}$",
            "wrongs": numeric_distractors(dur, "million years", rng, extras=[start_ma, end_ma if end_ma > 0 else 66, start_ma + end_ma, dur * 2, dur / 2.0], dp=0),
            "memo": memo(
                f"Given: Start $= {start_ma}\\text{{ Ma}}$, End $= {end_ma}\\text{{ Ma}}$.",
                "Formula: $\\text{Duration} = \\text{Start} - \\text{End}$.",
                f"Calculate: ${start_ma} - {end_ma}$.",
                f"Answer: ${dur}\\text{{ million years}}$.",
            ),
        }
    wrongs = [e[0] for e in eras if e[0] != era] + ["Precambrian Eon", "Quaternary Period only", "Cambrian Period only", "Holocene Epoch only"]
    return {
        "q": f"Which geological era is known for the {desc}?",
        "a": era,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Geological event = {desc}.",
            "Geological Eras: Precambrian → Palaeozoic (541–252 Ma) → Mesozoic (252–66 Ma) → Cenozoic (66 Ma–present).",
            f"Match: {era}.",
            f"Answer: {era}.",
        ),
    }


@bank.archetype("easy", "Fossils and South African Heritage", KNOW)
def easy_sa_fossils_and_living_fossils(rng):
    items = [
        ("Coelacanth (Latimeria chalumnae)", "lobe-finned fish thought extinct for 66 million years until rediscovered off South Africa in 1938"),
        ("Karoo therapsids (mammal-like reptiles)", "abundant South African fossils showing transitional features between reptiles and mammals"),
        ("Cradle of Humankind (Sterkfontein, Gauteng)", "UNESCO World Heritage fossil site preserving early hominid fossils in dolomitic caves"),
        ("West Coast Fossil Park (Langebaanweg)", "Miocene-Pliocene fossil deposit preserving ancient bears, sabre-toothed cats, and marine fauna"),
    ]
    ans, desc = rng.choice(items)
    wrongs = [i[0] for i in items if i[0] != ans] + ["Great Barrier Reef", "Grand Canyon Trilobite Bed", "La Brea Tar Pits"]
    return {
        "q": f"Which famous South African fossil or 'living fossil' discovery is described as: {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: {desc}.",
            "South African fossil heritage (CAPS Grade 10).",
            f"Match: {ans}.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("easy", "Geological Time Scale", KNOW, weight=4.0)
def easy_geological_age_difference(rng):
    a1 = rng.randint(15, 220)
    diff = rng.randint(25, 340)
    a2 = a1 + diff
    f1 = rng.choice(["mammal fossil", "bird fossil", "angiosperm leaf", "crocodile tooth"])
    f2 = rng.choice(["trilobite fossil", "early fish fossil", "therapsid skull", "seed-fern impression"])
    art2 = "An" if f2[0].lower() in "aeiou" else "A"
    return {
        "q": f"{art2} {f2} is dated to ${a2}\\text{{ million years ago}}$ (Ma) and a {f1} in a younger layer is dated to ${a1}\\text{{ Ma}}$. How many millions of years older is the {f2} than the {f1}?",
        "a": f"${diff}\\text{{ million years}}$",
        "wrongs": numeric_distractors(diff, "million years", rng, extras=[a1 + a2, a2, a1, diff * 2, diff / 2.0], dp=0),
        "memo": memo(
            f"Given: Older fossil $= {a2}\\text{{ Ma}}$, younger fossil $= {a1}\\text{{ Ma}}$.",
            "Formula: $\\Delta t = t_{\\text{older}} - t_{\\text{younger}}$.",
            f"Calculate: ${a2} - {a1}$.",
            f"Answer: ${diff}\\text{{ million years}}$.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Understanding Science / Applying Scientific Knowledge)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Radiometric Fossil Dating", APP, weight=5.0)
def med_half_life_fossil_age(rng):
    t_half = rng.randint(10, 200) * 500
    k = rng.randint(1, 5)
    age = k * t_half
    frac_pct = 100.0 / (2 ** k)
    return {
        "q": f"A radioactive isotope in a fossil has a half-life of ${t_half}\\text{{ years}}$. If only ${fmt_num(frac_pct, 2)}\\%$ of the original parent isotope remains in the fossil, calculate the age of the fossil.",
        "a": f"${age}\\text{{ years}}$",
        "wrongs": numeric_distractors(age, "years", rng, extras=[t_half, (k + 1) * t_half, max(1, k - 1) * t_half, age * 2, age / 2.0], dp=0),
        "memo": memo(
            f"Given: $t_{{1/2}} = {t_half}\\text{{ years}}$, remaining $= {fmt_num(frac_pct, 2)}\\% = \\left(\\frac{{1}}{{2}}\\right)^{{{k}}}$.",
            "Formula: $\\text{Age} = k \\times t_{1/2}$ after $k$ half-lives.",
            f"Calculate: $k = {k}$ {'half-life' if k == 1 else 'half-lives'}, $\\text{{Age}} = {k} \\times {t_half}$.",
            f"Answer: ${age}\\text{{ years}}$.",
        ),
    }


@bank.archetype("medium", "Radiometric Fossil Dating", APP, weight=5.0)
def med_half_life_remaining_mass(rng):
    m0 = rng.randint(40, 960)
    k = rng.randint(1, 4)
    t_half = rng.choice([2000, 3000, 4000, 5000, 5730, 8000, 10000, 12000, 15000, 20000, 25000, 50000])
    total_t = k * t_half
    rem = m0 / (2 ** k)
    return {
        "q": f"A rock sample originally contained ${m0}\\text{{ mg}}$ of a radioactive isotope with a half-life of ${t_half}\\text{{ years}}$. How much of the parent isotope remains after ${total_t}\\text{{ years}}$?",
        "a": f"${fmt_num(rem, 1)}\\text{{ mg}}$",
        "wrongs": numeric_distractors(rem, "mg", rng, extras=[m0 / k, m0 - rem, rem * 2, rem / 2.0, m0], dp=1),
        "memo": memo(
            f"Given: $m_0 = {m0}\\text{{ mg}}$, $t = {total_t}\\text{{ years}}$, $t_{{1/2}} = {t_half}\\text{{ years}}$.",
            "Formula: $k = \\frac{t}{t_{1/2}}$, $m = m_0 \\left(\\frac{1}{2}\\right)^k$.",
            f"Calculate: $k = {k}$, $m = \\frac{{{m0}}}{{2^{{{k}}}}}$.",
            f"Answer: ${fmt_num(rem, 1)}\\text{{ mg}}$.",
        ),
    }


@bank.archetype("medium", "Five-Kingdom Classification", UND)
def med_taxonomic_hierarchy_order(rng):
    ask_broad = rng.choice([True, False])
    if ask_broad:
        return {
            "q": "Which sequence correctly orders the seven main taxonomic ranks from the broadest (most inclusive) to the most specific?",
            "a": "Kingdom → Phylum → Class → Order → Family → Genus → Species",
            "wrongs": [
                "Species → Genus → Family → Order → Class → Phylum → Kingdom",
                "Kingdom → Class → Phylum → Order → Family → Genus → Species",
                "Kingdom → Phylum → Order → Class → Family → Genus → Species",
                "Phylum → Kingdom → Class → Family → Order → Genus → Species",
                "Kingdom → Phylum → Class → Family → Order → Species → Genus",
                "Domain → Order → Class → Phylum → Genus → Species → Kingdom",
            ],
            "memo": memo(
                "Given: Linnaean taxonomic hierarchy (broadest to most specific).",
                "Mnemonic: King Philip Came Over For Good Soup.",
                "Order: Kingdom → Phylum → Class → Order → Family → Genus → Species.",
                "Answer: Kingdom → Phylum → Class → Order → Family → Genus → Species.",
            ),
        }
    return {
        "q": "Two animals belong to the same Family but different Genera. Which higher taxonomic ranks must they automatically share?",
        "a": "Kingdom, Phylum, Class, and Order.",
        "wrongs": [
            "Genus and Species only.",
            "Species only.",
            "Kingdom only, but not Phylum or Class.",
            "No ranks are shared; organisms in different genera share no ranks.",
            "Class and Genus, but not Order.",
            "Order and Species.",
        ],
        "memo": memo(
            "Given: Same Family, different Genera.",
            "Hierarchy rule: Sharing any rank means sharing all broader ranks above it.",
            "Apply: Above Family are Order, Class, Phylum, and Kingdom.",
            "Answer: Kingdom, Phylum, Class, and Order.",
        ),
    }


@bank.archetype("medium", "Geological Time Scale", UND)
def med_fossilisation_conditions(rng):
    return {
        "q": "Why are fossils of hard-shelled marine organisms far more common in sedimentary rock than fossils of soft-bodied terrestrial animals?",
        "a": "Hard skeletons resist decay and rapid burial in aquatic sediments excludes oxygen and scavengers, whereas soft tissues on land decompose quickly.",
        "wrongs": [
            "Soft-bodied animals never existed before the Cenozoic Era.",
            "Igneous lava preserves hard shells better than sedimentary mud.",
            "Marine organisms contain radioactive carbon that turns shells into stone overnight.",
            "Oxygen accelerates fossilisation of soft tissues on land.",
            "Land animals lack carbon atoms in their tissues.",
            "Sedimentary rock only forms on mountain peaks.",
        ],
        "memo": memo(
            "Given: Bias in the fossil record.",
            "Fossilisation requirements: Hard parts (bones/shells) + rapid burial + anoxic/low-decay conditions in sediment.",
            "Explain: Soft terrestrial organisms decay before mineral permineralisation can occur.",
            "Answer: Hard parts resist decay and aquatic burial excludes oxygen/scavengers.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Applying Scientific Knowledge / Evaluating, Analysing & Synthesising)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Radiometric Fossil Dating", EVAL, weight=3.0)
def hard_relative_dating_strata_layers(rng):
    # Strata from bottom (oldest) to top (youngest)
    age_bottom = rng.randint(350, 500)
    age_mid = rng.randint(150, 280)
    age_top = rng.randint(20, 80)
    return {
        "q": f"In an undisturbed sedimentary cliff, Layer 1 (bottom) contains trilobites (${age_bottom}\\text{{ Ma}}$), Layer 2 (middle) contains dinosaur bones (${age_mid}\\text{{ Ma}}$), and Layer 3 (top) contains mammal teeth (${age_top}\\text{{ Ma}}$). A newly discovered fossil fern lies between Layer 1 and Layer 2. What can you conclude about its age?",
        "a": f"It is older than ${age_mid}\\text{{ Ma}}$ and younger than ${age_bottom}\\text{{ Ma}}$ (Law of Superposition).",
        "wrongs": [
            f"It is younger than ${age_top}\\text{{ Ma}}$ because ferns evolved after mammals.",
            f"It is older than ${age_bottom}\\text{{ Ma}}$ because bottom layers are youngest.",
            f"It must be exactly ${age_top}\\text{{ Ma}}$ old.",
            "Its age cannot be bracketed without knowing its colour.",
            f"It is younger than ${age_mid}\\text{{ Ma}}$ and older than ${age_top}\\text{{ Ma}}$.",
            "Trilobites and mammals lived in the exact same layer.",
        ],
        "memo": memo(
            f"Given: Undisturbed strata: Layer 1 (${age_bottom}\\text{{ Ma}}$) → fern → Layer 2 (${age_mid}\\text{{ Ma}}$) → Layer 3 (${age_top}\\text{{ Ma}}$).",
            "Law of Superposition: In undisturbed sedimentary rock, deeper layers are older than upper layers.",
            f"Bracket: Between ${age_mid}\\text{{ Ma}}$ and ${age_bottom}\\text{{ Ma}}$.",
            f"Answer: Older than ${age_mid}\\text{{ Ma}}$ and younger than ${age_bottom}\\text{{ Ma}}$.",
        ),
    }


@bank.archetype("hard", "Geological Time Scale", EVAL, weight=2.5)
def hard_mass_extinction_and_adaptive_radiation(rng):
    ext_event = rng.choice([
        ("end-Permian mass extinction (252 Ma)", "over 90% of marine species and 70% of terrestrial vertebrates vanished due to massive Siberian volcanism and climate shifts"),
        ("end-Cretaceous (K-Pg) mass extinction (66 Ma)", "an asteroid impact (Chicxulub) and Deccan volcanism wiped out non-avian dinosaurs, opening ecological niches for mammals to diversify"),
    ])
    name, cause = ext_event
    return {
        "q": f"Following the {name}, where {cause}, biodiversity later rebounded dramatically. What ecological process explains this rapid post-extinction diversification?",
        "a": "Surviving groups expanded into newly vacated ecological niches, leading to adaptive radiation of new forms.",
        "wrongs": [
            "Extinct dinosaurs returned to life from sedimentary rocks.",
            "All surviving species stopped reproducing for millions of years.",
            "Photosynthesis ceased permanently after the extinction.",
            "Only Monera survived and all eukaryotes disappeared forever.",
            "Continental drift stopped completely.",
            "Radioactive decay created new animals directly from granite.",
        ],
        "memo": memo(
            f"Given: {name} vacated many ecological niches.",
            "Macroevolutionary pattern: Mass extinctions clear dominant competitors, allowing survivors to diversify into open niches.",
            "Apply: E.g., mammals diversified rapidly in the Cenozoic after K-Pg.",
            "Answer: Surviving groups expanded into vacated ecological niches.",
        ),
    }


@bank.archetype("hard", "Five-Kingdom Classification", APP, weight=2.5)
def hard_dichotomous_key_identification(rng):
    # Mini dichotomous key with 4 outcomes
    cases = [
        ("multicellular, has cell walls, lacks chloroplasts, absorbs food from dead wood", "Kingdom Fungi"),
        ("multicellular, has cell walls and chloroplasts, performs photosynthesis", "Kingdom Plantae"),
        ("unicellular, lacks a nuclear membrane and membrane-bound organelles", "Kingdom Monera"),
        ("multicellular, lacks cell walls, ingests food internally", "Kingdom Animalia"),
        ("unicellular, has a true nucleus and contractile vacuole, lacks cell wall", "Kingdom Protista"),
    ]
    traits, ans = rng.choice(cases)
    wrongs = [c[1] for c in cases if c[1] != ans] + ["Viruses (non-cellular)", "Subkingdom Bryophyta"]
    return {
        "q": f"Using a biological classification key, a newly discovered organism is described as: {traits}. To which kingdom does it belong?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Traits = {traits}.",
            "Key decision steps: Prokaryotic vs eukaryotic → unicellular vs multicellular → cell wall presence/type → autotrophic vs heterotrophic.",
            f"Classify: Matches {ans}.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("hard", "Radiometric Fossil Dating", APP, weight=3.0)
def hard_find_half_life_from_decay(rng):
    k = rng.choice([2, 3, 4])
    t_half = rng.choice([2000, 4000, 5000, 6000, 8000, 10000, 12000, 15000])
    total_t = k * t_half
    m0 = rng.choice([80, 120, 160, 200, 320])
    m_rem = m0 / (2 ** k)
    return {
        "q": f"A ${m0}\\text{{ g}}$ radioactive sample decays to ${fmt_num(m_rem, 2)}\\text{{ g}}$ over a period of ${total_t}\\text{{ years}}$. Calculate the half-life of this isotope.",
        "a": f"${t_half}\\text{{ years}}$",
        "wrongs": numeric_distractors(t_half, "years", rng, extras=[total_t, total_t * 2, t_half * 2, t_half / 2.0, total_t / (k + 1)], dp=0),
        "memo": memo(
            f"Given: $m_0 = {m0}\\text{{ g}}$, $m = {fmt_num(m_rem, 2)}\\text{{ g}}$, $t = {total_t}\\text{{ years}}$.",
            "Steps: Find $k$ from $\\frac{m}{m_0} = \\left(\\frac{1}{2}\\right)^k$, then $t_{1/2} = \\frac{t}{k}$.",
            f"Calculate: $\\frac{{{fmt_num(m_rem, 2)}}}{{{m0}}} = \\frac{{1}}{{{2 ** k}}} \\Rightarrow k = {k}$, $t_{{1/2}} = \\frac{{{total_t}}}{{{k}}}$.",
            f"Answer: ${t_half}\\text{{ years}}$.",
        ),
    }


if __name__ == "__main__":
    bank.save()
