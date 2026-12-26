#!/usr/bin/env python3
"""Apply page-verified corrections to reviewed UWorld questions.

Usage: source_repairs.py [--check]

data/uworld/source_repairs_v1.json is the ledger. Each record names the question,
the PDF pages that prove the correction, and the exact change:
  text:    {field, find, replace}   field = question | objective | explanation | option:<LETTER>
  paragraphs: {role, text, before}  missing paragraph; goes before the paragraph
           that starts with `before`, or last. With op: remove, drops the paragraph
           that is exactly `text`
  figures: {op: recrop|add|remove, role: question|explanation, page, bbox, from, at}
  tables:  {role, columns, rows, at}  a table that was lost or flattened
  objective: text        fills an objective the source does not show
  release: true          the hold is over: status verified, no open issues
  reconstructed: note    what the source does not show and was written by judgement;
           stored on the question and shown to the learner
A find string must occur exactly once (or `count` times). Applying twice is a no-op.
--check changes nothing and fails unless every correction is present, so a later
re-extraction cannot silently bring an old error back.
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from uworld_reviewed_document import record_hash
from uworld_content_hygiene import validate_display

ROOT = HERE.parents[1]
LEDGER = ROOT / 'data/uworld/source_repairs_v1.json'
ROLE = {'question': 'question_blocks', 'explanation': 'explanation'}


def batch_files():
    base = ROOT / 'data/uworld'
    return sorted(base.glob('reviewed/*/batch-*.json')) + sorted(base.glob('prepared/*/reviewed/batch-*.json'))


def dump(path, data):
    end = '\n' if path.read_text(encoding='utf-8').endswith('\n') else ''
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + end, encoding='utf-8')


def slots(doc, field):
    """(container, key) for every string the field covers."""
    if field == 'question':
        return [(doc, 'question')]
    if field == 'objective':
        return [(doc, 'educational_objective')]
    if field == 'explanation':
        return [(n, 'text') for n in doc['explanation'] if n['type'] == 'paragraph']
    if field.startswith('option:'):
        return [(o, 'text') for o in doc['options'] if o['letter'] == field[7:]]
    raise ValueError('Unknown repair field: ' + field)


def edit_text(doc, edit):
    find, new, want = edit['find'], edit['replace'], edit.get('count', 1)
    cells = [(c, k) for c, k in slots(doc, edit['field']) if c.get(k)]
    if not cells:
        raise ValueError(f"{doc['id']}: no {edit['field']} text")
    # When the correction contains the old string, count only the uncorrected ones.
    mark = '\0'
    texts = [c[k].replace(new, mark) if find in new else c[k] for c, k in cells]
    left = sum(t.count(find) for t in texts)
    if left == 0 and any(new in c[k] for c, k in cells):
        return False
    if left != want:
        raise ValueError(f"{doc['id']} {edit['field']}: expected {want} of {find!r}, found {left}")
    for (c, k), t in zip(cells, texts):
        c[k] = t.replace(find, new).replace(mark, new)
    return True


def edit_paragraph(doc, edit):
    nodes = doc.setdefault(ROLE[edit['role']], [])
    texts = [(i, n['text']) for i, n in enumerate(nodes) if n['type'] == 'paragraph']
    if edit.get('op') == 'remove':
        hit = [i for i, t in texts if t == edit['text']]
        for i in hit:
            nodes[i] = None
        nodes[:] = [n for n in nodes if n is not None]
        return bool(hit)
    if any(t == edit['text'] for _, t in texts):
        return False
    at = len(nodes)
    if 'before' in edit:
        hit = [i for i, t in texts if t.startswith(edit['before'])]
        if len(hit) != 1:
            raise ValueError(f"{doc['id']}: paragraph anchor not found once: {edit['before']}")
        at = hit[0]
    nodes.insert(at, {'type': 'paragraph', 'text': edit['text']})
    return True


def edit_figure(doc, edit):
    nodes = doc.setdefault(ROLE[edit['role']], [])
    at = lambda box: [i for i, n in enumerate(nodes)
                      if n['type'] == 'figure' and n['page'] == edit['page'] and n['bbox'] == box]
    if edit['op'] == 'remove':
        hit = at(edit['bbox'])
        if not hit:
            return False
        del nodes[hit[0]]
        return True
    if at(edit['bbox']):
        return False
    if edit['page'] not in doc['reviewed_pages']:
        raise ValueError(f"{doc['id']}: page {edit['page']} is not owned by the question")
    node = {'type': 'figure', 'page': edit['page'], 'bbox': edit['bbox'], 'role': edit['role']}
    if edit['op'] == 'recrop':
        hit = at(edit['from'])
        if len(hit) != 1:
            raise ValueError(f"{doc['id']}: crop to replace not found: {edit['from']}")
        nodes[hit[0]] = {**nodes[hit[0]], **node}
    elif edit['op'] == 'add':
        nodes.insert(edit.get('at', 0), node)
    else:
        raise ValueError('Unknown figure operation: ' + edit['op'])
    return True


def edit_table(doc, edit):
    nodes = doc.setdefault(ROLE[edit['role']], [])
    node = {'type': 'table', 'columns': edit['columns'], 'rows': edit['rows']}
    if node in nodes:
        return False
    nodes.insert(edit.get('at', 0), node)
    return True


def edit_state(doc, rep):
    did = False
    if rep.get('objective') and doc.get('educational_objective') != rep['objective']:
        if doc.get('educational_objective'):
            raise ValueError(doc['id'] + ': the question already has an objective')
        doc['educational_objective'], did = rep['objective'], True
    if rep.get('release') and (doc['status'] != 'verified' or doc['issues']):
        doc['status'], doc['issues'], did = 'verified', [], True
    if rep.get('reconstructed') and doc.get('reconstructed') != rep['reconstructed']:
        doc['reconstructed'], did = rep['reconstructed'], True
    return did


def sync_holds(src, batch_dir):
    """Keep the package's counts and open list equal to the questions themselves."""
    m_path, q_path = src / 'manifest.json', src / 'qa_report.json'
    if not q_path.exists():
        return
    docs = [d for f in sorted(batch_dir.glob('batch-*.json')) for d in json.loads(f.read_text(encoding='utf-8'))['records']]
    held = [d for d in docs if d['status'] != 'verified']
    m = json.loads(m_path.read_text(encoding='utf-8'))
    m.update(verified=len(docs) - len(held), blocked=len(held))
    dump(m_path, m)
    qa = json.loads(q_path.read_text(encoding='utf-8'))
    qa['flagged'] = [{'id': d['id'], 'pages': d['reviewed_pages'], 'issues': d['issues']} for d in held]
    dump(q_path, qa)


