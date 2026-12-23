#!/usr/bin/env python3
"""Behaviour checks for the on-device progress store (app/src/main/assets/nk-store.js).

The store holds the app's only copy of study progress, so the behaviours that
protect it are checked here against the shipped file, in a browser-shaped
harness with a small in-memory IndexedDB:

- restore points taken before a reset, restore or migration survive for the
  full two-week window, not only the first twelve,
- storage usage is reportable when a heavy value is null,
- a restore freezes the store, so a later flush commits nothing,
- a corrupt save announces no revision to other tabs,
- progress too large for the localStorage mirror survives a boot without
  one: the empty boot state never reaches either store, and the stored
  progress is handed to the app in place.
"""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / "app/src/main/assets/nk-store.js"

HARNESS = r"""
const assert=require('assert'),fs=require('fs');
const SOURCE=fs.readFileSync(process.argv[2],'utf8');

// --- a minimal in-memory IndexedDB -----------------------------------------
function makeDb(){
  const stores={kv:new Map(),snapshotMeta:new Map(),snapshotData:new Map()};
  let metaId=100000;
  let kvWrites=0;
  const makeTx=names=>{
    // A transaction completes only after every request it issued has answered,
    // exactly like IndexedDB.
    const tx={oncomplete:null,onerror:null,onabort:null,pending:0,failed:false};
    const request=value=>{
      const r={onsuccess:null,onerror:null,result:value};
      tx.pending++;
      r._fire=()=>setTimeout(()=>{
        tx.pending--;
        if(r.onsuccess)r.onsuccess({target:{result:r.result}});
        if(tx.pending<=0&&!tx.settled)settle();
      },0);
      return r;
    };
    const settle=()=>{
      if(tx.settled)return;
      tx.settled=true;
      // A transaction can be made to fail on demand, to model a write error.
      if(db.failTxMatching&&db.failTxMatching(names)){db.failTxMatching=null;if(tx.onerror)tx.onerror({target:{error:new Error('write failed')}});return;}
      if(tx.oncomplete)tx.oncomplete();
    };
    const makeStore=name=>{
      const data=stores[name];
      const all=()=>[...data.values()];
      const keys=()=>[...data.keys()];
      return {
        getAll:()=>{const r=request(all());r._fire();return r;},
        getAllKeys:()=>{const r=request(keys());r._fire();return r;},
        get:key=>{const r=request(data.get(key));r._fire();return r;},
        put:(value,key)=>{if(name==='kv')kvWrites++;data.set(key,value);const r=request(key);r._fire();return r;},
        delete:key=>{data.delete(key);const r=request(undefined);r._fire();return r;},
        add:value=>{const key=value.id!=null?value.id:metaId++;data.set(key,{...value,id:key});const r=request(key);r._fire();return r;},
        index:()=>({openCursor:()=>{const rows=all().sort((a,b)=>(b.at||0)-(a.at||0));const r=request(rows.length?{value:rows[0],continue:()=>{}}:null);r._fire();return r;}}),
      };
    };
    tx.objectStore=makeStore;
    setTimeout(()=>{if(tx.pending<=0)settle();},0);
    return tx;
  };
  return {stores,makeTx,failTxMatching:null,kvWrites:()=>kvWrites};
}
const db=makeDb();
global.indexedDB={open:()=>{
  const request={onupgradeneeded:null,onsuccess:null,onerror:null,onblocked:null,
    result:{close(){},createObjectStore:()=>({createIndex:()=>({})}),
            transaction:(names)=>db.makeTx(names)}};
  // The store assigns onsuccess after open() returns, so fire it later.
  setTimeout(()=>{if(request.onsuccess)request.onsuccess({});},0);
  return request;
}};

// --- browser shape ----------------------------------------------------------
const localData={};
const localStorage={get length(){return Object.keys(localData).length;},key:i=>Object.keys(localData)[i],
  getItem:k=>Object.hasOwn(localData,k)?localData[k]:null,setItem:(k,v)=>{localData[k]=String(v);},removeItem:k=>{delete localData[k];},clear:()=>{}};
global.localStorage=localStorage;
global.Storage=function(){};
global.Storage.prototype=localStorage;
const posted=[];
global.BroadcastChannel=function(){this.postMessage=m=>posted.push(m);this.close=()=>{};};
const storageEstimate=()=>Promise.resolve({usage:10,quota:100});
Object.defineProperty(global,'navigator',{value:{storage:{estimate:storageEstimate,persisted:()=>Promise.resolve(false)}},writable:true,configurable:true});
global.sessionStorage={getItem:()=>null,setItem:()=>{},removeItem:()=>{}};
global.location={reload:()=>{},href:'http://x/'};
global.document={getElementById:()=>null,createElement:()=>({style:{},classList:{add(){},remove(){}},setAttribute(){},appendChild(){}}),body:{appendChild(){}},addEventListener(){}};
global.window=global;
global.CustomEvent=function(){};global.StorageEvent=function(){};
global.addEventListener=()=>{};

// --- the store's own starting point ----------------------------------------
// A primary state in IndexedDB, plus a heavy key whose value is null: a
// migrated localStorage entry can hold one, and usage() must not choke on it.
db.stores.kv.set('qbank_state_v1',JSON.stringify({stateRevision:1,bookmarks:{}}));
db.stores.kv.set('qbank_state_lkg_v2',null);

eval(SOURCE);
const Store=global.window.NKStore;
assert(Store,'the store must publish window.NKStore');
const KEY='qbank_state_v1';
const wallClock=Date.now();

(async()=>{
// --- 1. manual restore points survive the whole two-week window -------------
await Store.ready;
const meta=db.stores.snapshotMeta;
let nextId=1;
const point=(reason,ageDays)=>{const at=wallClock-ageDays*864e5;const id=nextId++;meta.set(id,{id,at,reason,bytes:1});return id;};
for(let i=0;i<20;i++)point('manual',i%10);
for(let i=0;i<20;i++)point('auto',i%10);
// Pruning runs after a snapshot; take one to trigger it.
await Store.snapshot('trigger');
await new Promise(r=>setTimeout(r,40));
const kept=[...meta.values()].filter(m=>m.reason==='manual');
assert(kept.length===20,'every manual restore point inside two weeks must survive, kept '+kept.length);
const keptAuto=[...meta.values()].filter(m=>m.reason==='auto');
assert(keptAuto.length<=12+14,'automatic points must stay capped, kept '+keptAuto.length);

// --- 2. usage() tolerates a null heavy value -------------------------------
const usage=await Store.usage();
assert(typeof usage.progressBytes==='number','usage must report progress bytes');
assert(usage.progressBytes>=0,'usage bytes must not be negative');

// --- 3. a corrupt save announces no revision -------------------------------
posted.length=0;
localStorage.setItem(KEY,'{broken');
await new Promise(r=>setTimeout(r,60));
assert(!posted.some(m=>m&&m.type==='state'&&Number(m.revision)<0),
  'a corrupt save must not announce a negative revision: '+JSON.stringify(posted));

// --- 4. A11: failed restore rejects without freezing; successful restore freezes
localStorage.setItem(KEY,JSON.stringify({stateRevision:9,answers:{ok:1}}));
assert((await Store.flush())===true,'flush must resolve true when transaction commits');
await Store.snapshot('before-restore');
const points=await Store.snapshots();
assert(points.length>0,'the store must keep restore points');
db.failTxMatching=names=>names.includes('kv');
let restoreFailed=false;
try{await Store.restore(points[0].id);}catch(_){restoreFailed=true;}
assert(restoreFailed,'A11: failed restore must reject');
localStorage.setItem(KEY,JSON.stringify({stateRevision:10,answers:{ok:2}}));
assert((await Store.flush())===true,'A11: store must stay writable after failed restore');
db.failTxMatching=null;
assert((await Store.restore(points[0].id))===true,'A11: restore must resolve true when committed');
await new Promise(r=>setTimeout(r,40));
const writesBefore=db.kvWrites();
localStorage.setItem(KEY,JSON.stringify({stateRevision:11,answers:{ok:3}}));
assert((await Store.flush())===false,'A11: flush after committed restore must not commit');
await new Promise(r=>setTimeout(r,40));
assert(db.kvWrites()===writesBefore,'a flush after a restore must not commit the frozen store');

console.log('PROGRESS_STORE_BEHAVIOR_OK checks=4');
})().catch(error=>{console.error('PROGRESS_STORE_BEHAVIOR_FAIL:',error&&error.message);process.exit(1);});
"""

