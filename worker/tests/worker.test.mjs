import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

import worker, { classifyServer, detectNetwork, httpTest, isPrivateHost, verdictFor } from '../src/index.js';
import { APP_VERSION, ISP_RULES, SERVERS } from '../src/data.js';

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, '..', '..');

function jsonResponse(payload, status = 200) {
  return new Response(JSON.stringify(payload), {
    status,
    headers: { 'content-type': 'application/json' },
  });
}

async function withFetch(stub, fn) {
  const original = globalThis.fetch;
  globalThis.fetch = stub;
  try {
    return await fn();
  } finally {
    globalThis.fetch = original;
  }
}

function call(path, env = {}) {
  return worker.fetch(new Request(`https://bdix.example${path}`), env, {});
}

test('data.js is in sync with servers.json, isp-rules.json and VERSION', () => {
  const servers = JSON.parse(readFileSync(resolve(root, 'servers.json'), 'utf8'));
  const rules = JSON.parse(readFileSync(resolve(root, 'isp-rules.json'), 'utf8'));
  const version = readFileSync(resolve(root, 'VERSION'), 'utf8').trim();
  assert.deepEqual(SERVERS, servers);
  assert.deepEqual(ISP_RULES, rules);
  assert.equal(APP_VERSION, version);
});

test('classification matches the Python rules', () => {
  assert.equal(classifyServer({ name: 'Public', url: 'http://example.com/' }).scope, 'bdix');
  const ebox = classifyServer({ name: 'EBox FTP', url: 'http://fs.ebox.live/' });
  assert.equal(ebox.scope, 'isp');
  assert.equal(ebox.isp, 'EBox');
  const privateServer = classifyServer({ name: 'Local', url: 'http://10.10.10.10/' });
  assert.equal(privateServer.scope, 'isp');
  assert.equal(privateServer.isp, null);
});

test('private host detection', () => {
  assert.ok(isPrivateHost('10.1.2.3'));
  assert.ok(isPrivateHost('172.16.50.4'));
  assert.ok(isPrivateHost('192.168.1.1'));
  assert.ok(!isPrivateHost('103.135.134.226'));
  assert.ok(!isPrivateHost('example.com'));
});

test('GET /healthz', async () => {
  const res = await call('/healthz');
  assert.equal(res.status, 200);
  const body = await res.json();
  assert.equal(body.status, 'ok');
  assert.equal(body.runtime, 'cloudflare-worker');
  assert.equal(body.servers, SERVERS.length);
});

test('GET /api/servers and /api/isp-rules', async () => {
  const servers = await (await call('/api/servers')).json();
  assert.equal(servers.length, SERVERS.length);
  assert.ok(servers.every((s) => s.name && s.url && s.category && s.scope));
  const rules = await (await call('/api/isp-rules')).json();
  assert.ok(Array.isArray(rules.detect) && rules.detect.length > 0);
});

test('/api/detect-network prefers Cloudflare request.cf (visitor ISP)', async () => {
  const request = new Request('https://bdix.example/api/detect-network', {
    headers: { 'CF-Connecting-IP': '203.0.113.9' },
  });
  request.cf = { asOrganization: 'Visitor ISP', asn: 64500, country: 'BD', city: 'Dhaka' };
  const res = await worker.fetch(request, {}, {});
  assert.equal(res.status, 200);
  const body = await res.json();
  assert.equal(body.provider, 'cloudflare-request-cf');
  assert.equal(body.org, 'Visitor ISP');
  assert.equal(body.asn, 'AS64500');
  assert.equal(body.country, 'BD');
  assert.equal(body.city, 'Dhaka');
  assert.equal(body.ip, '203.0.113.9');
});

test('GET / serves the ASSETS binding', async () => {
  const env = { ASSETS: { fetch: async () => new Response('<h1>BDIX</h1>', { headers: { 'content-type': 'text/html' } }) } };
  const res = await call('/', env);
  assert.equal(res.status, 200);
  assert.match(await res.text(), /BDIX/);
});

