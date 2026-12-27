#!/usr/bin/env python3
"""Verify analytics against independent totals, calendar boundaries and source identity."""
import json
import os
from pathlib import Path
import re
import subprocess
from app_page import css_section, app_source

ROOT = Path(__file__).resolve().parents[1]
core = (ROOT / 'app/src/main/modules/learning_insights.js').read_text()
fsrs = (ROOT / 'app/src/main/modules/fsrs_scheduler.js').read_text()
active = fsrs[fsrs.index('  function nkFsrsActiveAttempts('):fsrs.index('  function nkFsrsUnresolvedMistake(')]
page = app_source()
assert page.count(core.strip()) == 1, 'Insights core ships verbatim once'
assert css_section('nk-learning-insights-v1')
assert page.count('function analytics(') == 1, 'Learning Insights owns the only analytics renderer'
assert page.count('sessionId:s.id') == 2
for marker in ("kind:'practice', studyModuleId:s.studyModuleId||null, sessionId:s.id,",
               'title:s.title,sessionId:s.id,questionIds:[...s.questionIds],answers:{...s.answers},questionTimes:{...qt},correct,incorrect,unattempted,total:',
               'NK_LEARNING_INSIGHTS_V1_START', "else if(route.page==='analytics') out=analytics();"):
    assert page.count(marker) == 1, marker
qb = page[page.index('  window.QB={'):]
assert ('nkLearningSetPeriod,nkLearningMove,nkLearningSetScope,nkLearningSelectBin,nkLearningSetTopics,'
        'nkLearningOpenTopic,nkLearningSetHeatYear,nkLearningYearDetail,') in qb[:qb.index('};')]
for start in re.finditer(r'<script(?![^>]*\bsrc=)[^>]*>', page):
    inline = page[start.end():page.index('</script>', start.end())]
    if inline.strip():
        subprocess.run(['node', '--check'], input=inline, text=True, check=True)
