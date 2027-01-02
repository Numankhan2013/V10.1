/* NK_CROSS_DEVICE_SYNC_V1_START
 * Inserted into the canonical app IIFE. Dependencies are existing QBank globals:
 * state, saveState, render, showToast, activeSubject, applySubject, fmtDate, esc.
 */
  const NK_SYNC_META_KEY='qbank_sync_v1';
  const NK_SYNC_META_LKG_KEY='qbank_sync_lkg_v2';
  const NK_SYNC_META_PENDING_KEY='qbank_sync_pending_v2';
  const NK_AUTH_KEY='qbank_firebase_auth_v1';
  const NK_PRE_CLOUD_BACKUP='qbank_state_pre_cloud_v1';
  const NK_RESET_PENDING_KEY='qbank_account_reset_pending_v1';
  const NK_ACCOUNT_SNAPSHOT_PREFIX='qbank_account_snapshot_v1_';
  const NK_ACCOUNT_SWITCH_PENDING_KEY='qbank_account_switch_pending_v1';
  const NK_SYNC_KINDS=['attempts','bookmarks','notes','noteBlocks','tests','modules','savedMocks','practiceSessions','sessions','preferences','highlights'];
  let nkCloudApplying=false,nkCloudRevision=0,nkCloudMergeChanged=false;
  let nkCloudBusy=false,nkCloudReady=false,nkCloudResetting=false,nkCloudTimer=null,nkCloudInterval=null,nkResolvedProjectId='';
  let nkAuthView='signin',nkPendingCreateEmail='',nkSignInEmail='';
  // Voice clips in notes travel as their own kind (question_notes.js); older versions never read it.
  NK_SYNC_KINDS.push('noteVoice');
  // "Not studied yet" flags (not_studied_flags.js): one document per question per device, newest edit wins.
  NK_SYNC_KINDS.push('notStudied');
  // Abandoned sessions (session_abandon.js): one document per session, never deleted, so every device drops its answers.
  NK_SYNC_KINDS.push('abandoned');
  // Scheduled mocks (scheduled_mocks.js): one document per booking per device; bookings and outcome stamps only ever add up.
  NK_SYNC_KINDS.push('scheduledMocks');

  function nkJson(value,fallback){try{return JSON.parse(value);}catch(_){return fallback;}}
  function nkStable(value){
    if(Array.isArray(value))return '['+value.map(nkStable).join(',')+']';
    if(value&&typeof value==='object')return '{'+Object.keys(value).sort().map(k=>JSON.stringify(k)+':'+nkStable(value[k])).join(',')+'}';
    return JSON.stringify(value);
  }
  function nkHash(value){let h=2166136261,s=nkStable(value);for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619);}return (h>>>0).toString(36);}
  let nkSyncNeedsBootSave=false;
  function nkCompactWinner(envelope){
    if(!envelope||typeof envelope!=='object')return null;
    const deleted=Boolean(envelope.deleted);
    const sig=typeof envelope.sig==='string'?envelope.sig:nkHash({deleted,payload:String(envelope.payload||'')});
    return {ownerDevice:String(envelope.ownerDevice||''),updatedAt:Number(envelope.updatedAt||0),deleted,sig};
  }
  function nkWinnerMatches(winner,remote){
    if(winner===remote)return true;
    if(!winner||!remote)return false;
    const wDel=Boolean(winner.deleted),rDel=Boolean(remote.deleted);
    const wSig=typeof winner.sig==='string'?winner.sig:nkHash({deleted:wDel,payload:String(winner.payload||'')});
    const rSig=typeof remote.sig==='string'?remote.sig:nkHash({deleted:rDel,payload:String(remote.payload||'')});
    return Number(winner.updatedAt||0)===Number(remote.updatedAt||0)&&String(winner.ownerDevice||'')===String(remote.ownerDevice||'')&&wDel===rDel&&wSig===rSig;
  }
  function nkCompactWinners(winners){
    const out={};let compacted=false;
    Object.entries(winners&&typeof winners==='object'&&!Array.isArray(winners)?winners:{}).forEach(([key,value])=>{
      if(!value||typeof value!=='object')return;
      // Answers never change, so no version of one can win over another: keeping a record each only grew this file.
      if(key.startsWith('attempts/')){compacted=true;return;}
      if(value.payload!==undefined||value.kind!==undefined||value.entityId!==undefined||value.schemaVersion!==undefined)compacted=true;
      out[key]=nkCompactWinner(value);
    });
    return {winners:out,compacted};
  }
  function nkNormalizeSyncMeta(value){
    value=value&&typeof value==='object'&&!Array.isArray(value)?value:{};
    if(!value.deviceId){value.deviceId=`device_${Date.now().toString(36)}_${Math.random().toString(36).slice(2,10)}`;nkSyncNeedsBootSave=true;}
    value.outbox=value.outbox&&typeof value.outbox==='object'?value.outbox:{};
    value.localHashes=value.localHashes&&typeof value.localHashes==='object'?value.localHashes:{};
    value.known=value.known&&typeof value.known==='object'?value.known:{};
    const compact=nkCompactWinners(value.winners);if(compact.compacted)nkSyncNeedsBootSave=true;value.winners=compact.winners;
    value.cursors=value.cursors&&typeof value.cursors==='object'?value.cursors:{};
    return value;
  }
  // A synced active session replaces local state, so reject anything that is not a well-formed session.
  function nkSyncSessionShapeOk(p){
    return !!p&&typeof p==='object'&&!Array.isArray(p)&&p.id!=null&&Array.isArray(p.questionIds)&&p.questionIds.length>0&&p.questionIds.every(id=>typeof id==='string'||typeof id==='number')&&(p.answers==null||typeof p.answers==='object')&&(p.mode==null||typeof p.mode==='string');
  }
  function nkLoadSyncMeta(){
    nkSyncNeedsBootSave=false;
    const candidates=[NK_SYNC_META_KEY,NK_SYNC_META_PENDING_KEY,NK_SYNC_META_LKG_KEY].map(key=>nkJson(localStorage.getItem(key),null)).filter(value=>value&&typeof value==='object').sort((a,b)=>Number(b.metaRevision||0)-Number(a.metaRevision||0));
    return nkNormalizeSyncMeta(candidates[0]||{});
  }
  let nkSyncMeta=nkLoadSyncMeta();
  function nkSaveSyncMeta(){
    let wrotePrimary=false,raw='';
    try{
      nkSyncMeta.metaRevision=Math.max(0,Number(nkSyncMeta.metaRevision||0))+1;
      raw=JSON.stringify(nkSyncMeta);
      localStorage.setItem(NK_SYNC_META_PENDING_KEY,raw);
      localStorage.setItem(NK_SYNC_META_KEY,raw);wrotePrimary=true;
      try{localStorage.setItem(NK_SYNC_META_LKG_KEY,raw);}catch(_){}
      try{localStorage.removeItem(NK_SYNC_META_PENDING_KEY);}catch(_){}
      return true;
    }catch(error){
      try{localStorage.removeItem(NK_SYNC_META_PENDING_KEY);}catch(_){}
      if(wrotePrimary)return true;
      if(raw){
        // On a tight localStorage-only fallback (no IndexedDB), drop the extra
        // backup copy and write the single primary record before reporting failure.
        try{localStorage.removeItem(NK_SYNC_META_LKG_KEY);localStorage.setItem(NK_SYNC_META_KEY,raw);return true;}catch(retryError){error=retryError;}
      }
      if(typeof nkStorageError==='function')nkStorageError('Cloud changes are queued in memory but their outbox could not be saved',error);
      return false;
    }
  }
  if(nkSyncNeedsBootSave&&!window.NKStore?.syncRecovering)nkSaveSyncMeta();
  let nkAuthEpoch=0;
  try{window.addEventListener?.('nk-store-sync-recovered',()=>{
    const prior=nkSyncMeta;
    const recovered=nkLoadSyncMeta();
    let mergedOutbox=false;
    if(!recovered.deviceId&&prior?.deviceId)recovered.deviceId=prior.deviceId;
    if(!recovered.boundUid&&prior?.boundUid)recovered.boundUid=prior.boundUid;
    Object.entries(prior?.outbox&&typeof prior.outbox==='object'?prior.outbox:{}).forEach(([key,env])=>{
      if(!env||typeof env!=='object')return;
      if(env.ownerDevice&&env.ownerDevice!==recovered.deviceId&&env.ownerDevice!==prior?.deviceId)return;
      const existing=recovered.outbox[key],winner=recovered.winners[key];
      const envAt=Number(env.updatedAt||0);
      if((!existing||envAt>Number(existing.updatedAt||0))&&(!winner||envAt>Number(winner.updatedAt||0))){
        recovered.outbox[key]=recovered.deviceId&&env.ownerDevice!==recovered.deviceId?{...env,ownerDevice:recovered.deviceId}:env;
        if(prior.localHashes&&Object.prototype.hasOwnProperty.call(prior.localHashes,key))recovered.localHashes[key]=prior.localHashes[key];
        mergedOutbox=true;
      }
    });
    nkSyncMeta=recovered;
    if(mergedOutbox)nkSaveSyncMeta();
    if(typeof nkCloudRenderStatus==='function')nkCloudRenderStatus();
  });}catch(_){}

  function nkFirebaseConfig(){const c=window.NK_QBANK_FIREBASE_CONFIG||{};return {apiKey:String(c.apiKey||''),projectId:String(c.projectId||''),anatomyPdfUrl:String(c.anatomyPdfUrl||'')};}
  function nkCloudConfigured(){const c=nkFirebaseConfig();return Boolean(c.apiKey&&c.projectId);}
  function nkLoadAuth(){const a=nkJson(localStorage.getItem(NK_AUTH_KEY),null);return a&&a.refreshToken&&a.uid?a:null;}
  var nkAuth=nkLoadAuth();
  function nkSaveAuth(){if(nkAuth)localStorage.setItem(NK_AUTH_KEY,JSON.stringify(nkAuth));else localStorage.removeItem(NK_AUTH_KEY);}
  function nkAuthValid(){return Boolean(nkAuth?.idToken&&Number(nkAuth.expiresAt||0)>Date.now()+60000);}

  function nkAccountSnapshotKey(uid){return NK_ACCOUNT_SNAPSHOT_PREFIX+encodeURIComponent(uid);}
  function nkReadAccountSnapshot(uid){
    const raw=localStorage.getItem(nkAccountSnapshotKey(uid));
    if(!raw)return null;
    const snapshot=nkJson(raw,null);
    if(!snapshot||snapshot.uid!==uid||!snapshot.state||!snapshot.syncMeta||snapshot.syncMeta.boundUid!==uid)throw new Error('Saved account progress could not be read. No accounts were changed.');
    return {...snapshot,state:nkNormalizeState(snapshot.state),syncMeta:nkNormalizeSyncMeta(snapshot.syncMeta)};
  }
  function nkRestoreAccountSnapshot(snapshot){
    const nextState=nkNormalizeState(snapshot.state),nextMeta=nkNormalizeSyncMeta(snapshot.syncMeta);
    // This device keeps its own sync identity. A snapshot taken on another
    // device must not make this device upload envelopes stamped with that
    // device's ID, or per-device conflict resolution and tombstones are
    // attributed to the wrong device.
    const localDeviceId=(nkSyncMeta&&nkSyncMeta.deviceId)||nextMeta.deviceId;
    const prevMetaRev=Math.max(0,Number(nkSyncMeta?.metaRevision||0));
    state=nextState;if(typeof nkStateChanged==='function')nkStateChanged();
    if(nkDurablePersist(state,'account switch')===false)throw new Error('Account progress could not be saved on this device.');
    nkSyncMeta=nextMeta;
    nkSyncMeta.deviceId=localDeviceId;
    nkSyncMeta.metaRevision=Math.max(prevMetaRev,Math.max(0,Number(nextMeta.metaRevision||0)));
    if(!nkSaveSyncMeta())throw new Error('Account sync history could not be saved on this device.');
    applySubject(SUBJECT_BY_NAME[snapshot.activeSubject]?snapshot.activeSubject:'Biochemistry');
    localStorage.removeItem(NK_PRE_CLOUD_BACKUP);
    nkCloudRevision++;
  }
  function nkRecoverAccountSwitch(){
    const pending=nkJson(localStorage.getItem(NK_ACCOUNT_SWITCH_PENDING_KEY),null);
    if(!pending)return;
    // A crash before the new login commits must restore the previous owner.
    nkAuthEpoch++;nkAuth=null;nkSaveAuth();
    const prior=nkReadAccountSnapshot(String(pending.fromUid||''));
    if(!prior)throw new Error('Previous account snapshot is missing. Sign-in is paused to protect local progress.');
    nkRestoreAccountSnapshot(prior);
    localStorage.removeItem(NK_ACCOUNT_SWITCH_PENDING_KEY);
  }
  let nkAccountRecoveryError='';
  try{nkRecoverAccountSwitch();}catch(error){nkAccountRecoveryError=String(error.message||error);nkAuth=null;try{nkSaveAuth();}catch(_){}}
  function nkSwitchLocalAccount(uid){
    if(nkAuth)throw new Error('Sign out before opening another account.');
    if(localStorage.getItem(NK_ACCOUNT_SWITCH_PENDING_KEY))throw new Error('An interrupted account switch must be recovered before signing in.');
    const fromUid=String(nkSyncMeta.boundUid||'');
    if(localStorage.getItem(NK_RESET_PENDING_KEY)&&fromUid!==uid)throw new Error('Finish the pending account reset in the original account before switching accounts.');
    if(!fromUid||fromUid===uid){nkSyncMeta.boundUid=uid;if(!fromUid&&!nkSyncMeta.lastSyncAt)nkSyncMeta.needsInitialPull=true;if(!nkSaveSyncMeta())throw new Error('Account sync history could not be saved.');return false;}
    const target=nkReadAccountSnapshot(uid)||{uid,state:defaultState(),syncMeta:{deviceId:nkSyncMeta.deviceId,boundUid:uid,needsInitialPull:true},activeSubject:'Biochemistry'};
    const prior={uid:fromUid,state,syncMeta:{...nkSyncMeta,boundUid:fromUid},activeSubject};
    // Write the source snapshot first. The journal lets startup roll back a
    // process death between the durable state and auth writes.
    localStorage.setItem(nkAccountSnapshotKey(fromUid),JSON.stringify(prior));
    localStorage.setItem(NK_ACCOUNT_SWITCH_PENDING_KEY,JSON.stringify({fromUid,toUid:uid}));
    try{nkRestoreAccountSnapshot(target);return true;}
    catch(error){try{nkRecoverAccountSwitch();}catch(_){ }throw error;}
  }

  function nkProjectIdFromToken(token){
    try{
      const part=String(token||'').split('.')[1];
      if(!part)return '';
      const normalized=part.replace(/-/g,'+').replace(/_/g,'/').padEnd(Math.ceil(part.length/4)*4,'=');
      const claims=nkJson(atob(normalized),{});
      const audience=Array.isArray(claims?.aud)?claims.aud[0]:claims?.aud;
      if(audience)return String(audience).trim();
      const issuer=String(claims?.iss||''),prefix='https://securetoken.google.com/';
      return issuer.startsWith(prefix)?issuer.slice(prefix.length).trim():'';
    }catch(_){return '';}
  }

  async function nkFetchJson(url,options={}){
    const response=await fetch(url,options),text=await response.text(),body=nkJson(text,{});
    if(!response.ok){
      const base=body?.error?.message||body?.error?.status||'Request failed';
      const details=Array.isArray(body?.error?.details)?body.error.details:[];
      const reason=details.map(detail=>detail?.reason).filter(Boolean).join(', ');
      const error=new Error(`${base} (HTTP ${response.status}${reason?'; '+reason:''})`);
      error.status=response.status;throw error;
    }
    return body;
  }
  async function nkResolveFirebaseProjectId(){
    if(nkResolvedProjectId)return nkResolvedProjectId;
    const c=nkFirebaseConfig();
    const authenticatedProject=nkProjectIdFromToken(nkAuth?.idToken);
    nkResolvedProjectId=authenticatedProject||c.projectId;
    if(authenticatedProject&&window.NK_QBANK_FIREBASE_CONFIG)window.NK_QBANK_FIREBASE_CONFIG.projectId=authenticatedProject;
    return nkResolvedProjectId;
  }
  async function nkRefreshAuth(){
    if(!nkAuth?.refreshToken)throw new Error('Sign in to synchronize.');
    if(nkAuthValid())return nkAuth.idToken;
    const epoch=nkAuthEpoch,priorUid=String(nkAuth.uid||''),priorRefresh=String(nkAuth.refreshToken||'');
    const c=nkFirebaseConfig(),body=new URLSearchParams({grant_type:'refresh_token',refresh_token:priorRefresh});
    const data=await nkFetchJson(`https://securetoken.googleapis.com/v1/token?key=${encodeURIComponent(c.apiKey)}`,{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:String(body)});
    if(epoch!==nkAuthEpoch||!nkAuth||String(nkAuth.uid||'')!==priorUid)throw new Error('Sign-in changed before token refresh completed.');
    if(String(nkAuth.refreshToken||'')!==priorRefresh){if(nkAuthValid())return nkAuth.idToken;throw new Error('Sign-in changed before token refresh completed.');}
    if(data.user_id&&String(data.user_id)!==priorUid)throw new Error('Token refresh returned a different account.');
    nkAuth={...nkAuth,uid:String(data.user_id||priorUid),idToken:String(data.id_token),refreshToken:String(data.refresh_token||priorRefresh),expiresAt:Date.now()+Number(data.expires_in||3600)*1000};nkSaveAuth();return nkAuth.idToken;
  }
  function nkAuthMessage(code){return ({EMAIL_EXISTS:'That email already has an account.',EMAIL_NOT_FOUND:'No account was found for that email.',INVALID_PASSWORD:'The password is incorrect.',INVALID_LOGIN_CREDENTIALS:'The email or password is incorrect.',WEAK_PASSWORD:'Use a password with at least 6 characters.',TOO_MANY_ATTEMPTS_TRY_LATER:'Too many attempts. Please try again later.'})[String(code).split(' : ')[0]]||String(code).replaceAll('_',' ').toLowerCase();}
  function nkFocusAuthInput(id){setTimeout(()=>document.getElementById(id)?.focus?.(),40);}
  function nkCloudAuthNext(){
    const input=document.getElementById('nk-cloud-create-email'),email=String(input?.value||'').trim();
    if(!email||input?.checkValidity?.()===false){input?.reportValidity?.();return;}
    nkPendingCreateEmail=email;nkAuthView='create-password';render();nkFocusAuthInput('nk-cloud-create-password');
  }
  function nkCloudAuthStartCreate(){nkAuthView='create-email';nkPendingCreateEmail='';render();nkFocusAuthInput('nk-cloud-create-email');}
  function nkCloudAuthBack(){
    if(nkAuthView==='create-password'){nkAuthView='create-email';render();nkFocusAuthInput('nk-cloud-create-email');return;}
    nkAuthView='signin';nkPendingCreateEmail='';render();nkFocusAuthInput('nk-cloud-email');
  }
  async function nkCloudAuthenticate(mode){
    if(!nkCloudConfigured()){showToast('Firebase is not configured for this build.','bad');return;}
    const creating=mode==='create',email=creating?nkPendingCreateEmail:String(document.getElementById('nk-cloud-email')?.value||'').trim(),password=String(document.getElementById(creating?'nk-cloud-create-password':'nk-cloud-password')?.value||''),confirmPassword=String(document.getElementById('nk-cloud-confirm-password')?.value||'');
    if(!email){showToast('Enter a valid email address.','bad');return;}
    if(password.length<6){showToast('Use a password with at least 6 characters.','bad');return;}
    if(creating&&password!==confirmPassword){showToast('The passwords do not match.','bad');document.getElementById('nk-cloud-confirm-password')?.focus?.();return;}
    let activeButton=null;
    try{
      const c=nkFirebaseConfig(),action=creating?'signUp':'signInWithPassword';activeButton=document.querySelector('.nk-auth-submit');nkSyncButton(activeButton,'loading',creating?'Creating account':'Signing in');
      const data=await nkFetchJson(`https://identitytoolkit.googleapis.com/v1/accounts:${action}?key=${encodeURIComponent(c.apiKey)}`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email,password,returnSecureToken:true})});
      if(creating){nkAuthView='signin';nkSignInEmail=String(data.email||email);nkPendingCreateEmail='';showToast('Account created. Sign in to start syncing.','good');render();nkFocusAuthInput('nk-cloud-password');return;}
      if(nkAccountRecoveryError)throw new Error(nkAccountRecoveryError);
      const nextAuth={uid:String(data.localId),email:String(data.email||email),idToken:String(data.idToken),refreshToken:String(data.refreshToken),expiresAt:Date.now()+Number(data.expiresIn||3600)*1000};
      let switched=false;
      try{
        if(window.NKStore?.ready)await window.NKStore.ready;
        switched=nkSwitchLocalAccount(nextAuth.uid);
        nkAuthEpoch++;nkAuth=nextAuth;nkSaveAuth();
        if(switched){if(window.NKStore?.flush)await window.NKStore.flush();localStorage.removeItem(NK_ACCOUNT_SWITCH_PENDING_KEY);}
      }catch(error){
        nkAuthEpoch++;nkAuth=null;try{nkSaveAuth();}catch(_){}
        if(switched||localStorage.getItem(NK_ACCOUNT_SWITCH_PENDING_KEY))try{nkRecoverAccountSwitch();}catch(recovery){nkAccountRecoveryError=String(recovery.message||recovery);}
        throw error;
      }
      nkSyncMeta.fullPullAt=0;
      await nkInitialCloudSync();showToast(mode==='create'?'Account created and progress synchronized.':'Signed in and synchronized.','good');render();
    }catch(error){
      if(nkAuth){nkCloudReady=true;showToast(`Signed in, but sync is paused: ${String(error.message||error)}`,'bad');render();}
      else showToast(nkAuthMessage(error.message),'bad');
    }
    finally{nkSyncButton(activeButton,'idle');}
  }
  async function nkCloudSignOut(){
    if(nkCloudResetting){showToast('Wait for the account reset to finish before signing out.','bad');return;}
    nkCloudResetting=true;clearTimeout(nkCloudTimer);
    try{
      if(nkCloudBusy)showToast('Finishing the current sync before signing out.');
      while(nkCloudBusy)await new Promise(resolve=>setTimeout(resolve,40));
      nkAuthEpoch++;nkAuth=null;nkCloudReady=false;nkSaveAuth();
      showToast('Signed out. Your progress stays on this device and will be kept separate when you open another account.');render();
    }finally{nkCloudResetting=false;}
  }

  function nkEnvelope(kind,entityId,payload,updatedAt,deleted=false){return {kind,entityId:String(entityId),ownerDevice:nkSyncMeta.deviceId,updatedAt:Math.max(1,Number(updatedAt||Date.now())),deleted:Boolean(deleted),payload:deleted?'':JSON.stringify(payload),schemaVersion:1};}
  // Saves walk every record. Only text that differs from the last walk is hashed again.
  const nkSeenPayloads=new Map();
  function nkQueueEnvelope(envelope){
    const key=`${envelope.kind}/${envelope.entityId}`,seen=nkSeenPayloads.get(key),text=envelope.deleted?null:envelope.payload;
    const signature=seen&&seen.text===text?seen.signature:nkHash({deleted:envelope.deleted,payload:envelope.payload});
    if(envelope.kind!=='attempts'&&signature!==seen?.signature)nkSeenPayloads.set(key,{text,signature});
    if(nkSyncMeta.localHashes[key]===signature)return;
    nkSyncMeta.localHashes[key]=signature;envelope.updatedAt=Math.max(Date.now(),Number(envelope.updatedAt||0),Number(nkSyncMeta.winners?.[key]?.updatedAt||0)+1);nkSyncMeta.outbox[key]=envelope;nkCloudRevision++;
  }
  function nkEntityTimestamp(value,fallback=0){return Math.max(Number(value?.updatedAt||0),Number(value?.lastOpenedAt||0),Number(value?.completedAt||0),Number(value?.createdAt||0),Number(value?.questionEnteredAt||0),Number(value?.lastTick||0),Number(value?.startedAt||0),Number(fallback||0));}
  function nkCaptureCloudChanges(){
    if(!nkAuth||nkCloudApplying||nkCloudResetting)return;
    // The empty boot state would read as deletions of everything synced before.
    if(window.NKStore?.recovering)return;
    const revision=nkCloudRevision;
    const current={bookmarks:new Set(),modules:new Set(),savedMocks:new Set()},known=nkSyncMeta.localHashes;
    // An answer is never edited, so one that was queued before is not looked at again. (An undo may still gain its session.)
    for(const qid in state.attempts||{}){const list=state.attempts[qid];if(Array.isArray(list))for(const attempt of list)if(attempt?.id&&(attempt.isUndo||known['attempts/'+attempt.id]===undefined))nkQueueEnvelope(nkEnvelope('attempts',attempt.id,{qid,attempt},Number(attempt.at||0)));}
    Object.entries(state.fsrsRatingRevisions||{}).forEach(([qid,list])=>(Array.isArray(list)?list:[]).forEach(attempt=>{if(attempt?.isRatingRevision&&attempt.id)nkQueueEnvelope(nkEnvelope('attempts',attempt.id,{qid:String(qid),attempt},Number(attempt.at||0)));}));
    Object.entries(state.bookmarks||{}).forEach(([qid,value])=>{current.bookmarks.add(String(qid));nkQueueEnvelope(nkEnvelope('bookmarks',qid,{qid:String(qid),active:true},Number(value?.updatedAt||value?.addedAt||0)));});
    if(typeof nkNoteVoiceEnvelopes==='function')nkNoteVoiceEnvelopes(key=>Boolean(nkSyncMeta.localHashes[key])).forEach(([qid,payload,at])=>nkQueueEnvelope(nkEnvelope('noteVoice',qid,payload,at)));
    Object.entries(typeof nkNoteSyncNotes==='function'?nkNoteSyncNotes(state.questionNotes):state.questionNotes||{}).forEach(([qid,note])=>{if(!note||typeof note.text!=='string')return;nkQueueEnvelope(nkEnvelope('notes',qid,{text:note.text,deleted:Boolean(note.deleted)},Number(note.updatedAt||0)));
      // Ordered text/image parts travel separately so older app versions keep reading plain `notes`.
      if(Array.isArray(note.blocks))nkQueueEnvelope(nkEnvelope('noteBlocks',qid,{blocks:note.blocks,deleted:Boolean(note.deleted)},Number(note.blocksAt||note.updatedAt||0)));});
    // One document per question per device; removed highlights stay as tombstones so the merge can honour them.
    Object.entries(state.questionHighlights||{}).forEach(([qid,entry])=>{const items=Object.values(entry?.items||{}).filter(item=>item&&item.id).sort((a,b)=>String(a.id).localeCompare(String(b.id)));if(items.length)nkQueueEnvelope(nkEnvelope('highlights',qid,{items},Math.max(0,...items.map(item=>Number(item.updatedAt)||0))));});
    // Not-studied flags travel per question; a cleared flag is a tombstone so the merge can honour it.
    // Tombstones already synced move out of the walk (not_studied_flags.js keeps their time for the merge).
    if(typeof nkNsPruneSynced==='function')nkNsPruneSynced(nkSyncMeta);
    if(typeof nkNsClean==='function')Object.entries(state.notStudied||{}).forEach(([qid,entry])=>{const item=nkNsClean(entry);if(item)nkQueueEnvelope(nkEnvelope('notStudied',qid,item,item.updatedAt));});
    if(typeof nkAbClean==='function')(state.abandonedSessions||[]).forEach(raw=>{const entry=nkAbClean(raw);if(entry)nkQueueEnvelope(nkEnvelope('abandoned',entry.sessionId,entry,entry.updatedAt));});
    (state.tests||[]).forEach(test=>{if(test?.id)nkQueueEnvelope(nkEnvelope('tests',test.id,test,nkEntityTimestamp(test)));});
    if(typeof nkSchedSyncEntries==='function')nkSchedSyncEntries().forEach(m=>nkQueueEnvelope(nkEnvelope('scheduledMocks',m.id,m,nkSchedEntryAt(m))));
    (state.studyModules||[]).forEach(module=>{if(!module?.id)return;current.modules.add(String(module.id));if(!module.syncEpoch)module.syncEpoch=`epoch_${module.createdAt||Date.now()}`;nkQueueEnvelope(nkEnvelope('modules',module.id,module,nkEntityTimestamp(module)));});
    (state.savedMocks||[]).forEach(mock=>{if(!mock?.id)return;current.savedMocks.add(String(mock.id));nkQueueEnvelope(nkEnvelope('savedMocks',mock.id,mock,nkEntityTimestamp(mock)));});
    for(const kind of ['bookmarks','modules','savedMocks']){
      const before=new Set(Array.isArray(nkSyncMeta.known[kind])?nkSyncMeta.known[kind]:[]);
      before.forEach(id=>{if(!current[kind].has(id))nkQueueEnvelope(nkEnvelope(kind,id,null,Date.now(),true));});
      nkSyncMeta.known[kind]=[...current[kind]];
    }
    const checkpoints=typeof nkNormalizePracticeCheckpoints==='function'?nkNormalizePracticeCheckpoints(state.normalPracticeCheckpoints,state.normalPracticeCheckpoint):[...(state.normalPracticeCheckpoints||[]),state.normalPracticeCheckpoint].filter(Boolean);
    checkpoints.forEach(checkpoint=>nkQueueEnvelope(nkEnvelope('practiceSessions',checkpoint.sessionId,checkpoint,Number(checkpoint.updatedAt||Date.now()),false)));
    const latest=state.normalPracticeCheckpoint||checkpoints.slice().sort((a,b)=>Number(b.updatedAt||0)-Number(a.updatedAt||0))[0];
    if(latest)nkQueueEnvelope(nkEnvelope('practiceSessions','normal',latest,Number(latest.updatedAt||Date.now()),false));
    const special=state.activeSession&&!(typeof nkNormalPracticeSession==='function'&&nkNormalPracticeSession(state.activeSession))?state.activeSession:null;
    if(special){nkSyncMeta.known.activeSession=true;nkQueueEnvelope(nkEnvelope('sessions','active',special,nkEntityTimestamp(special,Date.now()),false));}
    else if(!nkSyncMeta.needsInitialPull&&nkSyncMeta.known.activeSession){nkSyncMeta.known.activeSession=false;nkQueueEnvelope(nkEnvelope('sessions','active',null,Date.now(),true));}
    const fsrsReviewEligible=state.fsrsReviewEligible&&Object.keys(state.fsrsReviewEligible).length?state.fsrsReviewEligible:null;
    const fsrsPreferencesAt=state.fsrsPreferencesAt&&Object.keys(state.fsrsPreferencesAt).length?state.fsrsPreferencesAt:null;
    const preferencesPayload={activeSubject,studyStartedAt:state.studyStartedAt||null,fsrsPreferences:state.fsrsPreferences||null,...(fsrsPreferencesAt?{fsrsPreferencesAt}:{}),...(fsrsReviewEligible?{fsrsReviewEligible}:{})};
    if(!nkSyncMeta.needsInitialPull)nkQueueEnvelope(nkEnvelope('preferences','main',preferencesPayload,Date.now()));
    nkSaveSyncMeta();if(nkCloudRevision!==revision&&!nkCloudBusy)nkScheduleCloudFlush();
  }
  function nkScheduleCloudSync(){if(!nkAuth)return;nkCaptureCloudChanges();}
  // Saves only upload: each device writes its own documents, so nothing remote
  // can be overwritten, and pulling everything after every answer would read the whole account.
  function nkScheduleCloudFlush(){clearTimeout(nkCloudTimer);nkCloudTimer=setTimeout(()=>nkCloudSync(false,true,true),1200);}

  function nkFirestoreValue(value){
    if(typeof value==='boolean')return {booleanValue:value};
    if(typeof value==='number')return {integerValue:String(Math.trunc(value))};
    return {stringValue:String(value??'')};
  }
  function nkFirestoreDocument(envelope,docName){const fields={};Object.entries(envelope).forEach(([key,value])=>fields[key]=nkFirestoreValue(value));return {name:docName,fields};}
  function nkDecodeDocument(doc){const f=doc?.fields||{},read=k=>f[k]?.stringValue??f[k]?.integerValue??f[k]?.booleanValue;return {kind:String(read('kind')||''),entityId:String(read('entityId')||''),ownerDevice:String(read('ownerDevice')||''),updatedAt:Number(read('updatedAt')||0),deleted:Boolean(read('deleted')),payload:String(read('payload')||''),schemaVersion:Number(read('schemaVersion')||0)};}
  function nkFirestoreProjectId(){return String(nkResolvedProjectId||nkFirebaseConfig().projectId||'');}
  function nkFirestoreRoot(){return `https://firestore.googleapis.com/v1/projects/${encodeURIComponent(nkFirestoreProjectId())}/databases/(default)/documents`;}
  function nkAccountResetUrl(){return `${nkFirestoreRoot()}/users/${encodeURIComponent(nkAuth.uid)}/control/accountReset`;}
  function nkResetMarkerEnvelope(generation,phase){return {kind:'control',entityId:'accountReset',ownerDevice:nkSyncMeta.deviceId,updatedAt:Date.now(),deleted:false,payload:JSON.stringify({generation,phase}),schemaVersion:1};}
  async function nkWriteResetMarker(token,generation,phase){const url=nkAccountResetUrl(),envelope=nkResetMarkerEnvelope(generation,phase),name=url.split('/v1/')[1];await nkFetchJson(url,{method:'PATCH',headers:{Authorization:`Bearer ${token}`,'Content-Type':'application/json'},body:JSON.stringify(nkFirestoreDocument(envelope,name))});}
  async function nkReadResetMarker(token){try{const doc=await nkFetchJson(nkAccountResetUrl(),{headers:{Authorization:`Bearer ${token}`}}),envelope=nkDecodeDocument(doc);if(envelope.kind!=='control'||envelope.entityId!=='accountReset')return null;const payload=nkJson(envelope.payload,{});return {generation:String(payload.generation||''),phase:String(payload.phase||'')};}catch(error){if(error.status===404||/NOT_FOUND/.test(error.message))return null;throw error;}}
  async function nkTombstoneAccountCollections(token){
    const tombstonePass=async()=>{
      let cleared=0;
      for(const kind of [...NK_SYNC_KINDS,'noteAssets']){
        let pageToken='';
        do{
          const query=new URLSearchParams({pageSize:'1000'});if(pageToken)query.set('pageToken',pageToken);
          // Note image chunks are large; list only the envelope fields needed to tombstone them.
          if(kind==='noteAssets')['kind','entityId','ownerDevice','updatedAt','deleted','schemaVersion'].forEach(field=>query.append('mask.fieldPaths',field));
          const result=await nkFetchJson(`${nkFirestoreRoot()}/users/${encodeURIComponent(nkAuth.uid)}/${encodeURIComponent(kind)}?${query}`,{headers:{Authorization:`Bearer ${token}`}}),docs=Array.isArray(result.documents)?result.documents:[];
          for(let i=0;i<docs.length;i+=20){
            const batch=docs.slice(i,i+20).filter(doc=>{const e=nkDecodeDocument(doc);return e.schemaVersion===1&&e.kind===kind&&(!e.deleted||e.payload);});
            const results=await Promise.allSettled(batch.map(async doc=>{const old=nkDecodeDocument(doc),envelope={...old,updatedAt:Math.max(Date.now(),old.updatedAt+1),deleted:true,payload:''},name=String(doc.name||'');await nkFetchJson(`https://firestore.googleapis.com/v1/${name}`,{method:'PATCH',headers:{Authorization:`Bearer ${token}`,'Content-Type':'application/json'},body:JSON.stringify(nkFirestoreDocument(envelope,name))});cleared++;}));
            const failed=results.find(item=>item.status==='rejected');if(failed)throw new Error(`${kind} reset: ${failed.reason?.message||failed.reason}`);
          }
          pageToken=String(result.nextPageToken||'');
        }while(pageToken);
      }
      return cleared;
    };
    // The second sweep catches any request already in flight when the reset marker was written.
    await tombstonePass();await tombstonePass();
  }
  function nkClearLocalProgress(generation){
    const previous=nkCloudResetting;nkCloudResetting=true;
    try{
      state=defaultState();if(saveState()===false)throw new Error('Local progress could not be saved as cleared.');
      if(typeof nkNoteAssetsForgetAccount==='function')nkNoteAssetsForgetAccount(nkAuth?.uid||'');
      nkSyncMeta.outbox={};nkSyncMeta.localHashes={};nkSyncMeta.known={};nkSyncMeta.winners={};nkSyncMeta.cursors={};delete nkSyncMeta.pullResume;nkSyncMeta.accountGeneration=String(generation||nkSyncMeta.accountGeneration||'legacy');nkSyncMeta.lastSyncAt=null;nkSyncMeta.status='synced';nkSyncMeta.lastError='';nkCloudRevision++;
      if(!nkSaveSyncMeta())throw new Error('Local sync metadata could not be saved as cleared.');
      localStorage.removeItem(NK_PRE_CLOUD_BACKUP);localStorage.removeItem(NK_RESET_PENDING_KEY);
      if(nkSyncMeta.boundUid)localStorage.removeItem(nkAccountSnapshotKey(nkSyncMeta.boundUid));
    }finally{nkCloudResetting=previous;}
  }
  let nkResetAttempted='';
  async function nkCompleteRemoteReset(token,generation){
    const previous=nkCloudResetting;nkCloudResetting=true;nkResetAttempted=String(generation);
    try{await nkWriteResetMarker(token,generation,'resetting');await nkTombstoneAccountCollections(token);await nkWriteResetMarker(token,generation,'complete');nkClearLocalProgress(generation);}
    finally{nkCloudResetting=previous;}
  }
  async function nkEnsureAccountGeneration(token){
    const pending=String(localStorage.getItem(NK_RESET_PENDING_KEY)||'');let marker=await nkReadResetMarker(token);
    if(pending){await nkCompleteRemoteReset(token,pending);return true;}
    if(marker?.phase==='resetting'&&marker.generation){await nkCompleteRemoteReset(token,marker.generation);return true;}
    if(marker?.phase==='complete'&&marker.generation){
      const local=String(nkSyncMeta.accountGeneration||'');
      if(local&&local!==marker.generation){nkClearLocalProgress(marker.generation);return true;}
      if(!local){nkSyncMeta.accountGeneration=marker.generation;nkSaveSyncMeta();}
      return false;
    }
    if(!nkSyncMeta.accountGeneration){nkSyncMeta.accountGeneration='legacy';nkSaveSyncMeta();}
    return false;
  }
  async function nkResetProgress(){
    if(nkCloudResetting){showToast('Wait for the current account operation to finish.','bad');return;}
    const account=Boolean(nkAuth),message=account?'Reset all progress for this QBank account on this device and every synced device? This cannot be undone. Your sign-in will remain active.':'Reset progress on this device? Any saved cloud account will remain unchanged.';
    if(!confirm(message))return;
    if(account&&!confirm('Confirm account-wide reset. All synchronized attempts, tests, bookmarks, notes, modules, and sessions will be cleared.'))return;
    if(!account){
      try{nkClearLocalProgress(nkSyncMeta.accountGeneration||'legacy');showToast('Progress on this device has been reset. Cloud progress was not changed.','good');render();}
      catch(error){showToast(String(error.message||error),'bad');}return;
    }
    const generation=`reset_${Date.now().toString(36)}_${Math.random().toString(36).slice(2,10)}`;nkCloudResetting=true;localStorage.setItem(NK_RESET_PENDING_KEY,generation);clearTimeout(nkCloudTimer);
    try{
      while(nkCloudBusy)await new Promise(resolve=>setTimeout(resolve,40));
      clearTimeout(nkCloudTimer);const token=await nkRefreshAuth();await nkResolveFirebaseProjectId();await nkCompleteRemoteReset(token,generation);
      showToast('Account progress has been reset on this device and in sync.','good');render();
    }catch(error){if(nkResetAttempted!==generation)localStorage.removeItem(NK_RESET_PENDING_KEY);nkSyncMeta.status='error';nkSyncMeta.lastError=`Account reset: ${String(error.message||error)}`;nkSaveSyncMeta();showToast('Reset is incomplete. Keep this account signed in and retry Reset progress when online.','bad');render();}
    finally{nkCloudResetting=false;nkCloudRenderStatus();}
  }
  function nkDocId(envelope){return encodeURIComponent(`${envelope.ownerDevice}--${envelope.entityId}`);}
  async function nkPushOutbox(token){
    const entries=Object.entries(nkSyncMeta.outbox||{});if(!entries.length)return 0;
    let sent=0,refused=null;
    for(let i=0;i<entries.length;i+=20){
      if(nkCloudResetting||localStorage.getItem(NK_RESET_PENDING_KEY))throw new Error('Account reset is in progress.');
      const batch=entries.slice(i,i+20);let batchSent=0;
      const results=await Promise.allSettled(batch.map(async ([key,envelope])=>{
        try{await nkFetchJson(`${nkFirestoreRoot()}/users/${encodeURIComponent(nkAuth.uid)}/${encodeURIComponent(envelope.kind)}/${nkDocId(envelope)}`,{method:'PATCH',headers:{Authorization:`Bearer ${token}`,'Content-Type':'application/json'},body:JSON.stringify(nkFirestoreDocument(envelope))});}
        catch(error){const wrapped=new Error(`${envelope.kind} PATCH: ${error.message}`);wrapped.status=error.status;throw wrapped;}
        // A save during the request may have queued a newer revision of this entity.
        if(nkSyncMeta.outbox[key]===envelope)delete nkSyncMeta.outbox[key];
        if(envelope.kind!=='attempts')nkChooseWinner(envelope);
        sent++;batchSent++;
      }));
      if(batchSent)nkSaveSyncMeta();
      const failed=results.find(result=>result.status==='rejected');
      // One record the server refuses must not hold back the ones after it.
      if(failed){if([400,403,413].includes(failed.reason?.status)&&batchSent)refused=refused||failed.reason;else throw failed.reason;}
    }
    if(refused)throw refused;
    return sent;
  }
  // A pull is billed per document read, 50,000 a day for the whole account. So automatic pulls read
  // only recent edits, with an overlap for a device that studied offline. The whole account is read on
  // sign-in, whenever this device's progress is older than what it last pulled into, and now and then
  // as a check: daily while the history is small, up to monthly once it is large. Sync now reads
  // everything too, until the history is so large that a few taps would use up the day's reads.
  const NK_PULL_DAY=86400000,NK_PULL_OVERLAP=7200000,NK_PULL_BOOT_OVERLAP=3*NK_PULL_DAY,NK_PULL_PAGE=2000,NK_PULL_RESUME_FOR=7*NK_PULL_DAY;
  function nkPullSince(initial,silent){
    const now=Date.now(),m=nkSyncMeta,last=Number(m.lastPullAt||0),full=Number(m.fullPullAt||0),size=Object.keys(m.localHashes||{}).length;
    const every=NK_PULL_DAY*(initial||silent?Math.min(30,Math.max(1,Math.ceil(size/2000))):size<5000?0:size/10000);
    if(m.needsInitialPull||!last||!full||last>now||full>now||now-full>=every)return 0;
    if(m.pullKinds!==NK_SYNC_KINDS.join()||Number(state.stateRevision||0)<Number(m.pulledRevision||0))return 0;
    return Math.max(0,last-(silent&&!initial?NK_PULL_OVERLAP:NK_PULL_BOOT_OVERLAP));
  }
  // Reads one kind, oldest first, a page at a time. `onPage` gets each page and where it ended.
  async function nkPullKind(kind,token,since=0,after=null,onPage=null){
    const all=[];
    for(;;){
      const cursor=Math.max(0,Number(nkSyncMeta.cursors[kind]||0)),structuredQuery={from:[{collectionId:kind}],orderBy:[{field:{fieldPath:'updatedAt'},direction:'ASCENDING'},{field:{fieldPath:'__name__'},direction:'ASCENDING'}],limit:NK_PULL_PAGE};
      if(since>0)structuredQuery.where={fieldFilter:{field:{fieldPath:'updatedAt'},op:'GREATER_THAN_OR_EQUAL',value:{integerValue:String(Math.trunc(since))}}};
      if(after)structuredQuery.startAt={values:[{integerValue:String(after.at)},{referenceValue:after.name}],before:false};
      // updatedAt is a client clock, not an upload cursor: an offline device can upload a revision
      // older than the last downloaded timestamp. nkPullSince allows for that.
      let rows;
      try{rows=await nkFetchJson(`${nkFirestoreRoot()}/users/${encodeURIComponent(nkAuth.uid)}:runQuery`,{method:'POST',headers:{Authorization:`Bearer ${token}`,'Content-Type':'application/json'},body:JSON.stringify({structuredQuery})});}
      catch(error){throw new Error(`${kind} runQuery: ${error.message}`);}
      const found=(Array.isArray(rows)?rows:[]).map(row=>row.document).filter(Boolean),last=found.at(-1);
      const docs=found.map(nkDecodeDocument).filter(e=>e.schemaVersion===1&&e.kind===kind);
      if(docs.length)nkSyncMeta.cursors[kind]=docs.reduce((max,e)=>Math.max(max,e.updatedAt),cursor);
      after=found.length>=NK_PULL_PAGE&&last?.name?{at:nkDecodeDocument(last).updatedAt,name:String(last.name)}:null;
      if(onPage)await onPage(docs,after);else docs.forEach(doc=>all.push(doc));
      if(!after)return all;
    }
  }
  function nkWinnerKey(e){return `${e.kind}/${e.entityId}`;}
  function nkChooseWinner(remote){
    const key=nkWinnerKey(remote),saved=nkSyncMeta.winners[key],pending=nkSyncMeta.outbox[key],candidates=[remote,saved,pending].filter(Boolean);
    candidates.sort((a,b)=>Number(b.updatedAt||0)-Number(a.updatedAt||0)||String(b.ownerDevice||'').localeCompare(String(a.ownerDevice||'')));
    const winner=candidates[0];nkSyncMeta.winners[key]=nkCompactWinner(winner);return winner;
  }
  // Questions whose answers changed in this pull.
  let nkPullTouched=new Set();
  function nkRebuildReviews(only=null){
    if(only&&typeof nkFsrsReplay==='function'){only.forEach(qid=>nkFsrsReplay(qid,false));return;}
    if(typeof nkFsrsRebuildAll==='function')return nkFsrsRebuildAll(false);
    const intervals=[0.0069,0.04,1,3,7,14,30],reviews={};
    Object.entries(state.attempts||{}).forEach(([qid,list])=>{
      let streak=0,count=0,last=0,interval=0;
      [...(Array.isArray(list)?list:[])].sort((a,b)=>Number(a.at||0)-Number(b.at||0)).forEach(a=>{count++;last=Number(a.at||last);streak=a.correct?Math.min(streak+1,6):0;interval=a.correct?intervals[streak]:intervals[0];});
      if(count)reviews[qid]={attempts:count,streak,intervalDays:interval,lastReviewedAt:last,nextReviewAt:last+interval*86400000};
    });state.reviews=reviews;
  }
  const NK_UNSAFE_KEY=/^(?:__proto__|constructor|prototype)$/;
  function nkMergeFsrsReviewEligible(incoming,fallbackAt=Date.now()){
    if(!incoming||typeof incoming!=='object'||Array.isArray(incoming))return;
    const merged={...(state.fsrsReviewEligible||{})};
    Object.entries(incoming).forEach(([qid,entry])=>{if(entry?.reason!=='skipped')return;const key=String(qid);if(NK_UNSAFE_KEY.test(key))return;const nextAt=Math.max(1,Number(entry.at||fallbackAt)),current=merged[key];if(!current||Number(current.at||0)<=nextAt)merged[key]={reason:'skipped',at:nextAt};});
    state.fsrsReviewEligible=merged;
  }
  function nkMergeFsrsPreferences(incoming,at){
    if(!incoming||typeof incoming!=='object'||Array.isArray(incoming))return;
    const base={...(state.fsrsPreferences||{})};
    const remoteStamps=at&&typeof at==='object'&&!Array.isArray(at)?at:{};
    const stamps={...(state.fsrsPreferencesAt||{})};
    const bounds={desiredRetention:[.80,.97],dailyCap:[20,300],maximumInterval:[30,3650],ladderStep1Days:[3,14],ladderStep2Days:[14,60]};
    const enums={learningInSession:['end','off','due'],reviewMode:['ladder','fsrs']};
    const valid=(field,v)=>{
      if(field in bounds){const n=Number(v);return v!==''&&v!=null&&typeof v!=='boolean'&&Number.isFinite(n)&&n>=bounds[field][0]&&n<=bounds[field][1];}
      if(field in enums)return enums[field].includes(String(v));
      if(field==='advanceAfterRating')return typeof v==='boolean'||v==='1'||v==='0'||v===1||v===0;
      return false;
    };
    ['desiredRetention','dailyCap','maximumInterval','learningInSession','advanceAfterRating','reviewMode','ladderStep1Days','ladderStep2Days'].forEach(field=>{if(!(field in incoming)||!valid(field,incoming[field]))return;const remoteAt=Number(remoteStamps[field]||0),localAt=Number(stamps[field]||0);if(remoteAt>=localAt){base[field]=incoming[field];if(remoteAt>0)stamps[field]=remoteAt;}});
    state.fsrsPreferences=base;state.fsrsPreferencesAt=stamps;
  }
  function nkSyncPracticeCheckpoint(value){
    if(typeof nkNormalizeCheckpoint==='function')return nkNormalizeCheckpoint(value);
    if(!value||!value.sessionId||!Array.isArray(value.sessionQuestionIds)||!value.sessionQuestionIds.length)return null;
    return {...value,sessionId:String(value.sessionId),sessionQuestionIds:value.sessionQuestionIds.map(String),answers:{...(value.answers||{})},submitted:{...(value.submitted||{})},questionTimes:{...(value.questionTimes||{})},pendingFsrsRatings:{...(value.pendingFsrsRatings||{})},questionUpdates:{...(value.questionUpdates||{})}};
  }
  function nkSyncTerminalLifecycle(value){return ['submitted','completed','discarded'].includes(String(value||''));}
  function nkSyncMembership(checkpoint){return String(checkpoint?.membershipHash||(typeof nkCheckpointMembership==='function'?nkCheckpointMembership(checkpoint?.sessionQuestionIds||[]):(checkpoint?.sessionQuestionIds||[]).join('\u001f')));}
  function nkPracticeConflict(local,remote,type){state.normalPracticeConflict={type,local,remote,detectedAt:Date.now()};nkSyncMeta.lastError='A saved Practice session has mismatched question membership and needs attention on this device.';return local;}
  function nkMergePracticeCheckpoint(incoming){
    const remote=nkSyncPracticeCheckpoint(incoming);if(!remote)return null;
    // Both copies are closed markers of the same long-finished session: nothing to merge.
    if(typeof nkClosedCheckpoints!=='undefined'&&nkClosedCheckpoints.has(remote)){const mine=(state.normalPracticeCheckpoints||[]).find(item=>String(item?.sessionId)===remote.sessionId);if(mine&&nkClosedCheckpoints.has(mine)&&mine.membershipHash===remote.membershipHash)return mine;}
    const checkpoints=typeof nkNormalizePracticeCheckpoints==='function'?nkNormalizePracticeCheckpoints(state.normalPracticeCheckpoints,state.normalPracticeCheckpoint):[...(state.normalPracticeCheckpoints||[]),state.normalPracticeCheckpoint].filter(Boolean);
    const local=nkSyncPracticeCheckpoint(checkpoints.find(item=>String(item.sessionId)===String(remote.sessionId)));
    if(!local){checkpoints.push(remote);state.normalPracticeCheckpoints=checkpoints;state.normalPracticeCheckpoint=typeof nkLatestPracticeCheckpoint==='function'?nkLatestPracticeCheckpoint(checkpoints):remote;return remote;}
    if(local.sessionQuestionIds.length!==remote.sessionQuestionIds.length||local.sessionQuestionIds.some((id,index)=>id!==remote.sessionQuestionIds[index])){nkPracticeConflict(local,remote,'membership-mismatch');return local;}
    const ids=[...local.sessionQuestionIds],answers={},submitted={},questionTimes={},pendingFsrsRatings={},questionUpdates={},learningQueue={},roundHistory={};
    const rounds=(cp,id)=>Array.isArray(cp.roundHistory?.[id])?cp.roundHistory[id].length:0;
    ids.forEach(id=>{
      const lu=local.questionUpdates?.[id]||{},ru=remote.questionUpdates?.[id]||{},lr=rounds(local,id),rr=rounds(remote,id);
      // A due-review learning card reopened for another round: the copy with more rounds
      // is the newer one and owns the live answer; an older round's answer never merges in.
      const remoteNewer=rr!==lr?rr>lr:Number(ru.revision||0)>Number(lu.revision||0)||(Number(ru.revision||0)===Number(lu.revision||0)&&Number(ru.updatedAt||0)>Number(lu.updatedAt||0));
      const preferred=remoteNewer?remote:local,fallback=remoteNewer?local:remote;
      if(preferred.answers?.[id]!=null)answers[id]=preferred.answers[id];else if(lr===rr&&fallback.answers?.[id]!=null)answers[id]=fallback.answers[id];
      if(lr!==rr?preferred.submitted?.[id]:(local.submitted?.[id]||remote.submitted?.[id]))submitted[id]=true;
      questionTimes[id]=lr!==rr?Number(preferred.questionTimes?.[id]||0):Math.max(Number(local.questionTimes?.[id]||0),Number(remote.questionTimes?.[id]||0));
      if(Math.max(lr,rr))roundHistory[id]=JSON.parse(JSON.stringify(preferred.roundHistory?.[id]||fallback.roundHistory?.[id]));
      const queued=preferred.learningQueue?.[id]||(lr===rr?fallback.learningQueue?.[id]:null);
      if(queued&&submitted[id])learningQueue[id]={...queued};
      const pending=preferred.pendingFsrsRatings?.[id]||(Number(lu.revision||0)===0&&Number(ru.revision||0)===0?fallback.pendingFsrsRatings?.[id]:null);
      if(pending&&!(state.attempts?.[id]||[]).some(a=>!a.isUndo&&!a.isRatingRevision&&String(a.id)===String(pending.id)))pendingFsrsRatings[id]=pending;
      questionUpdates[id]=remoteNewer?ru:lu;
    });
    const localTerminal=nkSyncTerminalLifecycle(local.lifecycle),remoteTerminal=nkSyncTerminalLifecycle(remote.lifecycle),latest=Number(remote.updatedAt||0)>Number(local.updatedAt||0)?remote:local;
    const lifecycle=localTerminal&&!remoteTerminal?local.lifecycle:remoteTerminal&&!localTerminal?remote.lifecycle:latest.lifecycle;
    // The live round 2+ (roundPass): the copy further along (higher round) owns it; equal rounds keep the newer copy's.
    const passRound=cp=>Number(cp.roundPass?.round)>=2&&Array.isArray(cp.roundPass?.ids)?Number(cp.roundPass.round):1;
    const passOwner=passRound(remote)!==passRound(local)?(passRound(remote)>passRound(local)?remote:local):latest;
    const pass=passRound(passOwner)>=2?{round:passRound(passOwner),ids:passOwner.roundPass.ids.map(String).filter(id=>ids.includes(id))}:null;
    const learning={...(Object.keys(learningQueue).length?{learningQueue}:{}),...(Object.keys(roundHistory).length?{roundHistory}:{}),...(pass&&pass.ids.length?{roundPass:pass}:{})};
    const merged={...latest,sessionQuestionIds:ids,membershipHash:nkSyncMembership(local),answers,submitted,questionTimes,pendingFsrsRatings,questionUpdates,lifecycle,terminalAt:Math.max(Number(local.terminalAt||0),Number(remote.terminalAt||0))||null,updatedAt:Math.max(Number(local.updatedAt||0),Number(remote.updatedAt||0))};
    delete merged.learningQueue;delete merged.roundHistory;delete merged.roundPass;Object.assign(merged,learning);
    const index=checkpoints.findIndex(item=>String(item.sessionId)===String(merged.sessionId));if(index<0)checkpoints.push(merged);else checkpoints[index]=merged;
    state.normalPracticeCheckpoints=checkpoints;state.normalPracticeCheckpoint=typeof nkLatestPracticeCheckpoint==='function'?nkLatestPracticeCheckpoint(checkpoints):merged;
    if(state.activeSession&&typeof nkNormalPracticeSession==='function'&&nkNormalPracticeSession(state.activeSession)&&String(state.activeSession.id)===String(merged.sessionId)){
      if(nkSyncTerminalLifecycle(merged.lifecycle))state.activeSession=null;
      else{
        state.activeSession={...state.activeSession,questionIds:[...ids],sessionQuestionIds:[...ids],answers:{...answers},submitted:{...submitted},questionTimes:{...questionTimes},pendingRating:{...pendingFsrsRatings},index:Math.max(0,Math.min(ids.length-1,Number(merged.position?.index)||0)),lifecycle:merged.lifecycle,learningQueue:JSON.parse(JSON.stringify(learning.learningQueue||{})),roundHistory:JSON.parse(JSON.stringify(learning.roundHistory||{}))};
        if(learning.roundPass)state.activeSession.roundPass=JSON.parse(JSON.stringify(learning.roundPass));else delete state.activeSession.roundPass;
      }
    }
    delete state.normalPracticeConflict;return merged;
  }
  function nkCheckpointFromLegacyCloudSession(payload,updatedAt){
    if(!payload||payload.mode!=='practice'||payload.studyModuleId)return null;
    const origin=String(payload.originRoute||payload.context||payload.title||'').toLowerCase();if(/(fsrs|spaced|review|wrong|bookmark)/.test(origin))return null;
    const existing=(state.normalPracticeCheckpoints||[]).find(item=>String(item.sessionId)===String(payload.id))||state.normalPracticeCheckpoint;
    if(typeof nkCheckpointFromSession==='function')return nkCheckpointFromSession(payload,existing,String(payload.lifecycle||'active'));
    const ids=(payload.sessionQuestionIds?.length?payload.sessionQuestionIds:payload.questionIds||[]).map(String);return {version:1,sessionId:String(payload.id),sessionQuestionIds:ids,membershipHash:ids.join('\u001f'),context:payload.practiceContext||{},position:{index:Number(payload.index||0),currentQuestionId:String(payload.questionIds?.[Number(payload.index)||0]||'')},answers:payload.answers||{},submitted:payload.submitted||{},questionTimes:payload.questionTimes||{},pendingFsrsRatings:payload.pendingRating||{},questionUpdates:{},lifecycle:String(payload.lifecycle||'active'),updatedAt:Number(updatedAt||Date.now())};
  }
  // Synced ids end up inside inline onclick handlers; refuse records whose
  // id-like fields could break out of a quoted handler argument.
  const NK_SYNC_UNSAFE=/['"`<>\\]/;
  function nkSyncIdsSafe(value,key='',depth=0){
    if(depth>6)return false;
    if(value==null)return true;
    const idKey=/^(id|.*Id|qid|makeupFor|ratingOf|originRoute)$/.test(key),idsKey=/(?:Ids|^ids)$/.test(key);
    if(typeof value==='string')return !(idKey||idsKey)||!NK_SYNC_UNSAFE.test(value);
    if(Array.isArray(value))return value.every(item=>nkSyncIdsSafe(item,idsKey?key:'',depth+1));
    if(typeof value==='object')return Object.entries(value).every(([k,v])=>!NK_UNSAFE_KEY.test(k)&&!NK_SYNC_UNSAFE.test(k)&&nkSyncIdsSafe(v,k,depth+1));
    return true;
  }
  function nkTrimSyncedList(list,stampOf,keep=sorted=>sorted.slice(-100)){
    if(!Array.isArray(list)||list.length<=100)return Array.isArray(list)?list:[];
    return keep([...list].sort((a,b)=>(stampOf(a)-stampOf(b))||String(a?.id||'').localeCompare(String(b?.id||''))));
  }
  function nkApplyCloudEnvelope(remote){
    // Highlights, preferences, and modules merge across devices so concurrent edits survive.
    const perDevice=['preferences','modules','attempts','practiceSessions','highlights','notStudied','scheduledMocks'].includes(remote.kind);
    const winner=perDevice?remote:nkChooseWinner(remote);
    if(!nkWinnerMatches(winner,remote))return false;
    const active=winner.payload!==undefined?winner:remote;
    const payload=active.deleted?null:nkJson(active.payload,null),id=active.entityId;
    if(NK_UNSAFE_KEY.test(String(id??''))||NK_SYNC_UNSAFE.test(String(id??''))||!nkSyncIdsSafe(payload)){console.warn('Skipped unsafe synced record',active.kind);return false;}
    const isLatest=['preferences','modules'].includes(active.kind)?nkWinnerMatches(nkChooseWinner(active),active):true;
    if(active.kind==='attempts'&&payload?.attempt?.id){
      const qid=String(payload.qid),attempt=payload.attempt;
      if(NK_UNSAFE_KEY.test(qid))return false;
      if(attempt.isRatingRevision&&(!attempt.ratingOf||![2,3,4].includes(Number(attempt.rating))))return false;
      const bucket=attempt.isRatingRevision?(state.fsrsRatingRevisions=state.fsrsRatingRevisions||{}):state.attempts;
      const list=Array.isArray(bucket[qid])?bucket[qid]:[];
      if(!list.some(a=>String(a.id)===String(attempt.id))){bucket[qid]=[...list,typeof nkSlimAttempt==='function'?nkSlimAttempt(attempt):attempt].sort((a,b)=>Number(a.at||0)-Number(b.at||0));nkPullTouched.add(qid);}
    }
    else if(active.kind==='bookmarks'){if(active.deleted||!payload?.active)delete state.bookmarks[id];else state.bookmarks[id]={addedAt:Number(active.updatedAt),updatedAt:Number(active.updatedAt)};}
    else if(active.kind==='notes'&&payload&&typeof payload.text==='string'){
      state.questionNotes=state.questionNotes||{};
      const prior=state.questionNotes[id],parts=Array.isArray(prior?.blocks)?{blocks:prior.blocks,blocksAt:Number(prior.blocksAt||0)}:{};
      state.questionNotes[id]={...parts,text:payload.text.slice(0,2000),updatedAt:Number(active.updatedAt),deleted:Boolean(payload.deleted)};
    }
    else if(active.kind==='noteBlocks'&&payload&&Array.isArray(payload.blocks)){
      state.questionNotes=state.questionNotes||{};
      const prior=state.questionNotes[id],incoming=typeof nkNoteSanitizeBlocks==='function'?nkNoteSanitizeBlocks(payload.blocks):[],blocks=typeof nkNoteKeepVoice==='function'?nkNoteKeepVoice(prior,incoming):incoming;
      const text=blocks.filter(block=>block.type==='text').map(block=>block.text).join('\n\n').slice(0,2000);
      state.questionNotes[id]=prior?{...prior,blocks,blocksAt:Number(active.updatedAt)}:{text,updatedAt:Number(active.updatedAt),deleted:Boolean(payload.deleted),blocks,blocksAt:Number(active.updatedAt)};
    }
    else if(active.kind==='noteVoice'&&payload&&typeof nkNoteApplyVoice==='function'){state.questionNotes=state.questionNotes||{};nkNoteApplyVoice(id,payload,Number(active.updatedAt));}
    else if(active.kind==='tests'&&payload&&typeof payload==='object'){const test=typeof nkSafeTest==='function'?nkSafeTest(payload):payload;const index=(state.tests||[]).findIndex(x=>String(x.id)===id);if(index<0)state.tests.push(test);else state.tests[index]=test;}
    else if(active.kind==='savedMocks'){
      const list=Array.isArray(state.savedMocks)?state.savedMocks:[],index=list.findIndex(x=>String(x.id)===id);
      if(active.deleted){if(index>=0)list.splice(index,1);}
      else if(payload&&payload.id&&Array.isArray(payload.questionIds)&&payload.questionIds.length){const mock={...payload,name:String(payload.name||'Timed test').slice(0,80),questionIds:payload.questionIds.map(String)};if(index<0)list.push(mock);else list[index]=mock;}
      state.savedMocks=list;
    }
    else if(active.kind==='modules'){
      const list=Array.isArray(state.studyModules)?state.studyModules:[],index=list.findIndex(x=>String(x.id)===id),local=index>=0?list[index]:null;
      if(active.deleted){if(isLatest&&index>=0)list.splice(index,1);}
      else if(payload){
        let merged=null;
        if(local&&String(local.syncEpoch||'')===String(payload.syncEpoch||'')){
          const submitted={...(local.submitted||{}),...(payload.submitted||{})},answers={...(local.answers||{}),...(payload.answers||{})},questionTimes={...(local.questionTimes||{})};
          Object.entries(payload.questionTimes||{}).forEach(([qid,time])=>{if(NK_UNSAFE_KEY.test(qid))return;questionTimes[qid]=Math.max(Number(questionTimes[qid]||0),Number(time||0));});
          const completedQuestionIds=[...new Set([...(local.completedQuestionIds||[]),...(payload.completedQuestionIds||[]),...Object.keys(submitted).filter(qid=>submitted[qid])])];
          const base=nkEntityTimestamp(payload)>=nkEntityTimestamp(local)?payload:local;
          merged={...base,submitted,answers,questionTimes,completedQuestionIds,isCompleted:Boolean(local.isCompleted||payload.isCompleted),completedAt:Math.max(Number(local.completedAt||0),Number(payload.completedAt||0))||null};
        }else if(isLatest){
          merged=payload;
        }
        if(merged){if(index<0)list.push(merged);else list[index]=merged;}
      }state.studyModules=list;
    }
    else if(active.kind==='practiceSessions'&&payload)nkMergePracticeCheckpoint(payload);
    else if(active.kind==='highlights'&&payload&&Array.isArray(payload.items)&&typeof nkHlMergeItems==='function'){
      state.questionHighlights=state.questionHighlights&&typeof state.questionHighlights==='object'?state.questionHighlights:{};
      const prior=state.questionHighlights[id];
      state.questionHighlights[id]={items:nkHlMergeItems(prior?.items,payload.items)};
    }
    else if(active.kind==='notStudied'&&payload&&typeof nkNsMergeEntry==='function'){if(nkNsMergeEntry(id,payload))nkPullTouched.add(String(id));}
    else if(active.kind==='abandoned'&&payload&&typeof nkAbMergeEntry==='function'){
      // Leaving a session takes its answers out of their cards.
      if(nkAbMergeEntry(payload))Object.entries(state.attempts||{}).forEach(([qid,list])=>{if(Array.isArray(list)&&list.some(a=>String(a?.sessionId||'')===id))nkPullTouched.add(qid);});
    }
    else if(active.kind==='scheduledMocks'&&payload&&typeof nkSchedMergeEntry==='function')nkSchedMergeEntry(payload);
    else if(active.kind==='sessions'){
      const legacy=nkCheckpointFromLegacyCloudSession(payload,active.updatedAt);
      if(legacy)nkMergePracticeCheckpoint(legacy);
      else if(active.deleted){nkSyncMeta.known.activeSession=false;if(state.activeSession&&!((typeof nkNormalPracticeSession==='function')&&nkNormalPracticeSession(state.activeSession)))state.activeSession=null;}
      else if(nkSyncSessionShapeOk(payload)){nkSyncMeta.known.activeSession=true;state.activeSession={...payload,id:String(payload.id),questionIds:payload.questionIds.map(String),index:Math.max(0,Math.min(payload.questionIds.length-1,Number(payload.index)||0))};}
    }
    else if(active.kind==='preferences'&&payload){if(isLatest&&payload.activeSubject&&payload.activeSubject!==activeSubject&&typeof SUBJECT_BY_NAME!=='undefined'&&SUBJECT_BY_NAME[payload.activeSubject])applySubject(payload.activeSubject);if(payload.studyStartedAt)state.studyStartedAt=state.studyStartedAt?Math.min(Number(state.studyStartedAt),Number(payload.studyStartedAt)):Number(payload.studyStartedAt);nkMergeFsrsPreferences(payload.fsrsPreferences,payload.fsrsPreferencesAt);nkMergeFsrsReviewEligible(payload.fsrsReviewEligible,active.updatedAt);}
    if(typeof nkFsrsPruneCommittedPending==='function')nkFsrsPruneCommittedPending();
    // Received revisions are already synchronized; do not echo them as new edits.
    if(isLatest)nkSyncMeta.localHashes[nkWinnerKey(active)]=nkHash({deleted:active.deleted,payload:active.payload});
    return true;
  }
  // What a pull can change, without the answers and the review cards built from them: those are
  // tracked one by one in nkPullTouched, because years of them are too much to compare on every pull.
  function nkMergeView(){return nkStable({state:{...state,attempts:0,reviews:0},activeSubject});}
  async function nkPullCloud(token,since=0){
    let count=0;nkCloudMergeChanged=false;nkPullTouched=new Set();
    const apply=callback=>{
      const before=nkMergeView();nkCloudApplying=true;
      try{callback();}finally{nkCloudApplying=false;}
      if(before!==nkMergeView())nkCloudMergeChanged=true;
    };
    const rebuild=()=>{
      if(!nkPullTouched.size)return;
      nkCloudMergeChanged=true;nkRebuildReviews(nkPullTouched);nkPullTouched=new Set();
    };
    // A pull of recent edits mostly returns what this device already has, its own uploads included.
    const fresh=doc=>{
      if(!since||nkSyncMeta.localHashes[nkWinnerKey(doc)]!==nkHash({deleted:doc.deleted,payload:doc.payload}))return true;
      if(doc.kind!=='attempts')nkChooseWinner(doc);return false;
    };
    // A full download can outlast one visit or the day's read allowance, so each page is saved with
    // its place and the next pull goes on from there.
    let resume=since?null:nkSyncMeta.pullResume;
    if(!since&&(!resume||resume.uid!==nkAuth.uid||resume.kinds!==NK_SYNC_KINDS.join()||Date.now()-Number(resume.startedAt||0)>NK_PULL_RESUME_FOR||Number(state.stateRevision||0)<Number(resume.revision||0)))
      resume={uid:nkAuth.uid,kinds:NK_SYNC_KINDS.join(),startedAt:Date.now(),index:0,after:null};
    for(const [index,kind] of NK_SYNC_KINDS.entries()){
      if(resume&&index<resume.index)continue;
      await nkPullKind(kind,token,since,resume&&index===resume.index?resume.after:null,(page,after)=>{
        const docs=page.filter(fresh);
        if(docs.length||!since)apply(()=>{
          docs.forEach(doc=>{nkApplyCloudEnvelope(doc);count++;});
          if(kind==='tests')state.tests=nkTrimSyncedList(state.tests,x=>Number(x?.createdAt||0),typeof nkKeepTests==='function'?nkKeepTests:undefined);
          else if(kind==='savedMocks')state.savedMocks=nkTrimSyncedList(state.savedMocks,nkEntityTimestamp);
          else if(kind==='modules')state.studyModules=nkTrimSyncedList(state.studyModules,nkEntityTimestamp);
        });
        if(!resume||!after)return;
        rebuild();nkCloudApplying=true;
        try{if(saveState()===false)throw new Error('downloaded progress could not be saved locally');}finally{nkCloudApplying=false;}
        nkSyncMeta.pullResume=resume={...resume,index,after,revision:Number(state.stateRevision||0)};nkSaveSyncMeta();
      });
    }
    if(resume){
      nkSyncMeta.pullResume=resume;
      // The full read is also the check that every answered question has its card.
      Object.keys(state.attempts||{}).forEach(qid=>{if(!state.reviews?.[qid]&&(typeof nkFsrsActiveAttempts!=='function'||nkFsrsActiveAttempts(qid).length))nkPullTouched.add(qid);});
    }
    rebuild();
    if(count||!since)apply(()=>{if(typeof nkNormalizeStudyModules==='function')nkNormalizeStudyModules();});
    nkSyncMeta.known.bookmarks=Object.keys(state.bookmarks||{});
    nkSyncMeta.known.modules=(state.studyModules||[]).map(module=>String(module.id));
    nkSyncMeta.known.savedMocks=(state.savedMocks||[]).map(mock=>String(mock.id));
    return count;
  }
  function nkCloudRenderStatus(){
    const status=document.querySelector?.('[data-nk-cloud-status]');if(status)status.textContent=nkCloudStatusCopy();
    const dot=document.querySelector?.('.nk-cloud-dot');if(dot)dot.className='nk-cloud-dot '+(nkSyncMeta.status==='error'?'is-error':navigator.onLine?'is-online':'');
    const detail=document.querySelector?.('.nk-cloud-error');if(detail){detail.hidden=!nkSyncMeta.lastError;const message=detail.querySelector('p');if(message)message.textContent=nkSyncMeta.lastError||'';}
  }
  async function nkInitialCloudSync(){
    if(!localStorage.getItem(NK_PRE_CLOUD_BACKUP)){const raw=localStorage.getItem(LS_KEY);if(raw)localStorage.setItem(NK_PRE_CLOUD_BACKUP,raw);}
    nkCloudReady=false;
    const result=await nkCloudSync(true);
    if(!result)throw new Error(nkSyncMeta.lastError||'Cloud synchronization failed.');
    nkCloudReady=true;nkCaptureCloudChanges();
  }
  let nkCloudAutoAt=0,nkCloudAutoFailures=0;
  async function nkCloudSync(initial=false,silent=false,pushOnly=false){
    if(nkCloudBusy||nkCloudResetting||!nkAuth||!nkCloudConfigured())return false;
    if(window.NKStore?.recovering)return false;
    if(pushOnly&&(initial||nkSyncMeta.needsInitialPull))pushOnly=false;
    if(!pushOnly)nkCloudAutoAt=Date.now();
    clearTimeout(nkCloudTimer);nkCloudBusy=true;nkSyncMeta.status='syncing';nkCloudRenderStatus();
    let stage='authentication';
    try{
      const token=await nkRefreshAuth();
      stage='Firebase project';
      const projectId=await nkResolveFirebaseProjectId();
      if(!projectId)throw new Error('Firebase project ID is unavailable.');
      stage='account reset check';
      const resetCleared=await nkEnsureAccountGeneration(token);
      nkCaptureCloudChanges();
      stage='download';
      const pullStarted=Date.now(),since=pushOnly||resetCleared?0:nkPullSince(initial,silent);
      const pulled=pushOnly?0:await nkPullCloud(token,since);
      const changed=resetCleared||(!pushOnly&&nkCloudMergeChanged);
      if(saveState()===false)throw new Error('merged state could not be saved locally');
      // Only once the merged progress is saved: a pull that was lost must be read again.
      if(!pushOnly){const began=since?pullStarted:Number(nkSyncMeta.pullResume?.startedAt||pullStarted);delete nkSyncMeta.pullResume;nkSyncMeta.lastPullAt=began;nkSyncMeta.pulledRevision=Number(state.stateRevision||0);nkSyncMeta.pullKinds=NK_SYNC_KINDS.join();if(!since)nkSyncMeta.fullPullAt=began;}
      if(initial)nkCloudReady=true;
      const firstPull=Boolean(nkSyncMeta.needsInitialPull);
      if(firstPull)nkSyncMeta.needsInitialPull=false;
      if(initial||firstPull)nkCaptureCloudChanges();
      stage='upload';
      const pushed=await nkPushOutbox(token);
      nkSyncMeta.lastSyncAt=Date.now();nkSyncMeta.status='synced';nkSyncMeta.lastError='';nkSaveSyncMeta();if(changed)render();
      if(typeof nkNoteAssetsSyncSoon==='function')nkNoteAssetsSyncSoon();
      return {pulled,pushed};
    }catch(error){
      nkSyncMeta.status=navigator.onLine?'error':'offline';
      nkSyncMeta.lastError=`${stage}: ${String(error.message||error)}`;
      nkSaveSyncMeta();
      if(!initial&&!silent){
        const detail=nkSyncMeta.lastError.slice(0,220);
        showToast(navigator.onLine?`Sync paused: ${detail}`:'Offline. Changes will sync when connected.','bad');
      }
      return false;
    }
    finally{nkCloudBusy=false;nkSaveSyncMeta();nkCloudRenderStatus();if(nkSyncMeta.status==='synced'&&Object.keys(nkSyncMeta.outbox).length)nkScheduleCloudFlush();}
  }
  // The shared stateful-button helper lives in interaction_polish.js; isolated harnesses run without it.
  function nkSyncButton(button,next,label){if(typeof nkButtonState==='function')nkButtonState(button,next,label);else if(button)button.disabled=next==='loading';}
  async function nkCloudSyncNow(){
    if(!nkAuth){showToast('Sign in to synchronize.','bad');return;}
    const button=()=>document.querySelector('.nk-cloud-sync-btn');
    nkSyncButton(button(),'loading','Syncing');
    const result=await nkCloudSync(false);
    if(result)nkSyncButton(button(),'success','Synced');
    else nkSyncButton(button(),nkSyncMeta.status==='synced'?'idle':'error');
  }
  function nkCloudStatusCopy(){if(state.normalPracticeConflict)return 'Practice conflict · resume or discard on this device';if(!navigator.onLine)return 'Offline · changes stay on this device';if(nkCloudBusy||nkSyncMeta.status==='syncing')return 'Synchronizing…';if(nkSyncMeta.status==='error')return `Sync paused · ${String(nkSyncMeta.lastError||'tap Sync now').slice(0,140)}`;if(nkSyncMeta.lastSyncAt)return `Synced ${fmtDate(nkSyncMeta.lastSyncAt)}`;return 'Ready to synchronize';}
  function nkCloudAccountCard(){
    const installed=location.hostname==='qbank.local'||window.QBankShell||navigator.standalone||window.matchMedia?.('(display-mode: standalone)').matches;
    const pwa=location.hostname==='qbank.local'||window.QBankShell?'Android app':/iPhone|iPad|iPod/.test(navigator.userAgent||'')||navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1?'Install from Safari with Share → Add to Home Screen.':'Install from your browser’s menu.';
    const install=installed?'':`<p class="nk-cloud-install">${esc(pwa)}</p>`;
    if(!nkCloudConfigured())return `<section class="nk-settings-group"><div class="nk-kicker">Cross-device</div><div class="card pad nk-cloud-card"><div class="section-title"><span>QBank Sync</span><span class="sub">Not configured</span></div><p class="small-muted">This build keeps all progress locally. Add the Firebase public configuration to enable secure account sync.</p></div></section>${install}`;
    if(!nkAuth){
      const form=nkAuthView==='create-email'?`<form class="nk-auth-step" onsubmit="window.QB.nkCloudAuthNext();return false"><div class="nk-auth-step-label">CREATE ACCOUNT · 1 OF 2</div><h3>Start with your email</h3><p class="small-muted">We’ll use this address for your private cross-device sync account.</p><label>Email<input id="nk-cloud-create-email" type="email" autocomplete="email" inputmode="email" value="${esc(nkPendingCreateEmail)}" placeholder="you@example.com" required></label><button class="primary-btn nk-auth-submit" type="submit">Next</button><button class="nk-auth-link" type="button" onclick="window.QB.nkCloudAuthBack()">Back to sign in</button></form>`:
        nkAuthView==='create-password'?`<form class="nk-auth-step" onsubmit="window.QB.nkCloudAuthenticate('create');return false"><div class="nk-auth-step-label">CREATE ACCOUNT · 2 OF 2</div><h3>Create a password</h3><p class="small-muted nk-auth-email">${esc(nkPendingCreateEmail)}</p><label>Password<input id="nk-cloud-create-password" type="password" autocomplete="new-password" minlength="6" placeholder="At least 6 characters" required></label><label>Confirm password<input id="nk-cloud-confirm-password" type="password" autocomplete="new-password" minlength="6" placeholder="Type your password again" required></label><button class="primary-btn nk-auth-submit" type="submit">Create account</button><button class="nk-auth-link" type="button" onclick="window.QB.nkCloudAuthBack()">Back</button></form>`:
        `<form class="nk-auth-step" onsubmit="window.QB.nkCloudAuthenticate('signin');return false"><div class="nk-auth-step-label">CROSS-DEVICE SYNC</div><h3>Sign in to QBank</h3><p class="small-muted">Use the same account on Android and iPad. Your existing progress is backed up before its first merge.</p><label>Email<input id="nk-cloud-email" type="email" autocomplete="username" inputmode="email" value="${esc(nkSignInEmail)}" placeholder="you@example.com" required></label><label>Password<input id="nk-cloud-password" type="password" autocomplete="current-password" minlength="6" placeholder="Your password" required></label><button class="primary-btn nk-auth-submit" type="submit">Sign in</button><div class="nk-auth-create-prompt"><span>New to QBank Sync?</span><button class="nk-auth-link" type="button" onclick="window.QB.nkCloudAuthStartCreate()">Create account</button></div></form>`;
      return `<section class="nk-settings-group"><div class="nk-kicker">Cross-device</div><div class="card pad nk-cloud-card"><div class="section-title"><span>QBank Sync</span><span class="sub">Private account</span></div>${form}</div></section>${install}`;
    }
    return `<section class="nk-settings-group"><div class="nk-kicker">Cross-device</div><div class="card pad nk-cloud-card"><div class="nk-cloud-user"><span class="nk-cloud-dot ${nkSyncMeta.status==='error'?'is-error':navigator.onLine?'is-online':''}"></span><div><strong>${esc(nkAuth.email||'QBank account')}</strong><small data-nk-cloud-status>${esc(nkCloudStatusCopy())}</small></div></div><details class="nk-cloud-error" ${nkSyncMeta.lastError?'':'hidden'}><summary>Sync error details</summary><p>${esc(nkSyncMeta.lastError||'')}</p></details><p class="small-muted">Attempts, bookmarks, tests, modules, active sessions, review eligibility and study preferences merge without replacing newer device data.</p><div class="nk-cloud-actions">${nkCloudBusy?'<button class="primary-btn nk-cloud-sync-btn" onclick="window.QB.nkCloudSyncNow()" data-nk-label="Sync now" data-nk-state="loading" aria-busy="true" disabled><span class="nk-sb-icon" aria-hidden="true"></span><span class="nk-sb-label">Syncing</span></button>':'<button class="primary-btn nk-cloud-sync-btn" onclick="window.QB.nkCloudSyncNow()">Sync now</button>'}<button onclick="window.QB.nkCloudSignOut()">Sign out</button><button class="nk-reset-account-btn" onclick="window.QB.resetProgress()">Reset account progress</button></div></div></section>${install}`;
  }
  function nkCloudAutoSync(){
    if(!nkAuth||!nkCloudConfigured()||!navigator.onLine||nkCloudBusy||nkCloudResetting)return;
    if(document.visibilityState==='hidden')return;
    // Every pull reads each synced document, and focus, visibility and the timer
    // often fire together: one automatic sync a minute, backing off after errors.
    if(Date.now()-nkCloudAutoAt<Math.min(3600000,60000*2**nkCloudAutoFailures))return;
    nkCloudAutoAt=Date.now();
    Promise.resolve(nkCloudSync(false,true)).then(()=>{nkCloudAutoFailures=nkSyncMeta.status==='error'?Math.min(nkCloudAutoFailures+1,6):0;},()=>{nkCloudAutoFailures=Math.min(nkCloudAutoFailures+1,6);});
  }
  function nkStartCloudAutoSync(){
    clearInterval(nkCloudInterval);
    nkCloudInterval=setInterval(nkCloudAutoSync,300000);
  }
  async function nkCloudInit(){
    window.addEventListener('online',()=>{nkCloudAutoAt=0;nkCloudAutoFailures=0;nkCloudAutoSync();});
    window.addEventListener('offline',()=>{nkSyncMeta.status='offline';nkSaveSyncMeta();nkCloudRenderStatus();});
    window.addEventListener('focus',nkCloudAutoSync);
    document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')nkCloudAutoSync();});
    nkStartCloudAutoSync();
    if(nkAccountRecoveryError){showToast(nkAccountRecoveryError,'bad');return;}
    if(!nkAuth||!nkCloudConfigured())return;
    // Merge into the stored progress, not a boot state that is about to be replaced.
    if(window.NKStore?.ready)try{await window.NKStore.ready;}catch(_){}
    try{await nkInitialCloudSync();}catch(_){nkCloudReady=true;}
  }
/* NK_CROSS_DEVICE_SYNC_V1_END */
