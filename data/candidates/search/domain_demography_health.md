# Domain deep dive: DEMOGRAPHY and HEALTH — candidate questions (2020+)

Compiled 2026-11-25. Time-boxed to ~60 min. Downloads under /tmp/dh_dl/ (yougov/, nz/, other/, moehring/). All files read locally with pdftotext / python3 -I.
Question families: A = factual estimate with official truth; B = perception-gap (survey's own measurement is the truth); C = cross-national opinion, no truth (10+ countries only).
Screen letters: (a) checkable truth (b) published public figure (c) 2020+ (d) verbatim wording (e) 10+ point gap somewhere (f) truths span a wide range (g) DK < ~30%.

---

## 1. VERIFIED

### 1.1 ESRI Research Series 225 — "The role of misperceptions in attitudes to immigration" (Ireland) — Family A
- Study / year: Timmons, Fox, Carron-Kee, Murphy & Lunn, ESRI RS225, published 15 Jan 2026 (DOI 10.26504/rs225). Fieldwork 28 May – 24 Jun 2025 (p. 2.4.1, footnote 13).
- Country, n: Ireland; n = 1,200 adults, online, quota-recruited from RED C and Ipsos B&A panels (sec. 2.4.1).
- Verbatim wording (Fig. 3.1, report p. 22, line 1399 of /tmp/dh_dl/other/esri_rs225.txt): "Out of every 100 adults living in Ireland, what is your best guess for how many were born abroad?" Sister items: "...how many were born outside the EU/UK/North America?", "...how many are men born outside Ireland?". All items follow the format "Out of every 100 X, how many…" with an example pictograph (sec. 2.3).
- Response format: natural-frequency numeric 0–100 (slider/pictograph). Means reported with top 5% of guesses trimmed (footnote 15); medians similar.
- Public figures (Table 3.1 and Figs 3.1–3.2, pp. 21–24; full distributions Fig. A.2, Appendix III). Mean guess vs official:
  | Quantity | Official | Mean guess |
  |---|---|---|
  | Share of population born abroad | 18.8–21.7 | 27.8 |
  | Share born outside EU/UK/North America | 7.0–9.2 | 13.5 |
  | Share who are men born abroad | 10.0 | 15.3 |
  | Share of recent migrants from outside EU/UK/NA | 72.3 | 55.8 |
  | Employment rate, born outside Ireland | 76.8 | 51.5 |
  | Tertiary education, born outside Ireland | 58.5 | 34.4 |
  | Social-housing uptake, born outside Ireland | 6.1 | 43.8 |
  Also: 56.1% overestimated born-abroad share; 22.4% within ±2 pts; 21.5% underestimated.
- Truth source: CSO Census 2022 / Labour Force Survey 2024 Q1 (McGinnity et al. 2025); ranges reflect "born outside island of Ireland" vs "outside the State".
- DK share: no DK option visible (forced numeric); outliers trimmed instead.
- Access: free PDF https://www.esri.ie/system/files/publications/RS225_1.pdf (local: /tmp/dh_dl/other/esri_rs225.pdf, 92 pp.).
- Screen: a yes; b yes; c yes (2025); d yes; e yes (social housing +37.7, employment −25, tertiary −24, born-abroad +6–9); f yes (truths 6–77); g n/a.
- Status: VERIFIED. (Single country; good for family A with several items of varying truth.)

### 1.2 Ipsos World Mental Health Day 2023 (31 countries) — Family C
- Study / year: Ipsos Global Advisor, fieldwork 21 Jul – 4 Aug 2023; n = 23,274 adults in 31 countries (~1,000 per country; ~500 in smaller markets; ~2,200 India, urban). Online.
- Verbatim wording (report p. 4): "Thinking about your own health, do you think that mental health or physical health is more important, or are they equally important?" Response: Mental more important / Physical more important / Equally important.
- Public figures: per-country "Equally important" on p. 4 (with 2021 comparison column): Global 78; Argentina 88, Colombia 87, Peru 87, Hungary 86, Indonesia 84, Mexico 84, Germany 84, Chile 81, France 81, Belgium 80, Canada 79, Poland 79, Malaysia 79, Netherlands 79, South Korea 78, Singapore 78, US 77, South Africa 77, Spain 77, New Zealand 77, GB 76, Sweden 76, Italy 76, Australia 76, Japan 75, Brazil 73, Ireland 72, Switzerland 72, Turkey 69, Thailand 67, India 66. Further per-country items on pp. 5–12 (healthcare system treats mental/physical equally; thought about mental wellbeing; stress affecting daily life; felt unable to cope).
- Truth: none (opinion) — cross-country variation only (range 66–88).
- DK: Ipsos methodology notes results may exclude "don't know"; shares shown sum to ~100 (p. 4 rows sum 98–100).
- Access: free PDF https://www.ipsos.com/sites/default/files/ct/news/documents/2023-10/Ipsos-World_Mental_Health_Day_Survey_2023.pdf (local /tmp/dh_dl/other/ipsos_wmhd2023.pdf, 15 pp.). A 2024 edition exists (not downloaded).
- Status: VERIFIED (type C only). Not Perils of Perception.

### 1.3 Moehring, Collis, Garimella, Rahimian, Aral & Eckles (2023) Nature Communications 14:126 — MIT/Facebook "COVID-19 Beliefs, Behaviors and Norms" survey — Family B (23 countries)
- Study / year: fieldwork Jul 2020 – Mar 2021 (19 biweekly waves); randomized norms experiment Oct 2020 – Mar 2021; 23 countries with continuous collection; N = 484,239 complete weighted responses in the experiment sample; Facebook-recruited, weighted by Facebook to each country's adult (internet) population. Paper + SI open access (CC BY), DOI 10.1038/s41467-022-35052-4.
- Verbatim wording (SI, Supplementary Note 2, p. ~6): Perception: "Out of 100 people in your community, how many do you think would take a COVID-19 vaccine if it were made available?" (numeric 0–100). Actual, same survey: "If a vaccine for COVID-19 becomes available, would you choose to get vaccinated?" [Yes / No / Don't know]. Truth = the survey's own weighted share "Yes" (narrow) or "Yes"+"Don't know" (broad) in the respondent's country. Parallel items: masks ("Out of 100 people in your community, how many do you think do the following when they go out in public? Wear a mask or face covering.") and distancing ("…Maintain a distance of at least 1 meter from others.").
- Public figures: Source Data zip (41467_2022_35052_MOESM4_ESM.zip → /tmp/dh_dl/moehring/sd/Source Data/): FigureS3a.csv (shares shown to respondents by country and treatment version; version 11 = last update, early 2021), Figure1.txt (per-country Yes/DK/No by wave; panel order read from Fig. 1 of the paper, p. 2), Figure2.txt (per-country belief histograms, 5-pt bins; row order read from Fig. 2, p. 3, y=1 bottom = France … y=23 top = Vietnam). Mean belief below computed from the bin counts (bin midpoints, ±2.5).
  | Country | Shown "Yes" % (v11) | Shown "Yes+DK" % (v11) | Final-wave Yes % | Final-wave DK % | Mean belief /100 | weighted n (beliefs) |
  |---|---|---|---|---|---|---|
  | Argentina | 70 | 87 | 70.2 | 14.7 | 61.7 | 19,751 |
  | Bangladesh | 81 | 90 | 82.0 | 9.5 | 59.9 | 17,082 |
  | Brazil | 82 | 92 | 86.7 | 4.4 | 72.8 | 18,812 |
  | Colombia | 68 | 87 | 82.2 | 4.9 | 63.8 | 18,516 |
  | Egypt | 45 | 71 | 47.4 | 26.2 | 48.1 | 18,656 |
  | France | 55 | 77 | 61.2 | 20.9 | 50.8 | 20,709 |
  | Germany | 71 | 85 | 74.3 | 14.2 | 59.4 | 22,308 |
  | India | 74 | 87 | 82.0 | 9.7 | 68.5 | 15,353 |
  | Indonesia | 66 | 86 | 73.8 | 10.1 | 61.5 | 15,459 |
  | Italy | 80 | 92 | 81.4 | 7.5 | 67.0 | 23,092 |
  | Japan | 66 | 91 | 68.0 | 9.0 | 65.5 | 24,375 |
  | Malaysia | 76 | 93 | 75.5 | 11.3 | 70.7 | 19,715 |
  | Mexico | 79 | 93 | 81.3 | 7.2 | 64.7 | 21,314 |
  | Nigeria | 60 | 79 | 61.3 | 21.7 | 49.1 | 16,710 |
  | Pakistan | 63 | 80 | 69.7 | 14.2 | 48.3 | 16,250 |
  | Philippines | 47 | 77 | 53.6 | 19.7 | 58.2 | 20,286 |
  | Poland | 59 | 77 | 65.2 | 19.4 | 49.8 | 20,552 |
  | Romania | 57 | 74 | 63.0 | 24.5 | 48.2 | 20,605 |
  | Thailand | 69 | 84 | 68.3 | 17.5 | 64.8 | 16,945 |
  | Turkey | 60 | 81 | 63.6 | 18.0 | 61.9 | 19,376 |
  | United Kingdom | 85 | 93 | 90.8 | 5.2 | 73.6 | 23,610 |
  | United States | 62 | 76 | 77.4 | 14.2 | 58.6 | 22,681 |
  | Vietnam | 85 | 95 | 81.5 | 5.4 | 69.9 | 15,680 |
  Gap (narrow Yes − mean belief) ≥10 pts in 13 of 23 countries (Bangladesh 21, UK 11–17, Vietnam 15, Pakistan 15, Mexico 14, Italy 13, Germany 12, Colombia 4–18, Brazil 9–14); near zero in Egypt, Japan, Turkey; Philippines over-estimates (+11).
- Truth: survey's own measurement (family B); DK on the actual item 4–26% by country (shown above); belief item numeric, no DK.
- Access: paper/SI/source data CC BY; aggregates at https://covidsurvey.mit.edu/api.html; microdata via Facebook Data for Good DUA.
- Screen: a yes; b yes; c yes; d yes; e yes; f yes (truths 45–91); g yes (DK ≤26%).
- Caveat: Facebook-user sample weighted to population; "community" (not country) framing of the belief item.
- Status: VERIFIED.

---

## 2. PARTLY VERIFIED

### 2.1 YouGov US, Jan 2022 — "Americans misestimate small subgroups of the population" — Family A (45 items incl. health: obese, fully vaccinated)
- Study / year: YouGov America (Taylor Orth, Carl Bialik), article 15 Mar 2022. Two online surveys of 1,000 US adult citizens each, 14–20 Jan 2022 (survey 1: race, education, income, family, gender/sexuality; survey 2: religion, politics, misc.). Estimates are weighted means (also a median chart).
- Verbatim wording: stem confirmed from YouGov's own Datawrapper chart description: "If you had to guess, what percentage of American adults..." followed by the group label (e.g. "...are Muslim", "...are obese", "...are fully vaccinated against COVID-19"). Response: numeric 0–100.
- Public figures: YouGov Datawrapper datasets (downloaded):
  - mean estimates, 45 rows: https://datawrapper.dwcdn.net/gwI93/8/dataset.csv → /tmp/dh_dl/yougov/gwI93_v8.csv (chart title "Americans overestimate the size of minority groups and underestimate the size of most majority groups")
  - medians: https://datawrapper.dwcdn.net/ePQos/3/dataset.csv → /tmp/dh_dl/yougov/ePQos.csv
  - by category: https://datawrapper.dwcdn.net/7bXuQ/7/dataset.csv → /tmp/dh_dl/yougov/7bXuQ.csv
  Selected rows (true / mean est.): transgender 0.6/21.1; Muslim 1/27.2; Native American 1.1/27.5; bisexual 3.1/29.1; Asian 6.1/29.4; gay or lesbian 2.1/29.8; Jewish 2/30.4; atheist 3.1/32.6; first-generation immigrants 13.7/33.2; left-handed 11/33.9; union members 4.2/36.4; advanced degree 12.0/37.0; Hispanic 16.8/38.9; veteran 6.2/40.4; Black 12/41.1; Catholic 22/41.2; passport 37/45.1; college degree 33.3/46.5; own a house 65.4/49.4; read a book past year 77/49.7; own gun 32/53.8; married 51.1/55; obese 42.4/56.2; Christian 70/57.7; at least one child 57.3/57.9; flown on a plane 88/58.5; fully vaccinated vs COVID-19 66/58.7; white 64.1/58.8; voted 2020 61.7/61.4; pet 66.5/62.3; high school degree 89.4/65.5; own a car 88/65.8; driver's license 83.4/68.5; smartphone 85/76.4; income >$1m 0/20.0; >$500k 0.74/26.0; >$100k 33.6/38.3; >$50k 62.2/50.3; >$25k 81.9/62.0; live in Texas 8.5/30.0; live in NYC 2.7/30.1; live in California 11.8/32.1; vegan/vegetarian 5/29.8; Republicans 47/50; Democrats 42/51.1. (Article says 43 groups; chart has 45 rows.)
- Truth sources: mixed — US Census Bureau, BLS, YouGov's own polls and other pollsters (chart note); year not itemised.
- DK share: not shown (numeric response; no topline found).
- Missing: no topline/crosstab PDF with per-item verbatim wording and n per item was located (article has no results link; cloudfront/docs.cdn searches empty). Per-item wording is inferred from stem + chart label.
- Access: free (article + Datawrapper CSVs).
- Screen: a yes (mixed-quality truths); b yes; c yes; d stem only; e yes (most items); f yes (0–89); g unknown.
- Status: PARTLY VERIFIED — need YouGov topline for item wording/DK (or accept chart stem).

### 2.2 Lutz & Bitschnau (2025) "Beyond innumeracy: measuring public misperceptions about immigration", PSRM — Switzerland — Family A
- Study / year: MOSAiCH 2023 (FORS), immigration module; fieldwork 17 Feb – 11 Jul 2023; module N = 2,119 (full survey 3,204).
- Items (0–100 estimates): share of immigrants in population; share of refugees among recent immigrants; share of foreigners who are Muslim; share of immigrants with EU citizenship; unemployment rate among foreigners; share of recent arrivals with tertiary degree; share of foreigners among convicted criminals; share of undocumented among foreign residents. Benchmarks range 4% to 66% (Appendix I).
- Findings (from article): immigrant share accurate on average (abs. deviation 1.6 pts); refugees overestimated ~5x (mean abs. dev. 25.4 pts); Muslims, undocumented, unemployment overestimated; EU citizens, graduates, foreigners-among-convicted underestimated.
- Missing: verbatim wording and benchmark table are in Appendix I (supplement DOI 10.1017/psrm.2025.10055, not downloaded); DK share; per-item means. Data restricted (FORS); replication code at https://doi.org/10.7910/DVN/EPX9VY.
- Status: PARTLY VERIFIED (single country; truths span 4–66).

### 2.3 BSP Research for Latino Donor Collaborative / UnidosUS et al., "2021 Perception of Latinos in America" — US — Family A
- Fieldwork 25 Aug – 2 Sep 2021; n = 2,200 US adults online (oversamples of Chinese, Indian, Korean Americans, 200 each); MoE ±2.1 (exec summary p. 2).
- Truths cited in exec summary: Latinos 18.7% of US population; 67% of Latinos native-born; 13% of Latinos undocumented (Census / DHS).
- Public estimates: only as image figures in the exec summary (not text-extractable) and in press (The Hill): share of Latinos undocumented estimated 30–39% by respondent group (White 32, Latino 36, Asian 30, Black 39); Latinos' own estimate of native-born share 42% (vs 67).
- Missing: verbatim wording, overall means, full report/topline, DK.
- Access: exec summary PDF (local /tmp/dh_dl/other/latino2021.pdf, 6 pp.).
- Status: PARTLY VERIFIED.

### 2.4 Dixon, Lerner & Bashian (2024) Human Communication Research, "Challenges to correcting pluralistic ignorance…" — US Republicans — Family B
- N = 1,000 Republican voters (nationally representative of that group); majority support childhood vaccine requirements but underestimate co-partisan support; gap concentrated among anti-vaccine Republicans. DOI 10.1093/hcr/hqae001.
- Missing: fieldwork date, wording, actual vs perceived percentages (paywalled; supplementary docx on OUP site).
- Status: PARTLY VERIFIED (sub-population only; limited use).

### 2.5 Wellcome Global Monitor 2020 (Gallup World Poll) — Family C
- 113 countries/territories, ~1,000 adults 15+ per country, telephone, mostly Sep–Dec 2020 (some into early 2021). COVID module not asked in China, Australia, NZ, Japan. Topics: trust in science/scientists/health workers/government; mental health (anxiety/depression) items; support for government funding of research.
- Methodology PDF: https://wellcome.org/sites/default/files/2021-10/wgm2020-methodology.pdf. Country-level mental-health data mirrored by Our World in Data; full dataset listed at Princeton DSS (resource6001) — Wellcome's own 2020 download link not located in time.
- Status: PARTLY VERIFIED (type C; data file not yet retrieved).

### 2.6 Lloyd's Register Foundation World Risk Poll (Gallup; 2019, 2021, 2023/24, 2025/26 waves) — Family C (health/safety risk perception, experienced harm)
- 140+ countries, ~143–147k per wave; data free with attribution at https://github.com/lrfoundation/world_risk_poll_data/releases; explorer https://tools.gsec.org.uk/wrp-explorer.html.
- Domain fit borderline (risk/harm rather than demography/health quantities). Not downloaded.
- Status: PARTLY VERIFIED (access confirmed only).

---

## 3. UNVERIFIED

### 3.1 Te Whatu Ora / HPA — Lucas & Gurram, "Difference between perceived and actual daily smoking prevalence among New Zealand adults" (DOI 10.60967/healthnz.26525284) — Family A/B
- Figshare metadata (API): v2 published 2024-08-14; authors Natalie Lucas, Niveditha Gurram; single file "Difference between perceived and actual daily smoking prevalence.pdf", 234,194 bytes, md5 c71641357a41c2844a918882828ee4a3, download https://ndownloader.figshare.com/files/48297028. Abstract: HLS, NZ residents 15+, perceived vs self-reported daily smoking by socio-demographic group and smoking status; "significant misperception".
- Could NOT be downloaded here: ndownloader returns HTTP 403 to curl; WebFetch gets a 302 to a 10-second signed S3 URL that cannot be followed in time; mirrors (apo.org.au/node/312776) 403; hpa.org.nz/node/11705 redirects to a generic Health NZ page; thehub.swa.govt.nz unresolvable. ACTION: download manually in a browser from the figshare landing page.
- Earlier HPA "In Fact" sheets (pre-2020, context only): 2010 HLS asked how many of 100 adults smoke at least once a day — mean estimate 40% vs 19% actual; 2012: 83% estimated >17% (actual 17%), 30% said ≥50%. A later In Fact "People's estimates of how many New Zealand adults smoke" (figshare 27977931, Dec 2024) exists, same download block.
- Missing: survey year (HLS 2020 or 2022), n, wording, response format, figures, DK.
- Status: UNVERIFIED (access blocked, not content).

### 3.2 YouGov UK for the Campaign for Common Sense, June 2022 — GB — Family A
- Press only (Mail on Sunday 5 Jun 2022; Daily Sceptic; Evangelical Times): n = 1,800, 16 questions. Reported estimates vs truth: transgender ~5 vs 0.3–0.7; white (median) 65 vs 87; Black 20 vs ~3; Muslim 15 vs ~4; Jewish 10 vs ~0.5; vegan/vegetarian ~20 vs 4; bisexual 10 vs 1.3; gay/lesbian 15 vs 1.8.
- No YouGov results tables found on yougov.co.uk / cloudfront. Missing: wording, fieldwork dates, tables, DK.
- Status: UNVERIFIED.

### 3.3 Geiger & Heiman (2026) Vaccine 91:129046, "Overestimation of racial ingroup worry about the COVID-19 vaccine and medical racism" — US — Family B
- n = 2,425 Black and white Americans (representative panel); Black respondents overestimated Black Americans' worry on medical racism, HIV misinformation, vaccine safety, vaccine rights; white respondents overestimated white worry on vaccine items. No percentages seen.
- Status: UNVERIFIED (numbers behind paywall).

### 3.4 Leads not pursued (published 2020+, fielded earlier; immigration shares, Family A)
- Alesina, Miano & Stantcheva (2023, REStud) "Immigration and Redistribution": 6 countries, fielded 2018, immigrant-share estimates; data on Stantcheva site.
- Grigorieff, Roth & Ubfal (2020, Demography): US immigrant-share estimates, fielded 2015–16.
- Wagner (ifo 2021) review: immigrant/religious-minority shares overestimated 15% to >600%.

---

## 4. OUT OF DOMAIN BUT FOUND (climate, Family B) — for the climate owner
- Sparkman, Geiger & Weber (2022) Nat Commun: US n = 6,119; Americans estimate 37–43% support for climate policies vs 66–80% actual (same survey).
- Andre, Boneva, Chopra & Falk (2024) Nat Clim Change: 125 countries, perceived vs actual willingness to contribute 1% of income.
- Dixon et al. (2024) Commun Earth Environ: 1,000 Republicans, in-group climate support misperception.

## 5. SEARCHED AND FOUND EMPTY (2020+, outside excluded families)
- Perceived prevalence of obesity in the population (only self-weight-status misperception literature, pre-2020).
- Public estimates of mental-illness/depression prevalence (only 2013 Hamburg/Munich vignette study).
- Perceived HIV prevalence (only surveillance-vs-survey methodology papers).
- Life-expectancy guesses (only Ipsos Perils 2014).
- Alcohol: national perceived-drinking-norm estimates (only NZ ABAS 2014/15 In Fact; nothing from Drinkaware / Alcohol Change UK / HPA 2020+).
- Teen pregnancy, fertility, household size, age structure (65+), disability, religiosity shares outside Perils/Pew/YouGov items: nothing 2020+.
- ASH Smokefree GB: no "what share of adults smoke/vape" estimate item found (harm-perception items only).
- Pew 2023–25 demographic-estimate quizzes: none; Gallup LGBT-size estimate not repeated after 2019; no YouGov US repeat of the 2022 group-size survey found.
- Vaccine/mask-mandate pluralistic ignorance in US general population: only Republican-only (Dixon 2024) and racial-ingroup (Geiger 2026) studies.
- Wellcome Global Monitor 2020 vaccine-safety items: 2020 wave did not repeat the 2018 vaccine battery (COVID/trust/mental-health instead).

## 6. Tooling notes
- Figshare (healthnz.figshare.com) blocks scripted downloads (403) and uses 10-second signed S3 links; two attempts to retrieve via agent were denied by the permission classifier. Needs manual browser download.
- YouGov US article pages embed Datawrapper charts whose dataset.csv endpoints are stable and contain the exact numbers plotted.