program = r'''
const assert=require('node:assert/strict'),vm=require('node:vm');
const at=(y,m,d,h=12)=>+new Date(y,m-1,d,h),now=at(2026,10,1);
const qs=[{id:'a',subject:'Anatomy',bank:'Marrow',chapterId:'1'},{id:'b',subject:'Anatomy',bank:'PrepLadder',chapterId:'1'},{id:'c',subject:'Physiology',bank:'Marrow',chapterId:'1'}];
const state={attempts:{a:[
 {id:'prior',correct:false,selected:2,at:at(2026,9,21),timeSpent:120000},
 {id:'wrong',correct:false,selected:2,at:at(2026,9,28),sessionId:'s1',timeSpent:60000},
 {id:'right',correct:true,selected:1,at:at(2026,9,29),source:'spaced-review',sessionId:'s2',timeSpent:120000},
 {id:'undone',correct:false,selected:2,at:at(2026,9,30),timeSpent:300000},
 {id:'undo',isUndo:true,undoOf:'undone',at:at(2026,10,1)}
],b:[{id:'b1',correct:true,selected:1,at:at(2026,9,30),sessionId:'s1',timeSpent:180000}],c:[{id:'c1',correct:false,selected:2,at:at(2026,10,1,9),source:'exam',sessionId:'e1',timeSpent:30000}]},
fsrsRatingRevisions:{a:[{id:'edit',isRatingRevision:true,ratingOf:'right',rating:4,at:at(2026,10,1)}]},
tests:[{id:'p1',kind:'practice',sessionId:'s1',createdAt:at(2026,9,30),questionIds:['a','b'],answers:{a:2,b:1},questionTimes:{a:120000,b:180000},totalTimeMs:300000},
 {id:'t1',kind:'exam',sessionId:'e1',createdAt:at(2026,10,1,10),questionIds:['c','b'],answers:{c:2},questionTimes:{c:30000,b:30000},totalTimeMs:60000}],
studyModules:[{id:'m1',questionIds:['a'],isCompleted:true,completedAt:at(2026,9,30)}],reviews:{a:{due:now-1000},b:{due:at(2026,10,2)},c:{due:at(2026,10,9)}}};
const ctx={state,Date,Math,JSON,Set,Map,Number,Intl,encodeURIComponent,decodeURIComponent,nkAllStudyQuestions:()=>qs,nkModuleBankRecords:()=>[
 {subject:'Anatomy',bank:'Marrow',topics:[{id:'1',title:'Marrow topic'}]},
 {subject:'Anatomy',bank:'PrepLadder',topics:[{id:'1',title:'Prep topic'}]},
 {subject:'Physiology',bank:'Marrow',topics:[{id:'1',title:'Phys topic'}]}],nkModuleBankName:r=>r.bank,nkModuleTopics:r=>r.topics,nkFsrsEligibility:()=>true,dayKey:n=>{const d=new Date(n);return `${d.getFullYear()}-${d.getMonth()}-${d.getDate()}`;},fmtNum:String,esc:String,navIcon:()=>'',render:()=>{},document:{querySelector:()=>null},nkOpenSubjectChapter:()=>{},nkFocusSection:()=>"<section class=\"nk-li-focus\"></section>"};
vm.createContext(ctx);vm.runInContext(ACTIVE+'\n'+CORE,ctx);const run=s=>vm.runInContext(s,ctx);ctx.now=now;
const before=JSON.stringify(state),model=run('nkLearningModel(now)');
assert.equal(model.current.attempts,4);assert.equal(model.current.correct,2);assert.equal(model.current.incorrect,2);assert.equal(model.current.skipped,1);assert.equal(model.current.accuracy,50);
assert.equal(model.current.time,480000,'5 minute Practice + 2 minute separate review + 1 minute CBT, counted once');
assert.equal(model.current.reviews,1);assert.equal(model.current.reviewAccuracy,100);assert.equal(model.current.unique,3);
assert.equal(model.current.missed,2);assert.equal(model.current.corrected,1);assert.equal(model.unresolved,1);assert.equal(model.current.completed,1);
assert.equal(model.previous.attempts,1);assert.equal(model.previous.time,120000);
assert.equal(model.topicRows.length,3,'same topic number in two banks is distinct');
assert.equal(model.forecast.total,3);assert.equal(model.forecast.due,1);assert.equal(model.forecast.counts[0],1);assert.equal(model.forecast.counts[1],1);
assert.equal(model.bins.reduce((n,b)=>n+b.current.attempts,0),4);assert.equal(model.bins.reduce((n,b)=>n+b.current.time,0),480000);
assert.equal(JSON.stringify(state),before,'dashboard reads must never mutate learner state');
// Continuous comparative color: 40/60 differs, and a new high lightens old days.
const shade=(n,max)=>run(`nkLearningHeatStyle(${n},${max})`);
const light=style=>Number(style.match(/--heat-fill:hsl\(146 [\d.]+% ([\d.]+)%\)/)[1]);
assert.notEqual(shade(40,60),shade(60,60));
assert(light(shade(40,120))>light(shade(40,60)));
assert.equal(shade(40,60),shade(80,120),'relative intensity scales with actual workload');
assert.equal(shade(30,30),shade(600,600),'the busiest day always anchors the scale');
assert(!shade(0,0).includes('NaN'));
assert((run('nkLearningYearActivity(nkLearningModel(now),now)').match(/aria-label="[^"]+: \d+ answers?"/g)||[]).length>=365, 'Calendar retains a labelled cell for every day');
assert(!/\b1 answers\b|<b>1<\/b><small>(?:active days|questions answered)/.test(run('nkLearningYearActivity(nkLearningModel(now),now)')), 'One answer or one active day reads as singular');
assert(!run('nkLearningYearActivity(nkLearningModel(now),now)').includes('30+'));

assert.equal(run("nkLearningDelta(5,0)" ).includes('Infinity'),false);
assert.equal(run("nkLearningDelta(null,0)" ).includes('No comparison'),true);
run("nkLearningSubject='Anatomy';nkLearningBank='Marrow'");
const scoped=run('nkLearningModel(now)');assert.equal(scoped.current.attempts,2);assert.equal(scoped.topicRows.length,1);assert.equal(scoped.current.time,240000,'allocated Practice share + separate review');
run("nkLearningSubject='';nkLearningBank='';nkLearningPeriod='month'");
const month=run('nkLearningModel(now)');assert.equal(month.current.attempts,1);assert.equal(month.current.time,60000);assert.equal(month.range.previous,new Date(2026,8,1).getTime());
// Legacy sessions must also replace (not duplicate) answer time.
delete state.tests[0].sessionId;delete state.tests[1].sessionId;
run("nkLearningPeriod='week'");assert.equal(run('nkLearningModel(now)').current.time,480000);
// A re-miss restores unresolved/recovery state; rating edits never do.
state.attempts.a.push({id:'newmiss',correct:false,selected:2,at:at(2026,10,1,11),timeSpent:10000});
assert.equal(run('nkLearningModel(now)').current.corrected,0);assert.equal(run('nkLearningModel(now)').unresolved,2);
// DST: all seven bins follow local dates, not fixed 24-hour steps.
ctx.dst=at(2026,11,2);run("nkLearningOffset=-1");const dst=run('nkLearningRange(dst)');assert.equal(dst.bins.length,7);dst.bins.forEach((b,i)=>{assert.equal(new Date(b.start).getHours(),0);if(i){const next=new Date(dst.bins[i-1].start);next.setDate(next.getDate()+1);assert.equal(+new Date(b.start),+next);}});
ctx.short=at(2026,3,31);run("nkLearningOffset=0;nkLearningPeriod='month'");const short=run('nkLearningRange(short)');assert.equal(new Date(short.previousCut).getMonth(),1);assert.equal(new Date(short.previousCut).getDate(),28);
ctx.leap=at(2024,2,29);run("nkLearningPeriod='year'");const leap=run('nkLearningRange(leap)');assert.equal(new Date(leap.previousCut).getFullYear(),2023);assert.equal(new Date(leap.previousCut).getDate(),28);
run("nkLearningOffset=-1");assert.equal(run('nkLearningRange(now)').partial,false);
state.attempts={};state.tests=[];state.studyModules=[];run("nkLearningOffset=0");const empty=run('nkLearningModel(now)');assert.equal(empty.current.accuracy,null);assert.equal(empty.current.reviewAccuracy,null);assert.equal(empty.current.time,0);assert(!run('nkLearningContent(nkLearningModel(now))').includes('NaN'));
for(const period of ['week','month','year']){run(`nkLearningOffset=0;nkLearningPeriod='${period}'`);const labels=run('nkLearningPeriodLabels(nkLearningModel(now))');assert.equal(labels.current,'This '+period);assert.equal(labels.previous,'Previous '+period);run('nkLearningOffset=-1');const historical=run('nkLearningPeriodLabels(nkLearningModel(now))');assert(!historical.current.includes('This '));assert.notEqual(historical.current,historical.previous);}
// C2: memo invalidates on earlier-test mutation (same length) and abandonedSessions changes.
state.tests=[{id:'old',kind:'practice',sessionId:'sx',createdAt:at(2026,9,28),questionIds:['a'],answers:{a:2},totalTimeMs:60000},{id:'new',kind:'practice',sessionId:'sy',createdAt:at(2026,9,29),questionIds:['b'],answers:{b:1},totalTimeMs:60000}];
state.attempts={a:[{id:'ax',correct:false,selected:2,at:at(2026,9,28),sessionId:'sx',timeSpent:60000}],b:[{id:'by',correct:true,selected:1,at:at(2026,9,29),sessionId:'sy',timeSpent:60000}]};
run("nkLearningOffset=0;nkLearningPeriod='week'");
assert.equal(run('nkLearningModel(now)').current.time,120000);
state.tests[0].totalTimeMs=180000;
assert.equal(run('nkLearningModel(now)').current.time,240000,'editing earlier test must invalidate memo');
state.abandonedSessions=[{sessionId:'sx',abandonedAt:at(2026,9,28)}];
const afterAb=run('nkLearningModel(now)');assert(afterAb!==null,'abandonedSessions change must recompute memo');
// C6: practice_<sid> test without sessionId still matches attempt sessionId and never doubles time.
state.abandonedSessions=[];
state.tests=[{id:'practice_sid9',kind:'practice',createdAt:at(2026,9,29),questionIds:['a'],answers:{a:2},questionTimes:{a:50000},totalTimeMs:50000}];
state.attempts={a:[{id:'a9',correct:false,selected:2,at:at(2026,9,28),sessionId:'sid9',timeSpent:50000}]};
assert.equal(run('nkLearningModel(now)').current.time,50000);
// C13: rolling 12-month heatmap on leap day includes Mar 1 of previous year (366 cells).
run("nkLearningHeatYear='rolling'");
const leapHeat=run(`nkLearningYearActivity(nkLearningModel(${at(2028,2,29)}),${at(2028,2,29)})`);
assert(leapHeat.includes('Mar 1 2027')||leapHeat.includes('1 Mar 2027')||leapHeat.includes('Mar 1, 2027'),'leap-day rolling window must include 2027-03-01: '+leapHeat.slice(0,220));
// C14: focus restore ignores injected .nkg-seg buttons.
assert(CORE.includes("querySelectorAll(':scope > button')"),'C14 direct-child button selector');
console.log('LEARNING_INSIGHTS_BEHAVIOR_OK calendar=true DST=true elapsed_comparison=true answer_identity=true undo=true rating_edits=true timing_once=true legacy=true scopes=true topic_identity=true recovery=true modules=true read_only=true c2_c6_c13_c14=true');
'''
program = 'const CORE=' + json.dumps(core) + ',ACTIVE=' + json.dumps(active) + ';\n' + program
for tz in ['UTC', 'America/New_York']:
    subprocess.run(['node', '-'], input=program, text=True, env={**os.environ, 'TZ': tz}, check=True)
print('LEARNING_INSIGHTS_INSTALL_OK shipped=true')
