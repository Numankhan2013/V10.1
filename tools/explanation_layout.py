#!/usr/bin/env python3
"""Give run-on explanations their headings, points and tables back, without retyping a word.

Some source PDFs print a list or a table as one run of text. Such a run is cut
into numbered pieces here, and data/explanation_layouts.json says what each
piece is. The words always come from the bank, so a layout can only arrange.

A layout is one string of parts separated by " / ":

  H 3            heading                    P 4-6   paragraph (pieces 4 to 6 joined)
  B 7            point                      S 8     point under the point before it
  T 9|10; 11|12-13; -|14   table: first row is the header, "-" an empty cell
  X 20-30        dropped: allowed only when the kept text already says every word of it

Every piece is used exactly once. Pieces run in order, except inside a table,
whose cells the source may print column by column.

  python3 tools/explanation_layout.py export <dir> [--parts N]   # runs that need a layout
  python3 tools/explanation_layout.py check <answers.txt ...>    # "<key>\\t<layout>" lines
  python3 tools/explanation_layout.py import <answers.txt ...>
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAYOUTS = ROOT / "data/explanation_layouts.json"
TEXT_BLOCKS = {"paragraph", "heading", "bullets"}
# A piece may start at any capital, number or bracket: too many cuts are harmless, a missing one is not.
CUT = re.compile(r"(?<=\S)\s+(?=[(\[“\"*•–+-]*[A-Z0-9α-ωΑ-Ω])|(?<=[.;:!?•])\s+(?=\S)")
SEAM = re.compile(r"(?<=[a-z)])\s(?=[A-Z][a-z]{2,})")


class LayoutError(SystemExit):
    pass


def runs(blocks: list[dict]) -> list[tuple[int, int, str]]:
    """Each stretch of plain text blocks: (first block, block after the last, its text)."""
    out, start = [], None
    for i, block in enumerate([*blocks, {"type": "end"}]):
        if block.get("type") in TEXT_BLOCKS:
            start = i if start is None else start
        elif start is not None:
            text = []
            for b in blocks[start:i]:
                if b["type"] == "bullets":
                    for item in b.get("items") or []:
                        text.append(str(item.get("text", "")))
                        text += [str(sub.get("text", "")) for sub in item.get("items") or []]
                else:
                    text.append(str(b.get("text", "")))
            out.append((start, i, re.sub(r"\s+", " ", " ".join(text)).strip()))
            start = None
    return out


def digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def pieces(text: str) -> list[str]:
    return CUT.split(text)


def words(text: str) -> list[str]:
    return re.findall(r"[^\W_]+", text.lower())


def tidy(text: str) -> str:
    """Emphasis that opened in one piece and closed in another is dropped."""
    text = text.strip()
    if text.count("**") % 2:
        text = text.replace("**", "")
    if text.replace("**", "").count("*") % 2:
        text = re.sub(r"(?<!\*)\*(?!\*)", "", text)
    # "TNF- α": the line break before a Greek letter became a space.
    return re.sub(r"(?<=[A-Za-z]-) (?=[α-ωΑ-Ω])", "", re.sub(r"^•\s*", "", text))


def arrange(text: str, layout: str) -> tuple[list[dict], list[dict]]:
    """The blocks and tables a layout makes of a run; LayoutError when it is not faithful."""
    cut, used, blocks, tables, dropped, last = pieces(text), [], [], [], [], 0

    moved = {n for a, b in re.findall(r"\^(\d+)(?:-(\d+))?", layout) for n in range(int(a), int(b or a) + 1)}

    def take(ref: str, ordered: bool = True) -> str:
        nonlocal last
        # "^12-14": printed out of place (a second column head above the first column); taken where it belongs.
        if ref.strip().startswith("^"):
            ref, ordered = ref.strip()[1:], None
        match = re.fullmatch(r"(\d+)(?:-(\d+))?", ref.strip())
        if not match:
            raise LayoutError(f"not a piece: {ref!r}")
        a, b = int(match[1]), int(match[2] or match[1])
        if not 1 <= a <= b <= len(cut):
            raise LayoutError(f"piece {ref} is outside 1-{len(cut)}")
        if ordered and not (a > last and set(range(1, a)) - set(used) <= moved):
            raise LayoutError(f"piece {ref} should be {last + 1}")
        used.extend(range(a, b + 1))
        if ordered is not None:
            last = max(last, b)
        return tidy(" ".join(cut[a - 1:b]))

    for part in filter(None, (p.strip() for p in layout.split(" / "))):
        kind, _, rest = part.partition(" ")
        if kind == "T":
            rows = [["" if cell.strip() == "-" else "\n".join(take(ref, ordered=False) for ref in cell.split("+")) for cell in row.split("|")]
                    for row in rest.split(";") if row.strip()]
            if len(rows) < 2 or len(rows[0]) < 2 or any(len(r) != len(rows[0]) for r in rows):
                raise LayoutError(f"uneven table: {part[:60]}")
            tables.append({"title": "", "columns": rows[0], "rows": rows[1:]})
            blocks.append({"type": "table", "table": len(tables) - 1})
            if set(range(1, max(used) + 1)) - set(used) - moved or len(used) != len(set(used)):
                raise LayoutError(f"table leaves a piece out or repeats one: {part[:60]}")
        elif kind == "X":
            dropped.append(take(rest))
        elif kind == "H":
            title = take(rest).replace("**", "").rstrip(" :")
            if len(words(title)) > 14:
                raise LayoutError(f"heading too long: {title[:60]}")
            blocks.append({"type": "heading", "text": title})
        elif kind == "P":
            blocks.append({"type": "paragraph", "text": take(rest)})
        elif kind == "B":
            if not blocks or blocks[-1]["type"] != "bullets":
                blocks.append({"type": "bullets", "ordered": False, "items": []})
            blocks[-1]["items"].append({"text": take(rest)})
        elif kind == "S":
            if not blocks or blocks[-1]["type"] != "bullets":
                raise LayoutError(f"no point above {part}")
            blocks[-1]["items"][-1].setdefault("items", []).append({"text": take(rest)})
        else:
            raise LayoutError(f"unknown part {part[:40]!r}")
    if sorted(used) != list(range(1, len(cut) + 1)):
        raise LayoutError(f"pieces used {len(used)} of {len(cut)}")
    kept = " ".join(words(json.dumps([blocks, tables], ensure_ascii=False)))
    for text_ in dropped:
        # Compared piece by piece: a repeat may be cut across two lines the first time.
        for sentence in re.split(r"(?<=[.;:])\s+", text_):
            if " ".join(words(sentence)) not in kept:
                raise LayoutError(f"dropped text is said nowhere else: {sentence[:70]!r}")
    return blocks, tables


def flat(blocks: list[dict], tables: dict) -> str:
    out = []
    for b in blocks:
        if b["type"] in ("paragraph", "heading", "references"):
            out.append(str(b.get("text", "")))
        elif b["type"] == "bullets":
            out.append("\n".join("• " + t for i in b.get("items") or [] for t in [str(i.get("text", "")), *(str(s.get("text", "")) for s in i.get("items") or [])]))
        elif b["type"] == "table" and b.get("table_id") in tables:
            out.append("\n\n".join("  ".join(map(str, r)) for r in tables[b["table_id"]].get("rows") or []))
    return "\n\n".join(filter(None, out))


# A label that swallowed the start of the next cell ("DosageSingle dose"), but not a name written that way.
GLUED = re.compile(r"(?<=[a-z]{3})(?=(?:•|\d\. [A-Z]|[A-Z][a-z]{1,}))|(?<=[a-z]\))(?=[A-Z][a-z]{2,})")
NAMES = re.compile(r"MacConkey|TrueNat|TruNat|GeneXpert|GasPak|AstraZeneca|IsoVitaleX|BioThrax|RespiFinder|BioFire|[Vv]ero[A-Z]|SeroTest")


# Words the narrow table columns cut in two.
SPLIT = re.compile(r"\b(?:Example s|act ion|Transmis sion|transmis sion|Stab le|Collecti on|Pathophysiol ogy|Syndrom es|Investigation s|"
                   r"tuberculosi s|Cytopat hology|Lymphoi d|tissue s|Infectiou s|or al|Categ ory|Biosa fety|Characteristic s|Featur es|"
                   r"Structu re|Multivesicula r|Hymenole pis|For m|Chain s|Imm ediate|streptococc al|La te|hyperresponsivene ss|Conditi on|"
                   r"Fe ver|Presenc e|Surfac e|Shigell a|Optio n|Fluk es)\b")


def unglue(row: list[str]) -> list[str]:
    row, k = [SPLIT.sub(lambda m: m.group(0).replace(" ", ""), str(c)) for c in row], 0
    while k < len(row) - 1:
        cell = str(row[k])
        named = [m.span() for m in NAMES.finditer(cell)]
        cut = next((m.start() for m in GLUED.finditer(cell) if not any(a < m.start() < b for a, b in named)), None)
        if cut:
            head, start, rest = cell[:cut].rstrip(), cell[cut:].strip(), str(row[k + 1]).strip()
            joint = "" if not rest or start.endswith("-") else " " if re.match(r"[a-zα-ω(0-9]", rest) else "\n"
            row[k:k + 2] = [head, start + joint + rest]
        k += 1
    return row


def mend_greek(blocks: list[dict]) -> list[dict]:
    """A line the extraction broke just before a Greek letter ("TNF-" / "α, IL-1") is one line again."""
    out: list[dict] = []
    for block in blocks:
        last = out[-1] if out else None
        holder = last["items"][-1] if last and last["type"] == "bullets" else last if last and last["type"] in ("paragraph", "heading") else None
        text, before = str(block.get("text", "")), str((holder or {}).get("text", ""))
        opens = block["type"] in ("paragraph", "heading") and re.match(r"[α-ωΑ-Ω]", text)
        if holder and opens and not re.search(r"[.:;!?)]\W*$", before) and (block["type"] == "paragraph" or re.search(r"[-\d]$", before)):
            holder["text"] = before + ("" if before.endswith("-") else " ") + text
        elif last and last["type"] == block["type"] == "bullets" and last.get("mended"):
            last["items"] += block["items"]
        else:
            out.append(json.loads(json.dumps(block)))
            continue
        out[-1]["mended"] = True
    for block in out:
        block.pop("mended", None)
    return out


def mend_microbiology(record: dict) -> int:
    """The two extraction faults of the PrepLadder Microbiology PDFs, wherever they occur."""
    changed = 0
    for q in record.get("questions") or []:
        body = q.get("structuredExplanation") or {}
        if body.get("layout") != "ordered-blocks":
            continue
        blocks, tables = mend_greek(body["blocks"]), body.get("tables") or []
        rows = [[unglue(t["columns"]), *(unglue(r) for r in t["rows"])] for t in tables]
        # The line above a table printed again as its title.
        above = {b.get("table_id"): str(a.get("text", "")).strip(" :") for a, b in zip(blocks, blocks[1:]) if b["type"] == "table"}
        for t in tables:
            if t.get("title") and str(t["title"]).strip(" :") == above.get(t.get("table_id")):
                t["title"] = ""
        if blocks == body["blocks"] and rows == [[t["columns"], *t["rows"]] for t in tables]:
            continue
        body["blocks"], changed = blocks, changed + 1
        for table, (columns, *rest) in zip(tables, rows):
            table["columns"], table["rows"] = columns, rest
        q["explanation"] = flat(blocks, {t.get("table_id"): t for t in tables})
    return changed


def apply_layouts(records: list[dict], layouts: dict[str, str] | None = None) -> int:
    """Lay out the listed runs in place. A run whose text changed since fails the build."""
    layouts = json.loads(LAYOUTS.read_text(encoding="utf-8")) if layouts is None else layouts
    by_id: dict[str, dict[str, str]] = {}
    for key, layout in layouts.items():
        qid, _, code = key.partition("@")
        by_id.setdefault(qid, {})[code] = layout
    done = 0
    for record in records:
        for q in record.get("questions") or []:
            if not (want := by_id.pop(str(q.get("id")), None)):
                continue
            body = q["structuredExplanation"]
            tables, blocks = body.setdefault("tables", []), list(body["blocks"])
            for start, end, text in reversed(runs(blocks)):
                layout = want.pop(digest(text), None)
                if layout is None:
                    continue
                new, made = arrange(text, layout)
                ids = []
                for table in made:
                    ids.append(f"{q['id']}-l{len(tables) + 1}")
                    tables.append({"table_id": ids[-1], **table})
                blocks[start:end] = [{"type": "table", "table_id": ids[b["table"]]} if b["type"] == "table" else b for b in new]
                done += 1
            if want:
                raise LayoutError(f"{q['id']}: its explanation changed since its layout was made")
            body["blocks"] = blocks
            q["explanation"] = flat(blocks, {t.get("table_id"): t for t in tables})
    if by_id:
        raise LayoutError(f"layouts for unknown questions: {sorted(by_id)[:5]}")
    for record in records:
        if (record.get("subject"), record.get("bank")) == ("Microbiology", "PrepLadder"):
            done += mend_microbiology(record)
    return done


def needs_layout(blocks: list[dict], seams_at_least: int = 7, spread: int = 75) -> bool:
    """Lines glued together inside one block (no punctuation between them), or lines printed twice."""
    lines = []
    for b in blocks:
        lines += [str(b.get("text", ""))] if b["type"] != "bullets" else [
            str(t.get("text", "")) for i in b.get("items") or [] for t in [i, *(i.get("items") or [])]]
    for line in lines:
        seams = len(SEAM.findall(re.sub(r"\([^)]*\)|\*", "", line)))
        # Prose full of names has seams too, but far fewer for its length.
        if len(line) > 160 and seams >= seams_at_least and seams * spread > len(line):
            return True
    said = [t for t in (" ".join(words(line)) for line in lines) if len(t) > 30]
    return len(said) - len(set(said)) >= 2


def shipped_records() -> list[dict]:
    from build_app_data import shipped_records as build
    return build()


def candidates() -> dict[str, tuple[str, str]]:
    layouts = json.loads(LAYOUTS.read_text(encoding="utf-8")) if LAYOUTS.exists() else {}
    out = {}
    for record in shipped_records():
        # PrepLadder Microbiology is the one text bank that never had its layout restored.
        strict = (5, 100) if (record["subject"], record["bank"]) == ("Microbiology", "PrepLadder") else (7, 75)
        for q in record.get("questions") or []:
            body = q.get("structuredExplanation") or {}
            if body.get("layout") != "ordered-blocks":
                continue
            blocks = body.get("blocks") or []
            for start, end, text in runs(blocks):
                key = f"{q['id']}@{digest(text)}"
                if needs_layout(blocks[start:end], *strict) and key not in layouts:
                    out[key] = (q["question"], text)
    return out


def main() -> None:
    command, *paths = sys.argv[1:]
    if command == "export":
        parts = int(paths[paths.index("--parts") + 1]) if "--parts" in paths else 1
        found, folder = list(candidates().items()), Path(paths[0])
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "texts.json").write_text(json.dumps({k: t for k, (_, t) in found}, ensure_ascii=False), encoding="utf-8")
        size = -(-len(found) // parts)
        for n in range(parts):
            rows = [f"## {key}\n" + " ".join(f"[{i}]{p}" for i, p in enumerate(pieces(text), 1)) for key, (_, text) in found[n * size:(n + 1) * size]]
            (folder / f"part-{n + 1:02d}.txt").write_text("\n\n".join(rows) + "\n", encoding="utf-8")
        print(f"LAYOUT_EXPORT_OK runs={len(found)} parts={parts} chars={sum(len(t) for _, t in dict(found).values())}")
        return
    texts = json.loads((Path(paths[0]).parent / "texts.json").read_text(encoding="utf-8"))
    good, bad = {}, 0
    for path in paths:
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            key, _, layout = line.partition("\t")
            if not layout.strip():
                continue
            try:
                if key not in texts:
                    raise LayoutError("unknown key")
                arrange(texts[key], layout.strip())
                good[key] = layout.strip()
            except LayoutError as error:
                bad += 1
                print(f"REJECTED {key}: {error}")
    if command == "import":
        old = json.loads(LAYOUTS.read_text(encoding="utf-8")) if LAYOUTS.exists() else {}
        LAYOUTS.write_text(json.dumps(dict(sorted({**old, **good}.items())), ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(f"LAYOUT_{command.upper()} good={len(good)} rejected={bad}")


if __name__ == "__main__":
    main()
