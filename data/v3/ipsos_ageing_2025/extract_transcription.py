"""One-off extraction for ipsos_ageing_2025 (needs data/raw/v3/ipsos_ageing_2025/, gitignored).
Writes transcription/pass1_text_order.csv, pass2_position.csv (two independent parses of the PDF text layer, pp. 9-11)
and transcription/wpp2024_single_age_2025.csv (UN WPP 2024 medium variant, single ages, 32 survey countries, 2025).
Run: uv run --with pymupdf python -I data/v3/ipsos_ageing_2025/extract_transcription.py
build.py needs only the files in transcription/."""
import csv, gzip, io, os, re
import pymupdf
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.normpath(os.path.join(HERE, '..', '..', 'raw', 'v3', 'ipsos_ageing_2025'))
PDF = os.path.join(RAW, 'ipsos_attitudes_to_ageing_2025.pdf')
PAGES = {9: 'share_over_65', 10: 'share_over_75', 11: 'share_18_or_younger'}
doc = pymupdf.open(PDF)

# pass 1: text order. The text layer lists 33 values, then 33 labels, in the same order.
rows1 = []
for pno, item in PAGES.items():
    lines = [l.strip() for l in doc[pno - 1].get_text().splitlines() if l.strip()]
    vals = [l for l in lines if re.fullmatch(r'\d+%', l)]
    i0 = lines.index('Global Country Average')
    labs = lines[i0:i0 + 33]
    assert len(vals) == 33 and labs[-1] in ('Sweden', 'Japan'), (pno, len(vals), labs[-1])
    assert not re.search(r'\d|Country$|Mean score', ' '.join(labs[1:])), labs
    for rank, (lab, v) in enumerate(zip(labs, vals)):
        rows1.append([pno, item, rank, lab, v[:-1]])

# pass 2: position. Pair each value with the label on the same baseline in the label column (x < value x).
rows2 = []
for pno, item in PAGES.items():
    spans = []
    for b in doc[pno - 1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            t = ''.join(s['text'] for s in l['spans']).strip()
            if t:
                spans.append((l['bbox'], t))
    vals = [(b, t) for b, t in spans if re.fullmatch(r'\d+%', t)]
    xval = min(b[0] for b, _ in vals)
    labs = [(b, t) for b, t in spans if not re.fullmatch(r'\d+%', t) and b[2] < xval and b[0] > 0.25 * doc[pno - 1].rect.width]
    for b, t in sorted(vals, key=lambda x: x[0][1]):
        yc = (b[1] + b[3]) / 2
        lb, lab = min(labs, key=lambda x: abs((x[0][1] + x[0][3]) / 2 - yc))
        dy = abs((lb[1] + lb[3]) / 2 - yc)
        assert dy < 2.0, (pno, t, lab, dy)
        rows2.append([pno, item, lab, t[:-1], f'{dy:.2f}'])

for name, hdr, rows in (('pass1_text_order.csv', ['pdf_page', 'item_id', 'rank_on_page', 'label', 'mean_pct'], rows1),
                        ('pass2_position.csv', ['pdf_page', 'item_id', 'label', 'mean_pct', 'label_value_dy_pt'], rows2)):
    with open(os.path.join(HERE, 'transcription', name), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(hdr); w.writerows(rows)
print('pass1', len(rows1), 'pass2', len(rows2))

# UN WPP 2024: keep the 32 survey countries, year 2025, both reference dates.
ISO = ['ARG','AUS','BEL','BRA','CAN','CHL','COL','FRA','DEU','GBR','HUN','IND','IDN','IRL','ITA','JPN','MYS','MEX','NLD','NZL',
       'PER','PHL','POL','SGP','ZAF','KOR','ESP','SWE','CHE','THA','TUR','USA']
out = []
for fn, refdate in (('WPP2024_Population1JanuaryBySingleAgeSex_Medium_2024-2100.csv.gz', '2025-01-01'),
                    ('WPP2024_PopulationBySingleAgeSex_Medium_2024-2100.csv.gz', '2025-07-01')):
    with gzip.open(os.path.join(RAW, fn), 'rt', encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            if r['Time'] == '2025' and r['ISO3_code'] in ISO and r['Variant'] == 'Medium':
                out.append([refdate, r['ISO3_code'], r['Location'], r['AgeGrp'], r['AgeGrpStart'], r['PopTotal'], fn])
out.sort(key=lambda r: (r[0], r[1], int(r[4])))
with open(os.path.join(HERE, 'transcription', 'wpp2024_single_age_2025.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['reference_date', 'iso3', 'location', 'age_grp', 'age_start', 'pop_total_thousands', 'wpp_file']); w.writerows(out)
print('wpp rows', len(out), '(expect 32*101*2 =', 32 * 101 * 2, ')')
