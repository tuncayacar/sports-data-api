# Sports Data API — Integration Examples

Server-side integration examples for a versioned sports data REST API. Explore sports, countries, leagues, upcoming fixtures, live events and match details using PHP, Node.js or Python.

This repository contains client examples only, not the API server, database, provider credentials or a public data feed. API access requires a valid subscription, an assigned API base URL and an authorized outbound IP address.

## Quick start

Requirements:
- PHP 7.4+ with the cURL extension (use a currently supported PHP version in production)
- Node.js 20+ (built-in fetch)
- Python 3.9+ (standard library only)

Set your assigned HTTPS base URL, including the /v1 suffix, and API key in your shell environment. Replace these placeholders with credentials supplied to you privately.

```bash
export SPORTS_API_BASE_URL='https://api.example.invalid/v1'
export SPORTS_API_KEY='YOUR_API_KEY'
```

Do not commit credentials. The example domain is intentionally non-resolving.

### PHP

```bash
php examples/php/client.php sports
php examples/php/client.php inplay
```

### Node.js

```bash
node examples/nodejs/client.js sports
node examples/nodejs/client.js countries sport=1
```

### Python

```bash
python3 examples/python/client.py sports
python3 examples/python/client.py usage
```

Each client accepts an endpoint followed by optional `name=value` query arguments. Output is JSON on stdout; errors and selected response headers are written to stderr. A failed request exits with a nonzero code.

## Discover events

1. Query `sports` for available sport IDs.
2. Query `countries sport=SPORT_ID` and `leagues sport=SPORT_ID country=COUNTRY_ID`.
3. Query `fixtures sport=SPORT_ID country=COUNTRY_ID league=LEAGUE_ID` using actual IDs returned by the API.
4. Query `markets event=EVENT_ID` for upcoming event details.
5. Query `inplay` for live events and `inplay_markets event=EVENT_ID` for live event details.

Replace uppercase ID placeholders with real IDs. Event IDs can change in the available feed; never assume sample IDs refer to live events.

## Authentication and error handling

Every request sends the API key in the `X-API-Key` header. Keep requests server-side, use HTTPS, and ensure the calling server's outbound IP is allowlisted. Follow account-specific rate limits, honor `Retry-After` on HTTP 429, and use delayed, bounded retries for temporary 503 responses. The example clients do not automatically retry.

See [endpoint reference](docs/endpoints.md), [security guidance](SECURITY.md), and [offline tests](tests/README.md).

## Technical background

For an overview of REST API integration and server-side data exchange, see the [API integration notes](https://kiralikbahispro.com/api-entegrasyonu/).

## Scope and verification

The public data-reading routes, request parameters and response envelope were cross-checked against the saved v1 integration guide, updated developer console and corresponding saved source snapshot. Authenticated production requests have not been tested by this repository's authoring workflow. Production response fields and availability depend on the assigned service and subscription.

These examples do not place wagers or expose internal APIs. Use sports data only in accordance with applicable law and your data license. The examples do not grant redistribution rights to any upstream data.
