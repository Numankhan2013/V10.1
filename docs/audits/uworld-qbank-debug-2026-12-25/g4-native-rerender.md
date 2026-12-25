# G4 native 2× re-render — 2026-12-25

Replaced every shipped Real-ESRGAN crop with a native PDF raster at scale 2.0
(144 dpi), saved as WebP quality 92. Reviewed boxes, `normalized.jsonl`, and
`source_record_sha256` stayed unchanged. `app/src/main/modules/*` and
`app/src/main/assets/app.css` were not edited.

`tools/uworld_auto/rerender.py --only-upscaled --scale 2.0 --quality 92` now
skips figures listed in `data/uworld/excluded_ui_figures.json`. Those 149 crops
stay byte-identical so the exclusion ledger hashes still match. They are dropped
before shipping.

| Collection | Native re-renders |
|---|---:|
| cardiovascular_system | 564 |
| dermatology | 51 |
| endocrine_diabetes_metabolism | 259 |
| ent | 37 |
| ethics_legal_professional | 33 |
| gastrointestinal_nutrition | 238 |
| general_pharmacology | 39 |
| immunology | 118 |
| microbiology | 135 |
| pathology_general_principles | 18 |
| pregnancy_childbirth_puerperium | 71 |
| psychiatric_behavioral_substance_use | 77 |
| pulmonary_critical_care | 283 |
| renal_urinary_electrolytes | 204 |
| rheumatology_orthopedics_sports | 244 |
| **Total shipped** | **2371** |

After the pass, shipped figures have zero `WxH->W2xH2` Real-ESRGAN labels.
`photo-kept` and `kept-original` crops were left as they were. 158 unreferenced
Real-ESRGAN files remain on disk and in `upscaled.json`; packaging copies only
reviewed assets, so those orphans do not ship.

Before/after contact sheets for 30 sample crops are in `g4-before-after/`.
Null `answered_correctly_percent` values, the `UWORLD_8610` opening fragment,
and the `UWORLD_18803` OCR spacing notes were left untouched.
