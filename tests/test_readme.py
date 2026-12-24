"""Sentences and tables with numbers in both README files and on the lab pages are rebuilt from the saved results."""

import json
import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pytest

from dmlabs import report

ROOT = Path(__file__).parents[1]
LABS = {path.parent.name: report.load(path.parent) for path in sorted((ROOT / "labs").glob("*/results.json"))}
LINES, GAPS, WAVES = LABS["01_transactions"], LABS["02_missing_values"], LABS["02_autocorrelation"]
SHAPES, PEOPLE, AXES = LABS["03_clustering"], LABS["03_customers"], LABS["04_pca"]
RULES, LOADING = LABS["04_basket_rules"], LABS["07_etl"]
HOUSES, SHOPPERS = json.loads((ROOT / "labs" / "class_data.json").read_text(encoding="utf-8")).values()
SAME, NORMAL = "same columns", "one normal cloud"
STEADY = "at least as stable"


def text_of(name: str) -> str:
    return re.sub(r"\s+", " ", (ROOT / name).read_text(encoding="utf-8"))


def percent(value: float, digits: int = 0) -> str:
    """0.5605 is 56.1%, although 0.5605 * 100 is a little below 56.05 in the computer."""
    return f"{(Decimal(str(value)) * 100).quantize(Decimal(10) ** -digits, ROUND_HALF_UP)}%"


def polish(number: str) -> str:
    return number.translate(str.maketrans({".": ",", ",": " "})).replace(" of ", " z ")


def main_numbers() -> dict[str, str]:
    """Everything that is quoted in the README files, in the English notation."""
    december, best, four = LINES["december 2010"], PEOPLE["groups"][0], PEOPLE["stability"]["4"]
    dates = PEOPLE["against a ranking"].values()
    money = [d["spent the most"]["share of later revenue"] - d["best group"]["share of later revenue"] for d in dates]
    visits = [d["best group"]["came back"] - d["spent the most"]["came back"] for d in dates]
    earlier = [day for date, day in PEOPLE["stability of four groups by date"].items() if date != PEOPLE["date"]]
    shop, planted, second = RULES["shop"], LOADING["planted"], LOADING["shop"]["runs"]["second sheet"]
    steps = LINES["steps"]
    repeated = steps["without: in both sheets"]["revenue"] - steps["without: repeated line"]["revenue"]
    assert planted["refused for the planted reason"] == planted["refused"] == planted["damaged"]
    assert planted["added by a second run"] == 0
    round_run, moons_run = SHAPES["step by step"].values()
    return {
        "lines": f"{LINES['lines']:,}",
        "too_high": percent(december["too high by"]),
        "twice": f"{LINES['problems']['in both sheets']:,}",
        "repeats": percent(repeated / LINES["steps"]["without: not a product"]["revenue"], 1),
        "gap_share": percent(GAPS["shares"][-1]),
        "true": f"{GAPS['true']:.2f}",
        "median": f"{GAPS['at random']['median']['mean'][-1]:.2f}",
        "walk": f"{WAVES['median']['price'][0]:.3f}",
        "wrong_sets": str(SHAPES["two moons"]["adjusted Rand"]["eps by score with noise"]["sets below 0.5"]),
        "sets": str(SHAPES["sets"]),
        "round_steps": str(len(round_run["sum of squares"])),
        "round_index": f"{round_run['adjusted Rand'][-1]:.2f}",
        "moons_steps": str(len(moons_run["sum of squares"])),
        "moons_index": f"{moons_run['adjusted Rand'][-1]:.2f}",
        "moons_wrong": f"{moons_run['points in the wrong group']} of {moons_run['points']}",
        "best": str(best["customers"]),
        "everybody": str(sum(group["customers"] for group in PEOPLE["groups"])),
        "revenue": percent(best["share of later revenue"]),
        "one_invoice": percent(PEOPLE["customers with one invoice"]),
        "clouds": str(PEOPLE["clouds of each kind"]),
        "real": f"{four['customers']:.2f}",
        "normal": f"{four[NORMAL]['mean']:.2f}",
        "normal_n": str(four[NORMAL][STEADY]),
        "same": f"{four[SAME]['mean']:.2f}",
        "same_n": str(four[SAME][STEADY]),
        "normal_low": str(min(day[NORMAL][STEADY] for day in earlier)),
        "normal_high": str(max(day[NORMAL][STEADY] for day in earlier)),
        "same_low": str(min(day[SAME][STEADY] for day in earlier)),
        "same_high": str(max(day[SAME][STEADY] for day in earlier)),
        "money_low": f"{min(money) * 100:.1f}",
        "money_high": f"{max(money) * 100:.1f}",
        "visits_low": f"{min(visits) * 100:.0f}",
        "visits_high": f"{max(visits) * 100:.0f}",
        "turn": str(AXES["planted angle"]),
        "angle": f"{AXES['found angle']:.1f}",
        "rules": str(shop["after leaving out longer versions"]),
        "held": str(shop["still at least 0.5"]),
        "both": str(shop["still above both thresholds"]),
        "damaged": str(planted["damaged"]),
        "loaded": f"{second['loaded']:,}",
        "rooms": f"{HOUSES['correlation of rooms and bedrooms']:.2f}",
        "rooms_after": f"{HOUSES['after filling with the median']:.2f}",
        "one_start": f"{SHOPPERS['inertia of 8 groups, one start']:.1f}",
        "many_starts": f"{SHOPPERS['with 50 starts']:.1f}",
        "noise": str(SHOPPERS["eps 0.2"]["points called noise"]),
        "points": str(SHOPPERS["points"]),
        "receipts": str(len(RULES["ten receipts"])),
    }


