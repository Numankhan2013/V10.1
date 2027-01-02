#!/usr/bin/env python3
"""Years of answers: what a save writes, what is kept, and what a sync reads.

The shortcuts that keep a large history fast must give exactly the result of the
long way round: the saved text, the active answers, the rollback copy and the
progress after an interrupted download.
"""
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MODULES = ROOT / "app/src/main/modules"


def read(name: str) -> str:
    return (MODULES / name).read_text(encoding="utf-8")


def function(text: str, name: str) -> str:
    start = text.index(f"  function {name}(")
    return text[start:text.index("\n  }\n", start) + 5]


PRELUDE = r"""
const assert=require('node:assert/strict');
const storage={};const localStorage={getItem:k=>k in storage?storage[k]:null,setItem:(k,v)=>{storage[k]=String(v);},removeItem:k=>delete storage[k]};
const window={NK_QBANK_FIREBASE_CONFIG:{apiKey:'k',projectId:'p'},addEventListener(){}};const navigator={onLine:true},location={hostname:'x'};
const document={querySelector:()=>null,getElementById:()=>null,addEventListener(){},body:{appendChild(){}},createElement:()=>({setAttribute(){},querySelector:()=>({})})};
const LS_KEY='qbank_state_v1',SUBJECT_BY_NAME={Anatomy:{}};let activeSubject='Anatomy',saves=0,replayed=[];
function defaultState(){return {attempts:{},bookmarks:{},reviews:{},tests:[],studyModules:[],activeSession:null};}
function render(){} function showToast(){} function fmtDate(v){return String(v);} function esc(v){return String(v);} function applySubject(v){activeSubject=v;} function nkStateChanged(){}
const NK_FSRS_VERSION='fsrs6';function nkFsrsReplay(id){replayed.push(id);state.reviews[id]={due:state.attempts[id].length};}
function saveState(){saves++;const ok=nkDurablePersist(state);if(ok)nkScheduleCloudSync();return ok;}
function nkAbIds(){return new Set((state.abandonedSessions||[]).map(e=>e.sessionId));}
let state=defaultState();
"""

