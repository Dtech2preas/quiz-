import json
import math
import random
import os
import time

def generate_math_calculus():
    print("Generating Grade 12 Mathematics: Differential Calculus...")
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
        q_id = f"MATH_P1_CALC_{len(questions)+1:04d}"
        questions.append({
            "id": q_id,
            "topic": "Differential Calculus",
            "question": q_text,
            "correct_answer": correct,
            "wrong_answers_pool": clean_wrongs[:8],
            "explanation": explanation.strip(),
            "difficulty": difficulty,
            "tags": {
                "grade": "12",
                "subject": "Mathematics",
                "topic": "Calculus",
                "subtopic": subtopic,
                "cognitive_level": cognitive,
                "difficulty": difficulty
            }
        })
        return True

    def get_w_ints(val, count=8):
        w = set()
        for delta in [-1, 1, -2, 2, -3, 3, val + 4, val - 4, -val if val != 0 else 5]:
            if delta != val:
                w.add(str(delta))
        cand_list = list(w)
        while len(cand_list) < count:
            extra = val + random.randint(10, 40) * random.choice([1, -1])
            if extra != val and str(extra) not in cand_list:
                cand_list.append(str(extra))
        return cand_list[:count]

    # ----------------------------------------------------
    # 1. EASY QUESTIONS (Target: 300)
    # ----------------------------------------------------
    calc_rules = [
        ("What is the formal definition of the derivative $f'(x)$ from First Principles?", "f'(x) = \\lim_{h \\to 0} \\frac{f(x + h) - f(x)}{h}", [
            "f'(x) = \\lim_{h \\to 0} \\frac{f(x + h) + f(x)}{h}", "f'(x) = \\frac{f(x + h) - f(x)}{h}",
            "f'(x) = \\lim_{x \\to 0} \\frac{f(x + h) - f(x)}{h}", "f'(x) = \\lim_{h \\to \\infty} \\frac{f(x + h) - f(x)}{h}",
            "f'(x) = \\lim_{h \\to 0} \\frac{f(x) - f(h)}{h}", "f'(x) = \\frac{df}{dx} = \\frac{f(x)}{x}"
        ], "The definition of the derivative from first principles is $f'(x) = \\lim_{h \\to 0} \\frac{f(x + h) - f(x)}{h}$."),

        ("What is the derivative with respect to $x$ of a constant value $c$ (i.e. $\\frac{d}{dx}[c]$)?", "0", [
            "1", "c", "x", "cx", "c - 1", "\\infty", "-1"
        ], "The derivative of any constant is zero because its rate of change is zero."),

        ("What is the derivative of $f(x) = x^n$ with respect to $x$ according to the power rule?", "n x^{n-1}", [
            "n x^n", "(n - 1)x^n", "\\frac{x^{n+1}}{n+1}", "n x^{n+1}", "x^{n-1}", "n^2 x^{n-1}", "nx"
        ], "By the power rule of differentiation, $\\frac{d}{dx}[x^n] = n x^{n-1}$."),

        ("At any stationary (turning) point on the graph of a differentiable curve $y = f(x)$, what is the value of the gradient $f'(x)$?", "f'(x) = 0", [
            "f'(x) = 1", "f'(x) > 0", "f'(x) < 0", "f'(x) = \\infty", "f''(x) = 0", "f'(x) = -1", "f(x) = 0"
        ], "At stationary points, the tangent to the curve is horizontal, meaning the gradient is zero: $f'(x) = 0$."),

        ("At a point of inflection on a curve $y = f(x)$ where concavity changes, what must be true about the second derivative?", "f''(x) = 0 (and concavity changes sign)", [
            "f'(x) = 0", "f''(x) > 0 always", "f''(x) < 0 always", "f(x) = 0", "f'(x) = 1", "f''(x) = 1"
        ], "A point of inflection occurs where the second derivative equals zero and changes sign: $f''(x) = 0$.")
    ]
    for q, ans, wrongs, expl in calc_rules:
        add_q("easy", "Calculus Theory", q, ans, wrongs, expl)

    # Easy Polynomial Derivatives: d/dx [a*x^2 + b*x + c] = 2a*x + b
    for a in [1, 2, 3, 4, 5, -1, -2, -3]:
        for b in [-6, -4, -2, 1, 2, 3, 5, 7]:
            c = random.randint(-15, 15)
            q = f"Differentiate with respect to $x$: $f(x) = {a if a!=1 and a!=-1 else ('-' if a==-1 else '')}x^2 {'+' if b>=0 else '-'} {abs(b)}x {'+' if c>=0 else '-'} {abs(c)}$."
            
            coeff = 2 * a
            corr_ans = f"{coeff if coeff!=1 and coeff!=-1 else ('-' if coeff==-1 else '')}x {'+' if b>=0 else '-'} {abs(b)}"
            wrongs_ans = [
                f"{coeff if coeff!=1 and coeff!=-1 else ('-' if coeff==-1 else '')}x {'-' if b>=0 else '+'} {abs(b)}",
                f"{a}x {'+' if b>=0 else '-'} {abs(b)}",
                f"{coeff}x",
                f"{coeff}x {'+' if b>=0 else '-'} {abs(b)}x",
                f"{a}x^2 {'+' if b>=0 else '-'} {abs(b)}",
                f"{coeff if coeff!=1 else ''}x {'+' if c>=0 else '-'} {abs(c)}",
                f"{coeff + 1}x {'+' if b>=0 else '-'} {abs(b)}"
            ]
            add_q("easy", "Rules of Differentiation", q, corr_ans, wrongs_ans, f"$\\frac{{d}}{{dx}}[{a}x^2 {'+' if b>=0 else '-'} {abs(b)}x {'+' if c>=0 else '-'} {abs(c)}] = 2({a})x {'+' if b>=0 else '-'} {abs(b)} = {corr_ans}$.")
            if len([q for q in questions if q['difficulty'] == 'easy']) >= 200: break
        if len([q for q in questions if q['difficulty'] == 'easy']) >= 200: break

    # Top up easy to 300 with parametric polynomial derivatives (no counter tags)
    while len([q for q in questions if q['difficulty'] == 'easy']) < 300:
        c1 = random.choice([2, 3, 4, 5, 6, 7, 8, -2, -3, -4])
        n_p = random.choice([3, 4, 5, 6, 7])
        c2 = random.choice([-9, -7, -5, -3, -1, 1, 2, 4, 6, 8])
        m_p = random.choice([1, 2])
        term2_q = f"{'+' if c2 >= 0 else '-'} {abs(c2)}x" if m_p == 1 else f"{'+' if c2 >= 0 else '-'} {abs(c2)}x^2"
        d_c1 = c1 * n_p
        if m_p == 1:
            ans_p = f"{d_c1}x^{{{n_p - 1}}} {'+' if c2 >= 0 else '-'} {abs(c2)}"
        else:
            d_c2 = c2 * 2
            ans_p = f"{d_c1}x^{{{n_p - 1}}} {'+' if d_c2 >= 0 else '-'} {abs(d_c2)}x"
        q = f"Find $\\frac{{d}}{{dx}}[{c1}x^{{{n_p}}} {term2_q}]$."
        add_q("easy", "Rules of Differentiation", q, ans_p, [
            f"{c1}x^{{{n_p - 1}}} {'+' if c2 >= 0 else '-'} {abs(c2)}",
            f"{d_c1}x^{{{n_p}}} {'+' if c2 >= 0 else '-'} {abs(c2)}",
            f"{d_c1}x^{{{n_p - 1}}} {'-' if c2 >= 0 else '+'} {abs(c2)}",
            f"{c1 + n_p}x^{{{n_p - 1}}} {'+' if c2 >= 0 else '-'} {abs(c2)}",
            f"{d_c1 * 2}x^{{{n_p - 1}}}",
            f"{d_c1}x^{{{n_p - 1}}}",
            f"{c1}x^{{{n_p + 1}}}",
        ], f"Differentiate term by term using the power rule: $\\frac{{d}}{{dx}} = {ans_p}$.")

    # ----------------------------------------------------
    # 2. MEDIUM QUESTIONS (Target: 500)
    # ----------------------------------------------------
    print(f"Easy questions created: {len([q for q in questions if q['difficulty'] == 'easy'])}")

    # A. Tangent gradient to cubic: f(x) = a x^3 + b x^2 + c x + d at x = x0
    for a in [1, -1, 2]:
        for b in [-3, 0, 3]:
            for c in [-6, 2, 5]:
                for x0 in [-2, -1, 1, 2, 3]:
                    # f'(x) = 3a x^2 + 2b x + c
                    m_val = 3 * a * (x0 ** 2) + 2 * b * x0 + c
                    q = f"Calculate the gradient of the tangent to the cubic curve $f(x) = {a if a!=1 and a!=-1 else ('-' if a==-1 else '')}x^3 {'+' if b>=0 else '-'} {abs(b)}x^2 {'+' if c>=0 else '-'} {abs(c)}x + 4$ at the point where $x = {x0}$."
                    add_q("medium", "Tangents to Curves", q, str(m_val), get_w_ints(m_val), f"$f'(x) = {3*a}x^2 {'+' if 2*b>=0 else '-'} {abs(2*b)}x {'+' if c>=0 else '-'} {abs(c)}$. At $x = {x0}$, $m = f'({x0}) = {m_val}$.", "Application")

    # B. Stationary points of cubic: f'(x) = 3(x - r1)(x - r2) = 3(x^2 - (r1+r2)x + r1*r2) = 3x^2 - 3(r1+r2)x + 3*r1*r2
    for r1 in [-3, -2, -1, 1, 2]:
        for r2 in [1, 2, 3, 4]:
            if r1 >= r2: continue
            sum_r = r1 + r2
            prod_r = r1 * r2
            
            # f(x) = x^3 - (3/2)*sum_r x^2 + 3*prod_r x + 1 => f'(x) = 3x^2 - 3*sum_r x + 3*prod_r
            # To have integer coefficients in f(x), let sum_r be even:
            if sum_r % 2 == 0:
                b_coeff = -(3 * sum_r) // 2
                c_coeff = 3 * prod_r
                b_sgn = '+' if b_coeff >= 0 else '-'
                c_sgn = '+' if c_coeff >= 0 else '-'
                
                q = f"Find the x-coordinates of the stationary points of the function $f(x) = x^3 {b_sgn} {abs(b_coeff)}x^2 {c_sgn} {abs(c_coeff)}x - 5$."
                ans_str = f"x = {r1} and x = {r2}"
                wrongs_str = [
                    f"x = {-r1} and x = {-r2}", f"x = {r1} and x = {-r2}", f"x = {-r1} and x = {r2}",
                    f"x = {r1 + 1} and x = {r2 - 1}", f"x = {r1} only", f"x = {r2} only", f"x = 0 and x = {r2}"
                ]
                add_q("medium", "Stationary Points", q, ans_str, wrongs_str, f"$f'(x) = 3x^2 {b_sgn} {abs(2*b_coeff)}x {c_sgn} {abs(c_coeff)} = 0 \\implies 3(x - {r1})(x - {r2}) = 0 \\implies {ans_str}$.", "Application")

    # C. Point of inflection: f''(x) = 0 => 6a x + 2b = 0 => x = -b / (3a)
    for a in [1, 2, -1]:
        for x_poi in [-3, -2, -1, 1, 2, 3]:
            # x = -b / (3a) => b = -3 * a * x_poi
            b = -3 * a * x_poi
            b_sgn = '+' if b >= 0 else '-'
            q = f"Find the x-coordinate of the point of inflection of the curve $f(x) = {a if a!=1 and a!=-1 else ('-' if a==-1 else '')}x^3 {b_sgn} {abs(b)}x^2 + 4x - 1$."
            add_q("medium", "Points of Inflection", q, str(x_poi), get_w_ints(x_poi), f"$f'(x) = {3*a}x^2 + {2*b}x + 4$, $f''(x) = {6*a}x + {2*b} = 0 \\implies x = {x_poi}$.", "Application")

    # Top up medium to 500 with wide distinct parametric tangent curves (no counters)
    while len([q for q in questions if q['difficulty'] == 'medium']) < 500:
        a_val = random.choice([1, 2, 3, 4, 5, -1, -2, -3, -4])
        c_val = random.choice([-9, -7, -5, -3, -2, 2, 3, 4, 6, 8, 10])
        k_val = random.randint(-8, 8)
        x_pt = random.choice([-4, -3, -2, -1, 1, 2, 3, 4, 5])
        m_calc = 2 * a_val * x_pt + c_val
        k_part = f" {'+' if k_val >= 0 else '-'} {abs(k_val)}" if k_val != 0 else ""
        a_str = "-" if a_val == -1 else ("" if a_val == 1 else str(a_val))
        q = f"Determine the gradient of the tangent to $y = {a_str}x^2 {'+' if c_val >= 0 else '-'} {abs(c_val)}x{k_part}$ at $x = {x_pt}$."
        add_q("medium", "Tangents to Curves", q, str(m_calc), get_w_ints(m_calc),
              f"$\\frac{{dy}}{{dx}} = {2*a_val}x {'+' if c_val >= 0 else '-'} {abs(c_val)}$. At $x = {x_pt}$, $m = {m_calc}$.", "Application")

    # ----------------------------------------------------
    # 3. HARD QUESTIONS (Target: 200) — Genuine Parametric Optimization & Curve Analysis
    # ----------------------------------------------------
    print(f"Medium questions created: {len([q for q in questions if q['difficulty'] == 'medium'])}")

    while len([q for q in questions if q['difficulty'] == 'hard']) < 200:
        h_kind = random.choice(["three_roots", "monotone", "box_opt", "kinematics", "concavity"])

        if h_kind == "three_roots":
            x1 = random.randint(-4, 0)
            x2 = random.randint(1, 5)
            y_min = random.randint(-35, -3)
            y_max = random.randint(3, 35)
            q = (f"A cubic function $f(x)$ has local turning points at $({x1}; {y_max})$ and $({x2}; {y_min})$. "
                 f"For which values of $k$ will the equation $f(x) = k$ have three distinct real roots?")
            ans = f"{y_min} < k < {y_max}"
            wrongs = [
                f"k < {y_min} or k > {y_max}", f"{x1} < k < {x2}", f"k = {y_min} or k = {y_max}",
                f"{y_min} <= k <= {y_max}", f"k > 0", f"k < {y_max}", f"k > {y_min}",
            ]
            expl = f"A horizontal line $y = k$ cuts the cubic in three distinct points when $k$ lies strictly between the local minimum and maximum: ${y_min} < k < {y_max}$."
            add_q("hard", "Optimization & Curve Sketching", q, ans, wrongs, expl, "Analysis")

        elif h_kind == "monotone":
            a = random.choice([3, 6])
            r1 = random.randint(-6, 1)
            r2 = random.randint(r1 + 2, 7)
            s1 = f"- {r1}" if r1 > 0 else (f"+ {abs(r1)}" if r1 < 0 else "")
            s2 = f"- {r2}" if r2 > 0 else (f"+ {abs(r2)}" if r2 < 0 else "")
            f1 = f"(x {s1})" if s1 else "x"
            f2 = f"(x {s2})" if s2 else "x"
            want_dec = random.choice([True, False])
            if want_dec:
                q = f"A cubic function has derivative $f'(x) = {a}{f1}{f2}$. On which interval is $f(x)$ strictly decreasing?"
                ans = f"{r1} < x < {r2}"
                wrongs = [f"x < {r1} or x > {r2}", f"{-r2} < x < {-r1}", f"x > {r2}", f"x < {r1}", f"{r1} <= x <= {r2}", "x in R"]
                expl = f"$f(x)$ decreases where $f'(x) < 0$, between the critical values: ${r1} < x < {r2}$."
            else:
                q = f"A cubic function has derivative $f'(x) = {a}{f1}{f2}$. On which intervals is $f(x)$ strictly increasing?"
                ans = f"x < {r1} or x > {r2}"
                wrongs = [f"{r1} < x < {r2}", f"x < {-r2} or x > {-r1}", f"x > {r1}", f"x < {r2}", f"{r1} <= x <= {r2}", "x in R"]
                expl = f"$f(x)$ increases where $f'(x) > 0$, outside the critical values: $x < {r1}$ or $x > {r2}$."
            add_q("hard", "Optimization & Curve Sketching", q, ans, wrongs, expl, "Analysis")

        elif h_kind == "box_opt":
            # Construct sheets from clean quadratic stationary roots: 12x^2 - 4(L+W)x + L*W = 0
            # Choose L = 6*k + W? Simpler: pick valid integer/half-integer L, W from wide scan
            L = random.randint(12, 48)
            W = random.randint(10, L)
            disc = (L + W) ** 2 - 3 * L * W
            x_opt = round(((L + W) - math.sqrt(disc)) / 6.0, 2)
            if x_opt < 1.0 or x_opt >= W / 2.0:
                continue
            q = (f"An open rectangular box is formed from a rectangular sheet of metal measuring ${L}$ cm by ${W}$ cm by cutting equal squares of side length $x$ cm "
                 f"from each corner and folding up the sides. What value of $x$ (to 2 decimal places) maximizes the volume?")
            ans = f"x = {x_opt:.2f} cm"
            wrongs = [
                f"x = {round(x_opt + 1.25, 2):.2f} cm", f"x = {round(max(0.5, x_opt - 1.15), 2):.2f} cm",
                f"x = {round(W / 2.0, 2):.2f} cm", f"x = {round((L + W) / 6.0, 2):.2f} cm",
                f"x = {round(((L + W) + math.sqrt(disc)) / 6.0, 2):.2f} cm", f"x = {round(x_opt * 1.4, 2):.2f} cm",
            ]
            expl = f"$V(x) = x({L} - 2x)({W} - 2x)$. Setting $V'(x) = 12x^2 - 4({L + W})x + {L * W} = 0$ and taking $x < {W/2:.1f}$ gives $x = {x_opt:.2f}$ cm."
            add_q("hard", "Optimization & Curve Sketching", q, ans, wrongs, expl, "Analysis")

        elif h_kind == "kinematics":
            t1 = random.randint(1, 5)
            t2 = random.randint(t1 + 1, 9)
            d_const = random.randint(1, 15)
            b_coef = 3 * (t1 + t2)
            c_coef = 6 * t1 * t2
            q = (f"The displacement of a particle along a straight line is $s(t) = 2t^3 - {b_coef}t^2 + {c_coef}t + {d_const}$ (metres, $t \\ge 0$). "
                 f"At what times $t$ is the particle momentarily at rest?")
            ans = f"t = {t1} s and t = {t2} s"
            wrongs = [
                f"t = {t1} s", f"t = {t2} s", f"t = {t1 + 1} s and t = {t2 + 1} s",
                f"t = {t1 + t2} s", f"t = 0 s and t = {t2} s", f"t = {max(1, t1 - 1)} s and t = {t2 + 2} s",
            ]
            expl = f"$v(t) = s'(t) = 6t^2 - {2*b_coef}t + {c_coef} = 6(t - {t1})(t - {t2}) = 0 \\implies t = {t1}$ s and $t = {t2}$ s."
            add_q("hard", "Optimization & Curve Sketching", q, ans, wrongs, expl, "Analysis")

        else:
            a = random.choice([1, 2, 3, -1, -2, -3])
            x_inf = random.randint(-6, 6)
            b = -3 * a * x_inf
            c = random.choice([-7, -5, -3, -1, 1, 2, 4, 6])
            d = random.randint(-9, 9)
            a_s = "-" if a == -1 else ("" if a == 1 else str(a))
            b_p = f" {'+' if b >= 0 else '-'} {abs(b)}x^2" if b != 0 else ""
            c_p = f" {'+' if c >= 0 else '-'} {abs(c)}x"
            d_p = f" {'+' if d >= 0 else '-'} {abs(d)}" if d != 0 else ""
            want_up = a > 0 if random.random() < 0.5 else a < 0
            q = f"For the cubic function $f(x) = {a_s}x^3{b_p}{c_p}{d_p}$, on which interval is the graph concave {'up' if want_up else 'down'}?"
            up_cond = f"x > {x_inf}" if a > 0 else f"x < {x_inf}"
            down_cond = f"x < {x_inf}" if a > 0 else f"x > {x_inf}"
            ans = up_cond if want_up else down_cond
            wrongs = [
                down_cond if want_up else up_cond,
                f"x > {x_inf + 2}", f"x < {x_inf - 2}", f"x = {x_inf}",
                f"{x_inf - 1} < x < {x_inf + 1}", f"x >= {-x_inf}", "x in R",
            ]
            expl = f"$f''(x) = {6*a}x {'+' if 2*b >= 0 else '-'} {abs(2*b)}$. Inflection at $x = {x_inf}$; concave {'up ($f\'\'(x)>0$)' if want_up else 'down ($f\'\'(x)<0$)'} gives ${ans}$."
            add_q("hard", "Optimization & Curve Sketching", q, ans, wrongs, expl, "Analysis")

    counts = {'easy': 0, 'medium': 0, 'hard': 0}
    for q in questions:
        counts[q['difficulty']] += 1

    print(f"Final Counts: {counts}")
    assert counts == {'easy': 300, 'medium': 500, 'hard': 200}, f"Counts do not match: {counts}"

    output_path = "dataset/grade12/mathematics/paper1_calculus.json"
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)

    print(f"SUCCESS: {output_path} generated in {time.time()-t0:.2f}s with {len(questions)} questions.")

if __name__ == "__main__":
    generate_math_calculus()
