import unittest
from benchmark_matrix import schema_for
from benchmark_fast import shorten

class FastSchemaTests(unittest.TestCase):
    def test_shortening_preserves_original_schema_and_native_minimal_bounds(self):
        original=schema_for('minimal',['S6'])
        revised=shorten(original,'minimal')
        self.assertEqual(original['properties']['answer']['maxLength'],900)
        self.assertLessEqual(revised['properties']['answer']['maxLength'],300)
        self.assertLessEqual(revised['properties']['distractors']['items']['maxLength'],300)
        self.assertEqual(revised['properties']['distractors']['minItems'],3)
    def test_compact_limits_stay_inside_native_contract(self):
        revised=shorten(schema_for('compact',['S6']),'compact')
        q=revised['properties']['questions']['items']['properties']
        self.assertLessEqual(q['stem']['maxLength'],600)
        self.assertLessEqual(q['options']['items']['maxLength'],300)
        self.assertEqual(q['options']['minItems'],4)
        self.assertLessEqual(q['evidence_ids']['maxItems'],3)

if __name__=='__main__':unittest.main()
