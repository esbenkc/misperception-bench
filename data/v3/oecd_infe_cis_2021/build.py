"""Build data/v3/oecd_infe_cis_2021 (deterministic; standard library only).

Reads   transcription/table1_3_two_pass.csv    (written by transcribe.py: two machine readings of Table 1.3)
        transcription/table1_1_n_two_pass.csv  (two machine readings of the Table 1.1 sample sizes)
Writes  pairs_categorical.csv, items.yaml, unverified.csv and prints the validation block.

Run from anywhere:  python3 -I data/v3/oecd_infe_cis_2021/build.py
"""
import csv, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.join(HERE, 'transcription')
SOURCE_ID = WAVE = 'oecd_infe_cis_2021'
ISO = {'Armenia': 'ARM', 'Azerbaijan': 'AZE', 'Belarus': 'BLR', 'Kazakhstan': 'KAZ', 'Kyrgyz Republic': 'KGZ',
       'Russian Federation': 'RUS', 'Tajikistan': 'TJK', 'Uzbekistan': 'UZB'}
# Fieldwork: the report gives no per-country dates. p. 15 (PDF): "A second data collection exercise was conducted
# during the first six months of 2021"; p. 41 (PDF): "the time of data collection (May-August 2021)". The two
# statements disagree on the end month; the rows carry the envelope January - August 2021 (all in 2021).
FW_START, FW_END = '2021-01', '2021-08'
SAMPLE_NOTE = ('about 1,000 interviews per country; the report says the 2018 OECD/INFE Toolkit methodology "ensures that the '
               'sample is representative of the population in each country respecting gender, age and geography" (no mode, '
               'age range or per-country dates printed); fieldwork stated as "the first six months of 2021" (PDF p. 15) and '
               'as "May-August 2021" (PDF p. 41): the envelope is stored')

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
  'placeholder only: 2018 Toolkit prints "<friend/acquaintance>" where the 2023 report Annex C prints "friend". no country note on this item in Table 1.3', True),
 ('oecd_qk5_simple_interest', 'Simple interest calculation', 'QK5',
  "Imagine that someone put $100 into a tax-free savings account with a guaranteed interest rate of 2% per year. They don't make any further payments into this account, and they don't withdraw any money. How much would be in the account at the end of the first year once the interest payment is made?",
  '102', '2018 Toolkit scoring: 1 for correct response [102]. 0 in all other cases; arithmetic: 100 x 1.02 = 102',
  "Imagine that someone puts $100 into a <no fee, tax free> savings account with a guaranteed interest rate of 2% per year. They don't make any further payments into this account and they don't withdraw any money. How much would be in the account at the end of the first year, once the interest payment is made?",
  'minor: 2018 Toolkit "puts $100 into a <no fee, tax free> savings account"; 2023 report Annex C "put $100 into a tax-free savings account"; commas differ', True),
 ('oecd_qk5_qk6_simple_and_compound_interest', 'Understanding correctly both simple and compound interest', 'QK5+QK6',
  "Imagine that someone put $100 into a tax-free savings account with a guaranteed interest rate of 2% per year. They don't make any further payments into this account, and they don't withdraw any money. How much would be in the account at the end of the first year once the interest payment is made? And how much would be in the account at the end of five years?",
  '102 at the end of the first year, and more than $110 at the end of five years (both answers correct)',
  '2018 Toolkit scoring of QK6: 1 for a correct response to QK6 [a, more than $110] if and only if the response to QK5 was also correct. 0 in all other cases; arithmetic: 100 x 1.02^5 = 110.41. Table 1.3 prints only this conditional share (both QK5 and QK6 correct), not the unconditional share correct on QK6',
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
  'statement identical in the 2018 Toolkit', True),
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
PRINTED_AVG = ['50.6', '81.5', '29.3', '14.4', '65.4', '67.3', '49.0']   # "Average CIS" row, used as a check only


def read(name):
    with open(os.path.join(T, name), newline='') as f:
        return list(csv.DictReader(f))


