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
