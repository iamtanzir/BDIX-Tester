# HANDOFF

- **Date:** 2026-12-21
- **Commit:** `0879364` (v2.2.0, Cloudflare Worker) + this Agent Space checkpoint

## Done

- Cloudflare Worker port (`worker/`): same dashboard via ASSETS, same `/api` surface, HTTP-only with honest FTP-skipped results.
- `--limit N` and `--cache` / `--cache-ttl` / `--cache-file` for fast partial re-runs (cache file gitignored).
- VERSION (2.2.0) as single semver source; `APP_VERSION` reads it with a safe fallback; `VersionTests` pin both paths.
- 40 Python tests + 15 Node tests; CI runs both on Ubuntu + Windows.
- Agent Space with artifact hashes and decision log; `.gitattributes` LF normalization for deterministic hashes.

## Verified

- `python -W error::ResourceWarning -m unittest discover -s tests` → `Ran 40 tests ... OK` (working tree and fresh clone).
- `node --test worker/tests/worker.test.mjs` → 15/15 pass; `npm run build:data` regenerates `data.js` deterministically.
- `npx wrangler deploy --dry-run` → bundle 29.98 KiB, assets read from `web/`, `ASSETS` binding resolved (no login/upload).
- CI runs `50746004303`, `50746406984`, `50748309305` (Worker tests included): **Success** on Ubuntu + Windows.
- Registry SHA256 values match a fresh LF checkout at `0879364` (16 artifacts).
- Browser E2E of the dashboard 2026-12-11: 79 visible → 19 verified / 2 blocked / 58 failed, 0 console errors.

## Not verified

- Render / Cloudflare **live deployment** — needs the owner's account and a real deploy URL; verify `/healthz` and one `/api/test` after deploy.
- Real BDIX reachability from a Bangladesh ISP line — this machine is not on a BD ISP; run the dashboard on a BD connection.
- FTP behaviour in the Worker: intentionally unsupported (raw TCP/ftp data channel), not a bug to fix.

## Next move

1. Owner: deploy either target (Render Blueprint or `cd worker && npx wrangler deploy`), then smoke the live URL.
2. Record real BDIX results from a Bangladesh ISP line.
3. Optional: real-browser E2E of the dashboard after any UI change.

