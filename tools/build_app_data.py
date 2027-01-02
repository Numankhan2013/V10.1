#!/usr/bin/env python3
"""Assemble the app page and write the question data into it.

app/src/main/assets/index.html is the app's source: markup, styles and scripts,
edited directly. Its larger features live in app/src/main/modules/ and are put
in place at their `/* @module <file> */` markers (tools/app_page.py). Data it
embeds is generated from data/ and replaced here, each at a
`__NK_DATA_<NAME>__` token, so a data change never needs a code change:

  SUBJECT_QBANK_DATA, QBANK_DATA   assets/subjects_qbank_data.js, qbank_data.js
  MARROW_DATA                      data/marrow expanded banks + reviewed overrides,
                                   plus the PrepLadder Microbiology, Pathology and
                                   Pharmacology text banks
  MARROW_EXPLANATION_GOLD          data/marrow approved explanation batches
  MARROW_TOPIC_TAXONOMY            data/marrow/topic_index_taxonomy.json
  MARROW_VISIBLE_TOPIC_ORDER       the same taxonomy, in learner order
  TOPIC_SECTIONS                   data/topic_sections.json
  UWORLD_SCRIPTS                   one <script> per UWorld collection file

It also writes the generated data files those tokens point at (UWorld
collections, Marrow figures). Every token must be replaced; any token left over
fails the build.

  python3 tools/build_app_data.py            # assemble and fill the page into build/app/
  python3 tools/build_app_data.py --check    # list the tokens without writing
  python3 tools/build_app_data.py --out PATH # write the filled page somewhere else

The source page is never overwritten: it is a template with data tokens, and
the filled page is what ships.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
from pathlib import Path

from app_page import assemble

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "app/src/main/assets"
HTML = ASSETS / "index.html"
BUILT = ROOT / "build/app/index.html"
TOKEN = re.compile(r"__NK_DATA_([A-Z_]+?)__")


def js_json(value, ascii_only: bool = False) -> str:
    """JSON that is safe inside an inline <script>."""
    return json.dumps(value, ensure_ascii=ascii_only, separators=(",", ":")).replace("</", "<\\/")


def asset_script(name: str) -> str:
    return (ASSETS / name).read_text(encoding="utf-8").strip()


def shipped_records() -> list[dict]:
    """Every structured bank with its reviewed corrections, before layouts and folding."""
    from marrow_bank_data import app_marrow_records, load_expanded_bank, validate_biochemistry_batches
    records = app_marrow_records()
    # Explanation batches are keyed to the canonical source, which keeps the
    # withdrawn questions; validate against that record, not the filtered app one.
    validate_biochemistry_batches(load_expanded_bank("biochemistry_ch001_028", "Biochemistry")[0])
    # PrepLadder Microbiology, Pathology, Pharmacology, Biochemistry, Physiology and Anatomy
    # (2025 editions) have structured text explanations, so they travel with the Marrow
    # records; the app files them under PrepLadder by their bank.
    from build_prepladder_microbiology_bank import app_record
    from build_prepladder_pathology_bank import app_record as pathology_record
    from build_prepladder_pharmacology_bank import app_record as pharmacology_record
    from build_prepladder_biochemistry_bank import app_record as biochemistry_record
    from build_prepladder_physiology_bank import app_record as physiology_record
    from build_prepladder_anatomy_bank import app_record as anatomy_record
    # Marrow QBank subjects from the Marrow web export (Second Prof Pathology and
    # Pharmacology, Third and Final Prof): Marrow banks beside any PrepLadder one.
    from marrow_qbank_bank import app_records as marrow_qbank_records
    # PrepLadder Version XI from the web exports: the questions the six PDF banks lack join
    # their lessons, and the Third and Final Prof subjects are PrepLadder banks of their own.
    from prepladder_qbank_bank import app_records as prepladder_qbank_records, merged_record
    banks = {"microbiology": app_record(), "pathology": pathology_record(), "pharmacology": pharmacology_record(),
             "biochemistry": biochemistry_record(), "physiology": physiology_record(), "anatomy": anatomy_record()}
    shipped = (records + [titled(merged_record(slug, base)) for slug, base in banks.items()]
               + marrow_qbank_records() + [titled(r) for r in prepladder_qbank_records()])
    # Where a source would teach something wrong, the reviewed ledger corrects it.
    from source_corrections import apply_corrections
    print("SOURCE_CORRECTIONS_OK " + " ".join(f"{k}={v}" for k, v in apply_corrections(shipped).items()))
    return shipped


def marrow_data() -> str:
    shipped = shipped_records()
    # Run-on explanations get their headings, points and tables back (words unchanged).
    from explanation_layout import apply_layouts
    print(f"EXPLANATION_LAYOUTS_OK runs={apply_layouts(shipped)}")
    from source_corrections import FACTS, apply_corrections, load_ledger, mend_key_labels
    print(f"KEY_LABELS_OK mended={mend_key_labels(shipped)}")
    # Tables with cells the source merged, left blank or shifted are made whole.
    from table_fills import apply_fills
    print("TABLE_FILLS_OK tables=%d picture_rows=%d" % apply_fills(shipped))
    print("FACT_CORRECTIONS_OK " + " ".join(f"{k}={v}" for k, v in apply_corrections(shipped, load_ledger(FACTS)).items()))
    # A question printed twice is offered once; the repeat stays reachable by its ID.
    from question_repeats import fold_repeats
    print(f"QUESTION_REPEATS_OK folded={fold_repeats(shipped)}")
    return js_json({"records": shipped})


ROMAN = re.compile(r"\b(?:Ii|Iii|Iv|Vi|Vii|Viii|Ix)\b")

PYQ_TITLE = "Previous Year Questions"


def titled(record: dict) -> dict:
    """PrepLadder lesson titles a learner can tell apart: "Part II" not "Part Ii", and a section's repeated
    "Previous Year Questions" lessons named after it and numbered ", Part 1", ", Part 2" in their order."""
    topics = record.get("topics") or []
    before = {str(t["id"]): t["title"] for t in topics}
    names = {str(t["id"]): ROMAN.sub(lambda m: m.group(0).upper(), t["title"]) for t in topics}
    seen = collections.Counter((t.get("section"), names[str(t["id"])]) for t in topics)
    part: collections.Counter = collections.Counter()
    for t in topics:
        key = (t.get("section"), names[str(t["id"])])
        if seen[key] > 1:
            part[key] += 1
            names[str(t["id"])] = f"{key[1]}, Part {part[key]}"
        if names[str(t["id"])].startswith(PYQ_TITLE) and t.get("section"):
            names[str(t["id"])] = names[str(t["id"])].replace(PYQ_TITLE, f"{PYQ_TITLE}: {t['section']}", 1)
        t["title"] = names[str(t["id"])]
    for q in record.get("questions") or []:
        cid = str(q.get("chapterId"))
        for field in ("chapter", "topic"):
            if cid in names and q.get(field) == before[cid]:
                q[field] = names[cid]
    return record


def marrow_explanation_gold() -> str:
    from marrow_bank_data import apply_explanation_source_cleanup, canonical_source_questions, merged_explanations
    return js_json(apply_explanation_source_cleanup(merged_explanations(canonical_source_questions())))


def marrow_taxonomy() -> dict:
    return json.loads((ROOT / "data/marrow/topic_index_taxonomy.json").read_text(encoding="utf-8"))["subjects"]


def marrow_topic_taxonomy() -> str:
    runtime = {subject: {"sectionOrder": cfg["sectionOrder"], "topics": {str(topic["id"]): topic for topic in cfg["topics"]}}
               for subject, cfg in marrow_taxonomy().items()}
    return json.dumps(runtime, separators=(",", ":"))


def marrow_visible_topic_order() -> str:
    def visible(config: dict) -> list[str]:
        topics = config.get("topics", [])
        order = [str(item["id"]) for section in config.get("sectionOrder", []) for item in topics if item.get("section") == section]
        known = set(order)
        return order + [str(item["id"]) for item in topics if str(item["id"]) not in known]
    return js_json({subject: visible(config) for subject, config in marrow_taxonomy().items()})


def topic_sections() -> str:
    return json.dumps(json.loads((ROOT / "data/topic_sections.json").read_text())["sections"], separators=(",", ":"))


def uworld_scripts() -> str:
    from uworld_app_data import write_collections
    return "".join(f'<script src="{name}"></script>\n' for name in write_collections())


def release_marrow_figures() -> None:
    from marrow_images import release
    release(ROOT / "data/marrow/images/registry.json")
    from microbiology_visuals import release as release_microbiology
    release_microbiology()
    from build_prepladder_microbiology_bank import release as release_prepladder_microbiology
    release_prepladder_microbiology()
    from build_prepladder_pathology_bank import release as release_prepladder_pathology
    release_prepladder_pathology()
    from build_prepladder_pharmacology_bank import release as release_prepladder_pharmacology
    release_prepladder_pharmacology()
    from build_prepladder_biochemistry_bank import release as release_prepladder_biochemistry
    release_prepladder_biochemistry()
    from build_prepladder_physiology_bank import release as release_prepladder_physiology
    release_prepladder_physiology()
    from build_prepladder_anatomy_bank import release as release_prepladder_anatomy
    release_prepladder_anatomy()
    from marrow_qbank_bank import release as release_marrow_qbank
    release_marrow_qbank()
    from prepladder_qbank_bank import release as release_prepladder_qbank
    release_prepladder_qbank()


BUILDERS = {
    "SUBJECT_QBANK_DATA": lambda: asset_script("subjects_qbank_data.js"),
    "QBANK_DATA": lambda: asset_script("qbank_data.js"),
    "MARROW_DATA": marrow_data,
    "MARROW_EXPLANATION_GOLD": marrow_explanation_gold,
    "MARROW_TOPIC_TAXONOMY": marrow_topic_taxonomy,
    "MARROW_VISIBLE_TOPIC_ORDER": marrow_visible_topic_order,
    "TOPIC_SECTIONS": topic_sections,
    "UWORLD_SCRIPTS": uworld_scripts,
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="report the tokens in index.html without writing")
    parser.add_argument("--out", type=Path, default=BUILT,
                        help="where to write the filled page; the source page is never overwritten")
    args = parser.parse_args()
    page = assemble(HTML.read_text(encoding="utf-8"))
    found = TOKEN.findall(page)
    unknown = sorted(set(found) - set(BUILDERS))
    missing = sorted(set(BUILDERS) - set(found))
    if unknown or missing:
        raise SystemExit(f"index.html data tokens do not match the builders: unknown={unknown} missing={missing}")
    if args.check:
        print("APP_DATA_TOKENS_OK " + " ".join(f"{name}x{found.count(name)}" for name in BUILDERS))
        return
    release_marrow_figures()
    values = {name: build() for name, build in BUILDERS.items()}
    page = TOKEN.sub(lambda m: values[m.group(1)], page)
    out = args.out if args.out.is_absolute() else ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(f"APP_DATA_OK tokens={len(found)} kb={len(page.encode()) / 1024:.0f} out={out}")


if __name__ == "__main__":
    main()
