#!/usr/bin/env python3
"""Behavior, corpus, and shipped-page contracts for question presentation."""

from pathlib import Path
import subprocess
import tempfile

import re
from app_page import app_source

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "app/src/main/modules/question_presentation.js"


def run_node_behavior() -> None:
    runtime = r'''
const assert=require('assert'),fs=require('fs'),vm=require('vm');
global.window=globalThis;const esc=value=>String(value??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
let SUBJECTS=[];
''' + CORE.read_text(encoding="utf-8") + r'''
const broken={id:'match',question:'Match the following neurotransmitters. A. Acetylcholine 1. Raphe nuclei B. Dopamine 2. Substantia nigra',correctOption:2,options:[
 {letter:'A',text:'Acetylcholine 1. Raphe nuclei'},{letter:'B',text:'Dopamine 2. Substantia nigra'},
 {letter:'A',text:'A-2, B-1'},{letter:'B',text:'A-1, B-2'},{letter:'C',text:'A-2, B-2'},{letter:'D',text:'A-1, B-1'}]};
const bp=nkQuestionPresentationFor(broken);assert.equal(bp.options.length,4);assert.deepEqual(bp.options.map(o=>o.letter),['A','B','C','D']);assert.equal(bp.supporting.length,2);assert(bp.repaired);
const table=nkQuestionStemMarkup(broken);assert(table.includes('nk-match-table'));assert(table.includes('Acetylcholine'));assert(table.includes('Raphe nuclei'));assert(!table.includes('A-2, B-1'));
const alternate={id:'alternate-match',question:'Match the ion with its equilibrium potential in a normal mammalian cell. Ion Equilibrium Potential (mV) 1. Sodium A. -70 2. Chloride B. +63 3. Potassium C. +132 4. Calcium D. -90 Ion Equilibrium Potential (mV) 1. Sodium A. -70 2. Chloride B. +63 3. Potassium C. +132 4. Calcium D. -90',correctOption:1,options:[
 {letter:'A',text:'1-B, 2-A, 3-D, 4-C'},{letter:'B',text:'1-D, 2-C, 3-B, 4-A'},{letter:'C',text:'1-C, 2-D, 3-A, 4-B'},{letter:'D',text:'1-A, 2-B, 3-C, 4-D'}]};
const alternateMarkup=nkQuestionStemMarkup(alternate);assert(alternateMarkup.includes('nk-match-table'));for(const expected of ['Sodium','Chloride','Potassium','Calcium','-70','+63','+132','-90'])assert(alternateMarkup.includes(expected));assert.equal((alternateMarkup.match(/<th scope="col">Ion<\/th><th scope="col">Equilibrium Potential \(mV\)<\/th>/g)||[]).length,1);assert(!alternateMarkup.includes('-90 Ion Equilibrium'));
const nerveRows=[['1','Aα','a','Preganglionic autonomic'],['2','Aβ','b','Touch'],['3','Aδ','c','Temperature'],['4','B','d','Proprioception']];
const nerveOptions=[{letter:'A',text:'1-d, 2-b, 3-c, 4-a'},{letter:'B',text:'1-a, 2-b, 3-d, 4-c'},{letter:'C',text:'1-b, 2-a, 3-c, 4-d'},{letter:'D',text:'1-c, 2-d, 3-b, 4-a'}];
const nerveBlock='Fibre type Property 1. Aα a. Preganglionic autonomic 2. Aβ b. Touch 3. Aδ c. Temperature 4. B d. Proprioception';
const nerve={id:'physiology-9-6',sourcePage:253,question:'Match the following nerve fibre type with its respective property. '+nerveBlock+' '+nerveBlock,correctOption:1,options:nerveOptions.map(option=>({...option}))};
const assertNerve=q=>{
  const before=JSON.stringify(q),p=nkQuestionPresentationFor(q),markup=nkQuestionStemMarkup(q);
  assert.equal(q.id,'physiology-9-6');assert.equal(q.sourcePage,253);assert(p.valid);
  assert.deepEqual(p.table.rows.map(row=>row.flatMap(cell=>[cell.label,cell.value])),nerveRows);
  assert(markup.includes('<table class="nk-match-table">'));assert.equal((markup.match(/<tr>/g)||[]).length,5);
  for(const row of nerveRows)assert(markup.includes('<tr>'+[row.slice(0,2),row.slice(2)].map(([label,value])=>'<td><b>'+label+'</b><span>'+value+'</span></td>').join('')+'</tr>'));
  assert(!markup.includes('—'));assert.equal((markup.match(/Proprioception/g)||[]).length,1);
  assert.deepEqual(p.options,nerveOptions);assert.equal(p.options.length,4);assert.equal(q.correctOption,1);assert.equal(p.options[q.correctOption-1].text,nerveOptions[0].text);
  assert.strictEqual(nkQuestionPresentationFor(q),p);assert.equal(JSON.stringify(q),before);
};
assertNerve(nerve);
const lines=nkQuestionStemLines;
// On screen the statements really are apart: plain line breaks collapse in the page.
assert.equal(nkQuestionStemMarkup({id:'stem-lines',question:'Which are trace elements? 1. Selenium 2. Zinc 3. Iron',options:[{letter:'A',text:'1 and 2'},{letter:'B',text:'3 only'}],correctOption:1}),'<span class="nk-question-prompt">Which are trace elements?<br><br>1. Selenium<br>2. Zinc<br>3. Iron</span>');
assert.equal(lines('Which are trace elements? 1. Selenium 2. Zinc 3. Iron'),'Which are trace elements?\n\n1. Selenium\n2. Zinc\n3. Iron');
assert.equal(lines('Match them (Column A) with these (Column B). 1. CD-30 A. Seminoma 2. AFP B. Yolk sac tumour 3. PLAP C. Teratoma'),'Match them (Column A) with these (Column B).\n\n1. CD-30 A. Seminoma\n2. AFP B. Yolk sac tumour\n3. PLAP C. Teratoma');
for(const same of ['Choose.\n\n1. Cavitation\n2. Compaction','He took 1.5 mg twice. 2. Then nothing.','Vitamin A. A child with grade 2. disease'])assert.equal(lines(same),same);
const malformed=[
  'List I List II 1. Alpha 2. Beta',
  'Column A Column B 1. Alpha 2. Beta',
  'a Alpha i One b Beta ii',
  '1. Alpha a. One 2. Beta b. Two 1. CHANGED a. WRONG',
  'a Alpha i One b Beta ii Two a Gamma iii Three c Delta iv Four',
  '1. Alpha a. One 2. Beta b. Two 1. Alpha a. WRONG',
  'a Alpha i One b Beta ii Two a Alpha i WRONG',
  '1. Alpha a. One 2. Beta b. Two 3. Gamma c. Three 4. Delta',
  '1. Alpha a. One 2. Beta b. Two 3. Gamma c. Three d. Four',
  '1. Alpha a. One 2. Beta b. Two 3. Gamma c.',
  '1. Alpha a. One 2. Beta b. — 3. Gamma c. Three',
  '1. Alpha a. One 2. b. Two 3. Gamma c. Three',
  '1. Alpha a. One 3. Gamma b. Two 4. Delta c. Three',
  '1. Alpha b. One 2. Beta c. Two 3. Gamma d. Three',
  '1. Alpha a. One 2. Beta b. Two 3. Gamma d. Three',
  '1. Alpha a. One 2. Beta b. Two 3. Gamma b. Three',
  '1. Alpha a. One 2. Beta b. Two 1. Gamma c. Three',
  'a Alpha i One b Beta ii Two c Gamma iv Three',
  'a Alpha i One b Beta ii Two c Gamma iii Three d Delta',
  'a Alpha i One b Beta ii Two c Gamma iii —'
];
for(const source of malformed){
  const q={question:'Match the following: '+source,correctOption:1,options:nerveOptions.map(option=>({...option}))},before=JSON.stringify(q);
  const p=nkQuestionPresentationFor(q);assert.equal(p.valid,false,source);assert.equal(p.table,null,source);
  const markup=nkQuestionStemMarkup(q);assert(markup.includes('answering is disabled'),source);assert(!markup.includes('<table'),source);
  assert.strictEqual(nkQuestionPresentationFor(q),p);assert.equal(JSON.stringify(q),before);
}
for(const source of [nerveBlock,nerveBlock+' '+nerveBlock,nerveBlock+' '+nerveBlock+' '+nerveBlock,nerveBlock+' Fibre type Property 1. Aα a. Preganglionic autonomic']){
  const parsed=nkQuestionMatchingTable('Match the following: '+source);assert.deepEqual(parsed.rows.map(row=>row.flatMap(cell=>[cell.label,cell.value])),nerveRows);
}
const bare=nkQuestionMatchingTable('Match each: a Alpha i One b Beta ii Two c Gamma iii Three a Alpha i One b Beta ii Two c Gamma iii Three');
assert.deepEqual(bare.rows.map(row=>row.map(cell=>cell.value)),[['Alpha','One'],['Beta','Two'],['Gamma','Three']]);
const ordinary={question:'He was injured during a soccer match. Which muscle is affected?',correctOption:1,options:nerveOptions};
assert(nkQuestionPresentationFor(ordinary).valid);assert.equal(nkQuestionPresentationFor(ordinary).table,null);
for(const question of ['During a match he sustained an injury. 1. Pain 2. Swelling','Match the clinical description to the diagnosis.']){
  const q={...ordinary,question};assert(nkQuestionPresentationFor(q).valid);assert.equal(nkQuestionPresentationFor(q).table,null);
}
const barePrefix=nkQuestionMatchingTable('Match each: a Alpha i One b Beta ii Two a Alpha i On');
assert.deepEqual(barePrefix.rows.map(row=>row.map(cell=>cell.value)),[['Alpha','One'],['Beta','Two']]);
const startupContext={SUBJECTS:[{questions:malformed.map(source=>({question:'Match the following: '+source,correctOption:1,options:nerveOptions}))}]};
vm.createContext(startupContext);vm.runInContext(fs.readFileSync('app/src/main/modules/question_presentation.js','utf8'),startupContext);
for(const q of startupContext.SUBJECTS[0].questions){assert.equal(q.__nkQuestionPresentation.valid,false);assert.equal(q.__nkQuestionPresentation.table,null);}
// Column names the export ran onto the prompt head their own columns, whichever list was printed first.
const named=nkQuestionMatchingTable('Match the following nerve fibre type with its respective property. Fibre type Property 1. Aα a. Touch 2. Aβ b. Pain');
assert.equal(named.prompt,'Match the following nerve fibre type with its respective property.');assert.deepEqual(named.headers,['Fibre type','Property']);
const turned=nkQuestionMatchingTable('Match the following: Muscle Action a. Deltoid 1. Abduction b. Teres minor 2. Rotation');
assert.deepEqual([turned.prompt,turned.headers,turned.rows[0].map(cell=>cell.value)],['Match the following:',['Action','Muscle'],['Abduction','Deltoid']]);
const single=nkQuestionMatchingTable('Choose statements: A. Liver B. Kidney C. Muscle D. Heart',true);assert.equal(single.groups.length,1);assert.equal(single.rows.length,4);
const five={question:'Assertion and reason',correctOption:5,options:'ABCDE'.split('').map(letter=>({letter,text:'Choice '+letter}))};assert.equal(nkQuestionPresentationFor(five).options.length,5);assert(nkQuestionPresentationFor(five).valid);
const leaked={question:'Which statements are correct?',correctOption:1,options:[...['A','B','C','D'].map(letter=>({letter,text:'Choice '+letter})),{letter:'E',text:'Fig: source. The other options B, C and D are incorrect.'}]};assert.equal(nkQuestionPresentationFor(leaked).options.length,4);
const incomplete={question:'Image-only source',correctOption:4,options:[{letter:'B',text:'caption'}]};assert(!nkQuestionPresentationFor(incomplete).valid);assert(nkQuestionStemMarkup(incomplete).includes('answering is disabled'));
const hostile={question:'Ordinary <script>alert(1)</script>',correctOption:1,options:[{letter:'A',text:'Yes'},{letter:'B',text:'No'}]};const safe=nkQuestionStemMarkup(hostile);assert(safe.includes('&lt;script&gt;'));assert(!safe.includes('<script>'));
const scientific=nkScientificMarkup('10^6; H2O + CO2 → HCO3^- + H+; Ca2+; α2; HbA1c');
for(const expected of [
  '10<sup class="nk-sci-sup">6</sup>',
  'H<sub class="nk-sci-sub">2</sub>O',
  'CO<sub class="nk-sci-sub">2</sub>',
  'HCO<sub class="nk-sci-sub">3</sub><sup class="nk-sci-sup">−</sup>',
  'H<sup class="nk-sci-sup">+</sup>',
  'Ca<sup class="nk-sci-sup">2+</sup>',
  'α<sub class="nk-sci-sub">2</sub>',
  'HbA<sub class="nk-sci-sub">1c</sub>'
])assert(scientific.includes(expected),'scientific renderer lost '+expected);
const repairedScience=nkScientificMarkup('Mg²■; Na■; Cl■; pCO■; HCO■■; PO2■■');
for(const expected of ['Mg<sup class="nk-sci-sup">2+</sup>','Na<sup class="nk-sci-sup">+</sup>','Cl<sup class="nk-sci-sup">−</sup>','pCO<sub class="nk-sci-sub">2</sub>','HCO<sub class="nk-sci-sub">3</sub><sup class="nk-sci-sup">−</sup>','PO<sub class="nk-sci-sub">2</sub>'])assert(repairedScience.includes(expected),'safe OCR notation repair lost '+expected);
assert(!nkScientificMarkup('A<B<C').includes('<B>'),'scientific formatting bypassed HTML escaping');

const context={window:{}};vm.createContext(context);
for(const file of ['app/src/main/assets/qbank_data.js','app/src/main/assets/subjects_qbank_data.js'])vm.runInContext(fs.readFileSync(file,'utf8'),context);
SUBJECTS=[{subject:'Biochemistry',questions:context.window.QBANK_DATA.questions},...context.window.SUBJECT_QBANK_DATA.subjects];
const porphyria=SUBJECTS.flatMap(record=>record.questions||[]).find(q=>q.id==='24-9');
const porphyriaGroups=[
  ['Acute intermittent porphyria','Porphyria Cutanea Tarda','Hereditary coproporphyria','Congenital erythropoietic porphyria'].map((value,index)=>({label:'ABCD'[index],value})),
  ['Neuropsychiatric manifestations','Photosensitivity','Both Neuropsychiatric manifestation and photosensitivity'].map((value,index)=>({label:['i','ii','iii'][index],value}))
];
assert.deepEqual(porphyria.options.map(option=>option.text),['A-i, B-ii, C-iii, D-ii','A-i, B-ii, C-ii, D-iii','A-ii, B-i, C-iii, D-iii','A-ii, B-i, C-ii, D-iii']);
assert.equal(porphyria.correctOption,1);assert.equal(nkQuestionPairedTableValid(porphyriaGroups,true),true);assert.equal(nkQuestionPairedTableValid(porphyriaGroups),false);
console.log('PORPHYRIA_MANY_TO_ONE_OK lengths='+porphyriaGroups.map(group=>group.length).join(',')+' canonical='+porphyria.options[porphyria.correctOption-1].text);
const rawById=Object.fromEntries(SUBJECTS.flatMap(record=>record.questions||[]).map(q=>[q.id,JSON.stringify(q)]));
let repaired=0,repairedIds=[],invalid=[];for(const q of SUBJECTS.flatMap(record=>record.questions||[])){delete q.__nkQuestionPresentation;const p=nkQuestionPresentationFor(q);if(p.repaired){repaired++;repairedIds.push(q.id);}if(!p.valid)invalid.push(q.id);}
assert.equal(repaired,8,'all extraction-shaped option arrays should normalize generically');
assert.deepEqual(repairedIds.sort(),['anatomy-10-1','anatomy-29-1','anatomy-46-12','physiology-1-13','physiology-19-12','physiology-24-10','physiology-4-8','physiology-6-2']);
assert.deepEqual(invalid.sort(),['physiology-24-6']);
const byId=Object.fromEntries(SUBJECTS.flatMap(record=>record.questions||[]).map(q=>[q.id,q]));
const completeSources={
  '10-10':{correct:1,rows:[
    ['1','Apolipoprotein A-I','a','Enhances lipoprotein lipase activity, facilitating triglyceride hydrolysis.'],
    ['2','Apolipoprotein B-100','b','Involved in the transport of dietary lipids from the intestine to other tissues.'],
    ['3','Apolipoprotein C-II','c','Helps in reverse cholesterol transport, removing excess cholesterol from tissue back to liver.'],
    ['4','Apolipoprotein E','d','Essential for binding to LDL receptors on various tissues.']
  ]},
  '10-4':{correct:1,rows:[
    ['A','Choline Deficiency','1','Increases NADH, hindering fatty acid oxidation and promoting triacylglycerol accumulation.'],
    ['B','Orotic Acid Interference','2','Impairs VLDL secretion, resulting in triacylglycerol accumulation and a fatty liver.'],
    ['C','Vitamin E and Selenium','3','Involved in pyrimidine synthesis. Disrupts VLDL glycosylation, hindering release.'],
    ['D','Ethanol Consumption','4','Protect against liver damage from lipid peroxidation']
  ]},
  '13-21':{correct:2,rows:[
    ['1','Ninhydrin test','a','Detects compouds containing 2 or more peptide bonds'],
    ['2','Xanthoproteic test','b','Detects aromatic amino acids'],
    ['3','Sakaguchi test','c','Detects arginine'],
    ['4','Biuret test','d','Detects alpha-amino acids']
  ]},
  'anatomy-46-8':{correct:3,rows:[
    ['1','Found in cartilage (Hyaline and Elastic Cartilage)','a','Type I collagen'],
    ['2','Major component of basement membranes','b','Type II collagen'],
    ['3','Predominant in bowel and blood vessels','c','Type III collagen'],
    ['4','Primary collagen in bones, tendons, and dermis','d','Type IV collagen']
  ]},
  'anatomy-49-9':{correct:4,rows:[
    ['a','Spine of scapula','i','T2'],
    ['b','Highest point of iliac crest','ii','T3'],
    ['c','Superior angle of scapula','iii','T7'],
    ['d','Inferior angle of scapula','iv','L4']
  ]},
  'anatomy-50-8':{correct:4,rows:[
    ['a','Pectoralis major','1','Extension at shoulder'],
    ['b','Supraspinatus','2','Flexion at shoulder'],
    ['c','Infraspinatus','3','Lateral rotation of the shoulder'],
    ['d','Latissimus dorsi','4','Abduction at shoulder']
  ]},
  'physiology-20-25':{correct:2,rows:[
    ['1','Ascending Limb of Loop of Henle','a','Blood loses water and gains solutes as it passes through the hyperosmotic medullary interstitium.'],
    ['2','Descending Limb of Loop of Henle','b','Blood gains water and loses solutes as it passes through the less concentrated interstitium.'],
    ['3','Ascending Vasa Recta','c','Actively transports sodium and chloride into the interstitium, diluting the filtrate.'],
    ['4','Descending Vasa Recta','d','Permeable to water; water is reabsorbed into the interstitium, concentrating the filtrate.']
  ]},
  'physiology-24-10':{correct:2,rows:[
    ['','1','A','Pulmonary artery pressure > Pulmonary venous pressure > Alveolar pressure','i','Continuous blood flow'],
    ['','2','B','Alveolar pressure > Pulmonary artery pressure > Pulmonary venous pressure','ii','No blood flow'],
    ['','3','C','Pulmonary artery pressure > Alveolar pressure > Pulmonary venous pressure','iii','Intermittent blood flow (only during systole)']
  ]},
  'physiology-4-8':{correct:2,rows:[
    ['1','Cingulate Gyrus','A','Conversion of short-term memory to long-term memory'],
    ['2','Parahippocampal Gyrus','B','Controls heart rate, blood pressure, cognitive and emotional processing'],
    ['3','Hippocampus','C','Responsible for controlling recent memories of the brain'],
    ['4','Mammillary Body and Anterior Nucleus of Thalamus','D','Spatial memory, the memory of three-dimensional space']
  ]},
  'physiology-6-2':{correct:1,rows:[
    ['1','Beta','A','8-13','i','Deep sleep'],
    ['2','Alpha','B','14-30','ii','Relaxation, eyes closed'],
    ['3','Theta','C','2-4','iii','Alert and active thinking'],
    ['4','Delta','D','5-7','iv','Light sleep, emotional stress in adults']
  ]}
};
for(const [id,expected] of Object.entries(completeSources)){
  const q=byId[id],raw=JSON.parse(rawById[id]),p=nkQuestionPresentationFor(q),markup=nkQuestionStemMarkup(q);
  assert(p.valid,id);assert.equal(q.id,id);assert.equal(q.question,raw.question,id);
  assert.equal(q.sourcePage,raw.sourcePage,id);assert.equal(q.sourcePageEnd,raw.sourcePageEnd,id);
  assert.equal(q.correctOption,expected.correct,id);assert.equal(q.correctOption,raw.correctOption,id);
  assert.equal(p.options.length,4,id);assert.deepEqual(p.options,raw.options.slice(-4),id);assert.deepEqual(q.options,p.options,id);
  assert.deepEqual(p.options.map(option=>option.letter),['A','B','C','D'],id);
  assert.equal(p.options[q.correctOption-1].text,raw.options.slice(-4)[expected.correct-1].text,id);
  assert.deepEqual(p.supporting,raw.options.slice(0,-4),id);
  assert.deepEqual(p.table.rows.map(row=>row.flatMap(cell=>[cell.label,cell.value])),expected.rows,id);
  assert.equal((markup.match(/<tr>/g)||[]).length,expected.rows.length+1,id);
  assert(!markup.includes('—'),id);assert(!markup.includes('<span></span>'),id);assert(!markup.includes('answering is disabled'),id);
  for(const row of expected.rows){
    let html='<tr>';
    for(let index=0;index<row.length;index+=2)html+='<td>'+(row[index]?'<b>'+nkScientificMarkup(row[index])+'</b>':'')+'<span>'+nkScientificMarkup(row[index+1])+'</span></td>';
    assert(markup.includes(html+'</tr>'),id);
  }
  assert(!markup.includes('Prepladder X Qbank'),id);
  const selected=nkQuestionCompleteSourceOverride(raw,{supporting:raw.options.slice(0,-4)});
  assert.deepEqual(selected.rows,p.table.rows,id);assert.equal(JSON.stringify(raw),rawById[id],id+' selection must not mutate source');
  const before=JSON.stringify(q);assert.strictEqual(nkQuestionPresentationFor(q),p);assert.equal(JSON.stringify(q),before,id);
  const mutations=[
    q=>{q.id+='-changed';},
    q=>{q.question=' '+q.question;},
    q=>{q.question+=' changed';},
    q=>{q.question=q.question.replace('Match','Changed');},
    q=>{q.correctOption=q.correctOption===1?2:1;},
    q=>{q.sourcePage++;},
    q=>{q.sourcePageEnd++;},
    q=>{delete q.sourcePageEnd;},
    q=>{q.options.reverse();},
    q=>{q.options.pop();},
    q=>{q.options.push({letter:'E',text:'changed'});},
    ...raw.options.flatMap((_,index)=>[
      q=>{q.options[index].text+=' changed';},
      q=>{q.options[index].letter='Z';}
    ])
  ];
  if(raw.options.length>4)mutations.push(q=>{q.options=q.options.slice(-4);});
  for(const mutate of mutations){
    const changed=JSON.parse(rawById[id]);mutate(changed);
    const rejected=nkQuestionCompleteSourceOverride(changed,{supporting:changed.options.slice(0,-4)});
    assert(rejected===null||rejected.valid===false,id+' stale override');
    const changedPresentation=nkQuestionPresentationFor(changed);
    assert(!changedPresentation.valid,id+' stale source must fail closed');assert.equal(changedPresentation.table,null,id);
  }
}
const zones=byId['physiology-24-10'].__nkQuestionPresentation.table;
assert.deepEqual(zones.headers,['Zone','Pressure Relationship','Blood Flow Characteristic']);
assert.deepEqual(zones.groups[0],[{label:'',value:'1'},{label:'',value:'2'},{label:'',value:'3'}]);
const completeStartup={SUBJECTS:[{questions:Object.keys(completeSources).map(id=>JSON.parse(rawById[id]))}]};
vm.createContext(completeStartup);vm.runInContext(fs.readFileSync('app/src/main/modules/question_presentation.js','utf8'),completeStartup);
for(const q of completeStartup.SUBJECTS[0].questions){
  assert(q.__nkQuestionPresentation.valid,q.id+' startup');
  assert.deepEqual(q.__nkQuestionPresentation.table.rows.map(row=>row.flatMap(cell=>[cell.label,cell.value])),completeSources[q.id].rows,q.id);
  assert.deepEqual(q.options,JSON.parse(rawById[q.id]).options.slice(-4),q.id);
}
const hygieneStartup={SUBJECTS:[{questions:Object.keys(completeSources).map(id=>JSON.parse(rawById[id]))}]};
vm.createContext(hygieneStartup);
vm.runInContext(fs.readFileSync('app/src/main/modules/question_content_hygiene.js','utf8'),hygieneStartup);
const sourceHash=q=>{
  const source=JSON.stringify([q.id,q.question,q.options,q.correctOption,q.sourcePage,q.sourcePageEnd]);
  let hash=2166136261;
  for(let index=0;index<source.length;index++)hash=Math.imul(hash^source.charCodeAt(index),16777619);
  return hash>>>0;
};
const glucosePrompt='Which of the following tissues is unable to transport glucose independently of insulin?';
const glucoseOptions=['Hepatocytes','Cardiac muscle','RBC','Neurons'].map((text,index)=>({letter:'ABCD'[index],text}));
for(const cleaned of [false,true]){
  const q=JSON.parse(rawById['4-3']);
  if(cleaned)hygieneStartup.nkSanitizeMarrowQuestion(q);
  const before=JSON.stringify(q),options=q.options;
  assert.equal(sourceHash(q),cleaned?464611166:1923549704);
  const startup={SUBJECTS:[{questions:[q]}],esc};
  vm.createContext(startup);
  vm.runInContext(fs.readFileSync('app/src/main/modules/question_presentation.js','utf8'),startup);
  const p=q.__nkQuestionPresentation,markup=startup.nkQuestionStemMarkup(q);
  assert(p.valid);assert(!p.repaired);assert.equal(p.stem,glucosePrompt);assert.equal(p.table,null);
  assert.equal(markup,'<span class="nk-question-prompt">'+glucosePrompt+'</span>');
  for(const junk of ['GLUT3','Erythrocytes','GLUT4','Skeletal Muscle','<table'])assert(!markup.includes(junk));
  assert.deepEqual(p.options,glucoseOptions);assert.deepEqual(p.supporting,[]);
  assert.strictEqual(q.options,options);assert.equal(q.correctOption,2);assert.equal(p.options[q.correctOption-1].text,'Cardiac muscle');
  assert.equal(JSON.stringify(q),before);assert.equal(q.sourcePage,82);assert.equal(q.sourcePageEnd,82);
  assert.strictEqual(startup.nkQuestionPresentationFor(q),p);
  assert.equal(startup.nkQuestionStemMarkup(q),markup);
  delete q.__nkQuestionPresentation;
  startup.nkNormalizeQuestionPresentationCorpus();
  assert.equal(startup.nkQuestionStemMarkup(q),markup);assert.equal(JSON.stringify(q),before);
  for(const mutate of [
    value=>{value.question+=' changed';},
    value=>{value.question=' '+value.question;},
    value=>{value.correctOption=1;},
    value=>{value.sourcePage++;},
    value=>{value.sourcePageEnd++;},
    value=>{delete value.sourcePageEnd;},
    value=>{value.options.reverse();},
    value=>{value.options.pop();},
    ...q.options.flatMap((_,index)=>[
      value=>{value.options[index].text+=' changed';},
      value=>{value.options[index].letter='Z';}
    ])
  ]){
    const changed=JSON.parse(before);mutate(changed);const snapshot=JSON.stringify(changed);
    const rejected=startup.nkQuestionPresentationFor(changed);
    assert(!rejected.valid);assert.equal(rejected.stem,undefined);assert.equal(rejected.table,null);
    assert(!startup.nkQuestionStemMarkup(changed).includes(glucosePrompt));
    assert(startup.nkQuestionStemMarkup(changed).includes('answering is disabled'));
    assert.equal(JSON.stringify(changed),snapshot);
  }
  const other=JSON.parse(before);other.id='wrong-id-4-3';
  assert.equal(startup.nkQuestionStemOverride(other),null);
  assert.equal(startup.nkQuestionPresentationFor(other).stem,undefined);
  assert(startup.nkQuestionPresentationFor(other).valid);
  assert(!startup.nkQuestionStemMarkup(other).includes(glucosePrompt));
}
console.log('BIOCHEM_4_3_STEM_OK raw=true hygiene_startup=true idempotent=true canonical_unchanged=true no_table=true mismatch_rejected=true wrong_id_rejected=true');
const glycogenRaw='Which of the following statements is true on the structure of glycogen?\nArranged in 12 concentric layers Glucose residues are connected by ■-1,4 linkage\nBranching points formed by α-1,6 linkage';
const glycogenPrompt='Which of the following statements is true on the structure of glycogen?\nArranged in 12 concentric layers Glucose residues are connected by α-1,4 linkage\nBranching points formed by α-1,6 linkage';
const glycogenOptions=['1,2','2,3','1,2,3','1,3'].map((text,index)=>({letter:'ABCD'[index],text}));
for(const cleaned of [false,true]){
  const q=JSON.parse(rawById['5-10']);
  if(cleaned)hygieneStartup.nkSanitizeMarrowQuestion(q);
  const before=JSON.stringify(q),options=q.options;
  assert.equal(q.question,glycogenRaw);assert.equal(sourceHash(q),236525982);
  assert(q.explanation.includes('Short chains of glucose residues are linked by α-1,4 glycosidic bonds (Statement 2)'));
  assert.equal(nkNormalizeScientificDisplayText(q.question),glycogenRaw);
  assert(nkScientificMarkup(q.question).includes('■-1,4'));
  const startup={SUBJECTS:[{questions:[q]}],esc};
  vm.createContext(startup);
  vm.runInContext(fs.readFileSync('app/src/main/modules/question_presentation.js','utf8'),startup);
  const p=q.__nkQuestionPresentation,markup=startup.nkQuestionStemMarkup(q);
  assert(p.valid);assert(!p.repaired);assert.equal(startup.nkQuestionStemOverride(q).prompt,glycogenPrompt);
  assert.deepEqual(p.table.groups[0].map(cell=>[cell.label,cell.value]),[
    ['1','Arranged in 12 concentric layers'],['2','Glucose residues are connected by α-1,4 linkage'],['3','Branching points formed by α-1,6 linkage']]);
  assert(markup.includes('nk-match-table'));assert(!markup.includes('\u25a0'));
  assert.deepEqual(p.options,glycogenOptions);assert.deepEqual(p.supporting,[]);
  assert.strictEqual(q.options,options);assert.equal(q.correctOption,3);assert.equal(p.options[q.correctOption-1].text,'1,2,3');
  assert.equal(q.id,'5-10');assert.equal(q.sourcePage,101);assert.equal(q.sourcePageEnd,101);
  assert.equal(JSON.stringify(q),before);assert.strictEqual(startup.nkQuestionPresentationFor(q),p);
  delete q.__nkQuestionPresentation;
  startup.nkNormalizeQuestionPresentationCorpus();
  assert.equal(startup.nkQuestionStemMarkup(q),markup);assert.equal(JSON.stringify(q),before);
  for(const mutate of [
    value=>{value.question+=' changed';},
    value=>{value.question=' '+value.question;},
    value=>{value.question=value.question.replace('■','β');},
    value=>{value.correctOption=1;},
    value=>{value.sourcePage++;},
    value=>{value.sourcePageEnd++;},
    value=>{delete value.sourcePageEnd;},
    value=>{value.options.reverse();},
    value=>{value.options.pop();},
    ...q.options.flatMap((_,index)=>[
      value=>{value.options[index].text+=' changed';},
      value=>{value.options[index].letter='Z';}
    ])
  ]){
    const changed=JSON.parse(before);mutate(changed);const snapshot=JSON.stringify(changed);
    assert.equal(startup.nkQuestionStemOverride(changed).valid,false);
    const rejected=startup.nkQuestionPresentationFor(changed);
    assert(!rejected.valid);assert.equal(rejected.stem,undefined);assert.equal(rejected.table,null);
    assert(!startup.nkQuestionStemMarkup(changed).includes(glycogenPrompt));
    assert(startup.nkQuestionStemMarkup(changed).includes('answering is disabled'));
    assert.equal(JSON.stringify(changed),snapshot);
  }
  const other=JSON.parse(before);other.id='wrong-id-5-10';
  assert.equal(startup.nkQuestionStemOverride(other),null);
  assert(startup.nkQuestionPresentationFor(other).valid);assert.equal(startup.nkQuestionPresentationFor(other).stem,undefined);
  assert.equal(startup.nkQuestionStemMarkup(other),'<span class="nk-question-prompt">'+glycogenRaw+'</span>');
}
for(const question of ['Glucose residues are connected by ■-1,4 linkage','Unknown ■ block; ■-1,6 linkage']){
  const q={id:'unknown-block',question,options:glycogenOptions,correctOption:3},before=JSON.stringify(q);
  assert.equal(nkQuestionStemOverride(q),null);assert.equal(nkNormalizeScientificDisplayText(question),question);
  assert.equal(nkScientificMarkup(question),question);assert.equal(nkQuestionStemMarkup(q),'<span class="nk-question-prompt">'+question+'</span>');
  assert.equal(JSON.stringify(q),before);
}
console.log('BIOCHEM_5_10_STEM_OK raw=true hygiene_startup=true exact_alpha=true canonical_answer=3 canonical_unchanged=true mismatch_rejected=true wrong_id_rejected=true unknown_blocks_preserved=true');
const phosphorylaseRaw='Glycogen phosphorylase cleaves ■-1,4 linkages';
const phosphorylaseFixed='Glycogen phosphorylase cleaves α-1,4 linkages';
for(const cleaned of [false,true]){
  const q=JSON.parse(rawById['5-14']);
  if(cleaned)hygieneStartup.nkSanitizeMarrowQuestion(q);
  assert.equal(sourceHash(q),1528761351);
  assert.equal(q.options[1].text,phosphorylaseRaw);
  assert(q.explanation.includes('Glycogen phosphorylase cleaves α-1,4 linkages (Option B)'));
  assert.equal(nkNormalizeScientificDisplayText(q.options[1].text),phosphorylaseRaw);
  const startup={SUBJECTS:[{questions:[q]}],esc};
  vm.createContext(startup);
  vm.runInContext(fs.readFileSync('app/src/main/modules/question_presentation.js','utf8'),startup);
  const p=q.__nkQuestionPresentation;
  assert(p.valid);assert(!p.repaired);assert.equal(p.stem,undefined);assert.equal(p.table,null);
  assert.equal(q.options[1].text,phosphorylaseFixed);assert.equal(p.options[1].text,phosphorylaseFixed);
  assert(!JSON.stringify(p.options).includes('\u25a0'));
  assert.deepEqual(q.options.map(option=>option.letter),['A','B','C','D']);
  assert.equal(q.correctOption,4);assert.equal(p.options[q.correctOption-1].text,'Glycogenolysis is the reverse process of glycogenesis.');
  assert.equal(q.id,'5-14');assert.equal(q.sourcePage,102);assert.equal(q.sourcePageEnd,102);
  assert(JSON.parse(rawById['5-14']).options[1].text.includes('\u25a0'));
  assert.strictEqual(startup.nkQuestionPresentationFor(q),p);
  delete q.__nkQuestionPresentation;
  startup.nkNormalizeQuestionPresentationCorpus();
  const renormalized=startup.nkQuestionPresentationFor(q);
  assert(renormalized.valid);assert.equal(q.options[1].text,phosphorylaseFixed);
  for(const mutate of [
    value=>{value.options[1].text+=' changed';},
    value=>{value.options[1].text=value.options[1].text.replace('■','β');},
    value=>{value.question+=' changed';},
    value=>{value.correctOption=1;},
    value=>{value.sourcePage++;},
    value=>{value.sourcePageEnd++;},
    value=>{delete value.sourcePageEnd;},
    value=>{value.options.reverse();},
    value=>{value.options.pop();},
    ...q.options.flatMap((_,index)=>[
      value=>{value.options[index].letter='Z';}
    ])
  ]){
    const changed=JSON.parse(rawById['5-14']);if(cleaned)hygieneStartup.nkSanitizeMarrowQuestion(changed);mutate(changed);const snapshot=JSON.stringify(changed);
    assert.equal(startup.nkQuestionOptionOverride(changed).valid,false);
    const rejected=startup.nkQuestionPresentationFor(changed);
    assert(!rejected.valid);assert.equal(rejected.table,null);
    assert.equal(JSON.stringify(changed),snapshot);
  }
  const other=JSON.parse(rawById['5-14']);other.id='wrong-id-5-14';
  assert.equal(startup.nkQuestionOptionOverride(other),null);
  assert(startup.nkQuestionPresentationFor(other).valid);
}
console.log('BIOCHEM_5_14_OPTION_OK raw=true hygiene_startup=true exact_alpha=true canonical_answer=4 stored_unchanged=true mismatch_rejected=true wrong_id_rejected=true');
const explanationHash=q=>{
  const source=JSON.stringify([q.id,q.question,q.options,q.correctOption,q.sourcePage,q.sourcePageEnd,q.explanation]);
  let hash=2166136261;
  for(let index=0;index<source.length;index++)hash=Math.imul(hash^source.charCodeAt(index),16777619);
  return hash>>>0;
};
for(const cleaned of [false,true]){
  const q=JSON.parse(rawById['4-12']);
  if(cleaned)hygieneStartup.nkSanitizeMarrowQuestion(q);
  const before=JSON.stringify(q);
  assert.equal(sourceHash(q),3976059100);
  assert.equal(explanationHash(q),2733095777);
  assert.equal((q.explanation.match(/■-1,4/g)||[]).length,2);
  assert(q.explanation.includes('connected by ■-1,4 linkage'));
  assert(q.explanation.includes('cleaves ■-1,4 linkages'));
  assert.equal(q.correctOption,3);assert.equal(q.sourcePage,85);
  const startup={SUBJECTS:[{questions:[q]}],esc};
  vm.createContext(startup);
  vm.runInContext(fs.readFileSync('app/src/main/modules/question_presentation.js','utf8'),startup);
  const p=q.__nkQuestionPresentation;
  assert(p.valid);assert(!p.repaired);assert.equal(p.stem,undefined);assert.equal(p.table,null);
  assert.equal((q.explanation.match(/α-1,4/g)||[]).length,2);
  assert(q.explanation.includes('connected by α-1,4 linkage'));
  assert(q.explanation.includes('cleaves α-1,4 linkages'));
  assert(!q.explanation.includes('■'));
  assert(!JSON.stringify(p.options).includes('\u25a0'));
  assert.deepEqual(q.options.map(option=>option.letter),['A','B','C','D']);
  assert.equal(q.correctOption,3);assert.equal(p.options[q.correctOption-1].text,'Fructose-2,6-bisphosphate');
  assert.equal(explanationHash(q),1814125949);
  assert(JSON.parse(rawById['4-12']).explanation.includes('■-1,4'));
  assert.strictEqual(startup.nkQuestionPresentationFor(q),p);
  delete q.__nkQuestionPresentation;
  startup.nkNormalizeQuestionPresentationCorpus();
  const renormalized=startup.nkQuestionPresentationFor(q);
  assert(renormalized.valid);assert(!q.explanation.includes('■'));
  assert.equal(explanationHash(q),1814125949);
  for(const mutate of [
    value=>{value.explanation+=' changed';},
    value=>{value.explanation=value.explanation.replace('■','β');},
    value=>{value.question+=' changed';},
    value=>{value.correctOption=1;},
    value=>{value.sourcePage++;},
    value=>{value.sourcePageEnd++;},
    value=>{delete value.sourcePageEnd;},
    value=>{value.options.reverse();},
    value=>{value.options.pop();},
    ...q.options.flatMap((_,index)=>[
      value=>{value.options[index].text+=' changed';}
    ])
  ]){
    const changed=JSON.parse(rawById['4-12']);if(cleaned)hygieneStartup.nkSanitizeMarrowQuestion(changed);mutate(changed);const snapshot=JSON.stringify(changed);
    assert.equal(startup.nkQuestionExplanationOverride(changed).valid,false);
    const rejected=startup.nkQuestionPresentationFor(changed);
    assert(!rejected.valid);assert.equal(rejected.table,null);
    assert.equal(JSON.stringify(changed),snapshot);
  }
  const other=JSON.parse(rawById['4-12']);other.id='wrong-id-4-12';
  assert.equal(startup.nkQuestionExplanationOverride(other),null);
  assert(startup.nkQuestionPresentationFor(other).valid);
}
console.log('BIOCHEM_4_12_EXPLANATION_OK raw=true hygiene_startup=true exact_alpha=true canonical_answer=3 stored_unchanged=true mismatch_rejected=true wrong_id_rejected=true');
for(const q of hygieneStartup.SUBJECTS[0].questions){
  const before=sourceHash(q);
  hygieneStartup.nkSanitizeMarrowQuestion(q);
  const cleaned=JSON.stringify(q);
  hygieneStartup.nkSanitizeMarrowQuestion(q);
  assert.equal(JSON.stringify(q),cleaned,q.id+' hygiene idempotence');
  console.log('OVERRIDE_HYGIENE_HASH id='+q.id+' raw='+before+' cleaned='+sourceHash(q));
}
vm.runInContext(fs.readFileSync('app/src/main/modules/question_presentation.js','utf8'),hygieneStartup);
for(const q of hygieneStartup.SUBJECTS[0].questions){
  const raw=JSON.parse(rawById[q.id]);
  assert(q.__nkQuestionPresentation.valid,q.id+' hygiene-before-presentation startup');
  assert.deepEqual(q.__nkQuestionPresentation.table.rows.map(row=>row.flatMap(cell=>[cell.label,cell.value])),completeSources[q.id].rows,q.id);
  assert.deepEqual(q.options,raw.options.slice(-4),q.id);
  assert.equal(q.correctOption,raw.correctOption,q.id);
  assert.equal(q.sourcePage,raw.sourcePage,q.id);
  assert.equal(q.sourcePageEnd,raw.sourcePageEnd,q.id);
  const clean=JSON.parse(rawById[q.id]);hygieneStartup.nkSanitizeMarrowQuestion(clean);
  for(const mutate of [
    value=>{value.question+=' changed';},
    value=>{value.question=' '+value.question;},
    value=>{value.question=value.question.replace('Match','Changed');},
    value=>{value.sourcePage++;},
    value=>{value.sourcePageEnd++;},
    value=>{value.correctOption=value.correctOption===1?2:1;},
    value=>{value.options.reverse();},
    value=>{value.options.pop();},
    ...clean.options.flatMap((_,index)=>[
      value=>{value.options[index].text+=' changed';},
      value=>{value.options[index].letter='Z';}
    ])
  ]){
    const changed=JSON.parse(JSON.stringify(clean));mutate(changed);
    const rejected=hygieneStartup.nkQuestionPresentationFor(changed);
    assert(!rejected.valid,q.id+' changed hygienic source must fail closed');
    assert.equal(rejected.table,null,q.id);
  }
}
console.log('COMPLETE_SOURCE_OVERRIDES_OK records='+Object.keys(completeSources).length+' exact_rows=true mutation_rejection=true startup=true hygiene_startup=true');
assertNerve(byId['physiology-9-6']);
for(const [id,labels] of Object.entries({'24-9':'A,B,C,D|i,ii,iii','anatomy-27-23':'1,2,3,4|a,b,c,d,e','anatomy-7-8':'1,2|a,b|i,ii,iii,iv'})){
  const q=byId[id],p=nkQuestionPresentationFor(q),before=JSON.stringify(q);
  assert(p.valid,id);assert.equal(p.table.groups.map(group=>group.map(cell=>cell.label).join(',')).join('|'),labels);
  assert.strictEqual(nkQuestionPresentationFor(q),p);assert.equal(JSON.stringify(q),before);
  for(const mutate of [q=>{q.question=q.question.replace(/3\)|4\)/g,'');},q=>{q.options[0].text+=' changed';},q=>{q.sourcePage++;},q=>{q.correctOption=q.correctOption===1?2:1;},q=>{q.question=q.question.replace(/porphyria|artery|Fourth/g,'CHANGED');}]){
    const changed=JSON.parse(before);mutate(changed);if(JSON.stringify(changed)===before)continue;assert.equal(nkQuestionMatchingOverride(changed),null,id+' stale override');
    if(changed.question!==q.question||changed.options[0].text!==q.options[0].text||changed.sourcePage!==q.sourcePage||changed.correctOption!==q.correctOption)assert(!nkQuestionPresentationFor(changed).valid,id+' stale unequal question');
  }
}
const missingCoronary=JSON.parse(JSON.stringify(byId['anatomy-27-23']));missingCoronary.question=missingCoronary.question.replace(/3\)|4\)/g,'');
assert(!nkQuestionPresentationFor(missingCoronary).valid);assert(nkQuestionStemMarkup(missingCoronary).includes('answering is disabled'));
for(const id of ['physiology-36-7','anatomy-29-16'])assert(nkQuestionPresentationFor(byId[id]).valid,id+' established unequal override');
assert.equal(byId['physiology-1-13'].options.length,4);
for(const id of ['anatomy-14-5','anatomy-40-10']){
  const p=nkQuestionPresentationFor(byId[id]);
  assert(p.valid,id+' reviewed reconstruction must be answerable');assert.equal(p.completenessDecision,'CONTEXTUAL_RECONSTRUCTION',id);
  assert(nkQuestionStemMarkup(byId[id]).includes('nk-match-table'),id+' reconstructed labels must render as a table');
}
for(const id of ['physiology-1-13','physiology-6-6','physiology-9-17','anatomy-5-6','anatomy-7-9','5-8','22-18']){
  const markup=nkQuestionStemMarkup(byId[id]);assert(markup.includes('nk-match-table'),id+' should render structured matching data');const heads=[...markup.matchAll(/<th scope="col">([^<]+)<\/th>/g)].map(hit=>hit[1]);assert(heads.length===2&&new Set(heads).size===2,id+' should retain both matching lists');
}
const ionMarkup=nkQuestionStemMarkup(byId['physiology-9-17']);
for(const expected of ['Sodium','Chloride','Potassium','Calcium','-70','+63','+132','-90'])assert(ionMarkup.includes(expected),'equilibrium-potential table lost '+expected);
assert.equal((ionMarkup.match(/<th scope="col">Ion<\/th><th scope="col">Equilibrium Potential \(mV\)<\/th>/g)||[]).length,1,'duplicated equilibrium-potential source block leaked into learner markup');
assert(!ionMarkup.includes('Ion Equilibrium'),'the column names are still on the prompt');
const transportMarkup=nkQuestionStemMarkup(byId['physiology-9-22']);
for(const expected of ['Statement','Type','Direction','Mediator','Anterograde','Retrograde','Cell body to axon terminal','Axon terminal to cell body','Dynein','Kinesin'])assert(transportMarkup.includes(expected),'axonal-transport table lost '+expected);
assert.equal((transportMarkup.match(/Anterograde/g)||[]).length,2,'duplicated anterograde source rows leaked into learner markup');
assert.equal((transportMarkup.match(/Retrograde/g)||[]).length,2,'duplicated retrograde source rows leaked into learner markup');
assert.deepEqual(byId['physiology-9-22'].options.map(option=>option.text),['1','2','3','4']);
assert.equal(byId['physiology-9-22'].correctOption,3,'axonal-transport canonical answer changed');
const combination=nkQuestionStemMarkup(byId['physiology-19-12']);
for(const expected of ['Statements','Liver','Kidney','Muscle','Heart'])assert(combination.includes(expected),'combination question lost '+expected);
assert.equal(byId['physiology-19-12'].options.length,4);
let tableCount=0;
for(const q of SUBJECTS.flatMap(record=>record.questions||[])){
  const markup=nkQuestionStemMarkup(q);assert.equal(typeof markup,'string');assert(!markup.includes('[object Object]'),q.id+' rendered an object token');
  if(markup.includes('nk-match-table'))tableCount++;
}
assert(tableCount>=46,'expected corpus-wide matching/list/row-table questions to use semantic tables');
console.log('QUESTION_PRESENTATION_BEHAVIOR_OK repaired='+repaired+' invalid='+invalid.length+' semantic_tables='+tableCount);
'''
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as handle:
        handle.write(runtime)
        test_path = Path(handle.name)
    try:
        subprocess.run(["node", str(test_path)], cwd=ROOT, check=True)
    finally:
        test_path.unlink(missing_ok=True)


