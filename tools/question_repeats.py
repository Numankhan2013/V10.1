#!/usr/bin/env python3
"""Questions the banks print twice.

A newer PrepLadder edition reworded or respelled some questions, so the earlier
copy was not recognised and stayed at the end of its topic; the Previous Year
sections also print some questions more than once. data/question_repeats.json
names each repeat and the copy that stays: {"<repeat id>": "<kept id>"}.

A repeat leaves its topic, so no list, test, search or count offers it. It still
ships, in its record's "repeats", because past results, saved sessions, notes
and bookmarks point at its ID. Only repeats inside one bank and subject are
listed, and a lesson question that a Previous Year section also prints stays in
both: that section is meant to be complete.
"""
from __future__ import annotations

import collections
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "data/question_repeats.json"


class RepeatError(RuntimeError):
    pass


def load_repeats() -> dict[str, str]:
    return json.loads(LEDGER.read_text(encoding="utf-8"))


def offered(record: dict) -> dict:
    """One bank record as the app offers it, its own repeats folded away."""
    ids = {str(q.get("id")) for q in record.get("questions") or []}
    fold_repeats([record], {i: kept for i, kept in load_repeats().items() if i in ids})
    return record


def fold_repeats(records: list[dict], repeats: dict[str, str] | None = None) -> int:
    """Move every listed repeat from its record's questions to its repeats, in place."""
    repeats = load_repeats() if repeats is None else repeats
    chained = sorted(set(repeats) & set(repeats.values()))
    if chained:
        raise RepeatError(f"kept questions that are repeats themselves: {chained[:5]}")
    moved = 0
    for record in records:
        questions = record.get("questions") or []
        ids = {str(q.get("id")) for q in questions}
        gone = [q for q in questions if str(q.get("id")) in repeats]
        if not gone:
            continue
        lost = [q["id"] for q in gone if repeats[str(q["id"])] not in ids]
        if lost:
            raise RepeatError(f"the copy that stays is not in the same bank and subject: {lost[:5]}")
        record["questions"] = [q for q in questions if str(q.get("id")) not in repeats]
        record["repeats"] = [{**q, "repeatOf": repeats[str(q["id"])]} for q in gone]
        moved += len(gone)
        left = collections.Counter(str(q.get("chapterId")) for q in record["questions"])
        touched = {str(q.get("chapterId")) for q in gone}
        for topic in record.get("topics") or []:
            if str(topic["id"]) in touched:
                if not left[str(topic["id"])]:
                    raise RepeatError(f"topic {topic['id']} would be empty")
                topic["questionCount"] = left[str(topic["id"])]
    if moved != len(repeats):
        raise RepeatError(f"{len(repeats) - moved} listed repeats are not in the banks")
    return moved