ENGLISH = """the {best} best ones in blue
two years of an online shop, {lines} lines
but {same_n} of {clouds} clouds with the same values in each column are just as stable
make that month look {too_high} better
With {gap_share} of values missing, the median turns a correlation of {true} into {median}
a day-to-day autocorrelation of {walk}
even the corrected score goes wrong in {wrong_sets} sets of {sets}
{best} of {everybody} customers account for {revenue} of what they all spend
An axis planted at {turn} degrees is found at {angle}
Of {rules} rules from the first year, {held} keep a confidence of 0.5 in the second, and {both} also a support of 1%
All {damaged} lines damaged in nine known ways are refused
{damaged} of {damaged} damaged lines refused, and two bars: the first run loads {loaded} lines, the second none
it stops at step {round_steps} with an adjusted Rand index of {round_index}
it stops at step {moons_steps} with {moons_index}, and {moons_wrong} points are in a wrong group
the adjusted Rand index is {real}. The same test ran on two kinds of clouds, {clouds} of each
has a mean of {normal}, and {normal_n} of {clouds} are as stable as the customers
have a mean of {same}, and {same_n} of {clouds} are at least as stable
{one_invoice} of the customers have exactly one invoice
from {normal_low} to {normal_high} normal clouds and from {same_low} to {same_high} clouds with the same columns
the list caught {money_low} to {money_high} points more of the later revenue
the best group had {visits_low} to {visits_high} points more customers who came back
{twice} lines counted twice (Online Retail II)
{rooms} became {rooms_after} (houses in Melbourne, class table)
sum of squares {one_start}, with 50 starts {many_starts} ({points} shoppers, 8 groups, class table)
best score where {noise} of {points} points are thrown away
the output above it lists {receipts} (ten receipts)
They are {repeats} of the revenue"""

