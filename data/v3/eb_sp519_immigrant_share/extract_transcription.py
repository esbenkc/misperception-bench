"""One-off extraction for eb_sp519_immigrant_share (needs data/raw/v3/eb_sp519_immigrant_share/, gitignored).
Writes transcription/qb3_cells.csv and qb1_cells.csv (every cell of sheets QB3 and QB1 of the Volume A workbook, long format)
and transcription/eurostat_*.csv (the Eurostat JSON-stat downloads flattened).
Run: uv run --with openpyxl,pymupdf python -I data/v3/eb_sp519_immigrant_share/extract_transcription.py
build.py needs only the files in transcription/."""
import csv, json, os, itertools
import openpyxl
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.normpath(os.path.join(HERE, '..', '..', 'raw', 'v3', 'eb_sp519_immigrant_share'))
wb = openpyxl.load_workbook(os.path.join(RAW, 'eb_sp519_volume_A.xlsx'), read_only=True, data_only=True)

def sheet_cells(name):
    rows = [list(r) for r in wb[name].iter_rows(values_only=True)]
    hi = next(i for i, r in enumerate(rows) if len(r) > 3 and r[3] == 'BE')
    header = [(' '.join(str(c).split()) if c is not None else None) for c in rows[hi]]
    out = []; i = hi + 1
    total = rows[i]; assert total[1] == 'Total', total[:3]
    for j in range(2, len(header)):
        out.append([name, 'Total', 'Total', header[j], total[j], '', f'row {i + 1}'])
    i += 1
    while i + 1 < len(rows) + 1 and i < len(rows):
        fr = rows[i]
        if fr[1] is None: i += 1; continue
        en = rows[i + 1]
        for j in range(2, len(header)):
            out.append([name, fr[1], en[1], header[j], fr[j], en[j], f'rows {i + 1}-{i + 2}'])
        i += 2
    return out

for name, fn in (('QB3', 'qb3_cells.csv'), ('QB1', 'qb1_cells.csv')):
    cells = sheet_cells(name)
    with open(os.path.join(HERE, 'transcription', fn), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['sheet', 'label_fr', 'label_en', 'column', 'weighted_count', 'printed_proportion', 'sheet_rows']); w.writerows(cells)
    print(name, len(cells), 'cells')

def flatten(fn, out):
    d = json.load(open(os.path.join(RAW, fn)))
    ids = d['id']; cats = []
    for k in ids:
        idx = d['dimension'][k]['category']['index']
        cats.append([c for c, _ in sorted(idx.items(), key=lambda kv: kv[1])])
    rows = []
    for n, combo in enumerate(itertools.product(*cats)):
        v = d['value'].get(str(n))
        if v is not None:
            rows.append(list(combo) + [v, d.get('status', {}).get(str(n), '')])
    with open(os.path.join(HERE, 'transcription', out), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(ids + ['value', 'status_flag']); w.writerows(rows)
    print(out, len(rows), 'values; dataset updated', d.get('updated'))
flatten('eurostat_migr_pop3ctb_2021_2022.json', 'eurostat_migr_pop3ctb.csv')
flatten('eurostat_migr_eipre_2020_2021.json', 'eurostat_migr_eipre.csv')
flatten('eurostat_migr_resvalid_2020_2021.json', 'eurostat_migr_resvalid.csv')

# Report annex table T3 (pdf p.112): the four collapsed QB3.1 bands and Don't know per country (whole percentages), cross-check only.
import re
import pymupdf
doc = pymupdf.open(os.path.join(RAW, 'eb_sp519_report_en.pdf'))
lines = [l.strip() for l in doc[111].get_text().splitlines() if l.strip()]
codes = ['EU27','BE','BG','CZ','DK','DE','EE','IE','EL','ES','FR','HR','IT','CY','LV','LT','LU','HU','MT','NL','AT','PL','PT','RO','SI','SK','FI','SE']
t3 = []
for c in codes:
    i = lines.index(c)
    nums = lines[i + 1:i + 10]
    assert all(re.fullmatch(r'-?\d+', n) for n in nums), (c, nums)
    t3.append([c, nums[0], nums[2], nums[4], nums[6], nums[8]])
with open(os.path.join(HERE, 'transcription', 'report_t3_p112.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['column', 'pct_0_to_lt6', 'pct_6_to_lt12', 'pct_12_to_lt25', 'pct_25_or_more', 'pct_dk']); w.writerows(t3)
print('report T3', len(t3), 'rows')
