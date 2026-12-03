import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from mathlit11_common import MathLit11BankBuilder


def _rand_wrongs(val):
    cands = [
        round(val * 1.15, 2), round(val / 1.15, 2), round(val * 0.85, 2),
        round(val * 1.25, 2), round(val * 0.75, 2), round(val + 150, 2),
        round(max(5.0, val - 150), 2), round(val * 2, 2), round(val * 0.5, 2),
    ]
    return [f"R{v:,.2f}" for v in cands if abs(v - val) > 0.05]


def generate_mathlit11_finance():
    random.seed(11301)
    b = MathLit11BankBuilder(
        "paper1_mathlit11_finance.json",
        "ML11_P1_FIN",
        "Finance",
        "paper1",
    )

    # 1. EASY (300): VAT (15%), UIF (1%), Basic Mark-up, Simple Interest, Exchange Rates
    for price_excl in range(100, 1600, 25):
        if b.done("easy"):
            break
        vat_amt = round(price_excl * 0.15, 2)
        incl = round(price_excl * 1.15, 2)
        q1 = f"A hardware item in Johannesburg costs R{price_excl:,.2f} excluding 15% VAT. Calculate the VAT-inclusive selling price."
        b.add_q("easy", "VAT Calculations", q1, f"R{incl:,.2f}", _rand_wrongs(incl),
                f"VAT = 15% of R{price_excl:,.2f} = R{vat_amt:,.2f}. Total = R{price_excl:,.2f} + R{vat_amt:,.2f} = R{incl:,.2f}.")

        q2 = f"A store sells a jacket for R{incl:,.2f} (15% VAT included). Calculate the original price excluding VAT."
        b.add_q("easy", "VAT Calculations", q2, f"R{price_excl:,.2f}", _rand_wrongs(price_excl),
                f"Price excl. VAT = R{incl:,.2f} ÷ 1.15 = R{price_excl:,.2f}.")

    for gross in range(4500, 28500, 500):
        if b.done("easy"):
            break
        # SA UIF = 1% of gross salary (capped at R17 712/month -> max R177.12, keep under cap for easy 1%)
        if gross <= 17500:
            uif = round(gross * 0.01, 2)
            q = f"Sipho earns a gross monthly salary of R{gross:,.2f}. Calculate his monthly 1% UIF employee contribution."
            w = [f"R{v:,.2f}" for v in [gross * 0.10, gross * 0.02, gross * 0.005, gross * 0.15, uif + 25, max(5, uif - 20), uif * 3] if abs(v - uif) > 0.1]
            b.add_q("easy", "Payslips and UIF", q, f"R{uif:,.2f}", w,
                    f"Employee UIF contribution = 1% × R{gross:,.2f} = R{uif:,.2f}.")

    currencies = [("USD", 18.20), ("EUR", 19.80), ("GBP", 23.10), ("BWP", 1.35), ("AUD", 11.90)]
    for cur, rate in currencies:
        if b.done("easy"):
            break
        for amt in range(50, 1050, 25):
            if b.done("easy"):
                break
            zar = round(amt * rate, 2)
            q = f"A South African tourist budgets {cur} {amt:,} for accommodation when the exchange rate is 1 {cur} = R{rate:.2f}. Convert this amount into Rand (ZAR)."
            b.add_q("easy", "Exchange Rates", q, f"R{zar:,.2f}", _rand_wrongs(zar),
                    f"Amount in ZAR = {amt:,} × R{rate:.2f} = R{zar:,.2f}.")

    # 2. MEDIUM (500): Stepped Municipal Tariffs, Hire Purchase, Compound Interest, Profit/Mark-up %, Bank Fees
    # 2a. Sliding-scale municipal water/electricity tariffs (150)
    med_tar = 0
    for kwh in range(120, 680, 10):
        for r1, r2, r3 in [(1.85, 2.45, 3.10), (2.10, 2.75, 3.40), (1.95, 2.60, 3.25)]:
            if med_tar >= 150 or b.done("medium"):
                break
            # Block 1: 0-100 kWh @ r1; Block 2: 101-350 kWh @ r2; Block 3: >350 kWh @ r3
            b1 = min(kwh, 100) * r1
            b2 = max(0, min(kwh, 350) - 100) * r2
            b3 = max(0, kwh - 350) * r3
            tot = round(b1 + b2 + b3, 2)
            q = (f"A municipality charges prepaid electricity on a stepped tariff (excl. VAT): Block 1 (0–100 kWh) at R{r1:.2f}/kWh, "
                 f"Block 2 (101–350 kWh) at R{r2:.2f}/kWh, and Block 3 (above 350 kWh) at R{r3:.2f}/kWh. "
                 f"Calculate the total cost for using {kwh} kWh in a month.")
            w = [
                f"R{kwh * r3:,.2f}", f"R{kwh * r2:,.2f}", f"R{kwh * r1:,.2f}",
                f"R{tot + 85:,.2f}", f"R{max(10, tot - 75):,.2f}", f"R{tot * 1.15:,.2f}", f"R{tot * 0.85:,.2f}",
            ]
            if b.add_q("medium", "Municipal Tariffs", q, f"R{tot:,.2f}", w,
                       f"Block 1: 100×{r1:.2f}=R{b1:.2f}; Block 2: {max(0, min(kwh,350)-100)}×{r2:.2f}=R{b2:.2f}; Block 3: {max(0,kwh-350)}×{r3:.2f}=R{b3:.2f}. Total = R{tot:,.2f}.",
                       diagram={"type": "tariff_break_even", "title": "Stepped Electricity Tariff Cost", "x_label": "Usage (kWh)", "y_label": "Cost (R)"}):
                med_tar += 1

    # 2b. Hire purchase agreements (deposit + monthly instalments) (130)
    med_hp = 0
    for cash_p in [8000, 12000, 15000, 18000, 24000, 30000]:
        for dep_pct in [10, 15, 20]:
            for months in [24, 36]:
                for r_pa in [14, 16, 18]:
                    if med_hp >= 130 or b.done("medium"):
                        break
                    dep = cash_p * (dep_pct / 100)
                    loan = cash_p - dep
                    total_loan = loan * (1 + (r_pa / 100) * (months / 12))
                    instalment = round(total_loan / months, 2)
                    q = (f"Lerato buys a lounge suite with a cash price of R{cash_p:,} on hire purchase. "
                         f"She pays a {dep_pct}% deposit and finances the balance over {months} months at {r_pa}% p.a. simple interest. "
                         f"Calculate her monthly instalment.")
                    w = [
                        f"R{round((cash_p * (1 + (r_pa/100)*(months/12))) / months, 2):,.2f}",
                        f"R{round(loan / months, 2):,.2f}",
                        f"R{round(instalment * 1.2, 2):,.2f}",
                        f"R{round(instalment * 0.8, 2):,.2f}",
                        f"R{round(instalment + 95, 2):,.2f}",
                        f"R{round(max(20, instalment - 85), 2):,.2f}",
                        f"R{round(total_loan, 2):,.2f}",
                    ]
                    if b.add_q("medium", "Hire Purchase and Loans", q, f"R{instalment:,.2f}", w,
                               f"Deposit = R{dep:,.2f}; Loan = R{loan:,.2f}. Total with simple interest = R{loan:,.2f}(1 + {r_pa/100}×{months//12}) = R{total_loan:,.2f}. Monthly = R{total_loan:,.2f} ÷ {months} = R{instalment:,.2f}."):
                        med_hp += 1

    # 2c. Compound interest & inflation (120)
    med_ci = 0
    for P in [6000, 10000, 15000, 22000, 35000, 50000]:
        for r in [5.5, 6.5, 7.5, 8.5, 9.5]:
            for yrs in [3, 4, 5, 6]:
                if med_ci >= 120 or b.done("medium"):
                    break
                A = round(P * ((1 + r / 100) ** yrs), 2)
                interest_only = round(A - P, 2)
                q = f"A community stokvel invests R{P:,} for {yrs} years at {r}% p.a. interest compounded annually. How much **interest** is earned over the {yrs} years?"
                w = _rand_wrongs(interest_only) + [f"R{A:,.2f}", f"R{round(P * (r/100) * yrs, 2):,.2f}"]
                if b.add_q("medium", "Banking and Compound Growth", q, f"R{interest_only:,.2f}", w,
                           f"Accumulated amount $A = {P}(1 + {r/100})^{{{yrs}}} = \\text{{R}}{A:,.2f}$. Interest = R{A:,.2f} − R{P:,} = R{interest_only:,.2f}."):
                    med_ci += 1

    # 2d. Profit margin & percentage mark-up (remaining medium)
    for cost in range(120, 1200, 40):
        for markup in [15, 20, 25, 30, 35, 40, 50]:
            if b.done("medium"):
                break
            sell = round(cost * (1 + markup / 100), 2)
            profit = round(sell - cost, 2)
            q = f"A spaza shop owner buys a crate of cool drinks for R{cost:,.2f} and sells it for R{sell:,.2f}. Calculate the percentage profit mark-up on cost."
            corr = f"{markup}%"
            wrongs = [f"{round((profit / sell) * 100, 1):.1f}%", f"{markup + 5}%", f"{max(2, markup - 5)}%", f"{markup + 10}%", f"{markup * 2}%", f"{round(markup / 2, 1)}%"]
            b.add_q("medium", "Profit and Mark-up", q, corr, wrongs,
                    f"Profit = R{profit:,.2f}. % Mark-up = (R{profit:,.2f} ÷ R{cost:,.2f}) × 100 = {markup}%.")

    # 3. HARD (200): Break-Even Analysis, Payslip Deductions + Net Pay, Multi-Year Inflation + Real Growth
    # 3a. Small business break-even units (80)
    hard_be = 0
    for fixed in [1200, 1800, 2400, 3000, 4200, 5400]:
        for var_c in [12, 15, 18, 22, 25]:
            for sell_p in [28, 32, 38, 45, 55]:
                if hard_be >= 80 or b.done("hard"):
                    break
                margin = sell_p - var_c
                if margin <= 5 or fixed % margin != 0:
                    continue
                units = fixed // margin
                q = (f"Thandi runs a home bakery with fixed monthly costs of R{fixed:,} and variable ingredient costs of R{var_c} per cake. "
                     f"If she sells each cake for R{sell_p}, how many cakes must she sell to reach break-even?")
                w = [f"{units + o} cakes" for o in [-20, -10, -5, 5, 10, 20, 30] if units + o > 0]
                if b.add_q("hard", "Break-Even Analysis", q, f"{units} cakes", w,
                           f"Break-even = Fixed Costs ÷ (Selling Price − Variable Cost) = R{fixed:,} ÷ (R{sell_p} − R{var_c}) = {units} cakes.",
                           diagram={"type": "tariff_break_even", "title": "Bakery Cost vs Income Break-Even", "x_label": "Cakes Sold", "y_label": "Amount (R)"}):
                    hard_be += 1

    # 3b. Payslip net pay after UIF (1%), pension (7.5%) & fixed medical aid (60)
    hard_pay = 0
    for gross in [12000, 14000, 16000, 18000, 22000, 26000, 30000]:
        for med in [1250, 1600, 2100, 2450]:
            for tax_pct in [14, 18, 20]:
                if hard_pay >= 60 or b.done("hard"):
                    break
                uif = min(177.12, round(gross * 0.01, 2))
                pens = round(gross * 0.075, 2)
                paye = round(gross * (tax_pct / 100), 2)
                net = round(gross - uif - pens - paye - med, 2)
                q = (f"Bongani earns a gross salary of R{gross:,}. His monthly deductions are: 7.5% pension fund, 1% UIF (capped at R177.12), "
                     f"{tax_pct}% PAYE income tax on gross, and R{med:,} medical aid. Calculate his net take-home pay.")
                if b.add_q("hard", "Payslips and Taxation", q, f"R{net:,.2f}", _rand_wrongs(net),
                           f"Deductions = R{pens:,.2f} + R{uif:,.2f} + R{paye:,.2f} + R{med:,}. Net = R{gross:,} − Deductions = R{net:,.2f}."):
                    hard_pay += 1

    # 3c. Reverse tariff calculation: find kWh used from total municipal bill (remaining hard)
    for kwh in range(160, 760, 10):
        if b.done("hard"):
            break
        for r1, r2, r3 in [(1.80, 2.40, 3.00), (2.00, 2.60, 3.20), (1.90, 2.50, 3.30)]:
            if b.done("hard"):
                break
            b1 = 100 * r1
            b2 = max(0, min(kwh, 350) - 100) * r2
            b3 = max(0, kwh - 350) * r3
            bill = round(b1 + b2 + b3, 2)
            q = (f"A household's monthly electricity bill is R{bill:,.2f} under these rates: 0–100 kWh at R{r1:.2f}/kWh, "
                 f"101–350 kWh at R{r2:.2f}/kWh, and >350 kWh at R{r3:.2f}/kWh. How many kWh did the household consume?")
            w = [f"{kwh + o} kWh" for o in [-45, -30, -15, 15, 30, 45, 60, 75] if kwh + o > 0]
            b.add_q("hard", "Municipal Tariffs", q, f"{kwh} kWh", w,
                    f"First 100 kWh cost R{b1:.2f}; next 250 kWh cost up to R{250*r2:.2f}. Remaining R{bill - b1:.2f} gives total consumption {kwh} kWh.",
                    diagram={"type": "tariff_break_even", "title": "Electricity Tariff Brackets", "x_label": "kWh", "y_label": "Cost (R)"})

    b.save()


if __name__ == "__main__":
    generate_mathlit11_finance()
