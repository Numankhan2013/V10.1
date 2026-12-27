/* NK_CUSTOM_STUDY_MODULES_V1_START */
  let studyModuleDraft=null;

  function nkStudyModuleList(){
    return Array.isArray(state.studyModules)?state.studyModules:[];
  }

  function nkFindStudyModule(id){
    return nkStudyModuleList().find(module=>String(module.id)===String(id))||null;
  }

  function nkModuleBankName(record){
    return String(record?.bank||'PrepLadder');
  }

  function nkModuleScopeKey(subject,bank){
    return JSON.stringify([String(subject),String(bank)]);
  }

  function nkModuleTopicKey(subject,topicId,bank){
    return bank===undefined?`${String(subject)}::${String(topicId)}`:JSON.stringify([String(subject),String(bank),String(topicId)]);
  }

  function nkModuleTopicParts(key){
    if(String(key).startsWith('[')){
      try{const parts=JSON.parse(key);if(Array.isArray(parts)&&parts.length===3)return parts.map(String);}catch(_error){}
    }
    const split=String(key).indexOf('::');
    return split<0?null:[String(key).slice(0,split),'PrepLadder',String(key).slice(split+2)];
  }

  function nkModuleBankRecords(){
    if(typeof BANKS_BY_SUBJECT!=='undefined'){
      return Object.values(BANKS_BY_SUBJECT).flat().filter(record=>record&&record.subject&&nkModuleBankName(record));
    }
    return SUBJECTS.flatMap(subject=>{
      const records=typeof nkBankRecords==='function'?nkBankRecords(subject.subject):[];
      return records.length?records:[{...subject,bank:subject.bank||'PrepLadder'}];
    });
  }

  function nkModuleSubjectRecord(name,bank='PrepLadder'){
    return nkModuleBankRecords().find(record=>String(record.subject)===String(name)&&nkModuleBankName(record)===String(bank))||null;
  }

  function nkModuleSelectedRecords(draft){
    const scopes=new Set(draft?.scopeIds||[]);
    if(scopes.size)return nkModuleBankRecords().filter(record=>scopes.has(nkModuleScopeKey(record.subject,nkModuleBankName(record))));
    const subjects=new Set(draft?.subjectIds||[]);
    return nkModuleBankRecords().filter(record=>subjects.has(record.subject)&&nkModuleBankName(record)==='PrepLadder');
  }

  function nkModuleScopeLabels(draft){
    return nkModuleSelectedRecords(draft).map(record=>`${record.subject} · ${nkModuleBankName(record)}`);
  }

  function nkModuleTopics(record){
    return Array.isArray(record?.topics)?record.topics:(Array.isArray(record?.chapters)?record.chapters:[]);
  }

  // Topic → collections, built once per bank record: asked once per topic row, a scan of
  // every question each time made the builders quadratic in bank size.
  const nkModuleTopicCollections=new WeakMap();
  function nkModuleTopicHasCollection(record,topicId,collection){
    if(!record||typeof record!=='object')return false;
    let index=nkModuleTopicCollections.get(record);
    if(!index||index.count!==(record.questions||[]).length){
      index=new Map();index.count=(record.questions||[]).length;
      (record.questions||[]).forEach(question=>{
        if(!Array.isArray(question.studyCollections)||!question.studyCollections.length)return;
        const key=String(question.chapterId),set=index.get(key)||new Set();
        question.studyCollections.forEach(name=>set.add(name));index.set(key,set);
      });
      nkModuleTopicCollections.set(record,index);
    }
    return Boolean(index.get(String(topicId))?.has(collection));
  }

  function nkModuleValidQuestionIds(module){
    return [...new Set((Array.isArray(module?.questionIds)?module.questionIds:[]).map(String))].filter(id=>BY_ID[id]);
  }

  function nkModuleCompletedSet(module){
    const valid=new Set(nkModuleValidQuestionIds(module));
    return new Set((Array.isArray(module?.completedQuestionIds)?module.completedQuestionIds:[]).map(String).filter(id=>valid.has(id)));
  }

  function nkModuleProgress(module){
    const ids=nkModuleValidQuestionIds(module),completed=nkModuleCompletedSet(module);
    return {total:ids.length,completed:completed.size,remaining:Math.max(0,ids.length-completed.size),missing:Math.max(0,(module?.questionIds?.length||0)-ids.length)};
  }

  function nkNormalizeStudyModule(module){
    if(!module||typeof module!=='object')return null;
    const questionIds=[...new Set((Array.isArray(module.questionIds)?module.questionIds:[]).map(String))];
    if(!module.id||!questionIds.length)return null;
    const valid=new Set(questionIds);
    const completedQuestionIds=[...new Set((Array.isArray(module.completedQuestionIds)?module.completedQuestionIds:[]).map(String))].filter(id=>valid.has(id));
    return {
      id:String(module.id),name:String(module.name||'Study module').trim()||'Study module',
      subjectIds:[...new Set((Array.isArray(module.subjectIds)?module.subjectIds:[]).map(String))],
      scopeIds:[...new Set((Array.isArray(module.scopeIds)?module.scopeIds:[]).map(String))],
      topicIds:[...new Set((Array.isArray(module.topicIds)?module.topicIds:[]).map(String))],
      questionPoolType:['all','unattempted','wrong','bookmarked','mixed'].includes(module.questionPoolType)?module.questionPoolType:'mixed',
      collectionFilter:module.collectionFilter==='pyq'?'pyq':'all',
      questionIds,totalQuestions:Number(module.totalQuestions||questionIds.length),completedQuestionIds,
      currentPosition:Math.max(0,Number(module.currentPosition||0)),answers:{...(module.answers||{})},
      submitted:{...(module.submitted||{})},questionTimes:{...(module.questionTimes||{})},
      createdAt:Number(module.createdAt||Date.now()),lastOpenedAt:Number(module.lastOpenedAt||module.createdAt||Date.now()),
      completedAt:module.completedAt?Number(module.completedAt):null,isCompleted:Boolean(module.isCompleted),
      resultTestId:module.resultTestId?String(module.resultTestId):null,
      syncEpoch:String(module.syncEpoch||`epoch_${module.createdAt||Date.now()}`),updatedAt:Number(module.updatedAt||module.lastOpenedAt||module.createdAt||Date.now())
    };
  }

  function nkNormalizeStudyModules(){
    const raw=Array.isArray(state.studyModules)?state.studyModules:[];
    state.studyModules=raw.map(nkNormalizeStudyModule).filter(Boolean).slice(-100);
  }

  function nkSyncModuleFromSession(){
    const s=state.activeSession;
    if(!s?.studyModuleId)return;
    const module=nkFindStudyModule(s.studyModuleId);if(!module)return;
    const moduleIds=new Set((module.questionIds||[]).map(String));
    module.answers={...(s.answers||{})};
    module.submitted={...(s.submitted||{})};
    module.questionTimes={...(s.questionTimes||{})};
    module.currentPosition=Math.max(0,Number(s.index||0));
    module.completedQuestionIds=[...moduleIds].filter(id=>Boolean(module.submitted[id]));
    module.lastOpenedAt=Date.now();
  }

  function nkStudyModulePoolLabel(type){
    return {all:'All questions',unattempted:'Unattempted',wrong:'Wrong',bookmarked:'Bookmarked',mixed:'Wrong + Unattempted'}[type]||'Mixed';
  }

  function nkStudyModuleTopicSummary(module){
    const labels=[];
    (module.topicIds||[]).forEach(key=>{
      const parts=nkModuleTopicParts(key);if(!parts)return;
      const [subject,bank,id]=parts,record=nkModuleSubjectRecord(subject,bank);
      const topic=nkModuleTopics(record).find(item=>String(item.id)===id);if(topic)labels.push(topic.title);
    });
    const subjectCopy=nkModuleScopeLabels(module).join(' + ')||(module.subjectIds||[]).join(' + ')||'Selected question banks';
    const topicCopy=labels.length<=2?labels.join(' + '):`${labels.slice(0,2).join(' + ')} +${labels.length-2}`;
    return topicCopy?`${subjectCopy} · ${topicCopy}`:subjectCopy;
  }

  function nkStudyModuleAutoName(draft=studyModuleDraft){
    if(!draft)return 'Focused Revision';
    const labels=[];
    (draft.topicIds||[]).forEach(key=>{
      const parts=nkModuleTopicParts(key);if(!parts)return;
      const [subject,bank,id]=parts,record=nkModuleSubjectRecord(subject,bank);
      const topic=nkModuleTopics(record).find(item=>String(item.id)===id);if(topic)labels.push(topic.title);
    });
    if(labels.length===1)return `${labels[0]} Revision`;
    if(labels.length===2)return `${labels[0]} + ${labels[1]}`;
    const scopes=nkModuleScopeLabels(draft);
    if(scopes.length===1)return `${scopes[0]} Review`;
    return 'Mixed Subjects Review';
  }

  function nkHashSeed(value){
    let hash=2166136261;for(const char of String(value)){hash^=char.charCodeAt(0);hash=Math.imul(hash,16777619);}return hash>>>0;
  }

  function nkSeededShuffle(values,seed){
    const out=[...values];let x=nkHashSeed(seed)||1;
    const random=()=>{x^=x<<13;x^=x>>>17;x^=x<<5;return (x>>>0)/4294967296;};
    for(let i=out.length-1;i>0;i--){const j=Math.floor(random()*(i+1));[out[i],out[j]]=[out[j],out[i]];}return out;
  }

  function nkQuestionsForModuleDraft(draft=studyModuleDraft){
    if(!draft)return [];
    const topics=new Set(draft.topicIds||[]),legacy=!Array.isArray(draft.scopeIds)||!draft.scopeIds.length;
    const scoped=[];
    nkModuleSelectedRecords(draft).forEach(record=>{
      const bank=nkModuleBankName(record);
      (record.questions||[]).forEach(q=>{
        const key=nkModuleTopicKey(record.subject,q.chapterId,bank);
        if(topics.has(key)||(legacy&&topics.has(nkModuleTopicKey(record.subject,q.chapterId))))scoped.push(q);
      });
    });
    const unique=[...new Map(scoped.map(q=>[String(q.id),q])).values()];
    return unique.filter(q=>{
      if(draft.collectionFilter==='pyq'&&!(Array.isArray(q.studyCollections)&&q.studyCollections.includes('pyq')))return false;
      const attempts=qAttempts(q.id),wrong=attempts.some(attempt=>attempt&&!attempt.correct),bookmarked=Boolean(state.bookmarks?.[q.id]),unattempted=!attempts.length;
      if(draft.questionPoolType==='all')return true;
      if(draft.questionPoolType==='wrong')return wrong;
      if(draft.questionPoolType==='bookmarked')return bookmarked;
      if(draft.questionPoolType==='unattempted')return unattempted;
      return wrong||unattempted||bookmarked;
    });
  }

  function nkSelectModuleQuestionIds(draft=studyModuleDraft,seed='module'){
    const eligible=nkQuestionsForModuleDraft(draft),limit=Math.min(Math.max(1,Number(draft?.questionCount||20)),eligible.length);
    if(!limit)return [];
    if(draft.questionPoolType!=='mixed')return nkSeededShuffle(eligible.map(q=>String(q.id)),`${seed}:${draft.questionPoolType}`).slice(0,limit);
    const groups={wrong:[],unattempted:[],bookmarked:[]};
    eligible.forEach(q=>{
      const attempts=qAttempts(q.id);
      if(attempts.some(attempt=>attempt&&!attempt.correct))groups.wrong.push(String(q.id));
      if(!attempts.length)groups.unattempted.push(String(q.id));
      if(state.bookmarks?.[q.id])groups.bookmarked.push(String(q.id));
    });
    Object.keys(groups).forEach(key=>{groups[key]=nkSeededShuffle(groups[key],`${seed}:${key}`);});
    const selected=[],seen=new Set(),order=['wrong','wrong','unattempted','wrong','unattempted','bookmarked'];
    let cursor=0,progress=true;
    while(selected.length<limit&&progress){progress=false;for(const key of order){while(groups[key].length&&seen.has(groups[key][0]))groups[key].shift();if(groups[key].length){const id=groups[key].shift();seen.add(id);selected.push(id);progress=true;if(selected.length===limit)break;}}cursor++;if(cursor>eligible.length+2)break;}
    if(selected.length<limit){nkSeededShuffle(eligible.map(q=>String(q.id)),`${seed}:fill`).forEach(id=>{if(selected.length<limit&&!seen.has(id)){seen.add(id);selected.push(id);}});}
    return selected;
  }

  function nkNewStudyModuleDraft(){
    const bank=typeof activeBank==='string'?activeBank:'PrepLadder';
    return {step:1,scopeIds:[nkModuleScopeKey(activeSubject,bank)],subjectIds:[activeSubject],topicIds:[],questionPoolType:'mixed',collectionFilter:'all',questionCount:20,countMode:20,name:'',nameEdited:false};
  }

  function openStudyModuleBuilder(){
    studyModuleDraft=nkNewStudyModuleDraft();navigate('module-builder');
  }

  function nkQuickStudyCount(kind){
    const unique=new Map(nkModuleBankRecords().flatMap(record=>record.questions||[]).map(q=>[String(q.id),q]));
    return [...unique.values()].filter(q=>{
      if(kind==='pyq')return Array.isArray(q.studyCollections)&&q.studyCollections.includes('pyq');
      const attempts=qAttempts(q.id);
      return kind==='wrong'?attempts.some(attempt=>attempt&&!attempt.correct):kind==='unattempted'&&!attempts.length;
    }).length;
  }

  function nkOpenQuickStudy(kind){
    if(!['wrong','unattempted','pyq'].includes(kind))return;
    const records=nkModuleBankRecords();
    const selected=records.filter(record=>nkModuleTopics(record).some(topic=>kind!=='pyq'||nkModuleTopicHasCollection(record,topic.id,'pyq')));
    if(!selected.length){showToast(kind==='pyq'?'No source-labelled PYQs are available.':'No question banks are available.','bad');return;}
    const topicIds=selected.flatMap(record=>nkModuleTopics(record)
      .filter(topic=>kind!=='pyq'||nkModuleTopicHasCollection(record,topic.id,'pyq'))
      .map(topic=>nkModuleTopicKey(record.subject,topic.id,nkModuleBankName(record))));
    studyModuleDraft={step:3,scopeIds:selected.map(record=>nkModuleScopeKey(record.subject,nkModuleBankName(record))),subjectIds:[...new Set(selected.map(record=>record.subject))],topicIds,questionPoolType:kind==='pyq'?'all':kind,collectionFilter:'all',questionCount:20,countMode:20,name:'',nameEdited:false};
    navigate('module-builder');
  }

  function nkToggleModuleSubject(index){
    if(!studyModuleDraft)return;const record=nkModuleBankRecords()[index];if(!record)return;
    const scope=nkModuleScopeKey(record.subject,nkModuleBankName(record)),selected=new Set(studyModuleDraft.scopeIds||[]);
    if(selected.has(scope)){
      if(selected.size===1){showToast('Keep at least one question bank selected.','bad');return;}
      selected.delete(scope);
      studyModuleDraft.topicIds=(studyModuleDraft.topicIds||[]).filter(key=>{
        const parts=nkModuleTopicParts(key);
        return !parts||nkModuleScopeKey(parts[0],parts[1])!==scope;
      });
    }else selected.add(scope);
    studyModuleDraft.scopeIds=[...selected];
    studyModuleDraft.subjectIds=[...new Set(nkModuleSelectedRecords(studyModuleDraft).map(item=>item.subject))];render();
  }

  function nkToggleModuleTopic(subjectIndex,topicIndex){
    if(!studyModuleDraft)return;const record=nkModuleBankRecords()[subjectIndex],topic=nkModuleTopics(record)[topicIndex];if(!record||!topic)return;
    const key=nkModuleTopicKey(record.subject,topic.id,nkModuleBankName(record)),selected=new Set(studyModuleDraft.topicIds||[]);
    if(selected.has(key))selected.delete(key);else selected.add(key);studyModuleDraft.topicIds=[...selected];nkSyncModuleTopicPicker();
  }

  function nkSyncModuleTopicPicker(){
    if(!document.querySelectorAll)return;
    const records=nkModuleBankRecords(),selected=new Set(studyModuleDraft?.topicIds||[]);
    document.querySelectorAll('.nk-module-topic[data-subject-index]').forEach(button=>{
      const record=records[Number(button.dataset.subjectIndex)],topic=nkModuleTopics(record)[Number(button.dataset.topicIndex)];
      if(!record||!topic)return;
      const active=selected.has(nkModuleTopicKey(record.subject,topic.id,nkModuleBankName(record)));
      button.classList.toggle('is-selected',active);button.setAttribute('aria-pressed',String(active));
      const check=button.querySelector('.nk-module-check');if(check)check.innerHTML=active?navIcon('check',16):'';
    });
    document.querySelectorAll('.nk-module-topic-group[data-subject-index]').forEach(group=>{
      const record=records[Number(group.dataset.subjectIndex)],topics=nkModuleTopics(record);
      if(!record)return;
      const count=topics.filter(topic=>selected.has(nkModuleTopicKey(record.subject,topic.id,nkModuleBankName(record)))).length;
      const status=group.querySelector('.nk-module-group-count'),action=group.querySelector('.nk-module-group-action');
      if(status)status.textContent=`${count} of ${topics.length} selected`;
      if(action)action.textContent=count===topics.length?`Clear ${topics.length}`:`Select ${topics.length}`;
    });
    const label=`${selected.size} topic${selected.size===1?'':'s'} selected`;
    for(const id of ['nk-module-selected-count','nk-module-footer-count']){
      const node=document.getElementById(id);if(node)node.textContent=label;
    }
    const continueButton=document.getElementById('nk-module-topics-continue');
    if(continueButton)continueButton.disabled=!selected.size;
  }

  function nkFilterModuleTopics(value){
    const query=String(value||'').trim().toLocaleLowerCase(),terms=query.split(/\s+/).filter(Boolean);
    let visible=0;
    document.querySelectorAll('.nk-module-topic-group[data-subject-index]').forEach(group=>{
      const scope=group.querySelector('.nk-module-group-title')?.textContent.toLocaleLowerCase()||'';
      let groupVisible=0;
      group.querySelectorAll('.nk-module-topic').forEach(button=>{
        const title=button.querySelector('strong')?.textContent.toLocaleLowerCase()||'';
        const haystack=scope+' '+title;
        const match=!terms.length||terms.every(word=>haystack.includes(word));
        button.hidden=!match;if(match)groupVisible++;
      });
      group.hidden=!groupVisible;visible+=groupVisible;
    });
    const status=document.getElementById('nk-module-search-status'),empty=document.getElementById('nk-module-search-empty');
    if(status)status.textContent=query?`${visible} matching topic${visible===1?'':'s'}`:'';
    if(empty)empty.hidden=visible>0;
  }

  function nkSetModuleBankTopics(subjectIndex){
    if(!studyModuleDraft)return;
    const record=nkModuleBankRecords()[subjectIndex];if(!record)return;
    const keys=nkModuleTopics(record).map(topic=>nkModuleTopicKey(record.subject,topic.id,nkModuleBankName(record)));
    const selected=new Set(studyModuleDraft.topicIds||[]),allSelected=keys.every(key=>selected.has(key));
    keys.forEach(key=>allSelected?selected.delete(key):selected.add(key));
    studyModuleDraft.topicIds=[...selected];nkSyncModuleTopicPicker();
  }

  function nkSetAllModuleTopics(select){
    if(!studyModuleDraft)return;
    const selected=select?new Set(studyModuleDraft.topicIds||[]):new Set();
    if(select)nkModuleSelectedRecords(studyModuleDraft).forEach(record=>nkModuleTopics(record).forEach(topic=>selected.add(nkModuleTopicKey(record.subject,topic.id,nkModuleBankName(record)))));
    studyModuleDraft.topicIds=[...selected];nkSyncModuleTopicPicker();
  }

  function nkSelectModulePyqTopics(){
    if(!studyModuleDraft)return;
    const selected=new Set(studyModuleDraft.topicIds||[]);
    let matched=0;
    nkModuleSelectedRecords(studyModuleDraft).forEach(record=>nkModuleTopics(record).forEach(topic=>{
      if(nkModuleTopicHasCollection(record,topic.id,'pyq')){matched++;selected.add(nkModuleTopicKey(record.subject,topic.id,nkModuleBankName(record)));}
    }));
    if(!matched){showToast('No source-labelled PYQ topics in the selected banks.');return;}
    studyModuleDraft.topicIds=[...selected];studyModuleDraft.collectionFilter='all';nkSyncModuleTopicPicker();
  }

  function nkSetModulePool(type){
    if(!studyModuleDraft||!['all','unattempted','wrong','bookmarked','mixed'].includes(type))return;studyModuleDraft.questionPoolType=type;render();
  }

  function nkSetModuleCount(value){
    if(!studyModuleDraft)return;
    if(value==='custom'){studyModuleDraft.countMode='custom';studyModuleDraft.questionCount=Math.max(1,Number(studyModuleDraft.questionCount||30));}
    else{studyModuleDraft.countMode=Number(value);studyModuleDraft.questionCount=Number(value);}render();
  }

  function nkSetCustomModuleCount(value){
    if(!studyModuleDraft)return;studyModuleDraft.questionCount=Math.max(1,Math.min(500,Number(value||1)));
    const available=nkQuestionsForModuleDraft().length,node=document.getElementById('nk-module-availability'),input=document.getElementById('nk-module-custom-count');
    const invalid=Boolean(input&&!input.checkValidity());
    if(input){
      input.setAttribute('aria-invalid',String(invalid));
      const next=input.closest('.nk-module-builder')?.querySelector('.nk-module-builder-actions button');
      if(next)next.disabled=invalid||!available;
    }
    if(node){
      node.textContent=invalid?'Choose a whole number from 1 to 500.':available?`${fmtNum(available)} eligible questions are currently available.`:'No eligible questions are available for this selection.';
      node.classList.toggle('is-error',invalid||!available);
    }
  }

  function nkSetModuleName(value){if(studyModuleDraft){studyModuleDraft.name=String(value||'').slice(0,80);studyModuleDraft.nameEdited=true;}}

  function nkModuleBuilderStep(step){
    if(!studyModuleDraft)studyModuleDraft=nkNewStudyModuleDraft();
    step=Math.max(1,Math.min(4,Number(step)));
    // Forward moves (Continue or a later stepper item) must pass every step they skip.
    for(let at=studyModuleDraft.step;at<step;at++){
      if(at===1&&!studyModuleDraft.scopeIds.length){showToast('Select at least one question bank.','bad');return;}
      if(at===2&&!studyModuleDraft.topicIds.length){showToast('Select at least one topic.','bad');return;}
      if(at===3&&studyModuleDraft.countMode==='custom'){
        const input=document.getElementById('nk-module-custom-count');
        if(input&&!input.checkValidity()){nkSetCustomModuleCount(input.value);input.focus({preventScroll:true});return;}
      }
      if(at===3&&!nkQuestionsForModuleDraft().length){showToast('Change the topics or question type to find eligible questions.','bad');return;}
    }
    studyModuleDraft.step=step;
    if(studyModuleDraft.step===4&&!studyModuleDraft.nameEdited)studyModuleDraft.name=nkStudyModuleAutoName();
    render();
  }

  function nkModuleBuilderSubjects(){
    return `<div class="nk-module-choice-grid">${nkModuleBankRecords().map((record,index)=>{const bank=nkModuleBankName(record),selected=(studyModuleDraft.scopeIds||[]).includes(nkModuleScopeKey(record.subject,bank)),meta=nkAppSubjectMeta(record.subject);return `<button class="nk-module-subject is-${meta.key} ${selected?'is-selected':''}" onclick="window.QB.nkToggleModuleSubject(${index})"><span>${nkAppSubjectIcon(record.subject,23)}</span><strong>${esc(record.subject)}</strong><small>${esc(bank)} · ${fmtNum((record.questions||[]).length)} questions · ${fmtNum(nkModuleTopics(record).length)} topics</small><i>${selected?navIcon('check',15):''}</i></button>`;}).join('')}</div>`;
  }

  function nkModuleBuilderTopics(){
    const records=nkModuleBankRecords(),selected=new Set(studyModuleDraft.topicIds||[]);
    const active=records.filter(record=>(studyModuleDraft.scopeIds||[]).includes(nkModuleScopeKey(record.subject,nkModuleBankName(record))));
    const total=active.reduce((sum,record)=>sum+nkModuleTopics(record).length,0);
    const groups=records.map((record,subjectIndex)=>{
      const bank=nkModuleBankName(record);if(!(studyModuleDraft.scopeIds||[]).includes(nkModuleScopeKey(record.subject,bank)))return'';
      const topics=nkModuleTopics(record),count=topics.filter(topic=>selected.has(nkModuleTopicKey(record.subject,topic.id,bank))).length;
      const groupAction=active.length>1?`<button type="button" class="nk-module-group-action" onclick="window.QB.nkSetModuleBankTopics(${subjectIndex})">${count===topics.length?`Clear ${topics.length}`:`Select ${topics.length}`}</button>`:'';
      return `<section class="nk-module-topic-group" data-subject-index="${subjectIndex}"><header><span class="is-${nkAppSubjectMeta(record.subject).key}">${nkAppSubjectIcon(record.subject,20)}</span><div><strong class="nk-module-group-title">${esc(record.subject)} · ${esc(bank)}</strong><small class="nk-module-group-count">${count} of ${topics.length} selected</small></div>${groupAction}</header><div class="nk-module-topic-list">${topics.map((topic,topicIndex)=>{
        const picked=selected.has(nkModuleTopicKey(record.subject,topic.id,bank)),pyq=nkModuleTopicHasCollection(record,topic.id,'pyq');
        return `<button type="button" class="nk-module-topic ${picked?'is-selected':''}" data-subject-index="${subjectIndex}" data-topic-index="${topicIndex}" aria-pressed="${picked}" onclick="window.QB.nkToggleModuleTopic(${subjectIndex},${topicIndex})"><span class="nk-module-topic-copy"><strong>${esc(topic.title)}</strong><small>${(n=>`${fmtNum(n)} question${n===1?'':'s'}`)(Number(topic.questionCount)>0?Number(topic.questionCount):(record.questions||[]).filter(question=>String(question.chapterId)===String(topic.id)).length)}${pyq?' · PYQs':''}</small></span><span class="nk-module-check" aria-hidden="true">${picked?navIcon('check',16):''}</span></button>`;
      }).join('')}</div></section>`;
    }).join('');
    return `<div class="nk-module-topic-intro"><strong>${fmtNum(total)} topics in ${fmtNum(active.length)} selected bank${active.length===1?'':'s'}</strong><span id="nk-module-selected-count">${selected.size} topic${selected.size===1?'':'s'} selected</span></div><label class="nk-module-topic-search"><span>Search topics</span><input type="search" placeholder="Search by chapter or topic name" autocomplete="off" oninput="window.QB.nkFilterModuleTopics(this.value)"></label><div class="nk-module-select-tools"><button type="button" onclick="window.QB.nkSetAllModuleTopics(true)">Select all</button><button type="button" onclick="window.QB.nkSelectModulePyqTopics()">Add PYQ topics</button><button type="button" onclick="window.QB.nkSetAllModuleTopics(false)">Clear all</button></div><div id="nk-module-search-status" class="nk-module-search-status" role="status"></div><div class="nk-module-topic-groups">${groups}</div><p id="nk-module-search-empty" class="nk-module-search-empty" hidden>No topics match this search.</p>`;
  }

  function nkModuleBuilderPool(){
    const available=nkQuestionsForModuleDraft().length,requested=Math.max(1,Number(studyModuleDraft.questionCount||20));
    const scopes=nkModuleScopeLabels(studyModuleDraft),subjectCount=new Set(nkModuleSelectedRecords(studyModuleDraft).map(record=>record.subject)).size;
    const scopeSummary=`<div class="nk-module-scope-summary"><div><strong>Study scope · ${fmtNum(subjectCount)} subject${subjectCount===1?'':'s'}, ${fmtNum(scopes.length)} bank${scopes.length===1?'':'s'}</strong><p>${esc(scopes.join(' · '))}</p><small>${fmtNum(available)} question${Number(available)===1?' matches':'s match'} this scope and pool</small></div><div class="nk-module-scope-actions"><button onclick="window.QB.nkModuleBuilderStep(1)">Change banks</button><button onclick="window.QB.nkModuleBuilderStep(2)">Change topics</button></div></div>`;
    const types=[['all','All questions','The complete selected topics'],['unattempted','Unattempted','Questions you have not answered'],['wrong','Wrong','Questions missed before'],['bookmarked','Bookmarked','Questions you saved'],['mixed','Mixed','Prioritises wrong and unattempted']];
    const countButtons=[10,20,30].map(count=>`<button class="${studyModuleDraft.countMode===count?'is-selected':''}" onclick="window.QB.nkSetModuleCount(${count})">${count}</button>`).join('');
    const warning=!available?'No eligible questions are available for the selected topics and question type.':requested>available?`You requested ${requested}. ${available} eligible questions are currently available. The module will use all ${available}.`:`${available} eligible questions are currently available.`;
    return `${scopeSummary}<div class="nk-module-pool-grid">${types.map(([value,title,copy])=>`<button class="${studyModuleDraft.questionPoolType===value?'is-selected':''}" onclick="window.QB.nkSetModulePool('${value}')"><strong>${title}</strong><small>${copy}</small></button>`).join('')}</div><div class="nk-module-count-block"><strong>Question count</strong><div class="nk-module-count-presets">${countButtons}<button class="${studyModuleDraft.countMode==='custom'?'is-selected':''}" onclick="window.QB.nkSetModuleCount('custom')">Custom</button></div>${studyModuleDraft.countMode==='custom'?`<label>Custom count<input id="nk-module-custom-count" type="number" inputmode="numeric" required step="1" min="1" max="500" aria-describedby="nk-module-availability" value="${requested}" oninput="window.QB.nkSetCustomModuleCount(this.value)"></label>`:''}<p id="nk-module-availability" role="status" class="${available?'':'is-error'}">${esc(warning)}</p></div>`;
  }

  function nkModuleBuilderReview(){
    const available=nkQuestionsForModuleDraft().length,requested=Math.max(1,Number(studyModuleDraft.questionCount||20)),actual=Math.min(requested,available),autoName=nkStudyModuleAutoName();
    return `<label class="nk-module-name"><span>Module name</span><input maxlength="80" value="${esc(studyModuleDraft.name||autoName)}" placeholder="${esc(autoName)}" oninput="window.QB.nkSetModuleName(this.value)"></label><div class="nk-module-review-card"><div><small>Study scope</small><strong>${esc(nkModuleScopeLabels(studyModuleDraft).join(' + '))}</strong><p>${fmtNum(studyModuleDraft.topicIds.length)} topic${studyModuleDraft.topicIds.length===1?'':'s'} selected</p></div><div><small>Question pool</small><strong>${esc(nkStudyModulePoolLabel(studyModuleDraft.questionPoolType))}</strong><p>${fmtNum(actual)} question${Number(actual)===1?'':'s'}</p></div></div>${requested>available?`<div class="nk-module-warning">Only ${fmtNum(available)} eligible questions are available. You can create this module with ${Number(actual)===1?'the 1 question':`all ${fmtNum(actual)} questions`}.</div>`:''}`;
  }

  function studyModuleBuilderPage(){
    if(!studyModuleDraft)studyModuleDraft=nkNewStudyModuleDraft();
    const step=studyModuleDraft.step||1,titles=['Choose question banks','Choose topics','Build question pool','Name and create'];
    const content=step===1?nkModuleBuilderSubjects():step===2?nkModuleBuilderTopics():step===3?nkModuleBuilderPool():nkModuleBuilderReview();
    const available=nkQuestionsForModuleDraft().length,canCreate=available>0&&studyModuleDraft.topicIds.length>0;
    const description=step===2?'Search or scroll, then tap the topics you want in this module.':'Build a focused set that stays stable while you work through it.';
    const actions=step===2?`<div class="nk-module-builder-actions nk-module-topic-actions"><span id="nk-module-footer-count">${studyModuleDraft.topicIds.length} topic${studyModuleDraft.topicIds.length===1?'':'s'} selected</span><button id="nk-module-topics-continue" class="is-primary" ${studyModuleDraft.topicIds.length?'':'disabled'} onclick="window.QB.nkModuleBuilderStep(3)">Continue to questions</button></div>`:step<4?`<div class="nk-module-builder-actions"><button class="is-primary" onclick="window.QB.nkModuleBuilderStep(${step+1})">Continue</button></div>`:`<div class="nk-module-builder-actions"><div class="nk-module-final-actions"><button ${canCreate?'':'disabled'} onclick="window.QB.nkCreateStudyModule(false)">Save for later</button><button class="is-primary" ${canCreate?'':'disabled'} onclick="window.QB.nkCreateStudyModule(true)">Start now</button></div></div>`;
    return shell(`<div class="nk-app-v114 nk-module-builder ${step===2?'is-topics':''}"><button class="nk-back-link" onclick="${step===1?"window.QB.nav('dashboard')":`window.QB.nkModuleBuilderStep(${step-1})`}">${navIcon('back',18)} ${step===1?'Home':'Back'}</button>${nkAppPageHead(`CUSTOM STUDY · STEP ${step} OF 4`,titles[step-1],description)}<div class="nk-module-stepper">${[1,2,3,4].map(n=>`<span class="${n===step?'is-current':n<step?'is-done':''}"${n===step?' aria-current="step"':` tabindex="0" aria-label="Go to ${['Banks','Topics','Questions','Finish'][n-1]}" onclick="window.QB.nkModuleBuilderStep(${n})" onkeydown="if(event.key==='Enter'||event.key===' '){event.preventDefault();this.click()}"`}><i>${n<step?navIcon('check',12):n}</i><b>${['Banks','Topics','Questions','Finish'][n-1]}</b></span>`).join('')}</div><section class="nk-module-builder-card">${content}</section>${actions}</div>`,'dashboard');
  }

  function nkCreateStudyModule(startNow){
    if(!studyModuleDraft)return;const available=nkQuestionsForModuleDraft().length;if(!available){showToast('No eligible questions are available. Change your filters.','bad');return;}
    const now=Date.now(),id=`module_${now}_${Math.random().toString(16).slice(2)}`,questionIds=nkSelectModuleQuestionIds(studyModuleDraft,id);
    if(!questionIds.length){showToast('No eligible questions are available. Change your filters.','bad');return;}
    const module=nkNormalizeStudyModule({id,name:(studyModuleDraft.name||nkStudyModuleAutoName()).trim(),subjectIds:[...studyModuleDraft.subjectIds],scopeIds:[...studyModuleDraft.scopeIds],topicIds:[...studyModuleDraft.topicIds],questionPoolType:studyModuleDraft.questionPoolType,collectionFilter:studyModuleDraft.collectionFilter,questionIds,totalQuestions:questionIds.length,completedQuestionIds:[],currentPosition:0,answers:{},submitted:{},questionTimes:{},createdAt:now,lastOpenedAt:now,completedAt:null,isCompleted:false,resultTestId:null,syncEpoch:`epoch_${now}`,updatedAt:now});
    state.studyModules=[...nkStudyModuleList(),module].slice(-100);studyModuleDraft=null;saveState();
    if(startNow)startStudyModule(module.id);else{showToast('Study module saved.','good');navigate('dashboard');}
  }

  function startStudyModule(id){
    const module=nkFindStudyModule(id);if(!module)return;
    if(module.isCompleted){
      if(module.resultTestId&&(state.tests||[]).some(t=>String(t.id)===String(module.resultTestId))){navigate('result',module.resultTestId);return;}
      showToast('This module’s saved result is no longer available. Use Restart to take it again.');
      return false;
    }
    const ids=nkModuleValidQuestionIds(module);
    if(!ids.length){showToast('The questions in this module are no longer available.','bad');return;}
    const live=state.activeSession;
    if(live?.mode==='exam'){
      if(nkTimedSessionExpired(live)){
        if(live.timerMode==='per-question')nkExpireTopicQuestion();else submitExam(true);
        return false;
      }
      nkOfferTimedSessionDecision({studyModuleId:String(id)});
      return false;
    }
    const submitted={...(module.submitted||{})},firstRemaining=ids.findIndex(qid=>!submitted[qid]);
    const index=firstRemaining>=0?firstRemaining:Math.min(Math.max(0,module.currentPosition||0),ids.length-1),now=Date.now();
    const firstQuestion=BY_ID[ids[index]];
    if(firstQuestion&&typeof applySubject==='function')applySubject(firstQuestion.subject,firstQuestion.bank||'PrepLadder');
    state.activeSession={id:`s_${now}_${Math.random().toString(16).slice(2)}`,mode:'practice',title:module.name,questionIds:ids,index,answers:{...(module.answers||{})},submitted,startedAt:now,lastTick:now,elapsedMs:0,questionEnteredAt:now,questionTimes:{...(module.questionTimes||{})},context:'study-module',studyModuleId:module.id};
    module.lastOpenedAt=now;if(!state.studyStartedAt)state.studyStartedAt=now;saveState();navigate('practice');
  }

  function exitStudyModule(){
    const s=state.activeSession;if(!s?.studyModuleId)return;nkSyncModuleFromSession();state.activeSession=null;saveState();navigate('dashboard');showToast('Module progress saved.','good');
  }

  function nkCompleteStudyModule(moduleId,test){
    const module=nkFindStudyModule(moduleId);if(!module)return;
    nkSyncModuleFromSession();module.isCompleted=true;module.completedAt=Date.now();module.lastOpenedAt=Date.now();module.resultTestId=String(test.id);module.currentPosition=Math.max(0,module.questionIds.length-1);
    test.studyModuleId=module.id;test.kind='practice';
  }

  function finishStudyModuleEarly(){
    const s=state.activeSession;if(!s?.studyModuleId)return;
    const remaining=s.questionIds.filter(id=>!s.submitted?.[id]).length;
    if(remaining&&!confirm(`Finish this module with ${remaining} unanswered question${remaining===1?'':'s'}?`))return;
    closeSessionReview();
    // Same skip rule as every session: only questions passed over before the last answered one enter FSRS.
    if(typeof nkMarkSkippedFromSession==='function')nkMarkSkippedFromSession(s);
    finishPracticeSession();
  }

  function restartStudyModule(id){
    const module=nkFindStudyModule(id);if(!module)return false;
    const ids=nkModuleValidQuestionIds(module);
    if(!ids.length){showToast('The questions in this module are no longer available.','bad');return false;}
    const live=state.activeSession;
    if(live?.mode==='exam'){
      if(nkTimedSessionExpired(live)){
        if(live.timerMode==='per-question')nkExpireTopicQuestion();else submitExam(true);
        return false;
      }
      showToast('Finish or leave your current timed test before restarting a module.','bad');
      return false;
    }
    if(!confirm(`Restart ${module.name}? Its saved question set will stay the same, but module progress will reset.`))return false;
    if(state.activeSession&&String(state.activeSession.studyModuleId)===String(module.id))state.activeSession=null;
    module.syncEpoch=`epoch_${Date.now()}_${Math.random().toString(36).slice(2)}`;module.updatedAt=Date.now();module.completedQuestionIds=[];module.currentPosition=0;module.answers={};module.submitted={};module.questionTimes={};module.completedAt=null;module.isCompleted=false;module.resultTestId=null;module.lastOpenedAt=Date.now();saveState();return startStudyModule(module.id);
  }

  function renameStudyModule(id){
    const module=nkFindStudyModule(id);if(!module)return;const name=prompt('Rename study module',module.name);if(name===null)return;const clean=String(name).trim().slice(0,80);if(!clean){showToast('Module name cannot be empty.','bad');return;}module.name=clean;module.lastOpenedAt=Date.now();saveState();render();
  }

  function deleteStudyModule(id){
    const module=nkFindStudyModule(id);if(!module)return;if(!confirm(`Delete ${module.name}? Your question attempt history will remain.`))return;
    state.studyModules=nkStudyModuleList().filter(item=>String(item.id)!==String(id));if(state.activeSession?.studyModuleId===id)state.activeSession=null;saveState();render();showToast('Study module deleted.');
  }

  function nkPriorityStudyModule(){
    return nkStudyModuleList().filter(module=>!module.isCompleted&&nkModuleProgress(module).remaining>0).sort((a,b)=>Number(b.lastOpenedAt||b.createdAt||0)-Number(a.lastOpenedAt||a.createdAt||0))[0]||null;
  }

  function nkStudyModuleCard(module,focused=false){
    const progress=nkModuleProgress(module),pct=progress.total?Math.round(progress.completed/progress.total*100):0;
    const hasResult=Boolean(module.resultTestId&&(state.tests||[]).some(t=>String(t.id)===String(module.resultTestId)));
    const statusText=module.isCompleted?(progress.remaining?`${progress.remaining} omitted`:'Completed'):`${progress.remaining} question${progress.remaining===1?'':'s'} left`;
    const idArg=esc(JSON.stringify(String(module.id)));
    const action=focused?'':module.isCompleted&&!hasResult?`<button class="nk-study-set-action" onclick="window.QB.restartStudyModule(${idArg})">Restart module ${navIcon('chevron',16)}</button>`:`<button class="nk-study-set-action" onclick="window.QB.startStudyModule(${idArg})">${module.isCompleted?'View results':'Continue'} ${navIcon('chevron',16)}</button>`;
    return `<article class="nk-study-set-card"><div class="nk-study-set-main"><span class="nk-study-set-icon">${navIcon('book',19)}</span><div><strong>${esc(module.name)}</strong><small>${esc(nkStudyModuleTopicSummary(module))}</small><em>${esc(nkStudyModulePoolLabel(module.questionPoolType))}${module.collectionFilter==='pyq'?' · PYQs':''}</em></div><details><summary aria-label="Manage ${esc(module.name)}">${navIcon('more',18)}</summary><div><button onclick="window.QB.renameStudyModule(${idArg})">Rename</button><button onclick="window.QB.restartStudyModule(${idArg})">Restart</button><button class="is-danger" onclick="window.QB.deleteStudyModule(${idArg})">Delete</button></div></details></div><div class="nk-study-set-progress"><span><b>${progress.completed} / ${progress.total}</b> completed</span><span>${statusText}</span></div><span class="nk-line-progress"><i style="width:${pct}%"></i></span>${progress.missing?`<p>${progress.missing} unavailable question${progress.missing===1?' was':'s were'} skipped.</p>`:''}${action}</article>`;
  }

  function nkStudySetsSection(focusModuleId=''){
    const modules=nkStudyModuleList().slice().sort((a,b)=>Number(b.lastOpenedAt||b.createdAt||0)-Number(a.lastOpenedAt||a.createdAt||0));
    const create=modules.length?`<button class="nk-text-link" onclick="window.QB.openStudyModuleBuilder()">Create module ${navIcon('chevron',15)}</button>`:'';
    return `<section class="nk-section nk-study-sets"><div class="nk-section-head"><div><div class="nk-kicker">Intentional study</div><h2>My study sets</h2></div>${create}</div>${modules.length?`<div class="nk-study-set-list">${modules.slice(0,4).map(module=>nkStudyModuleCard(module,String(module.id)===String(focusModuleId))).join('')}</div>`:`<div class="nk-study-set-empty"><span>${navIcon('book',22)}</span><div><strong>Build your first focused module</strong><p>Choose banks, topics, PYQs, mistakes, or unseen questions.</p></div><button onclick="window.QB.openStudyModuleBuilder()">Create module</button></div>`}</section>`;
  }

  function nkStudyModuleSessionContext(s){
    const module=nkFindStudyModule(s.studyModuleId),progress=module?nkModuleProgress(module):{remaining:0};
    return `<div class="nk-module-session-context"><span>${navIcon('book',18)}</span><div><small>STUDY MODULE</small><strong>${esc(module?.name||s.title)}</strong></div><em>${s.index+1} of ${s.questionIds.length}</em></div>`;
  }

  function nkModuleResultExtras(test,module){
    const rows=new Map();
    (test.questionIds||[]).forEach(id=>{const q=BY_ID[id];if(!q)return;const key=`${q.subject||'Biochemistry'}::${q.chapterId}`,row=rows.get(key)||{title:q.chapter,total:0,correct:0};row.total++;if(test.answers?.[id]&&Number(test.answers[id])===Number(q.correctOption))row.correct++;rows.set(key,row);});
    return `<section class="nk-section nk-module-result"><div class="nk-section-head"><div><div class="nk-kicker">Study module complete</div><h2>${esc(module.name)}</h2></div></div><div class="nk-module-result-actions"><button onclick="window.__QB_OPEN_REVIEW(${esc(JSON.stringify(String(test.id)))})">Review Solutions</button><button onclick="window.QB.restartStudyModule(${esc(JSON.stringify(String(module.id)))})">Restart module</button><button onclick="window.QB.nav('dashboard')">Return Home</button></div><div class="nk-performance-list">${[...rows.values()].map(row=>`<div class="nk-module-topic-result"><span><strong>${esc(row.title)}</strong><small>${row.correct} of ${row.total} correct</small></span><b>${fmtPct(row.total?row.correct/row.total*100:0)}</b></div>`).join('')}</div></section>`;
  }
/* NK_CUSTOM_STUDY_MODULES_V1_END */
