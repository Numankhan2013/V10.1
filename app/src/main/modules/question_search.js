  /* NK_QUESTION_SEARCH_V1_START */
  let nkQuestionSearchState={query:'',subject:'',bank:'',status:'',limit:30};
  let nkQuestionSearchCache=null;

  function nkQuestionSearchFold(value){
    const text=String(value||'');
    // Accent folding is the costly step; plain ASCII text has nothing to fold.
    return (/^[\x00-\x7f]*$/.test(text)?text:text.normalize('NFKD').replace(/[\u0300-\u036f]/g,'').replace(/[\u2018\u2019\u02bc\u2032]/g,"'").replace(/[\u201c\u201d\u2033]/g,'"').replace(/[\u2010-\u2015\u2212]/g,'-')).toLowerCase().replace(/\s+/g,' ').trim();
  }
  function nkQuestionSearchEntry(q){
    const id=String(q.id),topic=String(q.chapter||q.topic||'');
    const options=Array.isArray(q.options)?q.options.map(option=>typeof option==='string'?option:option?.text||'').join(' '):'';
    const foldedId=nkQuestionSearchFold(id),foldedQuestion=nkQuestionSearchFold(q.question);
    return {q,id,foldedId,foldedQuestion,text:[foldedId,foldedQuestion,nkQuestionSearchFold([options,topic,q.subject,q.bank].join(' '))].filter(Boolean).join(' ')};
  }
  function nkQuestionSearchList(){
    const seen=new Set();
    return nkAllStudyQuestions().filter(q=>{
      const id=String(q?.id||'');if(!id||seen.has(id))return false;seen.add(id);return true;
    });
  }
  // The index covers every question, so it is built in idle slices after boot; opening
  // search before it is done finishes the rest at once.
  let nkQuestionSearchWarm=null;
  function nkQuestionSearchIndex(){
    if(nkQuestionSearchCache)return nkQuestionSearchCache;
    const warm=nkQuestionSearchWarm||{list:nkQuestionSearchList(),out:[]};
    for(let i=warm.out.length;i<warm.list.length;i++)warm.out.push(nkQuestionSearchEntry(warm.list[i]));
    nkQuestionSearchWarm=null;nkQuestionSearchCache=warm.out;
    return nkQuestionSearchCache;
  }
  function nkQuestionSearchPrewarm(){
    if(typeof requestIdleCallback!=='function'||nkQuestionSearchCache||nkQuestionSearchWarm)return;
    const warm=nkQuestionSearchWarm={list:nkQuestionSearchList(),out:[]};
    const step=deadline=>{
      if(nkQuestionSearchWarm!==warm)return;
      while(warm.out.length<warm.list.length&&deadline.timeRemaining()>2)warm.out.push(nkQuestionSearchEntry(warm.list[warm.out.length]));
      if(warm.out.length<warm.list.length)requestIdleCallback(step);
      else{nkQuestionSearchCache=warm.out;nkQuestionSearchWarm=null;}
    };
    requestIdleCallback(step);
  }
  if(typeof window!=='undefined'&&typeof requestIdleCallback==='function')setTimeout(nkQuestionSearchPrewarm,4000);
  function nkQuestionSearchStatus(id){
    const attempts=typeof nkFsrsActiveAttempts==='function'?nkFsrsActiveAttempts(id):(qAttempts(id)||[]).filter(a=>a&&!a.isUndo);
    return {unattempted:attempts.length===0,missed:attempts.some(a=>a.correct===false),bookmarked:Boolean(state.bookmarks?.[id])};
  }
  function nkQuestionSearchReferenceOnly(q){return q?.bank==='UWorld'&&typeof nkUworldEligible==='function'&&!nkUworldEligible(q);}
  function nkQuestionSearchBanks(){return [...new Set(nkQuestionSearchIndex().filter(entry=>!nkQuestionSearchState.subject||entry.q.subject===nkQuestionSearchState.subject).map(entry=>entry.q.bank).filter(Boolean))].sort();}
  function nkQuestionSearchBankOptions(){return `<option value=""${nkQuestionSearchState.bank?'':' selected'}>All banks</option>`+nkQuestionSearchBanks().map(bank=>`<option value="${esc(bank)}"${bank===nkQuestionSearchState.bank?' selected':''}>${esc(bank)}</option>`).join('');}
  function nkQuestionSearchMatches(){
    const {query,subject,bank,status}=nkQuestionSearchState,term=nkQuestionSearchFold(query);
    if(!term&&!subject&&!bank&&!status)return {rows:[],idle:true};
    if(term.length===1&&!subject&&!bank&&!status)return {rows:[],short:true};
    const words=term.split(' ').filter(Boolean);
    const rows=nkQuestionSearchIndex().filter(entry=>{
      const q=entry.q;
      if(subject&&q.subject!==subject||bank&&q.bank!==bank)return false;
      if(words.length&&!words.every(word=>entry.text.includes(word)))return false;
      if(status){const progress=nkQuestionSearchStatus(entry.id);if(!progress[status])return false;}
      return true;
    });
    // A question number typed alone means that question, whatever its bank puts before it.
    const number=/^\d+r?$/.test(term)?new RegExp('(?:^|[^a-z0-9])0*'+term+'$'):null;
    if(term)rows.sort((a,b)=>{
      const rank=entry=>entry.foldedId===term||number?.test(entry.foldedId)?0:entry.foldedId.startsWith(term)?1:entry.foldedQuestion.startsWith(term)?2:entry.foldedQuestion.includes(term)?3:4;
      return rank(a)-rank(b);
    });
    return {rows};
  }
  // Result rows show the stem as plain text: no bold markers, template tags or entities.
  function nkQuestionSearchPlain(text){
    const plain=String(text||'').replace(/\{\{[^}]*\}\}/g,'').replace(/\*\*|__/g,'').replace(/&(amp|lt|gt|quot|#39|nbsp);/g,(m,k)=>({amp:'&',lt:'<',gt:'>',quot:'"','#39':"'",nbsp:' '})[k]).replace(/\s+/g,' ').trim();
    return plain.length>320?plain.slice(0,317).replace(/\s+\S*$/,'')+'…':plain;
  }
  function nkQuestionSearchRow(entry){
    const q=entry.q,id=entry.id,progress=nkQuestionSearchStatus(id),topic=q.chapter||q.topic||'Topic unavailable',reference=nkQuestionSearchReferenceOnly(q);
    const badges=[reference?'Reference only':progress.unattempted?'Unattempted':progress.missed?'Missed before':'Attempted'];
    if(progress.bookmarked)badges.push('Bookmarked');
    if(Array.isArray(q.studyCollections)&&q.studyCollections.includes('pyq'))badges.push('PYQ');
    return `<article class="nk-question-search-item"><div class="nk-question-search-meta">${esc(String(q.subject||'Subject').replace(/^UWorld · /,''))} · ${esc(q.bank||'Question bank')} · ${esc(topic)}</div><p>${esc(nkQuestionSearchPlain(q.question)||'Question text unavailable')}</p><div class="nk-question-search-bottom"><span class="nk-question-search-id">${esc(id)} · ${badges.map(esc).join(' · ')}</span><button type="button" onclick="window.QB.nkQuestionSearchOpen(${esc(JSON.stringify(encodeURIComponent(id)))})">${reference?'Read reference':'Practice'} ${navIcon('chevron',16)}</button></div></article>`;
  }
  function nkQuestionSearchResultsMarkup(){
    const {rows,idle,short}=nkQuestionSearchMatches();
    if(idle)return `<div class="nk-question-search-empty">Search question wording, answer options, topics, or a question ID. Choose a filter to browse without typing.</div>`;
    if(short)return `<div class="nk-question-search-empty">Type at least two characters to search all questions.</div>`;
    if(!rows.length)return `<div class="nk-question-search-empty">No questions match. Try a different phrase or clear a filter.</div>`;
    const shown=rows.slice(0,nkQuestionSearchState.limit),batch=Math.min(20,rows.filter(entry=>!nkQuestionSearchReferenceOnly(entry.q)).length);
    return `<div class="nk-question-search-summary"><span role="status">${fmtNum(rows.length)} matching question${rows.length===1?'':'s'} · showing ${fmtNum(shown.length)}</span>${batch?`<button type="button" onclick="window.QB.nkQuestionSearchPracticeMatches()">${batch===1?'Practice this question':batch===rows.length?`Practice all ${batch}`:`Practice first ${batch}`}</button>`:''}</div><div class="nk-question-search-list">${shown.map(nkQuestionSearchRow).join('')}</div>${shown.length<rows.length?`<button type="button" class="nk-question-search-more" onclick="window.QB.nkQuestionSearchMore()">Show more questions</button>`:''}`;
  }
  function nkQuestionSearchPage(){
    const subjects=[...new Set(nkQuestionSearchIndex().map(entry=>entry.q.subject).filter(Boolean))].sort();
    const option=(value,label,selected)=>`<option value="${esc(value)}"${selected?' selected':''}>${esc(label)}</option>`;
    return shell(`<main class="nk-app-v114 nk-question-search"><header class="nk-v3-page-hero"><div class="nk-kicker">Question bank</div><h1>Find a question</h1><p>Search every subject and bank, then practice exactly what you found.</p></header><label class="nk-question-search-box"><span aria-hidden="true">${navIcon('search',20)}</span><input type="search" value="${esc(nkQuestionSearchState.query)}" placeholder="Question wording or ID" aria-label="Search all questions" autocomplete="off" oninput="window.QB.nkQuestionSearchQuery(this.value)"></label><div class="nk-question-search-filters"><label>Subject<select onchange="window.QB.nkQuestionSearchSetFilter('subject',this.value)">${option('','All subjects',!nkQuestionSearchState.subject)}${subjects.map(subject=>option(subject,subject,nkQuestionSearchState.subject===subject)).join('')}</select></label><label>Bank<select id="nk-question-search-bank" onchange="window.QB.nkQuestionSearchSetFilter('bank',this.value)">${nkQuestionSearchBankOptions()}</select></label><label>Progress<select onchange="window.QB.nkQuestionSearchSetFilter('status',this.value)">${option('','Any progress',!nkQuestionSearchState.status)}${option('unattempted','Unattempted',nkQuestionSearchState.status==='unattempted')}${option('missed','Missed before',nkQuestionSearchState.status==='missed')}${option('bookmarked','Bookmarked',nkQuestionSearchState.status==='bookmarked')}</select></label></div><div class="nk-question-search-results">${nkQuestionSearchResultsMarkup()}</div></main>`,'question-search');
  }
  function nkQuestionSearchUpdate(){const list=document.querySelector('.nk-question-search-results');if(list)list.innerHTML=nkQuestionSearchResultsMarkup();}
  function nkQuestionSearchQuery(value){nkQuestionSearchState.query=String(value||'');nkQuestionSearchState.limit=30;nkQuestionSearchUpdate();}
  function nkQuestionSearchSetFilter(field,value){
    if(!['subject','bank','status'].includes(field))return;
    nkQuestionSearchState[field]=String(value||'');nkQuestionSearchState.limit=30;
    if(field==='subject'){
      if(!nkQuestionSearchBanks().includes(nkQuestionSearchState.bank))nkQuestionSearchState.bank='';
      const bank=document.querySelector('#nk-question-search-bank');if(bank)bank.innerHTML=nkQuestionSearchBankOptions();
    }
    nkQuestionSearchUpdate();
  }
  function nkQuestionSearchMore(){
    const surface=document.querySelector('.nk-question-search-results'),list=surface?.querySelector('.nk-question-search-list'),button=surface?.querySelector('.nk-question-search-more');
    const keyboard=button===document.activeElement&&button?.matches(':focus-visible'),x=window.scrollX,y=window.scrollY;
    const count=list?.children.length||0;
    nkQuestionSearchState.limit+=30;
    if(!list){nkQuestionSearchUpdate();return;}
    const template=document.createElement('template');template.innerHTML=nkQuestionSearchResultsMarkup();
    const added=[...template.content.querySelectorAll('.nk-question-search-item')].slice(count);
    list.append(...added);
    const status=surface.querySelector('[role="status"]'),nextStatus=template.content.querySelector('[role="status"]');
    if(status&&nextStatus)status.textContent=nextStatus.textContent;
    if(!template.content.querySelector('.nk-question-search-more'))button?.remove();
    if(keyboard)added[0]?.querySelector('button')?.focus({preventScroll:true});
    window.scrollTo(x,y);
  }
  // UWorld items go by their question ID; their number in a source block means nothing to the reader.
  function nkQuestionTitle(q){
    if(q?.bank==='UWorld'&&typeof nkUwQuestionNumber==='function')return `UWorld question ${nkUwQuestionNumber(q)}`;
    // A saved session is listed by this name, so it says which question 6 it was.
    const topic=String(q?.topicTitle||q?.topic||q?.chapterTitle||q?.chapter||'').trim().slice(0,60),name=q?.questionNumber!=null?`Question ${q.questionNumber}`:'Question';
    return topic?`${topic} · ${name}`:name;
  }
  function nkQuestionSearchStart(rows,title){
    if(!rows.length)return false;
    if(state.activeSession?.mode==='exam'){showToast('Resume or abandon your timed test before starting Practice.','bad');return false;}
    const ids=rows.map(entry=>entry.id),previous=state.activeSession?.id;
    BY_ID={...BY_ID,...Object.fromEntries(rows.map(entry=>[entry.id,entry.q]))};
    const started=startSession(ids,'practice',title,'question-search');
    const session=state.activeSession;
    if(started===false||!session||session.id===previous||session.mode!=='practice'||ids.join('\u001f')!==session.questionIds?.join('\u001f'))return false;
    session.originRoute='question-search';saveState();return true;
  }
  function nkQuestionSearchOpen(encodedId){
    let id;try{id=decodeURIComponent(encodedId);}catch(_){return false;}
    const entry=nkQuestionSearchIndex().find(item=>item.id===id);
    if(!entry){showToast('This question is unavailable.','bad');return false;}
    if(state.activeSession?.mode==='exam'){showToast('Resume or abandon your timed test before starting Practice.','bad');return false;}
    if(nkQuestionSearchReferenceOnly(entry.q))return nkUworldReference(entry.q.id);
    // Set the bank context without visiting Topics, so Back from the question returns to the search results.
    if(typeof applySubject==='function'&&entry.q.subject&&entry.q.bank&&(typeof nkBankRecord!=='function'||nkBankRecord(entry.q.subject,entry.q.bank)))applySubject(entry.q.subject,entry.q.bank);
    return nkQuestionSearchStart([entry],nkQuestionTitle(entry.q));
  }
  function nkQuestionSearchPracticeMatches(){
    const rows=nkQuestionSearchMatches().rows.filter(entry=>!nkQuestionSearchReferenceOnly(entry.q)).slice(0,20);
    if(!rows.length)return false;
    const label=nkQuestionSearchState.query.trim()||[nkQuestionSearchState.subject,nkQuestionSearchState.bank,nkQuestionSearchState.status].filter(Boolean).join(' · ');
    return nkQuestionSearchStart(rows,`Search Practice · ${label.slice(0,48)}`);
  }
  /* NK_QUESTION_SEARCH_V1_END */
