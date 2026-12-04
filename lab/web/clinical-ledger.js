'use strict';
const ClinicalLedger=(()=>{
 const R=typeof module!=='undefined'?require('./case-registry.js'):CaseRegistry;
 const key=(subject,method)=>subject+'|'+method;
 const find=(s,subject,method)=>s.evidence.find(e=>e.id===key(subject,method));
 function check(e,subject,method,requestId){
  if(!e||e.id!==key(subject.id,method)||e.subjectId!==subject.id||e.caseId!==R.CASE||e.method!==method||e.requestId!==requestId||e.eventId!==requestId||e.ruleVersion!==R.RULE||e.sampleId!==subject.id+(method==='dna.HBB'?'::dna':'::blood'))throw Error('Resposta não corresponde à amostra.');
  const kind=subject.kind==='reference'?'scripted_exam':method==='dna.HBB'?'panel_fact':'panel_inference';if(e.kind!==kind||!Array.isArray(e.limits)||!e.limits.includes('not_measured')||!Array.isArray(e.sourceIds)||!e.sourceIds.includes('F2'))throw Error('Proveniência inválida.');
  const r=e.result;if(method==='hemoglobin.pattern'){if(![['HbA'],['HbA','HbS'],['HbS']].some(x=>JSON.stringify(x)===JSON.stringify(r?.pattern)))throw Error('Padrão inválido.');}else {if(!Array.isArray(r?.alleles)||!['AA','AS','SS'].includes(r.alleles.join(''))||!Array.isArray(r.origins))throw Error('Painel inválido.');if(subject.kind==='family'&&(r.origins.length!==2||!['paterna','materna'].every((o,i)=>r.origins.some(x=>x.origin===o&&x.parent_id===subject.parents[i]&&['A','S'].includes(x.allele)))||r.origins.map(x=>x.allele).sort().join('')!==r.alleles.join('')))throw Error('Origem parental incompatível.');if(subject.kind==='reference'&&r.origins.length)throw Error('Referência sem pais da família.');}
  return e;
 }
 function expected(s,id){const d=find(s,id,'dna.HBB'),h=find(s,id,'hemoglobin.pattern');if(!d||!h)return null;const g=d.result.alleles.join('');const p={AA:['HbA'],AS:['HbA','HbS'],SS:['HbS']}[g];return JSON.stringify(h.result.pattern)===JSON.stringify(p)?g.toLowerCase():null;}
 return {key,find,check,expected};
})();
if(typeof module!=='undefined')module.exports=ClinicalLedger;
