#!/usr/bin/env python3
"""Unit and contract tests for app/src/main/modules/uworld_test_builder.js."""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from app_page import app_page  # noqa: E402

MODULE = ROOT / "app" / "src" / "main" / "modules" / "uworld_test_builder.js"
CSS = ROOT / "app" / "src" / "main" / "assets" / "app.css"

HARNESS = r"""
const assert = require('assert');
const fs = require('fs');
const vm = require('vm');

const src = fs.readFileSync(process.argv[2], 'utf8');

// Build 5 realistic UWorld collections with varying sizes, 1 blocked Q, 1 flagged Q,
// 1 incorrect Q, 1 undone wrong attempt (should count as unused!), and 1 marked Q.
const mkQ = (id, subj, coll, extra = {}) => ({
  id, bank: 'UWorld', subject: subj, collection: coll,
  chapter: 'Block 1', chapterId: 'b1', question: 'Q ' + id,
  options: ['A', 'B', 'C', 'D'], correctOption: 0, ...extra
});

const collections = [
  { bank: 'UWorld', subject: 'UWorld · Biochemistry', collection: 'Biochemistry', topics: [{ id: 'b1', title: 'Block 1', number: 1 }],
    questions: [mkQ('bio-1', 'UWorld · Biochemistry', 'Biochemistry'), mkQ('bio-2', 'UWorld · Biochemistry', 'Biochemistry'), mkQ('bio-blk', 'UWorld · Biochemistry', 'Biochemistry', { blocked: true })] },
  { bank: 'UWorld', subject: 'UWorld · Cardiology', collection: 'Cardiology', topics: [{ id: 'c1', title: 'Block 1', number: 1 }],
    questions: Array.from({ length: 10 }, (_, i) => mkQ('card-' + i, 'UWorld · Cardiology', 'Cardiology')) },
  { bank: 'UWorld', subject: 'UWorld · Pharmacology', collection: 'Pharmacology', topics: [{ id: 'p1', title: 'Block 1', number: 1 }],
    questions: Array.from({ length: 8 }, (_, i) => mkQ('pharm-' + i, 'UWorld · Pharmacology', 'Pharmacology')) },
  { bank: 'UWorld', subject: 'UWorld · Renal', collection: 'Renal', topics: [{ id: 'r1', title: 'Block 1', number: 1 }],
    questions: Array.from({ length: 6 }, (_, i) => mkQ('renal-' + i, 'UWorld · Renal', 'Renal')) },
  { bank: 'UWorld', subject: 'UWorld · Poisoning', collection: 'Poisoning', topics: [{ id: 'x1', title: 'Block 1', number: 1 }],
    questions: [mkQ('tox-1', 'UWorld · Poisoning', 'Poisoning')] }
];

let state = {
  attempts: {
    'bio-1': [{ id: 'a1', correct: false, at: 100 }],
    'bio-2': [{ id: 'a2', correct: false, at: 100 }, { id: 'u2', isUndo: true, undoOf: 'a2', at: 200 }],
    'card-0': [{ id: 'a3', correct: true, at: 100 }],
    'card-1': [{ id: 'a4', correct: false, at: 100 }],
    'pharm-0': [{ id: 'a5', correct: true, at: 100 }]
  },
  bookmarks: { 'card-0': { addedAt: 10 }, 'renal-0': { addedAt: 10 } },
  notStudied: { 'pharm-1': { on: true, updatedAt: 10 } },
  tests: [
    { id: 'practice_uw_1', title: 'UWorld · Mixed · 10 Q', kind: 'practice', total: 10, correct: 7, originRoute: 'uworld', createdAt: 500 }
  ],
  activeSession: null
};

let lastStart = null;
let startReturns = true;
let navigated = null;
let savedCount = 0;
let activeBank = 'UWorld';
let activeSubject = 'UWorld · Biochemistry';
const window = { QB: {} };
const toasts = [];

const ctx = {
  window,
  globalThis: null,
  NK_UWORLD_COLLECTIONS: collections,
  state,
  BY_ID: {},
  get activeBank() { return activeBank; },
  get activeSubject() { return activeSubject; },
  nkUworldEligible: q => !q.blocked,
  nkUworldAvailable: r => r.questions.filter(q => !q.blocked),
  nkFsrsActiveAttempts: qid => {
    const list = state.attempts[qid] || [];
    const undone = new Set(list.filter(a => a.isUndo).map(a => a.undoOf));
    return list.filter(a => !a.isUndo && !a.isRatingRevision && !undone.has(a.id));
  },
  nkNsIsFlagged: qid => Boolean(state.notStudied?.[String(qid)]?.on === true),
  nkBankRecord: (subj, bank) => bank === 'UWorld' ? collections.find(c => c.subject === subj) : null,
  nkUworldLibraryPage: () => '<main class="nk-uworld-library"><h1>My UWorld</h1><div class="nk-v3-subject-list"><button class="nk-uworld-collection">A</button></div></main>',
  topics: () => '<main><header><h1>Biochemistry</h1></header><button class="nk-topic-row">Block 1</button></main>',
  shell: (body) => '<div class="shell">' + body + '</div>',
  fmtNum: n => String(n),
  fmtDate: () => 'Dec 24',
  esc: s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'),
  navigate: (page) => { navigated = page; },
  saveState: () => { savedCount++; return true; },
  showToast: (msg) => { toasts.push(msg); },
  render: () => {},
  startSession: (ids, mode, title, context) => {
    lastStart = { ids: ids.slice(), mode, title, context };
    if (startReturns === 'conflict') return undefined;
    if (!startReturns) return false;
    state.activeSession = { id: 'uw-s1', mode, title, questionIds: ids.slice(), context };
    return true;
  },
  document: { querySelector: () => null, activeElement: null },
  console
};
ctx.globalThis = ctx;
let renderCount = 0;
ctx.render = () => { renderCount++; };

vm.runInNewContext(src, ctx);
const { allocate, interleave, sample } = window.NK_UWT_ALGO;

// 1. Exact fairness: 9 Q across 5 large subjects ALWAYS yields {2,2,2,2,1}
for (let seed = 1; seed <= 200; seed++) {
  const b = [0, 1, 2, 3, 4].map(i => ({ key: 's' + i, cap: 50 }));
  const alloc = allocate(b, 9, 'balanced', seed);
  assert.strictEqual(alloc.reduce((x, y) => x + y, 0), 9, 'sum must equal 9');
  assert.deepStrictEqual(alloc.slice().sort((x, y) => x - y), [1, 2, 2, 2, 2], '9 across 5 must be max-min fair: ' + alloc);
}

// 2. Water-filling redistributes cleanly when a tiny subject caps out
const capBuckets = [1, 20, 20, 20, 20].map((cap, i) => ({ key: 's' + i, cap }));
const capAlloc = allocate(capBuckets, 20, 'balanced', 42);
assert.strictEqual(capAlloc[0], 1, 'tiny subject capped at 1');
assert.strictEqual(capAlloc.reduce((x, y) => x + y, 0), 20, 'sum must equal 20');
assert.deepStrictEqual(capAlloc.slice(1).sort((x, y) => x - y), [4, 5, 5, 5], 'remaining 19 redistributed fairly: ' + capAlloc);

// 3. Proportional (Hamilton largest remainder) sums exactly and respects caps
for (let seed = 1; seed <= 50; seed++) {
  const b = [1, 13, 37, 29, 7].map((cap, i) => ({ key: 's' + i, cap }));
  const alloc = allocate(b, 20, 'proportional', seed);
  assert.strictEqual(alloc.reduce((x, y) => x + y, 0), 20, 'proportional sum must equal 20');
  alloc.forEach((n, i) => assert(n >= 0 && n <= b[i].cap, 'proportional must respect caps'));
}

// 4. Clamping when requested > total available
assert.deepStrictEqual(allocate([{ key: 'a', cap: 2 }, { key: 'b', cap: 3 }], 40, 'balanced', 7), [2, 3]);

// 5. Anti-clump interleaving: zero adjacent duplicates on [2,2,2,2,1]
for (let seed = 1; seed <= 100; seed++) {
  const b = [0, 1, 2, 3, 4].map(i => ({
    key: 's' + i, label: 'S' + i,
    items: Array.from({ length: 10 }, (_, j) => ({ id: i + '-' + j, key: 's' + i }))
  }));
  const res = sample(b, 9, 'balanced', seed);
  assert.strictEqual(res.questions.length, 9);
  assert.strictEqual(new Set(res.questions.map(q => q.id)).size, 9, 'no duplicate questions');
  for (let i = 1; i < res.questions.length; i++) {
    assert.notStrictEqual(res.questions[i].key, res.questions[i - 1].key, 'no adjacent duplicate subject for 9 across 5 (seed ' + seed + ')');
  }
}

// 6. Pool integrity & Hub markup
const hubHtml = ctx.nkUworldLibraryPage();
assert(hubHtml.includes('<h1>My UWorld</h1>'), 'keeps exact My UWorld heading');
assert(hubHtml.includes('nk-uworld-collection'), 'keeps collection cards');
assert(hubHtml.includes('Create test'), 'adds hero Create test button');
assert(hubHtml.includes('Recent tests'), 'shows recent UWorld tests');
assert(hubHtml.includes('Incorrect (2)'), 'counts exactly 2 incorrect (bio-1, card-1; bio-2 was undone!)');

// 7. Blocks page adds "Create test · Biochemistry" while keeping Block 1 row
const blockHtml = ctx.topics();
assert(blockHtml.includes('Create test · Biochemistry'), 'adds subject create-test button');
assert(blockHtml.includes('nk-topic-row'), 'keeps original Block 1 row');

// 8. Create page renders clean controls & exact counts (27 total eligible - 1 flagged = 26 non-flagged; 22 unused, 2 incorrect, 2 marked, 1 flagged)
const createHtml = ctx.nkUworldCreatePage();
assert(createHtml.includes('<h1>Create Test</h1>'));
assert(!createHtml.includes('<main'), 'must not nest <main> inside shell()');
assert(createHtml.includes('data-uwt-pool="unused"') && createHtml.includes('<b>22</b>'), 'unused pool must be 22 (excludes blocked, answered, flagged; includes undone)');
assert(createHtml.includes('data-uwt-pool="incorrect"') && createHtml.includes('<b>2</b>'), 'incorrect pool must be 2');
assert(createHtml.includes('data-uwt-pool="marked"') && createHtml.includes('<b>2</b>'), 'marked pool must be 2');
assert(createHtml.includes('data-uwt-pool="flagged"') && createHtml.includes('<b>1</b>'), 'flagged pool must be 1');
assert(createHtml.includes('nk-uwt-dock'), 'sticky mobile launch dock rendered');
assert(createHtml.indexOf('class="nk-uwt-dock"') > createHtml.indexOf('</div>'), 'dock rendered outside shell main');

// 9. Tutor launch delegates to startSession('practice', 'normal') with originRoute='uworld'
window.QB.nkUwtSetCount(9);
const okTutor = window.QB.nkUwtStart();
assert.strictEqual(okTutor, true);
assert.strictEqual(lastStart.mode, 'practice');
assert.strictEqual(lastStart.context, 'normal');
assert.strictEqual(lastStart.ids.length, 9);
assert(!lastStart.ids.includes('bio-blk'), 'blocked Q never selected');
assert(!lastStart.ids.includes('pharm-1'), 'flagged Q never selected in unused');
assert(lastStart.ids.includes('bio-2') || lastStart.ids.length === 9, 'valid unused IDs');
assert.strictEqual(state.activeSession.originRoute, 'uworld');
assert.strictEqual(state.activeSession.practiceContext.topicId, 'uworld-custom');

// 10. Timed launch sets 90s/Q global timer, originRoute='uworld', and re-renders for first-frame clock
window.QB.nkUwtSetMode('timed');
window.QB.nkUwtSetPace(90);
window.QB.nkUwtSetPool('all');
window.QB.nkUwtSetCount(10);
const beforeTime = Date.now();
const rendersBefore = renderCount;
const okTimed = window.QB.nkUwtStart();
assert.strictEqual(okTimed, true);
assert.strictEqual(lastStart.mode, 'exam');
assert.strictEqual(state.activeSession.timerEnabled, true);
assert.strictEqual(state.activeSession.timerMode, 'global');
assert.strictEqual(state.activeSession.secondsPerQuestion, 90);
assert.strictEqual(state.activeSession.originRoute, 'uworld');
assert(state.activeSession.deadlineAt >= beforeTime + 10 * 90 * 1000 - 500, 'deadlineAt must use configured 90s/Q');
assert(renderCount > rendersBefore, 'must call render() after timer overrides');

// 11. Active exam conflict (startSession returns false or undefined without replacing activeSession) must NOT mutate state
state.activeSession = { id: 'existing-exam', mode: 'exam' };
startReturns = false;
assert.strictEqual(window.QB.nkUwtQuickStart('unused', 10), false);
assert.strictEqual(state.activeSession.id, 'existing-exam', 'must preserve existing exam on false return');
startReturns = 'conflict';
assert.strictEqual(window.QB.nkUwtQuickStart('unused', 10), false);
assert.strictEqual(state.activeSession.originRoute, undefined, 'must not stamp originRoute onto existing session');
assert.strictEqual(state.activeSession.uworldTestMeta, undefined, 'must not stamp uworldTestMeta onto existing session');

// 12. nkUwtOpen('UWorld · Biochemistry') pre-selects only that subject and navigates to uworld-create
window.QB.nkUwtOpen('UWorld · Biochemistry');
assert.strictEqual(navigated, 'uworld-create');
const bioCreate = ctx.nkUworldCreatePage();
assert(bioCreate.includes('1/5'), 'only Biochemistry selected');
assert(bioCreate.includes('All 1 from Biochemistry'), 'single subject summary shown');

// 13. Singular/plural grammar in Balanced distribution text (9 across 5 -> "4 get 2, 1 gets 1")
window.QB.nkUwtSelectAll();
window.QB.nkUwtSetPool('all');
window.QB.nkUwtSetStrategy('balanced');
window.QB.nkUwtSetCount(9);
const mixHtml = ctx.nkUworldCreatePage();
assert(mixHtml.includes('Balanced: 4 get 2, 1 gets 1'), 'must use singular "1 gets 1": ' + (mixHtml.match(/Balanced:[^<]+/) || ['none'])[0]);

// 14. A pool without the chosen subjects never loses them, or the count
{
  const chosenNow = () => [...ctx.nkUworldCreatePage().matchAll(/role="checkbox" aria-checked="true"[^>]*data-uwt-subj="([^"]+)"/g)].map(m => m[1]).sort();
  const countNow = () => Number(ctx.nkUworldCreatePage().match(/value="(\d+)"[^>]*data-uwt-count-input/)[1]);
  window.QB.nkUwtSetPool('unused');window.QB.nkUwtSelectAll();
  const all = chosenNow();
  const inPool = pool => { window.QB.nkUwtClearAll();window.QB.nkUwtSetPool(pool);window.QB.nkUwtSelectAll();return chosenNow(); };
  const wrong = inPool('incorrect'), only = all.find(s => !wrong.includes(s));
  assert(only && wrong.length, 'fixture needs a subject with no incorrect questions');
  window.QB.nkUwtSetPool('unused');window.QB.nkUwtClearAll();window.QB.nkUwtToggleSubject(only);window.QB.nkUwtSetCount(5);
  const count = countNow();assert(count > 1, 'fixture needs a count above one, got ' + count);
  window.QB.nkUwtSetPool('incorrect');
  assert.deepStrictEqual(chosenNow(), wrong, 'a pool without the chosen subject shows what it has');
  window.QB.nkUwtSetCount(countNow());
  window.QB.nkUwtSetPool('marked');window.QB.nkUwtSetPool('unused');
  assert.deepStrictEqual(chosenNow(), [only], 'the chosen subject comes back');
  assert.strictEqual(countNow(), count, 'the chosen count comes back');
  window.QB.nkUwtSetPool('incorrect');window.QB.nkUwtToggleSubject(wrong[0]);
  if (wrong.length > 1) { window.QB.nkUwtSetPool('unused');assert(!chosenNow().includes(only), 'a new choice made in the other pool is the one kept'); }
}

console.log('UWORLD_TEST_BUILDER_V1_OK');
"""


