import json
import tempfile
import unittest
import unicodedata
from pathlib import Path
from evaluate_repair200 import CRITERIA, review_score, inspect
from source_spans import original_span


class SourceSpans(unittest.TestCase):
    def test_unicode_and_layout_match_returns_actual_bytes(self):
        raw = 'prefix ' + unicodedata.normalize('NFD', 'Học máy') + '\n  và dữ liệu. suffix'
        class Page:
            def get_text(self, **kwargs):
                return raw
        actual = original_span([Page()], 1, 'Học máy và dữ liệu.')
        self.assertIn(actual, raw)
        self.assertIn('\n  ', actual)
        self.assertNotEqual(actual, 'Học máy và dữ liệu.')

    def test_unsupported_quote_is_rejected(self):
        class Page:
            def get_text(self, **kwargs):
                return 'Nguồn không có kết luận này.'
        with self.assertRaises(ValueError):
            original_span([Page()], 1, 'Một kết luận khác')


class ReviewGuards(unittest.TestCase):
    def test_malformed_quiz_cannot_pass_semantic_flags(self):
        row = dict(id='a', raw='broken', reason='Invalid JSON', **{k: True for k in CRITERIA})
        self.assertEqual(review_score({'results': [row]}, {'a': {'target': {}}})['semantic_pass'], 0)

    def test_refusal_requires_null_and_source_justification(self):
        row = dict(id='a', raw='null', reason='Missing measurements', refusal_justified=True)
        self.assertEqual(review_score({'results': [row]}, {'a': {'target': None}})['correct_refusals'], 1)
        row['refusal_justified'] = False
        self.assertEqual(review_score({'results': [row]}, {'a': {'target': None}})['correct_refusals'], 0)

    def test_pending_review_blocks_selection(self):
        row = dict(id='a', raw='null', reason='Pending', refusal_justified=None)
        with self.assertRaises(ValueError):
            review_score({'results': [row]}, {'a': {'target': None}})

    def test_duplicate_reviews_are_rejected(self):
        row = dict(id='a', raw='null', reason='Missing input', refusal_justified=True)
        with self.assertRaises(ValueError):
            review_score({'results': [row, row]}, {'a': {'target': None}})

    def test_extra_retry_is_rejected(self):
        with self.assertRaises(ValueError):
            inspect([dict(id='a', raw='null', attempts=[{'raw': 'null'}] * 3)], {'a': {'target': None}})


class FrozenDataset(unittest.TestCase):
    def test_split_sources_and_supervised_labels(self):
        dataset = Path(__file__).resolve().parents[1] / 'datasets/minimal_repair200_v2_20261031'
        samples = [json.loads(l) for l in (dataset / 'samples.jsonl').read_text(encoding='utf-8').splitlines()]
        pages = {}
        groups = {}
        for row in samples:
            self.assertEqual(groups.setdefault(row['group'], row['split']), row['split'])
            for page in row['pages']:
                self.assertEqual(pages.setdefault((row['course'], page), row['split']), row['split'])
        for split, expected in [('train', 200), ('validation', 20), ('test', 30)]:
            rows = [json.loads(l) for l in (dataset / 'tokenized' / (split + '.jsonl')).read_text(encoding='utf-8').splitlines()]
            self.assertEqual(len(rows), expected)
            for row in rows:
                labels = row['labels']
                self.assertEqual(len(labels), len(row['input_ids']))
                supervised = [i for i, v in enumerate(labels) if v != -100]
                self.assertTrue(supervised)
                self.assertGreater(supervised[0], 0)
                self.assertEqual(supervised, list(range(supervised[0], supervised[-1] + 1)))
                self.assertTrue(all(labels[i] == row['input_ids'][i] for i in supervised))
                self.assertLessEqual(len(labels), 1536)


if __name__ == '__main__':
    unittest.main()
