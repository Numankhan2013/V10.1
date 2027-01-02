#!/usr/bin/env python3
"""Turn judged findings into data/fact_corrections.json.

  apply.py <bank.json> <ledger out> out/final05.jsonl ...

bank.json is the finished bank without this ledger. Every "apply" line must lie inside one
paragraph, bullet or cell; bold in the unchanged words is kept. Lines that do not land are printed."""
import copy, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from source_corrections import _fields, correct_question  # noqa: E402


def plain(raw):
    """The text without bold marks, and where each of its characters stands in raw."""
    at = [i for i in range(len(raw)) if raw[i:i + 2] not in ("**", "__") and not (i and raw[i - 1:i + 1] in ("**", "__"))]
    return "".join(raw[i] for i in at), at


def edit(raw, find, replace):
    text, at = plain(raw)
    start = text.find(find)
    if start < 0:
        return None
    a, b = at[start], at[start + len(find) - 1] + 1
    old, new = re.findall(r"\s+|\S+", find), re.findall(r"\s+|\S+", replace)
    i = 0
    while i < min(len(old), len(new)) and old[i] == new[i]:
        i += 1
    j = 0
    while j < min(len(old), len(new)) - i and old[-1 - j] == new[-1 - j]:
        j += 1
    head, tail = sum(map(len, old[:i])), sum(map(len, old[len(old) - j:])) if j else 0
    p = at[start + head] if head < len(find) else b
    q = at[start + len(find) - tail - 1] + 1 if len(find) - tail - 1 >= head else p
    core = "".join(new[i:len(new) - j])
    gone = raw[p:q]
    if gone.count("**") % 2:  # bold opens or closes inside the changed words: keep the mark
        core = "**" + core if raw.count("**", 0, p) % 2 == 0 else core + "**"
    return raw[a:b], raw[a:p] + core + raw[q:b]


def main():
    bank = {q["id"]: q for q in json.loads(Path(sys.argv[1]).read_text())}
    ledger, bad, work = {}, 0, {}
    for name in sys.argv[3:]:
        for n, line in enumerate(filter(str.strip, Path(name).read_text(encoding="utf-8").splitlines()), 1):
            f = json.loads(line)
            if f["verdict"] != "apply":
                continue
            q = work.setdefault(f["id"], copy.deepcopy(bank[f["id"]]))
            made = next(filter(None, (edit(node[key], f["find"], f["replace"]) for node, key, shown in _fields(q) if shown)), None)
            if not made or made[0] == made[1]:
                bad += 1
                print(f"{Path(name).name}:{n} {f['id']}: {'not found' if not made else 'no change'}: {f['find'][:90]!r}")
                continue
            one = {"find": made[0], "replace": made[1]}
            correct_question(q, {"edits": [one]})
            entry = ledger.setdefault(f["id"], {"id": f["id"], "reason": "", "edits": []})
            entry["reason"] = f"{entry['reason']} {f['why']}".strip()
            entry["edits"].append(one)
    Path(sys.argv[2]).write_text("[\n" + ",\n".join(json.dumps(e, ensure_ascii=False) for e in ledger.values()) + "\n]\n", encoding="utf-8")
    print(f"questions={len(ledger)} edits={sum(len(e['edits']) for e in ledger.values())} not_landed={bad}")


if __name__ == "__main__":
    main()