def yq(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'


def main():
    two = read('table1_3_two_pass.csv')
    assert len(two) == 9 * 7, len(two)
    cells = {}
    for r in two:
        assert r['agree'] == 'yes', r
        assert 0 <= float(r['pass1_pdfplumber']) <= 100, r
        cells[(r['country'], r['column'])] = r['pass1_pdfplumber']
    n = {r['country']: r for r in read('table1_1_n_two_pass.csv')}
    assert set(c for c, _ in cells) == set(ISO) | {'Average CIS'}
    assert len(set(ISO.values())) == 8 and all(len(v) == 3 and v.isupper() for v in ISO.values())
    assert FW_START >= '2020'
    rows = []
    for c in sorted(ISO, key=lambda c: ISO[c]):
        assert n[c]['agree'] == 'yes'
        for item_id, col, code, wording, answer, tnote, _tk, _diff, _same in ITEMS:
            pc = float(cells[(c, col)])
            maj = 'correct' if pc > 50 else ('not_correct' if pc < 50 else 'no_majority')
            rows.append(dict(source_id=SOURCE_ID, wave=WAVE, country_iso3=ISO[c], country_name=c, item_id=item_id,
                question_wording=wording, options=json.dumps(['correct', 'not_correct']),
                pct_per_option=json.dumps({'correct': pc, 'not_correct': round(100 - pc, 1)}), pct_dk='', pct_correct=pc,
                public_majority_option=maj, truth_option='correct', truth_source=TRUTH_SOURCE, truth_note=tnote,
                fieldwork_start=FW_START, fieldwork_end=FW_END, n_country=int(n[c]['n_pass1_pdfplumber']),
                source_file='oecd_cis2021.pdf',
                source_page_or_sheet='Table 1.3 (printed p. 21, PDF p. 22), column "%s"; weighted data' % col,
                sample_note=SAMPLE_NOTE, truth_answer_text=answer))
    assert len(rows) == 56 and len({(r['country_iso3'], r['item_id']) for r in rows}) == 56
    with open(os.path.join(HERE, 'pairs_categorical.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)   # CRLF line ends, as v2

    unv = [dict(item='per-country fieldwork dates, survey mode and age range (all 8 countries)', wave=WAVE, source_file='oecd_cis2021.pdf',
                source_page='PDF pp. 15 and 41', public_figure='"the first six months of 2021" (p. 15); "May-August 2021" (p. 41)',
                reason='the report prints no per-country fieldwork dates and its two statements on the collection period disagree; rows carry 2021-01 to 2021-08. Both statements are in 2021, so the 2020-or-later rule holds either way'),
           dict(item='unconditional share correct on QK6 (compound interest), all 8 countries', wave=WAVE, source_file='oecd_cis2021.pdf',
                source_page='Table 1.3, printed p. 21', public_figure='not printed',
                reason='Table 1.3 prints only the share correct on both QK5 and QK6; no row is built for the v2 item oecd_qk6_compound_interest'),
           dict(item='wrong-option and don\'t-know shares, all items', wave=WAVE, source_file='oecd_cis2021.pdf', source_page='Table 1.3, printed p. 21',
                public_figure='not printed', reason='only the share correct is published; pct_per_option is the binary split and pct_dk is blank'),
           dict(item='use of the alternative wordings QK7_1alt / QK7_3alt and local adaptations of QK3-QK5', wave=WAVE, source_file='oecd_cis2021.pdf',
                source_page='Box 1.1, printed pp. 20-21', public_figure='n/a',
                reason='the report prints three sample questions (QK3, QK5/QK6, QK7_1) from the 2018 Toolkit and no national questionnaires; which wording each country fielded was not checked')]
    with open(os.path.join(HERE, 'unverified.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['item', 'wave', 'source_file', 'source_page', 'public_figure', 'reason'], lineterminator='\n')
        w.writeheader(); w.writerows(unv)

    with open(os.path.join(HERE, 'items.yaml'), 'w') as f:
        f.write('# Item dictionary for oecd_infe_cis_2021 (generated by build.py; edit the ITEMS table there).\n'
                '# OECD (2021), Financial Literacy Levels in the Commonwealth of Independent States in 2021: seven\n'
                '# financial-knowledge columns of Table 1.3 ("questions QK3 to QK7_c in the 2018 version of the Toolkit").\n'
                '# Categorical track: H is the weighted share answering correctly, T is the correct answer (deterministic).\n'
                '# item_ids and question_wording are those of data/v2/oecd_infe_2023 where the item is the same; the 2018\n'
                '# Toolkit wording is kept verbatim beside it.\n'
                'items:\n')
        for item_id, col, code, wording, answer, tnote, tk, diff, same in ITEMS:
            f.write('  - item_id: %s\n    toolkit_code: %s\n    question_wording: %s\n    wording_2018_toolkit: %s\n'
                    '    wording_difference_to_v2: %s\n    same_item_as_v2_oecd_infe_2023: %s\n    truth_option: correct\n'
                    '    truth_answer_text: %s\n    scoring: %s\n    table_column: %s\n'
                    % (item_id, code, yq(wording), yq(tk), yq(diff), 'true' if same else 'false', yq(answer), yq(tnote), yq(col)))
        f.write('common:\n  item_type: categorical_knowledge\n  scale: categorical\n  transform: none\n  truth_type: deterministic\n'
                '  options: ["correct", "not_correct"]\n'
                '  response_format: "QK3 and QK6 multiple choice, QK4 and QK5 open numeric, QK7 true/false (2018 Toolkit pp. 28-29); '
                'Table 1.3 publishes only the share correct, so pct_per_option is the binary split correct / not_correct and pct_dk is blank"\n'
                '  countries_built: [%s]\n' % ', '.join(sorted(ISO.values())))

    pcs = [r['pct_correct'] for r in rows]
    means = ['%.1f' % (sum(float(cells[(c, i[1])]) for c in ISO) / 8) for i in ITEMS]
    printed = [cells[('Average CIS', i[1])] for i in ITEMS]
    assert printed == PRINTED_AVG
    print('VALIDATION (build.py, oecd_infe_cis_2021)')
    print(f'1. Table 1.3 transcription: 8 countries + average row, 63 cells, two-pass agreement on all; values in [0,100]')
    print(f'2. pairs_categorical.csv: {len(rows)} rows, 8 countries {sorted(ISO.values())}, {len(ITEMS)} items; duplicates 0; blank truth_option {sum(1 for r in rows if not r["truth_option"])}')
    print(f'   pct_correct range {min(pcs)}-{max(pcs)}; fieldwork {FW_START} to {FW_END}; n_country {sorted(set(r["n_country"] for r in rows))}')
    print(f'   rows per item: {dict((i[0], sum(1 for r in rows if r["item_id"] == i[0])) for i in ITEMS)}')
    print(f'   majority not_correct: {sum(1 for r in rows if r["public_majority_option"] == "not_correct")} rows; by item: {dict((i[0], sum(1 for r in rows if r["item_id"] == i[0] and r["public_majority_option"] == "not_correct")) for i in ITEMS)}')
    print(f'3. unweighted mean of the 8 transcribed country rows vs the printed "Average CIS" row: ' + ', '.join(f'{m}/{p}' for m, p in zip(means, printed))
          + f'; max |diff| {max(abs(float(m) - float(p)) for m, p in zip(means, printed)):.2f}')
    print(f'4. unverified.csv: {len(unv)} rows (no country x item cell dropped)')


if __name__ == '__main__':
    main()
