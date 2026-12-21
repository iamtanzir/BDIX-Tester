# ARTIFACTS

Version `2.2.2` (see `VERSION`). Hashes are SHA256 of the exact shipped bytes
from a fresh LF checkout (`.gitattributes`: `* text=auto eol=lf`) at commit
`1e4aa84`, computed with `Get-FileHash -Algorithm SHA256`.

| Artifact | File | Version | Size (bytes) | SHA256 | Built by | Verified |
|---|---|---|---|---|---|---|
| CLI + web server | `bdix_tester.py` | 2.2.2 | 46978 | `4585C778DC50CA3205942976ADE0D772363ECD303EEA9C0A43B6C5F22F155746` | source (no build step) | 40 unittests + CLI smoke |
| Web dashboard | `web/index.html` | 2.2.2 | 21133 | `9227BF9D373FD8BC2B0FF7AACED7396A51B2CCE4288AACBADAD3AE963F5C3288` | source | browser E2E 2026-12-11 + impeccable detect |
| Curated server data | `servers.json` | 2.2.2 | 17279 | `6C5973F75E17EDE19CF5EE31CE987207290DC33507405911C6B1FD06B7006415` | snapshot | loaded by tests |
| Community server data | `community-servers.json` | 2.2.2 | 109415 | `6221AD063A54DB7CC023A511CDF217C9ECFB6A04D45610CA0008E64BEA9BAF79` | `tools/import_community_list.py` (BSD-3 source, see NOTICE) | `list --community` smoke |
| ISP classification rules | `isp-rules.json` | 2.2.2 | 3766 | `A4FB11C0931CEB2589F04ACCAA7979E96252409BE0E48242CF7999FB2C35BE28` | source | classification tests (Python + Worker) |
| Regression suite | `tests/test_bdix_tester.py` | 2.2.2 | 27153 | `59304AD7C0CFFDB3F3EF3A37DC0F0F71325724F07B78AA3EC07C83AB291D4917` | source | clean checkout 2026-12-21: 40 tests OK |
| Project version | `VERSION` | 2.2.2 | 6 | `91930425F31D5132E78E0AD7195620E435121A2FDF87CF655F8323AA45AE0468` | manual | `VersionTests` + Worker data-sync test |
| Render blueprint | `render.yaml` | 2.2.2 | 527 | `DBB9A860A96CA4F34E1586D490B28441A12A2C9CFFBA8C348A63C32346FEE2C1` | source | deployed: UNVERIFIED |
| Process file | `Procfile` | 2.2.2 | 31 | `FFEA1DC848C32AF3AD79854022D58C4F53367E7866583D956684630DE66DF5F7` | source | deployed: UNVERIFIED |
| Dependency stub | `requirements.txt` | 2.2.2 | 166 | `4CFD407C5575CDF475974948E23DD1A61915BC43827318568717E86207DED702` | source | Render build step uses it |
| Worker entry | `worker/src/index.js` | 2.2.2 | 8081 | `4FE1479B28F01FC955256146377DF659022917478B46A22388853AC51DACE8CF` | source | 15 Node tests + wrangler dry-run |
| Worker bundled data | `worker/src/data.js` | 2.2.2 | 22411 | `A7AB1B4A3CC375845875E8C450115792698EDA6BC364C7AA97B47091A31F70D3` | `worker/scripts/build-data.mjs` | data-sync test (CI) |
| Worker/deploy config | `wrangler.toml` | 2.2.2 | 798 | `05BE276E1DAD16C8BA8B8017863C378C7E590E80EC1DD3EE87AA503F058E2083` | source | wrangler deploy --dry-run from repo root |
| Worker package | `worker/package.json` | 2.2.2 | 445 | `68DDC70ACC7B08A2C419AEE52E8E577C0090933065BC53806BCDD950507188D2` | source | npm run test / build:data |
| Worker tests | `worker/tests/worker.test.mjs` | 2.2.2 | 7140 | `2944A5F11055DD0FC3B9133258E85A779644EA5081ECBA9E600C6C2A67315BA8` | source | CI run `50751961367`: Success |
| Worker data builder | `worker/scripts/build-data.mjs` | 2.2.2 | 1082 | `F1C2429CE644A9155B6E8D0D095B0513620D21AEF372B73DB85B1FEE4C2C15BB` | source | regenerates data.js deterministically |

Rules: hash the exact shipped bytes yourself; new bytes = new line; never
overwrite a published version in place.
