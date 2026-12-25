# UWorld QBank debug report — 2026-12-25

Status: **report only. No product, data, or pipeline change is included.**
This file is the review packet for the parent agent. Implementation waits for an
explicit go-ahead.

Debug base: `main` at `b8ffc03c48df4396fee03273572277b1bbbd05c6`.
Learner screenshots came from preview `https://a492d958.nk-qbank.pages.dev`.
The defects below are in the shipped UWorld corpus and extractor, so they are
not limited to that preview.

## Verdict on the screenshot question

The question is **not right as shipped**.

| Field | Value |
| --- | --- |
| ID | `UWORLD_12299` |
| Collection | Immunology, block 2, item 28 |
| Source PDF | `data/uworld/Source_pdfs/immunology/Immunology - 2 blocks.pdf` |
| Source pages | 365–370 |
| Correct choice | A, matches source |
| Choice percentages | 55 / 32 / 8 / 3, matches source |
| Extractor QA | `verified`, issues `[]` |

The stem, choices, key, and percentages match the source PDF. The stem graph
and the opening explanation line do not.

The medical item itself is sound. Choice A is correct because antigen Y shares
no epitopes with antigen X, so unlabeled Y cannot displace radiolabeled X and
measured radioactivity stays constant.

## What the source shows

Evidence images in this folder:

- `source-page-365-unanswered.png` — unanswered UWorld view
- `source-stem-graph.png` — source stem graph, including the flat result line
- `shipped-stem-graph.png` — shipped stem crop, axes only
- `shipped-explanation-declining-graph.png` — Choice B declining graph, correctly an explanation figure
- `source-explanation-opening.png` — source explanation starts with a full first sentence

Source pages:

1. **365 unanswered.** Stem plus a **flat horizontal line**. Radioactivity does
   not change as Y antigen is added. That line is the result the question asks
   the learner to interpret.
2. **366 answered.** Same graph, key A, 55%.
3. **367 / 369 / 370 exhibits.** “No shared epitopes”, “Identical epitopes”,
   and the declining Choice B graph.
4. **368 explanation.** Starts with “A radioimmunoassay is a laboratory
   technique that uses specific antibodies and a known quantity of radiolabeled
   antigen…”.

## What the app shows

- Stem crop `UWORLD_12299-922df63e3526507d.webp` keeps the axes and **drops the
  flat line**. The learner sees an empty graph.
- The two epitope diagrams and the declining graph belong in the explanation.
  The source puts them there too.
- On `main`, explanation nodes are stored and rendered as figures first, then
  prose. The source interleaves figures with the explanation.
- Shipped explanation prose starts mid-sentence: “antigen to determine the
  amount of antigen present…”.
- The phone screenshots also show the last explanation lines sitting under the
  Next bar. That is a separate layout clip.

Reviewed record: `data/uworld/prepared/immunology/reviewed/batch-03.json`.
Stem figure: page 365, bbox `[216, 265, 544, 481]`.

## How UWorld images are developed

UWorld collections are screenshot PDFs of the original viewer. Each question is
a run of unanswered, answered, scrolled explanation, and Exhibit Display pages.

Pipeline:

1. `tools/uworld_auto/extract.py` groups pages by question ID.
2. `tools/uworld_auto/regions.py` finds ink blobs on question views and
   full-size exhibit popups.
3. Figures before the answer go to the stem. Figures after the answer go to
   the explanation.
4. `tools/uworld_auto/package.py` crops those page/bbox pairs from the PDF into
   WebP files under `data/uworld/prepared/<slug>/figures/`.
5. `tools/uworld_auto/upscale_figures.py` may Real-ESRGAN upscale line art.
   For this question the stem crop was upscaled `426x281 -> 639x422`. The
   missing line is already absent in the pre-upscale bbox, so upscaling is not
   the cause.
6. The app draws `question_blocks` under the stem and `explanation` nodes in
   stored order (`app/src/main/modules/uworld_biochemistry.js`).

Lane B on `feature/uworld-workspace-ui` already reorders some leading
explanation figures after prose. That branch is not on `main`, and it does not
repair the missing stem line or the clipped explanation opening.

## Root cause 1 — thin plot lines fall outside the crop

The source flat line sits at about **y = 259** on page 365. The detector box
starts at **y = 265**, so the result line is outside the crop.

`regions.images()` looks at 8-pixel cells and marks a cell hot only when ink,
colour, or mid-tone density crosses a high threshold (`ink > .55`). On the
72 dpi raster of page 365:

| Cell row | Max ink fraction | Cells above 0.55 |
| --- | --- | --- |
| 27, the flat line | 0.219 | 0 |
| 28 | 0.391 | 0 |
| 29, axes/labels | 0.766 | 1 |

A 1-pixel plot line never reaches 55% ink in an 8-pixel cell. The connected
component therefore starts at the axes and labels, and the crop keeps an empty
graph.

This is a detector bug, not a one-off bad crop of this question. Sparse graphs
are the high-risk class: flat lines, thin curves, and plots whose data sit
apart from the axis labels.

## Root cause 2 — missing Explanation heading clips the first prose line

Re-extracting `UWORLD_12299` reproduces the shipped text and records the note
`explanation heading not found`.

- Answered page 366 ends at Incorrect. The Explanation heading is off-screen.
- Scrolled page 368 has the prose, but OCR never produced a standalone
  `Explanation` heading.
