"""Protect the bounded source scope, numerical matrices and reviewed formula repairs."""
import hashlib
import json
from copy import deepcopy
from uworld_biostatistics import OWNER, PDF, PDF_SHA, load_source, reviewed_documents, bank_record
from uworld_reviewed_document import figures, record_hash
from uworld_content_hygiene import validate_display


# Upstream option text damaged by OCR; each was restored from the source page.
RESTORED_BLOCKS_2_3 = {'10579', '18995', '1273', '19451', '1192', '10672', '19621', '1229', '1208', '10443', '1270',
                       '19022', '19511', '1209', '19800', '19410', '108178', '1210'}


def main():
    manifest, rows = load_source()
    before = deepcopy(rows)
    docs, bank = reviewed_documents(rows), bank_record()
    assert len(rows) == len(docs) == len(bank['questions']) == 121
    assert manifest['source_pdf_total_pages'] == 548 and manifest['source_block_record_count'] == 121
    assert [r['question_number'] for r in rows] == list(range(1, 41)) * 2 + list(range(1, 42))
    assert [t['title'] for t in bank['topics']] == ['Block 1', 'Block 2', 'Block 3']
    assert bank['topics'][0]['id'] == 'uworld_biostatistics_epidemiology_block_1'
    pdf = PDF.read_bytes()
    assert ('oid sha256:' + PDF_SHA).encode() in pdf or hashlib.sha256(pdf).hexdigest() == PDF_SHA
    originals = [json.loads(l) for l in (OWNER.SOURCE/'source'/manifest['original_jsonl']).read_text().splitlines()]
    assert len(originals) == 120
    supplement = [json.loads(l) for l in (OWNER.SOURCE/'source'/manifest['supplement_jsonl']).read_text().splitlines()]
    assert [r['source_question_id'] for r in supplement] == ['19197']
    originals += supplement
    assert len(originals) == len(rows)
    for position, (row, original, question) in enumerate(zip(rows, originals, bank['questions'])):
        doc = docs[row['question_id']]
        assert row['source']['original_record_sha256'] == record_hash(original)
        assert doc['source_record_sha256'] == question['provenance']['sourceRecordSha256'] == record_hash(row)
        # The one upstream key its own page contradicts (34% = G) is a pinned repair.
        repaired_key = row['uworld_question_id'] == '10443'
        assert doc['correct_label'] == ('G' if repaired_key else original['correct_option'])
        assert doc['reviewed_pages'] == original['source']['source_pages']
        assert doc['status'] == 'verified' and doc['educational_objective']
        assert doc['statistics']['answered_correctly_percent'] == (69 if repaired_key else original['statistics']['answered_correctly_percent'])
        assert doc['statistics']['selection_percent'][doc['correct_label']] in (None, doc['statistics']['answered_correctly_percent']) or position < 60
        assert [(o['letter'], o['selection_percent']) for o in doc['options']] == [(o['label'], o['selection_percent']) for o in original['options']]
        # Native page review restores corrupted symbols and words. All other
        # options retain source text, allowing only split-word/case repairs.
        restored = RESTORED_BLOCKS_2_3 | {'19105', '1299', '19391', '1272', '19691', '19398', '1284', '1233', '14859', '108026', '108159', '19741', '19388', '11835'}
        if row['uworld_question_id'] not in restored:
            assert [''.join(o['text'].split()).casefold() for o in doc['options']] == [''.join(o['text'].split()).casefold() for o in original['options']]
        validate_display(doc)
    assert rows == before
    hcc = docs['UWORLD_19445']['question_blocks'][0]
    assert hcc['columns'] == ['HCC', 'Present', 'Not Present', '']
    assert hcc['rows'] == [['Test positive','45','30','75'],['Test negative','5','120','125'],['','50','150','200']]
    yogurt = docs['UWORLD_19806']
    assert yogurt['question_blocks'][0]['rows'][0] == ['Low','82','60','142']
    assert yogurt['explanation'][1]['rows'][0] == ['High','41 (a)','66 (b)','107']
    or_text = '\n'.join(n.get('text','') for n in docs['UWORLD_1205']['explanation'])
    assert '(20 × 40) / (70 × 30) = 0.38' in or_text and 'ad/bc' in or_text
    assert 'ad/be' not in docs['UWORLD_1205']['educational_objective']
    assert '≥2 groups' in docs['UWORLD_19308']['explanation'][2]['text']
    assert len(figures(docs['UWORLD_14853'])) == 1
    assert figures(docs['UWORLD_14853'])[0]['role'] == 'question'
    assert sum(len(figures(d)) for d in docs.values()) == 81
    assert sorted(p for d in docs.values() for p in d['reviewed_pages']) == list(range(1, 548))
    assert [o['text'] for o in docs['UWORLD_1272']['options']] == ['α','β','Type I error','Type II error','1 − β']
    assert [o['text'] for o in docs['UWORLD_1284']['options']] == ['0.05 × 8','0.95 × 8','0.05⁸','0.95⁸','1 − 0.05⁸','1 − 0.95⁸']
    assert docs['UWORLD_19105']['options'][4]['text'] == '0.055 to 0.065'
    assert 'SD/√n' in docs['UWORLD_1299']['options'][1]['text']
    confidence = [n['text'] for n in docs['UWORLD_1299']['explanation'] if n['type']=='paragraph']
    assert any(t == 'CI of mean = mean ± 1.96 × (SD/√n)' for t in confidence)
    assert any(t.startswith('Most research is done') for t in confidence)
    assert 'hepatitis C (HCV)' in docs['UWORLD_19691']['question']
    assert all('HGV' not in o['text'] for o in docs['UWORLD_19691']['options'])
    assert docs['UWORLD_19391']['options'][2]['text'] == 'Phase III'
    assert docs['UWORLD_19398']['options'][1]['text'] == 'Phase II'
    for qid in ['1187','1285']:
        assert figures(docs['UWORLD_'+qid])[0]['role'] == 'question'
    # Protect native source notation, numeric derivations and essential prompts.
    text = lambda key: '\n'.join(n.get('text','') for n in docs['UWORLD_'+key]['explanation'])
    assert '80 / (10 + 80) = 0.889 ≈ 89%' in text('1233')
    assert '200 / 250 = 0.8 or 80%' in text('1232')
    assert 'NNT = 1 / 0.015 = 66.6 ≈ 67' in text('1174')
    assert '1 / 0.02 = 50' in text('19741')
    assert 'q² = 1/40,000' in text('11835') and '1/400' in text('11835')
    assert '240/800 = 0.3' in text('19810') and '0.3/0.2 = 1.5' in text('19810')
    assert '≥2.6 ng/mL' in docs['UWORLD_108159']['question']
    for key in ['20250','20088']:
        assert figures(docs['UWORLD_'+key])[0]['role'] == 'question'
        assert len(figures(docs['UWORLD_'+key])) == 2
    for row in rows[40:]:
        for node in docs[row['question_id']]['explanation']:
            if node['type'] == 'paragraph' and node['text'].startswith('(Choice'):
                assert node['text'].split(')',1)[1].strip(), 'Empty discussion heading'
    assert '(Choice A)' not in [n.get('text') for n in docs['UWORLD_14859']['explanation']]
    # Blocks 2-3: keys, tables and derivations read from the source pages.
    keys = {r['uworld_question_id']: docs[r['question_id']]['correct_label'] for r in rows}
    assert {q: keys[q] for q in ['10443', '19197', '10579', '19451', '18995', '1207']} == {
        '10443': 'G', '19197': 'D', '10579': 'D', '19451': 'B', '18995': 'D', '1207': 'E'}
    assert '(25/73) × 100 = 34%' in text('10443') and 'NNT = 1 / 0.05 = 20' in text('19511')
    assert '14.3 ≈ 15' in text('19496') and '0.4 / 0.27 = 1.48' in text('1185')
    assert '5 × 10⁻⁸' in docs['UWORLD_18995']['question'] and '≥240 mg/dL' in docs['UWORLD_1201']['question']
    tabled = lambda key: [n for n in docs['UWORLD_' + key]['question_blocks'] if n['type'] == 'table'][0]['rows']
    assert tabled('1177') == [['Test positive', '75', '20'], ['Test negative', '25', '80']]
    assert tabled('1192')[0] == ['Serologic test positive', '130', '60', '190']
    assert tabled('18995')[2][1:3] == ['1.63', '0.0000015'] and tabled('19723')[2][3] == '0.879'
    for qid in ['10579', '1191', '1209', '20086', '1210']:
        assert figures(docs['UWORLD_' + qid])[0]['role'] == 'question'
    # An upstream key may only change through its own pinned, reasoned repair.
    repairs = json.loads((OWNER.SOURCE / 'source_repairs.json').read_text())['records']
    assert [(r['question_id'], r['original_correct_option'], r['replacement_correct_option']) for r in repairs] == [('UWORLD_10443', 'c', 'g')]
    print('UWORLD_BIOSTATISTICS_OK reviewed=121 pages=547 source_block_items=121 archival_items=120 supplement=1 figures=81')


if __name__ == '__main__':
    main()
