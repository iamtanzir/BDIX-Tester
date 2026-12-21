// BDIX-Tester for Cloudflare Workers.
// Serves the same dashboard (web/index.html via the ASSETS binding) and the
// same /api surface, with one honest limit: a Worker cannot run a real FTP
// session (no data channel), so FTP is reported as skipped instead of faking
// a banner-only "open". Use the local Python tool for FTP/BDIX checks.
import { APP_VERSION, ISP_RULES, SERVERS } from './data.js';

const APP_NAME = 'BDIX-Tester-Worker';
const USER_AGENT = `${APP_NAME}/${APP_VERSION} (+https://github.com/iamtanzir/BDIX-Tester)`;
const DEFAULT_TIMEOUT_SECONDS = 6;
const MAX_TIMEOUT_SECONDS = 30;
const READ_SLICE_BYTES = 4096;

const PRIVATE_HOST_RE = /^(127\.|10\.|192\.168\.|172\.(1[6-9]|2[0-9]|3[01])\.)/;

function json(payload, status = 200) {
  return new Response(JSON.stringify(payload), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
    },
  });
}

function hostOf(url) {
  try {
    return new URL(url).hostname.toLowerCase();
  } catch {
    return '';
  }
}

export function isPrivateHost(host) {
  return PRIVATE_HOST_RE.test(host || '');
}

export function classifyServer(server) {
  const text = `${server.name} ${server.url}`.toLowerCase();
  for (const rule of ISP_RULES.match || []) {
    if (new RegExp(rule.pattern, 'i').test(text)) {
      return { ...server, scope: rule.scope || 'isp', isp: rule.isp ?? null };
    }
  }
  const host = hostOf(server.url);
  if (host && isPrivateHost(host)) {
    const rule = ISP_RULES.private || {};
    return { ...server, scope: rule.scope || 'isp', isp: rule.isp ?? null };
  }
  return { ...server, scope: 'bdix', isp: null };
}

export const CLASSIFIED_SERVERS = SERVERS.map(classifyServer);
const SERVER_BY_NAME = new Map(CLASSIFIED_SERVERS.map((server) => [server.name, server]));

async function readSlice(response, maxBytes = READ_SLICE_BYTES) {
  if (!response.body) return 0;
  const reader = response.body.getReader();
  let read = 0;
  try {
    while (read < maxBytes) {
      const { done, value } = await reader.read();
      if (done) break;
      read += value?.byteLength || 0;
    }
  } finally {
    try {
      await reader.cancel();
    } catch {
      /* already closed */
    }
  }
  return read;
}

export async function httpTest(url, timeoutSeconds, fetchImpl = fetch) {
  const started = Date.now();
  try {
    const response = await fetchImpl(url, {
      redirect: 'follow',
      signal: AbortSignal.timeout(Math.max(1, timeoutSeconds) * 1000),
      headers: { 'User-Agent': USER_AGENT, Accept: '*/*', Range: `bytes=0-${READ_SLICE_BYTES - 1}` },
    });
    await readSlice(response);
    const latency = Date.now() - started;
    const ok = response.status >= 200 && response.status < 400;
    return {
      ok,
      status: response.status,
      latency_ms: Math.round(latency * 10) / 10,
      final_url: url,
      error: ok ? null : `HTTP ${response.status}`,
    };
  } catch (error) {
    const latency = Date.now() - started;
    return {
      ok: false,
      status: null,
      latency_ms: Math.round(latency * 10) / 10,
      final_url: url,
      error: `${error?.name || 'Error'}: ${error?.message || error}`,
    };
  }
}

