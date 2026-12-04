'use strict';
const CaseStorage=(()=>{
 const R=typeof module!=='undefined'?require('./case-registry.js'):CaseRegistry,S=typeof module!=='undefined'?require('./case-session.js'):CaseSession;
 const KEY='genesis.clinical.v2',LEGACY='genesis.journey.r26.v1';
 async function migrateLegacy(raw,conceive,replay){let d=JSON.parse(raw);if(!d||d.version!==1||!Array.isArray(d.parents)||d.parents.length!==2||!Array.isArray(d.seeds)||d.seeds.length!==2||new Set(d.seeds).size!==2||d.seeds.some(x=>typeof x!=='string'||!(/^[0-9a-f]{32}$/).test(x)))throw Error('Forme uma família válida na visita original primeiro.');const people=await Promise.all(d.seeds.map(seed=>conceive({father:d.parents[0],mother:d.parents[1],seed})));S.blank(people);try{const legacy=replay(d.events,people);return {people,legacy,warning:''};}catch{return {people,legacy:null,warning:'A família foi validada, mas o histórico antigo não pôde ser recuperado; ele permanece intacto.'};}}
 function familyKey(people){return people.map(p=>[p.id,p.seed,p.family.father,p.family.mother]);}
 function encode(s,people,view){return JSON.stringify({version:2,ruleVersion:R.RULE,family:familyKey(people),events:s.events,bookmark:view==='case'?'case':'map'});}
 async function restore(raw,people,exam){let s=S.blank(people);if(!raw)return {state:s,view:'map',warning:''};let d;try{d=JSON.parse(raw);if(d.version!==2||d.ruleVersion!==R.RULE||JSON.stringify(d.family)!==JSON.stringify(familyKey(people))||!Array.isArray(d.events)||d.events.length>500)throw Error('Sessão incompatível.');}catch(e){return {state:s,view:'map',recovery:true,warning:'Histórico clínico incompatível; a família original foi preservada.'};}
  for(const e of d.events){try{s=await S.apply(s,e,exam);}catch(err){return {state:s,view:'map',recovery:true,warning:'Retomada parcial: o último evento válido foi preservado em memória. '+err.message};}}return {state:s,view:d.bookmark==='case'&&s.mode?'case':'map',warning:''};}
 return {KEY,LEGACY,familyKey,migrateLegacy,encode,restore};
})();
if(typeof module!=='undefined')module.exports=CaseStorage;
