"""Grade 10 Mathematics — Measurement (Paper 2, CAPS Term 4).

DBE scope: volume and total surface area of rectangular/triangular prisms,
cylinders, right square pyramids, right cones, spheres, hemispheres,
composite 3D solids, scale-factor effects (k^2 on surface area, k^3 on volume),
and inverse problems (finding radius or height).
EXCLUDED: calculus optimization (dV/dr = 0, derivative).
"""

import math
import os
import sys

cur_dir = os.path.dirname(os.path.abspath(__file__))
if cur_dir not in sys.path:
    sys.path.insert(0, cur_dir)

from math10_common import (  # noqa: E402
    CP, K, PS, RP, Math10Bank, fmt_fixed, fmt_num, m, memo, numeric_wrongs,
)

bank = Math10Bank(
    "paper2_math10_measurement.json",
    "MATH10_P2_MEA",
    "Measurement",
    "paper2",
    term=4,
    default_seed=10205,
)


# ===========================================================================
# EASY (300) — Knowledge & Routine Procedures
# ===========================================================================

@bank.archetype("easy", "Rectangular Prism Volume & Surface Area", K, visual=True)
def e_rect_prism(rng):
    l = rng.randint(5, 16)
    w = rng.randint(3, 12)
    h = rng.randint(3, 12)
    ask_vol = rng.choice([True, False])
    if ask_vol:
        vol = l * w * h
        ans = f"{vol} cm^3"
        wrongs = numeric_wrongs(vol, lambda v: f"{int(round(v))} cm^3", extra=[2 * (l * w + l * h + w * h), l + w + h, vol + l * w, max(10, vol - l * w)], positive_only=True, integer=True)
        return {
            "q": f"Calculate the volume of a rectangular prism with length ${l}\\text{{ cm}}$, width ${w}\\text{{ cm}}$, and height ${h}\\text{{ cm}}$.",
            "a": ans,
            "wrongs": wrongs,
            "memo": memo(
                "Use $V = l \\times w \\times h$.",
                f"Multiply: $V = {l} \\times {w} \\times {h} = {vol}\\text{{ cm}}^3$.",
                answer=ans,
            ),
            "diagram": {"type": "solid_3d_measurement", "solid": "prism", "l": f"{l} cm", "w": f"{w} cm", "h": f"{h} cm", "title": "Rectangular Prism"},
        }
    tsa = 2 * (l * w + l * h + w * h)
    ans = f"{tsa} cm^2"
    wrongs = numeric_wrongs(tsa, lambda v: f"{int(round(v))} cm^2", extra=[l * w + l * h + w * h, l * w * h, tsa + 12, max(10, tsa - 12)], positive_only=True, integer=True)
    return {
        "q": f"Calculate the total surface area of a closed rectangular prism with dimensions ${l}\\text{{ cm}} \\times {w}\\text{{ cm}} \\times {h}\\text{{ cm}}$.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            "Use $\\text{TSA} = 2(lw + lh + wh)$.",
            f"Substitute: $\\text{{TSA}} = 2({l}\\cdot{w} + {l}\\cdot{h} + {w}\\cdot{h}) = {tsa}\\text{{ cm}}^2$.",
            answer=ans,
        ),
        "diagram": {"type": "solid_3d_measurement", "solid": "prism", "l": f"{l} cm", "w": f"{w} cm", "h": f"{h} cm", "title": "Rectangular Prism"},
    }


@bank.archetype("easy", "Cylinder Volume", K, visual=True)
def e_cylinder_volume(rng):
    r = rng.randint(2, 11)
    h = rng.randint(4, 18)
    vol = round(math.pi * r * r * h, 2)
    ans = f"{fmt_fixed(vol, 2)} cm^3"
    cands = [
        round(2 * math.pi * r * h, 2),
        round(math.pi * r * h, 2),
        round(math.pi * r * r * h / 3, 2),
        round(vol + 25, 2),
        round(max(5, vol - 25), 2),
    ]
    wrongs = numeric_wrongs(vol, lambda v: f"{fmt_fixed(v, 2)} cm^3", extra=cands, positive_only=True)
    return {
        "q": f"Calculate the volume of a cylinder with radius $r = {r}\\text{{ cm}}$ and height $h = {h}\\text{{ cm}}$, correct to TWO decimal places.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            "Use the cylinder volume formula $V = \\pi r^2 h$.",
            f"Substitute: $V = \\pi ({r})^2 ({h}) = {r * r * h}\\pi \\approx {ans}$.",
            answer=ans,
        ),
        "diagram": {"type": "solid_3d_measurement", "solid": "cylinder", "r": f"{r} cm", "h": f"{h} cm", "title": "Cylinder"},
    }


