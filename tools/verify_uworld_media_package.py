#!/usr/bin/env python3
"""Verify every focused UWorld exhibit survives packaging and offline shell assembly."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile
from uworld_biochemistry import ROOT
from uworld_collections import media_sources


def _excluded_assets():
    ledger = ROOT / 'data/uworld/excluded_ui_figures.json'
    if not ledger.exists():
        return set()
    data = json.loads(ledger.read_text(encoding='utf-8'))
    return {entry['asset'] for entry in data.get('excluded', []) if entry.get('asset')}


def verify(read, web=False, packaged_uworld=None):
    inventory = json.loads(read('uworld_figure_inventory.json'))
    expected_sources = [{'sourcePdfSha256': manifest['source_sha256'], 'reviewedQuestions': len(docs)} for _, manifest, docs in media_sources()]
    assert inventory['sources'] == expected_sources
    assert inventory['reviewedQuestions'] == sum(s['reviewedQuestions'] for s in expected_sources)
    assert inventory['sourcePdfSha256'] == '806d95d6f09dde57d34e0d0b5fda69298a7789041bb570ce4fa6dd1c95d4fae9'
    assert inventory['assets']
    excluded = _excluded_assets()
    leaked_inv = excluded.intersection(inventory['assets'])
    assert not leaked_inv, f'Excluded UI figures in inventory: {sorted(leaked_inv)[:5]}'
    if packaged_uworld is not None:
        packaged_set = set(packaged_uworld)
        leaked_pkg = excluded.intersection(packaged_set)
        assert not leaked_pkg, f'Excluded UI figures packaged on disk: {sorted(leaked_pkg)[:5]}'
        expected_pkg = {p for p in inventory['assets'] if p.startswith('source_visuals/uworld/')}
        extra = sorted(packaged_set - expected_pkg)
        missing = sorted(expected_pkg - packaged_set)
        assert not extra and not missing, f'Packaged source_visuals/uworld drift: extra={extra[:5]} missing={missing[:5]}'
    shell = read('sw.js').decode() if web else ''
    for path, info in inventory['assets'].items():
        raw = read(path)
        webp = path.endswith('.webp')
        assert (raw[:4] == b'RIFF' and raw[8:12] == b'WEBP') if webp else raw.startswith(b'\x89PNG\r\n\x1a\n'), path
        assert hashlib.sha256(raw).hexdigest() == info['sha256'], path
        assert info['sourcePdfSha256'] in {s['sourcePdfSha256'] for s in expected_sources}, path
        if web and not webp:   # auto-collection WebP crops load on demand (runtime cache)
            assert './'+path in shell, 'Exhibit omitted from offline shell: '+path
    print('UWORLD_MEDIA_PACKAGE_OK assets='+str(len(inventory['assets']))+' offline='+str(web))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--web', default=str(ROOT/'build/web'))
    parser.add_argument('--apk')
    args = parser.parse_args()
    if args.apk:
        with zipfile.ZipFile(args.apk) as apk:
            prefix = 'assets/source_visuals/uworld/'
            packaged = [n[len('assets/'):] for n in apk.namelist() if n.startswith(prefix) and not n.endswith('/')]
            verify(lambda path: apk.read('assets/'+path), packaged_uworld=packaged)
    else:
        directory = Path(args.web)
        uw_dir = directory / 'source_visuals/uworld'
        packaged = [p.relative_to(directory).as_posix() for p in uw_dir.iterdir() if p.is_file()] if uw_dir.is_dir() else []
        verify(lambda path: (directory/path).read_bytes(), web=True, packaged_uworld=packaged)
