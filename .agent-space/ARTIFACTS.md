# ARTIFACTS

Version `2.1.0` (see `VERSION`). Hashes are SHA256 of the exact shipped bytes
from a fresh LF checkout (`.gitattributes`: `* text=auto eol=lf`) at commit
`91914ec`, computed with `Get-FileHash -Algorithm SHA256`.

| Artifact | File | Version | Size (bytes) | SHA256 | Built by | Verified |
|---|---|---|---|---|---|---|
| CLI + web server | `bdix_tester.py` | 2.1.0 | 46978 | `17109F745FB583DC221463A39FB9DF4A88A53C976FCCD761885EAA92784069BC` | source (no build step) | 40 unittests + CLI smoke |
| Web dashboard | `web/index.html` | 2.1.0 | 21133 | `9227BF9D373FD8BC2B0FF7AACED7396A51B2CCE4288AACBADAD3AE963F5C3288` | source | browser E2E 2026-12-11 + impeccable detect |
| Curated server data | `servers.json` | 2.1.0 | 17279 | `6C5973F75E17EDE19CF5EE31CE987207290DC33507405911C6B1FD06B7006415` | snapshot | loaded by tests |
| Community server data | `community-servers.json` | 2.1.0 | 109415 | `6221AD063A54DB7CC023A511CDF217C9ECFB6A04D45610CA0008E64BEA9BAF79` | `tools/import_community_list.py` (BSD-3 source, see NOTICE) | `list --community` smoke |
| ISP classification rules | `isp-rules.json` | 2.1.0 | 3766 | `A4FB11C0931CEB2589F04ACCAA7979E96252409BE0E48242CF7999FB2C35BE28` | source | classification tests |
| Regression suite | `tests/test_bdix_tester.py` | 2.1.0 | 27153 | `59304AD7C0CFFDB3F3EF3A37DC0F0F71325724F07B78AA3EC07C83AB291D4917` | source | clean checkout 2026-12-21: 40 tests OK |
| Project version | `VERSION` | 2.1.0 | 6 | `C89B87C262E9D5FFD20E73AAC74A1772ADCC9F5A21682CC33ADCF5086E5FEF5C` | manual | `VersionTests` |
| Render blueprint | `render.yaml` | 2.1.0 | 527 | `DBB9A860A96CA4F34E1586D490B28441A12A2C9CFFBA8C348A63C32346FEE2C1` | source | deployed: UNVERIFIED |
| Process file | `Procfile` | 2.1.0 | 31 | `FFEA1DC848C32AF3AD79854022D58C4F53367E7866583D956684630DE66DF5F7` | source | deployed: UNVERIFIED |
| Dependency stub | `requirements.txt` | 2.1.0 | 166 | `4CFD407C5575CDF475974948E23DD1A61915BC43827318568717E86207DED702` | source | Render build step uses it |

Rules: hash the exact shipped bytes yourself; new bytes = new line; never
overwrite a published version in place.
