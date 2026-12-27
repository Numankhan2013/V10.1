  /* NK_TIMED_RESUME_CARD_V1_START */
  function nkTimedResumeDetails(s){
    const ids=s.questionIds||[],total=ids.length,strict=s.timerMode==='per-question';
    const expired=typeof nkTimedSessionExpired==='function'&&nkTimedSessionExpired(s);
    const cur=String(ids[s.index]);
    const strictMore=strict&&expired&&ids.some(id=>String(id)!==cur&&!s.strictExpired?.[String(id)]);
    return {total,answered:ids.filter(id=>Boolean(s.answers?.[id])).length,
      marked:ids.filter(id=>s.markedForReview?.[String(id)]===true).length,
      expired,strictMore,
      kind:strict?'Topic test':'Timed test'};
  }
  function nkTimedFocusCard(){
    const s=state.activeSession;
    if(!s||s.mode!=='exam'||s.lifecycle==='submitted')return '';
    const {total,answered,marked,expired,strictMore,kind}=nkTimedResumeDetails(s);
    if(!total)return '';
    const label=strictMore?'Topic test · question time is up':expired?'Timed test · time is up':'Timed test in progress';
    const note=strictMore?'Continue to the next unlocked question.':expired?'Finish the timed test to see your result.':'The timer keeps running while you are away.';
    const cta=strictMore?'Next question':expired?'Finish timed test':'Resume timed test';
    return `<section class="nk-home-focus-card nk-home-timed-focus" aria-label="Today's Focus: timed test in progress"><div class="nk-home-focus-label">${label}</div><h2>${esc(s.title||kind)}</h2><p>${answered} of ${total} answered · ${marked} marked for review</p><p>${note}</p><button type="button" class="nk-focus-primary nk-home-focus-action" onclick="window.QB.nkResumeTimedTest()"><span>${cta}</span><span aria-hidden="true">→</span></button></section>`;
  }
  function nkTimedResumeCard(place){
    const s=state.activeSession;
    if(!s||s.mode!=='exam'||s.lifecycle==='submitted')return '';
    const {total,answered,marked,expired,strictMore,kind}=nkTimedResumeDetails(s);
    if(!total)return '';
    const kicker=strictMore?'QUESTION TIME UP':expired?'TIME LIMIT REACHED':'TEST IN PROGRESS';
    const note=strictMore?'Continue to the next unlocked question.':expired?'Finish the timed test to see your result.':'The timer keeps running while you are away.';
    const cta=strictMore?'Next question':expired?'Finish timed test':'Resume timed test';
    return `<section class="nk-timed-resume is-${place}" aria-label="Timed test in progress"><div class="nk-timed-resume-copy"><span>${kicker}</span><h2>${esc(s.title||kind)}</h2><p>${answered} of ${total} answered${marked?` · ${marked} marked for review`:''}</p><small>${note}</small></div><button type="button" onclick="window.QB.nkResumeTimedTest()">${cta} ${navIcon('chevron',17)}</button></section>`;
  }
  function nkResumeTimedTest(){
    const s=state.activeSession;
    if(!s||s.mode!=='exam'){showToast('There is no timed test in progress.','bad');return false;}
    if(typeof nkTimedSessionExpired==='function'&&nkTimedSessionExpired(s)){
      if(s.timerMode==='per-question')nkExpireTopicQuestion();
      else submitExam(true);
      if(state.activeSession?.mode!=='exam')return true;
    }
    navigate('exam');return true;
  }
  /* NK_TIMED_RESUME_CARD_V1_END */
