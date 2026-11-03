from carroll_life_v3 import evaluation_metrics, evaluate_policy, life


def always_invalid_policy(request):
    return "NOT_A_VALID_OPTION"


def test_invalid_policy_has_zero_valid_response_rate():
    report = evaluate_policy(always_invalid_policy, count=1)

    assert report["decision_count"] > 0
    assert report["valid_response_rate"] == 0.0
    assert report["invalid_or_failed_policy_responses"] == report["decision_count"]


def test_external_metrics_exclude_built_in_fallbacks_from_success_rate():
    agent = life(seed=1983, policy=always_invalid_policy)
    metrics = evaluation_metrics(agent)

    assert metrics["external_policy_calls"] > 0
    assert metrics["valid_external_decisions"] == 0
    assert metrics["valid_response_rate"] == 0.0
    assert metrics["decisions"] == metrics["external_policy_calls"]
