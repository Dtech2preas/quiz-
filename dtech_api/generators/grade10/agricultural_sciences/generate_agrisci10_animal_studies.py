"""Grade 10 Agricultural Sciences — Animal Studies (Paper 1, Terms 2–3)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agrisci10_common import (  # noqa: E402
    COMP,
    EVAL,
    KNOW,
    AgriSci10Bank,
    fmt_num,
    fmt_qty,
    fmt_rand,
    memo,
    numeric_distractors,
    rand_distractors,
)

bank = AgriSci10Bank(
    filename="paper1_agrisci10_animal_studies.json",
    prefix="agrisci10_anim",
    topic_name="Animal Studies",
    paper="Paper 1",
    term=2,
    default_seed=603,
)

# ---------------------------------------------------------------------------
# EASY (Knowledge and Recall)
# ---------------------------------------------------------------------------


@bank.archetype("easy", "Ruminants vs Non-Ruminants", KNOW)
def easy_ruminant_vs_nonruminant(rng):
    ruminants = ["beef cattle", "dairy cows", "Merino sheep", "Boer goats", "Angora goats"]
    non_rum = ["domestic pigs", "broiler chickens", "layer hens", "horses", "donkeys"]
    ask_rum = rng.choice([True, False])
    if ask_rum:
        ans = rng.choice(ruminants)
        wrongs = [x.capitalize() for x in non_rum] + ["Rabbits", "Ostriches"]
        return {
            "q": f"Which livestock animal is a ruminant with a four-chambered stomach (rumen, reticulum, omasum, abomasum)?",
            "a": ans.capitalize(),
            "wrongs": wrongs[:6],
            "memo": memo(f"Given: Ruminant = four-chambered stomach.", "Classification: Cattle, sheep, and goats are ruminants; pigs, poultry, and horses are monogastric/non-ruminants.", f"Identify: {ans.capitalize()}.", f"Answer: {ans.capitalize()}."),
        }
    ans = rng.choice(non_rum)
    wrongs = [x.capitalize() for x in ruminants] + ["Kudu", "Buffalo"]
    return {
        "q": f"Which farm animal is a monogastric (non-ruminant) animal with a single-chambered stomach?",
        "a": ans.capitalize(),
        "wrongs": wrongs[:6],
        "memo": memo("Given: Non-ruminant = single stomach.", "Classification: Pigs and poultry are monogastric.", f"Identify: {ans.capitalize()}.", f"Answer: {ans.capitalize()}."),
    }


@bank.archetype("easy", "South African Livestock Breeds", KNOW)
def easy_sa_livestock_breeds(rng):
    breeds = [
        ("Bonsmara", "indigenous South African composite beef breed bred for heat tolerance, tick resistance, and high fertility"),
        ("Nguni", "indigenous hardy Sanga beef cattle breed with multi-coloured hides, high parasite resistance, and low calving difficulty"),
        ("Holstein (Friesland)", "high-yielding black-and-white dairy cattle breed producing the largest volume of milk"),
        ("Jersey", "small fawn-coloured dairy cattle breed famous for milk with the highest butterfat content"),
        ("Merino", "fine-wool sheep breed suited to extensive arid Karoo grazing"),
        ("Dorper", "hardy South African meat-sheep breed (Dorset Horn x Blackhead Persian) with no shearing required"),
        ("Boer goat", "large South African meat goat breed with a white body and red-brown head"),
        ("Angora goat", "goat breed farmed mainly in the Eastern Cape for high-value mohair fibre"),
    ]
    ans, desc = rng.choice(breeds)
    wrongs = [b[0] for b in breeds if b[0] != ans]
    art = "an" if desc[0].lower() in "aeiou" else "a"
    ctx = rng.choice(["Which livestock breed is described as", f"Which South African or commercial breed is {art}"])
    return {
        "q": f"{ctx} {desc}?",
        "a": ans,
        "wrongs": wrongs[:6],
        "memo": memo(f"Given: {desc}.", "SA Livestock Breeds (CAPS Grade 10).", f"Match: {ans}.", f"Answer: {ans}."),
    }


@bank.archetype("easy", "Livestock Production Calculations", KNOW, term=3, weight=3.5)
def easy_dairy_herd_daily_milk(rng):
    cows = rng.randint(15, 85)
    litres_per_cow = rng.choice([14, 16, 18, 20, 22, 24, 25, 28, 30])
    tot_l = cows * litres_per_cow
    return {
        "q": f"A dairy herd has ${cows}$ lactating cows, each producing an average of ${litres_per_cow}\\text{{ L}}$ of milk per day. Calculate the total daily milk yield of the herd.",
        "a": fmt_qty(tot_l, "L", dp=0),
        "wrongs": numeric_distractors(tot_l, "L", rng, extras=[cows + litres_per_cow, tot_l * 2, tot_l / 2.0, tot_l * 7], dp=0),
        "memo": memo(
            f"Given: ${cows}$ cows $\\times {litres_per_cow}\\text{{ L/cow}}$.",
            "Formula: $\\text{Total yield} = \\text{Cows} \\times \\text{Yield per cow}$.",
            f"Calculate: ${cows} \\times {litres_per_cow}$.",
            f"Answer: ${tot_l}\\text{{ L}}$.",
        ),
    }


@bank.archetype("easy", "Poultry and Pig Farming", KNOW, term=3)
def easy_broilers_vs_layers(rng):
    is_broiler = rng.choice([True, False])
    if is_broiler:
        return {
            "q": "In commercial poultry production, how are broilers distinguished from layers?",
            "a": "Broilers are fast-growing chickens bred specifically for meat production (marketed at ~5–6 weeks).",
            "wrongs": [
                "Broilers are kept solely for laying table eggs.",
                "Broilers are wild game birds that cannot be housed.",
                "Layers grow twice as fast as broilers for meat.",
                "Broilers are ruminants with four stomachs.",
                "Layers are slaughtered at 5 weeks for meat.",
                "Broilers produce mohair fibre.",
            ],
            "memo": memo("Given: Broilers vs layers.", "Poultry classification: Broilers = meat; Layers = eggs.", "Match: Broilers are fast-growing meat birds.", "Answer: Fast-growing chickens bred for meat."),
        }
    return {
        "q": "What is the primary purpose of layer hens in commercial poultry farming?",
        "a": "Producing table eggs consistently over a laying cycle (~18 to 72 weeks of age).",
        "wrongs": [
            "Rapid meat gain for slaughter at 35 days.",
            "Producing wool and mohair.",
            "Draft ploughing in maize fields.",
            "Producing milk for calf rearing.",
            "Controlling termites in pine forests.",
            "Producing hides for leather.",
        ],
        "memo": memo("Given: Layer hens.", "Poultry classification: Layers = egg production; Broilers = meat.", "Match: Table egg production.", "Answer: Producing table eggs."),
    }


# ---------------------------------------------------------------------------
# MEDIUM (Comprehension and Application)
# ---------------------------------------------------------------------------


@bank.archetype("medium", "Livestock Production Calculations", COMP, term=3, weight=4.0)
def med_egg_laying_percentage(rng):
    hens = rng.choice([200, 250, 400, 500, 600, 800, 1000])
    pct = rng.randint(65, 92)
    eggs = int(round(hens * (pct / 100.0)))
    actual_pct = (eggs / hens) * 100.0
    return {
        "q": f"A poultry house holds ${hens}$ laying hens and collects ${eggs}$ eggs on a given day. Calculate the hen-day laying percentage.",
        "a": f"${fmt_num(actual_pct, 1)}\\%$",
        "wrongs": [
            f"${fmt_num(100.0 - actual_pct, 1)}\\%$",
            f"${fmt_num(actual_pct / 2.0, 1)}\\%$",
            f"${fmt_num(min(99.0, actual_pct + 10.0), 1)}\\%$",
            f"${fmt_num(max(1.0, actual_pct - 12.0), 1)}\\%$",
            f"${fmt_num(min(99.5, (hens / eggs) * 10.0), 1)}\\%$",
            f"${fmt_num(max(1.0, actual_pct - 20.0), 1)}\\%$",
        ],
        "memo": memo(
            f"Given: Eggs $= {eggs}$, Hens $= {hens}$.",
            "Formula: $\\text{Laying}\\% = \\frac{\\text{Eggs collected}}{\\text{Number of hens}} \\times 100\\%$.",
            f"Substitute: $\\frac{{{eggs}}}{{{hens}}} \\times 100\\%$.",
            f"Answer: ${fmt_num(actual_pct, 1)}\\%$.",
        ),
    }


@bank.archetype("medium", "Livestock Production Calculations", COMP, term=3, weight=3.5)
def med_feed_conversion_ratio_fcr(rng):
    # FCR = kg feed consumed / kg live weight gain (basic Grade 10 ratio)
    gain_kg = rng.choice([1.8, 2.0, 2.2, 2.5, 3.0, 4.0, 5.0])
    fcr = round(rng.uniform(1.6, 3.4), 2)
    feed_kg = round(gain_kg * fcr, 2)
    animal = rng.choice(["broiler chicken", "baconer pig", "feedlot lamb"])
    return {
        "q": f"A {animal} consumes ${fmt_num(feed_kg, 2)}\\text{{ kg}}$ of feed to gain ${fmt_num(gain_kg, 1)}\\text{{ kg}}$ of live body mass. Calculate its Feed Conversion Ratio (FCR).",
        "a": f"${fmt_num(feed_kg / gain_kg, 2)} : 1$",
        "wrongs": [
            f"${fmt_num(gain_kg / feed_kg, 2)} : 1$",
            f"${fmt_num((feed_kg / gain_kg) * 2, 2)} : 1$",
            f"${fmt_num((feed_kg / gain_kg) / 2.0, 2)} : 1$",
            f"${fmt_num(feed_kg + gain_kg, 2)} : 1$",
            f"${fmt_num(abs(feed_kg - gain_kg), 2)} : 1$",
            f"$1 : {fmt_num(feed_kg / gain_kg, 2)}$",
        ],
        "memo": memo(
            f"Given: Feed $= {fmt_num(feed_kg, 2)}\\text{{ kg}}$, Gain $= {fmt_num(gain_kg, 1)}\\text{{ kg}}$.",
            "Formula: $\\text{FCR} = \\frac{\\text{Feed consumed}}{\\text{Mass gained}} : 1$.",
            f"Substitute: $\\frac{{{fmt_num(feed_kg, 2)}}}{{{fmt_num(gain_kg, 1)}}}$.",
            f"Answer: ${fmt_num(feed_kg / gain_kg, 2)} : 1$.",
        ),
    }


@bank.archetype("medium", "Ruminants vs Non-Ruminants", COMP)
def med_rumen_microbe_cellulose_digestion(rng):
    return {
        "q": "Why can cattle and sheep survive on fibrous grass (cellulose), whereas pigs cannot digest grass efficiently?",
        "a": "Ruminants house symbiotic bacteria and protozoa in the rumen that produce cellulase enzymes to ferment cellulose into usable nutrients.",
        "wrongs": [
            "Cattle chew grass with sharper canine teeth than pigs.",
            "Pigs lack hydrochloric acid in their stomach.",
            "Ruminants absorb grass directly through the skin.",
            "Grass contains no carbohydrates or energy.",
            "Pigs have five stomachs that reject cellulose.",
            "Ruminants convert cellulose into mineral iron.",
        ],
        "memo": memo(
            "Given: Cellulose digestion in ruminants vs pigs.",
            "Digestive adaptation: Mammals lack cellulase enzymes; rumen microbes ferment plant fibre.",
            "Apply: Microbial fermentation in the rumen unlocks energy from roughage.",
            "Answer: Symbiotic rumen microbes ferment cellulose.",
        ),
    }


@bank.archetype("medium", "South African Livestock Breeds", COMP)
def med_indigenous_vs_exotic_breeds(rng):
    return {
        "q": "Why are indigenous South African cattle breeds (such as Nguni and Afrikaner) well suited to extensive communal and bushveld farming?",
        "a": "They are adapted to local heat, tick-borne diseases, and variable forage quality with low veterinary and feed costs.",
        "wrongs": [
            "They require air-conditioned barns and imported grain rations year-round.",
            "They produce 50 litres of milk per day without drinking water.",
            "They are immune to all predators and never need fencing.",
            "They cannot walk more than 100 metres per day.",
            "They lose all fertility above 25°C.",
            "They have no resistance to local parasites.",
        ],
        "memo": memo(
            "Given: Indigenous SA breeds (Nguni, Afrikaner) in extensive systems.",
            "Adaptation: Centuries of local selection conferred heat, drought, and tick resistance.",
            "Apply: Lower input costs and higher survival in harsh bushveld.",
            "Answer: Adapted to local heat, ticks, and variable forage.",
        ),
    }


# ---------------------------------------------------------------------------
# HARD (Analysis, Evaluation and Synthesis)
# ---------------------------------------------------------------------------


@bank.archetype("hard", "Livestock Production Calculations", EVAL, term=3, weight=3.5)
def hard_dairy_gross_income_minus_feed_cost(rng):
    cows = rng.randint(20, 60)
    milk_l_day = rng.randint(16, 26)
    milk_price = round(rng.uniform(6.50, 9.50), 2)
    feed_cost_cow_day = round(rng.uniform(45.0, 85.0), 2)
    days = 30
    tot_rev = cows * milk_l_day * milk_price * days
    tot_feed = cows * feed_cost_cow_day * days
    margin = tot_rev - tot_feed
    if margin <= 0:
        return None
    return {
        "q": f"A dairy farm milks ${cows}$ cows averaging ${milk_l_day}\\text{{ L/cow/day}}$ sold at {fmt_rand(milk_price)}/L. Feed costs {fmt_rand(feed_cost_cow_day)}/cow/day. Calculate the monthly (${days}$-day) margin above feed cost.",
        "a": fmt_rand(margin),
        "wrongs": rand_distractors(margin, rng, extras=[tot_rev, tot_feed, margin / days, margin * 2]),
        "memo": memo(
            f"Given: ${cows}$ cows, ${days}$ days; Revenue $= {fmt_rand(tot_rev)}$; Feed $= {fmt_rand(tot_feed)}$.",
            "Formula: $\\text{Margin} = \\text{Total Milk Revenue} - \\text{Total Feed Cost}$.",
            f"Calculate: ${fmt_num(tot_rev, 2)} - {fmt_num(tot_feed, 2)}$.",
            f"Answer: {fmt_rand(margin)}.",
        ),
    }


@bank.archetype("hard", "Poultry and Pig Farming", EVAL, term=3, weight=3.0)
def hard_broiler_mortality_and_feed_efficiency(rng):
    chicks = rng.choice([500, 1000, 1500, 2000])
    mort_pct = rng.choice([3, 4, 5, 6])
    survivors = int(chicks * (1.0 - mort_pct / 100.0))
    avg_wt = round(rng.uniform(1.7, 2.2), 2)
    tot_meat_kg = round(survivors * avg_wt, 1)
    return {
        "q": f"A broiler farmer places ${chicks}$ day-old chicks. Mortality is ${mort_pct}\\%$, and surviving birds reach an average live mass of ${fmt_num(avg_wt, 2)}\\text{{ kg}}$ at 6 weeks. Calculate the total live mass produced.",
        "a": fmt_qty(tot_meat_kg, "kg", dp=1),
        "wrongs": numeric_distractors(tot_meat_kg, "kg", rng, extras=[chicks * avg_wt, survivors, tot_meat_kg * 2, tot_meat_kg / 2.0], dp=1),
        "memo": memo(
            f"Given: Placed $= {chicks}$, mortality $= {mort_pct}\\%$ -> survivors $= {survivors}$, avg mass $= {fmt_num(avg_wt, 2)}\\text{{ kg}}$.",
            "Steps: $\\text{Survivors} = \\text{Placed} \\times (1 - m\\%)$; $\\text{Total mass} = \\text{Survivors} \\times \\text{Avg mass}$.",
            f"Calculate: ${survivors} \\times {fmt_num(avg_wt, 2)}$.",
            f"Answer: ${fmt_num(tot_meat_kg, 1)}\\text{{ kg}}$.",
        ),
    }


@bank.archetype("hard", "Game Farming", EVAL, term=3)
def hard_game_farming_economic_and_ecological_value(rng):
    return {
        "q": "Why can wildlife/game ranching in semi-arid South African bushveld generate higher sustainable returns than cattle-only farming?",
        "a": "Mixed indigenous game species utilise different vegetation strata (browsers + grazers), resist local diseases, and earn diversified income from eco-tourism, venison, and live sales.",
        "wrongs": [
            "Game animals never eat any plants or drink water.",
            "Game ranches require zero boundary fencing or management.",
            "All game species are ruminants with identical feeding habits.",
            "Game meat cannot be sold legally in South Africa.",
            "Cattle browsers eat only tree canopies while kudu eat only short grass.",
            "Game ranching eliminates all biodiversity.",
        ],
        "memo": memo(
            "Given: Game ranching vs cattle-only in semi-arid bushveld.",
            "Ecological niche partitioning: Grazers (zebra/wildebeest) + browsers (kudu/giraffe) use total veld more evenly.",
            "Economic value: Eco-tourism + hunting + venison + live game auctions.",
            "Answer: Multi-strata veld use, disease resilience, and diversified revenue.",
        ),
    }


@bank.archetype("hard", "South African Livestock Breeds", EVAL, weight=2.5)
def hard_crossbreeding_bonsmara_or_beef_selection(rng):
    return {
        "q": "A commercial beef farmer in Limpopo (hot, tick-prone bushveld) crosses purebred Hereford cows (high meat quality, heat-sensitive) with Afrikaner bulls (heat- and tick-tolerant). What is the goal of this crossbreeding?",
        "a": "Combining the meat yield/quality of the exotic breed with the environmental adaptability and hardiness of the indigenous breed (hybrid vigour).",
        "wrongs": [
            "Producing dairy calves that yield 40 L of milk per day.",
            "Eliminating all genetic variation in the herd.",
            "Making the calves completely hairless and unable to walk.",
            "Converting beef cattle into wool-producing sheep.",
            "Increasing susceptibility to heartwater and redwater ticks.",
            "Preventing the offspring from reproducing.",
        ],
        "memo": memo(
            "Given: Exotic (Hereford) x Indigenous (Afrikaner) in Limpopo bushveld.",
            "Breeding principle: Crossbreeding captures complementary traits + hybrid vigour.",
            "Evaluate: Balances carcass quality with bushveld survival.",
            "Answer: Combining exotic meat quality with indigenous hardiness.",
        ),
    }


if __name__ == "__main__":
    bank.save()
