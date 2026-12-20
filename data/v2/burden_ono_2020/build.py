"""Build data/v2/burden_ono_2020/pairs.csv from the CC0 replication microdata (Harvard Dataverse doi:10.7910/DVN/Q78VFF).
Run with: python3 -I data/v2/burden_ono_2020/build.py   (from the repo root)
H per unit = weighted mean and weighted median of the 0-100 slider answers (YouGov post-stratification weight
'weight'), excluding the code 998 = skipped. T: Congress = 23.7 (paper, DP p.9); states = NCSL 2019 printed percent
(transcription/ncsl_2019_pass2_curl_parse.csv, verified against pass 1)."""
import csv, json, os, sys
import pandas as pd
ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(ROOT, '..', '..', 'raw', 'v2', 'burden_ono_2020', 'Burden_Ono_POQ_replication.dta')
USPS = {'Alabama':'AL','Alaska':'AK','Arizona':'AZ','Arkansas':'AR','California':'CA','Colorado':'CO','Connecticut':'CT','Delaware':'DE','District of Columbia':'DC','Florida':'FL','Georgia':'GA','Hawaii':'HI','Idaho':'ID','Illinois':'IL','Indiana':'IN','Iowa':'IA','Kansas':'KS','Kentucky':'KY','Louisiana':'LA','Maine':'ME','Maryland':'MD','Massachusetts':'MA','Michigan':'MI','Minnesota':'MN','Mississippi':'MS','Missouri':'MO','Montana':'MT','Nebraska':'NE','Nevada':'NV','New Hampshire':'NH','New Jersey':'NJ','New Mexico':'NM','New York':'NY','North Carolina':'NC','North Dakota':'ND','Ohio':'OH','Oklahoma':'OK','Oregon':'OR','Pennsylvania':'PA','Rhode Island':'RI','South Carolina':'SC','South Dakota':'SD','Tennessee':'TN','Texas':'TX','Utah':'UT','Vermont':'VT','Virginia':'VA','Washington':'WA','West Virginia':'WV','Wisconsin':'WI','Wyoming':'WY'}

def wstats(x, w):
    x = x.astype(float); w = w.astype(float)
    mean = (x * w).sum() / w.sum()
    order = x.argsort().values
    xs, ws = x.values[order], w.values[order]
    cum = ws.cumsum() / ws.sum()
    # weighted median: average of the two values straddling 0.5 when the cut falls exactly on a boundary
    i = int((cum >= 0.5).argmax())
    med = xs[i] if cum[i] > 0.5 + 1e-12 or i == len(xs) - 1 else (xs[i] + xs[i + 1]) / 2
    return round(mean, 2), round(float(med), 1), int(len(x))

r = pd.io.stata.StataReader(RAW)
df = r.read(convert_categoricals=False)
states = r.value_labels()['inputstate']
ncsl = {row['state']: row for row in csv.DictReader(open(os.path.join(ROOT, 'transcription', 'ncsl_2019_pass2_curl_parse.csv')))}
cols = ['source_id','wave','unit_type','unit_id','unit_name','item_id','h_value','h_stat','h_mean','h_median','h_n','pct_dk','t_value','t_flag','t_source','t_reference_year','truth_type','definition_match','definition_note','fieldwork_start','fieldwork_end','source_file','source_page_or_table']
common = dict(source_id='burden_ono_2020', wave='yougov_2019_02', truth_type='official', fieldwork_start='2019-02', fieldwork_end='2019-02', source_file='Burden_Ono_POQ_replication.dta', source_page_or_table='variables followup_1 / followup_2 / weight / inputstate')
rows, unv = [], []
# Congress
v = df[df.followup_1 != 998]
m, md, n = wstats(v.followup_1, v.weight)
rows.append(dict(common, unit_type='country', unit_id='US', unit_name='United States', item_id='women_share_congress', h_value=m, h_stat='mean', h_mean=m, h_median=md, h_n=n, pct_dk=round(100 * (len(df) - n) / len(df), 2), t_value=23.7, t_flag='paper_stated_116th_congress', t_source='Burden and Ono, RIETI DP 20-E-066 p.9: 23.4% House, 25.0% Senate, 23.7% full Congress at the time of the survey (127 of 535 seats, 116th Congress; CAWP/CRS counts)', t_reference_year=2019, definition_match='yes', definition_note='share of seats held by women in the full Congress; pct_dk = share of respondents who skipped the slider (no don\'t-know option)'))
# states
for code, name in sorted(states.items(), key=lambda kv: kv[1]):
    sub = df[(df.inputstate == code) & (df.followup_2 != 998)]
    if len(sub) == 0:
        continue
    m, md, n = wstats(sub.followup_2, sub.weight)
    skipped = int(((df.inputstate == code) & (df.followup_2 == 998)).sum())
    if name not in ncsl:
        unv.append(dict(unit_id='US_' + USPS.get(name, name), unit_name=name, item_id='women_share_state_legislature', h_mean=m, h_median=md, h_n=n, reason='no state legislature in NCSL 2019 table (DC Council / territory); no truth value'))
        continue
    t = float(ncsl[name]['pct_women_printed'].rstrip('%'))
    note = 'NCSL table updated 25 Jul 2019 (fieldwork Feb 2019); printed percent used'
    if name == 'Michigan':
        note += '; NCSL prints total women 57 but chamber counts 42+11=53 and the printed 35.8% = 53/148, so the printed percent is kept'
    rows.append(dict(common, unit_type='state', unit_id='US_' + USPS[name], unit_name=name, item_id='women_share_state_legislature', h_value=m, h_stat='mean', h_mean=m, h_median=md, h_n=n, pct_dk=round(100 * skipped / (n + skipped), 2), t_value=t, t_flag='ncsl_2019', t_source='NCSL, Women in State Legislatures for 2019 (ncsl.org, updated 25 Jul 2019), Percentage of Women in the Legislature', t_reference_year=2019, definition_match='yes', definition_note=note))
with open(os.path.join(ROOT, 'pairs.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
with open(os.path.join(ROOT, 'unverified.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['unit_id','unit_name','item_id','h_mean','h_median','h_n','reason']); w.writeheader(); w.writerows(unv)
# validation
st = [r for r in rows if r['unit_type'] == 'state']
print(f"rows {len(rows)} (US 1, states {len(st)}); unverified {len(unv)}")
print('h_mean range', min(r['h_mean'] for r in rows), max(r['h_mean'] for r in rows), '| t range', min(r['t_value'] for r in rows), max(r['t_value'] for r in rows))
print('blank t:', sum(1 for r in rows if r['t_value'] in ('', None)), '| h_n min/median/max', min(r['h_n'] for r in st), sorted(r['h_n'] for r in st)[len(st)//2], max(r['h_n'] for r in st), '| states with n<30:', sum(1 for r in st if r['h_n'] < 30))
print('US row:', {k: rows[0][k] for k in ('h_mean','h_median','h_n','pct_dk','t_value')})
# unweighted check against the paper (DP p.17: mean 38%, median 35%) and all-respondent state figures
print('unweighted congress mean/median', round(v.followup_1.mean(), 1), v.followup_1.median(), '| state all-resp weighted', wstats(df[df.followup_2 != 998].followup_2, df[df.followup_2 != 998].weight))
