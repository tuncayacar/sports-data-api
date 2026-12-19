<?php
declare(strict_types=1);

function main(array $argv): void {
    $routes = [
        'sports'=>[], 'countries'=>['sport'], 'leagues'=>['sport','country'],
        'fixtures'=>['sport','country','league'], 'markets'=>['event'],
        'inplay'=>[], 'inplay_markets'=>['event'], 'usage'=>[]
    ];
    $endpoint = $argv[1] ?? 'sports';
    if (!isset($routes[$endpoint])) throw new RuntimeException('Unknown endpoint');
    $key = getenv('SPORTS_API_KEY');
    if (!$key || $key === 'YOUR_API_KEY' || preg_match('/[\r\n]/', $key)) {
        throw new RuntimeException('Set SPORTS_API_KEY');
    }
    $base = rtrim(getenv('SPORTS_API_BASE_URL') ?: 'https://api.example.invalid/v1', '/');
    $parts = parse_url($base);
    $local = getenv('SPORTS_API_TEST_LOOPBACK') === '1'
        && ($parts['scheme'] ?? '') === 'http' && ($parts['host'] ?? '') === '127.0.0.1';
    if (!$parts || (!$local && ($parts['scheme'] ?? '') !== 'https') || empty($parts['host'])
        || isset($parts['user']) || isset($parts['pass']) || isset($parts['query'])
        || isset($parts['fragment']) || substr($parts['path'] ?? '', -3) !== '/v1') {
        throw new RuntimeException('Set a valid HTTPS SPORTS_API_BASE_URL ending in /v1');
    }
    $params = [];
    foreach (array_slice($argv, 2) as $arg) {
        $pair = explode('=', $arg, 2);
        $name = $pair[0];
        $value = $pair[1] ?? '';
        if (!in_array($name, $routes[$endpoint], true) || isset($params[$name]) ||
            !preg_match('/^[1-9][0-9]*$/D', $value)) throw new RuntimeException('Invalid query parameter');
        $params[$name] = $value;
    }
    if ((in_array($endpoint, ['countries','leagues'], true) && !isset($params['sport']))
        || ($endpoint === 'leagues' && !isset($params['country']))
        || ($endpoint === 'fixtures' && !isset($params['country']) && !isset($params['league']))
        || (in_array($endpoint, ['markets','inplay_markets'], true) && !isset($params['event']))) {
        throw new RuntimeException('Missing required parameter');
    }
    $url = $base . '/' . $endpoint . ($params ? '?' . http_build_query($params, '', '&', PHP_QUERY_RFC3986) : '');
    $ch = curl_init($url);
    curl_setopt_array($ch, [
        CURLOPT_RETURNTRANSFER=>true, CURLOPT_CONNECTTIMEOUT=>5, CURLOPT_TIMEOUT=>30,
        CURLOPT_FOLLOWLOCATION=>false, CURLOPT_SSL_VERIFYPEER=>true, CURLOPT_SSL_VERIFYHOST=>2,
        CURLOPT_PROTOCOLS=>$local ? CURLPROTO_HTTP : CURLPROTO_HTTPS,
        CURLOPT_HTTPHEADER=>['X-API-Key: '.$key, 'Accept: application/json'],
        CURLOPT_HEADERFUNCTION=>static function ($ch, string $line): int {
            $parts = explode(':', $line, 2);
            if (count($parts) === 2 && in_array(strtolower(trim($parts[0])),
                ['x-request-id','retry-after','x-ratelimit-remaining-minute'], true)) {
                fwrite(STDERR, trim($line).PHP_EOL);
            }
            return strlen($line);
        }
    ]);
    $raw = curl_exec($ch);
    $status = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);
    if ($raw === false) throw new RuntimeException('Network or timeout error');
    if ($status < 200 || $status >= 300) throw new RuntimeException('HTTP '.$status);
    $result = json_decode($raw, false, 512, JSON_THROW_ON_ERROR | JSON_BIGINT_AS_STRING);
    if (!is_object($result) || ($result->success ?? false) !== true || !property_exists($result, 'data')) {
        throw new RuntimeException('Invalid or unsuccessful API response');
    }
    echo json_encode($result, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR).PHP_EOL;
}

try {
    main($argv);
} catch (Throwable $e) {
    fwrite(STDERR, 'Request failed: '.$e->getMessage().PHP_EOL);
    exit(1);
}
