# DECISIONS

Append-only. Newest last. A new entry supersedes an old one; never rewrite history.

## 2026-12-11 — Self-hosted, ad-free dashboard with original code

- **Decision:** Build our own local dashboard (`web/index.html` served by `bdix_tester.py web`) instead of embedding or depending on bdix.link's page.
- **Why:** the owner wants an ad-free tool; bdix.link's page is a third-party service and its code is not ours to copy.
- **Rejected:** iframe/proxy of bdix.link (ads, fragile, not ours), a browser extension (needs per-site injection).

## 2026-12-11 — Strict verification semantics

- **Decision:** a server counts as verified only on a real HTTP 2xx/3xx, or an FTP banner plus a successful anonymous login. Word "verified", never "guaranteed".
- **Why:** the owner reported that FTP servers shown as "open" did not actually work; a banner is not a working server. Nothing external can be guaranteed 100% forever, so we promise what we check, timestamped.
- **Rejected:** any-response-is-open (the original bug), banner-only FTP as default.

## 2026-12-11 — ISP-aware default view

- **Decision:** detect the user's network, show public BDIX servers plus only the detected ISP's private servers; offer manual override and an all-networks view. Private RFC-1918 servers are never claimed reachable from outside their ISP.
- **Why:** most false "open" entries are ISP-private servers that only work inside one ISP's LAN. Honest filtering beats a long misleading list.
- **Rejected:** hide everything behind detection (breaks when detection fails), show everything by default (misleading).

## 2026-12-11 — Impeccable design skill as the UI standard

- **Decision:** install the official Impeccable skill globally (`npx impeccable install -y --providers=opencode --scope=global --force`) and wrap it in `impeccable-design` + a global AGENTS.md rule; bootstrap PRODUCT.md/DESIGN.md for this repo.
- **Why:** consistent, auditable design process across all future apps, not ad-hoc styling.
- **Note:** the owner-pinned hero eyebrow + gradient headline are kept as a documented brief-wins exception to the craft floor.

## 2026-12-15 — Third-party attribution stays in NOTICE

- **Decision:** keep Boranno Golder's BSD-3-Clause text in `NOTICE` (the separate `LICENSES/` file was removed); the repo's own `LICENSE` is MIT for the owner's code only.
- **Why:** BSD-3-Clause requires retaining the copyright notice and license text when redistributing `community-servers.json`; relicensing it under MIT would violate it.
- **Rejected:** deleting the attribution while keeping the data (license violation).

## 2026-12-21 — Tests-first safety net before further change

- **Decision:** add a stdlib unittest suite (fully offline fakes) and CI on Ubuntu + Windows before more features; fix everything it catches without removing or renaming any existing function.
- **Why:** the owner's hard constraint is "কোনো ফাংশন নষ্ট করা যাবে না" (no function may break). Behavior must be pinned by tests, not memory.
- **Caught and fixed:** `javascript:` URLs crashing port parsing, FTP socket leak on failed login, unclosed HTTPError, malformed-port `ValueError` in `split_host_port`.
- **Rejected:** pytest/Docker dependency (breaks the zero-dependency promise).

## 2026-12-21 — VERSION file as the single semver source

- **Decision:** add `VERSION` (`2.1.0`) at the repo root; `bdix_tester.py` reads it (`_read_version()`) with a `2.1.0` fallback when the file is absent.
- **Why:** Agent Harness requires one version number used by code, registry, tag and release. The fallback keeps the tool working when only the script is copied somewhere else.
- **Rejected:** hard-coding the version in the script only (drifts), reading it from git tags at runtime (repo not always present).

## 2026-12-21 — Agent Space as canonical session memory

- **Decision:** keep project state in `.agent-space/` (STATE, ARTIFACTS, DECISIONS, HANDOFF) inside this repo, committed with the code.
- **Why:** chat context is disposable; a fresh session must resume from facts with evidence, not guesses.
- **Rejected:** scattered PLAN/STATUS files, chat-only memory.

