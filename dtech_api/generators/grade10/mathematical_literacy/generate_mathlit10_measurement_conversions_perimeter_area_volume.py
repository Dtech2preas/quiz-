"""Grade 10 Mathematical Literacy — Measurement: Conversions, Perimeter, Area and Volume (Paper 2, Terms 2–3)."""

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
    fmt_rand,
    memo,
    numeric_distractors,
    rand_distractors,
)

PI_LIT = 3.142

bank = MathLit10Bank(
    filename="paper2_mathlit10_measurement_conversions_perimeter_area_volume.json",
    prefix="mathlit10_meas",
    topic_name="Measurement, Conversions, Area and Volume",
    paper="Paper 2",
    term=2,
    default_seed=405,
)

# ---------------------------------------------------------------------------
# EASY (Knowing / Applying Routine Procedures)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Metric Conversions", KNOW, weight=3.5)
def easy_metric_unit_conversion(rng):
    conv_type = rng.choice(["m_cm", "km_m", "kg_g", "L_mL"])
    if conv_type == "m_cm":
        m_val = round(rng.uniform(1.2, 18.5), 2)
        ans = m_val * 100.0
        return {
            "q": f"Convert ${fmt_num(m_val)}\\text{{ m}}$ into centimetres ($\\text{{cm}}$).",
            "a": fmt_qty(ans, "cm", dp=1),
            "wrongs": numeric_distractors(ans, "cm", rng, extras=[m_val * 10, m_val * 1000, m_val / 100.0], dp=1),
            "memo": memo(f"Given: ${fmt_num(m_val)}\\text{{ m}}$.", "Conversion: $1\\text{ m} = 100\\text{ cm}$.", f"Calculate: ${fmt_num(m_val)} \\times 100$.", f"Answer: ${fmt_num(ans, 1)}\\text{{ cm}}$."),
        }
    if conv_type == "km_m":
        km_val = round(rng.uniform(0.5, 14.5), 2)
        ans = km_val * 1000.0
        return {
            "q": f"Convert ${fmt_num(km_val)}\\text{{ km}}$ into metres ($\\text{{m}}$).",
            "a": fmt_qty(ans, "m", dp=0),
            "wrongs": numeric_distractors(ans, "m", rng, extras=[km_val * 100, km_val * 10, km_val / 1000.0], dp=0),
            "memo": memo(f"Given: ${fmt_num(km_val)}\\text{{ km}}$.", "Conversion: $1\\text{ km} = 1000\\text{ m}$.", f"Calculate: ${fmt_num(km_val)} \\times 1000$.", f"Answer: ${fmt_num(ans, 0)}\\text{{ m}}$."),
        }
    if conv_type == "kg_g":
        g_val = rng.randrange(250, 9500, 50)
        ans = g_val / 1000.0
        return {
            "q": f"Convert ${g_val}\\text{{ g}}$ into kilograms ($\\text{{kg}}$).",
            "a": fmt_qty(ans, "kg", dp=3),
            "wrongs": numeric_distractors(ans, "kg", rng, extras=[g_val / 100.0, g_val * 1000.0, g_val / 10.0], dp=3),
            "memo": memo(f"Given: ${g_val}\\text{{ g}}$.", "Conversion: $1\\text{ kg} = 1000\\text{ g}$ (divide by $1000$).", f"Calculate: $\\frac{{{g_val}}}{{1000}}$.", f"Answer: ${fmt_num(ans, 3)}\\text{{ kg}}$."),
        }
    l_val = round(rng.uniform(0.5, 12.5), 2)
    ans = l_val * 1000.0
    return {
        "q": f"Convert ${fmt_num(l_val)}\\text{{ litres}}$ into millilitres ($\\text{{mL}}$).",
        "a": fmt_qty(ans, "mL", dp=0),
        "wrongs": numeric_distractors(ans, "mL", rng, extras=[l_val * 100, l_val * 10, l_val / 1000.0], dp=0),
        "memo": memo(f"Given: ${fmt_num(l_val)}\\text{{ L}}$.", "Conversion: $1\\text{ L} = 1000\\text{ mL}$.", f"Calculate: ${fmt_num(l_val)} \\times 1000$.", f"Answer: ${fmt_num(ans, 0)}\\text{{ mL}}$."),
    }


