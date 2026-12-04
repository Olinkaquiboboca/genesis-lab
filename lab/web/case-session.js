'use strict';
const CaseSession=(()=>{
 const R=typeof module!=='undefined'?require('./case-registry.js'):CaseRegistry,L=typeof module!=='undefined'?require('./clinical-ledger.js'):ClinicalLedger;
 const blank=(people)=>{if(people.length!==2||people[0].id===people[1].id)throw Error('Família inválida.');return {people:people.map((p,i)=>({id:p.id,kind:'family',name:i?'Dani':'Alex',parents:[p.family.father,p.family.mother],seed:p.seed})),mode:null,hypothesis:null,demonstrated:false,reference:false,evidence:[],decisions:{},events:[]};};
 const subjects=s=>s.reference?[...s.people,{kind:'reference',id:R.REF,name:'Ravi · referência'}]:s.people;
 const subject=(s,id)=>subjects(s).find(p=>p.id===id);
 const all=(s,m)=>subjects(s).every(p=>L.find(s,p.id,m));
 const needsReference=s=>s.people.every(p=>L.expected(s,p.id)==='aa');
 const complete=s=>s.mode&&all(s,'dna.HBB')&&(!needsReference(s)||s.reference)&&subjects(s).every(p=>s.decisions[p.id]===L.expected(s,p.id));
 const fields={open:['mode'],hypothesis:['choice'],demo:[],reference:[],exam:['subjectId','method'],care:['subjectId','choice','evidenceIds']};
 function shape(s,e){const keys=e&&typeof e==='object'&&!Array.isArray(e)&&Object.hasOwn(fields,e.type)?fields[e.type]:null;if(!keys||Object.keys(e).length!==keys.length+2||keys.some(k=>!Object.hasOwn(e,k))||e.id!=='a'+(s.events.length+1)||s.events.length>=500)throw Error('Evento inválido ou limite atingido.');}
 function guard(s,e){shape(s,e);if(e.type==='open'){if(s.mode||!['quick','clinical','free'].includes(e.mode))throw Error('Modo inválido.');return;}
  if(!s.mode)throw Error('Abra a investigação.');if(complete(s))throw Error('Investigação já concluída.');
  if(e.type==='hypothesis'){if(!Number.isInteger(e.choice)||!R.hypotheses[e.choice])throw Error('Hipótese inválida.');return;}
  if(e.type==='demo'){if(s.demonstrated||!s.people.every(p=>L.find(s,p.id,'hemoglobin.pattern')))throw Error('Observe as hemoglobinas primeiro.');return;}
  if(e.type==='reference'){if(s.reference||!needsReference(s))throw Error('Referência não necessária ou já aberta.');return;}
  const p=subject(s,e.subjectId);if(!p)throw Error('Pessoa incorreta.');
  if(e.type==='exam'){if(!R.METHODS.includes(e.method)||L.find(s,p.id,e.method))throw Error('Método inválido ou já registrado.');if(s.mode!=='quick'&&s.hypothesis===null)throw Error('Escolha uma hipótese primeiro.');if(e.method==='dna.HBB'&&(!s.demonstrated||!L.find(s,p.id,'hemoglobin.pattern')))throw Error('Observe o padrão e a demonstração antes do DNA.');return;}
  if(e.type==='care'){if(!all(s,'dna.HBB')||(needsReference(s)&&!s.reference)||s.decisions[p.id])throw Error('Conclua as leituras antes do cuidado.');const required=R.METHODS.map(m=>L.key(p.id,m));if(!L.expected(s,p.id)||e.choice!==L.expected(s,p.id)||!Array.isArray(e.evidenceIds)||e.evidenceIds.length!==2||new Set(e.evidenceIds).size!==2||!required.every(id=>e.evidenceIds.includes(id)))throw Error('Revise a interpretação e selecione as duas evidências desta pessoa.');}
 }
 async function apply(s,e,exam){guard(s,e);let n={...s,events:[...s.events,JSON.parse(JSON.stringify(e))]};if(e.type==='open')n.mode=e.mode;else if(e.type==='hypothesis')n.hypothesis=e.choice;else if(e.type==='demo')n.demonstrated=true;else if(e.type==='reference')n.reference=true;else if(e.type==='care')n.decisions={...s.decisions,[e.subjectId]:e.choice};else if(e.type==='exam'){const p=subject(s,e.subjectId),{name,...descriptor}=p;const result=await exam({caseId:R.CASE,subject:descriptor,method:e.method,arg:'read',requestId:e.id,ruleVersion:R.RULE});n.evidence=[...s.evidence,L.check(result,p,e.method,e.id)];}return n;}
 return {blank,subjects,subject,all,needsReference,complete,apply,guard};
})();
if(typeof module!=='undefined')module.exports=CaseSession;