def main() -> None:
    # Syntax check
    subprocess.run(["node", "--check", str(MODULE)], check=True)

    # Behavior test in Node vm
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as f:
        f.write(HARNESS)
        script = Path(f.name)
    try:
        subprocess.run(["node", str(script), str(MODULE)], check=True)
    finally:
        script.unlink(missing_ok=True)

    # Assembly & contract checks
    page = app_page()
    assert page.count("NK_UWORLD_TEST_BUILDER_V1_START") == 1, "module must be assembled exactly once"
    assert page.count("window.QB={") == 1, "window.QB={ must appear exactly once"
    assert "route.page==='uworld-create'" in page, "uworld-create route must be registered"
    assert "nkUworldCreatePage" in page, "nkUworldCreatePage must be referenced"
    assert "uworld:'My UWorld'" in page, "resultPage Back label must map uworld to My UWorld"
    assert "({uworld:'My UWorld','question-search':'search'" in page, "refined_analysis backLabel must map uworld to My UWorld"
    assert "totalSec%60?" in page, "examPage subtitle must format non-whole minutes accurately"

    css = CSS.read_text(encoding="utf-8")
    assert "/* ── nk-uworld-test-builder-v1 ── */" in css, "CSS section missing"
    assert ".nk-uwt-page [hidden] { display: none !important; }" in css, "hidden override missing"
    assert "#app .nk-uwt-search input[type=\"search\"]" in css, "search border reset missing"
    assert ".nk-uwt-rail { display: block; position: sticky;" in css, "sticky rail rule missing"
    assert "data-nkg-route=\"uworld-create\"] .bottom-nav" in css, "narrow bottom-nav hide rule missing"
    assert ".nk-uwt-dock { left: 88px; }" in css, "portrait tablet rail offset missing"
    mod_src = MODULE.read_text(encoding="utf-8")
    for cls in ("nk-uwt-hub", "nk-uwt-cta", "nk-uwt-meter", "nk-uwt-page", "nk-uwt-seg", "nk-uwt-pool-pill", "nk-uwt-subj", "nk-uwt-dock", "nk-uwt-rail", "nk-uwt-start"):
        assert cls in css, f"missing CSS rule for {cls}"
        assert cls in mod_src, f"missing literal class token {cls} in JS (would be pruned!)"

    print("UWORLD_TEST_BUILDER_CONTRACT_OK")


if __name__ == "__main__":
    main()
