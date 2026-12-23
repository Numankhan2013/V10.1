#!/usr/bin/env python3
"""Unit checks for the UWorld-only clinical study workspace, explanation formatting, and excluded UI figures."""
import hashlib
import json
import re
import subprocess
from pathlib import Path
from app_page import app_css, app_source, css_section

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / 'app/src/main/modules/uworld_workspace.js'
UW_MOD = ROOT / 'app/src/main/modules/uworld_biochemistry.js'


def main():
    js = MOD.read_text(encoding='utf-8')
    # Zero eval/Function in calculator or workspace logic.
    assert not re.search(r'\beval\s*\(|\bnew\s+Function\b', js), 'unsafe dynamic eval found'
    # Zero tutorial/tip/bloat copy in executable code/UI strings.
    code_only = re.sub(r'/\*.*?\*/|//[^\n]*', '', js, flags=re.S).lower()
    for banned in ('tip:', 'pro tip', 'just like uworld', 'tutorial'):
        assert banned not in code_only, f'unexpected tip/bloat copy: {banned!r}'
    # Strictly scoped to bank === 'UWorld', observes transaction-committed renders, and Labs drawer removed.
    assert "q.bank === 'UWorld'" in js
    assert 'MutationObserver' in js
    assert 'nk-uw-active' in js
    assert 'nk-uw-labs' not in js, 'Lab Values drawer must stay removed'
    assert 'Lab Values' not in code_only, 'Lab Values button must stay removed'
    assert 'is-wide' in js and '.nk-uworld-stem' in js
    # Uses exact notStudied schema ({on:true}).
    assert 'flagged[String(id)]?.on === true' in js
    # Safe calculator expression evaluator tests.
    fn_match = re.search(r'function nkUwSafeEval\(raw\)\s*\{.*?\n  \}', js, re.S)
    assert fn_match, 'nkUwSafeEval not found'
    probe = fn_match.group(0) + '\n' + r'''
console.log(JSON.stringify({
  add: nkUwSafeEval('2+3*4'),
  paren: nkUwSafeEval('(2+3)*4'),
  div: nkUwSafeEval('10/4'),
  divZero: nkUwSafeEval('10/0'),
  neg: nkUwSafeEval('-5+8'),
  pct: nkUwSafeEval('200%15'),
  empty: nkUwSafeEval(''),
  bad: nkUwSafeEval('2+*3'),
  inject: nkUwSafeEval('alert(1)'),
}));
'''
    out = json.loads(subprocess.run(['node', '-e', probe], capture_output=True, text=True, check=True).stdout)
    assert out['add'] == '14', out
    assert out['paren'] == '20', out
    assert out['div'] == '2.5', out
    assert out['divZero'] == 'Err', out
    assert out['neg'] == '3', out
    assert out['pct'] == '30', out
    assert out['empty'] == '0', out
    assert out['bad'] == 'Err', out
    assert out['inject'] == 'Err', out

    # Explanation renderer behavior checks (inline bullets, QUWorld watermark, dangling Choice X., proseFirst).
    uw_js = UW_MOD.read_text(encoding='utf-8')
    fns = '\n'.join(re.findall(r'(  function nkUworld(?:CleanProse|LineMarkup|Paragraph|FigureMarkup|Table|Nodes)\([\s\S]*?\n  \})', uw_js))
    exp_probe = f'''
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
const nkScientificMarkup = s => esc(s);
const nkUworldAssetUrl = a => './' + a;
const navIcon = () => '';
{fns}
const q = {{ id: 'UWORLD_1', options: [] }};
console.log(JSON.stringify({{
  bullet: nkUworldParagraph('Two types: • Alpha: fast • Beta: slow'),
  watermark: nkUworldParagraph('QUWorld This patient has CKD.'),
  cWatermark: nkUworldParagraph('CUWorld Unilateral renal hypoperfusion.'),
  newline: nkUworldParagraph('p1 = 1/2\\np2 = 1/2'),
  choiceMerge: nkUworldNodes([
    {{type:'paragraph', text:'(Choice A).'}},
    {{type:'paragraph', text:'Wrong because reasons.'}}
  ], q, {{proseFirst:true}}),
  choiceSplit: nkUworldNodes([
    {{type:'paragraph', text:'Treat with diet (Choice D). Keep alpha chains tight. (Choices A, B, D, E, and F) None of the other amino acids fit.'}}
  ], q, {{proseFirst:true}}),
  proseFirst: nkUworldNodes([
    {{type:'figure', asset:'a.webp', caption:''}},
    {{type:'figure', asset:'b.webp', caption:''}},
    {{type:'paragraph', text:'Main reasoning.'}},
    {{type:'paragraph', text:'(Choice A) Distractor.'}}
  ], q, {{proseFirst:true}}),
  reviewedKept: nkUworldNodes([
    {{type:'figure', asset:'a.webp', caption:'Inline fig'}},
    {{type:'paragraph', text:'Main reasoning.'}}
  ], q, {{proseFirst:true}}),
}}));
'''
    res = json.loads(subprocess.run(['node', '-e', exp_probe], capture_output=True, text=True, check=True).stdout)
    assert '<ul class="nk-uworld-list">' in res['bullet'] and '<strong>Alpha:</strong>' in res['bullet'], res['bullet']
    assert 'QUWorld' not in res['watermark'] and res['watermark'].startswith('<p>This patient'), res['watermark']
    assert 'CUWorld' not in res['cWatermark'] and res['cWatermark'].startswith('<p>Unilateral'), res['cWatermark']
    assert 'p1 = 1/2<br>p2 = 1/2' in res['newline'], res['newline']
    assert 'Choice A' in res['choiceMerge'] and 'Wrong because reasons.' in res['choiceMerge'], res['choiceMerge']
    assert 'Treat with diet (Choice D). Keep alpha chains tight.' in res['choiceSplit'], res['choiceSplit']
    assert 'nk-uworld-choice-discussion' in res['choiceSplit'] and 'Choices A, B, D, E, and F' in res['choiceSplit'], res['choiceSplit']
    assert res['proseFirst'].index('Main reasoning.') < res['proseFirst'].index('Exhibits &amp; summary tables (2)') < res['proseFirst'].index('Understanding the other choices'), res['proseFirst']
    assert res['reviewedKept'].index('Inline fig') < res['reviewedKept'].index('Main reasoning.'), res['reviewedKept']

    # Excluded UI-chrome figure ledger integrity (all entries SHA-256 verified).
    ledger = json.loads((ROOT / 'data/uworld/excluded_ui_figures.json').read_text(encoding='utf-8'))
    assert ledger['count'] == len(ledger['excluded']) and ledger['count'] >= 100
    for entry in ledger['excluded']:
        hits = list((ROOT / 'data/uworld/prepared').glob(f"*/figures/{Path(entry['asset']).name}"))
        assert hits and hashlib.sha256(hits[0].read_bytes()).hexdigest() == entry['sha256'], entry

    # JS syntax check.
    subprocess.run(['node', '--check', str(MOD)], check=True)
    subprocess.run(['node', '--check', str(UW_MOD)], check=True)

    # Module wired exactly once into assembled source.
    page = app_source()
    assert page.count('/* NK_UWORLD_WORKSPACE_V1_START') == 1
    assert '/* @module uworld_workspace.js */' in (ROOT / 'app/src/main/assets/index.html').read_text()

    # CSS section ordering (before visual refinement) & strict html.nk-uw-active scoping.
    sheet = app_css()
    uw_css = css_section('nk-uworld-workspace-v1')
    assert sheet.count('/* ── nk-uworld-workspace-v1 ── */') == 1
    assert sheet.index('/* ── nk-uworld-workspace-v1 ── */') < sheet.index('/* ── nk-visual-refinement-v1 ── */')
    assert 'html.nk-uw-active[data-nk-theme="dark"]' in uw_css
    assert ':not(.correct):not(.wrong):not(.selected)' in uw_css
    assert not re.search(r'(?<![\w-])content\s*:', uw_css), 'workspace CSS must not inject text content'
    body_no_comments = re.sub(r'/\*.*?\*/', '', uw_css, flags=re.S)
    for m in re.finditer(r'(@?[^{}]+)\{', body_no_comments):
        sel = m.group(1).strip()
        if not sel or sel.startswith('@'):
            continue
        for part in re.split(r',(?![^()]*\))', sel):
            p = part.strip()
            if not p:
                continue
            allowed = (
                p.startswith('html.nk-uw-active')
                or '.nkr-diff' in p
                or '.nkr-stars' in p
                or 'nk-uworld-cohort' in p
            )
            assert allowed, f'Unscoped CSS rule leaks outside UWorld: {p!r}'
    print(f"UWORLD_WORKSPACE_V1_OK excluded_ui={ledger['count']} prose_first/bullets/choice_merge/watermarks/scoping/no_labs")


if __name__ == '__main__':
    main()
