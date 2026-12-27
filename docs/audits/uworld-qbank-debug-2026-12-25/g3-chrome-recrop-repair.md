# G3 chrome recrop repair — 2026-12-25

Source-PDF recrop of the 35 explanation exhibits in `blue_footer_recrop_list.json`.
Each crop is a native PDF raster at scale 2.0 (144 dpi), saved as WebP quality 92.
Before/after contact sheets are in `g3-before-after/`.

The old popup crops included the Zoom / Reset / My Notebook toolbar, the blue
viewer footer, and the Telegram watermark. The new boxes keep the medical
diagram, labels, and source copyright, and stop above that chrome. All 35
exhibits stay in the bank. None were added to `data/uworld/excluded_ui_figures.json`.

`normalized.jsonl` and `source_record_sha256` are unchanged: figure boxes live
only in the reviewed batches. Null `answered_correctly_percent` values were left
untouched. `app/src/main/modules/*` and `app/src/main/assets/app.css` were not edited.

`UWORLD_11831` page 360 uses bottom `597` so the fading vessel tips and the
source copyright line stay in the crop. The other 34 bottoms sit 4 px above the
detected toolbar band.

| # | ID | Collection | Page | New bbox | New asset |
|---|---|---|---|---|---|
| 01 | `UWORLD_11831` | Cardiovascular | 360 | `[420, 108, 859, 597]` | `UWORLD_11831-972682af4ed1630f.webp` |
| 02 | `UWORLD_15310` | Cardiovascular | 1700 | `[425, 111, 848, 558]` | `UWORLD_15310-44168da3ca88819b.webp` |
| 03 | `UWORLD_19280` | Cardiovascular | 2482 | `[408, 119, 868, 597]` | `UWORLD_19280-57d069d875b81c1a.webp` |
| 04 | `UWORLD_1983` | Cardiovascular | 348 | `[375, 205, 900, 597]` | `UWORLD_1983-90392c8cb5a8fd52.webp` |
| 05 | `UWORLD_21457` | Cardiovascular | 2375 | `[423, 123, 841, 597]` | `UWORLD_21457-8005d262f2ed0993.webp` |
| 06 | `UWORLD_7238` | Cardiovascular | 851 | `[413, 117, 863, 595]` | `UWORLD_7238-7d3755618392c3fe.webp` |
| 07 | `UWORLD_7616` | Cardiovascular | 1352 | `[378, 140, 897, 597]` | `UWORLD_7616-0725e377418bd645.webp` |
| 08 | `UWORLD_7616` | Cardiovascular | 1353 | `[376, 185, 899, 597]` | `UWORLD_7616-a8630d9528f5d10c.webp` |
| 09 | `UWORLD_7616` | Cardiovascular | 1354 | `[377, 159, 900, 597]` | `UWORLD_7616-effdda9433ad3096.webp` |
| 10 | `UWORLD_8610` | Cardiovascular | 132 | `[377, 211, 897, 597]` | `UWORLD_8610-e5edd9fd2271e320.webp` |
| 11 | `UWORLD_15408` | Dermatology | 803 | `[349, 124, 915, 590]` | `UWORLD_15408-98de84f4408680c8.webp` |
| 12 | `UWORLD_16865` | Dermatology | 427 | `[349, 123, 920, 591]` | `UWORLD_16865-1a6f0ace3bd6dae9.webp` |
| 13 | `UWORLD_623` | Endocrine | 63 | `[425, 118, 841, 597]` | `UWORLD_623-5dca1f3dfe4448ed.webp` |
| 14 | `UWORLD_782` | Endocrine | 701 | `[391, 158, 887, 597]` | `UWORLD_782-35cfadc82fec9932.webp` |
| 15 | `UWORLD_928` | Endocrine | 675 | `[407, 117, 864, 596]` | `UWORLD_928-b54b0af8168c7bb6.webp` |
| 16 | `UWORLD_12198` | GI & Nutrition | 33 | `[425, 180, 846, 598]` | `UWORLD_12198-2ac04444942af47c.webp` |
| 17 | `UWORLD_134` | GI & Nutrition | 722 | `[377, 140, 897, 598]` | `UWORLD_134-6c887a76158a52ae.webp` |
| 18 | `UWORLD_134` | GI & Nutrition | 723 | `[376, 151, 898, 596]` | `UWORLD_134-6e172e3be93aa577.webp` |
| 19 | `UWORLD_134` | GI & Nutrition | 724 | `[379, 121, 904, 597]` | `UWORLD_134-885da9e72c1444e7.webp` |
| 20 | `UWORLD_14837` | GI & Nutrition | 234 | `[420, 146, 862, 598]` | `UWORLD_14837-99ec623d461835ab.webp` |
| 21 | `UWORLD_14837` | GI & Nutrition | 235 | `[425, 108, 845, 598]` | `UWORLD_14837-7ed9a32b79f411ee.webp` |
| 22 | `UWORLD_15020` | GI & Nutrition | 1474 | `[378, 189, 900, 598]` | `UWORLD_15020-5bf5f4477e35d19a.webp` |
| 23 | `UWORLD_319` | GI & Nutrition | 424 | `[425, 110, 841, 558]` | `UWORLD_319-50b7a0cfd11a2072.webp` |
| 24 | `UWORLD_327` | GI & Nutrition | 1503 | `[377, 139, 898, 596]` | `UWORLD_327-7b820b3829fdf8ca.webp` |
| 25 | `UWORLD_327` | GI & Nutrition | 1504 | `[379, 121, 904, 597]` | `UWORLD_327-1b6495e556eff78b.webp` |
| 26 | `UWORLD_54` | GI & Nutrition | 1780 | `[418, 156, 859, 598]` | `UWORLD_54-623b104639c1dead.webp` |
| 27 | `UWORLD_54` | GI & Nutrition | 1781 | `[371, 149, 905, 598]` | `UWORLD_54-3417a712a814f1de.webp` |
| 28 | `UWORLD_69` | GI & Nutrition | 633 | `[377, 227, 901, 598]` | `UWORLD_69-f80a137690e9323b.webp` |
| 29 | `UWORLD_87` | GI & Nutrition | 616 | `[377, 196, 901, 598]` | `UWORLD_87-4cb0806eeff98d28.webp` |
| 30 | `UWORLD_20767` | Immunology | 49 | `[425, 107, 841, 558]` | `UWORLD_20767-b583da6a1b8bb1f2.webp` |
| 31 | `UWORLD_1611` | Pathology | 173 | `[394, 102, 885, 557]` | `UWORLD_1611-2edca74ceab2803c.webp` |
| 32 | `UWORLD_196` | Pulmonary | 492 | `[455, 110, 822, 347]` | `UWORLD_196-6fb2e275bbc36e4d.webp` |
| 33 | `UWORLD_1980` | Pulmonary | 1270 | `[297, 108, 981, 330]` | `UWORLD_1980-4252bdd6f2ff9d6e.webp` |
| 34 | `UWORLD_844` | Pulmonary | 499 | `[411, 118, 849, 598]` | `UWORLD_844-d2b6852faa525ab2.webp` |
| 35 | `UWORLD_844` | Pulmonary | 500 | `[420, 129, 841, 598]` | `UWORLD_844-685abc57bda5dc45.webp` |

Ledger: `g3-chrome-recrop-repair.json`.
