import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from mathlit11_common import MathLit11BankBuilder


def generate_mathlit11_patterns():
    random.seed(11303)
    b = MathLit11BankBuilder(
        "paper1_mathlit11_patterns.json",
        "ML11_P1_PAT",
        "Patterns, Relationships and Representations",
        "paper1",
    )

    # 1. EASY (300): Direct Proportion, Recipe Scaling, Fixed + Variable Linear Cost Substitution
    for unit_p in [8, 10, 12, 15, 18, 20, 22, 25, 30, 35, 40]:
        if b.done("easy"):
            break
        for q_small in [2, 3, 4, 5]:
            if b.done("easy"):
                break
            for q_big in [6, 8, 9, 10, 12, 15, 18]:
                if b.done("easy"):
                    break
                cost_small = unit_p * q_small
                cost_big = unit_p * q_big
                q = f"If {q_small} notebooks cost R{cost_small:,} at a stationer, how much will {q_big} identical notebooks cost (direct proportion)?"
                w = [f"R{v:,}" for v in [cost_big + unit_p, max(5, cost_big - unit_p), cost_small * q_big, cost_big + 20, max(5, cost_big - 20), unit_p * (q_small + q_big), cost_big * 2] if v != cost_big]
                b.add_q("easy", "Direct Proportion", q, f"R{cost_big:,}", w,
                        f"Unit cost = R{cost_small:,} ÷ {q_small} = R{unit_p}. Cost for {q_big} = {q_big} × R{unit_p} = R{cost_big:,}.")

    for base_serv in [4, 6]:
        for target_serv in [10, 12, 15, 18, 20, 24]:
            for flour_g in [200, 240, 300, 360, 480]:
                if b.done("easy"):
                    break
                ans_g = round(flour_g * target_serv / base_serv)
                q = f"A Vetkoek recipe for {base_serv} people requires {flour_g} g of flour. How many grams of flour are needed to serve {target_serv} people?"
                w = [f"{ans_g + o} g" for o in [-120, -60, -30, 30, 60, 120, 180] if ans_g + o > 0]
                b.add_q("easy", "Recipe & Proportion Scaling", q, f"{ans_g} g", w,
                        f"Per person = {flour_g}/{base_serv} = {flour_g//base_serv} g. For {target_serv} people = {target_serv} × {flour_g//base_serv} = {ans_g} g.")

    # 2. MEDIUM (500): Inverse Proportion (workers/time), Linear Formula Table Values, Independent/Dependent Variables
    # 2a. Inverse proportion (160)
    med_inv = 0
    for w1 in [2, 3, 4, 5, 6, 8]:
        for t1 in [6, 8, 9, 10, 12, 15, 18, 20, 24]:
            for w2 in [3, 4, 5, 6, 8, 9, 10, 12]:
                if med_inv >= 160 or b.done("medium"):
                    break
                if w1 == w2 or (w1 * t1) % w2 != 0:
                    continue
                t2 = (w1 * t1) // w2
                q = f"It takes {w1} painters {t1} hours to paint a school hall. Assuming all work at the same rate, how long will {w2} painters take to paint the same hall?"
                w = [f"{v} hours" for v in [(w2 * t1) // w1 if (w2 * t1) % w1 == 0 else t2 + 3, t2 + 2, max(1, t2 - 2), t2 + 4, t1 + w2, t2 * 2, w1 * t1] if v != t2]
                if b.add_q("medium", "Inverse Proportion", q, f"{t2} hours", w,
                           f"Inverse proportion: $t_2 = \\frac{{{w1} \\times {t1}}}{{{w2}}} = {t2}$ hours."):
                    med_inv += 1

    # 2b. Linear tariff / rental cost equations C = fixed + rate * x (180)
    med_lin = 0
    for fixed in [150, 220, 350, 450, 600]:
        for rate in [12, 15, 18, 25, 35]:
            for x_val in [10, 15, 20, 25, 30, 40]:
                if med_lin >= 180 or b.done("medium"):
                    break
                tot = fixed + rate * x_val
                q = f"A plumber charges a R{fixed} call-out fee plus R{rate} per hour ($C = {fixed} + {rate}t$). Calculate the total charge for a {x_val}-hour job."
                w = [f"R{v:,}" for v in [rate * x_val, fixed * x_val, tot + fixed, tot + rate, max(50, tot - rate), tot + 100, tot - 50] if v != tot]
                if b.add_q("medium", "Linear Relationships", q, f"R{tot:,}", w,
                           f"$C = {fixed} + {rate}({x_val}) = {fixed} + {rate*x_val} = \\text{{R}}{tot:,}$.",
                           diagram={"type": "tariff_break_even", "title": "Call-out Cost vs Hours", "x_label": "Hours (t)", "y_label": "Cost (R)"}):
                    med_lin += 1

    # 2c. Reverse table / formula substitution: find x given total cost (remaining medium)
    for fixed in [100, 180, 250, 320, 500]:
        for rate in [15, 20, 25, 30, 40]:
            for x_ans in range(4, 24, 2):
                if b.done("medium"):
                    break
                tot = fixed + rate * x_ans
                q = f"A shuttle company calculates fare using $\\text{{Fare}} = {fixed} + {rate}d$, where $d$ is distance in km. If a passenger pays R{tot:,}, how many kilometres was the trip?"
                w = [f"{x_ans + o} km" for o in [-3, -2, -1, 1, 2, 3, 5] if x_ans + o > 0]
                b.add_q("medium", "Formula Substitution", q, f"{x_ans} km", w,
                        f"$d = \\frac{{{tot} - {fixed}}}{{{rate}}} = \\frac{{{tot - fixed}}}{{{rate}}} = {x_ans}$ km.")

    # 3. HARD (200): Comparing Two Tariff Plans (Intersection / Break-Even), Profit Equation Optimization
    hard_cmp = 0
    for fix_a in [100, 150, 200, 250, 300]:
        for rate_a in [8, 10, 12]:
            for fix_b in [0, 40, 60, 80]:
                for rate_b in [14, 16, 18, 20]:
                    if hard_cmp >= 110 or b.done("hard"):
                        break
                    diff_f = fix_a - fix_b
                    diff_r = rate_b - rate_a
                    if diff_r <= 0 or diff_f % diff_r != 0:
                        continue
                    x_eq = diff_f // diff_r
                    if x_eq < 3:
                        continue
                    q = (f"Cellphone Plan A costs R{fix_a}/month plus R{rate_a} per GB. Plan B costs R{fix_b}/month plus R{rate_b} per GB. "
                         f"At how many GB of data per month do both plans cost the exact same amount?")
                    w = [f"{x_eq + o} GB" for o in [-6, -4, -2, 2, 4, 6, 8] if x_eq + o > 0]
                    if b.add_q("hard", "Comparing Linear Models", q, f"{x_eq} GB", w,
                               f"Equate costs: ${fix_a} + {rate_a}x = {fix_b} + {rate_b}x \\Rightarrow {diff_r}x = {diff_f} \\Rightarrow x = {x_eq}$ GB.",
                               diagram={"type": "tariff_break_even", "title": "Plan A vs Plan B Comparison", "x_label": "Data (GB)", "y_label": "Monthly Cost (R)"}):
                        hard_cmp += 1

    # 3b. Break-even profit / surplus calculation after selling N units (remaining hard)
    for fixed in [900, 1200, 1500, 2000, 2500]:
        for var_c in [15, 20, 25, 30]:
            for sell_p in [35, 45, 55, 65]:
                for qty in [60, 80, 100, 120, 150]:
                    if b.done("hard"):
                        break
                    income = sell_p * qty
                    expense = fixed + var_c * qty
                    profit = income - expense
                    if profit <= 0:
                        continue
                    q = (f"A school tuckshop has fixed weekly expenses of R{fixed:,} and variable stock cost of R{var_c} per meal, "
                         f"selling each meal at R{sell_p}. Calculate the net profit if {qty} meals are sold in a week.")
                    w = [f"R{v:,}" for v in [income, expense, profit + fixed, max(20, profit - fixed), profit + 200, max(10, profit - 200), (sell_p - var_c) * qty] if v != profit]
                    b.add_q("hard", "Break-Even and Profit", q, f"R{profit:,}", w,
                            f"Income = {qty}×R{sell_p} = R{income:,}. Expenses = R{fixed:,} + {qty}×R{var_c} = R{expense:,}. Profit = R{income:,} − R{expense:,} = R{profit:,}.",
                            diagram={"type": "tariff_break_even", "title": "Income vs Expenses", "x_label": "Meals", "y_label": "Amount (R)"})

    b.save()


if __name__ == "__main__":
    generate_mathlit11_patterns()
