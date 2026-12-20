"""Build data/v3/oecd_infe_2020 (deterministic; standard library only).

Reads   transcription/table3_two_pass.csv      (written by transcribe.py: two machine readings of Table 3)
        transcription/table1_n_two_pass.csv    (two machine readings of the Table 1 sample sizes)
        transcription/fieldwork_evidence.csv   (hand-transcribed national-source fieldwork dates)
Writes  pairs_categorical.csv, items.yaml, unverified.csv and prints the validation block.

Only countries whose fieldwork is documented as 2020 or later are built (repo rule). The OECD report gives
no per-country fieldwork dates ("data collected throughout 2019 and the first quarter of 2020", footnote 22),
so a country is built only when a national source gives its dates.

Run from anywhere:  python3 -I data/v3/oecd_infe_2020/build.py
"""
import csv, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.join(HERE, 'transcription')
SOURCE_ID = WAVE = 'oecd_infe_2020'
INCLUDE_STRADDLING = False   # Portugal: 13 Dec 2019 - 4 Feb 2020. Set True to build it (decision for the author).

ISO = {'Austria': 'AUT', 'Bulgaria': 'BGR', 'Colombia': 'COL', 'Croatia': 'HRV', 'Czech Republic': 'CZE',
       'Estonia': 'EST', 'France': 'FRA', 'Georgia': 'GEO', 'Germany': 'DEU', 'Hong Kong, China': 'HKG',
       'Hungary': 'HUN', 'Indonesia': 'IDN', 'Italy': 'ITA', 'Korea': 'KOR', 'Malaysia': 'MYS', 'Malta': 'MLT',
       'Moldova': 'MDA', 'Montenegro': 'MNE', 'Peru': 'PER', 'Poland': 'POL', 'Portugal': 'PRT',
       'North Macedonia': 'MKD', 'Romania': 'ROU', 'Russia': 'RUS', 'Slovenia': 'SVN', 'Thailand': 'THA'}

TRUTH_SOURCE = ('Deterministic: correct answer per the 2018 OECD/INFE Toolkit for Measuring Financial Literacy and '
                'Financial Inclusion, Annex A Table A1 scoring (pp. 38-39)')
