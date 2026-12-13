import unittest

from domain import EXAMPLE, analyse


class ParticipationTests(unittest.TestCase):
    def test_case_09(self):
        result = analyse(EXAMPLE)
        self.assertEqual(result["repeat_percent_bounds_rounded"], [63, 100])
        self.assertEqual(result["unknown_outcomes"], 74)
        self.assertEqual(result["additional_confirmations_needed"], 14)
        self.assertIn("bridging", result["survey_review"])

    def test_exact_threshold_uses_people(self):
        result = analyse(dict(EXAMPLE, unique_entrants=3, confirmed_repeats=2,
                              confirmed_non_returns=1, benchmark_percent=67))
        self.assertEqual(result["minimum_count_for_benchmark"], 3)
        self.assertIsNone(result["additional_confirmations_needed"])

    def test_already_reached(self):
        result = analyse(dict(EXAMPLE, benchmark_percent=63))
        self.assertEqual(result["additional_confirmations_needed"], 0)

    def test_impossible_counts(self):
        self.assertIn("review", analyse(dict(EXAMPLE, confirmed_non_returns=75)))
