"""Run a reproducible, non-model policy fixture using only the standard library."""
import argparse
import json
from pathlib import Path

from carroll_life_v3 import DecisionRequest, evaluate_policy


def fixture_policy(request: DecisionRequest) -> str:
    return request.options[0]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=10, help="number of fixed seeds, starting at zero")
    parser.add_argument("--output", type=Path, default=Path("offline-results.json"), help="JSON report path")
    args = parser.parse_args()
    if args.count <= 0:
        parser.error("--count must be positive")

    report = evaluate_policy(fixture_policy, count=args.count)
    report["result_type"] = "offline_fixture"
    report["fixture"] = "first_valid_option"
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "schema_version": report["schema_version"],
        "result_type": report["result_type"],
        "seed_count": report["seed_count"],
        "decision_count": report["decision_count"],
        "valid_response_rate": report["valid_response_rate"],
        "results": str(args.output),
    }, indent=2))


if __name__ == "__main__":
    main()
