# UWorld G2 breadcrumb footer repair — 2026-12-25

Branch `cursor/uworld-g2-breadcrumb-footers-2629` from `fix/uworld-qbank-concrete` at `24d75c3f`. Preview-only. Not merged to `main`. Not device-verified.

The source pages show the educational objective, then a separate Subject / System / Topic row. Fifty-four reviewed objectives had that footer joined onto the objective sentence. The footer was removed. The objective sentence itself was left as stored.

Source checks included the page images for Female `UWORLD_1560` p23 and Cardiovascular `UWORLD_878` p40, plus PDF text for the other reviewed pages. Each footer sat on its own line under the objective.

| Collection | IDs |
| --- | --- |
| Cardiovascular | `UWORLD_878`, `19534`, `20257`, `15534`, `238`, `193`, `233`, `195`, `15180`, `194`, `7218`, `15310`, `15250`, `293`, `96`, `21356`, `19577`, `15729`, `234` |
| Dermatology | `UWORLD_8904` |
| Endocrine | `UWORLD_14817`, `601`, `19947`, `226`, `922`, `20204`, `19975` |
| Female reproductive | `UWORLD_1560` (reviewed display only) |
| GI | `UWORLD_10`, `134`, `433`, `20428`, `1907`, `425`, `19407`, `77` |
| Immunology | `UWORLD_741`, `561` |
| Microbiology | `UWORLD_106389` |
| Pathology | `UWORLD_20932` (still blocked) |
| Pregnancy | `UWORLD_68` |
| Pulmonary | `UWORLD_15199`, `14958`, `19809`, `15370`, `15181`, `15156`, `12082`, `19820`, `19926`, `7614`, `648` |
| Renal | `UWORLD_1577` |
| Rheumatology | `UWORLD_743` |

Auto-collection `normalized.jsonl` rows were updated with the same footer removal, and `source_record_sha256` plus manifest `jsonl_sha256` were refreshed. Female imported `normalized.jsonl` was not edited. `UWORLD_19947` also had the footer in `reviewed/fixes.json`.

Null `answered_correctly_percent` values were not filled. A null can match a source page that shows Collecting Statistics, so each page still needs its own check. G3 and G4 stay later separate PRs.