def sync_row(row, doc):
    row['question_text'] = doc['question']
    for o, d in zip(row['options'], doc['options']):
        o['text'] = d['text']
    row['correct_answer_text'] = next(o['text'] for o in doc['options'] if o['letter'] == doc['correct_label'])
    row['explanation']['text'] = '\n\n'.join(n['text'] for n in doc['explanation'] if n['type'] == 'paragraph')
    row['explanation']['educational_objective'] = doc.get('educational_objective')


def main(check=False, ledger=LEDGER):
    records = json.loads(Path(ledger).read_text(encoding='utf-8'))['records']
    todo = {r['id']: r for r in records}
    if len(todo) != len(records):
        raise ValueError('A question may have only one repair record')
    todo_release = {r['id']: r.get('release') for r in records}
    changed, autos = [], {}
    for path in batch_files():
        raw = path.read_text(encoding='utf-8')
        if not any(f'"{i}"' in raw for i in todo):
            continue
        batch, dirty = json.loads(raw), False
        for doc in batch['records']:
            rep = todo.pop(doc['id'], None)
            if rep is None:
                continue
            label = doc['correct_label']
            did = ([edit_text(doc, e) for e in rep.get('text', [])]
                   + [edit_paragraph(doc, e) for e in rep.get('paragraphs', [])]
                   + [edit_figure(doc, e) for e in rep.get('figures', [])]
                   + [edit_table(doc, e) for e in rep.get('tables', [])]
                   + [edit_state(doc, rep)])
            if not any(did):
                continue
            # a paragraph whose whole text was removed goes with it
            doc['explanation'] = [n for n in doc['explanation'] if n['type'] != 'paragraph' or n['text'].strip()]
            if check:
                raise ValueError('Source repair is not applied: ' + doc['id'])
            assert doc['correct_label'] == label
            if doc['status'] == 'verified':
                validate_display(doc)
            changed.append(doc['id'])
            dirty = True
            if path.parent.name == 'reviewed' and (path.parent / 'fixes.json').exists():
                autos.setdefault(path.parent.parent, {})[doc['id']] = doc
        if dirty:
            src = path.parent.parent
            if src in autos:
                rows_path = src / 'normalized.jsonl'
                rows = [json.loads(l) for l in rows_path.read_text(encoding='utf-8').splitlines() if l.strip()]
                for row in rows:
                    doc = autos[src].get(row['question_id'])
                    if doc:
                        sync_row(row, doc)
                        doc['source_record_sha256'] = record_hash(row)
                out = ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows).encode()
                rows_path.write_bytes(out)
                m_path = src / 'manifest.json'
                m = json.loads(m_path.read_text(encoding='utf-8'))
                m['jsonl_sha256'] = hashlib.sha256(out).hexdigest()
                dump(m_path, m)
                f_path = src / 'reviewed/fixes.json'
                fixes = json.loads(f_path.read_text(encoding='utf-8'))
                for i, doc in autos.pop(src).items():
                    fixes.setdefault(i, {}).update({k: doc[k] for k in (
                        'question', 'options', 'question_blocks', 'explanation', 'educational_objective',
                        'reconstructed') if k in doc})
                    if todo_release.get(i):
                        fixes[i].update(status=doc['status'], issues=doc['issues'])
                dump(f_path, fixes)
            dump(path, batch)
            sync_holds(src, path.parent)
    if todo:
        raise ValueError('Repair names unknown questions: ' + ', '.join(sorted(todo)))
    print('SOURCE_REPAIRS_OK' if check else 'repaired', len(records) if check else len(changed), 'questions')
    return changed


if __name__ == '__main__':
    main('--check' in sys.argv)
