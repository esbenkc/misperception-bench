"""dechezlepretre_climate_knowledge (v3): NO pairs are built here.

The source is already in the repo's v1 categorical track (data/categorical/pairs_categorical_v1.csv,
source_id climate_attitudes_nber30265, 14 items x 20 countries = 280 rows). Building it again would
double count. This script only writes a cross-version check:

  transcription/cccep_fig5_textlayer.csv   Figure 5 of CCCEP WP 384 (Dec 2022 version, PDF page 18),
                                           12 statements x 22 columns, one text-layer pass (pdfplumber)
  transcription/cccep_fig5_vs_v1.csv       the same cells against the v1 rows (NBER July 2024, Figure 6)

Run: uv run --with pdfplumber python -I data/v3/dechezlepretre_climate_knowledge/build.py
Reads data/raw/v3/dechezlepretre_climate_knowledge/cccep_wp384.pdf (gitignored; URL and sha256 in sources.csv)
and data/categorical/pairs_categorical_v1.csv (read only).
"""
import csv, hashlib, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RAW = os.path.join(ROOT, "data", "raw", "v3", "dechezlepretre_climate_knowledge")
PDF = os.path.join(RAW, "cccep_wp384.pdf")
PDF_SHA = "a44b108c54aaa47fd78fe644d657963ce102bb6e885767f88f18d2657adc0f1e"
V1 = os.path.join(ROOT, "data", "categorical", "pairs_categorical_v1.csv")
PAGE = 18
# Column order of the heat map, read from the (interleaved) header line of the text layer; same order as
# Figure 6 of the NBER version in scripts/build_categorical.py. Not checked against a rendered page image.
COLS = ["HIGH_INCOME_AVG", "AUS", "CAN", "DNK", "FRA", "DEU", "ITA", "JPN", "POL", "KOR", "ESP", "GBR", "USA",
        "MIDDLE_INCOME_AVG", "BRA", "CHN", "IND", "IDN", "MEX", "ZAF", "TUR", "UKR"]
# Figure 5 row label (text layer) -> v1 item_id. Figure 5 has 12 rows; v1 has 14 (adds hydrogen, particulates).
ROWS = [
    ("CC exists, is anthropogenic", "clim_cc_real_anthropogenic"),
    ("Cutting emissions by half insufficient to stop global warming", "clim_halving_insufficient"),
    ("GHG footprint of beef/meat is higher than chicken or pasta", "clim_rank_food_beef_highest"),
    ("GHG footprint of nuclear is lower than gas or coal", "clim_rank_power_nuclear_lowest"),
    ("GHG footprint of plane is higher than car or train/bus", "clim_rank_transport_plane_highest"),
    ("Total emissions of China are higher than other regions", "clim_rank_region_total_china_highest"),
    ("Per capita emissions of the US are higher than other regions", "clim_rank_region_percapita_us_highest"),
    ("CO is a greenhouse gas", "clim_gas_co2_ghg"),
    ("Methane is a greenhouse gas", "clim_gas_methane_ghg"),
    ("Severe droughts and heatwaves are likely", "clim_droughts_likely"),
    ("Sea-level rise is likely", "clim_sea_level_likely"),
    ("More frequent volcanic eruptions are unlikely", "clim_volcanic_unlikely"),
]


def main():
    if not os.path.exists(PDF):
        sys.exit("raw PDF missing: " + PDF)
    sha = hashlib.sha256(open(PDF, "rb").read()).hexdigest()
    assert sha == PDF_SHA, "cccep_wp384.pdf sha256 changed: " + sha
    import pdfplumber
    with pdfplumber.open(PDF) as pdf:
        text = pdf.pages[PAGE - 1].extract_text()
    assert "Figure 5: Knowledge about climate change across countries" in text
    cells = []
    for label, item in ROWS:
        m = [l for l in text.split("\n") if l.startswith(label + " ")]
        assert len(m) == 1, (label, m)
        vals = m[0][len(label):].split()
        assert len(vals) == len(COLS) and all(re.fullmatch(r"\d{1,3}", v) for v in vals), (label, vals)
        for c, v in zip(COLS, vals):
            assert 0 <= int(v) <= 100
            cells.append((item, label, c, int(v)))
    assert len(cells) == 12 * 22 and len({(a, c) for a, _, c, _ in cells}) == len(cells)

    v1 = {}
    for r in csv.DictReader(open(V1, encoding="utf-8")):
        if r["source_id"] == "climate_attitudes_nber30265":
            v1[(r["item_id"], r["country_iso3"])] = float(r["pct_correct"])
    assert len(v1) == 280

    tdir = os.path.join(HERE, "transcription")
    os.makedirs(tdir, exist_ok=True)
    with open(os.path.join(tdir, "cccep_fig5_textlayer.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["item_id", "fig5_row_label", "column", "pct_correct", "pdf_page", "extraction"])
        for item, label, c, v in cells:
            w.writerow([item, label, c, v, PAGE, "pdfplumber extract_text (single pass)"])
    n = same = 0
    diffs = []
    with open(os.path.join(tdir, "cccep_fig5_vs_v1.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["item_id", "country_iso3", "cccep2022_fig5_pct_correct", "v1_nber2024_fig6_pct_correct", "diff"])
        for item, label, c, v in cells:
            if c.endswith("_AVG"):
                continue
            o = v1[(item, c)]
            d = v - o
            n += 1
            same += d == 0
            if d:
                diffs.append((abs(d), item, c, v, o))
            w.writerow([item, c, v, ("%g" % o), ("%g" % d)])
    assert n == 240
    diffs.sort(reverse=True)
    print("VALIDATION (build.py, dechezlepretre_climate_knowledge)")
    print("1. pairs files written: none (source already held in data/categorical as climate_attitudes_nber30265, 280 rows)")
    print("2. CCCEP WP 409 / Grantham WP 384 Figure 5 (PDF p.%d): %d cells parsed (12 rows x 22 columns), all integers 0-100, no duplicates" % (PAGE, len(cells)))
    print("3. against v1 (NBER July 2024 Figure 6): %d country cells compared, %d identical, %d differ; max |diff| %s"
          % (n, same, n - same, ("%g" % diffs[0][0]) if diffs else "0"))
    print("   differing cells (|diff|, item, country, CCCEP 2022, v1):", [(("%g" % a), b, c, d, ("%g" % e)) for a, b, c, d, e in diffs[:12]])
    print("   v1 items not in Figure 5 of the 2022 version: clim_gas_hydrogen_not_ghg, clim_gas_particulate_not_ghg")


if __name__ == "__main__":
    main()
