#!/usr/bin/env python3
"""Repeated questions: the folding rules, and that no topic offers a listed repeat."""
from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from question_repeats import RepeatError, fold_repeats, load_repeats

LETTER = re.compile(r"^\(?[A-Da-d][).]\s*")

REWORDED = set("""
biochemistry-q843457
physiology-12-27
physiology-23-49
marrow__PHYS_CH15_Q012
anatomy-q857953
microbiology-15-15
microbiology-17-24
microbiology-17-25
microbiology-17-65
microbiology-31-2
microbiology-33-17
microbiology-37-2
microbiology-37-4
microbiology-37-40
marrow__MICRO_CH25_Q015
pathology-50-7
prepladder-obstetrics-gynaecology-q841944
prepladder-obstetrics-gynaecology-q820589
prepladder-dermatology-q884784-v1
""".split())


def key(q: dict) -> str:
    option = q["options"][int(q["correctOption"]) - 1]
    return re.sub(r"[^a-z0-9]+", "", LETTER.sub("", option["text"] if isinstance(option, dict) else option).lower())


def main() -> None:
    record = {"topics": [{"id": "1", "questionCount": 3}, {"id": "2", "questionCount": 1}],
              "questions": [{"id": i, "chapterId": c} for i, c in (("a", "1"), ("b", "1"), ("c", "1"), ("d", "2"))]}
    one = copy.deepcopy(record)
    assert fold_repeats([one], {"c": "a"}) == 1
    assert [q["id"] for q in one["questions"]] == ["a", "b", "d"] and one["topics"][0]["questionCount"] == 2
    assert one["repeats"] == [{"id": "c", "chapterId": "1", "repeatOf": "a"}]
    for bad in ({"c": "gone"}, {"gone": "a"}, {"c": "a", "a": "b"}, {"d": "a"}):
        try:
            fold_repeats([copy.deepcopy(record)], bad)
        except RepeatError:
            continue
        raise AssertionError(f"must fail: {bad}")

    from build_app_data import marrow_data
    records = json.loads(marrow_data().replace("<\\/", "</"))["records"]
    repeats, by_id = load_repeats(), {}
    for r in records:
        for q in r["questions"] + r.get("repeats", []):
            by_id[q["id"]] = q
        assert not {q["id"] for q in r["questions"]} & set(repeats), r["subject"]
        for topic in r.get("topics") or []:
            if topic.get("questionCount") is not None and r["bank"] == "PrepLadder":
                assert topic["questionCount"] == sum(str(q["chapterId"]) == str(topic["id"]) for q in r["questions"]), topic
    assert len(repeats) >= 290 and sum(len(r.get("repeats", [])) for r in records) == len(repeats)
    # A generic stem ("Match the following") is no proof of a repeat, so the answer and the table must agree too.
    # REWORDED names the reviewed pairs whose answer is the same thing under another spelling, layout or letter.
    apart = [i for i, j in repeats.items() if key(by_id[i]) != key(by_id[j]) and i not in REWORDED]
    assert not apart, apart
    assert not (gone := REWORDED - set(repeats)), gone
    for i, j in repeats.items():
        a, b = (set(re.findall(r"[a-z]{5,}", json.dumps(by_id[x].get("stemTables") or "").lower())) for x in (i, j))
        assert not a or not b or len(a & b) >= 0.75 * min(len(a), len(b)), f"different tables: {i} {j}"
    assert key(by_id["pathology-84-3"]) == key(by_id["pathology-82-23"]) == "ab"
    print(f"QUESTION_REPEATS_TEST_OK repeats={len(repeats)}")


if __name__ == "__main__":
    main()
