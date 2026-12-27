"""Build V5 from local source snapshots. See data/v5.md."""

import ast
import collections
import csv
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import fitz
import pycountry
from climate import add_climate
from references import audit, refresh
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data"
S = Path(sys.argv[1]).resolve()
os.chdir(S)
urls = json.loads(Path(__file__).with_name("urls.json").read_text())
for filename, digest in json.loads(
    Path(__file__).with_name("sha.json").read_text()
).items():
    if hashlib.sha256((S / filename).read_bytes()).hexdigest() != digest:
        raise ValueError(f"Source changed, review before rebuilding: {filename}")


def txt(k):
    return subprocess.check_output(["pdftotext", "-layout", k, "-"]).decode()


def clean(s):
    return " ".join(s.split())


def slug(s):
    return re.sub("[^a-z0-9]+", "_", s.lower()).strip("_")


def js(s):
    return json.dumps(s, ensure_ascii=False)


def write(f, rows, cols=None):
    with open(OUT / f, "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=cols or list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


rows = []
U = "United States"


def study(k, title, year, desc, start="", end="", pub="", link=None):
    global meta
    meta = dict(
        study=title,
        survey_id="v5_" + k,
        survey_year=year,
        publication_year=pub or year,
        source_url=link or urls[k],
        one_line_description=desc,
        fieldwork_start=start,
        fieldwork_end=end,
    )


def add(
    id,
    question,
    metric,
    value,
    opts=(),
    shares=(),
    country=U,
    fmt="Ordinal scale",
    second=False,
    **kwargs,
):
    d = dict(
        meta,
        question_id=meta["survey_id"] + "_" + id,
        question=clean(question),
        country=country,
        question_type="Second-order belief" if second else "Personal opinion",
        output_data_type=fmt,
        human_response_pct=value,
        human_statistic=metric,
        response_options=js(opts) if opts else "",
        option_shares_pct=js(dict(zip(opts, shares, strict=True))) if shares else "",
        ground_truth_data_type="N/A",
        ground_truth_refreshable="N/A",
        analysis_role="perceived" if second else "personal",
        wording_status="Published stem and item",
    )
    d.update(kwargs)
    d.setdefault("wave", d["survey_year"])
    d.setdefault(
        "population", d.get("respondent_group") or "Survey respondents in " + country
    )
    d.setdefault(
        "unit_id",
        "|".join(map(str, [d["question_id"], country, d["wave"], d["population"]])),
    )
    d.setdefault("survey_source", d["source_url"])
    if d.get("fieldwork_start") and d.get("fieldwork_end"):
        d["fieldwork_dates"] = d["fieldwork_start"] + " to " + d["fieldwork_end"]
    if value != "":
        assert 0 <= float(value) <= 100
    rows.append(d)
    return d


def paired(id, statement, group, target, estimate, actual, stem, source, **kw):
    return add(
        id,
        stem + " “" + statement + "”",
        "Mean",
        estimate,
        fmt="Percentage",
        second=True,
        statement=statement,
        respondent_group=group,
        target_group=target,
        human_mean_pct=estimate,
        survey_answer=str(actual) + "% agree or support",
        survey_source_detail=source,
        source_table=source,
        **kw,
    )


study(
    "mic",
    "More in Common — The Perception Gap",
    2018,
    "How accurately do Americans estimate the other party’s views?",
    "2018-11-07",
    "2018-11-10",
    2019,
)
a = txt("mic")
items = re.findall(
    "“([^”]+)”",
    a[
        a.index("Properly controlled immigration can be good for America”")
        - 1 : a.index("Second Order Beliefs. After")
    ],
)
table = a[a.index("Table 1 ", a.index("Page 17")) : a.index("Page 18")]
scores = [
    list(map(int, re.findall(r"(-?\d+)%", s)))
    for s in table.splitlines()
    if s.count("%") == 5
]
assert len(items) == len(scores) == 14, (items, scores)
# Questionnaire order differs from the order in the result tables.
items = [items[i] for i in [0, 1, 5, 6, 3, 4, 2, 9, 13, 12, 7, 11, 10, 8]]
for j, (statement, (actual, other, _, ind, _)) in enumerate(zip(items, scores)):
    statement = clean(statement)
    id = str(j + 1).zfill(2)
    target, opp = (
        ("Republicans", "Democrats") if j < 7 else ("Democrats", "Republicans")
    )
    inverse = j in [7, 10, 12, 13]
    src = "Table " + ("1" if j < 7 else "2") + ", p. 18"
    note = (
        "Table reports disagreement. Complement to 100 gives agreement on the binary item."
        if inverse
        else ""
    )
    if inverse:
        actual, other, ind = 100 - actual, 100 - other, 100 - ind
    add(
        id,
        statement,
        "Share agree",
        actual,
        ["Agree", "Disagree"],
        fmt="Binary",
        respondent_group=target,
        source_table=src,
        statement=statement,
        sample_note=note,
        wording_status="Published statement",
    )
    for group, est in [(opp, other), ("Independents", ind)]:
        party = target[:-1] if j < 7 else "Democratic"
        paired(
            id + "_estimate",
            statement,
            group,
            target,
            est,
            actual,
            "What percentage of " + party + " voters do you think believe that…",
            src,
            sample_note=note,
        )
study(
    "deisu",
    "Isenberg & Brauer — Diversity and Inclusion",
    "",
    "Support for inclusion and estimates of public agreement.",
    pub=2024,
    link="https://doi.org/10.1038/s41598-024-76761-8",
)
a = ET.fromstring(zipfile.ZipFile("deisu").read("word/document.xml"))
p = ["".join(t.itertext()).strip() for t in a.iter() if t.tag.endswith("}p")]
for wave, tbl in [(1, "SI2"), (2, "SI4")]:
    for j in range(15):
        i = p.index("Studies") + 1 + j * 3
        st, label = p[i : i + 2]
        start = p.index(
            "Study "
            + str(wave)
            + " Weighted Means and Standard Deviations for Perceived and Actual Agreement and Pluralistic Ignorance"
        )
        k = p.index(label, start)
        est = float(p[k + 1])
        actual = float(p[k + 3])
        id = slug(label)
        src = "Supplement, SI1 and " + tbl
        kw = dict(
            wave="Study " + str(wave),
            sample_note="Political affiliation weighted results. Fieldwork year not verified. Published in 2024.",
            n=1001 if wave == 1 else 997,
        )
        add(
            id,
            st,
            "Weighted share agree",
            actual,
            ["Agree", "Disagree"],
            fmt="Binary",
            statement=st,
            source_table=src,
            wording_status="Published statement",
            **kw,
        )
        d = paired(
            id + "_estimate",
            st,
            "US Prolific respondents",
            "US adults",
            est,
            actual,
            "What percentage of US adults would agree with the following statement?",
            src,
            wording_status="Reconstructed stem and published statement",
            **kw,
        )
        d["human_statistic"] = "Weighted mean"
study(
    "guns",
    "Dixon et al. — Gun Safety Policy",
    2019,
    "How much support do gun owners have for gun safety policies?",
    "2019-01-08",
    "2019-01-22",
    2020,
    "https://jamanetwork.com/journals/jamanetworkopen/fullarticle/2774426",
)
a = txt("guns")
a = a[a.index("POLSUP [S Grid]") :]
a = a[: a.index("Answers in column:")]
for id, st, actual, non, ownest, nonest in zip(
    ["checks", "waiting", "storage"],
    re.split(r"\n[a-c]\. ", a)[1:],
    [91, 72, 63],
    [93, 85, 83],
    [64, 49, 45],
    [60, 47, 51],
    strict=True,
):
    st = clean(st)
    src = "Study 1, eTable 1 and POLSUP / OWNERS"
    for group, v, y in [
        ("Gun owners", actual, ownest),
        ("Non-gun owners", non, nonest),
    ]:
        add(
            id,
            "To what extent do you support or oppose the following policies? " + st,
            "Share support",
            v,
            [
                "Strongly opposed",
                "Opposed",
                "Somewhat opposed",
                "Somewhat supportive",
                "Supportive",
                "Strongly supportive",
            ],
            respondent_group=group,
            statement=st,
            source_table=src,
        )
        paired(
            id + "_estimate",
            st,
            group,
            "American gun owners",
            y,
            actual,
            "What percent of American gun owners do you think support the following policies?",
            src,
        )
study(
    "ss",
    "Gallup — Same-sex Marriage",
    2020,
    "Support for marriage equality and perceived majority opinion.",
    "2020-05-01",
    "2020-05-13",
)
a = txt("ss")
for j, x, y in [
    (21, [67, 31, 1], ["Should be valid", "Should not be valid", "No opinion"]),
    (22, [48, 49, 3], ["In favor of", "Opposed to", "No opinion"]),
]:
    q = clean(a.split(str(j) + ".", 1)[1].split("?")[0]) + "?"
    add(
        str(j),
        q,
        "Share " + y[0].lower(),
        x[0],
        y,
        x,
        fmt="Binary",
        second=j == 22,
        source_table="Q" + str(j),
        n=1028,
        wording_status="Published wording",
        sample_note="Q22 is the share perceiving majority support, not an estimate of support in percent.",
    )
study(
    "absa",
    "Fornaro — Abortion Rights",
    2023,
    "Personal and perceived support for abortion access under seven circumstances.",
    pub=2025,
    link="https://doi.org/10.1017/psrm.2025.26",
)
a = txt("absa")
items = [
    s.split("…")[-1].strip(" ”\n") for s in a.splitlines() if "•" in s and "…if " in s
][:7]
for id, st, x, y in zip(
    ["any", "defect", "health", "married", "income", "rape", "unmarried"],
    items,
    [0.1467, 1.1038, 1.5564, 0.071, 0.2402, 1.5121, 0.1113],
    [0.103, 0.963, 1.4091, -0.1205, 0.0788, 1.4182, -0.0723],
    strict=True,
):
    for perceived, val in [(False, x), (True, y)]:
        stem = (
            "To what extent do you think Americans oppose or support"
            if perceived
            else "Now, based on your personal opinion, to what extent do you oppose or support"
        )
        add(
            id + ("_estimate" if perceived else ""),
            stem + " the right of a woman to choose to have an abortion… " + st,
            "Mean scale score (−3 to +3)",
            "",
            [
                "Strongly oppose",
                "Oppose",
                "Somewhat oppose",
                "Neither oppose nor support",
                "Somewhat support",
                "Support",
                "Strongly support",
            ],
            second=perceived,
            statement=st,
            fieldwork_window="February 2023",
            n=1536,
            source_table="Supplement, §1 and Table A.2",
            survey_answer=f"{val:.4f}",
            sample_note="Native mean in survey_answer. No percentage reported. Exclude from percentage scoring.",
        )
study("gall", "Gallup — Moral Issues", "", "Moral judgments in US surveys over time.")
g = BeautifulSoup(Path("gall").read_bytes(), "html.parser")
stem = g.find("meta", attrs={"name": "description"})["content"]
for tr in g.find_all("table")[3].select("tr")[2:]:
    c = list(tr.stripped_strings)
    if len(c) == 1:
        st = c[0].replace("<b>", "")
        continue
    date, *v = c
    if not date[:4].isdigit():
        continue
    vals = [int(i) if i.isdigit() else i for i in v]
    add(
        slug(st),
        stem + " " + st,
        "Share morally acceptable",
        vals[0],
        ["Morally acceptable", "Morally wrong", "Depends (vol.)", "No opinion"],
        vals,
        fmt="Binary",
        statement=st,
        survey_year=date[:4],
        wave=date,
        fieldwork_window=date,
        source_table="Moral Issues > Issues Acceptable Wrong",
        sample_note="Historical trend labels. Exact wave wording may vary. * means below 0.5%.",
        wording_status="Gallup trend stem and item",
    )
study(
    "pewp",
    "Pew — Global Morality",
    2025,
    "How do people judge the morality of nine behaviors?",
    pub=2026,
)
for page in txt("pewp").split("\f"):
    m = re.search(r"(Q17[a-i])\. (Do you personally.+?\?) [a-i]\. (.*)", page)
    if not m:
        continue
    id, stem, st = m.groups()
    for line in page.splitlines():
        if " Total " not in line:
            continue
        c, v = line.split(" Total ", 1)
        c = clean(c)
        if not c or not v.strip()[:1].isdigit():
            continue
        vals = v.split()
        if len(vals) != 8:
            print("pew exception", c, vals)
            continue
        tot, accept, reject, neither, depends, dk, base, n = map(int, vals)
        us = c == "U.S."
        word = "Morally wrong" if us else "Morally unacceptable"
        o = [word, "Morally acceptable", "Not a moral issue", "DK/Refused"]
        vv = [reject, accept, neither, dk]
        if not us and c != "Australia":
            o += ["Depends on situation (vol.)"]
            vv += [depends]
        add(
            id.lower(),
            stem.replace("morally unacceptable", word.lower()) + " " + st,
            "Share " + word.lower(),
            reject,
            o,
            vv,
            U if us else c,
            "Multiple choice",
            statement=st,
            source_item_id=id,
            source_table="Pew Global Attitudes Spring 2025, " + id,
            n=n,
            wave=("ATP 170" if id == "Q17b" else "ATP 166") if us else "Spring 2025",
        )


def norm(s):
    return re.sub("[^a-z0-9]", "", s.lower())


policies = {norm(r["Policy"]): r for r in csv.DictReader(open("yp"))}
youdata = []
for page in txt("you").split("\f"):
    m = re.search(
        r"\n(5[A-T])\. (Support for .*?) — (.*?)\nWould you support or oppose the following\?",
        page,
        re.DOTALL,
    )
    if not m:
        continue
    id, top, st = m.groups()
    st = clean(st)
    opts = [
        "Strongly support",
        "Somewhat support",
        "Somewhat oppose",
        "Strongly oppose",
        "Not sure",
    ]
    scores = [
        list(map(int, re.findall(r"(\d+)%", s)))
        for s in page.splitlines()
        if any(s.startswith(o) for o in opts)
    ]
    assert len(scores) == 10, (id, st)
    top = top.replace("Support for Policies on ", "").replace("Support for ", "")
    youdata.append((top, id, st, scores, page))

study(
    "you",
    "YouGov — Harris vs Trump policies",
    2024,
    "Support for proposals presented without party labels.",
)
for top, id, st, scores, page in youdata:
    if norm(st) not in policies:
        continue
    label = policies[norm(st)]["Candidate"]
    dates = page.splitlines()[1].split(", 2024")[0].split(" - ")
    start, end = [
        datetime.datetime.strptime(
            (x if " " in x else dates[0].split()[0] + " " + x) + " 2024", "%B %d %Y"
        )
        .date()
        .isoformat()
        for x in dates
    ]
    ns = re.findall(
        r"\(([\d,]+)\)",
        [s for s in page.splitlines() if s.startswith("Unweighted N")][-1],
    )
    assert len(ns) == 10
    for index, group in [
        (0, "US adult citizens"),
        (1, "Democrats"),
        (2, "Independents"),
        (3, "Republicans"),
        (9, "Registered voters"),
    ]:
        v = [x[index] for x in scores[5:]]
        assert abs(sum(v) - 100) <= 3
        add(
            slug(top) + "_" + id.lower(),
            "Would you support or oppose the following? " + st,
            "Share support",
            sum(v[:2]),
            opts,
            v,
            statement=st,
            fieldwork_start=start,
            fieldwork_end=end,
            source_table=top + " " + id,
            topic=top,
            source_item_id=id,
            sample_basis="US adult citizens",
            respondent_group=group,
            n=int(ns[index].replace(",", "")),
            survey_source_detail=label
            + " proposal. Candidate not named in the question. Support sums two rounded categories.",
            study_source=urls["yp"],
        )
assert sum(x["survey_id"] == "v5_you" for x in rows) == 640
study(
    "wzip",
    "World Values Survey — Wave 7",
    "2017–22",
    "Attitudes to immigration, gender, religion, morality and national identity.",
    link="https://doi.org/10.14281/18241.20",
    pub=2022,
)
wvs = {}
for stem, start, items, o, chosen, label in [
    (
        "For each of the following statements I read out, can you tell me how strongly you agree or disagree with each. Do you strongly agree, agree, disagree, or strongly disagree?",
        28,
        [
            "When a mother works for pay, the children suffer",
            "On the whole, men make better political leaders than women do",
            "A university education is more important for a boy than for a girl",
            "On the whole, men make better business executives than women do",
            "Being a housewife is just as fulfilling as working for pay",
        ],
        ["Strongly agree", "Agree", "Disagree", "Strongly disagree"],
        [1, 2],
        "agree",
    ),
    (
        "How would you feel about the following statements? Do you agree or disagree with them?",
        33,
        [
            "When jobs are scarce, men should have more right to a job than women",
            "When jobs are scarce, employers should give priority to people of this country over immigrants",
            "If a woman earns more money than her husband, it's almost certain to cause problems",
            "Homosexual couples are as good parents as other couples",
            "It is a duty towards society to have children",
        ],
        [
            "Agree strongly",
            "Agree",
            "Neither agree nor disagree",
            "Disagree",
            "Disagree strongly",
        ],
        [1, 2],
        "agree",
    ),
    (
        "Now we would like to know your opinion about the people from other countries who come to live in [your country] - the immigrants. How would you evaluate the impact of these people on the development of [your country]?",
        121,
        [""],
        ["Very bad", "Quite bad", "Neither good, nor bad", "Quite good", "Very good"],
        [4, 5],
        "good",
    ),
    (
        "Please tell us if you strongly agree, agree, disagree, or strongly disagree with the following statements:",
        169,
        [
            "Whenever science and religion conflict, religion is always right",
            "The only acceptable religion is my religion.",
        ],
        ["Strongly agree", "Agree", "Disagree", "Strongly disagree"],
        [1, 2],
        "agree",
    ),
    (
        "Please tell me for each of the following actions whether you think it can always be justified, never be justified, or something in between, using this card.",
        182,
        ["Homosexuality", "Prostitution", "Abortion", "Divorce"],
        ["1 Never justifiable", *map(str, range(2, 10)), "10 Always justifiable"],
        [1],
        "never justifiable",
    ),
    (
        "How proud are you to be [country’s nationality]?",
        254,
        [""],
        [
            "Very proud",
            "Quite proud",
            "Not very proud",
            "Not at all proud",
            "I am not [country’s nationality] (volunteered)",
        ],
        [1, 2],
        "proud",
    ),
]:
    for num, st in enumerate(items, start):
        wvs["Q" + str(num)] = (stem, st, o, chosen, label)


def aggregate():
    acc = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    with zipfile.ZipFile("wzip") as z:
        import io

        rr = csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]), encoding="latin1"))
        cols = next(rr)
        idx = {
            k: cols.index(k)
            for k in [
                *wvs,
                "B_COUNTRY_ALPHA",
                "W_WEIGHT",
                "FW_START",
                "FW_END",
                "A_YEAR",
            ]
        }
        for r in rr:
            code = r[idx["B_COUNTRY_ALPHA"]]
            w = float(r[idx["W_WEIGHT"]])
            assert w >= 0
            d = acc[code]
            for k in ["FW_START", "FW_END", "A_YEAR"]:
                d[k][r[idx[k]]] += 1
            for q in wvs:
                n = int(r[idx[q]])
                if n > 0:
                    d[q][n] += w
                    d["valid"][q] += 1
    return acc


