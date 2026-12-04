'use strict';
// UX23: one immutable family; shared proven specimen and comparison rules.
const Journey=(()=>{
 const blank=()=>({lab:PublicLab.blank(),visited:false,aboGuesses:{}});
 function apply(s,e,people){
  if(!e||typeof e!=='object'||Array.isArray(e))throw Error('Ação inválida');
  if(e.type==='observe'){
   if(Object.keys(e).length!==2||!people.some(p=>p.id===e.person))throw Error('Pessoa inválida');
   let l=s.lab;const send=x=>{l=PublicLab.apply(l,x,people)};
   send({type:'collect',person:e.person});send({type:'prepare',sample:PublicLab.blood(l,e.person).id});send({type:'read',sample:PublicLab.dna(l,e.person).id});
   return {...s,lab:l};
  }
  if(e.type==='abo'){
   if(Object.keys(e).length!==3||!people.some(p=>p.id===e.person)||!['A','B'].includes(e.reagent))throw Error('Amostra ou reagente inválido.');
   if(aboReaction(s,e.person,e.reagent))return s;
   let l=PublicLab.apply(s.lab,{type:'collect',person:e.person},people),sample=PublicLab.blood(l,e.person).id;
   let ledger=Specimens.dispatch(l.ledger,{type:'mount',sample,station:'abo'},people);
   ledger=Specimens.dispatch(ledger,{type:'read',sample,method:'abo',arg:e.reagent},people);
   ledger=Specimens.dispatch(ledger,{type:'unmount'},people);
   return {...s,lab:{...l,ledger}};
  }
  if(e.type==='aboGuess'){
   if(Object.keys(e).length!==3||!people.some(p=>p.id===e.person)||!['A','B','AB','O'].includes(e.group)||!aboGroup(s,e.person))throw Error('Observe as duas reações primeiro.');
   return {...s,aboGuesses:{...s.aboGuesses,[e.person]:e.group}};
  }
  if(e.type==='visit'){if(Object.keys(e).length!==1||people.length!==2||!people.every(p=>observation(s,p)))throw Error('Investigue os dois irmãos primeiro.');return {...s,visited:true};}
  if(e.type==='allele'){if(Object.keys(e).length!==3)throw Error('Ação inválida');return {...s,lab:PublicLab.apply(s.lab,{type:'refAllele',slot:e.slot,allele:e.allele},people)};}
  if(e.type==='platelet'){if(Object.keys(e).length!==2)throw Error('Ação inválida');return {...s,lab:PublicLab.apply(s.lab,e,people)};}
  throw Error('Ação inválida');
 }
 function aboReaction(s,id,reagent){return s.lab.ledger.results.find(r=>r.person===id&&r.method==='abo'&&r.arg===reagent)||null;}
 function aboGroup(s,id){let x=PublicLab.blood(s.lab,id);return x?Specimens.aboResult(s.lab.ledger,x.id):null;}
 function aboConfirmed(s,id){let g=aboGroup(s,id);return !!g&&s.aboGuesses[id]===g;}
 function observation(s,p){return PublicLab.evidence(s.lab,p.id)?Consultation.observation(p,'cyp'):null;}
 function reference(s){return Consultation.observation({id:'reference',panel:{CYP2C19:s.lab.ref}},'cyp');}
 function conclusion(s,ps){if(ps.length!==2||!s.visited||!ps.every(p=>observation(s,p)))return null;let q=Consultation.newPair(...ps.map(p=>p.id));q.observed.cyp=ps.map(p=>p.id);return Consultation.compare(q,'cyp',ps);}
 function replay(events,people){if(!Array.isArray(events)||events.length>300)throw Error('Histórico inválido');return events.reduce((s,e)=>apply(s,e,people),blank());}
 return {blank,apply,observation,reference,conclusion,replay,aboReaction,aboGroup,aboConfirmed};
})();
// Pinch releases on same target only, requires neutral after missing/stale data or UI transition.
class PinchGate{
 constructor(){this.reset();}
 reset(){this.armed=false;this.down=false;this.anchor=null;this.openCount=0;this.closedCount=0;}
 feed(frame,target){if(!frame||!frame.present||!Number.isFinite(frame.ratio)){this.reset();return null;}
  if(frame.ratio>=.43){this.closedCount=0;this.openCount++;if(this.down){let a=this.anchor;this.down=false;this.anchor=null;this.armed=false;this.openCount=1;return a&&target===a?a:null;}if(this.openCount>=2)this.armed=true;return null;}
  this.openCount=0;if(frame.ratio<=.27&&this.armed&&!this.down){if(++this.closedCount>=2){this.down=true;this.anchor=target;this.closedCount=0;}}else if(!this.down)this.closedCount=0;
  if(this.down&&target!==this.anchor)this.anchor=null;return null;
 }
}
if(typeof module!=='undefined'){global.PublicLab=require('./public-model.js');global.Consultation=require('./consult-r16.js');module.exports={Journey,PinchGate};}
