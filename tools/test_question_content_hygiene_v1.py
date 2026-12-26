#!/usr/bin/env python3
"""Behavior and generated-app checks for conservative Marrow learner-text hygiene."""

from pathlib import Path
import base64
import hashlib
import json
import zlib
import subprocess
import tempfile
from app_page import app_source


ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "app/src/main/assets/index.html"
CORE = ROOT / "app/src/main/modules/question_content_hygiene.js"


def main() -> None:
    source = app_source()

    behavior = CORE.read_text(encoding="utf-8") + r'''
const q={
  correctOption:3,
  options:[{text:'Insoluble fibre is fermented in the large intestine'},{text:'Dietary fibre provides a significant source of energy'},{text:'Soluble fibre helps lower LDL cholesterol'},{text:'Soluble fibre promotes bowel movements'}],
  explanation:`Correct answer: C) Soluble fiber helps lower LDL cholesterol
Explanation:

  Soluble fiber                                                 Insoluble fiber

  Lower LDL cholesterol levels by increasing bile acid          Adds bulk and promotes bowel movements. (Option D)
  excretion and interfering with bile acid reabsorption         Passes through the digestive tract largely unchanged
  Fermented in the large intestine to short-chain fatty acids   (Option A) Ex: whole wheat, walnuts, chickpeas, etc`
};
const takeaway=nkSourceTakeaway(q);
// The takeaway never adds a "This occurs by ..." of its own: the nearest table cell with "by" was often about something else.
if(takeaway!=='Soluble fibre helps lower LDL cholesterol.')throw new Error(takeaway);
const take=(answer,explanation)=>nkSourceTakeaway({question:'Which is it?',correctOption:1,options:[{text:answer}],explanation});
const lists=take('Mast cells release histamine','The reaction is immediate.\n\n• Mast cells release mediators:\n\nReferences: Robbins & Cotran on mast cells and histamine, 10th Edition');
if(lists!=='Mast cells release histamine.')throw new Error('A list opening or a source line became the takeaway: '+lists);
const cut=take('Negative selection of self-reactive cells','1. Positive selection keeps cells that see MHC\n\n2. Negative selection removes self-reactive cells by apoptosis\n\n3. Mature cells leave');
if(cut!=='Negative selection removes self-reactive cells by apoptosis.')throw new Error('List number or neighbour leaked: '+cut);
const wrongs=take('Urea clearance','Dialysis dose is measured by the clearance of urea in the dialysate.\nWhy it matters: it guides the prescription and the time on the machine.\n\nIncorrect Options:\n\nCreatinine clearance and urea clearance are not the same as dose.');
if(!/^Dialysis dose is measured/.test(wrongs))throw new Error('Wrong-option note became the takeaway: '+wrongs);
if(/adds bulk|bowel movements/i.test(takeaway))throw new Error('Opposite table column leaked into takeaway');
// A negatively worded stem keys the false statement: it must never become the takeaway.
const except={question:'Choose the incorrect statement regarding spontaneous gas gangrene :',correctOption:3,
  options:[{text:'It is also known as nontraumatic gas gangrene'},{text:'It is often a mixed infection'},{text:'It is a clinical diagnosis & hematological investigations play little role'},{text:'Mortality approaches 100%'}],
  explanation:'When spontaneous gas gangrene is suspected, blood should be cultured as bacteremia usually precedes cutaneous manifestations by several hours.'};
if(nkSourceTakeaway(except)!=='')throw new Error('Negative stem restated its false keyed choice: '+nkSourceTakeaway(except));
if(take('Exenatide','However, exenatide is given by injection twice a day in adults.')!=='Exenatide is given by injection twice a day in adults.')throw new Error('Takeaway kept its linking word');
if(take('Pretracheal fascia','It is the layer of pretracheal fascia that splits around the gland. Pretracheal fascia also forms the ligament of Berry.')!=='Pretracheal fascia also forms the ligament of Berry.')throw new Error('Takeaway about an unnamed it');
if(nkSourceTakeaway({...except,question:'Which is true regarding spontaneous gas gangrene?'})!=='It is a clinical diagnosis & hematological investigations play little role.')throw new Error('Positive stem lost its answer fallback');
const dirty='Which statement is accurate?\nPrepladder X Qbank • Biochemistry       Page 12 of 966';
if(nkCleanQuestionStem(dirty)!=='Which statement is accurate?')throw new Error(nkCleanQuestionStem(dirty));

const plain='The set {A, B} and Na+/K+ ATPase are physiologic notation.';
if(nkSanitizeMarrowText(plain)!==plain)throw new Error('Legitimate brace/medical notation changed');
const malformed='{"text":"keep this malformed"';
if(nkSanitizeMarrowText(malformed)!==malformed)throw new Error('Malformed/non-whole JSON was modified');
if(nkSanitizeMarrowText('{"text":"Clean learner text"}')!=='Clean learner text')throw new Error('Single JSON wrapper not decoded');
const twice=JSON.stringify(JSON.stringify({text:'Double encoded learner text'}));
if(nkSanitizeMarrowText(twice)!=='Double encoded learner text')throw new Error('Double JSON wrapper not decoded');
const rich={type:'doc',content:[{type:'paragraph',content:[{type:'text',text:'First sentence.'}]},{type:'paragraph',content:[{type:'text',text:'Second sentence.'}]}]};
if(nkSanitizeMarrowText(rich)!=='First sentence.\nSecond sentence.')throw new Error('Structured rich text not flattened safely');
const array='[{"text":"Alpha"},{"text":"Beta"}]';
if(nkSanitizeMarrowText(array)!=='Alpha\nBeta')throw new Error('Serialized text array not decoded');

const marrow={
  id:'marrow__PHYSIO_CH07_Q999',
  question:'{"text":"Stem"}',
  options:[{text:'{"text":"Option A"}',explanation:'{"text":"Option reason"}'},{text:'Normal option'}],
  explanation:'{"content":[{"text":"Explanation line"}]}',
  correctAnswerText:'{"text":"Correct answer"}',
  structuredExplanation:{text:'{"text":"Structured detail"}',blocks:[{type:'paragraph',content:{text:'Block detail'}}],tables:[],figures:[]}
};
nkSanitizeMarrowQuestion(marrow);
if(marrow.question!=='Stem'||marrow.options[0].text!=='Option A'||marrow.options[0].explanation!=='Option reason'||marrow.options[1].text!=='Normal option'||marrow.explanation!=='Explanation line'||marrow.correctAnswerText!=='Correct answer'||marrow.structuredExplanation.text!=='Structured detail'||marrow.structuredExplanation.blocks[0].content!=='Block detail')throw new Error(JSON.stringify(marrow));
const once=JSON.stringify(marrow);
nkSanitizeMarrowQuestion(marrow);
if(JSON.stringify(marrow)!==once)throw new Error('Sanitizer is not idempotent');
console.log('QUESTION_CONTENT_HYGIENE_BEHAVIOR_OK');
'''
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8") as handle:
        handle.write(behavior)
        handle.flush()
        subprocess.run(["node", handle.name], check=True)

    assets = ROOT / "app/src/main/assets"
    base_line = (assets / "qbank_data.js").read_text(encoding="utf-8").strip()
    subjects_line = (assets / "subjects_qbank_data.js").read_text(encoding="utf-8").strip()
    assert base_line.startswith("window.QBANK_DATA = ") and subjects_line.startswith("window.SUBJECT_QBANK_DATA=")
    base = json.loads(base_line[base_line.find("{") : base_line.rfind(";")])
    subjects = json.loads(subjects_line[subjects_line.find("{") : subjects_line.rfind(";")])
    questions = list(base.get("questions", []))
    for subject in subjects.get("subjects", []):
        for topic in subject.get("topics", []):
            questions.extend(q for q in topic.get("questions", []) if q)
    contaminated = [q["id"] for q in questions if "prepladder" in str(q.get("question", "")).lower()]
    if len(contaminated) != 78:
        raise SystemExit(f"Expected 78 known source-contaminated stems, found {len(contaminated)}")
    print(f"QUESTION_CONTENT_HYGIENE_OK questions={len(questions)} cleaned_stems={len(contaminated)}")


    marrow_records = []
    for prefix in ("anatomy_ch001_063", "biochemistry_ch001_028", "physiology_ch001_043"):
        parts = sorted((ROOT / "data/marrow").glob(f"{prefix}.zlib.b64.part*"))
        raw = zlib.decompress(
            base64.b64decode("".join(part.read_text(encoding="utf-8").strip() for part in parts))
        )
        marrow_records.append(json.loads(raw.decode("utf-8")))

    override_paths = (
        ROOT / "data/marrow/content_hygiene_overrides_v1.json",
        ROOT / "data/marrow/content_hygiene_nerve_ch6_q01_17_v1.json",
        ROOT / "data/marrow/content_hygiene_nerve_ch6_q18_34_v1.json",
        ROOT / "data/marrow/content_hygiene_phys_ch09_10_v1.json",
        ROOT / "data/marrow/content_hygiene_phys_ch11_12_v1.json",
        ROOT / "data/marrow/content_hygiene_phys_watermark_v1.json",
    )
    # Unranged manifests: how many questions each holds, and the chapters it may touch.
    override_scopes = {
        "content_hygiene_overrides_v1.json": (65, {"5", "7", "8"}),
        "content_hygiene_phys_watermark_v1.json": (38, {"8", "13", "28"}),
    }
    override_ranges = {
        "content_hygiene_nerve_ch6_q01_17_v1.json": ((6, 1, 17),),
        "content_hygiene_nerve_ch6_q18_34_v1.json": ((6, 18, 34),),
        "content_hygiene_phys_ch09_10_v1.json": ((9, 1, 27), (10, 1, 18)),
        "content_hygiene_phys_ch11_12_v1.json": ((11, 1, 21), (12, 1, 23)),
    }
    source_by_id = {
        str(question.get("id", "")): question
        for record in marrow_records
        for question in record.get("questions", [])
    }
    applied_ids = set()
    for path in override_paths:
        overrides = json.loads(path.read_text(encoding="utf-8"))
        override_questions = overrides.get("questions", {})
        ranges = override_ranges.get(path.name)
        expected_count = sum(end - start + 1 for _, start, end in ranges) if ranges else override_scopes[path.name][0]
        if len(override_questions) != expected_count or not set(override_questions).issubset(source_by_id):
            raise SystemExit(f"Expected {expected_count} source-backed Physiology overrides in {path.name}")
        if ranges:
            expected_ids = {
                f"marrow__PHYS_CH{chapter:02d}_Q{number:03d}"
                for chapter, start, end in ranges for number in range(start, end + 1)
            }
            if set(override_questions) != expected_ids or not overrides.get("sourcePdfSha256"):
                raise SystemExit(f"Physiology override range/source identity mismatch: {path.name}")
        if applied_ids & set(override_questions):
            raise SystemExit(f"Duplicate content override IDs in {path.name}")
        source_payload = [
            {
                "id": qid,
                "question": source_by_id[qid].get("question"),
                "options": [option.get("text") for option in source_by_id[qid].get("options", [])],
            }
            for qid in sorted(override_questions)
        ]
        fingerprint = hashlib.sha256(
            json.dumps(source_payload, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode("utf-8")
        ).hexdigest()
        if fingerprint != overrides.get("sourceFingerprint"):
            raise SystemExit(f"Physiology content override source fingerprint changed: {path.name}")
        if overrides.get("sourcePdfSha256"):
            pdf = ROOT / "data/marrow/source_pdfs/physiologyed8.pdf"
            if hashlib.sha256(pdf.read_bytes()).hexdigest() != overrides["sourcePdfSha256"]:
                raise SystemExit(f"Physiology source PDF changed: {path.name}")
        for qid, override in override_questions.items():
            source_question = source_by_id[qid]
            allowed_chapters = {str(chapter) for chapter, _, _ in ranges} if ranges else override_scopes[path.name][1]
            if source_question.get("subject") != "Physiology" or str(source_question.get("chapterId")) not in allowed_chapters:
                raise SystemExit(f"Content override escaped reviewed scope: {qid}")
            values = [override.get("question"), *(override.get("options") or [])]
            if len(values) != 5 or any(not isinstance(value, str) or not value.strip() for value in values):
                raise SystemExit(f"Content override has an empty/non-string learner value: {qid}")
            forbidden = ("[object Object]", '{"text"', '{"type"', '"content":', "```")
            if any(marker in value for value in values for marker in forbidden):
                raise SystemExit(f"Content override still contains serialized/code leakage: {qid}")
            source_question["question"] = override["question"].strip()
            for option, value in zip(source_question.get("options", []), override["options"]):
                option["text"] = value.strip()
            correct = int(source_question.get("correctOption", 0))
            source_question["correctAnswerText"] = override["options"][correct - 1].strip()
        applied_ids.update(override_questions)
    print(
        "MARROW_REVIEWED_CONTENT_OVERRIDES_OK "
        f"questions={len(applied_ids)} manifests={len(override_paths)}"
    )
    corpus_behavior = (
        CORE.read_text(encoding="utf-8")
        + "\nconst records="
        + json.dumps(marrow_records, ensure_ascii=False, separators=(",", ":"))
        + r""";
const leak=(value)=>{
  const text=String(value??'').trim();
  if(text.includes('[object Object]'))return true;
  if(!nkWholeJsonCandidate(text))return false;
  try{JSON.parse(text);return true;}catch(_error){return false;}
};
let fields=0;
for(const record of records){
  for(const question of record.questions||[]){
    nkSanitizeMarrowQuestion(question);
    const values=[question.question,question.explanation,question.correctAnswerText];
    const structured=question.structuredExplanation;
    if(structured&&typeof structured==='object'){
      values.push(structured.text,structured.content);
      for(const block of structured.blocks||[])values.push(block?.text,block?.content,block?.label,block?.title);
    }
    for(const option of question.options||[])values.push(option?.text,option?.explanation,option?.rationale,option?.whyWrong,option?.whyCorrect);
    for(const value of values){
      if(value===undefined||value===null)continue;
      fields++;
      if(typeof value!=='string'||leak(value))throw new Error('Learner serialization leak after sanitation: '+question.id+' '+JSON.stringify(value).slice(0,240));
    }
  }
}
if(records.reduce((n,record)=>n+(record.questions||[]).length,0)!==2711)throw new Error('Canonical Marrow corpus count changed');
console.log('MARROW_CONTENT_CORPUS_HYGIENE_OK questions=2711 fields='+fields);
"""
    )
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8") as handle:
        handle.write(corpus_behavior)
        handle.flush()
        subprocess.run(["node", handle.name], check=True)

    if CORE.read_text(encoding="utf-8").rstrip() not in source:
        raise SystemExit("Shipped app must carry the content hygiene core verbatim")
    required = [
        "function nkSanitizeMarrowText(value)",
        "function nkSanitizeMarrowStructuredExplanation(value)",
        "function nkSanitizeMarrowQuestion(question)",
        "function nkCleanQuestionStem(value)",
        "function nkTableTakeaway(lines,tokens,answer)",
        "SUBJECTS.forEach(record=>[...(record.questions||[]),...(record.repeats||[])].forEach(question=>nkSanitizeMarrowQuestion(question)))",
    ]
    for marker in required:
        if marker not in source:
            raise SystemExit(f"Generated content hygiene marker missing: {marker}")
    if source.count("NK_QUESTION_CONTENT_HYGIENE_V1_START") != 1 or source.count("NK_QUESTION_CONTENT_HYGIENE_V1_END") != 1:
        raise SystemExit("Generated app must contain exactly one hygiene marker pair")

    if "const MARROW_DATA = " not in source:
        raise SystemExit("Shipped app must register the generated Marrow bank")
    generated_bank_hooks = source.count("(record.questions||[]).forEach(question=>{\n      nkSanitizeMarrowQuestion(question);")
    if generated_bank_hooks != 2:
        raise SystemExit(f"Post-Marrow app must sanitize both generated bank registry paths; found {generated_bank_hooks}")
    print(f"QUESTION_CONTENT_HYGIENE_INTEGRATION_OK: phase=post-marrow generated_bank_hooks={generated_bank_hooks}")


if __name__ == "__main__":
    main()
