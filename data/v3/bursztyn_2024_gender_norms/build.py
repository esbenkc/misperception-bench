"""Build data/v3/bursztyn_2024_gender_norms.

Run from anywhere:
    uv run --with pdfplumber,pymupdf python -I data/v3/bursztyn_2024_gender_norms/build.py
Stage 1 (only when the raw PDF and both PDF libraries are present): re-read Appendix Tables A.3 and
A.14-A.25 with two independent parsers and rewrite transcription/.
Stage 2 (always): compare the two passes, run the printed-arithmetic check and write pairs.csv.
"""
import csv, os, re, sys, hashlib

D = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(D, "..", "..", ".."))
PDF = os.path.join(REPO, "data", "raw", "v3", "bursztyn_2024_gender_norms", "HowAreGenderNormsPerceived_Nov2024.pdf")
PDF_SHA = "c4af6b56a4a4ea4c57dbe5384613c9468045c975f1e25dc8ad51d7ef84881cca"
T = os.path.join(D, "transcription")
PAGES = range(75, 80)          # PDF pages 75-79 hold Tables A.14-A.25
TITLE = re.compile(r"Table A\.(\d+): ([A-Za-z ]+), (Basic Freedom|Affirmative Action)")
NUM = r"-?\d+\.\d"
ROW = re.compile(r"^([A-Z]{3}) GEI ?Tc\. ?([123]) (" + " ".join([NUM] * 8) + r")$")
HEAD = ["table", "region", "policy", "pdf_page", "iso3", "gei_tercile", "support_national", "support_men",
        "support_women", "belief_national", "belief_men", "belief_women", "mis_about_men", "mis_about_women"]


def parse_lines(pages):
    """pages: list of (page_no, [line strings]). Returns table rows."""
    rows, cur = [], None
    for pno, lines in pages:
        for line in lines:
            line = re.sub(r"\s+", " ", line).strip()
            m = TITLE.search(line)
            if m:
                cur = ("A." + m.group(1), m.group(2).strip(), m.group(3))
                continue
            m = ROW.match(line)
            if m and cur:
                rows.append(list(cur) + [pno, m.group(1), m.group(2)] + m.group(3).split(" "))
    return rows


def pass1_pdfplumber():
    import pdfplumber
    out = []
    with pdfplumber.open(PDF) as pdf:
        for p in PAGES:
            out.append((p, (pdf.pages[p - 1].extract_text() or "").splitlines()))
        a3 = (pdf.pages[65].extract_text() or "").splitlines()
    return parse_lines(out), a3


def pass2_pymupdf():
    """Independent parser: PyMuPDF word boxes, lines rebuilt from the y coordinate."""
    import pymupdf
    doc = pymupdf.open(PDF)

    def lines_of(pno):
        words = doc[pno - 1].get_text("words")
        by_y = {}
        for x0, y0, x1, y1, w, *_ in words:
            by_y.setdefault(round((y0 + y1) / 2 / 3), []).append((x0, w))
        return [" ".join(w for _, w in sorted(v)) for _, v in sorted(by_y.items())]
    return parse_lines([(p, lines_of(p)) for p in PAGES]), lines_of(66)


def parse_a3(lines):
    names = {}
    for line in lines:
        toks = re.sub(r"\s+", " ", line).strip().split(" ")
        idx = [i for i, t in enumerate(toks) if re.fullmatch(r"[A-Z]{3}", t)]
        if len(idx) != 3 or idx[0] != 0:
            continue
        for a, b in zip(idx, idx[1:] + [len(toks)]):
            names[toks[a]] = " ".join(toks[a + 1:b])
    return names


