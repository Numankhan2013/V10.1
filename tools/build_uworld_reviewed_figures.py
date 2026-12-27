#!/usr/bin/env python3
"""CI-only lossless focused crops from visually reviewed, PDF-pinned coordinates."""
import argparse
import hashlib
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from verification_preflight import pdf_preflight
from uworld_biochemistry import ROOT
from uworld_reviewed_document import figures
from uworld_collections import media_sources


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def previous_crops(output):
    """asset -> inventory entry for crops already on disk with exactly the recorded bytes."""
    try:
        assets = json.loads((output / 'uworld_figure_inventory.json').read_text())['assets']
    except (OSError, ValueError, KeyError):
        return {}
    return {a: e for a, e in assets.items() if (output / a).is_file() and digest(output / a) == e.get('sha256')}


def reusable(entry, pdf_sha, node):
    return bool(entry) and (entry['sourcePdfSha256'], entry['sourcePage'], entry['bbox']) == (pdf_sha, node['page'], node['bbox'])


def draw(job):
    """Draw every wanted crop of a few pages; each page is rendered once."""
    import fitz
    from PIL import Image
    source_pdf, output, pages = job
    done = {}
    with fitz.open(source_pdf) as pdf:
        for number, wanted in pages:
            page = pdf[number - 1]
            # Render the rotated display page, then crop in the reviewed coordinate space.
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
            image = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
            for asset, bbox in wanted:
                if bbox[2] > page.rect.width + .1 or bbox[3] > page.rect.height + .1:
                    raise ValueError('Reviewed crop exceeds actual PDF display geometry: ' + asset)
                crop = image.crop(tuple(round(v * 2) for v in bbox))
                path = Path(output) / asset
                crop.save(path, optimize=True)
                done[asset] = {'sha256': digest(path), 'width': crop.width, 'height': crop.height}
    return done


def build(output):
    from PIL import Image
    output = Path(output)
    target = output / 'source_visuals/uworld'
    target.mkdir(parents=True, exist_ok=True)
    before = previous_crops(output)
    assets, jobs, sources, reused = {}, [], [], 0
    for source_pdf, manifest, reviewed in media_sources():
        sha = manifest['source_sha256']
        sources.append({'sourcePdfSha256': sha, 'reviewedQuestions': len(reviewed)})
        if manifest.get('figures_dir'):
            # Auto-extracted collections commit their crops; the multi-GB PDFs stay out of CI.
            committed = ROOT / manifest['figures_dir']
            for doc in reviewed.values():
                for node in figures(doc):
                    asset = node['asset']
                    if asset in assets:
                        continue
                    src = committed / Path(asset).name
                    if not src.exists():
                        raise ValueError('Committed UWorld crop missing: ' + str(src))
                    path = output / asset
                    path.write_bytes(src.read_bytes())
                    with Image.open(path) as im:
                        size = im.size
                    assets[asset] = {'sha256': digest(path), 'width': size[0], 'height': size[1],
                                     'sourcePdfSha256': sha, 'sourcePage': node['page'], 'bbox': node['bbox']}
            continue
        if digest(source_pdf) != sha:
            raise ValueError('Original UWorld PDF unavailable or hash mismatch; fetch its LFS object')
        pages = {}
        for doc in reviewed.values():
            for node in figures(doc):
                asset = node['asset']
                if asset in assets:
                    continue
                if reusable(before.get(asset), sha, node):
                    assets[asset] = before[asset]
                    reused += 1
                    continue
                assets[asset] = {'sourcePdfSha256': sha, 'sourcePage': node['page'], 'bbox': node['bbox']}
                pages.setdefault(node['page'], []).append((asset, node['bbox']))
        listed = sorted(pages.items())
        jobs += [(str(source_pdf), str(output), listed[n:n + 8]) for n in range(0, len(listed), 8)]
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 2) as pool:
        for done in pool.map(draw, jobs):
            for asset, entry in done.items():
                assets[asset] = {**entry, **assets[asset]}
    expected = {Path(asset).name for asset in assets}
    for pattern in ('*.png', '*.webp'):
        for stale in target.glob(pattern):
            if stale.name not in expected:
                stale.unlink()
    report = {'sourcePdfSha256': sources[0]['sourcePdfSha256'], 'reviewedQuestions': sum(s['reviewedQuestions'] for s in sources), 'sources': sources, 'assets': assets}
    (output / 'uworld_figure_inventory.json').write_text(json.dumps(report, indent=2))
    print(f'UWORLD_REVIEWED_FIGURES_OK questions={report["reviewedQuestions"]} assets={len(assets)} reused={reused} drawn={sum(len(w) for j in jobs for _, w in j[2])} lossless=true')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', default=str(ROOT / 'app/src/main/assets'))
    args = parser.parse_args()
    if pdf_preflight():
        build(args.output)