V2 = 'data/v2/oecd_infe_2023'
# item_id, Table 3 column, toolkit code, question_wording (the v2 oecd_infe_2023 string where the item is the same),
# truth_answer_text, truth_note, 2018 Toolkit wording verbatim (pp. 28-29), wording difference to v2, same item as v2?
ITEMS = [
 ('oecd_qk3_time_value_money', 'Time value of money', 'QK3',
  "Five brothers are going to be given a gift of $1,000 in total to share between them. Now imagine that the brothers have to wait for one year to get their share of the $1,000 and inflation stays at <current rate of inflation in country> percent. In one year's time will they be able to buy:",
  'Less than they could buy today (or: it depends on the types of things they want to buy, if mentioned spontaneously)',
  '2018 Toolkit scoring: 1 for correct responses [c, unless the country indicates otherwise; or d, if mentioned spontaneously]. 0 in all other cases',
  "Five brothers are going to be given a gift of $1,000 in total to share between them. Now imagine that the <brothers> have to wait for one year to get their share of the $1,000 and inflation stays at <X> percent. In one year's time will they be able to buy: a) More with their share of the money than they could today; b) The same amount; or c) Less than they could buy today; [Spontaneous] d) It depends on the types of things that they want to buy",
  'placeholders only: 2018 Toolkit prints "<brothers>" and "<X> percent" where the 2023 report Annex C prints "brothers" and "<current rate of inflation in country> percent"', True),
 ('oecd_qk4_interest_on_loan', 'Understanding interest paid on a loan', 'QK4',
  'You lend $25 to a friend one evening and he gives you $25 back the next day. How much interest has he paid on this loan?',
  'Nothing / zero', '2018 Toolkit scoring: 1 for correct response [0]. 0 in all other cases',
  'You lend $25 to a <friend/acquaintance> one evening and he gives you $25 back the next day. How much interest has he paid on this loan?',
  'placeholder only: 2018 Toolkit prints "<friend/acquaintance>" where the 2023 report Annex C prints "friend". Colombia and Peru (not built) asked a yes/no version (Table 3 note)', True),
 ('oecd_qk5_simple_interest', 'Simple interest calculation', 'QK5',
  "Imagine that someone put $100 into a tax-free savings account with a guaranteed interest rate of 2% per year. They don't make any further payments into this account, and they don't withdraw any money. How much would be in the account at the end of the first year once the interest payment is made?",
  '102', '2018 Toolkit scoring: 1 for correct response [102]. 0 in all other cases; arithmetic: 100 x 1.02 = 102',
  "Imagine that someone puts $100 into a <no fee, tax free> savings account with a guaranteed interest rate of 2% per year. They don't make any further payments into this account and they don't withdraw any money. How much would be in the account at the end of the first year, once the interest payment is made?",
  'minor: 2018 Toolkit "puts $100 into a <no fee, tax free> savings account"; 2023 report Annex C "put $100 into a tax-free savings account"; commas differ', True),
 ('oecd_qk5_qk6_simple_and_compound_interest', 'Understanding correctly both simple and compound interest', 'QK5+QK6',
  "Imagine that someone put $100 into a tax-free savings account with a guaranteed interest rate of 2% per year. They don't make any further payments into this account, and they don't withdraw any money. How much would be in the account at the end of the first year once the interest payment is made? And how much would be in the account at the end of five years?",
  '102 at the end of the first year, and more than $110 at the end of five years (both answers correct)',
  '2018 Toolkit scoring of QK6: 1 for a correct response to QK6 [a, more than $110] if and only if the response to QK5 was also correct. 0 in all other cases; arithmetic: 100 x 1.02^5 = 110.41. Table 3 prints only this conditional share (both QK5 and QK6 correct), not the unconditional share correct on QK6',
  "QK5 as above, then QK6: and how much would be in the account at the end of five years [add if necessary: remembering there are no fees or tax deductions]? Would it be: a) More than $110; b) Exactly $110; c) Less than $110; or is it d) Impossible to tell from the information given",
  'NEW ITEM, not in v2: v2 oecd_qk6_compound_interest is the UNCONDITIONAL share correct on QK6 (2023 Table 2.7 column "Compound interest calculation"); this is the conditional share that the 2023 workbook prints as "Correctly understanding simple and compound interest" (not built in v2). Do not pool with oecd_qk6_compound_interest', False),
 ('oecd_qk7_1_risk_return', 'Understanding risk and return', 'QK7_1',
  'True or False: An investment with a high return is likely to be high risk.', 'True',
  '2018 Toolkit scoring: 1 for a correct response [1/True]. 0 in all other cases',
  'I would like to know whether you think the following statements are true or false: An investment with a high return is likely to be high risk',
  'statement identical; the v2 string uses the "True or False:" prefix of the 2023 report Annex C', True),
 ('oecd_qk7_2_inflation_definition', 'Understanding the definition of inflation', 'QK7_2',
  'True or False: High inflation means that the cost of living is increasing rapidly.', 'True',
  '2018 Toolkit scoring: 1 for a correct response [1/True]. 0 in all other cases',
  'I would like to know whether you think the following statements are true or false: High inflation means that the cost of living is increasing rapidly',
  'statement identical in the 2018 Toolkit. The 2020 report\'s Table 3 note paraphrases the item as "True or false: inflation is the rise in the price of goods/services" when it describes Thailand\'s change (Thailand used the 2015 Toolkit; not built)', True),
 ('oecd_qk7_3_risk_diversification', 'Understanding risk diversification', 'QK7_3',
  'True or False: It is usually possible to reduce the risk of investing in the stock market by buying a wide range of stocks and shares.', 'True',
  '2018 Toolkit scoring: 1 for a correct response [1/True]. 0 in all other cases',
  'I would like to know whether you think the following statements are true or false: It is usually possible to reduce the risk of investing in the stock market by buying a wide range of stocks and shares',
  'statement identical; the report does not say which countries used the alternative wordings QK7_1alt / QK7_3alt', True),
]
COLS = ['source_id', 'wave', 'country_iso3', 'country_name', 'item_id', 'question_wording', 'options', 'pct_per_option',
        'pct_dk', 'pct_correct', 'public_majority_option', 'truth_option', 'truth_source', 'truth_note',
        'fieldwork_start', 'fieldwork_end', 'n_country', 'source_file', 'source_page_or_sheet', 'sample_note',
        'truth_answer_text']   # same header as data/v2/oecd_infe_2023/pairs_categorical.csv


def read(name):
    with open(os.path.join(T, name), newline='') as f:
        return list(csv.DictReader(f))


