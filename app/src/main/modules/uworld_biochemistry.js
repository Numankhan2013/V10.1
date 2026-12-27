  /* NK_UWORLD_BIOCHEMISTRY_V1_START */
  // Questions that can be shown: the counts match the builder and sessions, and 100% is reachable.
  const nkUworldAvailableCache=new WeakMap();
  function nkUworldAvailable(r){
    if(!r||!Array.isArray(r.questions))return [];
    const hit=nkUworldAvailableCache.get(r);
    if(hit&&hit.source===r.questions&&hit.len===r.questions.length)return hit.items.slice();
    const items=r.questions.filter(nkUworldEligible);
    nkUworldAvailableCache.set(r,{source:r.questions,len:r.questions.length,items});
    return items.slice();
  }
  function nkUworldLibraryCards(){
    return NK_UWORLD_COLLECTIONS.map(r=>{
    const available=nkUworldAvailable(r),answered=available.filter(q=>qAttempts(q.id).length).length;
    const ready=available.length,pct=ready?Math.round(answered/ready*100):0;
    return `<button class="nk-v3-subject-card nk-uworld-collection" onclick="window.QB.openBank(${esc(JSON.stringify(String(r.subject)))},'UWorld')"><span class="nk-v3-subject-icon">${nkSubjectGraphic(r.subject,24)}</span><span class="nk-v3-subject-copy"><strong>${esc(r.collection)}</strong><small>${fmtNum(r.topics.length)} ${r.topics.length===1?'block':'blocks'} · ${fmtNum(ready)} questions</small><span class="nk-v3-subject-progress"><i style="width:${pct}%"></i></span></span><b>${pct}%</b>${navIcon('chevron',18)}</button>`;
    }).join('');
  }
  function nkUworldHomeSection(){
    const collections=NK_UWORLD_COLLECTIONS.length,questions=NK_UWORLD_COLLECTIONS.reduce((total,r)=>total+nkUworldAvailable(r).length,0);
    return `<section class="nk-v3-section nk-home-uworld" aria-label="My UWorld"><button class="nk-v3-subject-card nk-uworld-entry" aria-label="Open My UWorld" onclick="window.QB.nav('uworld')"><span class="nk-v3-subject-icon" aria-hidden="true">${navIcon('book',24)}</span><span class="nk-v3-subject-copy"><strong>My UWorld</strong><small>${fmtNum(collections)} ${collections===1?'collection':'collections'} · ${fmtNum(questions)} questions</small></span><span class="nk-uworld-entry-action" aria-hidden="true">Open</span>${navIcon('chevron',18)}</button></section>`;
  }
  function nkUworldLibraryPage(){return shell(`<main class="nk-app-v114 nk-uworld-library"><button class="nk-back-link" onclick="window.QB.nav('dashboard')">${navIcon('back',18)} Home</button><header class="nk-v3-page-hero"><h1>My UWorld</h1><p>Choose a collection, then open its original question blocks.</p></header><div class="nk-v3-subject-list">${nkUworldLibraryCards()}</div></main>`,'dashboard');}
  const nkUworldOriginalDashboard=dashboard;
  dashboard=function(){return nkUworldOriginalDashboard().replace('<section class="nk-home-progress">',nkUworldHomeSection()+'<section class="nk-home-progress">');};
  const nkUworldOriginalLibrary=nkStudyLibraryPage;
  nkStudyLibraryPage=function(){return nkUworldOriginalLibrary().replace('</main>',nkUworldHomeSection()+'</main>');};
  const nkUworldOriginalBankPage=bankPage;
  bankPage=function(name){return NK_UWORLD_COLLECTIONS.some(r=>r.subject===name)?nkUworldLibraryPage():nkUworldOriginalBankPage.apply(this,arguments);};
  const nkUworldOriginalTopicSection=nkTopicSection;
  nkTopicSection=function(chapter){return activeBank==='UWorld'?'Blocks':nkUworldOriginalTopicSection.apply(this,arguments);};
  const nkUworldOriginalTopics=topics;
  topics=function(){
    const out=nkUworldOriginalTopics.apply(this,arguments);if(activeBank!=='UWorld')return out;
    const collectionName=nkBankRecord(activeSubject,'UWorld')?.collection||activeSubject;
    return out.replace(/<svg class="nk-topic-path"[\s\S]*?<\/svg>/g,'')
      .replaceAll('<span class="nk-topic-copy">','<span class="nk-uworld-topic-icon" aria-hidden="true">'+nkSubjectGraphic(activeSubject,24)+'</span><span class="nk-topic-copy">')
      .replace(/<div class="nk-subject-switch"[^>]*>[\s\S]*?<\/div>/,'')
      .replace(/aria-label="Back to question banks" onclick="[^"]*"/,'aria-label="Back to My UWorld" onclick="window.QB.nav(\'uworld\')"')
      .replace('<span class="nk-journey-title">'+esc(activeSubject)+'</span>','<span class="nk-journey-title">'+esc(collectionName)+'</span>')
      .replace('<h1>'+esc(activeSubject)+'<small>','<h1>'+esc(collectionName)+'<small>')
      .replace('<h2>Topics</h2>','<h2>Blocks</h2>').replace('Choose a chapter and move directly into focused recall.','Choose a source block and move directly into focused recall.')
      .replace(/> topics</g,'> blocks<').replace(/<b>1<\/b> blocks/g,'<b>1</b> block').replaceAll(activeSubject+' · UWorld',activeSubject).replace('Topic index','Block index').replace('Search chapters or questions','Search blocks or questions');
  };
  const nkUworldOriginalChapterPage=chapterPage;
  chapterPage=function(){
    const out=nkUworldOriginalChapterPage.apply(this,arguments);
    return activeBank==='UWorld'?out.replace(/(class="nk-back-link"[^>]*>[\s\S]*?) Topics(<\/button>)/,'$1 Blocks$2'):out;
  };
  function nkUworldLegacyScope(draft){
    if(!draft)return draft;
    const translate=key=>{try{const parts=JSON.parse(key);if(NK_UWORLD_BIOCHEMISTRY_BANK&&parts[0]==='Biochemistry'&&parts[1]==='UWorld'){parts[0]=NK_UWORLD_BIOCHEMISTRY_BANK.subject;return JSON.stringify(parts);}}catch(_error){}return key;};
    return {...draft,scopeIds:draft.scopeIds?.map(translate),topicIds:draft.topicIds?.map(translate)};
  }
  const nkUworldOriginalModuleRecords=nkModuleSelectedRecords;
  nkModuleSelectedRecords=function(draft){return nkUworldOriginalModuleRecords(nkUworldLegacyScope(draft));};
  // Presentation adapter only. The incumbent engine owns answer commits and FSRS.
  function nkUworldAssetUrl(asset){const s=String(asset||'');return /^https:\/\//.test(s)?s:(location.hostname==='qbank.local'?'/app/':'./')+s.replace(/^\/+/,'');}
  function nkUworldFigureMarkup(node,q,option=false){
    const essential=Boolean(option||node.role==='question'),caption=node.caption||(option?'Answer option figure':essential?'Question figure':'Explanation figure');
    // The crop's own shape holds its place while the picture loads, so nothing below it moves.
    const box=Array.isArray(node.bbox)?node.bbox.map(Number):[],shape=box.length===4&&box[2]>box[0]&&box[3]>box[1]?` style="aspect-ratio:${Math.round(box[2]-box[0])}/${Math.round(box[3]-box[1])}"`:'';
    const img=`<img src="${esc(nkUworldAssetUrl(node.asset))}" alt="${esc(caption)}" loading="eager" decoding="async"${shape} data-uworld-asset="${esc(node.asset)}" data-uworld-essential="${essential?'true':'false'}" data-uworld-qid="${esc(q.id)}" onerror="this.setAttribute('data-uworld-failed','true')"><span class="nk-uworld-figure-missing">Figure unavailable</span>`;
    if(option)return `<span class="nk-uworld-option-figure">${img}</span>`;
    if(node.rest)return `<figure class="nk-uworld-figure is-joined">${[{...node,rest:null},node.rest].map(part=>nkUworldFigureMarkup(part,q).replace(/^<figure[^>]*>|<\/figure>$/g,'').replace(' Enlarge</span>',' Tap either part to enlarge</span>')).join('')}</figure>`;
    return `<figure class="nk-uworld-figure${essential?' is-question':''}"><button type="button" aria-label="Enlarge ${esc(caption)}" onclick="window.QB.uworldFigure(${esc(JSON.stringify(String(node.asset)))})">${img}<span>${navIcon('search',16)} Enlarge</span></button>${node.caption||node.source_note?`<figcaption>${nkScientificMarkup(node.caption||'')}${node.source_note?`<span class="nk-uworld-source-note">${nkScientificMarkup(node.source_note)}</span>`:''}</figcaption>`:''}</figure>`;
  }
  function nkUworldFigure(asset){
    let known=null;
    NK_UWORLD_COLLECTIONS.some(r=>(r.questions||[]).some(q=>known=[...(q.uworldDocument?.question_blocks||[]),...(q.uworldDocument?.explanation||[]),...(q.options||[]).map(o=>o.figure)].find(n=>n?.asset===asset)));
    if(known)window.NKSourceVisualViewer?.({type:'asset',source:asset},known.caption||(known.role==='explanation'?'Explanation figure':'Question figure'));
  }
  function nkUworldOptionMarkup(q,o){const text=String(o.text).trim()===o.letter?'Label '+o.letter:o.text;return nkScientificMarkup(text)+(o.figure?nkUworldFigureMarkup(o.figure,q,true):'');}
  function nkUworldCleanProse(raw){
    return String(raw||'')
      .replace(/^\s*(?:[CQO©0]\s*UWorld|©\s*UWorld)\b[:\s-]*/i,'')
      .replace(/(?:(?<=\s)|^)(?!UWorld(?!,\s+LLC)(?=\s|$|[.,;:]))(?:<[0e]|[CQO©0c])?\s*U(?:SMLE)?W(?:or[il]d|on[1i.]?d|ontd|0<1d|end|ord)(?:,\s+LLC)?,?(?=\s|$|[.,;:])/gi,'')
      .replace(/  +/g,' ')
      .trim();
  }
  function nkUworldLineMarkup(text){
    const parts=String(text||'').split(/\n+/);
    return parts.map(p=>nkScientificMarkup(p.trim())).filter(Boolean).join('<br>');
  }
  // "Intro: • item • item" becomes a list, even for one item; "◦" marks an item under the one before it.
  function nkUworldList(text){
    const item=raw=>{
      const m=raw.match(/^([A-Za-z0-9][^:]{1,42}:)\s+([\s\S]+)$/);
      return m?`<strong>${nkScientificMarkup(m[1])}</strong> ${nkUworldLineMarkup(m[2])}`:nkUworldLineMarkup(raw);
    };
    const split=(raw,mark)=>raw.split(mark).map(part=>part.trim()).filter(Boolean);
    const items=split(text,/(?:^|\s+)•\s+/).map(raw=>{
      const own=/^◦\s/.test(raw)?'':raw.split(/\s◦\s/)[0].trim(),under=split(raw.slice(own.length),/(?:^|\s+)◦\s+/);
      const nested=under.length?`<ul>${under.map(sub=>`<li>${item(sub)}</li>`).join('')}</ul>`:'';
      return `<li>${own?item(own):''}${nested}</li>`;
    });
    return `<ul class="nk-uworld-list">${items.join('')}</ul>`;
  }
  function nkUworldParagraph(text){
    // A blank line ends a list: what follows is prose again.
    return nkUworldCleanProse(text).split(/\n{2,}/).map(section=>section.trim()).filter(Boolean).map(section=>{
      const at=section.search(/(?:^|\s)[•◦]\s/),lead=at<0?section:section.slice(0,at).trim(),list=at<0?'':nkUworldList(section.slice(at).trim());
      if(!lead)return list;
      const label=lead.match(/^(\(Choices?[^)]*\)|[1-9]\.\s+[A-Z][a-z]+:)(\s*)([\s\S]*)$/);
      return (label?`<p><strong>${nkScientificMarkup(label[1])}</strong> ${nkUworldLineMarkup(label[3])}</p>`:`<p>${nkUworldLineMarkup(lead)}</p>`)+list;
    }).join('');
  }
  // A plain result list prints like the source: no grid, no header, group names above their rows.
  const NK_UWORLD_LABS=/^(?:Group\|)?(?:Test|Urinalysis|Measurement|Measure|Finding|Ion|Location|Arterial blood gas)\|(?:Result|Value|Equilibrium potential|Conduction velocity)(?:\|(?:Normal|Reference) range)?$/;
  function nkUworldLabs(node){
    const cols=node.columns,grouped=cols[0]==='Group',names=grouped?cols.slice(1):cols,ranged=/range$/.test(names[names.length-1]);
    let group=names[0]==='Urinalysis'?'Urinalysis':'';
    const head=g=>`<tr class="nk-uworld-labs-group"><th scope="rowgroup" colspan="${names.length}">${nkScientificMarkup(g)}</th></tr>`;
    const rows=node.rows.map(row=>{
      const cells=grouped?row.slice(1):row,g=grouped?row[0]:'',top=g&&g!==group?head(g):'';if(grouped)group=g;
      return `${top}<tr${group?' class="is-grouped"':''}>${cells.map((c,i)=>i?`<td>${nkScientificMarkup(ranged&&i===cells.length-1&&c?`(normal: ${c})`:c)}</td>`:`<th scope="row">${nkScientificMarkup(c)}</th>`).join('')}</tr>`;
    }).join('');
    return `<figure class="nk-uworld-table nk-uworld-labs"><div class="nk-uworld-table-scroll" role="region" aria-label="${esc(node.caption||'Results')}" tabindex="0"><table><tbody>${!grouped&&group?head(group):''}${rows}</tbody></table></div></figure>`;
  }
  function nkUworldTable(node){
    if(NK_UWORLD_LABS.test(node.columns.join('|')))return nkUworldLabs(node);
    return `<figure class="nk-uworld-table">${node.caption?`<figcaption>${nkScientificMarkup(node.caption)}</figcaption>`:''}<div class="nk-uworld-table-scroll" role="region" aria-label="${esc(node.caption||'Source table')}" tabindex="0"><table><thead><tr>${node.columns.map(c=>`<th scope="col">${nkScientificMarkup(c)}</th>`).join('')}</tr></thead><tbody>${node.rows.map(row=>`<tr>${row.map((cell,i)=>i?`<td>${nkScientificMarkup(cell)}</td>`:`<th scope="row">${nkScientificMarkup(cell)}</th>`).join('')}</tr>`).join('')}</tbody></table></div></figure>`;
  }
  // A table longer than the source screen was captured in two halves; they read as one figure.
  function nkUworldJoinHalves(blocks){
    const out=[];
    blocks.forEach(n=>{
      const a=out[out.length-1],near=i=>Math.abs(a.bbox[i]-n.bbox[i])<=3;
      if(a?.type==='figure'&&n?.type==='figure'&&!a.rest&&!a.caption&&a.bbox?.[3]>=636&&n.bbox&&near(0)&&near(2)&&n.page>a.page&&n.page-a.page<=2)out[out.length-1]={...a,rest:n};
      else out.push(n);
    });
    return out;
  }
  function nkUworldNodes(nodes,q,opts){
    let discussion=false,heading=false;
    const out=[];
    // Expand paragraphs that contain a sentence-ending "(Choice X) Body" heading
    // glued onto the end of a preceding sentence (without splitting inline citations).
    const splitChoice=new RegExp('([.!?])\\s*(?=\\(Choices?\\s+[A-L0O](?:,?\\s+[A-L0O]|,?\\s+(?:and|or)\\s+[A-L0O]|\\s*-\\s*[A-L0O]){0,8}\\s*\\)\\s+[A-Z])','g');
    let blocks=[];
    for(const n of (nodes||[])){
      if(n?.type==='paragraph'&&typeof n.text==='string'&&splitChoice.test(n.text)){
        splitChoice.lastIndex=0;
        const marked=n.text.replace(splitChoice,'$1\n__NK_CHOICE_SPLIT__');
        marked.split('\n__NK_CHOICE_SPLIT__').forEach(part=>{
          const trimmed=part.trim();
          if(trimmed)blocks.push({...n,text:trimmed});
        });
      }else{
        blocks.push(n);
      }
      splitChoice.lastIndex=0;
    }
    blocks=nkUworldJoinHalves(blocks);
    // As in real UWorld, the reasoning comes first, then its figures and tables, then the other choices.
    // Collections that store uncaptioned figures ahead of the first sentence, or any after the choices, are put in that order.
    let trailingFigs=[];
    if(opts?.proseFirst&&blocks.length>=2){
      const visual=n=>n?.type==='figure'||n?.type==='table',isChoice=n=>n?.type==='paragraph'&&/^\(Choices?\s+/i.test(n.text);
      const first=blocks.findIndex(isChoice),late=[];
      if(first>=0){
        const kept=[];
        blocks.forEach((n,i)=>{
          // A table's abbreviation key travels with it.
          if(i>first&&(visual(n)||(late.length&&late[late.length-1]===blocks[i-1]&&n?.type==='paragraph'&&/^\W{0,2}[^\s=]{1,12}(?: [^\s=]{1,12})? = /.test(n.text))))late.push(n);
          else kept.push(n);
        });
        blocks=kept;
      }
      let leadCount=0;
      while(leadCount<blocks.length&&blocks[leadCount]?.type==='figure'&&!String(blocks[leadCount]?.caption||'').trim())leadCount++;
      const rest=blocks.slice(leadCount);
      if(leadCount>0&&!rest.some(n=>n?.type==='figure')&&rest.some(n=>n?.type==='paragraph'&&!isChoice(n))){
        trailingFigs=blocks.slice(0,leadCount);
        blocks=rest;
      }
      trailingFigs=trailingFigs.concat(late);
    }
    const emitTrailing=()=>{
      if(!trailingFigs.length)return;
      const visuals=trailingFigs.filter(n=>n.type!=='paragraph').length;
      out.push(`<section class="nk-uworld-exhibits">${visuals>1?`<h3>Exhibits &amp; summary tables (${visuals})</h3>`:''}${trailingFigs.map(n=>n.type==='table'?nkUworldTable(n):n.type==='figure'?nkUworldFigureMarkup(n,q):nkUworldParagraph(n.text)).join('')}</section>`);
      trailingFigs=[];
    };
    for(let index=0;index<blocks.length;index++){
      let node=blocks[index];
      // Some reviewed source paragraphs separate a choice label (with optional trailing ".") from its body.
      if(node.type==='paragraph'&&/^\(Choices?\s+[^)]*\)[.:]?\s*$/i.test(node.text)){
        const next=blocks[index+1];
        if(next?.type==='paragraph'&&!/^\(Choices?\s+/i.test(next.text)){
          const cleanLabel=node.text.replace(/[.:]+\s*$/,'').trim();
          node={...node,text:cleanLabel+' '+next.text};
          index++;
        }else if(next?.type==='paragraph'&&/^\(Choices?\s+/i.test(next.text)){
          // Drop orphan label-only choice markers with no body text (e.g., UWORLD_15560).
          continue;
        }
      }
      const choice=node.type==='paragraph'&&String(node.text).match(/^\(Choices?\s+([^)]*)\)\s*([\s\S]*)$/i);
      if(choice){
        if(!discussion){
          emitTrailing();
          out.push(`<section class="nk-uworld-choices">${heading?'':'<h3>Understanding the other choices</h3>'}`);
          discussion=true;heading=true;
        }
        out.push(`<article class="nk-uworld-choice-discussion"><h4>${nkScientificMarkup('Choice'+(/^(?:[A-L])$/.test(choice[1])?'':'s')+' '+choice[1])}</h4>${nkUworldParagraph(choice[2])}</article>`);
      }else{
        if(discussion){out.push('</section>');discussion=false;}
        out.push(node.type==='table'?nkUworldTable(node):node.type==='figure'?nkUworldFigureMarkup(node,q):nkUworldParagraph(node.text));
      }
    }
    if(discussion)out.push('</section>');
    emitTrailing();
    // Items the source kept as separate paragraphs still read as one list.
    return out.join('').replaceAll('</ul><ul class="nk-uworld-list">','');
  }
  function nkUworldOptionPercentage(q,o,revealed=true){
    const values=q.uworldDocument?(q.uworldDocument.statistics?.selection_percent||{}):Object.fromEntries((q.uworldSource?.options||[]).map(item=>[item.label,item.selection_percent]));
    if(!values||!Object.values(values).some(value=>value!=null))return '';
    // Reserve the same quiet column before/after answering; text never rewraps
    // just because source percentages become visible.
    if(!revealed)return '<span class="nk-uworld-percent-space" aria-hidden="true"></span>';
    const value=values[o.letter];
    return value==null?'<span class="nk-uworld-percent-space" aria-hidden="true"></span>':`<span class="nk-uworld-option-percent" aria-label="${esc(value)} percent of learners chose option ${esc(o.letter)}">${esc(value)}%</span>`;
  }
  // Some source records kept the option pick-rates but lost the "answered correctly" line;
  // the correct option's pick-rate is the same figure (they agree on 99.7% of records).
  // Records UWorld marks "Collecting Statistics" have neither.
  function nkUworldCorrectPercent(q){
    const stats=q.uworldDocument?q.uworldDocument.statistics:null;
    const selection=stats?stats.selection_percent:Object.fromEntries((q.uworldSource?.options||[]).map(item=>[item.label,item.selection_percent]));
    const correct=(q.options||[])[(q.correctOption||0)-1]?.letter;
    return (stats||q.uworldSource?.statistics)?.answered_correctly_percent??(correct?selection?.[correct]:null)??null;
  }
  function nkUworldStatistics(q){
    const stats=q.uworldDocument?q.uworldDocument.statistics:null;
    const selection=stats?stats.selection_percent:Object.fromEntries((q.uworldSource?.options||[]).map(item=>[item.label,item.selection_percent]));
    const correct=(q.options||[])[(q.correctOption||0)-1]?.letter,value=nkUworldCorrectPercent(q);
    if(value==null)return '';
    const rarity=typeof nkQuestionRarity==='function'?nkQuestionRarity({source:'UWorld',percent:value,selection:selection||{},correct,optionCount:(q.options||[]).length}):null;
    const attrs=rarity?` data-nk-tier="${rarity.tier}"${rarity.trap?' data-nk-trap="1"':''}`:'';
    return `<p class="nk-uworld-cohort"${attrs}><strong>${esc(value)}% answered correctly</strong><span>Reported in the UWorld source</span></p>`;
  }
  function nkUworldReading(q){
    const doc=q.uworldDocument;
    if(!doc)return '<div class="nk-uworld-reading"><p class="nk-uworld-source-note">The source explanation is not available yet.</p></div>';
    const objective=doc.educational_objective;
    return `<div class="nk-uworld-reading">${nkUworldNodes(doc.explanation,q,{proseFirst:true})}${doc.reconstructed?`<p class="nk-uworld-source-note">Partly reconstructed: ${nkScientificMarkup(doc.reconstructed)}</p>`:''}${objective?`<section class="nk-uworld-objective"><h3>Educational objective</h3><p>${nkScientificMarkup(objective)}</p></section>`:'<p class="nk-uworld-source-note">The educational objective is unavailable or clipped in the supplied source.</p>'}<details class="nk-uworld-original"><summary>Where this comes from</summary><p class="nk-uworld-source-note">Source PDF · pages ${esc(doc.reviewed_pages.join(', '))}</p>${doc.issues?.length?`<p class="nk-uworld-source-note">${nkScientificMarkup(doc.issues.join(' '))}</p>`:''}</details></div>`;
  }
  const nkUworldOriginalStem=nkQuestionStemMarkup;
  nkQuestionStemMarkup=function(q){
    if(q?.bank!=='UWorld')return nkUworldOriginalStem(q);
    const imageOptions=(q.options||[]).filter(o=>o.figure);
    const tools=imageOptions.length?`<details class="nk-uworld-option-tools"><summary>Enlarge option diagrams</summary><div>${imageOptions.map(o=>`<button type="button" aria-label="Enlarge option ${esc(o.letter)}" onclick="window.QB.uworldFigure(${esc(JSON.stringify(String(o.figure.asset)))})">${esc(o.letter)} ${navIcon('search',16)}</button>`).join('')}</div></details>`:'';
    const displayQuestion=q.uworldDocument?{...q,question:q.uworldDocument.question}:q;
    return `<div class="nk-uworld-stem">${nkUworldOriginalStem(displayQuestion)}${nkUworldNodes(q.uworldDocument?.question_blocks,q)}${tools}</div>`;
  };
  const nkUworldOriginalSupport=nkStudySupport;
  nkStudySupport=function(q,timeMs,unattempted=false,renderedSource=''){
    if(q?.bank!=='UWorld')return nkUworldOriginalSupport(q,timeMs,unattempted,renderedSource);
    const time=unattempted?'<span>Not answered in this test</span>':`<span>Answered in <strong>${esc(nkFormatQuestionTime(timeMs||0))}</strong></span>`;
    return `<div class="nk-study-support is-uworld"><div class="nk-answer-time">${navIcon('clock',19)}${time}</div>${nkUworldStatistics(q)}<section class="nk-source-section nk-uworld-explanation"><header><div>${navIcon('book',19)}<strong>Explanation</strong></div><span>UWorld 2024${q.uworldDocument?(q.uworldDocument.reconstructed?' · Partly reconstructed':''):' · Source pending'}</span></header>${nkUworldReading(q)}</section></div>`;
  };
  function nkUworldRequiredAssets(q){return [...(q?.uworldDocument?.question_blocks||[]).filter(n=>n.type==='figure'&&n.role==='question'),...(q?.options||[]).map(o=>o.figure).filter(Boolean)].map(n=>n.asset);}
  function nkUworldImgAsset(img){
    if(img?.dataset?.uworldAsset)return img.dataset.uworldAsset;
    const src=img?.getAttribute?.('src');
    return src?src.split('?')[0]:'';
  }
  function nkUworldMediaReady(q){
    const required=nkUworldRequiredAssets(q);if(!required.length)return true;
    const images=[...document.querySelectorAll('img[data-uworld-essential="true"]')].filter(img=>img.dataset.uworldQid===String(q.id));
    return required.every(asset=>images.some(img=>{
      const key=nkUworldImgAsset(img);
      return (key===asset||key.endsWith(asset))&&img.complete&&img.naturalWidth>0;
    }));
  }
  let nkUworldWaitingSince=0;
  function nkUworldRefreshMedia(){
    const q=typeof nkCurrentQuestion==='function'?nkCurrentQuestion():null;if(q?.bank!=='UWorld'||!nkUworldRequiredAssets(q).length)return;
    const ready=nkUworldMediaReady(q),s=state.activeSession,answered=Boolean(s?.submitted?.[q.id]),review=s?.mode==='review';
    document.querySelectorAll('.option-list button').forEach(button=>{
      if(!ready&&!answered&&!button.disabled){button.disabled=true;button.dataset.uworldWaiting='true';}
      else if(ready&&button.dataset.uworldWaiting){button.disabled=false;delete button.dataset.uworldWaiting;}
    });
    const stem=document.querySelector('.nk-uworld-stem');if(!stem)return;
    let status=stem.querySelector('.nk-uworld-media-status');
    if(ready){nkUworldWaitingSince=0;status?.remove();return;}
    const failed=[...document.querySelectorAll('img[data-uworld-essential="true"]')].some(img=>img.dataset.uworldQid===String(q.id)&&img.complete&&!img.naturalWidth);
    // A figure that arrives at once needs no notice; a line that flashes up and goes only moves the page.
    if(!failed&&!status){
      if(!nkUworldWaitingSince){nkUworldWaitingSince=Date.now();setTimeout(nkUworldRefreshMedia,700);}
      if(Date.now()-nkUworldWaitingSince<650)return;
    }
    if(!status){status=document.createElement('span');status.className='nk-uworld-media-status';status.setAttribute('role','status');stem.append(status);}
    const message=failed?`The source figure could not load. <button type="button" onclick="window.QB.uworldRetryFigures()">Retry figures</button>`:(review?'Loading the source figure…':'Loading the source figure needed to answer this question…');
    if(status.innerHTML!==message)status.innerHTML=message;
  }
  function nkUworldRetryFigures(){
    document.querySelectorAll('img[data-uworld-qid]').forEach(img=>{
      if(!img.naturalWidth){
        const raw=img.getAttribute?.('src');
        if(!raw)return;
        delete img.dataset.uworldFailed;
        img.src=raw.split('?')[0]+'?retry='+Date.now();
      }
    });
    nkUworldRefreshMedia();
  }
  const nkUworldOriginalValidOption=nkValidQuestionOption;
  nkValidQuestionOption=function(q,n){
    if(!nkUworldOriginalValidOption(q,n))return false;
    const s=state.activeSession,current=s?.questionIds?.[s.index];
    return q?.bank!=='UWorld'||String(current)!==String(q.id)||Boolean(s.submitted?.[q.id])||nkUworldMediaReady(q);
  };
  const nkUworldOriginalRender=render;
  render=function(){const out=nkUworldOriginalRender.apply(this,arguments);nkUworldRefreshMedia();return out;};
  if(typeof document!=='undefined')for(const event of ['load','error'])document.addEventListener(event,e=>{if(e.target?.matches?.('img[data-uworld-qid]')){if(event==='error')e.target.dataset.uworldFailed='true';else delete e.target.dataset.uworldFailed;nkUworldRefreshMedia();}},true);
  function nkUworldEligible(q){return q?.bank!=='UWorld'||nkQuestionPresentationFor(q).valid;}
  // Filter before sampling, so new tests/modules have accurate counts and full sets.
  const nkUworldOriginalChapterStats=chapterStats;
  chapterStats=function(cid){
    if(activeBank!=='UWorld')return nkUworldOriginalChapterStats.apply(this,arguments);
    const qs=chapterQuestions(cid).filter(nkUworldEligible);
    const attempts=qs.flatMap(q=>qAttempts(q.id)||[]).filter(a=>a&&!a.isUndo&&!a.isRatingRevision&&!a.learningRound&&typeof a.correct==='boolean');
    const correct=attempts.filter(a=>a.correct).length,incorrect=attempts.filter(a=>!a.correct).length;
    const latest=qs.map(q=>qAttempts(q.id).at(-1)).filter(Boolean),latestCorrect=latest.filter(a=>a.correct).length;
    return {total:qs.length,attempted:latest.length,correct,incorrect,latestAccuracy:latest.length?latestCorrect/latest.length*100:0,accuracy:correct+incorrect?correct/(correct+incorrect)*100:0};
  };
  if(typeof nkMemoByState==='function')chapterStats=nkMemoByState(chapterStats,cid=>`${typeof activeBank!=='undefined'?activeBank:''}|${activeSubject}|${cid}`,stats=>({...stats}));
  // Tests draw only answerable questions, so the builder's counts match the topic rows.
  nkCbtEligible=q=>nkUworldEligible(q)&&(typeof nkCountable!=='function'||nkCountable(q));
  const nkUworldModulePool=nkQuestionsForModuleDraft;
  nkQuestionsForModuleDraft=function(){return nkUworldModulePool(nkUworldLegacyScope(arguments[0]===undefined?studyModuleDraft:arguments[0])).filter(nkUworldEligible);};
  const nkUworldRevisionData=nkRevisionDeskData;
  nkRevisionDeskData=function(){
    const data=nkUworldRevisionData.apply(this,arguments);
    for(const key of ['wrong','bookmarked','unseen','due','dueCards'])data[key]=(data[key]||[]).filter(nkUworldEligible);
    return data;
  };
  if(typeof nkUworldRevisionData.peek==='function'){
    nkRevisionDeskData.peek=function(){
      const data=nkUworldRevisionData.peek.apply(this,arguments);
      if(!data)return data;
      const copy={...data};
      for(const key of ['wrong','bookmarked','unseen','due','dueCards'])if(Array.isArray(copy[key]))copy[key]=copy[key].filter(nkUworldEligible);
      return copy;
    };
  }
  const nkUworldStartSession=startSession;
  startSession=function(ids){
    const lookup=typeof nkBankQuestionById==='function'?id=>nkBankQuestionById(String(id))||nkFindStudyQuestion(id):id=>nkFindStudyQuestion(id);
    const eligible=(ids||[]).filter(id=>nkUworldEligible(lookup(id)));
    if(!eligible.length&&ids?.length){showToast('These questions are missing part of their source. Open them individually to read the available explanation.','bad');return false;}
    const args=[...arguments];args[0]=eligible;return nkUworldStartSession.apply(this,args);
  };
  function nkUworldReference(id){
    const q=nkFindStudyQuestion(id);if(q?.bank!=='UWorld'||nkUworldEligible(q))return false;
    if(state.activeSession?.mode==='exam'){showToast('Finish or leave your timed test before opening another question.','bad');return false;}
    closeModal();
    const stemBlocks=q.uworldDocument?.question_blocks?nkUworldNodes(q.uworldDocument.question_blocks,q):'';
    document.body.insertAdjacentHTML('beforeend',`<div class="modal-backdrop nk-modal-v114" id="modal"><section class="modal nk-uworld-reference" role="dialog" aria-modal="true" aria-labelledby="nk-uworld-reference-title"><button type="button" class="nk-modal-close" aria-label="Close" onclick="window.QB.closeModal()">${navIcon('close',20)}</button><h2 id="nk-uworld-reference-title">Reference only</h2><p class="nk-uworld-source-note">Part of this question's source, such as a diagram or audio clip, is missing. Reading it does not record an answer or affect your score.</p><div class="nk-uworld-reference-question">${nkScientificMarkup(q.uworldDocument?.question||q.question)}${stemBlocks}</div><details class="nk-uworld-reference-explanation"><summary>Read explanation</summary>${nkUworldReading(q)}</details></section></div>`);
    const backdrop=document.getElementById('modal');
    if(backdrop){
      backdrop.addEventListener('click',e=>{if(e.target===backdrop)closeModal();});
      const onKey=e=>{if(e.key==='Escape'){closeModal();document.removeEventListener('keydown',onKey,true);}};
      document.addEventListener('keydown',onKey,true);
    }
    return true;
  }
  const nkUworldPracticeOne=practiceOne;
  practiceOne=function(id){const q=nkFindStudyQuestion(id);return q?.bank==='UWorld'&&!nkUworldEligible(q)?nkUworldReference(id):nkUworldPracticeOne.apply(this,arguments);};
  /* NK_UWORLD_BIOCHEMISTRY_V1_END */