def write(path, head, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ---- stage 1 -------------------------------------------------------------------------------------
try:
    import pdfplumber, pymupdf  # noqa
    have = os.path.exists(PDF)
except ImportError:
    have = False
if have:
    assert hashlib.sha256(open(PDF, "rb").read()).hexdigest() == PDF_SHA, "raw PDF hash differs"
    r1, a3_1 = pass1_pdfplumber()
    r2, a3_2 = pass2_pymupdf()
    write(os.path.join(T, "tables_a14_a25_pass1_pdfplumber.csv"), HEAD, r1)
    write(os.path.join(T, "tables_a14_a25_pass2_pymupdf.csv"), HEAD, r2)
    n1, n2 = parse_a3(a3_1), parse_a3(a3_2)
    write(os.path.join(T, "table_a3_pass1_pdfplumber.csv"), ["iso3", "country_name"], sorted(n1.items()))
    write(os.path.join(T, "table_a3_pass2_pymupdf.csv"), ["iso3", "country_name"], sorted(n2.items()))
    print("stage 1: transcription/ rewritten from the raw PDF")
else:
    print("stage 1 skipped (raw PDF or pdfplumber/pymupdf missing): using the committed transcription/")

# ---- stage 2 -------------------------------------------------------------------------------------
p1 = read(os.path.join(T, "tables_a14_a25_pass1_pdfplumber.csv"))
p2 = read(os.path.join(T, "tables_a14_a25_pass2_pymupdf.csv"))
n1 = {r["iso3"]: r["country_name"] for r in read(os.path.join(T, "table_a3_pass1_pdfplumber.csv"))}
n2 = {r["iso3"]: r["country_name"] for r in read(os.path.join(T, "table_a3_pass2_pymupdf.csv"))}
print(f"pass1 rows {len(p1)}; pass2 rows {len(p2)}; Table A.3 names pass1 {len(n1)} pass2 {len(n2)}")
assert len(p1) == len(p2) == 120, (len(p1), len(p2))
k = lambda r: (r["table"], r["iso3"])
d1, d2 = {k(r): r for r in p1}, {k(r): r for r in p2}
assert len(d1) == 120 and set(d1) == set(d2)
dis = sum(1 for key in d1 for c in HEAD if d1[key][c] != d2[key][c])
print(f"cells compared {120 * len(HEAD)}; disagreeing between passes: {dis}")
assert dis == 0
assert n1 == n2 and len(n1) == 60, "Table A.3 passes differ"

VALID_ISO = set("ARG AUS BGD BOL BRA CAN CHE CHL CHN CMR COL CZE DEU DZA ECU EGY ESP ETH FRA GBR GHA GRC HRV HUN IDN "
                "IND IRN IRQ ISR ITA JOR JPN KAZ KEN KHM KOR LKA MAR MEX NGA NLD NOR PAK PER PHL POL PRT RUS SEN THA "
                "TUR TZA UGA UKR USA VEN VNM ZAF ZMB ZWE".split())
assert set(n1) == VALID_ISO
for pol in ("Basic Freedom", "Affirmative Action"):
    isos = [r["iso3"] for r in p1 if r["policy"] == pol]
    assert len(isos) == 60 and set(isos) == VALID_ISO, pol
# each policy sits in the even (Basic Freedom) / odd (Affirmative Action) table of a region pair
for r in p1:
    assert (int(r["table"][2:]) % 2 == 0) == (r["policy"] == "Basic Freedom"), r
terc = {}
for r in p1:
    terc.setdefault(r["iso3"], set()).add(r["gei_tercile"])
assert all(len(v) == 1 for v in terc.values()), "GEI tercile differs between the two tables of a country"

# printed-arithmetic check: Misperceptions (pp) = Belief about support - Support, per target sex
worst, viol = 0.0, []
for r in p1:
    for sex in ("men", "women"):
        diff = float(r[f"belief_{sex}"]) - float(r[f"support_{sex}"]) - float(r[f"mis_about_{sex}"])
        worst = max(worst, abs(diff))
        if abs(diff) > 0.1001:
            viol.append((r["table"], r["iso3"], sex, round(diff, 2)))
print(f"arithmetic check belief - support = misperception: 240 cells, max |residual| {worst:.2f}, "
      f"beyond rounding (>0.1): {len(viol)} {viol}")
# national support must lie between the men and women values
out_of_hull = [(r["table"], r["iso3"]) for r in p1
               if not min(float(r["support_men"]), float(r["support_women"])) - 0.05 <= float(r["support_national"])
               <= max(float(r["support_men"]), float(r["support_women"])) + 0.05]
print(f"national support outside [men, women]: {len(out_of_hull)} {out_of_hull}")
assert not out_of_hull

ITEM = {("Basic Freedom", "men"): "basic_freedom_perceived_support_men",
        ("Basic Freedom", "women"): "basic_freedom_perceived_support_women",
        ("Affirmative Action", "men"): "affirmative_action_perceived_support_men",
        ("Affirmative Action", "women"): "affirmative_action_perceived_support_women"}
STMT = {"Basic Freedom": "Women should have the freedom to work outside of the home.",
        "Affirmative Action": "The government and companies should give priority to women when hiring for leadership positions."}
COLS = ("source_id,wave,unit_type,unit_id,unit_name,item_id,h_value,h_stat,h_mean,h_median,h_n,pct_dk,"
        "t_value,t_flag,t_source,t_reference_year,truth_type,definition_match,definition_note,"
        "fieldwork_start,fieldwork_end,source_file,source_page_or_table,"
        "target_sex,misperception_pp_printed,h_national_composite,t_national,gei_tercile,sample_note").split(",")
rows = []
for r in p1:
    for sex in ("men", "women"):
        SEX = sex.upper()
        rows.append(dict(
            source_id="bursztyn_2024_gender_norms", wave="gwp_2020", unit_type="country", unit_id=r["iso3"],
            unit_name=n1[r["iso3"]], item_id=ITEM[(r["policy"], sex)],
            h_value=r[f"belief_{sex}"], h_stat="mean", h_mean=r[f"belief_{sex}"], h_median="", h_n="", pct_dk="",
            t_value=r[f"support_{sex}"], t_flag="appendix_table_same_survey_by_sex",
            t_source=f"Same survey: sampling-weighted share of {sex} in the country who agree with the statement "
                     f"(Appendix Table {r['table']}, column 'Support (%)' / {sex.capitalize()})",
            t_reference_year="2020-2021", truth_type="same_survey", definition_match="yes",
            definition_note=f"Belief question asks how many of 100 random {SEX} in the country will agree with "
                            f"'{STMT[r['policy']]}'; truth is the share of {sex} respondents in the same Gallup World "
                            "Poll 2020 module who agree. Respondents were randomised to an 'Actual' ('will say that "
                            "they agree') or a 'Truthful' ('will truly agree') wording of the belief question; the "
                            "paper does not say which version the appendix tables use (it reports the two give "
                            "strikingly similar answers, Fig. A.1-A.2). Each respondent got only one of the two "
                            "policy modules, so each row rests on about half of the country sample; per-country n "
                            "is not printed.",
            fieldwork_start="2020-09", fieldwork_end="2021-02",
            source_file="HowAreGenderNormsPerceived_Nov2024.pdf",
            source_page_or_table=f"Appendix Table {r['table']} ({r['region']}, {r['policy']}), PDF p.{r['pdf_page']}; "
                                 "names from Table A.3, PDF p.66",
            target_sex=sex, misperception_pp_printed=r[f"mis_about_{sex}"],
            h_national_composite=r["belief_national"], t_national=r["support_national"],
            gei_tercile=r["gei_tercile"],
            sample_note="Gallup World Poll 2020, probability sample, nationally representative of residents 15+ "
                        "(telephone; face to face in India and Pakistan)"))
rows.sort(key=lambda x: (x["item_id"], x["unit_id"]))
keys = [(x["unit_id"], x["item_id"]) for x in rows]
assert len(rows) == 240 and len(set(keys)) == 240
for x in rows:
    for c in ("h_value", "t_value", "h_national_composite", "t_national"):
        assert 0 <= float(x[c]) <= 100, (x["unit_id"], c)
with open(os.path.join(D, "pairs.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=COLS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print(f"VALIDATION: rows={len(rows)} units={len(set(x['unit_id'] for x in rows))} items={len(set(x['item_id'] for x in rows))}")
for it in sorted(set(x["item_id"] for x in rows)):
    hv = [float(x["h_value"]) for x in rows if x["item_id"] == it]
    tv = [float(x["t_value"]) for x in rows if x["item_id"] == it]
    print(f"  {it}: n={len(hv)} H {min(hv)}-{max(hv)} T {min(tv)}-{max(tv)} H<T in {sum(h < t for h, t in zip(hv, tv))}; "
          f"T=100.0 in {sum(t == 100 for t in tv)}")
