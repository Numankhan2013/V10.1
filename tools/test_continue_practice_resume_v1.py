#!/usr/bin/env python3
'''Behavior and shipped-page contracts for durable Continue Practice.'''

from pathlib import Path
import subprocess
import tempfile
from app_page import app_source

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "app/src/main/assets/index.html"
STYLE_ID = "nk-continue-practice-resume-v1"
START = "/* NK_CONTINUE_PRACTICE_RESUME_V1_START */"
END = "/* NK_CONTINUE_PRACTICE_RESUME_V1_END */"
FLOW_START = "/* NK_PRACTICE_SINGLE_REVIEW_GRID_V1_START */"
FLOW_END = "/* NK_PRACTICE_SINGLE_REVIEW_GRID_V1_END */"
CORE = (ROOT / "app/src/main/modules/continue_practice_resume.js").read_text(encoding="utf-8")
FLOW_CORE = (ROOT / "app/src/main/modules/practice_single_review_grid.js").read_text(encoding="utf-8")


def run_node_behavior() -> None:
    runtime = r'''
const assert=require('assert');
const esc=value=>String(value??'').replace(/[&<>\"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;',"'":'&#39;'}[c]));
global.window={QB:{},addEventListener:()=>{}};
const documentEvents={};
global.document={getElementById:()=>null,visibilityState:'visible',addEventListener:(name,fn)=>{documentEvents[name]=fn}};
global.setTimeout=fn=>fn();

let route={page:'practice'},saved=0,failSaves=false,oldContinueCalls=0,legacyHomeContinueCalls=0,opened=null,started=null;
function nkKeepTests(list){return list;}
let nkSessionEntry=null,CHAPTER_BY_ID;
let navigatorCalls=0,reviewCalls=0,moduleStartId=null;
const startStudyModule=id=>{moduleStartId=id;return true};
const make=(topic,count,start=1)=>Array.from({length:count},(_,i)=>({id:`q${start+i}`,subject:'Anatomy',bank:'Marrow',chapterId:topic,chapter:({t1:'Topic One',t2:'Topic Two',t3:'Topic Three'})[topic]}));
const questions=[...make('t1',20),...make('t2',3,21),...make('t3',3,24)],BY_ID=Object.fromEntries(questions.map(q=>[q.id,q]));
const SUBJECTS=[{subject:'Anatomy',bank:'Marrow',topics:[{id:'t1',title:'Topic One'},{id:'t2',title:'Topic Two'},{id:'t3',title:'Topic Three'}],questions}];
let state={attempts:{},tests:[],activeSession:null,fsrsReviewEligible:{}};
const activeSubject='Anatomy',nkFindStudyQuestion=id=>BY_ID[id]||null,nkTopicTitleForQuestion=q=>q.chapter;
const nkBankRecords=subject=>SUBJECTS.filter(r=>r.subject===subject),qAttempts=id=>state.attempts[id]||[];
const saveState=()=>{saved++;return !failSaves},navigate=(page,id='')=>{route.page=page;route.id=id},openBank=()=>{},openSubjectTopics=()=>{};
const showToast=()=>{};
const saveExamElapsed=()=>{},recordAttempt=()=>{};let submitExam=()=>true;
const nkOpenSubjectChapter=(subject,bank,topicId)=>{opened={subject,bank,topicId}};
let startSession=(ids,mode,title)=>{started={ids:[...ids],mode,title};state.activeSession={id:'new',mode,title,questionIds:[...ids],index:0,answers:{},submitted:{},questionTimes:{}}};
const savePracticeElapsed=()=>{},nkMarkSkippedFromSession=s=>{const id=s.questionIds[s.index];if(!s.submitted[id])state.fsrsReviewEligible[id]={reason:'skipped'}};
const endSession=()=>finishPracticeSession();
let finishPracticeSession=()=>{const s=state.activeSession;state.tests.push({id:'done',kind:'practice',questionIds:[...s.questionIds],createdAt:99});state.activeSession=null;};
let practiceActionBar=()=>'<div class="fixed-actions nk-session-footer"><div class="fixed-actions-inner"><button>Previous</button><button>Next</button></div></div>';
let openQuestionNavigator=()=>{navigatorCalls++};
let openSessionReview=()=>{reviewCalls++};
let nkLatestPracticeContext=()=>null;
let nkContinueRecentPractice=()=>{oldContinueCalls++};
// This is the real legacy Home path that caused the 1/1 regression.
let continuePractice=()=>{legacyHomeContinueCalls++;const q=questions[0];if(q)startSession([q.id],'practice',`Continue · ${q.chapter}`,'normal');};
''' + CORE + '\n' + FLOW_CORE + r'''
window.QB={nkPausePractice,nkSubmitPracticeSession,nkResumePracticeById,nkDiscardNormalPractice,nkPracticeSavedSessionsDialog,openQuestionNavigator,openSessionReview,nkContinueRecentPractice,continuePractice};

const full=Array.from({length:20},(_,i)=>`q${i+1}`);
// Return hints change navigation only; legacy chapter checkpoints retain full study state.
const returnSession={id:'return-session',mode:'practice',title:'Topic One',questionIds:[...full],index:4,
  answers:{q1:2},submitted:{q1:true},questionTimes:{q1:1400},pendingRating:{q1:3},elapsedMs:2500,originRoute:'question-search'};
const returnCheckpoint=nkPracticeBuildCheckpoint(returnSession,'paused');
assert.equal(returnCheckpoint.context.originRoute,'question-search');
for(const origin of ['notes','question-search','dashboard','study-library',undefined,'unsupported-route']){
  const cp={...returnCheckpoint,context:{...returnCheckpoint.context,originRoute:origin}};
  const restored=nkPracticeSessionFromCheckpoint(cp);
  assert.equal(restored.originRoute,origin&&origin!=='unsupported-route'?origin:'topics');
  assert.deepEqual(restored.questionIds,full);assert.equal(restored.index,4);
  assert.deepEqual(restored.answers,{q1:2});assert.deepEqual(restored.submitted,{q1:true});
  assert.deepEqual(restored.questionTimes,{q1:1400});assert.deepEqual(restored.pendingRating,{q1:3});
  assert.equal(restored.elapsedMs,2500);
}
assert.equal(Object.hasOwn(nkPracticeBuildCheckpoint({...returnSession,originRoute:'topics'},'paused').context,'originRoute'),false);

state.activeSession={id:'same-session',mode:'practice',title:'Topic One',questionIds:[...full],index:4,
  answers:{q1:1,q2:1,q3:1,q4:2},submitted:{q1:true,q2:true,q3:true,q4:true},questionTimes:{q5:25}};

// The question footer must remain only Previous / Next.
const bar=practiceActionBar();
assert(bar.includes('Previous')&&bar.includes('Next'));
assert.equal(bar.includes('nk-practice-session-controls'),false);
assert.equal(bar.includes('>Pause<'),false);
assert.equal(bar.includes('>Submit<'),false);

// The grid icon must bypass the legacy Question Navigator and open the single review sheet.
navigatorCalls=0;reviewCalls=0;
openQuestionNavigator();
assert.equal(navigatorCalls,0);
assert.equal(reviewCalls,1);

// The single final sheet must contain only Pause + Submit in its action area.
const classes=[];
const actions={
  innerHTML:'<button>Back to question</button><button>Review unanswered</button><button>Submit</button>',
  querySelector:()=>null,
  insertAdjacentHTML:(where,html)=>{actions.innerHTML+=html}
};
const box={
  classList:{add:value=>classes.push(value)},
  querySelector:selector=>selector==='.nk-session-review-actions'?actions:null
};
global.document.getElementById=id=>id==='nk-session-review'?box:null;
reviewCalls=0;
openSessionReview();
assert.equal(reviewCalls,1);
assert(classes.includes('nk-practice-final-review'));
assert(actions.innerHTML.includes('>Pause<')&&actions.innerHTML.includes('>Submit<'));
assert.equal(actions.innerHTML.includes('Back to question'),false);
assert.equal(actions.innerHTML.includes('Review unanswered'),false);

// Pause remains durable, but is invoked from the final sheet rather than the footer.
global.document.getElementById=()=>null;
assert.equal(nkPausePractice(),true);
assert.equal(route.page,'dashboard');
assert.equal(state.activeSession.lifecycle,'paused');
// Pause goes back to the page the session was opened from; after a reload, to its topic; else Home.
{const one={questionIds:['q1','q2'],originRoute:'topics'},mixed={questionIds:['q1','q21'],originRoute:'topics'};
assert.deepEqual(nkPracticePausePlace(one),['dashboard']);
CHAPTER_BY_ID={t1:{},t2:{}};assert.deepEqual(nkPracticePausePlace(one),['chapter','t1']);assert.deepEqual(nkPracticePausePlace(mixed),['dashboard']);
assert.deepEqual(nkPracticePausePlace({...one,originRoute:'dashboard'}),['dashboard']);
nkSessionEntry={from:'topics'};assert.deepEqual(nkPracticePausePlace(one),['topics','']);
nkSessionEntry={from:'chapter/t%201'};assert.deepEqual(nkPracticePausePlace(one),['chapter','t 1']);
nkSessionEntry={from:'practice'};assert.deepEqual(nkPracticePausePlace(one),['dashboard']);
nkSessionEntry=null;CHAPTER_BY_ID=undefined;}
// Resume opens a question still to answer, wrapping round; a finished set keeps its place.
assert.equal(nkPracticeOpenIndex(['a','b','c'],1,{b:true}),2);assert.equal(nkPracticeOpenIndex(['a','b','c'],2,{c:true}),0);
assert.equal(nkPracticeOpenIndex(['a','b','c'],1,{}),1);assert.equal(nkPracticeOpenIndex(['a','b'],1,{a:true,b:true}),1);
assert.equal(state.fsrsReviewEligible.q5,undefined);
assert.equal(state.activeSession.id,'same-session');
assert.deepEqual(state.activeSession.sessionQuestionIds,full);
assert.equal(state.activeSession.pausedIndex,4);

// Critical regression: the actual Home button calls continuePractice(), not
// nkContinueRecentPractice(). It must restore the same 20-question session.
window.QB.continuePractice();
assert.equal(route.page,'practice');
assert.equal(state.activeSession.id,'same-session');
assert.equal(state.activeSession.lifecycle,'active');
assert.deepEqual(state.activeSession.questionIds,full);
assert.equal(state.activeSession.index,4);
assert.equal(state.activeSession.questionIds[state.activeSession.index],'q5');
assert.equal(state.activeSession.submitted.q1,true);
assert.equal(Boolean(state.activeSession.submitted.q5),false);
assert.equal(oldContinueCalls,0);
assert.equal(legacyHomeContinueCalls,0);
const topicResume=nkTopicPracticeContinuation('Anatomy','Marrow');
assert.equal(topicResume.sessionId,'same-session');assert.equal(topicResume.index,4);assert.equal(topicResume.total,20);
assert.equal(nkLatestPracticeContext().position,4);assert.equal(nkLatestPracticeContext().total,20);
assert.equal(nkTopicPracticeContinuation('Anatomy','OtherBank'),null,'topic tray must not cross bank boundaries');
const ordinary=state.activeSession;state.activeSession={id:'revision',mode:'practice',context:'wrong',questionIds:['q21'],index:0};
assert.equal(nkTopicPracticeContinuation('Anatomy','Marrow').sessionId,'same-session','saved ordinary Practice must survive special-mode browsing');
state.activeSession=ordinary;

// Regression guard for older persisted state: even if questionIds was reduced to
// the current question, sessionQuestionIds remains the canonical whole test.
state.activeSession.lifecycle='paused';
state.activeSession.questionIds=['q5'];
state.activeSession.index=0;
state.activeSession.pausedIndex=4;
window.QB.continuePractice();
assert.deepEqual(state.activeSession.questionIds,full);
assert.equal(state.activeSession.index,4);
assert.equal(state.activeSession.questionIds[4],'q5');
assert.equal(legacyHomeContinueCalls,0);

// A failed Pause save must retain the live session and must not navigate away.
route.page='practice';state.activeSession.lifecycle='active';const beforeFailedPause=JSON.stringify(state.activeSession);failSaves=true;
assert.equal(nkPausePractice(),false);
assert.equal(route.page,'practice');
assert.equal(JSON.stringify(state.activeSession),beforeFailedPause);
failSaves=false;

for(const id of state.activeSession.questionIds)state.activeSession.submitted[id]=true;
const beforeFailedSubmit=JSON.stringify(state.activeSession),testsBeforeFailedSubmit=state.tests.length;failSaves=true;
assert.equal(nkSubmitPracticeSession(),false);
assert.equal(JSON.stringify(state.activeSession),beforeFailedSubmit);
assert.equal(state.tests.length,testsBeforeFailedSubmit);
failSaves=false;
nkSubmitPracticeSession();
assert.equal(state.activeSession,null);
assert.equal(state.tests.at(-1).questionIds.length,20);
assert.equal(state.tests.at(-1).practiceContext.topicId,'t1');
assert.equal(state.tests.at(-1).practiceContext.completed,true);
const submittedTestCount=state.tests.length;
assert.equal(nkSubmitPracticeSession(),false);
assert.equal(state.tests.length,submittedTestCount);

for(let i=1;i<=20;i++)state.attempts[`q${i}`]=[{at:i,correct:true}];
started=null;opened=null;nkContinueRecentPractice();
assert.deepEqual(opened,{subject:'Anatomy',bank:'Marrow',topicId:'t2'});
assert.equal(started,null);

state.tests=[{id:'partial',kind:'practice',createdAt:100,practiceContext:{subject:'Anatomy',bank:'Marrow',topicId:'t1',title:'Topic One'}}];
delete state.attempts.q18;delete state.attempts.q19;delete state.attempts.q20;started=null;opened=null;
nkContinueRecentPractice();
assert.deepEqual(state.activeSession.questionIds,['q18','q19','q20']);
assert.equal(state.activeSession.mode,'practice');

// Pausing a second chapter creates a second independent saved session.
state={attempts:{},tests:[],activeSession:null,fsrsReviewEligible:{},normalPracticeCheckpoints:[],normalPracticeCheckpoint:null};
route.page='topics';
assert.equal(startSession(Array.from({length:20},(_,i)=>`q${i+1}`),'practice','Topic One','normal'),true);
state.activeSession.index=6;state.activeSession.submitted={q1:true,q2:true,q3:true,q4:true,q5:true,q6:true};
assert.equal(nkPausePractice(),true);
assert.equal(startSession(['q21','q22','q23'],'practice','Topic Two','normal'),true,'new chapter starts without resolving the paused one');
state.activeSession.index=1;state.activeSession.answers={q21:2};state.activeSession.submitted={q21:true};assert.equal(nkPausePractice(),true);
assert.equal(startSession(['q24','q25','q26'],'practice','Topic Three','normal'),true,'third chapter starts without replacing either saved session');
const thirdId=state.activeSession.id;
assert.equal(startSession(['q24','q25','q26'],'practice','Topic Three','normal'),true,'rapid duplicate start is idempotent');
assert.equal(state.activeSession.id,thirdId);
state.activeSession.index=2;state.activeSession.answers={q24:3};state.activeSession.submitted={q24:true};state.activeSession.pendingRating={q24:{rating:3}};
assert.equal(nkPausePractice(),true);
const thirdPaused=JSON.stringify(state.normalPracticeCheckpoints.find(cp=>cp.sessionId===thirdId));
assert.equal(nkPausePractice(),true,'double Pause is idempotent');
assert.equal(JSON.stringify(state.normalPracticeCheckpoints.find(cp=>cp.sessionId===thirdId)),thirdPaused);
assert.equal(nkPracticeCheckpoints(false).length,3);
assert.equal(nkResumePracticeById('missing-session'),false,'unknown session IDs are rejected');
const firstId=state.normalPracticeCheckpoints.find(cp=>cp.context.topicId==='t1').sessionId;
const secondSaved=state.normalPracticeCheckpoints.find(cp=>cp.context.topicId==='t2');
assert.equal(nkResumePracticeById(firstId),true);
assert.equal(state.activeSession.id,firstId);assert.equal(state.activeSession.index,6);
assert.equal(nkPracticeCheckpoints(false).length,3,'resuming one chapter must keep the others paused');
assert.equal(nkPracticeContinuation().kind,'choices','Home must still offer every saved session while A is active');
assert.equal(nkLatestPracticeContext().topic,'3 paused sessions','Home must indicate the saved session count');
const secondBefore=JSON.stringify(state.normalPracticeCheckpoints.find(cp=>cp.sessionId===secondSaved.sessionId));
assert.equal(nkSubmitPracticeSession(),true);
assert.equal(JSON.stringify(state.normalPracticeCheckpoints.find(cp=>cp.sessionId===secondSaved.sessionId)),secondBefore,'completing A must leave B intact');
assert.equal(JSON.stringify(state.normalPracticeCheckpoints.find(cp=>cp.sessionId===thirdId)),thirdPaused,'completing A must leave C intact');
let chooserHtml='';global.document.body={insertAdjacentHTML:(where,html)=>{chooserHtml=html;}};
window.QB.continuePractice();
assert(chooserHtml.includes('Paused Practice')&&chooserHtml.includes('Topic Two')&&chooserHtml.includes('Topic Three'),'Continue Practice must show the two remaining chapter choices');
assert.equal(nkResumePracticeById(thirdId),true);
assert.equal(state.activeSession.id,thirdId);
assert.deepEqual(state.activeSession.questionIds,['q24','q25','q26']);
assert.equal(state.activeSession.index,2);
assert.equal(state.activeSession.answers.q24,3);
assert.equal(state.activeSession.pendingRating.q24.rating,3);
assert.equal(nkPausePractice(),true);
assert.equal(nkDiscardNormalPractice(secondSaved.sessionId),true);
assert.equal(nkPracticeCheckpoints(false).length,1,'discard removes only B');
assert.equal(state.normalPracticeCheckpoints.find(cp=>cp.sessionId===thirdId).lifecycle,'paused','discarding B must leave C resumable');
assert.equal(nkResumePracticeById(secondSaved.sessionId),false,'a discarded session must not reopen from a stale chooser action');
// Review Solutions is read-only. Leaving it through Home must not block the
// remaining saved Practice after another chapter was submitted.
state.activeSession={id:'review-of-A',mode:'review',sourceTestId:`practice_${firstId}`,questionIds:['q1'],index:0};
route.page='dashboard';
assert.equal(window.QB.continuePractice(),true,'read-only review must yield to saved Practice');
assert.equal(state.activeSession.id,thirdId);
assert.equal(nkPausePractice(),true);
// A stale terminal activeSession must never replace or pause the saved chapter.
state.activeSession={id:'submitted-stale',mode:'practice',lifecycle:'submitted',originRoute:'topics',questionIds:['q1'],index:0};
route.page='dashboard';
assert.equal(window.QB.continuePractice(),true,'terminal session must yield to saved Practice');
assert.equal(state.activeSession.id,thirdId);
global.document.body=undefined;

// Timed CBT is exclusive and its terminal save is failure-aware/idempotent.
const now=Date.now();state.activeSession={id:'exam-live',mode:'exam',title:'CBT',questionIds:['q1'],index:0,answers:{q1:1},submitted:{},questionTimes:{q1:5},startedAt:now,deadlineAt:now+60000,context:'cbt-retake:initial-test'};
assert.equal(startSession(['q2'],'practice','New Practice','normal'),false);
assert.equal(state.activeSession.id,'exam-live');
failSaves=true;const testsBeforeExamFailure=state.tests.length;
assert.equal(submitExam(false),false);
assert.equal(state.activeSession.id,'exam-live');
assert.equal(state.tests.length,testsBeforeExamFailure);
failSaves=false;
assert.equal(submitExam(false),true);
assert.equal(state.activeSession,null);
assert.equal(state.tests.at(-1).retakeOf,'initial-test','retake link must survive submission');
const examCount=state.tests.length;
assert.equal(submitExam(false),false);
assert.equal(state.tests.length,examCount);
state.activeSession={id:'module-conflict',mode:'exam',questionIds:['q1'],startedAt:Date.now()};
nkPendingInteractiveStart={studyModuleId:'saved-module'};
assert.equal(nkResolveTimedSession('cancel'),false);
assert.equal(state.activeSession.id,'module-conflict');
nkPendingInteractiveStart={studyModuleId:'saved-module'};
failSaves=true;
assert.equal(nkResolveTimedSession('abandon'),false);
assert.equal(state.activeSession.id,'module-conflict');
assert.equal(moduleStartId,null);
failSaves=false;
nkPendingInteractiveStart={studyModuleId:'saved-module'};
assert.equal(nkResolveTimedSession('abandon'),true);
assert.equal(state.activeSession,null);
assert.equal(moduleStartId,'saved-module');
state.activeSession={id:'strict-live',mode:'exam',title:'Topic Test',questionIds:['q1'],index:0,
  answers:{q1:1},submitted:{},questionTimes:{q1:61000},strictQuestionTime:{q1:60000},
  strictExpired:{q1:true},strictQuestionStartedAt:now,timerMode:'per-question',startedAt:now};
assert.equal(submitExam(true),true);
assert.equal(state.tests.at(-1).questionTimes.q1,60000);
assert.equal(state.tests.at(-1).totalTimeMs,60000);

// A correction pass keeps its parent link through a durable Pause and resume.
assert.equal(startSession(['q1','q2'],'practice','Correction pass · 2 questions','correction:original-practice'),true);
const correctionId=state.activeSession.id;
assert.equal(state.activeSession.practiceContext.correctionOf,'original-practice');
assert.equal(nkPausePractice(),true);
assert.equal(state.normalPracticeCheckpoints.find(cp=>cp.sessionId===correctionId).context.correctionOf,'original-practice');
state.activeSession=null;
assert.equal(nkResumePracticeById(correctionId),true);
assert.equal(state.activeSession.practiceContext.correctionOf,'original-practice');
assert.equal(nkSubmitPracticeSession(),true);
assert.equal(state.tests.at(-1).correctionOf,'original-practice');

// Non-normal Practice modes keep their existing behavior.
state.activeSession={mode:'practice',studyModuleId:'module-1',questionIds:['q1'],index:0,answers:{},submitted:{}};
assert.equal(nkPausePractice(),false);
assert.equal(practiceActionBar().includes('nk-practice-session-controls'),false);

state.activeSession={mode:'practice',title:'Wrong Questions',questionIds:['q1'],index:0,answers:{},submitted:{}};
assert.equal(nkPausePractice(),false);
assert.equal(practiceActionBar().includes('nk-practice-session-controls'),false);
state.activeSession={mode:'practice',context:'normal',originRoute:'topics',title:'Bookmarked Questions',questionIds:['q1'],index:0,answers:{},submitted:{}};
assert.equal(nkPracticeResumeEligible(state.activeSession),false,'normal context cannot hide the Bookmarks identity');
assert.equal(nkPausePractice(),false);

// A hidden tab must commit its pending FSRS rating: the browser can discard a
// hidden tab without ever firing pagehide.
let recovered=0;
global.nkFsrsRecoverPending=()=>{recovered++;};
nkReliabilityInit();
assert.equal(typeof documentEvents.visibilitychange,'function','the app must register a visibilitychange handler');
state.activeSession={mode:'practice',questionIds:['q1'],index:0,answers:{},submitted:{},questionTimes:{},pendingRating:{q1:{rating:3}}};
global.document.visibilityState='hidden';
documentEvents.visibilitychange();
global.document.visibilityState='visible';
assert.equal(recovered,1,'hiding the tab must commit the pending FSRS rating');

// A session with no question ids at all must not stay the active session:
// the learner would keep targeting a session that cannot be resumed.
state.activeSession={id:'live-practice',mode:'practice',title:'Topic One',questionIds:['q1','q2'],index:0,answers:{},submitted:{},questionTimes:{},lifecycle:'active'};
const lostSession={id:'lost-session',mode:'practice',title:'Topic Two',index:0,answers:{},submitted:{},questionTimes:{},lifecycle:'paused'};
const resumeResult=nkResumePracticeSession(lostSession);
assert.equal(resumeResult,false,'a session with no recoverable questions cannot be resumed');
assert.equal(state.activeSession.id,'live-practice','the previous session must remain active when a resume fails');

// B2: real topic "Systematic Review, Meta-Analysis, and Evidence-Based Studies" stays resumable.
assert.equal(nkPracticeResumeEligible({mode:'practice',context:'normal',originRoute:'topics',title:'Systematic Review, Meta-Analysis, and Evidence-Based Studies'}),true,'B2: Systematic Review topic must stay normal Practice');
// B4: returning to visible resets questionEnteredAt without saving.
const b4Saves=saved;
state.activeSession={id:'b4',mode:'practice',title:'Topic',questionIds:['q1'],index:0,answers:{},submitted:{},questionTimes:{},questionEnteredAt:1000,lifecycle:'active'};
route={page:'practice',id:null};
global.document.visibilityState='visible';
documentEvents.visibilitychange();
assert(state.activeSession.questionEnteredAt>10000,'B4: returning visible must reset questionEnteredAt');
assert.equal(saved,b4Saves,'B4: visible reset must not trigger saveState');
// C15: fsrs-insights origin survives checkpoint restore.
const restoredInsight=nkPracticeSessionFromCheckpoint({version:1,sessionId:'cp-c15',sessionQuestionIds:['q1'],context:{originRoute:'fsrs-insights',title:'Insight focus'},position:{index:0,currentQuestionId:'q1'},answers:{},submitted:{},questionTimes:{},pendingFsrsRatings:{},lifecycle:'paused',updatedAt:10});
assert.equal(restoredInsight?.originRoute,'fsrs-insights','C15: fsrs-insights origin must survive restore');
// B9 / C6: finishPracticeSession records sessionId and originRoute on saved test.
state.activeSession={id:'b9_s',mode:'practice',title:'Notes Drill',originRoute:'notes',context:'normal',questionIds:['q1'],sessionQuestionIds:['q1'],index:0,answers:{q1:1},submitted:{q1:true},questionTimes:{q1:500},lifecycle:'active'};
finishPracticeSession();
const b9Test=state.tests.find(t=>t.id==='practice_b9_s');
assert.equal(b9Test?.sessionId,'b9_s','C6: finished practice test must carry sessionId');
assert.equal(b9Test?.originRoute,'notes','B9/D5: finished practice test must preserve originRoute');

console.log('CONTINUE_PRACTICE_BEHAVIOR_OK single_grid=true footer=previous_next durable_pause=true home_continue=true full_session=20 saved_index=4');
'''
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "continue-practice-test.js"
        path.write_text(runtime, encoding="utf-8")
        subprocess.run(["node", str(path)], check=True, cwd=ROOT)


