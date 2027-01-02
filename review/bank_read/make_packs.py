#!/usr/bin/env python3
"""Write the reading packs: make_packs.py <bank.json> <seed> <first pack> "<Bank|Subject>" ...

bank.json is the list of questions of the built app, each with its explanation.
A few statements are reversed on purpose (chosen by the seed) to measure how much
a reader catches. The differences between a pack and the bank are the answer key."""
import json, random, re, sys
from pathlib import Path

OUT = Path(__file__).resolve().parent / "packs"
PACK, PART = 250, 60_000  # questions per pack, characters per file
PAIRS = [("increases", "decreases"), ("increased", "decreased"), ("inhibits", "stimulates"), ("anterior", "posterior"),
         ("medial", "lateral"), ("dominant", "recessive"), ("gram-positive", "gram-negative"), ("agonist", "antagonist"),
         ("hyperkalemia", "hypokalemia"), ("benign", "malignant"), ("acute", "chronic"), ("proximal", "distal"),
         ("systolic", "diastolic"), ("intrinsic", "extrinsic"), ("afferent", "efferent"), ("high", "low"),
         ("sensitive", "resistant"), ("activates", "blocks"), ("sympathetic", "parasympathetic")]
SWAP = {a: b for x, y in PAIRS for a, b in ((x, y), (y, x))}
WORD = re.compile(r"(?<![\w-])(" + "|".join(sorted(map(re.escape, SWAP), key=len, reverse=True)) + r")(?![\w-])")


def shown_with_stem(q):
    """The statement tables under the stem, and the reviewed takeaway above the explanation."""
    tables = " ".join("[under the stem: " + " / ".join(" | ".join(map(str, r)) for r in ([t["columns"]] if t.get("columns") else []) + t["rows"]) + "]" for t in q.get("stemTables") or [])
    return " ".join(f'{" ".join(q["question"].split())} {" ".join(tables.split())}'.split()), f'[key takeaway: {q["keyTakeaway"]}]' if q.get("keyTakeaway") else ""


def text(q):
    options = " ".join(("*" if n == q["correctOption"] else "") + f'{o["letter"]}) {o["text"]}' for n, o in enumerate(q["options"], 1))
    stem, takeaway = shown_with_stem(q)
    return stem, options + (" " + takeaway if takeaway else ""), re.sub(r"\n{2,}", "\n", re.sub(r"\*\*|__", "", q.get("explanation") or "")).strip()


def main():
    bank, seed, number, groups = json.loads(Path(sys.argv[1]).read_text()), sys.argv[2], int(sys.argv[3]), sys.argv[4:]
    rnd = random.Random(seed)
    OUT.mkdir(exist_ok=True)
    for group in groups:
        rows = [q for q in bank if f'{q["bank"]}|{q["subject"]}' == group and q.get("explanation") and q.get("options")]
        size = len(rows) / max(1, round(len(rows) / PACK))
        for start in range(round(len(rows) / size)):
            part, files, planted = "", 1, 0
            pack = rows[round(start * size):round((start + 1) * size)]
            plant = set(rnd.sample(range(len(pack)), len(pack) // 25))
            for n, q in enumerate(pack):
                stem, options, body = text(q)
                found = [m for m in WORD.finditer(body) if 60 < m.start() < len(body) - 20] if n in plant else []
                if found:
                    m = rnd.choice(found)
                    body = body[:m.start()] + SWAP[m[0]] + body[m.end():]
                    planted += 1
                block = f'## {q["id"]} {stem}\n{options}\n{body}\n'
                if part and len(part) + len(block) > PART:
                    (OUT / f"p{number:02}_{files}.md").write_text(part, encoding="utf-8")
                    part, files = "", files + 1
                part += block
            (OUT / f"p{number:02}_{files}.md").write_text(part, encoding="utf-8")
            print(f"{number:02} {group}: {len(pack)} questions, {files} files", file=sys.stdout)
            print(f"{number:02} planted {planted}", file=sys.stderr)
            number += 1


main()
