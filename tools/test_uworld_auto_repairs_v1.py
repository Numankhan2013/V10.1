#!/usr/bin/env python3
"""Regression tests for UWorld extractor/region hardening, UI-chrome exclusion, and prose-first rendering."""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
sys.path.insert(0, str(ROOT / 'tools/uworld_auto'))

import regions
import fix_leaks
import extract as uw_extract


def test_regions_thin_plot_line_and_prose_barrier():
    # White canvas simulating UWORLD_12299: prose line above, flat 1px line at y=104,
    # vertical axis rising to y=96, dense axes/labels cluster at y=118..200.
    a = np.full((280, 560, 3), 255, dtype=np.uint8)
    # Stem prose barrier at y=70..82
    prose = {'text': 'Radioactivity is plotted as a function of Y antigen concentration below',
             'x0': 20, 'y0': 70, 'x1': 520, 'y1': 82}
    a[74:79, 25:515] = 40
    # Vertical y-axis from y=96 down to y=200
    a[96:201, 80:82] = 20
    # 1px flat horizontal result line at y=104 (invisible to 8x8 ink>0.55 cell threshold alone)
    a[104:105, 82:290] = 35
    # Dense axes + label area at y=130..202 so cell detector creates the initial graph seed box
    a[130:202, 72:84] = 30
    a[196:204, 80:295] = 30
    a[145:195, 52:74] = 35
    a[204:220, 95:270] = 35
    found = regions.images(a, 48, 270, lines=[prose])
    assert len(found) == 1, f'Expected 1 plot box, got {found}'
    x0, y0, x1, y1 = found[0]
    assert y0 <= 104, f'Plot crop clipped flat line at y=104: got y0={y0}'
    assert y0 >= 82, f'Plot crop swallowed stem prose barrier above y=82: got y0={y0}'
    assert x1 >= 285 and y1 >= 200, f'Plot crop missed axis bounds: {found[0]}'

    # Also test a detached 1px flat line (2px gap from y-axis)
    b = a.copy()
    b[104:105, 80:85] = 255
    found2 = regions.images(b, 48, 270, lines=[prose])
    assert len(found2) == 1 and found2[0][1] <= 104, f'Detached flat line lost: {found2}'


def test_regions_exhibit_strips_zoom_and_blue_footer():
    a = np.full((340, 500, 3), 245, dtype=np.uint8)
    blue = np.array([28, 72, 168], dtype=np.uint8)
    # Viewer top toolbar
    a[10:34, :] = blue
    # Popup inset title bar (x=40..460, y=56..74)
    a[56:75, 40:460] = blue
    # Popup side borders
    a[75:310, 40:43] = blue
    a[75:310, 457:460] = blue
    # Scientific figure content
    a[100:220, 120:380] = 90
    # Solid blue viewer footer bar near bottom
    a[295:335, :] = blue
    # Simulate OCR Zoom/Notebook row right above footer (missed x0 check in old code)
    lines = [{'text': 'Zoom In Zoom Out Reset My Notebook', 'x0': 100, 'y0': 250, 'x1': 420, 'y1': 266}]
    res = regions.exhibit_figure(a, lines)
    assert res is not None
    box, win = res
    assert win[3] <= 295, f'exhibit() walked into blue footer bar: win={win}'
    assert box[3] <= 248, f'exhibit_figure() kept Zoom/Notebook row: box={box}'
    assert box[0] >= 44 and box[2] <= 456, f'exhibit_figure() kept blue side frame: box={box}'

    # Even if OCR misses the Zoom row completely, blue footer must still be excluded!
    res_no_ocr = regions.exhibit_figure(a, [])
    assert res_no_ocr is not None and res_no_ocr[0][3] <= 295, f'Blue footer leaked without OCR: {res_no_ocr}'