@bank.archetype("easy", "Perimeter and Area", ROUT, weight=3.0)
def easy_rectangle_perimeter_or_area(rng):
    l = rng.randint(4, 24)
    w = rng.randint(2, l - 1)
    ask_perim = rng.choice([True, False])
    if ask_perim:
        p = 2 * (l + w)
        return {
            "q": f"A rectangular garden bed is ${l}\\text{{ m}}$ long and ${w}\\text{{ m}}$ wide. Calculate its perimeter.",
            "a": fmt_qty(p, "m", dp=0),
            "wrongs": numeric_distractors(p, "m", rng, extras=[l * w, l + w, 2 * l + w, p * 2], dp=0),
            "memo": memo(f"Given: $l = {l}\\text{{ m}}$, $w = {w}\\text{{ m}}$.", "Formula: $P = 2(l + w)$.", f"Substitute: $2({l} + {w})$.", f"Answer: ${p}\\text{{ m}}$."),
        }
    area = l * w
    return {
        "q": f"A rectangular classroom floor measures ${l}\\text{{ m}}$ by ${w}\\text{{ m}}$. Calculate its area in $\\text{{m}}^{{2}}$.",
        "a": fmt_qty(area, "m^{2}", dp=0),
        "wrongs": numeric_distractors(area, "m^{2}", rng, extras=[2 * (l + w), l + w, area * 2, area / 2.0], dp=0),
        "memo": memo(f"Given: $l = {l}\\text{{ m}}$, $w = {w}\\text{{ m}}$.", "Formula: $A = l \\times w$.", f"Substitute: ${l} \\times {w}$.", f"Answer: ${area}\\text{{ m}}^{{2}}$."),
    }


@bank.archetype("easy", "Time and Temperature", KNOW, weight=2.5)
def easy_elapsed_time_minutes(rng):
    h1 = rng.randint(6, 15)
    m1 = rng.choice([0, 10, 15, 20, 30, 45])
    dur_min = rng.randint(25, 165)
    tot_m = h1 * 60 + m1 + dur_min
    h2 = tot_m // 60
    m2 = tot_m % 60
    t1_s = f"{h1:02d}:{m1:02d}"
    t2_s = f"{h2:02d}:{m2:02d}"
    return {
        "q": f"A train departs at {t1_s} and arrives at {t2_s} on the same day. How many minutes did the journey take?",
        "a": fmt_qty(dur_min, "minutes", dp=0),
        "wrongs": numeric_distractors(dur_min, "minutes", rng, extras=[dur_min + 40, max(5, dur_min - 40), dur_min + 60, max(5, dur_min - 20)], dp=0),
        "memo": memo(
            f"Given: Start $= {t1_s}$, End $= {t2_s}$.",
            "Method: Subtract hours and minutes, converting $1\\text{ hour} = 60\\text{ minutes}$.",
            f"Calculate: $({h2} - {h1})\\text{{ h}} + ({m2} - {m1})\\text{{ min}} = {dur_min}\\text{{ min}}$.",
            f"Answer: ${dur_min}\\text{{ minutes}}$.",
        ),
    }


