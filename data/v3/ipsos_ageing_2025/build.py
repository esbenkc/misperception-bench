"""Build pairs.csv for ipsos_ageing_2025 from transcription/ (deterministic, standard library only).
Run: python3 -I data/v3/ipsos_ageing_2025/build.py"""
import csv, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.join(HERE, 'transcription')
def read(name):
    with open(os.path.join(T, name), newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

ISO = {'Argentina':'ARG','Australia':'AUS','Belgium':'BEL','Brazil':'BRA','Canada':'CAN','Chile':'CHL','Colombia':'COL','France':'FRA',
       'Germany':'DEU','Great Britain':'GBR','Hungary':'HUN','India':'IND','Indonesia':'IDN','Ireland':'IRL','Italy':'ITA','Japan':'JPN',
       'Malaysia':'MYS','Mexico':'MEX','Netherlands':'NLD','New Zealand':'NZL','Peru':'PER','Philippines':'PHL','Poland':'POL',
       'Singapore':'SGP','South Africa':'ZAF','South Korea':'KOR','Spain':'ESP','Sweden':'SWE','Switzerland':'CHE','Thailand':'THA',
       'Türkiye':'TUR','United States':'USA'}
assert len(ISO) == 32 and len(set(ISO.values())) == 32
# Methodology page (pdf p.60): approximate sample sizes and which samples are representative.
N1000 = {'AUS','BRA','CAN','FRA','DEU','GBR','ITA','JPN','NZL','PHL','ESP','USA'}
N2200 = {'IND'}
REPRESENTATIVE = {'ARG','AUS','BEL','CAN','FRA','DEU','GBR','HUN','ITA','JPN','NLD','NZL','POL','KOR','ESP','SWE','CHE','USA'}
CONNECTED = {'BRA','CHL','COL','IDN','IRL','MYS','MEX','PER','PHL','SGP','ZAF','THA','TUR'}
assert REPRESENTATIVE | CONNECTED | {'IND'} == set(ISO.values()) and not (REPRESENTATIVE & CONNECTED)
AGE_RANGE = {'IND': '18+', **{c: '18-74' for c in ('CAN','IRL','MYS','ZAF','TUR','USA')}, 'THA': '20-74', 'IDN': '21-74', 'SGP': '21-74'}

# ---- H: three readings of pdf pp. 9-11 must agree cell by cell
passes = {}
for name in ('pass1_text_order.csv', 'pass2_position.csv', 'pass3_image_read.csv'):
    d = {}
    for r in read(name):
        k = (r['item_id'], r['label'])
        assert k not in d, (name, k)
        d[k] = (int(r['mean_pct']), int(r['pdf_page']))
    assert len(d) == 99, (name, len(d))
    passes[name] = d
keys = set(passes['pass1_text_order.csv'])
disagree = [k for k in keys if len({passes[n].get(k) for n in passes}) != 1]
assert all(set(passes[n]) == keys for n in passes) and not disagree, disagree
H = {k: v for k, v in passes['pass1_text_order.csv'].items() if k[1] != 'Global Country Average'}
assert len(H) == 96 and {k[1] for k in H} == set(ISO)

# ---- T: UN WPP 2024 medium variant, single ages, 2025
pop = collections.defaultdict(dict)
for r in read('wpp2024_single_age_2025.csv'):
    pop[(r['reference_date'], r['iso3'])][int(r['age_start'])] = float(r['pop_total_thousands'])
assert len(pop) == 64 and all(sorted(v) == list(range(101)) for v in pop.values())
def share(date, iso, lo, hi):
    p = pop[(date, iso)]
    return 100 * sum(p[a] for a in range(lo, hi + 1)) / sum(p.values())

ITEMS = {  # item: (primary band, strict/alternative band, definition_match, note)
    'share_over_65': ((65, 100), (66, 100), 'approximate',
        "Question says 'over 65 years old'. T counts everyone aged 65 or older (65+, the standard old-age band; a person aged 65 and some months is over 65 years old). The strict reading 'aged 66 or older' is in t_value_alt."),
    'share_over_75': ((75, 100), (76, 100), 'approximate',
        "Question says 'over 75 years old'. T counts everyone aged 75 or older (75+). The strict reading 'aged 76 or older' is in t_value_alt."),
    'share_18_or_younger': ((0, 18), (0, 17), 'yes',
        "Question says 'aged 18 or younger'. T counts ages 0 to 18 inclusive (single-age data). The under-18 share (0-17) is in t_value_alt for reference."),
}
PAGE = {'share_over_65': 9, 'share_over_75': 10, 'share_18_or_younger': 11}
COLS = ['source_id','wave','unit_type','unit_id','unit_name','item_id','h_value','h_stat','h_mean','h_median','h_n','pct_dk','t_value','t_flag',
        't_source','t_reference_year','truth_type','definition_match','definition_note','fieldwork_start','fieldwork_end','source_file',
        'source_page_or_table','t_value_alt','t_alt_definition','t_value_midyear','sample_note']
rows = []
for (item, lab), (h, page) in sorted(H.items(), key=lambda kv: (list(ITEMS).index(kv[0][0]), ISO[kv[0][1]])):
    iso = ISO[lab]; (lo, hi), (alo, ahi), dm, note = ITEMS[item]
    assert page == PAGE[item]
    t = share('2025-01-01', iso, lo, hi)
    if iso == 'GBR':
        dm = 'approximate'
        note += " Ipsos surveyed Great Britain; the UN figure is for the United Kingdom (includes Northern Ireland, about 3% of the UK population)."
    rep = ('representative of the general adult population under 75' if iso in REPRESENTATIVE else
           'more urban, educated and/or affluent than the general population (Ipsos: the more connected segment)' if iso in CONNECTED else
           'urban India, socio-economic classes A, B and C; about 1,800 face to face and 400 online')
    n = 2200 if iso in N2200 else 1000 if iso in N1000 else 500
    rows.append(dict(source_id='ipsos_ageing_2025', wave='ipsos_global_advisor_2025_01', unit_type='country', unit_id=iso, unit_name=lab,
        item_id=item, h_value=h, h_stat='mean', h_mean=h, h_median='', h_n=n, pct_dk='', t_value=f'{t:.2f}', t_flag='un_wpp2024_medium_1jan2025',
        t_source=f"UN World Population Prospects 2024, medium variant, population by single age on 1 January 2025 (WPP2024_Population1JanuaryBySingleAgeSex_Medium_2024-2100.csv.gz): ages {lo}-{hi if hi < 100 else '100+'} over total population",
        t_reference_year=2025, truth_type='official', definition_match=dm, definition_note=note,
        fieldwork_start='2025-01-24', fieldwork_end='2025-02-07', source_file='ipsos_attitudes_to_ageing_2025.pdf',
        source_page_or_table=f'p.{page} (mean score bar chart); methodology p.60',
        t_value_alt=f"{share('2025-01-01', iso, alo, ahi):.2f}", t_alt_definition=f"ages {alo}-{ahi if ahi < 100 else '100+'}, 1 January 2025",
        t_value_midyear=f"{share('2025-07-01', iso, lo, hi):.2f}",
        sample_note=f"online adults aged {AGE_RANGE.get(iso, '16-74')}; {rep}; h_n is the approximate sample size stated by Ipsos; mean printed as a whole percentage"))
assert len(rows) == 96 and len({(r['unit_id'], r['item_id']) for r in rows}) == 96
for r in rows:
    assert 0 <= float(r['h_value']) <= 100 and 0 < float(r['t_value']) < 100 and len(r['unit_id']) == 3
    assert abs(float(r['t_value']) - float(r['t_value_midyear'])) < 0.6, r
with open(os.path.join(HERE, 'pairs.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=COLS, lineterminator='\n'); w.writeheader(); w.writerows(rows)
with open(os.path.join(HERE, 'unverified.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['unit_id', 'item_id', 'reason'])
    w.writerow(['', 'all', "No row is unverified. Open item: Ipsos's own 'actual percentage of population' values (pp. 12-14) are dot charts with no printed numbers and no named source, so they are not transcribed; per-country exact n and don't-know shares are not published"])
print(f'VALIDATION: rows={len(rows)} units={len({r["unit_id"] for r in rows})} items={len({r["item_id"] for r in rows})}')
print('  three readings (text order, position, page image): 99 cells each, disagreements: 0')
for item in ITEMS:
    rr = [r for r in rows if r['item_id'] == item]
    hv = [float(r['h_value']) for r in rr]; tv = [float(r['t_value']) for r in rr]
    print(f'  {item}: H {min(hv):.0f}-{max(hv):.0f}, T {min(tv):.1f}-{max(tv):.1f}, H>T in {sum(h > t for h, t in zip(hv, tv))} of {len(rr)}, mean |H-T| {sum(abs(h - t) for h, t in zip(hv, tv)) / len(rr):.1f}')
