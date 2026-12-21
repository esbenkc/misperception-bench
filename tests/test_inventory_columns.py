"""Keep the study, question and wave views in sync with the inventory schema."""
import ast
import re
import unittest

from scripts.preview_studies import PAGE, inventory


class InventoryColumns(unittest.TestCase):
    def test_inventory_headers(self):
        tables = re.findall(r'<thead><tr>(.*?)</tr></thead>', PAGE)
        headers = [[s.split('<')[0] for s in re.findall(r'<th>(.*?)</th>', table)]
                   for table in tables]
        self.assertEqual(headers[0], [
            'Study', 'Unique questions', 'Countries / regions', 'Survey year',
            'One-line description', 'Example question', 'Question type',
            'Ground truth data type', 'Output data type', 'Human ground truth metric', 'Sources'])
        self.assertEqual(headers[1], [
            'Human question', 'Countries / regions', 'Waves', 'Latest human response',
            'Ground truth for this wave', 'Ground truth source', 'Ground truth data type',
            'Ground truth refreshable?'])
        wave = re.search(r'for\(const name of (\[.*?\])\)add\(head,', PAGE)
        self.assertEqual(ast.literal_eval(wave[1]), [
            'Wave / mode', 'Country / region', 'Question wording', 'Human response',
            'Ground truth for this wave', 'Reference source', 'Ground truth data type'])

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
        summary = PAGE.split('function questionRow(')[1].split('function showStudy(')[0]
        self.assertIn("reference(tr,item,item.survey_answer?'survey':'fieldwork')", summary)
        self.assertNotIn("reference(tr,item,'latest')", summary)
