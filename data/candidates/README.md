# Candidate studies (v2.1 subset)

Built on the data-v2.1 branch from data-v1 (7deae0e). Nothing here is in the pairs tables.

## Rule applied
A candidate enters pairs_v21.csv or banded_v21.csv only if it has (a) a published public figure per country or group, (b) a checkable official truth with year, (c) verbatim wording, and (d) fieldwork on or after 2020. Anything missing one of these goes to unverified.csv with the reason.

## Status
- 1 Lutz and Bitschnau (Switzerland): partly verified. Benchmarks exist; per-item public figures are not tabulated; microdata restricted.
- 2 YouGov income brackets (US 2022): partly verified. Wording, sample and date confirmed; income figure in chart only; truth source not stated.
- 3 Ipsos 14-country immigrant share: fails the 2020+ rule (fielded August 2014).
- 4 Yale climate consensus: not verified (source pages not reached).
- 5 Douenne, Sund and van der Weele (2024): not verified (not fetched).
- 6 British Future/Ipsos asylum share (wave 17, 2024): partly verified. Public banded distribution confirmed from tables; truth not yet sourced.

Result: no candidate passes all criteria, so pairs_v21.csv and banded_v21.csv contain headers only.

## Pilot needs
- 1: summary statistics per item from the authors or FORS; official Swiss benchmark values with year.
- 2: chart data for the income group; the truth source named in the article.
- 6: official 2023 flow composition for the four categories, and a single truth source.
- 4 and 5: fetch and verify wording, per-group figures and truth.

## Banded items
Where a candidate is banded (6, and 4 if verified), bands are stored as JSON with a midpoint mean. The midpoint convention must be stated in the row before use.
