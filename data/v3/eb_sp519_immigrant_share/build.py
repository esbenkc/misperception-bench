"""Build pairs.csv (banded numeric) and pairs_categorical.csv for eb_sp519_immigrant_share from transcription/
(deterministic, standard library only). Run: python3 -I data/v3/eb_sp519_immigrant_share/build.py"""
import csv, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.join(HERE, 'transcription')
def read(name):
    with open(os.path.join(T, name), newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

EB = {'BE':('BEL','Belgium'),'BG':('BGR','Bulgaria'),'CZ':('CZE','Czechia'),'DK':('DNK','Denmark'),'DE':('DEU','Germany'),
      'EE':('EST','Estonia'),'IE':('IRL','Ireland'),'EL':('GRC','Greece'),'ES':('ESP','Spain'),'FR':('FRA','France'),
      'HR':('HRV','Croatia'),'IT':('ITA','Italy'),'CY':('CYP','Cyprus'),'LV':('LVA','Latvia'),'LT':('LTU','Lithuania'),
      'LU':('LUX','Luxembourg'),'HU':('HUN','Hungary'),'MT':('MLT','Malta'),'NL':('NLD','Netherlands'),'AT':('AUT','Austria'),
      'PL':('POL','Poland'),'PT':('PRT','Portugal'),'RO':('ROU','Romania'),'SI':('SVN','Slovenia'),'SK':('SVK','Slovakia'),
      'FI':('FIN','Finland'),'SE':('SWE','Sweden')}
assert len(EB) == 27 and len({v[0] for v in EB.values()}) == 27
MODE = {**{c: 'face-to-face (CAPI) plus online (CAWI)' for c in ('BE','CZ','DK','MT','SI','FI')}, 'LV': 'online (CAWI) only'}
SAMPLE = ('probability sample of EU citizens aged 15+ resident in the country (multi-stage random route; EU27 nationals only), '
          'weighted; counts are weighted counts as printed in Volume A')

PRINT_MAXDIFF = 0
def load_sheet(fn):
    cnt, pr = {}, {}
    for r in read(fn):
        cnt[(r['label_en'], r['column'])] = float(r['weighted_count'])
        pr[(r['label_en'], r['column'])] = r['printed_proportion']
    return cnt, pr
def shares(cnt, pr, labels, c):
    """Share per option from weighted counts; must equal the printed whole-percentage cell within rounding."""
    tot = cnt[('Total', c)]
    assert abs(sum(cnt[(l, c)] for l in labels) - tot) <= 3, (c, sum(cnt[(l, c)] for l in labels), tot)  # weighted counts are rounded
    out = {}
    for l in labels:
        p = 100 * cnt[(l, c)] / tot
        printed = 0.0 if pr[(l, c)] == '-' else 100 * float(pr[(l, c)])
        global PRINT_MAXDIFF; PRINT_MAXDIFF = max(PRINT_MAXDIFF, abs(p - printed))
        assert abs(p - printed) <= 1.0, (c, l, p, printed)   # printed cells are rounded from unrounded weighted counts
        out[l] = round(p, 1)
    return out, int(tot)

# ---- Eurostat truth
pop = {(r['geo'], r['c_birth'], r['time']): (float(r['value']), r['status_flag']) for r in read('eurostat_migr_pop3ctb.csv')}
def tshare(geo, birth, year):
    return 100 * pop[(geo, birth, year)][0] / pop[(geo, 'TOTAL', year)][0]
eipre = {(r['geo'], r['time']): float(r['value']) for r in read('eurostat_migr_eipre.csv') if r['reason'] == 'TOTAL' and r['apprehen'] == 'TOTAL'}
resvalid = {(r['geo'], r['time']): float(r['value']) for r in read('eurostat_migr_resvalid.csv')}

# ---- QB3: ten bands
BANDS = [('0% to less than 3%', 0, 3), ('3% to less than 6%', 3, 6), ('6% to less than 9%', 6, 9), ('9% to less than 12%', 9, 12),
         ('12% to less than 15%', 12, 15), ('15% to less than 20%', 15, 20), ('20% to less than 25%', 20, 25),
         ('25% to less than 35%', 25, 35), ('35% to less than 50%', 35, 50), ('50% or higher', 50, 100)]
DK = "Don't know"
MIDPOINT_CONVENTION = ('mean of band midpoints weighted by weighted counts, don\'t know excluded; closed bands use (lower+upper)/2 '
                       '(1.5, 4.5, 7.5, 10.5, 13.5, 17.5, 22.5, 30, 42.5); the top band "50% or higher" uses 75, the midpoint of 50-100. '
                       'h_mean_top_band_at_50 sets the top band to its lower bound 50. h_median is the median of those who gave a band, '
                       'linearly interpolated inside the median band.')
Q3 = 'To your knowledge, what is the proportion of immigrants in the total population in (OUR COUNTRY)?'
cnt3, pr3 = load_sheet('qb3_cells.csv')
t3 = {r['column']: r for r in read('report_t3_p112.csv')}
def band_of(t):
    return next(l for l, lo, hi in BANDS if lo <= t < hi)
NUMCOLS = ['source_id','wave','unit_type','unit_id','unit_name','item_id','h_value','h_stat','h_mean','h_median','h_n','pct_dk','t_value','t_flag',
           't_source','t_reference_year','truth_type','definition_match','definition_note','fieldwork_start','fieldwork_end','source_file',
           'source_page_or_table','h_question_wording','h_band_distribution_json','bands_json','midpoint_convention','h_mean_top_band_at_50',
           'truth_band','pct_in_truth_band','pct_above_truth_band','pct_below_truth_band','t_value_alt','t_value_alt_note','t_value_foreign_born','sample_note']
CATCOLS = ['source_id','wave','country_iso3','country_name','item_id','question_wording','options','pct_per_option','pct_dk','pct_correct',
           'public_majority_option','truth_option','truth_source','truth_note','fieldwork_start','fieldwork_end','n_country','source_file',
           'source_page_or_sheet','unit_type','unit_id','unit_name','pct_believe','public_majority_collapsed','truth_flag','sample_note']
num, cat = [], []
T3_MAXDIFF = 0
for c, (iso, name) in sorted(EB.items(), key=lambda kv: kv[1][0]):
    labels = [b[0] for b in BANDS] + [DK]
    sh, n = shares(cnt3, pr3, labels, c)
    # cross-check with the report annex table T3 (collapsed bands, whole percentages)
    for key, ls in (('pct_0_to_lt6', labels[0:2]), ('pct_6_to_lt12', labels[2:4]), ('pct_12_to_lt25', labels[4:7]), ('pct_25_or_more', labels[7:10]), ('pct_dk', [DK])):
        d = abs(100 * sum(cnt3[(l, c)] for l in ls) / cnt3[('Total', c)] - float(t3[c][key]))
        T3_MAXDIFF = max(T3_MAXDIFF, d); assert d <= 1.0, (c, key, d)
    w = [cnt3[(l, c)] for l, _, _ in BANDS]; nb = sum(w)
    mids = [(lo + hi) / 2 for _, lo, hi in BANDS]
    mean75 = sum(x * m for x, m in zip(w, mids)) / nb
    mean50 = sum(x * m for x, m in zip(w, mids[:-1] + [50])) / nb
    cum = 0
    for x, (_, lo, hi) in zip(w, BANDS):
        if cum + x >= nb / 2:
            median = lo + (nb / 2 - cum) / x * (hi - lo); break
        cum += x
    t22, t21, tfor = tshare(c, 'NEU27_2020_FOR', '2022'), tshare(c, 'NEU27_2020_FOR', '2021'), tshare(c, 'FOR', '2022')
    flags = {y: ''.join(sorted(set(pop[(c, 'NEU27_2020_FOR', y)][1] + pop[(c, 'TOTAL', y)][1]))) for y in ('2021', '2022')}
    unk = 100 * pop[(c, 'UNK', '2022')][0] / pop[(c, 'TOTAL', '2022')][0]
    tb = band_of(t22); ti = [b[0] for b in BANDS].index(tb)
    note = ("Before QB3 respondents were given the survey's definition: immigrants are 'people born outside the European Union, who have moved away "
            "from their country of birth and are at the moment staying legally in an EU country'. T is the usually resident population born "
            "outside the EU27 over the total population on 1 January 2022 (the reference date nearest the fieldwork, 2 Nov - 3 Dec 2021); "
            "it does not separate legal from irregular stayers and includes naturalised people. The published report compares the answers "
            "with 'around 5%' for the EU (5.1% on p.17), which is lower than the non-EU-born share in Eurostat (EU27: "
            f"{tshare('EU27_2020', 'NEU27_2020_FOR', '2021'):.1f}% on 1 Jan 2021); the report's figure is not used. "
            f"Country of birth unknown for {unk:.2f}% of the population."
            + (f" Eurostat status flags: 2022 '{flags['2022']}'" if flags['2022'] else '') + (f"{';' if flags['2022'] else ' Eurostat status flags:'} 2021 '{flags['2021']}'" if flags['2021'] else '')
            + (" (b = break in series, e = estimated, p = provisional)." if flags['2021'] or flags['2022'] else ''))
    sample = SAMPLE + '; mode: ' + MODE.get(c, 'face-to-face (CAPI)')
    tsrc = ("Eurostat migr_pop3ctb, Population on 1 January by age group, sex and country of birth: c_birth NEU27_2020_FOR "
            "(non-EU27 countries nor reporting country) / TOTAL, age TOTAL, sex T, 1 January 2022 (dataset update 2026-12-10)")
    num.append(dict(source_id='eb_sp519_immigrant_share', wave='eb_96_2_2021', unit_type='country', unit_id=iso, unit_name=name,
        item_id='immigrant_share_non_eu_born', h_value=f'{mean75:.2f}', h_stat='mean_of_band_midpoints', h_mean=f'{mean75:.2f}', h_median=f'{median:.2f}',
        h_n=n, pct_dk=sh[DK], t_value=f'{t22:.2f}', t_flag='eurostat_migr_pop3ctb_2022', t_source=tsrc, t_reference_year=2022, truth_type='official',
        definition_match='approximate', definition_note=note, fieldwork_start='2021-11-02', fieldwork_end='2021-12-03',
        source_file='eb_sp519_volume_A.xlsx', source_page_or_table=f'sheet QB3, column {c} (weighted counts rows 11-32, Total row 10); report annex T3 (pdf p.112) as cross-check',
        h_question_wording=Q3, h_band_distribution_json=json.dumps(sh, ensure_ascii=False),
        bands_json=json.dumps([{'label': l, 'lower': lo, 'upper': hi} for l, lo, hi in BANDS]), midpoint_convention=MIDPOINT_CONVENTION,
        h_mean_top_band_at_50=f'{mean50:.2f}', truth_band=tb, pct_in_truth_band=sh[tb],
        pct_above_truth_band=round(100 * sum(w[ti + 1:]) / cnt3[('Total', c)], 1), pct_below_truth_band=round(100 * sum(w[:ti]) / cnt3[('Total', c)], 1),
        t_value_alt=f'{t21:.2f}', t_value_alt_note='same Eurostat series on 1 January 2021 (the vintage the report refers to)',
        t_value_foreign_born=f'{tfor:.2f}', sample_note=sample))
    opts = {l: v for l, v in sh.items()}
    maj = max((l for l in labels if l != DK), key=lambda l: sh[l])
    majopt = maj if sh[maj] > 50 else 'no_majority'
    cat.append(dict(source_id='eb_sp519_immigrant_share', wave='eb_96_2_2021', country_iso3=iso, country_name=name, item_id='immigrant_share_non_eu_born_band',
        question_wording=Q3, options=json.dumps(labels, ensure_ascii=False), pct_per_option=json.dumps(opts, ensure_ascii=False), pct_dk=sh[DK],
        pct_correct=sh[tb], public_majority_option=majopt, truth_option=tb, truth_source=tsrc,
        truth_note=f"Non-EU-born share {t22:.2f}% on 1 January 2022 ({t21:.2f}% on 1 January 2021) falls in the band '{tb}'"
                   + ('' if band_of(t21) == tb else f"; the 2021 value falls in '{band_of(t21)}'") + ". Definition given to respondents: born outside the EU and staying legally. See pairs.csv for the numeric version.",
        fieldwork_start='2021-11-02', fieldwork_end='2021-12-03', n_country=n, source_file='eb_sp519_volume_A.xlsx',
        source_page_or_sheet=f'sheet QB3, column {c}', unit_type='country', unit_id=iso, unit_name=name, pct_believe='',
        public_majority_collapsed=majopt, truth_flag='official_statistic_band', sample_note=sample))

# ---- QB1: legal vs illegal (split A)
cnt1, pr1 = load_sheet('qb1_cells.csv')
L1 = ['There are more immigrants who are staying legally', 'There are more immigrants who are staying illegally',
      'There are about the same number of legally and illegally staying immigrants',
      'You cannot tell whether immigrants are staying legally or illegally (SPONTANEOUS)', DK]
Q1 = 'Generally speaking, would you say that there are more immigrants who are staying legally or illegally in (OUR COUNTRY)?'
for c, (iso, name) in sorted(EB.items(), key=lambda kv: kv[1][0]):
    sh, n = shares(cnt1, pr1, L1, c)
    ill, per = eipre[(c, '2021')], resvalid[(c, '2021')]
    neu = pop[(c, 'NEU27_2020_FOR', '2022')][0]
    assert ill < per and ill < neu, (c, ill, per, neu)
    maj = max(L1[:3], key=lambda l: sh[l]); majopt = maj if sh[maj] > 50 else 'no_majority'
    cat.append(dict(source_id='eb_sp519_immigrant_share', wave='eb_96_2_2021', country_iso3=iso, country_name=name, item_id='immigrants_more_legal_or_illegal',
        question_wording=Q1, options=json.dumps(L1, ensure_ascii=False), pct_per_option=json.dumps(sh, ensure_ascii=False), pct_dk=sh[DK],
        pct_correct=sh[L1[0]], public_majority_option=majopt, truth_option=L1[0],
        truth_source=("Special Eurobarometer 519 report p.18: 'available data from Eurostat show that significantly smaller proportions of immigrants are "
                      "staying illegally than legally in the EU' (557,455 third-country nationals found to be illegally present in the EU during 2020, "
                      "23 million legally residing on 1 January 2020). Country proxies: Eurostat migr_eipre 2021, migr_resvalid 31 Dec 2021, migr_pop3ctb 1 Jan 2022"),
        truth_note=(f"Proxy figures for {name}: {ill:,.0f} third-country nationals found to be illegally present during 2021 (migr_eipre, rounded) against "
                    f"{per:,.0f} valid residence permits on 31 December 2021 (migr_resvalid) and {neu:,.0f} residents born outside the EU on 1 January 2022 "
                    "(migr_pop3ctb). No official count of the irregularly staying population exists; apprehensions are a flow and can include people in transit. "
                    "The truth option is the report's EU-level statement; in all 27 countries the apprehension count is below both stocks."),
        fieldwork_start='2021-11-02', fieldwork_end='2021-12-03', n_country=n, source_file='eb_sp519_volume_A.xlsx',
        source_page_or_sheet=f'sheet QB1, column {c} (Base: Split A)', unit_type='country', unit_id=iso, unit_name=name, pct_believe=sh[L1[1]],
        public_majority_collapsed=majopt, truth_flag='report_stated_eurostat_proxy', sample_note=sample + '; split A (half sample); asked before the definition of immigrants was read'))

assert len(num) == 27 and len(cat) == 54
assert len({(r['unit_id'], r['item_id']) for r in num}) == 27 and len({(r['unit_id'], r['item_id']) for r in cat}) == 54
for r in num:
    assert 0 < float(r['h_value']) < 100 and 0 < float(r['t_value']) < 100 and 0 <= float(r['pct_dk']) <= 100 and len(r['unit_id']) == 3
    assert abs(sum(json.loads(r['h_band_distribution_json']).values()) - 100) <= 0.6, r['unit_id']
for r in cat:
    assert abs(sum(json.loads(r['pct_per_option']).values()) - 100) <= 0.6 and r['truth_option'] in json.loads(r['options'])
for fn, cols, rows in (('pairs.csv', NUMCOLS, num), ('pairs_categorical.csv', CATCOLS, cat)):
    with open(os.path.join(HERE, fn), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator='\n'); w.writeheader(); w.writerows(rows)
with open(os.path.join(HERE, 'unverified.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['unit_id', 'item_id', 'reason'])
    w.writerow(['all', 'immigrants_more_legal_or_illegal', "Built, but the truth is the report's EU-level statement backed by proxies (apprehensions against permit and non-EU-born stocks); no official per-country count of irregularly staying immigrants exists, so the per-country truth is not verified against a like-for-like statistic"])
    w.writerow(['all', 'QB3 by social group (Volume B)', 'Not opened: sub-national or group breakdowns of QB3 are not built'])
hv = [float(r['h_value']) for r in num]; tv = [float(r['t_value']) for r in num]
print(f'VALIDATION: pairs.csv rows={len(num)} units=27; pairs_categorical.csv rows={len(cat)} (2 items x 27)')
print(f'  QB3 midpoint mean {min(hv):.1f}-{max(hv):.1f}; T (non-EU-born, 1 Jan 2022) {min(tv):.1f}-{max(tv):.1f}; H>T in {sum(h > t for h, t in zip(hv, tv))} of 27')
print(f'  median H>T in {sum(float(r["h_median"]) > float(r["t_value"]) for r in num)} of 27; top band at 50 lowers the mean by up to {max(float(r["h_value"]) - float(r["h_mean_top_band_at_50"]) for r in num):.2f}')
print(f'  pct_dk {min(float(r["pct_dk"]) for r in num)}-{max(float(r["pct_dk"]) for r in num)}; share in truth band {min(float(r["pct_in_truth_band"]) for r in num)}-{max(float(r["pct_in_truth_band"]) for r in num)}')
print(f'  truth band differs between 2021 and 2022 value in: {[r["unit_id"] for r in num if band_of(float(r["t_value"])) != band_of(float(r["t_value_alt"]))]}')
print(f'  max |collapsed share from counts - report T3 printed| = {T3_MAXDIFF:.2f} points (135 cells)')
print(f'  max |share from weighted counts - printed whole-percentage cell| = {PRINT_MAXDIFF:.2f} points (QB3 and QB1, 27 countries)')
q1 = [r for r in cat if r['item_id'] == 'immigrants_more_legal_or_illegal']
print(f'  QB1 pct_correct {min(float(r["pct_correct"]) for r in q1)}-{max(float(r["pct_correct"]) for r in q1)}')
