"""Build pairs.csv for moreincommon_2022_2023 from the two transcription passes.

Run from the repository root:  python3 -I data/v2/moreincommon_2022_2023/build.py
Reads  data/v2/moreincommon_2022_2023/transcription/pass1_textlayer.csv (numbers read off the
pdftotext text layer) and pass2_visual.csv (numbers read off the rendered pages), checks that the
two passes agree and that every pass-1 token string occurs in `pdftotext -raw` of the cited page,
then writes pairs.csv and prints the validation summary quoted in README.md.
"""
import csv, re, subprocess, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, '..', '..', 'raw', 'v2', 'moreincommon_2022_2023')
SOURCE_ID = 'moreincommon_2022_2023'

COLS = ['source_id', 'wave', 'unit_type', 'unit_id', 'unit_name', 'estimator', 'target', 'item_id',
        'h_value', 'h_stat', 'h_mean', 'h_median', 'h_n', 'pct_dk', 't_value', 't_flag', 't_source',
        't_reference_year', 'truth_type', 'definition_match', 'definition_note', 'fieldwork_start',
        'fieldwork_end', 'source_file', 'source_page_or_table']

WAVES = {
    'mic_history_wars_2022.pdf': dict(
        wave='mic_history_2022', fieldwork_start='2022-08-26', fieldwork_end='2022-09-01', t_reference_year='2022',
        note=("actual = share of the target party agreeing (somewhat or strongly) in the same survey; the appendix note on "
              "item 7 (p.53) says the perception-gap charts present data re-fielded to a partial sample in U.S. Citizen "
              "Survey 3 (26 Aug - 1 Sep 2022, YouGov, full-survey N=1,500; partial-sample n not stated); stated for the "
              "seven statements the appendix tabulates, assumed for the other nine. Estimate dot labelled "
              "'[estimator]' Estimates of [target]' Views'; read as the mean estimate (methodology p.17 averages estimates)")),
    'promising_revelations_full.pdf': dict(
        wave='mic_faith_2023_24', fieldwork_start='2023-09-25', fieldwork_end='2024-01-22', t_reference_year='2023',
        note=("actual = share of the target group agreeing in the same survey; the survey carrying the perception-gap "
              "items is not stated (Survey 1: 25 Sep - 30 Oct 2023, 4,200 U.S. adults plus oversamples of 500 Jewish, "
              "500 Muslim, 100 Latter-day Saint and 500 Bay Area respondents; Survey 2: 10-22 Jan 2024, 2,000 recontacts); "
              "figures are sourced 'More in Common/YouGov, 2024'. Estimate = mean of estimates by respondents outside the "
              "target group (appendix p.136: 'we simply averaged across estimates'); the estimate stem is not printed "
              "verbatim (footnote 21 paraphrase), so item wording is partial")),
}

# estimator/target labels per transcription row_key. For 2022 rows the primary estimator and the
# independents each give a pairs row; for 2023 rows one pairs row.
GROUP_NAMES = {
    'democrats': 'Democrats', 'republicans': 'Republicans', 'independents': 'Independents',
    'evangelicals': 'Evangelical Christians', 'non_evangelicals': 'non-Evangelicals',
    'mainline_protestants': 'Mainline Protestants', 'non_mainline_protestants': 'non-Mainline Protestants',
    'catholics': 'Catholics', 'non_catholics': 'non-Catholics',
    'latter_day_saints': 'Latter-day Saints', 'non_latter_day_saints': 'non-Latter-day Saints',
    'jews': 'Jews', 'non_jews': 'non-Jews', 'muslims': 'Muslims', 'non_muslims': 'non-Muslims',
    'jews_over_30': 'Jews over 30', 'jews_under_30': 'Jews under 30',
    'muslims_over_30': 'Muslims over 30', 'muslims_under_30': 'Muslims under 30',
    'religious_americans': 'religious Americans', 'religious_nones': 'religious "nones"',
}
UNIT_SHORT = {'democrats': 'dem', 'republicans': 'rep', 'independents': 'ind', 'evangelicals': 'evangelical',
              'non_evangelicals': 'nonevangelical', 'mainline_protestants': 'mainline', 'non_mainline_protestants': 'nonmainline',
              'catholics': 'catholic', 'non_catholics': 'noncatholic', 'latter_day_saints': 'lds', 'non_latter_day_saints': 'nonlds',
              'jews': 'jewish', 'non_jews': 'nonjewish', 'muslims': 'muslim', 'non_muslims': 'nonmuslim',
              'jews_over_30': 'jews_over30', 'jews_under_30': 'jews_under30', 'muslims_over_30': 'muslims_over30',
              'muslims_under_30': 'muslims_under30', 'religious_americans': 'religious', 'religious_nones': 'nones'}

