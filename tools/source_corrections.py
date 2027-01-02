#!/usr/bin/env python3
"""Corrections to the banks where the source itself is wrong.

The sources are followed as they are, except where following them would teach
a learner something wrong: an explanation that calls an option by the wrong
letter, an answer key the explanation and the science both contradict, or a
statement that is objectively false. Each such fix is one reviewed entry in
data/source_corrections.json:

  {"id": "<question id>", "reason": "<why>",
   "edits": [{"find": "<exact text>", "replace": "<corrected text>"}],
   "stemEdits": [the same, for the question text],
   "optionText": {"<1-based option>": "<corrected option text>"},
   "correctOption": <1-based key, only when the key itself is wrong>,
   "stemTables": [{"columns": [...], "rows": [[...]]}] (statements the export ran
                 together or dropped, shown as a table under the stem),
   "tables": [{"id": "<table id>", "columns": [...], "rows": [[...]], "drop": ["<exact text of a
                 loose block that is really part of the table>"]}] (an explanation table the export
                 cut short or shifted; with "place": "<exact text>" it takes the place of a table the
                 export printed as a line of text),
   "explanation": "<text>" (only for a question whose source has no explanation at all),
   "rewrite": "<text>" (only for an earlier-edition question the app explains with the original PDF page: the
                 page is wrong, so this text takes its place; lines starting "- " become bullets),
   "lead": "<text>" (a first paragraph, for a source that prints only a figure, a table or references),
   "takeaway": "<text>" (the reviewed key takeaway, in place of the one the app picks)}

build_app_data.py applies the ledger to every record it ships. An entry whose
question or text is no longer in the banks fails the build, so a re-import can
never silently drop a correction.

The same pass mends bold that the exports open inside a word ("p**ale waxy
disc**" reads "**pale waxy disc**"): only an opening marker after one to six
letters, followed by lowercase letters, moves to the word start.

data/fact_corrections.json holds the corrections of the fact read of the whole bank in the
same format; it is applied last, to the text the learner sees.

It also mends the exports' "(Option X ruled out)" labels: the correct option is
never ruled out, so its letter leaves the label.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "data/source_corrections.json"
FACTS = ROOT / "data/fact_corrections.json"  # same format, quoted from the finished text (after layouts and table fills)
BOLD_SPLIT = re.compile(r"(?<![A-Za-z0-9*])([A-Za-z]{1,6})\*\*(?=[a-z])")


class CorrectionError(RuntimeError):
    pass


def mend_bold(text: str) -> str:
    out, last, markers = [], 0, 0
    for m in BOLD_SPLIT.finditer(text):
        markers += text.count("**", last, m.start())
        close = text.find("**", m.end())
        # An opening marker whose bold runs on past the word: the bold starts mid-word.
        if markers % 2 == 0 and close - m.end() >= 3:
            out += [text[last:m.start()], "**", m.group(1)]
        else:
            out.append(text[last:m.end()])
        markers += 1
        last = m.end()
    return "".join(out) + text[last:] if out else text


RULED_OUT = re.compile(r"(Options?)( +)([A-F](?:(?: *, *| *& *| +and +)[A-F])*)( +ruled out)", re.I)


def mend_ruled_out(text: str, key: str) -> str:
    def fix(m: re.Match) -> str:
        letters = re.findall(r"\b[A-F]\b", m.group(3))
        if key not in letters:
            return m.group(0)
        rest = [x for x in letters if x != key]
        if not rest:
            return f"Option {key}"
        return f"Option{'s' if len(rest) > 1 else ''} {', '.join(rest[:-1])}{' & ' if len(rest) > 1 else ''}{rest[-1]}{m.group(4)}"
    return RULED_OUT.sub(fix, text)


def _fields(q: dict):
    """(container, key, shown) of every explanation string; shown marks the structured parts the app
    renders, beside the flat copies kept for search."""
    if isinstance(q.get("explanation"), str):
        yield q, "explanation", False
    se = q.get("structuredExplanation")
    if not isinstance(se, dict):
        return
    if isinstance(se.get("text"), str):
        yield se, "text", False

    def items(node: dict):
        for item in node.get("items") or []:
            if isinstance(item, dict):
                if isinstance(item.get("text"), str):
                    yield item, "text", True
                yield from items(item)

    for block in se.get("blocks") or []:
        if isinstance(block, dict):
            if isinstance(block.get("text"), str):
                yield block, "text", True
            yield from items(block)
    for table in se.get("tables") or []:
        if isinstance(table, dict):
            if isinstance(table.get("title"), str):
                yield table, "title", True
            for row in [table.get("columns") or [], *(table.get("rows") or [])]:
                for i, cell in enumerate(row if isinstance(row, list) else []):
                    if isinstance(cell, str):
                        yield row, i, True


def load_ledger(path: Path = LEDGER) -> list[dict]:
    entries = json.loads(path.read_text(encoding="utf-8"))
    seen = set()
    for e in entries:
        if not e.get("id") or not e.get("reason") or not (e.get("edits") or e.get("stemEdits") or e.get("optionText") or "correctOption" in e or e.get("stemTables") or e.get("tables") or e.get("explanation") or e.get("rewrite") or e.get("lead") or e.get("takeaway")):
            raise CorrectionError(f"incomplete correction entry: {e}")
        if e["id"] in seen:
            raise CorrectionError(f"two correction entries for {e['id']}")
        seen.add(e["id"])
    return entries


def _place_table(q: dict, body: dict, fix: dict) -> None:
    """A table printed as one line of text: the text gives way to an empty table, filled by the caller."""
    at = [i for i, b in enumerate(body.get("blocks") or []) if b.get("type") == "paragraph" and fix["place"] in b["text"]]
    if len(at) != 1 or any(t.get("table_id") == fix["id"] for t in body.get("tables") or []):
        raise CorrectionError(f"{q['id']}: table text not found once: {fix['place'][:80]!r}")
    before, after = body["blocks"][at[0]]["text"].split(fix["place"], 1)
    body["blocks"][at[0]:at[0] + 1] = [
        *([{"type": "paragraph", "text": before.strip()}] if before.strip() else []), {"type": "table", "table_id": fix["id"]},
        *([{"type": "paragraph", "text": after.strip()}] if after.strip() else [])]
    body["tables"] = [*(body.get("tables") or []), {"table_id": fix["id"], "title": "", "columns": [], "rows": []}]


def _block_text(block: dict) -> str:
    return "\n".join(i.get("text", "") for i in block["items"]) if block.get("type") == "bullets" else str(block.get("text", ""))


REWRITTEN = "The original PrepLadder page was wrong or incomplete here, so this explanation was rewritten."


def _written_blocks(text: str) -> list[dict]:
    blocks = []
    for part in text.split("\n\n"):
        lines = part.split("\n")
        if all(line.startswith("- ") for line in lines):
            blocks.append({"type": "bullets", "ordered": False, "items": [{"text": line[2:]} for line in lines]})
        else:
            blocks.append({"type": "paragraph", "text": part})
    return blocks


def _flatten(q: dict) -> None:
    from explanation_layout import flat
    body = q["structuredExplanation"]
    q["explanation"] = flat(body["blocks"], {t.get("table_id"): t for t in body.get("tables") or []})


def _drop_emptied(node: dict, name: str) -> None:
    """A paragraph or bullet whose whole text was taken out leaves no empty line behind."""
    for part in node.get(name) or []:
        if isinstance(part, dict):
            _drop_emptied(part, "items")
    if node.get(name):
        node[name] = [p for p in node[name] if not (isinstance(p, dict) and p.get("text") == "" and not p.get("items"))]


def correct_question(q: dict, entry: dict) -> None:
    for edit in entry.get("edits") or []:
        find, replace, hits = edit["find"], edit["replace"], 0
        for node, key, shown in _fields(q):
            if find in node[key] and ("in" not in edit or shown and node[key] == edit["in"]):
                node[key] = node[key].replace(find, replace)
                hits += shown
        if not hits:
            raise CorrectionError(f"{q['id']}: correction text not found: {find[:80]!r}")
        if not replace and isinstance(q.get("structuredExplanation"), dict):
            _drop_emptied(q["structuredExplanation"], "blocks")
        if "in" in edit:  # one paragraph, bullet or cell only: the flat copies follow the blocks
            _flatten(q)
    for fix in entry.get("tables") or []:
        body = q.get("structuredExplanation") or {}
        if fix.get("place"):
            _place_table(q, body, fix)
        table = next((t for t in body.get("tables") or [] if t.get("table_id") == fix["id"]), None)
        if table is None or not fix.get("rows") or any(len(r) != len(fix["columns"]) for r in fix["rows"]):
            raise CorrectionError(f"{q['id']}: table {fix['id']} is missing or its rows do not fit")
        for text in fix.get("drop") or []:
            loose = [b for b in body["blocks"] if _block_text(b) == text]
            if len(loose) != 1:
                raise CorrectionError(f"{q['id']}: loose table text not found once: {text[:80]!r}")
            body["blocks"].remove(loose[0])
        table["columns"], table["rows"] = fix["columns"], fix["rows"]
        # The flat copy (search, key takeaway) follows the blocks.
        _flatten(q)
    if entry.get("explanation"):
        if any(node[key].strip() for node, key, _shown in _fields(q)):
            raise CorrectionError(f"{q['id']}: already has an explanation; use edits")
        text = q["explanation"] = entry["explanation"]
        q["structuredExplanation"] = {**(q.get("structuredExplanation") or {}), "text": text,
                                      "blocks": [{"type": "paragraph", "text": part} for part in text.split("\n\n")]}
    if entry.get("rewrite"):
        if q.get("structuredExplanation") or q.get("explanationFormat"):
            raise CorrectionError(f"{q['id']}: its explanation is text already; use edits")
        text = q["explanation"] = f"{entry['rewrite']}\n\n{REWRITTEN}"
        q["structuredExplanation"] = {"layout": "ordered-blocks", "text": text, "blocks": _written_blocks(text), "tables": []}
        q["explanationFormat"] = "structured"
    if entry.get("lead"):
        body = q.get("structuredExplanation")
        if not isinstance(body, dict):
            raise CorrectionError(f"{q['id']}: no explanation blocks to lead")
        body["blocks"] = [{"type": "paragraph", "text": entry["lead"]}, *(body.get("blocks") or [])]
        q["explanation"] = f"{entry['lead']}\n\n{q.get('explanation') or ''}".strip()
    if entry.get("takeaway"):
        q["keyTakeaway"] = entry["takeaway"]
    for edit in entry.get("stemEdits") or []:
        if edit["find"] not in str(q.get("question") or ""):
            raise CorrectionError(f"{q['id']}: question text not found: {edit['find'][:80]!r}")
        q["question"] = q["question"].replace(edit["find"], edit["replace"])
    tables = entry.get("stemTables")
    if tables is not None:
        if not isinstance(tables, list) or not all(isinstance(t, dict) and isinstance(t.get("rows"), list) and t["rows"] for t in tables):
            raise CorrectionError(f"{q['id']}: stemTables must be a list of tables with rows")
        q["stemTables"] = tables
    for number, text in (entry.get("optionText") or {}).items():
        options = q.get("options") or []
        if not 1 <= int(number) <= len(options) or not isinstance(options[int(number) - 1], dict):
            raise CorrectionError(f"{q['id']}: no option {number} to correct")
        options[int(number) - 1]["text"] = text
        if int(number) == int(q.get("correctOption") or 0) and "correctAnswerText" in q:
            q["correctAnswerText"] = text
    if "correctOption" in entry:
        key, options = int(entry["correctOption"]), q.get("options") or []
        if not 1 <= key <= len(options):
            raise CorrectionError(f"{q['id']}: corrected key {key} is not an option")
        q["correctOption"] = key
        if "correctAnswerText" in q:
            option = options[key - 1]
            q["correctAnswerText"] = option.get("text", "") if isinstance(option, dict) else str(option)


def mend_key_labels(records: list[dict]) -> int:
    """Take the correct option out of every "(Option X ruled out)"; runs after the layouts, which are keyed to the text."""
    done = 0
    for record in records:
        for q in record.get("questions") or []:
            key = int(q.get("correctOption") or 0)
            if not 1 <= key <= 6:
                continue
            for node, name, _shown in _fields(q):
                fixed = mend_ruled_out(node[name], "ABCDEF"[key - 1])
                if fixed != node[name]:
                    node[name], done = fixed, done + 1
    return done


def apply_corrections(records: list[dict], ledger: list[dict] | None = None) -> dict:
    """Mend split bold and apply the ledger in place; every entry must land exactly once."""
    entries = {e["id"]: e for e in (load_ledger() if ledger is None else ledger)}
    applied, mended = set(), 0
    for record in records:
        for q in record.get("questions") or []:
            # Ledger text is quoted from the source as it is, so it applies before the bold mend.
            entry = entries.get(str(q.get("id")))
            if entry:
                if entry["id"] in applied:
                    raise CorrectionError(f"{entry['id']}: question appears twice in the banks")
                correct_question(q, entry)
                applied.add(entry["id"])
            for node, key, _shown in _fields(q):
                fixed = mend_bold(node[key])
                if fixed != node[key]:
                    node[key], mended = fixed, mended + 1
    missing = sorted(set(entries) - applied)
    if missing:
        raise CorrectionError(f"corrections for questions not in the banks: {missing[:5]}")
    return {"corrected": len(applied), "boldMended": mended}
