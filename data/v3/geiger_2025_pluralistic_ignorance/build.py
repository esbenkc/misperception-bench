"""Build data/v3/geiger_2025_pluralistic_ignorance.

Run from anywhere (standard library only):
    python3 -I data/v3/geiger_2025_pluralistic_ignorance/build.py
Stage 1 (only when the raw files are present): read data.csv, data.H1.csv and yougov.csv inside data_clean.zip and
Table 2 of the article (PMC HTML), write COUNTRY AGGREGATES to transcription/ (no respondent-level rows).
Stage 2 (always): checks and pairs.csv from transcription/.
"""
import csv, hashlib, html, io, os, re, zipfile

D = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(D, "..", "..", ".."))
RAW = os.path.join(REPO, "data", "raw", "v3", "geiger_2025_pluralistic_ignorance")
ZIP, PMC = os.path.join(RAW, "data_clean.zip"), os.path.join(RAW, "geiger2025_PMC13428961.html")
SHA = {ZIP: "d51cd898a827a19fe16a6f724b598ad5483a1a99395d1892e3577f68746e2fb0",
       PMC: "526e3c1b6e7f22fe2560b9e59e0773a13aa4108eff75259d4c10386a119c4e0d"}
T = os.path.join(D, "transcription")
CATS = ["main", "part", "attr", "trend", "know"]
COUNTRIES = {"Brazil": "BRA", "Canada": "CAN", "China": "CHN", "Germany": "DEU", "India": "IND", "Indonesia": "IDN",
             "Italy": "ITA", "Japan": "JPN", "Mexico": "MEX", "Poland": "POL", "Thailand": "THA"}
N_PAPER = {"Brazil": 331, "Canada": 329, "China": 333, "Germany": 329, "India": 330, "Indonesia": 330, "Italy": 328,
           "Japan": 354, "Mexico": 328, "Poland": 330, "Thailand": 331}   # article Table 2, column n


def write(path, head, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def wmedian(vals, wts):
    pairs = sorted(zip(vals, wts))
    half, acc = sum(wts) / 2.0, 0.0
    for v, w in pairs:
        acc += w
        if acc >= half:
            return v


def median(vals):
    s = sorted(vals); n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


def stage1():
    for p, s in SHA.items():
        assert hashlib.sha256(open(p, "rb").read()).hexdigest() == s, "raw file hash differs: " + p
    z = zipfile.ZipFile(ZIP)
    rd = lambda name: list(csv.DictReader(io.StringIO(z.read(name).decode("utf-8"))))
    data, h1, yg = rd("data.csv"), rd("data.H1.csv"), rd("yougov.csv")
    assert len(data) == 3653 and len(h1) == 3653 and len(yg) == 11
    # truth file as shipped
    write(os.path.join(T, "yougov_csv_from_zip.csv"), ["country", "n"] + ["ccb." + c for c in CATS] + ["ccb.believer"],
          [[r["country"], r["n"]] + [r["ccb." + c] for c in CATS] + [r["ccb.believer"]] for r in yg])
    # the true.ccb.* columns the authors merged into data.H1.csv must be constant per country
    tr = {}
    for r in h1:
        tr.setdefault(r["country"], set()).add(tuple(r["true.ccb." + c] for c in CATS))
    assert all(len(v) == 1 for v in tr.values())
    write(os.path.join(T, "true_ccb_columns_in_data_H1.csv"), ["country"] + ["true.ccb." + c for c in CATS],
          [[k] + list(next(iter(v))) for k, v in sorted(tr.items())])
    out, sums_off = [], 0
    for c in COUNTRIES:
        d = [r for r in data if r["country"] == c]
        w = [float(r["weights"]) for r in d]
        assert all(0.2 <= x <= 4.0001 for x in w)
        row = [c, len(d), f"{sum(w) ** 2 / sum(x * x for x in w):.1f}"]
        for cat in CATS + ["believer"]:
            v = [float(r["other.ccb." + cat]) for r in d]
            assert all(0 <= x <= 100 for x in v)
            row += [f"{sum(a * b for a, b in zip(v, w)) / sum(w):.2f}", f"{sum(v) / len(v):.2f}",
                    f"{wmedian(v, w):g}", f"{median(v):g}"]
        for r in d:
            if abs(sum(float(r["other.ccb." + cat]) for cat in CATS) - 100) > 0.5:
                sums_off += 1
        own = [r["own.ccb"] for r in d]
        # own.ccb is stored 0-4 or 1-5 depending on the export; report the weighted share per stored code
        codes = sorted(set(own))
        row += ["|".join(f"{k}:{100 * sum(x for x, o in zip(w, own) if o == k) / sum(w):.1f}" for k in codes)]
        out.append(row)
    head = ["country", "n", "n_eff_kish"] + [f"other_ccb_{cat}_{s}" for cat in CATS + ["believer"]
                                              for s in ("mean_w", "mean_unw", "median_w", "median_unw")] + ["own_ccb_weighted_share_by_code"]
    write(os.path.join(T, "country_aggregates.csv"), head, out)
    print(f"stage 1: {len(data)} respondents; respondents whose five perceived shares do not sum to 100 (+-0.5): {sums_off}")
    # second reading of the truth: Table 2 of the article as printed on PMC
    t = open(PMC, errors="ignore").read()
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S)
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
    i = t.find("Table 2. Sample and Population Statistics by Country")
    seg = t[i:t.find("Totals 3,653", i)]
    rows = []
    for c in COUNTRIES:
        m = re.search(re.escape(c) + r" (\d{3}) .*?" + r" ".join([r"(\d+) ±\d+\.\d+"] * 5), seg)
        rows.append([c] + list(m.groups()))
    write(os.path.join(T, "article_table2_yougov_columns.csv"), ["country", "n_sample"] + ["yougov_" + c for c in CATS], rows)


