"""Grade 12 Mathematical Literacy (Paper 2) — Maps, Plans & Representations generator."""

from __future__ import annotations

import json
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

TOPIC_LABEL = "Maps, Plans and Representations"
PAPER = "Paper 2"


def generate_questions():
    rng = random.Random(random.getrandbits(64))
    targets = get_target_counts(300, 500, 200)
    questions = []
    seen = set()
    counts = {"easy": 0, "medium": 0, "hard": 0}
    add_q = make_adder(questions, seen, counts, targets, TOPIC_LABEL, paper=PAPER)

    def b_easy_number_scale(r: random.Random) -> bool:
        scale_n = r.choice([50000, 100000, 250000, 500000])
        map_cm = round(r.uniform(3.2, 24.8), 1)
        actual_km = round((map_cm * scale_n) / 100000.0, 2)
        t1, t2 = r.sample(SA_TOWNS, 2)
        if r.random() < 0.6:
            q = (
                f"On a regional road map with a scale of 1 : {fmt_int(scale_n)}, the straight-line map distance between {t1} and {t2} is {map_cm:.1f} cm. "
                f"Calculate the actual distance in kilometres (to 2 d.p.)."
            )
            ans, wrs = ml_numeric_distractors(actual_km, unit="km", decimals=2, custom_vals=[round(actual_km * 10.0, 2), round(actual_km / 10.0, 2), round(map_cm * scale_n / 1000.0, 2), round(actual_km * 0.5, 2)])
            exp = f"Actual cm = {map_cm:.1f} × {fmt_int(scale_n)} cm. Divide by 100 000 cm/km = {actual_km:.2f} km."
        else:
            q = f"Two towns, {t1} and {t2}, lie {actual_km:.2f} km apart on a 1 : {fmt_int(scale_n)} map. How many centimetres apart do they appear on the map (to 1 d.p.)?"
            ans, wrs = ml_numeric_distractors(map_cm, unit="cm", decimals=1, custom_vals=[round(map_cm * 10.0, 1), round(map_cm / 10.0, 1), round(map_cm * 0.5, 1), round(map_cm * 2.0, 1)])
            exp = f"Map distance = ({actual_km:.2f} × 100 000) ÷ {fmt_int(scale_n)} = {map_cm:.1f} cm."
        return add_q("easy", "Number Scale Conversions", q, ans, wrs, exp, "Routine Procedures")

    def b_easy_strip_map_distances(r: random.Random) -> bool:
        d_start = r.randint(120, 420)
        d_next = d_start + r.randint(85, 260)
        d_end = d_next + r.randint(110, 310)
        t1, t2, t3 = r.sample(SA_TOWNS, 3)
        sub_dist = d_end - d_start
        q = (
            f"An N1 highway strip map lists cumulative distances from Cape Town: {t1} ({d_start} km), {t2} ({d_next} km), and {t3} ({d_end} km). "
            f"Calculate the driving distance directly from {t1} to {t3}."
        )
        ans, wrs = ml_numeric_distractors(sub_dist, unit="km", decimals=0, custom_vals=[d_next - d_start, d_end - d_next, d_end + d_start, sub_dist + 40])
        exp = f"Distance = {d_end} - {d_start} = {sub_dist} km."
        return add_q("easy", "Strip Map Distances", q, ans, wrs, exp, "Routine Procedures")

    # ── MEDIUM POOL ───────────────────────────────────────────────────────────
    def b_med_floor_plan_dimensions(r: random.Random) -> bool:
        scale_n = r.choice([50, 75, 100, 120, 150])
        len_cm = round(r.uniform(5.0, 14.0), 1)
        wid_cm = round(r.uniform(3.5, 9.0), 1)
        act_l = round((len_cm * scale_n) / 100.0, 2)
        act_w = round((wid_cm * scale_n) / 100.0, 2)
        act_area = round(act_l * act_w, 2)
        room = r.choice(["Main Bedroom", "Boardroom", "Open-Plan Lounge", "Workshop Bay", "Dining Hall"])
        diag = {
            "type": "floor_plan_scale",
            "config": {"title": f"Building Floor Plan (1:{scale_n})", "room_a": room, "room_b": "Store Room", "length_label": f"{len_cm:.1f} cm", "width_label": f"{wid_cm:.1f} cm", "scale_text": f"1 : {scale_n}", "span_room_a": True},
        } if r.random() < 0.45 else None
        q = (
            f"On a house plan drawn to a scale of 1 : {scale_n}, the {room} measures {len_cm:.1f} cm by {wid_cm:.1f} cm. "
            f"Calculate the ACTUAL floor area of the {room} in square metres (to 2 d.p.)."
        )
        ans, wrs = ml_numeric_distractors(
            act_area, unit="m²", decimals=2,
            custom_vals=[round(len_cm * wid_cm * scale_n / 100.0, 2), round(act_l + act_w, 2), round(2 * (act_l + act_w), 2), round(act_area * 10.0, 2)],
        )
        exp = f"Actual dimensions: {len_cm:.1f}×{scale_n}/100 = {act_l:.2f} m and {wid_cm:.1f}×{scale_n}/100 = {act_w:.2f} m. Area = {act_l:.2f} × {act_w:.2f} = {act_area:.2f} m²."
        return add_q("medium", "Architectural Floor Plans", q, ans, wrs, exp, "Application", diag)

    def b_med_travel_time_stops_and_fuel(r: random.Random) -> bool:
        name = r.choice(SA_NAMES)
        t1, t2 = r.sample(SA_TOWNS, 2)
        dist = r.randint(240, 680)
        if r.random() < 0.55:
            speed = r.choice([80, 90, 100, 110])
            drive_mins = round((dist / speed) * 60.0)
            stop_mins = r.choice([25, 35, 45, 50])
            tot_mins = drive_mins + stop_mins
            dep_h = r.randint(6, 11)
            dep_m = r.choice([0, 15, 30, 45])
            arr_total_m = dep_h * 60 + dep_m + tot_mins
            arr_h = (arr_total_m // 60) % 24
            arr_m = arr_total_m % 60
            ans = f"{arr_h:02d}:{arr_m:02d}"
            # Build >= 6 realistic wrong clock strings
            wrs = []
            for dm in (-stop_mins, 30, -30, 60, -60, 15, 45, 90):
                t_m = arr_total_m + dm
                cand = f"{(t_m // 60) % 24:02d}:{t_m % 60:02d}"
                if cand != ans and cand not in wrs:
                    wrs.append(cand)
            q = (
                f"{name} leaves {t1} at {dep_h:02d}:{dep_m:02d} to drive {dist} km to {t2} at an average driving speed of {speed} km/h, "
                f"making one rest stop of {stop_mins} minutes along the way. At what 24-hour time will {name} reach {t2}?"
            )
            exp = f"Driving time = {dist} ÷ {speed} = {drive_mins // 60}h {drive_mins % 60:02d}m. Total travel with {stop_mins} min stop = {tot_mins} min -> Arrival {ans}."
            return add_q("medium", "Speed, Distance & Travel Schedules", q, ans, wrs, exp, "Application")

        cons = round(r.uniform(6.4, 9.8), 1)
        petrol_p = round(r.uniform(21.5, 25.4), 2)
        litres = (dist / 100.0) * cons
        fuel_cost = round(litres * petrol_p, 2)
        q = (
            f"{name} drives {dist} km from {t1} to {t2} in a car consuming {cons:.1f} litres of petrol per 100 km. "
            f"If petrol costs R{petrol_p:.2f}/litre, calculate the total fuel cost for the trip."
        )
        ans, wrs = ml_rand_distractors(fuel_cost, 2, custom_vals=[round(litres, 2), round((dist / cons) * petrol_p, 2), round(fuel_cost * 2.0, 2), round(fuel_cost * 0.5, 2)])
        exp = f"Litres needed = ({dist}/100) × {cons:.1f} = {litres:.2f} L. Cost = {litres:.2f} × R{petrol_p:.2f} = {ans}."
        return add_q("medium", "Fuel Consumption & Cost", q, ans, wrs, exp, "Routine Procedures")

    def b_med_bar_scale_calc(r: random.Random) -> bool:
        bar_cm = round(r.uniform(2.5, 6.0), 1)
        bar_km = r.choice([10, 15, 20, 25, 30, 50])
        meas_cm = round(r.uniform(6.5, 19.5), 1)
        act_km = round((meas_cm / bar_cm) * bar_km, 1)
        t1, t2 = r.sample(SA_TOWNS, 2)
        q = (
            f"A tourist map's bar scale measures {bar_cm:.1f} cm long representing {bar_km} km in reality. "
            f"If the route from {t1} to {t2} measures {meas_cm:.1f} cm on the map, calculate the actual distance in km (to 1 d.p.)."
        )
        ans, wrs = ml_numeric_distractors(act_km, unit="km", decimals=1, custom_vals=[round(meas_cm * bar_km, 1), round((bar_cm / meas_cm) * bar_km, 1), round(act_km * 0.5, 1), round(act_km * 2.0, 1)])
        exp = f"Scale rate = {bar_km} / {bar_cm:.1f} km per cm. Actual = {meas_cm:.1f} × ({bar_km} ÷ {bar_cm:.1f}) = {act_km:.1f} km."
        return add_q("medium", "Bar Scale Interpretation", q, ans, wrs, exp, "Application")

    # ── HARD POOL ─────────────────────────────────────────────────────────────
    def b_hard_route_comparison(r: random.Random) -> bool:
        t1, t2 = r.sample(SA_TOWNS, 2)
        for _ in range(25):
            d_toll = r.randint(280, 480)
            d_free = d_toll + r.randint(55, 135)
            cons = round(r.uniform(6.8, 9.5), 1)
            petrol = round(r.uniform(22.0, 25.0), 2)
            toll_fee = r.randint(95, 240)
            cost_toll_raw = (d_toll / 100.0) * cons * petrol + toll_fee
            cost_free_raw = (d_free / 100.0) * cons * petrol
            cost_toll = round(cost_toll_raw, 2)
            cost_free = round(cost_free_raw, 2)
            diff_raw = round(abs(cost_toll_raw - cost_free_raw), 2)
            diff = round(abs(cost_toll - cost_free), 2)
            if diff == diff_raw:
                break
        cheaper = "Route A: Toll Highway" if cost_toll < cost_free else "Route B: Regional Bypass"

        diag = {
            "type": "accounting_schedule",
            "config": {
                "title": f"Route Options: {t1} to {t2}",
                "headers": ["Route", "Distance", "Tolls"],
                "rows": [
                    ["Route A: Toll Highway", f"{d_toll} km", fmt_rand(toll_fee, 0)],
                    ["Route B: Regional Bypass", f"{d_free} km", "R0"],
                ],
            },
        }
        q = (
            f"Comparing two routes between {t1} and {t2} at {cons:.1f} L/100 km and petrol at R{petrol:.2f}/L: "
            f"Route A (Toll Highway) is {d_toll} km with {fmt_rand(toll_fee, 0)} in tolls; Route B (Regional Bypass) is {d_free} km with R0 tolls. "
            f"Calculate the Rand difference in total travel cost between the two routes."
        )
        ans, wrs = ml_rand_distractors(diff, 2, custom_vals=[cost_toll, cost_free, float(toll_fee), round(diff + toll_fee, 2)])
        exp = f"Route A (Toll Highway) cost = {fmt_rand(cost_toll)}; Route B (Regional Bypass) cost = {fmt_rand(cost_free)}. Difference = {ans} ({cheaper} is cheaper)."
        return add_q("hard", "Route Cost Optimisation", q, ans, wrs, exp, "Evaluation", diag)

    def b_hard_derive_photocopied_scale(r: random.Random) -> bool:
        actual_m = round(r.uniform(6.4, 18.6), 1)
        meas_cm = round(r.uniform(4.2, 11.8), 1)
        scale_factor = round((actual_m * 100.0) / meas_cm)
        q = (
            f"An architectural plan was photocopied slightly smaller, making its printed ratio inaccurate. "
            f"A wall labelled as {actual_m:.1f} m long measures exactly {meas_cm:.1f} cm on the printout with a ruler. "
            f"Determine the true scale of the photocopied plan in the form 1 : n (rounded to nearest whole number)."
        )
        ans, wrs = ml_numeric_distractors(
            scale_factor, unit="1 :", decimals=0,
            custom_vals=[round(actual_m / meas_cm), round((actual_m * 1000.0) / meas_cm), round(scale_factor * 0.5), round(scale_factor * 2.0)],
        )
        exp = f"Convert actual length to cm: {actual_m:.1f} × 100 = {actual_m * 100:.0f} cm. Scale = {meas_cm:.1f} : {actual_m * 100:.0f} = 1 : {scale_factor}."
        return add_q("hard", "Deriving Plan Scale (Photocopy Check)", q, ans, wrs, exp, "Analysis")

    def b_hard_flight_time_zones(r: random.Random) -> bool:
        city_dest, tz_dest = r.choice([("London (UTC+0)", 0), ("New York (UTC-5)", -5), ("Dubai (UTC+4)", 4), ("Perth (UTC+8)", 8), ("Sao Paulo (UTC-3)", -3)])
        dep_h = r.randint(16, 22)
        dep_m = r.choice([0, 15, 30, 45])
        dur_h = r.randint(7, 13)
        dur_m = r.choice([10, 25, 40, 50])
        # JHB is UTC+2 -> local time diff = tz_dest - 2
        offset_h = tz_dest - 2
        arr_mins_total = (dep_h * 60 + dep_m) + (dur_h * 60 + dur_m) + offset_h * 60
        day_shift = arr_mins_total // (24 * 60)
        arr_h = (arr_mins_total // 60) % 24
        arr_m = arr_mins_total % 60
        ans = f"{arr_h:02d}:{arr_m:02d}"
        wrs = []
        for dm in (-offset_h * 60, 60, -60, 120, -120, 30, -30, 180):
            tm = arr_mins_total + dm
            cand = f"{(tm // 60) % 24:02d}:{tm % 60:02d}"
            if cand != ans and cand not in wrs:
                wrs.append(cand)
        q = (
            f"A flight departs Johannesburg (UTC+2) at {dep_h:02d}:{dep_m:02d} bound for {city_dest}. "
            f"If the total flying time is {dur_h} hours {dur_m} minutes, calculate the LOCAL 24-hour arrival time in {city_dest.split(' (')[0]}."
        )
        exp = f"JHB arrival time = {((dep_h*60+dep_m+dur_h*60+dur_m)//60)%24:02d}:{(dep_m+dur_m)%60:02d}. Adjust by {offset_h:+d} hours time-zone difference -> Local arrival = {ans}."
        return add_q("hard", "International Flight Time Zones", q, ans, wrs, exp, "Higher-Order Reasoning")

    builders = {
        "easy": [b_easy_number_scale, b_easy_number_scale, b_easy_strip_map_distances, b_easy_strip_map_distances],
        "medium": [b_med_floor_plan_dimensions, b_med_floor_plan_dimensions, b_med_travel_time_stops_and_fuel, b_med_travel_time_stops_and_fuel, b_med_bar_scale_calc],
        "hard": [b_hard_route_comparison, b_hard_derive_photocopied_scale, b_hard_flight_time_zones],
    }
    run_balanced_builders(builders, targets, counts, rng)
    return questions


if __name__ == "__main__":
    t0 = time.time()
    qs = generate_questions()
    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../dataset/grade12/mathematical_literacy/paper2_mathlit12_maps_plans.json"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(qs, f, indent=2, ensure_ascii=False)
    diffs = {d: sum(1 for q in qs if q["difficulty"] == d) for d in ("easy", "medium", "hard")}
    print(f"SUCCESS: {out_path} generated in {time.time() - t0:.2f}s with {len(qs)} questions ({diffs}).")
