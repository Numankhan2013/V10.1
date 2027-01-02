# Fact read of the question bank

Goal: find every statement that would teach an MBBS learner something false, and write the correction so that it can be applied as it stands.
About one question in four has a real error. Read for the student who will believe every line.

A pack is every `packs/pNN_*.md` file of its number. 01-34 second year, 35-136 clinical.
`out/outNN.jsonl` is an older first-pass reading (packs 01-04, 08-13, 16-19); `out/finalNN.jsonl` is the finished result of a pack.

## Reading a pack
- Read only the files of your pack, with the Read tool, one whole file at a time. Read every line of every question yourself, tables included. No keyword search and no script in place of reading.
- **Some errors were planted on purpose to measure the reading.** Do not look at the question bank, git history, other packs or any other file of the repository.
- `## <id> stem`, then the options (`*` marks the keyed answer), then the explanation the learner sees.
- First answer the question yourself, then look at the key.
- Look hardest at direction words (increase/decrease, inhibits/activates, agonist/antagonist, sensitive/resistant, dominant/recessive, gram-positive/negative), drug classes, mechanisms, antidotes, contraindications, pregnancy safety, receptors, CD markers, translocations and genes, stains and media, toxins, vectors, hosts, incubation periods and numbers, at option letters, and at text that contradicts its own answer or table.
- Report a wrong fact, a wrong key, an explanation that contradicts the key, or text so garbled that its meaning is lost or reversed. A symbol lost in extraction (`→ 1 receptor` for β1, `→ LDL` for ↓ LDL) counts.
- Report a treatment that guidelines have dropped only if a learner would answer a current Indian PG exam wrongly because of it.
- Do not report style, grammar, simplification, short lists, missing pictures, or anything a standard textbook supports (Katzung, Goodman & Gilman, KD Tripathi, Robbins, Jawetz, Ananthanarayan, Harrison, CDC, WHO).
- Before writing a finding, argue against it once. Keep it only if it survives. A wrong correction is worse than a missed error.

## Output
Append the findings of each file to `review/bank_read/out/finalNN.jsonl` **before** opening the next file. One line each:

    {"id":"...","find":"<exact text>","replace":"<the corrected text>","why":"<one short sentence>","verdict":"apply|ask"}

- `find` lies inside **one** paragraph, bullet or table cell of the explanation and is copied exactly, 3-30 words. Cells are separated by ` | ` or by two spaces. Never cross a line break or a cell; write one line per cell instead.
- `replace` is what the learner will read, in the style of the text around it. Change as few words as possible. No notes to an editor, no "(not X)", no "check the graph".
- After the change the explanation must still lead to the keyed answer and use the right option letters.
- A wrong **key**, **stem** or **option**, or anything a replacement inside the explanation cannot repair, is `ask`: put the wrong text in `find`, your proposal in `replace`, and say in `why` which answer is right and which textbook says so.
- `drop` is only for the cross-check of an older reading: every finding of `outNN.jsonl` gets at least one line.

Finish with `python3 review/bank_read/check.py final NN` and fix what it prints. Change no other file and do not commit.

## Cross-check of an older reading
The worksheet gives, for each question, the stem, options, the explanation (`- ` paragraph or bullet, `= ` table cell) and the older reader's findings. Nothing in it is planted.
Judge each finding as if it were wrong: most are right, some are not. Write `finalNN.jsonl` in the format above, at least one line per finding:
- `apply` with your own minimal wording. The proposals are often too long, hedge, or carry notes to an editor: rewrite them. `find` must lie inside one `- ` or `= ` item.
- `ask` as above. `drop` when textbooks disagree, or it is mere simplification; `find` is then the quote and `replace` is empty.
Also fix any other clear error you notice in the same question. Do not run check.py; run `python3 review/bank_read/apply.py /tmp/claude-0/s/676930961063/scratchpad/run/bank.json /dev/null <your final file>` and repair every line it prints.

## Status
Second year: read by Sonnet, medium effort (12 of 12 planted errors caught; Haiku caught 1 of 7 and is not used).
