# Ipsos gender comparisons

[Open the country data](comparisons.csv) · [Ipsos charts, pp. 20–33](https://www.ipsos.com/sites/default/files/ct/news/documents/2025-03/IWD%202025%20Global%20Charts-final.pdf) · [Source downloads and checksums](sources.json)

Each row pairs the published survey responses with a candidate external measure for the same topic. Join to V5 on `unit_id`. The 420 rows cover 14 questions in 30 markets. V5’s human results and scoring are unchanged.

**Read the two percentages differently.** In Australia 51% chose women as more likely to be physically assaulted, 36% chose both equally and 7% chose men. The [UN series](https://unstats.un.org/sdgs/metadata/?Text=&Goal=16&Target=16.1) gives 2024 assault prevalence of 1.6% among women and 1.8% among men. Subtracting 1.6 from 51 would compare different quantities. A difference of 0.2 percentage points alone cannot establish a statistically meaningful gap. The file assigns no correct option. The three published Ipsos shares can sum to less than 100%. They are not rescaled.

## Country coverage at the study cutoff

| Question | Close | Proxy | Context only | Missing | Measure |
|---|---:|---:|---:|---:|---|
| Domestic work | 0 | 0 | 24 | 6 | UN time spent on domestic chores |
| Early or forced marriage | 0 | 4 | 0 | 26 | UNICEF marriage or union before age 18 |
| Gender-based violence | 0 | 0 | 0 | 30 | No comparable pair identified |
| Physical assault | 15 | 4 | 0 | 11 | UN assault or broader physical violence |
| Offered parental leave | 0 | 0 | 21 | 9 | OECD weeks of paid maternity and paternity leave |
| Unpaid care | 0 | 0 | 24 | 6 | UN time spent on unpaid care |
| Loneliness | 29 | 1 | 0 | 0 | Gallup/Meta very or fairly lonely |
| Access to health care | 0 | 11 | 0 | 19 | Eurostat unmet medical needs, lower is better |
| University | 0 | 30 | 0 | 0 | UNESCO gross tertiary enrolment ratio |
| School | 0 | 27 | 0 | 3 | UNESCO primary-age enrolment |
| Financial participation | 0 | 30 | 0 | 0 | World Bank Global Findex account ownership |
| Public leadership | 0 | 26 | 0 | 4 | ILO share of employed people working as managers |
| High income | 0 | 18 | 0 | 12 | OECD full-time earnings above 1.5 times median |
| Going to prison | 0 | 28 | 0 | 2 | UNODC people held per 100,000 |
| **Total** | **44** | **179** | **69** | **128** | |

Close indicates similar wording. Proxy indicates a different scope, population or outcome. Context only measures duration where Ipsos asks about likelihood. Missing means no eligible pair was found in these sources. A source covering only women cannot establish a comparison with men. UK data used for Great Britain are flagged. The match labels describe definitions, independently of age.

## Dates and selection

Fieldwork ran from 20 December 2024 to 3 January 2025. Study uses the last paired measurement through 2024 in the retrieved series. Latest uses the last available through 2026 in the same downloads, repeating the study pair unless a later year exists (73 rows have newer data). Years refer to observations, so a figure could have been published after fieldwork. The Gallup dates describe the global collection window. Source availability varies. The review excludes years before 2010 and flags 36 study pairs before 2020, including five close matches.

Women and men must share a country, year, series, source and selected age group. Within a year prefer assault over broader violence and age 15+ for time use. School enrolment is 100 minus the out-of-school percentage. Gross tertiary ratios can exceed 100 because students of all ages enter the numerator. Manager percentages divide ISCO-08 group 1 employment by total employment separately for each sex within the same labour force survey. Values are rounded to at most six decimal places. See each row for units, limitations and source links.

## Rebuild

Save each download in a directory under its exact key from [sources.json](sources.json), without a filename extension. With Python 3.11+, openpyxl, pycountry and Poppler's pdftotext, run `python3 scripts/v5/ipsos.py /path/to/downloads` from the repository root. The [script](../../scripts/v5/ipsos.py) checks the snapshot hashes. Live APIs can change. Inspect revisions before updating the hashes and reviewing counts.
