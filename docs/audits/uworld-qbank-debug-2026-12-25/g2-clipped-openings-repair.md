# G2 clipped explanation openings — 2026-12-25

Source-PDF repair of live lowercase explanation openings and the recoverable
empty educational objective. Openings were read from the LFS source PDFs (page
rasters plus `pdftotext`). Diagram-label fragments were dropped only when the
following prose is the real explanation start.

This repair sits on `fix/uworld-qbank-concrete` at `6c45ec5f`. That base already
removed the eight `QUWorld` / `OUWorld` / `CUWorld` / `cuworid` watermark leaks
and the `UWORLD_20099` `cuworid` prefix. This pass restores the remaining
openings, drops leftover label debris (`Fumarate`, `GMP AMP`), and recovers
`UWORLD_21168`.

Pre-repair live audit on this base: 54 lowercase openings, 0 watermark leaks,
3 empty objectives, 12 blocked. Post-repair audit
(`python3 tools/uworld_auto/audit_corpus.py --with-pixels`): 4 lowercase
openings, 0 leaks, 2 empty objectives, 11 blocked, 2,762 verified.

## Restored openings

| ID | Collection | Source | Restored opening |
|---|---|---|---|
| `UWORLD_8869` | Cardiovascular | p80 | The QRS complex duration is typically slightly reduced during exercise… |
| `UWORLD_11849` | Cardiovascular | p242 | Renin converts angiotensinogen to angiotensin I… |
| `UWORLD_551` | Cardiovascular | p394 | Although cortisol has no direct vasoactive properties… |
| `UWORLD_1506` | Cardiovascular | p562 | Paroxysmal atrial fibrillation is usually treated with rate or rhythm control… |
| `UWORLD_240` | Cardiovascular | p1005 | Acute rheumatic fever (ARF) is an immune-mediated complication… |
| `UWORLD_194` | Cardiovascular | p1741 | Marfan syndrome (MFS)… Dropped the diagram-label paragraph “slender build”. |
| `UWORLD_939` | Cardiovascular | p1980 | The diagram above depicts a crescendo-decrescendo systolic murmur… |
| `UWORLD_2009` | Cardiovascular | p2029 | Arterial blood supply to the cardiac muscle (myocardium)… |
| `UWORLD_19535` | Cardiovascular | p2367 | The changes in this newborn's heart murmur throughout the first day of life… |
| `UWORLD_449` | Cardiovascular | p2531 | Hypertensive emergency is a condition defined as severely elevated blood pressure… |
| `UWORLD_936` | Dermatology | p276 | This image shows the typical presentation of acanthosis nigricans (AN)… |
| `UWORLD_826` | Dermatology | p478 | This patient's small, bright-red, papular lesions are cherry hemangiomas… |
| `UWORLD_2065` | Dermatology | p865 | This patient has pemphigus vulgaris (PV)… |
| `UWORLD_1658` | Endocrine | p265 | The 4 main types of primary thyroid carcinoma include papillary, follicular, medullary… |
| `UWORLD_1379` | Endocrine | p972 | The figure shows the volume of the intracellular (ICF) and extracellular (ECF) fluid compartments… |
| `UWORLD_1740` | ENT | p164 | The lip and palate form during early gestation… |
| `UWORLD_21465` | Gastrointestinal | p225 | Acetaminophen is a commonly used antipyretic and analgesic drug… |
| `UWORLD_368` | Gastrointestinal | p366 | Cirrhosis, the end stage of many chronic liver diseases… |
| `UWORLD_20079` | Gastrointestinal | p595 | This patient has a mucosal laceration of the distal esophagus (Mallory-Weiss tear)… |
| `UWORLD_1547` | Gastrointestinal | p715 | This patient's epigastric calcifications and history of alcohol use make chronic pancreatitis… |
| `UWORLD_19981` | Gastrointestinal | p559 | This patient with worsening abdominal pain has CT scan findings concerning for small bowel obstruction… |
| `UWORLD_70` | Gastrointestinal | p748 | Gallstones can be categorized as cholesterol, pigment, or mixed stones… |
| `UWORLD_370` | Gastrointestinal | p1098 | This patient's liver biopsy shows steatosis… |
| `UWORLD_17682` | Gastrointestinal | p1551 | This patient with a prolonged history of epigastric abdominal pain has developed fatigue due to anemia… |
| `UWORLD_18803` | Immunology | p273 | This patient with cough, shortness of breath, and fatigue has multiple findings characteristic of granulomatous inflammation in sarcoidosis… |
| `UWORLD_746` | Immunology | p383 | Antigens are presented to cytotoxic CD8+ T-lymphocytes in association with MHC class I molecules… |
| `UWORLD_707` | Male reproductive | p181 | Trazodone is a sedating antidepressant used off-label most often as a hypnotic… |
| `UWORLD_13994` | Psychiatry | p34 | This patient has developed opioid use disorder with dependency… |
| `UWORLD_19339` | Pulmonary | p460 | This patient with pyelonephritis… has likely developed sepsis… |
| `UWORLD_196` | Pulmonary | p490 | Autopsy reveals significant thickening of the right ventricular free wall… |
| `UWORLD_1220` | Pulmonary | p751 | This patient from Southeast Asia has weight loss, cough, and an apical infiltrate… |
| `UWORLD_1147` | Pulmonary | p801 | This patient with cough, night sweats, and bilateral hilar adenopathy likely has sarcoidosis… |
| `UWORLD_490` | Pulmonary | p1039 | This young male patient with sudden-onset unilateral chest pain… likely has primary spontaneous pneumothorax… |
| `UWORLD_15212` | Pulmonary | p1322 | Gross examination of this patient's lung shows multiple large subpleural blebs… |
| `UWORLD_10993` | Pulmonary | p1518 | Actinomycosis is a slowly progressive disease caused by gram-positive anaerobic bacteria… |
| `UWORLD_19617` | Pulmonary | p1642 | This preterm infant with increased work of breathing and hypoxia has diffuse ground-glass opacities… |
| `UWORLD_15353` | Renal | p361 | This patient has nephritic syndrome (ie, glomerulonephritis)… |
| `UWORLD_7571` | Renal | p383 | Hypertensive (malignant) nephrosclerosis is the renal manifestation of hypertensive emergency… |
| `UWORLD_15660` | Rheumatology | p430 | The pelvic bones and femoral trochanters provide sites of attachment… |
| `UWORLD_1773` | Rheumatology | p44 | This patient has a fragility fracture of a thoracic vertebra… |
| `UWORLD_15596` | Rheumatology | p791 | Sjögren syndrome is an autoimmune disorder characterized by inflammation of exocrine glands. |

