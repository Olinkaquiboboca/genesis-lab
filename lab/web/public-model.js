'use strict';
// Public exhibit state. All biological results come from the existing engine/ledger.
const PublicLab = (() => {
 const gene='CYP2C19';
 const blank=()=>({ledger:Specimens.blank(),slots:[null,null],ref:['*1','*1'],drug:false,report:false,platelet:{blocked:false,adp:false}});
 const get=(s,id)=>s.ledger.results.find(r=>r.id===id&&r.method==='dna'&&r.gene===gene);
 const blood=(s,p)=>s.ledger.samples.find(x=>x.person===p&&x.kind==='blood');
 const dna=(s,p)=>s.ledger.samples.find(x=>x.person===p&&x.kind==='dna');
 const evidence=(s,p)=>Specimens.evidence(s.ledger,p,gene);
 function apply(s,e,people){
  if(!e||typeof e!=='object'||Array.isArray(e))throw Error('Ação inválida.');
  const fields={collect:['person'],prepare:['sample'],read:['sample'],place:['slot','token'],remove:['slot'],drug:['on'],refAllele:['slot','allele'],platelet:['action'],deliver:[]};
  if(!Object.hasOwn(fields,e.type)||Object.keys(e).length!==fields[e.type].length+1||!fields[e.type].every(k=>Object.hasOwn(e,k)))throw Error('Ação inválida.');
  let n={...s,slots:[...s.slots],ref:[...s.ref],platelet:{...s.platelet}}, l=s.ledger;
  const send=x=>{l=Specimens.dispatch(l,x,people);};
  if(e.type==='collect'){if(!people.some(p=>p.id===e.person))throw Error('Pessoa não identificada.');if(!blood(s,e.person))send({type:'collect',person:e.person});}
  if(e.type==='prepare'){let x=Specimens.find(l,e.sample);if(!x||x.kind!=='blood')throw Error('O preparador recebe sangue virtual, não DNA ou resultados.');if(!dna(s,x.person))send({type:'extract',sample:x.id});}
  if(e.type==='read'){let x=Specimens.find(l,e.sample);if(!x||x.kind!=='dna')throw Error('O leitor recebe DNA preparado.');if(!evidence(s,x.person)){send({type:'mount',sample:x.id,station:'dna'});send({type:'read',sample:x.id,method:'dna',arg:gene});send({type:'unmount'});}}
  if(e.type==='place'){
   if(![0,1].includes(e.slot)||!people[e.slot])throw Error('Posição inválida.');
   let r=get(s,e.token);if(e.token==='reference'&&s.slots[1-e.slot]==='reference')throw Error('Há apenas um cartão de referência. Retire-o antes de mover.');if(e.token!=='reference'&&(!r||r.person!==people[e.slot].id))throw Error('Este resultado pertence a outra pessoa. Use o suporte identificado.');
   n.slots[e.slot]=e.token;n.report=false;
  }
  if(e.type==='remove'){if(![0,1].includes(e.slot))throw Error('Posição inválida.');n.slots[e.slot]=null;n.report=false;}
  if(e.type==='drug'){if(typeof e.on!=='boolean')throw Error('Condição inválida.');if(e.on&&!n.slots.some(Boolean))throw Error('Coloque um resultado ou referência antes de inserir a molécula.');n.drug=e.on;n.report=false;}
  if(e.type==='refAllele'){if(![0,1].includes(e.slot)||!['*1','*2','*17'].includes(e.allele))throw Error('Haplótipo de referência inválido.');n.ref[e.slot]=e.allele;}
  if(e.type==='platelet'){if(!['adp','metabolite','reset'].includes(e.action))throw Error('Operação inválida no modelo de referência.');if(e.action==='reset')n.platelet={blocked:false,adp:false};else if(e.action==='adp')n.platelet.adp=true;else {n.platelet.blocked=true;n.platelet.adp=false;}}
  n.ledger=l;
  if(e.type==='deliver'){if(!ready(n,people))throw Error('Compare os dois resultados individuais com a molécula presente.');n.report=true;}
  return n;
 }
 function ready(s,people){return people.length===2&&s.drug&&s.slots.every((x,i)=>get(s,x)?.person===people[i].id);}
 function lane(s,i,people){const token=s.slots[i];if(!token)return null;if(token==='reference')return {...Consultation.observation({id:'reference',panel:{CYP2C19:s.ref}},'cyp'),name:'Referência',reference:true};const r=get(s,token),p=people.find(p=>p.id===r?.person);if(!p)return null;const o=Consultation.observation(p,'cyp');return {...o,name:p.name,reference:false,id:r.id};}
 function comparison(s,people){if(!ready(s,people))return null;let q=Consultation.newPair(...people.map(p=>p.id));q.observed.cyp=people.map(p=>p.id);return Consultation.compare(q,'cyp',people);}
 function replay(events,people){if(!Array.isArray(events)||events.length>120)throw Error('Histórico inválido.');return events.reduce((s,e)=>apply(s,e,people),blank());}
 function functional(c){const map={'intermediário':'reduzida','lento':'muito reduzida','normal':'habitual','rápido':'habitual ou aumentada','ultrarrápido':'aumentada'};if(!Object.hasOwn(map,c))throw Error('Classe inválida');return map[c];}
 return {blank,apply,replay,ready,lane,comparison,functional,blood,dna,evidence,get};
})();
if(typeof module!=='undefined'){global.Consultation=require('./consult-r16.js');global.Specimens=require('./ledger-r18.js');module.exports=PublicLab;}