if os.path.exists(ZIP) and os.path.exists(PMC):
    stage1()
else:
    print("stage 1 skipped (raw files missing): using the committed transcription/")

agg = {r["country"]: r for r in read(os.path.join(T, "country_aggregates.csv"))}
yg = {r["country"]: r for r in read(os.path.join(T, "yougov_csv_from_zip.csv"))}
h1 = {r["country"]: r for r in read(os.path.join(T, "true_ccb_columns_in_data_H1.csv"))}
t2 = {r["country"]: r for r in read(os.path.join(T, "article_table2_yougov_columns.csv"))}
assert set(agg) == set(yg) == set(h1) == set(t2) == set(COUNTRIES)
dis = 0
for c in COUNTRIES:
    assert int(agg[c]["n"]) == N_PAPER[c] == int(t2[c]["n_sample"]), (c, agg[c]["n"])
    for cat in CATS:
        vals = {float(yg[c]["ccb." + cat]), float(h1[c]["true.ccb." + cat]), float(t2[c]["yougov_" + cat])}
        dis += len(vals) > 1
    s = sum(float(yg[c]["ccb." + cat]) for cat in CATS)
    assert 98 <= s <= 102, (c, s)
print(f"truth cells: 55 x 3 readings (yougov.csv, true.ccb.* in data.H1.csv, article Table 2); cells disagreeing: {dis}")
assert dis == 0

ITEM = {"main": ("perceived_share_cc_mainly_human", "The climate is changing, and human activity is mainly responsible."),
        "part": ("perceived_share_cc_partly_human", "The climate is changing, and human activity is partly responsible, together with other factors."),
        "attr": ("perceived_share_cc_not_human", "The climate is changing but human activity is not responsible at all."),
        "trend": ("perceived_share_cc_not_changing", "The climate is not changing."),
        "know": ("perceived_share_cc_dont_know", "Don't know.")}
ONLINE_ONLY = {"China", "India", "Indonesia", "Thailand"}   # article: YouGov sample represents the online adult population
COLS = ("source_id,wave,unit_type,unit_id,unit_name,item_id,h_value,h_stat,h_mean,h_median,h_n,pct_dk,"
        "t_value,t_flag,t_source,t_reference_year,truth_type,definition_match,definition_note,"
        "fieldwork_start,fieldwork_end,source_file,source_page_or_table,"
        "h_mean_unweighted,h_median_unweighted,t_n,n_eff_kish,sample_note").split(",")
