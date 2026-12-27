#!/usr/bin/env python3
"""Explanation tables made whole: cells the source merged or left blank, and rows its extraction shifted.

data/table_fills_v1.json holds one entry per table, keyed `question id#table number`. Places are "row,column"
of the table as it stands before the entry (after `shift`). In the order they are applied:
  shift         rows that lost their first cell: a blank goes in front, the row's first blank after it goes
  layout        the whole table anew: each cell is an old place "r,c", "=new text", "^" (merged with the cell
                above), "<" (merged with the cell to the left) or ""; `omit` lists old places left out
  edit          [old, new] replacements inside a filled cell
  set           text for an empty cell
  up / left     empty cells merged with the cell above / to the left
  heading       label-only rows drawn across the table
  fold          rows whose cells belong to the row above
  drop / dropColumns, columns, title
A row or column that only announced a picture (the pictures are shown on their own) goes from every table.
An entry that no longer fits its table fails the build.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from table_gaps import grid

FILLS = Path(__file__).resolve().parents[1] / "data" / "table_fills_v1.json"
PICTURE = re.compile(r"\W*(?:Images?|Illustration|X-ray|Radiology \(CT\)|Diagrammatic Representation|Figure below)?\W*", re.I)


class FillError(ValueError):
    pass


def place(key: str) -> tuple[int, int]:
    r, c = key.split(",")
    return int(r), int(c)


def owners(rows: list[list], spans: list | None) -> list[list]:
    """For every cell, the cell it is merged with (itself when it stands alone)."""
    own = [[(r, c) for c in range(len(row))] for r, row in enumerate(rows)]
    for r, c, down, across in spans or []:
        if r < 0:
            continue
        for y in range(r, min(r + down, len(rows))):
            for x in range(c, min(c + across, len(rows[y]))):
                own[y][x] = (r, c)
    return own


def spans_of(own: list[list], head: list | None) -> list:
    boxes: dict = {}
    for y, row in enumerate(own):
        for x, name in enumerate(row):
            boxes.setdefault(name, []).append((y, x))
    out = [list(s) for s in head or [] if s[0] < 0]
    for cells in boxes.values():
        top, left = cells[0]
        down, across = 1 + max(y for y, _ in cells) - top, 1 + max(x for _, x in cells) - left
        if len(cells) > 1:
            if len(cells) != down * across:
                raise FillError(f"merged cells do not make a block at {top},{left}")
            out.append([top, left, down, across])
    return sorted(out)


def fill(table: dict, entry: dict) -> None:
    columns, rows = grid(table)
    spans, touched = table.get("spans"), set(entry)
    if unknown := touched - {"shift", "layout", "omit", "edit", "set", "up", "left", "heading", "fold", "drop", "dropColumns", "columns", "title"}:
        raise FillError(f"unknown steps {sorted(unknown)}")
    for r in entry.get("shift", []):
        at = next((c for c, v in enumerate(rows[r]) if not v), None)
        if not at:
            raise FillError(f"row {r} has no blank to give up")
        rows[r] = [""] + rows[r][:at] + rows[r][at + 1:]
        spans = [s for s in spans or [] if not s[0] <= r < s[0] + s[2]]
    if "layout" in entry:
        used, new, own = {place(p) for p in entry.get("omit", [])}, [], []
        for y, line in enumerate(entry["layout"]):
            new.append([])
            own.append([])
            for x, token in enumerate(line):
                name, text = (y, x), ""
                if token == "^":
                    name = own[y - 1][x]
                elif token == "<":
                    name = own[y][x - 1]
                elif token.startswith("="):
                    text = token[1:]
                elif token:
                    r, c = place(token)
                    text = rows[r][c]
                    if not text:
                        raise FillError(f"{token} is empty")
                    used.add((r, c))
                new[y].append(text)
                own[y].append(name)
        lost = [(r, c) for r, row in enumerate(rows) for c, v in enumerate(row) if v and (r, c) not in used]
        if lost:
            raise FillError(f"the layout leaves out {lost}")
        rows, spans = new, [s for s in spans or [] if s[0] < 0] if len(new[0]) == len(columns) else None
    else:
        own = owners(rows, spans)
    for key, changes in entry.get("edit", {}).items():
        r, c = place(key)
        for old, text in changes:
            if rows[r][c].count(old) != 1:
                raise FillError(f"{key}: {old!r} is not there once")
            rows[r][c] = rows[r][c].replace(old, text).strip()
    for key, text in entry.get("set", {}).items():
        r, c = place(key)
        if rows[r][c]:
            raise FillError(f"{key} is not empty")
        rows[r][c], own[r][c] = text, (r, c)
    for step, dy, dx in (("up", 1, 0), ("left", 0, 1)):
        for key in sorted(entry.get(step, []), key=place):
            r, c = place(key)
            if rows[r][c] or r < dy or c < dx:
                raise FillError(f"{key} cannot be merged")
            own[r][c] = own[r - dy][c - dx]
    for r in entry.get("heading", []):
        if any(rows[r][1:]):
            raise FillError(f"row {r} is not a heading")
        own[r] = [(r, 0)] * len(columns)
    gone = set(entry.get("drop", []))
    for r in entry.get("fold", []):
        above = next(y for y in range(r - 1, -1, -1) if y not in gone)
        for c, v in enumerate(rows[r]):
            if v:
                rows[above][c] = f"{rows[above][c]}\n{v}".strip()
        gone.add(r)
    out_columns = set(entry.get("dropColumns", []))
    columns = entry.get("columns", columns)
    keep = [r for r in range(len(rows)) if r not in gone]
    wide = [c for c in range(max(map(len, rows))) if c not in out_columns]
    columns = columns if "columns" in entry else [columns[c] for c in wide]
    if len(columns) != len(wide):
        raise FillError("columns and cells do not match")
    spans = spans_of([[own[r][c] for c in wide] for r in keep], None if out_columns else spans)
    table["columns"], table["rows"] = columns, [[rows[r][c] for c in wide] for r in keep]
    table.pop("spans", None)
    if spans:
        table["spans"] = spans
    if "title" in entry:
        table["title"] = entry["title"]


def drop_pictures(table: dict) -> bool:
    """Take out the rows and columns that only name a picture."""
    columns, rows = grid(table)
    if len(columns) < 2 or len(rows) < 2:
        return False
    covered = {(y, x) for r, c, down, across in table.get("spans") or [] for y in range(r, r + down) for x in range(c, c + across)}
    away = [r for r, row in enumerate(rows) if all(PICTURE.fullmatch(v) for v in row) and not any((r, c) in covered for c in range(len(columns)))]
    if not away or len(away) == len(rows):
        return False
    fill(table, {"drop": away})
    return True


def apply_fills(records: list[dict], fills: dict | None = None) -> tuple[int, int]:
    """Complete the listed tables in place; returns (tables completed, picture rows taken out)."""
    from explanation_layout import flat
    fills = json.loads(FILLS.read_text(encoding="utf-8"))["tables"] if fills is None else fills
    left, done, pictures = dict(fills), 0, 0
    for record in records:
        for q in record.get("questions") or []:
            body = q.get("structuredExplanation") or {}
            changed = False
            for i, table in enumerate(body.get("tables") or []):
                key = f"{q.get('id')}#{i}"
                if entry := left.pop(key, None):
                    try:
                        fill(table, entry)
                    except (FillError, IndexError) as error:
                        raise FillError(f"{key}: {error}") from None
                    done, changed = done + 1, True
                if drop_pictures(table):
                    pictures, changed = pictures + 1, True
            if changed and all("table_id" in t for t in body["tables"]):
                same = body.get("text") == q.get("explanation")
                q["explanation"] = flat(body["blocks"], {t["table_id"]: t for t in body["tables"]})
                if same:
                    body["text"] = q["explanation"]
    if left:
        raise FillError(f"entries for unknown tables: {sorted(left)[:5]}")
    return done, pictures
