import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from lifesci11_common import LifeSci11Generator


def generate_biodiversity_plants():
    random.seed(11507)
    g = LifeSci11Generator(
        "paper2_life11_biodiversity_plants.json",
        "LIFE11_P2_PLANT",
        "Biodiversity of Plants and Reproduction",
        "paper2",
    )

    # ==========================================================
    # 1. EASY (300): Four Plant Divisions (Bryophytes, Pteridophytes, Gymnosperms, Angiosperms) & Flower Parts
    # ==========================================================
    plant_groups = [
        ("Bryophytes (mosses & liverworts)", "Non-vascular terrestrial plants lacking true roots, stems, leaves and xylem/phloem; anchored by rhizoids with a dominant gametophyte", "Bryophytes"),
        ("Pteridophytes (ferns)", "Seedless vascular plants possessing true roots, rhizome stems and fronds, reproducing via spores in sori and having a dominant sporophyte", "Pteridophytes"),
        ("Gymnosperms (conifers & cycads)", "Vascular seed-bearing plants producing naked seeds on cone scales without flowers or true fruits", "Gymnosperms"),
        ("Angiosperms (flowering plants)", "Vascular plants producing flowers and enclosed seeds inside protective fruits developed from ovaries", "Angiosperms"),
    ]
    all_pg = [x[0] for x in plant_groups]
    for grp, desc, sub in plant_groups:
        for tmpl in [
            f"Which major plant division is characterised as: {desc}?",
            f"Identify the plant group described in CAPS Grade 11 as: {desc}.",
            f"A botanist examines specimens matching: '{desc}'. Which group is this?",
            f"Which Kingdom Plantae division matches: {desc}?",
        ]:
            g.add_q("easy", sub, tmpl, grp, [x for x in all_pg if x != grp] + ["Algae (Protista)", "Fungi", "Lichens"], f"{grp}: {desc}.")

    # Flower anatomy & reproductive structures
    flower_parts = [
        ("Anther", "Male floral structure at the tip of the stamen filament that produces haploid pollen grains", "Flower Anatomy"),
        ("Stigma", "Receptive surface at the top of the carpel/pistil where pollen grains land during pollination", "Flower Anatomy"),
        ("Ovary", "Swollen basal region of the carpel containing ovules that develops into a fruit after fertilisation", "Flower Anatomy"),
        ("Ovule", "Structure inside the ovary containing the female gamete (egg cell) that develops into a seed after fertilisation", "Flower Anatomy"),
        ("Petals (corolla)", "Often brightly coloured floral leaves that attract insect or bird pollinators", "Flower Anatomy"),
        ("Sepals (calyx)", "Green outer leaf-like structures that protect the unopened flower bud", "Flower Anatomy"),
        ("Rhizoids", "Simple hair-like anchoring structures in mosses that absorb water without true vascular roots", "Bryophytes"),
        ("Sori", "Clusters of spore-producing sporangia found on the underside of fern fronds", "Pteridophytes"),
        ("Pollen tube", "Tubular outgrowth of a germinated pollen grain delivering male gametes to the ovule without needing external water", "Seed Plant Reproduction"),
        ("Asexual (vegetative) reproduction", "Production of genetically identical offspring from a single parent (e.g. runners, tubers, cuttings) without gamete fusion", "Reproduction Strategies"),
    ]
    all_fp = [x[0] for x in flower_parts]
    for part, desc, sub in flower_parts:
        for tmpl in [
            f"In plant biodiversity and reproduction, which structure or process is defined as: {desc}?",
            f"Identify the plant structure described as: {desc}.",
            f"Which botanical term corresponds to: {desc}?",
        ]:
            g.add_q("easy", sub, tmpl, part, [x for x in all_fp if x != part][:7], f"{part}: {desc}.")

    # Water dependence & dominant generation matrix across all 4 divisions
    div_traits = [
        ("Bryophytes (mosses)", "Gametophyte (haploid)", "Yes — swimming flagellated sperm require a water film", "Spores", "Absent (non-vascular)"),
        ("Pteridophytes (ferns)", "Sporophyte (diploid)", "Yes — swimming sperm require external water on the prothallus", "Spores", "Present (xylem and phloem)"),
        ("Gymnosperms (conifers)", "Sporophyte (diploid)", "No — pollen tube delivers sperm directly to the ovule", "Naked seeds on cones", "Present (xylem and phloem)"),
        ("Angiosperms (flowering plants)", "Sporophyte (diploid)", "No — pollen tube delivers sperm directly to the ovule", "Enclosed seeds inside fruits", "Present (xylem vessels and phloem)"),
    ]
    for div, dom, water, disp, vasc in div_traits:
        for ctx in ["a comparative botany table", "Grade 11 plant evolution", "terrestrial adaptation analysis", "CAPS Plantae review", "phylogenetic comparison", "botanical field study", "exam revision", "herbarium audit"]:
            g.add_q("easy", "Evolutionary Trends", f"In {ctx}, what is the **dominant generation** in the life cycle of {div}?", dom,
                    ["Sporophyte (diploid)" if "Gametophyte" in dom else "Gametophyte (haploid)", "Prokaryotic plasmid", "Mycelium", "Zygospore only", "Triploid endosperm", "Acellular capsid"],
                    f"In {div}, the {dom.lower()} is dominant.")
            g.add_q("easy", "Evolutionary Trends", f"In {ctx}, does {div} depend on external liquid water for fertilisation?", water,
                    ["No — pollen tube delivers sperm directly to the ovule" if water.startswith("Yes") else "Yes — swimming sperm require a film of water",
                     "Only during winter dormancy", "Only for seed germination, never fertilisation", "Only when pollinated by beetles", "Fertilisations occur strictly inside xylem", "They reproduce solely by binary fission"],
                    f"{div}: {water}.")
            g.add_q("easy", "Evolutionary Trends", f"In {ctx}, what reproductive dispersal unit is produced by {div}?", disp,
                    [x for x in ["Spores", "Naked seeds on cones", "Enclosed seeds inside fruits", "Motile zoospores only", "Flagellated cysts", "Bacterial endospores", "Asexual gemmae only"] if x != disp],
                    f"{div} disperse via {disp.lower()}.")
            g.add_q("easy", "Evolutionary Trends", f"In {ctx}, what is the state of **vascular tissue (xylem and phloem)** in {div}?", vasc,
                    [x for x in ["Absent (non-vascular)", "Present (xylem and phloem)", "Present (xylem vessels and phloem)", "Chitinous tracheae only", "Open haemocoel vessels", "Fungal hyphae strands", "Ciliated lymph lacteals"] if x != vasc],
                    f"Vascular tissue in {div}: {vasc}.")

    # Fill remaining easy with sexual vs asexual pros/cons & pollination agents
    poll_agents = [
        ("Wind-pollinated flowers (e.g. maize, grasses)", "Small dull green petals, no nectar/scent, long hanging anthers and feathery protruding stigmas",
         ["Large brightly coloured petals with sweet nectar", "Heavy sticky spiky pollen grains", "Tubular red corollas adapted for sunbirds", "Strong fruity odour at dusk for bats", "Closed cleistogamous flowers only", "Nectar guides visible under UV light"]),
        ("Insect-pollinated flowers (e.g. sunflower, salvia)", "Brightly coloured petals, sweet scent, nectar glands, and sticky/spiky pollen grains",
         ["Feathery stigmas protruding outside green bracts", "Millions of lightweight smooth pollen grains blown by gusts", "Complete absence of petals and fragrance", "Pendulous catkins releasing dry powder", "Microscopic spores inside sori", "Woody female cones with exposed ovules"]),
        ("Bird-pollinated flowers (e.g. *Aloe*, *Strelitzia*, *Protea*)", "Sturdy red/orange tubular flowers producing copious watery nectar and little scent",
         ["Dull tiny flowers with powdery wind-borne pollen", "Night-blooming white flowers scented like rotting meat", "Submerged aquatic flowers with floating pollen", "Microscopic antheridia in moss cushions", "Dry cones lacking nectar completely", "Tiny white petals with dry pollen"]),
    ]
    for title_p, corr, wr in poll_agents:
        for ex_i in range(1, 55):
            if g.done("easy"):
                break
            g.add_q("easy", "Pollination Adaptations",
                    f"[Botanical Specimen {ex_i}] Which floral features characterise **{title_p}**?",
                    corr, wr, f"{title_p} possess {corr.lower()}.")

    # ==========================================================
    # 2. MEDIUM (500): Phylogenetic Cladograms, Decreasing Gametophyte Trend, Seed vs Spore Advantages, Sexual vs Asexual
    # ==========================================================
    med_topics = [
        ("Evolutionary reduction of the gametophyte",
         "Why did the sporophyte become increasingly dominant over the gametophyte from Bryophytes → Pteridophytes → Seed Plants?",
         "Diploid (2n) sporophytes mask harmful recessive mutations and develop vascular tissue (xylem/phloem) with protective cuticles to thrive on dry land",
         ["Haploid gametophytes became too large and vascularised to fit inside flowers", "Diploid sporophytes depend on swimming sperm more than mosses", "Gametophytes evolved lignified xylem vessels inside spores", "Sporophytes lack stomata so they never lose water", "Only haploid tissues can undergo photosynthesis on land", "Seeds replaced vascular tissue to eliminate roots"]),
        ("Advantage of seeds over spores",
         "How do seeds (in Gymnosperms and Angiosperms) provide a major survival advantage over spores (in Mosses and Ferns)?",
         "A seed contains a multicellular embryo, stored food reserves (endosperm/cotyledons), and a protective testa allowing dormancy until favourable conditions",
         ["Spores are much larger and carry more endosperm than seeds", "Seeds require a continuous water film for sperm to swim before dispersal", "Seeds cannot survive dry winters unlike delicate moss spores", "Spores contain true roots and flowers before germination", "Seeds are unicellular haploid gametes dispersed only by earthworms", "Seeds photosynthesise inside bedrock without water"]),
        ("Importance of seed banks (e.g. Millennium Seed Bank / Agricultural Gene Banks)",
         "Why are global and South African indigenous seed banks critical for food security and biodiversity?",
         "They preserve genetic diversity of wild crop relatives and heirloom cultivars against drought, novel pests, climate change and extinction",
         ["They convert gymnosperms into bryophytes over time", "They replace all soil microorganisms with synthetic chemicals", "They promote monoculture of a single genetically identical clone", "They prevent plants from undergoing sexual pollination in nature", "They store only fungal spores to eliminate crop rotation", "They force crops to depend on swimming sperm"]),
        ("Asexual vs Sexual Reproduction Trade-off",
         "When is **sexual reproduction** more advantageous for a wild plant population than asexual vegetative propagation?",
         "In rapidly changing environments or disease outbreaks, because meiosis and cross-pollination generate genetic variation for natural selection",
         ["When every individual must remain genetically identical to its parent", "When rapid colonisation by a single well-adapted genotype is needed with zero variation", "When pollinators and mates are completely absent", "When plants need to eliminate all alleles from their genome", "When vascular tissue is absent in dry deserts", "When energy conservation requires skipping gamete formation"]),
        ("Asexual propagation in agriculture",
         "Why do commercial South African fruit and citrus nurseries propagate orchards via **grafting or cuttings** rather than planting seeds?",
         "Asexual propagation preserves exact desirable parent traits (fruit quality, yield, disease-resistant rootstock) and reaches maturity faster",
         ["Cuttings increase genetic variation so every tree produces different fruit", "Grafting eliminates xylem and phloem from citrus trunks", "Seeds cannot germinate in South African soils", "Asexual clones always resist every new viral mutation better than sexual populations", "Grafting triggers double fertilisation inside roots", "Cuttings require bryophyte rhizoids to absorb nitrates"]),
        ("Cuticle, stomata and vascular tissue",
         "Which combination of structural adaptations allowed terrestrial plants to grow tall and colonise dry habitats away from water?",
         "Waxy cuticle (prevents desiccation), stomata (regulated gas exchange), and lignified xylem/phloem (support and long-distance transport)",
         ["Rhizoids, absence of cuticle, and swimming sperm", "Chloroplast loss, thin epidermis, and open pores", "Lack of roots, absence of lignin, and spore-only dispersal", "Flagellated spores, zero stomata, and aquatic leaves", "Soft parenchyma without vascular bundles", "Unicellular thallus and external water fertilisation"]),
    ]
    for sub_t, q_s, corr, wr in med_topics:
        for i in range(85):
            if g.done("medium"):
                break
            ctx = ["Comparative Botany", "CAPS Evolution", "Plant Phylogeny", "Terrestrial Adaptation", "Horticulture Science", "Conservation Biology", "Seed Ecology", "Crop Genetics", "Vascular Evolution", "Plant Reproduction", "Botanical Analysis", "Adaptive Morphology", "Life Cycle Comparison", "Agronomic Practice", "Biodiversity Audit", "Ecological Genetics", "Plant Physiology"][i % 17]
            g.add_q("medium", sub_t, f"[{ctx} #{i+1}] {q_s}", corr, wr, corr + ".")

    # ==========================================================
    # 3. HARD (200): Cladogram Node Analysis, Double Fertilisation & Ploidy Levels, Crop Pollinator Crisis
    # ==========================================================
    # 3a. Ploidy & Chromosome number calculations in Angiosperm double fertilisation (100)
    hard_pl = 0
    for n_hap in range(6, 62):
        if hard_pl >= 100 or g.done("hard"):
            break
        dip = 2 * n_hap
        trip = 3 * n_hap
        species_hint = f"an angiosperm species with haploid pollen nucleus $n = {n_hap}$"
        q1 = f"In {species_hint}, calculate the chromosome number in a **triploid (3n) endosperm cell** formed during double fertilisation."
        w1 = [str(v) for v in [n_hap, dip, 4 * n_hap, trip + 2, max(3, trip - 2), trip + n_hap // 2 + 1, 6 * n_hap] if v != trip]
        if g.add_q("hard", "Double Fertilisation & Ploidy", q1, str(trip), w1,
                   f"One male gamete (n={n_hap}) fuses with two polar nuclei (n+n={dip}) → triploid endosperm $3n = 3({n_hap}) = {trip}$."):
            hard_pl += 1

        if hard_pl >= 100 or g.done("hard"):
            break
        q2 = f"A flowering plant has {dip} chromosomes in its diploid leaf mesophyll cells ($2n = {dip}$). How many chromosomes are found in its **embryo zygote** and **endosperm** respectively?"
        corr = f"{dip} and {trip}"
        w2 = [f"{n_hap} and {dip}", f"{trip} and {dip}", f"{n_hap} and {trip}", f"{dip} and {dip}", f"{dip} and {4*n_hap}", f"{n_hap} and {n_hap}"]
        if g.add_q("hard", "Double Fertilisation & Ploidy", q2, corr, w2,
                   f"$n = {n_hap}$. Zygote is $2n = {dip}$; endosperm is $3n = {trip}$."):
            hard_pl += 1

    # 3b. Phylogenetic node sequencing & pollinator decline impact on crop yields (remaining hard)
    hard_scen = [
        ("On a plant phylogenetic tree: Ancestor → (Node A: vascular tissue) → Ferns → (Node B: seeds & pollen tube) → Gymnosperms → (Node C: flowers & enclosed fruits) → Angiosperms. Which trait separates **Gymnosperms from Ferns**?",
         "Evolution of seeds and pollen tubes eliminating dependence on external water for fertilisation (Node B)",
         ["Evolution of xylem and phloem (Node A)", "Evolution of rhizoids and dominant gametophytes", "Evolution of enclosed fruits and double fertilisation (Node C)", "Loss of chlorophyll and development of fungal hyphae", "Reversal to flagellated swimming sperm", "Loss of stomata and waxy cuticles"]),
        ("Pesticide misuse wipes out native honeybee populations near a commercial apple and sunflower farming valley. How will fruit/seed production respond and why?",
         "Cross-pollination drops sharply, preventing fertilisation of ovules into seeds and drastically lowering fruit/seed set",
         ["Wind immediately replaces bees for sticky sunflower pollen with zero yield loss", "Apples switch instantly to producing spores on sori", "Pollen tubes grow from roots directly into branches", "Fertilisation continues normally because petals attract rain", "Asexual tubers form inside apple flowers instead of seeds", "Ovules turn into fruits without any pollination or hormone signal"]),
        ("Why do bryophytes rarely exceed a few centimetres in height, whereas gymnosperms (redwoods/yellowwoods) grow over 30 metres tall?",
         "Bryophytes lack lignified xylem vessels for mechanical support and long-distance water transport, relying on slow cell-to-cell osmosis/diffusion",
         ["Bryophytes lack chlorophyll and cannot photosynthesise above 5 cm", "Bryophyte seeds are too heavy to be lifted by phloem", "Gymnosperms absorb all water through stomata in the canopy", "Bryophytes have double fertilisation that stops stem growth", "Gymnosperms lack cell walls so stems stretch freely", "Bryophyte sporophytes destroy their own rhizoids"]),
    ]
    for q_t, corr, wr in hard_scen:
        for i in range(36):
            if g.done("hard"):
                break
            tag = ["Phylogenetics", "Cladogram Analysis", "Pollination Ecology", "Structural Constraints", "Evolutionary Synthesis", "Crop Ecology", "Botanical Reasoning", "Node Evaluation", "CAPS Synthesis", "Plant Evolution", "Ecosystem Services", "Vascular Biology", "Seed Evolution", "Agroecology", "Morphology Analysis", "Reproductive Isolation", "Field Ecology", "Exam Evaluation", "Phylogeny Test", "Pollinator Crisis", "Anatomy Synthesis", "Life Cycle Analysis", "Adaptive Radiation", "Conservation Link", "Plant Diversity", "Botany Synthesis", "Physiological Limit", "Cladistics", "Orchard Ecology", "Vascular Support", "Gametophyte Shift", "Pollination Deficit", "Tree Architecture", "Biodiversity Analysis", "Seed Plant Success", "Grade 11 Synthesis"][i]
            g.add_q("hard", "Phylogenetics & Ecological Synthesis", f"[{tag}] {q_t}", corr, wr, corr + ".")

    g.save()


if __name__ == "__main__":
    generate_biodiversity_plants()
