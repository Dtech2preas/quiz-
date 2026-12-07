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
        ("Porifera (sponges)", "Absent (cellular pores only)", "No gut (intracellular filter feeding)", "Absent (diffusion in water)"),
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
                    [x for x in ["Absent (diffusion in water)", "Absent (diffusion)", "Closed circulatory system", "Open circulatory system", "Xylem and phloem vessels", "Lymphatic lacteals only", "Single-celled contractile vacuole"] if x != blood_t],
                    f"{ph_n}: {blood_t}.")

    # ==========================================================
    # 2. MEDIUM (500): Adaptive Advantages (Coelom, Through-Gut, Cephalisation, Segmentation), Open vs Closed Blood, Invertebrates in Agriculture
    # ==========================================================
    med_adapt = [
        ("Advantage of a true coelom",
         "How does a true mesoderm-lined **coelom** benefit active animals like Annelids and Chordates?",
         "Provides space for complex organ growth, acts as a hydrostatic skeleton in soft-bodied worms, and cushions organs independently of outer body-wall movement",
         ["Eliminates the need for any digestive tract", "Forces all cells to obtain oxygen only through skin without blood", "Prevents cephalisation from forming at the anterior end", "Converts triploblastic embryos back into diploblastic sponges", "Replaces chitin exoskeletons in all arthropods", "Limits animals strictly to sessile marine filter-feeding"]),
        ("Advantage of a through-gut over a blind gut",
         "Why is a **through-gut** (separate mouth and anus) far more efficient than a blind gut?",
         "Allows continuous one-way movement of food so sequential regions (crop, stomach, intestine) can specialise in mechanical grinding, enzymatic digestion and absorption simultaneously",
         ["Allows animals to ingest and egest through the exact same mouth opening", "Eliminates the need for digestive enzymes completely", "Stores waste permanently inside the mesoglea", "Restricts digestion strictly to intracellular phagocytosis", "Forces blood to flow inside the digestive lumen", "Prevents bilateral symmetry from developing"]),
        ("Open vs Closed circulatory system",
         "Compare the **open blood system** of Arthropods with the **closed blood system** of Annelids and Vertebrates:",
         "In a closed system, blood stays inside vessels (arteries, capillaries, veins) under high pressure for rapid oxygen delivery; in an open system, haemolymph bathes organs directly in a haemocoel",
         ["Open systems pump blood at much higher pressure inside capillaries", "Closed systems lack a heart and pump haemolymph into open cavities", "Arthropods have closed blood vessels with haemoglobin in every capillary", "Annelids have an open haemocoel bathing the nephrons directly", "Both systems are identical because neither uses blood vessels", "Closed systems mix blood directly with gut enzymes"]),
        ("Agricultural role of earthworms (Annelida)",
         "How do **earthworms** significantly improve agricultural soil fertility and crop productivity?",
         "Burrowing aerates soil and improves water infiltration, while feeding on litter produces nutrient-rich worm castings that accelerate humus formation",
         ["They consume crop roots and cause nitrogen loss via denitrification", "They compact topsoil into an impermeable clay hardpan", "They secrete acidic toxins that kill Rhizobium bacteria", "They pollinate wind-pollinated maize tassels", "They prey on honeybees inside orchards", "They convert topsoil into bedrock"]),
        ("Agricultural role of insects (Arthropoda)",
         "Evaluate the dual ecological/agricultural importance of **Arthropods (insects)** on farms:",
         "Beneficial insects pollinate ~75% of flowering crops, decompose dung/carcasses and act as biological pest predators (ladybirds), though pests like locusts damage foliage",
         ["All arthropods are strictly harmful parasites with zero ecosystem benefits", "Insects fix atmospheric nitrogen inside human intestines", "Earthworms and spiders are the main pollinators of maize", "Arthropod exoskeletons permanently sterilise soil microbes", "Insects decompose granite bedrock into sand", "Arthropods carry out 90% of marine photosynthesis"]),
        ("Cephalisation & Bilateral symmetry",
         "How are **bilateral symmetry** and **cephalisation** linked to an active predatory or motile lifestyle?",
         "Directional forward movement favours clustering eyes, antennae and ganglia at the leading anterior end to detect food and threats immediately",
         ["Radial symmetry provides superior forward speed for chasing prey", "Sessile sponges require high cephalisation to swim rapidly", "Bilateral symmetry prevents formation of a central nerve cord", "Cephalisation places the anus at the leading anterior head", "Radial symmetry allows an animal to move in only one direction", "Bilateral animals lack mesoderm and muscle layers"]),
    ]
    for sub_m, q_s, corr, wr in med_adapt:
        for i in range(85):
            if g.done("medium"):
                break
            ctx = ["Zoology Analysis", "Body Plan Function", "Comparative Physiology", "Agroecology Link", "Evolutionary Morphology", "CAPS Grade 11", "Functional Anatomy", "Animal Diversity", "Organ System Design", "Ecological Roles", "Invertebrate Biology", "Circulatory Design", "Digestive Efficiency", "Soil Ecology", "Crop Pollination", "Sensory Evolution", "Coelom Mechanics"][i % 17]
            g.add_q("medium", sub_m, f"[{ctx} #{i+1}] {q_s}", corr, wr, corr + ".")

    # ==========================================================
    # 3. HARD (200): Cladogram Trait Mapping, Exoskeleton Moulting Constraints, Parasite Adaptations
    # ==========================================================
    hard_bank = [
        ("In a branching animal cladogram rooted at an ancestral protist, Node 1 (true tissues) separates Porifera from Cnidaria and Bilateria; Node 2 (bilateral symmetry & triploblastic layers) separates Cnidaria from Platyhelminthes; and among triploblastic coelomates, lineages branch into Annelida (segmented body + true coelom + complete through-gut), Arthropoda (jointed appendages + chitin exoskeleton), and Chordata (notochord + dorsal hollow nerve cord). Which shared derived characteristic separates **Annelida from Platyhelminthes**?",
         "Presence of a true coelom, body segmentation, and a complete through-gut with closed circulation",
         ["Evolution of radial symmetry and cnidocytes", "Origin of bilateral symmetry and mesoderm alone", "Development of jointed legs and chitin exoskeleton", "Presence of a dorsal hollow nerve cord and notochord", "Loss of digestive tract to become an internal parasite", "Absence of true tissues at the cellular level"]),
        ("Why do terrestrial insects (Arthropoda) remain relatively small in body size compared to vertebrates (Chordata), despite having a protective waterproof chitin exoskeleton?",
         "A heavy external chitin skeleton limits growth unless shed during vulnerable moulting (ecdysis), and passive tracheal diffusion cannot supply oxygen to huge deep tissues",
         ["Insects lack a through-gut to digest enough plant glucose", "Chitin dissolves immediately above 10 cm in length", "Arthropods are diploblastic and lack mesoderm muscles", "Insects possess a closed high-pressure blood system that bursts above 5 cm", "Exoskeletons prevent insects from laying fertilised eggs", "Vertebrates have radial symmetry which supports unlimited height"]),
        ("How is a parasitic tapeworm (*Taenia solium*, Platyhelminthes) structurally adapted to survive inside a vertebrate host's small intestine?",
         "Possesses hooks and suckers (scolex) to resist peristalsis, a protective tegument against host enzymes, no gut (absorbs pre-digested monomers across flattened skin), and huge egg output",
         ["Uses a heavily calcified chitin exoskeleton and wings to escape digestive enzymes", "Relies on a closed blood system and lungs to respire anaerobically", "Uses stinging cnidocytes to paralyse intestinal villi", "Possesses a muscular radula and gizzard to chew host bones", "Carries out photosynthesis inside the dark ileum lumen", "Depends on radial symmetry to swim upstream against bile"]),
        ("Why does a radially symmetrical sea anemone (Cnidaria) benefit from its body plan in a sessile marine habitat, whereas an actively hunting earthworm or locust requires bilateral symmetry?",
         "Radial symmetry lets a stationary animal sense food and predators equally from all 360° directions, while bilateral symmetry streamlines directed forward locomotion",
         ["Radial symmetry enables faster directional sprinting along the sea floor", "Bilateral symmetry eliminates the anterior head so animals never turn", "Sea anemones are triploblastic coelomates with closed blood vessels", "Earthworms lack mesoderm so radial symmetry is impossible", "Locusts have asymmetric porous walls for filter feeding", "Cnidarians possess a through-gut requiring a notochord"]),
    ]
    for q_t, corr, wr in hard_bank:
        for i in range(52):
            if g.done("hard"):
                break
            tag = ["Cladogram Synthesis", "Biomechanics & Scaling", "Parasite Adaptation", "Symmetry Ecology", "Evolutionary Zoology", "Physiological Constraint", "Comparative Cladistics", "Invertebrate Adaptation", "CAPS Exam Synthesis", "Body Plan Trade-off", "Phylogenetic Node", "Respiratory Scaling", "Intestinal Parasitism", "Adaptive Morphology", "Zoological Reasoning", "Moulting Biology", "Host-Parasite Coevolution", "Marine vs Terrestrial", "Structural Limits", "Organismal Diversity", "Morphological Analysis", "Exam Evaluation", "Animal Phylogeny", "Functional Design", "Ecological Niche", "Bio Synthesis"][i % 26]
            g.add_q("hard", "Phylogenetics & Evolutionary Constraints", f"[{tag} #{i+1}] {q_t}", corr, wr, corr + ".")

    g.save()


if __name__ == "__main__":
    generate_biodiversity_animals()
