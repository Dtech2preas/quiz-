import math
import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from mathlit11_common import MathLit11BankBuilder


def generate_mathlit11_measurement():
    random.seed(11307)
    b = MathLit11BankBuilder(
        "paper2_mathlit11_measurement.json",
        "ML11_P2_MEAS",
        "Measurement",
        "paper2",
    )

    # 1. EASY (300): Metric Conversions (m^3 -> L, g -> kg, mm -> m), Temperature (°C <-> °F), Basic Perimeter/Area
    for m3 in range(1, 35):
        for ctx in ["JoJo water tank", "swimming pool", "rainwater cistern", "fish tank"]:
            if b.done("easy"):
                break
            litres = m3 * 1000
            q = f"A {ctx} has an internal volume of {m3} $\\text{{m}}^3$. Convert this volume to litres ($1\\text{{ m}}^3 = 1\\,000\\text{{ L}}$)."
            w = [f"{v:,} L" for v in [m3 * 100, m3 * 10, m3 * 10000, m3 + 1000, litres + 500, max(10, litres - 500), m3 * 500] if v != litres]
            b.add_q("easy", "Volume and Unit Conversions", q, f"{litres:,} L", w,
                    f"Volume = {m3} × 1 000 = {litres:,} litres.")

    for deg_c in range(15, 240, 5):
        if b.done("easy"):
            break
        deg_f = round((deg_c * 9 / 5) + 32, 1)
        q = f"A baking recipe specifies an oven temperature of {deg_c} °C. Convert this to degrees Fahrenheit using $^\\circ\\text{{F}} = (^\\circ\\text{{C}} \\times 1.8) + 32$."
        w = [f"{v:.1f} °F" for v in [deg_c * 1.8, (deg_c + 32) * 1.8, deg_f + 15, max(32, deg_f - 15), deg_f + 32, (deg_c - 32) / 1.8] if abs(v - deg_f) > 0.5]
        b.add_q("easy", "Temperature Conversions", q, f"{deg_f:.1f} °F", w,
                f"°F = ({deg_c} × 1.8) + 32 = {deg_c * 1.8:.1f} + 32 = {deg_f:.1f} °F.")

    for l_m in range(4, 18):
        for w_m in range(3, 12):
            if b.done("easy"):
                break
            perim = 2 * (l_m + w_m)
            q = f"Calculate the perimeter of a rectangular garden plot measuring {l_m} m long and {w_m} m wide."
            w = [f"{v} m" for v in [l_m * w_m, l_m + w_m, perim + 4, max(2, perim - 4), perim * 2, l_m * 2 + w_m, perim + 6] if v != perim]
            b.add_q("easy", "Perimeter and Area", q, f"{perim} m", w,
                    f"Perimeter = 2(L + W) = 2({l_m} + {w_m}) = {perim} m.",
                    diagram={"type": "floor_plan_scale", "scale_text": "Garden", "room_a": "Plot", "room_b": "Path", "length_label": f"{l_m} m", "width_label": f"{w_m} m"})

    # 2. MEDIUM (500): Cylinders (JoJo Tanks), BMI Calculations, Paint/Tiling Spread Rates, Time Calculations
    # 2a. Cylindrical JoJo tank volume in Litres (170)
    med_cyl = 0
    for r_cm in [30, 40, 45, 50, 60, 70, 75, 80, 90, 100, 110, 120]:
        if med_cyl >= 170 or b.done("medium"):
            break
        for h_m in [1.0, 1.2, 1.4, 1.5, 1.6, 1.8, 2.0, 2.2, 2.4, 2.5, 2.8, 3.0, 3.2, 3.5, 4.0]:
            if med_cyl >= 170 or b.done("medium"):
                break
            r_m = r_cm / 100.0
            vol_m3 = 3.142 * (r_m ** 2) * h_m
            vol_l = round(vol_m3 * 1000)
            q = (f"A cylindrical JoJo rainwater tank has radius $r = {r_cm}$ cm and height $h = {h_m:.1f}$ m. "
                 f"Using $\\pi = 3.142$ and $V = \\pi r^2 h$, calculate its capacity in litres (to the nearest litre).")
            w = [f"{v:,} L" for v in [
                round(2 * 3.142 * r_m * h_m * 1000), round(3.142 * ((2*r_m)**2) * h_m * 1000),
                round(vol_l * 0.5), round(vol_l * 1.5), vol_l + 250, max(50, vol_l - 250), round(vol_m3), vol_l + 500,
            ] if v != vol_l]
            if b.add_q("medium", "Volume of Cylinders", q, f"{vol_l:,} L", w,
                       f"$r = {r_m:.2f}$ m. $V = 3.142 \\times ({r_m:.2f})^2 \\times {h_m:.1f} = {vol_m3:.3f}\\text{{ m}}^3 = {vol_l:,}$ L."):
                med_cyl += 1

    # 2b. BMI calculations (170)
    med_bmi = 0
    for mass in range(48, 116, 3):
        if med_bmi >= 170 or b.done("medium"):
            break
        for h_cm in [150, 155, 160, 165, 170, 175, 180, 185, 190, 195]:
            if med_bmi >= 170 or b.done("medium"):
                break
            h_m = h_cm / 100.0
            bmi = round(mass / (h_m ** 2), 1)
            q = (f"An adult has a mass of {mass} kg and a height of {h_cm} cm. "
                 f"Calculate their Body Mass Index ($\\text{{BMI}} = \\frac{{\\text{{mass (kg)}}}}{{\\text{{height (m)}}^2}}$) to 1 decimal place.")
            w = [f"{v:.1f} kg/m²" for v in [
                round(mass / h_m, 1), round(bmi + 3.5, 1), round(max(10.0, bmi - 3.5), 1),
                round(bmi * 1.25, 1), round(bmi * 0.75, 1), round((h_m ** 2) / mass * 1000, 1), round(bmi + 6.2, 1),
            ] if abs(v - bmi) > 0.2]
            if b.add_q("medium", "BMI Calculations", q, f"{bmi:.1f} kg/m²", w,
                       f"Height = {h_m:.2f} m. BMI = {mass} ÷ ({h_m:.2f})² = {bmi:.1f} kg/m²."):
                med_bmi += 1

    # 2c. Surface Area of Rectangular Box / Room Walls & Paint Spread Rate (remaining medium)
    for l_m in [3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 7.0, 8.0]:
        if b.done("medium"):
            break
        for w_m in [3.0, 3.5, 4.0, 4.5, 5.0]:
            if b.done("medium"):
                break
            for h_m in [2.4, 2.5, 2.8, 3.0, 3.2]:
                for spread in [6, 7, 8, 9, 10]:
                    if b.done("medium"):
                        break
                    wall_area = 2 * (l_m + w_m) * h_m
                    litres_needed = math.ceil(wall_area / spread)
                    q = (f"Four walls of a room measuring {l_m} m long, {w_m} m wide and {h_m:.1f} m high must be painted with 1 coat of paint. "
                         f"If 1 litre covers {spread} $\\text{{m}}^2$, how many whole litres of paint must be bought?")
                    w = [f"{v} L" for v in [
                        litres_needed + 2, max(1, litres_needed - 2), litres_needed + 4,
                        math.ceil((l_m * w_m) / spread), litres_needed * 2, math.ceil((wall_area + l_m * w_m) / spread) + 3,
                        litres_needed + 1, max(1, litres_needed - 1),
                    ] if v != litres_needed]
                    b.add_q("medium", "Surface Area and Paint Coverage", q, f"{litres_needed} L", w,
                            f"Wall area = 2({l_m} + {w_m})×{h_m:.1f} = {wall_area:.1f} m². Litres = {wall_area:.1f} ÷ {spread} ≈ {wall_area/spread:.2f} → {litres_needed} L.")

    # 3. HARD (200): Packaging Optimization (Boxes in Cartons) & Composite Areas with Wastage
    hard_pkg = 0
    for cl, cw, ch in [(60, 40, 30), (75, 50, 40), (80, 50, 40), (90, 60, 30), (100, 60, 45), (120, 80, 60)]:
        if hard_pkg >= 100 or b.done("hard"):
            break
        for bl, bw, bh in [(15, 10, 10), (20, 10, 15), (12, 10, 10), (20, 15, 10), (10, 10, 15), (15, 12, 10), (25, 15, 10)]:
            if hard_pkg >= 100 or b.done("hard"):
                break
            fit_l, fit_w, fit_h = cl // bl, cw // bw, ch // bh
            total_boxes = fit_l * fit_w * fit_h
            q = (f"A shipping carton measures {cl} cm × {cw} cm × {ch} cm. Small cereal boxes measuring {bl} cm × {bw} cm × {bh} cm "
                 f"must be packed upright in the exact same orientation (length along carton length, width along width, height along height). "
                 f"What is the maximum number of boxes that fit in one carton?")
            cands = [total_boxes + 8, max(2, total_boxes - 8), total_boxes * 2, max(1, total_boxes // 2), fit_l * fit_w, total_boxes + 12, total_boxes + 4, max(1, total_boxes - 4)]
            w = [f"{v} boxes" for v in cands if v != total_boxes]
            if b.add_q("hard", "Packaging Optimization", q, f"{total_boxes} boxes", w,
                       f"Along L: {cl}÷{bl}={fit_l}; along W: {cw}÷{bw}={fit_w}; along H: {ch}÷{bh}={fit_h}. Total = {fit_l}×{fit_w}×{fit_h} = {total_boxes} boxes."):
                hard_pkg += 1

    # 3b. Tiling a floor with tile size + 10% wastage & box rounding (remaining hard)
    for l_m in [4.0, 4.8, 5.2, 5.6, 6.0, 6.8, 7.2, 8.0]:
        if b.done("hard"):
            break
        for w_m in [3.2, 3.6, 4.0, 4.4, 4.8, 5.2]:
            if b.done("hard"):
                break
            for tile_cm in [30, 40, 50, 60]:
                for tiles_per_box in [5, 6, 8, 10, 12]:
                    if b.done("hard"):
                        break
                    floor_a = l_m * w_m
                    tile_a = (tile_cm / 100.0) ** 2
                    exact_tiles = floor_a / tile_a
                    with_waste = exact_tiles * 1.10
                    boxes = math.ceil(with_waste / tiles_per_box)
                    q = (f"A room measuring {l_m:.1f} m by {w_m:.1f} m is tiled using square {tile_cm} cm × {tile_cm} cm tiles. "
                         f"Allowing 10% extra tiles for cutting/wastage, and given {tiles_per_box} tiles per box, how many whole boxes must be purchased?")
                    cands = [max(1, boxes - 3), max(1, boxes - 1), boxes + 1, boxes + 2, boxes + 4, boxes * 2, boxes + 6, boxes + 8]
                    w = [f"{v} boxes" for v in cands if v != boxes]
                    b.add_q("hard", "Tiling and Wastage Calculations", q, f"{boxes} boxes", w,
                            f"Floor area = {floor_a:.2f} m², tile area = {tile_a:.2f} m² → {exact_tiles:.1f} tiles. +10% wastage = {with_waste:.1f} tiles → {with_waste/tiles_per_box:.2f} → {boxes} boxes.",
                            diagram={"type": "floor_plan_scale", "scale_text": "Tiling", "room_a": "Room Floor", "room_b": "Hall", "length_label": f"{l_m:.1f} m", "width_label": f"{w_m:.1f} m"})

    b.save()


if __name__ == "__main__":
    generate_mathlit11_measurement()
