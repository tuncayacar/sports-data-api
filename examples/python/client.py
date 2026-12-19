"""Read-only Sports Data API client, using only the Python standard library."""
import json
import os
import re
import sys
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError, URLError

ROUTES = {
    "sports": (), "countries": ("sport",), "leagues": ("sport", "country"),
    "fixtures": ("sport", "country", "league"), "markets": ("event",),
    "inplay": (), "inplay_markets": ("event",), "usage": (),
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def report_headers(headers):
    for name in ("X-Request-ID", "Retry-After", "X-RateLimit-Remaining-Minute"):
        if headers.get(name) is not None:
            print(f"{name}: {headers[name]}", file=sys.stderr)


def main():
    endpoint, *args = sys.argv[1:] or ["sports"]
    if endpoint not in ROUTES:
        raise ValueError("Unknown endpoint")
    key = os.getenv("SPORTS_API_KEY", "")
    if not key or key == "YOUR_API_KEY" or "\r" in key or "\n" in key:
        raise ValueError("Set SPORTS_API_KEY")
    base = urlsplit(os.getenv("SPORTS_API_BASE_URL", "https://api.example.invalid/v1"))
    local = (os.getenv("SPORTS_API_TEST_LOOPBACK") == "1" and
             base.scheme == "http" and base.hostname == "127.0.0.1")
    if ((not local and base.scheme != "https") or not base.hostname or
            base.username is not None or base.password is not None or base.query or
            base.fragment or not base.path.rstrip("/").endswith("/v1")):
        raise ValueError("Set a valid HTTPS SPORTS_API_BASE_URL ending in /v1")
    params = {}
    for arg in args:
        name, sep, value = arg.partition("=")
        if not sep or name not in ROUTES[endpoint] or name in params or not re.fullmatch(r"[1-9][0-9]*", value):
            raise ValueError("Invalid query parameter")
        params[name] = value
    if ((endpoint in ("countries", "leagues") and "sport" not in params) or
            (endpoint == "leagues" and "country" not in params) or
            (endpoint == "fixtures" and not ({"country", "league"} & params.keys())) or
            (endpoint in ("markets", "inplay_markets") and "event" not in params)):
        raise ValueError("Missing required parameter")
    url = base.geturl().rstrip("/") + "/" + endpoint
    if params:
        url += "?" + urlencode(params)
    req = Request(url, headers={"X-API-Key": key, "Accept": "application/json"})
    with build_opener(NoRedirect()).open(req, timeout=30) as response:
        report_headers(response.headers)
        result = json.load(response)
    if not isinstance(result, dict) or result.get("success") is not True or "data" not in result:
        raise ValueError("Invalid or unsuccessful API response")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except HTTPError as exc:
        report_headers(exc.headers)
        print(f"Request failed: HTTP {exc.code}", file=sys.stderr)
        sys.exit(1)
    except (URLError, TimeoutError, OSError):
        print("Request failed: network or timeout error", file=sys.stderr)
        sys.exit(1)
    except (ValueError, TypeError) as exc:
        print(f"Request failed: {exc}", file=sys.stderr)
        sys.exit(1)
