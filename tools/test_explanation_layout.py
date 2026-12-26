#!/usr/bin/env python3
"""Run-on explanations get their headings, points and tables back without a word changing."""
from __future__ import annotations

import copy

from build_app_data import shipped_records
from explanation_layout import LayoutError, apply_layouts, arrange, mend_greek, unglue


def refuses(text: str, layout: str) -> None:
    try:
        arrange(text, layout)
    except LayoutError:
        return
    raise AssertionError(f"accepted {layout!r}")


def main() -> None:
    text = "Innate lacks memory. Innate Acquired Fast Slow"
    blocks, tables = arrange(text, "P 1 / T 2|3; 4|5")
    assert blocks[0]["text"] == "Innate lacks memory." and tables[0]["columns"] == ["Innate", "Acquired"]
    for bad in ("P 1", "P 1-5 / P 5", "P 2 / P 1 / P 3-5", "P 1-4 / X 5", "T 1|2; 3-5"):
        refuses(text, bad)

    # A label that swallowed the next cell; names written that way stay whole.
    assert unglue(["DosageSingle dose", "of 25 μg", "Four"]) == ["Dosage", "Single dose of 25 μg", "Four"]
    assert unglue(["MacConkey agar", "Pink"]) == ["MacConkey agar", "Pink"]
    assert unglue(["GeneXpert", "Fast"]) == ["GeneXpert", "Fast"]
    greek = [{"type": "bullets", "items": [{"text": "Cytokines: TNF-"}]}, {"type": "paragraph", "text": "α, interferons"},
             {"type": "bullets", "items": [{"text": "Next"}]}]
    assert mend_greek(greek) == [{"type": "bullets", "items": [{"text": "Cytokines: TNF-α, interferons"}, {"text": "Next"}]}]

    records = shipped_records()
    before = {q["id"]: (q["question"], q["correctOption"], [o["text"] for o in q["options"]])
              for r in copy.deepcopy(records) for q in r["questions"]}
    changed = apply_layouts(records)
    shown = {q["id"]: q for r in records for q in r["questions"]}
    assert before == {i: (q["question"], q["correctOption"], [o["text"] for o in q["options"]]) for i, q in shown.items()}
    for qid in ("microbiology-38-1", "pathology-84-3", "microbiology-38-8", "microbiology-26-34"):
        body = shown[qid]["structuredExplanation"]
        named = {b.get("table_id") for b in body["blocks"] if b["type"] == "table"}
        assert named and named <= {t["table_id"] for t in body["tables"]}, qid
        assert all(len(row) == len(t["columns"]) for t in body["tables"] for row in t["rows"]), qid
    # A column head printed above the wrong column goes back over its own list.
    organs = [b["text"] for b in shown["microbiology-38-6"]["structuredExplanation"]["blocks"] if b["type"] == "heading"]
    assert organs == ["Primary Lymphoid Organs", "Secondary Lymphoid Organs"], organs
    assert len(shown["pathology-84-3"]["structuredExplanation"]["tables"][0]["rows"]) == 6
    assert shown["microbiology-38-8"]["structuredExplanation"]["tables"][0]["columns"][:3] == ["T Helper Subset", "Key Cytokines", "Major Functions"]
    print(f"EXPLANATION_LAYOUT_TEST_OK changed={changed}")


if __name__ == "__main__":
    main()