@bank.archetype("easy", "Sphere Volume & Surface Area", RP, visual=True)
def e_sphere(rng):
    r = rng.randint(3, 14)
    if rng.choice([True, False]):
        vol = round((4 / 3) * math.pi * (r ** 3), 2)
        ans = f"{fmt_fixed(vol, 2)} cm^3"
        cands = [round(4 * math.pi * r * r, 2), round((2 / 3) * math.pi * (r ** 3), 2), round(math.pi * (r ** 3), 2), round(vol + 30, 2)]
        wrongs = numeric_wrongs(vol, lambda v: f"{fmt_fixed(v, 2)} cm^3", extra=cands, positive_only=True)
        return {
            "q": f"Calculate the volume of a sphere with radius $r = {r}\\text{{ cm}}$, correct to TWO decimal places.",
            "a": ans,
            "wrongs": wrongs,
            "memo": memo(
                "Use the sphere volume formula $V = \\frac{4}{3}\\pi r^3$.",
                f"Substitute $r = {r}$: $V = \\frac{{4}}{{3}}\\pi ({r})^3 \\approx {ans}$.",
                answer=ans,
            ),
            "diagram": {"type": "solid_3d_measurement", "solid": "sphere", "r": f"{r} cm", "title": "Sphere"},
        }
    sa = round(4 * math.pi * r * r, 2)
    ans = f"{fmt_fixed(sa, 2)} cm^2"
    cands = [round((4 / 3) * math.pi * (r ** 3), 2), round(2 * math.pi * r * r, 2), round(math.pi * r * r, 2), round(sa + 20, 2)]
    wrongs = numeric_wrongs(sa, lambda v: f"{fmt_fixed(v, 2)} cm^2", extra=cands, positive_only=True)
    return {
        "q": f"Calculate the surface area of a sphere with radius $r = {r}\\text{{ cm}}$, correct to TWO decimal places.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            "Use the sphere surface area formula $A = 4\\pi r^2$.",
            f"Substitute $r = {r}$: $A = 4\\pi ({r})^2 \\approx {ans}$.",
            answer=ans,
        ),
        "diagram": {"type": "solid_3d_measurement", "solid": "sphere", "r": f"{r} cm", "title": "Sphere"},
    }


@bank.archetype("easy", "Right Cone Volume", RP, visual=True)
def e_cone_volume(rng):
    r = rng.randint(3, 12)
    h = rng.randint(4, 18)
    vol = round((1 / 3) * math.pi * r * r * h, 2)
    ans = f"{fmt_fixed(vol, 2)} cm^3"
    cands = [round(math.pi * r * r * h, 2), round((2 / 3) * math.pi * r * r * h, 2), round(math.pi * r * h, 2), round(vol + 15, 2)]
    wrongs = numeric_wrongs(vol, lambda v: f"{fmt_fixed(v, 2)} cm^3", extra=cands, positive_only=True)
    return {
        "q": f"Calculate the volume of a right circular cone with radius $r = {r}\\text{{ cm}}$ and perpendicular height $h = {h}\\text{{ cm}}$, correct to TWO decimal places.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            "Use $V = \\frac{1}{3}\\pi r^2 h$.",
            f"Substitute: $V = \\frac{{1}}{{3}}\\pi ({r})^2 ({h}) \\approx {ans}$.",
            answer=ans,
        ),
        "diagram": {"type": "solid_3d_measurement", "solid": "cone", "r": f"{r} cm", "h": f"{h} cm", "title": "Right Cone"},
    }


# ===========================================================================
# MEDIUM (500) — Routine & Complex Procedures
# ===========================================================================

