# UWorld Content Wave 2 — Complete Repairs & Audit Summary (2026-12-25)

Branch: `fix/uworld-content-wave2` (from `fix/uworld-qbank-concrete` @ `fdd7f308`), targeting PR `#186` (**unmerged**). Covers PR `#186` comments `8071753437`, `8071995507`, and `8072365269`. Preview build held; `main`, `feature/mistake-ladder-review`, and production untouched.

> Source PDFs under `data/uworld/Source_pdfs/` are 133–134B Git LFS pointers in this sandbox (`git-lfs`/`pdftoppm`/`tesseract` unavailable; PyMuPDF forbidden locally). Zero values were inferred and zero answer keys were changed. Every P0 question and structurally unreadable P1 option question was **held** via `status: "blocked"` (so `nkUworldEligible` removes it from Practice, CBT, Create Test, Modules, and Revision Desk) until repaired from source PDFs.

## Summary by Priority Group

| Group | Fixed | Held (`blocked`) | Unresolved |
| --- | ---: | ---: | ---: |
| **P0** (shifted options 5, broken stems 3, missing exhibits 15 incl. `15021`) | 0 | **23** | 23 (awaiting source PDF) |
| **P1** Duplicate stem figures (87 requested + 59 extra incl. 4 triples) | **146** excluded (SHA-256 pinned) | — | 0 (`847, 194, 460` + `7243` kept; `18722, 1712` flagged for PDF check) |
| **P1** Explanation option-box screenshots (all 8 named + 7 extra) | **15** excluded (SHA-256 pinned) | — | 558 earlier-collection PNGs absent locally |
| **P1** Damaged options | 0 | **5** (`18879, 1726, 21081, 380, 36`) | **2** (`21433, 11785` junk prefixes) |
| **P2** Stray opening fragments (`8610`, `12082` incl. `W Wor1d`, +15) | **17** fields | — | `15229` legend, `653/19625/678/15411` truncated openings kept |
| **P2** OCR spacing (`18803` + BP splits, kerning, parens, commas) | **242** Q / **298** fields (incl. 17 stray above) | — | Deeper non-spacing OCR typos deferred |
| **P2** `lmmuno*`, `CDS`→`CD8`, `0 2`/`Pa02`/`Sa02`/`P02`, `find ings`, `[ACR))`, objective footers (`33` ID + `585`) | **99** Q / **135** fields | — | ~31 mid-sentence truncated objectives, `1031`, empty `uw2024_biochem_1486`, `20205`, `15645`/`177` flattened tables |
| **Null `answered_correctly_percent`** | 0 | — | **648** (`wave2-null-acp-audit.{json,md}`) |

Total `data/uworld/excluded_ui_figures.json` pins: **307 → 468** (`+15` option-box screenshots, `+146` duplicate/fragment stem crops). `tools/test_uworld_auto_repairs_v1.py` updated to `468`. Real stem tables (`UWORLD_372` p331) preserved; **zero** explanation figures deduplicated; **zero** overlap with `display_repairs_v1.json` (35 records); **zero** answer-key changes.

## Held Questions (`status: "blocked"`, 28 total)

- **P0 shifted/merged options (5):** `UWORLD_18548`, `UWORLD_18941`, `UWORLD_684`, `UWORLD_22188`, `UWORLD_19531`
- **P0 broken stems (3):** `UWORLD_18627`, `UWORLD_15429` *(note: excluded duplicate crop `p1147` contains the missing smoking/vitals text)*, `UWORLD_1522`
- **P0 missing stem exhibit/table/tracing (15):** `uw2024_biochem_1790`, `UWORLD_211`, `UWORLD_1971`, `UWORLD_14743`, `UWORLD_87`, `UWORLD_7642`, `UWORLD_106668`, `UWORLD_1596`, `UWORLD_109`, `UWORLD_18620`, `UWORLD_15419`, `UWORLD_19422`, `UWORLD_20586`, `UWORLD_18927`, `UWORLD_15021`
- **P1 structurally unreadable/shifted options (5):** `UWORLD_18879`, `UWORLD_1726`, `UWORLD_21081`, `UWORLD_380`, `UWORLD_36`

All 27 auto-collection holds are mirrored in `reviewed/fixes.json` and `qa_report.json` (`flagged`). `uw2024_biochem_1790` (imported collection) updates `data/uworld/reviewed/biochemistry/batch-*.json` only, preserving immutable `normalized.jsonl` / `source_record_sha256`.

## Wave 2a + 2b Text Repair Rule Counts

| Wave | Rule | Count |
| --- | --- | ---: |
| 2a | `bp_split_dia` | 1 |
| 2a | `bp_split_sys` | 17 |
| 2a | `close_paren_space` | 77 |
| 2a | `eg_ie_comma` | 79 |
| 2a | `fill_split` | 9 |
| 2a | `follic_split` | 3 |
| 2a | `follow_split` | 21 |
| 2a | `gene_il_comma` | 16 |
| 2a | `ifn_gamma` | 1 |
| 2a | `illness_split` | 4 |
| 2a | `l_selectin` | 3 |
| 2a | `mellitus_split` | 11 |
| 2a | `open_paren_space` | 68 |
| 2a | `pct_period` | 3 |
| 2a | `stray_opening_fragment` | 17 |
| 2a | `tnf_alpha` | 1 |
| 2b | `acr_bracket` | 1 |
| 2b | `cds_to_cd8` | 4 |
| 2b | `find_ings` | 32 |
| 2b | `lmmuno_to_Immuno` | 31 |
| 2b | `o2_phrase` | 33 |
| 2b | `obj_id_breadcrumb` | 33 |
| 2b | `obj_references_585` | 1 |
| 2b | `pao2_sao2_po2` | 36 |

## Kept & Flagged for Future PDF Recrop / Review

- **Explanation figures with minor edge chrome/clipping (kept):** `UWORLD_174` p225 (missing bullet list rendered as image, right edge clips `"urine"`), `UWORLD_1983` p350, `UWORLD_452` p1902, `UWORLD_17447` p291, `UWORLD_105599` p670, `UWORLD_1136` p842, `UWORLD_11812` p124
- **Multi-stem pairs kept both:** `UWORLD_847`, `UWORLD_194`, `UWORLD_460` (two-panel); `UWORLD_7243` (diagram + table); `UWORLD_18722`, `UWORLD_1712` (distinct images — verify crop provenance against PDF)

Full machine-readable ledger: `wave2-content-repairs.json`. Null-ACP audit: `wave2-null-acp-audit.{json,md}`.