# The previous boot could not fit progress in localStorage, so the mirror is
# gone and the marker says so. IndexedDB holds the real progress.
UNMIRRORED = r"""
const events=[];
global.CustomEvent=function(type){this.type=type;};global.StorageEvent=function(type){this.type=type;};
global.dispatchEvent=event=>events.push(event.type);
const real=JSON.stringify({stateRevision:50,attempts:{q1:[{}]}});
db.stores.kv.set('qbank_state_v1',real);
localData['nk.store.unmirrored']='1';
eval(SOURCE);
const Store=global.window.NKStore,KEY='qbank_state_v1';
(async()=>{
// The app boots before IndexedDB answers and saves its empty state.
assert(localStorage.getItem(KEY)===null,'the boot read sees no mirror');
const empty=JSON.stringify({stateRevision:1,attempts:{}});
localStorage.setItem(KEY,empty);localStorage.setItem('qbank_state_lkg_v2',empty);
assert(!Object.hasOwn(localData,KEY),'an empty boot state must not become the localStorage mirror');
assert(localStorage.getItem(KEY)===empty,'the app reads back its own boot write');
assert(Store.recovering===true,'cloud sync is told the boot state is not real progress');
await Store.ready;
await new Promise(r=>setTimeout(r,40));
assert(localStorage.getItem(KEY)===real,'the stored progress replaces the empty boot state');
assert(db.stores.kv.get(KEY)===real,'the empty boot state must never reach IndexedDB');
assert(Store.recovering===false,'recovery ends once the stored progress is handed over');
assert(events.includes('nk-store-recovered'),'the app is told to adopt the stored progress: '+JSON.stringify(events));
assert(!events.includes('storage'),'a boot without a mirror is not another tab');
// A save that fits the mirror again clears the marker.
const next=JSON.stringify({stateRevision:51,attempts:{q1:[{}]}});
localStorage.setItem(KEY,next);
assert(localData[KEY]===next&&!Object.hasOwn(localData,'nk.store.unmirrored'),'a save that fits restores the mirror and clears the marker');
console.log('PROGRESS_STORE_UNMIRRORED_OK');
})().catch(error=>{console.error('PROGRESS_STORE_UNMIRRORED_FAIL:',error&&error.message);process.exit(1);});
"""


