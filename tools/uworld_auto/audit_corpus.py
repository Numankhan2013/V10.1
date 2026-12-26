#!/usr/bin/env python3
"""Deterministic corpus defect audit across all prepared UWorld collections.

Usage:
  python3 tools/uworld_auto/audit_corpus.py [--out PATH] [--with-pixels]

Reads only committed JSON/JSONL/WebP files (never requires LFS PDFs or numpy)
and writes a structured defect manifest so PDF-side repairs (re-cropping,
opening recovery, native-PDF re-rendering, leak removal) can target exact IDs.
"""
import argparse
import collections
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))
from uworld_reviewed_document import figure_asset

VISUAL_CUE_RE = re.compile(
    r'\b(shown (?:below|in the (?:image|graph|figure|diagram|photograph|tracing|table|radiograph|scan|photomicrograph|ECG))'
    r'|graph below|image below|figure below|diagram below|photograph below|tracing below|radiograph below'
    r'|CT scan below|following (?:image|graph|figure|diagram|photograph|tracing|ECG|CT|MRI|x-ray|radiograph|photomicrograph|biopsy|ecg)'
    r'|arrows? (?:in|point)|arrow shown|as seen in the (?:image|graph|figure|diagram|photograph|CT|MRI|tracing))\b',
    re.I,
)
UW_LEAK_RE = re.compile(r'\b[QOC]UWorld\b')


def _is_uworld_blue(rgb):
    r, g, b = rgb
    return b > 120 and (b - r) > 70 and (b - g) > 45 and r < 110