POLISH = """{best} najlepszych na niebiesko
na dwóch latach sprzedaży sklepu internetowego, czyli na {lines} wierszach
ale {same_n} z {clouds} chmur z takimi samymi wartościami w każdej kolumnie jest równie stabilnych
przychód z tego miesiąca jest zawyżony o {too_high}
Gdy brakuje {gap_share} wartości, wstawienie mediany zmienia korelację z {true} na {median}
ma autokorelację {walk} z dnia na dzień
nawet poprawiona miara zawodzi w {wrong_sets} zbiorach z {sets}
{best} z {everybody} klientów odpowiada za {revenue} tego, co wszyscy razem wydają
Oś ustawiona pod kątem {turn} stopni PCA znajduje pod kątem {angle}
Z {rules} reguł z pierwszego roku {held} zachowuje w drugim ufność 0,5, a {both} także wsparcie 1%
Wszystkie {damaged} wierszy uszkodzonych na dziewięć znanych sposobów odrzucono
Odrzucono {damaged} z {damaged} uszkodzonych wierszy; dwa słupki: pierwsze ładowanie dodaje {loaded} wiersze
zatrzymuje się w kroku {round_steps}, a skorygowany indeks Randa wynosi {round_index}
zatrzymuje się w kroku {moons_steps} z wynikiem {moons_index}, a {moons_wrong} punktów trafia do złej grupy
skorygowany indeks Randa wynosi {real}. Ten sam test wykonano na dwóch rodzajach chmur, po {clouds} każdego
ma średnio {normal}, a tak stabilnych jak klienci jest {normal_n} z {clouds}
mają średnio {same}, a co najmniej tak samo stabilnych jest {same_n} z {clouds}
{one_invoice} klientów ma dokładnie jedną fakturę
od {normal_low} do {normal_high} chmur normalnych i od {same_low} do {same_high} chmur z takimi samymi kolumnami
lista obejmowała od {money_low} do {money_high} punktu procentowego więcej
w najlepszej grupie było o {visits_low} do {visits_high} punktów więcej klientów, którzy wrócili
{twice} wiersze policzone dwa razy (Online Retail II)
z {rooms} zrobiło się {rooms_after} (domy w Melbourne, tabela z zajęć)
suma kwadratów {one_start}, a przy 50 startach {many_starts} ({points} klientów, 8 grup, tabela z zajęć)
najlepszy wynik tam, gdzie odrzucono {noise} z {points} punktów
wydruk nad nim pokazuje {receipts} (dziesięć paragonów)
Dają {repeats} przychodu"""


def missing(sentences: str, numbers: dict[str, str], page: str) -> list[str]:
    text = text_of(page)
    expected = [sentence.format(**numbers) for sentence in sentences.splitlines()]
    return [sentence for sentence in expected if sentence not in text]


def test_the_english_readme_quotes_the_saved_numbers():
    assert missing(ENGLISH, main_numbers(), "README.md") == []


def test_the_polish_readme_quotes_the_saved_numbers():
    assert missing(POLISH, {name: polish(value) for name, value in main_numbers().items()}, "README.pl.md") == []


# Tables on the lab pages


def transactions() -> list[list]:
    steps = list(LINES["steps"].values())
    return [[f"{s['removed']:,}" if s["removed"] else "", f"{s['revenue']:,.0f}"] for s in steps]


def gaps() -> list[list]:
    names = ("row left out", "median", "mean", "5 neighbours", "5 neighbours, no coordinates")
    return [[f"{GAPS[why][name]['mean'][-1]:.2f}" for why in ("at random", "only large values")] for name in names]


def waves() -> list[list]:
    columns = [WAVES["median"][name] for name in ("price", "return", "squared return")]
    rows = zip(*columns, WAVES["exact for squared returns"], strict=True)
    return [[f"{price:.3f}", *(f"{x + 0:.2f}".replace("-0.00", "0.00") for x in rest)] for price, *rest in rows]


def shapes() -> list[list]:
    names = ("k-means", "best eps", "eps by score without noise", "eps by score with noise")
    kinds = ("round", "two moons", "different density")
    return [[f"{SHAPES[kind]['adjusted Rand'][name]['mean']:.2f}" for name in names] for kind in kinds]


def people() -> list[list]:
    return [
        [
            *(f"{group[f'median {name}']:.4g}" for name in ("recency", "frequency")),
            f"{group['median monetary']:.0f}",
            percent(group["came back"]),
            percent(group["share of later revenue"]),
        ]
        for group in PEOPLE["groups"]
    ]


def by_size() -> list[list]:
    sizes = PEOPLE["stability"].values()
    rows = [[f"{size['customers']:.2f}" for size in sizes]]
    for kind in (SAME, NORMAL):
        rows += [[f"{size[kind]['mean']:.2f}" for size in sizes], [str(size[kind][STEADY]) for size in sizes]]
    return rows


