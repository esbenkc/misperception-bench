# Belief / misperception survey candidates (search log, 2026-11-25)

Status: shallow pass. 16 WebSearch queries, 0 WebFetch page reads. Most entries are UNVERIFIED on wording, n, and per-country tables. Treat as leads, not screened facts.

## Benchmarks checked first (coordinator request)
- SocioBench (Wang et al., EMNLP 2025, arXiv 2510.11131): ISSP-based, 480k+ respondent records, 30+ countries. Opinion/behaviour items, no official truth values. Survey-based, not psychology-experimental. Screened candidates: 0.
- WorldValuesBench (WVS-derived): opinion items, no truth values. 0 candidates.
- Cao et al. 2025 (country-level distribution matching on two global cultural surveys): opinion distributions, no truth. 0 candidates.
- LLM-S3 (11 public datasets, mostly N. America/Europe): sociological items, no truth. 0 candidates.
- TruthEval (arXiv 2406.01855): statements drawn from conspiracy/survey papers; not per-country estimates. 0 candidates.
- Replication benchmarks (156 psych/management experiments; 258 cognitive experiments from 100 papers; HumanStudy-Bench; ReplicatorBench): psychology-experimental, not survey, no official ground truth. 0 candidates for this design.
- Bursztyn/Rao/Roth/Yanagizawa-Drott (NBER 27417): not a belief survey vs CDC study (Fox News exposure). Not a match.

## Candidate table
Criteria: (a) checkable official/peer-reviewed truth; (b) published per-country public figure; (c) 2020+; (d) verbatim wording; (e) >=10pt gap in some countries; (f) truths span ~1-90% (numeric items); (g) DK share visible and <~30%.

| # | Study | Year | Countries / n | Format | Per-country published (where) | Truth source / official | Microdata | Screen a-g |
|---|---|---|---|---|---|---|---|---|
| 1 | Lutz & Bitschnau, "Beyond innumeracy" (PSRM 2025, doi 10.1017/psrm.2025.10055) | 2025 (online 2025-11-17) | Switzerland, Swiss population survey; n UNVERIFIED | Numeric estimates + confidence ratings | Single country; item tables UNVERIFIED | Swiss official stats (FSO), presumed | Replication file on Harvard Dataverse (2025-10-30) | a P, b U, c P, d U, e U, f U, g U |
| 2 | Ipsos 14-country immigrant-share survey (undated) | date U (2024/25?) | 14 countries; n U | Numeric % of immigrants | Ipsos release, per country (URL U) | UN/national stats, presumed | U | a U, b P, c U, d U, e P (US 32 vs 13), f F (shown range ~13-32), g U |
| 3 | British Future / Ipsos asylum-share tracker | 2024 | UK; n U | Numeric % of migrants that are asylum seekers; work/study shares | Report (URL U) | Home Office; sources disagree (7% vs ~9%) | U | a P (ambiguous), b U, c P, d U, e P (37 vs 7), f F (7-37 range), g U |
| 4 | YouGov (US) household income-bracket estimates (Statista/WEF summary) | 2022 | US; n U | Banded % of households above income thresholds | Via Statista/WEF charts; YouGov original U | Census/IRS-type official, presumed | U | a P (presumed), b P (secondary), c P, d U, e P (10% vs <0.5% above $1m; ~20% vs ~1% at $500k+), f P (<1% to ~20%), g U |
| 5 | Douenne, Sund & van der Weele, income vs wealth inequality (NL working paper) | 2024 | Netherlands; n U | Numeric top-10% income and wealth shares | Working-paper tables U | CBS (Statistics Netherlands), presumed | U | a P (presumed), b U, c P, d U, e P (~10x underestimate of gap), f U, g U; publication status U |
| 6 | Yale Program on Climate Change Communication, scientific-consensus item (US) | 2021, 2022, 2024 | US n~1,000 per wave; Brazil comparison 2022 (ITS) | 6-band % consensus (banded) | Yale/GMU reports (URLs U); Brazil partial | Peer-reviewed consensus (Cook et al. 2013; 2021 >99%) | U | a P, b P (US), c P, d U, e P (24% in correct band 2021), f N/A (banded), g P (DK ~19%, 2024) |
| 7 | Nature Human Behaviour 27-country consensus-communication study (reported Aug 2024) | 2024 | 27 countries; n >10,500 | Consensus estimate/belief | U | Peer-reviewed consensus 97-99.9% | U | a P, b U, c P, d U, e U, f N/A, g U; citation details UNVERIFIED |
| 8 | Gallup US crime-trend poll | 2023 | US; n U | Directional (up/down) | Party breakdowns published | FBI UCR (official) | U | a P, b P (party), c P, d U, e N/A (not numeric), f N/A, g U |
| 9 | Mummolo et al., "Explaining Misperceptions of Crime" (working paper) | year U | US (city-level); n U | Perceived crime change; survey experiments | Not per-country | Police records (official) | U | a P, b F, c U, d U, e U, f U, g U |
| 10 | ESRI Ireland, overestimating immigration | year U | Ireland; n U | Numeric foreign-born share (est. 28% vs 22%) | U | CSO (official) | U | a P, b P (national), c U, d U, e P (~6pt; check), f U, g U |
| 11 | Birmingham 2025 UK irregular-migrant survey | 2025 | UK; n=1,147 | Numeric estimates | U | Truth source U | U | a U, b U, c P, d U, e U, f U, g U |
| 12 | Pew Religious Knowledge survey | 2019 | US; n~11,000 | Numeric shares (Muslim <5%, Jewish <5%) | Pew report (URL U) | Pew RLS 2014 / Census | U | a P, b P, c F (2019), d P (questionnaire published, U), e P, f P (~1-2%), g U |
| 13 | Alesina, Miano & Stantcheva, "Immigration and Redistribution" (REStud 2023) | fielded Nov 2017-Feb 2018 | FR, DE, IT, SE, UK, US; n~22,500 | Numeric immigrant share and characteristics | Appendix (per-country U) | Official stats | U | a P, b P (appendix, U), c F, d U, e P (presumed), f U, g U |

