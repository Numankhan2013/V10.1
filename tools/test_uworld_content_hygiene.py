"""Protect the observed screenshot leakage and recoveries across every collection."""
from copy import deepcopy
from pathlib import Path
import json
import re
from uworld_collections import bank_records, COLLECTIONS
from uworld_content_hygiene import validate_display, display_texts
from uworld_reviewed_document import record_hash, figures

ROOT = Path(__file__).resolve().parents[1]


def main():
    banks = bank_records()
    questions = {q['id']: q for b in banks for q in b['questions']}
    for q in questions.values():
        validate_display(q['uworldDocument'])
        assert 'uworldTranscript' not in q
        assert 'source_page_ocr' not in q['uworldSource']
        assert q['explanation'] == q['uworldSource']['explanation']['text']
        for node in q['uworldDocument'].get('question_blocks', []):
            if node['type'] == 'table':
                assert all(cell in q['question'] for row in [node['columns']] + node['rows'] for cell in row)
        for node in q['uworldDocument']['explanation']:
            if node['type'] == 'table':
                assert all(cell in q['explanation'] for row in [node['columns']] + node['rows'] for cell in row)
        assert not any(fragment in q['explanation'] for fragment in ['Ela»', 'alee mme', 'Original OCR'])
    first = next(iter(questions.values()))['uworldDocument']
    for mutate in [
        lambda d: d['explanation'].append({'type': 'paragraph', 'text': 'Answered correctly 96% Time Spent 14 secs'}),
        lambda d: d['options'][0].update(text='Yolk sac tumor Correct answer 96%'),
        lambda d: d['explanation'].append({'type': 'table', 'columns': ['One'], 'rows': [['Exhibit Display']]}),
        lambda d: d.update(question='Gene schematic t,..._cAA _ :r ___ TA_I_A'),
        lambda d: d['explanation'].extend([{'type':'paragraph','text':' '.join('word'+str(i) for i in range(40))}] * 2),
        lambda d: d['explanation'].append({'type': 'paragraph', 'text': 'GMP OUWorld Gout'}),
        lambda d: d['explanation'].append({'type': 'paragraph', 'text': 'USMLEWorld explanation'}),
        lambda d: d['explanation'].append({'type': 'paragraph', 'text': 'TXA2. <euworld Peptic ulcers'}),
        lambda d: d['explanation'].append({'type': 'paragraph', 'text': 'UWon1d note'}),
        lambda d: d['explanation'].append({'type': 'paragraph', 'text': 'UWorld, LLC'}),
    ]:
        bad = deepcopy(first); mutate(bad)
        try:
            validate_display(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('Screenshot debris or overlap accepted')
    # Scientific inequality, nomenclature, brackets and plain UWorld must not be censored.
    safe = deepcopy(first)
    safe['explanation'] = [{'type':'paragraph','text':'Age <25; β-hCG >100,000 mIU/mL; Cl−; [GnRH]; 45,X/46,XX. A correct response to therapy. UWorld 2024 · Source reviewed.'}]
    validate_display(safe)
    assert questions['UWORLD_20083']['options'][-1]['text'] == 'Yolk sac tumor'
    assert questions['UWORLD_1096']['options'][-1]['text'] == 'Staphylococcus saprophyticus'
    assert 'often caused by infection with HPV types 1-4' in questions['UWORLD_869']['explanation']
    assert 'douching-induced epithelial injury' in questions['UWORLD_869']['explanation']
    assert 'mesoderm, and endoderm' in questions['UWORLD_1928']['explanation']
    assert 'papillae composed of epithelial and myoepithelial cells' in questions['UWORLD_21642']['explanation']
    assert 'high-flow (nonischemic) priapism' in questions['UWORLD_19695']['explanation']
    gene = questions['uw2024_biochem_12263']
    assert 'β-globin' in gene['question'] and 't,..._cAA' not in gene['question']
    assert '13-globin' not in gene['explanation'] and 'β-globin chain production' in gene['explanation']
    assert gene['uworldDocument']['question_blocks'][-1]['text'].startswith('The base sequence indicated')
    ledger = json.loads((ROOT / 'data/uworld/display_repairs_v1.json').read_text())
    raw_docs = {d['id']: d for p in list((ROOT/'data/uworld/reviewed').glob('*/batch-*.json')) +
                list((ROOT/'data/uworld/prepared').glob('*/reviewed/batch-*.json'))
                for d in json.loads(p.read_text())['records']}
    repairs = {r['id']: r.get('figures', []) for r in
               json.loads((ROOT / 'data/uworld/source_repairs_v1.json').read_text())['records']}
    # A choice label opens the paragraph that explains it, or closes a sentence before its full stop.
    stray = re.compile(r'[.!?]\s*\(Choices? [^)]*\)\.?$')
    for qid, doc in raw_docs.items():
        assert not any(stray.search(n['text']) for n in doc['explanation'] if n['type'] == 'paragraph'), 'Stray choice label: ' + qid
    # Scanner misreadings that change or hide a word: none may return to any text a learner reads.
    misread = [re.compile(p) for p in [
        r'\b(?:[Hh]epatitis|tericin|[Vv]itamin) [A-Z](?:and|is|or|are)\b',         # "hepatitis Band C"
        r'[Vv]itamins? B ?[,.%]|\bB2(?:[a-z]| \(cobal)',                          # "vitamin B2 (cobalamin)" is B12
        r'(?<![Δ\w])F508|\bAF508|\bC[Oo0][03-9S]\d*\b',                        # ΔF508, CD4, CD80
        r"(?<!['’])\bll[a-c]?\b|\blg[A-Z]?\b",                                   # II, IIa, IgE
        r'[a-z]{2}½|\bt ?1 ?12\b',                                              # half-life
        r'\b[a-z]*c\.[a-z]{4,}|~[a-z]|![a-z\d]|\b[A-Za-z]:[a-z]{2}',             # stray marks inside a word
        r'[a-z]/(?:erae|eprae|uenzae|atum|lus|ostrid\w*|oides|obothrium)\b',     # italic l read as a slash
        r'\b[A-Z](?:aureus|epidermidis|pneumoniae|pyogenes|agalactiae|bovis|ovale|mansoni|japonicum|whipplei)\b',
        r'(?<=[a-z]) (?:ng|ity|ular|osis|tion|id|ical)\b(?! )(?<!the id)',       # a word broken before its ending
        r'\bA 1 ?c\b|\bCN Ill\b|O157:H\?|\b(?:Pericardia|mucosa)\) (?:inflam|effus|tear|pallor)|B,,',   # A1c, CN III, H7, B12
        r'\([^()\[\]]{1,30}\]|(?<!\.)\.\. [A-Z]|^[A-H]\.\.|\b[A-H]\. (?=Ask|Receiving)',      # "(preterm]", "E.. Suppressed"
    ]]
    def texts(doc):
        yield doc['question']; yield doc.get('educational_objective') or ''
        yield from (o['text'] for o in doc['options'])
        for n in doc['explanation'] + doc.get('question_blocks', []):
            if n['type'] == 'paragraph':
                yield n['text']
            elif n['type'] == 'table':
                yield from (c for row in [n['columns']] + n['rows'] for c in row)
    bad = [f'{qid}: {t[max(0, m.start() - 20):m.end() + 20]!r}' for qid, doc in raw_docs.items()
           for t in texts(doc) for rx in misread for m in rx.finditer(t)]
    assert not bad, 'Scanner misreading in the text:\n' + '\n'.join(bad[:20])
    # An objective that stops without a full stop has lost its last lines, and a bullet starts its own line.
    cut = [qid for qid, doc in raw_docs.items() if (doc.get('educational_objective') or '.').rstrip()[-1] not in '.?!")”']
    assert not cut, f'Educational objective cut short: {cut[:20]}'
    # Biochemistry pictures come from the exhibit window: its blue title bar and Zoom toolbar stay outside the crop.
    framed = [qid for qid, doc in raw_docs.items() if 'biochem' in qid for n in doc['explanation'] if n['type'] == 'figure'
              and n['bbox'][2] > 790 and (n['bbox'][1] < 103 or n['bbox'][3] > 610)]
    assert not framed, f'Exhibit window frame inside a figure: {framed[:20]}'
    # In a full-height exhibit the picture starts at 110; a crop from 111-115 shaves the title.
    # These six start lower with clear space above their content (seen on the source page).
    clear = {'uw2024_biochem_' + n for n in ('1486', '1122', '1472', '998', '8283', '1369')}
    shaved = [qid for qid, doc in raw_docs.items() if 'biochem' in qid and qid not in clear for n in doc['explanation'] + doc.get('question_blocks', []) if n['type'] == 'figure'
              and 110 < n['bbox'][1] <= 115 and n['bbox'][3] > 590]
    assert not shaved, f'Exhibit title shaved: {shaved[:20]}'
    ids = set()
    for entry in ledger['records']:
        qid = entry['question_id']; assert qid not in ids; ids.add(qid)
        old, current = entry['before_display'], raw_docs[qid]
        assert record_hash(old) == entry['before_display_sha256']
        assert record_hash(current) == entry['after_display_sha256']
        assert current['source_record_sha256'] == entry['source_record_sha256']
        assert current['reviewed_pages'] == entry['source_pages']
        assert old['correct_label'] == current['correct_label'] and old['statistics'] == current['statistics']
        # Only a picture the page-verified ledger adds, recrops or removes may differ from the pinned set.
        ops = repairs.get(qid, [])
        new = [(f['page'], f['bbox']) for f in ops if f['op'] in ('add', 'recrop')]
        gone = [(f['page'], f.get('from', f['bbox'])) for f in ops if f['op'] in ('remove', 'recrop')]
        assert ([f for f in figures(old) if (f['page'], f['bbox']) not in gone]
                == [f for f in figures(current) if (f['page'], f['bbox']) not in new]), 'Content repair moved a protected source figure'
        assert [n for n in old['explanation'] if n['type']=='table'] == [n for n in current['explanation'] if n['type']=='table']
    print(f'UWORLD_CONTENT_HYGIENE_OK questions={len(questions)} pinned_repairs={len(ids)} raw_runtime_removed=true')


if __name__ == '__main__':
    main()
