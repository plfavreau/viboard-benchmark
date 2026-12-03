"""Run: python3 -m unittest discover -s scoring/tests -v   (from the repository root)"""
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from score import edits, ftoks, number_found, score_clip, wtoks  # noqa: E402
from stats import paired_diff, percentile, pooled  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))


def clip(ref, cid='x', nums=None):
    return {'id': cid, 'reference': ref, 'reference_formatted': ref, 'number_values': nums or []}


class Normalization(unittest.TestCase):
    def test_edit_distance(self):
        self.assertEqual(edits('a b c'.split(), 'a x c d'.split()), 2)  # 1 substitution + 1 insertion

    def test_wer_ignores_case_punctuation_and_separators(self):
        self.assertEqual(wtoks('I paid 1,500 euros.'), wtoks('i paid 1.500'))
        self.assertEqual(wtoks('Rp99.000'), wtoks('99 ribu rupiah'))

    def test_fwer_keeps_case_and_punctuation(self):
        self.assertNotEqual(ftoks('Tu viens ?'), ftoks('tu viens'))
        self.assertEqual(edits(ftoks('Tu viens ?'), ftoks('Tu viens')), 1)
        self.assertEqual(ftoks('2.345.678 €'), ftoks('2,345,678 €'))  # separator style is not scored

    def test_numbers_by_value(self):
        self.assertTrue(number_found('99.95', 'il me reste 99,95 €'))
        self.assertFalse(number_found('99.95', '99 dollars and 95 cents'))
        self.assertTrue(number_found('tel:3471234567', 'chiamami al 347 123 4567'))

    def test_score_clip(self):
        o = score_clip(clip('The meeting is at 2:30 PM.', nums=['2:30']), 'the meeting is at 2:30 pm')
        self.assertEqual((o['err'], o['n'], o['num_ok']), (0, 6, 1))
        self.assertGreater(o['ferr'], 0)


class Statistics(unittest.TestCase):
    def test_pooled_is_ratio_of_sums(self):
        self.assertAlmostEqual(pooled([{'err': 1, 'n': 10}, {'err': 0, 'n': 90}]), 1.0)

    def test_paired_identical_runs(self):
        rows = [{'err': i % 3, 'n': 10} for i in range(30)]
        d, ci = paired_diff(rows, rows)
        self.assertEqual((d, ci), (0.0, (0.0, 0.0)))

    def test_percentile_matches_linear_interpolation(self):
        self.assertAlmostEqual(percentile([1, 2, 3, 4, 5], .9), 4.6)


class Reproduction(unittest.TestCase):
    def test_published_tables(self):
        out = subprocess.run([sys.executable, os.path.join(ROOT, 'scoring', 'rescore.py')], capture_output=True, text=True, check=True).stdout
        for line in ['| viboard-run1 | 107 | 5.3 [3.8, 7.1] | 11.3 [9.2, 13.7] | 67 / 70 |',
                     '| wispr-flow | 107 | 6.1 [4.3, 8.1] | 13.7 [11.0, 16.8] | 62 / 70 |',
                     '| viboard-2.5.3 | 107 | 4.9 [3.6, 6.4] | 10.1 [8.2, 12.2] | 65 / 70 |',
                     '| wispr-flow | 107 | +1.2 [-0.7, +3.3] | +3.6 [+0.9, +6.3] |',
                     '| Viboard 2.5.2 | 0.26 [0.15, 0.43] (n=35) | 1.43 | 77% |',
                     'median = +1.10 s, 95% CI [+0.83, +1.23]']:
            self.assertIn(line, out)


if __name__ == '__main__':
    unittest.main()