Reference only (fail c): Ipsos Perils of Perception 2016 (US immigrant share 33% vs 14%); Chambers, Swan & Heesacker 2013 (US income-ratio estimates); Transatlantic Trends 2013; Grey Matter 2012 (US religion shares); AIC Australia crime-perception report (older).

## Ranked shortlist (10-15)
1. Lutz & Bitschnau 2025 (Switzerland, confidence-weighted, public data): pilot needed.
2. YouGov US income-bracket estimates 2022: strong on a, c, e, f; needs wording and n.
3. Ipsos 14-country immigrant share: strong on b, e; date, wording, and truth source needed.
4. Yale US consensus item (2021-2024) plus Brazil 2022: strong on a, c, g; banded format.
5. Douenne et al. 2024 (NL income vs wealth): strong on a, e; publication status needed.
6. British Future/Ipsos UK asylum tracker 2024: strong on e; truth source ambiguous.
7. Nature Human Behaviour 27-country consensus study 2024: need citation and per-country data.
8. Gallup US crime trend 2023: directional format, weak on f.
9. ESRI Ireland immigration: year and wording needed.
10. Birmingham 2025 UK irregular migrants: truth source needed.
11. Mummolo et al. crime (US): not per-country.
12. Pew 2019 religious knowledge: fails c; a 2020+ follow-up is UNVERIFIED.
13. Alesina et al. 2023: fails c; use as design reference.

