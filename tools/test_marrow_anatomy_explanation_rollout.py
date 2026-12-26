#!/usr/bin/env python3
"""Validate approved bounded Anatomy explanation rollouts against canonical source."""
from __future__ import annotations

import json
import re

from inventory_marrow_explanations import DATA, load_sharded

EXPECTED_CANONICAL_SHA = "f38dc86163ff7ca10b1cfbc72e075724abe7cff5360a8fd642671d1d4eb1d387"
BATCHES = (
    ("explanation_anatomy_ch06_q001_q007_v1.json", 6, 1, 7, "700cde07869068a7d3aadf77dc89d7bd85726530"),
    ("explanation_anatomy_ch06_q008_q018_v1.json", 6, 8, 18, "e01cc0b9a8e62885d29b0c2e7ac6417ce8c96f05"),
    ("explanation_anatomy_ch06_q019_q025_v1.json", 6, 19, 25, "0c57fd4deb0a0ffb6ea57865bef56ac00b52c1e0"),
    ("explanation_anatomy_ch07_q001_q010_v1.json", 7, 1, 10, "105cf02e358d8f869d745e698fc4faa32d777c92"),
    ("explanation_anatomy_ch07_q011_q021_v1.json", 7, 11, 21, "cb3f44b95aca5030b8b72afc9654a1b135ff96de"),
)


def validate_batch(canonical_by_id: dict, legacy_by_id: dict, filename: str, chapter: int, start: int, end: int, base_sha: str) -> None:
    batch = json.loads((DATA / filename).read_text(encoding="utf-8"))
    expected_ids = {f"marrow__ANAT_CH{chapter:02d}_Q{i:03d}" for i in range(start, end + 1)}
    scope = batch["scope"]
    assert scope["subject"] == "Anatomy" and scope["bank"] == "Marrow"
    assert scope["chapterId"] == str(chapter)
    assert scope["questionStart"] == start and scope["questionEnd"] == end
    assert scope["questions"] == end - start + 1
    assert scope["status"] == "approved-rollout"
    assert scope["canonicalBaseSha"] == base_sha
    questions = batch["questions"]
    assert set(questions) == expected_ids
    for qid in expected_ids:
        assert qid in canonical_by_id and qid in legacy_by_id
        source = canonical_by_id[qid]
        assert source == legacy_by_id[qid]
        assert str(source["chapterId"]) == str(chapter)
        assert int(source["questionNumber"]) == int(qid.rsplit("Q", 1)[1])
        cfg = questions[qid]
        assert str(cfg.get("takeaway", "")).strip()
        display = str(cfg.get("displayText", "")).strip()
        assert display
        emphasis = cfg.get("emphasis", [])
        assert 1 <= len(emphasis) <= 4
        assert all(str(anchor) in display for anchor in emphasis)
        correct = int(source["correctOption"])
        wrong = {
            str(option.get("letter") or chr(64 + index)).lower()
            for index, option in enumerate(source["options"], 1)
            if index != correct
        }
        assert len(cfg.get("rationales", {})) == 3
        assert set(cfg["rationales"]) == wrong
        assert all(str(reason).strip() for reason in cfg["rationales"].values())


def validate_reconstruction(questions: dict, canonical_by_id: dict, qid: str, status: str = "needs_manual_review") -> None:
    reconstruction = questions[qid].get("reconstruction", {})
    assert reconstruction.get("status") == status
    for key in ("sourceProblem", "reconstructedContent", "evidenceBasis", "reviewNote"):
        assert str(reconstruction.get(key, "")).strip()
    assert canonical_by_id[qid].get("reviewStatus") == "needs_manual_review"



