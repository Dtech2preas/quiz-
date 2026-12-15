"""Grade 10 Mathematical Literacy — Probability in Everyday Contexts (Paper 1, Term 4)."""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathlit10_common import (  # noqa: E402
    KNOW,
    MULTI,
    REAS,
    ROUT,
    MathLit10Bank,
    fmt_fixed,
    fmt_num,
    memo,
    numeric_distractors,
)

bank = MathLit10Bank(
    filename="paper1_mathlit10_probability_contexts.json",
    prefix="mathlit10_prob",
    topic_name="Probability in Contexts",
    paper="Paper 1",
    term=4,
    default_seed=404,
)


def _frac_str(num: int, den: int) -> str:
    g = math.gcd(num, den)
    return f"$\\frac{{{num // g}}}{{{den // g}}}$"


# ---------------------------------------------------------------------------
# EASY (Knowing / Applying Routine Procedures)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Single-Event Probability", KNOW, weight=3.5)
def easy_bag_or_jar_probability(rng):
    red = rng.randint(2, 12)
    blue = rng.randint(2, 12)
    green = rng.randint(2, 12)
    tot = red + blue + green
    colour, fav = rng.choice([("red", red), ("blue", blue), ("green", green)])
    g = math.gcd(fav, tot)
    ans = _frac_str(fav, tot)
    wrongs = []
    seen = {ans}
    for n, d in [
        (tot - fav, tot), (fav, tot - fav), (fav + 1, tot), (max(1, fav - 1), tot),
        (fav, tot + 2), (1, tot), (1, fav), (fav, tot * 2),
    ]:
        s = _frac_str(n, d)
        if s not in seen and n > 0 and d > 0:
            seen.add(s)
            wrongs.append(s)
    if len(wrongs) < 6:
        return None
    obj = rng.choice(["marbles", "beads", "sweets", "tokens"])
    return {
        "q": f"A bag contains ${red}$ red, ${blue}$ blue, and ${green}$ green {obj}. One is drawn at random without looking. What is the probability (as a simplified fraction) of drawing a {colour} one?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Total $= {red} + {blue} + {green} = {tot}$, {colour} $= {fav}$.",
            "Formula: $P(\\text{event}) = \\frac{\\text{Favourable outcomes}}{\\text{Total outcomes}}$.",
            f"Simplify: $\\frac{{{fav}}}{{{tot}}} = \\frac{{{fav // g}}}{{{tot // g}}}$.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("easy", "Probability Scale", KNOW, weight=2.5)
def easy_probability_scale_terms(rng):
    cases = [
        (0.0, "0%", "Impossible (cannot happen)"),
        (0.25, "25%", "Unlikely (less than an even chance)"),
        (0.5, "50%", "Even chance (50–50)"),
        (0.75, "75%", "Likely (more than an even chance)"),
        (1.0, "100%", "Certain (guaranteed to happen)"),
    ]
    dec, pct, desc = rng.choice(cases)
    ctx = rng.choice(["In weather forecasting,", "In a raffle draw,", "On the probability scale,"])
    return {
        "q": f"{ctx} an event has a probability of ${pct}$ (${dec}$). Which word or phrase best describes this likelihood?",
        "a": desc,
        "wrongs": [c[2] for c in cases if c[2] != desc] + ["Negative probability (-50%)", "Greater than 100% certain"],
        "memo": memo(
            f"Given: Probability $= {pct}$ (${dec}$).",
            "Probability scale: $0 = \\text{impossible}$, $0.5 = \\text{even chance}$, $1 = \\text{certain}$.",
            f"Match: {pct} corresponds to {desc.lower()}.",
            f"Answer: {desc}.",
        ),
    }


@bank.archetype("easy", "Complementary Events", ROUT, weight=3.0)
def easy_complement_percentage(rng):
    p_rain = rng.randint(5, 92)
    p_not = 100 - p_rain
    art = "an" if (str(p_rain).startswith("8") or p_rain in (11, 18)) else "a"
    ctx = rng.choice([
        (f"a weather forecast predicts {art}", "chance of rain tomorrow", "chance that it will NOT rain"),
        (f"a raffle ticket has {art}", "chance of winning a prize", "chance of NOT winning"),
        (f"a bus has {art}", "chance of arriving on time", "chance of NOT arriving on time"),
    ])
    return {
        "q": f"If {ctx[0]} ${p_rain}\\%$ {ctx[1]}, what is the percentage {ctx[2]}?",
        "a": f"${p_not}\\%$",
        "wrongs": [
            f"${p_rain}\\%$",
            f"${min(99, p_rain + 12)}\\%$",
            f"${fmt_num(p_not / 2.0, 1)}\\%$",
            f"${min(99, p_not + 10)}\\%$",
            f"${max(1, p_not - 10)}\\%$",
            f"${fmt_num(p_rain / 2.0, 1)}\\%$",
        ],
        "memo": memo(
            f"Given: $P(E) = {p_rain}\\%$.",
            "Complement rule: $P(\\text{not } E) = 100\\% - P(E)$.",
            f"Calculate: $100\\% - {p_rain}\\%$.",
            f"Answer: ${p_not}\\%$.",
        ),
    }


@bank.archetype("easy", "Relative Frequency", ROUT, weight=3.0)
def easy_relative_frequency_pct(rng):
    trials = rng.choice([40, 50, 80, 100, 120, 150, 200, 250])
    hits = rng.randint(6, trials - 6)
    pct = (hits / trials) * 100.0
    event = rng.choice(["a coin lands on heads", "a spinner lands on red", "a learner scores above 70%", "a bus arrives early"])
    return {
        "q": f"In an experiment of ${trials}$ trials, {event} ${hits}$ times. Calculate the experimental relative frequency as a percentage.",
        "a": f"${fmt_num(pct, 1)}\\%$",
        "wrongs": [
            f"${fmt_num(100.0 - pct, 1)}\\%$",
            f"${fmt_num(pct / 2.0, 1)}\\%$",
            f"${fmt_num(min(99.0, pct * 2.0), 1)}\\%$",
            f"${fmt_num(min(99.0, float(hits)), 1)}\\%$",
            f"${fmt_num(max(1.0, pct - 7.5), 1)}\\%$",
            f"${fmt_num(min(99.0, pct + 9.0), 1)}\\%$",
        ],
        "memo": memo(
            f"Given: Favourable $= {hits}$, total trials $= {trials}$.",
            "Formula: $\\text{Relative frequency} = \\frac{\\text{Favourable}}{\\text{Total trials}} \\times 100\\%$.",
            f"Substitute: $\\frac{{{hits}}}{{{trials}}} \\times 100\\%$.",
            f"Answer: ${fmt_num(pct, 1)}\\%$.",
        ),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Applying Routine Procedures / Applying Multi-step Procedures)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Expected Outcomes", MULTI, weight=3.5)
def med_expected_frequency_from_prob(rng):
    tot_cards = rng.choice([20, 25, 40, 50, 100])
    fav = rng.randint(3, tot_cards // 2)
    trials = rng.choice([80, 100, 120, 150, 200, 300, 400])
    expected = (fav / tot_cards) * trials
    if abs(expected - round(expected)) > 1e-6:
        return None
    exp_int = int(round(expected))
    return {
        "q": f"A box contains ${tot_cards}$ raffle tickets, of which ${fav}$ are winning tickets. If a ticket is drawn with replacement ${trials}$ times, how many times would you expect a winning ticket to be drawn?",
        "a": f"${exp_int}$",
        "wrongs": numeric_distractors(exp_int, "", rng, extras=[trials - exp_int, fav, trials / fav, exp_int * 2, max(1, exp_int // 2)], dp=0),
        "memo": memo(
            f"Given: $P(\\text{{win}}) = \\frac{{{fav}}}{{{tot_cards}}}$, trials $= {trials}$.",
            "Formula: $\\text{Expected count} = P(\\text{event}) \\times \\text{Number of trials}$.",
            f"Calculate: $\\frac{{{fav}}}{{{tot_cards}}} \\times {trials}$.",
            f"Answer: ${exp_int}$ times.",
        ),
    }


@bank.archetype("medium", "Two-Way Tables", MULTI, weight=3.5)
def med_two_way_table_probability(rng):
    b_pass = rng.randint(12, 35)
    b_fail = rng.randint(4, 15)
    g_pass = rng.randint(15, 38)
    g_fail = rng.randint(3, 14)
    tot = b_pass + b_fail + g_pass + g_fail
    ask_desc = rng.choice([
        ("passed", "passed"),
        ("girls_passed", "is a girl who passed"),
        ("boys", "is a boy"),
    ])
    if ask_desc[0] == "passed":
        fav = b_pass + g_pass
    elif ask_desc[0] == "girls_passed":
        fav = g_pass
    else:
        fav = b_pass + b_fail
    pct = (fav / tot) * 100.0
    who_clause = "passed" if ask_desc[0] == "passed" else ask_desc[1]
    return {
        "q": f"A two-way table of ${tot}$ learners shows: Boys (${b_pass}$ passed, ${b_fail}$ failed) and Girls (${g_pass}$ passed, ${g_fail}$ failed). If one learner is chosen at random, what is the percentage probability of selecting a learner who {who_clause} (to 1 decimal place)?",
        "a": f"${fmt_fixed(pct, 1)}\\%$",
        "wrongs": [
            f"${fmt_fixed(100.0 - pct, 1)}\\%$",
            f"${fmt_fixed(pct / 2.0, 1)}\\%$",
            f"${fmt_fixed(min(99.0, pct * 1.5), 1)}\\%$",
            f"${fmt_fixed((b_fail / tot) * 100.0, 1)}\\%$",
            f"${fmt_fixed(max(1.0, pct - 9.0), 1)}\\%$",
            f"${fmt_fixed(min(99.0, pct + 11.0), 1)}\\%$",
        ],
        "memo": memo(
            f"Given: Total $= {tot}$, Favourable $= {fav}$.",
            "Formula: $P = \\frac{\\text{Favourable}}{\\text{Total}} \\times 100\\%$.",
            f"Substitute: $\\frac{{{fav}}}{{{tot}}} \\times 100\\%$.",
            f"Answer: ${fmt_fixed(pct, 1)}\\%$.",
        ),
    }


@bank.archetype("medium", "Single-Event Probability", ROUT, weight=3.0)
def med_die_and_spinner_outcomes(rng):
    sides = rng.choice([6, 8, 10, 12])
    cutoff = rng.randint(2, sides - 2)
    more = rng.choice([True, False])
    fav = (sides - cutoff) if more else cutoff
    ans = _frac_str(fav, sides)
    wrongs = []
    seen = {ans}
    for n, d in [(sides - fav, sides), (fav + 1, sides), (max(1, fav - 1), sides), (1, sides), (fav, sides + 2), (fav, sides - 1)]:
        s = _frac_str(n, d)
        if s not in seen and n > 0 and d > 0:
            seen.add(s)
            wrongs.append(s)
    if len(wrongs) < 6:
        return None
    cond = f"greater than ${cutoff}$" if more else f"${cutoff}$ or less"
    return {
        "q": f"A fair ${sides}$-sided spinner numbered $1$ to ${sides}$ is spun once. What is the probability (as a simplified fraction) of landing on a number {cond}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(
            f"Given: Sample space $= \\{{1, 2, \\dots, {sides}\\}}$ (${sides}$ outcomes), favourable $= {fav}$.",
            "Formula: $P = \\frac{\\text{Favourable}}{\\text{Total}}$.",
            f"Simplify: $\\frac{{{fav}}}{{{sides}}}$.",
            f"Answer: {ans}.",
        ),
    }


@bank.archetype("medium", "Complementary Events", MULTI, weight=2.5)
def med_not_selected_after_some_removed(rng):
    red = rng.randint(4, 15)
    white = rng.randint(4, 15)
    black = rng.randint(4, 15)
    tot = red + white + black
    exclude = rng.choice(["red", "white", "black"])
    exc_n = red if exclude == "red" else (white if exclude == "white" else black)
    fav = tot - exc_n
    pct = (fav / tot) * 100.0
    return {
        "q": f"A drawer contains ${red}$ red, ${white}$ white, and ${black}$ black socks. If one sock is picked at random, calculate the percentage probability that it is NOT {exclude} (to 1 decimal place).",
        "a": f"${fmt_fixed(pct, 1)}\\%$",
        "wrongs": [
            f"${fmt_fixed(100.0 - pct, 1)}\\%$",
            f"${fmt_fixed(pct / 2.0, 1)}\\%$",
            f"${fmt_fixed((red / tot) * 100.0, 1)}\\%$" if exclude != "red" else f"${fmt_fixed((white / tot) * 100.0, 1)}\\%$",
            f"${fmt_fixed(max(1.0, pct - 8.0), 1)}\\%$",
            f"${fmt_fixed(min(99.0, pct + 8.0), 1)}\\%$",
            f"${fmt_fixed(min(99.0, float(fav)), 1)}\\%$",
        ],
        "memo": memo(
            f"Given: Total $= {tot}$, NOT {exclude} $= {tot} - {exc_n} = {fav}$.",
            "Formula: $P(\\text{not } E) = \\frac{\\text{Total} - n(E)}{\\text{Total}} \\times 100\\%$.",
            f"Substitute: $\\frac{{{fav}}}{{{tot}}} \\times 100\\%$.",
            f"Answer: ${fmt_fixed(pct, 1)}\\%$.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Applying Multi-step Procedures / Reasoning and Reflecting)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Two-Way Tables", MULTI, weight=3.5)
def hard_conditional_from_two_way_table(rng):
    # Given row/col total, calculate probability within that subgroup
    m_tea = rng.randint(10, 30)
    m_cof = rng.randint(10, 30)
    f_tea = rng.randint(10, 30)
    f_cof = rng.randint(10, 30)
    sub_tot = f_tea + f_cof
    pct = (f_tea / sub_tot) * 100.0
    grand_tot = m_tea + m_cof + f_tea + f_cof
    return {
        "q": f"In a café survey of ${grand_tot}$ adults: Men (${m_tea}$ tea, ${m_cof}$ coffee) and Women (${f_tea}$ tea, ${f_cof}$ coffee). Given that a randomly selected person is a woman, what is the percentage probability that she prefers tea (to 1 decimal place)?",
        "a": f"${fmt_num(pct, 1)}\\%$",
        "wrongs": [
            f"${fmt_num((f_tea / grand_tot) * 100.0, 1)}\\%$",
            f"${fmt_num(100.0 - pct, 1)}\\%$",
            f"${fmt_num(((m_tea + f_tea) / grand_tot) * 100.0, 1)}\\%$",
            f"${fmt_num(pct / 2.0, 1)}\\%$",
            f"${fmt_num(max(1.0, pct - 10.0), 1)}\\%$",
            f"${fmt_num(min(99.0, pct + 10.0), 1)}\\%$",
        ],
        "memo": memo(
            f"Given: Women total $= {f_tea} + {f_cof} = {sub_tot}$; women preferring tea $= {f_tea}$.",
            "Subgroup probability: Restrict the denominator to the ${sub_tot}$ women.".replace("${sub_tot}", f"${sub_tot}"),
            f"Substitute: $\\frac{{{f_tea}}}{{{sub_tot}}} \\times 100\\%$.",
            f"Answer: ${fmt_num(pct, 1)}\\%$.",
        ),
    }


@bank.archetype("hard", "Relative Frequency", REAS, weight=3.0)
def hard_experimental_vs_theoretical(rng):
    flips_small = rng.choice([10, 20])
    flips_large = rng.choice([1000, 2000, 5000])
    heads_small = int(flips_small * rng.choice([0.7, 0.8]))
    return {
        "q": f"A fair coin has a theoretical probability of $50\\%$ for heads. In ${flips_small}$ tosses, Thandi gets ${heads_small}$ heads (${int(heads_small / flips_small * 100)}\\%$). In ${flips_large}$ tosses, she gets $50.4\\%$ heads. Why is the ${flips_large}$-toss result much closer to $50\\%$?",
        "a": "With a much larger number of trials, experimental relative frequency tends to converge closer to the theoretical probability.",
        "wrongs": [
            "The coin wore down and became biased after 1000 tosses.",
            "Theoretical probability only applies when the number of tosses is less than 20.",
            "After getting many heads early, the coin is forced to land on tails.",
            "Percentages always increase as the sample size increases.",
            "Experimental probability is always equal to theoretical probability for 10 tosses.",
            "The coin remembers previous outcomes.",
        ],
        "memo": memo(
            f"Given: ${flips_small}$ trials vs ${flips_large}$ trials.",
            "Law of Large Numbers (CAPS Grade 10): Larger sample sizes reduce random variation around theoretical probability.",
            "Evaluate: More trials yield a relative frequency closer to $50\\%$.",
            "Answer: Larger number of trials converges closer to theoretical probability.",
        ),
    }


@bank.archetype("hard", "Single-Event Probability", MULTI, weight=2.5)
def hard_find_missing_items_from_prob(rng):
    red = rng.randint(4, 15)
    blue = rng.randint(4, 15)
    p_green_pct = rng.choice([20, 25, 40, 50])
    # green / (red + blue + green) = p_green_pct / 100
    # green * (100 - p) = p * (red + blue)
    num = p_green_pct * (red + blue)
    den = 100 - p_green_pct
    if num % den != 0:
        return None
    green = num // den
    return {
        "q": f"A jar contains ${red}$ red beads, ${blue}$ blue beads, and $x$ green beads. If the probability of drawing a green bead at random is ${p_green_pct}\\%$, calculate the number of green beads $x$.",
        "a": f"${green}$",
        "wrongs": numeric_distractors(green, "", rng, extras=[red + blue, round((red + blue) * (p_green_pct / 100.0), 1), green * 2, max(1, green // 2), green + 4], dp=0),
        "memo": memo(
            f"Given: Red $= {red}$, Blue $= {blue}$, $P(\\text{{green}}) = {p_green_pct}\\%$.",
            "Equation: $\\frac{x}{" + f"{red + blue} + x" + f"}} = \\frac{{{p_green_pct}}}{{100}}$.",
            f"Solve: $100x = {p_green_pct}({red + blue} + x) \\Rightarrow {den}x = {num}$.",
            f"Answer: $x = {green}$ green beads.",
        ),
    }


@bank.archetype("hard", "Probability Scale", REAS, weight=2.0)
def hard_gamblers_fallacy_fair_coin(rng):
    streak = rng.randint(4, 8)
    face = rng.choice(["heads", "tails"])
    opp = "tails" if face == "heads" else "heads"
    return {
        "q": f"A fair coin is tossed ${streak}$ times and lands on {face} every single time. What is the probability that the next toss lands on {opp}?",
        "a": "$50\\%$ (or $\\frac{1}{2}$), because each coin toss is independent and the coin has no memory.",
        "wrongs": [
            f"Greater than $50\\%$, because {opp} is 'due' after ${streak}$ {face} in a row.",
            f"Less than $50\\%$, because the coin now favours {face}.",
            "$100\\%$ certain to be " + opp + ".",
            "$0\\%$ impossible to be " + opp + ".",
            f"$\\frac{{{streak}}}{{{streak + 1}}}$ because of the streak.",
            "$25\\%$ because two outcomes are left.",
        ],
        "memo": memo(
            f"Given: Fair coin tossed ${streak}$ times with {face} each time.",
            "Independence: Successive tosses of a fair coin do not influence one another.",
            "Conclude: Probability on the next toss remains $\\frac{1}{2}$ ($50\\%$).",
            "Answer: $50\\%$ ($\\frac{1}{2}$).",
        ),
    }


if __name__ == "__main__":
    bank.save()
