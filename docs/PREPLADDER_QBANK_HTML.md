# PrepLadder QBank web export (Version XI)

The owner's export holds three HTML files per run: the regular **QBank**, the **Elite QBank** and the **PYQ** collection. `tools/prepladder_qbank_import.py` reads all three; `tools/prepladder_qbank_bank.py` builds the app banks; `tools/test_prepladder_qbank_bank.py` and `tools/verify_prepladder_qbank_browser.py` check them.

## What the three files contain

- **Elite** is the main, revised bank: most questions, newest wording.
- **QBank** overlaps Elite heavily; its unique questions are kept, repeats are dropped.
- **PYQ** questions mostly already sit in Elite/QBank; only PYQ-only questions are added.

## Merge rules

1. Questions are matched on normalised stem + options. Elite wins a match; a QBank stem that Elite revised counts as the same question (`eliteRevisedStem`).
2. PYQ-only and QBank-only questions are added to the lesson the source puts them in.
3. For the six subjects already in the app (Anatomy, Physiology, Biochemistry, Microbiology, Pathology, Pharmacology), only questions not already in the PDF bank are added (`merged_record`), into the matching existing lesson.
4. Lessons follow the official app's index (`data/Prepladder/qbank/indexes.json`), in its order, with its British spellings.
5. Where the Elite export lost something the QBank copy of the same question still has, the QBank part is used (`mended`): a cut-down explanation (`eliteExplanationShort`, 763), missing stem figures (`eliteStemFiguresLost`, 164) and run-together options (`eliteOptionsGarbled`, 6).

## Counts

| | Questions |
|---|---|
| 13 new subjects (Third and Final Prof) | 15,159 |
| Added to the six existing banks | 2,114 (Anatomy 286, Physiology 288, Biochemistry 200, Microbiology 356, Pathology 480, Pharmacology 504) |
| Held out: blank option text in the export | 26 (`held_blank_options.json`) |

Per-subject numbers are pinned in `data/Prepladder/qbank/expected.json`.

## Figures

- 14,015 figures (13,543 different ones) at original quality. Since 2027-01-02 the web app loads **our own lossless copies** from the private R2 bucket `nk-qbank-figure-copies` through the site's Worker (`/figures/<name>`, Pages binding `FIGURES`). If a copy does not load, the app uses PrepLadder's link, and the Android shell always does.
- `tools/prepladder_figure_copies.py` makes, uploads and checks the copies; `figure_copies.json` lists them with size and checksums. Every WebP was compared with its original pixel by pixel.
- The service worker leaves these figures to the browser's own cache: about 9 GB kept by the app could push its saved progress out of an iPad's storage.
- Every figure is probed once (type, width, height, bytes; `figures.json`) so the app reserves its space and nothing jumps.
- Figures over 8 MB (large animated GIFs) show a "Tap to load · N MB" card instead of downloading on their own.
- **Placement.** The export moved every explanation figure to the very end (after the references) and left an empty `<figure>` with `{{caption_text}}`, or an empty paragraph, where it was. The importer marks those spots (`mark_figure_spots`) and the bank turns them into figure blocks, so each figure shows where the author put it (9,092 of 10,426 PrepLadder explanation figures, 87%; the rest, whose spot the export lost, sit just above the references). A figure lifted out of a table cell follows its table and the emptied cell reads "Figure below"; a few figures the export left in place as broken `<img>` text are recovered too. A handful of typed LaTeX spans ($2 \text{ Hz}$, \times) read as plain text.
- The audio-explanation block, the caption template and "Explanation:" / answer lines are removed; "Reference(s):" become the app's references block.
- Ten URLs the server answers empty (HTTP 416) are dropped; SVG URLs are PrepLadder interface icons and are skipped.

## Known source gaps

- Anaesthesia Emergency Medicine: 1 unique PYQ after dedup (6 shown in the official app).
- Medicine Miscellaneous Topics: 22 vs 23.
- Forensic Medicine: Torture Types and Entomology have no QBank tests in the export.
- O&G: "RIS" has no topic in the index.
- Source errors are corrected, never left: wrong option letters in explanations (156 questions), false statements and explanations written against other options (17), and 2 wrong keys (microbiology-q887239 → transduction, prepladder-radiology-q885220 → pneumomediastinum). Each fix is one reviewed entry in `data/source_corrections.json`, applied by `tools/source_corrections.py` during `build_app_data.py` (a stale entry fails the build); the same pass mends bold opened mid-word ("p**ale" → "**pale"). Test `tools/test_source_corrections.py`.
- Repeated "Previous Year Questions" lessons within one section are numbered ", Part 1", ", Part 2" at build time (`build_app_data.titled`), which also writes roman numerals as "Part II".
- Duplicates: about 120 questions repeat within their subject with different wording kept by both exports; 19 supplement questions repeat a PDF-bank question in different words. Not removed.