rows = []
for c, iso in COUNTRIES.items():
    for cat in CATS:
        item_id, stmt = ITEM[cat]
        online = c in ONLINE_ONLY
        rows.append(dict(
            source_id="geiger_2025_pluralistic_ignorance", wave="study1_2022", unit_type="country", unit_id=iso,
            unit_name=c, item_id=item_id, h_value=agg[c][f"other_ccb_{cat}_mean_w"],
            h_stat="mean (weighted, dataset post-stratification weights)", h_mean=agg[c][f"other_ccb_{cat}_mean_w"],
            h_median=agg[c][f"other_ccb_{cat}_median_w"], h_n=agg[c]["n"], pct_dk="",
            t_value=yg[c]["ccb." + cat],
            t_flag="yougov_globalism_2020_online_population" if online else "yougov_globalism_2020",
            t_source="YouGov-Cambridge Globalism Survey 2020 (fieldwork 30 Jul to 24 Aug 2020), share of the "
                     f"country's adults choosing this statement, n = {yg[c]['n']}; as shipped by the authors in "
                     "yougov.csv and printed in the article's Table 2",
            t_reference_year="2020", truth_type="external_survey",
            definition_match="approximate" if online else "yes",
            definition_note=f"Belief question asks what percentage of the country's citizens would think '{stmt}' "
                            "(five statements summing to 100%); truth is the share choosing the same statement in "
                            "the YouGov Globalism 2020 survey, the benchmark the authors use. Truth predates the "
                            "belief survey by about two years (2020 vs 2022)."
                            + (" The YouGov sample for this country represents the ONLINE adult population only "
                               "(article, Study 1 materials)." if online else ""),
            fieldwork_start="2022-09-14", fieldwork_end="2022-10-13", source_file="data_clean.zip",
            source_page_or_table=f"data.csv column other.ccb.{cat} (H, by country, weights column 'weights'); "
                                 f"yougov.csv column ccb.{cat} (T); article Table 2",
            h_mean_unweighted=agg[c][f"other_ccb_{cat}_mean_unw"],
            h_median_unweighted=agg[c][f"other_ccb_{cat}_median_unw"], t_n=yg[c]["n"],
            n_eff_kish=agg[c]["n_eff_kish"],
            sample_note="NOT a probability sample: respondi online access panel, cross-quotas on age and sex, adult "
                        "citizens and residents; weights rake age x sex and own climate belief to the YouGov shares"))
rows.sort(key=lambda x: (x["item_id"], x["unit_id"]))
keys = [(x["unit_id"], x["item_id"]) for x in rows]
assert len(rows) == 55 and len(set(keys)) == 55
for x in rows:
    for col in ("h_value", "t_value", "h_mean_unweighted", "h_median"):
        assert 0 <= float(x[col]) <= 100
for iso in COUNTRIES.values():   # weighted means of the five shares add up to about 100 per country
    s = sum(float(x["h_value"]) for x in rows if x["unit_id"] == iso)
    assert 99 <= s <= 101, (iso, s)
with open(os.path.join(D, "pairs.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=COLS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print(f"VALIDATION: rows={len(rows)} units={len(set(x['unit_id'] for x in rows))} items={len(set(x['item_id'] for x in rows))}")
for it in sorted(set(x["item_id"] for x in rows)):
    hv = [float(x["h_value"]) for x in rows if x["item_id"] == it]
    tv = [float(x["t_value"]) for x in rows if x["item_id"] == it]
    du = max(abs(float(x["h_value"]) - float(x["h_mean_unweighted"])) for x in rows if x["item_id"] == it)
    print(f"  {it}: n={len(hv)} H {min(hv)}-{max(hv)} T {min(tv)}-{max(tv)} H<T in {sum(a < b for a, b in zip(hv, tv))}; "
          f"max |weighted - unweighted| H {du:.1f}")
gap = {c: float(yg[c]["ccb.believer"]) - float(agg[c]["other_ccb_believer_mean_w"]) for c in COUNTRIES}
print("  believer gap (YouGov main+part minus weighted mean perceived main+part), compare the article abstract "
      "(model estimates: Brazil 20.8, Indonesia 7.5): " + ", ".join(f"{c} {v:.1f}" for c, v in gap.items()))
