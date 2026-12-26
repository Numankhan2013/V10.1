#!/usr/bin/env python3
"""The page-verified repairs stay in the reviewed UWorld questions, and the tool is safe to re-run."""
import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'tools/uworld_auto')]
import source_repairs as s

DOC = {'id': 'T', 'question': 'a. b', 'educational_objective': 'x', 'options': [{'letter': 'A', 'text': 'one'}],
       'reviewed_pages': [1, 2], 'question_blocks': [],
       'explanation': [{'type': 'paragraph', 'text': 'Start junk. junk. end'}, {'type': 'paragraph', 'text': '(Choice A) no'}]}


def fails(f, *a):
    try:
        f(*a)
    except ValueError:
        return True
    return False


d = copy.deepcopy(DOC)
edits = [{'field': 'explanation', 'find': 'junk. junk. ', 'replace': 'junk. '},   # correction inside the old text
         {'field': 'question', 'find': 'a.', 'replace': 'a. more.'},              # old text inside the correction
         {'field': 'objective', 'find': 'x', 'replace': 'y'}]
assert all(s.edit_text(d, e) for e in edits)
assert d['explanation'][0]['text'] == 'Start junk. end' and d['question'] == 'a. more. b' and d['educational_objective'] == 'y'
assert not any(s.edit_text(d, e) for e in edits), 'second run must change nothing'
gone = {'field': 'explanation', 'find': ' end', 'replace': ''}
assert s.edit_text(d, gone) and not s.edit_text(d, gone) and d['explanation'][0]['text'] == 'Start junk.', 'deletion must apply'
assert fails(s.edit_text, d, {'field': 'question', 'find': 'absent', 'replace': 'z'})
para = {'role': 'explanation', 'text': 'Middle', 'before': '(Choice A)'}
assert s.edit_paragraph(d, para) and not s.edit_paragraph(d, para)
assert [n['text'] for n in d['explanation']] == ['Start junk.', 'Middle', '(Choice A) no']
assert fails(s.edit_paragraph, d, {'role': 'explanation', 'text': 'New', 'before': '(Choice Z)'})
drop = {'op': 'remove', 'role': 'explanation', 'text': 'Mid'}
assert not s.edit_paragraph(d, drop), 'only a whole paragraph may be dropped'
assert s.edit_paragraph(d, {**drop, 'text': 'Middle'}) and [n['text'] for n in d['explanation']] == ['Start junk.', '(Choice A) no']
fig = {'op': 'add', 'role': 'explanation', 'page': 2, 'bbox': [0, 0, 9, 9], 'at': 0}
assert s.edit_figure(d, fig) and not s.edit_figure(d, fig) and d['explanation'][0]['type'] == 'figure'
assert fails(s.edit_figure, d, {**fig, 'page': 3}), 'a page of another question must be refused'
table = {'role': 'question', 'columns': ['Test', 'Result'], 'rows': [['Sodium', '140 mEq/L']]}
assert s.edit_table(d, table) and not s.edit_table(d, table) and d['question_blocks'][0]['rows'] == table['rows']
h = {**copy.deepcopy(DOC), 'educational_objective': '', 'status': 'needs_source', 'issues': ['no picture']}
state = {'objective': 'Learn this', 'release': True, 'reconstructed': 'Rebuilt from the explanation.'}
assert s.edit_state(h, state) and not s.edit_state(h, state)
assert h['status'] == 'verified' and h['issues'] == [] and h['reconstructed'] and h['educational_objective'] == 'Learn this'
assert fails(s.edit_state, h, {'objective': 'Other'}), 'an objective read from the source must not be replaced'

s.main(check=True)
print('UWORLD_SOURCE_REPAIRS_TEST_OK')