@bank.archetype("medium", "Right Cone Total Surface Area (with Slant Height)", RP, visual=True)
def m_cone_tsa(rng):
    r = rng.randint(3, 16)
    h = rng.randint(4, 22)
    l = math.hypot(r, h)
    tsa = round(math.pi * r * (r + l), 2)
    ans = f"{fmt_fixed(tsa, 2)} cm^2"
    cands = [
        round(math.pi * r * l, 2),
        round(math.pi * r * (r + h), 2),
        round(2 * math.pi * r * l, 2),
        round(tsa + 25, 2),
        round(max(10, tsa - 25), 2),
    ]
    wrongs = numeric_wrongs(tsa, lambda v: f"{fmt_fixed(v, 2)} cm^2", extra=cands, positive_only=True)
    return {
        "q": f"A right cone has base radius $r = {r}\\text{{ cm}}$ and perpendicular height $h = {h}\\text{{ cm}}$. Calculate its total surface area, correct to TWO decimal places.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Find the slant height using Pythagoras: $l = \\sqrt{{{r}^2 + {h}^2}} = {l:.2f}\\text{{ cm}}$.",
            f"Apply $\\text{{TSA}} = \\pi r^2 + \\pi r l = \\pi ({r})({r} + {l:.2f}) \\approx {ans}$.",
            answer=ans,
        ),
        "diagram": {"type": "solid_3d_measurement", "solid": "cone", "r": f"{r} cm", "h": f"{h} cm", "l": f"{l:.1f} cm", "title": "Right Cone"},
    }


@bank.archetype("medium", "Square-Based Right Pyramid Volume & Surface Area", RP, visual=True)
def m_square_pyramid(rng):
    b = rng.randrange(4, 28, 2)
    h = rng.randint(4, 22)
    s = math.hypot(b / 2, h)
    if rng.choice([True, False]):
        vol = round((1 / 3) * b * b * h, 2)
        ans = f"{fmt_fixed(vol, 2)} cm^3"
        wrongs = numeric_wrongs(vol, lambda v: f"{fmt_fixed(v, 2)} cm^3", extra=[round(b * b * h, 2), round(0.5 * b * b * h, 2), round(vol + 20, 2)], positive_only=True)
        return {
            "q": f"Calculate the volume of a right square-based pyramid with base side ${b}\\text{{ cm}}$ and perpendicular height ${h}\\text{{ cm}}$, correct to TWO decimal places.",
            "a": ans,
            "wrongs": wrongs,
            "memo": memo(
                f"Base area $= {b}^2 = {b * b}\\text{{ cm}}^2$. Use $V = \\frac{{1}}{{3}}(\\text{{base area}}) \\times h$.",
                f"Compute $V = \\frac{{1}}{{3}}({b * b})({h}) \\approx {ans}$.",
                answer=ans,
            ),
            "diagram": {"type": "solid_3d_measurement", "solid": "pyramid", "w": f"{b} cm", "h": f"{h} cm", "title": "Square Pyramid"},
        }
    tsa = round(b * b + 2 * b * s, 2)
    ans = f"{fmt_fixed(tsa, 2)} cm^2"
    wrongs = numeric_wrongs(tsa, lambda v: f"{fmt_fixed(v, 2)} cm^2", extra=[round(b * b + b * s, 2), round(2 * b * s, 2), round(tsa + 24, 2), round(max(10, tsa - 24), 2)], positive_only=True)
    return {
        "q": f"A right square-based pyramid has base side ${b}\\text{{ cm}}$ and perpendicular height ${h}\\text{{ cm}}$. Calculate its total surface area, correct to TWO decimal places.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Find slant height $s = \\sqrt{{({b // 2})^2 + {h}^2}} = {s:.2f}\\text{{ cm}}$. Base area $= {b * b}\\text{{ cm}}^2$.",
            f"Total surface area $= {b * b} + 2({b})({s:.2f}) \\approx {ans}$.",
            answer=ans,
        ),
        "diagram": {"type": "solid_3d_measurement", "solid": "pyramid", "w": f"{b} cm", "h": f"{h} cm", "l": f"{s:.1f} cm", "title": "Square Pyramid"},
    }


