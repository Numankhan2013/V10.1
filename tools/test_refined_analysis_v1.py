#!/usr/bin/env python3
"""Verify exact-set mocks, truthful result groups, timing and the shipped install."""
from pathlib import Path
import json
import subprocess
from app_page import css_section, app_source

ROOT = Path(__file__).resolve().parents[1]
core = (ROOT / 'app/src/main/modules/refined_analysis.js').read_text()
page = app_source()
assert page.count(core.strip()) == 1, 'refined analysis core ships verbatim once'
assert css_section('nk-refined-analysis-v1')
assert page.count('NK_REFINED_ANALYSIS_V1_START') == 1
qb = page[page.index('  window.QB={'):]
assert ('nkAnalysisSetTab,nkAnalysisSetTime,nkAnalysisRename,nkMockName,nkMockSaveDraft,nkMockStart,nkMockSaveResult,nkMockRemove,'
        'nkMockRenameInline,nkMockRename,nkMockOpen,nkMockClose,nkMockLaunch,nkMockSheetRename,nkMockAskDelete,nkMockUndo,'
        'nkMockFilter,nkMockShowAll,') in qb[:qb.index('};')]
subprocess.run(['node', '--check'], input=core, text=True, check=True)
program = r'''
const vm=require('vm'),assert=require('node:assert/strict');
const questions=[{id:'a',correctOption:2},{id:'b',correctOption:1},{id:'c',correctOption:3}];
let launched=null,saved=0,fail=false;
const ctx={state:{tests:[],savedMocks:[]},Date,Math,JSON,Map,Set,Number,String,document:{getElementById:()=>({value:'Renamed mock'})},esc:String,fmtNum:String,fmtPct:n=>Math.round(n)+'%',showToast:()=>{},navigate:()=>{},render:()=>{},nkAllStudyQuestions:()=>questions,nkQuestionPresentationFor:()=>({valid:true}),BY_ID:{},saveState:()=>{saved++;return !fail;},startSession:(ids,mode,title,context)=>{launched={ids,mode,title,context};return true;},nkCbtSameQuestions:(a,b)=>JSON.stringify(a.questionIds)===JSON.stringify(b.questionIds),nkCbtTitle:()=> 'Auto mock',nkCbtPool:()=>questions,nkCbtDraft:{count:2,name:'Named mock'},nkCbtStart:()=>{},nkCbtQuestionsMarkup:()=>'',nkCbtBuilderPage:()=>'',testsPage:()=>'',resultPage:()=>{},navIcon:()=>'',nkCbtResultAnalysis:()=>({rows:[{title:'A topic',subject:'Anatomy',bank:'Marrow',total:2,correct:1,incorrect:1,unattempted:0},{title:'Other topic',subject:'Anatomy',bank:'PrepLadder',total:3,correct:0,incorrect:0,unattempted:3},{title:'Phys topic',subject:'Physiology',bank:'Marrow',total:1,correct:1,incorrect:0,unattempted:0}],missedIds:['b'],unavailable:0})};
vm.createContext(ctx);vm.runInContext(CORE,ctx);const run=s=>vm.runInContext(s,ctx);
const grouped=run("nkAnalysisRows({},'subject')");assert.equal(grouped.rows.length,2);assert.equal(grouped.rows[0].total,5);assert.equal(grouped.rows[0].unattempted,3);assert.equal(grouped.rows[0].correct,1);
ctx.t={questionIds:['a','b','c','d','e','f','g'],questionTimes:{a:0,b:29999,c:30000,d:60000,e:120000,f:180001}};
let time=run('nkAnalysisTimeData(t)');assert.deepEqual(Array.from(time.counts),[2,1,1,1,1]);assert.equal(time.missing,1);assert.equal(time.recorded,6);
run("nkAnalysisTimeMode='cumulative'");assert.deepEqual(Array.from(run('nkAnalysisTimeData(t)').counts),[2,3,4,5,6]);
assert.equal(run('nkAnalysisDuration(null)'), '—');assert.equal(run('nkAnalysisDuration(0)'), '0s');assert.equal(run('nkAnalysisDuration(43000)'), '43s');assert.equal(run('nkAnalysisDuration(130000)'), '2m 10s');
ctx.row={title:'Zero',subject:'Anatomy',bank:'Marrow',total:2,correct:0,incorrect:2,unattempted:0};assert.match(run('nkAnalysisRow(row)'),/is-incorrect.*width:100%/);
ctx.row.incorrect=0;ctx.row.unattempted=2;assert.match(run('nkAnalysisRow(row)'),/is-omitted.*width:100%/);
ctx.row={title:'Mixed',subject:'Anatomy',bank:'Marrow',total:2,correct:1,incorrect:0,unattempted:1};
const mixed=run('nkAnalysisRow(row)');assert.match(mixed,/is-correct.*width:50%/);assert.match(mixed,/is-omitted.*width:50%/);assert.doesNotMatch(mixed,/is-muted/);
assert.match(mixed,/>1<\/b> Correct/);assert.match(mixed,/>1<\/b> Unattempted/);
ctx.t={questionIds:['a','b','c','d','e','e'],questionTimes:{a:1000,b:3000,c:5000,d:15000}};
const short=run('nkAnalysisTimeData(t)');assert.deepEqual(Array.from(short.counts),[4,4,4,4,4]);assert.equal(short.missing,1);
assert.match(run('nkAnalysisTimeChart(t)'),/<b>4<\/b> of 4 within/);
assert.match(run('nkAnalysisTimeChart(t)'),/1 question has no saved time/);
ctx.t={questionIds:['x','y','z'],questionTimes:{x:NaN,y:-1,z:'1000'}};assert.equal(run('nkAnalysisTimeData(t)').recorded,0);
const mock=run("nkMockStore('Mock <01>', ['a','b'])");ctx.mockId=mock.id;
run('nkMockStart(mockId)');assert.deepEqual(Array.from(launched.ids),['a','b']);assert.equal(launched.mode,'exam');assert.equal(launched.title,'Mock <01>');
ctx.state.tests.push({id:'first',title:'Initial',questionIds:['a','b'],createdAt:1});run('nkMockStart(mockId)');assert.equal(launched.context,'cbt-retake:first');
ctx.state.savedMocks[0].questionIds.push('missing');launched=null;assert.equal(run('nkMockStart(mockId)'),false);assert.equal(launched,null,'unavailable exact sets must never be shortened');
fail=true;assert.equal(run("nkMockStore('unsaved',['a'])"),null);assert.equal(ctx.state.savedMocks.length,1);
fail=false;run('nkMockRemove(mockId)');assert.equal(ctx.state.savedMocks.length,0);
ctx.state.tests=[{id:'named',title:'Old',correct:2,total:3}];run("nkAnalysisRename('named')");assert.equal(ctx.state.tests[0].title,'Renamed mock');assert.equal(ctx.state.tests[0].correct,2);
// Inline validation does not write; failed saves preserve both metadata and editor text.
let status={textContent:''},input={value:' ',invalid:null,setAttribute:(k,v)=>{input.invalid=v},removeAttribute:()=>{input.invalid=null},focus:()=>{}};
ctx.document.getElementById=id=>id==='nk-na-title'?input:status;
ctx.state.tests=[{id:'rollback',title:'Original',updatedAt:7,correct:2,total:3}];
const saveCount=saved;run("nkAnalysisRename('rollback')");assert.equal(saved,saveCount);assert.equal(input.invalid,'true');assert.match(status.textContent,/Enter a test name/);
input.value='Updated';fail=true;run("nkAnalysisRename('rollback')");
assert.equal(ctx.state.tests[0].title,'Original');assert.equal(ctx.state.tests[0].updatedAt,7);assert.equal(input.value,'Updated');assert.match(status.textContent,/Your text is still here/);
delete ctx.state.tests[0].updatedAt;run("nkAnalysisRename('rollback')");assert.equal(Object.hasOwn(ctx.state.tests[0],'updatedAt'),false);
fail=false;run("nkAnalysisRename('rollback')");assert.equal(ctx.state.tests[0].title,'Updated');assert.equal(ctx.state.tests[0].correct,2);
ctx.state.savedMocks=[{id:'keep',questionIds:['a']}];fail=true;run("nkMockRemove('keep')");assert.equal(ctx.state.savedMocks.length,1);
fail=false;run("nkMockRemove('keep')");assert.equal(ctx.state.savedMocks.length,0);
// D4 & D3: renaming clears savedMockId; nkCbtStart returns explicit boolean.
ctx.state.savedMocks=[];ctx.nkCbtDraft={count:2,name:'First',savedMockId:'mock_old'};
run("nkMockName('First')");assert.equal(ctx.nkCbtDraft.savedMockId,'mock_old');
run("nkMockName('Second')");assert.equal(ctx.nkCbtDraft.savedMockId,null);
assert.equal(run("nkCbtStart()"),true);assert.equal(ctx.nkCbtDraft,null);
// D9: missed scheduled-mock zeros are excluded from saved-mock attempts and retakeOf.
ctx.state.savedMocks=[{id:'sched_m',name:'Sched',questionIds:['a','b']}];
ctx.state.tests=[{id:'missed_sm',missed:true,kind:'exam',questionIds:['a','b'],createdAt:1},{id:'real_sm',kind:'exam',questionIds:['a','b'],createdAt:2}];
assert.equal(run("nkMockSummary(state.savedMocks[0],new Map(nkAllStudyQuestions().map(q=>[q.id,q]))).attempts.length"),1);
assert.equal(run("nkMockSummary(state.savedMocks[0],new Map(nkAllStudyQuestions().map(q=>[q.id,q]))).attempts[0].id"),'real_sm');
launched=null;run("nkMockStart('sched_m')");assert.equal(launched.context,'cbt-retake:real_sm');
// D18: nkMockEligible defers to nkCbtEligible when present and catches throwing presentation lookup.
ctx.nkCbtEligible=q=>q.id!=='b';
assert.equal(run("nkMockEligible({id:'b'})"),false);
assert.equal(run("nkMockStart('sched_m')"),false);
delete ctx.nkCbtEligible;
ctx.nkQuestionPresentationFor=()=>{throw new Error('boom');};
assert.equal(run("nkMockEligible({id:'a'})"),false);
console.log('REFINED_ANALYSIS_BEHAVIOR_OK exact_sets=true missing_questions=true save_failure=true timing_boundaries=true subject_totals=true truthful_zero=true d3_d4_d9_d18=true');
'''.replace('CORE', json.dumps(core))
subprocess.run(['node'], input=program, text=True, check=True)
print('REFINED_ANALYSIS_INSTALL_OK shipped=true')
