#!/usr/bin/env python3
"""Source contracts for opt-in continuous Revision sessions and answered-only completion."""
from pathlib import Path
import subprocess
ROOT=Path(__file__).resolve().parents[1]

def main():
    source=(ROOT/'app/src/main/modules/revision_session.js').read_text()
    script=r'''
const assert=require('node:assert/strict'),vm=require('node:vm');
const questions=Array.from({length:27},(_,i)=>({id:'q'+i,correctOption:2}));
const context={state:{activeSession:null,tests:[]},Date,esc:String,fmtNum:String,nkRevisionScope:{subject:'Biochemistry',bank:'UWorld',topic:''},
 document:{getElementById:()=>null},saveState:()=>true,navigate:(...args)=>{context.destination=args;},
 nkPracticeResumeEligible:s=>s?.mode==='practice'&&s.context==='normal',nkNormalPracticeSession:s=>s?.context==='normal',
 nkPracticeTerminal:s=>['submitted','completed','discarded'].includes(s?.lifecycle),
 nkPracticePrepareSession:s=>{s.practiceContext={title:s.title};return {};},
 nkPracticeSessionFromCheckpoint:cp=>cp?{id:cp.sessionId,mode:'practice',originRoute:'topics',context:'normal',practiceContext:{...cp.context}}:null,
 nkPracticeBuildCheckpoint:(s,lifecycle)=>({sessionId:s.id,sessionQuestionIds:[...s.sessionQuestionIds],context:{...s.practiceContext},lifecycle}),
 nkPracticeCheckpoints:()=>[],nkPracticeSessionIds:s=>s.sessionQuestionIds,nkPracticeResumeQuestion:id=>questions.find(q=>q.id===id),
 nkPracticeStoreCheckpoint:cp=>{context.checkpoint=cp;},nkStartRevisionQueue:()=>{},nkQuestionAction:fn=>fn,
 nkPausePractice:()=>true,finishPracticeSession:()=>{context.legacyFinished=true;},openSessionReview:()=>{},
 savePracticeElapsed:()=>{},nkFsrsRecoverPending:()=>{},nkValidQuestionOption:(q,n)=>q&&[1,2,3,4].includes(Number(n)),
 submitPractice:()=>{const s=context.state.activeSession;s.submitted[s.questionIds[s.index]]=true;},nkPracticeCloseOverlays:()=>{}};
vm.createContext(context);vm.runInContext(SOURCE,context);const call=x=>vm.runInContext(x,context);
const ids=questions.map(q=>q.id);
for(const kind of ['wrong','bookmarks','due']){
 const s={id:'revision-'+kind,mode:'practice',context:kind==='due'?'fsrs':kind==='wrong'?'wrong':'bookmarked',title:'Revision',questionIds:[...ids],index:1,answers:{q0:2},submitted:{q0:true},questionTimes:{q0:1250},practiceContext:{}};
 context.state={activeSession:s,tests:[]};
 assert(call('nkRevisionTagSession('+JSON.stringify(kind)+',null,'+JSON.stringify(ids)+')'));
 assert(call('nkPracticeResumeEligible(state.activeSession)'));assert(call('nkNormalPracticeSession(state.activeSession)'));
 assert.equal(context.checkpoint.sessionQuestionIds.length,27);assert.equal(context.checkpoint.context.revisionQueueKind,kind);
 assert.equal(context.checkpoint.context.revisionScope.subject,'Biochemistry');
 context.cp=context.checkpoint;
 const restored=call('nkPracticeSessionFromCheckpoint(cp)');assert.equal(restored.revisionQueueKind,kind);assert.equal(restored.originRoute,'quick-revision');assert.equal(restored.context,s.context);
 call('nkPracticePrepareSession(state.activeSession)');assert.equal(s.practiceContext.revisionQueueKind,kind);
 assert(call('nkFinishRevisionSession()'));assert.equal(context.state.activeSession,null);
 if(kind==='due'){assert.equal(context.state.tests.length,0,'a due review saves no result');assert.deepEqual(Array.from(context.destination),['quick-revision'],'and returns to Revision');}
 else {assert.deepEqual(Array.from(context.state.tests[0].questionIds),['q0']);assert.equal(context.state.tests[0].total,1);assert.equal(context.state.tests[0].unattempted,0);assert.equal(context.state.tests[0].correct,1);assert.equal(context.destination[0],'result');}
 assert.equal(context.checkpoint.lifecycle,'submitted');assert.equal(context.checkpoint.sessionQuestionIds.length,27,'terminal checkpoint retains original membership');
 assert.equal(context.legacyFinished,undefined);assert.equal(call('nkFinishRevisionSession()'),false,'repeat finish cannot save a second result');
}
context.state.activeSession={id:'normal',mode:'practice',context:'normal'};call('finishPracticeSession()');assert(context.legacyFinished);
assert.equal(call('nkRevisionSessionKind({mode:"practice",revisionQueueKind:"unknown"})'),'');
assert.equal(call('nkRevisionSessionKind({mode:"exam",revisionQueueKind:"wrong"})'),'');
assert.equal(call('nkRevisionSessionKind({mode:"practice",studyModuleId:"m",revisionQueueKind:"wrong"})'),'');
context.cp={sessionId:'legacy',context:{}};assert.equal(call('nkPracticeSessionFromCheckpoint(cp).context'),'normal');
context.cp={sessionId:'unsupported',context:{revisionQueueKind:'unknown'}};assert.equal(call('nkPracticeSessionFromCheckpoint(cp)'),null);
console.log('REVISION_SESSION_SOURCE_OK fullSnapshot=true taggedOnly=true restoredKind=true answeredOnly=true dueQuietFinish=true');
'''.replace('SOURCE',repr(source),1)
    subprocess.run(['node','-e',script],check=True,cwd=ROOT)
    # C1: Submit attempted must never enter or truncate Revision sessions (wrong, bookmarks, due).
    sa_source=(ROOT/'app/src/main/modules/practice_submit_attempted.js').read_text()
    c1_script=r'''
const assert=require('node:assert/strict'),vm=require('node:vm');
const ctx={state:{activeSession:null,tests:[]},Date,Set,Object,Array,String,Boolean,
  nkPracticeResumeEligible:()=>true,nkPracticeSessionIds:s=>s.questionIds,
  nkRevisionSessionKind:s=>['wrong','bookmarks','due'].includes(s?.revisionQueueKind)?s.revisionQueueKind:'',
  nkNsIsFlagged:()=>false,openSessionReview:()=>'',chapterPage:()=>'',resultPage:()=>'',
  showToast:()=>{},finishPracticeSession:()=>{throw new Error('must not finish revision via submit-attempted');},
  nkSubmitPracticeSession:()=>{throw new Error('must not submit revision via submit-attempted');}};
vm.createContext(ctx);vm.runInContext(SA,ctx);
for(const kind of ['wrong','bookmarks','due']){
  ctx.state.activeSession={id:'rev-'+kind,mode:'practice',revisionQueueKind:kind,questionIds:['q0','q1'],answers:{q0:1},submitted:{q0:true}};
  assert.equal(vm.runInContext('nkSaPlan(state.activeSession)',ctx),null,'C1 must block '+kind);
  assert.equal(vm.runInContext('nkSubmitAttemptedPractice()',ctx),false,'C1 must refuse submit-attempted on '+kind);
}
ctx.state.activeSession={id:'norm',mode:'practice',questionIds:['q0','q1'],answers:{q0:1},submitted:{q0:true}};
assert.deepEqual(Array.from(vm.runInContext('nkSaPlan(state.activeSession).cut',ctx)),['q0']);
console.log('SUBMIT_ATTEMPTED_REVISION_GUARD_OK c1=true');
'''.replace('SA',repr(sa_source),1)
    subprocess.run(['node','-e',c1_script],check=True,cwd=ROOT)
if __name__=='__main__':main()
