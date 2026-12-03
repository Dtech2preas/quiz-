import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from mathlit11_common import MathLit11BankBuilder


def generate_mathlit11_revision():
    random.seed(11305)
    b = MathLit11BankBuilder(
        "paper1_mathlit11_revision.json",
        "ML11_P1_REV",
        "Integrated Paper 1 Revision",
        "paper1",
    )

    # 1. EASY (300): Percentage discount, Percentage change, Speed/Distance/Time, Basic Data/Finance Revision
    for orig in range(200, 1800, 50):
        for disc in [10, 15, 20, 25, 30, 40]:
            if b.done("easy"):
                break
            sale = round(orig * (1 - disc / 100), 2)
            q = f"During a winter sale, a winter coat priced at R{orig:,.2f} is discounted by {disc}%. Calculate the sale price."
            w = [f"R{v:,.2f}" for v in [orig * (disc / 100), orig * (1 + disc / 100), sale + 45, max(10, sale - 45), orig - disc, sale * 1.15, sale * 0.85] if abs(v - sale) > 0.5]
            b.add_q("easy", "Discounts & Percentages", q, f"R{sale:,.2f}", w,
                    f"Discount = {disc}% × R{orig:,.2f} = R{orig*disc/100:,.2f}. Sale price = R{orig:,.2f} − R{orig*disc/100:,.2f} = R{sale:,.2f}.")

    for old_p in [18, 20, 22, 24, 25, 28, 30]:
        for pct_inc in [5, 8, 10, 12, 15, 20]:
            for item in ["petrol per litre", "bread per loaf", "milk per 2L", "bus fare"]:
                if b.done("easy"):
                    break
                new_p = round(old_p * (1 + pct_inc / 100), 2)
                q = f"The price of {item} rises from R{old_p:.2f} to R{new_p:.2f}. Calculate the percentage increase."
                w = [f"{v}%" for v in [pct_inc + 4, max(1, pct_inc - 3), pct_inc * 2, round((new_p - old_p) / new_p * 100, 1), pct_inc + 8, round(new_p - old_p, 1)] if str(v) != str(pct_inc)]
                b.add_q("easy", "Percentage Change", q, f"{pct_inc}%", w,
                        f"% Increase = [(R{new_p:.2f} − R{old_p:.2f}) ÷ R{old_p:.2f}] × 100 = {pct_inc}%.")

    # 2. MEDIUM (500): Fuel Consumption + Cost, Household Budget Ratios, Integrated Tariff + VAT, Data + Probability
    # 2a. Fuel consumption & trip cost (150)
    med_fuel = 0
    for dist in [180, 240, 320, 450, 560, 640]:
        for cons in [6.5, 7.2, 8.0, 8.5, 9.4]:
            for price in [21.50, 22.80, 23.40, 24.10, 25.00]:
                if med_fuel >= 150 or b.done("medium"):
                    break
                litres = (dist / 100.0) * cons
                cost = round(litres * price, 2)
                q = (f"A bakkie has an average fuel consumption of {cons:.1f} L per 100 km. If petrol costs R{price:.2f}/L, "
                     f"calculate the total fuel cost for a {dist} km trip from Bloemfontein to Kimberley.")
                w = [f"R{v:,.2f}" for v in [round(litres, 2), round(cost * 1.2, 2), round(cost * 0.8, 2), round((dist / cons) * price, 2), round(cost + 110, 2), round(max(10, cost - 95), 2), round(cost * 1.15, 2)] if abs(v - cost) > 0.5]
                if b.add_q("medium", "Rates and Travel Budgets", q, f"R{cost:,.2f}", w,
                           f"Fuel needed = ({dist}/100)×{cons:.1f} = {litres:.2f} L. Cost = {litres:.2f} × R{price:.2f} = R{cost:,.2f}."):
                    med_fuel += 1

    # 2b. Integrated Catering / Tuckshop Budget + Break-even (180)
    med_bud = 0
    for fixed in [600, 800, 1000, 1200, 1500]:
        for unit_c in [14, 18, 22, 25]:
            for sell_p in [30, 35, 42, 50]:
                for qty in [50, 75, 100, 120]:
                    if med_bud >= 180 or b.done("medium"):
                        break
                    total_c = fixed + unit_c * qty
                    income = sell_p * qty
                    pct_profit = round(((income - total_c) / total_c) * 100, 1)
                    if pct_profit <= 5:
                        continue
                    q = (f"A school fundraising stall pays R{fixed:,} for stall hire and R{unit_c} per boerewors roll, selling {qty} rolls at R{sell_p} each. "
                         f"Calculate the percentage profit made on total expenses (to 1 d.p.).")
                    w = [f"{v:.1f}%" for v in [
                        round(((income - total_c) / income) * 100, 1),
                        pct_profit + 10.0, max(1.0, pct_profit - 9.5),
                        pct_profit * 1.5, pct_profit * 0.5,
                        round((sell_p - unit_c) / unit_c * 100, 1),
                    ] if abs(v - pct_profit) > 0.3]
                    if b.add_q("medium", "Business Income & Profit", q, f"{pct_profit:.1f}%", w,
                               f"Total expense = R{fixed:,} + {qty}×R{unit_c} = R{total_c:,}. Income = R{income:,}. Profit = R{income-total_c:,} ({pct_profit:.1f}%).",
                               diagram={"type": "tariff_break_even", "title": "Fundraiser Income vs Cost", "x_label": "Rolls Sold", "y_label": "Amount (R)"}):
                        med_bud += 1

    # 2c. Ratio sharing & proportional allocation (remaining medium)
    for tot in [2400, 3600, 4800, 6000, 7200, 8400, 9000, 10800, 12000, 14400, 18000, 21600, 24000]:
        if b.done("medium"):
            break
        for r1, r2, r3 in [(2, 3, 5), (1, 2, 3), (3, 4, 5), (2, 4, 6), (1, 3, 4), (1, 2, 5), (2, 3, 7)]:
            if b.done("medium"):
                break
            for ask_i, name in [(0, "first"), (1, "second"), (2, "third")]:
                if b.done("medium"):
                    break
                s_parts = r1 + r2 + r3
                part_val = [r1, r2, r3][ask_i]
                ans = round(tot * part_val / s_parts, 2)
                q = f"A community grant of R{tot:,} is shared among three youth clubs in the ratio {r1}:{r2}:{r3}. Calculate the {name} club's share."
                w = [f"R{v:,.2f}" for v in [
                    tot / 3, tot * ((part_val + 1) / s_parts), tot * (max(1, part_val - 1) / s_parts),
                    ans * 1.25, ans * 0.75, ans + 300, max(50, ans - 300),
                ] if abs(v - ans) > 1.0]
                b.add_q("medium", "Ratio and Proportion", q, f"R{ans:,.2f}", w,
                        f"Total parts = {r1}+{r2}+{r3} = {s_parts}. Share = ({part_val}/{s_parts}) × R{tot:,} = R{ans:,.2f}.")

    # 3. HARD (200): Multi-Step VAT + Tariff + Inflation + Data Comparison Scenarios
    # 3a. Tariff + 15% VAT combined calculation (100)
    hard_tv = 0
    for kl in range(12, 46, 2):
        for r1, r2, r3 in [(12.50, 18.20, 26.40), (14.00, 20.50, 28.00), (11.20, 16.80, 24.50)]:
            if hard_tv >= 100 or b.done("hard"):
                break
            # Water tariff: 0-6 kL @ r1, 7-15 kL @ r2, >15 kL @ r3 + 15% VAT
            b1 = 6 * r1
            b2 = max(0, min(kl, 15) - 6) * r2
            b3 = max(0, kl - 15) * r3
            excl = b1 + b2 + b3
            incl = round(excl * 1.15, 2)
            q = (f"A city water tariff (excl. VAT) charges 0–6 kL at R{r1:.2f}/kL, 7–15 kL at R{r2:.2f}/kL, and >15 kL at R{r3:.2f}/kL. "
                 f"If a household uses {kl} kL, calculate the final bill **including 15% VAT**.")
            w = [f"R{v:,.2f}" for v in [
                round(excl, 2), round(kl * r3 * 1.15, 2), round(kl * r2 * 1.15, 2),
                round(incl * 1.15, 2), round(incl + 65, 2), round(max(10, incl - 55), 2),
            ] if abs(v - incl) > 0.5]
            if b.add_q("hard", "Integrated Tariffs and VAT", q, f"R{incl:,.2f}", w,
                       f"Excl. VAT = 6×{r1:.2f} + {min(kl,15)-6}×{r2:.2f} + {max(0,kl-15)}×{r3:.2f} = R{excl:.2f}. Incl. 15% VAT = R{excl:.2f}×1.15 = R{incl:,.2f}."):
                hard_tv += 1

    # 3b. Two-year compound inflation + real wage comparison (remaining hard)
    for salary in [12000, 15000, 18000, 22000, 25000]:
        for inf1 in [4.5, 5.2, 6.0, 6.8]:
            for inf2 in [5.0, 5.8, 6.5, 7.2]:
                for raise_pct in [4.0, 5.0, 6.0]:
                    if b.done("hard"):
                        break
                    basket_now = salary
                    basket_2yr = round(basket_now * (1 + inf1 / 100) * (1 + inf2 / 100), 2)
                    sal_2yr = round(salary * ((1 + raise_pct / 100) ** 2), 2)
                    shortfall = round(basket_2yr - sal_2yr, 2)
                    if shortfall <= 20:
                        continue
                    q = (f"A household spends its entire R{salary:,} monthly salary on living costs. Over two consecutive years, inflation is {inf1}% in Year 1 and {inf2}% in Year 2, "
                         f"while the earner receives a {raise_pct}% compound salary increase each year. By how much do living costs exceed the new salary after 2 years?")
                    w = [f"R{v:,.2f}" for v in [
                        round(basket_2yr, 2), round(sal_2yr, 2), round(shortfall * 2, 2),
                        round(shortfall * 0.5, 2), round(shortfall + 180, 2), round(max(5, shortfall - 120), 2),
                    ] if abs(v - shortfall) > 1.0]
                    b.add_q("hard", "Inflation and Purchasing Power", q, f"R{shortfall:,.2f}", w,
                            f"Costs after 2 yrs = R{salary:,}×(1+{inf1/100})×(1+{inf2/100}) = R{basket_2yr:,.2f}. New salary = R{salary:,}×(1+{raise_pct/100})² = R{sal_2yr:,.2f}. Shortfall = R{shortfall:,.2f}.")

    b.save()


if __name__ == "__main__":
    generate_mathlit11_revision()
