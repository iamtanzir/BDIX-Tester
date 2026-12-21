# BDIX-Tester on Cloudflare Workers

The same dashboard and `/api` surface as the Python tool, running as a
Cloudflare Worker (JavaScript). The wrangler config lives at the **repo
root** (`../wrangler.toml`) so connecting this GitHub repo to Cloudflare
Workers Builds works with the default deploy command.

## Deploy from a terminal (repo root)

```bash
npx wrangler deploy          # first run: npx wrangler login
npx wrangler dev             # local preview (workerd)
npx wrangler deploy --dry-run # validate without uploading
```

Or from this directory with the npm scripts:

```bash
npm run dev
npm run deploy
npm run build:data   # regenerate src/data.js after editing servers.json / isp-rules.json / VERSION
npm test             # dependency-free Node test suite
```

## Deploy from the Cloudflare dashboard (git integration)

1. Workers & Pages → your Worker → Settings → Build.
2. Connect `iamtanzir/BDIX-Tester`, branch `main`, **root directory = repo root** (leave it empty/default).
3. Deploy command: `npx wrangler deploy` (the default). No build command needed.
4. Every push to `main` touching the worker paths redeploys automatically.

`wrangler.toml` binds `ASSETS` to `web/`, so the Worker serves the same
`web/index.html` dashboard. `src/data.js` is generated from the repo-root
`servers.json`, `isp-rules.json` and `VERSION` (single sources of truth).

## Honest limits of the Worker version

- **HTTP/HTTPS only.** A Cloudflare Worker cannot run a real FTP session
  (data channel), so FTP checks are reported as `skipped` instead of
  faking a banner-only "open". Use the local Python tool
  (`python bdix_tester.py`) for FTP/BDIX checks.
- Tests run from **Cloudflare's network**, not the visitor's ISP, so
  ISP-private servers (RFC-1918 addresses) are unreachable here by
  design. The dashboard says when it is a hosted instance.
  `/api/detect-network` reports the visitor's ISP from Cloudflare's own
  `request.cf` metadata.
- Cloudflare may block outbound requests to some ports/hosts; a failed
  server is reported as failed, never as open.

Everything else (ISP-aware filtering, strict 2xx/3xx success, network
detection, `--limit`-style behavior of the CLI) lives in the Python tool.
