# HANDOFF

- **Date:** 2026-12-21
- **Commit:** `fe66dc8` (v2.3.1: connection profile, ISP benefits, full metric values) + this Agent Space checkpoint

## Done

- Connection profile (v2.3.0): live detection of any BD ISP (org, ASN, public IP, city/country), ping + jitter to the dashboard, download/upload estimates against Cloudflare's speed endpoints (client-side), and "what your ISP gives you" matching the ISP's own servers.
- Full ISP/location values shown (v2.3.1): metrics wrap with a hover title instead of an ellipsis.
- Cloudflare Worker (`worker/`) sharing the same dashboard/API; HTTP-only with honest FTP-skipped results.
- Root `wrangler.toml` so git-integration deploys work; `run_worker_first = true`.
- `--limit N` and `--cache` / `--cache-ttl` / `--cache-file` for fast partial re-runs.
- VERSION (2.3.1) as single semver source across Python, Worker package and generated `data.js`.
- 40 Python tests + 15 Node tests; CI runs both on Ubuntu + Windows.
- Agent Space with artifact hashes, decision log and LF-normalized deterministic hashes.

## Verified

- `python -W error::ResourceWarning -m unittest discover -s tests` → `Ran 40 tests ... OK`.
- `node --test worker/tests/worker.test.mjs` → 15/15 pass.
- `npx wrangler deploy --dry-run` from the repo root → bundle builds, assets read from `web/`, `ASSETS` binding resolved.
- Worker routes verified in the real Workers runtime (`wrangler dev`/workerd): `/healthz`, `/api/servers`, `/api/isp-rules`, `/api/test`, `/` all 200 OK.
- Browser E2E 2026-12-21: ISP `Aamra Networks Limited`, ASN `AS24323`, IP `202.74.246.1`, `Dhaka (Gulshan), BD`; speed test 232.6 Mbps down / 177.0 Mbps up / 5 ms ping / 3 ms jitter; ISP benefits summary rendered; no clipping in the metrics.
- CI runs `50746004303`, `50746406984`, `50748309305`, `50749956644`, `50751961367`, `50753548982`, `50754058289`: **Success** on Ubuntu + Windows.
- Registry SHA256 values match a fresh LF checkout at `fe66dc8` (16 artifacts).

## Not verified

- Live Worker redeployment of v2.3.1 at `https://bdix-tester.tanzir-ahmed.workers.dev/` — needs the owner's Cloudflare deploy; the live site still served an old build at probe time. Verify `/healthz` returns JSON with `version: 2.3.1` after redeploy.
- Render deployment / live URL — needs the owner's Render account.
- Real BDIX reachability from a Bangladesh ISP line — this machine is not on a BD ISP (detection ran on AS24323, a Dhaka transit/ISP network, which is not proof of every ISP's BDIX access).
- FTP behaviour in the Worker: intentionally unsupported (no raw FTP data channel), not a bug to fix.

## Next move

1. Owner: redeploy the Worker (dashboard git integration with root directory = repo root, or `npx wrangler deploy`), then smoke `/healthz` and one `/api/test`.
2. Optionally deploy to Render as well and smoke `/healthz`.
3. Run the dashboard from a Bangladesh ISP connection and record real BDIX results per ISP.