def test_shipped_page() -> None:
    html = app_source()
    for marker in (START, END, FLOW_START, FLOW_END, f'/* ── {STYLE_ID} ── */', "/* NK_HOME_FLOW_V3_END */"):
        assert html.count(marker) == 1, marker
    # The resume core overrides Home V3 helpers, so it must ship after that flow.
    assert html.index("/* NK_HOME_FLOW_V3_END */") < html.index(START) < html.index(END) < html.index(FLOW_START) < html.index(FLOW_END)
    assert CORE.strip() in html and FLOW_CORE.strip() in html
    for marker in (
        "nkPausePractice,nkSubmitPracticeSession,nkDiscardNormalPractice,nkPracticeConfirmDiscard,nkResumePracticeById,nkPracticeSavedSessionsDialog,nkResolvePracticeReplacement,nkResolveTimedSession,",
        "sessionQuestionIds",
        "normalPracticeCheckpoints",
        "Paused Practice",
        "practiceContext",
        "nk-practice-final-review",
        "nkPracticeResumeOriginalHomeContinue",
        "continuePractice=function()",
    ):
        assert marker in html, marker
    assert "v102-practice-submit-hidden" not in html
    assert "v102-practice-layer-script" not in html


def main() -> None:
    test_shipped_page()
    run_node_behavior()
    workflow = (ROOT / ".github/workflows/build-apk.yml").read_text(encoding="utf-8")
    gate = (ROOT / ".github/workflows/engineering-gate.yml").read_text(encoding="utf-8")
    assert "tools/test_continue_practice_resume_v1.py" in workflow
    assert "tools/test_continue_practice_resume_v1.py" in gate
    print("CONTINUE_PRACTICE_CONTRACT_OK multiple_paused_chapters=true durable_pause=true home_resume_chooser=true full_session_resume=true footer=previous_next")


if __name__ == "__main__":
    main()
