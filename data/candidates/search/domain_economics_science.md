# Economics and Science: candidate misperception items (2020+)

Compiled 2026-11-25. All primary files were downloaded to `/tmp/econsci_dl/` and read as files (pdftotext / openpyxl / csv). Secondary summaries were only used where noted. Screening criteria: (a) checkable truth, (b) published public figure, (c) 2020+, (d) verbatim wording, (e) public vs truth gap of 10+ points (or a meaningful margin for inflation), (f) wide range of truths for numeric items, (g) don't-know under ~30%.

Family key: A = factual estimate with official truth; B = second-order (what others believe/do); C = cross-national opinion, no truth (10+ countries only).

---

## 1. VERIFIED candidates

### 1.1 Perceived past-12-month inflation vs official CPI/HICP (Family A; cross-national item, 14 countries so far)

The same construct ("how much have prices in general changed over the past 12 months, in %") is asked by central-bank consumer surveys in the euro area (11 countries, ECB CES), UK (BoE), Japan (BoJ), Canada (BoC) and Germany (Bundesbank BOP-HH, wording verified, published aggregate not yet located). The US Michigan survey does NOT ask it (see 3.1). Response format is open numeric except the BoE (bands). Medians are the headline measure everywhere except BoJ (reports both mean and median).

| Country / survey | Period | Wording (verbatim) | Format | n | Public figure (file, location) | Truth (official) | Gap | DK | Access | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| **Euro area, ECB Consumer Expectations Survey (CES)**, 11 countries AT BE DE EL ES FI FR IE IT NL PT | Monthly; wave 12/2025 used (file runs 04/2022-09/2026) | Qualitative C1010: "First, we would like to ask you about changes in the general level of prices for goods and services in the country you currently live in. Compared with 12 months ago, what do you think has happened to prices in general?" [1 Prices went up a lot / 2 went down a lot / 3 went up a little / 4 went down a little / 5 stayed exactly the same (that is 0% change)]. Quantitative C1020: "How much higher (lower) do you think prices in general are now compared with 12 months ago in the country you currently live in? Please give your best guess of the change in percentage terms. You can provide a number up to one decimal place. ___._%" | Open numeric (1 decimal) | Wave 12/2025 country N: AT 1080, BE 1093, DE 3250, EL 1053, ES 3196, FI 1023, FR 3295, IE 1098, IT 3137, NL 999, PT 1062 (EA total 20,286) | `ecb_ces_agg.xlsx`, sheet "Inflation", Var c1020, Breakdown=Country, wave 12/2025 — **medians**: AT 4.4, BE 2.7, DE 2.9, EL 10.1, ES 4.0, FI 2.3, FR 2.1, IE 5.0, IT 5.0, NL 3.0, PT 5.0; EA median 3.2 (means much higher: AT 7.2, EL 14.6, IT 9.2, EA 6.4). Wave 07/2025 medians also extracted (AT 3.9 … EL 10.0 … EA 3.1). Wording from ECB Occasional Paper 287 (`ecb_op287.pdf`, questionnaire annex, text lines 6778-6806) | Eurostat HICP all-items annual rate, Dec 2025 (`prc_hicp_manr`, fetched via API): AT 3.8, BE 2.2, DE 2.0, EL 2.9, ES 3.0, FI 1.7, FR 0.7, IE 2.7, IT 1.2, NL 2.7, PT 2.4, EA20 2.0. Jul 2025 also fetched (AT 3.7, BE 2.6, DE 1.8, EL 3.7, ES 2.7, FI 1.9, FR 0.9, IE 1.6, IT 1.7, NL 2.5, PT 2.5, EA 2.0) | Median minus HICP, Dec 2025: EL +7.2, IT +3.8, PT +2.6, IE +2.3, FR +1.4, ES +1.0, DE +0.9, AT +0.6, FI +0.6, BE +0.5, NL +0.3. Means minus HICP: 2.5-12 pts | DK not reported in aggregate file (qualitative item has no DK option; quantitative item: DK routing not shown) | Public, free (ECB website, xlsx + csv per year) | **Verified** (wording, per-country medians with n, official truth). Note winsorisation of means at 2nd/98th pct; medians interpolated |
| **UK, Bank of England/Ipsos (Savanta from Aug 2026) Inflation Attitudes Survey** | Quarterly; Aug 2025 (Ipsos, fieldwork 8-12 Aug 2025) and Aug 2026 (Savanta) | Q1A: "Which of these options best describes how prices have changed over the last 12 months?" [Gone down / Not changed / Up by 1% or less / Up by 1% but less than 2% / Up by 2% but less than 3% / Up by 3% but less than 4% / Up by 4% but less than 5% / Up by 5% or more / Don't know] | Banded; BoE publishes an interpolated median | 2,146 (Aug 2025, adults 16-75 UK) | `boe_detailed_aug2025.xlsx` sheet 0004 (full distribution + bases); `boe_longrun.xlsx` row 20 "Median": Feb-25 4.87, May-25 4.72, **Aug-25 4.82**, Nov-25 4.69, Feb-26 4.63, May-26 5.03, Aug-26 4.86. Aug-25 distribution: up 5%+ 42%, 4-5% 13%, 3-4% 14%, 2-3% 11%, DK 12% | ONS CPI 12-month rate (series D7G7, fetched via ONS API): Jul 2025 3.8; Jul 2026 2.9; Jan 2026 3.0; Apr 2026 2.8 | Aug-25: +1.0 pt (4.8 vs 3.8); Aug-26: +2.0 pts (4.9 vs 2.9); Feb-26: +1.6 | 12% (Aug-25), 5% (Aug-26) | Public, free xlsx | **Verified**. Caveat: banded item, median is interpolated; provider changed Aug 2026 |
| **Japan, Bank of Japan Opinion Survey on the General Public's Views and Behavior**, 104th survey | Fieldwork 5 Nov - 8 Dec 2025 (published Jan 2026); later rounds exist (ishiki2607, ishiki2610) | Q12: "How do you think prices [note: defined as overall prices of goods and services you purchase] have changed compared with one year ago?" [(a) Have gone up significantly 70.0% / (b) gone up slightly 25.2 / (c) almost unchanged 2.8 / (d) gone down slightly 0.7 / (e) gone down significantly 0.5]. Q13: "By what percent do you think prices have changed compared with one year ago? Please choose 'up' or 'down' and fill in the box below with a specific figure. If you think that they have been unchanged, please put a '0.'" | Open numeric | 4,000 sampled, 2,017 valid (50.4%) | `boj_ishiki2601.pdf` (text lines 1571-1607, printed p.31): **Average +17.8%** (trimmed 0.5% tails; simple mean +18.4), **Median +15.0%** (previous survey +16.9 / +10.0) | Japan CPI all items, Nov 2025, +2.9% y/y (Statistics Bureau of Japan; figure taken from secondary reports, official table not opened) | Median +12 pts, mean +15 pts | No DK option shown for Q13; Q12 has no DK | Public PDF | **Verified** for public side; truth figure needs the stat.go.jp table opened for citation |
| **Canada, Bank of Canada Canadian Survey of Consumer Expectations (CSCE)** | Quarterly; 2024Q1-2026Q3 | "What do you think the rate of inflation (deflation) was over the last 12 months?" (series CES_C1_PERCEPTIONS, label "Perceptions about current inflation"; preceded by an inflation-or-deflation choice; BoC reports an interpolated median) | Open numeric | ~2,000 heads of household per quarter (from BoC overview, secondary) | `boc_ces.csv` (BoC Valet group CES_DEMOGRAPHICS): 2024Q1 5.25, 2024Q3 4.82, 2025Q1 3.94, **2025Q3 3.72**, 2025Q4 4.02, 2026Q1 3.86, 2026Q3 3.90 | Statistics Canada CPI all-items (not fetched; 2025Q3 months were roughly 1.7-2.4%) | approx +1.5-2 pts in 2025 | not published | Public, free csv/json | **Verified** public side + wording; truth to pull from StatCan Table 18-10-0004 |
| **Germany, Bundesbank Online Panel Households (BOP-HH)** | Monthly since 2019; questionnaire wave 61 (Jan 2025) read | CQ002 (devinfpoint): "What do you think the rate of inflation or deflation was in Germany over the past twelve months?" Note: "If you assume there was deflation, please enter a negative value. Values may have a maximum of one decimal place." [Input field] percent | Open numeric | ~2,000+/month (micro data via RDSC) | Wording verified in `bbk_q61.pdf` (text lines 323-333). A published aggregate perceived-inflation series was NOT located in the time box (Bundesbank press releases cover expectations; the "Umfrage Verbrauchererwartungen" PDF I pulled is the German translation of the ECB CES release, not BOP-HH) | Destatis CPI Dec 2025 +1.8% y/y (HICP +2.0%) | n/a yet | n/a | Micro data: Bundesbank RDSC application; aggregates: check Bundesbank time-series database (BBUMF) | **Partly verified** (wording yes; public aggregate figure missing) |

Screening: (a) yes; (b) yes for EA/UK/JP/CA; (c) yes; (d) yes; (e) inflation margins: Greece +7, Italy +4, Japan +12 median / +15 mean, UK +1 to +2 — "meaningful" for EL/IT/JP, marginal for DE/NL/FI/BE; (f) truths span 0.7 (FR) to 3.8 (AT) within the euro area plus 2.9 (JP), 3.8 (UK Jul-25) — a modest but real range; (g) DK 5-12% UK, not applicable elsewhere.

### 1.2 OECD/INFE 2023 International Survey of Adult Financial Literacy (Family A: factual items with a correct answer)

- Study: OECD (2023), *OECD/INFE 2023 International Survey of Adult Financial Literacy*, OECD Business and Finance Policy Papers No. 39, published 14 Dec 2023. File: `/tmp/econsci_dl/oecd_infe2023.pdf` (76 pp.).
- Countries and n: 39 countries/economies, fieldwork 2022-2023 (Annex A, pp. 62-66, lists per-country commissioning body, dates, mode and sample size: e.g. Brazil 2,000 (Mar-Apr 2023), France 2,176 (Jun 2023), Germany 1,000 (Sep-Oct 2022), Greece 1,507, Hong Kong 1,056, Hungary 1,000, Indonesia 1,000, Ireland 1,505, Italy 4,862, Korea 2,400, Latvia 1,007, Lithuania 1,068, Luxembourg 1,017, Finland 1,806, Estonia 1,119, Cyprus 1,255, Croatia 1,000, Chile 1,212, Costa Rica 1,170, Cambodia 1,000, Albania 1,000, Jordan 3,536 (convenience sample, flagged)). Malaysia and Spain use 2021 data/2018 toolkit.
- Verbatim item wording (Annex C, pp. 67-68, seven knowledge items QK3-QK7_3):
  - QK3 Time value of money: "Five brothers are going to be given a gift of $1,000 in total to share between them. Now imagine that the brothers have to wait for one year to get their share of the $1,000 and inflation stays at <current rate of inflation in country> percent. In one year's time will they be able to buy:" (correct: less than they could buy today / it depends on the types of things they want to buy).
  - QK4 Interest on a loan: "You lend $25 to a friend one evening and he gives you $25 back the next day. How much interest has he paid on this loan?" (correct: nothing/zero).
  - QK5 Simple interest: "Imagine that someone put $100 into a tax-free savings account with a guaranteed interest rate of 2% per year. They don't make any further payments into this account, and they don't withdraw any money. How much would be in the account at the end of the first year once the interest payment is made?" (102).
  - QK6 Compound interest: "How much would be in the account at the end of five years?" (more than $110; scored correct only if QK5 correct).
  - QK7_1 "True or False: An investment with a high return is likely to be high risk." (True)
  - QK7_2 "True or False: High inflation means that the cost of living is increasing rapidly." (True)
  - QK7_3 "True or False: It is usually possible to reduce the risk of investing in the stock market by buying a wide range of stocks and shares." (True)
- Public figures: averages in text (p. 20-21): 84% correct on inflation definition and on interest-on-a-loan; 63% time value of money; 77% risk-return; 42% compound interest (conditional 46%). Per-country % correct per item is in **Annex D, Table 2.7** ("percentage of adults by participating country or economy who answered each financial knowledge question correctly"); the PDF's Annex D (p. 75) states "Tables of the results included in the report are available as a separate Excel file at this link" — i.e. the per-country item table is NOT in the PDF; it must be downloaded as the Annex D xlsx from the OECD publication page (oecd.org/en/publications/2023/12/oecd-infe-2023-international-survey-of-adult-financial-literacy_8ce94e2c.html).
- Truth: the correct answer (deterministic); no official-statistic truth needed.
- DK share: not reported at item level in the text.
- Access: free PDF; data files on OECD publication page.
- Screen: (a) yes; (b) yes (averages verified; per-country table located but not machine-readable); (c) yes (2022-23); (d) yes; (e) per-country % correct ranges widely (e.g. compound interest 42% average) so "misperception" is well above 10 pts on several items; (f) n/a (binary items); (g) unknown.
- Status: **Verified** (wording, n per country, averages); **per-country item table pending extraction**.

### 1.3 KFF Health Tracking Poll, February 2025 — share of federal budget spent on foreign aid (Family A, US)

- Study: KFF Health Tracking Poll Feb 2025 "The Public's Views on Global Health and USAID"; fieldwork 18-25 Feb 2025; n = 1,322 US adults, online and telephone, English/Spanish; MoE ±3.
- Verbatim (topline `kff_topline_feb2025.pdf`, Q24): "Just your best guess, what percentage of the federal budget is spent on foreign aid?" Distribution: 2% or less 17; 3-5% 12; 6-10% 13; 11-20% 14; 21-30% 11; 31-40% 7; 41-50% 8; 51% or more 15; No answer 3. KFF report: mean guess 26%; 11% say 1% or less; 54% say more than 10%. Q25 follow-up (half sample, n=683): "What if you heard that about one percent of the federal budget is spent on foreign aid? ..." too much falls from 58% to 34%.
- Truth: about 1% of federal outlays (KFF's own statement; for a formal cite use OMB/CBO budget function 150 "International affairs" or ForeignAssistance.gov FY2024 obligations vs total outlays).
- Response format: open numeric (reported in bins). DK/no answer 3%.
- Access: free PDF topline at files.kff.org.
- Screen: all pass; gap 25 pts on the mean; truth single-valued (US only), so not a wide-range numeric item.
- Status: **Verified**.

### 1.4 Douenne, Sund, van der Weele (and Wasilewska), "Do People Distinguish Income from Wealth Inequality? Evidence from the Netherlands" (Family A, NL)

- Status of paper: World Inequality Lab WP 2024/15 (May 2024) and CEPR DP19174 (June 2024); author's site (T. Douenne, Google Sites, checked) lists it as **R&R at The Economic Journal**, with Magdalena Wasilewska added as co-author. File: `/tmp/econsci_dl/douenne_wid.pdf` (WID version).
- Sample: LISS panel (CentERdata, population-register based), June-July 2023 wave; 6,351 invited, **4,501 responded (70.9%)**; linked to CBS registry data for most.
- Wording (paper, Section 2, p. ~8-9; the exact on-screen text is in the online appendix/questionnaire, not quoted verbatim in the main text): respondents are asked, after a video defining income and wealth, "about the share of total income earned by the top 10% in the Netherlands" and "about the share of total wealth owned by the top 10% in the Netherlands", answered on a 0-100 slider ("Perceived share of top 10%").
- Public figures (Section 3.1, Figure I note, N = 2,193 in the Income/Wealth arms): **mean perceived top-10% income share 46.4% vs true 26%; mean perceived top-10% wealth share 49.8% vs true 62%** (48% if pensions included). 65% correctly think wealth inequality > income inequality; 22% think the reverse.
- Truth source: authors' best estimates consistent with WID.world and CBS (Statistics Netherlands) data (2023 version), p. 9 footnotes 7-9.
- Response format: slider 0-100. DK: not offered (slider).
- Access: free PDF (WID); data by request.
- Screen: (a) yes; (b) yes; (c) yes (2023 fieldwork); (d) partly — the exact questionnaire sentence is paraphrased in the paper text; (e) yes (+20 and −12 pts); (f) two truths (26 and 62) only; (g) n/a.
- Status: **Verified** (figures, n, truth); verbatim item text should be copied from the paper's online appendix.

### 1.5 YouGov / U.S. News, January 2022 — perceived share of Americans in income brackets and other groups (Family A, US)

- Study: YouGov article "From millionaires to Muslims, small subgroups of the population seem much larger to many Americans" (Taylor Orth, 15 Mar 2022); two U.S. News/YouGov surveys, 14-20 Jan 2022, n = 1,000 US adult citizens each, online.
- Wording: article states respondents "were asked to guess the percentage (ranging from 0% to 100%) of American adults who are members of 43 different groups". The exact item stem is not in the article; no topline/crosstab PDF is linked.
- Public figures: pulled from the article's Datawrapper datasets (`yougov_dw_ePQos_3.csv` = **medians**, `yougov_dw_gwI93_8.csv` = means, `yougov_dw_7bXuQ_7.csv` = means by category). Income rows (true, median, mean):
  - Household income over $1 million: true 0 (rounded), median 10, mean 20.0
  - Household income over $500,000: true 0.74, median 19, mean 26.0
  - Household income over $100,000: true 33.6, median 35, mean 38.3
  - Household income over $50,000: true 62.2, median 50, mean 50.3
  - Household income over $25,000: true 81.9, median 65, mean 62.0
  - (also: own a house 65.4 vs 49; obese 42.4 vs 56; union members 4.2 vs 35; left-handed 11 vs 31; veterans 6.2 vs 37; passport 37 vs 42; have read a book in past year 77 vs 50; fully vaccinated 66 vs 60; etc. — 43 groups in total)
- Truth: "True proportion" column as published by YouGov (sources listed in the article; for income brackets the figures match Census CPS/ACS 2020-21 household income distributions — the official table should be cited directly, e.g. Census HINC-01 2021: ≥$100k ≈ 34%, ≥$50k ≈ 62%, <$25k ≈ 18%).
- Response format: open numeric 0-100. DK: not shown.
- Access: free (article + chart data endpoints).
- Screen: (a) yes; (b) yes; (c) yes; (d) **no verbatim stem**; (e) yes (10-30 pts); (f) truths span 0-82 — good range; (g) unknown.
- Status: **Partly verified** (figures and n verified from chart data; verbatim wording and topline PDF not located).

---

## 2. PARTLY VERIFIED / needs more work

| Candidate | What is verified | What is missing |
|---|---|---|
| Bundesbank BOP-HH perceived inflation (see 1.1) | Verbatim wording, format, monthly design | A published aggregate series (check Bundesbank time-series DB "BBUMF" codes for perceptions; monthly press releases cover expectations only) |
| Bank of Canada CSCE (see 1.1) | Wording, quarterly medians 2024-2026 | StatCan CPI truth not fetched; sample size only from overview page |
| OECD/INFE 2023 per-country item table (see 1.2) | Wording, n, cross-country averages | Annex D Table 2.7 per-country % correct must be read from the PDF pages (not in text layer) or OECD data file |
| YouGov Jan 2022 (see 1.5) | Figures, n, dates | Verbatim stem; topline PDF |
| BoJ Opinion Survey truth | Public side fully verified | Open stat.go.jp Nov 2025 CPI table for the citation (2.9% y/y from secondary sources) |
| Onyeador et al. 2024, "Americans' misperceptions of gender economic equality" (Kellogg; also WP "The Illusion of Gender Economic Equality") | Exists; N = 1,340 across 3 studies; participants overestimate contemporary gender economic equality (women's earnings relative to men's) | Not opened: fieldwork years (may straddle 2020), exact wording, published means, truth source (BLS/Census earnings ratio). Worth opening |
| Bucknell Institute for Public Policy poll (2022?) on economic statistics | Reported 58% think official stats understate unemployment | Not a quantity estimate; date and topline not checked |

---

## 3. Searched and found empty / rejected

- **3.1 University of Michigan Surveys of Consumers**: questionnaire (`michigan_questionnaire.pdf`, 827 text lines) contains only expectations items — A12 "During the next 12 months, do you think that prices in general will go up, or go down, or stay where they are now?" and A12b "By about what percent do you expect prices to go (up/down) on the average, during the next 12 months?" There is **no perceived past-12-month inflation item**, so the US cannot be in the cross-national perception item from Michigan (NY Fed SCE likewise asks expectations only).
- **3.2 NSF/NCSES Science and Engineering Indicators 2024**: the public-perceptions report is **NSB-2024-4** (`nsb20244`, "Science and Technology: Public Perceptions, Awareness, and Information Sources"; nsb20247 is the KTI industries report). Its table index (`/tmp/econsci_dl/ncses/t/_index.txt`, `s/_index.txt`: PPS-1..5, SPPS-1..17) contains **no factual-knowledge (% correct) table**: the items are confidence in scientists (2022), chip implants (2021), scientific-method understanding (2020, Pew), participation, trust/interest by country (Wellcome 2018/2020 — excluded). The GSS factual-knowledge battery was last reported in SEI 2020 (data year 2018: Table S7-26/S7-27), i.e. pre-2020. So SEI 2024 is **not** a source for science-fact items; the "verified earlier" claim applied to the report's existence, not to knowledge tables.
- **3.3 Pew ATP Wave 79 (Nov 18-29, 2020)**: dataset page lists only two reports (post-election messaging, Dec 15 2020; COVID-19 vaccine intent, Dec 3 2020). No science-knowledge quiz; the last Pew science-knowledge quiz was W42, Jan 2019 (pre-2020). Dataset download requires a Pew account.
- **3.4 Reserve Bank of Australia**: no RBA household perceived-inflation survey; Melbourne Institute asks expectations only. Not pursued further.
- **3.5 Ipsos Perils of Perception**: search returned 2017-2018 editions only; no 2020+ multi-country estimates found in the time box.
- **3.6 Perceived unemployment rate (2020+)**: only pre-2020 items (Ipsos 2014, YouGov 2013) and a 2022 Bucknell attitude item; ESCoE/Runge & Hudson 2020 UK survey (n=1,665) is about understanding of how statistics are made, not quantity estimates.
- **3.7 Perceived gender pay gap (2020+)**: vendor polls (Ciphr UK 2024, Trusaic/Ipsos 2022) are attitudinal ("is there a gap"), not numeric estimates; Onyeador et al. 2024 is the only numeric candidate (see section 2).
- **3.8 Perceived government-spending shares (2020+)**: only the KFF foreign-aid item (verified above) and a Feb 2025 PIPA/U. Maryland poll (n=1,160, "majority estimate at least 20% goes to foreign aid"; not opened). No 2020+ poll estimating Social Security/defence shares found (Zogby 2010, Rasmussen 2011 are old).
- **3.9 Perceived tax rates**: Stantcheva (QJE 2021) was fielded Dec 2019 — pre-2020; nothing else surfaced.
- **3.10 Science literacy surveys 2020+ outside the excluded sources**: Korea KOFAC and Japan NISTEP searches returned only 2001-2009 reports (NISTEP NR072 = 2001); the NISTEP 2022 online survey (15-69, n=6,600) exists but no item-level correct rates were found; Brazil CGEE and China CAST not reached. Nothing verified.
- **3.11 Other perceived-inflation surveys**: Norway, Sweden, Korea, NZ, Poland searches returned nothing usable; the BIS 31-country one-off household survey (Mar-Apr 2025, BIS Quarterly Review Sep 2025, "A global survey of household perceptions and expectations") asks perceived current inflation in 31 countries and is a promising cross-national addition — not opened in the time box.

---

## 4. Files

All in `/tmp/econsci_dl/`: `michigan_questionnaire.pdf` (+ .txt), `ecb_ces_agg.xlsx`, `ecb_op287.pdf` (+ op287.txt), `ecb_ces_guide.pdf`, `ecb_ces_method.pdf`, `boe_detailed_aug2025.xlsx`, `boe_longrun.xlsx`, `boj_ishiki2601.pdf` (+ boj.txt), `bbk_q61.pdf` (+ bbk61.txt), `bbk_2026_01.pdf` (ECB CES release in German, not BOP-HH), `boc_ces.csv`, `oecd_infe2023.pdf` (+ oecd.txt), `kff_topline_feb2025.pdf` (+ kff_topline.txt), `douenne_wid.pdf` (+ douenne.txt), `yougov_dw_*.csv`, `ncses/t/_index.txt`, `ncses/s/_index.txt`. Scripts in `/tmp/econsci_scripts/`.
