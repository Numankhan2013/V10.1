#!/usr/bin/env python3
"""Source contract of the UWorld workspace: scoping, Submit ownership, difficulty and calculator."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE = (ROOT / 'app/src/main/modules/uworld_workspace.js').read_text(encoding='utf-8')
PAGE = (ROOT / 'app/src/main/assets/index.html').read_text(encoding='utf-8')
CSS = (ROOT / 'app/src/main/assets/app.css').read_text(encoding='utf-8')


def function(source, name):
    start = source.index(f'  function {name}(')
    return source[start:source.index('\n  }\n', start) + 5]


assert PAGE.count('/* @module uworld_workspace.js */') == 1
assert PAGE.index('/* @module practice_submit_attempted.js */') < PAGE.index('/* @module uworld_workspace.js */') < PAGE.index('  window.QB={')

# The workspace records nothing itself: Submit is the shared engine's.
assert 'submitPractice()' in MODULE
for forbidden in ('recordAttempt', 's.submitted[', 's.pendingRating[', 'eval('):
    assert forbidden not in MODULE, forbidden

# Every rule is limited to UWorld questions.
section = CSS.split('/* ── nk-uworld-workspace-v1 ── */')[1].split('/* ── ')[0]
section = re.sub(r'/\*.*?\*/', '', section, flags=re.S)
rules = [r.strip() for r in re.findall(r'([^{};]+)\{(?=[^{}]*:)', section)]
rules = [r for r in rules if not r.startswith('@')]
assert len(rules) > 100
assert all('[data-nk-uw]' in r for r in rules), [r for r in rules if '[data-nk-uw]' not in r][:3]

probe = '''
const NK_RARITY_CUTOFFS={UWorld:{legendary:38,great:46,rare:62}};
let percent;const nkUworldCorrectPercent=()=>percent;
''' + function(MODULE, 'nkUwDifficulty') + function(MODULE, 'nkUwCalcStep') + '''
const assert=require('assert');
for(const [p,stars] of [[95,1],[78,1],[77,2],[62,2],[61,3],[46,3],[45,4],[38,4],[37,5],[0,5]]){percent=p;assert.equal(nkUwDifficulty({}).stars,stars,p);}
percent=null;assert.equal(nkUwDifficulty({}),null);
const run=keys=>{const c={shown:'0',total:0,op:'',fresh:true};keys.split(' ').forEach(k=>nkUwCalcStep(c,k));return c.shown;};
assert.equal(run('1 2 × 3 ='),'36');assert.equal(run('. 1 + . 2 ='),'0.3');assert.equal(run('2 + 3 × 4 ='),'20');
assert.equal(run('1 0 ÷ 0 ='),'Error');assert.equal(run('1 0 ÷ 0 = 5'),'5');assert.equal(run('8 1 √'),'9');
assert.equal(run('2 0 0 + 1 0 % ='),'220');assert.equal(run('5 ± + 8 ='),'3');assert.equal(run('5 + × 2 ='),'10');
'''
subprocess.run(['node', '-e', probe], check=True)
cutoffs = re.search(r'UWorld:\{[^}]*\}', (ROOT / 'app/src/main/modules/question_rarity.js').read_text(encoding='utf-8')).group()
assert 'legendary:38' in cutoffs and 'great:46' in cutoffs and 'rare:62' in cutoffs, cutoffs
print('UWORLD_WORKSPACE_V1_OK')
