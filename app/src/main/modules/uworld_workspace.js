  /* NK_UWORLD_WORKSPACE_V1_START */
  // The question screen for bank 'UWorld' only: toolbar, question rail, status bar,
  // select-then-Submit answering, and the explanation beside the question.
  // It re-composes the shared session markup and never owns an answer: Submit goes
  // through submitPractice, so attempts, recall and sync stay with the shared engine.
  const NK_UW_WIDE='(min-width: 768px)',NK_UW_PREFS={size:'nkq.uw.size',rail:'nkq.uw.rail',layout:'nkq.uw.layout'};
  function nkUwIs(q){return q?.bank==='UWorld';}
  function nkUwWide(){return typeof matchMedia==='function'&&matchMedia(NK_UW_WIDE).matches;}
  function nkUwPref(key,fallback){try{return localStorage.getItem(NK_UW_PREFS[key])??fallback;}catch(_){return fallback;}}
  function nkUwSetPref(key,value){try{localStorage.setItem(NK_UW_PREFS[key],String(value));}catch(_){/* storage blocked: the choice lasts for this page */}}
  function nkUwIcon(name){
    const paths={
      flag:'<path d="M5 21V4h11l-2 4 2 4H5"/>',rail:'<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M9 4v16"/>',
      split:'<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M12 4v16"/>',
      calc:'<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 7h8M8.5 12h.01M12 12h.01M15.5 12h.01M8.5 16h.01M12 16h.01M15.5 16h.01"/>',
      text:'<path d="M3 18 8 6l5 12M4.7 14h6.6M15 18l3-7 3 7M16 15.8h4"/>',theme:'<circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 1 0 16Z" fill="currentColor"/>',
      full:'<path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/>',more:'<path d="M5 12h.01M12 12h.01M19 12h.01"/>',
      left:'<path d="m15 5-7 7 7 7"/>',right:'<path d="m9 5 7 7-7 7"/>',check:'<path d="m5 12.5 4.5 4.5L19 7"/>',cross:'<path d="m6 6 12 12M18 6 6 18"/>',
      clock:'<circle cx="12" cy="12" r="8"/><path d="M12 7.5V12l3 2"/>',chart:'<path d="M5 20V11M12 20V4M19 20v-6"/>',pause:'<path d="M9 6v12M15 6v12"/>',stop:'<rect x="6" y="6" width="12" height="12" rx="1.5"/>'
    };
    return `<svg class="nk-uw-icon" viewBox="0 0 24 24" aria-hidden="true">${paths[name]||''}</svg>`;
  }
  function nkUwCurrent(){const s=state.activeSession,q=s?nkCurrentQuestion():null;return nkUwIs(q)?{s,q}:null;}
  function nkUwClock(ms){const n=Math.max(0,Math.floor((Number(ms)||0)/1000)),p=v=>String(v).padStart(2,'0');return `${p(Math.floor(n/3600))}:${p(Math.floor(n/60)%60)}:${p(n%60)}`;}
  function nkUwElapsed(s){
    const spent=Object.values(s?.questionTimes||{}).reduce((sum,ms)=>sum+(Number(ms)||0),0);
    return spent+(s?.questionEnteredAt?Math.max(0,Date.now()-Number(s.questionEnteredAt)):0);
  }
  // The time the answer took; time spent reading the explanation afterwards does not count.
  function nkUwAnswerTime(s,q){
    if(s.mode!=='practice')return Number(s.questionTimes?.[q.id]||0);
    const pending=s.pendingRating?.[q.id];if(pending)return Number(pending.timeSpent||0);
    const mine=qAttempts(q.id).filter(a=>String(a.sessionId)===String(s.id)&&!a.isRatingRevision&&!a.isUndo).at(-1);
    return Number(mine?.timeSpent??s.questionTimes?.[q.id]??0);
  }

  /* Difficulty: one to five stars from the source's own "answered correctly" figure,
     on the bank's frozen percentile cutoffs (question_rarity.js). */
  function nkUwDifficulty(q){
    const percent=nkUworldCorrectPercent(q);if(percent==null)return null;
    const cut=NK_RARITY_CUTOFFS.UWorld,n=Number(percent);if(!Number.isFinite(n))return null;
    const stars=n<cut.legendary?5:n<cut.great?4:n<cut.rare?3:n<78?2:1;
    return {stars,percent:n,label:['','Easy','Moderate','Challenging','Hard','Very hard'][stars]};
  }
  function nkUwTrap(q){
    const selection=(q.uworldDocument?q.uworldDocument.statistics?.selection_percent:null)||Object.fromEntries((q.uworldSource?.options||[]).map(o=>[o.label,o.selection_percent]));
    const correct=(q.options||[])[(q.correctOption||0)-1]?.letter,percent=nkUworldCorrectPercent(q);
    if(percent==null||!nkQuestionRarity({source:'UWorld',percent,selection,correct,optionCount:(q.options||[]).length})?.trap)return '';
    const top=Object.entries(selection).filter(([letter,value])=>letter!==correct&&Number.isFinite(Number(value))).sort((a,b)=>b[1]-a[1])[0];
    return top?`<p class="nk-uw-trap"><strong>Common trap.</strong> ${esc(top[1])}% chose ${esc(top[0])}.</p>`:'';
  }
  function nkUwVerdict(s,q){
    const selected=Number(s.answers?.[q.id])||0,ok=selected===Number(q.correctOption),kind=!selected?'is-omitted':ok?'is-correct':'is-wrong';
    const letter=(q.options||[])[(q.correctOption||0)-1]?.letter||'',level=nkUwDifficulty(q),stats=[];
    if(level)stats.push(`<div>${nkUwIcon('chart')}<span><b>${esc(level.percent)}%</b><small>Answered correctly</small></span></div>`);
    if(selected)stats.push(`<div>${nkUwIcon('clock')}<span><b>${esc(nkFormatQuestionTime(nkUwAnswerTime(s,q)))}</b><small>Time to answer</small></span></div>`);
    if(level)stats.push(`<div class="nk-uw-difficulty"><span><b class="nk-uw-stars" role="img" aria-label="Difficulty ${level.stars} of 5">${[1,2,3,4,5].map(n=>`<i class="${n<=level.stars?'is-on':''}">★</i>`).join('')}</b><small>${level.label}</small></span></div>`);
    return `<section class="nk-uw-verdict ${kind}" aria-label="Result"><div class="nk-uw-verdict-main"><strong>${!selected?'Omitted':ok?'Correct':'Incorrect'}</strong>${ok?'':`<span>Correct answer <b>${esc(letter)}</b></span>`}</div>${stats.length?`<div class="nk-uw-stats">${stats.join('')}</div>`:''}</section>${nkUwTrap(q)}`;
  }

  /* Rail */
  function nkUwRail(s){
    const pass=typeof nkRlqDueSession==='function'&&nkRlqDueSession(s)&&typeof nkRlqPass==='function'?nkRlqPass(s):null;
    let number=0;
    const items=s.questionIds.map((id,i)=>{
      if(pass&&!pass.ids.includes(String(id)))return '';
      number++;
      const q=nkPracticeResumeQuestion(id),answer=s.answers?.[id],revealed=s.mode==='review'||(s.mode==='practice'&&Boolean(s.submitted?.[id]));
      const flagged=s.mode!=='review'&&typeof nkNsIsFlagged==='function'&&nkNsIsFlagged(String(id)),marked=Boolean(s.markedForReview?.[String(id)]||(s.mode!=='exam'&&state.bookmarks?.[id]));
      const status=flagged?'not studied':revealed?(!answer?'omitted':Number(q?.correctOption)===Number(answer)?'correct':'incorrect'):answer?(s.mode==='exam'?'answered':'selected, not submitted'):'unanswered';
      const mark=status==='correct'?nkUwIcon('check'):status==='incorrect'?nkUwIcon('cross'):status==='unanswered'?'<i class="nk-uw-dot"></i>':'';
      return `<button type="button" class="nk-uw-rail-item is-${status.split(/[ ,]/)[0]}${i===s.index?' is-current':''}" ${i===s.index?'aria-current="true"':''} ${nkStrictLocked(s,id)?'disabled':''} aria-label="Go to item ${number}, ${status}${marked?', marked':''}" onclick="window.QB.nkUwGo(${i})"><span>${number}</span>${mark}${marked?`<b class="nk-uw-rail-flag">${nkUwIcon('flag')}</b>`:''}</button>`;
    }).join('');
    return `<nav class="nk-uw-rail" aria-label="Question status"><h2>Question Status</h2>${items}</nav>`;
  }
  function nkUwTool(action,icon,label,extra=''){return `<button type="button" class="nk-uw-tool" data-uw="${action}" onclick="window.QB.nkUwTool('${action}')" ${extra}>${nkUwIcon(icon)}<span>${label}</span></button>`;}
  function nkUwTools(){
    const full=typeof document!=='undefined'&&document.fullscreenEnabled;
    return `<div class="nk-uw-tools" id="nk-uw-tools">${nkUwTool('rail','rail','Items')}${nkUwTool('layout','split','Split View')}${full?nkUwTool('full','full','Full Screen'):''}${nkUwTool('calc','calc','Calculator')}${nkUwTool('theme','theme','Reverse Color')}${nkUwTool('text','text','Text Zoom')}</div>`;
  }
  function nkUwQuestionNumber(q){return String(q.id||'').match(/(\d+)\D*$/)?.[1]||String(q.id||'');}

  // Rearranges the finished shared markup in an inert template, so features that add
  // to the shared header, footer or card (flag, recall rating, rounds) keep working.
  function nkUwCompose(html,s,q){
    if(!s||!nkUwIs(q)||typeof document==='undefined')return html;
    const template=document.createElement('template');template.innerHTML=html;
    const root=template.content,session=root.querySelector('.nk-v114-session'),head=root.querySelector('.nk-session-head'),card=root.querySelector('.question-card'),footer=root.querySelector('.nk-session-footer');
    const text=card?.querySelector('.question-text'),options=card?.querySelector('.option-list');
    if(!session||!head||!text||!options||!footer)return html;
    const wide=nkUwWide(),mode=s.mode,answered=mode==='review'||(mode==='practice'&&Boolean(s.submitted?.[q.id]));
    session.classList.add('nk-uw-session');session.classList.toggle('nk-uw-answered',answered);

    // Toolbar: item and ID, mark, previous and next, tools.
    head.classList.add('nk-uw-head');
    const count=head.querySelector('.nk-session-count'),actions=head.querySelector('.q-actions');
    const item=document.createElement('div');item.className='nk-uw-item';
    item.innerHTML=`<div class="nk-uw-item-line"><span>Item</span></div><small>Question ID ${esc(nkUwQuestionNumber(q))}</small>`;
    if(count){count.replaceWith(item);item.querySelector('.nk-uw-item-line').appendChild(count);}
    // A timed block marks questions for review; elsewhere the mark is the bookmark.
    const review=card.querySelector('.nk-exam-review-row'),star=actions?.querySelector('.bookmark-toggle'),bookmark=review?null:star;
    // One mark per question, as in the real block: a second flag beside it only confuses.
    if(review)star?.remove();
    if(bookmark){bookmark.classList.add('nk-uw-mark');bookmark.innerHTML=`<i class="nk-uw-check">${nkUwIcon('check')}</i>${nkUwIcon('flag')}<span>Mark question</span>`;}
    if(wide){
      const last=s.index>=s.questionIds.length-1,previous=footer.querySelector('.fixed-actions-inner > .ghost-btn')?.disabled;
      head.insertAdjacentHTML('beforeend',`<div class="nk-uw-nav"><button type="button" onclick="window.QB.prevQ()" ${previous?'disabled':''}>${nkUwIcon('left')}<span>Previous</span></button><button type="button" onclick="window.QB.nextQ()"><span>${last&&mode!=='review'?'Finish':'Next'}</span>${nkUwIcon('right')}</button></div>`);
    }
    head.insertAdjacentHTML('beforeend',nkUwTools());
    if(actions){head.appendChild(actions);actions.insertAdjacentHTML('beforeend',`<button type="button" class="icon-btn nk-uw-more" aria-label="Tools" aria-expanded="false" aria-controls="nk-uw-tools" onclick="window.QB.nkUwTool('more')">${nkUwIcon('more')}</button>`);}

    // Question side: stem, choices, Submit or the result, then recall.
    const left=document.createElement('div');left.className='nk-uw-question';
    text.before(left);if(review||bookmark)left.append(review||bookmark);left.append(text,options);
    const slot=document.createElement('div');slot.className='nk-uw-answer';slot.setAttribute('role','status');left.append(slot);
    if(answered)slot.innerHTML=nkUwVerdict(s,q);
    else if(mode==='practice')slot.innerHTML=`<button type="button" class="nk-uw-submit" aria-label="Submit answer" onclick="window.QB.nkUwSubmit()" ${nkUwCanSubmit(s,q)?'':'disabled'}>Submit</button>`;
    const rating=footer.querySelector('.nk-fsrs-rating');
    if(rating){slot.after(rating);footer.classList.remove('nk-fsrs-docked');}
    options.querySelectorAll('.option').forEach((option,index)=>{
      const letter=q.options[index]?.letter;if(!letter)return;
      // The percentage follows the last word of the choice, also when the choice wraps.
      const share=option.querySelector('.nk-uworld-option-percent');if(share)option.querySelector('.option-text')?.append(share);
      option.classList.toggle('nk-uw-picked',answered&&Number(s.answers?.[q.id])===letter.charCodeAt(0)-64);
      option.classList.toggle('nk-uw-struck',!answered&&nkUwStruck(s,q).has(letter));
      if(option.tagName==='BUTTON'){
        option.setAttribute('aria-pressed',String(option.classList.contains('selected')));
        // Pointer shortcut; the keyboard equivalent is Shift + the letter.
        option.insertAdjacentHTML('beforeend',`<span class="nk-uw-strike" data-letter="${esc(letter)}" aria-hidden="true" title="Cross out">ab</span>`);
      }
    });
    session.insertAdjacentHTML('afterbegin',nkUwRail(s));

    // Status bar.
    if(wide){
      const timer=session.querySelector('#exam-timer'),bar=footer.querySelector('.fixed-actions-inner');
      const label=mode==='exam'?(s.timerMode==='per-question'?'Item Time Remaining':'Block Time Remaining'):mode==='review'?'Block Time':'Block Time Elapsed';
      const canPause=mode==='practice'&&nkPracticeResumeEligible(s);
      bar.innerHTML=`<div class="nk-uw-time"><span>${label}:</span><strong class="nk-uw-elapsed">${nkUwClock(nkUwElapsed(s))}</strong></div><span class="nk-uw-mode">${mode==='exam'?'Timed':mode==='review'?'Review':'Tutor'}</span><div class="nk-uw-block">${canPause?`<button type="button" onclick="window.QB.nkPausePractice()">${nkUwIcon('pause')}<span>Suspend</span></button>`:''}<button type="button" onclick="${mode==='review'?'window.QB.endReview()':'window.QB.openSessionReview()'}">${nkUwIcon('stop')}<span>${mode==='review'?'End Review':'End Block'}</span></button></div>`;
      if(timer){bar.querySelector('.nk-uw-elapsed').replaceWith(timer);session.querySelector('.nk-exam-strip')?.remove();}
    }
    return template.innerHTML;
  }
  const nkUwPracticePage=practicePage,nkUwExamPage=examPage,nkUwReviewPage=reviewTestPage;
  function nkUwPage(original,modes){return function(){const html=original.apply(this,arguments),s=state.activeSession;return modes===s?.mode?nkUwCompose(html,s,nkCurrentQuestion()):html;};}
  practicePage=nkUwPage(nkUwPracticePage,'practice');
  examPage=nkUwPage(nkUwExamPage,'exam');
  reviewTestPage=nkUwPage(nkUwReviewPage,'review');

  /* Select, then Submit */
  function nkUwCanSubmit(s,q){return s?.mode==='practice'&&!s.submitted?.[q.id]&&nkValidQuestionOption(q,s.answers?.[q.id]);}
  // A figure the question needs can finish loading after the page is drawn.
  function nkUwRefreshSubmit(){
    const now=nkUwCurrent(),submit=document.querySelector('.nk-uw-submit');
    if(now&&submit)submit.disabled=!nkUwCanSubmit(now.s,now.q);
  }
  for(const event of ['load','error'])document.addEventListener(event,e=>{if(e.target?.matches?.('img[data-uworld-qid]'))nkUwRefreshSubmit();},true);
  function nkUwRefreshRail(){
    const now=nkUwCurrent(),rail=document.querySelector('.nk-uw-rail');if(!now||!rail)return;
    const top=rail.scrollTop;rail.outerHTML=nkUwRail(now.s);document.querySelector('.nk-uw-rail').scrollTop=top;
  }
  function nkUwPatchChoice(){
    const now=nkUwCurrent(),buttons=document.querySelectorAll('.nk-uw-session .option-list > button.option');
    if(!now||buttons.length!==now.q.options.length)return false;
    buttons.forEach((button,index)=>{
      const letter=now.q.options[index].letter,selected=Number(now.s.answers?.[now.q.id])===String(letter).toUpperCase().charCodeAt(0)-64;
      button.classList.toggle('selected',selected);button.setAttribute('aria-pressed',String(selected));
      button.classList.toggle('nk-uw-struck',nkUwStruck(now.s,now.q).has(letter));
    });
    nkUwRefreshSubmit();
    nkUwRefreshRail();
    return true;
  }
  const nkUwSelect=nkQuestionAction((id,n)=>{
    const s=state.activeSession,q=nkCurrentQuestion();
    s.answers[id]=Number(n);nkUwStruck(s,q).delete(q.options.find(o=>String(o.letter).toUpperCase().charCodeAt(0)-64===Number(n))?.letter);
    haptic(8);saveState();render();return true;
  },(id,n,owner)=>{
    const s=state.activeSession,q=nkCurrentQuestion();
    return s?.mode==='practice'&&(owner==null||String(s.id)===String(owner))&&String(q?.id)===String(id)&&!s.submitted?.[id]&&nkValidQuestionOption(q,n);
  },nkUwPatchChoice);
  const nkUwOriginalSelect=selectPractice;
  selectPractice=function(){return nkUwCurrent()?nkUwSelect.apply(this,arguments):nkUwOriginalSelect.apply(this,arguments);};
  // CBT choices and marks are patched in place by the shared engine; the rail follows them.
  const nkUwOriginalExam=selectExam,nkUwOriginalBookmark=toggleBookmark;
  selectExam=function(n){
    const result=nkUwOriginalExam.apply(this,arguments),now=nkUwCurrent();
    if(result!==false&&now){
      const index=now.q.options.findIndex(o=>String(o.letter).toUpperCase().charCodeAt(0)-64===Number(n));
      if(nkUwStruck(now.s,now.q).delete(now.q.options[index]?.letter))document.querySelectorAll('.nk-uw-session .option-list > .option')[index]?.classList.remove('nk-uw-struck');
      nkUwRefreshRail();
    }
    return result;
  };
  const nkUwOriginalReviewMark=nkToggleExamReviewFlag;
  nkToggleExamReviewFlag=function(){const result=nkUwOriginalReviewMark.apply(this,arguments);if(result!==false)nkUwRefreshRail();return result;};
  toggleBookmark=function(){const result=nkUwOriginalBookmark.apply(this,arguments);if(result!==false)nkUwRefreshRail();return result;};
  function nkUwSubmit(){const now=nkUwCurrent();return now&&nkUwCanSubmit(now.s,now.q)?submitPractice():false;}
  function nkUwGo(index){
    const s=state.activeSession;if(!s||!nkUwCurrent()||nkStrictLocked(s,s.questionIds[index]))return false;
    return goIndex(index);
  }

  // The answer lands in place: the stem, its figures and any highlights stay mounted.
  const nkUwOriginalPatch=nkPatchPracticeOutcome;
  nkPatchPracticeOutcome=function(){
    const now=nkUwCurrent();if(!now)return nkUwOriginalPatch.apply(this,arguments);
    const session=document.querySelector('.nk-uw-session'),card=session?.querySelector('.question-card'),footer=document.querySelector('.nk-session-footer');
    if(route.page!=='practice'||!now.s.submitted?.[now.q.id]||!card||!footer||card.querySelector('.nk-study-support'))return false;
    const template=document.createElement('template');template.innerHTML=practicePage();
    const next=template.content,support=next.querySelector('.nk-study-support'),options=next.querySelector('.option-list'),slot=next.querySelector('.nk-uw-answer'),rating=next.querySelector('.nk-fsrs-rating');
    const oldSlot=card.querySelector('.nk-uw-answer'),oldOptions=card.querySelector('.option-list');
    if(!support||!options||!slot||!oldSlot||!oldOptions)return false;
    const x=window.scrollX,y=window.scrollY,keyboard=document.activeElement?.matches?.('.option,.nk-uw-submit');
    oldOptions.replaceChildren(...options.childNodes);oldSlot.replaceChildren(...slot.childNodes);
    if(rating)oldSlot.after(rating);
    card.appendChild(support);session.classList.add('nk-uw-answered');
    footer.replaceWith(next.querySelector('.nk-session-footer'));
    const rail=session.querySelector('.nk-uw-rail'),top=rail?.scrollTop||0,nextRail=next.querySelector('.nk-uw-rail');
    if(rail&&nextRail){rail.replaceWith(nextRail);nextRail.scrollTop=top;}
    nkMountQuestionNote();nkPolishOutcome();window.scrollTo(x,y);
    // Focus moves once the key press is over, so the same press cannot also rate the question.
    if(keyboard)setTimeout(()=>{if(!document.activeElement||document.activeElement===document.body)(document.querySelector('.nk-fsrs-pill.is-default,.nk-fsrs-pill')||document.querySelector('.nk-uw-nav button:last-child,.nk-session-footer .primary-btn'))?.focus({preventScroll:true});},0);
    const box=oldSlot.getBoundingClientRect(),floor=innerHeight-(document.querySelector('.nk-session-footer')?.offsetHeight||0);
    if(box.bottom>floor)oldSlot.scrollIntoView({block:'center',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});
    nkPolishIdentity=nkQuestionIdentity();nkPolishRoute=route.page;nkPolishSubmitted=true;
    return true;
  };

  /* Crossing out choices: a reading aid for this sitting, never part of the answer. */
  const nkUwStrikes=new Map();
  function nkUwStruck(s,q){const key=`${s?.id}|${q?.id}`;if(!nkUwStrikes.has(key))nkUwStrikes.set(key,new Set());return nkUwStrikes.get(key);}
  function nkUwStrike(letter){
    const now=nkUwCurrent();if(!now||!letter||now.s.mode==='review'||now.s.submitted?.[now.q.id])return false;
    const index=now.q.options.findIndex(o=>o.letter===letter);if(index<0)return false;
    const set=nkUwStruck(now.s,now.q);if(set.has(letter))set.delete(letter);else set.add(letter);
    document.querySelectorAll('.nk-uw-session .option-list > .option')[index]?.classList.toggle('nk-uw-struck',set.has(letter));
    return true;
  }
  document.addEventListener('click',event=>{
    const strike=event.target?.closest?.('.nk-uw-strike');
    if(strike){event.preventDefault();event.stopImmediatePropagation();nkUwStrike(strike.dataset.letter);return;}
    if(!event.target?.closest?.('.nk-uw-tools,.nk-uw-more'))nkUwCloseTools();
  },true);
  document.addEventListener('contextmenu',event=>{
    const letter=event.target?.closest?.('.nk-uw-session button.option')?.querySelector('.nk-uw-strike')?.dataset.letter;
    // A long press on touch opens the text menu instead.
    if(letter&&event.pointerType!=='touch'&&nkUwStrike(letter))event.preventDefault();
  });
  // The press that submits is spent: an impatient second tap must not rate the question or skip the result.
  let nkUwEnterSpentUntil=0;
  document.addEventListener('keydown',event=>{
    if(event.key==='Enter'&&event.timeStamp<nkUwEnterSpentUntil&&nkUwCurrent()){nkUwEnterSpentUntil=performance.now()+400;event.preventDefault();event.stopImmediatePropagation();return;}
    if(event.defaultPrevented||event.metaKey||event.ctrlKey||event.altKey||!nkUwCurrent()||!nkControlsLive()||nkControlsBlocked(event.target))return;
    const {s,q}=nkUwCurrent(),key=event.key;
    if(key==='Escape'&&(nkUwCloseTools()||nkUwCloseCalc())){event.preventDefault();return;}
    // A held Enter submits once; its repeats must not rate the question or skip past the result.
    if(key==='Enter'&&event.repeat){event.preventDefault();event.stopImmediatePropagation();return;}
    if(event.target instanceof Element&&event.target.closest('.nk-uw-calc'))return;
    if(key==='Enter'&&!event.repeat&&nkUwCanSubmit(s,q)&&!(event.target instanceof Element&&event.target.closest('button:not(.option):not(.nk-uw-submit),a,summary'))){event.preventDefault();event.stopImmediatePropagation();if(nkUwSubmit()!==false)nkUwEnterSpentUntil=performance.now()+400;return;}
    if(key.length!==1||event.repeat)return;
    const index=/[a-l]/i.test(key)?key.toLowerCase().charCodeAt(0)-97:/[1-9]/.test(key)?Number(key)-1:-1,option=q.options[index];
    if(index<0||!option)return;
    if(event.shiftKey){if(nkUwStrike(option.letter))event.preventDefault();return;}
    // The shared keys stop at E; UWorld items can run past it.
    if(index>4){const button=nkControlsOptions()[index];if(button){event.preventDefault();button.click();button.focus({preventScroll:true});}}
  },true);

  /* Tools */
  function nkUwCloseTools(){
    const tools=document.querySelector('.nk-uw-tools.is-open');if(!tools)return false;
    tools.classList.remove('is-open');document.querySelector('.nk-uw-more')?.setAttribute('aria-expanded','false');return true;
  }
  function nkUwCloseCalc(){const calc=document.getElementById('nk-uw-calc');if(!calc)return false;calc.remove();nkUwApplyPrefs();return true;}
  function nkUwApplyPrefs(){
    const root=document.documentElement;
    root.setAttribute('data-nk-uw-size',nkUwPref('size','1'));
    root.setAttribute('data-nk-uw-rail',nkUwPref('rail','on'));
    root.setAttribute('data-nk-uw-layout',nkUwPref('layout','split'));
    [['rail','rail','on'],['layout','layout','split']].forEach(([tool,key,on])=>document.querySelector(`.nk-uw-tool[data-uw="${tool}"]`)?.setAttribute('aria-pressed',String(nkUwPref(key,on)===on)));
    document.querySelector('.nk-uw-tool[data-uw="calc"]')?.setAttribute('aria-pressed',String(Boolean(document.getElementById('nk-uw-calc'))));
  }
  function nkUwUseTool(action){
    if(action==='more'){const tools=document.querySelector('.nk-uw-tools'),open=tools?.classList.toggle('is-open');document.querySelector('.nk-uw-more')?.setAttribute('aria-expanded',String(Boolean(open)));return;}
    if(action==='rail')nkUwSetPref('rail',nkUwPref('rail','on')==='on'?'off':'on');
    else if(action==='layout')nkUwSetPref('layout',nkUwPref('layout','split')==='split'?'stack':'split');
    else if(action==='text')nkUwSetPref('size',(Number(nkUwPref('size','1'))+1)%4);
    else if(action==='theme')window.NKQ_UI?.setTheme?.(document.documentElement.getAttribute('data-nk-theme')==='dark'?'light':'dark');
    else if(action==='full'){if(document.fullscreenElement)document.exitFullscreen?.();else document.documentElement.requestFullscreen?.()?.catch?.(()=>showToast('Full screen is not available here.','bad'));}
    else if(action==='calc'){nkUwCloseTools();nkUwCalculator();}
    nkUwApplyPrefs();
  }
  // Four functions, square root and percent; the left-to-right order of a desk calculator.
  function nkUwCalcStep(calc,key){
    const show=n=>Number.isFinite(n)?String(Number(n.toPrecision(12))):'Error',apply=()=>{
      const a=calc.total,b=Number(calc.shown);
      return calc.op==='+'?a+b:calc.op==='−'?a-b:calc.op==='×'?a*b:calc.op==='÷'?a/b:b;
    };
    if(key==='C'||calc.shown==='Error')Object.assign(calc,{shown:'0',total:0,op:'',fresh:true});
    if(key==='C')return calc;
    if(/^\d$/.test(key)){calc.shown=calc.fresh||calc.shown==='0'?key:calc.shown.length<14?calc.shown+key:calc.shown;calc.fresh=false;}
    else if(key==='.'){if(calc.fresh)calc.shown='0.';else if(!calc.shown.includes('.'))calc.shown+='.';calc.fresh=false;}
    else if(key==='±'){if(Number(calc.shown))calc.shown=show(-Number(calc.shown));}
    else if(key==='√'){calc.shown=show(Math.sqrt(Number(calc.shown)));calc.fresh=true;}
    else if(key==='%'){const n=Number(calc.shown)/100;calc.shown=show(calc.op==='+'||calc.op==='−'?calc.total*n:n);calc.fresh=true;}
    else if(key==='='){const n=apply();Object.assign(calc,{shown:show(n),total:0,op:'',fresh:true});}
    else if('+−×÷'.includes(key)){if(calc.op&&!calc.fresh)calc.shown=show(apply());Object.assign(calc,{total:Number(calc.shown),op:key,fresh:true});}
    return calc;
  }
  function nkUwCalculator(){
    const open=document.getElementById('nk-uw-calc');if(open){open.remove();return;}
    const calc={shown:'0',total:0,op:'',fresh:true},box=document.createElement('section');
    box.id='nk-uw-calc';box.className='nk-uw-calc';box.setAttribute('role','dialog');box.setAttribute('aria-label','Calculator');
    box.innerHTML=`<header><strong>Calculator</strong><button type="button" data-key="close" aria-label="Close calculator">${nkUwIcon('cross')}</button></header><output aria-live="polite">0</output><div>${['C','±','%','÷','7','8','9','×','4','5','6','−','1','2','3','+','0','.','√','='].map(key=>`<button type="button" data-key="${key}" class="${'÷×−+='.includes(key)?'is-op':'C±%'.includes(key)?'is-fn':''}">${key}</button>`).join('')}</div>`;
    const press=key=>{if(key==='close'){box.remove();nkUwApplyPrefs();return;}box.querySelector('output').textContent=nkUwCalcStep(calc,key).shown;};
    box.addEventListener('click',event=>{const key=event.target.closest('button')?.dataset.key;if(key)press(key);});
    box.addEventListener('keydown',event=>{
      if(event.metaKey||event.ctrlKey||event.altKey)return;
      const key={Escape:'close',Enter:'=','/':'÷','*':'×','-':'−',c:'C',Backspace:'C'}[event.key]||event.key;
      if(key==='close'||/^[\dC.=%+−×÷]$/.test(key)){event.preventDefault();event.stopPropagation();press(key);}
    });
    const head=box.querySelector('header');
    head.addEventListener('pointerdown',event=>{
      if(event.target.closest('button'))return;
      const start=box.getBoundingClientRect(),dx=event.clientX-start.left,dy=event.clientY-start.top;head.setPointerCapture(event.pointerId);
      const move=e=>{box.style.left=`${Math.max(0,Math.min(innerWidth-start.width,e.clientX-dx))}px`;box.style.top=`${Math.max(0,Math.min(innerHeight-start.height,e.clientY-dy))}px`;box.style.right='auto';box.style.bottom='auto';};
      const end=()=>{head.removeEventListener('pointermove',move);head.removeEventListener('pointerup',end);head.removeEventListener('pointercancel',end);};
      head.addEventListener('pointermove',move);head.addEventListener('pointerup',end);head.addEventListener('pointercancel',end);
    });
    document.body.appendChild(box);box.querySelector('[data-key="="]').focus({preventScroll:true});
  }

  // A tall picture gives way until the choices fit above the bar; Enlarge shows it in full.
  function nkUwFitFigure(){
    const pane=document.querySelector('.nk-uw-question'),imgs=pane?.querySelectorAll('.nk-uworld-figure.is-question img'),last=pane?.querySelector('.option-list .option:last-child'),bar=document.querySelector('.nk-session-footer');
    if(!nkUwWide()||imgs?.length!==1||!last||!bar)return;
    // Its height is only known once it has loaded.
    if(!imgs[0].complete){imgs[0].addEventListener('load',nkUwFitFigure,{once:true});return;}
    const over=last.getBoundingClientRect().bottom+window.scrollY+pane.scrollTop-bar.getBoundingClientRect().top,height=imgs[0].getBoundingClientRect().height;
    if(over>0&&height>220)imgs[0].style.maxHeight=Math.round(Math.max(220,height-over-12))+'px';
  }
  /* Paint: mark the page as the workspace before the browser draws it. */
  function nkUwAfterRender(previous){
    const active=Boolean(document.querySelector('.nk-uw-session'));
    document.documentElement.toggleAttribute('data-nk-uw',active);
    if(!active){document.getElementById('nk-uw-calc')?.remove();return;}
    nkUwApplyPrefs();nkUwRefreshSubmit();nkUwFitFigure();
    if(previous?.identity===nkQuestionIdentity())['.nk-uw-question','.nk-study-support','.nk-uw-rail'].forEach((selector,i)=>{const node=document.querySelector(selector);if(node)node.scrollTop=previous.tops[i];});
    const rail=document.querySelector('.nk-uw-rail'),current=rail?.querySelector('.is-current');
    if(current&&(current.offsetTop<rail.scrollTop||current.offsetTop+current.offsetHeight>rail.scrollTop+rail.clientHeight))rail.scrollTop=current.offsetTop-rail.clientHeight/2;
  }
  let nkUwPainted='';
  function nkUwWrapRender(original){return function(){
    if(nkInteractionTransaction)return original.apply(this,arguments);
    const previous={identity:nkUwPainted,tops:['.nk-uw-question','.nk-study-support','.nk-uw-rail'].map(selector=>document.querySelector(selector)?.scrollTop||0)};
    const result=original.apply(this,arguments);nkUwAfterRender(previous);nkUwPainted=nkQuestionIdentity();return result;
  };}
  render=nkUwWrapRender(render);nkInteractionRender=render;
  if(typeof matchMedia==='function')matchMedia(NK_UW_WIDE).addEventListener?.('change',()=>{if(nkUwCurrent()&&nkControlsLive())render();});
  setInterval(()=>{
    if(document.visibilityState==='hidden')return;
    const node=document.querySelector('.nk-uw-elapsed'),s=state.activeSession;
    if(node&&s?.mode==='practice')node.textContent=nkUwClock(nkUwElapsed(s));
  },1000);
  /* NK_UWORLD_WORKSPACE_V1_END */
