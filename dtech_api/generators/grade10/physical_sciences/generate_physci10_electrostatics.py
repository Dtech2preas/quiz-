"""Grade 10 Physical Sciences — Electrostatics (Paper 1, Term 1)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phys10_common import (  # noqa: E402
    APP,
    COMP,
    EVAL,
    Q_ELECTRON,
    REC,
    Phys10Bank,
    fmt_num,
    fmt_qty,
    fmt_sci,
    fmt_sci_qty,
    memo,
    numeric_distractors,
)

bank = Phys10Bank(
    filename="paper1_physci10_electrostatics.json",
    prefix="physci10_elecstat",
    topic_name="Electrostatics",
    paper="Paper 1",
    term=1,
    default_seed=103,
)

# ---------------------------------------------------------------------------
# EASY (Recall / Comprehension)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Triboelectric Charging", REC)
def easy_triboelectric_electron_transfer(rng):
    pairs = [
        ("perspex rod", "wool cloth", "positively", "electrons", "from the perspex rod to the wool cloth"),
        ("glass rod", "silk cloth", "positively", "electrons", "from the glass rod to the silk cloth"),
        ("PVC pipe", "woollen jersey", "negatively", "electrons", "from the woollen jersey to the PVC pipe"),
        ("ebonite rod", "animal fur", "negatively", "electrons", "from the animal fur to the ebonite rod"),
        ("plastic ruler", "dry hair", "negatively", "electrons", "from the dry hair to the plastic ruler"),
    ]
    obj1, obj2, sign, particle, direction = rng.choice(pairs)
    verb = rng.choice(["rubbed briskly", "rubbed", "stroked"])
    return {
        "q": f"When a neutral {obj1} is {verb} with a neutral {obj2}, the {obj1} becomes {sign} charged. Which statement explains how this happens?",
        "a": f"{particle.capitalize()} are transferred {direction}.",
        "wrongs": [
            f"Protons are transferred {direction}.",
            f"Protons are created on the {obj1} by friction.",
            f"Neutrons are transferred {direction}.",
            f"Both protons and electrons move equally between the {obj1} and {obj2}.",
            f"Electrons are destroyed on the {obj1} during rubbing.",
            f"Positive charges flow from the {obj2} to the {obj1} through the air.",
        ],
        "memo": memo(
            f"Given: {obj1} becomes {sign} charged when rubbed with {obj2}.",
            "Principle: Only electrons (negatively charged) are transferred during triboelectric charging; protons remain fixed in nuclei.",
            f"Apply: Since the {obj1} is {sign} charged, electrons moved {direction}.",
            f"Answer: Electrons are transferred {direction}.",
        ),
    }


@bank.archetype("easy", "Charge Quantisation", REC)
def easy_q_from_n(rng):
    mant = rng.choice([1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 7.5, 8.0, 9.0])
    exp = rng.choice([10, 11, 12, 13, 14])
    n = mant * (10 ** exp)
    gained = rng.choice([True, False])
    Q = n * Q_ELECTRON
    signed_Q = -Q if gained else Q
    action = "gains" if gained else "loses"
    n_str = fmt_sci(n, 2)
    return {
        "q": f"A neutral insulated sphere {action} ${n_str}$ electrons. Calculate the net charge on the sphere ($q_e = 1.6 \\times 10^{{-19}}\\text{{ C}}$).",
        "a": fmt_sci_qty(signed_Q, "C", sig=3),
        "wrongs": numeric_distractors(
            signed_Q, "C", rng,
            extras=[-signed_Q, signed_Q * 10, signed_Q / 10, n / Q_ELECTRON, -n / Q_ELECTRON],
            sci=True, sig=3, allow_negative=True,
        ),
        "memo": memo(
            f"Given: $n = {n_str}$ electrons ({action}), $q_e = 1.6 \\times 10^{{-19}}\\text{{ C}}$.",
            "Formula: $Q = nq_e$.",
            f"Substitute: $|Q| = ({n_str})(1.6 \\times 10^{{-19}})$; {action} electrons gives {'negative' if gained else 'positive'} charge.",
            f"Answer: $Q = {fmt_sci(signed_Q, 3)}\\text{{ C}}$.",
        ),
    }


@bank.archetype("easy", "Attraction, Repulsion and Polarisation", COMP)
def easy_attraction_polarisation(rng):
    sign = rng.choice(["positively", "negatively"])
    neutral_obj = rng.choice(["small pieces of paper", "a neutral metal foil", "a thin stream of water", "a neutral pith ball"])
    opp = "negative" if sign == "positively" else "positive"
    sign_adj = "positive" if sign == "positively" else "negative"
    near_phrase = neutral_obj if "neutral" in neutral_obj else f"neutral {neutral_obj}"
    is_pl = neutral_obj == "small pieces of paper"
    pron = "them" if is_pl else "it"
    verb = "are" if is_pl else "is"
    return {
        "q": f"A {sign} charged rod is brought close to {neutral_obj} without touching {pron}, and {neutral_obj} {verb} attracted to the rod. Why does this attraction occur?",
        "a": f"The charged rod polarises {neutral_obj}, inducing an opposite ({opp}) charge on the side nearest the rod.",
        "wrongs": [
            f"Neutral objects always carry a net {opp} charge.",
            f"Protons jump through the air from {neutral_obj} to the rod.",
            f"The rod transfers {sign_adj} charge to {neutral_obj} without contact.",
            "Gravity between the rod and the object is stronger than electrostatic forces.",
            f"Like charges attract each other when one object is an insulator.",
            "Electrons are created on the side furthest from the rod.",
        ],
        "memo": memo(
            f"Given: {sign.capitalize()} charged rod near {near_phrase}.",
            "Concept: Electrostatic induction / polarisation shifts electrons within a neutral object.",
            f"Apply: The near side acquires an induced {opp} charge, which is attracted more strongly than the far side is repelled.",
            f"Answer: Polarisation induces an opposite ({opp}) charge on the side nearest the rod.",
        ),
    }


@bank.archetype("easy", "Conservation of Charge", REC)
def easy_two_spheres_same_sign(rng):
    q1 = rng.randint(2, 20)
    q2 = rng.randint(2, 20)
    if (q1 + q2) % 2 != 0:
        q2 += 1
    sign = rng.choice([1, -1])
    q1s = sign * q1
    q2s = sign * q2
    q_new = (q1s + q2s) / 2.0
    unit = rng.choice(["μC", "nC"])
    return {
        "q": f"Two identical insulated metal spheres carry charges of ${q1s}\\text{{ {unit}}}$ and ${q2s}\\text{{ {unit}}}$. They are brought into contact and then separated. What is the final charge on each sphere?",
        "a": fmt_qty(q_new, unit, dp=1),
        "wrongs": numeric_distractors(
            q_new, unit, rng,
            extras=[q1s + q2s, -q_new, abs(q1s - q2s) / 2.0, q_new * 2, q_new / 2],
            dp=1, allow_negative=True,
        ),
        "memo": memo(
            f"Given: $Q_1 = {q1s}\\text{{ {unit}}}$, $Q_2 = {q2s}\\text{{ {unit}}}$ on identical spheres.",
            "Law of conservation of charge: $Q_{\\text{new}} = \\frac{Q_1 + Q_2}{2}$.",
            f"Substitute: $Q_{{\\text{{new}}}} = \\frac{{{q1s} + ({q2s})}}{{2}}$.",
            f"Answer: ${fmt_num(q_new, 1)}\\text{{ }}{unit}$ on each sphere.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Comprehension / Analysis & Application)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Conservation of Charge", APP)
def med_two_spheres_opposite_contact(rng):
    q1 = rng.randint(4, 24)
    q2 = -rng.randint(2, 20)
    if q1 + q2 == 0:
        q1 += 2
    if (q1 + q2) % 2 != 0:
        q1 += 1
    q_new = (q1 + q2) / 2.0
    unit_sym, mult = rng.choice([("μC", 1e-6), ("nC", 1e-9)])
    return {
        "q": f"Two identical conducting spheres on insulated stands have charges $Q_A = +{q1}\\text{{ {unit_sym}}}$ and $Q_B = {q2}\\text{{ {unit_sym}}}$. They are allowed to touch and are then separated. Calculate the net charge on sphere A after separation.",
        "a": fmt_qty(q_new, unit_sym, dp=1),
        "wrongs": numeric_distractors(
            q_new, unit_sym, rng,
            extras=[q1 + q2, -q_new, (q1 - q2) / 2.0, q1, q2],
            dp=1, allow_negative=True,
        ),
        "memo": memo(
            f"Given: $Q_A = +{q1}\\text{{ {unit_sym}}}$, $Q_B = {q2}\\text{{ {unit_sym}}}$.",
            "Conservation of charge: $Q_{\\text{new}} = \\frac{Q_A + Q_B}{2}$.",
            f"Substitute: $Q_{{\\text{{new}}}} = \\frac{{{q1} + ({q2})}}{{2}}$.",
            f"Answer: $Q_A = {fmt_num(q_new, 1)}\\text{{ }}{unit_sym}$.",
        ),
    }


@bank.archetype("medium", "Charge Quantisation", APP, weight=2.5)
def med_electrons_from_charge(rng):
    # Pick integer multiples of 1.6 so n is clean
    k = round(1.6 * rng.randint(2, 60), 1)
    unit_sym, mult = rng.choice([("nC", 1e-9), ("μC", 1e-6)])
    excess = rng.choice(["excess", "deficit"])
    sign_txt = f"-{fmt_num(k, 1)}" if excess == "excess" else f"+{fmt_num(k, 1)}"
    Q_val = k * mult
    n = Q_val / Q_ELECTRON
    return {
        "q": f"A small sphere carries a net charge of ${sign_txt}\\text{{ {unit_sym}}}$. Calculate the number of electrons in {excess} on the sphere ($q_e = 1.6 \\times 10^{{-19}}\\text{{ C}}$).",
        "a": fmt_sci_qty(n, "electrons", sig=3),
        "wrongs": numeric_distractors(n, "electrons", rng, extras=[n * 10, n / 10, n * 2, n / 2, Q_val * Q_ELECTRON], sci=True, sig=3),
        "memo": memo(
            f"Given: $|Q| = {fmt_num(k, 1)}\\text{{ {unit_sym}}} = {fmt_sci(Q_val, 3)}\\text{{ C}}$, $q_e = 1.6 \\times 10^{{-19}}\\text{{ C}}$.",
            "Formula: $n = \\frac{|Q|}{q_e}$.",
            f"Substitute: $n = \\frac{{{fmt_sci(Q_val, 3)}}}{{1.6 \\times 10^{{-19}}}}$.",
            f"Answer: $n = {fmt_sci(n, 3)}\\text{{ electrons}}$.",
        ),
    }


@bank.archetype("medium", "Conservation of Charge", APP)
def med_charge_transferred_delta_q(rng):
    q1 = rng.randint(4, 22)
    q2 = -rng.randint(2, 18)
    if q1 + q2 == 0 or (q1 + q2) % 2 != 0:
        q1 += 1
        if q1 + q2 == 0:
            q1 += 2
    q_new = (q1 + q2) / 2.0
    dq = abs(q_new - q1)
    unit_sym = rng.choice(["nC", "μC"])
    return {
        "q": f"Identical spheres X ($Q_X = +{q1}\\text{{ {unit_sym}}}$) and Y ($Q_Y = {q2}\\text{{ {unit_sym}}}$) touch and are separated. What magnitude of charge is transferred between the spheres?",
        "a": fmt_qty(dq, unit_sym, dp=1),
        "wrongs": numeric_distractors(
            dq, unit_sym, rng,
            extras=[abs(q_new), abs(q1 + q2), abs(q1 - q2), dq / 2.0, dq * 2.0],
            dp=1,
        ),
        "memo": memo(
            f"Given: $Q_X = +{q1}\\text{{ {unit_sym}}}$, $Q_Y = {q2}\\text{{ {unit_sym}}}$.",
            "Formulas: $Q_{\\text{new}} = \\frac{Q_X + Q_Y}{2}$ and $|\\Delta Q| = |Q_{\\text{new}} - Q_X|$.",
            f"Calculate: $Q_{{\\text{{new}}}} = {fmt_num(q_new, 1)}\\text{{ {unit_sym}}}$, $|\\Delta Q| = |{fmt_num(q_new, 1)} - {q1}|$.",
            f"Answer: $|\\Delta Q| = {fmt_num(dq, 1)}\\text{{ {unit_sym}}}$.",
        ),
    }


@bank.archetype("medium", "Charge Quantisation", COMP)
def med_quantisation_feasibility(rng):
    # Is Q possible? Multiple of 1.6e-19 vs non-multiple
    possible = rng.choice([True, False])
    exp = rng.choice([-19, -18])
    if possible:
        n_int = rng.randint(2, 9) if exp == -19 else rng.randint(11, 25)
        q_val = n_int * Q_ELECTRON
        return {
            "q": f"Can an isolated oil droplet carry a net charge of ${fmt_sci(q_val, 3)}\\text{{ C}}$? ($q_e = 1.6 \\times 10^{{-19}}\\text{{ C}}$)",
            "a": f"Yes, because $Q / q_e = {n_int}$ is a whole number.",
            "wrongs": [
                "No, because charge cannot be smaller than $1\\text{ C}$.",
                f"No, because $Q / q_e = {n_int}$ is not an even number.",
                "Yes, because any real number of charge values is physically possible.",
                "No, because oil droplets are insulators and cannot hold charge.",
                f"Yes, because $Q = {n_int} \\times 10^{{-19}}\\text{{ C}}$ always.",
                "No, because electrons only exist in pairs.",
            ],
            "memo": memo(
                f"Given: $Q = {fmt_sci(q_val, 3)}\\text{{ C}}$, $q_e = 1.6 \\times 10^{{-19}}\\text{{ C}}$.",
                "Principle of quantisation of charge: $n = \\frac{Q}{q_e}$ must be an integer.",
                f"Calculate: $n = \\frac{{{fmt_sci(q_val, 3)}}}{{1.6 \\times 10^{{-19}}}} = {n_int}$ (an integer).",
                f"Answer: Yes, because $Q / q_e = {n_int}$ is a whole number.",
            ),
        }
    n_bad = rng.choice([1.5, 2.3, 2.5, 3.2, 3.5, 4.5, 5.5, 6.25, 7.5])
    q_val = n_bad * Q_ELECTRON
    return {
        "q": f"Can an isolated oil droplet carry a net charge of ${fmt_sci(q_val, 3)}\\text{{ C}}$? ($q_e = 1.6 \\times 10^{{-19}}\\text{{ C}}$)",
        "a": f"No, because $Q / q_e = {fmt_num(n_bad, 2)}$ is not a whole number.",
        "wrongs": [
            f"Yes, because $Q$ is greater than $q_e$.",
            f"Yes, because $Q / q_e = {fmt_num(n_bad, 2)}$ is positive.",
            "Yes, because fractions of electrons can be transferred.",
            "No, because all charges must be multiples of $1\\text{ nC}$.",
            "No, because protons cannot be transferred.",
            "Yes, because oil droplets can share partial electrons.",
        ],
        "memo": memo(
            f"Given: $Q = {fmt_sci(q_val, 3)}\\text{{ C}}$, $q_e = 1.6 \\times 10^{{-19}}\\text{{ C}}$.",
            "Principle of quantisation of charge: $n = \\frac{Q}{q_e}$ must be an integer.",
            f"Calculate: $n = \\frac{{{fmt_sci(q_val, 3)}}}{{1.6 \\times 10^{{-19}}}} = {fmt_num(n_bad, 2)}$ (not an integer).",
            f"Answer: No, because $Q / q_e = {fmt_num(n_bad, 2)}$ is not a whole number.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Analysis & Application / Evaluation & Synthesis)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Conservation of Charge", APP)
def hard_electrons_transferred_on_contact(rng):
    # Choose q1, q2 in nC so |Q_new - Q1| is a clean multiple of 1.6 nC
    mult_16 = rng.choice([1.6, 3.2, 4.8, 6.4, 8.0, 9.6, 11.2, 12.8])
    # |Q1 - Q2| / 2 = mult_16 => |Q1 - Q2| = 2 * mult_16
    diff = round(2.0 * mult_16, 1)
    q1 = rng.choice([4.0, 6.4, 8.0, 9.6, 12.0, 14.4, 16.0])
    q2 = round(q1 - diff, 1)
    if q2 == 0:
        return None
    q_new = round((q1 + q2) / 2.0, 2)
    dq_nc = abs(q_new - q1)
    n_e = (dq_nc * 1e-9) / Q_ELECTRON
    # Since q1 > q_new, sphere A lost positive charge -> electrons flowed from B to A
    direction = "from B to A"
    return {
        "q": f"Two identical insulated spheres A ($Q_A = +{fmt_num(q1, 1)}\\text{{ nC}}$) and B ($Q_B = {fmt_num(q2, 1)}\\text{{ nC}}$) touch and are then separated. Calculate the number of electrons transferred and state the direction of electron flow ($q_e = 1.6 \\times 10^{{-19}}\\text{{ C}}$).",
        "a": f"${fmt_sci(n_e, 3)}$ electrons {direction}",
        "wrongs": [
            f"${fmt_sci(n_e, 3)}$ electrons from A to B",
            f"${fmt_sci(n_e * 2, 3)}$ electrons {direction}",
            f"${fmt_sci(n_e / 2, 3)}$ electrons {direction}",
            f"${fmt_sci(n_e * 2, 3)}$ electrons from A to B",
            f"${fmt_sci(abs(q_new) * 1e-9 / Q_ELECTRON, 3)}$ electrons {direction}",
            f"${fmt_sci(n_e * 10, 3)}$ electrons {direction}",
        ],
        "memo": memo(
            f"Given: $Q_A = +{fmt_num(q1, 1)}\\text{{ nC}}$, $Q_B = {fmt_num(q2, 1)}\\text{{ nC}}$.",
            "Formulas: $Q_{\\text{new}} = \\frac{Q_A + Q_B}{2}$, $\\Delta Q = Q_{\\text{new}} - Q_A$, $n = \\frac{|\\Delta Q|}{q_e}$.",
            f"Calculate: $Q_{{\\text{{new}}}} = {fmt_num(q_new, 1)}\\text{{ nC}}$, $|\\Delta Q| = {fmt_num(dq_nc, 1)}\\text{{ nC}}$, $n = \\frac{{{fmt_num(dq_nc, 1)} \\times 10^{{-9}}}}{{1.6 \\times 10^{{-19}}}}$. Since A became less positive, electrons flowed {direction}.",
            f"Answer: ${fmt_sci(n_e, 3)}$ electrons {direction}.",
        ),
    }


@bank.archetype("hard", "Conservation of Charge", EVAL)
def hard_three_spheres_sequential(rng):
    qa = rng.randrange(-12, 20, 4)
    qb = rng.randrange(-12, 20, 4)
    qc = rng.randrange(-12, 20, 4)
    if qa == qb or qb == qc:
        return None
    q_ab = (qa + qb) / 2.0
    q_bc = (q_ab + qc) / 2.0
    unit = rng.choice(["μC", "nC"])
    return {
        "q": f"Three identical insulated spheres have initial charges $Q_A = {qa}\\text{{ {unit}}}$, $Q_B = {qb}\\text{{ {unit}}}$, and $Q_C = {qc}\\text{{ {unit}}}$. First, A touches B and they are separated. Next, B touches C and they are separated. What is the final charge on sphere C?",
        "a": fmt_qty(q_bc, unit, dp=2),
        "wrongs": numeric_distractors(
            q_bc, unit, rng,
            extras=[(qa + qb + qc) / 3.0, q_ab, (qb + qc) / 2.0, (qa + qc) / 2.0, q_bc * 2],
            dp=2, allow_negative=True,
        ),
        "memo": memo(
            f"Given: $Q_A = {qa}\\text{{ {unit}}}$, $Q_B = {qb}\\text{{ {unit}}}$, $Q_C = {qc}\\text{{ {unit}}}$.",
            "Step 1 (A & B touch): $Q_B' = \\frac{Q_A + Q_B}{2}$. Step 2 (B & C touch): $Q_C' = \\frac{Q_B' + Q_C}{2}$.",
            f"Calculate: $Q_B' = \\frac{{{qa} + ({qb})}}{{2}} = {fmt_num(q_ab, 2)}\\text{{ {unit}}}$; $Q_C' = \\frac{{{fmt_num(q_ab, 2)} + ({qc})}}{{2}}$.",
            f"Answer: $Q_C' = {fmt_num(q_bc, 2)}\\text{{ {unit}}}$.",
        ),
    }


@bank.archetype("hard", "Conservation of Charge", APP)
def hard_find_initial_unknown_charge(rng):
    q1 = rng.randint(-15, 20)
    q_final = rng.randint(-10, 15)
    if q1 == q_final:
        q_final += 3
    q2 = 2 * q_final - q1
    unit = rng.choice(["μC", "nC"])
    return {
        "q": f"Sphere P has an initial charge of ${q1}\\text{{ {unit}}}$. It is brought into contact with an identical sphere R carrying an unknown charge $Q_R$. After separation, each sphere has a charge of ${q_final}\\text{{ {unit}}}$. Calculate the initial charge $Q_R$ on sphere R.",
        "a": fmt_qty(q2, unit, dp=1),
        "wrongs": numeric_distractors(
            q2, unit, rng,
            extras=[q_final - q1, (q1 + q_final) / 2.0, -q2, q_final * 2, q1 - q_final],
            dp=1, allow_negative=True,
        ),
        "memo": memo(
            f"Given: $Q_P = {q1}\\text{{ {unit}}}$, $Q_{{\\text{{final}}}} = {q_final}\\text{{ {unit}}}$.",
            "Conservation of charge: $Q_{\\text{final}} = \\frac{Q_P + Q_R}{2} \\Rightarrow Q_R = 2Q_{\\text{final}} - Q_P$.",
            f"Substitute: $Q_R = 2({q_final}) - ({q1})$.",
            f"Answer: $Q_R = {q2}\\text{{ {unit}}}$.",
        ),
    }


@bank.archetype("hard", "Charge Quantisation", EVAL)
def hard_find_initial_from_electrons_transferred(rng):
    # Sphere A has +q1 nC, touches identical B, and n electrons move from B to A
    k = rng.choice([2, 3, 4, 5, 6, 8, 10])
    n_e = k * 1e10
    dq_c = n_e * Q_ELECTRON
    dq_nc = dq_c * 1e9  # e.g. 3.2, 4.8, 6.4, 8.0, 9.6, 12.8, 16.0 nC
    q1_nc = rng.choice([4.0, 6.0, 8.0, 10.0, 12.0, 15.0, 20.0])
    # Electrons moved from B to A -> A became less positive -> q_final = q1 - dq_nc
    q_final = round(q1_nc - dq_nc, 2)
    # q_final = (q1 + q2) / 2 => q2 = 2 * q_final - q1 = q1 - 2 * dq_nc
    q2_nc = round(q1_nc - 2 * dq_nc, 2)
    n_str = fmt_sci(n_e, 2)
    return {
        "q": f"Identical insulated spheres A ($Q_A = +{fmt_num(q1_nc, 1)}\\text{{ nC}}$) and B touch and are separated. During contact, ${n_str}$ electrons are transferred from B to A. Calculate the initial charge on sphere B ($q_e = 1.6 \\times 10^{{-19}}\\text{{ C}}$).",
        "a": fmt_qty(q2_nc, "nC", dp=2),
        "wrongs": numeric_distractors(
            q2_nc, "nC", rng,
            extras=[q1_nc - dq_nc, q1_nc + 2 * dq_nc, -q2_nc, dq_nc, q_final],
            dp=2, allow_negative=True,
        ),
        "memo": memo(
            f"Given: $Q_A = +{fmt_num(q1_nc, 1)}\\text{{ nC}}$, $n = {n_str}$ electrons moved from B to A.",
            "Formulas: $\\Delta Q = nq_e$, $Q_{\\text{final}} = Q_A - \\Delta Q$, $Q_B = 2Q_{\\text{final}} - Q_A$.",
            f"Calculate: $\\Delta Q = ({n_str})(1.6 \\times 10^{{-19}}) = {fmt_num(dq_nc, 2)}\\text{{ nC}}$, $Q_{{\\text{{final}}}} = {fmt_num(q_final, 2)}\\text{{ nC}}$, $Q_B = 2({fmt_num(q_final, 2)}) - {fmt_num(q1_nc, 1)}$.",
            f"Answer: $Q_B = {fmt_num(q2_nc, 2)}\\text{{ nC}}$.",
        ),
    }


if __name__ == "__main__":
    bank.save()
