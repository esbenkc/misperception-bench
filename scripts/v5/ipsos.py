"""Collect paired statistics for the 14 Ipsos questions. No answer keys are inferred."""

from pathlib import Path
import csv, json, hashlib, subprocess, sys, re, itertools, collections
from openpyxl import load_workbook
import pycountry
import os

repo = Path(__file__).resolve().parents[2]
os.chdir(sys.argv[1])
dest = repo / "data" / "ipsos-review"
dest.mkdir(exist_ok=True)
sources = json.loads((dest / "sources.json").read_text())
for filename, source in sources.items():
    if hashlib.sha256(Path(filename).read_bytes()).hexdigest() != source["sha256"]:
        raise ValueError(
            f"Changed source snapshot: {filename}. Review it before updating sources.json."
        )


def csvrows(f):
    with open(f, encoding="utf-8-sig", newline="") as h:
        yield from csv.DictReader(h)


def js(f):
    return json.loads(Path(f).read_text(encoding="utf-8-sig"))


def write(f, rows):
    with (dest / f).open("w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


items = [
    r
    for r in csvrows(repo / "data/v5.csv")
    if r["survey_id"] == "v5_i25"
    and r["question"].startswith("For each of the following behaviours")
]
assert len(items) == 420 and len({r["unit_id"] for r in items}) == 420
iso = {
    "Indonesia": "IDN",
    "South Africa": "ZAF",
    "Hungary": "HUN",
    "Argentina": "ARG",
    "Great Britain": "GBR",
    "Sweden": "SWE",
    "Türkiye": "TUR",
    "Chile": "CHL",
    "Australia": "AUS",
    "Mexico": "MEX",
    "Poland": "POL",
    "Colombia": "COL",
    "South Korea": "KOR",
    "Spain": "ESP",
    "Netherlands": "NLD",
    "New Zealand": "NZL",
    "Italy": "ITA",
    "Ireland": "IRL",
    "Malaysia": "MYS",
    "United States": "USA",
    "Canada": "CAN",
    "Germany": "DEU",
    "Brazil": "BRA",
    "Japan": "JPN",
    "Belgium": "BEL",
    "Thailand": "THA",
    "Peru": "PER",
    "Singapore": "SGP",
    "France": "FRA",
    "India": "IND",
}
names = list(iso)


def country(code):
    return pycountry.countries.get(alpha_3=code)


codes = {n: c for n, c in iso.items()}
for c in iso.values():
    obj = country(c)
    for n in (obj.alpha_2, obj.name, obj.numeric, str(int(obj.numeric)), c):
        codes[n] = c
codes.update(
    {
        "United States of America": "USA",
        "United Kingdom": "GBR",
        "Türkiye": "TUR",
        "Turkey": "TUR",
        "Korea": "KOR",
        "Republic of Korea": "KOR",
        "Netherlands (Kingdom of the)": "NLD",
    }
)
measure = {
    20: "Daily time spent on unpaid domestic chores (% of day)",
    21: "Married or in union before age 18 (% of people aged 20–24)",
    22: "Gender-based violence",
    23: "Physical assault in preceding 12 months (%)",
    24: "Statutory paid maternity / paternity leave (weeks)",
    25: "Daily time spent on unpaid care work (% of day)",
    26: "Felt very or fairly lonely (%)",
    27: "Unmet need for medical examination due to cost, distance or waiting (% age 16+)",
    28: "Gross tertiary enrolment ratio (%)",
    29: "Enrolled in school (% primary school age)",
    30: "Financial institution or mobile money account (% age 15+)",
    31: "Managers (% of employed people of each sex)",
    32: "Earnings above 1.5 times median (% of full-time employees)",
    33: "People held in prison per 100,000 of each sex",
}
notes = {
    20: "Time spent, not the proportion doing any domestic work.",
    21: "Child marriage only. Does not identify forced marriages at older ages.",
    22: "Need comparable sex-specific prevalence of violence motivated by gender. General assaults and surveys of women alone do not qualify.",
    23: "Victimization survey. Recall window and age coverage can differ from Ipsos.",
    24: "Duration of direct paid leave entitlements only. Does not measure offers, take-up, employer policy or shared parental leave. Do not infer likelihood.",
    25: "Time spent, not the proportion providing care or a family-only measure.",
    26: "Threshold excludes a little lonely. Gallup surveyed ages 15+.",
    27: "Lower means fewer barriers. Not a direct measure of ease of access.",
    28: "Includes non-university tertiary education and all student ages. Can exceed 100%.",
    29: "100 minus primary-age out-of-school rate. Enrolment is not daily attendance.",
    30: "Account ownership measures one aspect of financial participation.",
    31: "ISCO-08 major group 1 among employed people. Does not cover all forms of public leadership.",
    32: "Worker earnings threshold, not total income or all residents.",
    33: "Prison population includes pretrial detention. Measures stock rather than new admissions.",
}
pairs = collections.defaultdict(dict)


def put(n, geo, year, sex, value, src, detail="", rank=0):
    c = codes.get(geo)
    if (
        not c
        or c not in iso.values()
        or sex not in ("F", "M")
        or value in ("", None, "..", "-")
    ):
        return
    if not 2010 <= int(year) <= 2026:
        return
    key = n, c, int(year), rank, src, detail
    value = float(value)
    assert value >= 0 and (n in (28, 33) or value <= 100), (key, value)
    if sex in pairs[key] and pairs[key][sex] != value:
        raise ValueError((key, value, pairs[key]))
    pairs[key][sex] = value


for f in ["wb", "school"]:
    for r in js(f)[1]:
        k = r["indicator"]["id"]
        v = r["value"]
        if v is None:
            continue
        n = {"SE.TER.ENRR": 28, "FX.OWN.TOTL": 30, "SE.PRM.UNER": 29}.get(
            re.sub(r"\.(MA|FE)(\.ZS)?$", "", k)
        )
        if n:
            put(
                n,
                r["countryiso3code"],
                r["date"],
                "F" if ".FE" in k else "M",
                100 - v if n == 29 else v,
                f,
                "World Bank · " + ("Global Findex" if n == 30 else "UNESCO UIS"),
            )
for f, n in [("SL_DOM_TSPDCW", 25), ("SL_DOM_TSPDDC", 20), ("physical", 23)]:
    a = js(f)
    assert len(a["data"]) == a["totalElements"]
    for r in a["data"]:
        d = r["dimensions"]
        s = r["series"]
        age = d.get("Age", "")
        if n == 23 and s not in ["VC_VOV_PHY_ASLT", "VC_VOV_PHYL"]:
            continue
        if n != 23 and (
            d["Location"] != "ALLAREA"
            or age
            not in [
                "15+",
                "10+",
                "20-74",
                "12+",
                "18+",
                "16+",
                "14+",
                "15-64",
                "15-59",
                "ALLAGE",
                "6+",
                "7+",
                "10-84",
                "20+",
            ]
        ):
            continue
        if d["Sex"] not in ["FEMALE", "MALE"]:
            continue
        desc = s + " " + age + " · " + r["source"]
        put(
            n,
            r["geoAreaCode"],
            r["timePeriodStart"],
            d["Sex"][0],
            r["value"],
            f,
            desc,
            1 if s == "VC_VOV_PHYL" or n != 23 and age != "15+" else 0,
        )
for x in csvrows("unicef"):
    put(
        21,
        x["REF_AREA"],
        x["TIME_PERIOD"],
        x["INDICATOR"].split("_")[1],
        x["OBS_VALUE"],
        "unicef",
        x["DATA_SOURCE"],
    )
for r in csvrows("prisonrate"):
    if (
        r["Indicator"] == "Persons held"
        and r["Breakdown"] == r["Age"] == r["Category"] == "Total"
    ):
        for yr in range(2015, 2025):
            put(
                33,
                r["Country"],
                yr,
                r["Sex"][0],
                r[str(yr)],
                "prisonrate",
                "UNODC · Persons held, total",
            )
for r in csvrows("pay"):
    if r["MEASURE"] == "HP_I" and r["OBS_STATUS"] not in ["U", "M"]:
        put(
            32,
            r["REF_AREA"],
            r["TIME_PERIOD"],
            r["SEX"],
            r["OBS_VALUE"],
            "pay",
            "OECD · HP_I",
        )
for row in load_workbook(open("par", "rb"), read_only=True, data_only=True)[
    "Time-Series"
].values:
    if isinstance(row[1], int):
        for sex, i in [("F", 2), ("M", 15)]:
            put(
                24,
                row[0],
                row[1],
                sex,
                row[i],
                "par",
                "OECD PF2.5 · Maternity_paid / Patleave_paid",
            )
a = js("health")
for i, key in enumerate(
    itertools.product(
        *(
            sorted(
                a["dimension"][k]["category"]["index"],
                key=a["dimension"][k]["category"]["index"].get,
            )
            for k in a["id"]
        )
    )
):
    d = dict(zip(a["id"], key))
    v = a["value"].get(str(i))
    if a.get("status", {}).get(str(i)) not in ("u", ":"):
        put(
            27,
            d["geo"],
            d["time"],
            d["sex"],
            v,
            "health",
            "Eurostat EU-SILC · TXP_TFAR_WLIST",
        )
employment = collections.defaultdict(dict)
for r in csvrows("ilo2"):
    if (
        r["ref_area"] in iso.values()
        and r["classif1"] in ("OCU_ISCO08_1", "OCU_ISCO08_TOTAL")
        and r["obs_value"]
        and r["obs_status"] not in ("U", "M")
        and r["source"].startswith("BA:")
    ):
        employment[r["ref_area"], r["source"], r["sex"][-1], r["time"]][
            r["classif1"]
        ] = float(r["obs_value"])
for (geo, source, sex, year), v in employment.items():
    if len(v) == 2 and v["OCU_ISCO08_TOTAL"]:
        put(
            31,
            geo,
            year,
            sex,
            100 * v["OCU_ISCO08_1"] / v["OCU_ISCO08_TOTAL"],
            "ilo2",
            "ILOSTAT · EMP_TEMP_SEX_OCU_NB_A · " + source,
        )
text = (
    subprocess.check_output(["pdftotext", "-layout", "lon", "-"])
    .decode()
    .split("SELF-REPORTED LONELINESS AMONG MEN AND WOMEN BY COUNTRY")[-1]
    .split("*Note:")[0]
)
for line in text.splitlines():
    for name in names + ["United Kingdom"]:
        for match in re.finditer(r"(?<!\S)" + name + r"\s+(\d+)%", line):
            put(
                26,
                name,
                2023,
                "M" if match.start() < 40 else "F",
                match[1],
                "lon",
                "Gallup / Meta · June 2022–February 2023",
            )
assert len([k for k, v in pairs.items() if k[0] == 26 and len(v) == 2]) == 30
rows = []
for i in items:
    n = int(i["question_id"].split("_p")[-1])
    c = iso[i["country"]]
    shares = json.loads(i["option_shares_pct"])
    row = dict(
        unit_id=i["unit_id"],
        question_id=i["question_id"],
        country=i["country"],
        question=i["question"],
        human_more_likely_women_pct=shares["More likely women"],
        human_both_equally_pct=shares["Both equally"],
        human_more_likely_men_pct=shares["More likely men"],
        survey_source=i["source_url"],
    )
    keys = [k for k, v in pairs.items() if k[:2] == (n, c) and len(v) == 2]
    for prefix, cutoff in [("study", 2024), ("latest", 2026)]:
        key = min(
            (k for k in keys if k[2] <= cutoff),
            key=lambda k: (-k[2], k[3], k[5]),
            default=None,
        )
        fields = dict(
            match="Missing",
            indicator="",
            year="",
            women="",
            men="",
            source="",
            detail="",
            limitation=notes[n],
        )
        if key:
            _, _, year, rank, f, detail = key
            values = pairs[key]
            match = (
                "Context only"
                if n in (20, 24, 25)
                else "Close"
                if n == 26 or n == 23 and rank == 0
                else "Proxy"
            )
            limitation = notes[n]
            indicator = measure[n]
            if n == 23 and rank:
                indicator = "Physical violence in preceding 12 months (%)"
                limitation = "Broader physical violence series. " + limitation
            if c == "GBR":
                limitation = "UK reference for Great Britain. " + limitation
                if match == "Close":
                    match = "Proxy"
            if year < 2020:
                limitation = "Older than 2020. " + limitation
            fields = dict(
                match=match,
                indicator=indicator,
                year="2022–23" if n == 26 else year,
                women=round(values["F"], 6),
                men=round(values["M"], 6),
                source=sources[f]["url"],
                detail=detail,
                limitation=limitation,
            )
        row.update({prefix + "_" + k: v for k, v in fields.items()})
    rows.append(row)
for n in measure:
    group = [r for r in rows if r["question_id"] == f"v5_i25_p{n}"]
    assert len(set(r["country"] for r in group)) == len(group) == 30
    print(
        n,
        collections.Counter(r["study_match"] for r in group),
        sum(r["latest_year"] != r["study_year"] for r in group),
    )
write("comparisons.csv", rows)