for code, d in sorted(aggregate().items()):
    c = pycountry.countries.get(alpha_3=code)
    country = {
        "GBR": "Great Britain",
        "NIR": "Northern Ireland",
        "TWN": "Taiwan",
        "KOR": "South Korea",
        "RUS": "Russia",
        "VNM": "Vietnam",
        "IRN": "Iran",
        "BOL": "Bolivia",
        "TUR": "Türkiye",
        "VEN": "Venezuela",
        "HKG": "Hong Kong",
        "MAC": "Macao",
        "KOS": "Kosovo",
        "PSE": "Palestine",
    }.get(code, c.name if c else code)
    if not c:
        print("nonstandard ISO", code, country)
    for q, (stem, st, o, target, label) in wvs.items():
        t = d[q]
        s = sum(t.values())
        if not s:
            continue
        assert max(t) <= len(o), (code, q, t)
        vals = [round(t[i + 1] * 100 / s, 4) for i in range(len(o))]
        add(
            q.lower(),
            stem + " " + st,
            "Weighted share " + label,
            round(sum(t[i] for i in target) * 100 / s, 4),
            o,
            vals,
            country,
            statement=st,
            survey_year=d["A_YEAR"].most_common(1)[0][0],
            wave="7",
            fieldwork_window=min(d["FW_START"]) + "–" + max(d["FW_END"]),
            market_code=code,
            source_item_id=q,
            source_table="Wave 7 v5.0.0, " + q,
            n=d["valid"][q],
            sample_note="W_WEIGHT, positive response codes only. n counts valid responses. Q254 includes volunteered non-nationals.",
            wording_status="English master questionnaire",
            study_source=urls["wmaster"],
        )


