"""Apply V5 reference updates without replacing any study-period result."""

from collections import Counter

HK = "https://www.dh.gov.hk/datagovhk/ncdd/Inpatient%20Discharges%20and%20Deaths%20in%20Hospitals%20and%20Registered%20Deaths%20by%20Disease%20Group,%202012%20to%202025%20(EN).csv"
HKS = "https://www.accessinfo.hk/request/suicide_numbers_in_hong_kong_202_203/response/5059/attach/3/Number%20of%20registered%20deaths%20due%20to%20intentional%20self%20harm%20ICD%2010%20X60%20X84%202004%20to%202025.xlsx?cookie_passthrough=1"
EUROSTAT = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
LF = "?geo=IE&time=2025&sex=T&lang=en&age=Y15-64&c_birth=FOR"


def refresh(rows):
    # Answer, year, source, notes, source type, direct match.
    updates = {
        "eb104_sd20a1_euro_area_20_members": (
            "False",
            2026,
            "https://www.ecb.europa.eu/press/pr/date/2026/html/ecb.pr260101~c830245e42.en.html",
            "Bulgaria joined on 1 January 2026, bringing the count to 21. The answer during 2025 fieldwork remains True.",
            "Official statistics",
            True,
        ),
        "gm_q1_largest_refugee_share_country": (
            "Lebanon",
            2025,
            "https://www.unhcr.org/docs/default/2025-11/mid-year-trends-report-2025.pdf#page=2",
            "UNHCR mid-2025. Lebanon hosted one refugee per eight inhabitants, the largest proportion among the options.",
            "Official statistics",
            True,
        ),
        "eib_q4_top3_emitters": (
            "China, the United States and India",
            2025,
            "https://joint-research-centre.ec.europa.eu/jrc-news-and-updates/six-16-major-emitters-reduced-their-emissions-2025-2026-09-07_en",
            "EDGAR 2025 greenhouse gas emissions by country. This separate comparison does not change the 2023 key.",
            "Official statistics",
            True,
        ),
        "left_handed": (
            13,
            2023,
            "https://yougov.com/en-us/daily-results/20230224-7a4f8-1",
            "YouGov, 24 February 2023, 7,008 US adults. Ambidextrous is separate.",
            "Survey estimate",
            True,
        ),
        "at_least_one_child": (
            69,
            2023,
            "https://news.gallup.com/file/poll/511247/2023_06_01%20and%2007_03%20%28Ideal%20Family%20Size%29.pdf#page=3",
            "Gallup June–July 2023, national adults. Combined Q31–33 summary, Have children. No restriction to co-resident minors.",
            "Survey estimate",
            True,
        ),
        "employment_rate_born_abroad": (
            77.8,
            2025,
            EUROSTAT + "lfsa_ergacob" + LF,
            "Eurostat Labour Force Survey, annual, Ireland, ages 15–64, both sexes, foreign-born. Includes Northern Ireland births as in the ESRI employment benchmark.",
            "Official statistics",
            False,
        ),
        "tertiary_education_born_abroad": (
            61.6,
            2025,
            EUROSTAT + "edat_lfs_9912" + LF + "&isced11=ED5-8",
            "Eurostat, ages 15–64 in Irish private households, foreign-born including Northern Ireland, both sexes. ISCED 5–8 includes short-cycle tertiary qualifications.",
            "Official statistics",
            False,
        ),
    }
    hk = {
        "deaths_cancer": (15368, "Malignant neoplasms C00–C97"),
        "deaths_cardiovascular": (10119, "Circulatory diseases I00–I99"),
        "deaths_neurological": (
            476 + 1434,
            "Nervous system diseases G00–G99 plus dementia F00–F03. Approximate grouping",
        ),
        "deaths_hiv_sti": (
            11 + 1,
            "HIV B20–B24 and sexually transmitted infections A50–A64",
        ),
        "deaths_suicide": (
            1040,
            "Intentional self-harm X60–X84, sum of twelve registration months",
        ),
    }
    for key, (count, definition) in hk.items():
        suicide = key == "deaths_suicide"
        note = f"Hong Kong Department of Health, 2025 registered deaths. {definition}. {count:,} of 51,750 registered deaths."
        if suicide:
            note += " Denominator from " + HK
        updates[key] = (
            round(100 * count / 51750, 4),
            2025,
            HKS if suicide else HK,
            note,
            "Derived from official statistics",
            key != "deaths_neurological",
        )
    muslim = {
        "Indonesia": (
            87.15,
            2025,
            "https://mmc2.kalteng.go.id/berita/read/50051/dirjen-dukcapil-kemendagri-ungkap-jumlah-penduduk-ri-sebanyak-288-juta-jiwa-per-akhir-2025",
            "Dukcapil population register at 31 December 2025. Registered religion may differ from self-identification.",
            "Official statistics",
            False,
        ),
        "United States": (
            1.6,
            2026,
            "https://www.pewresearch.org/religion/2026/09/03/25-years-after-9-11-a-portrait-of-muslim-americans/",
            "Pew estimates 5.5 million Muslims of all ages. Divided by 342,294,771 US residents as of July 1, 2026 and rounded to one decimal percent. Denominator https://www.census.gov/quickfacts/fact/table/US/PST045226",
            "Research estimate",
            False,
        ),
        "New Zealand": (
            1.5,
            2023,
            "https://www.stats.govt.nz/information-releases/2023-census-population-dwelling-and-housing-highlights/",
            "2023 Census, 75,138 people affiliated with Islam. Published in 2024. More recent than the 2020 benchmark but predates Ipsos fieldwork.",
            "Official statistics",
            True,
        ),
    }
    hits = Counter()
    for r in rows:
        k = r["question_id"]
        if k == "muslim_share" and r["country"] in muslim:
            entry = muslim[r["country"]]
        elif k in updates and (k not in hk or r["country"] == "Hong Kong SAR China"):
            entry = updates[k]
        else:
            continue
        assert not r["latest_answer"] and not r["latest_pct"]
        value, year, source, notes, kind, direct = entry
        r["latest_answer" if isinstance(value, str) else "latest_pct"] = value
        r.update(
            latest_source=source,
            latest_notes=notes,
            latest_year=year,
            latest_source_type=kind,
            latest_status="direct" if direct else "approximate",
            latest_match="yes" if direct else "approximate",
        )
        hits[k] += 1
    assert hits.pop("muslim_share") == len(muslim)
    assert hits == {
        k: {
            "eb104_sd20a1_euro_area_20_members": 37,
            "gm_q1_largest_refugee_share_country": 7,
            "eib_q4_top3_emitters": 35,
        }.get(k, 1)
        for k in updates
    }


def audit(rows):
    for r in rows:
        assert str(r.get("human_response_pct", "")).strip() and r.get("source_url"), r[
            "question_id"
        ]
        kind = r["question_type"]
        if kind in ("Statistical belief", "Factual knowledge"):
            assert (
                r.get("fieldwork_answer") or str(r.get("fieldwork_pct", "")).strip()
            ) and r.get("fieldwork_source"), r["question_id"]
        if kind == "Second-order belief":
            if r.get("survey_answer"):
                assert r.get("survey_source"), r["question_id"]
            elif r["survey_id"] == "v5_atp":
                r["survey_source_detail"] = (
                    "No matching direct measure in the cited Pew topline. Report perception shares only."
                )
            elif r["question_id"] == "v5_i26_p95" and r["country"] == "India":
                r["survey_source_detail"] = (
                    "Ipsos p. 75 states the corresponding personal question was not asked in India."
                )
            else:
                raise ValueError(r["question_id"])
