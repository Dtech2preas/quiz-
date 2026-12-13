import math
import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import Math10BankBuilder, fmt_num


def generate_math10_measurement():
    random.seed(10205)
    b = Math10BankBuilder(
        "paper2_math10_measurement.json",
        "MATH10_P2_MEAS",
        "Measurement",
        "paper2",
    )

    # ==========================================================
    # 1. EASY (300): Rectangular & Triangular Prisms, Cylinders (Volume & Surface Area)
    # ==========================================================
    # 1a. Rectangular prisms volume & surface area (150)
    easy_rec = 0
    for l_v in range(4, 14):
        for w_v in range(3, 10):
            for h_v in range(2, 8):
                if easy_rec >= 150 or b.done("easy"):
                    break
                if l_v == w_v:
                    continue
                if easy_rec % 2 == 0:
                    vol = l_v * w_v * h_v
                    sa = 2 * (l_v * w_v + l_v * h_v + w_v * h_v)
                    q = f"Calculate the volume of a rectangular prism with length ${l_v}\\text{{ cm}}$, width ${w_v}\\text{{ cm}}$, and height ${h_v}\\text{{ cm}}$."
                    corr = f"${vol}\\text{{ cm}}^3$"
                    wrongs = [f"${w_val}\\text{{ cm}}^3$" for w_val in [sa, 2 * vol, l_v * w_v + h_v, vol + l_v * w_v, max(4, vol - l_v * w_v), vol + h_v * w_v] if w_val != vol]
                    expl = f"$V = l \\times b \\times h = {l_v} \\times {w_v} \\times {h_v} = {vol}\\text{{ cm}}^3$."
                else:
                    sa = 2 * (l_v * w_v + l_v * h_v + w_v * h_v)
                    vol = l_v * w_v * h_v
                    q = f"Calculate the total surface area of a closed rectangular box with dimensions ${l_v}\\text{{ cm}} \\times {w_v}\\text{{ cm}} \\times {h_v}\\text{{ cm}}$."
                    corr = f"${sa}\\text{{ cm}}^2$"
                    half_sa = l_v * w_v + l_v * h_v + w_v * h_v
                    wrongs = [f"${w_val}\\text{{ cm}}^2$" for w_val in [vol, half_sa, sa + 2 * l_v * w_v, max(6, sa - 2 * w_v * h_v), sa + 12, max(6, sa - 12)] if w_val != sa]
                    expl = f"$\\text{{SA}} = 2(lb + lh + bh) = 2({l_v * w_v} + {l_v * h_v} + {w_v * h_v}) = {sa}\\text{{ cm}}^2$."
                if b.add_q("easy", "Prisms", q, corr, wrongs, expl):
                    easy_rec += 1

    # 1b. Right Cylinder Volume & Surface Area (remaining easy -> 300)
    for r in range(2, 13):
        for h in range(4, 22):
            if b.done("easy"):
                break
            vol = round(math.pi * r * r * h, 2)
            q = f"Calculate the volume of a right circular cylinder with radius $r = {r}\\text{{ cm}}$ and height $h = {h}\\text{{ cm}}$ (correct to 2 decimal places)."
            corr = f"${fmt_num(vol)}\\text{{ cm}}^3$"
            sa = round(2 * math.pi * r * (r + h), 2)
            lat = round(2 * math.pi * r * h, 2)
            cone_v = round(vol / 3.0, 2)
            wrongs = [
                f"${fmt_num(sa)}\\text{{ cm}}^3$",
                f"${fmt_num(lat)}\\text{{ cm}}^3$",
                f"${fmt_num(cone_v)}\\text{{ cm}}^3$",
                f"${fmt_num(round(2 * vol, 2))}\\text{{ cm}}^3$",
                f"${fmt_num(round(vol + math.pi * r, 2))}\\text{{ cm}}^3$",
                f"${fmt_num(round(math.pi * r * h * h, 2))}\\text{{ cm}}^3$",
            ]
            b.add_q("easy", "Cylinders", q, corr, wrongs,
                    f"$V = \\pi r^2 h = \\pi ({r})^2 ({h}) \\approx {fmt_num(vol)}\\text{{ cm}}^3$.")

    # ==========================================================
    # 2. MEDIUM (500): Right Cones, Square Pyramids, Spheres & Hemispheres, Triangular Prisms
    # ==========================================================
    # 2a. Right circular cone Volume and Total Surface Area (pythagorean triples r, h, l) (160)
    cone_triples = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17), (12, 16, 20)]
    med_cone = 0
    for scale in [1, 2, 3]:
        for r0, h0, l0 in cone_triples:
            for alt_order in [False, True]:
                if med_cone >= 160 or b.done("medium"):
                    break
                r_v, h_v, l_v = (h0 * scale, r0 * scale, l0 * scale) if alt_order else (r0 * scale, h0 * scale, l0 * scale)
                # Alternate Volume & Surface Area
                vol = round((1.0 / 3.0) * math.pi * r_v * r_v * h_v, 2)
                sa = round(math.pi * r_v * (r_v + l_v), 2)
                if med_cone % 2 == 0:
                    q = (
                        f"A right circular cone has base radius $r = {r_v}\\text{{ cm}}$ and vertical height $h = {h_v}\\text{{ cm}}$. "
                        f"Calculate its volume (to 2 decimal places)."
                    )
                    corr = f"${fmt_num(vol)}\\text{{ cm}}^3$"
                    wrongs = [
                        f"${fmt_num(round(vol * 3, 2))}\\text{{ cm}}^3$",
                        f"${fmt_num(round(vol * 2, 2))}\\text{{ cm}}^3$",
                        f"${fmt_num(sa)}\\text{{ cm}}^3$",
                        f"${fmt_num(round((1.0 / 3.0) * math.pi * r_v * r_v * l_v, 2))}\\text{{ cm}}^3$",
                        f"${fmt_num(round(vol + 15.0, 2))}\\text{{ cm}}^3$",
                        f"${fmt_num(max(2.0, round(vol - 15.0, 2)))}\\text{{ cm}}^3$",
                    ]
                    expl = f"$V = \\frac{{1}}{{3}}\\pi r^2 h = \\frac{{1}}{{3}}\\pi({r_v})^2({h_v}) \\approx {fmt_num(vol)}\\text{{ cm}}^3$."
                else:
                    q = (
                        f"A right circular cone has base radius $r = {r_v}\\text{{ cm}}$ and vertical height $h = {h_v}\\text{{ cm}}$. "
                        f"Calculate its total surface area (to 2 decimal places)."
                    )
                    corr = f"${fmt_num(sa)}\\text{{ cm}}^2$"
                    wrongs = [
                        f"${fmt_num(round(math.pi * r_v * l_v, 2))}\\text{{ cm}}^2$",
                        f"${fmt_num(round(math.pi * r_v * (r_v + h_v), 2))}\\text{{ cm}}^2$",
                        f"${fmt_num(round(2 * math.pi * r_v * (r_v + l_v), 2))}\\text{{ cm}}^2$",
                        f"${fmt_num(vol)}\\text{{ cm}}^2$",
                        f"${fmt_num(round(sa + math.pi * r_v * r_v, 2))}\\text{{ cm}}^2$",
                        f"${fmt_num(round(sa + 20.0, 2))}\\text{{ cm}}^2$",
                    ]
                    expl = f"Slant height $l = \\sqrt{{{r_v}^2 + {h_v}^2}} = {l_v}\\text{{ cm}}$. $\\text{{SA}} = \\pi r^2 + \\pi r l \\approx {fmt_num(sa)}\\text{{ cm}}^2$."
                if b.add_q("medium", "Right Cones", q, corr, wrongs, expl):
                    med_cone += 1

    # Add simple non-triple cone volumes so med_cone reaches 160 cleanly
    for r_v in range(3, 14):
        for h_v in range(5, 22):
            if med_cone >= 160 or b.done("medium"):
                break
            vol = round((1.0 / 3.0) * math.pi * r_v * r_v * h_v, 2)
            cyl_v = round(math.pi * r_v * r_v * h_v, 2)
            q = (
                f"Calculate the volume of a cone of base radius ${r_v}\\text{{ m}}$ and height ${h_v}\\text{{ m}}$ "
                f"(correct to 2 decimal places)."
            )
            corr = f"${fmt_num(vol)}\\text{{ m}}^3$"
            wrongs = [
                f"${fmt_num(cyl_v)}\\text{{ m}}^3$",
                f"${fmt_num(round(cyl_v / 2.0, 2))}\\text{{ m}}^3$",
                f"${fmt_num(round(vol * 2.0, 2))}\\text{{ m}}^3$",
                f"${fmt_num(round(vol + 10.0, 2))}\\text{{ m}}^3$",
                f"${fmt_num(max(1.0, round(vol - 10.0, 2)))}\\text{{ m}}^3$",
                f"${fmt_num(round(2 * math.pi * r_v * h_v, 2))}\\text{{ m}}^3$",
            ]
            if b.add_q("medium", "Right Cones", q, corr, wrongs,
                       f"$V = \\frac{{1}}{{3}}\\pi r^2 h = \\frac{{1}}{{3}}\\pi({r_v})^2({h_v}) \\approx {fmt_num(vol)}\\text{{ m}}^3$."):
                med_cone += 1

    # 2b. Spheres & Hemispheres (170)
    med_sph = 0
    for r_v in range(3, 60):
        for is_hemi in [False, True]:
            for ask_sa in [False, True]:
                if med_sph >= 170 or b.done("medium"):
                    break
                if not is_hemi and not ask_sa:
                    val = round((4.0 / 3.0) * math.pi * (r_v ** 3), 2)
                    q = f"Calculate the volume of a solid sphere with radius $r = {r_v}\\text{{ cm}}$ (to 2 decimal places)."
                    unit = "\\text{cm}^3"
                    expl = f"$V = \\frac{{4}}{{3}}\\pi r^3 = \\frac{{4}}{{3}}\\pi({r_v})^3 \\approx {fmt_num(val)}\\text{{ cm}}^3$."
                elif not is_hemi and ask_sa:
                    val = round(4.0 * math.pi * (r_v ** 2), 2)
                    q = f"Calculate the surface area of a sphere with radius $r = {r_v}\\text{{ cm}}$ (to 2 decimal places)."
                    unit = "\\text{cm}^2"
                    expl = f"$\\text{{SA}} = 4\\pi r^2 = 4\\pi({r_v})^2 \\approx {fmt_num(val)}\\text{{ cm}}^2$."
                elif is_hemi and not ask_sa:
                    val = round((2.0 / 3.0) * math.pi * (r_v ** 3), 2)
                    q = f"Calculate the volume of a solid hemisphere with radius $r = {r_v}\\text{{ cm}}$ (to 2 decimal places)."
                    unit = "\\text{cm}^3"
                    expl = f"$V = \\frac{{2}}{{3}}\\pi r^3 = \\frac{{2}}{{3}}\\pi({r_v})^3 \\approx {fmt_num(val)}\\text{{ cm}}^3$."
                else:
                    val = round(3.0 * math.pi * (r_v ** 2), 2)
                    q = f"Calculate the total surface area (including the circular base) of a solid hemisphere of radius $r = {r_v}\\text{{ cm}}$ (to 2 decimal places)."
                    unit = "\\text{cm}^2"
                    expl = f"$\\text{{SA}} = 2\\pi r^2 + \\pi r^2 = 3\\pi r^2 = 3\\pi({r_v})^2 \\approx {fmt_num(val)}\\text{{ cm}}^2$."
                corr = f"${fmt_num(val)}\\text{{ }}{unit.replace(chr(92) + 'text{', '').rstrip('}')}$" if False else f"${fmt_num(val)}\\,{unit}$"
                wrongs = [
                    f"${fmt_num(round(val * 2.0, 2))}\\,{unit}$",
                    f"${fmt_num(round(val / 2.0, 2))}\\,{unit}$",
                    f"${fmt_num(round(val * 0.75, 2))}\\,{unit}$",
                    f"${fmt_num(round(val * 1.33, 2))}\\,{unit}$",
                    f"${fmt_num(round(val + 18.0, 2))}\\,{unit}$",
                    f"${fmt_num(max(2.0, round(val - 18.0, 2)))}\\,{unit}$",
                ]
                if b.add_q("medium", "Spheres and Hemispheres", q, corr, wrongs, expl):
                    med_sph += 1

    # 2c. Square Pyramids: Volume & Surface Area (remaining medium -> 500)
    # Use half_base (3, 6, 5, 8) and height (4, 8, 12, 15) so slant height is integer!
    pyr_triples = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15)]
    for scale in range(1, 14):
        for half_b, h0, slant0 in pyr_triples:
            for ask_sa in [False, True]:
                if b.done("medium"):
                    break
                base_side = 2 * half_b * scale
                h_v = h0 * scale
                slant = slant0 * scale
                if not ask_sa:
                    vol = round((base_side * base_side * h_v) / 3.0, 2)
                    q = f"A right square pyramid has base side ${base_side}\\text{{ cm}}$ and vertical height ${h_v}\\text{{ cm}}$. Calculate its volume."
                    corr = f"${fmt_num(vol)}\\text{{ cm}}^3$"
                    wrongs = [
                        f"${fmt_num(base_side * base_side * h_v)}\\text{{ cm}}^3$",
                        f"${fmt_num(round(vol * 1.5, 2))}\\text{{ cm}}^3$",
                        f"${fmt_num(round(vol / 2.0, 2))}\\text{{ cm}}^3$",
                        f"${fmt_num(round(vol + base_side, 2))}\\text{{ cm}}^3$",
                        f"${fmt_num(max(4, round(vol - base_side, 2)))}\\text{{ cm}}^3$",
                        f"${fmt_num(round((base_side * base_side * slant) / 3.0, 2))}\\text{{ cm}}^3$",
                    ]
                    expl = f"$V = \\frac{{1}}{{3}}b^2 h = \\frac{{1}}{{3}}({base_side})^2({h_v}) = {fmt_num(vol)}\\text{{ cm}}^3$."
                else:
                    sa = base_side * base_side + 2 * base_side * slant
                    q = f"A right square pyramid has base side ${base_side}\\text{{ cm}}$ and vertical height ${h_v}\\text{{ cm}}$. Calculate its total surface area."
                    corr = f"${sa}\\text{{ cm}}^2$"
                    wrongs = [
                        f"${2 * base_side * slant}\\text{{ cm}}^2$",
                        f"${base_side * base_side + base_side * slant}\\text{{ cm}}^2$",
                        f"${base_side * base_side + 2 * base_side * h_v}\\text{{ cm}}^2$",
                        f"${sa + base_side * base_side}\\text{{ cm}}^2$",
                        f"${sa + 24}\\text{{ cm}}^2$",
                        f"${max(10, sa - 24)}\\text{{ cm}}^2$",
                    ]
                    expl = f"Slant height $h_s = \\sqrt{{{half_b * scale}^2 + {h_v}^2}} = {slant}\\text{{ cm}}$. $\\text{{SA}} = {base_side}^2 + 4(\\frac{{1}}{{2}} \\cdot {base_side} \\cdot {slant}) = {sa}\\text{{ cm}}^2$."
                b.add_q("medium", "Right Pyramids", q, corr, wrongs, expl)

    # ==========================================================
    # 3. HARD (200): Linear Scaling k^2 / k^3 Effect & Solving for Unknown Height/Radius
    # ==========================================================
    # 3a. CAPS Scaling Effect: multiplying dimensions by scale factor k (100)
    hard_sc = 0
    for shape in ["rectangular prism", "right cylinder", "cone", "sphere", "square pyramid"]:
        for orig_v in range(18, 95, 7):
            for k in [2, 3, 4, 5]:
                if hard_sc >= 100 or b.done("hard"):
                    break
                if hard_sc % 2 == 0:
                    new_v = orig_v * (k ** 3)
                    q = (
                        f"A solid {shape} has a volume of ${orig_v}\\text{{ cm}}^3$. "
                        f"If all of its linear dimensions are multiplied by ${k}$, what is the new volume?"
                    )
                    corr = f"${new_v}\\text{{ cm}}^3$"
                    wrongs = [
                        f"${orig_v * k}\\text{{ cm}}^3$",
                        f"${orig_v * (k ** 2)}\\text{{ cm}}^3$",
                        f"${orig_v * (k ** 3) + orig_v}\\text{{ cm}}^3$",
                        f"${new_v * 2}\\text{{ cm}}^3$",
                        f"${new_v // 2}\\text{{ cm}}^3$",
                        f"${orig_v * (k + 3)}\\text{{ cm}}^3$",
                    ]
                    expl = f"Scaling linear dimensions by $k = {k}$ multiplies volume by $k^3 = {k}^3 = {k ** 3}$, giving ${orig_v} \\times {k ** 3} = {new_v}\\text{{ cm}}^3$."
                else:
                    new_sa = orig_v * (k ** 2)
                    q = (
                        f"A {shape} has a total surface area of ${orig_v}\\text{{ cm}}^2$. "
                        f"If all of its linear dimensions are multiplied by ${k}$, calculate the new surface area."
                    )
                    corr = f"${new_sa}\\text{{ cm}}^2$"
                    wrongs = [
                        f"${orig_v * k}\\text{{ cm}}^2$",
                        f"${orig_v * (k ** 3)}\\text{{ cm}}^2$",
                        f"${new_sa + orig_v}\\text{{ cm}}^2$",
                        f"${new_sa * 2}\\text{{ cm}}^2$",
                        f"${max(4, new_sa - orig_v)}\\text{{ cm}}^2$",
                        f"${orig_v * (2 * k)}\\text{{ cm}}^2$",
                    ]
                    expl = f"Scaling linear dimensions by $k = {k}$ multiplies surface area by $k^2 = {k}^2 = {k ** 2}$, giving ${orig_v} \\times {k ** 2} = {new_sa}\\text{{ cm}}^2$."
                if b.add_q("hard", "Dimension Scaling Effect", q, corr, wrongs, expl):
                    hard_sc += 1

    # 3b. Reverse measurement: solve for cylinder/cone radius or height given Volume (remaining hard -> 200)
    for r_ans in range(3, 14):
        for h_v in range(5, 20):
            if b.done("hard"):
                break
            vol_pi = r_ans * r_ans * h_v
            q = (
                f"A closed cylindrical water tank has exact volume ${vol_pi}\\pi\\text{{ cm}}^3$ and height $h = {h_v}\\text{{ cm}}$. "
                f"Calculate the base radius $r$."
            )
            corr = f"${r_ans}\\text{{ cm}}$"
            wrongs = [f"${r_ans + o}\\text{{ cm}}$" for o in [-2, -1, 1, 2, 3, 4] if r_ans + o > 0 and r_ans + o != r_ans] + [f"${r_ans * r_ans}\\text{{ cm}}$"]
            b.add_q("hard", "Inverse Measurement Problems", q, corr, wrongs,
                    f"Solve $\\pi r^2 ({h_v}) = {vol_pi}\\pi \\Rightarrow r^2 = {r_ans * r_ans} \\Rightarrow r = {r_ans}\\text{{ cm}}$.")

    b.save()


if __name__ == "__main__":
    generate_math10_measurement()