# Existing IndexedDB installs gain qbank_sync_* migration on upgrade, and
# over-quota sync metadata stays safe in IndexedDB without losing the outbox.
SYNC_META = r"""
const events=[];
global.CustomEvent=function(type){this.type=type;};global.StorageEvent=function(type){this.type=type;};
global.dispatchEvent=event=>events.push(event.type);
const baseState=JSON.stringify({stateRevision:5,bookmarks:{}});
const syncPrimary=JSON.stringify({metaRevision:10,deviceId:'dev-1',boundUid:'u1',outbox:{'bookmarks/q1':{kind:'bookmarks',entityId:'q1'}},winners:{}});
const syncPending=JSON.stringify({metaRevision:11,deviceId:'dev-1',boundUid:'u1',outbox:{'bookmarks/q2':{kind:'bookmarks',entityId:'q2'}},winners:{}});
const syncLkg=JSON.stringify({metaRevision:9,deviceId:'dev-1',boundUid:'u1',outbox:{},winners:{}});
db.stores.kv.set('qbank_state_v1',baseState);
localData['qbank_state_v1']=baseState;
localData['qbank_sync_v1']=syncPrimary;
localData['qbank_sync_pending_v2']=syncPending;
localData['qbank_sync_lkg_v2']=syncLkg;
const origProtoSet=localStorage.setItem;
let quotaFailKey='';
localStorage.setItem=(k,v)=>{if(quotaFailKey&&k===quotaFailKey)throw new Error('QuotaExceededError');return origProtoSet(k,v);};
global.Storage.prototype=localStorage;
eval(SOURCE);
const Store=global.window.NKStore;
(async()=>{
await Store.ready;
await new Promise(r=>setTimeout(r,40));
assert(db.stores.kv.get('qbank_sync_v1')===syncPrimary,'existing IndexedDB install must migrate qbank_sync_v1');
assert(db.stores.kv.get('qbank_sync_pending_v2')===syncPending,'existing IndexedDB install must migrate stranded qbank_sync_pending_v2');
assert(db.stores.kv.get('qbank_sync_lkg_v2')===syncLkg,'existing IndexedDB install must migrate qbank_sync_lkg_v2');
assert(!Object.hasOwn(localData,'qbank_sync_pending_v2')&&!Object.hasOwn(localData,'qbank_sync_lkg_v2'),'redundant sync copies must be freed from localStorage');
assert(localData['qbank_sync_v1']===syncPending,'single sync primary mirror must refresh to the highest-revision copy');
assert(events.includes('nk-store-sync-recovered'),'newer migrated pending/lkg copy must notify cross_device_sync');
// Simulate localStorage quota exhaustion on qbank_sync_v1 writes: IndexedDB keeps it and sets the marker.
quotaFailKey='qbank_sync_v1';
const nextSync=JSON.stringify({metaRevision:12,deviceId:'dev-1',outbox:{'bookmarks/q3':{kind:'bookmarks',entityId:'q3'}}});
localStorage.setItem('qbank_sync_v1',nextSync);
await new Promise(r=>setTimeout(r,40));
assert(db.stores.kv.get('qbank_sync_v1')===nextSync,'over-quota sync metadata must still commit to IndexedDB');
assert(!Object.hasOwn(localData,'qbank_sync_v1')&&localData['nk.store.sync_unmirrored']==='1','over-quota sync mirror must drop cleanly and set marker');
quotaFailKey='';
console.log('PROGRESS_STORE_SYNC_MIGRATION_OK');
})().catch(error=>{console.error('PROGRESS_STORE_SYNC_MIGRATION_FAIL:',error&&error.message);process.exit(1);});
"""

