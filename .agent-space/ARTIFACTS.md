# ARTIFACTS

Version `2.2.0` (see `VERSION`). Hashes are SHA256 of the exact shipped bytes
from a fresh LF checkout (`.gitattributes`: `* text=auto eol=lf`) at commit
`0879364`, computed with `Get-FileHash -Algorithm SHA256`.

| Artifact | File | Version | Size (bytes) | SHA256 | Built by | Verified |
|---|---|---|---|---|---|---|
| CLI + web server | `bdix_tester.py` | 2.2.0 | 46978 | `D727BA711611C5CD1AFAEEF27D5AE85D825F5813ABB534D6178A782E59F8576B` | source (no build step) | 40 unittests + CLI smoke |
| Web dashboard | `web/index.html` | 2.2.0 | 21133 | `9227BF9D373FD8BC2B0FF7AACED7396A51B2CCE4288AACBADAD3AE963F5C3288` | source | browser E2E 2026-12-11 + impeccable detect |
| Curated server data | `servers.json` | 2.2.0 | 17279 | `6C5973F75E17EDE19CF5EE31CE987207290DC33507405911C6B1FD06B7006415` | snapshot | loaded by tests |
| Community server data | `community-servers.json` | 2.2.0 | 109415 | `6221AD063A54DB7CC023A511CDF217C9ECFB6A04D45610CA0008E64BEA9BAF79` | `tools/import_community_list.py` (BSD-3 source, see NOTICE) | `list --community` smoke |
| ISP classification rules | `isp-rules.json` | 2.2.0 | 3766 | `A4FB11C0931CEB2589F04ACCAA7979E96252409BE0E48242CF7999FB2C35BE28` | source | classification tests (Python + Worker) |
| Regression suite | `tests/test_bdix_tester.py` | 2.2.0 | 27153 | `59304AD7C0CFFDB3F3EF3A37DC0F0F71325724F07B78AA3EC07C83AB291D4917` | source | clean checkout 2026-12-21: 40 tests OK |
| Project version | `VERSION` | 2.2.0 | 6 | `C4A2383A03BDB6739D16A0E24058E4B9C7DA4E63D203E0BE2F448868CC03C530` | manual | `VersionTests` + Worker data-sync test |
| Render blueprint | `render.yaml` | 2.2.0 | 527 | `DBB9A860A96CA4F34E1586D490B28441A12A2C9CFFBA8C348A63C32346FEE2C1` | source | deployed: UNVERIFIED |
| Process file | `Procfile` | 2.2.0 | 31 | `FFEA1DC848C32AF3AD79854022D58C4F53367E7866583D956684630DE66DF5F7` | source | deployed: UNVERIFIED |
| Dependency stub | `requirements.txt` | 2.2.0 | 166 | `4CFD407C5575CDF475974948E23DD1A61915BC43827318568717E86207DED702` | source | Render build step uses it |
| Worker entry | `worker/src/index.js` | 2.2.0 | 7681 | `CA9F2B591E8689553C5414F268E8669B193413271AC4E55F1B32F131820F186A` | source | 15 Node tests + wrangler dry-run |
| Worker bundled data | `worker/src/data.js` | 2.2.0 | 22411 | `295D8081CDE148CE8243C819B5190BD7C9A3AEFA2203E5F0A15E7C018D0EF937` | `worker/scripts/build-data.mjs` | data-sync test (CI) |
| Worker config | `worker/wrangler.toml` | 2.2.0 | 341 | `59E120E1126ED789B036D488759EA261C43CF11C81B9F62A599CE69ABC7C4794` | source | wrangler deploy --dry-run |
| Worker package | `worker/package.json` | 2.2.0 | 393 | `0D4B21E9804AA4413091AB95C451FA71428F65E01C8B7D3CE39A08545944FF74` | source | npm run test / build:data |
| Worker tests | `worker/tests/worker.test.mjs` | 2.2.0 | 6718 | `1C62B774E10252794BF208A1D3A1E29365D6C67518BB9234F4B2E0BB854B9872` | source | CI run `50748309305`: Success |
| Worker data builder | `worker/scripts/build-data.mjs` | 2.2.0 | 1082 | `F1C2429CE644A9155B6E8D0D095B0513620D21AEF372B73DB85B1FEE4C2C15BB` | source | regenerates data.js deterministically |

Rules: hash the exact shipped bytes yourself; new bytes = new line; never
overwrite a published version in place.
