#!/usr/bin/env python3
"""Check findings before pushing: python3 review/prepladder_read/check.py 05 [06 ...]"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
bad = 0
for n in sys.argv[1:]:
    text = {}
    for f in sorted((HERE / "packs").glob(f"p{n}_*.md")):
        for block in re.split(r"(?m)^## ", f.read_text(encoding="utf-8"))[1:]:
            text[block.split(" ", 1)[0]] = block
    lines = [x for x in (HERE / "out" / f"out{n}.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    for i, line in enumerate(lines, 1):
        try:
            f = json.loads(line)
            assert set(f) == {"id", "quote", "fix", "why", "kind", "sure"}, "wrong keys"
            assert f["kind"] in ("fact", "key", "contradiction", "garbled") and f["sure"] in (1, 2, 3), "kind or sure"
            assert f["quote"] in text[f["id"]], "quote is not an exact copy"
            assert f["fix"].strip() and f["fix"] != f["quote"], "fix is empty or unchanged"
        except Exception as e:
            bad += 1
            print(f"out{n}.jsonl:{i}: {type(e).__name__} {e}")
    print(f"pack {n}: {len(lines)} findings, {len(text)} questions")
sys.exit(bool(bad))
