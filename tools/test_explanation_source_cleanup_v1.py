#!/usr/bin/env python3
"""Shipped Marrow explanations and stems carry no scanned-OCR debris.

data/marrow/explanation_source_cleanup_v1.json replaces the source-detail text of
explanations whose scan carried figure labels, page markers, OCR bullet glyphs
and broken words; data/marrow/content_hygiene_glyphs_v1.json fixes stems with a
lost glyph. This checks the cleanup still applies and that no shipped text has
those defects again. It also checks the reviewed fact corrections
(data/marrow/note_corrections_v1.json): each one reaches the learner, and
no note still says a question's numbered list is missing after we rebuilt it.
"""
from __future__ import annotations

import json
import re

from marrow_bank_data import (
    DATA, EXPLANATION_CORRECTIONS_PATH, EXPLANATION_REWRITES_PATH, SOURCE_DEBRIS_MARKERS, app_marrow_records, apply_explanation_source_cleanup,
    canonical_source_questions, merged_explanations,
)
from marrow_wording import plain_wording

# Bullets the OCR read as other glyphs, a lost Δ, and the "@" shorthand for "in the".
OCR_BULLET = re.compile(r"^[+¢«*] ", re.M)
LOST_GLYPH = re.compile(r"■| @ ")

# What a note said about a list or figure mapping before the missing part was rebuilt.
STALE_NOTE = re.compile(
    r"not reconstructed|cannot be (?:safely )?decoded|recoverable (?:teaching|correct)|statement mapping is missing"
    r"|figure is required for|no unsupported figure|noted for review",
    re.I,
)


def check_corrections(shipped: dict[str, dict], questions: dict[str, dict]) -> int:
    record = json.loads(EXPLANATION_CORRECTIONS_PATH.read_text(encoding="utf-8"))["questions"]
    rewrites = json.loads(EXPLANATION_REWRITES_PATH.read_text(encoding="utf-8"))
    for qid, entry in record.items():
        cfg, question = shipped[qid], questions[qid]
        wrong = {"abcd"[n] for n in range(4) if n != int(question["correctOption"]) - 1}
        if set(cfg["rationales"]) != wrong or not 1 <= len(cfg["emphasis"]) <= 4:
            raise AssertionError(f"Correction changed the note shape of {qid}")
        for field, edit in entry["notes"].items():
            value = cfg["takeaway"] if field == "takeaway" else cfg["rationales"][field]
            if field == "takeaway" and (qid in rewrites["swapped"] or "takeaway" in rewrites["rewritten"].get(qid, {})):
                continue  # written anew after the correction
            if value != plain_wording(edit["text"]):
                raise AssertionError(f"Correction did not reach the learner: {qid} {field}")
    for qid, cfg in shipped.items():
        for value in (cfg.get("takeaway", ""), cfg.get("displayText", ""), *cfg["rationales"].values()):
            if STALE_NOTE.search(str(value)):
                raise AssertionError(f"Note predates the rebuilt question {qid}: {value[:90]}")
    # A corrected key swaps two printed labels; the keyed letter itself never moves.
    for qid, override in json.loads((DATA / "content_hygiene_answer_key_v1.json").read_text(encoding="utf-8"))["questions"].items():
        question = questions[qid]
        if [o["text"] for o in question["options"]] != override["options"] or question["correctAnswerText"] != override["options"][int(question["correctOption"]) - 1]:
            raise AssertionError(f"Corrected answer key did not ship for {qid}")
    return len(record)


# Wording that speaks to an editor about the source, not to a learner about the subject.
EDITOR_WORDING = re.compile(
    r"\b(?:the|this) source (?:\w+ )?(?:table|figure|states|notes|says|explanation|explains|lists|mentions|does not|also|only)\b"
    r"|\[Figure[^\]]*\]|\bsource[- ]supported\b|\bnot (?:shown|given) in the source\b", re.I)


def check_finished(shipped: dict[str, dict], questions: dict[str, dict], first_year: set[str]) -> int:
    """Every first-year question has a finished note: own words, whole bold phrases, a note for each wrong option."""
    missing = sorted(first_year & set(questions) - set(shipped))
    if missing:
        raise AssertionError(f"First-year questions without a finished explanation: {missing[:5]}")
    for qid, cfg in shipped.items():
        text = str(cfg.get("displayText", ""))
        for value in (cfg.get("takeaway", ""), text, *cfg["rationales"].values()):
            found = EDITOR_WORDING.search(str(value))
            if found:
                raise AssertionError(f"Editor wording reaches the learner in {qid}: {found.group(0)}")
        for phrase in cfg.get("emphasis", []):
            follows = text[text.find(phrase) + len(phrase):][:1]
            if re.search(r"\b(?:the|of|and|or|from|to|in|is|are|by|with|a|an)$", phrase.strip()) and follows not in ".;,:)" or "\n" in phrase:
                raise AssertionError(f"Bold phrase is cut off in {qid}: {phrase}")
    added = json.loads(EXPLANATION_REWRITES_PATH.read_text(encoding="utf-8"))["added"]
    for qid in added:
        cfg, question = shipped[qid], questions[qid]
        if set(cfg["rationales"]) != {"abcd"[n] for n in range(len(question["options"])) if n != int(question["correctOption"]) - 1}:
            raise AssertionError(f"Added explanation does not cover each wrong option: {qid}")
        if any(phrase not in cfg["displayText"] for phrase in cfg["emphasis"]):
            raise AssertionError(f"Added explanation lost a bold phrase: {qid}")
    return len(added)


def main() -> None:
    merged = merged_explanations(canonical_source_questions())
    shipped = apply_explanation_source_cleanup(merged)
    texts = {qid: str(cfg.get("displayText", "")) for qid, cfg in shipped.items() if cfg.get("displayText")}
    for qid, text in texts.items():
        if any(marker in text for marker in SOURCE_DEBRIS_MARKERS) or "MARROW" in text:
            raise AssertionError(f"OCR debris in shipped explanation {qid}")
        if OCR_BULLET.search(text) or LOST_GLYPH.search(text):
            raise AssertionError(f"OCR bullet or lost glyph in shipped explanation {qid}")
        if qid in merged and any(str(p) not in text for p in shipped[qid].get("emphasis", [])):
            raise AssertionError(f"Emphasis anchor missing from cleaned explanation {qid}")

    records = app_marrow_records()
    questions = [q for record in records for q in record["questions"]]
    for q in questions:
        visible = " | ".join([str(q.get("question", ""))] + [str(o.get("text", "")) for o in q.get("options", [])])
        if LOST_GLYPH.search(visible) or "MARROW" in visible:
            raise AssertionError(f"Lost glyph in shipped stem or options {q['id']}")
        if q["id"] not in texts:
            source = str((q.get("structuredExplanation") or {}).get("text", ""))
            if OCR_BULLET.search(source) or LOST_GLYPH.search(source):
                raise AssertionError(f"OCR bullet or lost glyph in shipped source explanation {q['id']}")

    corrected = check_corrections(shipped, {q["id"]: q for q in questions})
    added = check_finished(shipped, {q["id"]: q for q in questions}, set(canonical_source_questions()))
    print(f"EXPLANATION_SOURCE_CLEANUP_OK explanations={len(texts)} questions={len(questions)} corrected={corrected} added={added}")


if __name__ == "__main__":
    main()