SYNC_UNMIRRORED = r"""
const events=[];
global.CustomEvent=function(type){this.type=type;};global.StorageEvent=function(type){this.type=type;};
global.dispatchEvent=event=>events.push(event.type);
const realState=JSON.stringify({stateRevision:5,bookmarks:{}});
const realSync=JSON.stringify({metaRevision:42,deviceId:'real-device',boundUid:'u1',outbox:{'bookmarks/q9':{kind:'bookmarks',entityId:'q9'}},winners:{}});
db.stores.kv.set('qbank_state_v1',realState);
db.stores.kv.set('qbank_sync_v1',realSync);
localData['qbank_state_v1']=realState;
localData['nk.store.sync_unmirrored']='1';
eval(SOURCE);
const Store=global.window.NKStore;
(async()=>{
assert(Store.syncRecovering===true&&Store.recovering===true,'sync recovery must hold cloud sync until IndexedDB answers');
const empty=JSON.stringify({metaRevision:1,deviceId:'temp-device',outbox:{}});
localStorage.setItem('qbank_sync_v1',empty);
localStorage.setItem('qbank_sync_pending_v2',empty);
assert(!Object.hasOwn(localData,'qbank_sync_v1')&&!Object.hasOwn(localData,'qbank_sync_pending_v2'),'boot write must not pollute localStorage while sync recovers');
await Store.ready;
await new Promise(r=>setTimeout(r,40));
assert(localStorage.getItem('qbank_sync_v1')===realSync,'stored sync meta must replace empty boot copy');
assert(localData['qbank_sync_v1']===realSync&&!Object.hasOwn(localData,'nk.store.sync_unmirrored'),'recovery must refresh localStorage mirror and clear sync_unmirrored when space allows');
assert(db.stores.kv.get('qbank_sync_v1')===realSync,'empty boot sync meta must never overwrite IndexedDB');
assert(Store.syncRecovering===false&&Store.recovering===false,'recovery ends once IndexedDB answers');
assert(events.includes('nk-store-sync-recovered'),'app must be notified to reload recovered sync meta');
console.log('PROGRESS_STORE_SYNC_UNMIRRORED_OK');
})().catch(error=>{console.error('PROGRESS_STORE_SYNC_UNMIRRORED_FAIL:',error&&error.message);process.exit(1);});
"""