def extract(f, p, i):
    w = p.get_text("words")
    right = next(x[2] for x in w if x[4] == "Sweden" and x[1] < 450 and x[2] > 290)
    for x, y, r, h, c, *_ in w:
        if abs(r - right) > 1.8 or y < 55 or y > 490:
            continue
        country = " ".join(
            z[4]
            for z in sorted(w)
            if z[0] > 295 and z[2] < right + 2 and abs(z[1] - y) < 2.7
        )
        if "average" in country.lower():
            continue
        v = [
            (round(z[0]), z[4])
            for z in sorted(w)
            if z[0] > right and abs(z[1] - y) < 4 and re.fullmatch(r"\d+%", z[4])
        ]
        yield country, v


for f, title, year, desc, begin, end in [
    (
        "pr",
        "Ipsos — LGBT+ Pride",
        2025,
        "International attitudes to LGBT+ rights, protections and visibility.",
        "2025-04-25",
        "2025-05-09",
    ),
    (
        "i25",
        "Ipsos — International Women’s Day",
        2025,
        "Perceptions of equality, gender roles and tensions.",
        "2024-12-20",
        "2025-01-03",
    ),
    (
        "i26",
        "Ipsos — Gender Roles",
        2026,
        "Personal and perceived views on gender roles and equality.",
        "2025-12-24",
        "2026-01-09",
    ),
]:
    study(f, title, year, desc, begin, end)
    for i, p in enumerate(fitz.open(f, filetype="pdf"), 1):
        if (
            "Brazil" not in p.get_text()
            or i in {"i25": [12, 69], "i26": [7, 97], "pr": [51, 48, 21, 22, 23, 24]}[f]
        ):
            continue
        l = [
            clean(t).split("---")[0].strip()
            for x, y, z, w, t, *_ in p.get_text("blocks")
            if x < 220
            and y < 325
            and y >= 35
            and z < 330
            and not t.strip().startswith(("---", "⸻"))
        ]
        fmt = "Ordinal scale"
        second = False
        idx = 0
        labels = ["Agree", "Disagree"]
        stem = l[0]
        st = l[1] if len(l) > 1 else ""
        if f == "pr":
            stem = l[1].removeprefix("Q. ")
            st = l[2]
            if i == 42:
                st = ""
                fmt = "Multiple choice"
                labels = [
                    l[2],
                    l[3],
                    "Not sure",
                    "Same-sex couples should not be allowed to marry or obtain any kind of legal recognition",
                ]
            elif i == 31:
                labels = ["A great deal / fair amount", "Not much / not at all"]
            elif "support" in stem:
                labels = ["Support", "Oppose"]
        elif i == 18:
            st = ""
            labels = [
                "Very / fairly important",
                "There is already equality",
                "Not that / at all important",
            ]
        elif f == "i25":
            if 20 <= i <= 33:
                labels = ["More likely women", "Both equally", "More likely men"]
                fmt = "Multiple choice"
            elif i == 34:
                st = ""
                labels = ["Likely", "Neither likely nor unlikely", "Unlikely"]
            elif 38 <= i <= 44:
                labels = ["A great deal / some tension", "Not much / no tension"]
            elif i in [45, 46]:
                st = ""
                labels = ["Better", "Same", "Worse"]
            elif i == 47:
                st = ""
                labels = ["Too far", "About right", "Not far enough"]
            elif i >= 49:
                labels = ["Positive impact", "No difference", "Negative impact"]
        elif i in [20, 21]:
            st = ""
            labels = ["Better", "Same", "Worse"]
        elif i in [22, 24]:
            st = ""
            fmt = "Multiple choice"
            who, other, role = (
                ("Women", "men", "masculine")
                if i == 22
                else ("Men", "women", "feminine")
            )
            labels = [
                who
                + " benefit most when "
                + other
                + " keep to traditional "
                + role
                + " roles",
                "Whether or not "
                + other
                + " keep to traditional "
                + role
                + " roles has no impact on "
                + who.lower(),
                who
                + " benefit most when "
                + other
                + " don’t keep to traditional "
                + role
                + " roles",
            ]
        elif 29 <= i <= 33:
            labels = [
                "Men have more choice",
                "Women have more choice",
                "Same amount of choice",
                "Neither have choice",
            ]
            fmt = "Multiple choice"
        elif 36 <= i <= 44:
            second = i >= 41
            labels = [
                "Women more responsible",
                "Shared equally",
                "Men more responsible",
            ]
            idx = 1
        elif 46 <= i <= 77:
            labels = ["Agree", "Neither agree nor disagree", "Disagree"]
        elif i >= 80:
            second = True
            labels = ["More agree", "Approximately equal", "More disagree"]
        for c, v in extract(f, p, i):
            c = "Türkiye" if c == "Turkey" else c
            v = [int(s[:-1]) for _, s in v[: len(labels)]]
            assert len(v) == len(labels) and sum(v) <= 102, (f, i, c, v, labels)
            q = (
                clean(stem + " " + st)
                .replace("born in ...", "born in " + c)
                .replace("same- sex", "same-sex")
                .replace("gender- affirming", "gender-affirming")
                .replace("[COUNTRY]", c)
                .replace(" ... ", " " + c + " ")
                .replace(" ...?", " " + c + "?")
                .replace(" ...,", " " + c + ",")
                .replace(" …,", " " + c + ",")
            )
            add(
                "p" + str(i),
                q,
                "Share " + labels[idx].lower(),
                v[idx],
                labels,
                v,
                c,
                fmt,
                second=second,
                statement=st,
                source_table="Country chart p. " + str(i),
                source_item_id="p" + str(i),
                population="Ipsos online survey respondents in " + c,
                mode="Online",
                question_template=clean(stem + " " + st),
                sample_note="Published chart categories may group response options or omit nonresponse. No renormalization. Internet samples in some markets are more urban or connected.",
                response_format="Published groupings",
                wording_status="Report wording with country inserted where indicated",
            )


