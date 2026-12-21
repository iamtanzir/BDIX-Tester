# HANDOFF

- **Date:** 2026-12-21
- **Commit:** `528bf40` (v2.2.1 Worker routing fix) + this Agent Space checkpoint

## Done

- Cloudflare Worker port (`worker/`): same dashboard via ASSETS, same `/api` surface, HTTP-only with honest FTP-skipped results.
- v2.2.1 routing fix: `run_worker_first = true` + explicit ASSETS fallback for non-API paths (live v2.2.0 deployment answered `/api/*` and `/healthz` with an empty 404 from the assets layer).
- `--limit N` and `--cache` / `--cache-ttl` / `--cache-file` for fast partial re-runs (cache file gitignored).
- VERSION (2.2.1) as single semver source across Python, Worker package and generated `data.js`; fallback pinned by tests.
- 40 Python tests + 15 Node tests; CI runs both on Ubuntu + Windows.
- Agent Space with artifact hashes and decision log; `.gitattributes` LF normalization for deterministic hashes.

## Verified

- `python -W error::ResourceWarning -m unittest discover -s tests` → `Ran 40 tests ... OK`.
- `node --test worker/tests/worker.test.mjs` → 15/15 pass.
- `npx wrangler deploy --dry-run` → bundle 30.27 KiB, assets read from `web/`, `ASSETS` binding resolved.
- CI runs `50746004303`, `50746406984`, `50748309305`, `50749956644` (routing fix): **Success** on Ubuntu + Windows.
- `VERSION` 2.2.1 = Python fallback/`APP_VERSION` = worker `package.json` = generated `data.js` (checked 2026-12-21).
- Registry SHA256 values match a fresh LF checkout at `528bf40`.

## Not verified

- Live Worker redeployment of v2.2.1 at `https://bdix-tester.tanzir-ahmed.workers.dev/` — needs the owner's Cloudflare login (`cd worker && npx wrangler deploy`); at probe time the live site still returned empty 404 for `/healthz` and `/api/*` (old deployment). Verify `/healthz` returns JSON after redeploy.
- Render deployment / live URL — needs the owner's Render account.
- Real BDIX reachability from a Bangladesh ISP line — this machine is not on a BD ISP.
- FTP behaviour in the Worker: intentionally unsupported (no raw FTP data channel), not a bug to fix.

## Next move

1. Owner: redeploy the Worker (`cd worker && npx wrangler deploy`); if the deployment comes from the Cloudflare dashboard git integration, make sure it uses `worker/wrangler.toml` (root directory `worker`). Then smoke `/healthz` and one `/api/test`.
2. Optionally deploy to Render as well and smoke `/healthz`.
3. Record real BDIX results from a Bangladesh ISP line.

