#!/usr/bin/env python3
"""Behavior and contract tests for Option B: 3-step Mistake/Guess/Skip Ladder."""

from pathlib import Path
import subprocess

from app_page import app_css, app_source


ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "app/src/main/modules/fsrs_scheduler.js"
RLQ = ROOT / "app/src/main/modules/review_learning_queue.js"
REVISION = ROOT / "app/src/main/modules/revision_desk.js"
VENDOR = ROOT / "app/src/main/assets/vendor/ts-fsrs/ts-fsrs-5.4.2.umd.js"


def main() -> None:
    core = CORE.read_text(encoding="utf-8")
    rlq = RLQ.read_text(encoding="utf-8")
    revision = REVISION.read_text(encoding="utf-8")
    page = app_source()
    css = app_css()

    for marker in (
        "reviewMode:'ladder'",
        "ladderStep1Days:7",
        "ladderStep2Days:28",
        "function nkReviewMode()",
        "function nkLadderReplay(",
        "function nkLadderState(",
        "function nkReviewIsDueFor(",
        "nk-ladder-guess",
        "Mistake ladder",
        "Classic FSRS",
    ):
        assert marker in core, f"Missing marker in fsrs_scheduler.js: {marker}"

    # CSS placement rule: visual refinement must stay the last stylesheet section.
    ladder_pos = css.index("/* ── nk-mistake-ladder-v1 ── */")
    visual_pos = css.index("/* ── nk-visual-refinement-v1 ── */")
    assert ladder_pos < visual_pos, "nk-mistake-ladder-v1 must precede nk-visual-refinement-v1"
    assert ":is(body,#nkg-root) .nk-session-footer.nk-fsrs-docked .nk-fsrs-rating.is-ladder .nk-fsrs-recall-label small {\n  display: block !important;" in css, "Ladder status sublabel must outrank Geist #nkg-root display:none rule"
    assert "background-color: var(--nkg-surface, #ffffff) !important;" in css, "Ladder footer dock must use neutral Geist surface instead of lavender bleed"
    assert "function nkLadderSchedule(" in core, "30-day ladder schedule helper missing"
    assert "nkFsrsSelectScheduleDay,nkFsrsScrubSchedule," in page, "Schedule day handlers must be exported on window.QB"
    assert "<h1>Review schedule</h1>" in page, "Dedicated ladder Review schedule page missing"
    assert "nkReviewDuesLegend()" in revision, "Due reviews legend must be ladder-aware"
    assert "NK_FSRS_V6_START" in page and "nkLadderState" in page

    vendor_path = repr(str(VENDOR))
    harness = r'''
const assert = require('node:assert/strict');
global.window = globalThis;
window.FSRS = require(VENDOR_PATH);
const store = new Map();
global.localStorage = {
  getItem: k => store.has(k) ? store.get(k) : null,
  setItem: (k, v) => store.set(k, String(v)),
  removeItem: k => store.delete(k)
};
const LS_KEY = 'qbank_state_v1';
const RealDate = Date;
const T0 = new RealDate('2026-10-01T12:00:00').getTime();
let T = T0;
class FakeDate extends RealDate {
  constructor(...args) { if (args.length === 0) super(T); else super(...args); }
  static now() { return T; }
}
global.Date = FakeDate;
window.Date = FakeDate;
const DAY = 86400000;

const questions = Array.from({ length: 20 }, (_, i) => ({
  id: 'q' + String(i).padStart(2, '0'),
  subject: i < 10 ? 'Anatomy' : 'Physiology',
  bank: 'Marrow',
  chapterId: String(i % 2),
  chapter: 'Topic ' + (i % 2),
  correctOption: 1
}));
const SUBJECTS = [
  { subject: 'Anatomy', topics: [{ id: '0', title: 'T0' }, { id: '1', title: 'T1' }], questions: questions.slice(0, 10) },
  { subject: 'Physiology', topics: [{ id: '0', title: 'T0' }, { id: '1', title: 'T1' }], questions: questions.slice(10) }
];
function nkAllBankQuestions() { return questions; }
function nkQuestionPresentationFor(q) { return { valid: q.id !== 'q19' }; }
let state = null;
let route = { page: 'practice' };
let BY_ID = Object.fromEntries(questions.map(q => [q.id, q]));
let morePage = () => '<main></main>';
const practicePage = () => '<main></main>';
let practiceActionBar = () => '<div class="fixed-actions nk-session-footer"><div class="fixed-actions-inner"><button>Previous</button><button>Next</button></div></div>';
let submitPractice = () => {}, nextQ = () => {}, prevQ = () => {}, goIndex = () => {}, retryCurrent = () => {}, endSession = () => {};
let recordAttempt = () => {}, qAttempts = () => [], wrongQuestions = () => [];
let navigate = page => { route = { page }; }, startSession = () => {}, render = () => {}, showToast = () => {}, savePracticeElapsed = () => {}, haptic = () => {};
const esc = x => String(x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const shell = x => x, navIcon = () => '', fmtNum = String;
window.QB = {};
global.document = { getElementById: () => null, querySelector: () => null, body: { insertAdjacentHTML: () => {} } };
window.addEventListener = () => {};

function reset(prefs) {
  T = T0;
  state = {
    attempts: {},
    reviews: {},
    fsrsPreferences: prefs || null,
    fsrsReviewEligible: {},
    fsrsRatingRevisions: {},
    activeSession: null,
    tests: [],
    bookmarks: {},
    fsrsMigratedAt: 1
  };
  route = { page: 'practice' };
  store.clear();
  saveState();
}
function saveState() { store.set(LS_KEY, JSON.stringify(state)); }
''' + core + "\n" + r'''
// Minimal slice of review_learning_queue.js mode helpers to verify ladder gating.
function nkRlqMode(){return (typeof nkReviewMode==='function'&&nkReviewMode()==='ladder')?'off':(nkFsrsPreferences().learningInSession==='off'?'off':'end');}
function nkRlqAdvanceOn(){return (typeof nkReviewMode==='function'&&nkReviewMode()==='ladder')?false:(nkFsrsPreferences().advanceAfterRating!==false);}

// 1. Default mode is Mistake ladder; solid correct answer never enters review.
reset();
assert.equal(nkReviewMode(), 'ladder');
assert.equal(nkFsrsPreferences().ladderStep1Days, 7);
assert.equal(nkFsrsPreferences().ladderStep2Days, 28);
assert.equal(nkRlqMode(), 'off');
assert.equal(nkRlqAdvanceOn(), false);
nkFsrsRecordAttempt('q00', 1, 1000, 'practice', 3, T0);
let st = nkLadderState('q00', T0);
assert.equal(st.enrolled, false);
assert.equal(st.active, false);
assert.equal(st.isDue, false);
assert.equal(nkFsrsEligibility(questions[0]), '');
assert.equal(nkReviewIsDueFor(questions[0], T0 + DAY), false, 'solid correct has 0 reviews tomorrow');
assert.equal(nkFsrsQueue().cards.length, 0);

// 2. Wrong answer enters Step 0 with 7-day cooldown.
reset();
nkFsrsRecordAttempt('q01', 2, 1200, 'practice', 1, T0);
st = nkLadderState('q01', T0);
assert.equal(st.enrolled, true);
assert.equal(st.active, true);
assert.equal(st.step, 0);
assert.equal(st.misses, 1);
assert.equal(st.recurring, false);
assert.equal(st.due, T0 + 7 * DAY);
assert.equal(st.isDue, false);
assert.equal(nkFsrsEligibility(questions[1]), 'wrong');
assert.equal(nkLadderState('q01', T0 + 6 * DAY).isDue, false);
assert.equal(nkLadderState('q01', T0 + 7 * DAY).isDue, true);
assert.equal(nkReviewIsDueFor(questions[1], T0 + DAY), false);
assert.equal(nkReviewIsDueFor(questions[1], T0 + 7 * DAY), true);

// 3. Guess? toggle enters Step 0 (7d) and toggling OFF reverts to Solid (zero reviews).
reset();
state.activeSession = { id: 's-guess', startedAt: T0, mode: 'practice', questionIds: ['q02'], index: 0, answers: { q02: 1 }, submitted: {}, questionTimes: { q02: 900 } };
assert.equal(practiceActionBar().includes('nk-fsrs-rating'), false, 'hidden before answering');
submitPractice();
let bar = practiceActionBar();
assert.ok(bar.includes('is-ladder') && bar.includes('Guess?') && bar.includes('Solid') && bar.includes('Done'));
assert.ok(!bar.includes('>Hard<') && !bar.includes('>Good<') && !bar.includes('>Easy<'));
assert.ok(bar.includes('aria-pressed="false"'));
// Toggle ON (rating 2 = Guess)
assert.equal(nkRateCurrent(2, 'q02', 's-guess'), true);
bar = practiceActionBar();
assert.ok(bar.includes('is-guess') && bar.includes('Guessed') && bar.includes('Back in 7d'));
assert.ok(bar.includes('aria-pressed="true"'));
assert.equal(nkFsrsEligibility(questions[2]), 'guess');
assert.equal(nkLadderState('q02', T0 + 7 * DAY).isDue, true);
assert.equal(nkLadderState('q02', T0 + 6 * DAY).isDue, false);
// Toggle OFF (rating 3 = Solid) via rating revision -> zero reviews!
assert.equal(nkRateCurrent(3, 'q02', 's-guess'), true);
bar = practiceActionBar();
assert.ok(bar.includes('Guess?') && bar.includes('Solid') && bar.includes('Done') && !bar.includes('is-guess'));
assert.equal(state.attempts.q02.length, 1, 'toggle must not add duplicate attempts');
assert.equal(nkLadderState('q02', T0 + 30 * DAY).enrolled, false);
assert.equal(nkFsrsEligibility(questions[2]), '');

// Wrong answer shows no Guess? dock.
state.activeSession = { id: 's-wrong', startedAt: T0, mode: 'practice', questionIds: ['q03'], index: 0, answers: { q03: 2 }, submitted: {}, questionTimes: { q03: 500 } };
submitPractice();
assert.equal(practiceActionBar().includes('nk-fsrs-rating'), false, 'no dock on wrong answer');

// 4. Genuine skip enters Step 0 (7d); dateless skip is immediately due; tail unattempted stays out.
reset();
state.fsrsReviewEligible.q04 = { reason: 'skipped', at: T0 };
assert.equal(nkFsrsEligibility(questions[4]), 'skipped');
assert.equal(nkLadderState('q04', T0).step, 0);
assert.equal(nkLadderState('q04', T0 + DAY).isDue, false);
assert.equal(nkLadderState('q04', T0 + 7 * DAY).isDue, true);
state.fsrsReviewEligible.q05 = { reason: 'skipped' };
assert.equal(nkLadderState('q05', T0).due, 0);
assert.equal(nkLadderState('q05', T0).isDue, true);
assert.equal(nkFsrsEligibility(questions[6]), '', 'tail unattempted stays out');

// 5. Progression: Step 0 -> Step 1 (+28d) -> Graduated (cleared).
reset();
nkFsrsRecordAttempt('q07', 2, 1000, 'practice', 1, T0);
T = T0 + 7 * DAY;
state.activeSession = { id: 's-step1', startedAt: T, mode: 'practice', questionIds: ['q07'], index: 0, answers: { q07: 1 }, submitted: {}, questionTimes: { q07: 800 } };
submitPractice();
assert.ok(nkFsrsRatingMarkup('q07').includes('Next in 28d'), 'Step 0 solid retry previews 28d');
nextQ();
st = nkLadderState('q07', T);
assert.equal(st.step, 1);
assert.equal(st.active, true);
assert.equal(st.graduated, false);
assert.equal(st.due, T + 28 * DAY);
assert.equal(nkLadderState('q07', T + 27 * DAY).isDue, false);
assert.equal(nkLadderState('q07', T + 28 * DAY).isDue, true);

T = T + 28 * DAY;
state.activeSession = { id: 's-grad', startedAt: T, mode: 'practice', questionIds: ['q07'], index: 0, answers: { q07: 1 }, submitted: {}, questionTimes: { q07: 700 } };
submitPractice();
assert.ok(nkFsrsRatingMarkup('q07').includes('Clears review'), 'Step 1 solid retry previews graduation');
nextQ();
st = nkLadderState('q07', T);
assert.equal(st.step, 2);
assert.equal(st.graduated, true);
assert.equal(st.active, false);
assert.equal(st.isDue, false);
assert.equal(nkFsrsEligibility(questions[7]), '');

// 6. Relapse on Step 1 marks recurring=true and sorts first in queue; counts do not double-count.
reset();
// q08: wrong once at T0 (non-recurring, step 0, due T0+7d)
nkFsrsRecordAttempt('q08', 2, 1000, 'practice', 1, T0);
// q09: wrong at T0, solid at T0+7d (step 1, due T0+35d)
nkFsrsRecordAttempt('q09', 2, 1000, 'practice', 1, T0);
nkFsrsRecordAttempt('q09', 1, 1000, 'fsrs-review', 3, T0 + 7 * DAY);
// q10: wrong at T0, solid at T0+7d, then guessed at T0+35d -> relapse step 0, misses=2, recurring=true, due T0+42d
nkFsrsRecordAttempt('q10', 2, 1000, 'practice', 1, T0);
nkFsrsRecordAttempt('q10', 1, 1000, 'fsrs-review', 3, T0 + 7 * DAY);
nkFsrsRecordAttempt('q10', 1, 1000, 'fsrs-review', 2, T0 + 35 * DAY);
// q11: wrong at T0 - 2*DAY (older non-recurring step 0, due T0+5d)
nkFsrsRecordAttempt('q11', 2, 1000, 'practice', 1, T0 - 2 * DAY);

T = T0 + 45 * DAY;
const qOrder = nkFsrsQueue().cards.map(q => q.id);
assert.deepEqual(qOrder, ['q10', 'q11', 'q08', 'q09'], 'recurring first, then step 0 oldest due, then step 1');
const counts = nkFsrsCounts(T);
assert.equal(counts.eligible, 4);
assert.equal(counts.due, 4);
assert.equal(counts.learning, 3, 'three cards in Step 1 (internal step 0)');
assert.equal(counts.mature, 1, 'one card in Step 2 (internal step 1)');
assert.equal(counts.relearning, 1, 'one recurring card');
assert.equal(counts.attention, 1);

// 7. learningRound > 1 attempts are ignored by nkLadderReplay.
reset();
nkFsrsRecordAttempt('q12', 2, 1000, 'practice', 1, T0);
state.attempts.q12.push({ id: 'round2-ok', selected: 1, correct: true, at: T0 + 60000, reviewedAt: T0 + 60000, source: 'fsrs-review', rating: 3, learningRound: 2 });
assert.equal(nkLadderState('q12', T0 + 7 * DAY).step, 0, 'round 2 retry must not advance ladder step');

// 7b. A right answer before the due day keeps the step and the date; on the due day it counts.
reset();
nkFsrsRecordAttempt('q12', 2, 1000, 'practice', 1, T0);
T = T0 + 60000;
state.activeSession = { id: 's-early', startedAt: T, mode: 'practice', questionIds: ['q12'], index: 0, answers: { q12: 1 }, submitted: {}, questionTimes: { q12: 800 } };
submitPractice();
assert.ok(nkFsrsRatingMarkup('q12').includes('Check in 7d'), 'an early right answer names the kept date');
nextQ();
nkFsrsRecordAttempt('q12', 1, 1000, 'practice', 3, T0 + 6 * DAY);
st = nkLadderState('q12', T0 + 6 * DAY);
assert.equal(st.step, 0, 'early right answers must not advance the ladder');
assert.equal(st.due, T0 + 7 * DAY);
nkFsrsRecordAttempt('q12', 1, 1000, 'practice', 3, T0 + 7 * DAY - 3 * 3600000);
assert.equal(nkLadderState('q12', T0 + 7 * DAY).step, 1, 'any time on the due day counts');
nkFsrsRecordAttempt('q12', 1, 1000, 'practice', 3, T0 + 8 * DAY);
assert.equal(nkLadderState('q12', T0 + 8 * DAY).graduated, false, 'the 28-day check cannot be passed a day later');

// 8. Unanswerable question excluded from ladder eligibility.
reset();
nkFsrsRecordAttempt('q19', 2, 1000, 'practice', 1, T0);
assert.equal(nkFsrsEligibility(questions[19]), '');

// 9. Undo reverts rating and updates ladder state.
reset();
nkFsrsRecordAttempt('q13', 2, 1000, 'practice', 1, T0);
assert.equal(nkLadderState('q13', T0 + 7 * DAY).active, true);
nkFsrsUndo();
assert.equal(nkLadderState('q13', T0 + 7 * DAY).active, false);

// 10. Custom cooldowns & settings validation & switching to Classic FSRS.
reset();
route = { page: 'fsrs-settings' };
let settingsHtml = nkFsrsSettingsMarkup();
assert.ok(settingsHtml.includes('Mistake ladder') && settingsHtml.includes('Classic FSRS'));
assert.ok(settingsHtml.includes('First cooldown') && settingsHtml.includes('Second cooldown'));
assert.ok(!settingsHtml.includes('Desired retention'), 'FSRS-only fields hidden in ladder mode');

nkFsrsEditSetting('ladderStep1Days', '2');
assert.equal(nkFsrsSaveSettings(), false, 'reject below 3 days');
nkFsrsEditSetting('ladderStep1Days', '5');
nkFsrsEditSetting('ladderStep2Days', '21');
assert.equal(nkFsrsSaveSettings(), true);
assert.equal(state.fsrsPreferences.ladderStep1Days, 5);
assert.equal(state.fsrsPreferences.ladderStep2Days, 21);

nkFsrsRecordAttempt('q14', 2, 1000, 'practice', 1, T0);
assert.equal(nkLadderState('q14', T0 + 4 * DAY).isDue, false);
assert.equal(nkLadderState('q14', T0 + 5 * DAY).isDue, true);
nkFsrsRecordAttempt('q14', 1, 1000, 'fsrs-review', 3, T0 + 5 * DAY);
assert.equal(nkLadderState('q14', T0 + 25 * DAY).isDue, false);
assert.equal(nkLadderState('q14', T0 + 26 * DAY).isDue, true);

// Switch to Classic FSRS -> Hard/Good/Easy dock and all-answered enrollment return.
nkFsrsEditSetting('reviewMode', 'fsrs');
settingsHtml = nkFsrsSettingsMarkup();
assert.ok(settingsHtml.includes('Desired retention') && !settingsHtml.includes('First cooldown'));
assert.equal(nkFsrsSaveSettings(), true);
assert.equal(nkReviewMode(), 'fsrs');
assert.equal(nkRlqMode(), 'end');
assert.equal(nkRlqAdvanceOn(), true);
nkFsrsRecordAttempt('q15', 1, 1000, 'practice', 3, T0);
assert.equal(nkFsrsEligibility(questions[15]), 'attempted', 'Classic FSRS enrolls solid correct');
state.activeSession = { id: 's-fsrs', startedAt: T0, mode: 'practice', questionIds: ['q16'], index: 0, answers: { q16: 1 }, submitted: {}, questionTimes: { q16: 800 } };
submitPractice();
bar = practiceActionBar();
assert.ok(bar.includes('Rate recall') && bar.includes('Hard') && bar.includes('Good') && bar.includes('Easy'));

// 11. 30-day nkLadderSchedule buckets overdue+today, future days, recurring, graduated, subjects, and nextDueAt.
reset();
// q00: wrong 10d ago -> overdue, recurring after relapse -> wait: wrong 10d ago + wrong 8d ago -> due today (day 0), recurring=true
nkFsrsRecordAttempt('q00', 2, 1000, 'practice', 1, T0 - 10 * DAY);
nkFsrsRecordAttempt('q00', 2, 1000, 'practice', 1, T0 - 8 * DAY);
// q01: wrong today -> Step 1, due day +7
nkFsrsRecordAttempt('q01', 2, 1000, 'practice', 1, T0);
// q10 (Physiology): wrong 5d ago -> Step 1, due day +2
nkFsrsRecordAttempt('q10', 2, 1000, 'practice', 1, T0 - 5 * DAY);
// q11 (Physiology): wrong 35d ago, solid 28d ago, solid today -> graduated (cleared)
nkFsrsRecordAttempt('q11', 2, 1000, 'practice', 1, T0 - 35 * DAY);
nkFsrsRecordAttempt('q11', 1, 1000, 'fsrs-review', 3, T0 - 28 * DAY);
nkFsrsRecordAttempt('q11', 1, 1000, 'fsrs-review', 3, T0);
// q12 (Physiology): wrong 10d ago, solid 2d ago -> Step 2, due day +26
nkFsrsRecordAttempt('q12', 2, 1000, 'practice', 1, T0 - 10 * DAY);
nkFsrsRecordAttempt('q12', 1, 1000, 'fsrs-review', 3, T0 - 2 * DAY);
const sched = nkLadderSchedule({}, 30, T0);
assert.equal(sched.active, 4);
assert.equal(sched.graduated, 1);
assert.equal(sched.due, 1);
assert.equal(sched.step1, 3);
assert.equal(sched.step2, 1);
assert.equal(sched.recurring, 1);
assert.equal(sched.days[0].total, 1);
assert.equal(sched.days[0].recurring, 1);
assert.equal(sched.days[0].subjects.Anatomy, 1);
assert.equal(sched.days[2].total, 1);
assert.equal(sched.days[2].subjects.Physiology, 1);
assert.equal(sched.days[7].total, 1);
assert.equal(sched.days[7].subjects.Anatomy, 1);
assert.equal(sched.days[26].step2, 1);
assert.equal(sched.nextDueAt, T0 + 2 * DAY);
const anatOnly = nkLadderSchedule({ subject: 'Anatomy' }, 30, T0);
assert.equal(anatOnly.active, 2);
assert.equal(anatOnly.graduated, 0);
// C9: horizon=1 must not crash reading days[1].at when future-due cards exist.
const oneDay = nkLadderSchedule({}, 1, T0);
assert.equal(oneDay.days.length, 1);
assert.equal(oneDay.due, 1);
assert.equal(oneDay.nextDueAt, T0 + 2 * DAY);

console.log('MISTAKE_LADDER_V1_OK');
'''
    assert "skippedBefore=skip?.reason==='skipped'&&Number(skip.at||0)<t0" in (ROOT / "app/src/main/modules/today_plan.js").read_text(encoding="utf-8"), "Today's Plan must include due skipped questions from before today"
    assert "waits in Revision. It joins" in (ROOT / "app/src/main/modules/today_plan.js").read_text(encoding="utf-8"), "C12 singular waits grammar in today_plan.js"
    assert "if(typeof nkReviewDuesStart==='function')return nkReviewDuesStart({subject});" in page, "nkStartReviewOnly must delegate to nkReviewDuesStart so due reviews tag revisionQueueKind='due'"
    # Run behavioral checks for both High fixes alongside the core ladder harness.
    today_src = (ROOT / "app/src/main/modules/today_plan.js").read_text(encoding="utf-8")
    today_check = r'''
// 12. High-bug regressions: Today's Plan includes due skips from before today (not today's skips),
// and nkStartReviewOnly delegates to nkReviewDuesStart({subject}).
{
  reset();
  state.fsrsReviewEligible.q00 = { reason: 'skipped', at: T0 - 8 * DAY };
  state.fsrsReviewEligible.q01 = { reason: 'skipped' };
  state.fsrsReviewEligible.q02 = { reason: 'skipped', at: T0 };
  let nkHomeFocusSection = () => '';
  function nkRevisionDeskData() {
    const q = nkFsrsQueue({});
    return { wrong: [], bookmarked: [], unseen: [], due: q.due, dueCards: q.cards, rolledOver: q.rolledOver };
  }
  TODAY_SRC_PLACEHOLDER
  const carried = nkTodayCarried();
  assert.equal(carried.due(questions[0]), true, '8d-old skip counts in Today Plan');
  assert.equal(carried.due(questions[1]), true, 'legacy dateless skip counts in Today Plan');
  assert.equal(carried.due(questions[2]), false, 'skip created today waits until tomorrow');
  nkFsrsRecordAttempt('q00', 1, 500, 'fsrs-review', 3, T0);
  assert.equal(nkTodayCarried().due(questions[0]), false, 'skip reviewed today clears from Today Plan');
  // C12: deleted/non-bank attempt IDs do not count in nkTodayCounts.
  const nkAllStudyQuestions = () => questions;
  state.attempts.deleted_q = [{ id: 'del1', correct: true, selected: 1, at: T0 + 1000, source: 'practice' }];
  const withDeleted = nkTodayCounts();
  assert.equal(withDeleted.answered, 1, 'C12 must ignore deleted/non-bank attempt IDs');
  let delegated = null;
  function nkReviewDuesStart(scope) { delegated = scope; return true; }
  let nkFsrsSubjectFilter = 'Anatomy';
  eval(PAGE_SRC_PLACEHOLDER);
  assert.equal(nkStartReviewOnly('Anatomy'), true);
  assert.deepEqual(delegated, { subject: 'Anatomy' });
}
console.log('MISTAKE_LADDER_V1_OK');
'''
    import json as _json
    start_fn_src = page[page.index("function nkStartReviewOnly("):page.index("function nkMarkSkippedFromSession(")]
    harness = harness.replace("console.log('MISTAKE_LADDER_V1_OK');", today_check.replace("TODAY_SRC_PLACEHOLDER", today_src).replace("PAGE_SRC_PLACEHOLDER", _json.dumps(start_fn_src)))
    harness = harness.replace("VENDOR_PATH", vendor_path)
    # Double-check RLQ module itself also contains the ladder guard.
    assert "nkReviewMode()==='ladder'" in rlq, "review_learning_queue.js must disable RLQ in ladder mode"
    subprocess.run(["node", "-"], input=harness, text=True, cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