@bank.archetype("easy", "Time and Temperature", ROUT, weight=2.5)
def easy_temp_c_to_f(rng):
    c_val = rng.choice([0, 10, 15, 20, 25, 30, 35, 40, 100, 150, 180, 200, 220])
    f_val = (c_val * 1.8) + 32.0
    return {
        "q": f"Convert a temperature of ${c_val}^\\circ\\text{{C}}$ to degrees Fahrenheit ($^\\circ\\text{{F}}$) using $^\\circ\\text{{F}} = (1.8 \\times ^\\circ\\text{{C}}) + 32$.",
        "a": f"${fmt_num(f_val, 1)}^\\circ\\text{{F}}$",
        "wrongs": [
            f"${fmt_num(c_val * 1.8 - 32.0, 1)}^\\circ\\text{{F}}$",
            f"${fmt_num((c_val + 32.0) * 1.8, 1)}^\\circ\\text{{F}}$",
            f"${fmt_num(c_val + 32.0, 1)}^\\circ\\text{{F}}$",
            f"${fmt_num(f_val * 2, 1)}^\\circ\\text{{F}}$",
            f"${fmt_num(f_val / 2.0, 1)}^\\circ\\text{{F}}$",
            f"${fmt_num((c_val - 32.0) / 1.8, 1)}^\\circ\\text{{F}}$",
        ],
        "memo": memo(
            f"Given: $T = {c_val}^\\circ\\text{{C}}$.",
            "Formula: $^\\circ\\text{F} = (1.8 \\times ^\\circ\\text{C}) + 32$.",
            f"Substitute: $(1.8 \\times {c_val}) + 32$.",
            f"Answer: ${fmt_num(f_val, 1)}^\\circ\\text{{F}}$.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Applying Routine Procedures / Applying Multi-step Procedures)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Perimeter and Area", MULTI, term=3, weight=3.5)
def med_circle_area_or_circumference(rng):
    r = rng.randint(12, 18)
    use_diam = rng.choice([True, False])
    ask_area = rng.choice([True, False])
    given_txt = f"diameter of ${2 * r}\\text{{ cm}}$" if use_diam else f"radius of ${r}\\text{{ cm}}$"
    if ask_area:
        area = PI_LIT * r * r
        return {
            "q": f"A circular pizza tray has a {given_txt}. Using $\\pi = 3.142$, calculate its area (to 2 decimal places).",
            "a": fmt_qty(area, "cm^{2}", dp=2),
            "wrongs": numeric_distractors(area, "cm^{2}", rng, extras=[2 * PI_LIT * r, PI_LIT * (2 * r) ** 2, r * r, area * 2], dp=2),
            "memo": memo(
                f"Given: $r = {r}\\text{{ cm}}$, $\\pi = 3.142$.",
                "Formula: $A = \\pi r^2$.",
                f"Substitute: $3.142 \\times {r}^2$.",
                f"Answer: ${fmt_num(area, 2)}\\text{{ cm}}^{{2}}$.",
            ),
        }
    circ = 2 * PI_LIT * r
    return {
        "q": f"A circular flowerbed has a {given_txt}. Using $\\pi = 3.142$, calculate its circumference (to 2 decimal places).",
        "a": fmt_qty(circ, "cm", dp=2),
        "wrongs": numeric_distractors(circ, "cm", rng, extras=[PI_LIT * r * r, PI_LIT * r, circ * 2, circ / 2.0], dp=2),
        "memo": memo(
            f"Given: $r = {r}\\text{{ cm}}$, $\\pi = 3.142$.",
            "Formula: $C = 2\\pi r$.",
            f"Substitute: $2 \\times 3.142 \\times {r}$.",
            f"Answer: ${fmt_num(circ, 2)}\\text{{ cm}}$.",
        ),
    }


@bank.archetype("medium", "Volume and Surface Area", MULTI, term=3, visual=True, weight=3.5)
def med_cylinder_volume_litres(rng):
    r = rng.randint(4, 15)
    h = rng.randint(10, 35)
    vol_cm3 = PI_LIT * r * r * h
    vol_l = vol_cm3 / 1000.0
    return {
        "q": f"A cylindrical tin has radius $r = {r}\\text{{ cm}}$ and height $h = {h}\\text{{ cm}}$. Using $\\pi = 3.142$ and $1\\text{{ L}} = 1000\\text{{ cm}}^{{3}}$, calculate its capacity in litres (to 2 decimal places).",
        "a": fmt_qty(vol_l, "L", dp=2),
        "wrongs": numeric_distractors(vol_l, "L", rng, extras=[vol_cm3, 2 * PI_LIT * r * h / 1000.0, vol_l * 2, vol_l / 2.0], dp=2),
        "memo": memo(
            f"Given: $r = {r}\\text{{ cm}}$, $h = {h}\\text{{ cm}}$, $\\pi = 3.142$.",
            "Formulas: $V = \\pi r^2 h$; $\\text{Litres} = \\frac{V}{1000}$.",
            f"Calculate: $V = 3.142 \\times {r}^2 \\times {h} = {fmt_num(vol_cm3, 1)}\\text{{ cm}}^{{3}}$.",
            f"Answer: ${fmt_num(vol_l, 2)}\\text{{ L}}$.",
        ),
        "diagram": {"type": "solid_3d_measurement", "solid": "cylinder", "r": f"{r} cm", "h": f"{h} cm"},
    }


@bank.archetype("medium", "Volume and Surface Area", ROUT, term=3, visual=True, weight=2.5)
def med_rectangular_box_sa_or_vol(rng):
    l = rng.randint(6, 20)
    w = rng.randint(4, l)
    h = rng.randint(3, 12)
    ask_sa = rng.choice([True, False])
    if ask_sa:
        sa = 2 * (l * w + l * h + w * h)
        return {
            "q": f"A rectangular gift box measures ${l}\\text{{ cm}}$ long, ${w}\\text{{ cm}}$ wide, and ${h}\\text{{ cm}}$ high. Calculate its total exterior surface area.",
            "a": fmt_qty(sa, "cm^{2}", dp=0),
            "wrongs": numeric_distractors(sa, "cm^{2}", rng, extras=[l * w * h, l * w + l * h + w * h, sa * 2, sa / 2.0], dp=0),
            "memo": memo(
                f"Given: $l={l}\\text{{ cm}}, w={w}\\text{{ cm}}, h={h}\\text{{ cm}}$.",
                "Formula: $\\text{SA} = 2(lw + lh + wh)$.",
                f"Substitute: $2({l * w} + {l * h} + {w * h})$.",
                f"Answer: ${sa}\\text{{ cm}}^{{2}}$.",
            ),
            "diagram": {"type": "solid_3d_measurement", "solid": "prism", "l": f"{l} cm", "w": f"{w} cm", "h": f"{h} cm"},
        }
    vol = l * w * h
    return {
        "q": f"A rectangular water tank has internal dimensions ${l}\\text{{ m}} \\times {w}\\text{{ m}} \\times {h}\\text{{ m}}$. Calculate its volume in $\\text{{m}}^{{3}}$.",
        "a": fmt_qty(vol, "m^{3}", dp=0),
        "wrongs": numeric_distractors(vol, "m^{3}", rng, extras=[2 * (l * w + l * h + w * h), l + w + h, vol * 2, vol / 2.0], dp=0),
        "memo": memo(
            f"Given: $l={l}\\text{{ m}}, w={w}\\text{{ m}}, h={h}\\text{{ m}}$.",
            "Formula: $V = l \\times w \\times h$.",
            f"Substitute: ${l} \\times {w} \\times {h}$.",
            f"Answer: ${vol}\\text{{ m}}^{{3}}$.",
        ),
    }


@bank.archetype("medium", "Perimeter and Area", MULTI, weight=2.5)
def med_triangle_area_and_fencing(rng):
    b = rng.randint(6, 24)
    h = rng.randint(4, 18)
    area = 0.5 * b * h
    return {
        "q": f"A triangular flowerbed has a base of ${b}\\text{{ m}}$ and a perpendicular height of ${h}\\text{{ m}}$. Calculate its area.",
        "a": fmt_qty(area, "m^{2}", dp=1),
        "wrongs": numeric_distractors(area, "m^{2}", rng, extras=[b * h, b + h, area * 2, area / 2.0], dp=1),
        "memo": memo(
            f"Given: $b = {b}\\text{{ m}}$, $h = {h}\\text{{ m}}$.",
            "Formula: $A = \\frac{1}{2} \\times b \\times h$.",
            f"Substitute: $0.5 \\times {b} \\times {h}$.",
            f"Answer: ${fmt_num(area, 1)}\\text{{ m}}^{{2}}$.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Applying Multi-step Procedures / Reasoning and Reflecting)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Practical Tiling and Painting", REAS, term=3, weight=3.5)
def hard_painting_wall_tins_needed(rng):
    # Rectangular wall with a window subtracted; spread rate m^2/L; 5 L tin price -> total cost
    wall_l = rng.randint(5, 12)
    wall_h = rng.choice([2.5, 3.0, 3.5])
    win_area = round(rng.uniform(1.5, 3.5), 1)
    net_area = wall_l * wall_h - win_area
    coats = 2
    tot_area = net_area * coats
    spread = rng.choice([6, 8, 10])
    litres_needed = tot_area / spread
    tin_size = 5
    import math
    tins = math.ceil(litres_needed / tin_size)
    tin_price = rng.randrange(220, 480, 20)
    tot_cost = tins * tin_price
    return {
        "q": f"A wall measuring ${wall_l}\\text{{ m}} \\times {fmt_num(wall_h, 1)}\\text{{ m}}$ has a window of area ${fmt_num(win_area, 1)}\\text{{ m}}^{{2}}$ that is not painted. Two coats of paint are needed, and $1\\text{{ L}}$ covers ${spread}\\text{{ m}}^{{2}}$. Paint is sold only in $5\\text{{ L}}$ tins at {fmt_rand(tin_price)} per tin. Calculate the total cost of paint.",
        "a": fmt_rand(tot_cost),
        "wrongs": rand_distractors(tot_cost, rng, extras=[tins * tin_price + tin_price, max(tin_price, (tins - 1) * tin_price), round(litres_needed * tin_price / 5.0, 2), tot_cost * 2]),
        "memo": memo(
            f"Given: Net wall area $= {fmt_num(net_area, 1)}\\text{{ m}}^{{2}}$, $2$ coats $= {fmt_num(tot_area, 1)}\\text{{ m}}^{{2}}$, spread $= {spread}\\text{{ m}}^{{2}}/\\text{{L}}$.",
            "Steps: $\\text{Litres} = \\frac{\\text{Total area}}{\\text{Spread}}$; round UP to whole $5\\text{ L}$ tins; multiply by tin price.",
            f"Calculate: $\\text{{Litres}} = {fmt_num(litres_needed, 2)}\\text{{ L}} \\Rightarrow {tins}$ {'tin' if tins == 1 else 'tins'} $\\times {fmt_rand(tin_price)}$.",
            f"Answer: {fmt_rand(tot_cost)}.",
        ),
    }


@bank.archetype("hard", "Practical Tiling and Painting", MULTI, term=3, weight=3.0)
def hard_tiling_floor_boxes_needed(rng):
    import math
    fl_l = rng.randint(4, 9)
    fl_w = rng.randint(3, fl_l)
    fl_area = fl_l * fl_w
    # Tile 50 cm x 50 cm = 0.25 m^2 (or 40 cm x 40 cm = 0.16 m^2)
    tile_cm = rng.choice([40, 50])
    tile_m = tile_cm / 100.0
    tile_area = tile_m * tile_m
    n_tiles = math.ceil((fl_area / tile_area) * 1.10)  # +10% wastage
    per_box = rng.choice([6, 8, 10])
    boxes = math.ceil(n_tiles / per_box)
    return {
        "q": f"A rectangular kitchen floor (${fl_l}\\text{{ m}} \\times {fl_w}\\text{{ m}}$) is tiled with square ${tile_cm}\\text{{ cm}} \\times {tile_cm}\\text{{ cm}}$ tiles. Allow $10\\%$ extra tiles for cutting/wastage. If tiles are sold in boxes of ${per_box}$, how many full boxes must be bought?",
        "a": f"${boxes}$ boxes",
        "wrongs": [
            f"${max(1, boxes - 1)}$ boxes",
            f"${boxes + 1}$ boxes",
            f"${boxes + 2}$ boxes",
            f"${n_tiles}$ boxes",
            f"${boxes * 2}$ boxes",
            f"${max(1, boxes // 2)}$ boxes",
        ],
        "memo": memo(
            f"Given: Floor $= {fl_area}\\text{{ m}}^{{2}}$, tile $= {fmt_num(tile_m, 2)}\\text{{ m}} \\times {fmt_num(tile_m, 2)}\\text{{ m}} = {fmt_num(tile_area, 2)}\\text{{ m}}^{{2}}$.",
            "Steps: Base tiles $= \\frac{\\text{Floor area}}{\\text{Tile area}}$, add $10\\%$, divide by tiles per box and round UP.",
            f"Calculate: With $10\\%$ extra $= {n_tiles}$ tiles; $\\lceil {n_tiles} / {per_box} \\rceil = {boxes}$ boxes.",
            f"Answer: ${boxes}$ boxes.",
        ),
    }


@bank.archetype("hard", "Volume and Surface Area", REAS, term=3, visual=True, weight=2.5)
def hard_packaging_cans_in_box(rng):
    # Cylindrical cans of diameter d cm, height h cm packed upright in box L x W x H cm
    d = rng.choice([6, 7, 8, 10])
    h = rng.choice([10, 12, 14, 15])
    nx = rng.randint(3, 6)
    ny = rng.randint(2, 5)
    nz = rng.choice([1, 2])
    box_l = nx * d + rng.choice([0, 1])
    box_w = ny * d + rng.choice([0, 1])
    box_h = nz * h + rng.choice([0, 1])
    tot_cans = nx * ny * nz
    return {
        "q": f"Cylindrical soup cans of diameter ${d}\\text{{ cm}}$ and height ${h}\\text{{ cm}}$ are packed upright into a rectangular carton measuring ${box_l}\\text{{ cm}} \\times {box_w}\\text{{ cm}} \\times {box_h}\\text{{ cm}}$. What is the maximum number of cans that fit inside the carton?",
        "a": f"${tot_cans}$ cans",
        "wrongs": [
            f"${tot_cans + nx}$ cans",
            f"${max(1, tot_cans - ny)}$ cans",
            f"${tot_cans * 2}$ cans",
            f"${max(1, tot_cans // 2)}$ cans",
            f"${nx * ny}$ cans" if nz > 1 else f"${tot_cans * 2 + 2}$ cans",
            f"${int((box_l * box_w * box_h) / (PI_LIT * (d / 2) ** 2 * h)) + 3}$ cans",
        ],
        "memo": memo(
            f"Given: Can ($d={d}\\text{{ cm}}, h={h}\\text{{ cm}}$); Carton (${box_l} \\times {box_w} \\times {box_h}\\text{{ cm}}$).",
            "Packing rule: Divide each carton dimension by the matching can dimension and round DOWN to whole cans before multiplying.",
            f"Calculate: $\\lfloor {box_l}/{d} \\rfloor \\times \\lfloor {box_w}/{d} \\rfloor \\times \\lfloor {box_h}/{h} \\rfloor = {nx} \\times {ny} \\times {nz}$.",
            f"Answer: ${tot_cans}$ cans.",
        ),
        "diagram": {"type": "solid_3d_measurement", "solid": "cylinder", "r": f"{d / 2:g} cm", "h": f"{h} cm"},
    }


@bank.archetype("hard", "Perimeter and Area", MULTI, term=3, weight=2.5)
def hard_composite_stadium_perimeter_or_area(rng):
    # Rectangle (L x 2r) with two semicircular ends (combined = 1 full circle radius r)
    r = rng.randint(5, 18)
    L = rng.randint(15, 45)
    area = L * (2 * r) + PI_LIT * r * r
    return {
        "q": f"An athletics track infield consists of a rectangle of length ${L}\\text{{ m}}$ and width ${2 * r}\\text{{ m}}$, with a semicircle attached to each of the two shorter ends (diameter $= {2 * r}\\text{{ m}}$). Using $\\pi = 3.142$, calculate the total area of the infield (to 1 decimal place).",
        "a": fmt_qty(area, "m^{2}", dp=1),
        "wrongs": numeric_distractors(area, "m^{2}", rng, extras=[L * (2 * r), PI_LIT * r * r, L * (2 * r) + 2 * PI_LIT * r * r, area * 2], dp=1),
        "memo": memo(
            f"Given: Rectangle ($L={L}\\text{{ m}}, W={2 * r}\\text{{ m}}$) + two semicircles ($r={r}\\text{{ m}}$, forming 1 full circle).",
            "Formula: $A_{\\text{total}} = (L \\times W) + \\pi r^2$.",
            f"Calculate: ${L * 2 * r} + 3.142({r}^2)$.",
            f"Answer: ${fmt_num(area, 1)}\\text{{ m}}^{{2}}$.",
        ),
    }


if __name__ == "__main__":
    bank.save()
