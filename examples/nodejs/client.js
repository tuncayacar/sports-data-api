'use strict';

const routes = {
  sports: [], countries: ['sport'], leagues: ['sport', 'country'],
  fixtures: ['sport', 'country', 'league'], markets: ['event'],
  inplay: [], inplay_markets: ['event'], usage: []
};

async function main() {
  const [endpoint = 'sports', ...args] = process.argv.slice(2);
  if (!Object.hasOwn(routes, endpoint)) throw new Error('Unknown endpoint');
  const key = process.env.SPORTS_API_KEY;
  if (!key || key === 'YOUR_API_KEY' || /[\r\n]/.test(key)) throw new Error('Set SPORTS_API_KEY');
  const base = new URL(process.env.SPORTS_API_BASE_URL || 'https://api.example.invalid/v1');
  const local = process.env.SPORTS_API_TEST_LOOPBACK === '1' &&
    base.protocol === 'http:' && base.hostname === '127.0.0.1';
  if ((!local && base.protocol !== 'https:') || base.username || base.password ||
      base.search || base.hash || !base.pathname.replace(/\/+$/, '').endsWith('/v1')) {
    throw new Error('Set a valid HTTPS SPORTS_API_BASE_URL ending in /v1');
  }
  const url = new URL(base.toString().replace(/\/+$/, '') + '/' + endpoint);
  for (const arg of args) {
    const [name, value, extra] = arg.split('=');
    if (extra !== undefined || !routes[endpoint].includes(name) || !/^[1-9][0-9]*$/.test(value || '') ||
        url.searchParams.has(name)) throw new Error('Invalid query parameter');
    url.searchParams.set(name, value);
  }
  const has = name => url.searchParams.has(name);
  if ((['countries', 'leagues'].includes(endpoint) && !has('sport')) ||
      (endpoint === 'leagues' && !has('country')) ||
      (endpoint === 'fixtures' && !has('country') && !has('league')) ||
      (['markets', 'inplay_markets'].includes(endpoint) && !has('event'))) throw new Error('Missing required parameter');
  const response = await fetch(url, {
    headers: { 'X-API-Key': key, Accept: 'application/json' },
    redirect: 'error', signal: AbortSignal.timeout(30000)
  });
  for (const name of ['x-request-id', 'retry-after', 'x-ratelimit-remaining-minute']) {
    const value = response.headers.get(name);
    if (value !== null) console.error(name + ': ' + value);
  }
  if (!response.ok) throw new Error('HTTP ' + response.status);
  const result = await response.json();
  if (result?.success !== true || !Object.hasOwn(result, 'data')) throw new Error('Invalid or unsuccessful API response');
  console.log(JSON.stringify(result, null, 2));
}

main().catch(error => {
  console.error('Request failed: ' + (error.name === 'TypeError' ? 'Network or response error' : error.message));
  process.exitCode = 1;
});
