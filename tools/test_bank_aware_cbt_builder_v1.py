#!/usr/bin/env python3
"""Check timed CBT installation and exact bank/topic pool behavior."""

from pathlib import Path
import re
import subprocess
from app_page import app_source


ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "app/src/main/assets/index.html"
CORE = ROOT / "app/src/main/modules/bank_aware_cbt_builder.js"


def main() -> None:
    page = app_source()
    assert page.count(CORE.read_text(encoding="utf-8").strip()) == 1, "CBT builder core ships verbatim once"
    for marker in ("NK_BANK_AWARE_CBT_BUILDER_V1_START", '/* ── nk-bank-aware-cbt-builder-v1 ── */',
                   "    else if(route.page==='test-builder') out=nkCbtBuilderPage();\n"
                   "    else if(route.page==='module-builder') out=studyModuleBuilderPage();"):
        assert page.count(marker) == 1, marker
    qb = page[page.index("  window.QB={"):]
    assert ("nkCbtSetBanks,nkCbtToggleBank,nkCbtSetStep,nkCbtSetTopics,nkCbtSelectVerifiedPyqs,nkCbtToggleGroup,"
            "nkCbtToggleTopic,nkCbtFilterTopics,nkCbtSetCount,nkCbtStart,") in qb[:qb.index("};")]
    for match in re.finditer(r"<script(?![^>]*\bsrc=)[^>]*>", page):
        inline = page[match.end():page.index("</script>", match.end())]
        if inline.strip():
            subprocess.run(["node", "--check"], input=inline, text=True, check=True)

    source = CORE.read_text(encoding="utf-8")
    script = r'''
const assert=require('node:assert/strict'),vm=require('node:vm');
const prep={subject:'Anatomy',bank:'PrepLadder',topics:[{id:'1',title:'Prep first'},{id:'2',title:'Prep second'}],
  questions:[{id:'prep1',chapterId:'1',studyCollections:['pyq']},{id:'prep2',chapterId:'2'}]};
const marrow={subject:'Anatomy',bank:'Marrow',topics:[{id:'1',title:'Marrow first'},{id:'2',title:'Marrow second'}],
  questions:[{id:'marrow1',chapterId:'1'},{id:'marrow2',chapterId:'2'}]};
const phys={subject:'Physiology',bank:'Marrow',topics:[{id:'1',title:'Phys first'}],
  questions:[{id:'phys1',chapterId:'1'}]};
let route='',started=null,saved=0;
const context={BANKS_BY_SUBJECT:{Anatomy:[prep,marrow],Physiology:[phys]},
  nkModuleScopeKey:(s,b)=>JSON.stringify([s,b]),nkModuleTopicKey:(s,t,b)=>JSON.stringify([s,b,String(t)]),
  nkModuleTopics:r=>r.topics,nkModuleTopicHasCollection:()=>false,
  document:{querySelectorAll:()=>[],getElementById:()=>null},
  navigate:p=>{route=p},render:()=>{},resetScrollPosition:()=>{},
  showToast:()=>{},fmtNum:String,esc:String,navIcon:()=>'',nkAppSubjectMeta:()=>({key:'anatomy'}),
  nkAppSubjectIcon:()=>'',nkAppPageHead:()=>'',shell:x=>x,nkTimedResumeCard:where=>'<!--resume:'+where+'-->',
  BY_ID:{},state:{activeSession:null},saveState:()=>{saved++},
  startSession:(ids,mode,title)=>{started={ids,mode,title};context.state.activeSession={mode,questionIds:ids}},
  openTestBuilder:()=>{},openMultiSubjectTestBuilder:()=>{},Math,JSON,Set,Map,Object};
vm.createContext(context);vm.runInContext(SOURCE,context);
const call=code=>vm.runInContext(code,context),ids=()=>Array.from(call('nkCbtPool()'),q=>q.id);
call('openTestBuilder()');assert.equal(route,'test-builder');
assert.deepEqual(ids(),[],'a new test starts with nothing ticked');assert(/nk-cbt-banks-continue"[^>]*disabled/.test(call('nkCbtBuilderPage()')));
call('nkCbtSetBanks(true)');
assert.deepEqual(ids().sort(),['marrow1','marrow2','phys1','prep1','prep2']);
assert(call('nkCbtBuilderPage()').includes('Only verified PYQ topics')===false);
assert(call('nkCbtBuilderPage()').includes('<!--resume:builder-->'),'builder shows the active timed test card');
call('nkCbtSetStep(2)');
assert(call('nkCbtBuilderPage()').includes('1 topics · 1 Q'));
assert(call('nkCbtBuilderPage()').includes('nk-cbt-topic-tools'));
call('nkCbtSelectVerifiedPyqs()');assert.deepEqual(ids(),['prep1']);
assert.equal(call('nkCbtDraft.pyqSelected'),true);
call('nkCbtSelectVerifiedPyqs()');assert.deepEqual(ids(),['prep1','prep2','marrow1','marrow2','phys1'],'second tap restores the selection from before PYQs');
assert.equal(call('nkCbtDraft.pyqSelected'),false);
call('nkCbtSelectVerifiedPyqs()');assert.deepEqual(ids(),['prep1']);
assert.equal(call('nkCbtTitle(nkCbtPool())'),'Previous year questions test');
call('nkCbtToggleTopic(0,1)');assert.deepEqual(ids().sort(),['prep1','prep2']);
assert.equal(call('nkCbtDraft.pyqSelected'),true,'regular topics can be added while PYQ toggle stays on');
call('nkCbtSetTopics(false)');call('nkCbtToggleTopic(1,0)');assert.deepEqual(ids(),['marrow1']);
call('nkCbtSelectVerifiedPyqs()');call('nkCbtToggleTopic(0,1)');assert.deepEqual(ids().sort(),['prep1','prep2']);
call('nkCbtSelectVerifiedPyqs()');assert.deepEqual(ids().sort(),['marrow1','prep2'],'turning PYQ off restores the earlier selection plus manually added topics');
call('nkCbtSelectVerifiedPyqs()');assert.deepEqual(ids(),['prep1'],'turning PYQ on replaces regular selection');
call('nkCbtToggleTopic(0,1)');
assert.equal(call('nkCbtTitle(nkCbtPool())'),'Mixed subjects test');
call('nkCbtSetBanks(false)');assert.deepEqual(ids(),[]);
call('nkCbtToggleBank(1)');assert.deepEqual(ids().sort(),['marrow1','marrow2']);
const beforeNoPyq=JSON.stringify(call('nkCbtDraft.topicKeys'));
call('nkCbtSelectVerifiedPyqs()');assert.equal(JSON.stringify(call('nkCbtDraft.topicKeys')),beforeNoPyq,'empty PYQ selection preserves draft');
assert(call('nkCbtBuilderPage()').includes('no previous-year questions'));
call('nkCbtSetTopics(false)');assert.deepEqual(ids(),[]);
call('nkCbtToggleTopic(1,0)');assert.deepEqual(ids(),['marrow1'],'same chapter ID in another bank stays separate');
call('nkCbtSetStep(2)');
assert(call('nkCbtBuilderPage()').includes('Marrow first'));
call('nkCbtSetCount(10)');call('nkCbtStart()');
assert.deepEqual(Array.from(started.ids),['marrow1']);assert.equal(started.mode,'exam');
assert.equal(started.title,'Anatomy · Marrow test');assert.equal(context.state.activeSession.originRoute,'tests');
assert(context.BY_ID.marrow1);assert(saved>0);
// The cheap pool size agrees with the deduplicated pool, with unique and with shared ids.
call('openTestBuilder()');assert.equal(call('nkCbtPoolSize()'),ids().length);
call('nkCbtToggleTopic(0,1)');assert.equal(call('nkCbtPoolSize()'),ids().length);
const physOnly=context.BANKS_BY_SUBJECT.Physiology;
context.BANKS_BY_SUBJECT.Physiology=[{...phys,questions:[...phys.questions,{id:'prep1',chapterId:'1'}]}];call('nkCbtSetBanks(true)');
assert.equal(ids().length,5,'a question shared by two banks counts once');assert.equal(call('nkCbtPoolSize()'),5);
call('nkCbtToggleTopic(0,0)');assert.equal(call('nkCbtPoolSize()'),ids().length);
context.BANKS_BY_SUBJECT.Physiology=physOnly;call('nkCbtSetBanks(true)');
// Collapsed groups draw no rows; opening one draws its topics.
assert(!call('nkCbtTopicGroupsMarkup()').includes('Prep first'),'several banks start collapsed');
call('nkCbtDraft.openGroups={0:true}');assert(call('nkCbtTopicGroupsMarkup()').includes('Prep first'));
call('nkCbtFilterTopics("marrow second")');assert(call('nkCbtTopicGroupsMarkup()').includes('Marrow second'));
assert(!call('nkCbtTopicGroupsMarkup()').includes('Prep first'),'search draws only matching topics');
call('nkCbtDraft.openGroups={}');call('nkCbtToggleOpen(0)');assert.equal(JSON.stringify(call('nkCbtDraft.openGroups')),'{}','a toggle during a search keeps the open state');
call('nkCbtFilterTopics("Zz no match")');{const page=call('nkCbtTopicsMarkup()');assert(page.includes('value="Zz no match"'),'a full render keeps the search text');assert(page.includes('0 matching topics')&&!/nk-cbt-search-empty[^>]*hidden/.test(page),'a full render keeps the no-match note');}
call('nkCbtFilterTopics("")');
call('openTestBuilder()');context.startSession=()=>false;
call('nkCbtStart()');assert.notEqual(call('nkCbtDraft'),null,'blocked start keeps the builder draft');
console.log('BANK_AWARE_CBT_BEHAVIOR_OK exactBank=true exactTopic=true session=true');
'''.replace("SOURCE", repr(source), 1)
    subprocess.run(["node", "-e", script], cwd=ROOT, check=True)
    print("BANK_AWARE_CBT_INSTALL_OK")


if __name__ == "__main__":
    main()