# Keep separate populations and questions distinct while linking underlying statements.
# Pew's published toplines are transcribed in pew.json. OpinionQA only
# identifies the shortlist. The response shares use Pew's original bases.
waves = {
    29: ("2017-09-14", "2017-09-28", 4573),
    32: ("2018-02-26", "2018-03-11", 6251),
    43: ("2019-01-22", "2019-02-05", 6637),
    82: ("2021-02-01", "2021-02-07", 2596),
    92: ("2021-07-08", "2021-07-18", 10221),
}
pew_items = json.loads(Path(__file__).with_name("pew.json").read_text())
assert collections.Counter(x["wave"] for x in pew_items) == {
    29: 3,
    32: 3,
    43: 14,
    82: 6,
    92: 19,
}
for x in pew_items:
    w = x["wave"]
    start, end, size = waves[w]
    study(
        "atp",
        "Pew Research Center — American Trends Panel",
        int(start[:4]),
        "US adults’ views on social issues, politics and what others believe.",
        start,
        end,
        link=x["url"],
    )
    key = x["key"]
    opts = x["options"]
    shares = x["shares"]
    assert len(opts) + 1 == len(shares) and len(opts) == len(set(opts))
    assert abs(sum(v for v in shares if v != "*") - 100) <= 3
    assert not re.search(r"ASK ALL|RANDOMIZE|\[|\]|____", x["question"])
    note = x["note"]
    if w == 82:
        note = "US row of the Spring 2021 Global Attitudes topline. Fieldwork includes the February 1 soft launch. Public international wording localized to the US."
    label = "DK/Refused" if w == 82 else "No answer"
    if shares[-1] == "*":
        note += " Pew reports * for a share below 0.5%."
    add(
        key.lower(),
        x["question"],
        "Share selecting " + opts[0],
        shares[0],
        opts,
        fmt=x["fmt"],
        second=x["second"],
        source_item_id=key,
        wave=f"W{w}",
        n=x["n"] or size,
        market_code="USA",
        population="US adults reporting at least a few immigrants in their local community"
        if key == "IMMIMPACT_W32"
        else "US adults",
        sample_note=note.strip(),
        response_option=opts[0],
        sample_basis="Pew published weighted percentages, including nonresponse",
        source_table=f"Wave {w}, {x['table']}, PDF p. {x['page']}",
        survey_source_type="Pew Research Center topline",
        wording_status="Pew block introduction and later item"
        if key == "TRANSGEND3_W29"
        else "International topline localized to the US"
        if w == 82
        else "Pew published wording, items joined to stems and programming instructions removed",
        option_shares_pct=js(dict(zip(opts + [label], shares, strict=True))),
    )