export async function detectNetwork(fetchImpl = fetch) {
  const providers = [
    {
      url: 'https://free.freeipapi.com/api/json',
      parse: (d) => d.asnOrganization && {
        org: d.asnOrganization,
        asn: d.asn ? `AS${d.asn}` : null,
        country: d.countryCode,
        ip: d.ipAddress || null,
        city: d.cityName || null,
        provider: 'freeipapi.com',
      },
    },
    {
      url: 'https://ipwho.is/',
      parse: (d) => d.success !== false && (d.connection?.org || d.connection?.isp || d.org) && {
        org: d.connection?.org || d.connection?.isp || d.org,
        asn: d.connection?.asn || d.asn,
        country: d.country_code || d.countryCode,
        ip: d.ip || null,
        city: d.city || null,
        provider: 'ipwho.is',
      },
    },
    {
      url: 'https://ipinfo.io/json/',
      parse: (d) => {
        if (!d.org) return false;
        const match = d.org.match(/^(AS\d+)\s+(.+)$/);
        return {
          org: match ? match[2] : d.org,
          asn: match ? match[1] : null,
          country: d.country,
          ip: d.ip || null,
          city: d.city || null,
          provider: 'ipinfo.io',
        };
      },
    },
    {
      url: 'https://ipapi.co/json/',
      parse: (d) => !d.error && d.org && {
        org: d.org, asn: d.asn, country: d.country_code,
        ip: d.ip || null, city: d.city || null, provider: 'ipapi.co',
      },
    },
  ];

  const errors = [];
  for (const provider of providers) {
    try {
      const response = await fetchImpl(provider.url, {
        signal: AbortSignal.timeout(5000),
        headers: { 'User-Agent': USER_AGENT },
      });
      if (!response.ok) {
        errors.push(`${provider.url}: HTTP ${response.status}`);
        continue;
      }
      const parsed = provider.parse(await response.json());
      if (parsed && parsed.org) return parsed;
      errors.push(`${provider.url}: no organization in response`);
    } catch (error) {
      errors.push(`${provider.url}: ${error?.name || 'Error'}`);
    }
  }
  return { error: 'network detection failed', details: errors };
}

export function ftpUnavailableResult() {
  return {
    ok: false,
    skipped: true,
    anonymous_login: null,
    banner: null,
    error: 'FTP probe needs a raw TCP session, which a Cloudflare Worker cannot run; '
      + 'use the local Python tool (python bdix_tester.py) for FTP/BDIX checks',
  };
}

export function verdictFor(http, ftp) {
  if (http?.ok || ftp?.ok) return 'UP';
  if ([401, 403, 407].includes(http?.status)) return 'BLOCKED';
  return 'DOWN';
}

async function serveAsset(request, env) {
  if (env?.ASSETS && typeof env.ASSETS.fetch === 'function') {
    return env.ASSETS.fetch(request);
  }
  return json({ error: 'dashboard assets are not configured (bind ASSETS to web/)' }, 500);
}

function finalFallback(request, env) {
  // Non-API paths are static assets (dashboard, icons, ...). With
  // run_worker_first the Worker sees every request, so hand them back.
  if (env?.ASSETS && typeof env.ASSETS.fetch === 'function') {
    return env.ASSETS.fetch(request);
  }
  return json({ error: 'not found' }, 404);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const path = url.pathname;

    if (request.method !== 'GET') {
      return json({ error: `method not allowed: ${request.method}` }, 405);
    }

    if (path === '/' || path === '/index.html') return serveAsset(request, env);
    if (path === '/healthz') {
      return json({ status: 'ok', servers: CLASSIFIED_SERVERS.length, runtime: 'cloudflare-worker', version: APP_VERSION });
    }
    if (path === '/api/servers') return json(CLASSIFIED_SERVERS);
    if (path === '/api/isp-rules') return json(ISP_RULES);
    if (path === '/api/detect-network') {
      // On Cloudflare, request.cf describes the VISITOR's connection
      // (asOrganization = their ISP), which is exactly what we want.
      const cf = request.cf || {};
      if (cf.asOrganization || cf.asn) {
        return json({
          org: cf.asOrganization || null,
          asn: cf.asn ? `AS${cf.asn}` : null,
          country: cf.country || null,
          city: cf.city || null,
          ip: request.headers.get('CF-Connecting-IP') || null,
          provider: 'cloudflare-request-cf',
        });
      }
      // Local/dev fallback: detect this process's egress network.
      const result = await detectNetwork();
      return json(result, result.error ? 503 : 200);
    }
    if (path === '/api/test') {
      const name = url.searchParams.get('name') || '';
      const server = SERVER_BY_NAME.get(name);
      if (!server) return json({ error: `unknown server: ${name}` }, 404);
      const requested = Number(url.searchParams.get('timeout'));
      const timeout = Math.min(
        Math.max(Number.isFinite(requested) && requested > 0 ? requested : DEFAULT_TIMEOUT_SECONDS, 1),
        MAX_TIMEOUT_SECONDS,
      );
      const http = await httpTest(server.url, timeout);
      const ftp = ftpUnavailableResult();
      return json({ name: server.name, verdict: verdictFor(http, ftp), http, ftp });
    }
    if (path.startsWith('/api/')) return json({ error: 'not found' }, 404);
    return finalFallback(request, env);
  },
};