## Topic clusters (Priority 2)
- Migration: Ipsos 14-country; British Future/Ipsos asylum 2024; Birmingham 2025; ESRI Ireland; Lutz & Bitschnau 2025 (CH); Alesina et al. (2017-18, pre-2020).
- Economy/inequality: YouGov US 2022; Douenne et al. 2024 (NL); Chambers et al. 2013 (pre-2020).
- Climate/science: Yale US consensus 2021-2024; Yale/ITS Brazil 2022; Nature Human Behaviour 27-country 2024.
- Crime: Gallup US 2023; Mummolo et al. (US); AIC Australia (older).
- Religion/demography: Pew 2019 (pre-2020); Grey Matter 2012 (pre-2020); Ipsos Perils 2016 (pre-2020).
- Health: not searched.
- Priority 3 (NSF Science Indicators, ISSP, national statistics-office surveys): not searched.

## Pilot needed
Lutz & Bitschnau (tables, n, wording); Ipsos 14-country (date, wording, URL); YouGov 2022 bracket (original release, wording, n); Douenne et al. (status, wording); Yale consensus (exact question text and per-country releases); Nature Human Behaviour 27-country (citation and data); British Future asylum (truth source reconciliation).

## Deep pass update (2026-11-25, page fetches where possible)

Corrections to earlier entries:
- Ipsos 14-country immigrant-share survey is fielded Aug 2014 (11,527 interviews, 14 countries; US 32% vs 12/13%, Italy 30% vs 7%, Belgium 29% vs 10%). Fails (c). Also Perils family, excluded.
- Pew 2019 religious knowledge: topline at pewresearch.org/wp-content/uploads/sites/20/2019/07/W44-Religious-Knowledge-TOPLINE-FOR-RELEASE-CHECK-COMPLETE.pdf. Truths cited: Jews ~2% (Pew 2013), Muslims ~1% (Pew 2017). Excluded by family rule anyway.
- Lutz & Bitschnau replication data: DOI 10.7910/dvn/epx9vy, CC0. Excluded by family rule.
- Gallup US crime: 2021 national item 74% say crime up (n 823). No 2023 release found. Directional item, fails (e)/(f).
- KCL "Mistaken Britain" crime (2026): fieldwork 23-27 Mar 2026, YouGov, n 1,797 (2,164 for victimisation). Truth sources not named in page or PDF text (PDF not readable by WebFetch; binary saved).

Verified or partly verified new candidates, by domain (none passes all of a-g; status shown):

### Demography / public estimates of group sizes
1. YouGov, US adults, "estimate the share of adults in 43 groups" (Jan 14-20, 2022; 2 x n=1,000, opt-in panel, weighted to ACS 2018). Per-group figures in article text (e.g., Muslim 27% vs 1%; Transgender 21% vs 0.6%; Black 41% vs 12%; Christian 58% vs 70%; High school+ 65% vs 89%). Truth: "U.S. Census Bureau, Bureau of Labor Statistics" and others, per-group year not stated; oldest from 2009. Wording not stated (0-100% range). Status: PARTLY VERIFIED. Criteria: a P (mixed official sources, not per-item named), b P (group-level, in article), c P, d F (wording not seen), e P, f P (0.6% to 70%), g U. URL: yougov.com/en-us/articles/41556-americans-misestimate-small-subgroups-population

### Consumer and macro: inflation perception
2. Michigan Survey of Consumers, perceived past 12-month inflation (median; US). Fed FEDS Note Jan 2024 reports medians (6.4% Nov 2023 vs CPI 3.1%), truth BLS CPI. Wording not on the note. Status: PARTLY VERIFIED. a P, b P (US series), c P, d F, e F (gap ~3 pts; 10 pt gap only in 2022 per note), f F (truths 3-10%), g U. URL: federalreserve.gov/econres/notes/feds-notes/inflation-perceptions-during-the-covid-pandemic-and-recovery-20240119.html
3. ECB Consumer Expectations Survey, euro area and EU countries, perceived inflation vs HICP (2022-23 onward). Per-country results published by ECB. Status: UNVERIFIED (search snippet only). Wording and n not checked.
4. Germany, ad hoc consumer survey Sept 2022: perceived inflation ~34% vs 10.0% CPI. Status: UNVERIFIED (secondary reports only; primary not found).
5. Russia, perceived inflation vs Rosstat, ratio ~1.8 (May 2022 to Oct 2025). Status: UNVERIFIED (secondary).

