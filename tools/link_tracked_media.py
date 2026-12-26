#!/usr/bin/env python3
"""Complete the browser machines' copy of the built PWA with the Marrow pictures from git.

The 2.1 GB of build/web/marrow_visuals are tracked files the build only copies, so
the browser artifact leaves them out. They are linked from the checkout here, and
every file of the build is then compared with the manifest the build wrote: the
suites test exactly what is deployed, or this step fails.
"""
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MEDIA = 'build/web/marrow_visuals/'
TRACKED = 'app/src/main/assets/marrow_visuals/'


def complete(root):
    root = Path(root)
    files = json.loads((root / 'build/NK-QBank-web-manifest.json').read_text())['files']
    (root / MEDIA).mkdir(parents=True, exist_ok=True)
    linked = 0
    for entry in files:
        path = root / entry['path']
        if entry['path'].startswith(MEDIA) and not path.exists():
            path.symlink_to((root / TRACKED / path.name).resolve())
            linked += 1

    def differs(entry):
        path = root / entry['path']
        if not path.is_file() or path.stat().st_size != entry['bytes']:
            return True
        with path.open('rb') as stream:
            return hashlib.file_digest(stream, 'sha256').hexdigest() != entry['sha256']

    with ThreadPoolExecutor() as pool:
        wrong = [e['path'] for e, bad in zip(files, pool.map(differs, files)) if bad]
    extra = {p.relative_to(root).as_posix() for p in (root / 'build/web').rglob('*') if p.is_file()} - {e['path'] for e in files}
    if wrong or extra:
        raise SystemExit(f'Browser copy differs from the build: wrong={wrong[:5]} extra={sorted(extra)[:5]}')
    print(f'BROWSER_COPY_OK files={len(files)} linked={linked}')


if __name__ == '__main__':
    complete(ROOT)
