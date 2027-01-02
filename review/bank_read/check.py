#!/usr/bin/env python3
"""Check before pushing: check.py 05 [06 ...] for findings, check.py final 05 [06 ...] for the cross-check."""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
final = sys.argv[1:2] == ["final"]
bad = 0
for n in sys.argv[1 + final:]:
    text = {}
    for f in sorted((HERE / "packs").glob(f"p{n}_*.md")):
        for block in re.split(r"(?m)^## ", f.read_text(encoding="utf-8"))[1:]:
            text[block.split(" ", 1)[0]] = block
    name = f"{'final' if final else 'out'}{n}.jsonl"
    lines = [x for x in (HERE / "out" / name).read_text(encoding="utf-8").splitlines() if x.strip()]
    seen = set()
    for i, line in enumerate(lines, 1):
        try:
            f = json.loads(line)
            if final:
                assert set(f) == {"id", "find", "replace", "why", "verdict"}, "wrong keys"
                assert f["verdict"] in ("apply", "drop", "ask"), "verdict"
                seen.add(f["id"])
                if f["verdict"] == "apply":
                    everywhere = text.get(f["id"]) or next(b for p in (HERE / "packs").glob("*.md") for b in re.split(r"(?m)^## ", p.read_text(encoding="utf-8")) if b.startswith(f["id"] + " "))
                    body = everywhere.split("\n", 2)[2]
                    assert any(f["find"] in cell for row in body.split("\n") for cell in re.split(r" \| |  +", row)), "find is not inside one cell or paragraph of the explanation"
                    assert f["replace"].strip() and f["replace"] != f["find"], "replace is empty or unchanged"
            else:
                assert set(f) == {"id", "quote", "fix", "why", "kind", "sure"}, "wrong keys"
                assert f["kind"] in ("fact", "key", "contradiction", "garbled") and f["sure"] in (1, 2, 3), "kind or sure"
                assert f["quote"] in text[f["id"]], "quote is not an exact copy"
                assert f["fix"].strip() and f["fix"] != f["quote"], "fix is empty or unchanged"
        except Exception as e:
            bad += 1
            print(f"{name}:{i}: {type(e).__name__} {e}")
    if final and (HERE / "out" / f"out{n}.jsonl").exists():
        left = {json.loads(x)["id"] for x in (HERE / "out" / f"out{n}.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()} - seen
        if left:
            bad += 1
            print(f"{name}: no verdict for {sorted(left)}")
    print(f"pack {n}: {len(lines)} lines, {len(text)} questions")
sys.exit(bool(bad))