def _pixel_checks(fp):
    from PIL import Image
    with Image.open(fp) as im:
        w, h = im.size
        rgb = im.convert('RGB')
        px = rgb.load()
        step_x = max(1, w // 320)
        xs = range(0, w, step_x)
        blue_bot = 0
        blue_top = 0
        y_bot = range(max(0, h - 4), h)
        y_top = range(0, min(4, h))
        for y in y_bot:
            for x in xs:
                if _is_uworld_blue(px[x, y]):
                    blue_bot += 1
        for y in y_top:
            for x in xs:
                if _is_uworld_blue(px[x, y]):
                    blue_top += 1
        denom_bot = max(1, len(y_bot) * len(xs))
        denom_top = max(1, len(y_top) * len(xs))
        edges = {
            'top': round(sum(1 for x in xs if min(px[x, 0]) < 160) / max(1, len(xs)), 2),
            'bot': round(sum(1 for x in xs if min(px[x, h - 1]) < 160) / max(1, len(xs)), 2),
            'left': round(sum(1 for y in range(0, h, max(1, h // 240)) if min(px[0, y]) < 160) / max(1, len(range(0, h, max(1, h // 240)))), 2),
            'right': round(sum(1 for y in range(0, h, max(1, h // 240)) if min(px[w - 1, y]) < 160) / max(1, len(range(0, h, max(1, h // 240)))), 2),
        }
        ds = rgb.resize((48, 48))
        raw = ds.tobytes()
        nonwhite = sum(1 for i in range(0, len(raw), 3) if min(raw[i], raw[i + 1], raw[i + 2]) < 235) / (len(raw) // 3)
        return {
            'width': w,
            'height': h,
            'blue_top': round(blue_top / denom_top, 2),
            'blue_bot': round(blue_bot / denom_bot, 2),
            'nonwhite': round(nonwhite, 3),
            'edges': edges,
        }


def run_audit(with_pixels=False):
    prep = ROOT / 'data/uworld/prepared'
    ledger_path = ROOT / 'data/uworld/excluded_ui_figures.json'
    excluded_assets = set()
    if ledger_path.exists():
        excluded_assets = {e['asset'] for e in json.loads(ledger_path.read_text(encoding='utf-8')).get('excluded', [])}

    collections_summary = []
    lowercase_openings = []
    visual_cue_missing_stem = []
    high_figure_questions = []
    blocked_questions = []
    unowned_pages = []
    blue_footer_candidates = []
    tiny_figures = []
    stem_edge_clips = []
    expl_edge_clips_count = 0
    uw_ocr_leaks = []
    empty_objectives = []
    dangling_choices = 0
    mid_paragraph_choices = 0
    inline_bullet_paragraphs = 0
    upscaled_by_slug = {}
    hash_to_refs = collections.defaultdict(list)
    total_q = total_verified = total_blocked = total_stem_figs = total_expl_figs = total_upscaled = total_kept_orig = 0

    for mpath in sorted(prep.glob('*/manifest.json')):
        slug = mpath.parent.name
        m = json.loads(mpath.read_text(encoding='utf-8'))
        sha = m['source_sha256']
        up_path = mpath.parent / 'upscaled.json'
        up = json.loads(up_path.read_text(encoding='utf-8')) if up_path.exists() else {}
        n_up = sum('->' in str(v) for v in up.values())
        n_ko = sum(str(v).startswith('kept-original') for v in up.values())
        n_photo = sum(v == 'photo-kept' for v in up.values())
        upscaled_by_slug[slug] = {'upscaled': n_up, 'kept_original': n_ko, 'photo_kept': n_photo}
        total_upscaled += n_up
        total_kept_orig += n_ko
        unowned = m.get('unowned_pages', [])
        unowned_count = sum(len(u.get('pages', [])) for u in unowned)
        if unowned_count:
            unowned_pages.append({'slug': slug, 'count': unowned_count, 'entries': unowned})

        s_q = s_blk = s_low = s_cue = s_high = 0
        for bpath in sorted((mpath.parent / 'reviewed').glob('batch-*.json')):
            for d in json.loads(bpath.read_text(encoding='utf-8'))['records']:
                s_q += 1
                total_q += 1
                qid = d['id']
                if d.get('status') == 'verified':
                    total_verified += 1
                else:
                    s_blk += 1
                    total_blocked += 1
                    blocked_questions.append({
                        'slug': slug,
                        'id': qid,
                        'pages': d.get('reviewed_pages', []),
                        'issues': d.get('issues', []),
                    })
                q_figs = [n for n in d.get('question_blocks', []) if n.get('type') == 'figure']
                e_figs = [n for n in d.get('explanation', []) if n.get('type') == 'figure']
                pars = [n.get('text', '') for n in d.get('explanation', []) if n.get('type') == 'paragraph']
                total_stem_figs += len(q_figs)
                total_expl_figs += len(e_figs)

                if not (d.get('educational_objective') or '').strip():
                    empty_objectives.append({'slug': slug, 'id': qid, 'pages': d.get('reviewed_pages', [])})

                if pars and pars[0].strip() and pars[0].strip()[0].islower():
                    s_low += 1
                    lowercase_openings.append({
                        'slug': slug,
                        'id': qid,
                        'pages': d.get('reviewed_pages', []),
                        'opening': pars[0].strip()[:140],
                        'has_expl_figs': len(e_figs),
                    })

                for p in pars:
                    if re.fullmatch(r'\(Choices?\s+[^)]*\)\.?', p.strip(), re.I):
                        dangling_choices += 1
                    if re.search(r'(?<!^)\.\s+\(Choices?\s+[A-J]', p):
                        mid_paragraph_choices += 1
                    if '•' in p:
                        inline_bullet_paragraphs += 1
                    m_leak = UW_LEAK_RE.search(p)
                    if m_leak:
                        uw_ocr_leaks.append({'slug': slug, 'id': qid, 'token': m_leak.group(0)})

                active_ef = [n for n in e_figs if figure_asset(qid, n, sha, 'webp') not in excluded_assets]
                if len(active_ef) >= 6:
                    s_high += 1
                    high_figure_questions.append({
                        'slug': slug,
                        'id': qid,
                        'pages': d.get('reviewed_pages', []),
                        'expl_figs_total': len(e_figs),
                        'expl_figs_after_excluded': len(active_ef),
                        'stem_figs': len(q_figs),
                    })

                cue = VISUAL_CUE_RE.search(d.get('question', ''))
                if not q_figs and cue:
                    s_cue += 1
                    visual_cue_missing_stem.append({
                        'slug': slug,
                        'id': qid,
                        'status': d.get('status'),
                        'cue': cue.group(0),
                        'pages': d.get('reviewed_pages', []),
                        'question_blocks_types': [n.get('type') for n in d.get('question_blocks', [])],
                        'expl_figs': [{'page': n['page'], 'bbox': n['bbox']} for n in e_figs],
                    })

                if with_pixels:
                    for n in q_figs + e_figs:
                        asset = figure_asset(qid, n, sha, 'webp')
                        name = Path(asset).name
                        fp = mpath.parent / 'figures' / name
                        if not fp.exists():
                            continue
                        px = _pixel_checks(fp)
                        if px['width'] < 120 or px['height'] < 60:
                            tiny_figures.append({
                                'slug': slug, 'id': qid, 'role': n['role'], 'page': n['page'],
                                'bbox': n['bbox'], 'asset': asset, 'size': [px['width'], px['height']],
                                'excluded': asset in excluded_assets,
                            })
                        if (px['blue_bot'] > 0.5 or px['blue_top'] > 0.5) and asset not in excluded_assets:
                            blue_footer_candidates.append({
                                'slug': slug, 'id': qid, 'role': n['role'], 'page': n['page'],
                                'bbox': n['bbox'], 'asset': asset, 'size': [px['width'], px['height']],
                                'blue_top': px['blue_top'], 'blue_bot': px['blue_bot'],
                                'likely_kind': 'popup-with-toolbar-or-footer' if px['width'] >= 1100 else 'option-box-or-banner-check',
                            })
                        hit = {k: v for k, v in px['edges'].items() if v > 0.25}
                        if hit and len(hit) < 4 and px['nonwhite'] < 0.85 and asset not in excluded_assets:
                            if n['role'] == 'question':
                                stem_edge_clips.append({
                                    'slug': slug, 'id': qid, 'page': n['page'], 'bbox': n['bbox'],
                                    'asset': asset, 'size': [px['width'], px['height']], 'edges': hit,
                                })
                            else:
                                expl_edge_clips_count += 1

        fig_dir = mpath.parent / 'figures'
        if fig_dir.exists():
            for wf in sorted(fig_dir.glob('*.webp')):
                digest = hashlib.sha256(wf.read_bytes()).hexdigest()[:16]
                qid_guess = '_'.join(wf.name.split('-')[:-1])
                hash_to_refs[digest].append({'slug': slug, 'id': qid_guess, 'file': wf.name})

        collections_summary.append({
            'slug': slug,
            'questions': s_q,
            'blocked': s_blk,
            'unowned_pages': unowned_count,
            'lowercase_openings': s_low,
            'visual_cue_missing_stem': s_cue,
            'high_figure_6plus': s_high,
            'upscaled': n_up,
            'kept_original': n_ko,
        })

    dup_hashes = [
        {'hash': h, 'qids': sorted({r['id'] for r in refs}), 'count': len(refs)}
        for h, refs in sorted(hash_to_refs.items())
        if len({r['id'] for r in refs}) > 1
    ]

    return {
        'schema_version': 1,
        'generated_for': 'UWorld concrete repair pass (2026-12-25)',
        'scope': '18 prepared collections under data/uworld/prepared (3 older collections biochem/ophth/poisoning audited separately)',
        'totals': {
            'questions': total_q,
            'verified': total_verified,
            'blocked': total_blocked,
            'unowned_pages': sum(u['count'] for u in unowned_pages),
            'stem_figures': total_stem_figs,
            'explanation_figures': total_expl_figs,
            'excluded_ui_figures_ledger': len(excluded_assets),
            'real_esrgan_upscaled': total_upscaled,
            'kept_original': total_kept_orig,
            'lowercase_explanation_openings': len(lowercase_openings),
            'empty_objectives': len(empty_objectives),
            'visual_cue_missing_stem_figure': len(visual_cue_missing_stem),
            'high_figure_6plus_after_excluded': len(high_figure_questions),
            'duplicate_figure_hashes_across_qids': len(dup_hashes),
            'dangling_choice_paragraphs': dangling_choices,
            'mid_paragraph_choices': mid_paragraph_choices,
            'inline_bullet_paragraphs': inline_bullet_paragraphs,
            'uw_ocr_leaks': len(uw_ocr_leaks),
            'blue_chrome_not_excluded': len(blue_footer_candidates) if with_pixels else None,
            'tiny_figures': len(tiny_figures) if with_pixels else None,
            'stem_partial_edge_clips': len(stem_edge_clips) if with_pixels else None,
            'explanation_partial_edge_clips_count': expl_edge_clips_count if with_pixels else None,
        },
        'collections': collections_summary,
        'upscaled_by_slug': upscaled_by_slug,
        'visual_cue_missing_stem': visual_cue_missing_stem,
        'lowercase_openings': lowercase_openings,
        'blocked_questions': blocked_questions,
        'empty_objectives': empty_objectives,
        'uw_ocr_leaks': uw_ocr_leaks,
        'blue_chrome_not_excluded': blue_footer_candidates,
        'tiny_figures': tiny_figures,
        'stem_edge_clips': stem_edge_clips,
        'high_figure_questions': high_figure_questions,
        'unowned_pages': unowned_pages,
        'duplicate_figure_hashes': dup_hashes,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', help='Write JSON manifest to path')
    ap.add_argument('--with-pixels', action='store_true', help='Inspect committed WebP pixels via Pillow')
    args = ap.parse_args()
    report = run_audit(with_pixels=args.with_pixels)
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
        print(f'Wrote {out} ({out.stat().st_size} bytes)')
    print(json.dumps(report['totals'], indent=2))


if __name__ == '__main__':
    main()
