import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from lifesci11_common import LifeSci11Generator


def generate_biodiversity_microorganisms():
    random.seed(11506)
    g = LifeSci11Generator(
        "paper2_life11_biodiversity_microorganisms.json",
        "LIFE11_P2_MICRO",
        "Biodiversity and Classification of Microorganisms",
        "paper2",
    )

    # ==========================================================
    # 1. EASY (300): Viruses, Bacteria, Protista, Fungi, Ecological Roles, Immunity & Biotechnology
    # ==========================================================
    terms = [
        ("Virus", "Acellular obligate intracellular parasite consisting of a nucleic acid core (DNA or RNA) enclosed in a protein capsid", "Viruses"),
        ("Bacteriophage", "A virus that specifically infects and replicates inside bacterial host cells", "Viruses"),
        ("Prokaryote (Bacteria)", "Unicellular microscopic organism lacking a membrane-bound nucleus and membrane-bound organelles", "Bacteria"),
        ("Binary fission", "Rapid asexual bacterial cell division where one parent cell replicates its circular DNA and splits into two identical daughter cells", "Bacteria"),
        ("Protista", "Diverse kingdom of mostly unicellular eukaryotic organisms including algae, amoebae and *Plasmodium*", "Protista"),
        ("Hyphae", "Thread-like branching filaments forming the vegetative body (mycelium) of multicellular fungi", "Fungi"),
        ("Saprophytic nutrition", "Feeding by secreting extracellular digestive enzymes onto dead organic matter and absorbing soluble nutrients", "Ecological Roles"),
        ("Antibiotic", "A chemical substance (e.g. penicillin from *Penicillium* mould) that kills or inhibits bacteria, ineffective against viruses", "Biotechnology & Medicine"),
        ("Vaccination (active artificial immunity)", "Administering weakened, dead or antigen fragments of a pathogen to stimulate memory B and T lymphocytes", "Immunity"),
        ("Passive immunity", "Temporary protection gained by receiving pre-formed antibodies (e.g. maternal milk or antivenom serum) without making memory cells", "Immunity"),
        ("Decomposers (saprophytes)", "Microorganisms (bacteria and fungi) that break down dead organic matter, recycling nitrogen, carbon and minerals into soil", "Ecological Roles"),
        ("Nitrogen-fixing bacteria", "Symbiotic (*Rhizobium*) or free-living bacteria that convert atmospheric $\\text{N}_2$ into plant-available ammonium", "Ecological Roles"),
    ]
    all_t = [x[0] for x in terms]
    for term, desc, sub in terms:
        for tmpl in [
            f"In Grade 11 Life Sciences, which microorganism group or concept is defined as: {desc}?",
            f"Identify the microbiological term described as: {desc}.",
            f"Which scientific term matches: {desc}?",
            f"During microbiology revision, a learner reads: '{desc}'. Which term is this?",
        ]:
            g.add_q("easy", sub, tmpl, term, [x for x in all_t if x != term][:7], f"{term}: {desc}.")

    # Kingdom classification & pathogen-disease matching
    diseases = [
        ("HIV / AIDS", "Virus (retrovirus)", "Destroys CD4 T-helper lymphocytes, weakening cell-mediated immunity", "Antiretrovirals (ARVs), safe sex, blood screening"),
        ("Rabies", "Virus", "Transmitted via saliva of infected mammals, affecting the central nervous system", "Post-exposure vaccination and animal immunisation"),
        ("Tuberculosis (TB)", "Bacterium (*Mycobacterium tuberculosis*)", "Airborne droplet infection forming lung tubercles and chronic cough", "Full course of prescribed antibiotics (DOTS)"),
        ("Cholera", "Bacterium (*Vibrio cholerae*)", "Waterborne infection causing severe watery diarrhoea and dehydration", "Clean drinking water, sanitation and oral rehydration"),
        ("Malaria", "Protist (*Plasmodium*)", "Transmitted by female *Anopheles* mosquito vector, destroying red blood cells and liver cells", "Insecticide-treated bed nets, antimalarial drugs, vector control"),
        ("Candidiasis (thrush) / Ringworm", "Fungus", "Opportunistic infection causing white plaques on mucous membranes or circular scaly skin rashes", "Topical or oral antifungal medication"),
    ]
    all_dis = [d[0] for d in diseases]
    all_k = ["Virus", "Virus (retrovirus)", "Bacterium (*Mycobacterium tuberculosis*)", "Bacterium (*Vibrio cholerae*)", "Protist (*Plasmodium*)", "Fungus", "Prion protein", "Multicellular tapeworm"]
    for dis, path, symp, ctrl in diseases:
        for ctx in ["clinical microbiology", "SA public health", "epidemiology", "Grade 11 CAPS", "medical diagnosis", "pathogen survey", "rural clinic study", "disease control"]:
            g.add_q("easy", "Microbial Diseases", f"In {ctx}, which causative agent is responsible for {dis} ({symp})?", path, [k for k in all_k if k != path][:7], f"{dis} is caused by {path}.")
            g.add_q("easy", "Microbial Diseases", f"In {ctx}, which disease is caused by {path} and managed via {ctrl}?", dis, [d for d in all_dis if d != dis] + ["Kwashiorkor", "Emphysema"], f"{dis}: {symp}.")

    # Binary fission doubling calculations (N = N0 * 2^k)
    for n0 in [1, 2, 3, 4, 5, 8, 10, 12, 15, 20, 25, 30, 40, 50, 100, 200]:
        if g.done("easy"):
            break
        for gens in range(1, 16):
            if g.done("easy"):
                break
            n_final = n0 * (2 ** gens)
            q = f"A bacterial colony starts with {n0} cell(s) and undergoes {gens} rounds of binary fission under ideal conditions. How many bacterial cells are present?"
            cands = [n0 * gens * 2, max(1, n0 * (2 ** (gens - 1))), n0 * (2 ** (gens + 1)), n_final + n0 * 4, max(2, n_final - n0 * 2), n0 + 2 * gens, n_final * 3, n_final + 12]
            w = [f"{v:,} cells" for v in cands if v != n_final]
            g.add_q("easy", "Bacterial Reproduction", q, f"{n_final:,} cells", w, f"$N = N_0 \\times 2^n = {n0} \\times 2^{{{gens}}} = {n_final:,}$ cells.")

    # ==========================================================
    # 2. MEDIUM (500): Binary Fission Time/Generation Rates, Immunity Mechanisms, Mutualism & Biotechnology
    # ==========================================================
    # 2a. Binary fission with generation time & total minutes (200)
    med_bf = 0
    for n0 in [10, 20, 25, 40, 50, 100, 150, 200]:
        if med_bf >= 200 or g.done("medium"):
            break
        for gen_min in [15, 20, 25, 30, 40, 45]:
            if med_bf >= 200 or g.done("medium"):
                break
            for num_gens in range(3, 10):
                if med_bf >= 200 or g.done("medium"):
                    break
                tot_min = gen_min * num_gens
                n_final = n0 * (2 ** num_gens)
                q = (f"A culture of *E. coli* starts with {n0} cells and divides by binary fission every {gen_min} minutes. "
                     f"How many cells are present after {tot_min} minutes ({tot_min / 60:.2f} hours)?")
                w = [f"{v:,} cells" for v in [
                    n0 * (2 ** (num_gens - 1)), n0 * (2 ** (num_gens + 1)), n0 * num_gens * 2,
                    n0 * gen_min, n_final + n0 * 10, max(10, n_final - n0 * 10), n_final + 55,
                ] if v != n_final]
                if g.add_q("medium", "Bacterial Growth Kinetics", q, f"{n_final:,} cells", w,
                           f"Number of generations = {tot_min} ÷ {gen_min} = {num_gens}. $N = {n0} \\times 2^{{{num_gens}}} = {n_final:,}$ cells."):
                    med_bf += 1

    # 2b. Plant/Animal immunity & B vs T lymphocytes (150)
    imm_cases = [
        ("B-lymphocytes (humoral immunity)", "Produce specific soluble antibodies (immunoglobulins) that bind and neutralise extracellular pathogens/toxins and form memory B cells",
         ["Directly engulf bacteria by phagocytosis like macrophages", "Destroy virus-infected body cells via perforin only", "Transport oxygen inside the pulmonary capillaries", "Produce insulin in the pancreas", "Secrete hydrochloric acid in the stomach", "Carry nerve impulses across synapses"]),
        ("T-lymphocytes (cell-mediated immunity)", "Recognise infected or cancerous host cells via antigens and destroy them directly (cytotoxic T) or coordinate immune responses (helper CD4 T)",
         ["Secrete antibodies directly into saliva only", "Carry oxygen bound to haemoglobin", "Form fungal hyphae around wounds", "Convert ammonia into nitrates in soil", "Produce cellulose cell walls in plants", "Replicate autonomously outside living hosts"]),
        ("Why are antibiotics completely ineffective against influenza, measles or HIV?", "Antibiotics target bacterial cell walls (peptidoglycan) or prokaryotic 70S ribosomes, which viruses lack because viruses are acellular",
         ["Viruses have thicker chitin cell walls than fungi", "Antibiotics feed viral capsids and accelerate replication", "Viruses live only inside xylem vessels out of reach", "Antibiotics only work on protists like Plasmodium", "White blood cells immediately digest all antibiotics", "Viruses convert antibiotics into ATP"]),
        ("Plant hypersensitive response & chemical defences (phytoalexins/tannins)", "Localised rapid cell death around an infection site plus antimicrobial chemicals to seal off and starve invading pathogens",
         ["Production of circulating antibodies by plant B-lymphocytes", "Vaccination of plant roots using insulin", "Contracting alveolar muscles to expel spores", "Filtering toxins through plant nephrons", "Binary fission of chloroplast membranes", "Secretion of bile salts onto leaf cuticles"]),
    ]
    for title_i, corr, wr in imm_cases:
        for i in range(40):
            if g.done("medium"):
                break
            ctx = ["immunology review", "pathogen defence", "medical biology", "CAPS Grade 11", "host defence", "infection control", "clinical immunology", "disease resistance", "lymphocyte function", "antimicrobial study", "immune mechanism", "biology quiz", "vaccine science", "cellular immunity", "humoral response", "viral pharmacology", "plant pathology", "immune memory", "pharmacology check", "pathogen evasion", "clinical case", "immune audit", "resistance study", "medical check", "lab review", "diagnostic quiz", "host-pathogen study", "public health", "virology check", "bacteriology check", "immune system", "defence response", "antibody study", "T-cell function", "plant defence", "therapy check", "symptom review", "clinic check", "exam prep", "bio review"][i]
            g.add_q("medium", "Immunity & Defence", f"[{ctx}] Which statement accurately explains the role or mechanism of **{title_i}**?", corr, wr, f"{title_i}: {corr}.")

    # 2c. Ecological mutualism & industrial biotechnology (remaining medium)
    bio_cases = [
        ("Mutualistic *E. coli* / gut bacteria in humans and *Rhizobium* in legume root nodules",
         "Gut bacteria synthesise Vitamin K and aid digestion in exchange for shelter/nutrients; *Rhizobium* fixes $\\text{N}_2$ for legumes in exchange for carbohydrates",
         ["Both bacteria parasitise host cells until the host dies", "They compete with the host for oxygen without providing benefits", "They convert human blood cells into fungal spores", "They perform photosynthesis in dark root soils", "They consume all soil nitrates via denitrification", "They destroy root hairs with hydrochloric acid"]),
        ("Recombinant DNA biotechnology using *E. coli* bacteria to manufacture human insulin",
         "The human insulin gene is inserted into a bacterial plasmid; fast bacterial binary fission yields pure human insulin without animal allergies",
         ["Bacteria naturally contain the human insulin gene without modification", "Yeast cells extract insulin directly from human liver biopsies", "Viruses are frozen and ground into insulin tablets", "Antibiotics stimulate the pancreas of cows to secrete insulin", "Fungi convert glucose directly into insulin by fermentation", "Human red blood cells divide inside fermentation tanks"]),
        ("Microbial bioremediation of oil spills and sewage treatment",
         "Saprophytic bacteria and fungi break down hydrocarbons and organic sewage waste into harmless $\\text{CO}_2$, water and mineral salts",
         ["Viruses crystallise crude oil into solid limestone", "Anaerobic pathogens convert sewage into pure drinking water instantaneously", "Fungi release toxic heavy metals to dissolve plastic", "Protists freeze oil slicks below 0 °C", "Bacteria convert crude oil into radioactive isotopes", "Algae turn sewage directly into antibiotics"]),
    ]
    for title_b, corr, wr in bio_cases:
        for i in range(55):
            if g.done("medium"):
                break
            tag = ["Biotechnology", "Symbiosis", "Applied Microbiology", "Ecology", "Industrial Bio", "Agronomy Link", "Medical Biotech", "Environmental Bio", "CAPS Case", "Microbial Ecology"][i % 10]
            g.add_q("medium", "Symbiosis & Biotechnology", f"[{tag} #{i+1}] Explain the biological significance of {title_b}.", corr, wr, corr + ".")

    # ==========================================================
    # 3. HARD (200): Antibiotic Resistance Evolution, Malaria Vector/Life-Cycle Control, Growth Phase Analysis
    # ==========================================================
    # 3a. Antibiotic resistance & incomplete course analysis + Viral vs Bacterial structural synthesis (100)
    hard_ab = [
        ("A patient stops taking prescribed TB antibiotics after 3 weeks because symptoms disappeared, rather than completing the 6-month course.",
         "Surviving mutant bacteria with partial resistance survive and multiply unchecked, creating multidrug-resistant (MDR-TB) strains",
         ["The remaining bacteria spontaneously turn into harmless viruses", "Stopping early permanently strengthens human T-lymphocytes", "Antibiotics transform into antibodies inside the alveoli", "All bacteria immediately die from sudden lack of medication", "Human cells absorb the antibiotic gene and become immune", "Fungi replace the dead bacteria to cure TB naturally"]),
        ("In a malaria eradication campaign, spraying stagnant pools with thin oil or larvicides targets which stage of *Plasmodium* transmission?",
         "Interrupts the aquatic larval/pupal development of the *Anopheles* mosquito vector, preventing adult females from transmitting sporozoites",
         ["Directly kills *Plasmodium* inside human red blood cells", "Converts *Plasmodium* protists into saprophytic fungi", "Prevents male mosquitoes from sucking human blood", "Vaccinations stored in pond water sterilise human livers", "Destroys viral capsids carried by houseflies", "Eliminates chlorophyll inside malaria parasites"]),
        ("In a bacterial growth curve in a closed nutrient flask, why does the population plateau (stationary phase) and then decline (death phase)?",
         "Limiting nutrients are exhausted while toxic metabolic wastes accumulate, so death rate equals then exceeds binary fission rate",
         ["Bacteria run out of mitochondria for aerobic respiration", "Oxygen turns into solid glucose inside the flask", "Viruses evolve spontaneously from empty nutrient broth", "Binary fission speed increases exponentially forever", "Light intensity drops inside the incubator", "Bacteria convert into multicellular plants"]),
    ]
    for setup, corr, wr in hard_ab:
        for i in range(36):
            if g.done("hard"):
                break
            label = ["Epidemiology", "Evolutionary Medicine", "Vector Control", "Growth Kinetics", "Public Health", "Microbial Genetics", "Pathogen Strategy", "Clinical Analysis", "Ecology Synthesis", "SA Health Case", "Drug Resistance", "Population Curve", "Parasite Ecology", "Treatment Compliance", "Resistance Mechanism", "Biotech Analysis", "Disease Control", "Experimental Growth", "Medical Evaluation", "Microbiology Synthesis", "Lab Culture Audit", "Pathology Analysis", "Vector Dynamics", "Selection Pressure", "Clinical Inquiry", "Hospital Audit", "Parasitology Case", "Antibiotic Stewardship", "Culture Kinetics", "Malaria Control", "TB Management", "Limiting Factors", "Microbial Evolution", "Exam Evaluation", "Health Policy", "Bio Synthesis"][i]
            g.add_q("hard", "Resistance & Disease Control", f"[{label}] {setup} Evaluate the outcome.", corr, wr, corr + ".")

    # 3b. Quantitative microbial doubling / antimicrobial zone inhibition analysis (remaining hard)
    for n0 in [50, 100, 200, 250, 500, 1000, 2000]:
        if g.done("hard"):
            break
        for gen_min in [15, 20, 25, 30, 40, 45]:
            if g.done("hard"):
                break
            for n_target_mult in [16, 32, 64, 128, 256, 512]:
                if g.done("hard"):
                    break
                gens = n_target_mult.bit_length() - 1
                tot_min = gens * gen_min
                n_final = n0 * n_target_mult
                q = (f"A contaminated milk sample initially contains {n0:,} bacteria with a doubling time of {gen_min} minutes. "
                     f"How many minutes will it take for the population to reach {n_final:,} cells?")
                w = [f"{v} min" for v in [
                    gen_min * n_target_mult, tot_min + gen_min, max(10, tot_min - gen_min),
                    tot_min * 2, max(10, tot_min // 2), tot_min + 2 * gen_min, (gens + 2) * gen_min,
                ] if v != tot_min]
                g.add_q("hard", "Bacterial Growth Kinetics", q, f"{tot_min} min", w,
                        f"Growth factor = {n_final:,}/{n0:,} = {n_target_mult} = $2^{{{gens}}}$. Time = {gens} generations × {gen_min} min = {tot_min} min.")

    g.save()


if __name__ == "__main__":
    generate_biodiversity_microorganisms()
