# ARTIFACTS

Version `2.1.0` (see `VERSION`). Hashes are SHA256 of the exact working-tree
bytes at checkpoint 2026-12-21, computed with `Get-FileHash -Algorithm SHA256`.

| Artifact | File | Version | Size (bytes) | SHA256 | Built by | Verified |
|---|---|---|---|---|---|---|
| CLI + web server | `bdix_tester.py` | 2.1.0 | 48137 | `47AEC6B74A0D57298C10D52E90DAB4620D3BD3B4398AAA5C5A0839DA806A86F7` | source (no build step) | 40 unittests + CLI smoke |
| Web dashboard | `web/index.html` | 2.1.0 | 21563 | `8683818AAC3257871B1799E2BD14EF50570920DFC1CB9023751D3A2C114B195F` | source | browser E2E 2026-12-11 + impeccable detect |
| Curated server data | `servers.json` | 2.1.0 | 18084 | `2183C8402EE6A0FC68565775FD8E23E0EB0ABCEFD7E0F5FC65BB9934C1B4ACF7` | snapshot | loaded by tests |
| Community server data | `community-servers.json` | 2.1.0 | 112566 | `00E3E4FA7015E510654E272DD23511124D7AF20B7A1911E17D4B3C1ED21EE279` | `tools/import_community_list.py` (BSD-3 source, see NOTICE) | `list --community` smoke |
| ISP classification rules | `isp-rules.json` | 2.1.0 | 3830 | `3568C1DD441FEA11F101857662970B0CE5C3A4B69B7E4C93CD44AB97C6119972` | source | classification tests |
| Regression suite | `tests/test_bdix_tester.py` | 2.1.0 | 27153 | `59304AD7C0CFFDB3F3EF3A37DC0F0F71325724F07B78AA3EC07C83AB291D4917` | source | run 2026-12-21: 40 tests OK |
| Project version | `VERSION` | 2.1.0 | 6 | `C89B87C262E9D5FFD20E73AAC74A1772ADCC9F5A21682CC33ADCF5086E5FEF5C` | manual | `VersionTests` |
| Render blueprint | `render.yaml` | 2.1.0 | 542 | `6ACE0F314B46C192785B79013D8FE018D6F7D48197D913014544A7E572122A11` | source | deployed: UNVERIFIED |
| Process file | `Procfile` | 2.1.0 | 32 | `808ADC122DCD9112FCEC23B5A9D9CB2B77B9EB2CF1B6E5CE939EA3F8F7BAD22C` | source | deployed: UNVERIFIED |
| Dependency stub | `requirements.txt` | 2.1.0 | 168 | `08FE6F63976398BB7A65943E9BFFBDCE2482A7BCBA3F5B8437E332C97A2AAD0A` | source | Render build step uses it |

Rules: hash the exact shipped bytes yourself; new bytes = new line; never
overwrite a published version in place.
