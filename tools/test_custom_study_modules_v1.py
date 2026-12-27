#!/usr/bin/env python3
"""Behavior and integration checks for Custom Study Modules."""

from pathlib import Path
import json
import subprocess
from app_page import app_source


ROOT = Path(__file__).resolve().parents[1]
CORE = (ROOT / "app/src/main/modules/study_modules.js").read_text(encoding="utf-8")
HTML = ROOT / "app/src/main/assets/index.html"


NODE_TEST = r'''
const assert=require('node:assert/strict');
const vm=require('node:vm');

const biochemQuestions=[];
for(let i=1;i<=35;i++)biochemQuestions.push({id:`bio-gly-${i}`,subject:'Biochemistry',chapterId:'gly',chapter:'Glycolysis',question:`Glycolysis ${i}`,options:[],correctOption:1});
biochemQuestions.push({id:'bio-carb-1',subject:'Biochemistry',chapterId:'carb',chapter:'Carbohydrate Metabolism',question:'Carbohydrate 1',options:[],correctOption:1});
biochemQuestions.push({id:'bio-pyq-1',subject:'Biochemistry',bank:'PrepLadder',chapterId:'pyq',chapter:'Previous Year Questions',studyCollections:['pyq'],question:'PYQ 1',options:[],correctOption:1});
const anatomyQuestions=[{id:'anat-1',subject:'Anatomy',chapterId:'upper',chapter:'Upper Limb',question:'Anatomy',options:[],correctOption:1},{id:'anat-pyq-1',subject:'Anatomy',bank:'PrepLadder',chapterId:'pyq',chapter:'Previous Year Questions',studyCollections:['pyq'],question:'Anatomy PYQ',options:[],correctOption:1}];
const SUBJECTS=[
  {subject:'Biochemistry',topics:[{id:'gly',title:'Glycolysis',questionCount:35},{id:'carb',title:'Carbohydrate Metabolism',questionCount:1},{id:'pyq',title:'Previous Year Questions',questionCount:1}],questions:biochemQuestions},
  {subject:'Anatomy',topics:[{id:'upper',title:'Upper Limb',questionCount:1},{id:'pyq',title:'Previous Year Questions',questionCount:1}],questions:anatomyQuestions}
];
const marrowQuestions=[{id:'marrow-gly-1',subject:'Biochemistry',bank:'Marrow',chapterId:'gly',chapter:'Glycolysis',question:'Marrow Glycolysis',options:[],correctOption:1}];
const BANKS_BY_SUBJECT={Biochemistry:[{...SUBJECTS[0],bank:'PrepLadder'},{subject:'Biochemistry',bank:'Marrow',topics:[{id:'gly',title:'Glycolysis',questionCount:1}],questions:marrowQuestions}],Anatomy:[{...SUBJECTS[1],bank:'PrepLadder'}]};
const all=[...SUBJECTS.flatMap(x=>x.questions),...marrowQuestions],BY_ID=Object.fromEntries(all.map(q=>[q.id,q]));
const state={attempts:{},bookmarks:{},studyModules:[],tests:[],activeSession:null};
state.attempts['bio-gly-1']=[{correct:false}];
state.attempts['bio-gly-2']=[{correct:false},{correct:true}];
state.bookmarks['bio-gly-2']={addedAt:1};
state.attempts['bio-gly-35']=[{correct:true}];
const ctx={SUBJECTS,BANKS_BY_SUBJECT,BY_ID,state,activeSubject:'Biochemistry',activeBank:'Marrow',Date,Math,Set,Map,console,
  qAttempts:id=>state.attempts[id]||[],fmtNum:String,fmtPct:x=>`${Math.round(x)}%`,esc:String,
  navIcon:()=>'',nkAppSubjectStats:()=>({questions:1,topics:1}),nkAppSubjectMeta:()=>({key:'x'}),nkAppSubjectIcon:()=>'',
  document:{getElementById:()=>null},window:{QB:{}},showToast:()=>{},render:()=>{},navigate:()=>{},saveState:()=>{},confirm:()=>true,prompt:()=>null,
  closeSessionReview:()=>{},finishPracticeSession:()=>{},shell:x=>x,nkAppPageHead:()=>''};
vm.createContext(ctx);vm.runInContext(CORE,ctx);
const run=code=>vm.runInContext(code,ctx);

// Bank identity prevents a Marrow topic with the same source ID from pulling PrepLadder questions.
run(`studyModuleDraft={scopeIds:[nkModuleScopeKey('Biochemistry','Marrow')],subjectIds:['Biochemistry'],topicIds:[nkModuleTopicKey('Biochemistry','gly','Marrow')],questionPoolType:'all',collectionFilter:'all',questionCount:20}`);
assert.deepEqual([...run(`nkSelectModuleQuestionIds(studyModuleDraft,'marrow')`)],['marrow-gly-1']);
assert.equal(run(`nkModuleScopeLabels(studyModuleDraft)[0]`),'Biochemistry · Marrow');

// Adding PYQ topics leaves the existing topic scope intact, with no hidden filter.
run(`studyModuleDraft={scopeIds:[nkModuleScopeKey('Biochemistry','PrepLadder')],subjectIds:['Biochemistry'],topicIds:[],questionPoolType:'all',collectionFilter:'all',questionCount:20}`);
run('nkSelectModulePyqTopics()');
assert.equal(run('studyModuleDraft.collectionFilter'),'all');
assert.deepEqual([...run(`nkSelectModuleQuestionIds(studyModuleDraft,'pyq')`)],['bio-pyq-1']);
run(`studyModuleDraft.topicIds.push(nkModuleTopicKey('Biochemistry','carb','PrepLadder'))`);
assert.deepEqual([...run(`nkQuestionsForModuleDraft(studyModuleDraft)`)].map(q=>q.id).sort(),['bio-carb-1','bio-pyq-1']);
assert.ok(!run('nkModuleBuilderPool()').includes('Source collection'));
assert.equal(marrowQuestions[0].studyCollections,undefined);
assert.equal(run("nkQuickStudyCount('wrong')"),2);
assert.equal(run("nkQuickStudyCount('pyq')"),2);

// Quick study starts across every eligible bank, then exposes the scope for editing.
run(`nkOpenQuickStudy('wrong')`);
assert.equal(run('studyModuleDraft.step'),3);
assert.equal(run('studyModuleDraft.questionPoolType'),'wrong');
assert.equal(run('studyModuleDraft.scopeIds.length'),3);
assert.deepEqual([...run('nkQuestionsForModuleDraft()')].map(q=>q.id).sort(),['bio-gly-1','bio-gly-2']);
assert.ok(run('nkModuleBuilderPool()').includes('Change banks'));
run(`activeBank='PrepLadder';nkOpenQuickStudy('pyq')`);
assert.equal(run('studyModuleDraft.collectionFilter'),'all');
assert.equal(run('studyModuleDraft.scopeIds.length'),2);
assert.deepEqual([...run('nkQuestionsForModuleDraft()')].map(q=>q.id).sort(),['anat-pyq-1','bio-pyq-1']);

// A: wrong questions are scoped to the selected Biochemistry topics.
run(`studyModuleDraft={subjectIds:['Biochemistry'],topicIds:['Biochemistry::gly','Biochemistry::carb'],questionPoolType:'wrong',questionCount:20}`);
assert.deepEqual([...run(`nkSelectModuleQuestionIds(studyModuleDraft,'a')`)].sort(),['bio-gly-1','bio-gly-2']);

// C: a request for 30 unattempted questions safely contracts to the 17 available.
for(let i=3;i<=17;i++)state.attempts[`bio-gly-${i}`]=[{correct:true}];
run(`studyModuleDraft={subjectIds:['Biochemistry'],topicIds:['Biochemistry::gly'],questionPoolType:'unattempted',questionCount:30}`);
const contracted=[...run(`nkSelectModuleQuestionIds(studyModuleDraft,'c')`)];
assert.equal(contracted.length,17);

// D: overlap between Wrong and Bookmarked never duplicates a question in Mixed.
run(`studyModuleDraft={subjectIds:['Biochemistry'],topicIds:['Biochemistry::gly'],questionPoolType:'mixed',questionCount:30}`);
const mixed=[...run(`nkSelectModuleQuestionIds(studyModuleDraft,'d')`)];
assert.equal(new Set(mixed).size,mixed.length);
assert.equal(mixed.filter(id=>id==='bio-gly-2').length,1);
assert.ok(mixed.indexOf('bio-gly-1')<mixed.length-1);

// B/G: the frozen set and a 12/30 session snapshot survive serialization and resume math.
const stable=biochemQuestions.slice(0,30).map(q=>q.id);
state.studyModules=[run(`nkNormalizeStudyModule(${JSON.stringify({id:'m1',name:'Carbohydrates revision — Sunday',subjectIds:['Biochemistry'],topicIds:['Biochemistry::gly'],questionPoolType:'mixed',questionIds:stable,totalQuestions:30,createdAt:10,lastOpenedAt:10})})`)];
const submitted=Object.fromEntries(stable.slice(0,12).map(id=>[id,true]));
state.activeSession={studyModuleId:'m1',questionIds:stable,index:12,answers:{},submitted,questionTimes:{}};
run('nkSyncModuleFromSession()');
assert.equal(run(`nkModuleProgress(nkFindStudyModule('m1')).remaining`),18);
const frozen=JSON.stringify(state.studyModules[0].questionIds);
state.attempts={};state.bookmarks={};
assert.equal(JSON.stringify(state.studyModules[0].questionIds),frozen);
const saved=JSON.parse(JSON.stringify(state.studyModules));state.studyModules=saved;run('nkNormalizeStudyModules()');
assert.equal(run(`nkModuleProgress(nkFindStudyModule('m1')).remaining`),18);

// F: Home chooses the most recently opened unfinished module.
state.activeSession=null;
state.studyModules.push(run(`nkNormalizeStudyModule(${JSON.stringify({id:'m2',name:'Older',subjectIds:['Anatomy'],topicIds:['Anatomy::upper'],questionPoolType:'mixed',questionIds:['anat-1'],createdAt:5,lastOpenedAt:5})})`));
assert.equal(run('nkPriorityStudyModule().id'),'m1');
state.studyModules[0].isCompleted=true;
assert.equal(run('nkPriorityStudyModule().id'),'m2');

// Starting a saved module must not silently replace an unfinished timed test.
let conflict=null,expired=0;
ctx.nkTimedSessionExpired=s=>Boolean(s.expired);
ctx.nkOfferTimedSessionDecision=p=>{conflict=p;return true};
ctx.submitExam=()=>{expired++;state.activeSession=null};
ctx.nkExpireTopicQuestion=()=>{expired++};
const exam={id:'exam-live',mode:'exam',questionIds:['anat-1'],expired:false};
state.activeSession=exam;
assert.equal(run("startStudyModule('m2')"),false);
assert.equal(state.activeSession,exam);
assert.equal(conflict.studyModuleId,'m2');
exam.expired=true;conflict=null;
assert.equal(run("startStudyModule('m2')"),false);
assert.equal(expired,1);
assert.equal(conflict,null);
assert.equal(state.activeSession,null);
run("startStudyModule('m2')");
assert.equal(state.activeSession.studyModuleId,'m2');

// D22: explicit collectionFilter==='pyq' is respected in nkQuestionsForModuleDraft.
run(`studyModuleDraft={scopeIds:[nkModuleScopeKey('Biochemistry','PrepLadder')],subjectIds:['Biochemistry'],topicIds:[nkModuleTopicKey('Biochemistry','gly','PrepLadder'),nkModuleTopicKey('Biochemistry','pyq','PrepLadder')],questionPoolType:'all',collectionFilter:'pyq',questionCount:20}`);
assert.deepEqual([...run(`nkQuestionsForModuleDraft(studyModuleDraft)`)].map(q=>q.id),['bio-pyq-1']);

// D2: restartStudyModule blocks live exam without wiping progress, and clears matching practice session before wiping.
const m2=run(`nkFindStudyModule('m2')`);m2.completedQuestionIds=['anat-1'];m2.answers={'anat-1':1};
let confirmed=0;ctx.confirm=()=>{confirmed++;return true;};
state.activeSession={id:'exam-block',mode:'exam',questionIds:['anat-1'],expired:false};
assert.equal(run("restartStudyModule('m2')"),false);
assert.equal(confirmed,0,'must not prompt when a timed test blocks restart');
assert.deepEqual(Array.from(m2.completedQuestionIds),['anat-1'],'must not wipe module progress');
state.activeSession={id:'prac-m2',mode:'practice',studyModuleId:'m2',questionIds:['anat-1']};
run("restartStudyModule('m2')");
assert.equal(confirmed,1);
assert.equal(state.activeSession.studyModuleId,'m2');
assert.notEqual(state.activeSession.id,'prac-m2','old practice session cleared before wiping and relaunching');

// D23: completed module without a saved result shows omitted/Completed status and Restart study set CTA.
state.tests=[];m2.isCompleted=true;m2.completedQuestionIds=[];m2.resultTestId='gone-result';
assert.equal(run("startStudyModule('m2')"),false);
const card=run("nkStudyModuleCard(nkFindStudyModule('m2'))");
assert.ok(card.includes('1 omitted')&&card.includes('Restart study set')&&!card.includes('View results'));
m2.completedQuestionIds=['anat-1'];
assert.ok(run("nkStudyModuleCard(nkFindStudyModule('m2'))").includes('Completed'));

console.log('CUSTOM_STUDY_MODULE_BEHAVIOR_OK: bank isolation, source-backed PYQ, filters, caps, frozen IDs, 12/30 resume, persistence, Home priority, D2/D22/D23');
'''


def main() -> None:
    subprocess.run(
        ["node", "-"],
        input="const CORE=" + json.dumps(CORE) + ";\n" + NODE_TEST,
        text=True,
        check=True,
    )
    html = app_source()
    if html.count('/* ── nk-custom-study-modules-v1 ── */') != 1:
        raise SystemExit("Custom Study Modules stylesheet missing or duplicated")
    required = [
        "studyModules: []",
        "route.page==='module-builder'",
        "studyModuleId:s.studyModuleId||null",
        "s.studyModuleId?'study-module':'practice'",
        "function nkStudySetsSection(focusModuleId='')",
        "nkStudySetsSection(focusModule?.id)",
        "nkOpenQuickStudy",
        "Review Solutions",
        "Save & exit",
        "Finish with ${unanswered} omitted",
    ]
    missing = [marker for marker in required if marker not in html]
    if missing:
        raise SystemExit(f"Module integration missing: {missing}")
    print("CUSTOM_STUDY_MODULE_INTEGRATION_OK: session, Home, completion, review, and unified-history hooks present")

if __name__ == "__main__":
    main()
