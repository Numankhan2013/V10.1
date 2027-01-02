  /* NK_CONTINUE_PRACTICE_RESUME_V1_START */
  function nkPracticeCloseOverlays(){
    const close=()=>{document.getElementById('nk-session-review')?.remove();document.getElementById('qb-question-navigator')?.remove();if(typeof nkAbCloseSheet==='function')nkAbCloseSheet();};
    if(typeof nkAfterQuestionCommit==='function')nkAfterQuestionCommit(close);else close();
  }
  function nkPracticeResumeQuestion(id){
    return typeof nkFindStudyQuestion==='function' ? nkFindStudyQuestion(id) : (BY_ID?.[String(id)]||null);
  }
  function nkPracticeTerminal(s){return ['submitted','completed','discarded'].includes(String(s?.lifecycle||''));}
  function nkPracticeResumeEligible(s){
    if(!s||nkPracticeTerminal(s)||s.mode!=='practice'||s.studyModuleId)return false;
    const origin=[s.originRoute,s.context].filter(Boolean).join(' ').toLowerCase();
    const title=String(s.title||'').trim().toLowerCase();
    return !/(fsrs|spaced|review|wrong|bookmark)/.test(origin)&&!/^(fsrs review|due review|today['’]s review|review schedule|quick revision\b|bookmarked questions|wrong questions)/.test(title);
  }
  function nkPracticeSessionIds(s){
    const ids=Array.isArray(s?.sessionQuestionIds)&&s.sessionQuestionIds.length?s.sessionQuestionIds:s?.questionIds;
    return [...new Set((ids||[]).map(String))];
  }
  function nkPracticeCheckpoints(includeTerminal=false){
    const source=[...(Array.isArray(state.normalPracticeCheckpoints)?state.normalPracticeCheckpoints:[])];
    if(state.normalPracticeCheckpoint)source.push(state.normalPracticeCheckpoint);
    const byId=new Map();for(const raw of source){const cp=typeof nkNormalizeCheckpoint==='function'?nkNormalizeCheckpoint(raw):raw;if(!cp?.sessionId)continue;const old=byId.get(String(cp.sessionId));if(!old||Number(cp.updatedAt||0)>=Number(old.updatedAt||0))byId.set(String(cp.sessionId),cp);}
    const all=[...byId.values()].sort((a,b)=>Number(b.updatedAt||0)-Number(a.updatedAt||0));
    return includeTerminal?all:all.filter(cp=>!['submitted','completed','discarded'].includes(String(cp.lifecycle)));
  }
  function nkPracticeFindCheckpoint(sessionId){return nkPracticeCheckpoints(true).find(cp=>String(cp.sessionId)===String(sessionId))||null;}
  function nkPracticeStoreCheckpoint(checkpoint){
    const cp=typeof nkNormalizeCheckpoint==='function'?nkNormalizeCheckpoint(checkpoint):checkpoint;if(!cp?.sessionId)return false;
    const list=nkPracticeCheckpoints(true),index=list.findIndex(item=>String(item.sessionId)===String(cp.sessionId));if(index<0)list.push(cp);else list[index]=cp;
    cp.updatedAt=Math.max(Number(cp.updatedAt||0),...list.filter(item=>item!==cp).map(item=>Number(item.updatedAt||0)+1));
    state.normalPracticeCheckpoints=list;state.normalPracticeCheckpoint=cp;
    if(state.normalPracticeConflict?.type==='different-session')delete state.normalPracticeConflict;return true;
  }
  function nkPracticeBuildCheckpoint(session,lifecycle){
    const previous=nkPracticeFindCheckpoint(session.id);
    if(typeof nkCheckpointFromSession==='function')return nkCheckpointFromSession(session,previous,lifecycle);
    const ids=nkPracticeSessionIds(session),index=Math.max(0,Math.min(ids.length-1,Number(session.index)||0)),now=Date.now();
    return {version:1,sessionId:String(session.id),sessionQuestionIds:ids,context:{...(session.practiceContext||{}),...(session.originRoute&&session.originRoute!=='topics'?{originRoute:String(session.originRoute)}:{}),subject:String(session.practiceContext?.subject||''),bank:String(session.practiceContext?.bank||''),topicId:String(session.practiceContext?.topicId||''),title:String(session.practiceContext?.title||session.title||'Practice')},position:{index,currentQuestionId:String(session.questionIds?.[index]||ids[index]||'')},answers:{...(session.answers||{})},submitted:{...(session.submitted||{})},questionTimes:{...(session.questionTimes||{})},pendingFsrsRatings:{...(session.pendingRating||{})},questionUpdates:{...(previous?.questionUpdates||{})},...(session.learningQueue&&Object.keys(session.learningQueue).length?{learningQueue:JSON.parse(JSON.stringify(session.learningQueue))}:{}),...(session.roundHistory&&Object.keys(session.roundHistory).length?{roundHistory:JSON.parse(JSON.stringify(session.roundHistory))}:{}),...(Number.isInteger(session.learningReturnIndex)?{learningReturnIndex:session.learningReturnIndex}:{}),...(session.roundPass&&Array.isArray(session.roundPass.ids)?{roundPass:JSON.parse(JSON.stringify(session.roundPass))}:{}),startedAt:Number(session.startedAt||now),lastTick:Number(session.lastTick||now),elapsedMs:Number(session.elapsedMs||0),lifecycle,updatedAt:now,createdAt:Number(previous?.createdAt||session.startedAt||now)};
  }
  function nkPracticeCheckpoint(sessionId){
    if(sessionId)return nkPracticeFindCheckpoint(sessionId);
    return nkPracticeCheckpoints(false)[0]||null;
  }
  function nkPracticeSessionFromCheckpoint(checkpoint=nkPracticeCheckpoint()){
    if(!checkpoint||['submitted','completed','discarded'].includes(String(checkpoint.lifecycle)))return null;
    const ids=[...(checkpoint.sessionQuestionIds||[])].map(String),missing=ids.filter(id=>!nkPracticeResumeQuestion(id));
    if(!ids.length||missing.length){
      state.normalPracticeConflict={type:'missing-questions',sessionId:String(checkpoint.sessionId||''),missingQuestionIds:missing,detectedAt:Date.now()};
      if(typeof nkStorageError==='function')nkStorageError(`Practice ${checkpoint.sessionId} cannot resume because ${missing.length||ids.length} saved question ID${(missing.length||ids.length)===1?' is':'s are'} unavailable`);
      return null;
    }
    const savedOrigin=String(checkpoint.context?.originRoute||''),originRoute=['notes','question-search','dashboard','study-library','fsrs-insights','uworld'].includes(savedOrigin)?savedOrigin:'topics';
    const position=checkpoint.position||{},mapped=ids.indexOf(String(position.currentQuestionId||'')),index=mapped>=0?mapped:Math.max(0,Math.min(ids.length-1,Number(position.index)||0));
    return {id:String(checkpoint.sessionId),mode:'practice',title:String(checkpoint.context?.title||'Practice'),questionIds:[...ids],sessionQuestionIds:[...ids],index,
      answers:{...(checkpoint.answers||{})},submitted:{...(checkpoint.submitted||{})},startedAt:Number(checkpoint.startedAt||Date.now()),lastTick:Number(checkpoint.lastTick||Date.now()),
      elapsedMs:Number(checkpoint.elapsedMs||0),questionEnteredAt:Date.now(),questionTimes:{...(checkpoint.questionTimes||{})},pendingRating:{...(checkpoint.pendingFsrsRatings||{})},
      context:'normal',originRoute,practiceContext:{...(checkpoint.context||{}),questionIds:[...ids]},
      // Due-review learning rounds come back with the session (absent in older checkpoints).
      ...(checkpoint.learningQueue&&typeof checkpoint.learningQueue==='object'?{learningQueue:JSON.parse(JSON.stringify(checkpoint.learningQueue))}:{}),
      ...(checkpoint.roundHistory&&typeof checkpoint.roundHistory==='object'?{roundHistory:JSON.parse(JSON.stringify(checkpoint.roundHistory))}:{}),
      ...(Number.isInteger(checkpoint.learningReturnIndex)&&checkpoint.learningReturnIndex>=0&&checkpoint.learningReturnIndex<ids.length?{learningReturnIndex:checkpoint.learningReturnIndex}:{}),
      ...(checkpoint.roundPass&&Array.isArray(checkpoint.roundPass.ids)&&checkpoint.roundPass.ids.length?{roundPass:JSON.parse(JSON.stringify(checkpoint.roundPass))}:{}),
      lifecycle:String(checkpoint.lifecycle)==='active'?'paused':String(checkpoint.lifecycle)};
  }
  function nkPracticeIdentity(s){
    const ids=nkPracticeSessionIds(s),questions=ids.map(nkPracticeResumeQuestion).filter(Boolean);
    if(!questions.length)return null;
    const first=questions[0],subject=String(first.subject||s?.practiceContext?.subject||activeSubject||'');
    let bank=String(first.bank||s?.practiceContext?.bank||'');
    if(!bank&&typeof nkBankRecords==='function'){
      const owner=nkBankRecords(subject).find(r=>(r.questions||[]).some(q=>String(q.id)===String(first.id)));
      bank=String(owner?.bank||'');
    }
    const topicId=String(first.chapterId||s?.practiceContext?.topicId||'');
    const sameTopic=Boolean(topicId)&&questions.every(q=>String(q.subject||subject)===subject&&String(q.bank||bank)===bank&&String(q.chapterId||'')===topicId);
    return {subject,bank,topicId:sameTopic?topicId:'',title:sameTopic?(nkTopicTitleForQuestion(first)||first.chapter||s?.title||'Practice'):String(s?.title||'Practice'),questionIds:ids};
  }
  function nkPracticeCorrectionParent(s){
    const saved=String(s?.practiceContext?.correctionOf||'');if(saved)return saved;
    const context=String(s?.context||'');return context.startsWith('correction:')?context.slice('correction:'.length):'';
  }
  function nkPracticePrepareSession(s){
    if(!nkPracticeResumeEligible(s))return null;
    if(!Array.isArray(s.sessionQuestionIds)||!s.sessionQuestionIds.length)s.sessionQuestionIds=[...(s.questionIds||[])].map(String);
    const identity=nkPracticeIdentity(s);
    if(identity){
      const correctionOf=nkPracticeCorrectionParent(s);
      if(s.practiceContext?.topicId==='uworld-custom'){
        s.practiceContext={...s.practiceContext,subject:'UWorld',bank:'UWorld',topicId:'uworld-custom',title:String(s.practiceContext.title||s.title||identity.title),questionIds:[...identity.questionIds],...(correctionOf?{correctionOf}:{})};
      }else{
        s.practiceContext={subject:identity.subject,bank:identity.bank,topicId:identity.topicId,title:identity.title,questionIds:[...identity.questionIds],...(correctionOf?{correctionOf}:{})};
      }
    }
    return identity;
  }
  function nkPracticeRemainingIds(s){
    return nkPracticeSessionIds(s).filter(id=>!Boolean(s?.submitted?.[String(id)]));
  }
  function nkPracticeRecord(subject,bank){
    const records=typeof nkBankRecords==='function'?nkBankRecords(subject):[];
    return records.find(r=>String(r.bank||'')===String(bank||''))||records[0]||(SUBJECTS||[]).find(r=>String(r.subject||'')===String(subject||''))||null;
  }
  function nkPracticeTopicContext(subject,bank,topicId){
    const record=nkPracticeRecord(subject,bank);if(!record)return null;
    const topics=Array.isArray(record.topics)?record.topics:[],index=topics.findIndex(t=>String(t.id)===String(topicId));if(index<0)return null;
    const topic=topics[index],ids=(record.questions||[]).filter(q=>String(q.chapterId)===String(topic.id)).map(q=>String(q.id));
    return {record,topic,index,subject:String(record.subject||subject||''),bank:String(record.bank||bank||''),topicId:String(topic.id),title:String(topic.title||topic.name||'Topic'),questionIds:ids};
  }
  function nkPracticeNextTopic(context){
    if(!context?.topicId)return null;const current=nkPracticeTopicContext(context.subject,context.bank,context.topicId);if(!current)return null;
    const topic=current.record.topics?.[current.index+1];if(!topic)return null;
    return nkPracticeTopicContext(current.subject,current.bank,topic.id);
  }
  // Questions that accept no answer (incomplete source, UWorld diagram needed)
  // can never be "remaining" work, or Continue Practice would loop on them.
  function nkPracticeAnswerable(q){return Boolean(q)&&(typeof nkUworldEligible!=='function'||q.bank!=='UWorld'||nkUworldEligible(q))&&(typeof nkFsrsAnswerable!=='function'||nkFsrsAnswerable(q));}
  function nkPracticePendingIds(ids){return ids.filter(id=>!(typeof qAttempts==='function'&&qAttempts(id).length)&&nkPracticeAnswerable(nkPracticeResumeQuestion(id)));}
  // Resuming opens the next question still to answer: the place itself if it is open, else the next open one, wrapping round.
  function nkPracticeOpenIndex(ids,index,submitted){
    for(let i=0;i<ids.length;i++){const at=(index+i)%ids.length;if(!submitted?.[ids[at]])return at;}
    return index;
  }
  function nkTopicPracticeContinuation(subject,bank){
    const record=nkPracticeRecord(subject,bank);if(!record||String(record.bank||'')!==String(bank))return null;
    const matches=q=>q&&String(q.subject||'')===String(subject)&&String(q.bank||'')===String(bank);
    const describe=(sessionId,ids,position,submitted)=>{
      const index=nkPracticeOpenIndex(ids,Math.max(0,Math.min(ids.length-1,Number(position)||0)),submitted),q=nkPracticeResumeQuestion(ids[index]);
      const topic=(record.topics||[]).find(t=>String(t.id)===String(q?.chapterId));
      // Every question answered: nothing is left to resume there.
      if(!topic||ids.every(id=>submitted?.[id]))return null;
      return {topicId:String(topic.id),sessionId:String(sessionId),index,total:ids.length,
        answered:ids.filter(id=>Boolean(submitted?.[id])).length};
    };
    const live=state.activeSession,ids=nkPracticeSessionIds(live);
    if(nkPracticeResumeEligible(live)&&ids.length&&ids.every(id=>matches(nkPracticeResumeQuestion(id)))){
      const current=String(live.questionIds?.[Number(live.index)||0]||''),mapped=ids.indexOf(current);
      const result=describe(live.id,ids,mapped>=0?mapped:live.pausedIndex,live.submitted);
      if(result)return result;
    }
    for(const cp of nkPracticeCheckpoints(false)){
      const saved=(cp.sessionQuestionIds||[]).map(String);
      if(!saved.length||!saved.every(id=>matches(nkPracticeResumeQuestion(id))))continue;
      const mapped=saved.indexOf(String(cp.position?.currentQuestionId||''));
      const result=describe(cp.sessionId,saved,mapped>=0?mapped:cp.position?.index,cp.submitted);
      if(result)return result;
    }
    // Where you studied last, not the first topic of the book that was ever opened: the latest unfinished topic,
    // else the next unfinished one after the topic just completed. A timed test or a review touches many topics
    // at once and does not move the place.
    const topics=record.topics||[],stats=new Map(topics.map(t=>[String(t.id),{total:0,done:0,last:0}]));
    for(const q of record.questions||[]){
      const row=stats.get(String(q.chapterId));if(!row||!nkPracticeAnswerable(q))continue;
      row.total++;const list=qAttempts(q.id);if(!list.length)continue;row.done++;
      for(const a of list)if(!a.isUndo&&a.mode!=='exam'&&!['exam','fsrs-review'].includes(a.source))row.last=Math.max(row.last,Number(a.at)||0);
    }
    const remaining=t=>stats.get(String(t.id)),open=t=>remaining(t).done<remaining(t).total,latest=list=>list.reduce((best,t)=>!best||remaining(t).last>remaining(best).last?t:best,null);
    const place=latest(topics.filter(t=>remaining(t).last>0)),started=topics.filter(t=>remaining(t).done>0&&open(t));
    const topic=(place&&(open(place)?place:topics.slice(topics.indexOf(place)+1).find(open)))||latest(started)||topics.find(open);
    return topic?{topicId:String(topic.id),sessionId:null,remaining:remaining(topic).total-remaining(topic).done}:null;
  }
  function nkPracticeLatestCompletedContext(){
    const tests=(state.tests||[]).filter(t=>t?.kind==='practice'&&t.practiceContext?.topicId).sort((a,b)=>Number(b.createdAt||0)-Number(a.createdAt||0));
    return tests[0]?.practiceContext||null;
  }
  function nkPracticeContinuation(){
    const live=nkPracticeTerminal(state.activeSession)?null:state.activeSession;
    const saved=nkPracticeCheckpoints(false);
    if(saved.length>1)return {kind:'choices',checkpoints:saved,session:live&&nkPracticeResumeEligible(live)?live:null,context:nkPracticeIdentity(live)||null};
    if(nkPracticeResumeEligible(live)&&nkPracticeSessionIds(live).length&&live.lifecycle!=='paused'&&live.lifecycle!=='suspended'){
      const identity=nkPracticePrepareSession(live);
      return {kind:live.lifecycle==='paused'?'paused':'active',session:live,context:identity};
    }
    const checkpoint=saved[0]||null;
    if(live&&nkPracticeResumeEligible(live)&&checkpoint&&String(live.id)===String(checkpoint.sessionId)){
      const identity=nkPracticeIdentity(live);return {kind:'paused',session:live,context:identity};
    }
    const restored=nkPracticeSessionFromCheckpoint(checkpoint);
    if(restored){const identity=nkPracticeIdentity(restored);return {kind:checkpoint.lifecycle==='active'?'paused':checkpoint.lifecycle,session:restored,context:identity,fromCheckpoint:true};}
    const completed=nkPracticeLatestCompletedContext();
    if(completed){
      const current=nkPracticeTopicContext(completed.subject,completed.bank,completed.topicId);
      if(current){
        const pending=nkPracticePendingIds(current.questionIds);
        if(!pending.length){const next=nkPracticeNextTopic(completed);return next?{kind:'next-topic',context:next}:{kind:'library'};}
        return {kind:'topic-remaining',context:{...current,questionIds:pending}};
      }
    }
    const legacy=typeof nkPracticeResumeOriginalLatest==='function'?nkPracticeResumeOriginalLatest():null;
    if(legacy?.q){
      const current=nkPracticeTopicContext(legacy.q.subject,legacy.q.bank,legacy.q.chapterId);
      if(current){
        const pending=nkPracticePendingIds(current.questionIds);
        if(!pending.length){const next=nkPracticeNextTopic(current);return next?{kind:'next-topic',context:next}:{kind:'library'};}
        return {kind:'topic-remaining',context:{...current,questionIds:pending}};
      }
    }
    return {kind:'library'};
  }
  function nkPracticeOpenContext(context,start=false){
    if(!context)return navigate('study-library');
    if(start){
      const ids=[...(context.questionIds||[])];if(!ids.length)return navigate('study-library');
      if(typeof openBank==='function'&&context.bank)openBank(context.subject,context.bank);else if(typeof openSubjectTopics==='function')openSubjectTopics(context.subject);
      const started=startSession(ids,'practice',context.title||`${context.subject} Practice`);
      if(started===false)return false;
      const s=state.activeSession;if(s&&s.mode==='practice'){s.lifecycle='active';s.sessionQuestionIds=[...ids];s.practiceContext={subject:context.subject,bank:context.bank,topicId:context.topicId,title:context.title,questionIds:[...ids]};if(saveState()===false)return false;}
      return;
    }
    if(typeof nkOpenSubjectChapter==='function')return nkOpenSubjectChapter(context.subject,context.bank,context.topicId);
    if(typeof openBank==='function'&&context.bank)openBank(context.subject,context.bank);
    return typeof openChapter==='function'?openChapter(context.topicId):navigate('study-library');
  }
  function nkResumePracticeSession(s){
    if(!s||nkPracticeTerminal(s))return false;
    if(state.activeSession===s&&s.lifecycle==='active'&&route.page==='practice')return true;
    const before=typeof nkStateClone==='function'?nkStateClone(state):JSON.parse(JSON.stringify(state));
    if(state.activeSession&&state.activeSession!==s&&!nkPracticeResumeEligible(state.activeSession)&&state.activeSession.mode!=='review'&&!nkPracticeTerminal(state.activeSession)){
      if(state.activeSession.mode==='exam')nkOfferTimedSessionDecision();else showToast('Finish or leave the current study session before resuming Practice.','bad');
      return false;
    }
    const previous=state.activeSession;
    if(previous&&previous!==s&&nkPracticeResumeEligible(previous)&&!nkPracticeTerminal(previous)&&previous.lifecycle!=='paused'){
      if(typeof savePracticeElapsed==='function')savePracticeElapsed();
      nkPracticePrepareSession(previous);previous.lifecycle='paused';previous.pausedAt=Date.now();previous.pausedIndex=Number(previous.index)||0;
      nkPracticeStoreCheckpoint(nkPracticeBuildCheckpoint(previous,'paused'));
    }
    if(state.activeSession!==s)state.activeSession=s;
    const identity=nkPracticePrepareSession(s),base=nkPracticeSessionIds(s);
    if(!base.length){
      state.activeSession=previous||null;
      saveState();navigate('study-library');return false;
    }
    const oldIndex=Math.max(0,Number(s.index)||0),current=String(s.questionIds?.[oldIndex]||'');
    const mappedIndex=base.indexOf(current),savedIndex=Math.max(0,Math.min(base.length-1,Number(s.pausedIndex)||0));
    const targetIndex=s.learningQueue||s.roundPass?(mappedIndex>=0?mappedIndex:savedIndex):nkPracticeOpenIndex(base,mappedIndex>=0?mappedIndex:savedIndex,s.submitted);
    s.questionIds=[...base];s.index=targetIndex;s.lifecycle='active';s.resumedAt=Date.now();s.questionEnteredAt=Date.now();
    if(identity)s.practiceContext={...s.practiceContext,subject:identity.subject,bank:identity.bank,topicId:identity.topicId,title:identity.title,questionIds:[...base]};
    nkPracticeStoreCheckpoint(nkPracticeBuildCheckpoint(s,'active'));
    if(saveState()===false){state=before;return false;}navigate('practice');
    if(!nkPracticeRemainingIds(s).length)setTimeout(()=>window.QB.openSessionReview?.(),0);
    return true;
  }
  function nkPausePractice(){
    const s=state.activeSession;if(!nkPracticeResumeEligible(s))return false;
    if(s.lifecycle==='paused')return true;
    const before=typeof nkStateClone==='function'?nkStateClone(state):JSON.parse(JSON.stringify(state));
    if(typeof savePracticeElapsed==='function')savePracticeElapsed();nkPracticePrepareSession(s);
    s.lifecycle='paused';s.pausedAt=Date.now();s.pausedIndex=Number(s.index)||0;
    nkPracticeStoreCheckpoint(nkPracticeBuildCheckpoint(s,'paused'));
    if(saveState()===false){state=before;return false;}nkPracticeCloseOverlays();navigate(...nkPracticePausePlace(s));return true;
  }
  // Pause goes back to the page the session was opened from; after a reload, to its topic.
  function nkPracticePausePlace(s){
    const from=typeof nkSessionEntry!=='undefined'&&nkSessionEntry?String(nkSessionEntry.from||''):'',cut=from.indexOf('/');
    const page=cut<0?from:from.slice(0,cut);
    if(page&&!['practice','exam','result'].includes(page)){let id=cut<0?'':from.slice(cut+1);try{id=decodeURIComponent(id);}catch(_){}return [page,id];}
    const topics=new Set(nkPracticeSessionIds(s).map(id=>String(nkPracticeResumeQuestion(id)?.chapterId||''))),topic=[...topics][0];
    if(!page&&String(s.originRoute||'topics')==='topics'&&topics.size===1&&topic&&typeof CHAPTER_BY_ID!=='undefined'&&CHAPTER_BY_ID?.[topic])return ['chapter',topic];
    return ['dashboard'];
  }
  function nkSubmitPracticeSession(){
    const s=state.activeSession;if(!nkPracticeResumeEligible(s))return false;
    nkPracticePrepareSession(s);return finishPracticeSession();
  }

  let nkPendingInteractiveStart=null;
  function nkPracticeGlyph(name,size){return typeof navIcon==='function'?navIcon(name,size):'';}
  function nkPracticeAgo(ts){
    const t=Number(ts||0);if(!t)return '';const m=Math.max(0,Math.round((Date.now()-t)/60000));
    if(m<1)return 'just now';if(m<60)return `${m} min ago`;const h=Math.round(m/60);if(h<24)return `${h} h ago`;const d=Math.round(h/24);
    return d<7?`${d} d ago`:new Date(t).toLocaleDateString(undefined,{day:'numeric',month:'short'});
  }
  function nkPracticeSavedSessionsDialog(){
    if(typeof document==='undefined'||!document.body)return false;
    const checkpoints=nkPracticeCheckpoints(false);if(!checkpoints.length)return false;
    document.getElementById('nk-practice-sessions')?.remove();
    const rows=checkpoints.map(cp=>{
      const id=String(cp.sessionId),arg=esc(JSON.stringify(id)),total=cp.sessionQuestionIds?.length||0,done=Object.values(cp.submitted||{}).filter(Boolean).length;
      const title=String(cp.context?.title||'Practice'),subject=String(cp.context?.subject||'Practice'),bank=String(cp.context?.bank||'');
      const position=Math.min(total,Math.max(1,Number(cp.position?.index||0)+1)),pct=total?Math.round(done/total*100):0,ago=nkPracticeAgo(cp.pausedAt||cp.updatedAt||cp.startedAt);
      const icon=typeof nkSubjectGraphic==='function'?nkSubjectGraphic(subject,22):nkPracticeGlyph('book',22);
      return `<article class="nk-saved-practice-row" data-session-id="${esc(id)}"><span class="nk-saved-practice-icon" aria-hidden="true">${icon}</span><div class="nk-saved-practice-copy"><strong>${esc(title)}</strong><small>${esc([subject,bank].filter(Boolean).join(' · '))}</small></div><div class="nk-saved-practice-progress"><span class="nk-saved-practice-bar" role="img" aria-label="${done} of ${total} answered"><i style="width:${pct}%"></i></span><small><span>${total&&done>=total?`All ${total} answered`:`Question ${position} of ${total}`}</span>${ago?`<span>${esc(ago)}</span>`:''}</small></div><div class="nk-saved-practice-actions"><button type="button" class="primary-btn" onclick="window.QB.nkResumePracticeById(${arg})">${total&&done>=total?'Finish':'Resume'}</button><button type="button" class="ghost-btn nk-saved-practice-discard" aria-label="Discard" title="Discard session" onclick="window.QB.nkPracticeConfirmDiscard(${arg})">${nkPracticeGlyph('trash',18)||'Discard'}</button></div></article>`;
    }).join('');
    const count=checkpoints.length;
    document.body.insertAdjacentHTML('beforeend',`<div class="modal-backdrop" id="nk-practice-sessions" onclick="if(event.target===this)this.remove()"><section class="modal card nk-practice-sessions-dialog" role="dialog" aria-modal="true" aria-labelledby="nk-practice-sessions-title"><header class="nk-practice-sessions-head"><div><h2 id="nk-practice-sessions-title">Paused Practice</h2><p>${count} ${count===1?'session':'sessions'} saved where you left off</p></div><button type="button" class="nk-modal-close" aria-label="Close" onclick="document.getElementById('nk-practice-sessions')?.remove()">${nkPracticeGlyph('close',20)||'×'}</button></header><div class="nk-saved-practice-list">${rows}</div><footer class="nk-practice-sessions-foot"><button type="button" class="ghost-btn" onclick="document.getElementById('nk-practice-sessions')?.remove();window.QB.nav('study-library')">${nkPracticeGlyph('book',18)}<span>Start a new topic</span></button></footer></section></div>`);
    return true;
  }
  // Discard asks once, inside the row, so a stray tap never throws away a session.
  function nkPracticeConfirmDiscard(sessionId,cancel){
    if(typeof document==='undefined')return false;
    const row=[...document.querySelectorAll('#nk-practice-sessions .nk-saved-practice-row')].find(n=>n.getAttribute('data-session-id')===String(sessionId));if(!row)return false;
    row.querySelector('.nk-saved-practice-confirm')?.remove();
    const actions=row.querySelector('.nk-saved-practice-actions');
    if(cancel){row.classList.remove('is-confirming');if(actions)actions.hidden=false;row.querySelector('.nk-saved-practice-discard')?.focus({preventScroll:true});return true;}
    const arg=esc(JSON.stringify(String(sessionId)));if(actions)actions.hidden=true;row.classList.add('is-confirming');
    row.insertAdjacentHTML('beforeend',`<div class="nk-saved-practice-confirm" role="group" aria-label="Discard this session?"><span>Discard this session?</span><button type="button" class="ghost-btn" onclick="window.QB.nkPracticeConfirmDiscard(${arg},true)">Keep</button><button type="button" class="danger-btn" onclick="window.QB.nkDiscardNormalPractice(${arg})">Discard</button></div>`);
    row.querySelector('.nk-saved-practice-confirm .ghost-btn')?.focus({preventScroll:true});return true;
  }
  function nkResumePracticeById(sessionId){
    document.getElementById('nk-practice-sessions')?.remove();const live=state.activeSession;
    if(nkPracticeResumeEligible(live)&&String(live.id)===String(sessionId))return nkResumePracticeSession(live);
    const checkpoint=nkPracticeFindCheckpoint(sessionId),restored=nkPracticeSessionFromCheckpoint(checkpoint);return restored?nkResumePracticeSession(restored):false;
  }
  function nkDiscardNormalPractice(sessionId){
    if(!sessionId&&nkPracticeCheckpoints(false).length>1)return nkPracticeSavedSessionsDialog();
    const checkpoint=nkPracticeCheckpoint(sessionId);if(!checkpoint||['submitted','completed','discarded'].includes(String(checkpoint.lifecycle)))return true;
    const before=typeof nkStateClone==='function'?nkStateClone(state):JSON.parse(JSON.stringify(state)),now=Date.now();
    nkPracticeStoreCheckpoint({...checkpoint,lifecycle:'discarded',discardedAt:now,terminalAt:now,updatedAt:now});
    if(nkPracticeResumeEligible(state.activeSession)&&String(state.activeSession.id)===String(checkpoint.sessionId))state.activeSession=null;
    if(saveState()===false){state=before;return false;}
    document.getElementById('nk-practice-sessions')?.remove();if(nkPracticeCheckpoints(false).length)nkPracticeSavedSessionsDialog();return true;
  }
  function nkResolvePracticeReplacement(choice){
    document.getElementById('nk-practice-replacement')?.remove();
    if(choice==='resume'){nkPendingInteractiveStart=null;const next=nkPracticeContinuation();if(next.kind==='choices')return nkPracticeSavedSessionsDialog();return next.session?nkResumePracticeSession(next.session):false;}
    if(choice!=='discard'){nkPendingInteractiveStart=null;return false;}
    const pending=nkPendingInteractiveStart;nkPendingInteractiveStart=null;if(!pending)return false;
    const single=nkPracticeCheckpoints(false).length===1?nkPracticeCheckpoints(false)[0]:null;
    if(single&&!nkDiscardNormalPractice(String(single.sessionId)))return false;
    return nkStartSessionReliably(pending.questionIds,pending.mode,pending.title,pending.context,true);
  }
  function nkTimedSessionExpired(s,now=Date.now()){
    if(!s||s.mode!=='exam')return false;
    if(s.timerMode==='per-question')return Boolean(s.strictExpired?.[String(s.questionIds?.[s.index])])||
      Math.max(0,Number(s.strictQuestionTime?.[String(s.questionIds?.[s.index])]||0))+
      Math.max(0,now-Number(s.strictQuestionStartedAt||s.questionEnteredAt||s.startedAt||now))>=60000;
    const deadline=Number(s.deadlineAt||(Number(s.startedAt||now)+(typeof nkExamTotalSeconds==='function'?nkExamTotalSeconds(s):Math.max(1,(s.questionIds||[]).length)*60)*1000));
    return deadline<=now;
  }
  function nkOfferTimedSessionDecision(pending=null){
    nkPendingInteractiveStart=pending;
    if(typeof document==='undefined'||!document.body)return false;
    document.getElementById('nk-timed-session-conflict')?.remove();
    document.body.insertAdjacentHTML('beforeend','<div class="modal-backdrop" id="nk-timed-session-conflict"><section class="modal card" role="dialog" aria-modal="true" aria-labelledby="nk-timed-session-title"><h2 id="nk-timed-session-title">Timed test in progress</h2><p>Resume the timed test, or explicitly abandon it before opening another interactive session.</p><div class="nk-fsrs-leave-actions"><button class="primary-btn" onclick="window.QB.nkResolveTimedSession(\'resume\')">Resume test</button><button class="danger-btn" onclick="window.QB.nkResolveTimedSession(\'abandon\')">Abandon test</button><button class="ghost-btn" onclick="window.QB.nkResolveTimedSession(\'cancel\')">Cancel</button></div></section></div>');return true;
  }
  function nkResolveTimedSession(choice){
    document.getElementById('nk-timed-session-conflict')?.remove();const pending=nkPendingInteractiveStart;nkPendingInteractiveStart=null;
    if(choice==='resume'){navigate('exam');return true;}if(choice!=='abandon')return false;
    const before=typeof nkStateClone==='function'?nkStateClone(state):JSON.parse(JSON.stringify(state));if(state.activeSession?.mode==='exam')state.activeSession=null;
    if(saveState()===false){state=before;return false;}
    if(pending?.studyModuleId)return pending.restart&&typeof restartStudyModule==='function'?restartStudyModule(pending.studyModuleId):startStudyModule(pending.studyModuleId);
    return pending?nkStartSessionReliably(pending.questionIds,pending.mode,pending.title,pending.context,true,pending.options||null):navigate('dashboard');
  }
  const nkPracticeOriginalStartSession=startSession;
  function nkStartSessionReliably(questionIds,mode='practice',title='Practice Session',context='normal',replacementApproved=false,options=null){
    const ids=[...new Set((questionIds||[]).map(String))];if(!ids.length){showToast('No questions available for this session.','bad');return false;}
    const extra=options&&typeof options==='object'?options:null;
    const pending={questionIds:ids,mode,title,context,options:extra},live=state.activeSession;
    if(live&&live.mode===mode&&live.title===title&&live.context===context&&live.lifecycle==='active'&&
       Number(Date.now()-Number(live.startedAt||0))<750&&nkPracticeSessionIds(live).join('\u001f')===ids.join('\u001f'))return true;
    if(live?.mode==='exam'){
      if(nkTimedSessionExpired(live)){if(live.timerMode==='per-question')nkExpireTopicQuestion();else submitExam(true);return false;}
      nkOfferTimedSessionDecision(pending);return false;
    }
    const candidate={mode,title,context},normal=nkPracticeResumeEligible(candidate);
    const before=typeof nkStateClone==='function'?nkStateClone(state):JSON.parse(JSON.stringify(state)),now=Date.now();
    if(live&&nkPracticeResumeEligible(live)&&live.lifecycle!=='paused'){
      if(typeof savePracticeElapsed==='function')savePracticeElapsed();nkPracticePrepareSession(live);live.lifecycle=normal?'paused':'suspended';live.pausedAt=now;live.pausedIndex=Number(live.index)||0;
      nkPracticeStoreCheckpoint(nkPracticeBuildCheckpoint(live,String(live.lifecycle)));
    }
    state.activeSession={id:`s_${now}_${Math.random().toString(16).slice(2)}`,mode,title,questionIds:[...ids],index:0,answers:{},submitted:{},startedAt:now,lastTick:now,elapsedMs:0,questionEnteredAt:now,questionTimes:{},context};
    state.activeSession.originRoute=extra?.originRoute||(context==='fsrs'||context==='spaced-review'?'fsrs':/bookmark/i.test(title)?'bookmarks':context==='wrong'||/wrong/i.test(title)?'wrong':mode==='exam'?'tests':'topics');
    if(extra?.uworldTestMeta)state.activeSession.uworldTestMeta=JSON.parse(JSON.stringify(extra.uworldTestMeta));
    if(extra?.practiceContext)state.activeSession.practiceContext=JSON.parse(JSON.stringify(extra.practiceContext));
    if(mode==='exam'){
      state.activeSession.deadlineAt=now+ids.length*60000;
      if(extra?.timerEnabled!==undefined)state.activeSession.timerEnabled=Boolean(extra.timerEnabled);
      if(extra?.timerMode)state.activeSession.timerMode=String(extra.timerMode);
      if(Number.isFinite(Number(extra?.secondsPerQuestion))&&Number(extra.secondsPerQuestion)>0){
        const spq=Number(extra.secondsPerQuestion);
        state.activeSession.secondsPerQuestion=spq;
        state.activeSession.deadlineAt=now+ids.length*spq*1000;
      }
      if(Number.isFinite(Number(extra?.deadlineAt)))state.activeSession.deadlineAt=Number(extra.deadlineAt);
    }
    if(normal){state.activeSession.lifecycle='active';state.activeSession.sessionQuestionIds=[...ids];}
    if(normal){nkPracticePrepareSession(state.activeSession);nkPracticeStoreCheckpoint(nkPracticeBuildCheckpoint(state.activeSession,'active'));}
    if(!state.studyStartedAt)state.studyStartedAt=now;
    if(saveState()===false){state=before;return false;}navigate(mode==='exam'?'exam':'practice');return true;
  }
  startSession=nkStartSessionReliably;
  const nkPracticeOriginalSubmitExam=submitExam;
  submitExam=function(auto=false){
    const s=state.activeSession;if(!s||s.mode!=='exam')return false;if(s.__terminalSaveInFlight)return false;
    const before=typeof nkStateClone==='function'?nkStateClone(state):JSON.parse(JSON.stringify(state));s.__terminalSaveInFlight=true;
    try{
      if(typeof closeQuestionNavigator==='function')closeQuestionNavigator();
      if(s.timerMode==='per-question'&&typeof nkStrictCommitCurrent==='function')nkStrictCommitCurrent();
      if(typeof saveExamElapsed==='function')saveExamElapsed();
      const now=Date.now(),qt={...(s.questionTimes||{})},strict=s.timerMode==='per-question';let correct=0,incorrect=0,attempted=0;
      if(strict)s.questionIds.forEach(id=>{qt[id]=Math.min(60000,Math.max(0,Number(qt[id]||0),Number(s.strictQuestionTime?.[id]||0)));});
      Object.entries(s.answers||{}).forEach(([id,selected])=>{if(!selected)return;attempted++;const q=nkPracticeResumeQuestion(id),ok=q&&Number(q.correctOption)===Number(selected);if(ok)correct++;else incorrect++;recordAttempt(id,selected,qt[id]||0,'exam',undefined,now,`exam_${String(s.id)}_${String(id)}`);});
      const unattempted=Math.max(0,s.questionIds.length-attempted);if(typeof nkMarkSkippedFromSession==='function')nkMarkSkippedFromSession(s);
      const raw=now-Number(s.startedAt||now),totalTimeMs=strict?s.questionIds.reduce((total,id)=>total+Math.min(60000,Math.max(Number(qt[id]||0),Number(s.strictQuestionTime?.[id]||0))),0):Math.min(raw,(typeof nkExamTotalSeconds==='function'?nkExamTotalSeconds(s):Math.max(1,(s.questionIds||[]).length)*60)*1000);
      const testId=`exam_${String(s.id)}`;let test=(state.tests||[]).find(item=>String(item.id)===testId);
      if(!test){test={id:testId,sessionId:String(s.id),title:s.title,questionIds:[...s.questionIds],answers:{...(s.answers||{})},questionTimes:qt,markedForReview:{...(s.markedForReview||{})},correct,incorrect,unattempted,total:s.questionIds.length,attempted,totalTimeMs,createdAt:now,autoSubmitted:Boolean(auto),timerEnabled:true,timerMode:s.timerMode||'global',originRoute:s.originRoute,...(s.uworldTestMeta?{uworldTestMeta:JSON.parse(JSON.stringify(s.uworldTestMeta))}:{}),...(s.marking?{marking:{...s.marking}}:{}),...(s.secondsPerQuestion?{secondsPerQuestion:nkExamSecondsPer(s)}:{}),...(s.scheduledMockId?{scheduledMockId:s.scheduledMockId}:{}),...(s.makeupFor?{makeupFor:String(s.makeupFor)}:{}),...(strict?{expired:Object.fromEntries(Object.keys(s.strictExpired||{}).filter(id=>!s.answers?.[id]).map(id=>[id,true]))}:{})};if(typeof s.context==='string'&&s.context.startsWith('cbt-retake:'))test.retakeOf=s.context.slice('cbt-retake:'.length);state.tests.push(test);state.tests=nkKeepTests(state.tests);}
      // Stamp the outcome on a scheduled-mock booking too (the page's own submitExam did; this owner had lost it).
      if(typeof nkSchedNoteTaken==='function')nkSchedNoteTaken(s,test);
      s.lifecycle='submitted';s.submittedAt=now;state.activeSession=null;
      if(saveState()===false){state=before;return false;}
      document.querySelectorAll?.('#toast-root .toast').forEach(node=>node.remove());navigate('result',test.id);return true;
    }catch(error){state=before;if(typeof nkStorageError==='function')nkStorageError('Timed test submission could not be completed',error);else showToast('Timed test could not be saved. Try again.','bad');return false;}
  };

  const nkPracticeResumeOriginalLatest=nkLatestPracticeContext;
  nkLatestPracticeContext=function(){
    const next=nkPracticeContinuation(),context=next.context;
    if(next.kind==='choices')return {topic:`${next.checkpoints.length} paused sessions`,subject:'',live:true,savedCount:next.checkpoints.length};
    if(['paused','active','suspended'].includes(next.kind)&&next.session){const ids=nkPracticeSessionIds(next.session),liveId=String(next.session.questionIds?.[Number(next.session.index)||0]||''),mapped=ids.indexOf(liveId),idx=mapped>=0?mapped:Math.max(0,Math.min(ids.length-1,Number(next.session.pausedIndex)||0)),q=nkPracticeResumeQuestion(ids[idx]||context?.questionIds?.[0]);return q?{q,topic:context?.title||nkTopicTitleForQuestion(q),subject:context?.subject||q.subject||activeSubject,live:true,position:idx,total:ids.length,paused:next.kind!=='active'}:null;}
    if((next.kind==='topic-remaining'||next.kind==='next-topic')&&context){const q=nkPracticeResumeQuestion(context.questionIds?.[0]);return q?{q,topic:context.title,subject:context.subject,live:false,nextTopic:next.kind==='next-topic'}:null;}
    return null;
  };
  const nkPracticeResumeOriginalContinue=nkContinueRecentPractice;
  nkContinueRecentPractice=function(){
    const next=nkPracticeContinuation();
    if(next.kind==='choices')return nkPracticeSavedSessionsDialog();
    if(['paused','active','suspended'].includes(next.kind))return nkResumePracticeSession(next.session);
    if(next.kind==='topic-remaining')return nkPracticeOpenContext(next.context,true);
    if(next.kind==='next-topic')return nkPracticeOpenContext(next.context,false);
    return navigate('study-library');
  };

  // The visible Home "Continue Practice" button is wired to continuePractice(),
  // not nkContinueRecentPractice(). Route both entry points through the same durable
  // continuation logic so Home can never fall back to the legacy one-question session.
  const nkPracticeResumeOriginalHomeContinue=continuePractice;
  continuePractice=function(){
    const next=nkPracticeContinuation();return next.kind==='choices'?nkPracticeSavedSessionsDialog():nkContinueRecentPractice();
  };

  const nkPracticeResumeOriginalFinish=finishPracticeSession;
  finishPracticeSession=function(){
    const s=state.activeSession;if(!nkPracticeResumeEligible(s))return nkPracticeResumeOriginalFinish.apply(this,arguments);
    const before=typeof nkStateClone==='function'?nkStateClone(state):JSON.parse(JSON.stringify(state));
    if(s.__terminalSaveInFlight)return false;s.__terminalSaveInFlight=true;
    try{
      if(typeof savePracticeElapsed==='function')savePracticeElapsed();
      if(typeof nkFsrsRecoverPending==='function')nkFsrsRecoverPending();
      const identity=nkPracticePrepareSession(s),allIds=nkPracticeSessionIds(s),oldIndex=Number(s.index)||0,now=Date.now();
      s.questionIds=[...allIds];s.index=Math.min(oldIndex,Math.max(0,allIds.length-1));s.lifecycle='submitted';s.submittedAt=now;
      if(typeof nkMarkSkippedFromSession==='function')nkMarkSkippedFromSession(s);
      const answers={...(s.answers||{})},qt={...(s.questionTimes||{})};let correct=0,incorrect=0,attempted=0;
      Object.entries(answers).forEach(([id,selected])=>{if(!selected)return;attempted++;const q=nkPracticeResumeQuestion(id);if(q&&Number(q.correctOption)===Number(selected))correct++;else incorrect++;});
      const testId=`practice_${String(s.id)}`,complete=allIds.length>0&&allIds.every(id=>Boolean(s.submitted?.[id]));
      let test=(state.tests||[]).find(item=>String(item.id)===testId);
      if(!test){test={id:testId,sessionId:String(s.id),originRoute:s.originRoute||'topics',title:s.title,kind:'practice',questionIds:[...allIds],answers,questionTimes:qt,correct,incorrect,unattempted:Math.max(0,allIds.length-attempted),total:allIds.length,attempted,totalTimeMs:Object.values(qt).reduce((sum,value)=>sum+Number(value||0),0),createdAt:now,autoSubmitted:false,...(s.uworldTestMeta?{uworldTestMeta:JSON.parse(JSON.stringify(s.uworldTestMeta))}:{})};state.tests.push(test);state.tests=nkKeepTests(state.tests);}
      if(identity){
        if(s.practiceContext?.topicId==='uworld-custom'){
          test.practiceContext={...s.practiceContext,subject:'UWorld',bank:'UWorld',topicId:'uworld-custom',title:String(s.practiceContext.title||s.title||identity.title),questionIds:[...allIds],completed:complete};
        }else{
          test.practiceContext={subject:identity.subject,bank:identity.bank,topicId:identity.topicId,title:identity.title,questionIds:[...allIds],completed:complete};
        }
      }
      const correctionOf=nkPracticeCorrectionParent(s);if(correctionOf)test.correctionOf=correctionOf;
      // Submit attempted (practice_submit_attempted.js): the set was cut at the last answer.
      if(s.partialSubmit){const p=s.partialSubmit,rest=(p.remainingIds||[]).map(String);test.partial=true;test.sessionTotal=Number(p.total)||allIds.length+rest.length;test.skipped=(p.skippedIds||[]).length;if(test.practiceContext)test.practiceContext={...test.practiceContext,completed:false,remainingIds:rest};}
      const checkpoint=nkPracticeBuildCheckpoint(s,'submitted');checkpoint.terminalAt=now;
      nkPracticeStoreCheckpoint(checkpoint);state.activeSession=null;
      if(saveState()===false){state=before;return false;}
      nkPracticeCloseOverlays();document.querySelectorAll?.('#toast-root .toast').forEach(node=>node.remove());
      navigate('result',test.id);return true;
    }catch(error){state=before;if(typeof nkStorageError==='function')nkStorageError('Practice submission could not be completed',error);else showToast('Practice submission could not be saved. Try again.','bad');return false;}
  };

  // A right answer waits for its recall rating before it counts. One left waiting in a saved
  // session (the app was closed or reloaded) counts as Good; its attempt id keeps it single.
  function nkPracticeRecoverWaiting(){
    if(typeof nkFsrsRecordAttempt!=='function')return false;
    const live=state.activeSession;let any=false;
    if(live?.pendingRating&&Object.keys(live.pendingRating).length&&(live.lifecycle==='paused'||route.page!=='practice')){nkFsrsRecoverPending();any=true;}
    nkPracticeCheckpoints().forEach(cp=>{
      const waiting=Object.entries(cp.pendingFsrsRatings||{});if(!waiting.length||String(cp.sessionId)===String(live?.id||''))return;
      try{
        // The attempt belongs to the saved session, not to whatever is open now.
        state.activeSession={id:String(cp.sessionId),mode:'saved',roundHistory:cp.roundHistory||{}};
        waiting.forEach(([qid,p])=>nkFsrsRecordAttempt(qid,p.selected,p.timeSpent,p.source,3,p.reviewedAt,p.id));
      }finally{state.activeSession=live;}
      nkPracticeStoreCheckpoint({...cp,pendingFsrsRatings:{},updatedAt:Date.now()});any=true;
    });
    return any;
  }

  // again: progress replaced the boot state in place; check it without adding listeners twice.
  function nkReliabilityInit(again){
    if(nkReliabilityInit.done&&!again)return;const first=!nkReliabilityInit.done;nkReliabilityInit.done=true;
    const checkpoint=nkPracticeCheckpoint(),live=state.activeSession;let changed=false;
    if(live&&nkPracticeResumeEligible(live)){
      const saved=nkPracticeFindCheckpoint(live.id),terminal=saved&&['submitted','completed','discarded'].includes(String(saved.lifecycle));
      if(terminal){state.activeSession=null;changed=true;}
      else{
        const ids=nkPracticeSessionIds(live),valid=ids.length&&ids.every(id=>nkPracticeResumeQuestion(id));
        // Save only what this changes: a startup save would mark other open tabs stale.
        if(valid){if(String(live.sessionQuestionIds||'')!==String(ids)){live.sessionQuestionIds=[...ids];changed=true;}if(live.questionIds?.length!==ids.length){live.questionIds=[...ids];changed=true;}if(!live.lifecycle){live.lifecycle='paused';changed=true;}}
        else{state.normalPracticeConflict={type:'missing-questions',sessionId:String(live.id||''),missingQuestionIds:ids.filter(id=>!nkPracticeResumeQuestion(id)),detectedAt:Date.now()};route={page:'dashboard',id:null};changed=true;}
      }
    }else if(live?.mode==='review'){
      // A reload on Review Solutions keeps its place; anywhere else the review ends.
      let routeId=String(route.id||'');try{routeId=decodeURIComponent(routeId);}catch(_){}
      if(route.page!=='review-test'||String(live.sourceTestId)!==routeId){state.activeSession=null;changed=true;}
    }
    if(state.activeSession&&['practice','exam'].includes(state.activeSession.mode)&&(!state.activeSession.lifecycle||state.activeSession.lifecycle==='active')){
      if(state.activeSession.mode==='exam'&&state.activeSession.timerMode==='per-question'&&!state.activeSession.strictQuestionStartedAt)state.activeSession.strictQuestionStartedAt=state.activeSession.questionEnteredAt||state.activeSession.startedAt;
      state.activeSession.questionEnteredAt=Date.now();
    }
    if(state.activeSession?.mode==='exam'){
      if(nkTimedSessionExpired(state.activeSession))setTimeout(()=>{if(state.activeSession?.timerMode==='per-question')nkExpireTopicQuestion();else submitExam(true);},0);
      else{route={page:'exam',id:null};try{history.replaceState(null,'','#exam');}catch(_){}}
    }
    if(typeof nkStorageBootNotice!=='undefined'&&nkStorageBootNotice)setTimeout(()=>nkStorageError(nkStorageBootNotice),0);
    if(first){
      document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden'){if(typeof nkFsrsRecoverPending==='function')nkFsrsRecoverPending();if(typeof nkFlushLifecycleState==='function')nkFlushLifecycleState();}else if(document.visibilityState==='visible'){const active=state?.activeSession,s=typeof route==='undefined'||route?.page===active?.mode?active:null;if(s&&['practice','exam'].includes(s.mode)&&s.lifecycle!=='paused'&&s.lifecycle!=='suspended'){if(s.mode==='exam'&&s.timerMode==='per-question'&&!s.strictQuestionStartedAt)s.strictQuestionStartedAt=s.questionEnteredAt||s.startedAt;s.questionEnteredAt=Date.now();}}});
      window.addEventListener('pagehide',()=>{if(typeof nkFlushLifecycleState==='function')nkFlushLifecycleState();});
    }
    if(nkPracticeRecoverWaiting())changed=true;
    nkPracticeCheckpoints(true).forEach(saved=>{if(!state.activeSession&&saved.lifecycle==='active'){nkPracticeStoreCheckpoint({...saved,lifecycle:'paused',updatedAt:Date.now()});changed=true;}});
    if(changed)saveState();
  }

  const nkPracticeResumeOriginalActionBar=practiceActionBar;
  practiceActionBar=function(){
    const out=nkPracticeResumeOriginalActionBar.apply(this,arguments),s=state.activeSession;
    if(!nkPracticeResumeEligible(s)||!out.includes('<div class="fixed-actions-inner">'))return out;
    const controls='<div class="nk-practice-session-controls" role="group" aria-label="Practice session controls"><button type="button" class="ghost-btn nk-practice-pause" onclick="window.QB.nkPausePractice()">Pause</button><button type="button" class="primary-btn nk-practice-submit" onclick="window.QB.nkSubmitPracticeSession()">Submit</button></div>';
    return out.replace('<div class="fixed-actions-inner">',controls+'<div class="fixed-actions-inner">');
  };

  const nkPracticeResumeOriginalReview=openSessionReview;
  openSessionReview=function(){
    const s=state.activeSession,result=nkPracticeResumeOriginalReview.apply(this,arguments);if(!nkPracticeResumeEligible(s))return result;
    const box=document.getElementById('nk-session-review');if(!box)return result;
    const primary=box.querySelector('.nk-session-review-actions .primary-btn');if(primary){primary.textContent='Submit';primary.setAttribute('onclick','window.QB.nkSubmitPracticeSession()');primary.classList.add('nk-practice-submit');}
    const actions=box.querySelector('.nk-session-review-actions');if(actions&&!actions.querySelector('.nk-practice-pause'))actions.insertAdjacentHTML('beforeend','<button type="button" class="ghost-btn nk-practice-pause" onclick="window.QB.nkPausePractice()">Pause</button>');
    const heading=box.querySelector('.nk-session-review-head h2');if(heading)heading.textContent='Review before submitting';
    return result;
  };
  /* NK_CONTINUE_PRACTICE_RESUME_V1_END */
