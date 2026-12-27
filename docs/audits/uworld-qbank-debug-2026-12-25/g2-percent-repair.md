# UWorld G2 percent repair — 2026-12-25

Branch `cursor/uworld-g2-percent-repairs-2629` from `fix/uworld-qbank-concrete` at `24d75c3f`. Preview-only. Not merged to `main`. Not device-verified.

Each answered page was checked on the source PDF image. Stored choice percents that already matched the page were left unchanged.

| ID | Source page | Stored mismatch | Source value written |
| --- | --- | --- | --- |
| `UWORLD_1572` | Microbiology p881 | Choice D stored 80%; page shows D 90% and Answered correctly 90% | D `selection_percent` 90 |
| `UWORLD_379` | Microbiology p1538 | Answered correctly stored 63%; page shows 83%, matching choice D | `answered_correctly_percent` 83 |
| `UWORLD_285` | Pathology p198 | Answered correctly stored 99%; page shows 93%, matching choice A | `answered_correctly_percent` 93 |
| `UWORLD_318` | GI p787 | Answered correctly stored 69%; page shows 63%, matching choice B | `answered_correctly_percent` 63 |
| `UWORLD_93` | CV p419 | Answered correctly stored 49%; page shows 48%, matching choice D | `answered_correctly_percent` 48 |
| `UWORLD_1505` | CV p430 | Answered correctly stored 75%; page shows 76%, matching choice D | `answered_correctly_percent` 76 |
| `UWORLD_171` | Pulmonary p568 | Answered correctly stored 63%; page shows 65%, matching choice E | `answered_correctly_percent` 65 |

Each repair updated `normalized.jsonl`, the reviewed batch, `reviewed/fixes.json`, `source_record_sha256`, and only the manifest `jsonl_sha256`.

Breadcrumb footers and the wider null-percent set stay follow-up. G3 and G4 stay later separate PRs.
