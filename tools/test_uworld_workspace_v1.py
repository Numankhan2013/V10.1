#!/usr/bin/env python3
"""Unit checks for the shared UWorld-inspired study workspace module and CSS."""
import json
import re
import subprocess
from pathlib import Path
from app_page import app_css, app_source, css_section

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / 'app/src/main/modules/uworld_workspace.js'


def main():
    js = MOD.read_text(encoding='utf-8')
    # Zero eval/Function in calculator or workspace logic.
    assert not re.search(r'\beval\s*\(|\bnew\s+Function\b', js), 'unsafe dynamic eval found'
    # Zero tutorial/tip/bloat copy in executable code/UI strings.
    code_only = re.sub(r'/\*.*?\*/|//[^\n]*', '', js, flags=re.S).lower()
    for banned in ('tip:', 'pro tip', 'just like uworld', 'tutorial'):
        assert banned not in code_only, f'unexpected tip/bloat copy: {banned!r}'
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

    # Module wired exactly once into assembled source.
    page = app_source()
    assert page.count('/* NK_UWORLD_WORKSPACE_V1_START') == 1
    assert '/* @module uworld_workspace.js */' in (ROOT / 'app/src/main/assets/index.html').read_text()

    # CSS section ordering & dark mode contrast tokens.
    sheet = app_css()
    uw_css = css_section('nk-uworld-workspace-v1')
    assert sheet.count('/* ── nk-uworld-workspace-v1 ── */') == 1
    assert sheet.index('/* ── nk-uworld-workspace-v1 ── */') < sheet.index('/* ── nk-visual-refinement-v1 ── */')
    assert 'html[data-nk-theme="dark"]' in uw_css
    for tok in ('--nk-uw-takeaway-bg', '--nk-uw-takeaway-fg', '--nk-uw-takeaway-head', '--nk-uw-star-on', '--nk-uw-star-off'):
        assert tok in uw_css, f'missing token {tok}'
    assert ':not(.correct):not(.wrong):not(.selected)' in uw_css
    assert not re.search(r'(?<![\w-])content\s*:', uw_css), 'workspace CSS must not inject text content'
    print('UWORLD_WORKSPACE_V1_OK calc/no-bloat/css-order/dark-tokens/notStudied')


if __name__ == '__main__':
    main()
