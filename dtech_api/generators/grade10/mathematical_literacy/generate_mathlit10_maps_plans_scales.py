"""Grade 10 Mathematical Literacy — Maps, Plans and Scales (Paper 2, Terms 3–4)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathlit10_common import (  # noqa: E402
    KNOW,
    MULTI,
    REAS,
    ROUT,
    MathLit10Bank,
    fmt_num,
    fmt_qty,
    memo,
    numeric_distractors,
)

bank = MathLit10Bank(
    filename="paper2_mathlit10_maps_plans_scales.json",
    prefix="mathlit10_maps",
    topic_name="Maps, Plans and Scales",
    paper="Paper 2",
    term=3,
    default_seed=406,
)

# ---------------------------------------------------------------------------
# EASY (Knowing / Applying Routine Procedures)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Number Scales", KNOW, weight=3.5)
def easy_number_scale_to_metres_or_km(rng):
    scale = rng.choice([100, 200, 500, 1000, 2000, 5000, 10000, 25000, 50000])
    map_cm = rng.randint(2, 18)
    actual_cm = map_cm * scale
    if scale <= 1000:
        ans_m = actual_cm / 100.0
        return {
            "q": f"On a building plan with a scale of $1 : {scale}$, a wall measures ${map_cm}\\text{{ cm}}$. Calculate the actual length of the wall in metres.",
            "a": fmt_qty(ans_m, "m", dp=1),
            "wrongs": numeric_distractors(ans_m, "m", rng, extras=[actual_cm, ans_m * 10, ans_m / 10.0, ans_m * 2], dp=1),
            "memo": memo(
                f"Given: Scale $1 : {scale}$, map length $= {map_cm}\\text{{ cm}}$.",
                "Method: Multiply by scale factor, then divide by $100$ to convert $\\text{cm}$ to $\\text{m}$.",
                f"Calculate: $\\frac{{{map_cm} \\times {scale}}}{{100}}$.",
                f"Answer: ${fmt_num(ans_m, 1)}\\text{{ m}}$.",
            ),
        }
    ans_km = actual_cm / 100000.0
    return {
        "q": f"On a regional map with a scale of $1 : {scale}$, the straight-line distance between two towns is ${map_cm}\\text{{ cm}}$. Calculate the actual distance in kilometres.",
        "a": fmt_qty(ans_km, "km", dp=2),
        "wrongs": numeric_distractors(ans_km, "km", rng, extras=[actual_cm / 100.0, ans_km * 10, ans_km / 10.0, ans_km * 2], dp=2),
        "memo": memo(
            f"Given: Scale $1 : {scale}$, map distance $= {map_cm}\\text{{ cm}}$.",
            "Method: Multiply by scale factor, then divide by $100\\,000$ to convert $\\text{cm}$ to $\\text{km}$.",
            f"Calculate: $\\frac{{{map_cm} \\times {scale}}}{{100\\,000}}$.",
            f"Answer: ${fmt_num(ans_km, 2)}\\text{{ km}}$.",
        ),
    }


@bank.archetype("easy", "Compass Directions", KNOW)
def easy_compass_directions(rng):
    opp = {
        "North": "South", "South": "North", "East": "West", "West": "East",
        "North-East": "South-West", "South-West": "North-East",
        "North-West": "South-East", "South-East": "North-West",
    }
    d1, d2 = rng.choice(list(opp.items()))
    place_a, place_b = rng.choice([("Bloemfontein", "Kimberley"), ("Durban", "Pietermaritzburg"), ("Polokwane", "Tzaneen"), ("Cape Town", "Worcester")])
    return {
        "q": f"On a map, {place_a} is located {d1} of {place_b}. What is the compass direction from {place_a} to {place_b}?",
        "a": d2,
        "wrongs": [k for k in opp.keys() if k != d2][:6],
        "memo": memo(
            f"Given: {place_a} is {d1} of {place_b}.",
            "Compass rule: Reversing the reference point reverses the compass direction.",
            f"Reverse: Opposite of {d1} is {d2}.",
            f"Answer: {d2}.",
        ),
    }


@bank.archetype("easy", "Floor Plans", ROUT, visual=True, weight=3.0)
def easy_floor_plan_room_area(rng):
    scale = rng.choice([50, 100, 200])
    l_cm = rng.randint(3, 10)
    w_cm = rng.randint(2, l_cm)
    l_m = (l_cm * scale) / 100.0
    w_m = (w_cm * scale) / 100.0
    area = l_m * w_m
    room = rng.choice(["bedroom", "kitchen", "lounge", "garage", "office"])
    return {
        "q": f"On a house floor plan drawn to a scale of $1 : {scale}$, a rectangular {room} measures ${l_cm}\\text{{ cm}}$ by ${w_cm}\\text{{ cm}}$. Calculate the actual floor area of the {room} in $\\text{{m}}^{{2}}$.",
        "a": fmt_qty(area, "m^{2}", dp=2),
        "wrongs": numeric_distractors(area, "m^{2}", rng, extras=[l_cm * w_cm, 2 * (l_m + w_m), area * 2, area / 2.0], dp=2),
        "memo": memo(
            f"Given: Scale $1 : {scale}$, plan $= {l_cm}\\text{{ cm}} \\times {w_cm}\\text{{ cm}}$.",
            "Steps: Convert each plan dimension to actual metres first, then multiply.",
            f"Calculate: Actual $= {fmt_num(l_m, 2)}\\text{{ m}} \\times {fmt_num(w_m, 2)}\\text{{ m}}$.",
            f"Answer: ${fmt_num(area, 2)}\\text{{ m}}^{{2}}$.",
        ),
        "diagram": {"type": "floor_plan_scale", "title": f"{room.capitalize()} Plan", "scale": f"1:{scale}", "length": f"{l_cm} cm", "width": f"{w_cm} cm"},
    }


@bank.archetype("easy", "Travel Speed Distance Time", ROUT, term=4, weight=2.5)
def easy_travel_time_or_speed(rng):
    speed = rng.choice([60, 75, 80, 90, 100, 110, 120])
    t_hrs = rng.choice([1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0])
    dist = speed * t_hrs
    if rng.choice([True, False]):
        return {
            "q": f"A bus travels ${fmt_num(dist, 1)}\\text{{ km}}$ at a constant average speed of ${speed}\\text{{ km}}\\cdot\\text{{h}}^{{-1}}$. How many hours does the trip take?",
            "a": fmt_qty(t_hrs, "hour" if t_hrs == 1 else "hours", dp=2),
            "wrongs": numeric_distractors(t_hrs, "hours", rng, extras=[dist * speed, speed / dist, t_hrs * 2, t_hrs / 2.0], dp=2),
            "memo": memo(
                f"Given: $d = {fmt_num(dist, 1)}\\text{{ km}}$, $s = {speed}\\text{{ km}}\\cdot\\text{{h}}^{{-1}}$.",
                "Formula: $t = \\frac{d}{s}$.",
                f"Substitute: $\\frac{{{fmt_num(dist, 1)}}}{{{speed}}}$.",
                f"Answer: ${fmt_num(t_hrs, 2)}\\text{{ {'hour' if t_hrs == 1 else 'hours'}}}$.",
            ),
        }
    return {
        "q": f"A delivery van drives for ${fmt_num(t_hrs, 1)}\\text{{ {'hour' if t_hrs == 1 else 'hours'}}}$ at an average speed of ${speed}\\text{{ km}}\\cdot\\text{{h}}^{{-1}}$. Calculate the distance travelled.",
        "a": fmt_qty(dist, "km", dp=1),
        "wrongs": numeric_distractors(dist, "km", rng, extras=[speed / t_hrs, dist * 2, dist / 2.0, dist + speed], dp=1),
        "memo": memo(
            f"Given: $s = {speed}\\text{{ km}}\\cdot\\text{{h}}^{{-1}}$, $t = {fmt_num(t_hrs, 1)}\\text{{ h}}$.",
            "Formula: $d = s \\times t$.",
            f"Substitute: ${speed} \\times {fmt_num(t_hrs, 1)}$.",
            f"Answer: ${fmt_num(dist, 1)}\\text{{ km}}$.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Applying Routine Procedures / Applying Multi-step Procedures)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Number Scales", MULTI, weight=3.5)
def med_find_scale_factor(rng):
    scale = rng.choice([25, 50, 100, 150, 200, 250, 500])
    plan_cm = rng.randint(4, 16)
    actual_m = (plan_cm * scale) / 100.0
    return {
        "q": f"A wall that is ${fmt_num(actual_m, 2)}\\text{{ m}}$ long in real life is drawn as ${plan_cm}\\text{{ cm}}$ on a floor plan. Determine the number scale of the plan in the form $1 : n$.",
        "a": f"$1 : {scale}$",
        "wrongs": [
            f"$1 : {scale * 10}$",
            f"$1 : {max(1, scale // 10)}$",
            f"$1 : {scale * 2}$",
            f"$1 : {max(1, scale // 2)}$",
            f"${scale} : 1$",
            f"$1 : {scale * 100}$",
        ],
        "memo": memo(
            f"Given: Plan $= {plan_cm}\\text{{ cm}}$, Actual $= {fmt_num(actual_m, 2)}\\text{{ m}} = {fmt_num(actual_m * 100, 0)}\\text{{ cm}}$.",
            "Method: Convert both to centimetres and divide both sides by the plan length.",
            f"Calculate: ${plan_cm} : {fmt_num(actual_m * 100, 0)} \\Rightarrow 1 : {scale}$.",
            f"Answer: $1 : {scale}$.",
        ),
    }


@bank.archetype("medium", "Bar Scales", MULTI, weight=3.0)
def med_bar_scale_distance(rng):
    bar_cm = rng.choice([2, 3, 4, 5])
    rep_km = rng.choice([10, 15, 20, 25, 40, 50, 100])
    meas_cm = round(rng.uniform(3.5, 16.5), 1)
    actual_km = (meas_cm / bar_cm) * rep_km
    return {
        "q": f"On a map's bar scale, ${bar_cm}\\text{{ cm}}$ represents ${rep_km}\\text{{ km}}$. If the distance between two towns on the map measures ${fmt_num(meas_cm, 1)}\\text{{ cm}}$, calculate the actual distance in kilometres.",
        "a": fmt_qty(actual_km, "km", dp=1),
        "wrongs": numeric_distractors(actual_km, "km", rng, extras=[meas_cm * rep_km, (bar_cm / meas_cm) * rep_km, actual_km * 2, actual_km / 2.0], dp=1),
        "memo": memo(
            f"Given: ${bar_cm}\\text{{ cm}} \\equiv {rep_km}\\text{{ km}}$, measured $= {fmt_num(meas_cm, 1)}\\text{{ cm}}$.",
            "Proportion: $\\text{Actual} = \\frac{\\text{Measured cm}}{\\text{Bar cm}} \\times \\text{Bar km}$.",
            f"Substitute: $\\frac{{{fmt_num(meas_cm, 1)}}}{{{bar_cm}}} \\times {rep_km}$.",
            f"Answer: ${fmt_num(actual_km, 1)}\\text{{ km}}$.",
        ),
    }


@bank.archetype("medium", "Floor Plans", MULTI, visual=True, weight=3.0)
def med_actual_to_plan_length_cm(rng):
    scale = rng.choice([50, 100, 150, 200])
    actual_m = round(rng.uniform(2.5, 12.0), 1)
    plan_cm = (actual_m * 100.0) / scale
    return {
        "q": f"An architect draws a patio that is ${fmt_num(actual_m, 1)}\\text{{ m}}$ long using a scale of $1 : {scale}$. How many centimetres long should the patio be on the plan?",
        "a": fmt_qty(plan_cm, "cm", dp=2),
        "wrongs": numeric_distractors(plan_cm, "cm", rng, extras=[actual_m / scale, plan_cm * 10, plan_cm * 2, plan_cm / 2.0], dp=2),
        "memo": memo(
            f"Given: Actual $= {fmt_num(actual_m, 1)}\\text{{ m}} = {fmt_num(actual_m * 100, 0)}\\text{{ cm}}$, scale $1 : {scale}$.",
            "Formula: $\\text{Plan cm} = \\frac{\\text{Actual cm}}{\\text{Scale}}$.",
            f"Substitute: $\\frac{{{fmt_num(actual_m * 100, 0)}}}{{{scale}}}$.",
            f"Answer: ${fmt_num(plan_cm, 2)}\\text{{ cm}}$.",
        ),
        "diagram": {"type": "floor_plan_scale", "title": "Patio Scale Plan", "scale": f"1:{scale}", "length": f"{fmt_num(plan_cm, 1)} cm", "width": "3 cm"},
    }


@bank.archetype("medium", "Travel Speed Distance Time", MULTI, term=4, weight=2.5)
def med_map_scale_plus_travel_time(rng):
    scale = rng.choice([20000, 50000, 100000])
    map_cm = rng.randint(4, 20)
    dist_km = (map_cm * scale) / 100000.0
    speed = rng.choice([60, 80, 100])
    time_min = (dist_km / speed) * 60.0
    return {
        "q": f"Two towns are ${map_cm}\\text{{ cm}}$ apart on a $1 : {scale}$ map. If a car drives between them at ${speed}\\text{{ km}}\\cdot\\text{{h}}^{{-1}}$, how many minutes will the drive take?",
        "a": fmt_qty(time_min, "minutes", dp=1),
        "wrongs": numeric_distractors(time_min, "minutes", rng, extras=[dist_km / speed, dist_km, time_min * 2, time_min / 2.0], dp=1),
        "memo": memo(
            f"Given: Map $= {map_cm}\\text{{ cm}}$ at $1 : {scale}$, speed $= {speed}\\text{{ km}}\\cdot\\text{{h}}^{{-1}}$.",
            "Steps: $d_{\\text{km}} = \\frac{\\text{cm} \\times \\text{scale}}{100\\,000}$, then $t_{\\text{min}} = \\frac{d}{s} \\times 60$.",
            f"Calculate: $d = {fmt_num(dist_km, 2)}\\text{{ km}}$, $t = \\frac{{{fmt_num(dist_km, 2)}}}{{{speed}}} \\times 60$.",
            f"Answer: ${fmt_num(time_min, 1)}\\text{{ minutes}}$.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Applying Multi-step Procedures / Reasoning and Reflecting)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Floor Plans", REAS, visual=True, weight=3.5)
def hard_furniture_fit_check(rng):
    scale = rng.choice([50, 100])
    room_cm = rng.choice([4, 5, 6, 7])
    room_m = (room_cm * scale) / 100.0
    bed_m = round(room_m - rng.choice([0.6, 0.8, 1.0]), 1)
    desk_m = round(rng.uniform(0.9, 1.5), 1)
    total_furn = round(bed_m + desk_m, 2)
    fits = total_furn <= room_m
    rem = round(abs(room_m - total_furn), 2)
    ans = f"Yes, they fit with {fmt_num(rem, 2)} m to spare" if fits else f"No, they are {fmt_num(rem, 2)} m too long for the wall"
    return {
        "q": f"On a $1 : {scale}$ bedroom plan, a wall measures ${room_cm}\\text{{ cm}}$. A homeowner wants to place a ${fmt_num(bed_m, 1)}\\text{{ m}}$ bed and a ${fmt_num(desk_m, 1)}\\text{{ m}}$ desk side-by-side along this wall. Will both items fit?",
        "a": ans,
        "wrongs": [
            f"No, they are {fmt_num(rem, 2)} m too long for the wall" if fits else f"Yes, they fit with {fmt_num(rem, 2)} m to spare",
            f"Yes, they fit with {fmt_num(room_m, 2)} m to spare",
            f"No, the wall is only {room_cm} m long",
            f"Yes, because {fmt_num(total_furn, 1)} m is less than {room_cm} cm",
            "Cannot be determined without knowing the ceiling height",
            f"No, they are {fmt_num(bed_m, 1)} m too long",
        ],
        "memo": memo(
            f"Given: Plan wall $= {room_cm}\\text{{ cm}}$ at $1 : {scale}$, Bed $= {fmt_num(bed_m, 1)}\\text{{ m}}$, Desk $= {fmt_num(desk_m, 1)}\\text{{ m}}$.",
            "Steps: Convert plan wall to actual metres; compare against total furniture length.",
            f"Calculate: Wall $= {fmt_num(room_m, 2)}\\text{{ m}}$, Furniture $= {fmt_num(total_furn, 2)}\\text{{ m}}$, difference $= {fmt_num(rem, 2)}\\text{{ m}}$.",
            f"Answer: {ans}.",
        ),
        "diagram": {"type": "floor_plan_scale", "title": "Bedroom Wall Fit", "scale": f"1:{scale}", "length": f"{room_cm} cm", "width": "4 cm"},
    }


@bank.archetype("hard", "Travel Speed Distance Time", MULTI, term=4, weight=3.0)
def hard_travel_arrival_with_rest_stop(rng):
    dist_km = rng.choice([180, 210, 240, 270, 300, 360, 420])
    speed = rng.choice([80, 90, 100, 120])
    drive_min = round((dist_km / speed) * 60)
    rest_min = rng.choice([20, 25, 30, 40, 45])
    tot_min = drive_min + rest_min
    dep_h = rng.randint(6, 11)
    dep_m = rng.choice([0, 15, 30, 45])
    arr_tot = dep_h * 60 + dep_m + tot_min
    arr_h = (arr_tot // 60) % 24
    arr_m = arr_tot % 60
    dep_s = f"{dep_h:02d}:{dep_m:02d}"
    arr_s = f"{arr_h:02d}:{arr_m:02d}"
    wrong_no_rest = dep_h * 60 + dep_m + drive_min
    wrongs = []
    seen = {arr_s}
    for wm in [wrong_no_rest, arr_tot + 30, arr_tot - 30, arr_tot + 60, arr_tot - 60, arr_tot + 15, arr_tot - 15]:
        ws = f"{(wm // 60) % 24:02d}:{wm % 60:02d}"
        if ws not in seen:
            seen.add(ws)
            wrongs.append(ws)
    return {
        "q": f"A family departs at {dep_s} for a ${dist_km}\\text{{ km}}$ trip, driving at an average speed of ${speed}\\text{{ km}}\\cdot\\text{{h}}^{{-1}}$ and taking one ${rest_min}$-minute petrol stop. At what time (24-hour clock) do they arrive?",
        "a": arr_s,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Depart $= {dep_s}$, $d = {dist_km}\\text{{ km}}$, $s = {speed}\\text{{ km}}\\cdot\\text{{h}}^{{-1}}$, rest $= {rest_min}\\text{{ min}}$.",
            "Steps: $\\text{Driving time} = \\frac{d}{s} \\times 60\\text{ min}$; add rest stop; add to departure time.",
            f"Calculate: Drive $= {drive_min}\\text{{ min}} + {rest_min}\\text{{ min}} = {tot_min}\\text{{ min}}$.",
            f"Answer: {arr_s}.",
        ),
    }


@bank.archetype("hard", "Number Scales", REAS, weight=2.5)
def hard_bar_scale_resizing_photocopy(rng):
    scale = rng.choice([10000, 25000, 50000])
    return {
        "q": f"A map originally printed at a number scale of $1 : {scale}$ and with a bar scale is enlarged on a photocopier to $150\\%$ of its size. Which scale remains accurate on the enlarged copy, and why?",
        "a": f"The bar scale remains accurate because it enlarges by $150\\%$ along with the map, whereas $1 : {scale}$ becomes invalid.",
        "wrongs": [
            f"The number scale $1 : {scale}$ remains accurate because numbers never change.",
            "Both scales become completely invalid and unusable.",
            f"The number scale should be multiplied by $150\\%$ to become $1 : {int(scale * 1.5)}$.",
            "Bar scales shrink when a map is enlarged.",
            "Only compass directions remain accurate, not either scale.",
            f"The map is now $1 : {scale}$ in kilometres.",
        ],
        "memo": memo(
            f"Given: Map with $1 : {scale}$ and bar scale enlarged to $150\\%$.",
            "Scale principle: Graphic (bar) scales scale proportionally with the image; numeric ratio scales only apply to the original print size.",
            "Evaluate: Bar scale stays valid; number scale does not.",
            "Answer: The bar scale remains accurate.",
        ),
    }


@bank.archetype("hard", "Number Scales", MULTI, weight=2.5)
def hard_area_on_scale_plan_vs_actual(rng):
    # Actual room area in m^2 -> plan area in cm^2 for 1:scale
    scale = rng.choice([50, 100, 200])
    l_cm = rng.randint(3, 9)
    w_cm = rng.randint(2, 7)
    plan_area_cm2 = l_cm * w_cm
    l_m = (l_cm * scale) / 100.0
    w_m = (w_cm * scale) / 100.0
    actual_area_m2 = l_m * w_m
    return {
        "q": f"On a $1 : {scale}$ architectural plan, a rectangular hall has a plan area of ${plan_area_cm2}\\text{{ cm}}^{{2}}$ (measuring ${l_cm}\\text{{ cm}} \\times {w_cm}\\text{{ cm}}$). Calculate the actual area of the hall in $\\text{{m}}^{{2}}$.",
        "a": fmt_qty(actual_area_m2, "m^{2}", dp=2),
        "wrongs": numeric_distractors(actual_area_m2, "m^{2}", rng, extras=[(plan_area_cm2 * scale) / 100.0, actual_area_m2 * 10, actual_area_m2 / 10.0, actual_area_m2 * 2], dp=2),
        "memo": memo(
            f"Given: Plan $= {l_cm}\\text{{ cm}} \\times {w_cm}\\text{{ cm}}$ at $1 : {scale}$.",
            "Method: Scale BOTH length and width to actual metres before multiplying (never multiply area by the linear scale only once!).",
            f"Calculate: $L = {fmt_num(l_m, 2)}\\text{{ m}}$, $W = {fmt_num(w_m, 2)}\\text{{ m}}$, $A = {fmt_num(l_m, 2)} \\times {fmt_num(w_m, 2)}$.",
            f"Answer: ${fmt_num(actual_area_m2, 2)}\\text{{ m}}^{{2}}$.",
        ),
    }


if __name__ == "__main__":
    bank.save()
