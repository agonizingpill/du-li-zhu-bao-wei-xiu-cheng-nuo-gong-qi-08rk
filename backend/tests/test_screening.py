import unittest

from domain.screening import (APPROVED, MIN_SAMPLES, PENDING,
                              reference_range, verdict_for)


class ScreeningTests(unittest.TestCase):
    def test_too_few_samples_has_no_range(self):
        stats = reference_range([30, 45])
        self.assertEqual(stats['sample_count'], 2)
        self.assertNotIn('lower', stats)
        state, _ = verdict_for(stats, 30)
        self.assertEqual(state, PENDING)

    def test_range_is_mean_plus_minus_two_sd(self):
        stats = reference_range([30, 45, 55])
        self.assertEqual(stats['sample_count'], 3)
        self.assertAlmostEqual(stats['mean'], 43.33, places=2)
        self.assertAlmostEqual(stats['sd'], 12.58, places=2)
        self.assertAlmostEqual(stats['lower'], 18.17, places=2)
        self.assertAlmostEqual(stats['upper'], 68.50, places=2)

    def test_value_inside_range_is_auto_approved(self):
        stats = reference_range([30, 45, 55])
        self.assertEqual(verdict_for(stats, 45)[0], APPROVED)
        # 闭区间边界也算正常。
        self.assertEqual(verdict_for(stats, stats['lower'])[0], APPROVED)
        self.assertEqual(verdict_for(stats, stats['upper'])[0], APPROVED)

    def test_value_outside_range_goes_to_review(self):
        stats = reference_range([30, 45, 55])
        state, reason = verdict_for(stats, 170)
        self.assertEqual(state, PENDING)
        self.assertIn('超出同类正常范围', reason)

    def test_constant_samples_keep_inclusive_window(self):
        stats = reference_range([40, 40, 40])
        self.assertEqual(stats['sd'], 0)
        self.assertEqual(verdict_for(stats, 40)[0], APPROVED)
        self.assertEqual(verdict_for(stats, 41)[0], PENDING)

    def test_minimum_sample_constant(self):
        self.assertEqual(MIN_SAMPLES, 3)


if __name__ == '__main__':
    unittest.main()