- Fallback in `extract.py`: `expl_start = ans.status[0] + 45`.
- After alignment, page 368 offset is 640.
- First explanation line canvas y = **713.7**.
- Collect cutoff = **715.9**.
- The first line is discarded. The next line, “antigen to determine…”, is kept.

QA still marked the question `verified` because a missing heading is only a
note, and a non-empty leftover paragraph satisfies the empty-explanation check.

## Root cause 3 — explanation figures are stored before prose

`extract.py` writes:

```text
explanation = [explanation figures...] + [paragraphs...]
```

On `main`, `nkUworldNodes()` renders that order. The learner therefore sees
the explanation exhibits before the sentence that introduces them. The source
page 368 shows prose first, with figures opened as exhibits from that prose.

## Corpus signals from the first pass

Scanned 2,968 reviewed questions across 21 collections.

| Signal | Count | How to treat it |
| --- | --- | --- |
| Explanations starting lowercase | 56 | Likely clipped openings, same class as 12299. Confirm against source before rewriting. |
| Explanations whose opening overlaps the educational objective | 67 | Some are real objective-like openings. Not automatic defects. |
| Questions with 6+ explanation figures | 142 | Already flagged on Lane B as possible figure bleed. Needs LFS PDF page audit. |
| Explicit “shown below” / graph / image cue with no stem figure | 19 | Some are tables stored as table nodes. Each needs a source check. |
| Exact duplicate figure bytes across question IDs | 304 hashes | Some shared exhibits, some likely repeats. Not yet classified. |
| Stem figures | 648 on 494 questions | Explanation figures: 5,349 on 2,306 questions. |

Low-ink graph detection is **not** a reliable defect list by itself. Several
legitimate sparse graphs, including the oxyhemoglobin curve, were flagged only
because they are mostly white. The 12299 stem crop was not even in the
strictest blank list, because the axes and labels still count as ink.

## Suggested fixes, awaiting go-ahead

Do these as separate narrow milestones. Do not merge to `main` or promote
production without explicit owner approval. PrepLadder and Marrow stay
untouched.

### Milestone 1 — keep plot lines inside graph crops

Files: `tools/uworld_auto/regions.py`, then re-crop affected figures.

Suggested change:

- After `images()` finds a graph-like blob, expand the box to include nearby
  sparse ink that belongs to the same plot: thin horizontal/vertical runs,
  curve pixels, and tick marks within a small margin of the axes.
- Do not lower the global ink threshold so far that prose or screenshot chrome
  becomes a figure.
- Add a regression that fails on the current 12299 crop: the stem figure must
  contain the flat result line, not only the axes.

Then re-crop from the source PDFs and visually check other sparse stem graphs.

### Milestone 2 — keep the first explanation line when the heading is missing

Files: `tools/uworld_auto/extract.py`, `tools/uworld_auto/fix_ocr_text.py` or
`reviewed/fixes.json` for already-shipped text.

Suggested change:

- If the Explanation heading is missing, start collection from the first
  explanation prose on the scrolled view, not from `status.top + 45`.
- Treat `explanation heading not found` plus a lowercase or mid-sentence
  opening as a QA issue, not a silent note.
- Recover clipped openings from source OCR where the dropped prefix is still
  on the owned pages. Do not invent prose.

Start with the 56 lowercase openings. Repair only those confirmed against the
source PDF.

### Milestone 3 — put explanation prose before trailing exhibits, in source order

Files: `tools/uworld_auto/extract.py`, and the UWorld renderer if stored order
still puts figures first.

Suggested change:

- Store explanation nodes in source reading order.
- If a figure’s source position cannot be recovered, keep the Lane B rule:
  prose first, then exhibits.
- Do not move a stem figure into the explanation, or an explanation figure
  into the stem, without a source-page check.

### Milestone 4 — corpus audit after the extractor fixes

- Re-run extraction on collections whose PDFs can be fetched.
- Classify the 142 high-figure questions against source pages.
- Classify the 19 “shown below” stems: missing figure, table, or false cue.
- Classify the 304 duplicate hashes: shared exhibit versus leaked repeat.
- Check phone explanation clearance above the Next bar.

### Out of scope until a later go-ahead

- Hand-editing one WebP for 12299 and leaving the detector unchanged.
- Rewriting UWorld explanations to match PrepLadder or Marrow style.
- Changing answer keys, percentages, or source PDF bytes.
- Merging Lane B workspace UI as part of this content repair.
- Production promotion.

## Verification required before any repair is called done

- Re-extract `UWORLD_12299` and confirm the stem crop contains the flat line
  and the explanation starts with “A radioimmunoassay is a laboratory
  technique…”.
- Confirm Choice A, percentages, and the three explanation figures are
  unchanged.
- Add extractor tests for the thin-line crop and the missing-heading cutoff.
- `python3 tools/verify_local.py` for source contracts.
- Full GitHub Actions PWA build before calling the candidate build-verified.
- Browser check of the repaired question on phone width.
- No physical-device claim unless the owner confirms it.

## Approval requested

Please approve or reject:

1. Milestone 1, graph-crop repair.
2. Milestone 2, clipped explanation openings.
3. Milestone 3, explanation figure order.
4. Milestone 4, corpus audit after those repairs.

No implementation starts until that go-ahead.