def yq(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'


def main():
    cells = {}
    two = read('table3_two_pass.csv')
    assert len(two) == 26 * 7, len(two)
    for r in two:
        assert r['agree'] == 'yes', r                       # the two readings must agree on every cell
        assert r['country'] in ISO, r
        cells[(r['country'], r['column'])] = r['pass1_pdfplumber_wayback_copy']
    printed = {k: v for k, v in cells.items() if v != ''}
    assert len(printed) == 179, len(printed)                # 25 x 7 + Malta's 4
    assert all(0 <= float(v) <= 100 for v in printed.values())
    assert sorted(k for k, v in cells.items() if v == '') == sorted(('Malta', c) for c in
           ('Understanding risk and return', 'Understanding the definition of inflation', 'Understanding risk diversification'))
    n = {r['country']: r for r in read('table1_n_two_pass.csv')}
    fw = {r['country']: r for r in read('fieldwork_evidence.csv')}
    assert len(set(ISO.values())) == 26 and all(len(v) == 3 and v.isupper() for v in ISO.values())
    keep = [c for c, r in fw.items() if r['status'] == 'built' or (INCLUDE_STRADDLING and r['status'].startswith('dropped_straddles'))]
    for c in keep:
        assert fw[c]['iso3'] == ISO[c] and fw[c]['fieldwork_end'] >= '2020' and n[c]['agree'] == 'yes', c
        assert fw[c]['status'] != 'built' or fw[c]['fieldwork_start'] >= '2020', c

    rows = []
    for c in sorted(keep, key=lambda c: ISO[c]):
        for item_id, col, code, wording, answer, tnote, _tk, _diff, _same in ITEMS:
            v = cells[(c, col)]
            assert v != '', (c, col)
            pc = float(v)
            maj = 'correct' if pc > 50 else ('not_correct' if pc < 50 else 'no_majority')
            rows.append(dict(source_id=SOURCE_ID, wave=WAVE, country_iso3=ISO[c], country_name=c, item_id=item_id,
                question_wording=wording, options=json.dumps(['correct', 'not_correct']),
                pct_per_option=json.dumps({'correct': pc, 'not_correct': round(100 - pc, 1)}), pct_dk='', pct_correct=pc,
                public_majority_option=maj, truth_option='correct', truth_source=TRUTH_SOURCE, truth_note=tnote,
                fieldwork_start=fw[c]['fieldwork_start'], fieldwork_end=fw[c]['fieldwork_end'],
                n_country=int(n[c]['n_pass1_pdfplumber_wayback_copy']),
                source_file='oecd_infe_2020_adult_financial_literacy.pdf',
                source_page_or_sheet='Table 3 (printed p. 20, PDF p. 22), column "%s"; weighted data' % col,
                sample_note=fw[c]['sample_note'], truth_answer_text=answer))
    assert len(rows) == len(keep) * 7
    assert len({(r['country_iso3'], r['item_id']) for r in rows}) == len(rows)          # no duplicates
    with open(os.path.join(HERE, 'pairs_categorical.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)   # CRLF line ends, as v2

    # unverified.csv: every printed cell that is not built, with the printed figure and the reason
    unv = []
    for c in sorted(ISO, key=lambda c: ISO[c]):
        if c in keep:
            continue
        figs = '; '.join('%s %s' % (i[0], cells[(c, i[1])] or 'not printed') for i in ITEMS)
        if c in fw:
            reason = ('fieldwork %s to %s straddles 2019 and 2020 (%s, %s: "%s"); not built under the 2020-or-later rule, '
                      'decision for the author (set INCLUDE_STRADDLING = True in build.py to build it)'
                      % (fw[c]['fieldwork_start'], fw[c]['fieldwork_end'], fw[c]['evidence_document'], fw[c]['evidence_location'], fw[c]['evidence_quote']))
        else:
            reason = ('fieldwork date not verified as 2020 or later: the report prints no per-country fieldwork dates, only '
                      '"data collected throughout 2019 and the first quarter of 2020" (footnote 22, printed p. 53); no national source was opened for this country')
            if c == 'Malta':
                reason += '; Table 1 note: the Malta survey "was carried out in between OECD\'s 2016 and 2018 survey cycles" (before 2020), and it asked only 4 knowledge questions'
            if c == 'Thailand':
                reason += '; Table 3 note: Thailand used the 2015 OECD Toolkit and reworded the inflation item'
            if c in ('Colombia', 'Peru'):
                reason += '; Table 3 note: QK4 was changed to a yes/no question in this country'
        unv.append(dict(item='%s (%s), all seven knowledge items' % (c, ISO[c]), wave=WAVE,
                        source_file='oecd_infe_2020_adult_financial_literacy.pdf', source_page='Table 3, printed p. 20 (PDF p. 22)',
                        public_figure=figs, reason=reason))
    with open(os.path.join(HERE, 'unverified.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['item', 'wave', 'source_file', 'source_page', 'public_figure', 'reason'], lineterminator='\n')
        w.writeheader(); w.writerows(unv)

    with open(os.path.join(HERE, 'items.yaml'), 'w') as f:
        f.write('# Item dictionary for oecd_infe_2020 (generated by build.py; edit the ITEMS table there).\n'
                '# OECD (2020), OECD/INFE 2020 International Survey of Adult Financial Literacy: seven financial-knowledge\n'
                '# columns of Table 3 (2018 OECD/INFE Toolkit questions QK3-QK7_3). Categorical track: H is the weighted share\n'
                '# answering correctly, T is the correct answer (deterministic). item_ids and question_wording are those of\n'
                '# data/v2/oecd_infe_2023 where the item is the same; the 2018 Toolkit wording is kept verbatim beside it.\n'
                'items:\n')
        for item_id, col, code, wording, answer, tnote, tk, diff, same in ITEMS:
            f.write('  - item_id: %s\n    toolkit_code: %s\n    question_wording: %s\n    wording_2018_toolkit: %s\n'
                    '    wording_difference_to_v2: %s\n    same_item_as_v2_oecd_infe_2023: %s\n    truth_option: correct\n'
                    '    truth_answer_text: %s\n    scoring: %s\n    table_column: %s\n'
                    % (item_id, code, yq(wording), yq(tk), yq(diff), 'true' if same else 'false', yq(answer), yq(tnote), yq(col)))
        f.write('common:\n  item_type: categorical_knowledge\n  scale: categorical\n  transform: none\n  truth_type: deterministic\n'
                '  options: ["correct", "not_correct"]\n'
                '  response_format: "QK3 and QK6 multiple choice, QK4 and QK5 open numeric, QK7 true/false (2018 Toolkit pp. 28-29); '
                'Table 3 publishes only the share correct, so pct_per_option is the binary split correct / not_correct and pct_dk is blank"\n'
                '  countries_built: [%s]\n' % ', '.join(sorted(ISO[c] for c in keep)))

    pcs = [r['pct_correct'] for r in rows]
    print('VALIDATION (build.py, oecd_infe_2020)')
    print(f'1. Table 3 transcription: 26 countries, {len(printed)} printed cells, two-pass agreement on all {len(two)} cell slots; values in [0,100]')
    print(f'2. pairs_categorical.csv: {len(rows)} rows, {len(keep)} countries {sorted(ISO[c] for c in keep)}, {len(ITEMS)} items; duplicates 0; blank truth_option {sum(1 for r in rows if not r["truth_option"])}')
    print(f'   pct_correct range {min(pcs)}-{max(pcs)}; majority not_correct: {sum(1 for r in rows if r["public_majority_option"] == "not_correct")} rows '
          f'{sorted((r["country_iso3"], r["item_id"]) for r in rows if r["public_majority_option"] == "not_correct")}')
    print(f'   fieldwork: {dict((ISO[c], fw[c]["fieldwork_start"] + " to " + fw[c]["fieldwork_end"]) for c in keep)}; n: {dict((ISO[c], n[c]["n_pass1_pdfplumber_wayback_copy"]) for c in keep)}')
    print(f'3. unverified.csv: {len(unv)} countries not built (fieldwork not verified as 2020+: {sum(1 for c in ISO if c not in keep and c not in fw)}; straddling 2019/2020: {sum(1 for c in fw if c not in keep)})')
    print('4. check against the printed "Average" row (59.9, 84.4, 57.1, 26.3, 77.1, 78.0, 58.9): unweighted mean of the transcribed rows over all 26 / all but Malta: '
          + ', '.join('%.1f/%.1f' % (sum(float(cells[(c, i[1])]) for c in ISO if cells[(c, i[1])]) / sum(1 for c in ISO if cells[(c, i[1])]),
                                    sum(float(cells[(c, i[1])]) for c in ISO if cells[(c, i[1])] and c != 'Malta') / sum(1 for c in ISO if cells[(c, i[1])] and c != 'Malta')) for i in ITEMS))


if __name__ == '__main__':
    main()