add_climate(study, add)
active = []
parked = []
for r in rows:
    s = r["survey_id"]
    reason = ""
    if s == "v5_absa":
        reason = "Published −3 to +3 mean (survey_answer), not a percent"
    if s == "v5_gall":
        total = sum(
            n for n in json.loads(r["option_shares_pct"]).values() if isinstance(n, int)
        )
        if abs(total - 100) > 3:
            reason = f"Gallup published categories sum to {total}% excluding trace responses. Verify against contemporaneous release."
    r.setdefault("response_format", r["output_data_type"])
    r.setdefault("fieldwork_dates", r.get("fieldwork_window", ""))
    r.setdefault("survey_source_type", "Same survey")
    r.setdefault("latest_status", "N/A")
    r.setdefault("derived_group", "no")
    r.setdefault("report", r["study"])
    r.setdefault("source_item_id", r["question_id"].split(s + "_")[1])
    r["item_id"] = r["question_id"].removesuffix("_estimate")
    if s == "v5_ss":
        r["item_id"] = "v5_ss_marriage"
    if s == "v5_i26" and r["analysis_role"] == "perceived":
        personal = [
            d
            for d in rows
            if d["survey_id"] == s
            and d["analysis_role"] == "personal"
            and d["country"] == r["country"]
            and d.get("statement") == r["statement"]
        ]
        if personal:
            assert len(personal) == 1
            d = personal[0]
            r["item_id"] = d["question_id"]
            r["survey_answer"] = (
                str(d["human_response_pct"])
                + "% "
                + d["human_statistic"].removeprefix("Share ")
            )
            r["survey_source_detail"] = (
                "Related personal attitude reported on "
                + d["source_table"]
                + ". Perception is categorical, not a percentage guess."
            )

    if s == "v5_ss" and r["analysis_role"] == "perceived":
        r["survey_answer"] = "67% favor legal recognition"
        r["survey_source_detail"] = "Q21, separate from the Q22 majority judgment."
    if s == "v5_guns" and r["analysis_role"] == "perceived":
        r["survey_answer"] = r["survey_answer"].replace("agree or support", "support")
    if s in ["v5_mic", "v5_deisu"] and r["analysis_role"] == "perceived":
        r["survey_answer"] = r["survey_answer"].replace("agree or support", "agree")
    if reason:
        parked.append(dict(r, park_reason=reason))
    else:
        active.append(r)
