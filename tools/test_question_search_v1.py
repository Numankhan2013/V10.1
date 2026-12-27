#!/usr/bin/env python3
"""Verify all-bank question search selection, safety, and shipped install points."""

from pathlib import Path
import json
import re
import subprocess
from app_page import app_source


ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "app/src/main/assets/index.html"
CORE = ROOT / "app/src/main/modules/question_search.js"
NOTES_ROW = "\"window.QB.nav('notes')\",'is-violet')}"
SEARCH_ROW = "${row('search','Find a question','Search every subject and bank',\"window.QB.nav('question-search')\",'is-blue')}"


def main() -> None:
    page = app_source()
    assert page.count(CORE.read_text(encoding="utf-8").strip()) == 1, "search core ships verbatim once"
    for marker in ("NK_QUESTION_SEARCH_V1_START", '/* ── nk-question-search-v1 ── */',
                   "else if(route.page==='question-search') out=nkQuestionSearchPage();\n"
                   "    else if(route.page==='quick-revision') out=nkRevisionDeskPage();",
                   NOTES_ROW + SEARCH_ROW):
        assert page.count(marker) == 1, marker
    qb = page[page.index("  window.QB={"):]
    assert ("nkQuestionSearchQuery,nkQuestionSearchSetFilter,nkQuestionSearchMore,nkQuestionSearchOpen,"
            "nkQuestionSearchPracticeMatches,") in qb[:qb.index("};")]
    for match in re.finditer(r"<script(?![^>]*\bsrc=)[^>]*>", page):
        inline = page[match.end():page.index("</script>", match.end())]
        if inline.strip():
            subprocess.run(["node", "--check"], input=inline, text=True, check=True)

    source = json.dumps(CORE.read_text(encoding="utf-8"))
    script = r'''
const assert=require('node:assert/strict'),vm=require('node:vm');
const questions=[
 {id:'physiology-9-6',subject:'Physiology',bank:'PrepLadder',chapter:'Kidney physiology',chapterId:'9',questionNumber:6,question:'Which renal vessel carries blood?',options:[{text:'Afferent arteriole'},{text:'Efferent arteriole'}]},
 {id:'marrow__PHYS_CH01_Q001',subject:'Physiology',bank:'Marrow',chapter:'Kidney physiology',chapterId:'P1',questionNumber:1,question:'Glomerular filtration depends on pressure',options:[{text:'Hydrostatic pressure'}]},
 {id:'marrow__ANAT_CH01_Q001',subject:'Anatomy',bank:'Marrow',chapter:'Bones',chapterId:'A1',questionNumber:1,question:'Identify this bone',options:[{text:'Scapula'}]},
 {id:'uw_bio_757',subject:'Anatomy',bank:'UWorld',chapter:'Z',chapterId:'Z',questionNumber:757,question:'Numbered case',options:[{text:'One'}]},
 {id:'biochemistry-1-2',subject:'Anatomy',bank:'PrepLadder',chapter:'Z',chapterId:'Z',questionNumber:2,question:'757 patients were studied',options:[{text:'Two'}]},
 {id:'biochemistry-1-1',subject:'Biochemistry',bank:'PrepLadder',chapter:'Metabolism',chapterId:'B1',questionNumber:1,question:'A rare enzyme deficit',options:[{text:'Glucose oxidase'}]}
];
for(let i=0;i<35;i++)questions.push({id:'bulk-'+i,subject:'Anatomy',bank:'PrepLadder',chapter:'Muscles',chapterId:'A2',questionNumber:i+1,question:'Muscle action '+i,options:[{text:'Flexion'}]});
questions.push({...questions[0]});
const state={attempts:{'physiology-9-6':[{id:'a',correct:false,at:1}],
 'marrow__PHYS_CH01_Q001':[{id:'b',correct:true,at:2}]},bookmarks:{'marrow__PHYS_CH01_Q001':{addedAt:3}},activeSession:null};
let opened=null,started=null,saved=0,toasts=[],referenceRead=null;const BY_ID={};
const context={state,BY_ID,Math,Date,window:{},document:{querySelector:()=>null},
 nkAllStudyQuestions:()=>questions,nkFsrsActiveAttempts:id=>state.attempts[id]||[],qAttempts:id=>state.attempts[id]||[],
 fmtNum:n=>String(n),esc:value=>String(value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])),
 navIcon:()=>'',shell:value=>value,showToast:message=>toasts.push(message),openBank:()=>{throw new Error('search must not navigate to Topics')},applySubject:(subject,bank)=>opened=[subject,bank],nkBankRecord:()=>true,
 startSession:(ids,mode,title,kind)=>{started={ids,mode,title,kind};state.activeSession={id:'new-session',mode,questionIds:ids,originRoute:'topics'};return true;},
 saveState:()=>{saved++;return true;}};
context.nkUworldEligible=q=>!q.blocked;
context.nkUworldReference=id=>{referenceRead=id;return true;};
vm.createContext(context);vm.runInContext(SOURCE,context);
const run=code=>vm.runInContext(code,context);
assert.equal(run('nkQuestionSearchIndex().length'),41,'duplicate bank IDs must not appear twice');
run("nkQuestionSearchQuery('kidney')");
assert.deepEqual(Array.from(run('nkQuestionSearchMatches().rows'),row=>row.id),['physiology-9-6','marrow__PHYS_CH01_Q001'],'topic text searches both banks');
run("nkQuestionSearchQuery('marrow__PHYS_CH01_Q001')");
assert.deepEqual(Array.from(run('nkQuestionSearchMatches().rows'),row=>row.id),['marrow__PHYS_CH01_Q001'],'exact question ID resolves');
run("nkQuestionSearchQuery('oxidase')");
assert.deepEqual(Array.from(run('nkQuestionSearchMatches().rows'),row=>row.id),['biochemistry-1-1'],'answer-option text is searchable without showing the answer');
run("nkQuestionSearchQuery('757')");
assert.equal(run('nkQuestionSearchMatches().rows')[0].id,'uw_bio_757','a question number finds that question first');
run("nkQuestionSearchQuery('kidney')");run("nkQuestionSearchSetFilter('bank','Marrow')");
assert.deepEqual(Array.from(run('nkQuestionSearchMatches().rows'),row=>row.id),['marrow__PHYS_CH01_Q001'],'bank scope is exact');
run("nkQuestionSearchSetFilter('bank','')");run("nkQuestionSearchSetFilter('status','missed')");
assert.deepEqual(Array.from(run('nkQuestionSearchMatches().rows'),row=>row.id),['physiology-9-6'],'missed filter uses actual attempts');
run("nkQuestionSearchSetFilter('status','bookmarked')");
assert.deepEqual(Array.from(run('nkQuestionSearchMatches().rows'),row=>row.id),['marrow__PHYS_CH01_Q001'],'bookmark filter uses learner state');
run("nkQuestionSearchSetFilter('status','')");run("nkQuestionSearchQuery('')");
assert(run('nkQuestionSearchMatches().idle'),'blank search does not render thousands of questions');
run("nkQuestionSearchQuery('muscle')");
assert.equal(run('nkQuestionSearchMatches().rows.length'),35);
assert.equal((run('nkQuestionSearchResultsMarkup()').match(/nk-question-search-item/g)||[]).length,30,'result list is bounded');
run('nkQuestionSearchMore()');
assert.equal((run('nkQuestionSearchResultsMarkup()').match(/nk-question-search-item/g)||[]).length,35,'Show more reveals the remaining matches');
run('nkQuestionSearchPracticeMatches()');
assert.equal(started.ids.length,20,'batch Practice is bounded to 20 exact matches');
assert.equal(state.activeSession.originRoute,'question-search');
assert(saved>0,'search Practice route is persisted');
state.activeSession=null;run("nkQuestionSearchQuery('physiology-9-6')");
run("nkQuestionSearchOpen('physiology-9-6')");
assert.deepEqual(opened,['Physiology','PrepLadder']);
assert.deepEqual(Array.from(started.ids),['physiology-9-6'],'one result opens the exact question');
const previous=state.activeSession;state.activeSession={id:'exam',mode:'exam',questionIds:['exam-q']};
run("nkQuestionSearchOpen('marrow__PHYS_CH01_Q001')");run('nkQuestionSearchPracticeMatches()');
assert.equal(state.activeSession.id,'exam','search cannot replace an active timed test');
assert.equal(started.ids[0],'physiology-9-6','blocked search does not start Practice');
assert(toasts.some(message=>message.includes('timed test')));
assert(previous.id==='new-session');
// References remain findable without entering scored Practice, and a stale
// bank choice cannot hide a newly selected source collection.
state.activeSession=null;
for(let i=0;i<25;i++)questions.push({id:'uw-'+i,subject:'UWorld · Test collection',bank:'UWorld',chapter:'Block 1',question:'Source question '+i,options:[],blocked:i===0});
run("nkQuestionSearchCache=null;nkQuestionSearchQuery('');nkQuestionSearchSetFilter('bank','Marrow');nkQuestionSearchSetFilter('subject','UWorld · Test collection')");
assert.equal(run('nkQuestionSearchState.bank'),'');
assert.deepEqual(Array.from(run('nkQuestionSearchBanks()')),['UWorld']);
assert.equal(run('nkQuestionSearchMatches().rows.length'),25);
assert(!run('nkQuestionSearchPage()').includes('value="Marrow"'));
run("nkQuestionSearchQuery('uw-0')");
assert(run('nkQuestionSearchResultsMarkup()').includes('Read reference'));
assert(!/Practice (?:first|all|this)/.test(run('nkQuestionSearchResultsMarkup()')));
const savedBefore=saved,openedBefore=opened,startedBefore=started;
run("nkQuestionSearchOpen('uw-0')");
assert.equal(referenceRead,'uw-0');assert.equal(state.activeSession,null);
assert.equal(opened,openedBefore);assert.equal(started,startedBefore);assert.equal(saved,savedBefore);
run("nkQuestionSearchQuery('');nkQuestionSearchPracticeMatches()");
assert.deepEqual(Array.from(started.ids),Array.from({length:20},(_,i)=>'uw-'+(i+1)));
assert.equal(state.activeSession.originRoute,'question-search');
run("nkQuestionSearchSetFilter('bank','UWorld');nkQuestionSearchSetFilter('subject','Physiology')");
assert.equal(run('nkQuestionSearchState.bank'),'');
assert.deepEqual(Array.from(run('nkQuestionSearchBanks()')),['Marrow','PrepLadder']);
run("nkQuestionSearchSetFilter('bank','Marrow');nkQuestionSearchSetFilter('subject','Anatomy')");
assert.equal(run('nkQuestionSearchState.bank'),'Marrow','valid bank selection survives a subject change');
// D24: apostrophes in question IDs are escaped inside onclick JSON argument.
questions.push({id:"weird'id\"x",subject:'Anatomy',bank:'Marrow',chapter:'Bones',question:'Apostrophe ID case',options:[]});
run("nkQuestionSearchCache=null;nkQuestionSearchSetFilter('bank','');nkQuestionSearchSetFilter('subject','');nkQuestionSearchQuery('Apostrophe ID case')");
const weirdMarkup=run('nkQuestionSearchResultsMarkup()');
assert(weirdMarkup.includes('nkQuestionSearchOpen(&quot;weird&#39;id%22x&quot;)')||weirdMarkup.includes('nkQuestionSearchOpen(&quot;weird%27id%22x&quot;)'),'apostrophe ID must use escaped JSON string arg: '+weirdMarkup);
console.log('QUESTION_SEARCH_BEHAVIOR_OK banks=true text=true id=true filters=true paging=true practice=true testGuard=true d24=true');
'''.replace("SOURCE", source, 1)
    subprocess.run(["node", "-e", script], cwd=ROOT, check=True)
    scopes_src = json.dumps((ROOT / "app/src/main/modules/search_scopes.js").read_text(encoding="utf-8"))
    scopes_script = r'''
const assert=require('node:assert/strict'),vm=require('node:vm');
let packCalls=0;
const state={questionNotes:{},activeSession:null};
const entries=[{id:'q1',q:{id:'q1',subject:'Anatomy',bank:'Marrow',detailPack:0}}];
const ctx={state,Map,Set,Array,Object,String,Number,Math,JSON,Promise,
  nkQuestionSearchState:{query:'',subject:'Anatomy',bank:'Marrow',scope:'explanations',status:'',limit:30},
  nkQuestionSearchFold:s=>String(s||'').normalize('NFKD').replace(/[\u0300-\u036f]/g,'').replace(/[\u2018\u2019\u02bc\u2032]/g,"'").replace(/[\u201c\u201d\u2033]/g,'"').replace(/[\u2010-\u2015\u2212]/g,'-').toLowerCase().replace(/\s+/g,' ').trim(),
  nkQuestionSearchIndex:()=>entries,nkQuestionSearchMatches:()=>({rows:[],idle:true}),nkQuestionSearchRow:()=>'',
  nkQuestionSearchResultsMarkup:()=>'',nkQuestionSearchUpdate:()=>{},nkQuestionSearchQuery:()=>{},nkQuestionSearchSetFilter:()=>{},nkQuestionSearchPage:()=>'',
  nkDetailPack:()=>{packCalls++;return Promise.reject(new Error('offline'));},
  esc:v=>String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[c])),
  navIcon:()=>'',fmtNum:String,window:{QB:{}}};
vm.createContext(ctx);vm.runInContext(SCOPES,ctx);
(async()=>{
  // D1: failed pack load must not re-fire in a tight loop on subsequent calls until retried.
  vm.runInContext('nkSearchEnsureExplanations()',ctx);
  await new Promise(r=>setTimeout(r,20));
  assert.equal(packCalls,1);
  assert.equal(vm.runInContext('nkSearchLoad.failed',ctx),1);
  vm.runInContext('nkSearchEnsureExplanations()',ctx);
  await new Promise(r=>setTimeout(r,20));
  assert.equal(packCalls,1,'failed load must stay latched until explicit retry');
  // D25: snippet highlighting maps folded words (diacritics, curly/modifier apostrophes, dashes) back to raw indices.
  const snip=vm.runInContext("nkSearchSnippet('Sjogren\u02bcs na\u00efve \u2013 amp & <tag>',['sjogren','naive','amp'])",ctx);
  assert(snip.includes('<mark>Sjogren</mark>')||snip.includes('<mark>Sjogren\u02bc</mark>'),'should highlight folded word: '+snip);
  assert(snip.includes('<mark>na\u00efve</mark>'),'should preserve diacritics inside mark: '+snip);
  assert(snip.includes('<mark>amp</mark> &amp; &lt;tag&gt;'),'HTML entities must remain escaped: '+snip);
  const apostrophe=vm.runInContext("nkSearchSnippet('Parkinson\u02bcs disease',['parkinson\\'s'])",ctx);
  assert(apostrophe.includes('<mark>Parkinson\u02bcs</mark>'),'U+02BC apostrophe folds to ASCII apostrophe: '+apostrophe);
  console.log('SEARCH_SCOPES_BEHAVIOR_OK d1=true d25=true');
})().catch(e=>{console.error(e);process.exit(1);});
'''.replace("SCOPES", scopes_src, 1)
    subprocess.run(["node", "-e", scopes_script], cwd=ROOT, check=True)
    print("QUESTION_SEARCH_INSTALL_OK")


if __name__ == "__main__":
    main()
