# Offline integration tests

From the repository root:

```bash
python3 tests/test_clients.py
```

The tests start a synthetic loopback HTTP server, use a fake test key, and check client success, request validation, authentication errors, redirects, rate limits and unsuccessful response envelopes. No production credentials or data are needed.

Absent runtimes are reported as skipped. For a strict test run, set SPORTS_API_REQUIRE_ALL_RUNTIMES=1. CI uses strict mode.