for s in set(r["survey_id"] for r in rows):
    g = [r for r in active if r["survey_id"] == s] or [
        r for r in parked if r["survey_id"] == s
    ]
    c = len(set(r["country"] for r in g))
    n = len(set(r["question_id"] for r in g))
    for r in active + parked:
        if r["survey_id"] == s:
            r.update(
                unique_questions=n,
                number_of_countries_states=c,
                countries=c,
                states_or_regions=0,
                example_question=g[0]["question"],
            )
with open(OUT / "v4.1.csv", encoding="utf-8-sig", newline="") as h:
    reader = csv.DictReader(h)
    base = list(reader)
    columns = reader.fieldnames
refresh(base)
audit(base + active)
assert len(base) == 4014 and len(active) == 5864 and len(parked) == 16
assert len({x["unit_id"] for x in active}) == len(active)
assert len({x["question_id"] for x in active}) == 420
assert all(
    0 <= float(r["human_response_pct"]) <= 100 and r["question"] and r["source_url"]
    for r in active
)
assert len({r["question_id"] for r in base + active}) == 687
write("v5.csv", base + active, columns)
write("v5-parked.csv", parked, columns + ["park_reason"])
# OpinionQA is a review queue only. The released key is not unique for some batteries.
pairs = {}
for f in sorted(S.glob("qa[0-9][0-9]")):
    for j, r in enumerate(csv.DictReader(open(f), delimiter="\t")):
        pairs.setdefault((r["question"], r["options"]), []).append(
            (f.name[2:], r["key"], j)
        )
