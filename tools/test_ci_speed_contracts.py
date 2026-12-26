#!/usr/bin/env python3
"""CI shortcuts keep every check: suite shares, reused crops and the one-read page contract."""
import json
import re
import tempfile
from pathlib import Path

import build_uworld_reviewed_figures as crops
import link_tracked_media as media
import run_browser_suite as suite
import verify_built_page_markers as markers

ROOT = Path(__file__).resolve().parents[1]


def main():
    # Every verifier in the workflow runs on exactly one machine, and no machine is overloaded.
    text = (ROOT / '.github/workflows/build-apk.yml').read_text()
    listed = re.search(r'run_browser_suite\.py --shard \S+ \S+ \S+/4\n((?: +tools/\S+\n)+)', text)[1].split()
    assert len(listed) == len(set(listed)) >= 60
    piles = [suite.share(listed, k, 4) for k in range(1, 5)]
    assert sorted(sum(piles, [])) == sorted(listed)
    loads = [sum(map(suite.cost, p)) for p in piles]
    assert max(loads) - min(loads) <= 60, loads
    assert suite.share(listed, 1, 1) and len(suite.share(listed, 1, 1)) == len(listed)
    # A split verifier must run all of its parts.
    for script, flags in {'capture_marrow_image_review.py': ['--part=1/2', '--part=2/2'],
                          'verify_phys_final_images_browser.py': ['--size=phone', '--size=tablet'],
                          'verify_marrow_explanation_refinement_browser.py': ['--width=390', '--width=820'],
                          'verify_uworld_biochemistry_browser.py': [f'--widths={w}' for w in (390, 820, 1194, 1440)]}.items():
        assert sorted(e.split(':')[1] for e in listed if '/' + script in e) == sorted(flags), script
    assert not {e for e in suite.SECONDS if e not in listed}, 'Timing kept for a verifier that no longer runs'
    # A crop is reused only when its bytes, PDF, page and box are all unchanged.
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder)
        (out / 'a.png').write_bytes(b'one')
        (out / 'b.png').write_bytes(b'damaged')
        entry = {'sha256': crops.digest(out / 'a.png'), 'sourcePdfSha256': 'pdf', 'sourcePage': 3, 'bbox': [1, 2, 3, 4]}
        assert crops.previous_crops(out) == {}
        (out / 'uworld_figure_inventory.json').write_text(json.dumps({'assets': {'a.png': entry, 'b.png': entry, 'gone.png': entry}}))
        assert set(crops.previous_crops(out)) == {'a.png'}
    node = {'page': 3, 'bbox': [1, 2, 3, 4]}
    assert crops.reusable(entry, 'pdf', node)
    assert not crops.reusable(None, 'pdf', node) and not crops.reusable(entry, 'other', node)
    assert not crops.reusable(entry, 'pdf', {**node, 'page': 4}) and not crops.reusable(entry, 'pdf', {**node, 'bbox': [1, 2, 3, 5]})
    # The page contract fails on a lost marker and on a revived one.
    good = '\n'.join(markers.REQUIRED).encode()
    assert markers.problems(good) == []
    assert markers.problems(good.replace(markers.REQUIRED[0].encode(), b'')) == ['missing: ' + markers.REQUIRED[0]]
    assert markers.problems(good + markers.FORBIDDEN[0].encode()) == ['must not return: ' + markers.FORBIDDEN[0]]
    # The browser copy takes its Marrow pictures from git and must equal the build byte for byte.
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        for name, raw in {'build/web/index.html': b'page', media.TRACKED + 'x.jpg': b'picture'}.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_bytes(raw)
        entry = lambda path, src: {'path': path, 'bytes': (root / src).stat().st_size, 'sha256': crops.digest(root / src)}
        (root / 'build/NK-QBank-web-manifest.json').write_text(json.dumps({'files': [
            entry('build/web/index.html', 'build/web/index.html'), entry(media.MEDIA + 'x.jpg', media.TRACKED + 'x.jpg')]}))
        media.complete(root)
        assert (root / media.MEDIA / 'x.jpg').read_bytes() == b'picture'
        for path, raw in ((media.TRACKED + 'x.jpg', b'swapped'), ('build/web/extra.js', b'x')):
            old = (root / path).read_bytes() if (root / path).exists() else None
            (root / path).write_bytes(raw)
            try:
                media.complete(root)
            except SystemExit:
                pass
            else:
                raise AssertionError('A browser copy that differs from the build was accepted: ' + path)
            (root / path).write_bytes(old) if old else (root / path).unlink()
    print(f'CI_SPEED_CONTRACTS_OK verifiers={len(listed)} machine_seconds={loads}')


if __name__ == '__main__':
    main()
