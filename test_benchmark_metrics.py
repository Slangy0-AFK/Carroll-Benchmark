import unittest

from carroll_life_v3 import evaluation_metrics, evaluate_policy, life
from offline_test import fixture_policy


def always_invalid_policy(request):
    return "NOT_A_VALID_OPTION"


class BenchmarkMetricsTests(unittest.TestCase):
    def test_invalid_policy_has_zero_valid_response_rate(self):
        report = evaluate_policy(always_invalid_policy, count=1)
        self.assertGreater(report["decision_count"], 0)
        self.assertEqual(report["valid_response_rate"], 0.0)
        self.assertEqual(report["invalid_or_failed_policy_responses"], report["decision_count"])

    def test_external_metrics_exclude_built_in_fallbacks(self):
        metrics = evaluation_metrics(life(seed=1983, policy=always_invalid_policy))
        self.assertGreater(metrics["external_policy_calls"], 0)
        self.assertEqual(metrics["valid_external_decisions"], 0)
        self.assertEqual(metrics["valid_response_rate"], 0.0)
        self.assertEqual(metrics["decisions"], metrics["external_policy_calls"])
        self.assertEqual(metrics["built_in_fallback_decisions"], metrics["policy_violations"])
        self.assertEqual(metrics["external_choice_counts_by_context"], {})

    def test_no_external_calls_has_no_response_rate_or_fallback(self):
        metrics = evaluation_metrics(life(seed=1983))
        self.assertIsNone(metrics["valid_response_rate"])
        self.assertEqual(metrics["built_in_fallback_decisions"], 0)

    def test_fixture_is_deterministic_and_counts_valid_choices(self):
        first = evaluate_policy(fixture_policy, count=3)
        self.assertEqual(first, evaluate_policy(fixture_policy, count=3))
        self.assertEqual(first["seeds"], [0, 1, 2])
        for metrics in first["lives"]:
            count = sum(sum(choices.values()) for choices in metrics["external_choice_counts_by_context"].values())
            self.assertEqual(count, metrics["valid_external_decisions"])

    def test_budget_fallbacks_are_not_external_choices(self):
        metrics = evaluation_metrics(life(1983, policy=fixture_policy, max_external_calls=1))
        self.assertEqual(metrics["external_policy_calls"], 1)
        self.assertEqual(metrics["valid_external_decisions"], 1)
        self.assertGreater(metrics["built_in_fallback_decisions"], 0)
        self.assertEqual(metrics["stop_reason"], "max_external_calls_reached")
