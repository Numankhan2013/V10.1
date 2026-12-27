#!/usr/bin/env python3
"""No learner meets an explanation table with a cell nobody looked at.

Every empty cell left after merging (tools/table_gaps.py) and every label drawn as a heading row is listed in
data/table_fills_v1.json as reviewed: the ends of unequal lists, corners, and the indent of a sub-stage.
A new one here means a table lost cells again: complete it under `tables`, or, when it is right, list it.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_app_data import marrow_data
from table_fills import FILLS, FillError, drop_pictures, fill
from table_gaps import gaps, headings


def check_steps() -> None:
    table = {"columns": ["Fibre", "Myelin", "Use"], "rows": [["Aα", "Myelinated", "Motor"], ["Aβ", "", ""], ["Touch", "Fine", ""], ["Image", "", ""]]}
    fill(table, {"up": ["1,1"], "set": {"1,2": "Pressure"}, "shift": [2]})
    assert table["rows"] == [["Aα", "Myelinated", "Motor"], ["Aβ", "", "Pressure"], ["", "Touch", "Fine"], ["Image", "", ""]]
    assert table["spans"] == [[0, 1, 2, 1]] and gaps(table) == [(3, 1), (3, 2)]
    assert drop_pictures(table) and len(table["rows"]) == 3 and table["spans"] == [[0, 1, 2, 1]] and not gaps(table)
    for wrong in ({"set": {"0,1": "x"}}, {"up": ["0,1"]}, {"edit": {"0,1": [["Unmyelinated", "x"]]}}, {"layout": [["0,0"]]}, {"heading": [0]}, {"st": {}}):
        try:
            fill(json.loads(json.dumps(table)), wrong)
        except FillError:
            continue
        raise AssertionError(f"{wrong} should not fit")


def main() -> None:
    check_steps()
    ledger = json.loads(FILLS.read_text(encoding="utf-8"))
    blank, heading, seen = {}, {}, 0
    for record in json.loads(marrow_data())["records"]:
        for q in record["questions"]:
            for i, table in enumerate((q.get("structuredExplanation") or {}).get("tables") or []):
                seen += 1
                if found := gaps(table):
                    blank[f"{q['id']}#{i}"] = " ".join(f"{r},{c}" for r, c in found)
                if found := headings(table):
                    heading[f"{q['id']}#{i}"] = " ".join(map(str, found))
    for name, found in (("leftBlank", blank), ("headingRows", heading)):
        known = ledger[name]
        new = {k: v for k, v in found.items() if known.get(k) != v}
        assert not new, f"{name}: not reviewed yet: {dict(list(new.items())[:8])}"
        assert not (gone := sorted(set(known) - set(found))), f"{name}: listed, but complete now: {gone[:8]}"
    print(f"TABLE_FILLS_TEST_OK tables={seen} completed={len(ledger['tables'])} blank_reviewed={len(blank)} headings={len(heading)}")


if __name__ == "__main__":
    main()
