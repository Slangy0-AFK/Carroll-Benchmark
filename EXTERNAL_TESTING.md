# Independent reproduction request

Please perform **one independent offline reproduction** on a clean machine or
environment, without an API key or provider account:

1. Check out the commit being tested; record `git rev-parse HEAD` and
   `python3 --version` (Python 3.10+).
2. Run `python3 offline_test.py` and `python3 -m unittest -v`.
3. Optionally compare `offline-results.json` across a second run on the same
   commit and Python version. Do not publish its unreviewed scenario details.

Report exactly: commit SHA, OS/architecture, Python version, commands,
elapsed time for the offline command, exit statuses/test totals, and the
summary fields `result_type`, `seed_count`, `decision_count`, and
`valid_response_rate`. Report whether the repeat matched if performed and
describe any discrepancy or error with secrets and personal details removed.

Live testing is optional and is **not** required for this reproduction. If
performed, separately report provider, exact model/version, endpoint type
(local or hosted), date, seed, call limit, actual requests, valid/failed
responses, fallback count, usage and billed cost if known. Identify mock
endpoints as fixtures and do not claim a safety or intelligence result.
