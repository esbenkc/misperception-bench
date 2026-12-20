"""Two independent machine readings of Table 3 (and Table 1 sample sizes) of the OECD/INFE 2020 report.

Pass 1: pdfplumber (pdfminer) layout text of the Wayback copy  (data/raw/v3/oecd_infe_2020/oecd2020_wayback.pdf).
Pass 2: PyMuPDF word boxes, clustered by baseline, of the oecd.org copy
        (data/raw/v3/oecd_infe_2020/oecd_infe_2020_adult_financial_literacy.pdf; different file, different parser).
Writes transcription/table3_pass1_pdfplumber.csv, table3_pass2_pymupdf.csv, table3_two_pass.csv and
table1_n_two_pass.csv. build.py reads only the transcription files, so it needs no third-party package.

Run from the repo root (raw PDFs are untrusted downloads, hence -I):
  uv run --with pdfplumber,pymupdf python -I data/v3/oecd_infe_2020/transcribe.py
"""
import csv, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.normpath(os.path.join(HERE, '..', '..', 'raw', 'v3', 'oecd_infe_2020'))
PDF1 = os.path.join(RAW, 'oecd2020_wayback.pdf')
PDF2 = os.path.join(RAW, 'oecd_infe_2020_adult_financial_literacy.pdf')
T3_PAGE, T1_PAGE = 22, 17   # PDF page numbers (printed pages 20 and 15)

COLS = ['Time value of money', 'Understanding interest paid on a loan', 'Simple interest calculation',
        'Understanding correctly both simple and compound interest', 'Understanding risk and return',
        'Understanding the definition of inflation', 'Understanding risk diversification']
# first token(s) of the printed row label -> country name used in this folder
T3_LABELS = {'Austria': 'Austria', 'Bulgaria': 'Bulgaria', 'Colombia **': 'Colombia', 'Croatia': 'Croatia',
             'Czech': 'Czech Republic', 'Estonia': 'Estonia', 'France': 'France', 'Georgia': 'Georgia',
             'Germany': 'Germany', 'Hong Kong,': 'Hong Kong, China', 'Hungary': 'Hungary', 'Indonesia': 'Indonesia',
             'Italy': 'Italy', 'Korea': 'Korea', 'Malaysia': 'Malaysia', 'Malta *': 'Malta', 'Moldova': 'Moldova',
             'Montenegro': 'Montenegro', 'Peru **': 'Peru', 'Poland': 'Poland', 'Portugal': 'Portugal',
             'North': 'North Macedonia', 'Romania': 'Romania', 'Russia': 'Russia', 'Slovenia': 'Slovenia',
             'Thailand ***': 'Thailand'}
T1_LABELS = {k: v for k, v in T3_LABELS.items()}
T1_LABELS.update({'Czech Republic': 'Czech Republic', 'Hong Kong, China': 'Hong Kong, China',
                  'North Macedonia': 'North Macedonia', 'France *': 'France', 'Malta **': 'Malta',
                  'Colombia': 'Colombia', 'Peru': 'Peru'})


def fix(line):
    """The PDF prints some cells with a stray space ('77 .6', '55 .0', '4. 8'); join them."""
    line = re.sub(r'(\d) \.(\d)', r'\1.\2', line)
    line = re.sub(r'(\d)\. (\d)', r'\1.\2', line)
    return line


def lines_plumber(pdf, page):
    import pdfplumber
    with pdfplumber.open(pdf) as p:
        return [re.sub(r'\s+', ' ', l).strip() for l in (p.pages[page - 1].extract_text(layout=True) or '').split('\n')]


def lines_mupdf(pdf, page):
    import pymupdf
    words = pymupdf.open(pdf)[page - 1].get_text('words')   # x0, y0, x1, y1, word, ...
    rows = {}
    for x0, y0, x1, y1, w, *_ in words:
        key = round((y0 + y1) / 2 / 3)          # 3-point bands
        rows.setdefault(key, []).append((x0, w))
    return [' '.join(w for _, w in sorted(v)) for _, v in sorted(rows.items())]


def parse_t3(lines):
    out = {}
    for raw in lines:
        l = fix(raw)
        m = re.match(r'^(.*?)\s+((?:\d{1,2}\.\d(?:\s+|$)){4,7})$', l)
        if not m or m.group(1).strip() not in T3_LABELS:
            continue
        vals = m.group(2).split()
        assert len(vals) in (4, 7), l
        out[T3_LABELS[m.group(1).strip()]] = vals + [''] * (7 - len(vals))
    return out


def parse_t1(lines):
    out = {}
    for raw in lines:
        m = re.match(r'^(.*?)\s+(\d{4,5})(\s|$)', raw)
        if m and m.group(1).strip() in T1_LABELS:
            out[T1_LABELS[m.group(1).strip()]] = m.group(2)
    return out


def main():
    p1, p2 = parse_t3(lines_plumber(PDF1, T3_PAGE)), parse_t3(lines_mupdf(PDF2, T3_PAGE))
    assert len(p1) == 26 and len(p2) == 26, (len(p1), len(p2), set(T3_LABELS.values()) - set(p1), set(T3_LABELS.values()) - set(p2))
    tdir = os.path.join(HERE, 'transcription')
    os.makedirs(tdir, exist_ok=True)
    for name, d, src in (('table3_pass1_pdfplumber.csv', p1, PDF1), ('table3_pass2_pymupdf.csv', p2, PDF2)):
        with open(os.path.join(tdir, name), 'w', newline='') as f:
            w = csv.writer(f, lineterminator='\n'); w.writerow(['country'] + COLS + ['raw_file'])
            for c in sorted(d): w.writerow([c] + d[c] + [os.path.basename(src)])
    n_dis = 0
    with open(os.path.join(tdir, 'table3_two_pass.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['country', 'column', 'pass1_pdfplumber_wayback_copy', 'pass2_pymupdf_oecd_copy', 'agree'])
        for c in sorted(p1):
            for i, col in enumerate(COLS):
                a, b = p1[c][i], p2[c][i]
                n_dis += a != b
                w.writerow([c, col, a, b, 'yes' if a == b else 'NO'])
    n1, n2 = parse_t1(lines_plumber(PDF1, T1_PAGE)), parse_t1(lines_mupdf(PDF2, T1_PAGE))
    with open(os.path.join(tdir, 'table1_n_two_pass.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['country', 'n_pass1_pdfplumber_wayback_copy', 'n_pass2_pymupdf_oecd_copy', 'agree'])
        for c in sorted(set(n1) | set(n2)):
            w.writerow([c, n1.get(c, ''), n2.get(c, ''), 'yes' if n1.get(c) == n2.get(c) else 'NO'])
    cells = sum(1 for c in p1 for v in p1[c] if v)
    print(f'Table 3: {len(p1)} countries, {cells} printed cells, two-pass disagreements: {n_dis}')
    print(f'Table 1 n: pass1 {len(n1)} countries, pass2 {len(n2)}; disagreements: {sum(1 for c in set(n1)|set(n2) if n1.get(c)!=n2.get(c))}')


if __name__ == '__main__':
    main()
