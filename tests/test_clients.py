"""Run CLI integration checks against a synthetic loopback HTTP service."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs

ROOT = Path(__file__).resolve().parents[1]
FAKE_KEY = "offline-test-placeholder"
SPORTS = [{"id": 1, "name": "Football", "count": 2, "countries": [
    {"id": 100, "name": "Example Country", "count": 2, "leagues": [
        {"id": 200, "name": "Example League", "count": 2}]}]}]
EVENT = {"id": "9007199254740993", "home": "Example FC", "away": "Sample United",
         "home_score": 1, "away_score": 0}
RESPONSES = {
    "sports": SPORTS, "countries": SPORTS[0]["countries"],
    "leagues": SPORTS[0]["countries"][0]["leagues"], "fixtures": [EVENT],
    "markets": EVENT, "inplay": [EVENT], "inplay_markets": EVENT,
    "usage": {"sample": True},
}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        url = urlsplit(self.path)
        endpoint = url.path.rsplit("/", 1)[-1]
        params = parse_qs(url.query)
        if self.headers.get("X-API-Key") != FAKE_KEY:
            status, data = 401, {"success": False, "error": "unauthorized"}
        elif endpoint == "usage":
            status, data = 429, {"success": False, "error": "rate_limit"}
        elif endpoint == "markets" and params.get("event") == ["999"]:
            status, data = 200, {"success": False, "error": "synthetic_failure"}
        elif endpoint == "markets" and params.get("event") == ["888"]:
            self.send_response(302)
            self.send_header("Location", "/v1/sports")
            self.end_headers()
            return
        elif endpoint in RESPONSES:
            status, data = 200, {"success": True, "data": RESPONSES[endpoint]}
        else:
            status, data = 404, {"success": False}
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("X-Request-ID", "mock-request")
        if status == 429:
            self.send_header("Retry-After", "12")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())


class ClientTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.env = dict(os.environ, SPORTS_API_KEY=FAKE_KEY,
                       SPORTS_API_BASE_URL=f"http://127.0.0.1:{cls.server.server_port}/v1",
                       SPORTS_API_TEST_LOOPBACK="1")
        cls.clients = [
            ("python", ["python3", "examples/python/client.py"]),
            ("node", ["node", "examples/nodejs/client.js"]),
            ("php", ["php", "examples/php/client.php"]),
        ]

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def run_client(self, command, *args, env=None):
        return subprocess.run(command + list(args), cwd=ROOT, env=env or self.env,
                              text=True, capture_output=True, timeout=10)

    def test_all_clients(self):
        for name, command in self.clients:
            with self.subTest(client=name):
                if not shutil.which(command[0]):
                    print(f"SKIP {name}: runtime unavailable")
                    if os.getenv("SPORTS_API_REQUIRE_ALL_RUNTIMES") == "1":
                        self.fail(f"Required runtime unavailable: {name}")
                    continue
                for endpoint, params in [
                    ("sports", []), ("countries", ["sport=1"]),
                    ("leagues", ["sport=1", "country=100"]),
                    ("fixtures", ["league=200"]), ("inplay", []),
                    ("markets", ["event=9007199254740993"]),
                    ("inplay_markets", ["event=9007199254740993"]),
                ]:
                    result = self.run_client(command, endpoint, *params)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(json.loads(result.stdout)["data"], RESPONSES[endpoint])
                    self.assertIn("mock-request", result.stderr)
                for args, expected in [
                    (["usage"], "429"), (["fixtures"], "Missing required parameter"),
                    (["unknown"], "Unknown endpoint"), (["countries", "sport=abc"], "Invalid query parameter"),
                    (["markets", "event=999"], "unsuccessful"),
                    (["markets", "event=888"], "Request failed"),
                ]:
                    result = self.run_client(command, *args)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(expected, result.stderr)
                    self.assertNotIn(FAKE_KEY, result.stderr)
                    if args == ["usage"]:
                        self.assertIn("12", result.stderr)
                result = self.run_client(command, "sports", env=dict(self.env, SPORTS_API_KEY="wrong-test-key"))
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("401", result.stderr)
                result = self.run_client(command, "sports", env=dict(self.env, SPORTS_API_TEST_LOOPBACK="0"))
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("HTTPS", result.stderr)
                print(f"PASS {name}: endpoint, authentication, redirect, and error checks")


if __name__ == "__main__":
    unittest.main(verbosity=2)
