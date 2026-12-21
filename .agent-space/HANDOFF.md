# HANDOFF

- **Date:** 2026-12-21
- **Commit:** pending at handoff time (2.1.0 release commit; see `git log -1`)

## Done

- `--limit N` and `--cache` / `--cache-ttl` / `--cache-file` for fast partial re-runs (cache file gitignored).
- VERSION file `2.1.0`; `APP_VERSION` reads it with a safe fallback; `VersionTests` pin both paths.
- Test suite grown to 40 tests (limit/cache/corrupt-cache/expired-cache, version handling included).
- Agent Space bootstrapped (this directory) with artifact hashes and decision log.

## Verified

- `python -m py_compile bdix_tester.py` clean.
- `python -W error::ResourceWarning -m unittest discover -s tests` → `Ran 40 tests ... OK` (2026-12-21).
- Live `--limit 1 --cache` twice: second run `Cached: 1`, `0.0s` elapsed.
- `impeccable detect web/index.html`: only the 3 owner-pinned findings (gradient text + hero eyebrow), no advisories.
- `python bdix_tester.py info` loads 134 curated servers.

## Not verified

- CI run for this commit — no `gh` CLI here; check `github.com/iamtanzir/BDIX-Tester/actions` (record the run id in STATE.md when known).
- Render deployment / live URL — needs the owner's Render account; verify service URL + `/healthz` after deploy.
- Real BDIX reachability from a Bangladesh ISP line — this machine is not on a BD ISP; run the web dashboard locally on a BD connection.
- Windows CI leg has not run on this machine (only local Windows tests); the workflow is configured for both.

## Next move

1. Push, confirm the Actions run is green, record its run id in `STATE.md`.
2. Owner: deploy the Render Blueprint, then smoke the live URL (`/`, `/healthz`, one `/api/test`).
3. Optional: real-browser E2E of the dashboard after any UI change (in-app browser is available).
