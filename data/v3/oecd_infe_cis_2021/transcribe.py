"""Two independent machine readings of Table 1.3 (and Table 1.1 sample sizes) of OECD (2021), Financial Literacy
Levels in the Commonwealth of Independent States in 2021 (data/raw/v3/oecd_infe_cis_2021/oecd_cis2021.pdf).

Pass 1: pdfplumber (pdfminer) layout text.   Pass 2: PyMuPDF word boxes clustered by baseline.
Only one copy of the PDF was available, so the two passes differ by parser, not by file.
Writes transcription/table1_3_pass1_pdfplumber.csv, table1_3_pass2_pymupdf.csv, table1_3_two_pass.csv and
table1_1_n_two_pass.csv. build.py reads only the transcription files.

Run from the repo root (the PDF is an untrusted download, hence -I):
  uv run --with pdfplumber,pymupdf python -I data/v3/oecd_infe_cis_2021/transcribe.py
"""
import csv, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.normpath(os.path.join(HERE, '..', '..', 'raw', 'v3', 'oecd_infe_cis_2021', 'oecd_cis2021.pdf'))
T13_PAGE, T11_PAGE = 22, 19   # PDF pages (printed pages 21 and 18)
COLS = ['Time value of money', 'Understanding interest paid on a loan', 'Simple interest calculation',
        'Understanding correctly both simple and compound interest', 'Understanding risk and return',
        'Understanding the definition of inflation', 'Understanding risk diversification']
# rows in printed order; the two-line labels (Kyrgyz Republic, Russian Federation) print their numbers on a line
# of their own, so rows are matched by order and the label is checked where it shares the line with the numbers
ORDER = ['Armenia', 'Azerbaijan', 'Belarus', 'Kazakhstan', 'Kyrgyz Republic', 'Tajikistan', 'Uzbekistan',
         'Russian Federation', 'Average CIS']
ORDER_T11 = ['Armenia', 'Azerbaijan', 'Belarus', 'Kazakhstan', 'Kyrgyz Republic', 'Russian Federation', 'Tajikistan',
             'Uzbekistan', 'Average CIS']


def lines_plumber(page):
    import pdfplumber
    with pdfplumber.open(PDF) as p:
        return [re.sub(r'\s+', ' ', l).strip() for l in (p.pages[page - 1].extract_text(layout=True) or '').split('\n')]


def lines_mupdf(page):
    import pymupdf
    rows = {}
    for x0, y0, x1, y1, w, *_ in pymupdf.open(PDF)[page - 1].get_text('words'):
        rows.setdefault(round((y0 + y1) / 2 / 3), []).append((x0, w))
    return [' '.join(w for _, w in sorted(v)) for _, v in sorted(rows.items())]


def parse_t13(lines):
    found = []
    for l in lines:
        m = re.match(r'^(.*?)\s*((?:\d{1,2}\.\d%(?:\s+|$)){7})$', l)
        if m:
            found.append((m.group(1).strip(), [v.rstrip('%') for v in m.group(2).split()]))
    assert len(found) == len(ORDER), found
    out = {}
    for (label, vals), c in zip(found, ORDER):
        assert label == '' or label == c or c.startswith(label), (label, c)
        out[c] = vals
    return out


def parse_t11(lines):
    found = []
    for l in lines:
        m = re.match(r'^(.*?)\s*(\d{4})\s+(\d{1,2}\.\d)\s+(\d\.\d)\s+(\d\.\d)\s+(\d\.\d)$', l)
        if m:
            found.append((m.group(1).strip(), m.group(2)))
    assert len(found) == len(ORDER_T11), found
    out = {}
    for (label, n), c in zip(found, ORDER_T11):
        assert label == '' or label == c or c.startswith(label), (label, c)
        out[c] = n
    return out


def main():
    p1, p2 = parse_t13(lines_plumber(T13_PAGE)), parse_t13(lines_mupdf(T13_PAGE))
    tdir = os.path.join(HERE, 'transcription')
    os.makedirs(tdir, exist_ok=True)
    for name, d in (('table1_3_pass1_pdfplumber.csv', p1), ('table1_3_pass2_pymupdf.csv', p2)):
        with open(os.path.join(tdir, name), 'w', newline='') as f:
            w = csv.writer(f, lineterminator='\n'); w.writerow(['country'] + COLS)
            for c in ORDER: w.writerow([c] + d[c])
    dis = 0
    with open(os.path.join(tdir, 'table1_3_two_pass.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['country', 'column', 'pass1_pdfplumber', 'pass2_pymupdf', 'agree'])
        for c in ORDER:
            for i, col in enumerate(COLS):
                dis += p1[c][i] != p2[c][i]
                w.writerow([c, col, p1[c][i], p2[c][i], 'yes' if p1[c][i] == p2[c][i] else 'NO'])
    n1, n2 = parse_t11(lines_plumber(T11_PAGE)), parse_t11(lines_mupdf(T11_PAGE))
    with open(os.path.join(tdir, 'table1_1_n_two_pass.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['country', 'n_pass1_pdfplumber', 'n_pass2_pymupdf', 'agree'])
        for c in ORDER_T11: w.writerow([c, n1[c], n2[c], 'yes' if n1[c] == n2[c] else 'NO'])
    print(f'Table 1.3: {len(ORDER)} rows x 7 cells, two-pass disagreements: {dis}; Table 1.1 n disagreements: {sum(n1[c] != n2[c] for c in ORDER_T11)}')


if __name__ == '__main__':
    main()
