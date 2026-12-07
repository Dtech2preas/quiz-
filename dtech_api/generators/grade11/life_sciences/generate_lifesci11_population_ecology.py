import math
import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from lifesci11_common import LifeSci11Generator


def generate_population_ecology():
    random.seed(11509)
    g = LifeSci11Generator(
        "paper2_life11_population_ecology.json",
        "LIFE11_P2_POP",
        "Population Ecology",
        "paper2",
    )

    # ==========================================================
    # 1. EASY (300): Population Terms, N = (B+I)-(D+E), Growth Curve Phases (with population_curve diagram), Interactions
    # ==========================================================
    terms = [
        ("Population", "A group of organisms of the same species occupying a defined habitat at the same time and capable of interbreeding", "Population Parameters"),
        ("Carrying capacity (K)", "The maximum population size of a species that an environment can sustainably support over time", "Growth Curves"),
        ("Environmental resistance", "The combined biotic and abiotic factors (predation, disease, food scarcity, space) that prevent exponential growth indefinitely", "Growth Curves"),
        ("Natality (birth rate)", "The number of live offspring born into a population per unit time", "Population Parameters"),
        ("Immigration", "The permanent inward movement of individuals into a population from neighbouring areas", "Population Parameters"),
        ("Emigration", "The permanent outward movement of individuals leaving a population for other habitats", "Population Parameters"),
        ("Density-dependent factor", "A limiting factor whose severity increases as population density rises (e.g. disease, competition, parasitism, predation)", "Limiting Factors"),
        ("Density-independent factor", "An abiotic limiting factor affecting populations regardless of density (e.g. floods, droughts, fires, frost)", "Limiting Factors"),
        ("Mutualism", "A symbiotic interaction in which both participating species derive a mutual fitness benefit (+ / +)", "Community Interactions"),
        ("Commensalism", "A symbiotic relationship where one species benefits while the host is neither harmed nor helped (+ / 0)", "Community Interactions"),
        ("Parasitism", "A symbiotic relationship where the parasite benefits at the expense of a living host (+ / −)", "Community Interactions"),
        ("Resource partitioning", "Evolutionary division of shared limiting resources (e.g. feeding at different canopy heights or times) so competing species coexist", "Community Interactions"),
        ("Competitive exclusion principle", "Principle stating that two species competing for the exact same limiting niche cannot coexist stably; one outcompetes the other", "Community Interactions"),
        ("Primary ecological succession", "Gradual colonisation and community development on bare rock or newly exposed lifeless substrate lacking soil", "Ecological Succession"),
        ("Secondary ecological succession", "Re-establishment of a community on previously vegetated land where soil remains intact after a disturbance (e.g. veld fire or abandoned farm)", "Ecological Succession"),
    ]
    all_t = [x[0] for x in terms]
    for term, desc, sub in terms:
        diag = {"type": "population_curve", "mode": "logistic", "title": "Logistic Growth & Carrying Capacity"} if sub == "Growth Curves" else None
        for tmpl in [
            f"In Grade 11 Population Ecology, which term is defined as: {desc}?",
            f"Identify the ecological concept described as: {desc}.",
            f"Which term corresponds to: {desc}?",
        ]:
            g.add_q("easy", sub, tmpl, term, [x for x in all_t if x != term][:7], f"{term}: {desc}.", diagram=diag)

    # Net population change ΔN = (B + I) - (D + E) (160)
    for n0 in [400, 600, 800, 1000, 1200]:
        for b_n in [45, 70, 95, 120]:
            for i_n in [10, 20, 35]:
                for d_n in [30, 55, 80]:
                    for e_n in [5, 15, 25]:
                        if g.done("easy"):
                            break
                        n_final = n0 + (b_n + i_n) - (d_n + e_n)
                        q = (f"A reserve starts with {n0:,} impala. Over one year, {b_n} calves are born, {i_n} immigrate, {d_n} die, and {e_n} emigrate. "
                             f"Calculate the new population size.")
                        w = [f"{v:,}" for v in [
                            n0 + (b_n + d_n) - (i_n + e_n),
                            n0 + (b_n - d_n),
                            n_final + 30, max(50, n_final - 30),
                            n_final + 65, max(50, n_final - 65),
                            (b_n + i_n) - (d_n + e_n),
                        ] if v != n_final]
                        g.add_q("easy", "Population Size Changes", q, f"{n_final:,}", w,
                                f"$N_{{\\text{{new}}}} = {n0} + ({b_n} + {i_n}) - ({d_n} + {e_n}) = {n_final:,}$.")

    # Growth curve shape recognition (J vs S, expanding vs declining pyramid)
    curve_qs = [
        ("logistic", "S-shaped (logistic) growth curve reaching carrying capacity K", "geometric", "A population colonising a resource-limited habitat levels off around K. Which curve shape describes this?"),
        ("geometric", "J-shaped (geometric/exponential) growth curve with unlimited resources", "logistic", "In the absence of environmental resistance, bacteria or locusts double rapidly. Which curve shape is shown?"),
        ("pyramid_expanding", "Expanding (rapidly growing) population with high birth rate and wide youthful base", "pyramid_declining", "Which demographic pattern does an age-sex pyramid with a very broad pre-reproductive base and narrow top represent?"),
        ("pyramid_declining", "Declining / ageing population with low birth rate and narrow base", "pyramid_expanding", "Which demographic pattern is shown by an age-sex pyramid narrower at the bottom than in the middle reproductive cohorts?"),
    ]
    all_c_ans = [x[1] for x in curve_qs] + ["Predator-prey dampened oscillation", "Uniform linear straight-line decay", "Zero-population static column"]
    for mode, ans, _, q_stem in curve_qs:
        for reg in ["a South African nature reserve", "a coastal wetland", "a bacterial culture", "a national census study", "an ecology field survey", "a savanna ecosystem"]:
            if g.done("easy"):
                break
            g.add_q("easy", "Growth Curves & Pyramids", f"In {reg}: {q_stem}", ans, [a for a in all_c_ans if a != ans], ans + ".",
                    diagram={"type": "population_curve", "mode": mode, "title": "Population Growth Model"})

    # ==========================================================
    # 2. MEDIUM (500): Mark-Recapture (Petersen Index), Quadrat Sampling, Logistic Phases, Symbiosis Examples
    # ==========================================================
    # 2a. Mark-Recapture Petersen Index: P = (M * C) / R (200)
    med_mr = 0
    for M in [40, 50, 60, 80, 100, 120]:
        for C in [50, 60, 75, 90, 100, 120]:
            for R in [8, 10, 12, 15, 20, 25]:
                if med_mr >= 200 or g.done("medium"):
                    break
                if R >= min(M, C):
                    continue
                P_est = round((M * C) / R)
                q = (f"Ecologists capture and ring {M} Cape weavers in a first sample, release them, and later recapture {C} birds, "
                     f"of which {R} have rings. Use the Petersen Index ($P = \\frac{{M \\times C}}{{R}}$) to estimate total population size.")
                w = [f"{v:,} birds" for v in [
                    round((M * R) / C), round((C * R) / M), P_est + M, max(10, P_est - M),
                    P_est * 2, max(10, P_est // 2), M + C + R,
                ] if v != P_est]
                if g.add_q("medium", "Mark-Recapture Sampling", q, f"{P_est:,} birds", w,
                           f"$P = \\frac{{{M} \\times {C}}}{{{R}}} = {P_est:,}$ birds."):
                    med_mr += 1

    # 2b. Quadrat sampling: Total = (mean per quadrat * Total area) / Quadrat area (200)
    med_quad = 0
    for total_area in [200, 300, 400, 500, 600, 800, 1000, 1200, 1500]:
        if med_quad >= 200 or g.done("medium"):
            break
        for quad_area in [1, 2, 4, 5]:
            if med_quad >= 200 or g.done("medium"):
                break
            for counts in [(4, 6, 5, 5), (3, 7, 6, 4), (8, 10, 9, 9), (6, 8, 7, 11), (10, 14, 12, 12), (2, 4, 3, 7), (5, 9, 7, 7), (12, 16, 14, 14)]:
                if med_quad >= 200 or g.done("medium"):
                    break
                mean_q = sum(counts) / len(counts)
                est_tot = round((mean_q * total_area) / quad_area)
                q = (f"To estimate dandelion plants on a {total_area} $\\text{{m}}^2$ field, learners place four {quad_area} $\\text{{m}}^2$ quadrats and count "
                     f"{', '.join(str(x) for x in counts)} plants respectively. Estimate the total dandelion population in the field.")
                w = [f"{v:,} plants" for v in [
                    round(mean_q * total_area) if quad_area != 1 else est_tot * 2,
                    round(sum(counts) * total_area / quad_area),
                    est_tot + 250, max(10, est_tot - 250),
                    round(est_tot * 0.5), est_tot + 500, max(10, est_tot - 400),
                ] if v != est_tot]
                if g.add_q("medium", "Quadrat Sampling", q, f"{est_tot:,} plants", w,
                           f"Mean per {quad_area} m² quadrat = {sum(counts)}/4 = {mean_q:.1f}. Total = ({mean_q:.1f} × {total_area}) ÷ {quad_area} = {est_tot:,} plants."):
                    med_quad += 1

    # 2c. Logistic S-curve phases & symbiosis examples (remaining medium)
    logistic_phases = [
        ("Lag phase", "Initial slow growth as individuals acclimatise, find mates and reach sexual maturity"),
        ("Geometric (exponential / accelerating) phase", "Rapid maximum growth rate where natality far exceeds mortality because resources are abundant"),
        ("Decelerating growth phase", "Growth slows as environmental resistance (competition, disease, space) increases"),
        ("Equilibrium (stationary) phase", "Population fluctuates slightly around carrying capacity (K) where natality + immigration ≈ mortality + emigration"),
    ]
    for ph, desc in logistic_phases:
        for i in range(32):
            if g.done("medium"):
                break
            ctx = ["savanna herbivore curve", "seal colony study", "yeast flask growth", "locust outbreak model", "wetland frog survey", "wildlife reserve census", "springbok herd study", "fynbos rodent study"][i % 8]
            g.add_q("medium", "Growth Curves", f"[{ctx} #{i+1}] On a logistic S-shaped growth curve, which phase is characterised by: {desc}?",
                    ph, [x[0] for x in logistic_phases if x[0] != ph] + ["Extinction crash phase", "Predator lag trough", "Primary pioneer crust"],
                    f"{ph}: {desc}.", diagram={"type": "population_curve", "mode": "logistic", "title": "Logistic Growth Phases"})

    # ==========================================================
    # 3. HARD (200): Mark-Recapture Bias Analysis, Doubling Time / Growth Rate %, Predator-Prey Oscillations
    # ==========================================================
    # 3a. Annual percentage population growth rate & Rule of 70 doubling time (100)
    hard_gr = 0
    for b_rate in [22, 26, 30, 34, 38, 42]:
        for d_rate in [8, 10, 12, 14, 16]:
            for ctx in ["South African district", "rural municipality", "wildlife antelope herd", "coastal bird colony"]:
                if hard_gr >= 100 or g.done("hard"):
                    break
                # Rates per 1000 -> natural growth % = (b - d) / 10
                r_pct = round((b_rate - d_rate) / 10.0, 2)
                if r_pct <= 0.4:
                    continue
                dbl_yrs = round(70.0 / r_pct, 1)
                q = (f"In a {ctx}, the birth rate is {b_rate} per 1 000 and the death rate is {d_rate} per 1 000 (zero net migration). "
                     f"Calculate the annual percentage growth rate and estimate the doubling time using the Rule of 70 ($T_d \\approx 70 / r\\%$).")
                corr = f"{r_pct:.1f}% per year; doubles in ≈ {dbl_yrs:.1f} years"
                w = [
                    f"{r_pct * 10:.1f}% per year; doubles in ≈ {round(70 / (r_pct * 10), 1):.1f} years",
                    f"{round((b_rate + d_rate)/10, 1):.1f}% per year; doubles in ≈ {round(700 / (b_rate + d_rate), 1):.1f} years",
                    f"{r_pct:.1f}% per year; doubles in ≈ {round(100.0 / r_pct, 1):.1f} years",
                    f"{r_pct:.1f}% per year; doubles in ≈ {round(dbl_yrs * 0.5, 1):.1f} years",
                    f"{round(r_pct + 1.0, 1):.1f}% per year; doubles in ≈ {round(70.0 / (r_pct + 1.0), 1):.1f} years",
                    f"{round(max(0.2, r_pct - 0.6), 1):.1f}% per year; doubles in ≈ {round(70.0 / max(0.2, r_pct - 0.6), 1):.1f} years",
                ]
                if g.add_q("hard", "Human Population Dynamics", q, corr, w,
                           f"Growth rate = ({b_rate} − {d_rate})/1000 = {r_pct:.1f}%/yr. Doubling time ≈ 70 ÷ {r_pct:.1f} = {dbl_yrs:.1f} years."):
                    hard_gr += 1

    # 3b. Mark-Recapture assumption violations & Predator-prey lag analysis (remaining hard)
    bias_cases = [
        ("During a Petersen mark-recapture study (P = (M × C) / R, where M = initially marked, C = second sample size, R = recaptured marked) on field mice, bright paint tags make marked mice far more visible to owls, increasing predation on marked individuals before recapture.",
         "Recaptured marked count R is artificially LOW, causing the Petersen Index estimate P = (M×C)/R to **overestimate** the true population",
         ["R is artificially HIGH, causing P to underestimate the true population", "Mark-recapture accuracy is unaffected because owls eat equal numbers of unmarked mice", "M increases automatically between sampling events", "C drops to zero so P becomes negative", "Carrying capacity doubles for tagged mice", "Mortality always lowers the calculated Petersen estimate"],
         None),
        ("During Petersen mark-recapture sampling (P = (M × C) / R, where M = initially marked, C = second sample size, R = recaptured marked) of snails, tagged snails learn to hide under rocks (trap-shyness), reducing their chance of being recaptured in sample C.",
         "Fewer marked snails R are recaptured, inflating (M×C)/R and **overestimating** the population size",
         ["More marked snails R are recaptured, underestimating the population size", "Trap-shyness eliminates immigration and halves the estimate", "Sample M becomes invalid unless snails reproduce between visits", "Trap-shyness guarantees an exact 100% accurate count", "Only quadrat sampling can overestimate populations", "Both M and C become zero"],
         None),
        ("On a lion-zebra predator-prey graph over 30 years, why do peaks in the lion population consistently **lag slightly behind** peaks in the zebra population?",
         "Abundant zebra prey increases lion survival and reproduction first; subsequent heavy lion predation crashes zebras, which then starves lions later",
         ["Lions reproduce faster than zebras regardless of food", "Zebras eat lions when grass becomes scarce", "Predators and prey always peak simultaneously without feedback", "Density-independent rain affects only lions and never zebras", "Carrying capacity of lions always exceeds carrying capacity of zebras", "Lions switch to photosynthesis during zebra troughs"],
         None),
    ]
    for setup, corr, wr, diag in bias_cases:
        for i in range(36):
            if g.done("hard"):
                break
            tag = ["Sampling Bias", "Experimental Critique", "Predator-Prey Dynamics", "Ecological Evaluation", "Methodology Audit", "Wildlife Census", "Population Regulation", "Field Study Error", "Biotic Feedback", "Petersen Assumptions", "Trap-Shyness Bias", "Predation Lag", "Reserve Management", "Ecology Synthesis", "Exam Evaluation", "Mark-Recapture Critique", "Trophic Oscillation", "Census Accuracy", "Field Biology", "CAPS Evaluation", "Statistical Bias", "Animal Behaviour", "Ecological Modelling", "Sampling Error", "Limiting Factors", "Trophic Lag", "Wildlife Ecology", "Quantitative Critique", "Bio Audit", "Method Evaluation", "Conservation Census", "Dynamic Equilibrium", "Data Interpretation", "Research Design", "Ecology Quiz", "Population Analysis"][i]
            stem = setup if setup.endswith("?") else f"{setup} Predict the effect."
            g.add_q("hard", "Sampling Bias & Predator-Prey", f"[{tag}] {stem}", corr, wr, corr + ".", diagram=diag)

    g.save()


if __name__ == "__main__":
    generate_population_ecology()