@bank.archetype("medium", "Cylinder Total Surface Area", RP, visual=True)
def m_cylinder_tsa(rng):
    r = rng.randint(2, 12)
    h = rng.randint(5, 20)
    tsa = round(2 * math.pi * r * (r + h), 2)
    ans = f"{fmt_fixed(tsa, 2)} cm^2"
    cands = [
        round(2 * math.pi * r * h, 2),
        round(math.pi * r * r * h, 2),
        round(math.pi * r * (r + h), 2),
        round(tsa + 25, 2),
        round(max(10, tsa - 25), 2),
    ]
    wrongs = numeric_wrongs(tsa, lambda v: f"{fmt_fixed(v, 2)} cm^2", extra=cands, positive_only=True)
    return {
        "q": f"Calculate the total surface area of a closed cylinder of radius $r = {r}\\text{{ cm}}$ and height $h = {h}\\text{{ cm}}$, correct to TWO decimal places.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            "Use $\\text{TSA} = 2\\pi r^2 + 2\\pi rh = 2\\pi r(r + h)$.",
            f"Substitute: $\\text{{TSA}} = 2\\pi({r})({r} + {h}) \\approx {ans}$.",
            answer=ans,
        ),
        "diagram": {"type": "solid_3d_measurement", "solid": "cylinder", "r": f"{r} cm", "h": f"{h} cm", "title": "Closed Cylinder"},
    }


@bank.archetype("medium", "Hemisphere Volume & Total Surface Area", CP, visual=True)
def m_hemisphere(rng):
    r = rng.randint(3, 14)
    if rng.choice([True, False]):
        tsa = round(3 * math.pi * r * r, 2)
        ans = f"{fmt_fixed(tsa, 2)} cm^2"
        cands = [round(2 * math.pi * r * r, 2), round(4 * math.pi * r * r, 2), round((2 / 3) * math.pi * (r ** 3), 2), round(tsa + 20, 2)]
        wrongs = numeric_wrongs(tsa, lambda v: f"{fmt_fixed(v, 2)} cm^2", extra=cands, positive_only=True)
        return {
            "q": f"Calculate the total surface area of a solid hemisphere of radius $r = {r}\\text{{ cm}}$ (including the flat circular base), correct to TWO decimal places.",
            "a": ans,
            "wrongs": wrongs,
            "memo": memo(
                "A solid hemisphere has curved surface area $2\\pi r^2$ plus flat circular base $\\pi r^2$, giving $\\text{TSA} = 3\\pi r^2$.",
                f"Substitute $r = {r}$: $\\text{{TSA}} = 3\\pi({r})^2 \\approx {ans}$.",
                answer=ans,
            ),
            "diagram": {"type": "solid_3d_measurement", "solid": "hemisphere", "r": f"{r} cm", "title": "Solid Hemisphere"},
        }
    vol = round((2 / 3) * math.pi * (r ** 3), 2)
    ans = f"{fmt_fixed(vol, 2)} cm^3"
    cands = [round((4 / 3) * math.pi * (r ** 3), 2), round(3 * math.pi * r * r, 2), round(math.pi * (r ** 3), 2), round(vol + 25, 2)]
    wrongs = numeric_wrongs(vol, lambda v: f"{fmt_fixed(v, 2)} cm^3", extra=cands, positive_only=True)
    return {
        "q": f"Calculate the volume of a hemisphere of radius $r = {r}\\text{{ cm}}$, correct to TWO decimal places.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            "A hemisphere is half a sphere, so $V = \\frac{2}{3}\\pi r^3$.",
            f"Substitute $r = {r}$: $V = \\frac{{2}}{{3}}\\pi({r})^3 \\approx {ans}$.",
            answer=ans,
        ),
        "diagram": {"type": "solid_3d_measurement", "solid": "hemisphere", "r": f"{r} cm", "title": "Hemisphere"},
    }


# ===========================================================================
# HARD (200) — Complex Procedures & Problem-Solving
# ===========================================================================

