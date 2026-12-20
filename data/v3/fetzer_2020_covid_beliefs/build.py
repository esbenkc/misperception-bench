"""Build data/v3/fetzer_2020_covid_beliefs.

Run from anywhere:
    uv run --with pandas python -I data/v3/fetzer_2020_covid_beliefs/build.py
Stage 1 (only when the raw microdata and pandas are present): compute COUNTRY AGGREGATES from the .dta and write
transcription/country_aggregates.csv. No respondent-level value leaves data/raw/ (gitignored).
Stage 2 (always): checks and pairs.csv from transcription/country_aggregates.csv.
"""
import csv, hashlib, os, re

D = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(D, "..", "..", ".."))
DTA = os.path.join(REPO, "data", "raw", "v3", "fetzer_2020_covid_beliefs", "GlobalBehaviorsPerceptions_Data_Aug12_2021.dta")
DTA_SHA = "19b0bf01662c86e9b1d1f0ce2ad5feded80f8798d2354127d10685c817876159"
AGG = os.path.join(D, "transcription", "country_aggregates.csv")
MIN_N = 200   # minimum respondents per country (unweighted count); stated in README
TOPICS = ["social", "handshake", "stores", "curfew"]
AHEAD = (["iso2", "country_name_in_file", "n", "n_with_weight", "n_eff_kish", "max_weight_share_pct", "date_min", "date_max"]
         + [f"{p}_{t}_{s}" for t in TOPICS for p, s in (("fob", "pct_yes_unw"), ("fob", "pct_yes_w"), ("sob", "mean_unw"),
                                                         ("sob", "median_unw"), ("sob", "mean_w"))])


def stage1():
    import pandas as pd
    assert hashlib.sha256(open(DTA, "rb").read()).hexdigest() == DTA_SHA, "raw .dta hash differs"
    cols = ["CountryofLiving", "iso2c", "date", "weight"] + [f"{p}_{t}" for t in TOPICS for p in ("fob", "sob")]
    df = pd.read_stata(DTA, columns=cols, convert_categoricals=False)
    assert len(df) == 111225
    for t in TOPICS:
        assert set(df[f"fob_{t}"].unique()) <= {0, 1} and df[f"sob_{t}"].between(0, 100).all()
        assert df[f"fob_{t}"].notna().all() and df[f"sob_{t}"].notna().all()
    big = df.groupby("iso2c").filter(lambda d: len(d) >= MIN_N)
    assert big.groupby("iso2c")["CountryofLiving"].nunique().max() == 1   # one name per kept country code
    out = []
    for iso2, d in sorted(df.groupby("iso2c"), key=lambda kv: kv[0]):
        if len(d) < MIN_N:
            continue
        dw = d[d["weight"].notna()]
        w = dw["weight"].astype("float64")
        row = [iso2, d["CountryofLiving"].iloc[0], len(d), len(dw), f"{w.sum() ** 2 / (w ** 2).sum():.1f}",
               f"{100 * w.max() / w.sum():.1f}", str(d["date"].min().date()), str(d["date"].max().date())]
        for t in TOPICS:
            fob, sob = d[f"fob_{t}"].astype("float64"), d[f"sob_{t}"].astype("float64")
            row += [f"{100 * fob.mean():.2f}", f"{100 * (dw[f'fob_{t}'] * w).sum() / w.sum():.2f}",
                    f"{sob.mean():.2f}", f"{sob.median():.1f}", f"{(dw[f'sob_{t}'] * w).sum() / w.sum():.2f}"]
        out.append(row)
    with open(AGG, "w", newline="", encoding="utf-8") as f:
        w_ = csv.writer(f, lineterminator="\n")
        w_.writerow(AHEAD)
        w_.writerows(out)
    print(f"stage 1: {len(df)} respondents, {df['iso2c'].nunique()} country codes, {len(out)} with n >= {MIN_N}; "
          f"interview dates {df['date'].min().date()} to {df['date'].max().date()}; aggregates written")


