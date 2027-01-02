#!/usr/bin/env python3
"""Turn judged findings into data/fact_corrections.json.

  apply.py <bank.json> <ledger out> out/final05.jsonl ...

bank.json is the finished bank without this ledger. Every "apply" line must lie inside one
paragraph, bullet or cell; bold in the unchanged words is kept. Lines that do not land are printed.

rulings.json holds Claude's own decisions: "lines" says per pack which "ask" lines to apply after all
("apply"), which lines to leave out ("drop") and which to word differently ("reword"); "questions" are
ledger entries whose "text" pairs are quoted from the explanation as it reads, without bold marks."""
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
    rulings = json.loads((Path(__file__).parent / "rulings.json").read_text(encoding="utf-8"))

    def land(where, qid, find, replace, why, place=None, quiet=False):
        nonlocal bad
        find, replace = (re.sub(r"^• *", "", t) for t in (find, replace))
        q = work.setdefault(qid, copy.deepcopy(bank[qid]))
        entry = ledger.setdefault(qid, {"id": qid, "reason": ""})
        made = None
        # Packs join a cell's lines by "; " and number the lines of a list.
        for a, b in ((find, replace), (find.replace("; ", "\n"), replace.replace("; ", "\n")), (re.sub(r"^\d+\. ", "", find), re.sub(r"^\d+\. ", "", replace))):
            made = made or next(filter(None, (edit(node[key], a, b) for node, key, shown in _fields(q) if shown and place in (None, plain(node[key])[0]))), None)
        option = next((n for n, o in enumerate(q["options"], 1) if find in str(o["text"])), None)
        if not made and (find in q["question"] or option):
            if find in q["question"]:
                change = {"stemEdits": [{"find": find, "replace": replace}]}
                entry.setdefault("stemEdits", []).extend(change["stemEdits"])
            else:
                change = {"optionText": {str(option): q["options"][option - 1]["text"].replace(find, replace)}}
                entry.setdefault("optionText", {}).update(change["optionText"])
            correct_question(q, change)
            entry["reason"] = f"{entry['reason']} {why}".strip()
            return True
        if not made or made[0] == made[1]:
            if not entry["reason"]:
                del ledger[qid]
            if quiet:
                return False
            bad += 1
            print(f"{where} {qid}: {'not found' if not made else 'no change'}: {find[:90]!r}")
            return
        one = {"find": made[0], "replace": made[1]}
        if place:
            one["in"] = next(node[key] for node, key, shown in _fields(q) if shown and plain(node[key])[0] == place)
        correct_question(q, {"edits": [one]})
        if why not in entry["reason"]:
            entry["reason"] = f"{entry['reason']} {why}".strip()
        entry.setdefault("edits", []).append(one)
        return True

    # A ruling goes before the readers' lines; one that quotes a line's wording goes after them.
    later = [(e["id"], t, e["reason"]) for e in rulings["questions"] for t in e.get("text", []) if not land("ruling", e["id"], *t[:2], e["reason"], *t[2:], quiet=True)]
    ruled = {e["id"] for e in rulings["questions"] if e.get("text")}
    for name in sys.argv[3:]:
        mine = rulings["lines"].get(re.sub(r"\D", "", Path(name).name), {})
        for n, line in enumerate(filter(str.strip, Path(name).read_text(encoding="utf-8").splitlines())):
            f = json.loads(line)
            if n in mine.get("drop", []) or f["verdict"] != "apply" and n not in mine.get("apply", []):
                continue
            land(f"{Path(name).name}:{n}", f["id"], f["find"], mine.get("reword", {}).get(str(n), f["replace"]), f["why"], quiet=f["id"] in ruled)
    for qid, (find, replace, *place), why in later:  # a third text names the one paragraph or cell meant
        land("ruling", qid, find, replace, why, *place)
    for e in rulings["questions"]:
        entry = ledger.setdefault(e["id"], {"id": e["id"], "reason": e["reason"]})
        rest = {k: v for k, v in e.items() if k not in ("id", "reason", "text")}
        correct_question(copy.deepcopy(bank[e["id"]]), {k: v for k, v in rest.items()})
        for key, value in rest.items():
            if key == "stemEdits":
                entry[key] = [x for x in entry.get(key, []) if x not in value] + value
            elif key == "optionText":
                entry[key] = {**entry.get(key, {}), **value}
            else:
                entry[key] = value
    Path(sys.argv[2]).write_text("[\n" + ",\n".join(json.dumps(e, ensure_ascii=False) for e in ledger.values()) + "\n]\n", encoding="utf-8")
    print(f"questions={len(ledger)} edits={sum(len(e.get('edits', [])) for e in ledger.values())} not_landed={bad}")


if __name__ == "__main__":
    main()
