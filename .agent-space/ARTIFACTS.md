# ARTIFACTS

Version `2.3.1` (see `VERSION`). Hashes are SHA256 of the exact shipped bytes
from a fresh LF checkout (`.gitattributes`: `* text=auto eol=lf`) at commit
`fe66dc8`, computed with `Get-FileHash -Algorithm SHA256`.

| Artifact | File | Version | Size (bytes) | SHA256 | Built by | Verified |
|---|---|---|---|---|---|---|
| CLI + web server | `bdix_tester.py` | 2.3.1 | 47285 | `1ACC21BECA9BC3FAEF415C4DDCCB5843DF54742D26FD0D40569F4361B7D211A8` | source (no build step) | 40 unittests + CLI smoke |
| Web dashboard | `web/index.html` | 2.3.1 | 28803 | `12F7B7201FA81C4692940CECA9122A75E1194593258E2ED66885C4D02181A3C5` | source | browser E2E (connection profile, speed, full ISP/location values) |
| Curated server data | `servers.json` | 2.3.1 | 17279 | `6C5973F75E17EDE19CF5EE31CE987207290DC33507405911C6B1FD06B7006415` | snapshot | loaded by tests |
| Community server data | `community-servers.json` | 2.3.1 | 109415 | `6221AD063A54DB7CC023A511CDF217C9ECFB6A04D45610CA0008E64BEA9BAF79` | `tools/import_community_list.py` (BSD-3 source, see NOTICE) | `list --community` smoke |
| ISP classification rules | `isp-rules.json` | 2.3.1 | 3766 | `A4FB11C0931CEB2589F04ACCAA7979E96252409BE0E48242CF7999FB2C35BE28` | source | classification tests (Python + Worker) |
| Regression suite | `tests/test_bdix_tester.py` | 2.3.1 | 27332 | `AE61A6BEEFEB8BC4747C52CAC78BAE0E4F2A03E8BDC4E3A3C9911E91E9CF1412` | source | clean checkout 2026-12-21: 40 tests OK |
| Project version | `VERSION` | 2.3.1 | 6 | `AD8650BC9057D9DFD809961B69DBAD640C288D809FA44437D44D83D3B118C821` | manual | `VersionTests` + Worker data-sync test |
| Render blueprint | `render.yaml` | 2.3.1 | 527 | `DBB9A860A96CA4F34E1586D490B28441A12A2C9CFFBA8C348A63C32346FEE2C1` | source | deployed: UNVERIFIED |
| Process file | `Procfile` | 2.3.1 | 31 | `FFEA1DC848C32AF3AD79854022D58C4F53367E7866583D956684630DE66DF5F7` | source | deployed: UNVERIFIED |
| Dependency stub | `requirements.txt` | 2.3.1 | 166 | `4CFD407C5575CDF475974948E23DD1A61915BC43827318568717E86207DED702` | source | Render build step uses it |
| Worker entry | `worker/src/index.js` | 2.3.1 | 8472 | `6344868A35DC8F9CA65EBBC0B55B628FF895F13A4F7BA36165B12BF63F7F0747` | source | 15 Node tests + wrangler dry-run |
| Worker bundled data | `worker/src/data.js` | 2.3.1 | 22411 | `DAC1A816183A122E3C2D2ECC152AF4227A10F258864A003FF5034B821F5221C3` | `worker/scripts/build-data.mjs` | data-sync test (CI) |
| Worker/deploy config | `wrangler.toml` | 2.3.1 | 798 | `05BE276E1DAD16C8BA8B8017863C378C7E590E80EC1DD3EE87AA503F058E2083` | source | wrangler deploy --dry-run from repo root |
| Worker package | `worker/package.json` | 2.3.1 | 445 | `CE2360742044249BF7EC45F5FD0C55152ADE878FD878DFB4908218A3E2E9E541` | source | npm run test / build:data |
| Worker tests | `worker/tests/worker.test.mjs` | 2.3.1 | 7380 | `B947F8183753149FCA23D7932B0010DE9C111BB8182420480FB83DBEEB56DD9B` | source | CI run `50754058289`: Success |
| Worker data builder | `worker/scripts/build-data.mjs` | 2.3.1 | 1082 | `F1C2429CE644A9155B6E8D0D095B0513620D21AEF372B73DB85B1FEE4C2C15BB` | source | regenerates data.js deterministically |

Rules: hash the exact shipped bytes yourself; new bytes = new line; never
overwrite a published version in place.
