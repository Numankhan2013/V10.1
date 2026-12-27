#!/usr/bin/env python3
"""Which cells of an explanation table a learner sees empty, after its merged cells are drawn.

The same rules as nkMarrowTableMerges in index.html: the source's own `spans`; a label alone on its
row above rows of its own; and a blank first cell under the label it belongs to. The first row of an
unlabelled table that names every column but the first is its head.
Columns without any body text are dropped by the page, and a staircase is drawn as lists.
"""
from __future__ import annotations


def cell(value) -> str:
    if isinstance(value, dict):
        value = next((value[k] for k in ("text", "label", "value", "title", "name", "content") if value.get(k)), "")
    return str(value if value is not None else "").strip()


def grid(table: dict) -> tuple[list[str], list[list[str]]]:
    columns = table.get("columns") or []
    keys = [c.get("key", i) if isinstance(c, dict) else i for i, c in enumerate(columns)]
    rows = []
    for row in table.get("rows") or []:
        if isinstance(row, dict) and isinstance(row.get("cells"), list):
            row = row["cells"]
        rows.append([cell(row.get(k)) for k in keys] if isinstance(row, dict) else
                    [cell(row[i]) if i < len(row) else "" for i in range(len(columns))])
    return [cell(c) for c in columns], rows


def merges(rows: list[list[str]], spans: list | None) -> set[tuple[int, int]]:
    """The empty places covered by a merged cell."""
    width, covered, anchors = len(rows[0]) if rows else 0, set(), set()

    def title(r):
        return width > 1 and rows[r][0] and not any(rows[r][1:])

    def add(r, c, down, across):
        places = [(y, x) for y in range(r, r + down) for x in range(c, c + across) if (y, x) != (r, c)]
        if not places or (r, c) in covered or (r, c) in anchors:
            return
        if any(y >= len(rows) or x >= width or (y >= 0 and rows[y][x]) or (y, x) in covered or (y, x) in anchors for y, x in places):
            return
        anchors.add((r, c))
        covered.update(places)

    for span in spans or []:
        add(*span)
    for r in range(len(rows) - 1):
        if title(r) and not title(r + 1) and rows[r + 1][0]:
            add(r, 0, 1, width)
    for r in range(len(rows)):
        if not rows[r][0] or title(r) or (r, 0) in anchors:
            continue
        end = r + 1
        while end < len(rows) and not rows[end][0] and (end, 0) not in covered and any(rows[end][1:]):
            end += 1
        if end > r + 1:
            add(r, 0, end - r, 1)
    return covered


def gaps(table: dict) -> list[tuple[int, int]]:
    columns, rows = grid(table)
    if not columns or not rows:
        return []
    if len(columns) == 1 or (len(rows) > 1 and all(sum(map(bool, r)) <= 1 for r in rows)):
        return []
    spans = table.get("spans")
    if not any(columns) and len(columns) > 1 and len(rows) > 1 and not rows[0][0] and all(rows[0][1:]):
        rows, spans, first = rows[1:], [[r - 1, *rest] for r, *rest in spans or []], 1
    else:
        first = 0
    empty = {c for c in range(len(columns)) if not any(r[c] for r in rows)}
    covered = merges(rows, spans)
    return [(r + first, c) for r, row in enumerate(rows) for c, v in enumerate(row) if not v and c not in empty and (r, c) not in covered]


def headings(table: dict) -> list[int]:
    """Label-only rows drawn across the table because rows of their own follow (not merged by the source)."""
    columns, rows = grid(table)
    if len(columns) < 2:
        return []
    own = {(y, x) for r, c, down, across in table.get("spans") or [] for y in range(r, r + down) for x in range(c, c + across)}
    covered = merges(rows, table.get("spans"))
    return [r for r, row in enumerate(rows) if all((r, c) in covered and (r, c) not in own for c in range(1, len(columns))) and (r, 0) not in own]