def by_date() -> list[list]:
    return [
        [
            f"{day['customers']:.2f}",
            *(x for k in (SAME, NORMAL) for x in (f"{day[k]['mean']:.2f}", str(day[k][STEADY]))),
        ]
        for day in PEOPLE["stability of four groups by date"].values()
    ]


def noticed() -> list[list]:
    found = [value for name, value in PEOPLE["planted groups"].items() if name.startswith("spread")]
    return [[str(spread["sets that beat every cloud"][kind]) for kind in (SAME, NORMAL)] for spread in found]


def against_rankings(what: str) -> list[list]:
    names = ("best group", "spent the most", "bought most often")
    return [[percent(day[name][what], 1) for name in names] for day in PEOPLE["against a ranking"].values()]


def errors_of_the_angle() -> list[list]:
    sizes = ("30 points", "100 points", "1000 points")
    return [[f"{row[size]:.1f}°" for size in sizes] for row in AXES["median angle error"].values()]


def bands() -> list[list]:
    found = RULES["shop"]["by confidence in the first year"].values()
    return [[str(band["rules"]), percent(band["still at least 0.5"] / band["rules"])] for band in found]


def runs() -> list[list]:
    return [
        [f"{run[name]:,}" for name in ("read", "loaded", "known", "refused")]
        for run in LOADING["shop"]["runs"].values()
    ]


def not_noticed() -> list[list]:
    return [[str(count)] for count in LOADING["not noticed"]["refused"].values()]


TABLES = {
    "01_transactions": [transactions()],
    "02_missing_values": [gaps()],
    "02_autocorrelation": [waves()],
    "03_clustering": [shapes()],
    "03_customers": [people(), by_size(), by_date(), noticed(), against_rankings("share of later revenue"),
                     against_rankings("came back")],
    "04_pca": [errors_of_the_angle()],
    "04_basket_rules": [bands()],
    "07_etl": [runs(), not_noticed()],
}  # fmt: skip


def tables_of(page: Path) -> list[list[list[str]]]:
    """Cells of every table without the header and the first column, bold marks removed."""
    found = re.findall(r"(?:^\|.*\n)+", page.read_text(encoding="utf-8"), flags=re.MULTILINE)
    rows = [[line.strip("|").split("|") for line in table.splitlines()[2:]] for table in found]
    return [[[cell.strip(" *") for cell in row[1:]] for row in table] for table in rows]


@pytest.mark.parametrize("lab", TABLES)
def test_the_tables_of_a_lab_page_come_from_the_saved_numbers(lab):
    assert tables_of(ROOT / "labs" / lab / "README.md") == TABLES[lab]


def test_sizes_of_the_customer_groups_stand_in_the_first_column():
    text = (ROOT / "labs" / "03_customers" / "README.md").read_text(encoding="utf-8")
    assert re.findall(r"^\| (\d+) \| [\d.]+ \| \d+ \| \d+ \|", text, flags=re.MULTILINE) == [
        str(group["customers"]) for group in PEOPLE["groups"]
    ]