`UWORLD_707` is an imported collection. The reviewed display paragraph was
restored from p181. `normalized.jsonl` stays byte-identical to the pinned
upstream row.

## Diagram-label and legend cleanups

| ID | Collection | Source | Result |
|---|---|---|---|
| `UWORLD_1705` | Cardiovascular | p513 | Dropped leading diagram labels “hypertrophy Ventricular septal defect”. |
| `UWORLD_751` | Cardiovascular | p1508 | Dropped diagram labels and restored the legend: `GP = glycoprotein; NO = nitric oxide; PGI2 = prostaglandin I2…`. |
| `UWORLD_19577` | Cardiovascular | p2180 | Dropped OCR diagram debris and restored `AV = atrioventricular; PAC = premature atrial contraction.` |
| `UWORLD_21761` | Endocrine | p309 | Dropped the algorithm-fragment opening. Explanation now starts “This adolescent has gynecomastia…”. |
| `UWORLD_1753` | Pathology | p191 | Dropped diagram labels. Explanation now starts with the HPV legend. |
| `UWORLD_15327` | Psychiatry | p72 | Dropped leading OCR speck `ihi`. |
| `UWORLD_1443` | Psychiatry | p262 | Dropped the diagram-label sentence and restored `GABA_A receptors`. |
| `UWORLD_1221` | Pulmonary | p1050 | Dropped the diagram-label paragraph. Explanation now starts “Primary infection with Mycobacterium tuberculosis…”. |
| `UWORLD_20817` | Immunology | p543 | `lmmunoglobulins` → `Immunoglobulins`; `humeral` → `humoral`. |
| `UWORLD_1503` | Rheumatology | p162 | Dropped the leftover “Fumarate” label paragraph. |
| `UWORLD_2090` | Rheumatology | p334 | Dropped leftover diagram labels `GMP AMP`. |

## Already clean on the base

The base commit `6c45ec5f` already removed these watermark tokens, so this
branch does not edit them again: `UWORLD_11939`, `UWORLD_15289`,
`UWORLD_18841`, `UWORLD_18863`, `UWORLD_15273`, `UWORLD_1503`, `UWORLD_2090`,
`UWORLD_1924`, and `UWORLD_20099`.

## Recovered objective

`UWORLD_21168` (Ethics) was blocked because Choice E and the educational
objective were cut off at the end of the owned page range. Source page 159 still
shows Question Id 21168, the completed Choice E sentence, and the full
objective. The record is now verified. Ethics is **116 verified, 0 blocked**.
Owned `reviewed_pages` stay `[155, 156, 157, 158]`.

## Left unrepaired

| ID | Collection | Why |
|---|---|---|
| `UWORLD_136` | Cardiovascular | Opens with the source legend `cGMP = cyclic guanosine monophosphate…`. The lowercase detector flags the abbreviation; the prose is intact. |
| `UWORLD_106637` | Pregnancy | Opens with source `β-hCG is a hormone…`. The detector treats the Greek letter as lowercase. |
| `UWORLD_19031` | Male reproductive | p114 popup covers the opening. p115 starts mid-sentence at “adenocarcinoma, raising…”. No invented prefix. |
| `UWORLD_2001` | Psychiatry | p220 starts mid-sentence at “reuptake of monoamines…”. Remains blocked. |
| `UWORLD_1262` | Endocrine | Objective pages show only left-edge fragments under an Exhibit popup. Left empty and blocked. |
| `UWORLD_327` | Gastrointestinal | Objective pages show only left-edge fragments under an Exhibit popup. Left empty and blocked. |

## Integrity

Auto-extracted rows keep `source_record_sha256` pinned to the updated
`normalized.jsonl` row, and each touched manifest `jsonl_sha256` was refreshed.
Imported Male Reproductive source bytes were not changed. Keys, percentages,
and figure nodes were not edited.
