  /* NK_REVISION_DESK_V1_START */
  let nkRevisionScope={subject:'',bank:'',topic:''};
  let nkRevisionFocusOpen=false;
  let nkRevisionBrowseQueries={wrong:"",bookmarks:""},nkRevisionBrowseAccount="";
  function nkRevisionScopeMatches(q,scope=nkRevisionScope){
    return (!scope.subject||q.subject===scope.subject)
      &&(!scope.bank||q.bank===scope.bank)
      &&(!scope.topic||String(q.chapterId)===scope.topic);
  }
  function nkRevisionScopeChoices(){
    const questions=nkAllStudyQuestions();
    const subjects=[...new Set(questions.map(q=>q.subject).filter(Boolean))].sort();
    const banks=nkRevisionScope.subject?[...new Set(questions.filter(q=>q.subject===nkRevisionScope.subject).map(q=>q.bank).filter(Boolean))].sort():[];
    const record=nkRevisionScope.subject&&nkRevisionScope.bank&&typeof nkBankRecord==='function'
      ?nkBankRecord(nkRevisionScope.subject,nkRevisionScope.bank):null;
    const topics=record?(record.topics||[]).map(t=>({id:String(t.id),title:t.title||t.name||String(t.id)})):[];
    return {subjects,banks,topics};
  }
  function nkRevisionScopeLabel(){
    const choices=nkRevisionScopeChoices();
    const topic=choices.topics.find(t=>t.id===nkRevisionScope.topic);
    return [nkRevisionScope.subject||'All subjects',nkRevisionScope.bank||'All question banks',topic?.title].filter(Boolean).join(' · ');
  }
  function nkRevisionScopeMarkup(){
    const {subjects,banks,topics}=nkRevisionScopeChoices();
    const option=(value,label,selected)=>'<option value="'+esc(value)+'"'+(selected?' selected':'')+'>'+esc(label)+'</option>';
    return '<div class="nk-revision-scope">'+esc(nkRevisionScopeLabel())+'</div><button type="button" class="nk-revision-focus-toggle" aria-expanded="'+String(nkRevisionFocusOpen)+'" onclick="window.QB.nkToggleRevisionFocus()">'+(nkRevisionFocusOpen?'Hide focus':'Focus questions')+' '+navIcon('chevron',16)+'</button>'
      +'<div class="nk-revision-focus"'+(nkRevisionFocusOpen?'':' hidden')+'><p>Choose one area for all four revision queues.</p><div class="nk-revision-focus-fields">'
      +'<label>Subject<select id="nk-revision-subject" onchange="window.QB.nkSetRevisionScope(\'subject\',this.value)">'
      +option('','All subjects',!nkRevisionScope.subject)+subjects.map(s=>option(s,s,s===nkRevisionScope.subject)).join('')+'</select></label>'
      +'<label>Question bank<select id="nk-revision-bank"'+(nkRevisionScope.subject?'':' disabled')+' onchange="window.QB.nkSetRevisionScope(\'bank\',this.value)">'
      +option('','All question banks',!nkRevisionScope.bank)+banks.map(b=>option(b,b,b===nkRevisionScope.bank)).join('')+'</select></label>'
      +'<label>Topic<select id="nk-revision-topic"'+(nkRevisionScope.bank?'':' disabled')+' onchange="window.QB.nkSetRevisionScope(\'topic\',this.value)">'
      +option('','All topics',!nkRevisionScope.topic)+topics.map(t=>option(t.id,t.title,t.id===nkRevisionScope.topic)).join('')+'</select></label></div>'
      +(nkRevisionScope.subject?'<button type="button" class="nk-revision-clear" onclick="window.QB.nkSetRevisionScope(\'subject\',\'\')">Clear focus</button>':'')+'</div>';
  }
  function nkToggleRevisionFocus(){
    nkRevisionFocusOpen=!nkRevisionFocusOpen;
    const area=document.querySelector('.nk-revision-focus'),button=document.querySelector('.nk-revision-focus-toggle');
    if(area)area.hidden=!nkRevisionFocusOpen;
    if(button){button.setAttribute('aria-expanded',String(nkRevisionFocusOpen));button.innerHTML=(nkRevisionFocusOpen?'Hide focus':'Focus questions')+' '+navIcon('chevron',16);}
  }
  function nkSetRevisionScope(field,value){
    const next=String(value||''),choices=nkRevisionScopeChoices();
    if(field==='subject'){
      if(next&&!choices.subjects.includes(next))return;
      nkRevisionScope={subject:next,bank:'',topic:''};
    }else if(field==='bank'){
      if(next&&!choices.banks.includes(next))return;
      nkRevisionScope={...nkRevisionScope,bank:next,topic:''};
    }else if(field==='topic'){
      if(next&&!choices.topics.some(t=>t.id===next))return;
      nkRevisionScope={...nkRevisionScope,topic:next};
    }else return;
    const header=document.querySelector('.nk-revision-focus-wrap'),list=document.querySelector('.nk-revision-list');
    if(header&&list){header.innerHTML=nkRevisionScopeMarkup();const data=nkRevisionDeskData();list.innerHTML=nkRevisionCards(data);const forecast=document.querySelector('.nk-revision-forecast');if(forecast)forecast.outerHTML=nkRevisionForecastMarkup();const doneEl=document.querySelector('.nk-review-done');if(doneEl){const nextDone=nkReviewDoneMarkup(data);if(nextDone)doneEl.outerHTML=nextDone;else doneEl.remove();}document.getElementById('nk-revision-'+field)?.focus();}
  }
  function nkRevisionDeskData(scope=nkRevisionScope){
    const questions=nkAllStudyQuestions().filter(q=>nkRevisionScopeMatches(q,scope));
    const attempts=id=>typeof nkFsrsActiveAttempts==='function'?nkFsrsActiveAttempts(String(id)):
      (qAttempts(String(id))||[]).filter(a=>a&&!a.isUndo);
    const wrong=questions.filter(q=>typeof nkFsrsPracticeMistake==='function'?
      nkFsrsPracticeMistake(q.id):attempts(q.id).at(-1)?.correct===false);
    // A saved question stays saved even when its topic now offers only the other copy.
    const bookmarked=(typeof nkEveryStudyQuestion==='function'?nkEveryStudyQuestion():nkAllStudyQuestions()).filter(q=>nkRevisionScopeMatches(q,scope)&&Boolean(state.bookmarks?.[String(q.id)]));
    const unseen=questions.filter(q=>!attempts(q.id).length&&state.fsrsReviewEligible?.[String(q.id)]?.reason!=='skipped'&&(typeof nkFsrsAnswerable!=='function'||nkFsrsAnswerable(q)));
    const due=typeof nkFsrsQueue==='function'?nkFsrsQueue(scope):
      (typeof nkFsrsLaunchQueue==='function'?nkFsrsLaunchQueue(scope.subject):{cards:[],due:[]});
    return {wrong,bookmarked,unseen,due:due.due||[],dueCards:due.cards||[],rolledOver:Number(due.rolledOver||0)};
  }

  if(typeof nkMemoByState==='function')nkRevisionDeskData=nkMemoByState(nkRevisionDeskData,(scope=nkRevisionScope)=>JSON.stringify(scope||{}),
    data=>({...data,wrong:data.wrong.slice(),bookmarked:data.bookmarked.slice(),unseen:data.unseen.slice(),due:data.due.slice(),dueCards:data.dueCards.slice()}));
  function nkHomeRevisionSummary(){
    const data=nkRevisionDeskData({}),due=data.due.length,missed=data.wrong.length;
    return '<section class="nk-home-revision" aria-label="Revision overview"><div class="nk-home-revision-head"><h2>Ready to revisit</h2><button type="button" onclick="window.QB.nkOpenRevisionHub()">Revision '+navIcon('chevron',16)+'</button></div><div class="nk-home-revision-counts"><button type="button" onclick="window.QB.nkOpenRevisionHub()" aria-label="'+fmtNum(due)+' due reviews. Open Revision"><strong class="nk-count-due">'+fmtNum(due)+'</strong><span>Due review</span><small>'+(due?'Scheduled for now':'You’re up to date')+'</small></button><button type="button" onclick="window.QB.nkOpenRevisionHub()" aria-label="'+fmtNum(missed)+' missed questions. Open Revision"><strong class="nk-count-missed">'+fmtNum(missed)+'</strong><span>Mistakes</span><small>'+(missed?'Ready for another pass':'No mistakes to revisit')+'</small></button></div></section>';
  }
  function nkOpenRevisionHub(){nkRevisionScope={subject:'',bank:'',topic:''};nkRevisionFocusOpen=false;navigate('quick-revision');}
  function nkRevisionForecastMarkup(){
    const ladder=typeof nkReviewMode==='function'&&nkReviewMode()==='ladder';
    const pool=typeof nkReviewPool==='function'?nkReviewPool(nkRevisionScope.subject).filter(q=>nkRevisionScopeMatches(q)):[];
    const start=new Date();start.setHours(0,0,0,0);
    // The ladder's first step is seven days, so its week runs through the same weekday: today's misses must show.
    const span=ladder?Math.max(7,Math.min(8,nkFsrsPreferences().ladderStep1Days+1)):7;
    const days=Array.from({length:span},(_,i)=>{const day=new Date(start);day.setDate(day.getDate()+i);return day;});
    const end=new Date(days[span-1]);end.setDate(end.getDate()+1);
    const forecast=Array(span).fill(0);
    for(const q of pool){const at=ladder&&typeof nkLadderState==='function'?Number(nkLadderState(q.id).due||0):Number(state.reviews?.[q.id]?.nextReviewAt||state.reviews?.[q.id]?.due||0);if(!at||at<start.getTime())forecast[0]++;else if(at<end.getTime()){const index=days.reduce((index,day,i)=>at>=day.getTime()?i:index,0);forecast[index]++;}}
    const max=Math.max(1,...forecast),total=forecast.reduce((n,x)=>n+x,0);
    const copy=ladder?'Misses, guesses, and genuine skips coming off cooldown over the next week.':'Scheduled reviews for this focus over the next seven days.';
    const foot=ladder?(pool.length?fmtNum(total)+' in the next 7 days':'Only misses, guesses, and genuine skips enter review'):(pool.length?fmtNum(total)+' scheduled · daily review limit applies':'Answer questions to build your review schedule');
    return '<section class="nk-revision-forecast" aria-label="'+(ladder?'Review schedule forecast':'Spaced repetition forecast')+'"><div class="nk-revision-forecast-head"><h2>Review forecast</h2><button type="button" onclick="window.QB.nav(\'fsrs\')">'+(ladder?'Review schedule':'Open FSRS')+' '+navIcon('chevron',16)+'</button></div><p>'+copy+'</p><div class="nk-review-chart" role="img" aria-label="'+esc(forecast.map((n,i)=>(i===0?'Today':days[i].toLocaleDateString(undefined,{weekday:'short'}))+': '+n+' reviews').join('; '))+'">'+forecast.map((n,i)=>'<span><i style="height:'+(n?Math.max(4,Math.round(n/max*64)):0)+'px"></i><b>'+fmtNum(n)+'</b><small>'+(i===0?'Today':esc(days[i].toLocaleDateString(undefined,{weekday:'short'})))+'</small></span>').join('')+'</div><div class="nk-revision-forecast-foot"><small>'+foot+'</small><button type="button" onclick="window.QB.nav(\'fsrs-settings\')">Review settings</button></div></section>';
  }
  if(typeof dashboard==='function'){
    const nkRevisionOriginalDashboard=dashboard;
    dashboard=function(){return nkRevisionOriginalDashboard().replace('<section class="nk-section nk-study-sets">',nkHomeRevisionSummary()+'<section class="nk-section nk-study-sets">');};
  }
  if(typeof nkFsrsReviewPage==='function'){
    const nkRevisionOriginalFsrs=nkFsrsReviewPage;
    nkFsrsReviewPage=function(){return nkRevisionOriginalFsrs().replace('<header class="nk-v3-page-hero">','<button class="nk-back-link" onclick="window.QB.nav(\'quick-revision\')">'+navIcon('back',17)+' Revision</button><header class="nk-v3-page-hero">');};
  }

  function nkRevisionCard(kind,title,copy,count,actionLabel,disabled=false,detail=''){
    const icon={wrong:'refresh',bookmarks:'bookmark',unseen:'search',due:'clock'}[kind]||'book';
    const tone={wrong:'is-red',bookmarks:'is-violet',unseen:'is-blue',due:'is-green'}[kind]||'is-indigo';
    const browse=kind==='due'&&count?'<button type="button" class="nk-revision-view-all" aria-label="Due reviews by subject and topic" onclick="window.QB.nkReviewDuesOpen(\'quick-revision\')">By subject</button>':!disabled&&['wrong','bookmarks'].includes(kind)?'<button type="button" class="nk-revision-view-all" aria-label="View all '+esc(title.toLowerCase())+'" onclick="window.QB.nav(\'revision-browse\',\''+kind+'\')">View all</button>':'';
    return '<article class="nk-revision-card '+tone+(count?'':' is-empty')+'"><div class="nk-revision-card-head"><span class="nk-revision-icon">'+navIcon(icon,20)+'</span><span class="nk-revision-card-copy"><strong>'+esc(title)+'</strong><small>'+esc(copy)+'</small></span><b>'+fmtNum(count)+'</b></div>'+(detail?'<p class="nk-revision-detail">'+esc(detail)+'</p>':'')+'<div class="nk-revision-actions"><button type="button" '+(disabled?'disabled':'')+' onclick="window.QB.nkStartRevisionQueue(\''+kind+'\')">'+esc(disabled?(kind==='due'&&count?'Daily limit reached':'Nothing to review'):actionLabel)+' '+(disabled?'':navIcon('chevron',16))+'</button>'+browse+'</div></article>';
  }

  function nkRevisionCards(data){
    const ladder=typeof nkReviewMode==='function'&&nkReviewMode()==='ladder';
    const wrongCopy=ladder?'Wrong answers you can drill right away.':'Questions you have answered incorrectly.';
    const dueTitle=ladder?'Scheduled review':'Due review';
    const waiting=ladder&&!data.due.length?nkReviewNextDueAt():0;
    const dueCopy=data.due.length&&!data.dueCards.length?'Today\'s review limit is done. The rest roll to tomorrow.':data.rolledOver?fmtNum(data.dueCards.length)+' left today under your daily limit.':waiting?'Nothing ready yet. Next review '+nkReviewWhen(waiting)+'.':ladder?'Misses, guesses, and skips ready after cooldown.':'Questions scheduled by spaced repetition.';
    const dueDetail=data.rolledOver?fmtNum(data.dueCards.length)+' available today · '+fmtNum(data.rolledOver)+' roll forward under the daily limit.':ladder?'':'Daily review limit applies.';
    return nkRevisionCard('wrong','Mistakes',wrongCopy,data.wrong.length,'Practice mistakes',!data.wrong.length,'A question leaves this list once you get it right.')
      +nkRevisionCard('bookmarks','Bookmarks','Questions you saved while studying.',data.bookmarked.length,'Practice bookmarks',!data.bookmarked.length,'Questions you saved while studying.')
      +nkRevisionCard('unseen','Unseen','Questions you have not attempted yet.',data.unseen.length,'Practice '+fmtNum(Math.min(20,data.unseen.length))+' unseen',!data.unseen.length,data.unseen.length>20?'20 questions per session · sampled from this focus':'')
      +nkRevisionCard('due',dueTitle,dueCopy,data.due.length,'Review due',!data.dueCards.length,dueDetail);
  }

  // "Review done": the quiet end of a due review. One calm note on Revision (no score, nothing
  // saved): how many cards were reviewed, then whether more are due now or when the next one is.
  // It lives in memory only, fades after ten minutes, and goes when dismissed or a session starts.
  let nkReviewDoneNote=null;
  function nkReviewDoneSet(count){nkReviewDoneNote={count:Math.max(0,Number(count)||0),at:Date.now(),account:String(typeof nkAuth!=='undefined'&&nkAuth?.uid||'local')};}
  function nkReviewDoneDismiss(){nkReviewDoneNote=null;const el=document.querySelector('.nk-review-done');if(el)el.remove();}
  function nkReviewNextDueAt(){
    const ladder=typeof nkReviewMode==='function'&&nkReviewMode()==='ladder';
    const pool=typeof nkReviewPool==='function'?nkReviewPool(nkRevisionScope.subject).filter(q=>nkRevisionScopeMatches(q)):[],now=Date.now();let next=0;
    for(const q of pool){const at=ladder&&typeof nkLadderState==='function'?Number(nkLadderState(q.id).due||0):Number(state.reviews?.[q.id]?.nextReviewAt||state.reviews?.[q.id]?.due||0);if(at>now&&(!next||at<next))next=at;}
    return next;
  }
  function nkReviewWhen(at){
    const now=Date.now(),mins=Math.round((at-now)/60000);
    if(mins<60)return 'in '+Math.max(1,mins)+' min';
    const day=new Date(at),today=new Date();today.setHours(0,0,0,0);const diff=Math.round((new Date(day).setHours(0,0,0,0)-today.getTime())/86400000);
    const time=day.toLocaleTimeString(undefined,{hour:'numeric',minute:'2-digit'});
    if(diff===0)return 'today at '+time;if(diff===1)return 'tomorrow';if(diff<7)return 'on '+day.toLocaleDateString(undefined,{weekday:'long'});
    return 'on '+day.toLocaleDateString(undefined,{day:'numeric',month:'short'});
  }
  function nkReviewDoneMarkup(data){
    const note=nkReviewDoneNote;if(!note)return '';
    const account=String(typeof nkAuth!=='undefined'&&nkAuth?.uid||'local'),now=Date.now();
    const live=state.activeSession&&!(typeof nkPracticeTerminal==='function'&&nkPracticeTerminal(state.activeSession));
    if(live||note.account!==account||now<note.at||now-note.at>600000){nkReviewDoneNote=null;return '';}
    const left=data.dueCards.length,capped=!left&&data.due.length,next=!left&&!capped?nkReviewNextDueAt():0;
    const title=left?'Review done':'All caught up';
    const lead=note.count?fmtNum(note.count)+(note.count===1?' card':' cards')+' reviewed. ':'';
    const line=left?fmtNum(left)+' more '+(left===1?'is':'are')+' due now.':capped?'Today\'s limit is done. The rest roll to tomorrow.':next?'Next review '+nkReviewWhen(next)+'.':'Nothing else is scheduled yet.';
    const action=left?'<button type="button" class="nk-review-done-go" onclick="window.QB.nkStartRevisionQueue(\'due\')">Keep going '+navIcon('chevron',16)+'</button>':'';
    return '<section class="nk-review-done'+(left?' has-more':'')+'" role="status" aria-live="polite"><span class="nk-review-done-mark" aria-hidden="true">'+navIcon('check',20)+'</span><div class="nk-review-done-copy"><strong>'+title+'</strong><p>'+esc(lead+line)+'</p>'+action+'</div><button type="button" class="nk-review-done-close" aria-label="Dismiss" onclick="window.QB.nkReviewDoneDismiss()">'+navIcon('close',16)+'</button></section>';
  }
  function nkRevisionDeskPage(){
    const data=nkRevisionDeskData();
    return shell('<main class="nk-app-v114 nk-revision-desk"><header class="nk-v3-page-hero"><div class="nk-kicker">Revision</div><h1>Revision</h1><p>Pick up missed, saved, unseen, or due questions from every subject and bank.</p></header>'+nkReviewDoneMarkup(data)+(typeof nkRevisionPausedMarkup==='function'?nkRevisionPausedMarkup():'')+'<div class="nk-revision-focus-wrap">'+nkRevisionScopeMarkup()+'</div><section class="nk-revision-list">'
      +nkRevisionCards(data)+'</section>'+nkRevisionForecastMarkup()+'</main>','quick-revision');
  }

  function nkRevisionBrowseKind(){
    if(['wrong','bookmarks'].includes(route?.id))return route.id;
    return ['wrong','bookmarks'].includes(route?.page)?route.page:null;
  }

  function nkRevisionBrowsePage(kind){
    if(!['wrong','bookmarks'].includes(kind))return nkRevisionDeskPage();
    const account=String(typeof nkAuth!=='undefined'&&nkAuth?.uid||'local');
    if(account!==nkRevisionBrowseAccount){nkRevisionBrowseQueries={wrong:'',bookmarks:''};nkRevisionBrowseAccount=account;}
    const query=nkRevisionBrowseQueries[kind]||'',term=query.trim().toLowerCase(),terms=term.split(/\s+/).filter(Boolean);let shown=0;
    const data=nkRevisionDeskData(),rows=kind==='wrong'?data.wrong:data.bookmarked;
    const title=kind==='wrong'?'Mistakes':'Bookmarks';
    return shell('<main class="nk-app-v114 nk-revision-browse"><header class="nk-v3-page-hero"><button class="nk-back-link" onclick="window.QB.nav(\'quick-revision\')">'+navIcon('back',17)+' Revision</button><div class="nk-kicker">'+esc(nkRevisionScopeLabel())+'</div><h1>'+title+'</h1><p>'+fmtNum(rows.length)+' questions · search by question, subject, bank, or topic.</p></header><label class="nk-revision-search"><span aria-hidden="true">'+navIcon('search',20)+'</span><input type="search" value="'+esc(query)+'" aria-label="Search questions" placeholder="Search questions, subjects, banks" oninput="window.QB.nkFilterRevisionBrowse(this.value)"></label><section class="nk-revision-browse-list">'
      +(rows.length?rows.map(q=>{
        const topic=q.chapter||q.topic||'',meta=[q.subject||'',q.bank||'',topic].filter(Boolean).join(' · ');
        const id=encodeURIComponent(String(q.id)).replace(/'/g,'%27'),raw=(meta+' '+(q.question||'')).toLowerCase(),search=esc(raw),hidden=Boolean(terms.length)&&!terms.every(word=>raw.includes(word));if(!hidden)shown++;
        return '<article class="nk-revision-item"'+(hidden?' hidden':'')+' data-revision-search="'+search+'"><small>'+esc(meta)+'</small><p>'+esc(q.question||'Question text unavailable')+'</p><button type="button" onclick="window.QB.nkOpenRevisionQuestion(\''+id+'\')">Open question '+navIcon('chevron',16)+'</button></article>';
      }).join(''):nkAppEmpty(kind==='wrong'?'refresh':'bookmark',kind==='wrong'?'No mistakes to review':'No bookmarks yet',kind==='wrong'?'Incorrect answers from every subject and bank will appear here.':'Bookmarks from every subject and bank will appear here.'))
      +'</section><p class="nk-revision-no-match" role="status"'+(shown||!rows.length?' hidden':'')+'>No questions match your search.</p></main>','quick-revision');
  }

  function nkFilterRevisionBrowse(value){
    const kind=['wrong','bookmarks'].includes(route?.id)?route.id:['wrong','bookmarks'].includes(route?.page)?route.page:null;if(kind)nkRevisionBrowseQueries[kind]=String(value||'');
    const term=String(value||'').trim().toLowerCase(),terms=term.split(/\s+/).filter(Boolean);let shown=0;
    document.querySelectorAll('.nk-revision-item').forEach(item=>{const haystack=item.dataset.revisionSearch||'';item.hidden=Boolean(terms.length)&&!terms.every(word=>haystack.includes(word));if(!item.hidden)shown++;});
    const empty=document.querySelector('.nk-revision-no-match');if(empty)empty.hidden=shown>0;
  }

  function nkOpenRevisionQuestion(encodedId){
    let id;try{id=decodeURIComponent(encodedId)}catch{return;}
    const q=nkFindStudyQuestion(id);if(!q){showToast('This question is unavailable.','bad');return;}
    if(state.activeSession?.mode==='exam'){showToast('Finish or leave your timed test before opening another question.','bad');return;}
    const kind=nkRevisionBrowseKind(),previous=state.activeSession?.id;
    BY_ID={...BY_ID,[id]:q};
    const started=startSession([id],'practice',nkQuestionTitle(q),kind==='wrong'?'wrong':kind==='bookmarks'?'bookmarked':'normal');
    if(started!==false&&state.activeSession?.id!==previous&&state.activeSession?.questionIds?.[0]===id){
      if(typeof applySubject==='function'&&q.subject&&q.bank&&(typeof nkBankRecord!=='function'||nkBankRecord(q.subject,q.bank))){applySubject(q.subject,q.bank);BY_ID={...BY_ID,[id]:q};}
      state.activeSession.originRoute=kind?'revision-browse/'+kind:'quick-revision';saveState();
    }
  }

  // only: an optional filter, so Today's plan can launch just the items it planned.
  // A paused review of the same kind is never replaced silently: ask to resume it or start the new one.
  let nkRevisionPendingStart=null;
  function nkRevisionPausedFor(kind){
    if(typeof nkPracticeCheckpoints!=='function')return [];
    return nkPracticeCheckpoints(false).filter(cp=>String(cp.context?.revisionQueueKind||'')===String(kind)&&['paused','suspended'].includes(String(cp.lifecycle)));
  }
  function nkRevisionAskPaused(cp,pending){
    if(typeof document==='undefined'||!document.body)return false;
    nkRevisionPendingStart=pending;document.getElementById('nk-revision-paused-ask')?.remove();
    const ids=cp.sessionQuestionIds||[],done=ids.filter(id=>cp.submitted?.[id]||(Array.isArray(cp.roundHistory?.[id])&&cp.roundHistory[id].some(r=>r?.submitted))).length,scope=cp.context?.revisionScope||{};
    const where=[scope.subject||'All subjects',scope.bank].filter(Boolean).join(' · ');
    document.body.insertAdjacentHTML('beforeend','<div class="modal-backdrop" id="nk-revision-paused-ask" onclick="if(event.target===this)window.QB.nkRevisionResolvePaused(\'cancel\')" onkeydown="if(event.key===\'Escape\'){event.stopPropagation();window.QB.nkRevisionResolvePaused(\'cancel\')}"><section class="modal card" role="dialog" aria-modal="true" aria-labelledby="nk-revision-paused-title"><h2 id="nk-revision-paused-title">You have a paused review</h2><p>'+esc(where)+' · '+fmtNum(done)+' of '+fmtNum(ids.length)+' answered. Resume it, or start the new one; the paused review stays saved in Revision.</p><div class="modal-actions"><button type="button" class="primary-btn" data-session-id="'+esc(String(cp.sessionId))+'" onclick="window.QB.nkRevisionResolvePaused(\'resume\',this.getAttribute(\'data-session-id\'))">Resume it</button><button type="button" class="ghost-btn" onclick="window.QB.nkRevisionResolvePaused(\'new\')">Start the new one</button><button type="button" class="ghost-btn" onclick="window.QB.nkRevisionResolvePaused(\'cancel\')">Cancel</button></div></section></div>');
    document.querySelector('#nk-revision-paused-ask .primary-btn')?.focus({preventScroll:true});
    return false;
  }
  if(typeof window!=='undefined'&&window.addEventListener)window.addEventListener('hashchange',()=>{if(document.getElementById('nk-revision-paused-ask')){document.getElementById('nk-revision-paused-ask').remove();nkRevisionPendingStart=null;}});
  function nkRevisionResolvePaused(choice,sessionId){
    document.getElementById('nk-revision-paused-ask')?.remove();
    const pending=nkRevisionPendingStart;nkRevisionPendingStart=null;
    if(choice==='resume'&&sessionId&&typeof nkResumePracticeById==='function')return nkResumePracticeById(sessionId);
    if(choice!=='new'||!pending)return false;
    const prev=nkRevisionScope;nkRevisionScope=pending.scope;
    try{return nkStartRevisionQueue(pending.kind,pending.limit,pending.only,true);}finally{nkRevisionScope=prev;}
  }
  function nkStartRevisionQueue(kind,limit=0,only=null,confirmed=false){
    if(state.activeSession?.mode==='exam'){showToast('Finish or leave your timed test before starting revision.','bad');return false;}
    if(!confirmed){const paused=nkRevisionPausedFor(kind==='bookmarks'?'bookmarks':kind);if(paused.length&&['wrong','bookmarks','due'].includes(kind)){const same=paused.find(cp=>{const sc=cp.context?.revisionScope||{};return ['subject','bank','topic'].every(k=>String(sc[k]??'')===String(nkRevisionScope?.[k]??''));});return nkRevisionAskPaused(same||paused[0],{kind,limit,only,scope:{...nkRevisionScope}});}}
    const previous=state.activeSession?.id;
    const data=nkRevisionDeskData();
    if(kind==='due'){
      const rows=typeof only==='function'?data.dueCards.filter(only):data.dueCards;
      if(!rows.length){showToast('No reviews are due across your question banks.');return;}
      BY_ID={...BY_ID,...Object.fromEntries(rows.map(q=>[String(q.id),q]))};
      startSession(rows.map(q=>String(q.id)),'practice','Quick Revision · Due Review','fsrs');
      if(typeof nkRevisionTagSession==='function')nkRevisionTagSession(kind,previous,rows.map(q=>String(q.id)));
      if(data.rolledOver)showToast(fmtNum(data.rolledOver)+' due reviews roll forward under your daily limit.');
      return;
    }
    const all=kind==='wrong'?data.wrong:kind==='bookmarks'?data.bookmarked:kind==='unseen'?data.unseen:[],rows=typeof only==='function'?all.filter(only):all;
    if(!rows.length){showToast('No questions are available in this revision group.');return;}
    const pool=rows.slice();
    for(let i=pool.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[pool[i],pool[j]]=[pool[j],pool[i]];}
    const selected=limit>0?pool.slice(0,limit):kind==='unseen'?pool.slice(0,20):pool,ids=selected.map(q=>String(q.id));
    BY_ID={...BY_ID,...Object.fromEntries(selected.map(q=>[String(q.id),q]))};
    const title=kind==='wrong'?'Quick Revision · Mistakes':kind==='bookmarks'?'Quick Revision · Bookmarks':'Quick Revision · Unseen';
    startSession(ids,'practice',title,kind==='wrong'?'wrong':kind==='bookmarks'?'bookmarked':'normal');
    if(typeof nkRevisionTagSession==='function')nkRevisionTagSession(kind,previous,ids);
  }

  // Due reviews by subject, bank and topic, Anki-style: each row shows what is due now, what is still in
  // learning, and how much has matured (stability of 21 days or more), and can be reviewed on its own.
  function nkReviewDuesStats(){
    const now=Date.now(),ladder=typeof nkReviewMode==='function'&&nkReviewMode()==='ladder',out=new Map(),blank=()=>({due:0,learning:0,young:0,mature:0,pool:0});
    const add=(key,r,due,st)=>{let x=out.get(key);if(!x){x=blank();out.set(key,x);}x.pool++;if(due)x.due++;
      if(st){if(st.step===0)x.learning++;else x.mature++;}
      else if(r&&[1,3].includes(Number(r.state)))x.learning++;else if(r&&Number(r.stability)>=21)x.mature++;else x.young++;};
    for(const q of (typeof nkFsrsAllQuestions==='function'?nkFsrsAllQuestions():[])){
      if(typeof nkFsrsEligibility==='function'&&!nkFsrsEligibility(q))continue;
      const st=ladder&&typeof nkLadderState==='function'?nkLadderState(q.id,now):null;
      const r=state.reviews?.[q.id],due=typeof nkReviewIsDueFor==='function'?nkReviewIsDueFor(q,now):typeof nkFsrsIsDue==='function'?nkFsrsIsDue(r,now):false;
      const subject=String(q.subject||''),bank=String(q.bank||''),topic=String(q.chapterId??'');
      add('',r,due,st);add(subject,r,due,st);add(subject+'\u001f'+bank,r,due,st);add(subject+'\u001f'+bank+'\u001f'+topic,r,due,st);
    }
    return out;
  }
  if(typeof nkMemoByState==='function')nkReviewDuesStats=nkMemoByState(nkReviewDuesStats,()=>'all',map=>map);
  function nkReviewDuesCounts(x,label){
    x=x||{due:0,learning:0,mature:0,young:0,pool:0};
    const ladder=typeof nkReviewMode==='function'&&nkReviewMode()==='ladder';
    const seg=n=>x.pool?(n/x.pool*100).toFixed(1)+'%':'0%';
    const aria=ladder?label+': '+x.due+' ready, '+x.learning+' in Step 1, '+x.mature+' in Step 2 of '+x.pool:label+': '+x.due+' due, '+x.learning+' learning, '+x.mature+' mature of '+x.pool;
    return '<span class="nk-rd-counts" aria-label="'+esc(aria)+'"><b class="is-due">'+fmtNum(x.due)+'</b><b class="is-learn">'+fmtNum(x.learning)+'</b><b class="is-mature">'+fmtNum(x.mature)+'</b></span>'
      +'<span class="nk-rd-bar" aria-hidden="true"><i class="is-mature" style="width:'+seg(x.mature)+'"></i><i class="is-young" style="width:'+seg(x.young)+'"></i><i class="is-learn" style="width:'+seg(x.learning)+'"></i></span>';
  }
  function nkReviewDuesGo(scope,x,label){
    const arg=esc(JSON.stringify(scope));
    // Only when today's limit is spent (cards roll over) can a scope have due cards but none startable.
    const capped=x&&x.due&&typeof nkFsrsQueue==='function'&&nkFsrsQueue({}).rolledOver>0&&!nkFsrsQueue(nkReviewDuesScope(scope)).cards.length;
    if(capped)return '<button type="button" class="nk-rd-go" disabled aria-label="Daily limit reached for '+esc(label)+'">Review</button>';
    return x&&x.due?'<button type="button" class="nk-rd-go" aria-label="Review '+esc(fmtNum(x.due)+' due in '+label)+'" onclick="window.QB.nkReviewDuesStart('+arg+')">Review</button>':'<span class="nk-rd-go is-done" aria-label="Nothing due in '+esc(label)+'">'+navIcon('check',16)+'</span>';
  }
  function nkReviewDuesLegend(){
    return typeof nkReviewMode==='function'&&nkReviewMode()==='ladder'
      ?'<p class="nk-rd-legend"><span><i class="is-due"></i>Ready</span><span><i class="is-learn"></i>Step 1</span><span><i class="is-mature"></i>Step 2</span></p>'
      :'<p class="nk-rd-legend"><span><i class="is-due"></i>Due</span><span><i class="is-learn"></i>Learning</span><span><i class="is-mature"></i>Mature</span></p>';
  }
  let nkReviewDuesFrom='quick-revision';
  function nkReviewDuesOpen(from){nkReviewDuesFrom=from==='analytics'?'analytics':'quick-revision';navigate('review-dues');}
  function nkReviewDuesScope(scope){return {subject:String(scope?.subject||''),bank:String(scope?.bank||''),topic:String(scope?.topic??'')};}
  // A Review-all button says what today's daily limit actually lets you start.
  function nkReviewDuesAllButton(scope,due,suffix='',cls='nk-v3-primary nk-rd-all'){
    const q=typeof nkFsrsQueue==='function'?nkFsrsQueue(nkReviewDuesScope(scope)):{cards:[]},n=q.cards.length;
    const label=!due?'Nothing due':!n?'Daily limit reached':n<due?'Review '+fmtNum(n)+' of '+fmtNum(due)+' today'+suffix:'Review all '+fmtNum(due)+' due'+suffix;
    return '<button type="button" class="'+cls+'"'+(n?'':' disabled')+' onclick="window.QB.nkReviewDuesStart('+esc(JSON.stringify(nkReviewDuesScope(scope)))+')">'+label+(cls.includes('nk-rd-all')?' '+navIcon('chevron',17):'')+'</button>';
  }
  function nkReviewDuesLimitNote(scope={}){
    const q=typeof nkFsrsQueue==='function'?nkFsrsQueue(nkReviewDuesScope(scope)):null;if(!q)return '';
    return q.rolledOver?'<p class="nk-rd-note">Daily review limit: '+fmtNum(q.cards.length)+' of '+fmtNum(q.due.length)+' due can be reviewed today. The rest roll to tomorrow. <button type="button" onclick="window.QB.nav(\'fsrs-settings\')">Change limit</button></p>':'';
  }
  function nkReviewDuesPage(id){
    let subject='';try{subject=id?decodeURIComponent(String(id)):'';}catch(_error){subject='';}
    const ladder=typeof nkReviewMode==='function'&&nkReviewMode()==='ladder';
    const stats=nkReviewDuesStats(),all=stats.get('')||null;
    if(subject&&!stats.get(subject))subject='';
    if(!subject){
      const subjects=[...new Set([...stats.keys()].filter(k=>k&&!k.includes('\u001f')))].sort((a,b)=>(stats.get(b).due-stats.get(a).due)||a.localeCompare(b));
      const rows=subjects.map(name=>{const x=stats.get(name);return '<li class="nk-rd-row"><button type="button" class="nk-rd-open" onclick="window.QB.nav(\'review-dues\','+esc(JSON.stringify(name))+')"><span class="nk-rd-icon">'+(typeof nkAppSubjectIcon==='function'?nkAppSubjectIcon(name,20):navIcon('book',20))+'</span><span class="nk-rd-name"><strong>'+esc(name)+'</strong>'+nkReviewDuesCounts(x,name)+'</span>'+navIcon('chevron',16)+'</button>'+nkReviewDuesGo({subject:name},x,name)+'</li>';}).join('');
      const from=nkReviewDuesFrom==='analytics'?['analytics','Insights']:['quick-revision','Revision'];
      const heroSub=all?(ladder?fmtNum(all.due)+' ready · '+fmtNum(all.learning)+' in Step 1 · '+fmtNum(all.mature)+' in Step 2':fmtNum(all.due)+' due · '+fmtNum(all.mature)+' of '+fmtNum(all.pool)+' cards mature'):(ladder?'Missed, guessed, and skipped questions appear here after cooldown.':'Answer questions to build your review schedule.');
      const emptyCopy=ladder?'Missed, guessed, and skipped questions appear here after cooldown.':'Questions you answer are scheduled here by subject and topic.';
      return shell('<main class="nk-app-v114 nk-review-dues'+(ladder?' is-ladder':'')+'"><button class="nk-back-link" onclick="window.QB.nav(\''+from[0]+'\')">'+navIcon('back',17)+' '+from[1]+'</button><header class="nk-v3-page-hero"><div class="nk-kicker">'+(ladder?'Mistake ladder':'Spaced repetition')+'</div><h1>Due reviews</h1><p>'+heroSub+'</p></header>'
        +nkReviewDuesAllButton({},all?all.due:0)+nkReviewDuesLimitNote({})
        +(subjects.length?nkReviewDuesLegend()+'<ul class="nk-rd-list">'+rows+'</ul>':nkAppEmpty('clock','No reviews yet',emptyCopy))+'</main>','quick-revision');
    }
    const x=stats.get(subject),banks=[...new Set([...stats.keys()].filter(k=>k.startsWith(subject+'\u001f')&&k.split('\u001f').length===2).map(k=>k.split('\u001f')[1]))].sort((a,b)=>(stats.get(subject+'\u001f'+b).due-stats.get(subject+'\u001f'+a).due)||a.localeCompare(b));
    const sections=banks.map(bank=>{
      const bx=stats.get(subject+'\u001f'+bank),record=typeof nkBankRecord==='function'?nkBankRecord(subject,bank):null,order=new Map(),titles=new Map();
      (record?.topics||[]).forEach((t,i)=>{order.set(String(t.id),i);titles.set(String(t.id),t.title||t.name||String(t.id));});
      const topics=[...stats.keys()].filter(k=>k.startsWith(subject+'\u001f'+bank+'\u001f')).map(k=>k.split('\u001f')[2]).sort((a,b)=>(order.has(a)?order.get(a):1e9)-(order.has(b)?order.get(b):1e9)||a.localeCompare(b));
      const rows=topics.map(topic=>{const tx=stats.get(subject+'\u001f'+bank+'\u001f'+topic),title=titles.get(topic)||(topic?'Topic '+topic:'Other questions');return '<li class="nk-rd-row is-topic'+(tx.due?'':' is-clear')+'"><span class="nk-rd-name"><strong>'+esc(title)+'</strong>'+nkReviewDuesCounts(tx,title)+'</span>'+(topic?nkReviewDuesGo({subject,bank,topic},tx,title):'')+'</li>';}).join('');
      return '<details class="nk-rd-bank"'+(bx.due||banks.length===1?' open':'')+'><summary><span class="nk-rd-name"><strong>'+esc(bank||'Question bank')+'</strong>'+nkReviewDuesCounts(bx,bank)+'</span>'+navIcon('chevron',16)+'</summary><div class="nk-rd-bank-go">'+(bx.due?nkReviewDuesAllButton({subject,bank},bx.due,' in '+esc(bank),'nk-rd-go is-wide'):'')+'</div><ul class="nk-rd-list">'+rows+'</ul></details>';
    }).join('');
    const subjSub=ladder?fmtNum(x.due)+' ready · '+fmtNum(x.learning)+' in Step 1 · '+fmtNum(x.mature)+' in Step 2':fmtNum(x.due)+' due · '+fmtNum(x.learning)+' learning · '+fmtNum(x.mature)+' of '+fmtNum(x.pool)+' mature';
    return shell('<main class="nk-app-v114 nk-review-dues'+(ladder?' is-ladder':'')+'"><button class="nk-back-link" onclick="window.QB.nav(\'review-dues\')">'+navIcon('back',17)+' Due reviews</button><header class="nk-v3-page-hero"><div class="nk-kicker">Due reviews</div><h1>'+esc(subject)+'</h1><p>'+subjSub+'</p></header>'
      +nkReviewDuesAllButton({subject},x.due)+nkReviewDuesLimitNote({subject})+nkReviewDuesLegend()+sections+'</main>','quick-revision');
  }
  // Starts the due queue for one subject, bank or topic. It is the same pausable review session as Review due.
  function nkReviewDuesStart(scope){
    const next={subject:String(scope?.subject||''),bank:String(scope?.bank||''),topic:String(scope?.topic??'')};
    const queue=typeof nkFsrsQueue==='function'?nkFsrsQueue(next):{cards:[],due:[]};
    if(!queue.cards.length){showToast(queue.due.length?'Today’s review limit is reached. The rest roll to tomorrow.':'Nothing is due here.');return false;}
    const prev=nkRevisionScope;nkRevisionScope=next;
    try{return nkStartRevisionQueue('due');}finally{nkRevisionScope=prev;}
  }
  if(typeof startSession==='function'){
    const nkRevisionPrevStart=startSession;
    startSession=function(){const prev=state.activeSession?.id,out=nkRevisionPrevStart.apply(this,arguments);if(out!==false&&state.activeSession&&state.activeSession.id!==prev)nkReviewDoneNote=null;return out;};
  }
  /* NK_REVISION_DESK_V1_END */
