import json
import math
import os
import random

from _math_common import (
    get_target_counts,
    make_adder,
    numeric_distractors,
    run_balanced_builders,
    unique_distractors,
)


def _rand_money(val: float) -> str:
    return f"R{val:,.2f}".replace(",", " ")


def _money_distractors(val: float, wrong_vals) -> list:
    ans = _rand_money(val)
    cands = [_rand_money(w) for w in wrong_vals if w > 0]
    for mult in (0.92, 1.08, 0.85, 1.15, 0.96, 1.04, 1.2):
        cands.append(_rand_money(val * mult))
    return unique_distractors(ans, cands)


def generate_math_finance():
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen_texts = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen_texts, counts, targets, "Financial Mathematics", "Paper 1")
    rng = random.Random(random.getrandbits(64))

    # ---------------- EASY ----------------
    def easy_simple_or_compound(r):
        P = r.randint(5, 80) * 1000
        rate = r.choice([6, 7, 7.5, 8, 8.5, 9, 10, 11, 12])
        n = r.randint(3, 12)
        i = rate / 100.0
        if r.random() < 0.5:
            A = P * (1 + i * n)
            A_comp = P * ((1 + i) ** n)
            ans = _rand_money(A)
            wrongs = _money_distractors(A, [A_comp, P * i * n, P * (1 + i) ** (n - 1), P + rate * n * 10])
            return add_q(
                "easy", "Simple Interest",
                f"Calculate the accumulated amount if {_rand_money(P)} is invested for ${n}$ years at ${rate}\\%$ p.a. simple interest.",
                ans, wrongs,
                f"$A = P(1 + in) = {P}(1 + {i} \\times {n})$ = {ans}.",
                "Knowledge",
            )
        A = P * ((1 + i) ** n)
        A_simp = P * (1 + i * n)
        ans = _rand_money(A)
        wrongs = _money_distractors(A, [A_simp, P * ((1 + i) ** (n - 1)), P * ((1 + i) ** (n + 1)), P * ((1 + i / 2) ** n)])
        return add_q(
            "easy", "Compound Interest",
            f"Calculate the final value of {_rand_money(P)} invested for ${n}$ years at ${rate}\\%$ p.a. compounded annually.",
            ans, wrongs,
            f"$A = P(1 + i)^n = {P}(1 + {i})^{{{n}}}$ = {ans}.",
            "Knowledge",
        )

    def easy_depreciation(r):
        P = r.randint(15, 60) * 10000
        rate = r.choice([10, 12, 14, 15, 18, 20])
        n = r.randint(3, 7)
        i = rate / 100.0
        if r.random() < 0.5:
            A = P * ((1 - i) ** n)
            ans = _rand_money(A)
            wrongs = _money_distractors(A, [P * max(0.05, 1 - i * n), P * ((1 + i) ** n), P * ((1 - i) ** (n - 1)), P - A])
            return add_q(
                "easy", "Depreciation",
                f"A delivery vehicle worth {_rand_money(P)} depreciates at ${rate}\\%$ p.a. on a reducing-balance basis. Calculate its book value after ${n}$ years.",
                ans, wrongs,
                f"$A = P(1 - i)^n = {P}(1 - {i})^{{{n}}}$ = {ans}.",
                "Knowledge",
            )
        A = P * (1 - i * n)
        if A <= 0:
            return False
        ans = _rand_money(A)
        wrongs = _money_distractors(A, [P * ((1 - i) ** n), P - A, P * (1 + i * n), A + P * i])
        return add_q(
            "easy", "Depreciation",
            f"Office equipment costing {_rand_money(P)} depreciates at ${rate}\\%$ p.a. on the straight-line method. Determine its book value after ${n}$ years.",
            ans, wrongs,
            f"$A = P(1 - in) = {P}(1 - {i} \\times {n})$ = {ans}.",
            "Knowledge",
        )

    def easy_compounding_periods(r):
        nom = r.choice([6, 8, 9, 10, 12, 15, 18])
        label, m = r.choice([("monthly", 12), ("quarterly", 4), ("semi-annually", 2)])
        yrs = r.randint(2, 8)
        if r.random() < 0.5:
            P = r.randint(10, 50) * 1000
            A = P * ((1 + (nom / 100.0) / m) ** (m * yrs))
            ans = _rand_money(A)
            wrongs = _money_distractors(A, [P * ((1 + nom / 100.0) ** yrs), P * (1 + (nom / 100.0) * yrs), P * ((1 + (nom / 100.0) / m) ** yrs)])
            return add_q(
                "easy", "Compounding Periods",
                f"Calculate the future value of {_rand_money(P)} invested for ${yrs}$ years at ${nom}\\%$ p.a. compounded {label}.",
                ans, wrongs,
                f"With $m = {m}$, $i = \\frac{{{round(nom / 100.0, 6):g}}}{{{m}}}$ and $n = {yrs} \\times {m} = {yrs * m}$, giving $A =$ {ans}.",
                "Routine Procedures",
            )
        n_total = yrs * m
        ans, wrongs = numeric_distractors(n_total, decimals=0, allow_negative=False)
        return add_q(
            "easy", "Compounding Periods",
            f"An investment runs for ${yrs}$ years with interest compounded {label}. How many compounding periods $n$ occur in total?",
            ans, wrongs,
            f"${yrs} \\text{{ years}} \\times {m} = {n_total}$ compounding periods.",
            "Knowledge",
        )

    # ---------------- MEDIUM ----------------
    def med_effective_rate(r):
        nom = r.choice([6.5, 7.2, 8, 8.4, 9, 9.6, 10.5, 11.4, 12, 13.5])
        label, m = r.choice([("monthly", 12), ("quarterly", 4), ("semi-annually", 2)])
        i_eff = ((1 + (nom / 100.0) / m) ** m - 1) * 100.0
        ans = f"{i_eff:.2f}%"
        wrongs = unique_distractors(
            ans,
            [
                f"{nom:.2f}%",
                f"{i_eff + 0.35:.2f}%",
                f"{i_eff - 0.35:.2f}%",
                f"{(nom / m):.2f}%",
                f"{i_eff + 1.10:.2f}%",
            ],
        )
        return add_q(
            "medium", "Effective Rates",
            f"Determine the effective annual interest rate (correct to TWO decimal places) equivalent to a nominal rate of ${nom}\\%$ p.a. compounded {label}.",
            ans, wrongs,
            f"$1 + i_{{\\text{{eff}}}} = \\left(1 + \\frac{{{round(nom / 100.0, 6):g}}}{{{m}}}\\right)^{{{m}}} \\implies i_{{\\text{{eff}}}} = {i_eff:.2f}\\%$.",
            "Routine Procedures",
        )

    def med_fv_annuity(r):
        x = r.randint(4, 30) * 250
        rate = r.choice([6, 7.5, 8, 9, 9.6, 10.2, 12])
        yrs = r.randint(3, 10)
        i = (rate / 100.0) / 12.0
        n = yrs * 12
        F = x * (((1 + i) ** n - 1) / i)
        ans = _rand_money(F)
        wrongs = _money_distractors(F, [x * n, x * (1 - (1 + i) ** (-n)) / i, F * (1 + i), x * (((1 + rate / 100.0) ** yrs - 1) / (rate / 100.0))])
        return add_q(
            "medium", "Future Value Annuities",
            f"Starting one month from now, equal monthly deposits of {_rand_money(x)} are made into an account earning ${rate}\\%$ p.a. compounded monthly for ${yrs}$ years. Calculate the accumulated value immediately after the last deposit.",
            ans, wrongs,
            f"$F = \\frac{{x[(1 + i)^n - 1]}}{{i}}$ with $x = {x}, i = \\frac{{{round(rate / 100.0, 6):g}}}{{12}}, n = {n}$ yields {ans}.",
            "Routine Procedures",
        )

    def med_pv_annuity(r):
        loan = r.randint(8, 90) * 10000
        rate = r.choice([8.5, 9, 9.5, 10, 10.5, 11, 12, 13.2])
        yrs = r.choice([4, 5, 10, 15, 20])
        i = (rate / 100.0) / 12.0
        n = yrs * 12
        x = loan * i / (1 - (1 + i) ** (-n))
        ans = _rand_money(x)
        wrongs = _money_distractors(x, [loan / n, loan * i / ((1 + i) ** n - 1), x * 1.12, x * 0.88])
        return add_q(
            "medium", "Present Value Annuities",
            f"A loan of {_rand_money(loan)} is repaid in equal monthly instalments over ${yrs}$ years starting one month after the loan is granted, at ${rate}\\%$ p.a. compounded monthly. Calculate the monthly instalment.",
            ans, wrongs,
            f"$x = \\frac{{P \\cdot i}}{{1 - (1 + i)^{{-n}}}}$ with $P = {loan}, n = {n}, i = \\frac{{{round(rate / 100.0, 6):g}}}{{12}}$ gives {ans}.",
            "Routine Procedures",
        )

    def med_solve_n_logs(r):
        P = r.randint(10, 50) * 1000
        mult = r.choice([1.8, 2.0, 2.5, 3.0])
        A = P * mult
        rate = r.choice([6, 7.5, 8, 9, 10, 12])
        label, m = r.choice([("annually", 1), ("quarterly", 4), ("monthly", 12)])
        i = (rate / 100.0) / m
        n_periods = math.log(A / P) / math.log(1 + i)
        yrs = n_periods / m
        ans = f"{yrs:.2f} years"
        wrongs = unique_distractors(
            ans,
            [
                f"{n_periods:.2f} years" if m > 1 else f"{(A - P) / (P * i):.2f} years",
                f"{yrs + 1.25:.2f} years",
                f"{max(0.5, yrs - 1.25):.2f} years",
                f"{yrs * 0.8:.2f} years",
                f"{yrs * 1.2:.2f} years",
            ],
        )
        return add_q(
            "medium", "Loan Term (Logarithms)",
            f"How many years (correct to TWO decimal places) will it take {_rand_money(P)} to grow to {_rand_money(A)} at ${rate}\\%$ p.a. compounded {label}?",
            ans, wrongs,
            f"${A} = {P}(1 + {i:.6f})^{{{m}t}} \\implies {m}t = \\frac{{\\ln({mult})}}{{\\ln(1 + {i:.6f})}} = {n_periods:.2f} \\implies t = {yrs:.2f}$ years.",
            "Complex Procedures",
        )

    def med_find_interest_rate(r):
        P = r.randint(12, 45) * 1000
        A = round(P * r.uniform(1.35, 2.1), 2)
        yrs = r.randint(4, 9)
        label, m = r.choice([("annually", 1), ("semi-annually", 2), ("monthly", 12)])
        n = yrs * m
        i_nom = m * ((A / P) ** (1.0 / n) - 1.0) * 100.0
        ans = f"{i_nom:.2f}% p.a."
        wrongs = unique_distractors(
            ans,
            [
                f"{(i_nom / m):.2f}% p.a." if m > 1 else f"{((A / P - 1) / yrs) * 100:.2f}% p.a.",
                f"{i_nom + 1.15:.2f}% p.a.",
                f"{max(0.5, i_nom - 1.15):.2f}% p.a.",
                f"{i_nom + 2.25:.2f}% p.a.",
                f"{max(0.25, i_nom - 2.25):.2f}% p.a.",
                f"{((A / P - 1) / yrs) * 100:.2f}% p.a.",
            ],
        )
        return add_q(
            "medium", "Interest Rates",
            f"Calculate the annual nominal interest rate (correct to TWO decimal places), compounded {label}, required for {_rand_money(P)} to accumulate to {_rand_money(A)} in ${yrs}$ years.",
            ans, wrongs,
            f"$1 + \\frac{{r}}{{{m}}} = \\left(\\frac{{{A}}}{{{P}}}\\right)^{{\\frac{{1}}{{{n}}}}} \\implies r = {i_nom:.2f}\\%$ p.a.",
            "Complex Procedures",
        )

    # ---------------- HARD ----------------
    def hard_outstanding_balance(r):
        P = r.randint(25, 120) * 10000
        rate = r.choice([8.5, 9, 9.6, 10.2, 11.4, 12])
        yrs = r.choice([10, 15, 20])
        k = r.choice([24, 36, 48, 60, 72])
        n = yrs * 12
        i = (rate / 100.0) / 12.0
        x = round(P * i / (1 - (1 + i) ** (-n)), 2)
        rem = n - k
        # Using exact displayed instalment x with PV remaining:
        bal = x * (1 - (1 + i) ** (-rem)) / i
        bal_alt = P * ((1 + i) ** k) - x * (((1 + i) ** k - 1) / i)
        ans = _rand_money(bal)
        wrongs = _money_distractors(bal, [P - x * k, bal * 1.1, bal * 0.9, x * k])
        return add_q(
            "hard", "Loan Balance",
            f"A home loan of {_rand_money(P)} is repaid over ${yrs}$ years at ${rate}\\%$ p.a. compounded monthly with a monthly instalment of {_rand_money(x)}. Calculate the outstanding balance immediately after the ${k}^{{\\text{{th}}}}$ payment.",
            ans, wrongs,
            f"Remaining payments $= {n} - {k} = {rem}$. $B = x\\frac{{1 - (1 + i)^{{-{rem}}}}}{{i}}$ = {ans} (matches forward accumulation $\\approx$ {_rand_money(bal_alt)}).",
            "Complex Procedures",
        )

    def hard_deferred_annuity(r):
        P = r.randint(15, 80) * 10000
        rate = r.choice([9, 10.2, 10.8, 12, 12.6])
        defer_m = r.choice([3, 4, 5, 6])
        pay_yrs = r.choice([4, 5, 6, 8])
        i = (rate / 100.0) / 12.0
        n = pay_yrs * 12
        # Deferred by defer_m months means first payment happens at month (defer_m + 1),
        # so P grows for defer_m months before becoming the PV of the n-payment annuity.
        P_grown = P * ((1 + i) ** defer_m)
        x = P_grown * i / (1 - (1 + i) ** (-n))
        no_defer_x = P * i / (1 - (1 + i) ** (-n))
        ans = _rand_money(x)
        wrongs = _money_distractors(x, [no_defer_x, P * ((1 + i) ** (defer_m + 1)) * i / (1 - (1 + i) ** (-n)), P * ((1 + i) ** (defer_m - 1)) * i / (1 - (1 + i) ** (-n))])
        return add_q(
            "hard", "Deferred Annuities",
            f"A borrower takes a loan of {_rand_money(P)} at ${rate}\\%$ p.a. compounded monthly. Due to a grace period, the first of ${n}$ equal monthly instalments is paid at the end of month ${defer_m + 1}$. Calculate the monthly instalment.",
            ans, wrongs,
            f"The loan accumulates interest for ${defer_m}$ months to {_rand_money(P_grown)} one month before the first payment. Solving PV annuity with $n = {n}$ gives $x =$ {ans}.",
            "Problem Solving",
        )

    def hard_sinking_fund(r):
        old_cost = r.randint(25, 90) * 10000
        infl = r.choice([5, 6, 7, 8])
        dep_rate = r.choice([12, 15, 18, 20])
        yrs = r.choice([4, 5, 6])
        fund_rate = r.choice([8.4, 9, 9.6, 10.2, 10.8])
        new_cost = old_cost * ((1 + infl / 100.0) ** yrs)
        scrap = old_cost * ((1 - dep_rate / 100.0) ** yrs)
        target_f = new_cost - scrap
        i = (fund_rate / 100.0) / 12.0
        n = yrs * 12
        x = target_f * i / ((1 + i) ** n - 1)
        ans = _rand_money(x)
        wrongs = _money_distractors(
            x,
            [
                new_cost * i / ((1 + i) ** n - 1),
                (new_cost + scrap) * i / ((1 + i) ** n - 1),
                (old_cost - scrap) * i / ((1 + i) ** n - 1),
                target_f / n,
            ],
        )
        return add_q(
            "hard", "Sinking Funds",
            f"A printer bought a machine for {_rand_money(old_cost)}. Replacement cost inflates at ${infl}\\%$ p.a., while the old machine depreciates at ${dep_rate}\\%$ p.a. on reducing balance and is sold for scrap after ${yrs}$ years. Calculate the monthly sinking fund deposit (starting in 1 month at ${fund_rate}\\%$ p.a. compounded monthly) needed to replace it.",
            ans, wrongs,
            f"New cost = {_rand_money(new_cost)}; scrap = {_rand_money(scrap)}; sinking fund target = {_rand_money(target_f)}. Solving FV annuity for ${n}$ deposits gives $x =$ {ans}.",
            "Problem Solving",
        )

    def hard_final_smaller_payment(r):
        P = r.randint(15, 55) * 10000
        rate = r.choice([9.6, 10.2, 10.8, 12, 13.2])
        i = (rate / 100.0) / 12.0
        # Choose a clean round repayment greater than P*i
        min_x = P * i * 1.4
        x = math.ceil(min_x / 500.0) * 500.0 + r.choice([500, 1000, 1500, 2000])
        n_exact = -math.log(1 - P * i / x) / math.log(1 + i)
        n_full = int(math.floor(n_exact))
        if n_exact - n_full < 0.08 or n_full < 12:
            return False
        bal_after_full = P * ((1 + i) ** n_full) - x * (((1 + i) ** n_full - 1) / i)
        final_pay = bal_after_full * (1 + i)
        ans = _rand_money(final_pay)
        wrongs = _money_distractors(
            final_pay,
            [bal_after_full, (n_exact - n_full) * x, x - bal_after_full, x],
        )
        return add_q(
            "hard", "Final Smaller Payment",
            f"A loan of {_rand_money(P)} at ${rate}\\%$ p.a. compounded monthly is repaid in monthly instalments of {_rand_money(x)}, followed by one final smaller payment 1 month after the last full instalment. Calculate the value of the final smaller payment.",
            ans, wrongs,
            f"$n = {n_exact:.4f}$, so there are ${n_full}$ full payments. Balance after ${n_full}$ payments is {_rand_money(bal_after_full)}; with 1 month's interest, final payment = {ans}.",
            "Problem Solving",
        )

    def hard_immediate_fv_n_plus_1(r):
        x = r.randint(3, 20) * 500
        rate = r.choice([7.2, 8.4, 9, 9.6, 10.8, 12])
        yrs = r.choice([3, 4, 5, 6])
        i = (rate / 100.0) / 12.0
        n_months = yrs * 12
        # Immediate deposit at t=0 AND final deposit at t=n_months => (n_months + 1) deposits!
        n_deps = n_months + 1
        F = x * (((1 + i) ** n_deps - 1) / i)
        F_n = x * (((1 + i) ** n_months - 1) / i)
        F_1m_wait = F_n * (1 + i)
        ans = _rand_money(F)
        wrongs = _money_distractors(F, [F_n, F_1m_wait, x * n_deps, x * (((1 + i) ** (n_deps + 1) - 1) / i)])
        return add_q(
            "hard", "Future Value Annuities",
            f"{_rand_money(x)} is deposited into a savings account immediately ($t = 0$) and then at the end of every month for ${yrs}$ years, including a final deposit at the end of year ${yrs}$. If interest is ${rate}\\%$ p.a. compounded monthly, calculate the accumulated balance immediately after the final deposit.",
            ans, wrongs,
            f"Because a deposit occurs at $t = 0$ as well as all ${n_months}$ month-ends, there are $n = {n_deps}$ deposits, giving $F =$ {ans}.",
            "Problem Solving",
        )

    def hard_timeline_rate_change(r):
        P = r.randint(20, 80) * 1000
        r1 = r.choice([7.5, 8, 8.5, 9])
        r2 = r.choice([9.6, 10.2, 10.8, 11.4, 12])
        y1 = r.choice([2, 3])
        y2 = r.choice([2, 3, 4])
        dep = r.randint(5, 25) * 1000
        i1 = (r1 / 100.0) / 4.0 # quarterly
        i2 = (r2 / 100.0) / 12.0 # monthly
        step1 = P * ((1 + i1) ** (y1 * 4)) + dep
        final_a = step1 * ((1 + i2) ** (y2 * 12))
        ans = _rand_money(final_a)
        wrongs = _money_distractors(
            final_a,
            [
                (P * ((1 + i1) ** (y1 * 4))) * ((1 + i2) ** (y2 * 12)) + dep,
                (P + dep) * ((1 + i1) ** (y1 * 4)) * ((1 + i2) ** (y2 * 12)),
                step1 * ((1 + i1) ** (y2 * 4)),
            ],
        )
        return add_q(
            "hard", "Timelines",
            f"{_rand_money(P)} is invested for ${y1 + y2}$ years. For the first ${y1}$ years, interest is ${r1}\\%$ p.a. compounded quarterly; at the end of year ${y1}$, an extra {_rand_money(dep)} is deposited and the rate changes to ${r2}\\%$ p.a. compounded monthly for the remaining ${y2}$ years. Calculate the final accumulated value.",
            ans, wrongs,
            f"After ${y1}$ years + deposit: {_rand_money(step1)}. Compounding monthly for ${y2}$ years gives {ans}.",
            "Complex Procedures",
        )

    builders = {
        "easy": [easy_simple_or_compound, easy_depreciation, easy_compounding_periods],
        "medium": [med_effective_rate, med_fv_annuity, med_pv_annuity, med_solve_n_logs, med_find_interest_rate],
        "hard": [hard_outstanding_balance, hard_deferred_annuity, hard_sinking_fund, hard_final_smaller_payment, hard_immediate_fv_n_plus_1, hard_timeline_rate_change],
    }
    run_balanced_builders(builders, targets, counts, rng)

    os.makedirs("dataset/grade12/mathematics", exist_ok=True)
    output_path = "dataset/grade12/mathematics/paper1_finance.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    generate_math_finance()