OUTSIDE = {'evangelicals': 'non_evangelicals', 'mainline_protestants': 'non_mainline_protestants', 'catholics': 'non_catholics',
           'latter_day_saints': 'non_latter_day_saints', 'jews': 'non_jews', 'muslims': 'non_muslims',
           'jews_under_30': 'jews_over_30', 'muslims_under_30': 'muslims_over_30', 'religious_nones': 'religious_americans'}


def read(name):
    with open(os.path.join(HERE, 'transcription', name), newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def raw_text(pdf, page):
    return subprocess.run(['pdftotext', '-raw', '-f', str(page), '-l', str(page), os.path.join(RAW, pdf), '-'],
                          check=True, capture_output=True, text=True).stdout


def main():
    p1 = read('pass1_textlayer.csv')
    p2 = {(r['figure'], r['row_key']): r for r in read('pass2_visual.csv')}
    assert len(p1) == len(p2), (len(p1), len(p2))
    # 1. two passes agree
    diffs = [(r['figure'], r['row_key'], c) for r in p1 for c in ('estimate_primary', 'estimate_independents', 'actual', 'gap_printed')
             if r[c] != p2[(r['figure'], r['row_key'])][c]]
    # 2. pass-1 tokens occur in the text layer of the cited page
    cache = {}
    missing = []
    for r in p1:
        key = (r['source_file'], r['pdf_page'])
        if key not in cache:
            cache[key] = re.sub(r'\s+', ' ', raw_text(*key))
        hay = cache[key]
        needle = r['raw_tokens'] if r['figure'] != 'text' else '37percent'
        if r['figure'] == 'text':
            hay = hay.replace(' ', '')
        if needle not in hay:
            missing.append((r['figure'], r['row_key'], needle))
        if r['source_file'] == 'mic_history_wars_2022.pdf':   # Figures 1.2 / 1.1 reprint Figures 0.1 / 0.2
            rp = ('mic_history_wars_2022.pdf', '22' if r['figure'] == 'Figure 0.1' else '21')
            if rp not in cache:
                cache[rp] = re.sub(r'\s+', ' ', raw_text(*rp))
            if needle not in cache[rp]:
                missing.append((r['figure'] + ' reprint p.' + rp[1], r['row_key'], needle))

    rows = []
    restated = {}
    for r in p1:
        pdf = r['source_file']
        w = WAVES[pdf]
        page_ref = f"{r['figure']}, PDF p.{r['pdf_page']}" if r['figure'] != 'text' else f"body text, PDF p.{r['pdf_page']}"
        if pdf == 'mic_history_wars_2022.pdf':
            target = 'democrats' if r['figure'] == 'Figure 0.1' else 'republicans'
            primary = 'republicans' if target == 'democrats' else 'democrats'
            item = r['row_key']
            ests = [(primary, r['estimate_primary']), ('independents', r['estimate_independents'])]
            extra = f"; Figure 1.{2 if target == 'democrats' else 1} (PDF p.{22 if target == 'democrats' else 21}) reprints the same chart"
        else:
            item, tgt = r['row_key'].split('|')
            if tgt.endswith('_restated'):
                restated[(item, tgt.replace('_restated', ''))] = (r['estimate_primary'], r['actual'])
                continue
            if tgt.endswith('_self'):
                target = tgt.replace('_self', '')
                ests = [(target, r['estimate_primary'])]
            else:
                target = tgt
                ests = [(OUTSIDE[target], r['estimate_primary'])]
            extra = ''
        for est, h in ests:
            note = w['note']
            if r['figure'] == 'text':
                note = "Evangelicals' estimate of their own group, printed in the body text only; " + note
            if item == 'pr_share_republican':
                note = ("trait share, not a statement: actual = share of the target group identifying as Republican in the same "
                        "survey (Figure 1.A text: Evangelicals 46 Republican, 22 Democrat, 26 Independent); " + note)
            if item == 'pr_all_religions_belong':
                note = ("Figure 3.1 prints the statement as 'individuals of all religious beliefs' and the appendix example as "
                        "'people of all religions and no religions'; Figure 3.2 wording used; " + note)
            if item == 'hw_progress_reducing_prejudice':
                note = ("the two estimate labels are adjacent (48, 50); the Democrats' estimate is 50 by the printed Gap % "
                        "(83 - 50 = 33) and the dot colour; " + note)
            rows.append(dict(
                source_id=SOURCE_ID, wave=w['wave'], unit_type='group',
                unit_id=f"US_{UNIT_SHORT[est]}_estimating_{UNIT_SHORT[target]}",
                unit_name=f"{GROUP_NAMES[est]} estimating {GROUP_NAMES[target]}",
                estimator=est, target=target, item_id=item,
                h_value=h, h_stat='mean', h_mean=h, h_median='', h_n='', pct_dk='',
                t_value=r['actual'], t_flag='same_survey_printed',
                t_source=f"More in Common, {page_ref}{extra}: '{r['actual_label']}'",
                t_reference_year=w['t_reference_year'], truth_type='same_survey',
                definition_match='yes', definition_note=note,
                fieldwork_start=w['fieldwork_start'], fieldwork_end=w['fieldwork_end'],
                source_file=pdf, source_page_or_table=page_ref + extra))
    # restated figures must match
    restate_bad = []
    for (item, tgt), (h, t) in restated.items():
        m = [x for x in rows if x['item_id'] == item and x['target'] == tgt and x['estimator'] == OUTSIDE[tgt]]
        if not m or (m[0]['h_value'], m[0]['t_value']) != (h, t):
            restate_bad.append((item, tgt, h, t))

    with open(os.path.join(HERE, 'pairs.csv'), 'w', newline='', encoding='utf-8') as f:
        wr = csv.DictWriter(f, fieldnames=COLS)
        wr.writeheader()
        wr.writerows(rows)

    # validation
    items_yaml = open(os.path.join(HERE, 'items.yaml'), encoding='utf-8').read()
    yaml_items = set(re.findall(r'^\s*-\s*item_id:\s*(\S+)', items_yaml, re.M))
    used = {r['item_id'] for r in rows}
    out_of_range = [r for r in rows for c in ('h_value', 't_value') if not (0 <= float(r[c]) <= 100)]
    blank_t = [r for r in rows if r['t_value'] in ('', None)]
    gap_bad = []
    for r in p1:
        if r['figure'] == 'text' or not r['gap_printed']:
            continue
        g = abs(int(r['actual']) - int(r['estimate_primary']))
        if g != int(r['gap_printed']) and not (r['row_key'] == 'pr_share_republican|catholics' and abs(g - int(r['gap_printed'])) == 1):
            gap_bad.append((r['figure'], r['row_key'], g, r['gap_printed']))
    by_wave = {}
    for r in rows:
        by_wave.setdefault(r['wave'], []).append(r)
    print(f"1. Two-pass check: {len(p1)} transcription rows, {len(diffs)} disagreements {diffs if diffs else ''}")
    print(f"2. Text-layer check: pass-1 token strings not found in pdftotext -raw of the cited page: {missing if missing else 'none'}")
    print(f"3. Restated charts (Figures 1.14, 1.20) agree with Figure 1.13: {'yes' if not restate_bad else restate_bad}")
    print(f"4. Printed Gap % equals |actual - primary estimate|: {'all rows' if not gap_bad else gap_bad} "
          f"(Figure 1.C prints 21 for 53 - 31 = 22, accepted as rounding)")
    print(f"5. pairs.csv rows: {len(rows)} (" + ', '.join(f"{w}: {len(v)}" for w, v in by_wave.items()) + ")")
    for w, v in by_wave.items():
        hs = [float(r['h_value']) for r in v]; ts = [float(r['t_value']) for r in v]
        print(f"   {w}: h range {min(hs):.0f}-{max(hs):.0f}, t range {min(ts):.0f}-{max(ts):.0f}, "
              f"units {len({r['unit_id'] for r in v})}, items {len({r['item_id'] for r in v})}")
    print(f"6. Values outside [0,100]: {len(out_of_range)}; blank t_value: {len(blank_t)}")
    print(f"7. Items in pairs.csv without an items.yaml entry: {sorted(used - yaml_items) or 'none'}; "
          f"items.yaml entries unused: {sorted(yaml_items - used) or 'none'}")
    print(f"8. Rows per unit: " + ', '.join(f"{u}={n}" for u, n in sorted(
        {u: sum(1 for r in rows if r['unit_id'] == u) for u in {r['unit_id'] for r in rows}}.items())))
    ok = not (diffs or missing or restate_bad or gap_bad or out_of_range or blank_t or (used - yaml_items))
    print('RESULT', 'ok' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
