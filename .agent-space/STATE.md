# STATE

- **Objective:** BDIX-Tester shipped and trustworthy: network-aware dashboard, strict verification, regression-tested CLI/web.
- **Phase:** verifying
- **Last checkpoint:** 2026-12-21
- **Version:** 2.3.1 (`VERSION` at repo root is the single source; `APP_VERSION` reads it with a fallback)

## Done (verified)

- Connection profile (v2.3.0): any BD ISP auto-detected live (org/ASN/public IP/city), ping+jitter to the dashboard, download/upload against Cloudflare speed endpoints, ISP-owned servers listed as benefits. Evidence: browser E2E on AS24323 (Aamra Networks Limited, IP 202.74.246.1, Dhaka/Gulshan) → 232.6 Mbps down / 177.0 Mbps up / 5 ms ping / 3 ms jitter; CI run `50753548982`: **Success**
- Full ISP/location values in the metrics (v2.3.1): values wrap with a hover title, no ellipsis. Evidence: browser check `ispClipped=false`, `locClipped=false`; CI run `50754058289`: **Success**

- Git-integration deploy works: `wrangler.toml` moved to the repo root (Cloudflare Workers Builds default `npx wrangler deploy`), worker scripts use `--config ../wrangler.toml`. Evidence: root dry-run 30.29 KiB with ASSETS, CI run `50751961367`: **Success** (2026-12-21)

- Cloudflare Worker deployment (`worker/`, `wrangler.toml` binds ASSETS to `web/`): same `/api` surface, `request.cf.asOrganization` for the visitor's ISP, honest FTP-skipped result. Evidence: 15/15 Node tests, `wrangler deploy --dry-run` (bundle 30.27 KiB), CI run `50748309305`: **Success** (2026-12-21)
- Worker v2.2.1 routing fix (`run_worker_first`) verified in the real Workers runtime (`wrangler dev`/workerd): `/healthz`, `/api/servers`, `/api/isp-rules`, `/api/test`, `/` all 200 OK (2026-12-21); live redeploy at the workers.dev URL is owner-pending

- Regression suite, 40 tests, stdlib only and fully offline (fake HTTP/FTP) — evidence: `python -W error::ResourceWarning -m unittest discover -s tests` → `Ran 40 tests ... OK` (2026-12-21)
- CI workflow `.github/workflows/tests.yml` (Ubuntu + Windows, Python 3.12) — evidence: run `50746004303` for `09052ec`: **Success** (both jobs); run `50746406984` for `e1a9cfa` (path filter + quiet detector): **Success**. Docs-only commits now skip CI.
- `--limit N` and `--cache`/`--cache-ttl`/`--cache-file` for fast partial runs — evidence: second run printed `Cached: 1` in `0.0s` (2026-12-21)
- Strict verification semantics: HTTP must be real 2xx/3xx, FTP requires anonymous login by default; ISP-aware default view with manual override
- Render-ready web dashboard (`render.yaml`, `Procfile`, `/healthz`, 10-min keep-alive) with browser E2E evidence 2026-12-11: 79 visible → 19 verified / 2 blocked / 58 failed, 0 console errors
- Impeccable design system: `PRODUCT.md` + `DESIGN.md`; detector reports only the owner-pinned gradient-text + hero-eyebrow findings (documented exception)

## Next move

1. Deploy to Render (owner action: Render account) and smoke `/healthz` on the live URL.
2. Run the dashboard on a Bangladesh ISP line to record real BDIX reachability.

## Blockers / not testable here

- Live Worker deployment — exists at `https://bdix-tester.tanzir-ahmed.workers.dev/`; at probe time (v2.2.0, 2026-12-21) `/healthz` and all `/api/*` returned an empty 404 (assets-first bug, fixed in v2.2.1 via `run_worker_first`; v2.2.2 adds root wrangler config for git deploys). Re-verify after redeploy: `/healthz` must be JSON and one `/api/test` must answer.
- Render live check — needs the owner's Render account/deployment URL; verify by opening the service URL and `/healthz`.
- Real BDIX reachability from a Bangladesh ISP line — verify by running `python bdix_tester.py web` on a BD connection (this machine is not on a BD ISP).