test('missing ASSETS binding is a clear 500', async () => {
  const res = await call('/');
  assert.equal(res.status, 500);
});

test('non-GET is rejected', async () => {
  const res = await worker.fetch(new Request('https://bdix.example/healthz', { method: 'POST' }), {}, {});
  assert.equal(res.status, 405);
});

test('unknown paths: API 404 as JSON, other paths fall back to assets', async () => {
  const api = await call('/api/nope');
  assert.equal(api.status, 404);
  assert.match(api.headers.get('content-type'), /application\/json/);
  assert.equal((await call('/nope')).status, 404);
  const env = { ASSETS: { fetch: async (req) => new Response(`asset:${new URL(req.url).pathname}`, { status: 200 }) } };
  const asset = await call('/favicon.ico', env);
  assert.equal(asset.status, 200);
  assert.equal(await asset.text(), 'asset:/favicon.ico');
  assert.equal((await call('/api/test?name=__missing__')).status, 404);
});

test('httpTest accepts 2xx/3xx and rejects 4xx/5xx and network errors', async () => {
  const ok = await httpTest('http://x/', 2, async () => new Response('hi', { status: 200 }));
  assert.equal(ok.ok, true);
  const redirect = await httpTest('http://x/', 2, async () => new Response('', { status: 302 }));
  assert.equal(redirect.ok, true);
  const missing = await httpTest('http://x/', 2, async () => new Response('', { status: 404 }));
  assert.equal(missing.ok, false);
  assert.equal(missing.status, 404);
  const broken = await httpTest('http://x/', 2, async () => {
    throw new Error('boom');
  });
  assert.equal(broken.ok, false);
  assert.match(broken.error, /boom/);
});

test('verdict semantics', () => {
  assert.equal(verdictFor({ ok: true }, { ok: false }), 'UP');
  assert.equal(verdictFor({ ok: false, status: 403 }, { ok: false }), 'BLOCKED');
  assert.equal(verdictFor({ ok: false, status: 404 }, { ok: false }), 'DOWN');
});

test('/api/test returns an honest FTP-unavailable result', async () => {
  const server = SERVERS[0];
  await withFetch(async () => new Response('ok', { status: 200 }), async () => {
    const res = await call(`/api/test?name=${encodeURIComponent(server.name)}`);
    assert.equal(res.status, 200);
    const body = await res.json();
    assert.equal(body.verdict, 'UP');
    assert.equal(body.http.ok, true);
    assert.equal(body.ftp.skipped, true);
    assert.equal(body.ftp.ok, false);
    assert.match(body.ftp.error, /Cloudflare Worker/);
  });
});

test('detectNetwork normalizes the first working provider', async () => {  const fetchStub = async (url) => {
    if (String(url).includes('freeipapi')) {
      return jsonResponse({ asnOrganization: 'Example ISP', asn: 64500, countryCode: 'BD', ipAddress: '203.0.113.7', cityName: 'Dhaka' });
    }
    throw new Error('should not be reached');
  };
  const result = await detectNetwork(fetchStub);
  assert.deepEqual(result, {
    org: 'Example ISP', asn: 'AS64500', country: 'BD',
    ip: '203.0.113.7', city: 'Dhaka', provider: 'freeipapi.com',
  });
});

test('detectNetwork falls back and reports failure honestly', async () => {
  const fallback = await detectNetwork(async (url) => {
    if (String(url).includes('freeipapi')) return jsonResponse({}, 500);
    if (String(url).includes('ipwho.is')) {
      return jsonResponse({ success: true, connection: { org: 'Fallback ISP', asn: 123 }, country_code: 'BD' });
    }
    throw new Error('no');
  });
  assert.equal(fallback.org, 'Fallback ISP');

  const failed = await detectNetwork(async () => {
    throw new Error('offline');
  });
  assert.match(failed.error, /detection failed/);
  assert.equal(failed.details.length, 4);
});
