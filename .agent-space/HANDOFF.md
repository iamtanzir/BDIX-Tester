# HANDOFF

- **Date:** 2026-12-21
- **Commit:** `1e4aa84` (v2.2.2 root wrangler config) + this Agent Space checkpoint

## Done

- Cloudflare Worker port (`worker/`): same dashboard via ASSETS, same `/api` surface, HTTP-only with honest FTP-skipped results.
- Git-integration deploys fixed (v2.2.2): one `wrangler.toml` at the repo root, so Cloudflare Workers Builds' default `npx wrangler deploy` ships the Worker; npm scripts use `--config ../wrangler.toml`.
- v2.2.1 routing fix: `run_worker_first = true` + explicit ASSETS fallback for non-API paths.
- `--limit N` and `--cache` / `--cache-ttl` / `--cache-file` for fast partial re-runs (cache file gitignored).
- VERSION (2.2.2) as single semver source across Python, Worker package and generated `data.js`; fallback pinned by tests.
- 40 Python tests + 15 Node tests; CI runs both on Ubuntu + Windows.
- Agent Space with artifact hashes and decision log; `.gitattributes` LF normalization for deterministic hashes.

## Verified

- `python -W error::ResourceWarning -m unittest discover -s tests` → `Ran 40 tests ... OK`.
- `node --test worker/tests/worker.test.mjs` → 15/15 pass.
- `npx wrangler deploy --dry-run` from the **repo root** → bundle 30.29 KiB, assets read from `web/`, `ASSETS` binding resolved.
- Worker v2.2.1 routing fix verified in the real Workers runtime (`wrangler dev`/workerd): `/healthz`, `/api/servers`, `/api/isp-rules`, `/api/test`, `/` all 200 OK.
- CI runs `50746004303`, `50746406984`, `50748309305`, `50749956644`, `50751961367`: **Success** on Ubuntu + Windows.
- Registry SHA256 values match a fresh LF checkout at `1e4aa84` (16 artifacts).

## Not verified

- Live Worker redeployment of v2.2.2 at `https://bdix-tester.tanzir-ahmed.workers.dev/` — needs the owner's Cloudflare login or a dashboard git-integration build; at probe time the live site still returned empty 404 for `/healthz` and `/api/*` (old deployment). Verify `/healthz` returns JSON after redeploy.
- Render deployment / live URL — needs the owner's Render account.
- Real BDIX reachability from a Bangladesh ISP line — this machine is not on a BD ISP.
- FTP behaviour in the Worker: intentionally unsupported (no raw FTP data channel), not a bug to fix.

## Next move

1. Owner: redeploy the Worker (dashboard git integration with root directory = repo root, or `npx wrangler deploy`), then smoke `/healthz` and one `/api/test`.
2. Optionally deploy to Render as well and smoke `/healthz`.
3. Record real BDIX results from a Bangladesh ISP line.

