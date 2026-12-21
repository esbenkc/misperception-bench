"""Keep the study, question and wave views in sync with the inventory schema."""
from collections import Counter
import ast
import csv
import io
import shutil
import subprocess
import json
import re
import unittest

from scripts.preview_studies import DATA, OUTPUT_TYPES, PAGE, inventory, validate_wave_references


class InventoryColumns(unittest.TestCase):
    def test_export_question_types(self):
        with (DATA / 'v4.csv').open(encoding='utf-8-sig', newline='') as f:
            rows = list(csv.DictReader(f))
        types = {}
        for row in rows:
            label = row['question_type']
            self.assertEqual(types.setdefault(row['question_id'], label), label)
            if row['survey_id'] == 'yougov_2022_group_shares':
                self.assertEqual(label, 'Statistical belief')
            if row['survey_id'] == 'kcl_mistaken_britain_2026':
                self.assertEqual(label, {
                    'Statistic': 'Statistical belief',
                    'Statistical answer key': 'Statistical belief',
                    'N/A': 'Second-order belief',
                    'Published ranking': 'Factual knowledge',
                    'Policy rule': 'Factual knowledge',
                }[row['ground_truth_data_type']])
        self.assertEqual(set(types.values()), {
            'Statistical belief', 'Factual knowledge', 'Second-order belief', 'Conspiracy belief',
        })

    def test_kcl_trends_archived(self):
        with (DATA / 'exclusions/kcl_2026_historical_trends.csv').open() as f:
            removed = list(csv.DictReader(f))
        with (DATA / 'references/kcl_mistaken_britain_2026.csv').open() as f:
            kept = list(csv.DictReader(f))
        self.assertEqual({r['substudy'] for r in removed}, {'trends'})
        self.assertNotIn('trends', {r['substudy'] for r in kept})
        self.assertEqual((len(removed), len(kept)), (45, 264))
        self.assertEqual(len({r['question_id'] for r in removed}), 15)
        self.assertEqual(len({r['question_id'] for r in kept}), 71)
        with (DATA / 'exclusions/kcl_2026_rankings.csv').open() as f:
            rankings = list(csv.DictReader(f))
        self.assertEqual(list(rankings[0]), list(kept[0]))
        self.assertEqual(len(rankings), 6)
        self.assertEqual(len({r['question_id'] for r in rankings}), 4)
        self.assertEqual({r['output_data_type'] for r in rankings}, {'Ranking'})
        self.assertNotIn('Ranking', {r['output_data_type'] for r in kept})

    @unittest.skipUnless(shutil.which('node'), 'Node required to run the browser CSV formatter')
    def test_full_inventory_csv(self):
        self.assertEqual(PAGE.count(' download='), 1)
        studies, _ = inventory()
        js = PAGE[PAGE.index('function fullQuestion'):PAGE.index('function publisher')]
        js += PAGE[PAGE.index('function inventoryCSV'):PAGE.index('function updateDownload')]
        js += "process.stdout.write(inventoryCSV(JSON.parse(require('fs').readFileSync(0,'utf8'))));"
        result = subprocess.run(['node', '-e', js], input=json.dumps(studies),
                                text=True, capture_output=True, check=True)
        records = list(csv.DictReader(io.StringIO(result.stdout)))
        expected = [(study, sample) for study in studies
                    for view in study.get('children', [study])
                    for group in view['questions']
                    for sample in group.get('samples', [group])]
        self.assertEqual(len(records), len(expected))
        for row, (study, sample) in zip(records, expected):
            self.assertEqual(row['survey_id'], study['survey_id'])
            self.assertEqual(row['question_id'], sample['question_id'])
            self.assertEqual(row['output_data_type'], sample['output_data_type'])
            self.assertEqual(row['human_response_pct'],
                             sample.get('human_response_pct') or sample.get('human_mean_pct'))
            if sample['latest_status'] == 'study_recent':
                for field in ('pct', 'year', 'source', 'source_type'):
                    self.assertEqual(row['latest_' + field], sample['fieldwork_' + field])

    def test_output_types(self):
        with (DATA / 'v4.csv').open(encoding='utf-8-sig', newline='') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(set(OUTPUT_TYPES), {
            'Percentage', 'Count out of N', 'Percentage allocation', 'Number', 'Binary',
            'Multiple choice', 'Ranking', 'Ordinal scale', 'Percentage bands',
        })
        self.assertEqual({r['output_data_type'] for r in rows}, set(OUTPUT_TYPES) - {'Ranking'})
        counts = Counter(r['response_format'] for r in rows if r['output_data_type'] == 'Count out of N')
        self.assertEqual(counts, {'Count out of 10': 452, 'Count out of 100': 688})
        for study in inventory()[0]:
            observed = {r['output_data_type'] for r in rows if r['survey_id'] == study['survey_id']}
            self.assertEqual(set(study['output_data_type'].split(' / ')), observed)
        for row in rows:
            if row['response_format'] in ('Percentage bands', 'Multiple choice', 'Number'):
                self.assertEqual(row['output_data_type'], row['response_format'])
            if row['response_format'] == 'Integer':
                self.assertEqual(row['output_data_type'], 'Number')

    def test_inventory_headers(self):
        tables = re.findall(r'<thead><tr>(.*?)</tr></thead>', PAGE)
        headers = [[s.split('<')[0] for s in re.findall(r'<th>(.*?)</th>', table)]
                   for table in tables]
        self.assertEqual(headers[0], [
            'Study', 'Unique questions', 'Countries / regions', 'Survey year',
            'One-line description', 'Example question', 'Question type',
            'Ground truth data type', 'Output data type', 'Human ground truth metric', 'Sources'])
        self.assertEqual(headers[1], [
            'Human question', 'Countries / regions', 'Waves', 'Latest human response', 'Human ground truth metric',
            'Ground truth for this wave', 'Ground truth timing', 'Reference date', 'Ground truth source', 'Ground truth data type',
            'Ground truth refreshable?'])
        wave = re.search(r'for\(const name of (\[.*?\])\)add\(head,', PAGE)
        self.assertEqual(ast.literal_eval(wave[1]), [
            'Wave / mode', 'Country / region', 'Question wording', 'Human response', 'Human ground truth metric',
            'Ground truth for this wave', 'Ground truth timing', 'Reference date', 'Reference source', 'Ground truth data type', 'Ground truth refreshable?'])

    def test_question_types_match_samples(self):
        studies, _ = inventory()
        for root in studies:
            for study in root.get('children', [root]):
                self.assertTrue(study['ground_truth_data_type'])
                for group in study['questions']:
                    samples = group.get('samples', [group])
                    kinds = {sample['ground_truth_data_type'] for sample in samples}
                    self.assertEqual(len(kinds), 1, samples[0]['question_id'])

    def test_political_wave_keys(self):
        studies, _ = inventory()
        appc = next(s for s in studies if s['survey_id'] == 'annenberg_civics')
        section = next(c for c in appc['children'] if c['survey_id'].endswith('-political'))
        rows = [g['samples'][0] for g in section['questions']]
        self.assertEqual({r['question_id']: (r['fieldwork_year'], r['fieldwork_answer'])
                          for r in rows}, {
            'appc_house_control_party': ('2024', 'Republican'),
            'appc_senate_control_party': ('2024', 'Democratic'),
        })
        for year in ('2023', '2026'):
            with self.assertRaises(ValueError):
                validate_wave_references(appc, [dict(rows[0], fieldwork_year=year)])

    def test_wave_reference_never_uses_latest_comparison(self):
        renderer = PAGE.split('function waveReference(')[1].split('let csvURL')[0]
        self.assertNotIn('latest', renderer)
        self.assertIn('waveReference(tr,item);', PAGE)
        self.assertIn('waveReference(tr,r,true);', PAGE)

    def test_no_fallback_to_latest_when_wave_data_missing(self):
        studies, _ = inventory()
        study = next(s for s in studies if s['survey_id'] == 'yougov_2022_group_shares')
        sample = study['questions'][0]
        for invalid in (dict(fieldwork_year='2026'), dict(fieldwork_source=''),
                        dict(fieldwork_pct='')):
            with self.assertRaises(ValueError):
                validate_wave_references(study, [dict(sample, **invalid)])

    def test_more_in_common_group_estimates(self):
        studies, _ = inventory()
        study = next(s for s in studies if s['survey_id'] == 'moreincommon')
        self.assertNotIn('children', study)
        self.assertEqual(len(study['questions']), 27)
        records = [r for group in study['questions'] for r in group['samples']]
        self.assertEqual(len(records), 51)
        self.assertEqual(len({(r['question_id'], r['respondent_group'], r['target_group'])
                              for r in records}), len(records))
        for group in study['questions']:
            shares = {}
            for r in group['samples']:
                self.assertNotEqual(r['question_id'], 'pr_share_republican')
                self.assertEqual(r['ground_truth_data_type'], 'N/A')
                self.assertEqual(r['survey_answer'], shares.setdefault(r['target_group'], r['survey_answer']))
                self.assertIn('#page=', r['survey_source'])

    def test_annenberg_question_types(self):
        studies, _ = inventory()
        root = next(s for s in studies if s['survey_id'] == 'annenberg_civics')
        for child in root['children']:
            expected = ('Statistical belief' if child['survey_id'].endswith('-statistic')
                        else 'Factual knowledge')
            self.assertEqual(child['question_type'], expected)
            for group in child['questions']:
                for sample in group['samples']:
                    self.assertEqual(sample['question_type'], expected)

    def test_inflation_market_and_survey_pairs(self):
        studies, _ = inventory()
        study = next(s for s in studies if s['survey_id'] == 'inflation_perceived_2025')
        group, = study['questions']
        rows = group['samples']
        self.assertEqual(len(rows), 45)
        self.assertEqual({r['question_id'] for r in rows}, {'perceived_inflation_12m'})
        self.assertEqual(len({r['market_code'] for r in rows}), 36)
        self.assertEqual(len({r['market_code'] for r in rows if r['survey_name'] != 'BIS'}
                             & {r['market_code'] for r in rows if r['survey_name'] == 'BIS'}), 9)
        self.assertEqual(len({(r['market_code'], r['wave']) for r in rows}), 45)
        months = {'BIS': '2025-03', 'ECB': '2025-12', 'Bank of Canada': '2025-11',
                  'Bank of England': '2025-11', 'Bank of Japan': '2025-11'}
        self.assertEqual({r['survey_name'] for r in rows}, set(months))
        for row in rows:
            self.assertEqual(row['fieldwork_year'], months[row['survey_name']])
            self.assertEqual(row['human_statistic'], 'Median')
            self.assertTrue(row['human_response_pct'] and row['survey_url'])
            self.assertEqual(row['index_type'], 'HICP' if row['survey_name'] == 'ECB' else 'CPI')

    def test_oecd_release_coverage_and_keys(self):
        studies, _ = inventory()
        study = next(s for s in studies if s['survey_id'] == 'oecd_infe')
        self.assertEqual(len(study['questions']), 4)
        rows = [r for group in study['questions'] for r in group['samples']]
        self.assertEqual(len(rows), 183)
        self.assertEqual(len({(r['market_code'], r['question_id']) for r in rows}), 183)
        self.assertEqual({r['publication_year'] for r in rows if r['market_code'] == 'ITA'}, {'2023'})
        self.assertEqual(len({r['market_code'] for r in rows}), 48)
        self.assertEqual(len({(r['market_code'], r['wave'], r['question_id']) for r in rows}), 183)
        self.assertEqual(sorted(len(g['samples']) for g in study['questions']), [39, 48, 48, 48])
        with (DATA / 'exclusions/oecd_infe_combined_interest.csv').open() as f:
            excluded = list(csv.DictReader(f))
        self.assertEqual(len(excluded), 10)
        self.assertEqual({r['human_statistic'] for r in excluded}, {'Share correct on both items'})
        self.assertEqual({r['question_id'] for r in excluded}, {'oecd_qk6_compound_interest'})
        kcl = next(s for s in studies if s['survey_id'] == 'kcl_mistaken_britain_2026')
        rankings = [r for child in kcl['children'] for g in child['questions']
                    for r in g['samples'] if r['human_statistic'] == 'Correct first choice']
        self.assertEqual((len(rankings), len({r['question_id'] for r in rankings})), (7, 7))
        self.assertEqual({r['output_data_type'] for r in rankings}, {'Multiple choice'})
        self.assertFalse(any(r['response_format'] == 'True / false' for r in rows))
        for r in rows:
            self.assertTrue(0 <= float(r['human_response_pct']) <= 100)
            self.assertNotIn(r['fieldwork_answer'], ('', 'correct', 'not_correct'))
            self.assertEqual(r['human_statistic'], 'Share correct')
            self.assertNotIn('both answers correct', r['fieldwork_answer'])

    def test_oecd_respondent_choices(self):
        studies, _ = inventory()
        study = next(s for s in studies if s['survey_id'] == 'oecd_infe')
        for group in study['questions']:
            for row in group['samples']:
                options = json.loads(row['response_options'] or '[]')
                purchasing_power = row['question_id'] == 'oecd_qk3_time_value_money'
                self.assertEqual(bool(row['volunteered_option']), purchasing_power)
                if purchasing_power:
                    self.assertEqual(len(options), 3)
                    self.assertTrue(row['volunteered_option'].startswith('It depends'))
                    self.assertNotIn(row['volunteered_option'], options)
                    self.assertEqual(options[-1], 'Less than they could buy today')
                elif 'choice' in row['response_format'].lower():
                    self.assertEqual(options, ['More than $110', 'Exactly $110', 'Less than $110',
                                               'Impossible to tell from the information given'])
                else:
                    self.assertFalse(options)

    def test_irish_and_dutch_belief_studies(self):
        studies = {s['survey_id']: s for s in inventory()[0]}
        ireland = studies['esri_2025_ireland']['questions']
        self.assertNotIn('douenne_2023_netherlands', studies)
        with (DATA / 'exclusions/douenne_2023_netherlands.csv').open() as source:
            dutch = list(csv.DictReader(source))
        self.assertEqual(len(ireland), 7)
        self.assertEqual(len(dutch), 2)
        self.assertEqual({q['human_statistic'] for q in ireland}, {'Weighted trimmed mean'})
        self.assertEqual({q['question_id'] for q in ireland if q['wording_status'].startswith('Reconstructed')},
                         {'recent_migrants_outside_eu_uk_na_share', 'tertiary_education_born_abroad'})
        for row in ireland + dutch:
            self.assertTrue(row['survey_url'] and row['fieldwork_source_type'])
            self.assertTrue(row['question'] and row['human_response_pct'] and row['fieldwork_pct'])
        self.assertEqual({r['question_id']: (r['human_response_pct'], r['fieldwork_pct'], r['latest_pct'])
                          for r in dutch}, {'income_top10_share': ('46.4', '26', ''),
                                            'wealth_top10_share': ('49.8', '62', '56')})

    def test_multicountry_beliefs(self):
        studies = {s['survey_id']: s for s in inventory()[0]}
        for sid, counts in {
            'sparkman_2022_climate': (7, 52, 377),
            'bursztyn_2024_gender_norms': (4, 60, 240),
            'meta_gender_equality_2020_2021': (4, 125, 452),
            'andre_2024_climate_wtp': (1, 125, 125),
            'geiger_2025_pluralistic_ignorance': (1, 11, 55),
        }.items():
            groups = studies[sid]['questions']
            rows = [row for group in groups for row in group['samples']]
            self.assertEqual((len(groups), len({r['place_id'] for r in rows}), len(rows)), counts)
            self.assertEqual(len({(r['unit_id'], r['item_id']) for r in rows}), len(rows))
            for r in rows:
                self.assertEqual(r['ground_truth_data_type'], 'N/A')
                self.assertFalse(r['fieldwork_source'] or r['latest_source'])
                self.assertTrue(0 <= float(r['human_response_pct']) <= 100)
                self.assertTrue(0 <= float(r['survey_answer'].rstrip('%')) <= 100)
                self.assertTrue(r['survey_source'] and r['survey_year'] and r['wording_status'])
                if sid.startswith('geiger'):
                    self.assertTrue(r['response_option'])
                    self.assertEqual(r['survey_year'], '2020')

    def test_statistical_references_by_place(self):
        studies = {s['survey_id']: s for s in inventory()[0]}
        for sid, expected in {
            'ipsos_perils_2020_causes_of_death_deck': (6, 190, 184),
            'ipsos_ageing_2025': (3, 96, 96),
            'ipsos_perils_2024_report': (3, 90, 0),
            'burden_ono_2020': (2, 51, 51),
            'eb_sp519_immigrant_share': (1, 27, 27),
        }.items():
            groups = studies[sid]['questions']
            rows = [r for g in groups for r in g['samples']]
            self.assertEqual((len(groups), len(rows), sum(bool(r['latest_pct']) for r in rows)), expected)
            self.assertEqual(len({(r['place_id'], r['question_id']) for r in rows}), len(rows))
            for r in rows:
                self.assertTrue(0 <= float(r['human_response_pct']) <= 100)
                self.assertTrue(r['fieldwork_source'] and r['study_source'])
                self.assertTrue(bool(r['fieldwork_pct']) != bool(r['fieldwork_answer']))
                self.assertEqual(r['analysis_role'], 'main')
                self.assertRegex(r['fieldwork_year'], r'^(?:[0-9]{4}(?:–[0-9]{4})?|Not known)$')
                if r['latest_pct']:
                    self.assertTrue(0 <= float(r['latest_pct']) <= 100)
                    self.assertGreater(int(r['latest_year']), int(r['fieldwork_year']))
                    self.assertTrue(r['latest_source'] and r['latest_source_type'])
        eb = studies['eb_sp519_immigrant_share']
        with (DATA / 'exclusions/eb_sp519_legal_status.csv').open() as f:
            excluded = list(csv.DictReader(f))
        self.assertEqual({r['question_id'] for r in excluded}, {'immigrants_more_legal_or_illegal'})
        self.assertEqual(len({r['place_id'] for r in excluded}), 27)
        record = eb['questions'][0]['samples'][0]
        self.assertEqual(record['question_id'], 'immigrant_share_non_eu_born')
        self.assertEqual(record['fieldwork_year'], '2022')
        with self.assertRaises(ValueError):
            validate_wave_references(eb, [dict(record, fieldwork_year='2025')])

    def test_recent_study_references(self):
        studies = {s['survey_id']: s for s in inventory()[0]}
        self.assertNotIn('ipsos_homicide_2024', studies)
        with (DATA / 'exclusions/ipsos_homicide_2024.csv').open() as f:
            archived = list(csv.DictReader(f))
        self.assertEqual(len({r['place_id'] for r in archived}), 30)
        self.assertEqual(len({r['question_id'] for r in archived}), 1)
        study = studies['ipsos_perils_2024_report']
        count = 60
        rows = [r for g in study['questions'] for r in g['samples']]
        self.assertEqual(study['latest_coverage'], f'{count}/{len(rows)}')
        self.assertEqual(sum(r['latest_status'] == 'study_recent' for r in rows), count)
        for r in rows:
            self.assertEqual(r['latest_status'] == 'study_recent', r['fieldwork_year'].endswith('2024'))
            if r['question_id'] == 'muslim_share':
                self.assertIn('Ipsos reported', r['fieldwork_notes'])
                self.assertEqual(r['fieldwork_year'], '2020')

    def test_final_survey_selection(self):
        studies = {s['survey_id']: s for s in inventory()[0]}
        for sid, count in [('eb516_volume_a', 380), ('eb522_volume_a', 108), ('eb104_volume_a', 111)]:
            records = [r for g in studies[sid]['questions'] for r in g['samples']]
            self.assertEqual(len(records), count)
            for r in records:
                shares = json.loads(r['option_shares_pct'])
                self.assertEqual(set(shares), {'True', 'False', "Don't know"})
                self.assertEqual(sum(map(float, shares.values())), 100)
                self.assertEqual(shares[r['fieldwork_answer']], float(r['human_response_pct']))

        def samples(sid):
            return [r for g in studies[sid]['questions'] for r in g['samples']]

        gap = samples('gapminder_refugee_2023_report')
        with (DATA / 'exclusions/gapminder_unhcr_funding.csv').open() as f:
            excluded = list(csv.DictReader(f))
        self.assertEqual((len(gap), len(excluded)), (56, 7))
        self.assertEqual({r['question_id'] for r in excluded}, {'gm_q4_unhcr_funding_change'})
        self.assertFalse(any(r['question_id'] == 'gm_q4_unhcr_funding_change' for r in gap))
        beliefs = samples('conspiracy_2020')
        self.assertEqual(len(beliefs), 40)
        for r in beliefs:
            self.assertEqual(r['ground_truth_data_type'], 'N/A')
            self.assertFalse(r['fieldwork_answer'] or r['fieldwork_source'] or r['latest_source'])
            shares = json.loads(r['option_shares_pct'])
            self.assertAlmostEqual(float(r['human_response_pct']),
                                   shares['Probably true'] + shares['Definitely true'], delta=0.101)
        dhs = samples('dhs_knowledge_2020plus')
        self.assertEqual((len(dhs), len({r['place_id'] for r in dhs})), (62, 26))
        for r in dhs:
            self.assertIn('English model', r['wording_status'])
            if r['question_id'] == 'dhs_fertile_period':
                self.assertIn('If yes', r['question'])
                self.assertIn('Halfway between two periods', json.loads(r['option_shares_pct']))
            else:
                self.assertEqual(set(json.loads(r['option_shares_pct'])), {'Correct', 'All other outcomes'})
