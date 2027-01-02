  /* NK_FSRS_V6_START — shared offline scheduler, queue, migration and UI. */
  const NK_FSRS_BACKUP_KEY='qbank_pre_fsrs_backup_v1';
  const NK_FSRS_VERSION='fsrs6';
  const NK_FSRS_DAY=86400000;
  const NK_FSRS_DEFAULTS={desiredRetention:.90,dailyCap:150,maximumInterval:365,learningInSession:'end',advanceAfterRating:true,reviewMode:'ladder',ladderStep1Days:7,ladderStep2Days:28};
  // 'due' is the value older builds saved (cards interleaved as they came due); it now means 'end'.
  const NK_FSRS_LEARNING_MODES=['end','off','due'];
  const NK_REVIEW_MODES=['ladder','fsrs'];
  // Anki-style availability: learning/relearning steps may be studied up to 20
  // minutes early; review cards (day-scale intervals) are due for their whole
  // local calendar day instead of trickling in minute by minute.
  const NK_FSRS_LEARN_AHEAD=20*60000;
  function nkFsrsDayEnd(now=Date.now()){const d=new Date(now);d.setHours(24,0,0,0);return d.getTime();}
  function nkFsrsIsLearning(review){return Boolean(review)&&review.schemaVersion===2&&[1,3].includes(Number(review.state));}
  function nkFsrsIsDue(review,now=Date.now()){
    if(!review)return true;
    const at=Number(review.due||review.nextReviewAt||0);if(!at)return true;
    return nkFsrsIsLearning(review)?at<=now+NK_FSRS_LEARN_AHEAD:at<nkFsrsDayEnd(now);
  }
  // Questions whose source record is incomplete accept no answer, so they can
  // never enter (or get stuck in) the review pool. Presentation is immutable at
  // runtime, so the verdict is cached per question ID.
  function nkFsrsAnswerable(q){
    if(!q||typeof nkQuestionPresentationFor!=='function')return true;
    const cache=nkFsrsAnswerable.cache||(nkFsrsAnswerable.cache=new Map()),id=String(q.id);if(cache.has(id))return cache.get(id);
    let ok=true;try{ok=nkQuestionPresentationFor(q)?.valid!==false;}catch(_){ok=true;}
    cache.set(id,ok);return ok;
  }
  const nkFsrsAllQuestions=()=>typeof nkAllBankQuestions==='function'?nkAllBankQuestions():SUBJECTS.flatMap(subject=>(subject.questions||[]).map(q=>({...q,subject:q.subject||subject.subject})));
  const nkFsrsAllById=()=>Object.fromEntries(nkFsrsAllQuestions().map(q=>[String(q.id),q]));
  function nkFsrsPreferences(){
    const raw=state.fsrsPreferences||{};
    return state.fsrsPreferences={
      desiredRetention:Math.min(.97,Math.max(.80,Number(raw.desiredRetention||NK_FSRS_DEFAULTS.desiredRetention))),
      dailyCap:Math.min(300,Math.max(20,Math.round(Number(raw.dailyCap||NK_FSRS_DEFAULTS.dailyCap)))),
      maximumInterval:Math.min(3650,Math.max(30,Math.round(Number(raw.maximumInterval||NK_FSRS_DEFAULTS.maximumInterval)))),
      // Due-review sessions only (review_learning_queue.js): whether a card a rating left in
      // learning/relearning comes back as Round 2, 3… of the same session, and whether Hard/Good/Easy moves on.
      learningInSession:raw.learningInSession==='off'?'off':NK_FSRS_DEFAULTS.learningInSession,
      advanceAfterRating:raw.advanceAfterRating==null?NK_FSRS_DEFAULTS.advanceAfterRating:raw.advanceAfterRating!==false&&raw.advanceAfterRating!=='0',
      reviewMode:raw.reviewMode==='fsrs'?'fsrs':'ladder',
      ladderStep1Days:Math.min(14,Math.max(3,Math.round(Number(raw.ladderStep1Days||NK_FSRS_DEFAULTS.ladderStep1Days)))),
      ladderStep2Days:Math.min(60,Math.max(14,Math.round(Number(raw.ladderStep2Days||NK_FSRS_DEFAULTS.ladderStep2Days))))
    };
  }
  function nkReviewMode(){return nkFsrsPreferences().reviewMode==='fsrs'?'fsrs':'ladder';}
  // 3-step mistake/guess/skip ladder derived solely from immutable attempts,
  // rating revisions (rating 2 = Guess, 3/4 = Solid) and genuine skips.
  // Solid correct answers on unenrolled questions never enter review.
  function nkLadderReplay(qid,now=Date.now(),excludeAttemptId=''){
    const id=String(qid||''),prefs=nkFsrsPreferences();
    const step1Ms=prefs.ladderStep1Days*NK_FSRS_DAY,step2Ms=prefs.ladderStep2Days*NK_FSRS_DAY;
    let enrolled=false,graduated=false,step=0,misses=0,lastAt=0,due=0,reason='';
    const skip=state.fsrsReviewEligible?.[id];
    if(skip?.reason==='skipped'){
      const stAt=Number(skip.at||0);
      enrolled=true;step=0;misses=1;lastAt=stAt;due=stAt?stAt+step1Ms:0;reason='skipped';
    }
    const attempts=nkFsrsActiveAttempts(id);
    for(const a of attempts){
      if(excludeAttemptId&&String(a.id)===String(excludeAttemptId))continue;
      if(Number(a.learningRound)>1)continue;
      const t=Number(a.reviewedAt||a.at||0);
      if(a.correct===false){
        enrolled=true;graduated=false;step=0;misses++;lastAt=t;due=t+step1Ms;reason='wrong';
      }else if(nkFsrsRating(a)===2){
        enrolled=true;graduated=false;step=0;misses++;lastAt=t;due=t+step1Ms;reason='guess';
      }else if(enrolled&&!graduated&&due<nkFsrsDayEnd(t)){
        // Only a right answer on or after the due day passes a check; an early one leaves the date alone.
        if(step===0){step=1;lastAt=t;due=t+step2Ms;reason='step1';}
        else{step=2;graduated=true;lastAt=t;due=0;reason='graduated';}
      }
    }
    const active=enrolled&&!graduated;
    return {enrolled,active,graduated,step,misses,recurring:active&&misses>=2,lastAt,due,isDue:active&&due<nkFsrsDayEnd(now),reason};
  }
  function nkLadderState(qid,now=Date.now()){return nkLadderReplay(qid,now,'');}
  function nkReviewIsDueFor(q,now=Date.now()){
    if(!q)return false;
    return nkReviewMode()==='ladder'?nkLadderState(q.id,now).isDue:nkFsrsIsDue(state.reviews?.[q.id],now);
  }
  // 30-day schedule derived purely from nkLadderState (zero stored cache drift).
  function nkLadderSchedule(filters={},horizon=30,now=Date.now()){
    const start=new Date(now);start.setHours(0,0,0,0);
    const t0=start.getTime(),len=Math.max(1,Math.min(60,Math.round(Number(horizon)||30)));
    const days=Array.from({length:len},(_,i)=>{
      const d=new Date(start);d.setDate(d.getDate()+i);
      const next=new Date(d);next.setDate(next.getDate()+1);
      return {index:i,at:d.getTime(),end:next.getTime(),total:0,step1:0,step2:0,recurring:0,subjects:{}};
    });
    const endHorizon=days[len-1].end;
    let active=0,graduated=0,due=0,step1=0,step2=0,recurring=0,overdue=0,nextDueAt=0;
    const bySubject={};
    const pool=nkFsrsAllQuestions().filter(q=>(!filters.subject||q.subject===filters.subject)&&(!filters.bank||q.bank===filters.bank)&&(!filters.topic||String(q.chapterId)===String(filters.topic))&&nkFsrsAnswerable(q)&&!(typeof nkNsIsFlagged==='function'&&nkNsIsFlagged(String(q.id))));
    for(const q of pool){
      const st=nkLadderState(q.id,now);
      if(!st.enrolled)continue;
      if(st.graduated){graduated++;continue;}
      active++;
      const subj=String(q.subject||'Other');
      const sr=bySubject[subj]||(bySubject[subj]={subject:subj,due:0,step1:0,step2:0,recurring:0,active:0});
      sr.active++;
      if(st.step===0){step1++;sr.step1++;}else{step2++;sr.step2++;}
      if(st.recurring){recurring++;sr.recurring++;}
      if(st.isDue){
        due++;sr.due++;
        if(st.due&&now-st.due>=NK_FSRS_DAY)overdue++;
        const bucket=days[0];
        bucket.total++;
        if(st.step===0)bucket.step1++;else bucket.step2++;
        if(st.recurring)bucket.recurring++;
        bucket.subjects[subj]=(bucket.subjects[subj]||0)+1;
      }else{
        const at=Number(st.due||0);
        if(at>0&&(!nextDueAt||at<nextDueAt))nextDueAt=at;
        if(len>1&&at>=days[1].at&&at<endHorizon){
          const idx=days.findIndex((b,i)=>i>=1&&at>=b.at&&at<b.end);
          if(idx>=1){
            const bucket=days[idx];
            bucket.total++;
            if(st.step===0)bucket.step1++;else bucket.step2++;
            if(st.recurring)bucket.recurring++;
            bucket.subjects[subj]=(bucket.subjects[subj]||0)+1;
          }
        }
      }
    }
    const subjects=Object.values(bySubject).sort((a,b)=>(b.due-a.due)||(b.active-a.active)||a.subject.localeCompare(b.subject));
    return {active,graduated,due,step1,step2,recurring,overdue,nextDueAt,days,subjects,todayAt:t0};
  }
  // What an attempt records as the preferences it was scheduled with: only the
  // three scheduling values (session behaviour settings never change a card).
  function nkFsrsSchedulingPreferences(){const p=nkFsrsPreferences();return {desiredRetention:p.desiredRetention,dailyCap:p.dailyCap,maximumInterval:p.maximumInterval};}
  function nkFsrsEngine(preferences){
    const p=preferences||nkFsrsPreferences();
    if(!window.FSRS?.fsrs)throw new Error('The offline FSRS scheduler is unavailable.');
    return window.FSRS.fsrs({request_retention:p.desiredRetention,maximum_interval:p.maximumInterval,enable_fuzz:true,enable_short_term:true,learning_steps:['10m'],relearning_steps:['10m']});
  }
  function nkFsrsCardFromReview(review,now=Date.now()){
    if(!review||review.schemaVersion!==2)return window.FSRS.createEmptyCard(new Date(now));
    return {due:new Date(Number(review.due||review.nextReviewAt||now)),stability:Number(review.stability||0),difficulty:Number(review.difficulty||0),elapsed_days:Number(review.elapsedDays||0),scheduled_days:Number(review.scheduledDays||0),reps:Number(review.repetitions||0),lapses:Number(review.lapses||0),learning_steps:Number(review.learningSteps||0),state:Number(review.state||0),last_review:review.lastReview?new Date(Number(review.lastReview)):undefined};
  }
  function nkFsrsCardSnapshot(card,extra={}){
    return {schemaVersion:2,schedulerVersion:NK_FSRS_VERSION,due:new Date(card.due).getTime(),nextReviewAt:new Date(card.due).getTime(),stability:Number(card.stability||0),difficulty:Number(card.difficulty||0),state:Number(card.state||0),repetitions:Number(card.reps||0),lapses:Number(card.lapses||0),elapsedDays:Number(card.elapsed_days||0),scheduledDays:Number(card.scheduled_days||0),learningSteps:Number(card.learning_steps||0),lastReview:card.last_review?new Date(card.last_review).getTime():null,...extra};
  }
  function nkFsrsRating(attempt){return [1,2,3,4].includes(Number(attempt?.rating))?Number(attempt.rating):(attempt?.correct?3:1);}
  // Screens ask this for every question of every bank; most were never answered, so those leave at once.
  function nkFsrsActiveAttempts(qid){
    if(!state.attempts?.[qid]?.length)return [];
    const list=Array.isArray(state.attempts?.[qid])?state.attempts[qid]:[],edits=state.fsrsRatingRevisions?.[qid]||[];
    const order=(a,b)=>Number(a.reviewedAt||a.at||0)-Number(b.reviewedAt||b.at||0)||String(a.id||'').localeCompare(String(b.id||''));
    // Almost every question has plain answers only: no undo, no changed rating, nothing to resolve.
    let plain=!edits.length,sorted=true;
    for(let i=0;plain&&i<list.length;i++){const a=list[i];if(!a||a.isUndo||a.isRatingRevision)plain=false;else if(i&&sorted&&order(list[i-1],a)>0)sorted=false;}
    if(plain)return sorted?list.slice():[...list].sort(order);
    const events=[...list,...edits];
    const abandoned=typeof nkAbIds==='function'?nkAbIds():new Set((Array.isArray(state?.abandonedSessions)?state.abandonedSessions:[]).map(e=>String(e?.sessionId||'')).filter(Boolean));
    const undone=new Set(events.filter(a=>a?.isUndo&&a.undoOf&&!(a.reason==='not-studied'&&a.sessionId&&abandoned.has(String(a.sessionId)))).map(a=>String(a.undoOf)));
    const revisions=new Map();
    events.filter(a=>a?.isRatingRevision&&!a.isUndo&&!undone.has(String(a.id))&&a.ratingOf&&[2,3,4].includes(Number(a.rating))).forEach(a=>{
      const old=revisions.get(String(a.ratingOf)),time=Number(a.revisedAt||a.at||0),oldTime=Number(old?.revisedAt||old?.at||0);
      if(!old||time>oldTime||(time===oldTime&&String(a.id)>String(old.id)))revisions.set(String(a.ratingOf),a);
    });
    return list.filter(a=>a&&!a.isUndo&&!a.isRatingRevision&&!undone.has(String(a.id))).map(a=>{
      const revision=a.correct?revisions.get(String(a.id)):null;
      return revision?{...a,rating:Number(revision.rating),ratingLabel:['','Again','Hard','Good','Easy'][Number(revision.rating)],ratingRevisionId:revision.id}:a;
    }).sort(order);
  }
  function nkFsrsUnresolvedMistake(qid){return nkFsrsActiveAttempts(String(qid)).at(-1)?.correct===false;}
  // A scheduled-review lapse changes FSRS, but never creates a Practice mistake.
  // Any subsequent correct answer resolves an existing practice/test mistake.
  function nkFsrsPracticeMistake(qid){
    let unresolved=false;
    for(const attempt of nkFsrsActiveAttempts(String(qid))){
      if(attempt.correct===true)unresolved=false;
      else if(attempt.correct===false&&attempt.source!=='fsrs-review')unresolved=true;
    }
    return unresolved;
  }
  function nkFsrsPruneCommittedPending(session=state.activeSession){
    if(!session?.pendingRating)return;
    Object.entries(session.pendingRating).forEach(([qid,p])=>{if((state.attempts?.[qid]||[]).some(a=>!a.isUndo&&!a.isRatingRevision&&String(a.id)===String(p.id)))delete session.pendingRating[qid];});
  }
  function nkFsrsUnresolvedResultMisses(test,ids){
    return ids.filter(id=>!nkFsrsActiveAttempts(String(id)).some(a=>a.correct===true&&Number(a.reviewedAt||a.at||0)>Number(test.createdAt||0))||nkFsrsUnresolvedMistake(id));
  }
  function nkFsrsEligibility(q){
    const id=String(q?.id||'');
    if(!state.attempts?.[id]?.length&&!state.fsrsReviewEligible?.[id])return '';
    if(!nkFsrsAnswerable(q))return '';
    if(nkReviewMode()==='ladder'){
      const st=nkLadderState(id);
      if(!st.active)return '';
      return st.reason==='skipped'?'skipped':st.reason==='guess'?'guess':'wrong';
    }
    const history=nkFsrsActiveAttempts(id);
    if(history.some(a=>a?.correct===false))return 'wrong';
    if(history.length)return 'attempted';
    if(state.fsrsReviewEligible?.[id]?.reason==='skipped')return 'skipped';
    return '';
  }
  function nkFsrsReplay(qid,preserveLegacyDue=false){
    const attempts=nkFsrsActiveAttempts(qid); if(!attempts.length){delete state.reviews[qid];return null;}
    const old=state.reviews[qid],firstAt=Number(attempts[0].reviewedAt||attempts[0].at||Date.now());
    let card=window.FSRS.createEmptyCard(new Date(firstAt));
    attempts.forEach(a=>{const at=Number(a.reviewedAt||a.at||firstAt);card=nkFsrsEngine(a.schedulerPreferences||NK_FSRS_DEFAULTS).next(card,new Date(at),nkFsrsRating(a)).card;});
    const rated=attempts.some(a=>a.schedulerVersion===NK_FSRS_VERSION);
    const legacyDue=rated?0:(preserveLegacyDue&&old?.nextReviewAt?Number(old.nextReviewAt):Number(old?.legacyDueOverride||0));
    const review=nkFsrsCardSnapshot(card,{migratedAt:Number(old?.migratedAt||firstAt),legacyDueOverride:legacyDue||null,needsAttention:Number(card.lapses||0)>=6});
    if(legacyDue){review.due=legacyDue;review.nextReviewAt=legacyDue;}
    state.reviews[qid]=review; return review;
  }
  function nkFsrsRebuildAll(preserveLegacy=false){Object.keys(state.attempts||{}).sort().forEach(qid=>nkFsrsReplay(qid,preserveLegacy));}
  function nkFsrsInit(){
    const ids=nkFsrsAllQuestions().map(q=>String(q.id)),unique=new Set(ids);if(ids.length!==unique.size)throw new Error('Today’s Review requires globally unique question IDs.');
    nkFsrsPreferences();
    // Before IndexedDB answers the backup key reads empty, so a migrated state never takes it again.
    if(!state.fsrsMigratedAt&&!localStorage.getItem(NK_FSRS_BACKUP_KEY)){const raw=localStorage.getItem(LS_KEY);if(raw)localStorage.setItem(NK_FSRS_BACKUP_KEY,raw);nkFsrsRebuildAll(true);state.fsrsMigratedAt=Date.now();saveState();}
    else if(!state.fsrsMigratedAt){nkFsrsRebuildAll(true);state.fsrsMigratedAt=Date.now();saveState();}
    nkFsrsRecoverPending();
  }
  function nkFsrsPreview(qid,now=Date.now(),attemptId=''){
    let card=nkFsrsCardFromReview(state.reviews[qid],now),preferences;
    if(attemptId){
      const history=nkFsrsActiveAttempts(qid),target=history.find(a=>String(a.id)===String(attemptId));
      if(target){card=window.FSRS.createEmptyCard(new Date(Number(history[0].reviewedAt||history[0].at)));for(const a of history){if(a.id===target.id)break;card=nkFsrsEngine(a.schedulerPreferences||NK_FSRS_DEFAULTS).next(card,new Date(Number(a.reviewedAt||a.at)),nkFsrsRating(a)).card;}preferences=target.schedulerPreferences||NK_FSRS_DEFAULTS;}
    }
    const result=nkFsrsEngine(preferences).repeat(card,new Date(now));
    return Object.fromEntries([1,2,3,4].map(r=>[r,result[r]]));
  }
  function nkFsrsRecordAttempt(qid,selected,timeSpent,source='practice',rating,reviewedAt,attemptId){
    const q=BY_ID[String(qid)]||nkFsrsAllById()[String(qid)];if(!q||!selected)return false;
    const correct=Number(q.correctOption)===Number(selected),grade=correct&&[2,3,4].includes(Number(rating))?Number(rating):(correct?3:1),now=Number(reviewedAt||Date.now());
    if(attemptId&&(state.attempts[qid]||[]).some(a=>a.id===attemptId))return correct;
    // Heal a missing derived cache (interrupted write, damaged import): replay the
    // stored attempts so this rating extends the true chain, not an empty card.
    if(!state.reviews[qid]&&nkFsrsActiveAttempts(qid).length)nkFsrsReplay(qid,false);
    const before=nkFsrsCardFromReview(state.reviews[qid],now),out=nkFsrsEngine().next(before,new Date(now),grade),after=nkFsrsCardSnapshot(out.card);
    const entry={id:attemptId||`${now}_${Math.random().toString(16).slice(2)}`,sessionId:state.activeSession?.id||null,selected:Number(selected),correct,timeSpent:Math.max(0,Number(timeSpent||0)),at:now,reviewedAt:now,source,rating:grade,ratingLabel:['','Again','Hard','Good','Easy'][grade],schedulerVersion:NK_FSRS_VERSION,schedulerPreferences:nkFsrsSchedulingPreferences(),schedulerBefore:{due:new Date(before.due).getTime()}};
    // A repeat of a learning card inside the same due-review session (round 2+).
    const round=Array.isArray(state.activeSession?.roundHistory?.[qid])?state.activeSession.roundHistory[qid].length+1:1;if(round>1)entry.learningRound=round;
    if(!state.attempts[qid])state.attempts[qid]=[];state.attempts[qid].push(entry);
    state.reviews[qid]={...after,migratedAt:Number(state.reviews[qid]?.migratedAt||state.fsrsMigratedAt||now),legacyDueOverride:null,needsAttention:after.lapses>=6};saveState();return correct;
  }
  function nkFsrsFormatInterval(ms){const m=Math.max(1,Math.round(ms/60000));if(m<60)return `${m}m`;const h=Math.round(m/60);if(h<48)return `${h}h`;const d=Math.round(h/24);if(d<60)return `${d}d`;return `${Math.round(d/30)}mo`;}
  function nkFsrsRatingMarkup(qid){
    const s=state.activeSession,p=s?.pendingRating?.[qid],attempt=nkFsrsSessionRating(qid);if(!p&&!attempt)return '';
    const reviewedAt=Number(attempt?.reviewedAt||attempt?.at||p?.reviewedAt||Date.now()),grade=attempt?nkFsrsRating(attempt):3;
    if(nkReviewMode()==='ladder'){
      const prefs=nkFsrsPreferences(),isGuess=grade===2;
      const prior=nkLadderReplay(qid,reviewedAt,attempt?.id||'');
      const early=prior.active&&!prior.isDue?Math.max(1,Math.ceil((prior.due-nkFsrsDayEnd(reviewedAt))/NK_FSRS_DAY)):0;
      const sub=isGuess?`Back in ${prefs.ladderStep1Days}d`:!prior.active?'Done':early?`Check in ${early}d`:prior.step===0?`Next in ${prefs.ladderStep2Days}d`:'Clears review';
      const title=isGuess?'Guess':'Solid';
      return `<div class="nk-fsrs-rating is-ladder${isGuess?' is-guess':''}" role="group" aria-label="Review status"><div class="nk-fsrs-recall-label"><span><strong>${title}</strong><small>${esc(sub)}</small></span></div><button type="button" class="nk-fsrs-pill nk-ladder-guess${isGuess?' is-default':''}" aria-pressed="${isGuess}" onclick="window.QB.nkRateCurrent(${isGuess?3:2},'${esc(qid)}','${esc(String(s.id||''))}')">${isGuess?'Guessed':'Guess?'}</button></div>`;
    }
    const previews=nkFsrsPreview(qid,reviewedAt,attempt?.id);
    const brain='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 5a3 3 0 0 0-5.8-1A3.5 3.5 0 0 0 3 9a4 4 0 0 0 0 6 3.5 3.5 0 0 0 3.2 5A3 3 0 0 0 12 19V5Zm0 0a3 3 0 0 1 5.8-1A3.5 3.5 0 0 1 21 9a4 4 0 0 1 0 6 3.5 3.5 0 0 1-3.2 5A3 3 0 0 1 12 19"/><path d="M7 4v4m-4 1h4l2 3m-6 3h4v5m10-16v4m4 1h-4l-2 3m6 3h-4v5"/></svg>';
    return `<div class="nk-fsrs-rating" role="group" aria-label="Rate recall"><div class="nk-fsrs-recall-label"><span class="nk-fsrs-medallion">${brain}</span><span><strong>Rate recall</strong><small>${attempt?'Saved: '+['','Again','Hard','Good','Easy'][grade]:'Default: Good'}</small></span></div>${[2,3,4].map(r=>`<button type="button" class="nk-fsrs-pill ${r===grade?'is-default':''}" aria-pressed="${r===grade}" title="Review in ${nkFsrsFormatInterval(new Date(previews[r].card.due)-reviewedAt)}" onclick="window.QB.nkRateCurrent(${r},'${esc(qid)}','${esc(String(s.id||''))}')">${['','','Hard','Good','Easy'][r]}<small class="nk-fsrs-ivl" aria-hidden="true">${nkFsrsFormatInterval(new Date(previews[r].card.due)-reviewedAt)}</small></button>`).join('')}</div>`;
  }
  function nkFsrsSessionRating(qid){
    const s=state.activeSession;if(s?.mode!=='practice'||!s.submitted?.[qid])return null;
    // A learning card reopened as a new round (review_learning_queue.js) has only that round's answer.
    const since=Number(s.roundHistory?.[qid]?.at?.(-1)?.reopenedAt||0);
    return nkFsrsActiveAttempts(qid).filter(a=>a.correct&&Number(a.selected)===Number(s.answers?.[qid])&&Number(a.reviewedAt||a.at||0)>=since&&(a.sessionId?String(a.sessionId)===String(s.id):Number(a.reviewedAt||a.at||0)>=Number(s.startedAt||Infinity))).at(-1)||null;
  }
  function nkFsrsReviseRating(qid,attempt,rating){
    if(nkFsrsRating(attempt)===Number(rating))return true;
    state.fsrsRatingRevisions=state.fsrsRatingRevisions||{};
    const list=state.fsrsRatingRevisions[qid]||(state.fsrsRatingRevisions[qid]=[]),now=Math.max(Date.now(),...list.filter(a=>a.ratingOf===attempt.id).map(a=>Number(a.revisedAt||a.at||0)+1));
    list.push({id:`rating_${now}_${Math.random().toString(16).slice(2)}`,isRatingRevision:true,ratingOf:attempt.id,rating:Number(rating),at:now,revisedAt:now,schedulerVersion:NK_FSRS_VERSION});
    nkFsrsReplay(qid,false);saveState();return true;
  }
  function nkFsrsCommitPending(qid,rating=3){
    const s=state.activeSession,p=s?.pendingRating?.[qid];if(!p)return false;
    delete s.pendingRating[qid];nkFsrsRecordAttempt(qid,p.selected,p.timeSpent,p.source,rating,p.reviewedAt,p.id);saveState();return true;
  }
  function nkRateCurrent(rating,questionId,sessionId){
    const s=state.activeSession,qid=s?.questionIds?.[s.index];
    if(s?.mode!=='practice'||!qid||(questionId!=null&&String(questionId)!==String(qid))||(sessionId!=null&&String(sessionId)!==String(s.id)))return false;
    const attempt=nkFsrsSessionRating(qid);
    if(attempt){delete s.pendingRating?.[qid];nkFsrsReviseRating(qid,attempt,rating);saveState();}
    else if(!nkFsrsCommitPending(qid,rating))return false;
    render();return true;
  }
  function nkFsrsRecoverPending(){const s=state.activeSession;if(!s?.pendingRating)return;Object.keys(s.pendingRating).forEach(qid=>nkFsrsCommitPending(qid,3));}
  function nkFsrsRetrievability(review,now=Date.now(),engine){try{return (engine||nkFsrsEngine()).get_retrievability(nkFsrsCardFromReview(review,now),new Date(now),false);}catch(_){return 1;}}
  function nkFsrsQueue(filters={}){
    const now=Date.now(),prefs=nkFsrsPreferences(),all=nkFsrsAllQuestions().filter(q=>(!filters.subject||q.subject===filters.subject)&&(!filters.bank||q.bank===filters.bank)&&(!filters.topic||String(q.chapterId)===String(filters.topic))&&nkFsrsEligibility(q)),due=[];
    const ladder=nkReviewMode()==='ladder';
    const ladderMap=ladder?new Map():null;
    if(ladder){
      all.forEach(q=>{const st=nkLadderState(q.id,now);if(st.isDue){ladderMap.set(String(q.id),st);due.push(q);}});
      due.sort((a,b)=>{const sa=ladderMap.get(String(a.id)),sb=ladderMap.get(String(b.id));if(sa.recurring!==sb.recurring)return sa.recurring?-1:1;if(sa.step!==sb.step)return sa.step-sb.step;return Number(sa.due||0)-Number(sb.due||0)||String(a.id).localeCompare(String(b.id));});
    }else{
      all.forEach(q=>{if(nkFsrsIsDue(state.reviews[q.id],now))due.push(q);});
      // Learning steps first (by due time), then reviews from least to most
      // retrievable, then submitted-as-skipped questions that have never been
      // answered (no memory to protect yet, so they never crowd out real reviews).
      const rank=r=>!r?2:nkFsrsIsLearning(r)?0:1;
      // One engine and one retrievability value per card: the comparator used to
      // build an engine per comparison, which cost hundreds of milliseconds on a
      // large due backlog (the queue is rebuilt on every Home/Revision render).
      const retrEngine=nkFsrsEngine(prefs),retrOf=new Map();
      due.forEach(q=>{const r=state.reviews[q.id];retrOf.set(String(q.id),rank(r)===0?0:Number(nkFsrsRetrievability(r,now,retrEngine))||0);});
      due.sort((a,b)=>{const ar=state.reviews[a.id],br=state.reviews[b.id],ak=rank(ar),bk=rank(br);if(ak!==bk)return ak-bk;if(ak===0)return Number(ar?.due||0)-Number(br?.due||0)||String(a.id).localeCompare(String(b.id));return retrOf.get(String(a.id))-retrOf.get(String(b.id))||Number(ar?.due||0)-Number(br?.due||0)||String(a.id).localeCompare(String(b.id));});
    }
    const today=new Date(now).toDateString(),seen=new Set();
    // `seen` counts every card reviewed today, including those a review just
    // moved out of `due`: the daily cap is spent by them. Only questions with
    // attempts can count, so scan those instead of the whole pool.
    const pool=new Set(nkFsrsAllQuestions().map(q=>String(q.id)));
    Object.keys(state.attempts||{}).forEach(id=>{if(!pool.has(String(id)))return;const daily=nkFsrsActiveAttempts(id).filter(a=>a.schedulerVersion===NK_FSRS_VERSION&&['fsrs-review','spaced-review'].includes(a.source)&&new Date(a.at).toDateString()===today);if(daily.length)seen.add(String(id));});
    const repeatIds=ladder?new Set():new Set(due.filter(q=>seen.has(String(q.id))&&[1,3].includes(Number(state.reviews?.[q.id]?.state))).map(q=>String(q.id)));
    const firstToday=due.filter(q=>!seen.has(String(q.id))),remaining=Math.max(0,prefs.dailyCap-seen.size),admittedIds=new Set(firstToday.slice(0,remaining).map(q=>String(q.id)));
    const cards=due.filter(q=>repeatIds.has(String(q.id))||admittedIds.has(String(q.id)));
    return {cards,due,totalDue:due.length,rolledOver:Math.max(0,firstToday.length-admittedIds.size)};
  }
  if(typeof nkMemoByState==='function')nkFsrsQueue=nkMemoByState(nkFsrsQueue,(filters={})=>JSON.stringify(filters||{}),queue=>({...queue,cards:queue.cards.slice(),due:queue.due.slice()}));
  function nkFsrsCounts(now=Date.now()){
    const counts={eligible:0,due:0,learning:0,relearning:0,young:0,mature:0,overdue:0,attention:0};
    if(nkReviewMode()==='ladder'){
      nkFsrsAllQuestions().forEach(q=>{if(!nkFsrsEligibility(q))return;const st=nkLadderState(q.id,now);if(!st.active)return;counts.eligible++;if(st.isDue){counts.due++;if(st.due&&now-st.due>=NK_FSRS_DAY)counts.overdue++;}if(st.step===0){counts.learning++;counts.young++;}else counts.mature++;if(st.recurring){counts.relearning++;counts.attention++;}});
      return counts;
    }
    nkFsrsAllQuestions().forEach(q=>{if(!nkFsrsEligibility(q))return;counts.eligible++;const r=state.reviews[q.id],at=Number(r?.due||r?.nextReviewAt||0);if(nkFsrsIsDue(r,now)){counts.due++;if(r&&now-at>=NK_FSRS_DAY)counts.overdue++;}if(Number(r?.state)===1)counts.learning++;else if(Number(r?.state)===3)counts.relearning++;else if(r&&Number(r.stability)>=21)counts.mature++;else if(r)counts.young++;if(r?.needsAttention)counts.attention++;});return counts;
  }
  function nkFsrsForecast(){
    const out=Array(7).fill(0),edges=[];for(let i=1;i<=7;i++){const d=new Date();d.setHours(0,0,0,0);d.setDate(d.getDate()+i);edges.push(d.getTime());}
    const ladder=nkReviewMode()==='ladder';
    nkFsrsAllQuestions().forEach(q=>{if(!nkFsrsEligibility(q))return;const at=ladder?Number(nkLadderState(q.id).due||0):Number(state.reviews[q.id]?.due||state.reviews[q.id]?.nextReviewAt||0);if(!at){out[0]++;return;}const day=edges.findIndex(edge=>at<edge);if(day>=0)out[day]++;});return out;
  }
  function nkStartTodaysReview(subject='',topic=''){
    const queue=nkFsrsQueue({subject,topic});if(!queue.cards.length){showToast('No attempted or submitted-as-skipped questions are due for this selection.');return;}
    BY_ID=nkFsrsAllById();startSession(queue.cards.map(q=>q.id),'practice',"Today's Review",'spaced-review');if(queue.rolledOver)showToast(`${queue.rolledOver} due cards roll forward.`);
  }
  function nkFsrsTopicOptions(subject){const item=SUBJECTS.find(s=>s.subject===subject),select=document.getElementById('nk-fsrs-topic');if(!select)return;select.innerHTML='<option value="">All topics</option>'+((item?.topics||[]).map(t=>`<option value="${esc(t.id)}">${esc(t.title||t.name)}</option>`).join(''));}
  function nkFsrsQueueDialog(){navigate('fsrs');}
  function nkFsrsUndo(){
    nkFsrsRecoverPending();
    let hit=null,qid=null;Object.keys(state.attempts||{}).forEach(id=>{
      const active=nkFsrsActiveAttempts(id),ids=new Set(active.map(a=>String(a.id))),edits=state.fsrsRatingRevisions?.[id]||[],undone=new Set(edits.filter(a=>a.isUndo).map(a=>String(a.undoOf)));
      [...active,...edits.filter(a=>!a.isUndo&&!undone.has(String(a.id))&&ids.has(String(a.ratingOf)))].forEach(a=>{if(!hit||Number(a.at)>Number(hit.at)||(Number(a.at)===Number(hit.at)&&String(a.id)>String(hit.id))){hit=a;qid=id;}});
    });if(!hit){showToast('Nothing to undo.');return;}
    const now=Math.max(Date.now(),Number(hit.at||0)+1),event={id:`undo_${now}_${Math.random().toString(16).slice(2)}`,isUndo:true,undoOf:hit.id,at:now,schedulerVersion:NK_FSRS_VERSION};
    if(hit.isRatingRevision)state.fsrsRatingRevisions[qid].push({...event,isRatingRevision:true,ratingOf:hit.ratingOf,rating:hit.rating,revisedAt:now});else state.attempts[qid].push(event);
    nkFsrsReplay(qid,false);saveState();showToast('Most recent rating undone.');render();
  }
  function nkFsrsSetPreference(name,value){const p=nkFsrsPreferences(),bounds={desiredRetention:[80,97],dailyCap:[20,300],maximumInterval:[30,3650],ladderStep1Days:[3,14],ladderStep2Days:[14,60]},b=bounds[name];if(!b)return;const s=typeof value==='string'?value.trim():value;if((typeof s!=='number'&&typeof s!=='string')||s==='')return;const n=Number(s);if(!Number.isFinite(n))return;p[name]=name==='desiredRetention'?Math.min(b[1],Math.max(b[0],n))/100:Math.round(Math.min(b[1],Math.max(b[0],n)));state.fsrsPreferencesAt={...(state.fsrsPreferencesAt||{}),[name]:Date.now()};}
  let nkFsrsDraft=null,nkFsrsPendingRoute=null;
  const nkFsrsFields=[['desiredRetention','Desired retention','%',80,97,'How often you aim to remember a card. Higher retention means more reviews.'],['dailyCap','Daily review limit','cards',20,300,'Limits due review work. Excess due questions roll forward.'],['maximumInterval','Longest review interval','days',30,3650,'The maximum gap before a question returns for review.']];
  const nkLadderFields=[['ladderStep1Days','First cooldown','days',3,14,'Wait before retrying a missed, guessed or skipped question.'],['ladderStep2Days','Second cooldown','days',14,60,'Wait after one correct retry before the final check.']];
  function nkFsrsReadSettings(){const p=nkFsrsPreferences();return {desiredRetention:String(Math.round(p.desiredRetention*100)),dailyCap:String(p.dailyCap),maximumInterval:String(p.maximumInterval),learningInSession:p.learningInSession,advanceAfterRating:p.advanceAfterRating?'1':'0',reviewMode:p.reviewMode,ladderStep1Days:String(p.ladderStep1Days),ladderStep2Days:String(p.ladderStep2Days)};}
  // Review-session choices (not numbers): stamped per field like the others so sync merges each one.
  const nkFsrsSessionFields=[['learningInSession','Learning cards',[['end','Round 2 at the end'],['off','Off']],'Cards you miss, or rate Hard while still learning, come back once the rest of the set is done. Off keeps one pass.'],['advanceAfterRating','Advance after rating',null,'Hard, Good or Easy saves the rating and moves on. A wrong answer waits for Next.']];
  function nkFsrsSetSessionPreference(name,value){
    const p=nkFsrsPreferences();
    if(name==='learningInSession'){if(!NK_FSRS_LEARNING_MODES.includes(String(value)))return false;p.learningInSession=String(value)==='off'?'off':'end';}
    else if(name==='advanceAfterRating')p.advanceAfterRating=value===true||value==='1'||value==='true';
    else if(name==='reviewMode'){if(!NK_REVIEW_MODES.includes(String(value)))return false;p.reviewMode=String(value)==='fsrs'?'fsrs':'ladder';}
    else return false;
    state.fsrsPreferencesAt={...(state.fsrsPreferencesAt||{}),[name]:Date.now()};return true;
  }
  function nkFsrsDirty(){return nkFsrsDraft&&JSON.stringify(nkFsrsDraft)!==JSON.stringify(nkFsrsReadSettings());}
  function nkFsrsEditSetting(key,value){
    if(!nkFsrsDraft)nkFsrsDraft=nkFsrsReadSettings();
    const prevMode=nkFsrsDraft.reviewMode;
    nkFsrsDraft[key]=value;
    if(key==='reviewMode'&&value!==prevMode&&route.page==='fsrs-settings'){render();return;}
    const status=document.getElementById('nk-fsrs-save-status');if(status)status.textContent=nkFsrsDirty()?'Unsaved changes':'All changes saved';
    const warning=document.getElementById('nk-fsrs-high-retention');if(warning)warning.hidden=Number(nkFsrsDraft.desiredRetention)<=95;
  }
  function nkFsrsSaveSettings(){
    if(!nkFsrsDraft)return true;
    const isLadder=nkFsrsDraft.reviewMode!=='fsrs';
    const activeFields=isLadder?nkLadderFields:nkFsrsFields;
    if(activeFields.some(([key,label,unit,min,max])=>!String(nkFsrsDraft[key]).trim()||!Number.isInteger(Number(nkFsrsDraft[key]))||Number(nkFsrsDraft[key])<min||Number(nkFsrsDraft[key])>max)){showToast('Enter a whole number within each displayed range.','bad');document.querySelector('.nk-fsrs-settings input:invalid')?.reportValidity();return false;}
    const saved=nkFsrsReadSettings();
    if(nkFsrsDraft.reviewMode!==saved.reviewMode)nkFsrsSetSessionPreference('reviewMode',nkFsrsDraft.reviewMode);
    activeFields.forEach(([key])=>nkFsrsSetPreference(key,nkFsrsDraft[key]));
    if(!isLadder)nkFsrsSessionFields.forEach(([key])=>{if(String(nkFsrsDraft[key])!==saved[key])nkFsrsSetSessionPreference(key,nkFsrsDraft[key]);});
    saveState();nkFsrsDraft=nkFsrsReadSettings();showToast('Revision settings saved.','good');render();return true;
  }
  function nkFsrsCancelSettings(){nkFsrsDraft=null;navigate('more');}
  function nkFsrsLeaveSettings(choice){
    if(choice==='stay'){nkFsrsPendingRoute=null;document.getElementById('nk-fsrs-unsaved')?.remove();return;}
    if(choice==='save'&&!nkFsrsSaveSettings())return;
    const next=nkFsrsPendingRoute||{page:'more'};nkFsrsPendingRoute=null;nkFsrsDraft=null;document.getElementById('nk-fsrs-unsaved')?.remove();navigate(next.page,next.id);
  }
  function nkFsrsAskToLeave(next){
    nkFsrsPendingRoute=next;if(document.getElementById('nk-fsrs-unsaved'))return;
    document.body.insertAdjacentHTML('beforeend',`<div class="modal-backdrop" id="nk-fsrs-unsaved"><section class="modal card" role="dialog" aria-modal="true" aria-labelledby="nk-fsrs-unsaved-title"><h2 id="nk-fsrs-unsaved-title">Save your changes?</h2><p>Your review preferences have unsaved changes.</p><div class="nk-fsrs-leave-actions"><button class="primary-btn" onclick="window.QB.nkFsrsLeaveSettings('save')">Save and leave</button><button class="ghost-btn" onclick="window.QB.nkFsrsLeaveSettings('discard')">Discard changes</button><button class="ghost-btn" onclick="window.QB.nkFsrsLeaveSettings('stay')">Keep editing</button></div></section></div>`);
    document.querySelector('#nk-fsrs-unsaved button')?.focus();
  }
  function nkFsrsGuardRoute(){
    if(nkFsrsDraft&&route.page!=='fsrs-settings'){
      if(nkFsrsDirty()){const next={...route};history.replaceState(null,'','#fsrs-settings');route={page:'fsrs-settings'};nkFsrsAskToLeave(next);return true;}
      nkFsrsDraft=null;
    }return false;
  }
  // Review-session choices: a two-option segmented control and a switch, laid out as one settings group.
  function nkFsrsSessionSettingsMarkup(){
    const [mode,advance]=nkFsrsSessionFields,value=nkFsrsDraft.learningInSession,on=nkFsrsDraft.advanceAfterRating==='1';
    const options=mode[2].map(([v,label])=>`<label class="nk-fsrs-segment-option"><input type="radio" name="fsrs-${mode[0]}" value="${v}" ${v===value?'checked':''} onchange="window.QB.nkFsrsEditSetting('${mode[0]}',this.value)"><span>${label}</span></label>`).join('');
    return `<div class="nk-fsrs-choice" role="group" aria-labelledby="fsrs-${mode[0]}-label" aria-describedby="fsrs-${mode[0]}-help"><div class="nk-fsrs-choice-copy"><strong id="fsrs-${mode[0]}-label">${mode[1]}</strong><small id="fsrs-${mode[0]}-help">${mode[3]}</small></div><div class="nk-fsrs-segment" id="fsrs-${mode[0]}" role="radiogroup" aria-labelledby="fsrs-${mode[0]}-label">${options}</div></div>`
      +`<label class="nk-fsrs-choice nk-fsrs-toggle" for="fsrs-${advance[0]}"><span class="nk-fsrs-choice-copy"><strong>${advance[1]}</strong><small id="fsrs-${advance[0]}-help">${advance[3]}</small></span><input class="nk-fsrs-switch" id="fsrs-${advance[0]}" aria-describedby="fsrs-${advance[0]}-help" type="checkbox" role="switch" ${on?'checked':''} onchange="window.QB.nkFsrsEditSetting('${advance[0]}',this.checked?'1':'0')"></label>`;
  }
  function nkFsrsSettingsMarkup(){
    if(!nkFsrsDraft)nkFsrsDraft=nkFsrsReadSettings();
    const isLadder=nkFsrsDraft.reviewMode!=='fsrs';
    const field=([key,label,unit,min,max,help])=>`<label class="nk-fsrs-field" for="fsrs-${key}"><span><strong>${label}</strong><small id="fsrs-${key}-help">${help}</small><em>${min}–${max} ${unit}</em></span><span class="nk-fsrs-value"><input id="fsrs-${key}" aria-describedby="fsrs-${key}-help" type="number" inputmode="numeric" required step="1" min="${min}" max="${max}" value="${esc(nkFsrsDraft[key])}" oninput="window.QB.nkFsrsEditSetting('${key}',this.value)"><b>${unit}</b></span></label>`;
    const modePicker=`<section class="nk-fsrs-settings-section nk-fsrs-session-settings" aria-labelledby="nk-review-mode-title"><div class="nk-fsrs-choice" role="group" aria-labelledby="nk-review-mode-title" aria-describedby="nk-review-mode-help"><div class="nk-fsrs-choice-copy"><strong id="nk-review-mode-title">Review mode</strong><small id="nk-review-mode-help">Mistake ladder schedules only misses, guesses and skipped questions. Classic FSRS schedules every answered question.</small></div><div class="nk-fsrs-segment" id="fsrs-reviewMode" role="radiogroup" aria-labelledby="nk-review-mode-title">${[['ladder','Mistake ladder'],['fsrs','Classic FSRS']].map(([v,label])=>`<label class="nk-fsrs-segment-option"><input type="radio" name="fsrs-reviewMode" value="${v}" ${v===nkFsrsDraft.reviewMode?'checked':''} onchange="window.QB.nkFsrsEditSetting('reviewMode',this.value)"><span>${label}</span></label>`).join('')}</div></div></section>`;
    const body=isLadder
      ? `<section class="nk-fsrs-settings-section"><header><span>01</span><div><h2>Cooldown steps</h2><p>Two checks before a missed question clears</p></div></header>${field(nkLadderFields[0])}${field(nkLadderFields[1])}</section><p class="nk-fsrs-settings-note">Only misses, answers marked Guess, and skipped questions (passed between two answers, or studied for 15 seconds) enter review. Solid correct answers and unattempted questions never repeat.</p>`
      : `<section class="nk-fsrs-settings-section"><header><span>01</span><div><h2>Memory goal</h2><p>Balance confidence and workload</p></div></header>${field(nkFsrsFields[0])}<p id="nk-fsrs-high-retention" class="nk-fsrs-warning" ${Number(nkFsrsDraft.desiredRetention)<=95?'hidden':''}>Above 95% can increase your review workload sharply.</p></section><section class="nk-fsrs-settings-section"><header><span>02</span><div><h2>Daily pace</h2><p>Keep review work bounded</p></div></header>${field(nkFsrsFields[1])}</section><section class="nk-fsrs-settings-section"><header><span>03</span><div><h2>Long-term recall</h2><p>Keep knowledge within reach</p></div></header>${field(nkFsrsFields[2])}</section><section class="nk-fsrs-settings-section nk-fsrs-session-settings" aria-labelledby="nk-fsrs-session-title"><h2 class="nk-fsrs-group-title" id="nk-fsrs-session-title">During a review</h2>${nkFsrsSessionSettingsMarkup()}</section><p class="nk-fsrs-settings-note">FSRS schedules every answered question. When you finish a session, an unanswered question enters review if you moved past it (it comes before your last answered question) or spent real time on it; questions you never opened are never added, and pausing adds nothing.</p>`;
    return shell(`<div class="nk-app-v114 nk-fsrs-customization nk-fsrs-settings"><button class="nk-back-link" onclick="window.QB.nav('more')">${navIcon('back',18)} More</button><header class="nk-fsrs-settings-hero"><span class="nk-fsrs-settings-mark">${navIcon('clock',28)}</span><div class="nk-kicker">Review</div><h1>Your review rhythm</h1><p>${isLadder?'Revisit only misses, guesses and skipped questions.':'Build lasting recall at a pace that works for you.'}</p></header>${modePicker}${body}<button class="nk-text-link" onclick="window.QB.nkFsrsUndo()">Undo most recent rating</button><footer class="nk-fsrs-settings-save"><small id="nk-fsrs-save-status" role="status">${nkFsrsDirty()?'Unsaved changes':'All changes saved'}</small><div><button class="ghost-btn" onclick="window.QB.nkFsrsCancelSettings()">Cancel</button><button class="primary-btn" onclick="window.QB.nkFsrsSaveSettings()">Save changes</button></div></footer></div>`,'more');
  }
  const nkFsrsOriginalMore=morePage;morePage=function(){return nkFsrsOriginalMore().replace('</main>',`<button class="nk-fsrs-settings-entry" onclick="window.QB.nav('fsrs-settings')"><span class="nk-fsrs-settings-mark">${navIcon('clock',24)}</span><span><strong>Revision settings</strong><small>Review mode, cooldown steps, and Classic FSRS options</small></span>${navIcon('chevron',20)}</button></main>`);};
  const nkFsrsOriginalActionBar=practiceActionBar;
  practiceActionBar=function(){
    const out=nkFsrsOriginalActionBar.apply(this,arguments),s=state.activeSession,qid=s?.questionIds?.[s.index],markup=qid?nkFsrsRatingMarkup(qid):'';
    if(!markup||s?.mode!=='practice')return out;
    return out.replace('nk-session-footer','nk-session-footer nk-fsrs-docked').replace('<div class="fixed-actions-inner">',markup+'<div class="fixed-actions-inner">');
  };
  function nkFsrsSessionAttemptSource(s){const origins=[s?.originRoute,s?.context].map(x=>String(x||''));if(origins.some(origin=>origin==='fsrs'||origin==='spaced-review'))return'fsrs-review';return s?.studyModuleId?'study-module':'practice';}
  const nkFsrsOriginalSubmitPractice=submitPractice;submitPractice=function(){const s=state.activeSession;if(!s||s.mode!=='practice')return;const q=BY_ID[s.questionIds[s.index]]||nkFsrsAllById()[s.questionIds[s.index]];if(!q||s.submitted[q.id])return;const sel=s.answers[q.id];if(!sel)return;savePracticeElapsed();s.submitted[q.id]=true;const correct=Number(q.correctOption)===Number(sel),source=nkFsrsSessionAttemptSource(s);haptic(correct?[16,18,16]:[10,32,10]);if(correct){s.pendingRating=s.pendingRating||{};s.pendingRating[q.id]={id:`pending_${Date.now()}_${Math.random().toString(16).slice(2)}`,selected:Number(sel),timeSpent:s.questionTimes[q.id]||0,source,reviewedAt:Date.now()};saveState();}else nkFsrsRecordAttempt(q.id,sel,s.questionTimes[q.id]||0,source,1);render();};
  const nkFsrsOriginalNext=nextQ;nextQ=function(){const s=state.activeSession,qid=s?.questionIds?.[s.index];if(qid)nkFsrsCommitPending(qid,3);return nkFsrsOriginalNext.apply(this,arguments);};
  const nkFsrsOriginalPrev=prevQ;prevQ=function(){const s=state.activeSession,qid=s?.questionIds?.[s.index];if(qid)nkFsrsCommitPending(qid,3);return nkFsrsOriginalPrev.apply(this,arguments);};
  const nkFsrsOriginalGo=goIndex;goIndex=function(){const s=state.activeSession,qid=s?.questionIds?.[s.index];if(qid)nkFsrsCommitPending(qid,3);return nkFsrsOriginalGo.apply(this,arguments);};
  const nkFsrsOriginalRetry=retryCurrent;retryCurrent=function(){const s=state.activeSession,qid=s?.questionIds?.[s.index];if(qid)nkFsrsCommitPending(qid,3);return nkFsrsOriginalRetry.apply(this,arguments);};
  let nkFsrsSessionOrigin=null;
  const nkFsrsOriginalEnd=endSession;endSession=function(){nkFsrsSessionOrigin=state.activeSession?.originRoute;const s=state.activeSession,qid=s?.questionIds?.[s.index];if(qid)nkFsrsCommitPending(qid,3);return nkFsrsOriginalEnd.apply(this,arguments);};
  const nkFsrsOriginalNavigate=navigate;navigate=function(page,id){if(page==='result'){const t=state.tests.find(t=>String(t.id)===String(id));if(t){t.originRoute=state.activeSession?.originRoute||nkFsrsSessionOrigin||t.originRoute||(t.kind==='practice'?'topics':'tests');saveState();}nkFsrsSessionOrigin=null;}if(route.page==='fsrs-settings'&&page!=='fsrs-settings'&&nkFsrsDirty()){nkFsrsAskToLeave({page,id});return;}const s=state.activeSession,qid=s?.questionIds?.[s.index];if(qid)nkFsrsCommitPending(qid,3);return nkFsrsOriginalNavigate.apply(this,arguments);};
  recordAttempt=nkFsrsRecordAttempt;
  qAttempts=function(qid){return nkFsrsActiveAttempts(qid);};
  if(typeof wrongQuestions==='function')wrongQuestions=function(){return QUESTIONS.filter(q=>nkFsrsPracticeMistake(q.id));};
  window.addEventListener('pagehide',()=>nkFsrsRecoverPending());
  /* NK_FSRS_V6_END */