def page_numbers() -> dict[str, dict[str, str]]:
    shop, planted, reasons = RULES["shop"], LOADING["planted"], LINES["problems"]
    clear = PEOPLE["planted groups"]["spread 0.6"]["silhouette of three groups"]
    december, returns, starts = LINES["december 2010"], LINES["returns"], SHAPES["25 groups found, by random starts"]
    shares = AXES["share after a turn"]["standardized"]
    round_run, moons_run = SHAPES["step by step"].values()
    for run in (round_run, moons_run):
        assert run["starts that end in the groups of scikit-learn"] == run["starts"] == 10
    quoted = main_numbers()
    round_index = quoted["round_index"]
    fewest, most = RULES["planted"]["rules found"].values()
    return {
        "01_transactions": f"""{reasons["in both sheets"]:,} lines twice
{december["as published"] / 1e6:.2f} million pounds instead of {december["every line once"] / 1e6:.2f} million
which is {percent(december["too high by"])} too much
{reasons["sign does not match the invoice type"]:,} lines have a sign
All of them together are {main_numbers()["repeats"]} of the revenue
{returns["no earlier purchase"]:,} of {returns["returned lines"]:,} returned lines
bring {percent(LINES["share of sales without a customer"])} of sales
checked on {LINES["planted"]["shops"]} made-up shops""",
        "02_missing_values": f"""{GAPS["houses"]} houses
the correlation is {GAPS["true"]:.2f}
{GAPS["rounds"]} times for each share
fell from {HOUSES["correlation of rooms and bedrooms"]:.2f} to {HOUSES["after filling with the median"]:.2f}""",
        "02_autocorrelation": f"""({WAVES["one series of a million days"][0]:.2f} for one day)
{percent(WAVES["returns outside the band"], 1)} of the autocorrelations""",
        "03_clustering": f"""Means of {SHAPES["sets"]} sets
{percent(SHAPES["two moons"]["share called noise"]["eps by score without noise"])} of the points were called noise
On the moons {main_numbers()["wrong_sets"]} sets of {SHAPES["sets"]} still go wrong
one start finds all of them in {percent(starts["1"], 1)} of runs, two starts in {percent(starts["2"])}
the score is still {SHAPES["different density"]["adjusted Rand"]["best eps"]["mean"]:.2f}
where {SHOPPERS["eps 0.2"]["points called noise"]} points are noise
falls from {moons_run["sum of squares"][0]:.1f} to {moons_run["sum of squares"][-1]:.1f} and k-means stops
but {quoted["moons_wrong"]} points are in a wrong group and the index is {quoted["moons_index"]}
{round_run["points in the wrong group"]} of {round_run["points"]} points is wrong and the index is {round_index}
was {SHOPPERS["inertia of 8 groups, one start"]:.1f}, while 50 starts give {SHOPPERS["with 50 starts"]:.1f}""",
        "03_customers": f"""about {main_numbers()["everybody"]} customers
{PEOPLE["stability"]["2"]["customers"]:.2f} against {PEOPLE["stability"]["4"]["customers"]:.2f}
the adjusted Rand index is {main_numbers()["real"]}
{PEOPLE["clouds of each kind"]} of each
{main_numbers()["one_invoice"]} of the customers have exactly one invoice, and so have {main_numbers()["one_invoice"]}
{clear["planted groups"]:.2f} for the planted ones, {clear[SAME]:.2f} for this cloud
for this cloud and {clear[NORMAL]:.2f} for a normal one
catches {main_numbers()["money_low"]} to {main_numbers()["money_high"]} points more revenue
has {main_numbers()["visits_low"]} to {main_numbers()["visits_high"]} points more customers""",
        "04_pca": f"""found as {AXES["found angle"]:.1f} degrees
has {percent(AXES["share of the first component"], 1)} of the variance
the exact value for this ellipse is {percent(AXES["exact share"], 1)}
{percent(shares[0], 1)} at 0 degrees and {percent(shares[AXES["turns"].index(45)], 1)} at 45 degrees""",
        "04_basket_rules": f"""there are {len(RULES["ten receipts"])} frequent sets
from {fewest} to {most} rules
({shop["invoices"]["first year"]:,} invoices
Of {shop["rules"]} rules {shop["after leaving out longer versions"]} remain
and {shop["with a product no longer sold"]} of those contain
Of the other {shop["lift still above 1"]}, {shop["still at least 0.5"]} keep a confidence of 0.5
Only {shop["still above both thresholds"]} pass both thresholds
The highest lift, {RULES["highest lift"][0]["first year"]["lift"]:.0f},""",
        "07_etl": f"""have {planted["lines"]:,} lines, {planted["damaged"]} of them damaged in nine ways
Exactly these {planted["refused for the planted reason"]} are refused
The other {planted["correct lines loaded"]:,} are loaded
{LOADING["not noticed"]["damaged in each way"]} lines were damaged
{LOADING["shop"]["revenue in the database"]:,.2f} pounds""",
    }


@pytest.mark.parametrize("lab", TABLES)
def test_the_sentences_of_a_lab_page_come_from_the_saved_numbers(lab):
    text = text_of(f"labs/{lab}/README.md")
    assert [sentence for sentence in page_numbers()[lab].splitlines() if sentence not in text] == []


def test_the_number_of_ways_to_damage_a_line_is_written_as_a_word():
    assert LOADING["planted"]["kinds of damage"] == 9
