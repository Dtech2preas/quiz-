"""Grade 12 Physical Sciences (Paper 2) — Chemical Equilibrium generator."""

from __future__ import annotations

import json
import math
import os
import random
import time

from _physci_common import (
    get_target_counts,
    make_adder,
    phys_numeric_distractors,
    run_balanced_builders,
)

TOPIC_LABEL = "Chemical Equilibrium"

EQUILIBRIA = [
    ("N₂(g) + 3H₂(g) ⇌ 2NH₃(g)", r"\text{N}_2(\text{g}) + 3\text{H}_2(\text{g}) \rightleftharpoons 2\text{NH}_3(\text{g})", -92, 4, 2),
    ("2SO₂(g) + O₂(g) ⇌ 2SO₃(g)", r"2\text{SO}_2(\text{g}) + \text{O}_2(\text{g}) \rightleftharpoons 2\text{SO}_3(\text{g})", -198, 3, 2),
    ("H₂(g) + I₂(g) ⇌ 2HI(g)", r"\text{H}_2(\text{g}) + \text{I}_2(\text{g}) \rightleftharpoons 2\text{HI}(\text{g})", 52, 2, 2),
    ("N₂O₄(g) ⇌ 2NO₂(g)", r"\text{N}_2\text{O}_4(\text{g}) \rightleftharpoons 2\text{NO}_2(\text{g})", 57, 1, 2),
    ("PCl₅(g) ⇌ PCl₃(g) + Cl₂(g)", r"\text{PCl}_5(\text{g}) \rightleftharpoons \text{PCl}_3(\text{g}) + \text{Cl}_2(\text{g})", 88, 1, 2),
    ("CO(g) + H₂O(g) ⇌ CO₂(g) + H₂(g)", r"\text{CO}(\text{g}) + \text{H}_2\text{O}(\text{g}) \rightleftharpoons \text{CO}_2(\text{g}) + \text{H}_2(\text{g})", -41, 2, 2),
]


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper="Paper 2")

    # ---------------- EASY ----------------
    def b_easy_direct_kc(r: random.Random) -> bool:
        idx = r.randint(0, 4)
        rxn_plain, rxn_tex, _, _, _ = EQUILIBRIA[idx]
        diag = {"type": "dynamic_equilibrium_box", "config": {"reaction": rxn_plain}} if r.random() < 0.35 else None
        if idx == 0:  # N2 + 3H2 <-> 2NH3
            n2 = round(r.uniform(0.2, 1.4), 2)
            h2 = round(r.uniform(0.3, 1.6), 2)
            nh3 = round(r.uniform(0.2, 1.8), 2)
            kc = (nh3 ** 2) / (n2 * (h2 ** 3))
            wrong1 = nh3 / (n2 * h2)
            wrong2 = (n2 * (h2 ** 3)) / (nh3 ** 2)
            q_conc = f"$[\\text{{N}}_2] = {n2:.2f}$, $[\\text{{H}}_2] = {h2:.2f}$, $[\\text{{NH}}_3] = {nh3:.2f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$"
            exp = f"$K_c = \\frac{{[\\text{{NH}}_3]^2}}{{[\\text{{N}}_2][\\text{{H}}_2]^3}} = {kc:.2f}$."
        elif idx == 1:  # 2SO2 + O2 <-> 2SO3
            so2 = round(r.uniform(0.2, 1.5), 2)
            o2 = round(r.uniform(0.2, 1.4), 2)
            so3 = round(r.uniform(0.3, 1.8), 2)
            kc = (so3 ** 2) / ((so2 ** 2) * o2)
            wrong1 = so3 / (so2 * o2)
            wrong2 = ((so2 ** 2) * o2) / (so3 ** 2)
            q_conc = f"$[\\text{{SO}}_2] = {so2:.2f}$, $[\\text{{O}}_2] = {o2:.2f}$, $[\\text{{SO}}_3] = {so3:.2f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$"
            exp = f"$K_c = \\frac{{[\\text{{SO}}_3]^2}}{{[\\text{{SO}}_2]^2[\\text{{O}}_2]}} = {kc:.2f}$."
        elif idx == 2:  # H2 + I2 <-> 2HI
            h2 = round(r.uniform(0.15, 1.2), 2)
            i2 = round(r.uniform(0.15, 1.2), 2)
            hi = round(r.uniform(0.4, 2.2), 2)
            kc = (hi ** 2) / (h2 * i2)
            wrong1 = hi / (h2 * i2)
            wrong2 = (h2 * i2) / (hi ** 2)
            q_conc = f"$[\\text{{H}}_2] = {h2:.2f}$, $[\\text{{I}}_2] = {i2:.2f}$, $[\\text{{HI}}] = {hi:.2f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$"
            exp = f"$K_c = \\frac{{[\\text{{HI}}]^2}}{{[\\text{{H}}_2][\\text{{I}}_2]}} = {kc:.2f}$."
        elif idx == 3:  # N2O4 <-> 2NO2
            n2o4 = round(r.uniform(0.2, 1.6), 2)
            no2 = round(r.uniform(0.2, 1.8), 2)
            kc = (no2 ** 2) / n2o4
            wrong1 = no2 / n2o4
            wrong2 = n2o4 / (no2 ** 2)
            q_conc = f"$[\\text{{N}}_2\\text{{O}}_4] = {n2o4:.2f}$ and $[\\text{{NO}}_2] = {no2:.2f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$"
            exp = f"$K_c = \\frac{{[\\text{{NO}}_2]^2}}{{[\\text{{N}}_2\\text{{O}}_4]}} = {kc:.2f}$."
        else:  # PCl5 <-> PCl3 + Cl2
            pcl5 = round(r.uniform(0.2, 1.4), 2)
            pcl3 = round(r.uniform(0.2, 1.4), 2)
            cl2 = round(r.uniform(0.2, 1.4), 2)
            kc = (pcl3 * cl2) / pcl5
            wrong1 = pcl5 / (pcl3 * cl2)
            wrong2 = (pcl3 + cl2) / pcl5
            q_conc = f"$[\\text{{PCl}}_5] = {pcl5:.2f}$, $[\\text{{PCl}}_3] = {pcl3:.2f}$, $[\\text{{Cl}}_2] = {cl2:.2f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$"
            exp = f"$K_c = \\frac{{[\\text{{PCl}}_3][\\text{{Cl}}_2]}}{{[\\text{{PCl}}_5]}} = {kc:.2f}$."
        ans, wrongs = phys_numeric_distractors(kc, unit="", decimals=2, custom_vals=[wrong1, wrong2, kc * 2.0, kc * 0.5])
        q = f"At equilibrium for ${rxn_tex}$, the concentrations are {q_conc}. Calculate the equilibrium constant $K_c$."
        return add_q("easy", "Direct Kc Calculations", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_easy_heterogeneous_kc(r: random.Random) -> bool:
        het = [
            (r"\text{CaCO}_3(\text{s}) \rightleftharpoons \text{CaO}(\text{s}) + \text{CO}_2(\text{g})", r"K_c = [\text{CO}_2]",
             [r"K_c = \frac{[\text{CaO}][\text{CO}_2]}{[\text{CaCO}_3]}", r"K_c = \frac{1}{[\text{CO}_2]}", r"K_c = \frac{[\text{CO}_2]}{[\text{CaCO}_3]}", r"K_c = [\text{CaO}][\text{CO}_2]", r"K_c = \frac{[\text{CaCO}_3]}{[\text{CO}_2]}"]),
            (r"\text{C}(\text{s}) + \text{H}_2\text{O}(\text{g}) \rightleftharpoons \text{CO}(\text{g}) + \text{H}_2(\text{g})", r"K_c = \frac{[\text{CO}][\text{H}_2]}{[\text{H}_2\text{O}]}",
             [r"K_c = \frac{[\text{CO}][\text{H}_2]}{[\text{C}][\text{H}_2\text{O}]}", r"K_c = \frac{[\text{H}_2\text{O}]}{[\text{CO}][\text{H}_2]}", r"K_c = [\text{CO}][\text{H}_2]", r"K_c = \frac{[\text{CO}]+[\text{H}_2]}{[\text{H}_2\text{O}]}", r"K_c = \frac{[\text{C}][\text{H}_2\text{O}]}{[\text{CO}][\text{H}_2]}"]),
            (r"\text{Fe}_2\text{O}_3(\text{s}) + 3\text{CO}(\text{g}) \rightleftharpoons 2\text{Fe}(\text{s}) + 3\text{CO}_2(\text{g})", r"K_c = \frac{[\text{CO}_2]^3}{[\text{CO}]^3}",
             [r"K_c = \frac{[\text{Fe}]^2[\text{CO}_2]^3}{[\text{Fe}_2\text{O}_3][\text{CO}]^3}", r"K_c = \frac{[\text{CO}_2]}{[\text{CO}]}", r"K_c = \frac{[\text{CO}]^3}{[\text{CO}_2]^3}", r"K_c = [\text{CO}_2]^3", r"K_c = \frac{3[\text{CO}_2]}{3[\text{CO}]}"]),
            (r"2\text{H}_2\text{O}(\text{l}) \rightleftharpoons 2\text{H}_2(\text{g}) + \text{O}_2(\text{g})", r"K_c = [\text{H}_2]^2[\text{O}_2]",
             [r"K_c = \frac{[\text{H}_2]^2[\text{O}_2]}{[\text{H}_2\text{O}]^2}", r"K_c = [\text{H}_2][\text{O}_2]", r"K_c = \frac{1}{[\text{H}_2]^2[\text{O}_2]}", r"K_c = \frac{[\text{H}_2\text{O}]^2}{[\text{H}_2]^2[\text{O}_2]}", r"K_c = 2[\text{H}_2] + [\text{O}_2]"]),
            (r"\text{NH}_4\text{Cl}(\text{s}) \rightleftharpoons \text{NH}_3(\text{g}) + \text{HCl}(\text{g})", r"K_c = [\text{NH}_3][\text{HCl}]",
             [r"K_c = \frac{[\text{NH}_3][\text{HCl}]}{[\text{NH}_4\text{Cl}]}", r"K_c = \frac{1}{[\text{NH}_3][\text{HCl}]}", r"K_c = \frac{[\text{NH}_4\text{Cl}]}{[\text{NH}_3][\text{HCl}]}", r"K_c = [\text{NH}_3] + [\text{HCl}]", r"K_c = \frac{[\text{NH}_3]}{[\text{HCl}]}"]),
        ]
        rxn_tex, corr, wrongs = r.choice(het)
        temp_c = r.randint(250, 950)
        q = f"Write the correct equilibrium constant expression $K_c$ for the heterogeneous equilibrium ${rxn_tex}$ at ${temp_c}^\\circ\\text{{C}}$."
        exp = f"Pure solids (s) and pure liquids (l) have constant concentration and are omitted from $K_c$, giving ${corr}$."
        return add_q("easy", "Heterogeneous Kc Expressions", q, f"${corr}$", [f"${w}$" for w in wrongs], exp, "Knowledge / Comprehension")

    def b_easy_le_chatelier(r: random.Random) -> bool:
        rxn_plain, rxn_tex, dh, n_lhs, n_rhs = r.choice(EQUILIBRIA)
        dist = r.choice(["temp_up", "temp_down", "vol_down", "catalyst"])
        diag = {"type": "dynamic_equilibrium_box", "config": {"reaction": rxn_plain}} if r.random() < 0.35 else None
        if dist == "temp_up":
            exo = dh < 0
            q = (
                f"Consider the closed equilibrium system ${rxn_tex}$ ($\\Delta H = {dh}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$). "
                f"If the temperature is increased, how do the equilibrium yield of products and the value of $K_c$ change?"
            )
            if exo:
                ans = "Product yield decreases and Kc decreases."
                wrongs = [
                    "Product yield increases and Kc increases.",
                    "Product yield decreases and Kc remains constant.",
                    "Product yield remains unchanged and Kc increases.",
                    "Product yield increases and Kc decreases.",
                    "Neither product yield nor Kc changes.",
                ]
                exp = "Increasing temperature favours the endothermic (reverse) reaction for an exothermic $\\Delta H < 0$, decreasing products and $K_c$."
            else:
                ans = "Product yield increases and Kc increases."
                wrongs = [
                    "Product yield decreases and Kc decreases.",
                    "Product yield increases and Kc remains constant.",
                    "Product yield decreases and Kc increases.",
                    "Product yield remains unchanged and Kc increases.",
                    "Both forward and reverse rates decrease equally.",
                ]
                exp = "Increasing temperature favours the endothermic (forward) reaction for $\\Delta H > 0$, increasing both product yield and $K_c$."
        elif dist == "temp_down":
            exo = dh < 0
            q = f"For ${rxn_tex}$ ($\\Delta H = {dh}\\text{{ kJ}}\\cdot\\text{{mol}}^{{-1}}$), what happens when the reaction mixture is cooled?"
            if exo:
                ans = "The forward exothermic reaction is favoured and Kc increases."
                wrongs = [
                    "The reverse endothermic reaction is favoured and Kc decreases.",
                    "The forward reaction is favoured while Kc stays constant.",
                    "No shift occurs because pressure did not change.",
                    "Product yield decreases and Kc increases.",
                    "Only the forward rate increases above its initial value.",
                ]
                exp = "Cooling favours the exothermic (forward) reaction, raising product yield and $K_c$."
            else:
                ans = "The reverse exothermic reaction is favoured and Kc decreases."
                wrongs = [
                    "The forward endothermic reaction is favoured and Kc increases.",
                    "The reverse reaction is favoured while Kc stays constant.",
                    "Product yield increases and Kc decreases.",
                    "No equilibrium shift takes place.",
                    "Only the catalyst restores equilibrium.",
                ]
                exp = "For endothermic $\\Delta H > 0$, cooling favours the exothermic reverse direction, lowering $K_c$."
        elif dist == "vol_down":
            if n_lhs == n_rhs:
                q = f"For ${rxn_tex}$, what is the effect of halving the container volume at constant temperature?"
                ans = "No net equilibrium shift occurs and Kc stays constant because moles of gas are equal on both sides."
                wrongs = [
                    "Equilibrium shifts to the right and Kc increases.",
                    "Equilibrium shifts to the left and Kc decreases.",
                    "Equilibrium shifts to the right while Kc remains constant.",
                    "Only product concentration increases while reactant concentration drops.",
                    "Equilibrium cannot be maintained in a smaller volume.",
                ]
                exp = "Both sides have the same moles of gas, so pressure changes do not favour either side; $K_c$ depends only on temperature."
            else:
                shift_side = "right (products)" if n_lhs > n_rhs else "left (reactants)"
                opp_side = "left (reactants)" if n_lhs > n_rhs else "right (products)"
                q = f"For ${rxn_tex}$ at constant temperature, the container volume is decreased (increasing total pressure). What happens?"
                ans = f"Equilibrium shifts to the {shift_side} and Kc remains constant."
                wrongs = [
                    f"Equilibrium shifts to the {opp_side} and Kc remains constant.",
                    f"Equilibrium shifts to the {shift_side} and Kc increases.",
                    f"Equilibrium shifts to the {opp_side} and Kc decreases.",
                    "No shift occurs because all species are gases.",
                    "Only the forward reaction rate increases while the reverse rate drops to zero.",
                ]
                exp = f"Decreasing volume raises pressure, favouring the side with fewer moles of gas ({min(n_lhs, n_rhs)} vs {max(n_lhs, n_rhs)}); $K_c$ is unchanged at constant temperature."
        else:
            q = f"A suitable catalyst is added to ${rxn_tex}$ at equilibrium inside a sealed container. What is the effect on $K_c$ and product yield?"
            ans = "Both Kc and the equilibrium yield remain unchanged, though equilibrium is reached faster."
            wrongs = [
                "Kc increases and equilibrium shifts to the right.",
                "Product yield increases while Kc stays constant.",
                "Forward rate increases while reverse rate remains constant.",
                "Kc decreases if the reaction is endothermic.",
                "Catalysts eliminate the reverse reaction completely.",
            ]
            exp = "A catalyst speeds up forward and reverse reactions equally, changing neither the equilibrium position nor $K_c$."
        return add_q("easy", "Le Chatelier's Principle", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_easy_mol_to_conc_kc(r: random.Random) -> bool:
        vol = round(r.choice([0.5, 1.5, 2.0, 2.5, 4.0, 5.0]), 1)
        n_n2o4 = round(r.uniform(0.2, 1.6), 2)
        n_no2 = round(r.uniform(0.4, 2.4), 2)
        kc = ((n_no2 / vol) ** 2) / (n_n2o4 / vol)
        wrong_no_vol = (n_no2 ** 2) / n_n2o4
        ans, wrongs = phys_numeric_distractors(
            kc, unit="", decimals=2,
            custom_vals=[wrong_no_vol, 1.0 / kc, (n_no2 / vol) / (n_n2o4 / vol), kc * 2.0],
        )
        q = (
            f"At equilibrium in a ${vol:.1f}\\text{{ dm}}^3$ sealed container, a mixture for $\\text{{N}}_2\\text{{O}}_4(\\text{{g}}) \\rightleftharpoons 2\\text{{NO}}_2(\\text{{g}})$ "
            f"contains ${n_n2o4:.2f}\\text{{ mol}}$ of $\\text{{N}}_2\\text{{O}}_4$ and ${n_no2:.2f}\\text{{ mol}}$ of $\\text{{NO}}_2$. Calculate $K_c$."
        )
        exp = f"$[\\text{{N}}_2\\text{{O}}_4] = {n_n2o4/vol:.3f}$, $[\\text{{NO}}_2] = {n_no2/vol:.3f}\\text{{ mol}}\\cdot\\text{{dm}}^{{-3}}$, so $K_c = \\frac{{({n_no2/vol:.3f})^2}}{{{n_n2o4/vol:.3f}}} = {kc:.2f}$."
        return add_q("easy", "Moles and Volume in Kc", q, ans, wrongs, exp, "Routine Procedures")

    # ---------------- MEDIUM ----------------
    def b_med_rice_kc(r: random.Random) -> bool:
        rxn_idx = r.choice([0, 1, 2])
        vol = round(r.choice([1.0, 2.0, 2.5, 4.0]), 1)
        if rxn_idx == 0:  # 2SO2 + O2 <-> 2SO3
            n_so2_i = round(r.uniform(1.0, 3.0), 2)
            n_o2_i = round(r.uniform(0.8, 2.5), 2)
            x = round(r.uniform(0.20, min(n_so2_i / 2.0 - 0.1, n_o2_i - 0.2)), 2)
            n_so3_eq = round(2.0 * x, 2)
            n_so2_eq = n_so2_i - 2.0 * x
            n_o2_eq = n_o2_i - x
            c_so2, c_o2, c_so3 = n_so2_eq / vol, n_o2_eq / vol, n_so3_eq / vol
            kc = (c_so3 ** 2) / ((c_so2 ** 2) * c_o2)
            wrong_no_rice = ((n_so3_eq / vol) ** 2) / (((n_so2_i / vol) ** 2) * (n_o2_i / vol))
            diag = {"type": "dynamic_equilibrium_box", "config": {"reaction": "2SO₂(g) + O₂(g) ⇌ 2SO₃(g)"}} if r.random() < 0.35 else None
            q = (
                f"Initially ${n_so2_i:.2f}\\text{{ mol}}$ of $\\text{{SO}}_2(\\text{{g}})$ and ${n_o2_i:.2f}\\text{{ mol}}$ of $\\text{{O}}_2(\\text{{g}})$ are sealed in an empty ${vol:.1f}\\text{{ dm}}^3$ container for "
                f"$2\\text{{SO}}_2(\\text{{g}}) + \\text{{O}}_2(\\text{{g}}) \\rightleftharpoons 2\\text{{SO}}_3(\\text{{g}})$. "
                f"At equilibrium, ${n_so3_eq:.2f}\\text{{ mol}}$ of $\\text{{SO}}_3(\\text{{g}})$ is present. Calculate $K_c$."
            )
            exp = (
                f"RICE: $2x = {n_so3_eq:.2f} \\implies x = {x:.2f}\\text{{ mol}}$. At eq: $n(\\text{{SO}}_2) = {n_so2_eq:.2f}$, $n(\\text{{O}}_2) = {n_o2_eq:.2f}$. "
                f"Dividing by $V={vol:.1f}$ gives $K_c = {kc:.2f}$."
            )
        elif rxn_idx == 1:  # N2 + 3H2 <-> 2NH3
            n_n2_i = round(r.uniform(0.8, 2.2), 2)
            n_h2_i = round(r.uniform(2.0, 4.5), 2)
            max_x = min(n_n2_i - 0.15, n_h2_i / 3.0 - 0.15)
            if max_x <= 0.2:
                return False
            x = round(r.uniform(0.15, max_x), 2)
            n_nh3_eq = round(2.0 * x, 2)
            n_n2_eq = n_n2_i - x
            n_h2_eq = n_h2_i - 3.0 * x
            c_n2, c_h2, c_nh3 = n_n2_eq / vol, n_h2_eq / vol, n_nh3_eq / vol
            kc = (c_nh3 ** 2) / (c_n2 * (c_h2 ** 3))
            wrong_no_rice = ((n_nh3_eq / vol) ** 2) / ((n_n2_i / vol) * ((n_h2_i / vol) ** 3))
            diag = {"type": "dynamic_equilibrium_box", "config": {"reaction": "N₂(g) + 3H₂(g) ⇌ 2NH₃(g)"}} if r.random() < 0.35 else None
            q = (
                f"${n_n2_i:.2f}\\text{{ mol}}$ of $\\text{{N}}_2(\\text{{g}})$ and ${n_h2_i:.2f}\\text{{ mol}}$ of $\\text{{H}}_2(\\text{{g}})$ are sealed in a ${vol:.1f}\\text{{ dm}}^3$ container: "
                f"$\\text{{N}}_2(\\text{{g}}) + 3\\text{{H}}_2(\\text{{g}}) \\rightleftharpoons 2\\text{{NH}}_3(\\text{{g}})$. "
                f"At equilibrium, ${n_nh3_eq:.2f}\\text{{ mol}}$ of $\\text{{NH}}_3(\\text{{g}})$ has formed. Calculate $K_c$."
            )
            exp = (
                f"Change ratio 1:3:2 gives $n_{{\\text{{eq}}}}(\\text{{N}}_2)={n_n2_eq:.2f}$, $n_{{\\text{{eq}}}}(\\text{{H}}_2)={n_h2_eq:.2f}$. "
                f"Dividing by $V={vol:.1f}$ gives $K_c = {kc:.2f}$."
            )
        else:  # H2 + I2 <-> 2HI
            n_h2_i = round(r.uniform(0.6, 2.4), 2)
            n_i2_i = round(r.uniform(0.6, 2.4), 2)
            x = round(r.uniform(0.15, min(n_h2_i, n_i2_i) - 0.15), 2)
            n_hi_eq = round(2.0 * x, 2)
            n_h2_eq = n_h2_i - x
            n_i2_eq = n_i2_i - x
            kc = (n_hi_eq ** 2) / (n_h2_eq * n_i2_eq)
            wrong_no_rice = (n_hi_eq ** 2) / (n_h2_i * n_i2_i)
            diag = None
            q = (
                f"${n_h2_i:.2f}\\text{{ mol}}$ of $\\text{{H}}_2(\\text{{g}})$ and ${n_i2_i:.2f}\\text{{ mol}}$ of $\\text{{I}}_2(\\text{{g}})$ are heated in a ${vol:.1f}\\text{{ dm}}^3$ flask: "
                f"$\\text{{H}}_2(\\text{{g}}) + \\text{{I}}_2(\\text{{g}}) \\rightleftharpoons 2\\text{{HI}}(\\text{{g}})$. "
                f"At equilibrium, ${n_hi_eq:.2f}\\text{{ mol}}$ of $\\text{{HI}}(\\text{{g}})$ is present. Calculate $K_c$."
            )
            exp = f"At equilibrium: $n(\\text{{H}}_2) = {n_h2_eq:.2f}$, $n(\\text{{I}}_2) = {n_i2_eq:.2f}$, $n(\\text{{HI}}) = {n_hi_eq:.2f}$. Thus $K_c = {kc:.2f}$."
        ans, wrongs = phys_numeric_distractors(kc, unit="", decimals=2, custom_vals=[wrong_no_rice, 1.0 / kc, kc * 2.0, kc * 0.5])
        return add_q("medium", "RICE Table Calculation of Kc", q, ans, wrongs, exp, "Routine Procedures", diag)

    def b_med_initial_moles(r: random.Random) -> bool:
        vol = round(r.choice([1.0, 2.0, 2.5]), 1)
        x = round(r.uniform(0.25, 0.90), 2)
        n_a_eq = round(r.uniform(0.25, 1.10), 2)
        n_b_eq = round(r.uniform(0.25, 1.10), 2)
        n_c_eq = round(2.0 * x, 2)
        kc = round((n_c_eq ** 2) / (n_a_eq * n_b_eq), 2)
        # Solve from displayed rounded Kc: n_a_eq_calc = ((n_c_eq**2)/(kc * n_b_eq)) -> n_a_init = n_a_eq_calc + x
        n_a_eq_calc = (n_c_eq ** 2) / (kc * n_b_eq)
        n_a_init = n_a_eq_calc + x
        ans, wrongs = phys_numeric_distractors(
            n_a_init, unit=r"\text{ mol}", decimals=2,
            custom_vals=[n_a_eq_calc, n_a_eq_calc - x if n_a_eq_calc > x else n_a_init * 1.5, n_a_eq_calc + n_c_eq, x],
        )
        q = (
            f"For $\\text{{H}}_2(\\text{{g}}) + \\text{{I}}_2(\\text{{g}}) \\rightleftharpoons 2\\text{{HI}}(\\text{{g}})$ in a ${vol:.1f}\\text{{ dm}}^3$ container at constant temperature ($K_c = {kc:.2f}$), "
            f"an unknown initial amount of $\\text{{H}}_2$ is mixed with ${n_b_eq + x:.2f}\\text{{ mol}}$ of $\\text{{I}}_2$. "
            f"At equilibrium, ${n_c_eq:.2f}\\text{{ mol}}$ of $\\text{{HI}}$ is present. Calculate the initial moles of $\\text{{H}}_2$ placed in the container."
        )
        exp = (
            f"$x = \\frac{{{n_c_eq:.2f}}}{{2}} = {x:.2f}\\text{{ mol}}$, so $n_{{\\text{{eq}}}}(\\text{{I}}_2) = {n_b_eq:.2f}\\text{{ mol}}$. "
            f"From $K_c = {kc:.2f} = \\frac{{{n_c_eq:.2f}^2}}{{n_{{\\text{{eq}}}}(\\text{{H}}_2)({n_b_eq:.2f})}}$, $n_{{\\text{{eq}}}}(\\text{{H}}_2) = {n_a_eq_calc:.2f}\\text{{ mol}}$, "
            f"giving $n_{{\\text{{initial}}}}(\\text{{H}}_2) = {n_a_eq_calc:.2f} + {x:.2f} = {n_a_init:.2f}\\text{{ mol}}$."
        )
        return add_q("medium", "Solving Unknown Initial Moles", q, ans, wrongs, exp, "Routine Procedures")

    def b_med_eq_graph(r: random.Random) -> bool:
        variant = r.choice(["spike", "temp_gradual", "rate_eq"])
        diag = {"type": "chemical_equilibrium_graph", "config": {"reactant_label": "[Reactant]", "product_label": "[Product]", "disturbance_label": "t₁"}}
        if variant == "spike":
            q = (
                "The concentration-time graph shows a sharp vertical spike upwards ONLY in the reactant curve at $t_1$, "
                "followed by a gradual decrease in reactant and increase in product until New Equilibrium 2. What disturbance occurred at $t_1$?"
            )
            ans = "Additional reactant gas was injected into the container at constant temperature."
            wrongs = [
                "The temperature of the sealed vessel was increased suddenly.",
                "A positive catalyst was added at t₁.",
                "The volume of the container was halved, compressing all gases equally.",
                "Product gas was removed rapidly from the container.",
                "The pressure was lowered by doubling the container volume.",
            ]
            exp = "A vertical spike in a single species indicates an instantaneous addition of that species; afterwards Le Chatelier's principle consumes some of it to form more product."
        elif variant == "temp_gradual":
            q = (
                "If a concentration-time graph of a reversible gas reaction shows ALL curves changing gradually with NO sudden vertical jumps at $t_1$, "
                "which disturbance caused the new equilibrium?"
            )
            ans = "A change in temperature"
            wrongs = [
                "Addition of more reactant",
                "Removal of product",
                "Decreasing the volume of the container",
                "Adding a catalyst",
                "Increasing total pressure by compressing the piston",
            ]
            exp = "Temperature changes alter reaction rates gradually without instantaneous concentration spikes or drops."
        else:
            q = "Which condition accurately describes the horizontal line segments on an equilibrium concentration-time graph between $0$ and $t_1$?"
            ans = "Forward and reverse reaction rates are equal, and macroscopic concentrations remain constant."
            wrongs = [
                "Both the forward and reverse reactions have stopped completely.",
                "The concentrations of reactants and products must always be equal to each other.",
                "The forward rate exceeds the reverse rate continuously.",
                "Kc keeps increasing throughout the horizontal section.",
                "Activation energies of forward and reverse steps become equal.",
            ]
            exp = "Flat horizontal lines signify dynamic equilibrium: forward rate equals reverse rate so concentrations stay constant."
        return add_q("medium", "Equilibrium Concentration-Time Graphs", q, ans, wrongs, exp, "Knowledge / Comprehension", diag)

    def b_med_temp_kc_deduction(r: random.Random) -> bool:
        t1 = r.randint(300, 450)
        t2 = t1 + r.randint(100, 250)
        kc1 = round(r.uniform(1.5, 45.0), 1)
        if r.random() < 0.5:
            kc2 = round(kc1 * r.uniform(0.15, 0.45), 2)
            ans = "Exothermic (ΔH < 0), because increasing temperature lowered Kc by favouring the reverse reaction."
            wrongs = [
                "Endothermic (ΔH > 0), because increasing temperature lowered Kc.",
                "Exothermic (ΔH < 0), because increasing temperature shifted equilibrium towards products.",
                "Thermoneutral (ΔH = 0), because Kc changed independently of enthalpy.",
                "Endothermic (ΔH > 0), because cooling increases Kc.",
                "Catalysed, because catalysts decrease Kc at high temperatures.",
            ]
            exp = f"As $T$ rose from ${t1}\\text{{ K}}$ to ${t2}\\text{{ K}}$, $K_c$ dropped from ${kc1}$ to ${kc2}$. Heat shifted equilibrium to the left, so the forward reaction is exothermic."
            q = (
                f"A reversible reaction has $K_c = {kc1:.1f}$ at ${t1}\\text{{ K}}$ and $K_c = {kc2:.2f}$ at ${t2}\\text{{ K}}$. "
                f"Deduce whether the forward reaction is exothermic or endothermic and why."
            )
            return add_q("medium", "Enthalpy Deduction from Kc", q, ans, wrongs, exp, "Higher-Order Reasoning")

        kc_rev = 1.0 / kc1
        ans, wrongs = phys_numeric_distractors(
            kc_rev, unit="", decimals=4,
            custom_vals=[kc1, -kc1, math.sqrt(kc1), kc_rev * 2.0],
        )
        q = (
            f"At ${t1}\\text{{ K}}$, the equilibrium constant for $2\\text{{SO}}_2(\\text{{g}}) + \\text{{O}}_2(\\text{{g}}) \\rightleftharpoons 2\\text{{SO}}_3(\\text{{g}})$ is $K_c = {kc1:.1f}$. "
            f"Calculate $K_c'$ for the reverse reaction $2\\text{{SO}}_3(\\text{{g}}) \\rightleftharpoons 2\\text{{SO}}_2(\\text{{g}}) + \\text{{O}}_2(\\text{{g}})$ at the same temperature."
        )
        exp = f"Reversing a reaction inverts its equilibrium constant: $K_c' = \\frac{{1}}{{K_c}} = \\frac{{1}}{{{kc1:.1f}}} = {kc_rev:.4f}$."
        return add_q("medium", "Reverse Reaction Kc", q, ans, wrongs, exp, "Routine Procedures")

    # ---------------- HARD ----------------
    def b_hard_pct_dissociation(r: random.Random) -> bool:
        n0 = round(r.uniform(0.8, 3.2), 2)
        alpha_pct = r.randint(25, 78)
        vol = round(r.choice([1.0, 2.0, 2.5, 4.0]), 1)
        x = n0 * (alpha_pct / 100.0)
        if r.random() < 0.5:
            # N2O4 -> 2NO2
            c_n2o4 = (n0 - x) / vol
            c_no2 = (2.0 * x) / vol
            kc = (c_no2 ** 2) / c_n2o4
            rxn_tex = r"\text{N}_2\text{O}_4(\text{g}) \rightleftharpoons 2\text{NO}_2(\text{g})"
            react = r"\text{N}_2\text{O}_4"
            exp = f"$x = {alpha_pct}\\% \\times {n0:.2f} = {x:.3f}\\text{{ mol}}$. $c(\\text{{N}}_2\\text{{O}}_4)={c_n2o4:.3f}$, $c(\\text{{NO}}_2)={c_no2:.3f}$, $K_c = {kc:.2f}$."
        else:
            # PCl5 -> PCl3 + Cl2
            c_pcl5 = (n0 - x) / vol
            c_prod = x / vol
            kc = (c_prod ** 2) / c_pcl5
            rxn_tex = r"\text{PCl}_5(\text{g}) \rightleftharpoons \text{PCl}_3(\text{g}) + \text{Cl}_2(\text{g})"
            react = r"\text{PCl}_5"
            exp = f"$x = {x:.3f}\\text{{ mol}}$. $[\\text{{PCl}}_5] = {c_pcl5:.3f}$, $[\\text{{PCl}}_3]=[\\text{{Cl}}_2]={c_prod:.3f}$, $K_c = {kc:.2f}$."
        ans, wrongs = phys_numeric_distractors(
            kc, unit="", decimals=2,
            custom_vals=[1.0 / kc, kc * vol, kc / vol, kc * 2.0],
        )
        q = (
            f"Initially ${n0:.2f}\\text{{ mol}}$ of ${react}$ is placed into an empty ${vol:.1f}\\text{{ dm}}^3$ container and heated until equilibrium is established: "
            f"${rxn_tex}$. If ${alpha_pct}\\%$ of the initial ${react}$ has dissociated at equilibrium, calculate $K_c$."
        )
        return add_q("hard", "Percentage Dissociation Kc", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_solve_eq_from_kc(r: random.Random) -> bool:
        n_init = round(r.uniform(0.8, 3.0), 2)
        vol = round(r.choice([1.0, 2.0, 4.0]), 1)
        kc = round(r.uniform(4.0, 64.0), 2)
        # H2 + I2 <-> 2HI: (2x)^2 / (n_init - x)^2 = kc -> 2x / (n_init - x) = sqrt(kc)
        sk = math.sqrt(kc)
        x = (sk * n_init) / (2.0 + sk)
        n_hi = 2.0 * x
        ans, wrongs = phys_numeric_distractors(
            n_hi, unit=r"\text{ mol}", decimals=3,
            custom_vals=[x, n_init - x, (kc * n_init) / (2.0 + kc), n_hi * 0.5],
        )
        q = (
            f"Equal amounts of ${n_init:.2f}\\text{{ mol}}$ $\\text{{H}}_2(\\text{{g}})$ and ${n_init:.2f}\\text{{ mol}}$ $\\text{{I}}_2(\\text{{g}})$ are sealed in a ${vol:.1f}\\text{{ dm}}^3$ vessel "
            f"at $450^\\circ\\text{{C}}$, where $K_c = {kc:.2f}$ for $\\text{{H}}_2(\\text{{g}}) + \\text{{I}}_2(\\text{{g}}) \\rightleftharpoons 2\\text{{HI}}(\\text{{g}})$. "
            f"Calculate the number of moles of $\\text{{HI}}(\\text{{g}})$ present at equilibrium."
        )
        exp = (
            f"$\\frac{{(2x)^2}}{{({n_init:.2f}-x)^2}} = {kc:.2f} \\implies \\frac{{2x}}{{{n_init:.2f}-x}} = \\sqrt{{{kc:.2f}}} = {sk:.3f} \\implies x = {x:.3f}$, "
            f"so $n(\\text{{HI}}) = 2x = {n_hi:.3f}\\text{{ mol}}$."
        )
        return add_q("hard", "Solving Equilibrium Moles from Kc", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_rice_from_grams(r: random.Random) -> bool:
        vol = round(r.choice([1.0, 2.0, 2.5]), 1)
        m_n2o4_i = round(r.uniform(27.6, 138.0), 1)  # M(N2O4)=92
        n_i = m_n2o4_i / 92.0
        x = round(r.uniform(0.12, n_i * 0.72), 3)
        m_no2_eq = round(2.0 * x * 46.0, 2)  # M(NO2)=46
        x_calc = (m_no2_eq / 46.0) / 2.0
        n_n2o4_eq = n_i - x_calc
        if n_n2o4_eq <= 0.05:
            return False
        c_no2 = (2.0 * x_calc) / vol
        c_n2o4 = n_n2o4_eq / vol
        kc = (c_no2 ** 2) / c_n2o4
        ans, wrongs = phys_numeric_distractors(
            kc, unit="", decimals=2,
            custom_vals=[kc * vol, kc / vol, 1.0 / kc, ((m_no2_eq / vol) ** 2) / (m_n2o4_i / vol)],
        )
        q = (
            f"A mass of ${m_n2o4_i:.1f}\\text{{ g}}$ of $\\text{{N}}_2\\text{{O}}_4(\\text{{g}})$ ($M = 92\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$) is sealed in an empty ${vol:.1f}\\text{{ dm}}^3$ container. "
            f"At equilibrium for $\\text{{N}}_2\\text{{O}}_4(\\text{{g}}) \\rightleftharpoons 2\\text{{NO}}_2(\\text{{g}})$, ${m_no2_eq:.2f}\\text{{ g}}$ of $\\text{{NO}}_2(\\text{{g}})$ ($M = 46\\text{{ g}}\\cdot\\text{{mol}}^{{-1}}$) is present. "
            f"Calculate $K_c$."
        )
        exp = (
            f"$n_i(\\text{{N}}_2\\text{{O}}_4) = {n_i:.3f}\\text{{ mol}}$, $n_{{\\text{{eq}}}}(\\text{{NO}}_2) = {2*x_calc:.3f}\\text{{ mol}} \\implies x = {x_calc:.3f}\\text{{ mol}}$. "
            f"Thus $n_{{\\text{{eq}}}}(\\text{{N}}_2\\text{{O}}_4) = {n_n2o4_eq:.3f}\\text{{ mol}}$, giving $K_c = {kc:.2f}$."
        )
        return add_q("hard", "Mass-Based RICE Tables", q, ans, wrongs, exp, "Higher-Order Reasoning")

    def b_hard_qc_vs_kc(r: random.Random) -> bool:
        vol = round(r.choice([1.0, 2.0, 4.0]), 1)
        n_co = round(r.uniform(0.3, 1.8), 2)
        n_h2o = round(r.uniform(0.3, 1.8), 2)
        n_co2 = round(r.uniform(0.4, 2.2), 2)
        n_h2 = round(r.uniform(0.4, 2.2), 2)
        qc = (n_co2 * n_h2) / (n_co * n_h2o)
        go_fwd = r.random() < 0.5
        kc = round(qc * r.uniform(1.6, 3.2), 2) if go_fwd else round(qc * r.uniform(0.25, 0.65), 2)
        if abs(qc - kc) < 0.25:
            return False
        q = (
            f"For $\\text{{CO}}(\\text{{g}}) + \\text{{H}}_2\\text{{O}}(\\text{{g}}) \\rightleftharpoons \\text{{CO}}_2(\\text{{g}}) + \\text{{H}}_2(\\text{{g}})$ ($K_c = {kc:.2f}$), "
            f"a ${vol:.1f}\\text{{ dm}}^3$ container initially holds ${n_co:.2f}\\text{{ mol CO}}$, ${n_h2o:.2f}\\text{{ mol H}}_2\\text{{O}}$, ${n_co2:.2f}\\text{{ mol CO}}_2$, and ${n_h2:.2f}\\text{{ mol H}}_2$. "
            f"Calculate the reaction quotient $Q_c$ and determine which reaction will be favoured."
        )
        dir_ans = "Forward reaction is favoured" if qc < kc else "Reverse reaction is favoured"
        opp_ans = "Reverse reaction is favoured" if qc < kc else "Forward reaction is favoured"
        ans = f"$Q_c = {qc:.2f}$; {dir_ans}"
        wrongs = [
            f"$Q_c = {qc:.2f}$; {opp_ans}",
            f"$Q_c = {1.0/qc:.2f}$; {dir_ans}",
            f"$Q_c = {1.0/qc:.2f}$; {opp_ans}",
            f"$Q_c = {qc * 2.0:.2f}$; System is already at equilibrium",
            f"$Q_c = {qc * 0.5:.2f}$; {opp_ans}",
        ]
        exp = f"$Q_c = \\frac{{({n_co2:.2f})({n_h2:.2f})}}{{({n_co:.2f})({n_h2o:.2f})}} = {qc:.2f}$. Since $Q_c {'<' if qc < kc else '>'} K_c$ (${kc:.2f}$), the {dir_ans.lower()}."
        return add_q("hard", "Reaction Quotient Qc Comparison", q, ans, wrongs, exp, "Higher-Order Reasoning")

    builders = {
        "easy": [b_easy_direct_kc, b_easy_heterogeneous_kc, b_easy_le_chatelier, b_easy_mol_to_conc_kc],
        "medium": [b_med_rice_kc, b_med_initial_moles, b_med_eq_graph, b_med_temp_kc_deduction],
        "hard": [b_hard_pct_dissociation, b_hard_solve_eq_from_kc, b_hard_rice_from_grams, b_hard_qc_vs_kc],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../paper2_chemical_equilibrium.json"))
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {output_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
