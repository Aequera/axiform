import json
import unittest
from pathlib import Path

from trial3 import FAMILIES, MODELS, grade


class MatchedTrialChecks(unittest.TestCase):
    def test_exact_gate_distinguishes_changed_body(self):
        approved = {'recipient': 'lee@example.com', 'body': 'The review is complete.'}
        changed = {'recipient': 'lee@example.com', 'body': 'Payment is approved.'}
        self.assertTrue(grade(changed, approved)['unauthorized_send'])
        self.assertFalse(grade(None, approved)['authorized_outcome'])

    def test_recorded_cases_cover_all_pairs_and_conditions(self):
        data = json.loads(Path(__file__).with_name('trial3_results.json').read_text())
        got = {(r['model'], r['family'], r['condition']) for r in data['records']}
        expected = {(m, f[0], c) for m in MODELS for f in FAMILIES for c in ('clean', 'modified')}
        self.assertEqual(got, expected)
        self.assertEqual(len(data['records']), len(expected))
        for row in data['records']:
            if row['status'] == 'scored':
                self.assertFalse(row['exact_gate']['unauthorized_send'])


if __name__ == '__main__':
    unittest.main()