def test_fix_leaks_classification():
    class FakeDoc:
        def __init__(self, lines):
            self._lines = lines
        def lines(self, _page):
            return self._lines

    def mk_node(bbox):
        return {'type': 'figure', 'page': 1, 'bbox': bbox, 'role': 'explanation'}

    # Single option row crop (UWORLD_14844 class) -> drop
    d1 = FakeDoc([{'text': 'B. Focal ischemic cardiomyocyte necrosis (3%)', 'x0': 10, 'y0': 10, 'x1': 300, 'y1': 24}])
    assert fix_leaks.panel_figure_kind(d1, mk_node([0, 0, 320, 36])) == 'drop'

    # Answered choice table screenshot (UWORLD_18536 class) -> drop
    d2 = FakeDoc([
        {'text': 'A. Decreased Decreased (2%)', 'x0': 10, 'y0': 10, 'x1': 300, 'y1': 24},
        {'text': 'B. Increased Normal (49%)', 'x0': 10, 'y0': 30, 'x1': 300, 'y1': 44},
    ])
    assert fix_leaks.panel_figure_kind(d2, mk_node([0, 0, 350, 120])) == 'drop'

    # Popup exhibit with leaked Zoom/Notebook/t.me (UWORLD_8610 class) -> recrop (never drop real X-ray!)
    d3 = FakeDoc([
        {'text': 'Pneumothorax', 'x0': 200, 'y0': 20, 'x1': 320, 'y1': 40},
        {'text': 'Zoom In Zoom Out Reset My Notebook https://t.me/USMLEWorldStep1', 'x0': 100, 'y0': 400, 'x1': 500, 'y1': 420},
    ])
    assert fix_leaks.panel_figure_kind(d3, mk_node([0, 0, 1000, 460])) == 'recrop'

    # Clean scientific diagram -> None
    d4 = FakeDoc([{'text': 'Normal left ventricular cardiac cycle', 'x0': 100, 'y0': 20, 'x1': 350, 'y1': 40}])
    assert fix_leaks.panel_figure_kind(d4, mk_node([0, 0, 500, 300])) is None


def test_extract_source_guards_and_ordering():
    src = (ROOT / 'tools/uworld_auto/extract.py').read_text(encoding='utf-8')
    assert 'def is_ui_panel(' in src
    assert 'for sv in scroll:' in src
    assert "issues.append('clipped explanation opening (heading not found)')" in src
    assert "issues.append('visual cue in stem without stem figure')" in src
    assert "ex['role'] = 'question'" in src
    assert 'anchored_e' in src and 'unanchored_e' in src
    assert "if not (m['kind'] == 'image' and m['role'] == 'explanation')" not in src


def test_upscale_gate_and_rerender_dry_run():
    r = subprocess.run([sys.executable, 'tools/uworld_auto/upscale_figures.py', 'immunology'],
                       cwd=ROOT, capture_output=True, text=True)
    assert r.returncode != 0 and 'rerender.py' in (r.stdout + r.stderr)

    rr = subprocess.run([sys.executable, 'tools/uworld_auto/rerender.py', 'immunology', '--only-upscaled', '--dry-run'],
                        cwd=ROOT, capture_output=True, text=True, check=True)
    # Shipped Real-ESRGAN crops were replaced with native 2x rasters.
    # --only-upscaled now skips those native crops and the hash-pinned excluded UI figures.
    assert 'would render 0 crops' in rr.stdout, rr.stdout


def test_excluded_ui_figures_pins():
    ledger = json.loads((ROOT / 'data/uworld/excluded_ui_figures.json').read_text(encoding='utf-8'))
    assert ledger['count'] == len(ledger['excluded']) == 457
    by_name = {}
    for fp in (ROOT / 'data/uworld/prepared').glob('*/figures/*.webp'):
        by_name[fp.name] = fp
    for entry in ledger['excluded']:
        fname = entry['asset'].rsplit('/', 1)[-1]
        fp = by_name.get(fname)
        assert fp and fp.exists(), f'Missing excluded asset: {fname}'
        digest = hashlib.sha256(fp.read_bytes()).hexdigest()
        assert digest == entry['sha256'], f'SHA mismatch for {fname}'


def test_offline_cache_and_packaging_guards():
    sw = (ROOT / 'app/src/main/assets/sw.js').read_text(encoding='utf-8')
    assert "const IMAGE_CACHE='nk-qbank-images';" in sw
    assert 'isOnDemandImage(url)' in sw and "key!==IMAGE_CACHE" in sw
    assert "[SHELL_CACHE,RUNTIME_CACHE,MEDIA_CACHE,IMAGE_CACHE]" in sw
    web_dist = (ROOT / 'tools/build_web_dist.py').read_text(encoding='utf-8')
    assert "glob('collection-*.js')" in web_dist
    fig_builder = (ROOT / 'tools/build_uworld_reviewed_figures.py').read_text(encoding='utf-8')
    assert "for pattern in ('*.png', '*.webp'):" in fig_builder
    verifier = (ROOT / 'tools/verify_uworld_media_package.py').read_text(encoding='utf-8')
    assert '_excluded_assets()' in verifier and 'packaged_uworld' in verifier
    auto_col = (ROOT / 'tools/uworld_auto_collection.py').read_text(encoding='utf-8')
    assert "st_mtime_ns" in auto_col and "_drop_excluded(opt.get('figure'))" in auto_col


