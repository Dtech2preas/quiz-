import json
import random
import os
import time
import math

def generate_math_finance():
    print("Generating Grade 12 Mathematics: Financial Mathematics...")
    t0 = time.time()

    questions = []
    seen_texts = set()

    def add_q(difficulty, subtopic, q_text, correct, wrongs, explanation, cognitive="Knowledge"):
        nonlocal questions, seen_texts
        q_text = q_text.strip()
        if q_text in seen_texts:
            return False
        correct = str(correct).strip()
        clean_wrongs = []
        for w in wrongs:
            w = str(w).strip()
            if w != correct and w not in clean_wrongs:
                clean_wrongs.append(w)
        if len(clean_wrongs) < 6:
            return False

        seen_texts.add(q_text)
        q_id = f"MATH_P1_FIN_{len(questions)+1:04d}"
        questions.append({
            "id": q_id,
            "topic": "Financial Mathematics",
            "question": q_text,
            "correct_answer": correct,
            "wrong_answers_pool": clean_wrongs[:8],
            "explanation": explanation.strip(),
            "difficulty": difficulty,
            "tags": {
                "grade": "12",
                "subject": "Mathematics",
                "topic": "Financial Mathematics",
                "subtopic": subtopic,
                "cognitive_level": cognitive,
                "difficulty": difficulty
            }
        })
        return True

    def get_w_floats(val, decimals=2, count=8):
        w = set()
        for delta in [-1.5, 1.5, -0.5, 0.5, -2.0, 2.0, val * 0.1, -val * 0.1, val * 1.1]:
            cand = round(val + delta, decimals)
            if cand > 0 and cand != val:
                w.add(f"{cand:.{decimals}f}")
        cand_list = list(w)
        while len(cand_list) < count:
            extra = round(val + random.uniform(5, 50) * random.choice([1, -1]), decimals)
            if extra > 0 and extra != val and f"{extra:.{decimals}f}" not in cand_list:
                cand_list.append(f"{extra:.{decimals}f}")
        return cand_list[:count]

    # ----------------------------------------------------
    # 1. EASY QUESTIONS (Target: 300)
    # ----------------------------------------------------
    fin_rules = [
        ("What formula is used to calculate the Future Value ($F_v$) of an annuity with regular payments $x$ made at the end of each period?", "F_v = \\frac{x[(1 + i)^n - 1]}{i}", [
            "P_v = \\frac{x[1 - (1 + i)^{-n}]}{i}", "A = P(1 + i)^n", "A = P(1 - i)^n", "F_v = \\frac{x[(1 + i)^{-n} - 1]}{i}", "F_v = x(1 + i)^n", "F_v = \\frac{x}{i}"
        ], "The Future Value annuity formula is $F_v = \\frac{x[(1 + i)^n - 1]}{i}$."),

        ("What formula is used to calculate the Present Value ($P_v$) of an annuity (such as a home loan or bond) with regular repayments $x$?", "P_v = \\frac{x[1 - (1 + i)^{-n}]}{i}", [
            "F_v = \\frac{x[(1 + i)^n - 1]}{i}", "A = P(1 - in)", "P_v = \\frac{x[(1 + i)^n - 1]}{i}", "P_v = x(1 - i)^n", "P_v = \\frac{x[1 + (1 + i)^{-n}]}{i}", "P_v = \\frac{x}{i}"
        ], "The Present Value annuity formula is $P_v = \\frac{x[1 - (1 + i)^{-n}]}{i}$."),

        ("Which equation converts a nominal interest rate $i_{\\text{nom}}$ compounded $m$ times per year into the equivalent annual effective rate $i_{\\text{eff}}$?", "1 + i_{\\text{eff}} = (1 + \\frac{i_{\\text{nom}}}{m})^m", [
            "i_{\\text{eff}} = i_{\\text{nom}} \\times m", "1 + i_{\\text{eff}} = (1 + i_{\\text{nom}} \\cdot m)^m", "i_{\\text{eff}} = (1 + \\frac{i_{\\text{nom}}}{m})^{-m}", "1 + i_{\\text{eff}} = 1 + \\frac{i_{\\text{nom}}}{m}", "i_{\\text{eff}} = \\frac{i_{\\text{nom}}}{m}", "i_{\\text{eff}} = i_{\\text{nom}}^m"
        ], "The relationship between nominal and effective interest rates is $1 + i_{\\text{eff}} = (1 + \\frac{i_{\\text{nom}}}{m})^m$."),

        ("What formula gives the book value of an asset depreciating on a reducing-balance basis at rate $i$ per year after $n$ years?", "A = P(1 - i)^n", [
            "A = P(1 - in)", "A = P(1 + i)^n", "A = P(1 + in)", "A = \\frac{P}{(1 - i)^n}", "A = P - in", "A = P(1 - i)^{-n}"
        ], "Reducing-balance depreciation follows compound decay: $A = P(1 - i)^n$."),

        ("What is a Sinking Fund in financial mathematics?", "A fund set up to accumulate capital through regular future value annuity deposits to replace an asset at the end of its useful life", [
            "A loan taken from a commercial bank to buy property", "An emergency fund to pay off overdue debts immediately",
            "A fund that depreciates on a straight-line basis", "An annuity where repayments are deferred for 10 years",
            "A tax penalty on unpaid mortgage bonds", "An interest-free overdraft facility"
        ], "A sinking fund is an investment account used to save for future capital expenditure or equipment replacement.")
    ]
    for q, ans, wrongs, expl in fin_rules:
        add_q("easy", "Financial Theory", q, ans, wrongs, expl)

    # Easy nominal to monthly rate
    for rate in [6, 8, 9, 10, 12, 15, 18]:
        m_rate = rate / 12
        q = f"If an annual nominal interest rate is ${rate}\\%$ p.a. compounded monthly, what is the monthly interest rate $i$ used in calculations?"
        ans_str = f"{m_rate:.2f}\\%"
        add_q("easy", "Interest Rates", q, ans_str, [
            f"{rate}\\%", f"{m_rate * 2:.2f}\\%", f"{m_rate / 2:.2f}\\%", f"{rate * 12}\\%", f"{m_rate + 1:.2f}\\%", f"{m_rate - 0.25:.2f}\\%", "1.00\\%"
        ], f"Divide the annual nominal rate by 12: $\\frac{{{rate}\\%}}{{12}} = {ans_str}$.")

    # Easy period count: n years to months
    for yrs in [5, 10, 15, 20, 25, 30]:
        months = yrs * 12
        q = f"How many monthly compounding periods ($n$) occur over an investment or loan term of ${yrs}$ years?"
        add_q("easy", "Compounding Periods", q, str(months), [
            str(yrs), str(yrs * 4), str(months + 12), str(months - 12), str(yrs * 2), str(months * 2), str(yrs * 10)
        ], f"$n = {yrs} \\times 12 = {months}$ monthly periods.")

    # Top up easy to 300 using wide distinct combinations (zero counter tags)
    while len([q for q in questions if q['difficulty'] == 'easy']) < 300:
        p_val = random.randrange(2000, 96000, 500)
        r_val = random.choice([5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16])
        yrs = random.randint(2, 10)
        q_kind = random.choice(["simple", "compound", "straight_dep"])
        if q_kind == "simple":
            ans_val = round(p_val * (1 + (r_val / 100.0) * yrs), 2)
            q = f"Calculate the simple interest accumulated value of R{p_val:,} invested at ${r_val}\\%$ p.a. simple interest for ${yrs}$ years."
            add_q("easy", "Simple Interest", q, f"R{ans_val:,.2f}", [
                f"R{ans_val * 1.1:,.2f}", f"R{ans_val * 0.9:,.2f}", f"R{p_val:,.2f}",
                f"R{p_val * ((1 + r_val / 100.0) ** yrs):,.2f}", f"R{ans_val + 1000:,.2f}", f"R{max(500.0, ans_val - 1000):,.2f}", f"R{ans_val * 1.25:,.2f}"
            ], f"$A = P(1 + in) = {p_val}(1 + {r_val/100} \\times {yrs}) = \\text{{R}}{ans_val:,.2f}$.")
        elif q_kind == "compound":
            ans_val = round(p_val * ((1 + r_val / 100.0) ** yrs), 2)
            q = f"Calculate the compound interest accumulated value of R{p_val:,} invested at ${r_val}\\%$ p.a. compounded annually for ${yrs}$ years."
            add_q("easy", "Compound Interest", q, f"R{ans_val:,.2f}", [
                f"R{p_val * (1 + (r_val / 100.0) * yrs):,.2f}", f"R{ans_val * 1.1:,.2f}", f"R{ans_val * 0.9:,.2f}",
                f"R{ans_val + 1200:,.2f}", f"R{max(500.0, ans_val - 1200):,.2f}", f"R{p_val:,.2f}", f"R{ans_val * 1.2:,.2f}"
            ], f"$A = P(1 + i)^n = {p_val}(1 + {r_val/100})^{{{yrs}}} = \\text{{R}}{ans_val:,.2f}$.")
        else:
            r_sl = min(r_val, 15)
            yrs_sl = min(yrs, 5)
            ans_val = round(p_val * (1 - (r_sl / 100.0) * yrs_sl), 2)
            q = f"Equipment worth R{p_val:,} depreciates on a straight-line basis at ${r_sl}\\%$ p.a. What is its book value after ${yrs_sl}$ years?"
            add_q("easy", "Depreciation", q, f"R{ans_val:,.2f}", [
                f"R{p_val * ((1 - r_sl / 100.0) ** yrs_sl):,.2f}", f"R{ans_val * 1.15:,.2f}", f"R{ans_val * 0.85:,.2f}",
                f"R{ans_val + 800:,.2f}", f"R{max(100.0, ans_val - 800):,.2f}", f"R{p_val:,.2f}", f"R{p_val * (r_sl / 100.0) * yrs_sl:,.2f}"
            ], f"$A = P(1 - in) = {p_val}(1 - {r_sl/100} \\times {yrs_sl}) = \\text{{R}}{ans_val:,.2f}$.")

    # ----------------------------------------------------
    # 2. MEDIUM QUESTIONS (Target: 500)
    # ----------------------------------------------------
    print(f"Easy questions created: {len([q for q in questions if q['difficulty'] == 'easy'])}")

    # A. Nominal to Effective Rate
    nom_rates = [9.5, 10.0, 10.5, 11.0, 11.5, 12.0, 13.5, 14.0]
    for r_nom in nom_rates:
        i_nom = r_nom / 100.0
        # Monthly compounding: (1 + i_nom/12)^12 - 1
        i_eff = ((1 + i_nom / 12) ** 12 - 1) * 100.0
        ans_eff = f"{i_eff:.2f}\\%"
        q = f"Convert a nominal interest rate of ${r_nom}\\%$ p.a. compounded monthly to the equivalent annual effective rate."
        add_q("medium", "Effective Rates", q, ans_eff, get_w_floats(i_eff, 2), f"$1 + i_{{\\text{{eff}}}} = (1 + \\frac{{{i_nom:.4f}}}{{12}})^{{12}} \\implies i_{{\\text{{eff}}}} = {ans_eff}$.", "Application")

        # Quarterly compounding: (1 + i_nom/4)^4 - 1
        i_eff_q = ((1 + i_nom / 4) ** 4 - 1) * 100.0
        ans_eff_q = f"{i_eff_q:.2f}\\%"
        q2 = f"Convert a nominal interest rate of ${r_nom}\\%$ p.a. compounded quarterly to the equivalent annual effective rate."
        add_q("medium", "Effective Rates", q2, ans_eff_q, get_w_floats(i_eff_q, 2), f"$1 + i_{{\\text{{eff}}}} = (1 + \\frac{{{i_nom:.4f}}}{{4}})^{{4}} \\implies i_{{\\text{{eff}}}} = {ans_eff_q}$.", "Application")

    # B. Reducing balance depreciation
    # A = P(1 - i)^n
    for p_cost in [120000, 180000, 250000, 320000, 450000]:
        for rate in [12, 15, 18, 20]:
            for n_yrs in [3, 4, 5]:
                i_val = rate / 100.0
                book_val = round(p_cost * ((1 - i_val) ** n_yrs), 2)
                q = f"A delivery vehicle purchased for $R{p_cost}$ depreciates on a reducing-balance basis at ${rate}\\%$ p.a. Calculate its book value after ${n_yrs}$ years."
                ans_str = f"R{book_val:.2f}"
                add_q("medium", "Depreciation", q, ans_str, [
                    f"R{book_val * 1.1:.2f}", f"R{book_val * 0.9:.2f}", f"R{book_val + 5000:.2f}", f"R{book_val - 5000:.2f}",
                    f"R{p_cost * (1 - i_val * n_yrs):.2f}", f"R{p_cost:.2f}", f"R{book_val * 1.2:.2f}"
                ], f"$A = P(1 - i)^n = {p_cost}(1 - {i_val})^{{{n_yrs}}} = {ans_str}$.", "Application")

    # C. Present Value Monthly Repayment: x = P_v * i / [1 - (1 + i)^(-n)]
    for p_loan in [250000, 400000, 600000, 850000, 1200000]:
        for r_p in [9.0, 10.5, 11.5, 12.0]:
            i_m = (r_p / 100.0) / 12.0
            n_m = 240 # 20 years
            x_pmt = round((p_loan * i_m) / (1 - (1 + i_m) ** (-n_m)), 2)
            q = f"A home loan of $R{p_loan}$ is taken out at ${r_p}\\%$ p.a. compounded monthly over $20$ years ($240$ months). Calculate the required monthly repayment ($x$)."
            ans_x = f"R{x_pmt:.2f}"
            add_q("medium", "Present Value Annuities", q, ans_x, [
                f"R{x_pmt * 1.15:.2f}", f"R{x_pmt * 0.85:.2f}", f"R{x_pmt + 450:.2f}", f"R{x_pmt - 450:.2f}",
                f"R{p_loan / 240:.2f}", f"R{x_pmt * 1.05:.2f}", f"R{x_pmt * 0.95:.2f}"
            ], f"$P_v = \\frac{{x[1 - (1 + i)^{{-n}}]}}{{i}} \\implies x = \\frac{{{p_loan} \\times {i_m:.6f}}}{{1 - (1 + {i_m:.6f})^{{-240}}}} = {ans_x}$.", "Application")

    # Top up medium to 500 using wide distinct combinations (zero counter tags)
    while len([q for q in questions if q['difficulty'] == 'medium']) < 500:
        m_kind = random.choice(["fv", "pv", "dep_rb"])
        if m_kind == "fv":
            x_dep = random.randrange(400, 8000, 100)
            r_ann = random.choice([6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0, 10.5, 11.0, 11.5, 12.0])
            i_m = (r_ann / 100.0) / 12.0
            n_m = random.choice([24, 36, 48, 60, 72, 84, 96, 120, 144, 180])
            fv = round(x_dep * (((1 + i_m) ** n_m - 1) / i_m), 2)
            q = f"An investor deposits R{x_dep:,} at the end of each month into an annuity earning ${r_ann}\\%$ p.a. compounded monthly for ${n_m // 12}$ years (${n_m}$ months). What is the future value ($F_v$) of the investment?"
            ans_fv = f"R{fv:,.2f}"
            add_q("medium", "Future Value Annuities", q, ans_fv, [
                f"R{fv * 1.1:,.2f}", f"R{fv * 0.9:,.2f}", f"R{x_dep * n_m:,.2f}", f"R{fv + 3500:,.2f}",
                f"R{max(500.0, fv - 3500):,.2f}", f"R{fv * 1.2:,.2f}", f"R{fv * 0.8:,.2f}"
            ], f"$F_v = \\frac{{x[(1 + i)^n - 1]}}{{i}} = \\text{{R}}{fv:,.2f}$.", "Application")
        elif m_kind == "pv":
            p_loan = random.randrange(150000, 2200000, 25000)
            r_p = random.choice([8.5, 9.0, 9.5, 10.0, 10.5, 11.0, 11.5, 12.0, 12.5])
            i_m = (r_p / 100.0) / 12.0
            yrs = random.choice([5, 10, 15, 20, 25])
            n_m = yrs * 12
            x_pmt = round((p_loan * i_m) / (1 - (1 + i_m) ** (-n_m)), 2)
            q = f"A loan of R{p_loan:,} is repaid over ${yrs}$ years (${n_m}$ monthly installments) at ${r_p}\\%$ p.a. compounded monthly. Calculate the monthly repayment."
            add_q("medium", "Present Value Annuities", q, f"R{x_pmt:,.2f}", [
                f"R{x_pmt * 1.12:,.2f}", f"R{x_pmt * 0.88:,.2f}", f"R{x_pmt + 650:,.2f}", f"R{max(100.0, x_pmt - 650):,.2f}",
                f"R{p_loan / n_m:,.2f}", f"R{x_pmt * 1.06:,.2f}", f"R{x_pmt * 0.94:,.2f}"
            ], f"$x = \\frac{{P_v i}}{{1 - (1 + i)^{{-n}}}} = \\text{{R}}{x_pmt:,.2f}$.", "Application")
        else:
            p_cost = random.randrange(80000, 950000, 10000)
            rate = random.choice([10, 12, 14, 15, 16, 18, 20, 22, 25])
            n_yrs = random.randint(2, 8)
            i_val = rate / 100.0
            book_val = round(p_cost * ((1 - i_val) ** n_yrs), 2)
            q = f"Machinery costing R{p_cost:,} depreciates at ${rate}\\%$ p.a. on the reducing-balance method. Calculate its book value after ${n_yrs}$ years."
            add_q("medium", "Depreciation", q, f"R{book_val:,.2f}", [
                f"R{book_val * 1.1:,.2f}", f"R{book_val * 0.9:,.2f}", f"R{p_cost * (1 - i_val * n_yrs):,.2f}",
                f"R{book_val + 6000:,.2f}", f"R{max(500.0, book_val - 6000):,.2f}", f"R{p_cost:,.2f}", f"R{book_val * 1.2:,.2f}"
            ], f"$A = P(1 - i)^n = {p_cost}(1 - {i_val})^{{{n_yrs}}} = \\text{{R}}{book_val:,.2f}$.", "Application")

    # ----------------------------------------------------
    # 3. HARD QUESTIONS (Target: 200) — Genuine Parametric Formulas
    # ----------------------------------------------------
    print(f"Medium questions created: {len([q for q in questions if q['difficulty'] == 'medium'])}")

    while len([q for q in questions if q['difficulty'] == 'hard']) < 200:
        h_kind = random.choice(["balance", "sinking", "deferred", "solve_n"])

        if h_kind == "balance":
            p_loan = random.randrange(250000, 1500000, 25000)
            r_p = random.choice([8.5, 9.0, 9.5, 10.0, 10.5, 11.0, 11.5, 12.0, 12.5])
            yrs = random.choice([10, 15, 20])
            n_m = yrs * 12
            k_paid = random.randrange(24, n_m - 24, 12)
            rem = n_m - k_paid
            i_m = (r_p / 100.0) / 12.0
            # Round displayed installment first, then calculate balance from exact displayed x_pmt
            x_pmt = round((p_loan * i_m) / (1 - (1 + i_m) ** (-n_m)), 2)
            bal = round(x_pmt * (1 - (1 + i_m) ** (-rem)) / i_m, 2)
            q = (f"A loan of R{p_loan:,} is repaid by monthly installments of R{x_pmt:,.2f} at ${r_p}\\%$ p.a. compounded monthly "
                 f"over ${yrs}$ years (${n_m}$ payments). Calculate the outstanding balance immediately after the {k_paid}th payment.")
            ans = f"R{bal:,.2f}"
            wrongs = [
                f"R{round(x_pmt * rem, 2):,.2f}",
                f"R{round(bal * 0.90, 2):,.2f}",
                f"R{round(bal * 1.10, 2):,.2f}",
                f"R{round(p_loan * (rem / n_m), 2):,.2f}",
                f"R{round(bal + 18500, 2):,.2f}",
                f"R{max(5000.0, round(bal - 18500, 2)):,.2f}",
                f"R{round(x_pmt * (1 - (1 + i_m) ** (-k_paid)) / i_m, 2):,.2f}",
            ]
            expl = (f"Remaining payments = ${n_m} - {k_paid} = {rem}$. Using the displayed installment R{x_pmt:,.2f}: "
                    f"$P_v = \\frac{{{x_pmt:.2f}[1 - (1 + i)^{{-{rem}}}]}}{{i}} = \\text{{R}}{bal:,.2f}$.")
            add_q("hard", "Loan Balance", q, ans, wrongs, expl, "Analysis")

        elif h_kind == "sinking":
            p_cost = random.randrange(150000, 950000, 25000)
            inf = random.choice([5, 6, 7, 8, 9, 10])
            dep = random.choice([10, 12, 15, 18, 20])
            n_yrs = random.randint(4, 8)
            repl = round(p_cost * ((1 + inf / 100.0) ** n_yrs), 2)
            scrap = round(p_cost * ((1 - dep / 100.0) ** n_yrs), 2)
            sinking = round(repl - scrap, 2)
            q = (f"A company buys equipment for R{p_cost:,}. It depreciates at ${dep}\\%$ p.a. on a reducing-balance basis over ${n_yrs}$ years, "
                 f"while replacement cost increases by ${inf}\\%$ p.a. compound inflation. If the old equipment is traded in at scrap value, "
                 f"what net amount must a sinking fund accumulate over the ${n_yrs}$ years?")
            ans = f"R{sinking:,.2f}"
            wrongs = [
                f"R{repl:,.2f}",
                f"R{scrap:,.2f}",
                f"R{round(repl + scrap, 2):,.2f}",
                f"R{round(sinking * 1.12, 2):,.2f}",
                f"R{round(sinking * 0.88, 2):,.2f}",
                f"R{round(sinking + 15000, 2):,.2f}",
                f"R{max(5000.0, round(sinking - 15000, 2)):,.2f}",
            ]
            expl = (f"Replacement cost $= {p_cost}(1 + {inf/100})^{{{n_yrs}}} = \\text{{R}}{repl:,.2f}$. "
                    f"Scrap value $= {p_cost}(1 - {dep/100})^{{{n_yrs}}} = \\text{{R}}{scrap:,.2f}$. "
                    f"Sinking fund required $= \\text{{R}}{repl:,.2f} - \\text{{R}}{scrap:,.2f} = \\text{{R}}{sinking:,.2f}$.")
            add_q("hard", "Sinking Funds", q, ans, wrongs, expl, "Analysis")

        elif h_kind == "deferred":
            p_loan = random.randrange(120000, 900000, 20000)
            r_p = random.choice([8.0, 9.0, 10.0, 11.0, 12.0, 13.5])
            defer_m = random.choice([3, 4, 5, 6])
            n_yrs = random.choice([4, 5, 6, 8, 10])
            n_pmts = n_yrs * 12
            cap_m = defer_m - 1
            i_m = (r_p / 100.0) / 12.0
            p_cap = round(p_loan * ((1 + i_m) ** cap_m), 2)
            x_pmt = round((p_cap * i_m) / (1 - (1 + i_m) ** (-n_pmts)), 2)
            x_no_def = round((p_loan * i_m) / (1 - (1 + i_m) ** (-n_pmts)), 2)
            q = (f"A borrower takes out a loan of R{p_loan:,} at ${r_p}\\%$ p.a. compounded monthly. "
                 f"The first payment is made ${defer_m}$ months after the loan is granted, followed by ${n_pmts - 1}$ further monthly payments "
                 f"(${n_pmts}$ total payments). Calculate the required monthly repayment.")
            ans = f"R{x_pmt:,.2f}"
            wrongs = [
                f"R{x_no_def:,.2f}",
                f"R{round(x_pmt * (1 + i_m), 2):,.2f}",
                f"R{round(x_pmt * 1.12, 2):,.2f}",
                f"R{round(x_pmt * 0.88, 2):,.2f}",
                f"R{round(x_pmt + 450, 2):,.2f}",
                f"R{max(200.0, round(x_pmt - 450, 2)):,.2f}",
                f"R{round(p_loan / n_pmts, 2):,.2f}",
            ]
            expl = (f"Interest capitalizes for ${cap_m}$ months: $P_{{{cap_m}}} = \\text{{R}}{p_cap:,.2f}$. "
                    f"Then $x = \\frac{{P_{{{cap_m}}} i}}{{1 - (1 + i)^{{-{n_pmts}}}}} = \\text{{R}}{x_pmt:,.2f}$.")
            add_q("hard", "Deferred Annuities", q, ans, wrongs, expl, "Analysis")

        else:
            p_loan = random.randrange(60000, 460000, 10000)
            r_p = random.choice([8.0, 9.0, 10.0, 11.0, 12.0])
            i_m = (r_p / 100.0) / 12.0
            min_pmt = int((p_loan * i_m * 1.45) // 100) * 100 + 200
            pmt = min_pmt + random.randrange(0, 2500, 100)
            ratio = (p_loan * i_m) / pmt
            if ratio >= 0.92:
                continue
            n_exact = -math.log(1.0 - ratio) / math.log(1.0 + i_m)
            # Keep fractional part away from 0 so floor(n) is completely unambiguous
            if not (18 < n_exact < 240) or abs(n_exact - round(n_exact)) < 0.08:
                continue
            full_n = math.floor(n_exact)
            q = (f"A borrower repays a loan of R{p_loan:,} at ${r_p}\\%$ p.a. compounded monthly by making regular monthly payments of R{pmt:,}. "
                 f"How many full monthly payments of R{pmt:,} are required before a smaller final payment?")
            ans = f"{full_n} full payments"
            wrongs = [
                f"{full_n + 1} full payments",
                f"{full_n - 1} full payments",
                f"{full_n + 4} full payments",
                f"{max(5, full_n - 4)} full payments",
                f"{full_n + 8} full payments",
                f"{max(4, full_n - 8)} full payments",
                f"{int(round(p_loan / pmt))} full payments",
            ]
            expl = (f"$1 - \\frac{{{p_loan} \\cdot i}}{{{pmt}}} = (1 + i)^{{-n}} \\implies n = {n_exact:.2f}$. "
                    f"Therefore, ${full_n}$ full monthly payments are required (with a smaller final payment).")
            add_q("hard", "Loan Term (Logarithms)", q, ans, wrongs, expl, "Analysis")

    counts = {'easy': 0, 'medium': 0, 'hard': 0}
    for q in questions:
        counts[q['difficulty']] += 1

    print(f"Final Counts: {counts}")
    assert counts == {'easy': 300, 'medium': 500, 'hard': 200}, f"Counts do not match: {counts}"

    output_path = "dataset/grade12/mathematics/paper1_finance.json"
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)

    print(f"SUCCESS: {output_path} generated in {time.time()-t0:.2f}s with {len(questions)} questions.")

if __name__ == "__main__":
    generate_math_finance()
