#!/usr/bin/env python3
"""Re-render a collection's committed crops cleanly from source PDFs (no GAN upscaling).

Usage:
  rerender.py <slug> [--scale 2.0] [--quality 92] [--only-upscaled] [--ids UWORLD_12299,...] [--only-missing] [--dry-run]

Replaces Real-ESRGAN-upscaled crops with crisp native-PDF rasters (default 2.0x = 144 dpi,
WebP q92) and records restored crops in upscaled.json as 'native-pdf-<scale>x: WxH'.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
from package import render_crop, lfs_path, ROOT, save_crop
from pdfpages import Doc
from uworld_reviewed_document import figure_asset
from uworld_auto_collection import _excluded_ui_figures


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('slug')
    ap.add_argument('--scale', type=float, default=2.0)
    ap.add_argument('--quality', type=int, default=92)
    ap.add_argument('--only-upscaled', action='store_true', help='Re-render only figures previously upscaled by Real-ESRGAN')
    ap.add_argument('--only-missing', action='store_true', help='Render only crops that are not on disk; delete nothing')
    ap.add_argument('--ids', help='Comma-separated UWORLD_<id> filter')
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()

    id_filter = {x.strip() for x in args.ids.split(',') if x.strip()} if args.ids else None
    src = ROOT / 'data/uworld/prepared' / args.slug
    m = json.loads((src / 'manifest.json').read_text(encoding='utf-8'))
    up_path = src / 'upscaled.json'
    up = json.loads(up_path.read_text(encoding='utf-8')) if up_path.exists() else {}
    pdf = lfs_path(ROOT / m['source_pdf'])[0]
    yoff = None if args.dry_run else Doc(pdf).yoff
    # Excluded UI crops are hash-pinned and dropped before shipping.
    excluded = {asset.rsplit('/', 1)[-1] for asset in _excluded_ui_figures()}

    want = set()
    rendered = 0
    for b in sorted((src / 'reviewed').glob('batch-*.json')):
        for d in json.loads(b.read_text(encoding='utf-8'))['records']:
            for n in d.get('question_blocks', []) + d['explanation']:
                if n['type'] != 'figure':
                    continue
                name = Path(figure_asset(d['id'], n, m['source_sha256'], 'webp')).name
                want.add(name)
                if id_filter and d['id'] not in id_filter:
                    continue
                if args.only_upscaled and '->' not in str(up.get(name, '')):
                    continue
                if args.only_upscaled and name in excluded:
                    continue
                if args.only_missing and (src / 'figures' / name).exists():
                    continue
                if args.dry_run:
                    rendered += 1
                    continue
                im = render_crop(pdf, n['page'], n['bbox'], yoff, scale=args.scale)
                target = src / 'figures' / name
                im.save(target, 'WEBP', quality=args.quality, method=6)
                up[name] = f'native-pdf-{args.scale:g}x: {im.width}x{im.height}'
                rendered += 1

    if not args.dry_run and not args.only_upscaled and not args.only_missing and not id_filter:
        for f in (src / 'figures').glob('*'):
            if f.name not in want:
                f.unlink()
    if not args.dry_run and rendered and up_path.exists():
        up_path.write_text(json.dumps(up, indent=0, sort_keys=True), encoding='utf-8')
    print(f'{args.slug}: {"would render" if args.dry_run else "rendered"} {rendered} crops (total refs {len(want)}) scale={args.scale:g}x q={args.quality}')


if __name__ == '__main__':
    main()