### Politics: women's representation
6. Burden & Ono (2020), "Ignorance is Bliss? Age, Misinformation, and Support for Women's Representation," POQ 84(4), doi 10.1093/poq/nfaa059. US; overestimate of women in Congress/state legislatures; truth from official counts (not checked). Wording not verified. Status: PARTLY VERIFIED (abstract and RIETI working paper 20-E-066; full text PMC8177847 not fetched). a P (presumed), b U (per-state/per-group in paper), c P, d U, e U, f U, g U.
7. Abacus Data / Equal Voice, Canadians estimate women hold 31% of House of Commons seats vs actual ~26%; 60% overestimate. Date not shown. Status: UNVERIFIED (search snippet).

### Health
8. New Zealand, perceived vs actual daily smoking prevalence (nationally representative, 15+, 2023), Health Promotion/Health NZ, doi 10.60967/healthnz.26525284. Significant misperception reported. Status: PARTLY VERIFIED (summary page only; n, wording, per-group figures in full report, not fetched). Criteria: a P (NZ Health Survey, presumed), b U, c P, d U, e U, f U, g U.

### Science
9. NSF/NCSES Science and Engineering Indicators 2024, public knowledge. (a) Wellcome Global Monitor 2020 perceived science knowledge, 15 countries, n about 1,000 each: fails (a), not checkable truth. (b) Pew ATP Wave 79 (Nov 2020) items: control-group item 60% correct; hypothesis item 50% correct; US only; "Not sure" offered; per-country not provided. Tables: nsb20244-tabpps-003/004 and figure nsb20244-figpps-008 (xlsx/pdf). Status: VERIFIED (fetched). Pew items: a P (expert method), b U (US only), c P, d P (wording partly), e F/N/A, f N/A, g U (not sure share not reported).

### Crime
10. Annenberg Constitution Day Civics Survey, 2025 edition (SSRS panel; Aug 2025 knowledge wave n=1,684; +/-3.5 pts). Open recall items: 70% name three branches (truth = Constitution); 79% name freedom of speech; 21% wrongly say the First Amendment covers arms. Topline: annenbergpublicpolicycenter.org/wp-content/uploads/Constitution_Day_Topline_2025.pdf. Status: VERIFIED for summary figures; question wording not on page (topline not fetched). Criteria: a P (constitutional text), b P (US, subgroups in topline), c P, d U, e F (no per-country gap concept), f N/A (open recall), g U (no DK offered; "cannot name" 13-18%).

### Institutional knowledge: out of scope so far
- Afrobarometer, LAPOP, Latinobarometro, Arab Barometer, Asian Barometer: searches found no numeric estimate items compared with official statistics. Excluded (no candidates found).
- OECD PIAAC / ALL self-assessed numeracy vs measured skills: self-ratings, not estimates of a societal statistic. Excluded.
- Global Findex: not found in search. UNVERIFIED.
- Kekst CNC 2020 COVID death-toll survey (6 countries): not found. UNVERIFIED.
- Ipsos Attitudes to Ageing 2025 (32 countries, under-75s estimate share aged 65+, fieldwork 24 Jan-7 Feb 2025, n 23,745): PDF returned binary to WebFetch; saved locally, not readable. Status: UNVERIFIED. Note: Ipsos product, close to Perils design; treat as in-family.

### Excluded per coordinator filter
Ipsos Perils (all waves), Ipsos Earth Day, Ipsos Royaumont, Eurobarometer, Dechezleprêtre et al., Gapminder, ESS, Alesina/Miano/Stantcheva, Hopkins/Sides/Citrin, Pew religious composition (incl. Pew 2019), Transatlantic Trends, ISSP, British Future/Ipsos asylum and immigrant-share items, Yale climate consensus, Lutz & Bitschnau.

