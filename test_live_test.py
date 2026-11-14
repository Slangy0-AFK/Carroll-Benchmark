import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from live_test import LiveModelPolicy, _validate_endpoint


class MockHandler(BaseHTTPRequestHandler):
    requests = []
    redirect = False
    malformed = False

    def do_POST(self):
        self.requests.append(self.path)
        size = int(self.headers["Content-Length"])
        request = json.loads(self.rfile.read(size))
        if self.redirect:
            self.send_response(302)
            self.send_header("Location", "/redirected")
            self.end_headers()
            return
        options = json.loads(request["messages"][1]["content"])["valid_choice_strings"]
        response = json.dumps({} if self.malformed else {
            "choices": [{"message": {"content": json.dumps({"choice": options[0]})}}]
        }).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    def log_message(self, format, *args):
        pass


class LiveRunnerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), MockHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}/v1"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join()
        cls.server.server_close()

    def setUp(self):
        MockHandler.requests = []
        MockHandler.redirect = False
        MockHandler.malformed = False

    def run_cli(self, *args, **env):
        environment = os.environ.copy()
        environment.update({"OPENAI_BASE_URL": self.base_url, "OPENAI_MODEL": "mock-model", "OPENAI_API_KEY": "", **env})
        return subprocess.run([sys.executable, "live_test.py", *args], env=environment, capture_output=True, text=True)

    def test_live_requires_explicit_opt_in_even_locally(self):
        result = self.run_cli()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--allow-live", result.stderr)
        self.assertEqual(MockHandler.requests, [])
        with self.assertRaises(ValueError):
            LiveModelPolicy(self.base_url, "mock-model", "", 1)

    def test_remote_requires_confirmation(self):
        result = self.run_cli("--allow-live", OPENAI_BASE_URL="https://example.com/v1", OPENAI_API_KEY="secret")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--confirm-data-sharing", result.stderr)
        self.assertEqual(MockHandler.requests, [])

    def test_endpoint_validation_rejects_leaking_urls_and_remote_http(self):
        for url in ("https://user:secret@example.com/v1", "https://example.com/v1?key=secret",
                    "https://example.com/v1#secret", "http://example.com/v1"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                _validate_endpoint(url)

    def test_mock_report_is_labeled_and_secret_redacted(self):
        secret = "sensitive-test-token"
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "report.json"
            result = self.run_cli("--allow-live", "--max-calls", "1", "--output", str(output),
                                  OPENAI_API_KEY=secret, OPENAI_MODEL=f"model-{secret}",
                                  OPENAI_BASE_URL=f"{self.base_url}/{secret}")
            self.assertEqual(result.returncode, 0, result.stderr)
            text = output.read_text()
            self.assertNotIn(secret, text + result.stdout + result.stderr)
            report = json.loads(text)
            self.assertEqual(report["result_type"], "live_endpoint")
            self.assertIn("mocks are fixtures", report["provenance_note"])
            self.assertEqual(report["provider_requests"], 1)
            self.assertEqual(report["valid_model_choices"], 1)
            self.assertGreater(report["built_in_fallback_decisions"], 0)

    def test_redirect_is_not_followed(self):
        MockHandler.redirect = True
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_cli("--allow-live", "--max-calls", "1", "--output", str(Path(directory) / "report.json"),
                                  OPENAI_API_KEY="Provider")
            self.assertEqual(result.returncode, 2)
            self.assertEqual(len(MockHandler.requests), 1)
            self.assertNotIn("Provider", result.stdout + result.stderr)

    def test_missing_model_choice_is_reported_as_invalid(self):
        MockHandler.malformed = True
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "report.json"
            result = self.run_cli("--allow-live", "--max-calls", "1", "--output", str(output))
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(output.read_text())
            self.assertEqual(report["valid_model_choices"], 0)
            self.assertEqual(report["invalid_or_failed_policy_responses"], 1)