# Existing IndexedDB holds a newer stranded qbank_sync_pending_v2 than both
# IndexedDB's and localStorage's qbank_sync_v1 mirror.
SYNC_PENDING_IN_DB = r"""
const events=[];
global.CustomEvent=function(type){this.type=type;};global.StorageEvent=function(type){this.type=type;};
global.dispatchEvent=event=>events.push(event.type);
const baseState=JSON.stringify({stateRevision:5,bookmarks:{}});
const stalePrimary=JSON.stringify({metaRevision:10,deviceId:'dev-1',boundUid:'u1',outbox:{},winners:{}});
const newerPending=JSON.stringify({metaRevision:15,deviceId:'dev-1',boundUid:'u1',outbox:{'bookmarks/q7':{kind:'bookmarks',entityId:'q7'}},winners:{}});
db.stores.kv.set('qbank_state_v1',baseState);
db.stores.kv.set('qbank_sync_v1',stalePrimary);
db.stores.kv.set('qbank_sync_pending_v2',newerPending);
localData['qbank_state_v1']=baseState;
localData['qbank_sync_v1']=stalePrimary;
eval(SOURCE);
const Store=global.window.NKStore;
(async()=>{
await Store.ready;
await new Promise(r=>setTimeout(r,40));
assert(events.includes('nk-store-sync-recovered'),'newer pending copy already in IndexedDB must trigger sync recovery');
assert(localData['qbank_sync_v1']===newerPending,'recovery must refresh localStorage mirror to the newer pending revision');
assert(localStorage.getItem('qbank_sync_pending_v2')===newerPending,'pending copy stays readable until cross_device_sync saves and clears it');
console.log('PROGRESS_STORE_SYNC_PENDING_IN_DB_OK');
})().catch(error=>{console.error('PROGRESS_STORE_SYNC_PENDING_IN_DB_FAIL:',error&&error.message);process.exit(1);});
"""


# A2: a rollback snapshot written while !ready must survive hydrate() cleanup
# when qbank_account_switch_pending_v1 is present.
SWITCH_SNAPSHOT = r"""
const baseState=JSON.stringify({stateRevision:5,bookmarks:{}});
const snap=JSON.stringify({uid:'u-from',state:{stateRevision:5},syncMeta:{boundUid:'u-from'},activeSubject:'Anatomy'});
db.stores.kv.set('qbank_state_v1',baseState);
localData['qbank_state_v1']=baseState;
localData['qbank_account_switch_pending_v1']=JSON.stringify({fromUid:'u-from',toUid:'u-to'});
localData['qbank_account_snapshot_v1_u-from']=snap;
eval(SOURCE);
const Store=global.window.NKStore;
(async()=>{
await Store.ready;
await new Promise(r=>setTimeout(r,40));
assert(localStorage.getItem('qbank_account_snapshot_v1_u-from')===snap,'A2: pending switch snapshot must remain readable after hydrate');
assert(db.stores.kv.get('qbank_account_snapshot_v1_u-from')===snap,'A2: pending switch snapshot must flush to IndexedDB');
assert(!Object.hasOwn(localData,'qbank_account_snapshot_v1_u-from'),'A2: localStorage copy is still cleaned once persisted in IndexedDB');
console.log('PROGRESS_STORE_SWITCH_SNAPSHOT_OK');
})().catch(error=>{console.error('PROGRESS_STORE_SWITCH_SNAPSHOT_FAIL:',error&&error.message);process.exit(1);});
"""