### Result against target
- Target was 30 candidates passing a-g with status. Verified or partly verified candidates found: 10. None passes all seven criteria on verified evidence. Main gaps: (d) verbatim wording is missing from almost every page fetched; (g) DK shares are rarely reported; (b) per-country tables are often in PDFs that WebFetch could not read.
- Domains with nothing verified: health (beyond NZ smoking), health/nutrition WHO STEPS, financial literacy, technology and consumption, environment, geography and everyday knowledge, LatAm/Africa/Arab/Asian barometers.
- Best next pulls: YouGov 2022 topline (wording), Annenberg 2025 topline, NZ Health Promotion full report (DOI above), ECB CES per-country inflation perception tables, Burden & Ono full text.

## Correction (per user): six shortlist candidates kept in results

The following were listed as excluded above but are reinstated (they remain in the results, with the status noted):
- Lutz & Bitschnau 2025 (Switzerland; numeric estimates with confidence ratings). Status: PARTLY VERIFIED (Dataverse DOI 10.7910/dvn/epx9vy, CC0; item wording and n not shown).
- YouGov US income-bracket estimates 2022 (banded). Status: PARTLY VERIFIED (via Statista/WEF summaries only).
- Ipsos 14-country immigrant share. Status: fielded Aug 2014, so FAILS (c). Figures verified through secondary sources (CaixaBank, EUobserver), not the Ipsos primary.
- Yale climate consensus (US 2021-2026, Brazil 2022). Status: PARTLY VERIFIED (US item text and band results from search summaries; Yale PDF not fetched).
- Douenne, Sund & van der Weele 2024 (Netherlands, income vs wealth top shares). Status: UNVERIFIED (search snippet only; publication status unknown).
- British Future/Ipsos UK asylum-share tracker 2024. Status: UNVERIFIED primary (secondary reports; truth sources disagree, 7% vs ~9%).

## Question-type coverage (deep pass candidates)

| Type | Example candidates | Domains |
|---|---|---|
| A. Numeric share of population or group | YouGov 43 groups (2022); Ipsos 14-country (2014, fails c); British Future asylum share (2024); Douenne et al. income/wealth shares (2024) | demography; migration; economics |
| B. Banded share or categorical range | YouGov income brackets (2022); Yale 6-band consensus (2021-2026); Pew 2019 religious knowledge bands (fails c, excluded family) | economics; climate/science; religion |
| C. Directional trend judgement | Gallup crime rising (2021; no 2023 release found); KCL "increased/decreased since 2010" (2026) | crime |
| D. Open-recall factual knowledge | Annenberg Constitution civics survey (2025) | civics/institutions |
| E. Multiple-choice factual knowledge | Pew ATP Wave 79 science items (2020; via NSF SEI 2024) | science |
| F. Self-rated knowledge or skill | Wellcome Global Monitor perceived science knowledge (2020, 15 countries; no checkable truth, fails a); PIAAC/ALL self-assessed numeracy (excluded: truth is a measured test, not a societal statistic) | science |
| G. Perceived price change (numeric) | Michigan SCA perceived past inflation (US, medians, truth CPI); ECB Consumer Expectations (euro area, UNVERIFIED); Germany ad hoc 2022 (UNVERIFIED) | economics |
| H. Numeric estimate with confidence rating | Lutz & Bitschnau 2025 | migration |
| I. Perceived prevalence of a behaviour (knowledge of others) | NZ perceived vs actual daily smoking (2023, PARTLY VERIFIED) | health |
| J. Numeric share of legislative seats | Burden & Ono 2020 (US, PARTLY VERIFIED); Abacus/Equal Voice Canada (UNVERIFIED) | politics |

Distinct question types with at least one candidate: 10 (A through J). Types with a verified or partly verified candidate: A, B, C, D, E, G, H, I, J (9; F has verified self-rating data but fails a for truth). Domains covered: demography, migration, economics, crime, civics/institutions, science, religion, health, politics, climate.

No candidate passes all seven criteria on verified evidence. The strongest new question-type contributions are D (Annenberg, verified), E (Pew/NSF items, verified), I (NZ smoking perception, partly verified), and H (Lutz, partly verified).
