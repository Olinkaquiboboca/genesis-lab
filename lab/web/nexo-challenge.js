'use strict';
/* R55. Optional, read-only interpretation exercises. No access to write APIs. */
const NexoChallenge=(()=>{
 const question=(id,prompt,visual,choices,correct,explanation,hint)=>({id,prompt,visual,choices,correct,explanation,hint});
 function build(state,people,scope='all'){
  if(people.length!==2)return [];
  const questions=[];
  if(scope!=='cyp'&&people.every(p=>Journey.aboConfirmed(state,p.id))){
   const reactions=people.flatMap(p=>['A','B'].map(reagent=>({person:p.name,personId:p.id,reagent,result:Journey.aboReaction(state,p.id,reagent)})));
   // Use a stable, family-specific sample from all recorded reactions. A negative
   // reaction is just as meaningful as a positive one.
   const observed=reactions.filter(r=>r.result);const familyKey=people.map(p=>p.id).join(':');
   const hash=[...familyKey].reduce((h,c)=>(Math.imul(h,31)+c.charCodeAt(0))>>>0,2166136261);
   const row=observed[hash%observed.length];
   if(row){const {person,personId,reagent,result}=row,positive=!!result.positive;
    questions.push(question('reaction','O que esta reação nos revela?',{kind:'reaction',person,personId,reagent,positive},['O antígeno correspondente está presente.','O antígeno correspondente não foi detectado.'],positive?0:1,positive?`O anti-${reagent} reconheceu o antígeno ${reagent} e aproximou as hemácias. Os grumos são a pista!`:`Sem grumos: no modelo ABO, o antígeno ${reagent} não foi detectado pelo anti-${reagent}.`,'Pense em etiquetas: o anticorpo só reconhece a etiqueta correspondente.'));
   }
   questions.push(question('compatibility','Encontramos duas bolsas com o mesmo grupo ABO. Já podemos garantir compatibilidade?',{kind:'blood',groups:people.map(p=>Journey.aboGroup(state,p.id))},['Não. Ainda precisamos de outros exames.','Sim. O grupo ABO é suficiente.'],0,'O grupo ABO é apenas uma parte da avaliação. RhD, outros antígenos e anticorpos também importam.','Mesmo que duas etiquetas coincidam, o sangue tem muitas outras características.'));
  }
  if(scope!=='abo'&&Journey.conclusion(state,people)){
   questions.push(question('activation','Por que duas pessoas podem ativar o clopidogrel de forma diferente?',{kind:'activation'},['As variantes de genes podem influenciar as enzimas.','O medicamento já chega totalmente ativo em todos.'],0,'O clopidogrel precisa ser transformado. Variantes do CYP2C19 podem influenciar essa ativação no fígado.','Imagine uma fábrica: suas instruções podem influenciar o funcionamento das máquinas.'));
   questions.push(question('clinical','Uma previsão genética igual garante o mesmo efeito do medicamento?',{kind:'clinical'},['Sim. O DNA determina toda a resposta.','Não. A avaliação clínica precisa de outras informações.'],1,'A genética é uma pista, não uma garantia. Saúde, outros medicamentos e muitos outros fatores podem influenciar a resposta.','O DNA é uma parte da história, não a história inteira.'));
  }
  return questions;
 }
 function assess(q,index){if(!q||!Number.isInteger(index)||index<0||index>=q.choices.length)return null;return {correct:index===q.correct,copy:index===q.correct?q.explanation:q.hint};}
 // R56: local model-building activities. A piece is not an experiment until
 // the visitor explicitly places it. No write access to the scientific ledger.
 function assembly(q){
  if(q?.id==='reaction'&&q.visual?.kind==='reaction'&&['A','B'].includes(q.visual.reagent)&&typeof q.visual.positive==='boolean'){
   const r=q.visual.reagent;
   return {kind:'reaction',tiles:[{id:'present',label:`Com antígeno ${r}`,glyph:r},{id:'absent',label:`Sem antígeno ${r}`,glyph:'–'}],slot:'Montar hemácia de referência',instruction:'Escolha uma superfície e compare o modelo com a reação registrada.'};
  }
  if(q?.id==='activation'&&q.visual?.kind==='activation')return {kind:'activation',tiles:[{id:'enzyme',label:'Enzimas no fígado',glyph:'CYP'},{id:'receptor',label:'Receptor na plaqueta',glyph:'P2Y12'}],slot:'Encaixar na etapa de ativação',instruction:'Escolha a peça que participa da transformação. Depois encaixe no caminho.'};
  return null;
 }
 function place(q,key){
  const a=assembly(q);if(!a)return null;const index=a.tiles.findIndex(t=>t.id===key);if(index<0)return null;
  const tile=a.tiles[index];
  if(a.kind==='reaction'){
   const simulated=tile.id==='present',observed=q.visual.positive,correct=simulated===observed;
   return {correct,copy:correct?q.explanation:q.hint,assembly:{kind:a.kind,tile,simulated,observed}};
  }
  const correct=tile.id==='enzyme';return {correct,copy:correct?q.explanation:q.hint,assembly:{kind:a.kind,tile,participates:correct}};
 }
 return {build,assess,assembly,place};
})();
if(typeof module!=='undefined'){global.Journey=require('./ux23-model.js').Journey;module.exports=NexoChallenge;}