try:
    import pandas  # noqa
    have = os.path.exists(DTA)
except ImportError:
    have = False
if have:
    stage1()
else:
    print("stage 1 skipped (raw .dta or pandas missing): using the committed transcription/country_aggregates.csv")

with open(AGG, newline="", encoding="utf-8") as f:
    agg = list(csv.DictReader(f))
ISO3 = {"AL": "ALB", "AR": "ARG", "AT": "AUT", "AU": "AUS", "BE": "BEL", "BG": "BGR", "BR": "BRA", "BY": "BLR",
        "CA": "CAN", "CH": "CHE", "CL": "CHL", "CN": "CHN", "CO": "COL", "CZ": "CZE", "DE": "DEU", "DK": "DNK",
        "DO": "DOM", "EC": "ECU", "ES": "ESP", "FI": "FIN", "FR": "FRA", "GB": "GBR", "GR": "GRC", "HU": "HUN",
        "ID": "IDN", "IE": "IRL", "IL": "ISR", "IN": "IND", "IT": "ITA", "JP": "JPN", "KE": "KEN", "KR": "KOR",
        "LV": "LVA", "MA": "MAR", "MX": "MEX", "MY": "MYS", "NG": "NGA", "NL": "NLD", "NO": "NOR", "NZ": "NZL",
        "PE": "PER", "PH": "PHL", "PL": "POL", "PT": "PRT", "QA": "QAT", "RO": "ROU", "RU": "RUS", "SE": "SWE",
        "SG": "SGP", "SK": "SVK", "TH": "THA", "TR": "TUR", "UA": "UKR", "US": "USA", "UY": "URY", "VE": "VEN",
        "VN": "VNM", "ZA": "ZAF"}
assert len(agg) == 58 and len({r["iso2"] for r in agg}) == 58 and all(r["iso2"] in ISO3 for r in agg), \
    [r["iso2"] for r in agg if r["iso2"] not in ISO3]
assert all(int(r["n"]) >= MIN_N for r in agg)
assert min(r["date_min"] for r in agg) >= "2020-03-20" and max(r["date_max"] for r in agg) <= "2020-04-07"

Q = {"social": ("How many of 100 people in your country do you think believe that participation at social gatherings "
                "should be cancelled because of the coronavirus right now?",
                "cancel social gatherings"),
     "handshake": ("How many of 100 people in your country do you think believe that one should not shake other "
                   "people's hands because of the coronavirus right now?", "no handshakes"),
     "stores": ("How many of 100 people in your country do you think believe that all shops in your country other "
                "than particularly important ones, such as supermarkets, pharmacies, post offices, and gas stations, "
                "should be closed because of the coronavirus right now?", "close non-essential shops"),
     "curfew": ("How many of 100 people in your country do you think believe there should be a general curfew in "
                "your country (with the exception of grocery shopping, necessary family trips, and the commute to "
                "work) because of the coronavirus right now?", "general curfew")}
COLS = ("source_id,wave,unit_type,unit_id,unit_name,item_id,h_value,h_stat,h_mean,h_median,h_n,pct_dk,"
        "t_value,t_flag,t_source,t_reference_year,truth_type,definition_match,definition_note,"
        "fieldwork_start,fieldwork_end,source_file,source_page_or_table,"
        "h_mean_weighted,t_value_weighted,n_with_weight,n_eff_kish,max_weight_share_pct,sample_note").split(",")
