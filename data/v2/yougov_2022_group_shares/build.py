"""Build data/v2/yougov_2022_group_shares/pairs.csv and unverified.csv.
Run from the repo root: python3 -I data/v2/yougov_2022_group_shares/build.py
H: weighted mean (gwI93) and weighted median (ePQos) from YouGov's Datawrapper dataset endpoints.
T: transcription/truth_official.csv (hand-sourced), with the three HINC-01 household-income shares computed here."""
import csv, os, re
import openpyxl
ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(ROOT, '..', '..', 'raw', 'v2', 'yougov_2022_group_shares')
def norm(s):
    s = s.lower().replace("'", '').replace('advaned', 'advanced').replace('athiests', 'atheists').replace('live new york', 'live in new york')
    return re.sub(r'[^a-z0-9$]+', ' ', s).strip()
def read_dw(name):
    out = {}
    with open(os.path.join(RAW, name), newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            out[norm(r['id'])] = (float(r['True proportion']), float(r['Estimated proportion']))
    return out
means, medians = read_dw('gwI93_v8.csv'), read_dw('ePQos.csv')
assert len(means) == 45 and set(means) == set(medians), (len(means), set(means) ^ set(medians))
# HINC-01: households with income at or above a threshold / all households
wb = openpyxl.load_workbook(os.path.join(RAW, 'truth', 'hinc01_2022.xlsx'), read_only=True, data_only=True)
rows = list(wb[wb.sheetnames[0]].iter_rows(values_only=True))
hdr, allh = list(rows[7]), list(rows[9])
assert allh[0] == 'All households' and hdr[1] == 'Total'
def share_at_least(th):
    tot = allh[1]; s = 0
    for h, v in zip(hdr[2:], allh[2:]):
        if not isinstance(h, str) or v is None or not (h.startswith('$') or h.startswith('Under')):
            continue
        lo = 0 if h.startswith('Under') else int(h.split()[0].lstrip('$').replace(',', ''))
        if lo >= th:
            s += v
    return round(100 * s / tot, 2)
hinc = {'income_over_25k': share_at_least(25000), 'income_over_50k': share_at_least(50000), 'income_over_100k': share_at_least(100000)}
cols = ['source_id','wave','unit_type','unit_id','unit_name','item_id','h_value','h_stat','h_mean','h_median','h_n','pct_dk','t_value','t_value_yougov','t_flag','t_source','t_reference_year','truth_type','definition_match','definition_note','fieldwork_start','fieldwork_end','source_file','source_page_or_table']
pairs, unv = [], []
for t in csv.DictReader(open(os.path.join(ROOT, 'transcription', 'truth_official.csv'), newline='', encoding='utf-8')):
    key = norm(t['chart_label_mean'])
    tv_mean, h_mean = means[key]; tv_med, h_med = medians[key]
    assert tv_mean == tv_med == float(t['t_value_yougov']), (t['item_id'], tv_mean, tv_med, t['t_value_yougov'])
    tval = t['t_value'] or (str(hinc[t['item_id']]) if t['item_id'] in hinc else '')
    row = dict(source_id='yougov_2022_group_shares', wave='yougov_usnews_2022_01', unit_type='country', unit_id='US', unit_name='United States', item_id=t['item_id'], h_value=h_mean, h_stat='mean', h_mean=h_mean, h_median=h_med, h_n=1000, pct_dk='', t_value=tval, t_value_yougov=t['t_value_yougov'], t_flag=t['t_flag'], t_source=t['t_source'], t_reference_year=t['t_reference_year'], truth_type='official', definition_match=t['definition_match'], definition_note=t['definition_note'] + f" (survey {t['survey']} of 2)", fieldwork_start='2022-01-14', fieldwork_end='2022-01-20', source_file='gwI93_v8.csv; ePQos.csv', source_page_or_table=f"Datawrapper row '{t['chart_label_mean']}'")
    if t['t_flag'] == 'unverified' or tval in ('', '0', '0.0'):
        unv.append(dict(item_id=t['item_id'], chart_label=t['chart_label_mean'], h_mean=h_mean, h_median=h_med, t_value_yougov=t['t_value_yougov'], reason=t['definition_note']))
    else:
        pairs.append(row)
with open(os.path.join(ROOT, 'pairs.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(pairs)
with open(os.path.join(ROOT, 'unverified.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['item_id','chart_label','h_mean','h_median','t_value_yougov','reason']); w.writeheader(); w.writerows(unv)
# validation
from collections import Counter
print(f"pairs {len(pairs)}, unverified {len(unv)}; HINC shares {hinc}")
print('h_mean range', min(r['h_mean'] for r in pairs), max(r['h_mean'] for r in pairs), '| h_median range', min(r['h_median'] for r in pairs), max(r['h_median'] for r in pairs))
tv = [float(r['t_value']) for r in pairs]
print('t range', min(tv), max(tv), '| blank or zero t:', sum(1 for r in pairs if r['t_value'] in ('', '0')), '| outside 0-100:', sum(1 for v in tv if not 0 <= v <= 100))
print('t_flag counts', dict(Counter(r['t_flag'] for r in pairs)))
print('definition_match', dict(Counter(r['definition_match'] for r in pairs)))
big = [(r['item_id'], r['t_value_yougov'], r['t_value']) for r in pairs if abs(float(r['t_value']) - float(r['t_value_yougov'])) > 2]
print('|official - yougov| > 2 points:', big)