@bank.archetype("hard", "Scale Factor Effect (k^2 on Surface Area, k^3 on Volume)", CP)
def h_scale_factor(rng):
    k = rng.choice([2, 3, 4, 5])
    base_val = rng.randrange(12, 90, 4)
    if rng.choice([True, False]):
        new_val = base_val * (k ** 3)
        ans = f"{new_val} cm^3"
        wrongs = numeric_wrongs(new_val, lambda v: f"{int(round(v))} cm^3", extra=[base_val * k, base_val * (k ** 2), new_val + base_val], positive_only=True, integer=True)
        return {
            "q": f"A solid prism has a volume of ${base_val}\\text{{ cm}}^3$. If all its dimensions are multiplied by ${k}$, what is the new volume?",
            "a": ans,
            "wrongs": wrongs,
            "memo": memo(
                f"When all linear dimensions are multiplied by scale factor $k = {k}$, volume scales by $k^3 = {k}^3 = {k ** 3}$.",
                f"Multiply: $V_{{\\text{{new}}}} = {base_val} \\times {k ** 3} = {new_val}\\text{{ cm}}^3$.",
                answer=ans,
            ),
        }
    new_val = base_val * (k ** 2)
    ans = f"{new_val} cm^2"
    wrongs = numeric_wrongs(new_val, lambda v: f"{int(round(v))} cm^2", extra=[base_val * k, base_val * (k ** 3), new_val + base_val], positive_only=True, integer=True)
    return {
        "q": f"A solid cylinder has a total surface area of ${base_val}\\text{{ cm}}^2$. If all its dimensions are multiplied by ${k}$, what is the new surface area?",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"When all linear dimensions are multiplied by $k = {k}$, surface area scales by $k^2 = {k}^2 = {k ** 2}$.",
            f"Multiply: $A_{{\\text{{new}}}} = {base_val} \\times {k ** 2} = {new_val}\\text{{ cm}}^2$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Inverse Cylinder / Cone Problem (Find r or h)", CP)
def h_inverse_radius_height(rng):
    r = rng.randint(3, 10)
    h = rng.randint(5, 16)
    vol = round(math.pi * r * r * h, 2)
    if rng.choice([True, False]):
        ans = f"{r} cm"
        wrongs = numeric_wrongs(r, lambda v: f"{int(round(v))} cm", extra=[r * r, r + 1, max(1, r - 1), r + 2], positive_only=True, integer=True)
        return {
            "q": f"A cylinder of height ${h}\\text{{ cm}}$ has a volume of ${vol:.2f}\\text{{ cm}}^3$. Calculate its radius $r$ to the nearest whole centimetre.",
            "a": ans,
            "wrongs": wrongs,
            "memo": memo(
                f"Substitute into $V = \\pi r^2 h$: ${vol:.2f} = \\pi r^2 ({h})$.",
                f"Solve for $r$: $r^2 = \\frac{{{vol:.2f}}}{{{h}\\pi}} \\approx {r * r} \\implies r = {r}\\text{{ cm}}$.",
                answer=ans,
            ),
        }
    ans = f"{h} cm"
    wrongs = numeric_wrongs(h, lambda v: f"{int(round(v))} cm", extra=[h + 1, max(1, h - 1), h + 2, r], positive_only=True, integer=True)
    return {
        "q": f"A cylinder of radius ${r}\\text{{ cm}}$ has a volume of ${vol:.2f}\\text{{ cm}}^3$. Calculate its height $h$ to the nearest whole centimetre.",
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Substitute into $V = \\pi r^2 h$: ${vol:.2f} = \\pi ({r})^2 h$.",
            f"Solve for $h$: $h = \\frac{{{vol:.2f}}}{{{r * r}\\pi}} \\approx {h}\\text{{ cm}}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Composite Solid Volume (Cylinder + Hemisphere / Cone)", PS)