rows = []
for r in agg:
    for t in TOPICS:
        rows.append(dict(
            source_id="fetzer_2020_covid_beliefs", wave="global_survey_2020_03_04", unit_type="country",
            unit_id=ISO3[r["iso2"]], unit_name=r["country_name_in_file"], item_id=f"covid_{t}_perceived_share",
            h_value=r[f"sob_{t}_mean_unw"], h_stat="mean (unweighted)", h_mean=r[f"sob_{t}_mean_unw"],
            h_median=r[f"sob_{t}_median_unw"], h_n=r["n"], pct_dk="", t_value=r[f"fob_{t}_pct_yes_unw"],
            t_flag="same_sample_unweighted_snowball",
            t_source=f"Same survey: unweighted percent of the country's respondents answering Yes to fob_{t} "
                     "(computed from the open microdata; the authors' weighted variant is in t_value_weighted)",
            t_reference_year="2020", truth_type="same_survey", definition_match="approximate",
            definition_note=f"Belief question asks how many of 100 people in the respondent's country believe the "
                            f"statement ({Q[t][1]}); truth is the Yes share on the matching own-view question among "
                            "the same country's respondents. The sample is an online snowball (convenience) sample, "
                            "not representative, so the truth is the sample share and only approximates the "
                            "country's population share. Unweighted figures are the main values because the "
                            "dataset weights are extreme in many countries (see n_eff_kish and "
                            "max_weight_share_pct); weighted figures are in h_mean_weighted and t_value_weighted. "
                            "The slider started at 0 and every respondent has a value, so there is no DK share.",
            fieldwork_start=r["date_min"], fieldwork_end=r["date_max"],
            source_file="GlobalBehaviorsPerceptions_Data_Aug12_2021.dta",
            source_page_or_table=f"variables sob_{t} (H) and fob_{t} (T), grouped by iso2c; weight variable 'weight'; "
                                 "wording from SurveyMaterials.docx sections 3-4 and DataDocumentation.pdf 1.4-1.5",
            h_mean_weighted=r[f"sob_{t}_mean_w"], t_value_weighted=r[f"fob_{t}_pct_yes_w"],
            n_with_weight=r["n_with_weight"], n_eff_kish=r["n_eff_kish"],
            max_weight_share_pct=r["max_weight_share_pct"],
            sample_note="NOT representative: online snowball sample recruited through social media and press, "
                        "20 Mar to 7 Apr 2020; dataset weights adjust age-gender, education and income only"))
rows.sort(key=lambda x: (x["item_id"], x["unit_id"]))
keys = [(x["unit_id"], x["item_id"]) for x in rows]
assert len(rows) == 232 and len(set(keys)) == 232
for x in rows:
    for c in ("h_value", "t_value", "h_mean_weighted", "t_value_weighted", "h_median"):
        assert 0 <= float(x[c]) <= 100, (x["unit_id"], c)
    assert re.fullmatch(r"[A-Z]{3}", x["unit_id"])
with open(os.path.join(D, "pairs.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=COLS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print(f"VALIDATION: rows={len(rows)} units={len(set(x['unit_id'] for x in rows))} items={len(set(x['item_id'] for x in rows))}; "
      f"n per country {min(int(r['n']) for r in agg)}-{max(int(r['n']) for r in agg)}")
for it in sorted(set(x["item_id"] for x in rows)):
    hv = [float(x["h_value"]) for x in rows if x["item_id"] == it]
    tv = [float(x["t_value"]) for x in rows if x["item_id"] == it]
    dw = max(abs(float(x["h_value"]) - float(x["h_mean_weighted"])) for x in rows if x["item_id"] == it)
    tw = max(abs(float(x["t_value"]) - float(x["t_value_weighted"])) for x in rows if x["item_id"] == it)
    print(f"  {it}: n={len(hv)} H {min(hv)}-{max(hv)} T {min(tv)}-{max(tv)} H<T in {sum(a < b for a, b in zip(hv, tv))}; "
          f"max |unweighted - weighted| H {dw:.1f} T {tw:.1f}")
ne = sorted(float(r["n_eff_kish"]) for r in agg)
print(f"  Kish effective n under the dataset weights: min {ne[0]}, median {ne[len(ne) // 2]}, below 30 in {sum(v < 30 for v in ne)} of 58 countries")