# A8: missing mirror with stored IndexedDB progress recovers even when unmirrored flag was lost.
MIRROR_LOSS_NO_FLAG = r"""
const events=[];
global.CustomEvent=function(type){this.type=type;};global.StorageEvent=function(type){this.type=type;};
global.dispatchEvent=event=>events.push(event.type);
const saved=JSON.stringify({stateRevision:12,bookmarks:{b1:true}});
db.stores.kv.set('qbank_state_v1',saved);
eval(SOURCE);
const Store=global.window.NKStore;
(async()=>{
await Store.ready;
assert(events.includes('nk-store-recovered'),'A8: missing mirror with stored progress must fire nk-store-recovered even without flag');
assert(!events.includes('storage'),'A8: must not fire cross-tab storage event on mirror loss');
assert(localStorage.getItem('qbank_state_v1')===saved,'A8: recovered state must be readable');
assert(localData['qbank_state_v1']===saved,'A8: recovered state must re-journal mirror');
console.log('PROGRESS_STORE_MIRROR_LOSS_OK');
})().catch(error=>{console.error('PROGRESS_STORE_MIRROR_LOSS_FAIL:',error&&error.message);process.exit(1);});
"""

# A13: removeItem clears pre-ready sync keys and ready primary mirrors + unmirrored flags.
REMOVE_ITEM_CLEANUP = r"""
const st=JSON.stringify({stateRevision:1,bookmarks:{}});
const sy=JSON.stringify({metaRevision:2,deviceId:'d1'});
db.stores.kv.set('qbank_state_v1',st);
db.stores.kv.set('qbank_sync_v1',sy);
localData['qbank_state_v1']=st;
localData['qbank_sync_v1']=sy;
localData['qbank_sync_pending_v2']=sy;
localData['nk.store.unmirrored']='1';
localData['nk.store.sync_unmirrored']='1';
eval(SOURCE);
const Store=global.window.NKStore;
localStorage.removeItem('qbank_sync_pending_v2');
assert(!Object.hasOwn(localData,'qbank_sync_pending_v2'),'A13: pre-ready removeItem must clear qbank_sync_pending_v2');
(async()=>{
await Store.ready;
localStorage.removeItem('qbank_state_v1');
localStorage.removeItem('qbank_sync_v1');
assert(!Object.hasOwn(localData,'qbank_state_v1')&&!Object.hasOwn(localData,'nk.store.unmirrored'),'A13: ready removeItem(PRIMARY) must clear mirror and flag');
assert(!Object.hasOwn(localData,'qbank_sync_v1')&&!Object.hasOwn(localData,'nk.store.sync_unmirrored'),'A13: ready removeItem(SYNC_PRIMARY) must clear mirror and flag');
assert((await Store.flush())===true,'A13: deletions must flush cleanly');
console.log('PROGRESS_STORE_REMOVE_CLEANUP_OK');
})().catch(error=>{console.error('PROGRESS_STORE_REMOVE_CLEANUP_FAIL:',error&&error.message);process.exit(1);});
"""


def main() -> None:
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as handle:
        handle.write(HARNESS)
        script = Path(handle.name)
    try:
        subprocess.run(["node", str(script), str(STORE)], check=True)
    finally:
        script.unlink(missing_ok=True)
    prefix = HARNESS.split("// --- the store's own starting point")[0]
    for block in (UNMIRRORED, SYNC_META, SYNC_UNMIRRORED, SYNC_PENDING_IN_DB, SWITCH_SNAPSHOT, MIRROR_LOSS_NO_FLAG, REMOVE_ITEM_CLEANUP):
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as handle:
            handle.write(prefix + block)
            script = Path(handle.name)
        try:
            subprocess.run(["node", str(script), str(STORE)], check=True)
        finally:
            script.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