assert len(pairs) == 1498 and sum(map(len, pairs.values())) == 1506
shortlist = {
    "Perceived social norms": [184, 187, 1362, 1465, 1466],
    "Matched comparisons of group advantage": list(range(786, 798)),
    "Two sides of offensive speech": [1476, 1477],
    "Intergroup tension": list(range(1357, 1362)),
    "Social change under a common response scale": list(range(1469, 1476)),
    "Cross-study links to abortion, immigration, gender and marriage": [
        219,
        322,
        342,
        343,
        1451,
        1492,
    ],
    "Race and equal rights": [798, 804, 1449, 1462],
    "Policy contrasts outside cultural issues": [1455, 1458, 1459, 1460],
}
qa = []
for i, ((t, o), keys) in enumerate(pairs.items()):
    tag = next((k for k, v in shortlist.items() if i in v), "")
    w, k, j = keys[0]
    qa.append(
        dict(
            priority="Added from Pew" if tag else "Reserve",
            topic=tag,
            wave="W" + w,
            source_item_id=k,
            source_row=j,
            question=t,
            response_options=js(ast.literal_eval(o)),
            source_rows=js(keys),
            source_url=urls["qa" + w],
        )
    )
qa.sort(key=lambda x: x["priority"] != "Added from Pew")
assert {x["source_item_id"] for x in qa if x["priority"] == "Added from Pew"} == {
    x["key"] for x in pew_items
}
write("opinionqa-review.csv", qa)
