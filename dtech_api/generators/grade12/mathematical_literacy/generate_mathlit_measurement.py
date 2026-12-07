"""Grade 12 Mathematical Literacy (Paper 2) — Measurement generator."""

from __future__ import annotations

import json
import math
import os
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _mathlit_common import (
    SA_NAMES,
    SA_TOWNS,
    fmt_int,
    fmt_rand,
    get_target_counts,
    make_adder,
    ml_numeric_distractors,
    ml_rand_distractors,
    run_balanced_builders,
)

TOPIC_LABEL = "Measurement"
PAPER = "Paper 2"
PI_DBE = 3.142


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper=PAPER)

    def b_easy_conversions(r: random.Random) -> bool:
        mode = r.choice(["temp_c_to_f", "temp_f_to_c", "miles_to_km", "m3_to_litres"])
        if mode == "temp_c_to_f":
            c_deg = r.randint(140, 230)
            f_deg = round(1.8 * c_deg + 32.0, 1)
            q = f"A South African recipe bakes at {c_deg}°C. Using the formula °F = 1.8 × °C + 32, convert this oven temperature to °F."
            ans, wrs = ml_numeric_distractors(f_deg, unit="°F", decimals=1, custom_vals=[round(1.8 * c_deg, 1), round((c_deg - 32.0) / 1.8, 1), round(c_deg + 32.0, 1)])
            exp = f"°F = (1.8 × {c_deg}) + 32 = {f_deg:.1f}°F."
        elif mode == "temp_f_to_c":
            f_deg = r.randint(300, 460)
            c_deg = round((f_deg - 32.0) / 1.8, 1)
            q = f"An American recipe calls for {f_deg}°F. Using °C = (°F - 32) ÷ 1.8, convert this temperature to °C (to 1 decimal place)."
            ans, wrs = ml_numeric_distractors(c_deg, unit="°C", decimals=1, custom_vals=[round(f_deg / 1.8, 1), round(f_deg - 32.0, 1), round(1.8 * f_deg + 32.0, 1)])
            exp = f"°C = ({f_deg} - 32) ÷ 1.8 = {c_deg:.1f}°C."
        elif mode == "miles_to_km":
            miles = r.randint(45, 380)
            km = round(miles * 1.609, 1)
            q = f"A UK travel itinerary lists a driving distance of {miles} miles. Given 1 mile = 1.609 km, convert this distance to kilometres (to 1 d.p.)."
            ans, wrs = ml_numeric_distractors(km, unit="km", decimals=1, custom_vals=[round(miles / 1.609, 1), round(miles * 1.5, 1), round(km * 0.5, 1)])
            exp = f"Distance = {miles} × 1.609 = {km:.1f} km."
        else:
            m3 = round(r.uniform(1.8, 14.5), 2)
            litres = round(m3 * 1000.0)
            q = f"A household storage tank has a volume of {m3:.2f} m³. Given 1 m³ = 1 000 litres, state its capacity in litres."
            ans, wrs = ml_numeric_distractors(litres, unit="litres", decimals=0, custom_vals=[round(m3 * 100.0), round(m3 * 10000.0), round(litres * 0.5)])
            exp = f"Capacity = {m3:.2f} × 1 000 = {fmt_int(litres)} litres."
        return add_q("easy", "Unit & Temperature Conversions", q, ans, wrs, exp, "Routine Procedures")

    def b_easy_perimeter_area(r: random.Random) -> bool:
        l_m = round(r.uniform(4.2, 12.5), 1)
        w_m = round(r.uniform(3.1, 8.4), 1)
        if r.random() < 0.5:
            area = round(l_m * w_m, 2)
            q = f"A rectangular classroom in {r.choice(SA_TOWNS)} measures {l_m:.1f} m by {w_m:.1f} m. Calculate its floor area in m²."
            ans, wrs = ml_numeric_distractors(area, unit="m²", decimals=2, custom_vals=[round(2 * (l_m + w_m), 2), round(l_m + w_m, 2), round(area * 0.5, 2)])
            exp = f"Area = length × width = {l_m:.1f} × {w_m:.1f} = {area:.2f} m²."
        else:
            perim = round(2.0 * (l_m + w_m), 1)
            q = f"A vegetable garden measuring {l_m:.1f} m long and {w_m:.1f} m wide needs perimeter fencing. Calculate the total perimeter in metres."
            ans, wrs = ml_numeric_distractors(perim, unit="m", decimals=1, custom_vals=[round(l_m + w_m, 1), round(l_m * w_m, 1), round(perim * 0.5, 1)])
            exp = f"Perimeter = 2({l_m:.1f} + {w_m:.1f}) = {perim:.1f} m."
        return add_q("easy", "Perimeter & Area", q, ans, wrs, exp, "Routine Procedures")

    # ── MEDIUM POOL ───────────────────────────────────────────────────────────
    def b_med_paint_walls_and_tins(r: random.Random) -> bool:
        name = r.choice(SA_NAMES)
        l_m = round(r.uniform(4.0, 8.5), 1)
        w_m = round(r.uniform(3.2, 6.0), 1)
        h_m = round(r.uniform(2.5, 3.2), 1)
        openings = round(r.uniform(3.2, 7.8), 1)
        wall_area = round(2.0 * (l_m + w_m) * h_m - openings, 2)
        spread = r.choice([7.5, 8.0, 9.0, 10.0])
        coats = r.choice([2, 3])
        litres_req = (wall_area * coats) / spread
        tin_l = r.choice([5, 10])
        tins_needed = math.ceil(litres_req / tin_l)
        tin_price = r.randint(380, 950)
        tot_cost = tins_needed * tin_price

        diag = {
            "type": "floor_plan_scale",
            "config": {"title": f"{name}'s Room Plan", "room_a": f"{l_m:.1f}m × {w_m:.1f}m", "room_b": f"Height {h_m:.1f}m", "length_label": f"{l_m:.1f} m", "width_label": f"{w_m:.1f} m", "scale_text": "Walls"},
        } if r.random() < 0.4 else None

        if r.random() < 0.5:
            q = (
                f"{name} paints the inside walls (excluding doors/windows totalling {openings:.1f} m²) of a room {l_m:.1f} m long, "
                f"{w_m:.1f} m wide, and {h_m:.1f} m high using {coats} coats. Paint covers {spread:.1f} m² per litre and is sold only in {tin_l}-litre tins. "
                f"How many tins of paint must {name} buy?"
            )
            ans, wrs = ml_numeric_distractors(
                tins_needed, unit="tins", decimals=0,
                custom_vals=[max(1, math.ceil(wall_area / (spread * tin_l))), max(1, math.floor(litres_req / tin_l)), tins_needed + 2, tins_needed * 2],
            )
            exp = f"Paintable wall area = 2({l_m:.1f}+{w_m:.1f})×{h_m:.1f} - {openings:.1f} = {wall_area:.2f} m². For {coats} coats: ({wall_area:.2f}×{coats})÷{spread:.1f} = {litres_req:.2f} L -> {tins_needed} × {tin_l}L tins."
        else:
            q = (
                f"{name} needs to paint {wall_area:.1f} m² of interior wall with {coats} coats (coverage: {spread:.1f} m²/litre). "
                f"Paint is sold in {tin_l}-litre tins at {fmt_rand(tin_price, 0)} per tin. Calculate the total cost of paint tins required."
            )
            ans, wrs = ml_rand_distractors(tot_cost, 0, custom_vals=[max(1, math.ceil(wall_area / (spread * tin_l))) * tin_price, (tins_needed + 1) * tin_price, round(litres_req * tin_price)])
            exp = f"Litres needed = ({wall_area:.1f}×{coats})÷{spread:.1f} = {litres_req:.2f} L -> {tins_needed} tins × {fmt_rand(tin_price, 0)} = {ans}."
        return add_q("medium", "Wall Surface Area & Painting Cost", q, ans, wrs, exp, "Application", diag)

    def b_med_cylindrical_jojo_tank(r: random.Random) -> bool:
        town = r.choice(SA_TOWNS)
        diam_m = round(r.uniform(1.4, 2.8), 2)
        rad_m = diam_m / 2.0
        h_m = round(r.uniform(1.6, 3.0), 2)
        vol_m3 = PI_DBE * (rad_m ** 2) * h_m
        cap_litres = round(vol_m3 * 1000.0)
        flow_l_min = r.randint(18, 45)
        fill_mins = round(cap_litres / flow_l_min, 1)

        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": f"{town}: JoJo Tank Specifications",
                "headers": ["Parameter", "Measurement"],
                "rows": [
                    ["Inner Diameter", f"{diam_m:.2f} m"],
                    ["Inner Height", f"{h_m:.2f} m"],
                    ["Constant π", "3.142"],
                ],
            },
        } if r.random() < 0.4 else None

        if r.random() < 0.6:
            q = (
                f"A cylindrical JoJo rainwater tank in {town} has an inner diameter of {diam_m:.2f} m and height of {h_m:.2f} m. "
                f"Using V = π × r² × h (with π = 3.142 and 1 m³ = 1 000 L), calculate its full capacity in litres (nearest whole litre)."
            )
            wrong_diam = round(PI_DBE * (diam_m ** 2) * h_m * 1000.0)
            ans, wrs = ml_numeric_distractors(cap_litres, unit="litres", decimals=0, custom_vals=[wrong_diam, round(vol_m3, 0), round(2 * PI_DBE * rad_m * h_m * 1000.0), round(cap_litres * 0.5)])
            exp = f"Radius r = {rad_m:.3f} m. Volume = 3.142 × ({rad_m:.3f})² × {h_m:.2f} = {vol_m3:.5f} m³ = {vol_m3 * 1000:.2f} L ≈ {fmt_int(cap_litres)} litres."
        else:
            q = (
                f"An empty cylindrical water tank holding {fmt_int(cap_litres)} litres is filled by a municipal hose flowing at {flow_l_min} litres/minute. "
                f"How many minutes does it take to fill the tank completely (to 1 d.p.)?"
            )
            ans, wrs = ml_numeric_distractors(fill_mins, unit="minutes", decimals=1, custom_vals=[round(fill_mins / 60.0, 1), round(cap_litres / (flow_l_min * 10), 1), round(fill_mins * 0.5, 1)])
            exp = f"Time = {fmt_int(cap_litres)} ÷ {flow_l_min} = {fill_mins:.1f} minutes."
        return add_q("medium", "Cylindrical Tank Volume & Capacity", q, ans, wrs, exp, "Application", diag)

    def b_med_bmi_and_tiling(r: random.Random) -> bool:
        if r.random() < 0.5:
            h_cm = r.randint(155, 194)
            h_m = h_cm / 100.0
            mass_kg = round(r.uniform(54.0, 98.0), 1)
            bmi = round(mass_kg / (h_m ** 2), 1)
            q = f"Using BMI = mass (kg) ÷ [height (m)]², calculate the BMI (to 1 d.p.) of an adult measuring {h_cm} cm tall and weighing {mass_kg:.1f} kg."
            ans, wrs = ml_numeric_distractors(bmi, unit="kg/m²", decimals=1, custom_vals=[round(mass_kg / h_m, 1), round(mass_kg / (h_cm ** 2), 1), round((h_m ** 2) / mass_kg, 1), round(bmi * 0.5, 1)])
            exp = f"Height = {h_m:.2f} m. BMI = {mass_kg:.1f} ÷ ({h_m:.2f})² = {bmi:.1f} kg/m²."
            return add_q("medium", "Body Mass Index (BMI)", q, ans, wrs, exp, "Routine Procedures")

        floor_area = round(r.uniform(18.0, 56.0), 1)
        tile_cm = r.choice([40, 50, 60])
        tile_m2 = (tile_cm / 100.0) ** 2
        tiles_per_box = r.choice([6, 8, 10])
        waste_pct = r.choice([10, 12, 15])
        tot_area_needed = floor_area * (1.0 + waste_pct / 100.0)
        tiles_needed = tot_area_needed / tile_m2
        boxes = math.ceil(tiles_needed / tiles_per_box)
        q = (
            f"A builder tiles a {floor_area:.1f} m² kitchen floor using {tile_cm} cm × {tile_cm} cm square tiles packed {tiles_per_box} per box. "
            f"Allowing {waste_pct}% extra tiles for cutting and breakage, how many whole boxes of tiles must be ordered?"
        )
        no_waste_boxes = math.ceil((floor_area / tile_m2) / tiles_per_box)
        ans, wrs = ml_numeric_distractors(boxes, unit="boxes", decimals=0, custom_vals=[no_waste_boxes, boxes + 3, max(1, boxes - 2), boxes * 2])
        exp = f"Area with {waste_pct}% waste = {tot_area_needed:.2f} m². One tile = {tile_m2:.2f} m² -> {tiles_needed:.1f} tiles -> {boxes} boxes."
        return add_q("medium", "Tiling Area & Wastage", q, ans, wrs, exp, "Application")

    # ── HARD POOL ─────────────────────────────────────────────────────────────
    def b_hard_packaging_orientation(r: random.Random) -> bool:
        # Compare fitting rectangular tins/boxes inside shipping carton L x W x H
        c_l = r.randint(48, 84)
        c_w = r.randint(32, 54)
        c_h = r.randint(24, 42)
        b_l = r.randint(8, 14)
        b_w = r.randint(6, 10)
        b_h = r.randint(6, 10)
        opt1 = (c_l // b_l) * (c_w // b_w) * (c_h // b_h)
        opt2 = (c_l // b_w) * (c_w // b_l) * (c_h // b_h)
        best = max(opt1, opt2)
        # Ensure sensible gap vs continuous volume division mistake!
        vol_div = (c_l * c_w * c_h) // (b_l * b_w * b_h)
        if vol_div == best:
            c_l += 3
            opt1 = (c_l // b_l) * (c_w // b_w) * (c_h // b_h)
            opt2 = (c_l // b_w) * (c_w // b_l) * (c_h // b_h)
            best = max(opt1, opt2)
            vol_div = (c_l * c_w * c_h) // (b_l * b_w * b_h)
        q = (
            f"Small rectangular cereal boxes measuring {b_l} cm × {b_w} cm × {b_h} cm high must be packed UPRIGHT (height {b_h} cm vertical) "
            f"in the same uniform horizontal orientation (either all length-along-length or all width-along-length) "
            f"into a large shipping carton of inner dimensions {c_l} cm × {c_w} cm × {c_h} cm high. "
            f"Determine the MAXIMUM number of upright cereal boxes that physically fit inside one carton."
        )
        ans, wrs = ml_numeric_distractors(
            best, unit="boxes", decimals=0,
            custom_vals=[vol_div, min(opt1, opt2) if min(opt1, opt2) != best else best - 4, best + 6, max(1, best // 2)],
        )
        exp = f"Upright layers = {c_h}//{b_h} = {c_h // b_h}. Orientation A: ({c_l}//{b_l})×({c_w}//{b_w})×{c_h // b_h} = {opt1}; Orientation B: ({c_l}//{b_w})×({c_w}//{b_l})×{c_h // b_h} = {opt2}. Maximum = {best} boxes (must use whole integer division, not volume division)."
        return add_q("hard", "3D Packaging Optimisation", q, ans, wrs, exp, "Higher-Order Reasoning")

    def b_hard_concrete_slab_and_bags(r: random.Random) -> bool:
        l_m = round(r.uniform(5.5, 14.0), 1)
        w_m = round(r.uniform(3.2, 7.5), 1)
        thick_cm = r.choice([10, 12, 15, 18])
        thick_m = thick_cm / 100.0
        vol_m3 = round(l_m * w_m * thick_m, 3)
        bags_per_m3 = r.choice([6, 7, 8])
        tot_bags = math.ceil(vol_m3 * bags_per_m3)
        bag_price = r.randint(92, 128)
        cost = tot_bags * bag_price
        q = (
            f"A contractor pours a rectangular concrete patio {l_m:.1f} m long, {w_m:.1f} m wide, and {thick_cm} cm thick. "
            f"Each 1 m³ of concrete requires {bags_per_m3} bags of cement sold at {fmt_rand(bag_price, 0)} per bag (whole bags only). "
            f"Calculate the total cement cost."
        )
        ans, wrs = ml_rand_distractors(
            cost, 0,
            custom_vals=[math.ceil(l_m * w_m * thick_cm * bags_per_m3) * bag_price, (tot_bags + 2) * bag_price, max(bag_price, (tot_bags - 2) * bag_price), round(vol_m3 * bag_price)],
        )
        exp = f"Thickness = {thick_m:.2f} m -> Volume = {l_m:.1f}×{w_m:.1f}×{thick_m:.2f} = {vol_m3:.3f} m³. Bags = ceil({vol_m3 * bags_per_m3:.2f}) = {tot_bags} bags -> Cost = {ans}."
        return add_q("hard", "Concrete Slab Volume & Costing", q, ans, wrs, exp, "Higher-Order Reasoning")

    def b_hard_external_cylinder_paint(r: random.Random) -> bool:
        rad_m = round(r.uniform(0.75, 1.45), 2)
        h_m = round(r.uniform(1.8, 3.2), 2)
        # Closed outside + top lid painted (base sits on stand, not painted): SA = 2πrh + πr²
        sa = round(2.0 * PI_DBE * rad_m * h_m + PI_DBE * (rad_m ** 2), 2)
        q = (
            f"A farmer paints the outside curved wall AND flat top lid of a closed cylindrical silo (standing flat on concrete, bottom unexposed) "
            f"with radius {rad_m:.2f} m and height {h_m:.2f} m. Using SA = 2πrh + πr² (with π = 3.142), calculate the external surface area to paint (to 2 d.p.)."
        )
        ans, wrs = ml_numeric_distractors(
            sa, unit="m²", decimals=2,
            custom_vals=[
                round(2.0 * PI_DBE * rad_m * h_m + 2.0 * PI_DBE * (rad_m ** 2), 2),
                round(2.0 * PI_DBE * rad_m * h_m, 2),
                round(PI_DBE * (rad_m ** 2) * h_m, 2),
                round(sa * 0.5, 2),
            ],
        )
        exp = f"Curved wall = 2(3.142)({rad_m:.2f})({h_m:.2f}) = {2 * PI_DBE * rad_m * h_m:.2f} m²; Top lid = 3.142({rad_m:.2f})² = {PI_DBE * rad_m**2:.2f} m². Total = {sa:.2f} m²."
        return add_q("hard", "Cylindrical External Surface Area", q, ans, wrs, exp, "Analysis")

    builders = {
        "easy": [b_easy_conversions, b_easy_conversions, b_easy_perimeter_area, b_easy_perimeter_area],
        "medium": [b_med_paint_walls_and_tins, b_med_paint_walls_and_tins, b_med_cylindrical_jojo_tank, b_med_cylindrical_jojo_tank, b_med_bmi_and_tiling],
        "hard": [b_hard_packaging_orientation, b_hard_concrete_slab_and_bags, b_hard_external_cylinder_paint],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/mathematical_literacy/paper2_mathlit12_measurement.json"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {out_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