## 2026-12-21 — LF line endings for deterministic artifact hashes

- **Decision:** add `.gitattributes` with `* text=auto eol=lf`; take registry SHA256 values from a fresh clone.
- **Why:** Windows `core.autocrlf=true` checked text files out as CRLF while the index stores LF, so the same commit produced different bytes (and hashes) per platform. The registry must identify one exact byte sequence.
- **Rejected:** hashing the local Windows working tree (not reproducible on Linux CI or another machine).

## 2026-12-21 — Cloudflare Worker as an additional deployment target (v2.2.0)

- **Decision:** add `worker/` (JS) that serves the same dashboard through the `ASSETS` binding and the same `/api` shape, with HTTP-only checks. FTP is returned as `skipped` with an explicit reason. `worker/src/data.js` is generated from `servers.json`, `isp-rules.json` and `VERSION`. `/api/detect-network` uses `request.cf.asOrganization` (the visitor's ISP on Cloudflare) and falls back to external lookups only in local/dev.
- **Why:** a Cloudflare Worker has no real FTP data channel, and faking a banner-only "open" was the exact bug the owner reported. Visitor-ISP detection from Cloudflare metadata is more accurate than an external lookup from the Worker's egress.
- **Rejected:** porting the Python server with Pyodide (heavy, unsupported for raw sockets), pretending FTP works in the Worker, duplicating the server list by hand (generated + drift test instead).

## 2026-12-21 — Assets must not swallow Worker routes (v2.2.1)

- **Decision:** set `run_worker_first = true` in `worker/wrangler.toml`, and make non-API paths fall back to `ASSETS` explicitly (API paths keep a JSON 404).
- **Why:** the live deployment `https://bdix-tester.tanzir-ahmed.workers.dev/` served the dashboard but returned an empty 404 for `/healthz` and every `/api/*` path (browser probe, 2026-12-21) — the assets layer answered before the Worker. Default assets-first behaviour was wrong for this design in practice.
- **Rejected:** relying on the default assets-first configuration (proven broken on the live deployment), moving the API to a separate Worker (needless split).

## 2026-12-21 — One wrangler config at the repo root (v2.2.2)

- **Decision:** `wrangler.toml` lives at the repo root; `worker/wrangler.toml` is removed; worker npm scripts use `--config ../wrangler.toml`.
- **Why:** Cloudflare Workers Builds runs `npx wrangler deploy` from the repo root by default. A config buried in `worker/` meant the git-integration deploy did not ship the Worker code (live URL answered empty 404 from assets). A root config makes `git push` deploys work with the defaults.
- **Rejected:** keeping two configs (drift), depending only on a dashboard "root directory" setting (fragile and invisible in the repo).

## 2026-12-21 — Connection profile and ISP benefits (v2.3.0)

- **Decision:** detect any Bangladeshi ISP live (org, ASN, public IP, city/country), measure ping/jitter to the dashboard server and download/upload against Cloudflare's public speed endpoints **client-side**, and list the detected/selected ISP's own servers as "what your ISP gives you". Unmapped ISPs still get an honest summary on a BD connection.
- **Why:** the owner asked for automatic per-ISP updating, real IP/speed/ping and what facilities the ISP provides, without maintaining a list of every ISP. Client-side speed measures the user's actual connection, not the datacenter's. ISP-owned servers are the facilities we can actually verify from our data.
- **Rejected:** server-side speed test (measures host bandwidth), treating an unmapped ISP as absent (silent), presenting the estimate as the ISP's plan speed or as an official speedtest.

## 2026-12-21 — Long metric values wrap, never ellipsize (v2.3.1)

- **Decision:** ISP and location metrics wrap onto a second line with a hover `title`; no ellipsis truncation.
- **Why:** the owner pointed at clipped values ('Aamra Network…', 'Dhaka (Gulshan…') and asked for the full view. Truncating the one piece of information the panel exists for defeats it.
- **Rejected:** shrinking the font or hiding fields on small screens (loses information).
