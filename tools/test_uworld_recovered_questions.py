#!/usr/bin/env python3
"""The 46 screenshot-PDF questions the first import missed: present, whole, and owning their own pages."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from uworld_collections import COLLECTIONS
from uworld_reviewed_document import figures

KEYS = {
    'cardiovascular_system': (422, dict(zip('20258 108070 2117 18618 2071 8332 19567 1652 2055 2106 7646 1518'.split(), [None] * 12))),
    'dermatology': (102, {'7649': None, '17855': None}),
    'endocrine_diabetes_metabolism': (218, {'209': None, '13776': 'B'}),
    'gastrointestinal_nutrition': (315, {'1605': None, '391': None, '14894': None, '107787': 'E'}),
    'general_pharmacology': (47, {'852': None, '1708': None, '1777': None}),
    'immunology': (110, {'2079': None}),
    'microbiology': (305, dict.fromkeys(['14870', '20848', '15152', '111', '15438'])),
    'pathology_general_principles': (42, dict.fromkeys(['14772', '22656', '22635'])),
    'pulmonary_critical_care': (266, dict.fromkeys(['481', '120', '7660', '7661', '1677', '1541'])),
    'renal_urinary_electrolytes': (231, {**dict.fromkeys(['1', '2', '3', '7', '8', '8881', '9']), '10R': 'F'}),
}
KEYS['cardiovascular_system'][1].update({'20258': 'A', '2106': 'A', '7646': 'B', '1518': 'B'})
PICTURE_CHOICES = {'20258', '108070', '19567', '1652', '2055', '1518', '209', '15152', '481', '1541', '8881'}
# These questions had swallowed a missing question's pages, and with them its picture.
GAVE_BACK = '8569 1112 20604 18565 1869 2019 15645 297 11955 18950 2011 1211 7243 2073'.split()


def main():
    owners = {m.OWNER.slug: m for m in COLLECTIONS if getattr(getattr(m, 'OWNER', None), 'AUTO', False)}
    docs, seen = {}, 0
    for slug, (count, keys) in KEYS.items():
        module = owners[slug]
        manifest, rows = module.load_source()
        assert len(rows) == count == manifest['record_count'], (slug, len(rows))
        docs.update(module.reviewed_documents(rows))
        for qid, key in keys.items():
            doc = docs['UWORLD_' + qid]
            assert doc['status'] == 'verified' and not doc['issues'], qid
            assert key is None or doc['correct_label'] == key, (qid, doc['correct_label'])
            assert len(doc['question']) > 60 and doc['educational_objective'], qid
            assert any(n['type'] == 'paragraph' for n in doc['explanation']), qid
            pictured = [o for o in doc['options'] if o.get('figure')]
            assert len(pictured) == (len(doc['options']) if qid in PICTURE_CHOICES else 0), (qid, len(pictured))
            assert all(node['page'] in doc['reviewed_pages'] for node in figures(doc)), qid
            assert all((ROOT / manifest['figures_dir'] / Path(n['asset']).name).stat().st_size > 1000 for n in figures(doc)), qid
            seen += 1
    assert seen == 46, seen
    for qid in GAVE_BACK:
        doc = docs['UWORLD_' + qid]
        assert all(node['page'] in doc['reviewed_pages'] for node in figures(doc)), qid
    assert 'viewer' not in docs['UWORLD_10R']['question'].lower()
    # The recordings are not in the source, so their finding is written out and labelled.
    for qid in ('2117', '2106', '20848'):
        assert docs['UWORLD_' + qid].get('reconstructed'), qid
    print('UWORLD_RECOVERED_OK questions=46')


if __name__ == '__main__':
    main()
