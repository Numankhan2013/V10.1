# UWorld G2 structural repair — 2026-12-25

Branch `cursor/uworld-g2-structural-repairs-2629` from `fix/uworld-qbank-concrete` at `24d75c3f`. Preview-only. Not merged to `main`. Not device-verified.

Each repair below was checked against the source PDF page image. Text the page does not show was left unchanged.

## Repaired

| ID | Source | Repair |
| --- | --- | --- |
| `UWORLD_106039` | Renal p1434–p1438 | Restored option D `Renal compensation for alveolar hypoventilation` and option E `Resistance of distal tubule to aldosterone effect`. The answered page shows Collecting Statistics, so selection percents stay null, including `E`. Restored page-visible subscripts in the explanation and objective (`H⁺`, `NH₄⁺`, `HCO₃⁻`, `K⁺`). |
| `UWORLD_15560` | Male p217–p218 | Reviewed display only. Restored the older-men paragraph through `positive urine culture (Choice E).` and Choice A through `which are not seen in this patient.` Kept source spelling `bacteruria`. Imported `normalized.jsonl` unchanged. |
| `UWORLD_15521` | Psych p684–p685 | Removed the duplicated prodrome sentence and the inserted `□`. Objective now starts `REM sleep behavior disorder (RBD)`. |
| `UWORLD_2045` | Psych p138–p139 | Restored `≥1 day`, `≥6 months`, `≥2 weeks`, and `≥2 of the following 5 symptoms`. Completed the truncated objective through `≥6 months.` |
| `UWORLD_1871` | CV p1972–p1974 | Dropped the viewer label `Click here for posterior view`. The coronary figures were already present. |
| `UWORLD_22331` | Immunology p83 | Removed the chart legend that had been absorbed into the stem. Stem figures were already in `question_blocks`. |
| `UWORLD_1877` | Female p56 | Reviewed display only. Dropped the leading `ၑ` before `This patient has a classic peau d'orange rash`. Imported `normalized.jsonl` unchanged. |
| `uw2024_biochem_12066` | Biochemistry p46 | Restored Choice D ending `however, the actual enzyme affinity for the substrate remains unchanged.` Canonical Biochemistry JSONL unchanged. |
| `uw2024_biochem_21503` | Biochemistry p150–p151 | Removed the leaked `Item 2 7 of 40` header and the duplicated GAGs sentence. Canonical Biochemistry JSONL unchanged. |

Auto-collection repairs updated `normalized.jsonl`, the reviewed batch, `source_record_sha256`, and only the manifest `jsonl_sha256`. Re-extraction overlays were written to `reviewed/fixes.json` where that collection keeps one.

## Left unchanged

- `uw2024_biochem_108893`: Biochemistry p362 prints the genotype list twice, before and after `cannot be homozygous`. The stored repetition matches the source.
- `UWORLD_2107` and `UWORLD_2108`: the PDF shows the Play Media / headphones notice and no audio. Both stay blocked as reference-only. The `UWORLD_2108` S3 tail repair stays on the truncated-text PR.
- Percent mismatches, breadcrumb footers, G3 recrops, and G4 stay on later separate PRs.

## Local checks

- `python3 tools/test_uworld_content_hygiene.py`
- `python3 tools/test_uworld_auto.py`
- `python3 tools/test_uworld_imported_collections.py`
- `python3 tools/test_uworld_biochemistry_v1.py`
- `python3 tools/test_uworld_source_text.py`
- `python3 tools/test_uworld_reviewed_document.py`
- `python3 tools/test_uworld_runtime_v1.py`
- `python3 tools/verify_project_memory.py`
- `python3 tools/verify_local.py` (`LOCAL_CHECKS_OK checks=131`)

A local pass is not full build verification.