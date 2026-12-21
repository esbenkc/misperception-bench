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
            'Latest factual ground truth', 'Latest source', 'Ground truth data type',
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
