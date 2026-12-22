#!/usr/bin/env python3
"""Unit checks for the UWorld-only clinical study workspace module and CSS."""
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
    # Strictly scoped to bank === 'UWorld' and observes transaction-committed renders.
    assert "q.bank === 'UWorld'" in js
    assert 'MutationObserver' in js
    assert 'nk-uw-active' in js
    assert 'nk-uw-lab-tabs' in js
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

    # JS syntax check.
    subprocess.run(['node', '--check', str(MOD)], check=True)

    # Module wired exactly once into assembled source.
    page = app_source()
    assert page.count('/* NK_UWORLD_WORKSPACE_V1_START') == 1
    assert '/* @module uworld_workspace.js */' in (ROOT / 'app/src/main/assets/index.html').read_text()

    # CSS section ordering (after visual refinement) & strict html.nk-uw-active scoping.
    sheet = app_css()
    uw_css = css_section('nk-uworld-workspace-v1')
    assert sheet.count('/* ── nk-uworld-workspace-v1 ── */') == 1
    assert sheet.index('/* ── nk-uworld-workspace-v1 ── */') < sheet.index('/* ── nk-visual-refinement-v1 ── */')
    assert 'html.nk-uw-active[data-nk-theme="dark"]' in uw_css
    assert ':not(.correct):not(.wrong):not(.selected)' in uw_css
    assert not re.search(r'(?<![\w-])content\s*:', uw_css), 'workspace CSS must not inject text content'
    # Verify no selector in the UWorld section leaks globally onto PrepLadder or Marrow.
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
    print('UWORLD_WORKSPACE_V1_OK uworld-only/scoping/mutation-observer/lab-tabs/calc/css-order')


if __name__ == '__main__':
    main()
