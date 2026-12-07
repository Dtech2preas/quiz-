import os
import random
import sys

cur_dir = os.path.dirname(__file__)
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from mathlit11_common import MathLit11BankBuilder


def generate_mathlit11_maps_plans():
    random.seed(11306)
    b = MathLit11BankBuilder(
        "paper2_mathlit11_maps_plans.json",
        "ML11_P2_MAP",
        "Maps, Plans and Other Representations",
        "paper2",
    )

    # 1. EASY (300): Number Scales (map -> real m/km), Compass Directions, Scale Definitions
    for scale in [25, 50, 75, 100, 150, 200, 250, 500, 1000, 25000, 50000, 100000, 250000]:
        if b.done("easy"):
            break
        for map_cm in range(2, 30):
            if b.done("easy"):
                break
            real_cm = map_cm * scale
            if scale <= 1000:
                real_m = real_cm / 100.0
                ans = f"{real_m:.2f} m" if real_m != int(real_m) else f"{int(real_m)} m"
                w = [f"{v} m" for v in [real_m * 10, real_m / 10, real_m * 2, real_m + 5, max(0.5, real_m - 2), map_cm * scale] if str(v) != ans.split()[0]]
                q = f"A house floor plan uses a number scale of 1 : {scale}. A wall measures {map_cm} cm on the plan. What is its actual length in metres?"
                diag = {"type": "floor_plan_scale", "scale_text": f"1 : {scale}", "room_a": "Lounge", "room_b": "Kitchen", "length_label": f"{map_cm} cm (plan)", "width_label": "Width"}
            else:
                real_km = real_cm / 100000.0
                fmt_km = lambda v: f"{int(round(v))} km" if abs(v - round(v)) < 1e-9 else f"{v:.2f} km"
                ans = fmt_km(real_km)
                w = [fmt_km(v) for v in [real_km * 10, real_km / 10, real_km * 2, real_km + 1.5, max(0.1, real_km - 0.5), map_cm * (scale / 1000)] if abs(v - real_km) > 0.01]
                q = f"On a provincial road map with scale 1 : {scale:,}, two towns are {map_cm} cm apart. Calculate the actual straight-line distance in kilometres."
                diag = None
            b.add_q("easy", "Number Scales", q, ans, w,
                    f"Actual distance = {map_cm} cm × {scale:,} = {real_cm:,} cm = {ans}.", diagram=diag)

    # Compass opposites & relative directions
    comp_pairs = [
        ("North-East (NE)", "South-West (SW)"),
        ("North-West (NW)", "South-East (SE)"),
        ("North (N)", "South (S)"),
        ("East (E)", "West (W)"),
        ("North-North-East (NNE)", "South-South-West (SSW)"),
    ]
    all_dirs = ["North (N)", "South (S)", "East (E)", "West (W)", "North-East (NE)", "North-West (NW)", "South-East (SE)", "South-West (SW)", "South-South-West (SSW)"]
    for d1, d2 in comp_pairs:
        for ctx in ["on a campus map", "on a national park trail map", "on a street grid", "from a central fountain", "on an architectural site plan"]:
            if b.done("easy"):
                break
            b.add_q("easy", "Compass Directions",
                    f"If Building B lies {d1} of Building A {ctx}, in which compass direction does Building A lie from Building B?",
                    d2, [d for d in all_dirs if d != d2],
                    f"The opposite compass bearing of {d1} is {d2}.",
                    diagram={"type": "floor_plan_scale", "scale_text": "1 : 200", "room_a": "Block A", "room_b": "Block B"})

    # 2. MEDIUM (500): Reverse Scale (real -> map mm/cm), Bar Scale Calculations, Floor Plan Area from Scale, Elevation Plans
    # 2a. Reverse scale: actual length -> map measurement in cm/mm (170)
    med_rev = 0
    for scale in [25, 50, 75, 100, 125, 150, 200, 250, 400, 500]:
        if med_rev >= 170 or b.done("medium"):
            break
        for real_m in [1.5, 2.0, 2.5, 3, 4.5, 6, 7.5, 9, 10, 12, 15, 18, 20, 24, 30, 36, 45, 50]:
            if med_rev >= 170 or b.done("medium"):
                break
            map_cm = round((real_m * 100.0) / scale, 2)
            ans = f"{map_cm:.1f} cm" if map_cm != int(map_cm) else f"{int(map_cm)} cm"
            q = f"An actual classroom wall is {real_m} m long. How long should it be drawn (in cm) on a floor plan with scale 1 : {scale}?"
            cands = [map_cm * 10, map_cm / 10, map_cm * 2, map_cm + 2.5, max(0.2, map_cm - 1.5), real_m * scale / 100, map_cm + 4.0, map_cm + 6.0]
            w = [f"{v:.1f} cm" for v in cands if abs(v - map_cm) > 0.05]
            if b.add_q("medium", "Number Scales", q, ans, w,
                       f"{real_m} m = {real_m*100:.0f} cm. Plan length = {real_m*100:.0f} ÷ {scale} = {ans}.",
                       diagram={"type": "floor_plan_scale", "scale_text": f"1 : {scale}", "room_a": "Classroom", "room_b": "Store", "length_label": f"{real_m} m (actual)"}):
                med_rev += 1

    # 2b. Actual room floor area from scaled plan dimensions (180)
    med_area = 0
    for scale in [50, 75, 100, 150, 200, 250]:
        if med_area >= 180 or b.done("medium"):
            break
        for l_cm in [3, 4, 5, 6, 7, 8, 9, 10, 12]:
            if med_area >= 180 or b.done("medium"):
                break
            for w_cm in [2, 3, 4, 5, 6, 8]:
                if med_area >= 180 or b.done("medium"):
                    break
                real_l = (l_cm * scale) / 100.0
                real_w = (w_cm * scale) / 100.0
                area = round(real_l * real_w, 2)
                q = (f"On a house plan with scale 1 : {scale}, a rectangular bedroom measures {l_cm} cm by {w_cm} cm. "
                     f"Calculate the actual floor area of the bedroom in $\\text{{m}}^2$.")
                cands = [l_cm * w_cm, area * 10, area / 10, area * 2, 2 * (real_l + real_w), area + 6.0, max(1.0, area - 5.0), area + 12.0]
                w = [f"{v:.2f} m²" for v in cands if abs(v - area) > 0.1]
                if b.add_q("medium", "Floor Plans", q, f"{area:.2f} m²", w,
                           f"Actual dimensions: {real_l:.1f} m × {real_w:.1f} m. Area = {real_l:.1f} × {real_w:.1f} = {area:.2f} m².",
                           diagram={"type": "floor_plan_scale", "scale_text": f"1 : {scale}", "room_a": "Bedroom", "room_b": "Bathroom", "length_label": f"{l_cm} cm", "width_label": f"{w_cm} cm", "span_room_a": True}):
                    med_area += 1

    # 2c. Determining scale 1 : N from bar scale or measured length (remaining medium)
    for bar_cm in [1, 2, 3, 4, 5, 8, 10]:
        if b.done("medium"):
            break
        for rep_km in [1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50]:
            if b.done("medium"):
                break
            for ctx in ["a hiking trail map", "a city street map", "a municipal zoning map", "a road atlas", "a tourist guide map", "a provincial cycling map"]:
                if b.done("medium"):
                    break
                real_cm = rep_km * 100000
                if real_cm % bar_cm != 0:
                    continue
                n_scale = real_cm // bar_cm
                q = f"A bar scale on {ctx} shows that {bar_cm} cm on the map represents an actual distance of {rep_km} km. Express this as a unit ratio scale (1 : N)."
                corr = f"1 : {n_scale:,}"
                w = [f"1 : {v:,}" for v in [n_scale * 10, n_scale // 10, n_scale * 2, n_scale // 2, rep_km * 1000, bar_cm * rep_km * 1000, n_scale + 10000, n_scale + 25000] if v != n_scale and v > 0]
                b.add_q("medium", "Bar Scales and Scale Conversion", q, corr, w,
                        f"{rep_km} km = {real_cm:,} cm. Ratio = {bar_cm} : {real_cm:,} = 1 : {n_scale:,}.")

    # 3. HARD (200): Travel Time + Fuel Stops on Strip Maps, Packaging / Seating Layout Capacity, Elevation & Orientation Analysis
    # 3a. Strip map distance, average speed, rest stops & arrival time (100)
    hard_trip = 0
    for d1 in [140, 185, 220, 260]:
        for d2 in [130, 165, 210, 250]:
            for spd in [90, 100, 110]:
                for rest_min in [20, 30, 45]:
                    if hard_trip >= 100 or b.done("hard"):
                        break
                    tot_d = d1 + d2
                    drive_min = round((tot_d / spd) * 60)
                    tot_min = drive_min + rest_min
                    start_h = 7
                    arr_h = start_h + (tot_min // 60)
                    arr_m = tot_min % 60
                    corr = f"{arr_h:02d}:{arr_m:02d}"
                    q = (f"On a strip map, Town B is {d1} km from Town A, and Town C is {d2} km past Town B. "
                         f"A family departs Town A at 07:00, drives at an average speed of {spd} km/h, and takes a {rest_min}-minute fuel stop at Town B. "
                         f"At what time (to the nearest minute) do they arrive at Town C?")
                    cands = [
                        (start_h + (drive_min // 60), drive_min % 60),
                        (arr_h, (arr_m + 25) % 60),
                        (arr_h + 1, arr_m),
                        (max(8, arr_h - 1), arr_m),
                        (arr_h, (arr_m + 40) % 60),
                        (arr_h + 2, arr_m),
                    ]
                    w = [f"{h:02d}:{m:02d}" for h, m in cands if f"{h:02d}:{m:02d}" != corr]
                    eq_sym = "=" if (tot_d * 60) % spd == 0 else "≈"
                    if b.add_q("hard", "Strip Maps and Travel Time", q, corr, w,
                               f"Total distance = {d1}+{d2} = {tot_d} km. Driving time = {tot_d}/{spd} h {eq_sym} {drive_min} min. Plus {rest_min} min stop = {tot_min} min → arrival {corr}."):
                        hard_trip += 1

    # 3b. Carpeting / Tiling a scaled floor plan with cost per m² (remaining hard)
    for scale in [50, 100]:
        for l_cm in [5, 6, 7, 8, 9, 10]:
            for w_cm in [4, 5, 6, 7]:
                for cost_m2 in [180, 220, 250, 320]:
                    if b.done("hard"):
                        break
                    real_l = (l_cm * scale) / 100.0
                    real_w = (w_cm * scale) / 100.0
                    area = real_l * real_w
                    tot_cost = round(area * cost_m2, 2)
                    q = (f"A dining room measures {l_cm} cm by {w_cm} cm on a floor plan drawn to scale 1 : {scale}. "
                         f"If laminate flooring costs R{cost_m2} per $\\text{{m}}^2$ (no wastage), calculate the total flooring cost.")
                    w = [f"R{v:,.2f}" for v in [
                        l_cm * w_cm * cost_m2, tot_cost * 1.15, tot_cost * 0.85,
                        2 * (real_l + real_w) * cost_m2, tot_cost * 2, tot_cost + 500, max(50, tot_cost - 500),
                    ] if abs(v - tot_cost) > 1.0]
                    b.add_q("hard", "Floor Plans and Costing", q, f"R{tot_cost:,.2f}", w,
                            f"Actual size = {real_l:.1f} m × {real_w:.1f} m = {area:.2f} m². Cost = {area:.2f} × R{cost_m2} = R{tot_cost:,.2f}.",
                            diagram={"type": "floor_plan_scale", "scale_text": f"1 : {scale}", "room_a": "Dining Room", "room_b": "Passage", "length_label": f"{l_cm} cm", "width_label": f"{w_cm} cm"})

    b.save()


if __name__ == "__main__":
    generate_mathlit11_maps_plans()
