# dechezlepretre_climate_knowledge

**Status: not built. The source is already in the repo.** This folder holds only this README, `unverified.csv`,
`sources.csv` and a cross-version check (`build.py` + `transcription/`). There is no `pairs_categorical.csv`
and no `items.yaml` here, on purpose. Written 2026-12-18.

## Why no rows

Dechezleprêtre, Fabre, Kruse, Planterose, Sanchez Chico & Stantcheva, "Fighting Climate Change: International
Attitudes toward Climate Policies" (AER 115(4), 2025, doi:10.1257/aer.20230501; NBER WP 30265) is already in the
v1 categorical track:

| | |
|---|---|
| where | `data/categorical/pairs_categorical_v1.csv`, `source_id = climate_attitudes_nber30265`, wave `climate_2021_22` |
| rows | 280 = 14 knowledge indicators x 20 countries (share of correct answers, control group) |
| built from | NBER WP 30265 (July 2024 version) Figure 6, two text-layer passes; full option shares for 5 items from the Social Economics Lab country supplement; wording from online appendix F; truth from appendix K.3 |
| builder | `scripts/build_categorical.py` (section B), documented in `data/categorical/README.md` |

The lane 2 report (`found/lane2_academic.md`, A5) listed the knowledge items as a new find. That is wrong: only
the attitudes were unused. A v3 copy would count the same respondents twice, so nothing is built.

## What was checked today (2026-12-18)

1. **Fieldwork dates.** AER online appendix B.1 (p.16): "We launched the survey in 2021 at different dates for
   each country, starting with the U.S. in March, Denmark and France in May, Germany in August, and the other
   countries in the Fall ... on average we collected 81% of our data less than one month after the launch."
   The working paper gives March 2021 to March 2022 (v1 uses this for every country). All fieldwork is 2021 or
   later, so the 2020+ rule holds. No per-country table of start and end dates was found.
2. **Per-country shares.** Published as printed numbers in a heat map (share of correct answers per country,
   control group only, integers). Share per answer option is published for 5 of the 14 items only (supplement,
   already used by v1). The rest needs the microdata.
3. **Microdata.** openICPSR E208254V1: the page returned HTTP 403 to a scripted client and downloads need a
   login. Not downloaded, licence not seen. GitHub `bixiou/oecd_climate`: no licence (API `license: null`).
4. **Truth.** AER online appendix K.3 (p.131, AEA asset 22385) was fetched and read. It lists the same correct
   answers and sources that v1 cites (IPCC 2021 Figure SPM.1, SPM.5 and D.1; Poore and Nemecek 2018; Pehl et al.
   2017; JRC 2018; Global Carbon Project 2019; IPCC 2014 for the impact items; transport: Ecopassenger and
   country sources). K.3 adds a note that the volcanic-eruption answer rests on inconclusive evidence
   (Aubry et al. 2022).
5. **Sample type.** Online quota samples from survey companies (quotas on gender, age, income, region,
   urban/rural), 40,680 respondents, 1,465 to 2,488 per country, re-weighted within country. The working paper
   (section 2.1) says that for Brazil, China, India, Indonesia, Mexico, South Africa, Turkey and Ukraine the
   results "do not accurately reflect the attitudes of the population at large but rather those of the 'online
   population'" (college-educated overrepresented; aged 50+ and rural underrepresented). In Italy, Japan, South
   Korea and Spain the college share is 15 to 25 points above the population. The v1 schema has no `sample_note`
   column, so the v1 rows do not carry this. It should be added when v1 rows are pooled with v2/v3 rows.
6. **Cross-version check (new finding).** `build.py` parses Figure 5 of the December 2022 working paper
   (CCCEP WP 409 / Grantham WP 384, PDF p.18; 12 statements x 22 columns) and compares it with the v1 rows
   (July 2024 NBER version). Of 240 country cells, 123 are identical and **117 differ, by at most 3 points**
   (largest: USA sea-level 75 vs 78, USA nuclear 57 vs 60, GBR anthropogenic 67 vs 70). So the authors revised
   the numbers between versions (sample or weights). v1 uses the later version, which is the right choice, but
   the published AER figure was not opened today; check v1 against it before the values are called final.
   The 2022 figure has no hydrogen and particulate-matter rows.
7. **Licence.** Working paper: no open licence stated. AER appendix: (c) AEA. Printed numbers are cited with
   attribution, PDFs are not redistributed (raw files are gitignored).

## Files

| File | Content | Rows | Built by |
|---|---|---|---|
| `unverified.csv` | what is not built or not verified, with reason | 6 | hand-written |
| `sources.csv` | documents opened, sha256 | 5 | hand-written |
| `transcription/cccep_fig5_textlayer.csv` | Figure 5 cells of the 2022 version (item, column, pct) | 264 | `build.py` |
| `transcription/cccep_fig5_vs_v1.csv` | 2022 version against the v1 rows | 240 | `build.py` |

Run: `uv run --with pdfplumber python -I data/v3/dechezlepretre_climate_knowledge/build.py` (reads
`data/raw/v3/dechezlepretre_climate_knowledge/cccep_wp384.pdf` and, read-only, the v1 pairs file). Run twice on
2026-12-18: identical output files.

## Not checked

* The published AER article figure (only the online appendix was fetched).
* Figure 5 was read in ONE text-layer pass (pdfplumber). No rendered page image was read, and the column order
  comes from the header line of the text layer, which matches the order v1 verified for the NBER figure. This
  is enough for a cross-version check; it is not a two-pass transcription and no pairs rest on it.
* The openICPSR package contents and licence.
* The country-specific sources K.3 names for the transport item.

## Validation (printed by build.py, 2026-12-18)

```
VALIDATION (build.py, dechezlepretre_climate_knowledge)
1. pairs files written: none (source already held in data/categorical as climate_attitudes_nber30265, 280 rows)
2. CCCEP WP 409 / Grantham WP 384 Figure 5 (PDF p.18): 264 cells parsed (12 rows x 22 columns), all integers 0-100, no duplicates
3. against v1 (NBER July 2024 Figure 6): 240 country cells compared, 123 identical, 117 differ; max |diff| 3
```
