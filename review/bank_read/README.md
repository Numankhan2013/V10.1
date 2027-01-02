# Second-year fact read (Pharmacology, Pathology, Microbiology)

Goal: find every statement that would teach an MBBS learner something false.
The same read of the first-year questions corrected 650 of 3,542 and changed 14 wrong keys.
34 packs, 8,732 questions. **Open: all.** A pack is every `packs/pNN_*.md` file of its number.

| Agent | Packs, in this order |
|---|---|
| 1 | 01-07 (Pharmacology), then 22-26 (Pathology, Marrow) |
| 2 | 08-15 (Pathology), then 27-31 (Pharmacology, Marrow) |
| 3 | 16-21 (Microbiology), then 32-34 (Microbiology, Marrow) |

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

## Do not
- push to `main` or to any branch but `antigravity/bank-read`
- edit any question, app or test file, start a build, or open a pull request

Claude judges every finding, applies the good ones and runs the build.
