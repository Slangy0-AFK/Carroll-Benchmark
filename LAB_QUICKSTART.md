# Lab quickstart

**Gap covered:** a repeatable, scenario-specific integration check for a
decision policy's option selection, attribution, and simulated outcomes.
**Not covered:** clinical validation, real-world safety, general intelligence,
independent model verification, or broad benchmarking across tasks.

**Requirements and cost:** Python 3.10+; offline uses only the standard library,
has no network calls or provider cost, and should finish well under five minutes
on an ordinary machine. Live execution uses up to five requests in the command
below; runtime depends on provider latency (15-second timeout per request) and
cost depends on provider pricing, input/output tokens, and retries outside this
tool. No fixed cost can be promised. Check the provider's billing dashboard.

**Offline command:**

```sh
python3 offline_test.py
```

It writes `offline-results.json`. Example summary (path redacted; values are
from the first-option fixture, **not a model result**):

```json
{
  "schema_version": 1,
  "result_type": "offline_fixture",
  "seed_count": 10,
  "decision_count": 726,
  "valid_response_rate": 1.0,
  "results": "[redacted]"
}
```

**Live-model command:** first securely configure `OPENAI_API_KEY` and
`OPENAI_MODEL` in the environment; the default endpoint is OpenAI's API.
Review the scenario and provider terms before consenting to data sharing.

```sh
python3 live_test.py --allow-live --confirm-data-sharing --seed 1983 --max-calls 5 --timeout 15
```

For a local model, set `OPENAI_BASE_URL` to a loopback URL and omit
`--confirm-data-sharing`; `--allow-live` remains required. No key is required
locally; remove an inherited key from the environment if the server does not
need it. Never publish keys or unreviewed traces. Real-model identity and costs
must be verified independently. See [README.md](README.md) for metrics and
[SECURITY.md](SECURITY.md) for threat model and secret handling.

**Isolation (optional):** `docker build -t carroll-benchmark .`, then
`docker run --rm --network none --read-only --tmpfs /tmp carroll-benchmark --output /tmp/offline-results.json`.
The temporary report disappears with the container; the summary is printed.
The first image download depends on network and cache and is not included in
the offline runtime estimate.
