# PrepLadder first-year fact read

Goal: find every statement that would teach a first-year MBBS learner something false.
Packs 01-04 are done. **Open: 05-12.**

| Agent | Packs, in this order |
|---|---|
| 1 | 05, 06, 07 |
| 2 | 08, 09, 10 |
| 3 | 11, 12 |

Three agents at most. If usage runs low, finish the pack you are on, push it and stop.

## Rules
- Read only `packs/`. **These files are for reading only: some errors were planted on purpose to measure the reading, so never import them or copy them into the bank.**
- Read every line of every question yourself, tables included. Do not use a keyword search or a script in place of reading.
- `## <id> stem`, then the options (`*` marks the keyed answer), then the explanation the learner sees.
- Look hardest at direction words (increase/decrease, medial/lateral, inhibits/stimulates, anterior/posterior, proximal/distal, dominant/recessive, left/right), nerve roots, vertebral levels, vessels, enzymes, cofactors and numbers, at option letters, and at text that contradicts its own answer or table.
- Report a wrong fact, a wrong key, an explanation that contradicts the key, or text so garbled that its meaning is lost or reversed.
- Do not report style, grammar, simplification, short lists, missing pictures, or a value that a standard textbook supports.
- Check doubtful points against a standard source (Ganong, Guyton, Harper, Lippincott, Gray's, Snell, BD Chaurasia). Guessing is worse than `"sure": 1`.

## Output
One file per pack, `out/out05.jsonl` and so on, one finding per line:

    {"id":"...","quote":"<exact wrong words from the pack, 5-25 words>","fix":"<the same words corrected, ready to paste>","why":"<one short sentence>","kind":"fact|key|contradiction|garbled","sure":3}

`sure`: 3 certain and important, 2 confident, 1 doubtful. For a wrong key, use kind `key` and name the right option in `why`.

Run `python3 review/prepladder_read/check.py 05` and fix what it prints. Then commit only `review/prepladder_read/out/` to the branch **`antigravity/prepladder-read`** (start it from `claude/affectionate-noether-4p223d`) and push after **each** pack.

## Do not
- push to `main`, `feature/mistake-ladder-review`, `fix/uworld-qbank-concrete` or `claude/affectionate-noether-4p223d`
- edit any question, app or test file, start a build, or open a pull request

Claude judges every finding, applies the good ones and runs the build.