def h_composite_solid(rng):
    r = rng.randint(3, 9)
    h_cyl = rng.randint(6, 15)
    if rng.choice([True, False]):
        vol = round(math.pi * r * r * h_cyl + (2 / 3) * math.pi * (r ** 3), 2)
        ans = f"{fmt_fixed(vol, 2)} cm^3"
        cands = [round(math.pi * r * r * h_cyl + (4 / 3) * math.pi * (r ** 3), 2), round(math.pi * r * r * h_cyl, 2), round(vol + 30, 2)]
        wrongs = numeric_wrongs(vol, lambda v: f"{fmt_fixed(v, 2)} cm^3", extra=cands, positive_only=True)
        return {
            "q": (
                f"A medicine capsule consists of a cylinder of radius ${r}\\text{{ cm}}$ and height ${h_cyl}\\text{{ cm}}$ "
                f"topped by a hemisphere of the same radius. Calculate the total volume, correct to TWO decimal places."
            ),
            "a": ans,
            "wrongs": wrongs,
            "memo": memo(
                f"Cylinder volume $= \\pi({r})^2({h_cyl})$. Hemisphere volume $= \\frac{{2}}{{3}}\\pi({r})^3$.",
                f"Add both volumes: $V = \\pi({r})^2({h_cyl}) + \\frac{{2}}{{3}}\\pi({r})^3 \\approx {ans}$.",
                answer=ans,
            ),
        }
    h_cone = rng.randint(4, 12)
    vol = round(math.pi * r * r * h_cyl + (1 / 3) * math.pi * r * r * h_cone, 2)
    ans = f"{fmt_fixed(vol, 2)} cm^3"
    cands = [round(math.pi * r * r * (h_cyl + h_cone), 2), round(math.pi * r * r * h_cyl, 2), round(vol + 25, 2)]
    wrongs = numeric_wrongs(vol, lambda v: f"{fmt_fixed(v, 2)} cm^3", extra=cands, positive_only=True)
    return {
        "q": (
            f"A grain silo is shaped as a cylinder of radius ${r}\\text{{ m}}$ and height ${h_cyl}\\text{{ m}}$, "
            f"topped by a right cone of the same radius and height ${h_cone}\\text{{ m}}$. "
            f"Calculate the total volume (in $\\text{{cm}}^3$ if scaled, or $\\text{{m}}^3$ — here in $\\text{{cm}}^3$ for a scale model with cm dimensions), correct to TWO decimal places."
        ).replace("grain silo", "scale rocket model").replace("\\text{ m}", "\\text{ cm}").replace(" (in $\\text{cm}^3$ if scaled, or $\\text{m}^3$ — here in $\\text{cm}^3$ for a scale model with cm dimensions)", ""),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Cylinder volume $= \\pi({r})^2({h_cyl})$. Cone volume $= \\frac{{1}}{{3}}\\pi({r})^2({h_cone})$.",
            f"Add both volumes: $V \\approx {ans}$.",
            answer=ans,
        ),
    }


@bank.archetype("hard", "Right Triangular Prism Volume & Surface Area", PS)
def h_triangular_prism(rng):
    a, b, c = rng.choice([(3, 4, 5), (5, 12, 13), (6, 8, 10), (8, 15, 17)])
    length = rng.randint(6, 18)
    base_area = (a * b) // 2
    tsa = 2 * base_area + (a + b + c) * length
    ans = f"{tsa} cm^2"
    wrongs = numeric_wrongs(tsa, lambda v: f"{int(round(v))} cm^2", extra=[base_area * length, (a + b + c) * length, tsa + 15, max(10, tsa - 15)], positive_only=True, integer=True)
    return {
        "q": (
            f"A right triangular prism has a right-angled triangular base with sides ${a}\\text{{ cm}}$, ${b}\\text{{ cm}}$, "
            f"and ${c}\\text{{ cm}}$, and prism length ${length}\\text{{ cm}}$. Calculate its total surface area."
        ),
        "a": ans,
        "wrongs": wrongs,
        "memo": memo(
            f"Two triangular faces: $2 \\times \\frac{{1}}{{2}}({a})({b}) = {2 * base_area}\\text{{ cm}}^2$.",
            f"Three rectangular faces: $({a} + {b} + {c}) \\times {length} = {(a + b + c) * length}\\text{{ cm}}^2$. Total $= {tsa}\\text{{ cm}}^2$.",
            answer=ans,
        ),
    }


if __name__ == "__main__":
    bank.save()
