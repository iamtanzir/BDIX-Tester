# ARTIFACTS

Version `2.3.0` (see `VERSION`). Hashes are SHA256 of the exact shipped bytes
from a fresh LF checkout (`.gitattributes`: `* text=auto eol=lf`) at commit
`48d0ce0`, computed with `Get-FileHash -Algorithm SHA256`.

| Artifact | File | Version | Size (bytes) | SHA256 | Built by | Verified |
|---|---|---|---|---|---|---|
| CLI + web server | `bdix_tester.py` | 2.3.0 | 47285 | `C0808256E2ACB81FA748418D1F958210BAD443EA0FDC0846376F9A93A6F9ED7B` | source (no build step) | 40 unittests + CLI smoke |
| Web dashboard | `web/index.html` | 2.3.0 | 28628 | `51924E9173811B55E1A9A15988F8AE24BEA14C15CC66BA2806B80718C1B03316` | source | browser E2E (connection profile + speed) |
| Curated server data | `servers.json` | 2.3.0 | 17279 | `6C5973F75E17EDE19CF5EE31CE987207290DC33507405911C6B1FD06B7006415` | snapshot | loaded by tests |
| Community server data | `community-servers.json` | 2.3.0 | 109415 | `6221AD063A54DB7CC023A511CDF217C9ECFB6A04D45610CA0008E64BEA9BAF79` | `tools/import_community_list.py` (BSD-3 source, see NOTICE) | `list --community` smoke |
| ISP classification rules | `isp-rules.json` | 2.3.0 | 3766 | `A4FB11C0931CEB2589F04ACCAA7979E96252409BE0E48242CF7999FB2C35BE28` | source | classification tests (Python + Worker) |
| Regression suite | `tests/test_bdix_tester.py` | 2.3.0 | 27332 | `AE61A6BEEFEB8BC4747C52CAC78BAE0E4F2A03E8BDC4E3A3C9911E91E9CF1412` | source | clean checkout 2026-12-21: 40 tests OK |
| Project version | `VERSION` | 2.3.0 | 6 | `A42CAF4A54BBBE27AA45B6EFBC6356C5E299B19763E728B6CDB7201B02EBBE36` | manual | `VersionTests` + Worker data-sync test |
| Render blueprint | `render.yaml` | 2.3.0 | 527 | `DBB9A860A96CA4F34E1586D490B28441A12A2C9CFFBA8C348A63C32346FEE2C1` | source | deployed: UNVERIFIED |
| Process file | `Procfile` | 2.3.0 | 31 | `FFEA1DC848C32AF3AD79854022D58C4F53367E7866583D956684630DE66DF5F7` | source | deployed: UNVERIFIED |
| Dependency stub | `requirements.txt` | 2.3.0 | 166 | `4CFD407C5575CDF475974948E23DD1A61915BC43827318568717E86207DED702` | source | Render build step uses it |
| Worker entry | `worker/src/index.js` | 2.3.0 | 8472 | `6344868A35DC8F9CA65EBBC0B55B628FF895F13A4F7BA36165B12BF63F7F0747` | source | 15 Node tests + wrangler dry-run |
| Worker bundled data | `worker/src/data.js` | 2.3.0 | 22411 | `DE226F520179A5B4A1056C5B88578F691E77C67E566F405376384D152E4693CB` | `worker/scripts/build-data.mjs` | data-sync test (CI) |
| Worker/deploy config | `wrangler.toml` | 2.3.0 | 798 | `05BE276E1DAD16C8BA8B8017863C378C7E590E80EC1DD3EE87AA503F058E2083` | source | wrangler deploy --dry-run from repo root |
| Worker package | `worker/package.json` | 2.3.0 | 445 | `362B44C6787A487451A3AC499F5894C0D84E7D2E3638C1BEAA9ADB4A822BCBAA` | source | npm run test / build:data |
| Worker tests | `worker/tests/worker.test.mjs` | 2.3.0 | 7380 | `B947F8183753149FCA23D7932B0010DE9C111BB8182420480FB83DBEEB56DD9B` | source | CI run `50753548982`: Success |
| Worker data builder | `worker/scripts/build-data.mjs` | 2.3.0 | 1082 | `F1C2429CE644A9155B6E8D0D095B0513620D21AEF372B73DB85B1FEE4C2C15BB` | source | regenerates data.js deterministically |

Rules: hash the exact shipped bytes yourself; new bytes = new line; never
overwrite a published version in place.
