# G1 stem-figure repair — 2026-12-25

Source-PDF audit of the 16 `visual_cue_missing_stem` questions, plus `UWORLD_12299`.
Crops are native PDF rasters at scale 2.0 (144 dpi), WebP quality 92. Before/after
sheets are in `g1-before-after/`.

## Restored stem figures

| ID | Collection | Source | Result |
|---|---|---|---|
| `UWORLD_12299` | Immunology | p365 bbox `[213, 208, 547, 484]` | Graph now includes the flat radioactivity line. Explanation opening recovered from p368 OCR: “A radioimmunoassay is a laboratory technique…”. Key A, percentages, and the 3 explanation exhibits are unchanged. |
| `UWORLD_1510` | Cardiovascular | p6 `[236, 158, 530, 382]` | Pressure-volume loop restored to `question_blocks`. `y1` includes the `Volume` label. |
| `UWORLD_1511` | Cardiovascular | p622 `[236, 158, 540, 358]` | Pressure-volume loop restored to `question_blocks`. |
| `UWORLD_15542` | Cardiovascular | p2493 `[101, 166, 659, 633]` | Gross specimen restored to `question_blocks`. |
| `UWORLD_8569` | Dermatology | p334 `[117, 132, 723, 669]` | Knee photograph restored to `question_blocks`. |
| `UWORLD_1633` | ENT | p237 `[430, 108, 820, 555]` | Full audiogram from the Exhibit Display popup, including `Frequency (Hz)`, `(HL)`, and 110 dB. |
| `UWORLD_6643` | Microbiology | p246 `[112, 172, 640, 556]` | Full sputum slide, tight to the pink borders. Status unblocked to verified. |
| `UWORLD_15362` | Microbiology | p1149 `[101, 121, 651, 649]` | Histology restored to `question_blocks`. |
| `UWORLD_6547` | Microbiology | p1288 `[190, 112, 535, 255]` | Full symptom graph, including `Symptom severity`, all 3 peaks, and `Time (years)`. Dropped p1289 option-box leak and p1296 Q1622 leak. Status unblocked to verified. |
| `UWORLD_11805` | Rheumatology | p619 `[181, 189, 699, 701]` | Hand photograph restored to `question_blocks`. |

Microbiology counts after this repair: **300 verified, 0 blocked**.

## Stem tables already present or restored

| ID | Collection | Result |
|---|---|---|
| `UWORLD_19806` | Biostatistics | Already had a structured stem table. |
| `UWORLD_1174` | Biostatistics | Already had a structured stem table. |
| `UWORLD_19848` | Biostatistics | Already had a structured stem table. |
| `UWORLD_18747` | Female reproductive | Hormone table from p75 restored into `question_blocks`. |
| `UWORLD_18419` | General pharmacology | Drug X table from p72 restored into `question_blocks`. |

## No stem figure to restore

| ID | Collection | Result |
|---|---|---|
| `UWORLD_18630` | Cardiovascular | Text-only stem. ECG and medication exhibits belong to the explanation. |
| `UWORLD_2105` | Cardiovascular | Auscultation audio is absent from the PDF. Remains blocked. |
