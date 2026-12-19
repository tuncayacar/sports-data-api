# Security

- Keep SPORTS_API_KEY in a server-side secret manager or environment variable.
- Use your provider-assigned HTTPS base URL. Never disable certificate verification.
- The clients reject redirects to avoid forwarding authentication to an unexpected host.
- Do not expose credentials in browser code, URLs, screenshots, issue reports or logs.
- Restrict API access to authorized outbound IPs. Rotate a key if it is accidentally published.
- Redact account-specific and licensed data before sharing any logs or responses.
- The explicit loopback test option is for offline tests only. Do not enable it in production.
