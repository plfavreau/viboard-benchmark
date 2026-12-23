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
from style_check import cases, check  # noqa: E402
from validate import check_result  # noqa: E402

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


class Validation(unittest.TestCase):
    MANIFEST = [{'id': 'a', 'scored': True}, {'id': 'b', 'scored': True}]

    def result(self, **kw):
        d = {'app': 'X', 'version': '1.0', 'run': 'first pass', 'dates': '2026-12-01', 'note': 'none',
             'clips': {'a': {'text': 'hello'}, 'b': {'text': 'world'}}}
        d.update(kw)
        return d

    def test_valid_file(self):
        self.assertEqual(check_result(self.result(), self.MANIFEST), ([], []))

    def test_unknown_clip_null_text_and_bad_date_are_errors(self):
        d = self.result(dates='1 December', clips={'a': {'text': None}, 'zz': {'text': 'x'}})
        self.assertEqual(len(check_result(d, self.MANIFEST)[0]), 3)

    def test_missing_and_empty_clips_are_warnings(self):
        err, warn = check_result(self.result(clips={'a': {'text': ''}}), self.MANIFEST)
        self.assertEqual((err, len(warn)), ([], 2))

    def test_submission_needs_the_setup(self):
        self.assertEqual(len(check_result(self.result(), self.MANIFEST, submission=True)[0]), 6)


class StyleCases(unittest.TestCase):
    def test_every_case_is_complete(self):
        cs = cases()
        self.assertEqual(len({c['id'] for c in cs}), 191)
        for c in cs:
            self.assertTrue(c['instructions'] and c['dictation'])
            check(c, c['dictation'])  # every pattern compiles

    def test_check(self):
        c = next(c for c in cases() if c['id'] == 't24-en-1')
        self.assertEqual(check(c, 'Dinner is at 20:00 and the movie starts at 22:15.'), {'instructions': [], 'values': [], 'executed': []})
        r = check(c, 'Dinner is at 8 pm and the movie starts at 11:15 pm.')
        self.assertTrue(r['instructions'] and r['values'])


class Reproduction(unittest.TestCase):
    def test_detailed_tables(self):
        subprocess.run([sys.executable, os.path.join(ROOT, 'scoring', 'tables.py'), '--check'], capture_output=True, check=True)

    def test_repository_data(self):
        subprocess.run([sys.executable, os.path.join(ROOT, 'scoring', 'validate.py'), '--repo'], capture_output=True, check=True)

    def test_published_tables(self):
        out = subprocess.run([sys.executable, os.path.join(ROOT, 'scoring', 'rescore.py')], capture_output=True, text=True, check=True).stdout
        for line in ['| viboard-run1 | 107 | 5.3 [3.8, 7.1] | 11.3 [9.2, 13.7] | 67 / 70 |',
                     '| wispr-flow | 107 | 6.1 [4.3, 8.1] | 13.7 [11.0, 16.8] | 62 / 70 |',
                     '| viboard-2.5.3 | 107 | 4.9 [3.6, 6.4] | 10.1 [8.2, 12.2] | 65 / 70 |',
                     '| viboard-2.5.3-dec2-run1 | 107 | 5.1 [3.7, 6.7] | 11.0 [9.0, 13.1] | 63 / 70 |',
                     '| viboard-2.5.3-dec2-run2 | 107 | 5.7 [4.0, 7.9] | 11.6 [9.3, 14.2] | 64 / 70 |',
                     '| wispr-flow | 107 | +1.2 [-0.7, +3.3] | +3.6 [+0.9, +6.3] |',
                     '| Viboard 2.5.1 dev | 0.26 [0.15, 0.43] (n=35) | 1.43 | 77% |',
                     'median = +1.10 s, 95% CI [+0.83, +1.23]']:
            self.assertIn(line, out)


if __name__ == '__main__':
    unittest.main()