def test_shipped_page() -> None:
    updated = app_source()
    assert updated.count(CORE.read_text(encoding="utf-8").rstrip()) == 1
    assert updated.index("NK_QUESTION_PRESENTATION_V1_START") < updated.index("  window.QB={")
    assert updated.count("${nkQuestionStemMarkup(q)}") == 3
    assert not re.search(r'<div class="question-text"[^>]*>\$\{esc\(q\.question\)\}', updated)
    assert "function nkSessionOptions(q,selected,mode,submitted) {\n    const presentation=nkQuestionPresentationFor(q);if(!presentation.valid)return '';\n    const locked=" in updated
    assert "function nkEmphasisHtml(html){" in updated
    assert "return nkEmphasisHtml(nkScientificMarkup(text));" in updated
    assert "esc(String(text||'')).replace(/\\*\\*" not in updated
    assert "nkScientificMarkup(o.text)" in updated and "${esc(o.text)}" not in updated
    assert "${richText(takeaway)}" in updated and "${esc(takeaway)}" not in updated
    assert "${nkScientificMarkup(takeaway)}" not in updated
    assert "let html=nkScientificMarkup(text);" in updated and "let html=esc(String(text||''));" not in updated
    assert "const needle=nkScientificMarkup(phrase);" in updated
    # The gold distractor label and its rationale share the options' notation.
    assert "<strong>'+nkScientificMarkup(o.text||'')+'</strong>" in updated and "esc(o.text||'')" not in updated
    assert "nkScientificMarkup(reason)" in updated and "esc(reason)" not in updated
    assert updated.count('/* ── nk-question-presentation-v1 ── */') == 1
    assert ".nk-sci-sub,.nk-sci-sup" in updated
    for marker in ("nkQuestionPresentationFor", "nkQuestionMatchingTable"):
        assert marker in updated


if __name__ == "__main__":
    test_shipped_page()
    run_node_behavior()
    print("QUESTION_PRESENTATION_V1_TEST_OK shared_renderer=practice,cbt,review source_data=unchanged")
