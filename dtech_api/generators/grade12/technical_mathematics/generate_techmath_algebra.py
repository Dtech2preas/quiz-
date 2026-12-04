"""CAPS Grade 12 Technical Mathematics — Paper 1: Algebra, Complex Numbers, Binary/Hex, Exponents & Logs."""

from __future__ import annotations

import json
import math
import os
import random
import sys
from typing import Any, Dict, List

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from _techmath_common import (  # noqa: E402
    expr_distractors,
    fmt_complex,
    fmt_lin,
    fmt_num,
    fmt_quad,
    get_target_counts,
    make_adder,
    numeric_distractors,
    run_balanced_builders,
    unique_distractors,
)


def generate() -> List[Dict[str, Any]]:
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions: List[Dict[str, Any]] = []
    seen_texts: set = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}

    add_q = make_adder(
        questions, seen_texts, counts, targets, "Algebra", "Paper 1"
    )

    # ---------------- EASY ----------------
    def b_easy_power_i(r: random.Random) -> bool:
        n = r.randint(5, 450)
        rem = n % 4
        mapping = {0: "1", 1: "i", 2: "-1", 3: "-i"}
        ans = mapping[rem]
        wrongs = unique_distractors(ans, ["1", "i", "-1", "-i", "0", "2i", "-2i"])
        return add_q(
            "easy",
            "Complex Numbers",
            f"Simplify $i^{{{n}}}$ where $i = \\sqrt{{-1}}$.",
            ans,
            wrongs,
            f"Divide the exponent by 4: {n} = 4 × {n // 4} + {rem}. Since $i^4 = 1$, $i^{{{n}}} = i^{{{rem}}} = {ans}$.",
            "Knowledge",
        )

    def b_easy_complex_add_sub(r: random.Random) -> bool:
        a1, b1 = r.randint(-12, 12), r.choice([i for i in range(-10, 11) if i != 0])
        a2, b2 = r.randint(-12, 12), r.choice([i for i in range(-10, 11) if i != 0])
        op = r.choice(["+", "-"])
        if op == "+":
            ra, ib = a1 + a2, b1 + b2
        else:
            ra, ib = a1 - a2, b1 - b2
        ans = fmt_complex(ra, ib, decimals=0)
        cands = [
            fmt_complex(ra, -ib, decimals=0),
            fmt_complex(a1 + a2 if op == "-" else a1 - a2, ib, decimals=0),
            fmt_complex(ra, b1 + b2 if op == "-" else b1 - b2, decimals=0),
            fmt_complex(ra + 2, ib, decimals=0),
            fmt_complex(ra, ib + 2, decimals=0),
            fmt_complex(-ra, ib, decimals=0),
            fmt_complex(ra - 1, ib + 1, decimals=0),
        ]
        corr, wrongs = expr_distractors(ans, cands)
        z1s, z2s = fmt_complex(a1, b1, 0), fmt_complex(a2, b2, 0)
        return add_q(
            "easy",
            "Complex Numbers",
            f"Given $z_1 = {z1s}$ and $z_2 = {z2s}$, calculate $z_1 {op} z_2$ in the form $a + bi$.",
            corr,
            wrongs,
            f"Combine real and imaginary parts separately: ({a1} {op} {a2}) + ({b1} {op} {b2})i = {corr}.",
            "Routine Procedures",
        )

    def b_easy_conjugate_modulus(r: random.Random) -> bool:
        a = r.choice([i for i in range(-15, 16) if i != 0])
        b = r.choice([i for i in range(-15, 16) if i != 0])
        z_str = fmt_complex(a, b, 0)
        if r.random() < 0.5:
            ans = fmt_complex(a, -b, 0)
            cands = [
                fmt_complex(-a, b, 0),
                fmt_complex(-a, -b, 0),
                fmt_complex(b, a, 0),
                fmt_complex(b, -a, 0),
                fmt_complex(a, -b + 2, 0),
                fmt_complex(a + 1, -b, 0),
            ]
            corr, wrongs = expr_distractors(ans, cands)
            return add_q(
                "easy",
                "Complex Numbers",
                f"Write down the complex conjugate $\\overline{{z}}$ of $z = {z_str}$.",
                corr,
                wrongs,
                f"For $z = a + bi$, the conjugate changes the sign of the imaginary part only: $\\overline{{z}} = {corr}$.",
                "Knowledge",
            )
        # Pythagorean-friendly or exact decimal modulus
        triples = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (6, 8, 10), (9, 12, 15)]
        if r.random() < 0.5:
            pa, pb, pm = r.choice(triples)
            sa, sb = r.choice([-1, 1]) * pa, r.choice([-1, 1]) * pb
            mod = float(pm)
            z_str = fmt_complex(sa, sb, 0)
            corr, wrongs = numeric_distractors(
                mod,
                decimals=0,
                custom_vals=[abs(sa) + abs(sb), abs(sa * sa - sb * sb), sa * sa + sb * sb, pm + 2],
                allow_negative=False,
            )
        else:
            mod = round(math.hypot(a, b), 2)
            corr, wrongs = numeric_distractors(
                mod,
                decimals=2,
                custom_vals=[round(abs(a) + abs(b), 2), round(a * a + b * b, 2), round(math.sqrt(abs(a * a - b * b) + 1), 2)],
                allow_negative=False,
            )
        return add_q(
            "easy",
            "Complex Numbers",
            f"Determine the modulus $|z|$ of the complex number $z = {z_str}$ (correct to 2 decimal places if not exact).",
            corr,
            wrongs,
            f"$|z| = \\sqrt{{a^2 + b^2}} = \\sqrt{{({a})^2 + ({b})^2}} = {corr}$.",
            "Routine Procedures",
        )

    def b_easy_bin_dec(r: random.Random) -> bool:
        val = r.randint(18, 255)
        b_str = bin(val)[2:]
        if r.random() < 0.5:
            corr, wrongs = numeric_distractors(
                float(val),
                decimals=0,
                custom_vals=[val + 2, val - 2, val + 4, val - 4, val * 2, val + 8],
                allow_negative=False,
            )
            return add_q(
                "easy",
                "Number Systems",
                f"Convert the binary number ${b_str}_2$ to decimal (base 10).",
                corr,
                wrongs,
                f"Sum the place-value powers of 2 for each 1 bit in {b_str}_2 to get {corr}.",
                "Routine Procedures",
            )
        wrong_bins = []
        for delta in (1, -1, 2, -2, 4, -4, 8, -8):
            cand = val + delta
            if cand > 0:
                wrong_bins.append(f"{bin(cand)[2:]}")
        corr, wrongs = expr_distractors(b_str, wrong_bins)
        return add_q(
            "easy",
            "Number Systems",
            f"Convert the decimal number ${val}_{{10}}$ to binary (base 2).",
            corr,
            wrongs,
            f"Repeatedly divide {val} by 2 and read remainders from bottom to top: ${corr}_2$.",
            "Routine Procedures",
        )

    def b_easy_hex_dec(r: random.Random) -> bool:
        val = r.randint(26, 4095)
        h_str = format(val, "X")
        if r.random() < 0.5:
            corr, wrongs = numeric_distractors(
                float(val),
                decimals=0,
                custom_vals=[val + 16, val - 16, val + 10, val - 10, val + 32, val + 1],
                allow_negative=False,
            )
            return add_q(
                "easy",
                "Number Systems",
                f"Convert the hexadecimal number $\\text{{{h_str}}}_{{16}}$ to decimal.",
                corr,
                wrongs,
                f"Expand using powers of 16 to obtain {corr}.",
                "Routine Procedures",
            )
        wrong_hex = [format(max(1, val + d), "X") for d in (1, -1, 16, -16, 10, -10, 32, 256)]
        corr, wrongs = expr_distractors(h_str, wrong_hex)
        return add_q(
            "easy",
            "Number Systems",
            f"Convert decimal ${val}_{{10}}$ to hexadecimal (base 16).",
            corr,
            wrongs,
            f"Divide {val} successively by 16 (A=10..F=15) to obtain {corr}.",
            "Routine Procedures",
        )

    def b_easy_log_eval(r: random.Random) -> bool:
        base = r.choice([2, 3, 4, 5, 6, 7, 10])
        exp = r.randint(1, 5)
        arg = base ** exp
        if r.random() < 0.5:
            corr, wrongs = numeric_distractors(
                float(exp),
                decimals=0,
                custom_vals=[exp + 1, exp - 1, base, arg / base, exp * 2, exp + 2],
            )
            return add_q(
                "easy",
                "Logarithms",
                f"Evaluate without a calculator: $\\log_{{{base}}}({arg})$.",
                corr,
                wrongs,
                f"Since ${base}^{{{exp}}} = {arg}$, $\\log_{{{base}}}({arg}) = {corr}$.",
                "Knowledge",
            )
        # Solve log_b(x) = exp
        corr, wrongs = numeric_distractors(
            float(arg),
            decimals=0,
            custom_vals=[base * exp, base ** (exp + 1), max(1, arg // base), exp ** base, arg + base],
            allow_negative=False,
        )
        return add_q(
            "easy",
            "Logarithms",
            f"Solve for $x$: $\\log_{{{base}}}(x) = {exp}$.",
            corr,
            wrongs,
            f"Rewrite in exponential form: $x = {base}^{{{exp}}} = {corr}$.",
            "Routine Procedures",
        )

    # ---------------- MEDIUM ----------------
    def b_med_complex_mul(r: random.Random) -> bool:
        a1 = r.choice([i for i in range(-8, 9) if i != 0])
        b1 = r.choice([i for i in range(-8, 9) if i != 0])
        a2 = r.choice([i for i in range(-8, 9) if i != 0])
        b2 = r.choice([i for i in range(-8, 9) if i != 0])
        re_ans = a1 * a2 - b1 * b2
        im_ans = a1 * b2 + b1 * a2
        ans = fmt_complex(re_ans, im_ans, 0)
        cands = [
            fmt_complex(a1 * a2 + b1 * b2, im_ans, 0),
            fmt_complex(re_ans, -im_ans, 0),
            fmt_complex(a1 * a2 - b1 * b2, a1 * b2 - b1 * a2, 0),
            fmt_complex(a1 * a2, b1 * b2, 0),
            fmt_complex(re_ans + 2, im_ans, 0),
            fmt_complex(re_ans, im_ans + 3, 0),
            fmt_complex(-re_ans, im_ans, 0),
        ]
        corr, wrongs = expr_distractors(ans, cands)
        z1s, z2s = fmt_complex(a1, b1, 0), fmt_complex(a2, b2, 0)
        return add_q(
            "medium",
            "Complex Numbers",
            f"Multiply and express in standard form $a + bi$: $({z1s})({z2s})$.",
            corr,
            wrongs,
            f"Expand FOIL using $i^2 = -1$: $({a1})({a2}) - ({b1})({b2}) + [({a1})({b2}) + ({b1})({a2})]i = {corr}$.",
            "Routine Procedures",
        )

    def b_med_complex_div(r: random.Random) -> bool:
        # Construct clean division by picking numerator = q * denom
        qr = r.randint(-5, 5)
        qi = r.choice([i for i in range(-5, 6) if i != 0])
        c = r.randint(1, 5)
        d = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        # (qr + qi*i)(c + d*i) = a + b*i
        a = qr * c - qi * d
        b = qr * d + qi * c
        ans = fmt_complex(qr, qi, 0)
        cands = [
            fmt_complex(qr, -qi, 0),
            fmt_complex(-qr, qi, 0),
            fmt_complex(qr + 1, qi, 0),
            fmt_complex(qr, qi + 1, 0),
            fmt_complex(qi, qr, 0),
            fmt_complex(qr - 1, -qi, 0),
            fmt_complex(qr + 2, qi - 1, 0),
        ]
        corr, wrongs = expr_distractors(ans, cands)
        num_s, den_s = fmt_complex(a, b, 0), fmt_complex(c, d, 0)
        conj_s = fmt_complex(c, -d, 0)
        return add_q(
            "medium",
            "Complex Numbers",
            f"Simplify $\\dfrac{{{num_s}}}{{{den_s}}}$ in the form $a + bi$.",
            corr,
            wrongs,
            f"Multiply numerator and denominator by the conjugate ${conj_s}$, simplify denominator to {c*c + d*d}, giving ${corr}$.",
            "Routine Procedures",
        )

    def b_med_polar_arg(r: random.Random) -> bool:
        a = r.choice([i for i in range(-12, 13) if i != 0])
        b = r.choice([i for i in range(-12, 13) if i != 0])
        rad_val = round(math.hypot(a, b), 2)
        theta = math.degrees(math.atan2(b, a))
        if theta < 0:
            theta += 360.0
        theta_r = round(theta, 1)
        ans = f"{fmt_num(rad_val, 2)} cis {fmt_num(theta_r, 1)}°"
        ref = abs(math.degrees(math.atan(abs(b) / abs(a))))
        cands = [
            f"{fmt_num(rad_val, 2)} cis {fmt_num(ref, 1)}°",
            f"{fmt_num(rad_val, 2)} cis {fmt_num((theta_r + 180) % 360, 1)}°",
            f"{fmt_num(rad_val, 2)} cis {fmt_num((360 - theta_r) % 360, 1)}°",
            f"{fmt_num(abs(a) + abs(b), 2)} cis {fmt_num(theta_r, 1)}°",
            f"{fmt_num(rad_val, 2)} cis {fmt_num((theta_r + 90) % 360, 1)}°",
            f"{fmt_num(rad_val * 2, 2)} cis {fmt_num(theta_r, 1)}°",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        quad_num = 1 if (a > 0 and b > 0) else (2 if (a < 0 and b > 0) else (3 if (a < 0 and b < 0) else 4))
        z_s = fmt_complex(a, b, 0)
        diag = {
            "type": "cartesian_graph",
            "config": {
                "graph_type": "parabola",
                "turning_point": f"({a}; {b})",
                "y_intercept": f"Q{quad_num}",
                "title": f"Argand Vector z = {z_s} (Quadrant {quad_num})",
            },
        }
        return add_q(
            "medium",
            "Complex Numbers",
            f"Express $z = {z_s}$ in polar form $r\\,\\text{{cis}}\\,\\theta$ with $0^\\circ \\le \\theta < 360^\\circ$ (modulus to 2 d.p., angle to 1 d.p.).",
            corr,
            wrongs,
            f"$r = \\sqrt{{({a})^2 + ({b})^2}} = {fmt_num(rad_val, 2)}$ and $z$ lies in Quadrant {quad_num}, giving $\\theta = {fmt_num(theta_r, 1)}^\\circ$.",
            "Complex Procedures",
            diagram=diag,
        )

    def b_med_binary_arith(r: random.Random) -> bool:
        a = r.randint(12, 95)
        b = r.randint(5, a - 1)
        op = r.choice(["+", "-"])
        res = a + b if op == "+" else a - b
        ab, bb, rb = bin(a)[2:], bin(b)[2:], bin(res)[2:]
        cands = [bin(max(1, res + d))[2:] for d in (1, -1, 2, -2, 4, -4, 8, 3)]
        corr, wrongs = expr_distractors(rb, cands)
        return add_q(
            "medium",
            "Number Systems",
            f"Perform the binary operation without converting to decimal: ${ab}_2 {op} {bb}_2$.",
            corr,
            wrongs,
            f"Using binary column arithmetic (carry/borrow in base 2): ${ab}_2 {op} {bb}_2 = {corr}_2$ (which equals {res} in base 10).",
            "Routine Procedures",
        )

    def b_med_nature_roots(r: random.Random) -> bool:
        a = r.choice([1, 2, 3, -1, -2])
        b = r.randint(-10, 10)
        c = r.randint(-12, 12)
        disc = b * b - 4 * a * c
        eq_s = fmt_quad(a, b, c)
        # Alternate between finding discriminant value cleanly or value of k
        if r.random() < 0.5:
            corr, wrongs = numeric_distractors(
                float(disc),
                decimals=0,
                custom_vals=[b * b + 4 * a * c, b - 4 * a * c, -disc, b * b - 2 * a * c, disc + 4],
            )
            return add_q(
                "medium",
                "Nature of Roots",
                f"Calculate the discriminant $\\Delta$ of the quadratic equation ${eq_s} = 0$.",
                corr,
                wrongs,
                f"$\\Delta = b^2 - 4ac = ({b})^2 - 4({a})({c}) = {corr}$.",
                "Routine Procedures",
            )
        # x^2 + kx + c_sq = 0 has equal roots
        m = r.randint(2, 14)
        c_sq = m * m
        k_val = 2 * m
        corr = f"k = ±{k_val}"
        cands = [
            f"k = {k_val}",
            f"k = ±{m}",
            f"k = ±{c_sq}",
            f"k = ±{4 * m}",
            f"k = {m}",
            f"k = ±{k_val + 2}",
        ]
        corr_s, wrongs = expr_distractors(corr, cands)
        return add_q(
            "medium",
            "Nature of Roots",
            f"Determine the value(s) of $k$ for which $x^2 + kx + {c_sq} = 0$ has equal real roots.",
            corr_s,
            wrongs,
            f"For equal roots, $\\Delta = k^2 - 4(1)({c_sq}) = 0 \\implies k^2 = {4 * c_sq} \\implies k = \\pm {k_val}$.",
            "Complex Procedures",
        )

    def b_med_log_eq(r: random.Random) -> bool:
        base = r.choice([2, 3, 5])
        exp = r.randint(2, 4)
        p = r.choice([2, 3, 4, 5])
        x = r.randint(2, 15)
        rhs_val = base ** exp
        q = rhs_val - p * x
        lin_s = fmt_lin(p, q)
        corr, wrongs = numeric_distractors(
            float(x),
            decimals=0,
            custom_vals=[x + 1, x - 1, x + 2, (exp - q) / p if p else x + 3, x * 2],
        )
        return add_q(
            "medium",
            "Logarithms",
            f"Solve for $x$: $\\log_{{{base}}}({lin_s}) = {exp}$.",
            corr,
            wrongs,
            f"Convert to exponential form: ${lin_s} = {base}^{{{exp}}} = {rhs_val} \\implies x = {corr}$.",
            "Routine Procedures",
        )

    # ---------------- HARD ----------------
    def b_hard_quadratic_complex_roots(r: random.Random) -> bool:
        p = r.randint(-7, 7)
        q = r.randint(1, 8)
        # Roots p ± qi -> (z - (p + qi))(z - (p - qi)) = z^2 - 2pz + (p^2 + q^2) = 0
        b = -2 * p
        c = p * p + q * q
        eq_s = fmt_quad(1, b, c, var="z")
        ans = f"{p} ± {q}i" if p != 0 else f"±{q}i"
        cands = [
            f"{-p} ± {q}i" if p != 0 else f"±{q * 2}i",
            f"{p} ± {q*q}i",
            f"{p + 1} ± {q}i",
            f"{p} ± {q + 1}i",
            f"{2 * p} ± {q}i",
            f"{p} ± {max(1, q - 1)}i",
            f"{-p} ± {q + 1}i",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "hard",
            "Complex Equations",
            f"Solve the quadratic equation ${eq_s} = 0$ completely over the complex numbers ($\\mathbb{{C}}$).",
            corr,
            wrongs,
            f"Using the quadratic formula, $\\Delta = ({b})^2 - 4(1)({c}) = {-4 * q * q} < 0$, so $z = {corr}$.",
            "Complex Procedures",
        )

    def b_hard_complex_cartesian_solve(r: random.Random) -> bool:
        # Find x, y real if (a + bi)(x + yi) = rhs_r + rhs_i*i
        x_val = r.randint(-6, 6)
        y_val = r.choice([i for i in range(-6, 7) if i != 0])
        a = r.choice([-3, -2, 2, 3, 4])
        b = r.choice([-3, -2, -1, 1, 2, 3])
        rhs_r = a * x_val - b * y_val
        rhs_i = a * y_val + b * x_val
        ans = f"x = {x_val}; y = {y_val}"
        cands = [
            f"x = {y_val}; y = {x_val}",
            f"x = {-x_val}; y = {y_val}",
            f"x = {x_val}; y = {-y_val}",
            f"x = {x_val + 1}; y = {y_val - 1}",
            f"x = {-x_val}; y = {-y_val}",
            f"x = {x_val + 2}; y = {y_val}",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        coeff_s = fmt_complex(a, b, 0)
        rhs_s = fmt_complex(rhs_r, rhs_i, 0)
        return add_q(
            "hard",
            "Complex Equations",
            f"Determine the real values of $x$ and $y$ if $({coeff_s})(x + yi) = {rhs_s}$.",
            corr,
            wrongs,
            f"Equating real and imaginary parts gives ${a}x - ({b})y = {rhs_r}$ and ${b}x + {a}y = {rhs_i}$. Solving simultaneously yields {corr}.",
            "Problem Solving",
        )

    def b_hard_exp_sub(r: random.Random) -> bool:
        # 2^{2x} - (r1 + r2)*2^x + r1*r2 = 0 with r1 = 2^a, r2 = 2^b
        base = r.choice([2, 3])
        k1 = r.randint(0, 3)
        k2 = r.randint(1, 3)
        if k1 == k2:
            k2 = k1 + 1
        r1, r2 = base ** k1, base ** k2
        mid = -(r1 + r2)
        const = r1 * r2
        ans = f"x = {k1} or x = {k2}"
        cands = [
            f"x = {r1} or x = {r2}",
            f"x = {-k1} or x = {-k2}",
            f"x = {k1 + 1} or x = {k2 + 1}",
            f"x = {k1} only",
            f"x = {k2} only",
            f"x = {k1 * base} or x = {k2 * base}",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "hard",
            "Exponential Equations",
            f"Solve for $x$: ${base}^{{2x}} {mid} \\cdot {base}^x + {const} = 0$.",
            corr,
            wrongs,
            f"Let $k = {base}^x$: $k^2 {mid}k + {const} = 0 \\implies (k - {r1})(k - {r2}) = 0 \\implies {base}^x = {r1}$ or ${base}^x = {r2}$, so {corr}.",
            "Complex Procedures",
        )

    def b_hard_log_product_eq(r: random.Random) -> bool:
        # log_b(x) + log_b(x - diff) = exp  where rhs = b^exp = r1 * (r1 - diff)
        base = r.choice([2, 3])
        cand_pairs = {
            2: [(4, 2, 3), (8, 4, 5), (16, 4, 4), (32, 8, 6)],
            3: [(9, 1, 2), (27, 3, 3), (81, 9, 4)],
        }
        # Pick factors u * v = base^exp with u > v > 0
        options = [
            (2, 3, 4, 2),   # x*(x-2)=8 -> x=4 (diff=2, rhs=8, exp=3)
            (2, 4, 8, 6),   # x*(x-6)=16 -> x=8
            (2, 5, 8, 4),   # x*(x-4)=32 -> x=8
            (2, 6, 16, 12), # x*(x-12)=64 -> x=16
            (3, 2, 9, 8),   # x*(x-8)=9 -> x=9
            (3, 4, 27, 24), # x*(x-24)=81 -> x=27
        ]
        b, exp, x_sol, d = r.choice(options)
        # Mix with simple offset to avoid tiny pool by also doing log_b(x + offset) + log_b(x - offset) = ...
        if r.random() < 0.7:
            # log_2(kx + m) type via log_2(x - a) + log_2(x + a) = k -> x^2 - a^2 = 2^k
            p = r.randint(3, 18)
            a = r.randint(1, p - 1)
            target_sq = p * p - a * a
            # Direct log_b form using arbitrary integer base rhs
            k_base = r.randint(2, 9)
            u = r.randint(3, 16)
            v = r.randint(1, u - 1)
            prod = u * v
            d_diff = u - v
            corr, wrongs = numeric_distractors(
                float(u),
                decimals=0,
                custom_vals=[-v, v, u + d_diff, max(1, u - 1), u + 2, prod],
                allow_negative=False,
            )
            return add_q(
                "hard",
                "Logarithmic Equations",
                f"Solve for $x > {d_diff}$: $\\log_{{{k_base}}}(x) + \\log_{{{k_base}}}(x - {d_diff}) = \\log_{{{k_base}}}({prod})$.",
                corr,
                wrongs,
                f"Using log addition rule: $x(x - {d_diff}) = {prod} \\implies x^2 - {d_diff}x - {prod} = 0 \\implies (x - {u})(x + {v}) = 0$. Since $x > {d_diff}$, $x = {u}$.",
                "Complex Procedures",
            )
        corr, wrongs = numeric_distractors(
            float(x_sol),
            decimals=0,
            custom_vals=[x_sol - d, x_sol + d, -(x_sol - d), x_sol * 2, max(1, x_sol - 2)],
            allow_negative=False,
        )
        return add_q(
            "hard",
            "Logarithmic Equations",
            f"Solve for $x$: $\\log_{{{b}}}(x) + \\log_{{{b}}}(x - {d}) = {exp}$.",
            corr,
            wrongs,
            f"Combine logs: $\\log_{{{b}}}(x(x-{d})) = {exp} \\implies x^2 - {d}x - {b**exp} = 0$. Rejecting the non-positive domain root gives $x = {corr}$.",
            "Complex Procedures",
        )

    def b_hard_polar_power_demoivre(r: random.Random) -> bool:
        r_val = r.choice([2, 3, 4, 5])
        n = r.choice([3, 4, 5])
        theta = r.choice([15, 20, 25, 30, 35, 40, 45, 50, 60])
        r_ans = r_val ** n
        theta_ans = (n * theta) % 360
        ans = f"{r_ans} cis {theta_ans}°"
        cands = [
            f"{r_val * n} cis {theta_ans}°",
            f"{r_ans} cis {(theta + n) % 360}°",
            f"{r_ans} cis {theta}°",
            f"{r_val ** (n - 1)} cis {theta_ans}°",
            f"{r_val * n} cis {theta}°",
            f"{r_ans} cis {(theta_ans + 90) % 360}°",
        ]
        corr, wrongs = expr_distractors(ans, cands)
        return add_q(
            "hard",
            "De Moivre's Theorem",
            f"Use De Moivre's theorem to simplify $({r_val}\\,\\text{{cis}}\\,{theta}^\\circ)^{{{n}}}$ with $0^\\circ \\le \\theta < 360^\\circ$.",
            corr,
            wrongs,
            f"By De Moivre's theorem, $(r\\,\\text{{cis}}\\,\\theta)^n = r^n\\,\\text{{cis}}(n\\theta) = {r_val}^{{{n}}}\\,\\text{{cis}}({n}\\times {theta}^\\circ) = {corr}$.",
            "Complex Procedures",
        )

    builders = {
        "easy": [
            b_easy_power_i,
            b_easy_complex_add_sub,
            b_easy_conjugate_modulus,
            b_easy_bin_dec,
            b_easy_hex_dec,
            b_easy_log_eval,
        ],
        "medium": [
            b_med_complex_mul,
            b_med_complex_div,
            b_med_polar_arg,
            b_med_binary_arith,
            b_med_nature_roots,
            b_med_log_eq,
        ],
        "hard": [
            b_hard_quadratic_complex_roots,
            b_hard_complex_cartesian_solve,
            b_hard_exp_sub,
            b_hard_log_product_eq,
            b_hard_polar_power_demoivre,
        ],
    }

    run_balanced_builders(builders, targets, counts, rng)
    return questions


def main() -> None:
    qs = generate()
    out_file = os.path.join(_HERE, "paper1_tech_algebra.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(qs)} Technical Math Algebra questions -> {out_file}")


if __name__ == "__main__":
    main()
