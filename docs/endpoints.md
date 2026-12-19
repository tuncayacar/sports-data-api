# API v1 endpoint reference

Base URL: the HTTPS URL supplied by your API provider, ending in /v1.

All routes covered by the clients are GET requests. Paths below are relative to the base URL.

| Path | Query parameters | Purpose |
| --- | --- | --- |
| /sports | None | Available sports, with nested countries and leagues |
| /countries | sport (required) | Countries and their leagues for a sport |
| /leagues | sport, country (required) | Leagues belonging to a sport and country |
| /fixtures | sport (optional), country and/or league (at least one required) | Upcoming fixtures and main markets |
| /markets | event (required) | Full upcoming event details and markets |
| /inplay | None | Live events |
| /inplay_markets | event (required) | Details for one live event |
| /usage | None | Account usage and rate limit information |

Use positive numeric IDs returned by the service. Keep event, market and selection IDs as strings, especially in JavaScript.

The older integration guide required all three fixture filters. The updated console and saved implementation accept either country or league, with sport optional. Supplying all three remains a compatible discovery flow.

## Response envelope

Illustrative, synthetic response (not a captured production response):

```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "name": "Football",
      "count": 2,
      "countries": [
        {
          "id": 100,
          "name": "Example Country",
          "count": 2,
          "leagues": [
            {"id": 200, "name": "Example League", "count": 2}
          ]
        }
      ]
    }
  ]
}
```

List endpoints return arrays. Event detail endpoints return an object in the more recent saved implementation; older documentation shows a market list for the upcoming event detail route. The clients preserve the envelope rather than assuming a single shape for data. Common documented event fields include id, sport, country, league, country_name, league_name, home, away, start, home_score, away_score, minute and status_text. Missing live values may be null. The start timestamp is Unix seconds. Field presence and localization may vary.

Errors use a JSON envelope containing success=false and an error field when available.

## HTTP status codes

| HTTP status | Handling |
| --- | --- |
| 400 | Check IDs and required parameters |
| 401 | Check API key |
| 403 | Check allowed IP, subscription and access permissions |
| 404 | Check route or event ID |
| 405 | Check HTTP method |
| 429 | Back off for Retry-After; coordinate across processes |
| 503 | Temporary service issue; retry later with bounded backoff |

The documentation describes X-RateLimit-Limit, X-RateLimit-Remaining and X-RateLimit-Reset headers with second, minute, day and month suffixes. Reset represents Unix seconds. Limits are account-specific; usage requests also count toward limits. X-Request-ID is useful for support; share that ID, not the API key. X-Subscription-Expires may be present.

## Scope

The original API guide also includes additional specialized routes not covered by these public read-only examples. The saved developer console differs from the older guide on some specialized request formats; consult the provider's current authenticated documentation before implementing those routes.