CASES = r"""
const DAY=86400000,now=Date.now();let seed=7;const rnd=n=>{seed=(seed*48271)%2147483647;return Math.floor(seed/2147483647*n);};
const answer=(id,at,more={})=>({id,sessionId:'s'+rnd(5),selected:1,correct:rnd(2)===1,at,reviewedAt:at,source:'practice',rating:3,...more});
const same=(a,b,m)=>assert.deepEqual(JSON.parse(JSON.stringify(a)),JSON.parse(JSON.stringify(b)),m);

// 1. Saved text is the state, whatever was reused from the save before.
state=defaultState();let n=0;
for(let step=0;step<400;step++){
  const id='anatomy-1-'+rnd(40),list=state.attempts[id]??=[];
  const kind=rnd(8);
  if(kind<5)list.push(answer('a'+(++n),now+n));
  else if(kind===5&&list.length){const undo={id:'u'+(++n),isUndo:true,undoOf:list[0].id,at:now+n};list.push(undo);assert(saveState());undo.sessionId='late';}
  else if(kind===6&&list.length)state.attempts[id]=list.filter((_,i)=>i!==0);
  else if(kind===7){const copy=nkStateClone(state);list.push(answer('gone'+n,now));state.reviews[id]={due:-1};state=copy;}
  state.reviews[id]={due:now+rnd(1e6),note:'"stateRevision":5'};
  if(rnd(6)===0)delete state.reviews['anatomy-1-'+rnd(40)];
  assert(saveState());const stored=JSON.parse(storage[LS_KEY]);
  same(stored.attempts,state.attempts,'every answer is in the saved text');same(stored.reviews,state.reviews,'every card is in the saved text');
  assert.equal(stored.stateRevision,step===0?state.stateRevision:state.stateRevision);assert.equal(storage[NK_STATE_LKG_KEY],storage[LS_KEY]);
  assert(!Object.values(state.attempts).flat().some(a=>String(a.id).startsWith('gone')),'a rolled back answer is gone');
}
const revision=state.stateRevision,text=storage[LS_KEY];assert(saveState());assert.equal(storage[LS_KEY],text,'a save with no change writes nothing');assert.equal(state.stateRevision,revision);
state=nkDurableLoadState();assert(saveState());assert.equal(storage[LS_KEY],text,'nor does opening the app');

// 2. Older answers lose their card copies, nothing else, and only the old due date is kept.
const card={schemaVersion:2,due:123,nextReviewAt:123,stability:4,difficulty:5};
storage[LS_KEY]=JSON.stringify({...defaultState(),stateSchemaVersion:2,stateRevision:900,attempts:{q1:[answer('old',5,{schedulerPreferences:{dailyCap:150},schedulerBefore:card,schedulerAfter:card})]}});
delete storage[NK_STATE_LKG_KEY];state=nkDurableLoadState();const old=state.attempts.q1[0];
assert.deepEqual(old.schedulerBefore,{due:123});assert(!('schedulerAfter' in old));assert.equal(old.schedulerPreferences.dailyCap,150);assert.equal(old.reviewedAt,5);

// 3. Active answers: the quick way and the full way agree.
const reference=qid=>{const list=state.attempts[qid]||[],events=[...list,...(state.fsrsRatingRevisions?.[qid]||[])],undone=new Set(events.filter(a=>a.isUndo).map(a=>a.undoOf));
  return list.filter(a=>!a.isUndo&&!undone.has(a.id)).sort((a,b)=>a.reviewedAt-b.reviewedAt||a.id.localeCompare(b.id)).map(a=>a.id);};
state=defaultState();
for(let i=0;i<300;i++){const id='q'+i,list=state.attempts[id]=[];for(let k=rnd(5);k>0;k--)list.push(answer('x'+i+'_'+k,now-rnd(4)*1000));if(list.length&&rnd(4)===0)list.push({id:'un'+i,isUndo:true,undoOf:list[0].id,at:now});
  const before=JSON.stringify(list),got=nkFsrsActiveAttempts(id);assert.deepEqual(got.map(a=>a.id),reference(id));got.pop();assert.equal(JSON.stringify(list),before,'the stored list is never handed out');}

// 4. A finished session keeps its marker for good and its details for a month.
const session=(id,age,lifecycle='completed')=>({version:1,sessionId:id,sessionQuestionIds:['q1','q2'],context:{title:'T'},position:{index:1,currentQuestionId:'q2'},answers:{q1:1},submitted:{q1:true},questionTimes:{q1:9},pendingFsrsRatings:{},questionUpdates:{q1:{revision:1}},lifecycle,createdAt:now-age-5,updatedAt:now-age,terminalAt:lifecycle==='completed'?now-age:null});
state={...defaultState(),normalPracticeCheckpoints:[session('recent',5*DAY),session('ancient',60*DAY),session('waiting',60*DAY,'paused')]};
assert(saveState());const byId=id=>state.normalPracticeCheckpoints.find(c=>c.sessionId===id);
assert.equal(byId('recent').answers.q1,1);assert.equal(byId('waiting').answers.q1,1,'a paused session is never cut, however old');
assert.deepEqual([byId('ancient').answers,byId('ancient').lifecycle,byId('ancient').sessionQuestionIds],[{},'completed',['q1','q2']]);
assert.equal(nkNormalizeCheckpoint(byId('ancient')),byId('ancient'),'a closed marker is not built again on every save');
nkMergePracticeCheckpoint(session('ancient',61*DAY,'paused'));assert.equal(byId('ancient').lifecycle,'completed','an old paused copy cannot reopen it');
nkMergePracticeCheckpoint(session('ancient',60*DAY));assert.equal(state.normalPracticeCheckpoints.length,3);assert(!state.normalPracticeConflict);

// 5. Practice sets never push mocks out of the history.
const tests=[...Array.from({length:150},(_,i)=>({id:'m'+i,kind:'exam',createdAt:i})),...Array.from({length:250},(_,i)=>({id:'p'+i,kind:'practice',createdAt:1000+i}))];
const kept=nkKeepTests(tests);assert.equal(kept.length,250);assert.equal(kept.filter(t=>t.kind!=='practice').length,150);assert.equal(kept.at(-1).id,'p249');assert(!kept.some(t=>t.id==='p149'));
assert.equal(nkTrimSyncedList(tests,t=>t.createdAt,nkKeepTests).length,250);assert.equal(nkTrimSyncedList(tests,t=>t.createdAt).length,100);

// 6. Sync. A small cloud that pages like Firestore and can run out of reads.
const cloud=new Map();let reads=0,allowance=Infinity;
const put=(kind,id,payload,at,device='phone')=>cloud.set(`${kind}/${device}--${id}`,nkFirestoreDocument({kind,entityId:id,ownerDevice:device,updatedAt:at,deleted:false,payload:JSON.stringify(payload),schemaVersion:1},`projects/p/databases/(default)/documents/users/u/${kind}/${device}--${id}`));
const order=doc=>[Number(doc.fields.updatedAt.integerValue),doc.name];const after=(a,b)=>a[0]-b[0]||(a[1]<b[1]?-1:a[1]>b[1]?1:0);
globalThis.fetch=async(url,options={})=>{
  const ok=body=>({ok:true,status:200,text:async()=>JSON.stringify(body)}),bad=(status,message)=>({ok:false,status,text:async()=>JSON.stringify({error:{message}})});
  if(url.includes(':runQuery')){
    const q=JSON.parse(options.body).structuredQuery,kind=q.from[0].collectionId,since=Number(q.where?.fieldFilter.value.integerValue||0);
    assert.deepEqual(q.orderBy.map(o=>o.field.fieldPath),['updatedAt','__name__']);assert(q.limit>0);
    let rows=[...cloud].filter(([path,doc])=>path.startsWith(kind+'/')&&order(doc)[0]>=since).map(([,doc])=>doc).sort((a,b)=>after(order(a),order(b)));
    if(q.startAt){const at=[Number(q.startAt.values[0].integerValue),q.startAt.values[1].referenceValue];rows=rows.filter(doc=>after(order(doc),at)>0);}
    rows=rows.slice(0,q.limit);if(reads+rows.length>allowance)return bad(429,'Quota exceeded');reads+=Math.max(1,rows.length);return ok(rows.map(document=>({document})));
  }
  const path=decodeURIComponent(decodeURIComponent(url.split('/users/u/')[1]));
  if(options.method==='PATCH'){cloud.set(path,{...JSON.parse(options.body),name:`projects/p/databases/(default)/documents/users/u/${path}`});return ok({});}
  return bad(404,'NOT_FOUND');
};
const fresh=()=>{state=defaultState();storage[LS_KEY]=JSON.stringify(state);delete storage[NK_STATE_LKG_KEY];nkSyncMeta=nkNormalizeSyncMeta({deviceId:'ipad',boundUid:'u',needsInitialPull:true});nkAuth={uid:'u',idToken:'x.e30.y',refreshToken:'r',expiresAt:now+DAY*400};reads=0;replayed=[];saves=0;};
const total=()=>Object.values(state.attempts).reduce((sum,list)=>sum+list.length,0);
(async()=>{
  for(let i=0;i<9000;i++)put('attempts','a'+i,{qid:'q'+i%3000,attempt:answer('a'+i,now-(9000-i)*60000)},now-20*DAY+Math.floor(i/3));// three share each time, so a page ends between two of them
  for(let i=0;i<2500;i++)put('bookmarks','q'+i,{qid:'q'+i,active:true},now-20*DAY+i);
  put('tests','t1',{id:'t1',questionIds:['q1'],createdAt:5},now-20*DAY);
  fresh();allowance=5000;
  assert.equal(await nkCloudSync(true),false,'the day runs out of reads part way');
  assert.equal(total(),4000,'what was downloaded is kept');assert.equal(JSON.parse(storage[LS_KEY]).attempts.q1.length,2);assert.equal(Object.keys(state.reviews).length,3000,'with its review cards');
  assert(JSON.parse(storage[NK_SYNC_META_KEY]).pullResume.after,'and the place is saved');assert.equal(nkSyncMeta.needsInitialPull,true);
  const reopen=()=>{state=nkDurableLoadState();nkSyncMeta=nkLoadSyncMeta();reads=0;};
  reopen();allowance=7100;assert.equal(await nkCloudSync(true),false);assert.equal(total(),9000,'the next day goes on');assert.equal(Object.keys(state.bookmarks).length,2000);
  reopen();allowance=Infinity;const done=await nkCloudSync(true);assert(done,nkSyncMeta.lastError);
  assert(reads<600,`the third finishes without starting again (${reads} reads)`);assert.equal(Object.keys(state.bookmarks).length,2500);assert.equal(state.tests.length,1);assert(!nkSyncMeta.pullResume);
  assert.equal(new Set(Object.values(state.attempts).flat().map(a=>a.id)).size,9000);assert.equal(done.pushed,1,'only the preferences go back up: nothing downloaded is uploaded again');
  assert(!Object.keys(nkSyncMeta.winners).some(k=>k.startsWith('attempts/')),'no second record per answer');

  // Recent pulls: nothing new costs nothing; one new answer rebuilds one card.
  const view=JSON.stringify(state.reviews);replayed=[];reads=0;nkCloudAutoAt=0;await nkCloudSync(false,true);assert(reads<40);assert.equal(nkCloudMergeChanged,false);assert.equal(replayed.length,0);assert.equal(JSON.stringify(state.reviews),view);
  put('attempts','new1',{qid:'q7',attempt:answer('new1',now)},now);await nkCloudSync(false,true);assert.deepEqual(replayed,['q7']);assert.equal(nkCloudMergeChanged,true);assert.equal(total(),9001);
  // Another device leaves a session: its answers come out of their cards.
  const left=state.attempts.q8[0].sessionId,held=Object.keys(state.attempts).filter(id=>state.attempts[id].some(a=>a.sessionId===left));
  globalThis.nkAbMergeEntry=p=>{(state.abandonedSessions??=[]).push(p);return true;};replayed=[];put('abandoned',left,{sessionId:left},now);await nkCloudSync(false,true);assert.deepEqual([...replayed].sort(),held.sort());

  // How often everything is read follows the size of the history.
  const size=k=>{nkSyncMeta.localHashes=Object.fromEntries(Array.from({length:k},(_,i)=>['attempts/z'+i,'h']));},ago=d=>{nkSyncMeta.fullPullAt=Date.now()-d*DAY;nkSyncMeta.lastPullAt=Date.now()-1000;};
  const full=(initial,silent)=>nkPullSince(initial,silent)===0;
  size(1000);ago(.9);assert(!full(false,true));assert(full(false,false),'Sync now reads everything while that is cheap');ago(1.1);assert(full(false,true));
  size(20000);ago(9);assert(!full(false,true));assert(full(false,false));ago(1);assert(!full(false,false));assert(nkPullSince(false,false)<=Date.now()-3*DAY,'and otherwise the last three days');ago(11);assert(full(false,true));
  size(90000);ago(29);assert(!full(true,true));ago(31);assert(full(true,true),'never rarer than monthly');
  nkSyncMeta.needsInitialPull=true;ago(0);assert(full(false,true));

  // An answer is uploaded once; an undo that gains its session goes up again.
  fresh();nkSyncMeta.needsInitialPull=false;const undo={id:'u1',isUndo:true,undoOf:'b1',at:now};state.attempts={q1:[answer('b1',now),undo]};nkCaptureCloudChanges();
  assert('attempts/b1' in nkSyncMeta.outbox&&'attempts/u1' in nkSyncMeta.outbox);nkSyncMeta.outbox={};nkCaptureCloudChanges();assert(!Object.keys(nkSyncMeta.outbox).length,'nothing is uploaded twice');
  undo.sessionId='s';nkCaptureCloudChanges();assert.deepEqual(Object.keys(nkSyncMeta.outbox),['attempts/u1']);
  nkSyncMeta=nkNormalizeSyncMeta({deviceId:'d',winners:{'attempts/b1':{updatedAt:5},'notes/q1':{updatedAt:6}}});assert.deepEqual(Object.keys(nkSyncMeta.winners),['notes/q1']);
  console.log('LONG_HISTORY_OK');
})().catch(error=>{console.error(error);process.exit(1);});
"""


def main() -> None:
    fsrs = function(read("fsrs_scheduler.js"), "nkFsrsActiveAttempts")
    script = PRELUDE + read("durable_persistence.js") + "\n" + fsrs + "\n" + read("cross_device_sync.js") + "\n" + CASES
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "long-history.js"
        path.write_text(script, encoding="utf-8")
        subprocess.run(["node", str(path)], check=True)
    store = (ROOT / "app/src/main/assets/nk-store.js").read_text(encoding="utf-8")
    assert "delete meta.pullResume" in store, "a restore point must not continue a download that started after it"
    page = (ROOT / "app/src/main/assets/index.html").read_text(encoding="utf-8")
    for text in (page, *(path.read_text(encoding="utf-8") for path in MODULES.glob("*.js"))):
        assert not re.search(r"state\.tests\.slice\(-100\)", text), "every list of results goes through nkKeepTests"


if __name__ == "__main__":
    main()