def validate_learner_wording() -> None:
    """The notes speak to a student about medicine, never about the import; and on a "not / false" question the
    notes on the other options agree that those options are true."""
    audit = re.compile(r"\b(?:source[- ]keyed|source item|source key|printed key|imported (?:item|question|option)|auditability|learner-facing)\b", re.I)
    for path in sorted(DATA.glob("explanation_*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        for qid, cfg in (record.get("questions") or {}).items() if isinstance(record, dict) and isinstance(record.get("questions"), dict) else ():
            if not isinstance(cfg, dict):
                continue
            for text in (cfg.get("takeaway"), cfg.get("displayText"), *(cfg.get("rationales") or {}).values()):
                assert not audit.search(str(text or "")), f"{path.name} {qid}: {text}"
    note = lambda chapter, qid, option: next(json.loads(p.read_text(encoding="utf-8"))["questions"][qid]["rationales"][option] for p in DATA.glob(f"explanation_anatomy_{chapter}_*.json") if qid in json.loads(p.read_text(encoding="utf-8"))["questions"])
    assert "within the carotid triangle" in note("ch29", "marrow__ANAT_CH29_Q006", "b")
    assert "this statement is true" in note("ch31", "marrow__ANAT_CH31_Q004", "b")


def main() -> None:
    validate_learner_wording()
    canonical, canonical_sha = load_sharded("anatomy_ch001_063")
    legacy, _ = load_sharded("anatomy_phase_a")
    assert canonical_sha == EXPECTED_CANONICAL_SHA
    assert len(canonical["questions"]) == 1115
    canonical_by_id = {q["id"]: q for q in canonical["questions"]}
    legacy_by_id = {q["id"]: q for q in legacy["questions"]}
    for args in BATCHES:
        validate_batch(canonical_by_id, legacy_by_id, *args)

    q1_7 = json.loads((DATA / BATCHES[0][0]).read_text(encoding="utf-8"))["questions"]
    q19_25 = json.loads((DATA / BATCHES[2][0]).read_text(encoding="utf-8"))["questions"]
    validate_reconstruction(q1_7, canonical_by_id, "marrow__ANAT_CH06_Q002", "resolved_reconstruction")
    heart = q1_7["marrow__ANAT_CH06_Q002"]
    assert "The order gives answer D" in heart["displayText"]
    assert "1 = bulbus cordis, 2 = sinus venosus, 3 = primitive atrium, and 4 = primitive ventricle" in heart["displayText"]
    assert "not a transcription" in heart["displayText"]
    assert canonical_by_id["marrow__ANAT_CH06_Q002"]["correctOption"] == 4
    nephron = json.loads((DATA / "explanation_anatomy_ch10_q001_q004_v1.json").read_text())["questions"]["marrow__ANAT_CH10_Q004"]
    validate_reconstruction({"marrow__ANAT_CH10_Q004": nephron}, canonical_by_id, "marrow__ANAT_CH10_Q004", "resolved_reconstruction")
    assert "blastema stage → vesicle stage → comma-shaped (C-shaped) stage → S-shaped stage" in nephron["displayText"]
    assert "1 = blastema stage, 2 = comma-shaped stage, 3 = S-shaped stage, and 4 = vesicle stage" in nephron["displayText"]
    assert canonical_by_id["marrow__ANAT_CH10_Q004"]["correctOption"] == 3
    assert set(nephron["rationales"]) == {"a", "b", "d"}
    assert all(anchor in nephron["displayText"] for anchor in nephron["emphasis"])
    q24 = q19_25["marrow__ANAT_CH06_Q024"]
    assert q24["reconstruction"]["status"] == "contextually_reconstructed"
    assert "1 = saccular, 2 = embryonic, 3 = canalicular and 4 = pseudoglandular" in q24["displayText"]
    assert "the printed list is missing" in q24["displayText"]
    assert "2-4-3-1" in q24["displayText"]
    assert canonical_by_id["marrow__ANAT_CH06_Q024"]["reviewStatus"] == "needs_manual_review"

    print(
        "MARROW_ANATOMY_EXPLANATION_ROLLOUT_TEST_OK "
        "chapter6=1-25 chapter7=1-21 count=46 canonical_source=pinned "
        "legacy_equivalence=pinned q2=contextual_reconstruction q24=contextually_reconstructed nephron=source_sequence_repaired"
    )


if __name__ == "__main__":
    main()