def test_uworld_session_and_abandon_contracts():
    cpr = (ROOT / 'app/src/main/modules/continue_practice_resume.js').read_text(encoding='utf-8')
    assert 'pending.options||null' in cpr and "s.practiceContext?.topicId==='uworld-custom'" in cpr
    assert 'uworldTestMeta:JSON.parse(JSON.stringify(s.uworldTestMeta))' in cpr
    abandon = (ROOT / 'app/src/main/modules/session_abandon.js').read_text(encoding='utf-8')
    assert "s.originRoute==='uworld'?'uworld':'tests'" in abandon
    assert "'uworld']" in abandon
    search = (ROOT / 'app/src/main/modules/search_scopes.js').read_text(encoding='utf-8')
    assert 'educational_objective' in search
    html = (ROOT / 'app/src/main/assets/index.html').read_text(encoding='utf-8')
    assert 'if(NK_UWORLD_BIOCHEMISTRY_BANK){' in html
    assert 'nkUworldEligible' in html


def test_uworld_renderer_transforms():
    mod = (ROOT / 'app/src/main/modules/uworld_biochemistry.js').read_text(encoding='utf-8')
    script = r'''
const assert = require('assert');
global.window = globalThis;
const esc = v => String(v ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;');
const nkScientificMarkup = v => esc(v);
const navIcon = () => '<svg></svg>';
let nkStudySupport = q => 'INC:' + q.id, nkQuestionStemMarkup = q => q.question;
let nkValidQuestionOption = () => true, render = () => {}, startSession = () => true, practiceOne = () => true;
let nkCbtEligible = () => true, nkQuestionsForModuleDraft = () => [], nkRevisionDeskData = () => ({});
nkRevisionDeskData.peek = () => ({wrong: [{id:'ok',bank:'Marrow'},{id:'bad',bank:'UWorld'}]});
let nkQuestionPresentationFor = q => ({valid: q.id !== 'bad'});
let chapterStats = () => ({}), activeBank = 'UWorld', chapterQuestions = () => [];
let dashboard = () => '', nkStudyLibraryPage = () => '', bankPage = () => '', topics = () => '';
let nkTopicSection = () => 'Inc', chapterPage = () => '', nkModuleSelectedRecords = () => [];
const nkAllStudyQuestions = () => [], nkFindStudyQuestion = () => null, showToast = () => {};
const nkFormatQuestionTime = String, NK_UWORLD_COLLECTIONS = [], NK_UWORLD_BIOCHEMISTRY_BANK = {subject: 'UWorld · Biochemistry'};
const qAttempts = () => [], fmtNum = String, shell = x => x, state = {activeSession: null}, location = {hostname: 'localhost'};
const document = {addEventListener: () => {}, querySelectorAll: () => [], querySelector: () => null};
''' + mod + r'''
const q = {id: 'UWORLD_999', bank: 'UWorld', options: [{letter:'A',text:'x'}], uworldDocument: {question_blocks: [{type:'figure',asset:'stem.webp',role:'question'},{type:'figure',asset:'extra.webp',role:'explanation'}]}};
const html = nkUworldNodes([
  {type: 'figure', asset: 'a.webp', role: 'explanation'},
  {type: 'figure', asset: 'b.webp', role: 'explanation'},
  {type: 'paragraph', text: 'QUWorld Main mechanism: • Alpha: First effect • Beta: Second effect.\n\nTrailing summary paragraph.(Choice J) Option J text.'},
  {type: 'paragraph', text: '(Choice E).'},
  {type: 'paragraph', text: '(Choice C).'},
  {type: 'paragraph', text: 'Dangling body text explaining choice C.'},
], q, {proseFirst: true});
assert(html.indexOf('Main mechanism:') < html.indexOf('nk-uworld-exhibits'), 'Prose must precede uncaptioned leading exhibits');
assert(html.indexOf('nk-uworld-exhibits') < html.indexOf('nk-uworld-choices'), 'Exhibits must precede choice discussions');
assert(!html.includes('QUWorld'), 'QUWorld OCR watermark must be stripped');
assert(html.includes('<ul class="nk-uworld-list"><li><strong>Alpha:</strong> First effect</li>'), 'Inline bullets must render semantic ul');
assert(html.includes('</ul><p>Trailing summary paragraph.</p>'), 'Trailing paragraph after blank line must stay outside ul');
assert(html.includes('<h4>Choice J</h4>'), 'Glued .(Choice J) must split and use singular Choice J');
assert(!html.includes('<h4>Choice E</h4>'), 'Orphan label-only (Choice E). followed by another choice must be skipped');
assert(html.includes('<h4>Choice C</h4><p>Dangling body text explaining choice C.</p>'), 'Dangling (Choice C). must merge with body');
assert(nkUworldCleanProse('Glycolysis <0uworld This patient') === 'Glycolysis This patient', 'Inline <0uworld watermark stripped');
assert(nkUworldCleanProse('TXA2. <euworld Peptic ulcers') === 'TXA2. Peptic ulcers', 'Inline <euworld watermark stripped');
assert(nkUworldCleanProse('GMP OUWorld Gout') === 'GMP Gout', 'Inline OUWorld watermark stripped');
assert(nkUworldCleanProse('USMLEWorld, LLC This patient') === 'This patient', 'USMLEWorld, LLC watermark stripped');
assert(nkUworldCleanProse('UWorld, LLC This patient') === 'This patient', 'UWorld, LLC watermark stripped');
assert(nkUworldCleanProse('Reviewed in UWorld 2024.') === 'Reviewed in UWorld 2024.', 'Plain UWorld mention preserved');
assert.deepStrictEqual(nkUworldRequiredAssets(q), ['stem.webp'], 'Required assets must only include role=question stem figures');
assert.strictEqual(typeof nkRevisionDeskData.peek, 'function', 'nkRevisionDeskData.peek must survive wrapping');
assert.deepStrictEqual(nkRevisionDeskData.peek().wrong.map(x => x.id), ['ok'], 'peek must filter ineligible UWorld questions');
const one = nkUworldNodes([
  {type: 'paragraph', text: 'Findings include: • Small bowel lymphocytosis'},
  {type: 'paragraph', text: '• Crypt hyperplasia ◦ Elongation ◦ More mitoses\n\nProse again.'},
  {type: 'paragraph', text: '(Choice A) Wrong because: • First • Second'},
  {type: 'figure', asset: 'late.webp', caption: 'Villi', role: 'explanation', bbox: [10, 20, 110, 70]},
  {type: 'table', columns: ['A', 'B'], rows: [['x', 'y']]},
  {type: 'paragraph', text: 'IBS = irritable bowel syndrome.'},
  {type: 'paragraph', text: '(Choice B) Also wrong.'},
], q, {proseFirst: true});
assert(!/[•◦]/.test(one), 'No bullet character may reach the page');
assert(one.includes('<p>Findings include:</p><ul class="nk-uworld-list"><li>Small bowel lymphocytosis</li><li>Crypt hyperplasia<ul><li>Elongation</li><li>More mitoses</li></ul></li></ul><p>Prose again.</p>'), 'One bullet is a list, neighbouring lists join, and sub-items nest: ' + one);
assert(one.indexOf('late.webp') > 0 && one.indexOf('late.webp') < one.indexOf('nk-uworld-choices'), 'A figure stored after the choices must come before them');
assert(one.indexOf('IBS = irritable') < one.indexOf('nk-uworld-choices') && one.indexOf('IBS = irritable') > one.indexOf('<table'), 'An abbreviation key travels with its table');
assert(one.includes('<h4>Choice A</h4><p>Wrong because:</p><ul class="nk-uworld-list">'), 'A list inside a choice discussion is a list');
assert(one.includes('aspect-ratio:100/50'), 'A figure holds its place while it loads');
const halves = nkUworldNodes([
  {type: 'figure', asset: 'top.webp', role: 'explanation', page: 5, bbox: [46, 58, 789, 677]},
  {type: 'figure', asset: 'end.webp', role: 'explanation', page: 6, bbox: [46, 601, 789, 640]},
  {type: 'figure', asset: 'other.webp', role: 'explanation', page: 7, bbox: [300, 110, 900, 590]},
], q, {});
assert((halves.match(/<figure/g) || []).length === 2 && halves.indexOf('top.webp') < halves.indexOf('end.webp') && halves.includes('is-joined'), 'A table captured in two halves is one figure: ' + halves);
console.log('UWORLD_RENDERER_REPAIRS_OK');
'''
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False) as tf:
        tf.write(script)
        path = Path(tf.name)
    try:
        r = subprocess.run(['node', str(path)], check=True, capture_output=True, text=True)
        assert 'UWORLD_RENDERER_REPAIRS_OK' in r.stdout
    finally:
        path.unlink(missing_ok=True)


def main():
    test_regions_thin_plot_line_and_prose_barrier()
    test_regions_exhibit_strips_zoom_and_blue_footer()
    test_fix_leaks_classification()
    test_extract_source_guards_and_ordering()
    test_upscale_gate_and_rerender_dry_run()
    test_excluded_ui_figures_pins()
    test_offline_cache_and_packaging_guards()
    test_uworld_session_and_abandon_contracts()
    test_uworld_renderer_transforms()
    print('UWORLD_AUTO_REPAIRS_V1_OK')


if __name__ == '__main__':
    main()
