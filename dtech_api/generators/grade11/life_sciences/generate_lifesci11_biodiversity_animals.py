import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from lifesci11_common import LifeSci11Generator


def generate_biodiversity_animals():
    random.seed(11508)
    g = LifeSci11Generator(
        "paper2_life11_biodiversity_animals.json",
        "LIFE11_P2_ANIM",
        "Biodiversity of Animals",
        "paper2",
    )

    # ==========================================================
    # 1. EASY (300): Six Phyla (Porifera, Cnidaria, Platyhelminthes, Annelida, Arthropoda, Chordata) & Body Plan Terms
    # ==========================================================
    phyla = [
        ("Porifera (sponges)", "Asymmetrical, lack true tissues/organs, sessile filter-feeders with porous body walls", "Asymmetry", "None (cellular level)", "None"),
        ("Cnidaria (jellyfish, Hydra, sea anemones)", "Radially symmetrical, diploblastic with stinging cnidocytes and a single blind gut opening", "Radial symmetry", "Diploblastic (2 layers)", "Acoelomate"),
        ("Platyhelminthes (flatworms, tapeworms, planaria)", "Bilaterally symmetrical, triploblastic, acoelomate dorsoventrally flattened worms with cephalisation and a blind gut", "Bilateral symmetry", "Triploblastic (3 layers)", "Acoelomate"),
        ("Annelida (earthworms, leeches, polychaetes)", "Bilaterally symmetrical, segmented triploblastic coelomates with a through-gut and closed blood system", "Bilateral symmetry", "Triploblastic (3 layers)", "True coelom"),
        ("Arthropoda (insects, spiders, crabs)", "Segmented coelomates with jointed appendages, chitinous exoskeleton, through-gut and open circulatory system", "Bilateral symmetry", "Triploblastic (3 layers)", "True coelom (haemocoel)"),
        ("Chordata (fish, amphibians, reptiles, birds, mammals)", "Bilaterally symmetrical coelomates possessing a notochord, dorsal hollow nerve cord, pharyngeal gill slits and post-anal tail", "Bilateral symmetry", "Triploblastic (3 layers)", "True coelom"),
    ]
    all_ph = [p[0] for p in phyla]
    for ph, desc, sym, germ, coel in phyla:
        for tmpl in [
            f"Which animal phylum is defined by: {desc}?",
            f"Identify the phylum matching these body-plan features: {desc}.",
            f"A zoologist classifies a specimen as '{desc}'. Which phylum does it belong to?",
        ]:
            g.add_q("easy", "Animal Phyla Classification", tmpl, ph, [x for x in all_ph if x != ph] + ["Mollusca", "Echinodermata"], f"{ph}: {desc}.")

        for ctx in ["CAPS body-plan table", "zoology classification", "comparative anatomy", "phylogenetic survey", "Grade 11 Life Sciences", "animal diversity review"]:
            g.add_q("easy", "Symmetry & Germ Layers", f"In {ctx}, what type of **body symmetry** is exhibited by {ph}?", sym,
                    [x for x in ["Asymmetry", "Radial symmetry", "Bilateral symmetry", "Pentagonal symmetry", "Spherical symmetry", "Spiral symmetry", "Hexagonal symmetry"] if x != sym],
                    f"{ph} display {sym.lower()}.")
            g.add_q("easy", "Symmetry & Germ Layers", f"In {ctx}, how many embryonic tissue layers (germ layers) develop in {ph}?", germ,
                    [x for x in ["None (cellular level)", "Diploblastic (2 layers)", "Triploblastic (3 layers)", "Monoblastic (1 layer)", "Tetrablastic (4 layers)", "Acellular capsid", "Coenocytic hyphae"] if x != germ],
                    f"{ph} have {germ.lower()}.")

    body_terms = [
        ("Cephalisation", "Concentration of sense organs and nervous tissue (brain/ganglia) at the anterior head end, linked to bilateral symmetry and active forward movement"),
        ("Coelom", "A true fluid-filled body cavity completely lined by mesoderm tissue, housing and cushioning internal organs"),
        ("Diploblastic", "Having two embryonic germ layers (ectoderm and endoderm) separated by non-cellular mesoglea"),
        ("Triploblastic", "Having three embryonic germ layers: outer ectoderm, middle mesoderm (forms muscle/skeleton), and inner endoderm"),
        ("Through-gut (complete digestive tract)", "A tubular alimentary canal with two separate openings (mouth for ingestion and anus for egestion), enabling specialised regional digestion"),
        ("Blind gut (incomplete gut)", "A gastrovascular cavity with only one opening serving for both food entry and waste expulsion"),
        ("Exoskeleton", "A rigid external jointed covering made of chitin (in arthropods) requiring periodic moulting (ecdysis) for growth"),
        ("Notochord", "A flexible rod-like supporting structure along the dorsal side of chordate embryos, replaced by the vertebral column in vertebrates"),
    ]
    all_bt = [x[0] for x in body_terms]
    for term, desc in body_terms:
        for tmpl in [
            f"In animal body-plan biology, which term is defined as: {desc}?",
            f"Identify the anatomical concept described as: {desc}.",
            f"Which term corresponds to: {desc}?",
        ]:
            g.add_q("easy", "Body Plan Terminology", tmpl, term, [x for x in all_bt if x != term], f"{term}: {desc}.")

    # Fill remaining easy with chordate / invertebrate examples & open vs closed blood
    examples = [
        ("Earthworm", "Annelida"), ("Locust / Honeybee", "Arthropoda"), ("Tapeworm (*Taenia*)", "Platyhelminthes"),
        ("Jellyfish / Bluebottle", "Cnidaria"), ("Bath sponge", "Porifera"), ("Crab / Spider", "Arthropoda"),
        ("Leech", "Annelida"), ("Planarian flatworm", "Platyhelminthes"), ("Sea anemone / Coral", "Cnidaria"),
        ("Nile crocodile / Springbok", "Chordata"), ("Cape cobra / African penguin", "Chordata"),
        ("Scorpion / Millipede", "Arthropoda"), ("Great white shark / Coelacanth", "Chordata"),
        ("Liver fluke (*Fasciola*)", "Platyhelminthes"), ("Ragworm (polychaete)", "Annelida"),
        ("Glass sponge", "Porifera"), ("Hydra", "Cnidaria"), ("Dung beetle / Butterfly", "Arthropoda"),
        ("African elephant / Ostrich", "Chordata"), ("Prawn / Lobster", "Arthropoda"),
        ("Bullfrog / Leopard tortoise", "Chordata"), ("Freshwater sponge", "Porifera"),
    ]
    for ex_name, ph_ans in examples:
        for stem in [
            f"To which animal phylum does the **{ex_name}** belong?",
            f"Classify the **{ex_name}** into its correct Kingdom Animalia phylum:",
            f"In South African biodiversity, the **{ex_name}** is classified under:",
            f"A biology specimen jar is labelled **{ex_name}**. Which phylum does it represent?",
        ]:
            if g.done("easy"):
                break
            g.add_q("easy", "Animal Phyla Examples", stem, ph_ans, [p.split(" (")[0] for p in all_ph if not p.startswith(ph_ans)] + ["Mollusca", "Nematoda"], f"The {ex_name} belongs to phylum {ph_ans}.")

    # Coelom, gut & blood-system traits across all 6 phyla (fill easy to 300)
    ph_matrix = [
        ("Porifera (sponges)", "Absent (cellular pores only)", "No gut (intracellular filter feeding)", "Absent (diffusion)"),
        ("Cnidaria (jellyfish)", "Acoelomate", "Blind gut (one opening)", "Absent (diffusion)"),
        ("Platyhelminthes (flatworms)", "Acoelomate", "Blind gut (one opening)", "Absent (diffusion)"),
        ("Annelida (earthworms)", "True coelom", "Through-gut (mouth and anus)", "Closed circulatory system"),
        ("Arthropoda (insects)", "True coelom (haemocoel)", "Through-gut (mouth and anus)", "Open circulatory system"),
        ("Chordata (vertebrates)", "True coelom", "Through-gut (mouth and anus)", "Closed circulatory system"),
    ]
    for ph_n, coel_t, gut_t, blood_t in ph_matrix:
        for ctx in ["CAPS body-plan matrix", "Grade 11 Zoology", "comparative anatomy", "invertebrate-vertebrate table", "biodiversity check", "animal diversity quiz"]:
            if g.done("easy"):
                break
            g.add_q("easy", "Coelom & Gut Structure", f"In {ctx}, describe the **body cavity (coelom)** of {ph_n}:", coel_t,
                    [x for x in ["Absent (cellular pores only)", "Acoelomate", "True coelom", "True coelom (haemocoel)", "Pseudocoelomate only", "Dual thoracic pleura", "Segmented chitin cavity"] if x != coel_t],
                    f"{ph_n}: {coel_t}.")
            g.add_q("easy", "Coelom & Gut Structure", f"In {ctx}, describe the **digestive tract (gut)** of {ph_n}:", gut_t,
                    [x for x in ["No gut (intracellular filter feeding)", "Blind gut (one opening)", "Through-gut (mouth and anus)", "External mycelial absorption", "Photosynthetic stroma", "Ruminant four-chamber stomach only", "Phloem sieve tubes"] if x != gut_t],
                    f"{ph_n}: {gut_t}.")
            g.add_q("easy", "Circulatory Systems", f"In {ctx}, what type of **blood/transport system** does {ph_n} have?", blood_t,
                    [x for x in ["Water vascular system", "Absent (diffusion)", "Closed circulatory system", "Open circulatory system", "Xylem and phloem vessels", "Lymphatic lacteals only", "Single-celled contractile vacuole"] if x != blood_t],
                    f"{ph_n}: {blood_t}.")

    # ==========================================================
    # 2. MEDIUM: Adaptive Advantages, Pairwise Phylum Comparisons & Agroecology
    # ==========================================================
    med_adapt = [
        ("Advantage of a true coelom",
         "How does a true mesoderm-lined coelom benefit active animals such as Annelids and Chordates?",
         "Provides space for complex organ growth, acts as a hydrostatic skeleton in soft-bodied worms, and cushions organs independently of outer body-wall movement",
         ["Eliminates the need for any digestive tract", "Forces all cells to obtain oxygen only through skin without blood", "Prevents cephalisation from forming at the anterior end", "Converts triploblastic embryos back into diploblastic sponges", "Replaces chitin exoskeletons in all arthropods", "Limits animals strictly to sessile marine filter-feeding"]),
        ("Advantage of a through-gut over a blind gut",
         "Why is a through-gut (separate mouth and anus) more efficient than a blind gut?",
         "Allows continuous one-way movement of food so sequential regions (crop, stomach, intestine) can specialise in mechanical grinding, enzymatic digestion and absorption simultaneously",
         ["Allows animals to ingest and egest through the exact same mouth opening", "Eliminates the need for digestive enzymes completely", "Stores waste permanently inside the mesoglea", "Restricts digestion strictly to intracellular phagocytosis", "Forces blood to flow inside the digestive lumen", "Prevents bilateral symmetry from developing"]),
        ("Open vs Closed circulatory system",
         "Compare the open blood system of Arthropods with the closed blood system of Annelids and Vertebrates:",
         "In a closed system, blood stays inside vessels (arteries, capillaries, veins) under high pressure for rapid oxygen delivery; in an open system, haemolymph bathes organs directly in a haemocoel",
         ["Open systems pump blood at much higher pressure inside capillaries", "Closed systems lack a heart and pump haemolymph into open cavities", "Arthropods have closed blood vessels with haemoglobin in every capillary", "Annelids have an open haemocoel bathing the nephrons directly", "Both systems are identical because neither uses blood vessels", "Closed systems mix blood directly with gut enzymes"]),
        ("Agricultural role of earthworms (Annelida)",
         "How do earthworms significantly improve agricultural soil fertility and crop productivity?",
         "Burrowing aerates soil and improves water infiltration, while feeding on litter produces nutrient-rich worm castings that accelerate humus formation",
         ["They consume crop roots and cause nitrogen loss via denitrification", "They compact topsoil into an impermeable clay hardpan", "They secrete acidic toxins that kill Rhizobium bacteria", "They pollinate wind-pollinated maize tassels", "They prey on honeybees inside orchards", "They convert topsoil into bedrock"]),
        ("Agricultural role of insects (Arthropoda)",
         "Evaluate the dual ecological and agricultural importance of Arthropods (insects) on farms:",
         "Beneficial insects pollinate roughly 75% of flowering crops, decompose dung and act as biological pest predators, whereas pests such as locusts damage foliage",
         ["All arthropods are strictly harmful parasites with zero ecosystem benefits", "Insects fix atmospheric nitrogen inside human intestines", "Earthworms and spiders are the main pollinators of maize", "Arthropod exoskeletons permanently sterilise soil microbes", "Insects decompose granite bedrock into sand", "Arthropods carry out 90% of marine photosynthesis"]),
        ("Cephalisation & Bilateral symmetry",
         "How are bilateral symmetry and cephalisation linked to an active predatory or motile lifestyle?",
         "Directional forward movement favours clustering eyes, antennae and ganglia at the leading anterior end to detect food and threats immediately",
         ["Radial symmetry provides superior forward speed for chasing prey", "Sessile sponges require high cephalisation to swim rapidly", "Bilateral symmetry prevents formation of a central nerve cord", "Cephalisation places the anus at the leading anterior head", "Radial symmetry allows an animal to move in only one direction", "Bilateral animals lack mesoderm and muscle layers"]),
    ]
    for sub_m, q_s, corr, wr in med_adapt:
        g.add_q("medium", sub_m, q_s, corr, wr, corr + ".")

    phylum_profiles = [
        ("Porifera (sponges)", "asymmetrical", "no true germ layers", "no coelom", "no gut (filter-feeding cells)", "no circulatory system"),
        ("Cnidaria (jellyfish & anemones)", "radially symmetrical", "diploblastic", "acoelomate", "a blind gut", "no circulatory system"),
        ("Platyhelminthes (flatworms)", "bilaterally symmetrical", "triploblastic", "acoelomate", "a blind gut", "no circulatory system"),
        ("Annelida (earthworms)", "bilaterally symmetrical", "triploblastic", "true coelom", "a complete through-gut", "a closed circulatory system"),
        ("Arthropoda (insects & crustaceans)", "bilaterally symmetrical", "triploblastic", "true coelom (haemocoel)", "a complete through-gut", "an open circulatory system"),
        ("Chordata (vertebrates)", "bilaterally symmetrical", "triploblastic", "true coelom", "a complete through-gut", "a closed circulatory system"),
    ]
    for i, (n1, sym1, g1, c1, gut1, bl1) in enumerate(phylum_profiles):
        for j, (n2, sym2, g2, c2, gut2, bl2) in enumerate(phylum_profiles):
            if i == j or g.done("medium"):
                continue
            if gut1 != gut2 or bl1 != bl2:
                corr = f"{n1}: {gut1} with {bl1}; {n2}: {gut2} with {bl2}"
                wrs = [
                    f"{n1}: {gut2} with {bl2}; {n2}: {gut1} with {bl1}",
                    f"Both {n1} and {n2} possess {gut1} with {bl2}",
                    f"Both {n1} and {n2} possess {gut2} with {bl1}",
                    f"{n1} has radial polyps only, whereas {n2} lacks digestive enzymes",
                    f"{n1} uses xylem vessels, whereas {n2} relies on phloem sieve tubes",
                    f"Neither {n1} nor {n2} exchanges respiratory gases across any surface",
                ]
                q_comp = f"Compare the digestive tract and internal transport system of {n1} with {n2}."
                g.add_q("medium", "Comparative Phylum Anatomy", q_comp, corr, wrs, corr + ".")
            if (sym1 != sym2 or g1 != g2 or c1 != c2) and not g.done("medium"):
                corr2 = f"{n1} is {sym1}, {g1} ({c1}); {n2} is {sym2}, {g2} ({c2})"
                wrs2 = [
                    f"{n1} is {sym2}, {g2} ({c2}); {n2} is {sym1}, {g1} ({c1})",
                    f"Both {n1} and {n2} are {sym1} and {g1}",
                    f"Both {n1} and {n2} are {sym2} with a rigid chitin exoskeleton",
                    f"{n1} develops four germ layers, whereas {n2} has zero cellular membranes",
                    f"Neither {n1} nor {n2} forms ectoderm during embryonic cleavage",
                    f"Both {n1} and {n2} are sessile sponges without a mouth opening",
                ]
                q_sym = f"Contrast the embryonic symmetry, germ layers, and body cavity of {n1} against {n2}."
                g.add_q("medium", "Symmetry & Germ Layers", q_sym, corr2, wrs2, corr2 + ".")

    # Parametric Agro-Ecology & Vermicomposting calculations + Specimen body-plan audits (fill medium to 500)
    agro_plots = [
        ("Karoo lucerne orchard", "earthworms (Annelida)"),
        ("Western Cape apple orchard", "earthworms (Annelida)"),
        ("Limpopo citrus block", "earthworms (Annelida)"),
        ("KwaZulu-Natal sugarcane plot", "earthworms (Annelida)"),
        ("Mpumalanga macadamia farm", "earthworms (Annelida)"),
        ("Free State vegetable bed", "earthworms (Annelida)"),
        ("Eastern Cape dairy pasture", "earthworms (Annelida)"),
        ("Gauteng market garden", "earthworms (Annelida)"),
    ]
    for plot_name, org_label in agro_plots:
        for density in range(40, 220, 15):
            for area_m2 in (10, 20, 35, 50, 75, 100):
                if g.done("medium"):
                    break
                castings_kg = round(density * area_m2 * 0.002 * 30, 1)
                q_ag = (
                    f"In a {plot_name}, soil sampling counts ${density}$ {org_label} per square metre across a ${area_m2}\\text{{ m}}^2$ bed. "
                    f"If each worm casts $2\\text{{ g}}$ of nutrient-rich soil per day, what total mass of castings improves the topsoil over $30$ days?"
                )
                corr_ag = f"{castings_kg:g} kg"
                wrs_ag = [
                    f"{round(castings_kg * 0.1, 2):g} kg",
                    f"{round(castings_kg * 0.25, 2):g} kg",
                    f"{round(castings_kg * 0.5, 2):g} kg",
                    f"{round(castings_kg * 1.5, 2):g} kg",
                    f"{round(castings_kg * 2.0, 2):g} kg",
                    f"{round(castings_kg * 10.0, 1):g} kg",
                ]
                g.add_q(
                    "medium",
                    "Invertebrates in Agriculture",
                    q_ag,
                    corr_ag,
                    wrs_ag,
                    f"Total castings = ${density} \\times {area_m2} \\times 0.002\\text{{ kg/day}} \\times 30 = {corr_ag}$, aerating the soil and accelerating humus cycling.",
                )

    for crop_n, base_yield, bee_pct in [
        ("apples", 40, 80), ("sunflowers", 2.5, 70), ("avocados", 18, 75), ("almonds", 3.0, 90), ("litchis", 12, 65),
        ("onions (seed crop)", 1.2, 85), ("blueberries", 14, 90), ("macadamias", 4.5, 70),
    ]:
        for ha_val in range(5, 85, 5):
            if g.done("medium"):
                break
            loss_t = round(ha_val * base_yield * (bee_pct / 100.0), 2)
            q_pol = (
                f"A ${ha_val}\\text{{ ha}}$ farm grows {crop_n} averaging ${base_yield}\\text{{ t/ha}}$, where honeybees (Arthropoda) "
                f"are responsible for ${bee_pct}\\%$ of insect-mediated fruit/seed set. Estimate the annual crop tonnage lost if all insect pollinators are eliminated."
            )
            corr_p = f"{loss_t:g} tonnes"
            wrs_p = [
                f"{round(loss_t * 0.25, 2):g} tonnes",
                f"{round(loss_t * 0.5, 2):g} tonnes",
                f"{round(loss_t * 1.25, 2):g} tonnes",
                f"{round(loss_t * 1.5, 2):g} tonnes",
                f"{round(loss_t * 2.0, 2):g} tonnes",
                "0 tonnes (wind instantly replaces honeybees for sticky pollen)",
            ]
            g.add_q(
                "medium",
                "Invertebrates in Agriculture",
                q_pol,
                corr_p,
                wrs_p,
                f"Lost yield = ${ha_val} \\times {base_yield} \\times {bee_pct/100:g} = {corr_p}$.",
            )

    # ==========================================================
    # 3. HARD: Cladogram Trait Mapping, Exoskeleton Scaling & Evolutionary Synthesis
    # ==========================================================
    hard_bank = [
        ("In a branching animal cladogram rooted at an ancestral protist, Node 1 (true tissues) separates Porifera from Cnidaria and Bilateria; Node 2 (bilateral symmetry and triploblastic layers) separates Cnidaria from Platyhelminthes; and among triploblastic coelomates, lineages branch into Annelida, Arthropoda, and Chordata. Which shared derived characteristic separates Annelida from Platyhelminthes?",
         "Presence of a true coelom, body segmentation, and a complete through-gut with closed circulation",
         ["Evolution of radial symmetry and cnidocytes", "Origin of bilateral symmetry and mesoderm alone", "Development of jointed legs and chitin exoskeleton", "Presence of a dorsal hollow nerve cord and notochord", "Loss of digestive tract to become an internal parasite", "Absence of true tissues at the cellular level"]),
        ("Why do terrestrial insects (Arthropoda) remain relatively small in body size compared to vertebrates (Chordata), despite having a protective waterproof chitin exoskeleton?",
         "A heavy external chitin skeleton limits growth unless shed during vulnerable moulting (ecdysis), and passive tracheal diffusion cannot supply oxygen to huge deep tissues",
         ["Insects lack a through-gut to digest enough plant glucose", "Chitin dissolves immediately above 10 cm in length", "Arthropods are diploblastic and lack mesoderm muscles", "Insects possess a closed high-pressure blood system that bursts above 5 cm", "Exoskeletons prevent insects from laying fertilised eggs", "Vertebrates have radial symmetry which supports unlimited height"]),
        ("How is a parasitic tapeworm (Taenia solium, Platyhelminthes) structurally adapted to survive inside a vertebrate host's small intestine?",
         "Possesses hooks and suckers (scolex) to resist peristalsis, a protective tegument against host enzymes, no gut (absorbs pre-digested monomers across flattened skin), and huge egg output",
         ["Uses a heavily calcified chitin exoskeleton and wings to escape digestive enzymes", "Relies on a closed blood system and lungs to respire anaerobically", "Uses stinging cnidocytes to paralyse intestinal villi", "Possesses a muscular radula and gizzard to chew host bones", "Carries out photosynthesis inside the dark ileum lumen", "Depends on radial symmetry to swim upstream against bile"]),
        ("Why does a radially symmetrical sea anemone (Cnidaria) benefit from its body plan in a sessile marine habitat, whereas an actively hunting earthworm or locust requires bilateral symmetry?",
         "Radial symmetry lets a stationary animal sense food and predators equally from all 360° directions, while bilateral symmetry streamlines directed forward locomotion",
         ["Radial symmetry enables faster directional sprinting along the sea floor", "Bilateral symmetry eliminates the anterior head so animals never turn", "Sea anemones are triploblastic coelomates with closed blood vessels", "Earthworms lack mesoderm so radial symmetry is impossible", "Locusts have asymmetric porous walls for filter feeding", "Cnidarians possess a through-gut requiring a notochord"]),
    ]
    for q_t, corr, wr in hard_bank:
        g.add_q("hard", "Phylogenetics & Evolutionary Constraints", q_t, corr, wr, corr + ".")

    clade_nodes = [
        ("Porifera", "Cnidaria", "true tissues, diploblastic layers, nerve net, and a blind gastrovascular gut", "asymmetry and porous choanocyte filter feeding"),
        ("Cnidaria", "Platyhelminthes", "bilateral symmetry, mesoderm (triploblastic organisation), and anterior cephalisation", "radial symmetry and stinging cnidocytes"),
        ("Platyhelminthes", "Annelida", "a true mesoderm-lined coelom, metameric segmentation, through-gut, and closed blood vessels", "acoelomate dorsoventral flattening and blind gut"),
        ("Annelida", "Arthropoda", "jointed appendages, a waterproof chitinous exoskeleton, and an open haemocoel circulatory system", "soft hydrostatic segments and closed blood vessels"),
        ("Platyhelminthes", "Arthropoda", "a through-gut, chitinous exoskeleton, jointed appendages, and true coelom (haemocoel)", "acoelomate unsegmented flattened body with blind gut"),
        ("Annelida", "Chordata", "an internal dorsal notochord, dorsal hollow nerve cord, and pharyngeal gill slits", "ventral solid nerve cord and segmented setae"),
        ("Arthropoda", "Chordata", "an endoskeleton derived from mesoderm with a notochord and closed high-pressure circulation", "an external moulted chitin exoskeleton with open haemocoel"),
        ("Cnidaria", "Chordata", "triploblastic bilaterality, cephalisation, true coelom, through-gut, and closed vascularised circulation", "diploblastic radial symmetry without mesoderm or coelom"),
        ("Porifera", "Annelida", "three embryonic germ layers, bilateral symmetry, true coelom, through-gut, and closed circulation", "lack of true tissues, symmetry, gut, or blood vessels"),
        ("Porifera", "Chordata", "organ systems, triploblastic coelom, complete digestive tract, closed blood vessels, and notochord", "cellular level organisation with no tissues or nervous system"),
    ]
    for base_clade, derived_clade, gained, baseline in clade_nodes:
        for stem, ans, exp in [
            (
                f"In a CAPS evolutionary cladogram moving from {base_clade} to {derived_clade}, which set of derived traits evolved after {base_clade} branched off?",
                gained.capitalize(),
                f"{derived_clade} possesses {gained}, whereas {base_clade} retains {baseline}.",
            ),
            (
                f"When distinguishing {base_clade} from {derived_clade} on a phylogenetic tree based on physiological complexity, what constrains {base_clade} relative to {derived_clade}?",
                baseline.capitalize(),
                f"{base_clade} is characterised by {baseline}, lacking {gained} found in {derived_clade}.",
            ),
        ]:
            if g.done("hard"):
                break
            distrs = [x[2].capitalize() for x in clade_nodes if x[2] != gained][:3] + [
                x[3].capitalize() for x in clade_nodes if x[3] != baseline
            ][:3]
            g.add_q("hard", "Cladogram Node Analysis", stem, ans, distrs, exp)

    # Quantitative surface-area-to-volume diffusion limits & exoskeleton scaling (fill hard to 200)
    for thickness_mm in range(1, 22):
        if g.done("hard"):
            break
        q_sa = (
            f"An acoelomate flatworm relies purely on cutaneous diffusion, where effective O₂ diffusion depth is ~0.5 mm. "
            f"Why can a marine ribbon worm or tapeworm grow metres long while staying <= {thickness_mm} mm thin rather than spherical?"
        )
        corr_sa = "Dorsoventral flattening keeps internal tissues within diffusion distance of nutrient and gas exchange surfaces"
        wrs_sa = [
            "Flattening activates a closed arterial pump inside the mesoglea",
            "Spherical worms lack ectoderm and cannot secrete a cuticle",
            "Diffusion rate increases exponentially as body thickness doubles",
            "Flattened helminths respire using chitinous spiracles and tracheae",
            "Tapeworms rely on xylem transport from host plant tissue",
            "Greater body radius lowers diffusion resistance in thick cylinders",
        ]
        g.add_q("hard", "Diffusion & Body-Plan Scaling", q_sa, corr_sa, wrs_sa, corr_sa + ".")

    for side_mm in range(1, 160):
        if g.done("hard"):
            break
        sav = round(6.0 / side_mm, 2)
        needs_circ = side_mm > 1
        q_cube = (
            f"Model a spherical or cubic invertebrate of characteristic side length $L = {side_mm}\\text{{ mm}}$. "
            f"Calculate its surface-area-to-volume ratio ($SA : V = \\frac{{6}}{{L}}$) in $\\text{{mm}}^{{-1}}$ and evaluate whether diffusion alone suffices without a blood system (limit $L \\le 1\\text{{ mm}}$)."
        )
        corr_c = f"{sav:g} mm⁻¹ — {'insufficient for diffusion alone; requires coelom/blood transport' if needs_circ else 'sufficient for direct surface diffusion'}"
        wrs_c = [
            f"{sav:g} mm⁻¹ — {'sufficient for direct surface diffusion' if needs_circ else 'requires a closed vertebrate heart'}",
            f"{round(side_mm / 6.0, 2):g} mm⁻¹ — {'insufficient for diffusion alone' if needs_circ else 'sufficient for diffusion'}",
            f"{round(sav * 2, 2):g} mm⁻¹ — diffusion scales directly with $L^2$",
            f"{round(sav * 0.5, 2):g} mm⁻¹ — diploblastic diffusion handles any volume",
            f"{6 * side_mm} mm⁻¹ — exoskeleton spiracles increase surface ratio",
            f"{side_mm ** 2} mm⁻¹ — volume increases slower than surface area",
        ]
        g.add_q(
            "hard",
            "Diffusion & Body-Plan Scaling",
            q_cube,
            corr_c,
            wrs_c,
            f"$SA/V = 6 / {side_mm} = {sav:g}\\text{{ mm}}^{{-1}}$. Since $L$ {'exceeds' if needs_circ else 'meets'} the $1\\text{{ mm}}$ diffusion limit, {corr_c.split('— ')[1]}.",
        )

    g.save()


if __name__ == "__main__":
    generate_biodiversity_animals()
