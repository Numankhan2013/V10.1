# Fact read of the question bank

Goal: find every statement that would teach an MBBS learner something false.
The same read of the first-year questions corrected 650 of 3,542 and changed 14 wrong keys.
In the first seven packs about one question in four had a real error, so the clinical subjects are read too.

Three parts, in this order. Finish one before starting the next:

1. **Read** the second-year packs 01-34 (8,732 questions).
2. **Cross-check** their findings (see "Cross-check" below).
3. **Read, then cross-check** the clinical packs 35-136 (25,372 questions), block by block.

A pack is every `packs/pNN_*.md` file of its number.

| Agent | Packs, in this order |
|---|---|
| 1 | 01-07 (Pharmacology), then 22-26 (Pathology, Marrow) |
| 2 | 08-15 (Pathology), then 27-31 (Pharmacology, Marrow) |
| 3 | 16-21 (Microbiology), then 32-34 (Microbiology, Marrow) |

| Clinical block | Agent 1 | Agent 2 | Agent 3 |
|---|---|---|---|
| A | 35-37, 52-53 (Forensic Medicine), 45-47, 59-60 (ENT) | 38-44, 54-58 (Community Medicine) | 48-51, 61-63 (Ophthalmology) |
| B | 64-74, 95-101 (Medicine) | 75-83, 102-106 (Surgery) | 84-94, 107-113 (Obstetrics, Paediatrics) |
| C | 114-118, 128-130 (Radiology, Anaesthesia) | 119-121, 131-132 (Orthopaedics) | 122-127, 133-136 (Psychiatry, Dermatology) |

Three agents at most. If usage runs low, finish the pack you are on, push it and stop.
To see what is done, list `out/` on `antigravity/bank-read`.

## Rules
- Read only `packs/`. **Some errors were planted on purpose to measure the reading: never import these files or copy them into the bank, and do not compare them with the bank.**
- Read every line of every question yourself, tables included. Do not use a keyword search or a script in place of reading.
- `## <id> stem`, then the options (`*` marks the keyed answer), then the explanation the learner sees.
- First answer the question yourself, then look at the key.
- Look hardest at direction words (increase/decrease, inhibits/activates, agonist/antagonist, sensitive/resistant, dominant/recessive, gram-positive/negative), drug classes, mechanisms, antidotes, contraindications, pregnancy safety, receptors, CD markers, translocations and genes, stains and media, toxins, vectors, hosts, incubation periods and numbers, at option letters, and at text that contradicts its own answer or table.
- Report a wrong fact, a wrong key, an explanation that contradicts the key, or text so garbled that its meaning is lost or reversed.
- Report a treatment that current guidelines have dropped only if a learner would answer a current exam wrongly because of it.
- Do not report style, grammar, simplification, short lists, missing pictures, or a value that a standard textbook supports.
- Check doubtful points against a standard source (Katzung, Goodman & Gilman, KD Tripathi, Robbins, Jawetz, Ananthanarayan, Harrison, CDC, WHO). Guessing is worse than `"sure": 1`.

## Output
One file per pack, `review/bank_read/out/out05.jsonl` and so on, one finding per line:

    {"id":"...","quote":"<exact wrong words from the pack, 5-25 words>","fix":"<the same words corrected, ready to paste>","why":"<one short sentence>","kind":"fact|key|contradiction|garbled","sure":3}

`sure`: 3 certain and important, 2 confident, 1 doubtful. For a wrong key, use kind `key` and name the right option in `why`.

Run `python3 review/bank_read/check.py 05` and fix what it prints. Then commit only `review/bank_read/out/` to the branch **`antigravity/bank-read`** (start it from `claude/eager-feynman-ibjuio`) and push after **each** pack.

## Cross-check
Each agent takes the findings of the **next** agent (1 checks 2, 2 checks 3, 3 checks 1), pack by pack, and writes `out/final05.jsonl` from `out/out05.jsonl`. Look each claim up again as if it were wrong; a good correction survives that. Every finding gets one line, or several when it touches several places:

    {"id":"...","find":"<exact text>","replace":"<the corrected text>","why":"<one short sentence>","verdict":"apply|drop|ask"}

- `find` lies inside **one** paragraph, bullet or table cell and is copied exactly. Cells are separated by ` | ` or by two spaces. Never cross a line break or a cell; write one line per cell instead.
- `replace` is the sentence the learner will read, in the style of the text around it. No notes to an editor, no "(not X)", no "check the graph", no law or guideline numbers unless they are the point.
- After the change the explanation must still lead to the keyed answer and use the right option letters. If it cannot, use `ask`.
- A wrong **key**, a wrong **stem** or a wrong **option** is always `ask`: say in `why` which answer is right, which textbook says so, and what an Indian PG exam would expect.
- `drop` what is disputed between standard textbooks, merely simplified, or outdated only in one country.
- When the same wrong sentence stands in other questions of the packs, add a line for each. You may search for that.
- A symbol lost in extraction (for example `→ 1 receptor` for β1, or `→ LDL` for ↓ LDL) is always worth a line.

Check with `python3 review/bank_read/check.py final 05`, then push as before.

## Do not
- push to `main` or to any branch but `antigravity/bank-read`
- edit any question, app or test file, start a build, or open a pull request

Claude judges every finding, applies the good ones and runs the build.
