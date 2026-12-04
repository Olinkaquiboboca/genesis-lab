'use strict';
/* Pure visitor route. No action is performed by the guide: all evidence remains
   in Journey, and the visitor must explicitly conduct every experiment. */
const VisitorGuide=(()=>{
 function pendingPerson(s,people,preferred=0){if(people.length!==2)return -1;const order=preferred===1?[1,0]:[0,1];return order.find(i=>!Journey.aboConfirmed(s,people[i].id))??-1;}
 function plan(s,people,scene,tab,drug,preferred=0){
  const ready=people.length===2,abo=ready&&people.every(p=>Journey.aboConfirmed(s,p.id)),cyp=ready&&!!Journey.conclusion(s,people);
  const next=(step,copy,targets=[],forward=null)=>({step,copy,targets,forward,abo,cyp});
  if(scene==='welcome')return next(1,'Escolha uma contribuição paterna e uma materna. Depois forme os irmãos.',['birth']);
  if(!ready)return next(1,'Forme uma família para investigar.');
  if(scene==='family'){
   if(abo&&cyp)return next(5,'Você reuniu as duas evidências. Compare as descobertas ou reveja uma investigação.',['forward']);
   const targets=[...(!abo?['choose-abo']:[]),...(!cyp?['follow']:[])];
   return next(abo||cyp?3:2,abo||cyp?'Falta uma investigação. Você também pode rever a que concluiu.':'Escolha a pergunta que desperta sua curiosidade. As duas investigações usam a mesma família.',targets);
  }
  if(scene==='abo'){
   for(let i of (preferred===1?[1,0]:[0,1])){const p=people[i];if(Journey.aboConfirmed(s,p.id))continue;
    for(const r of ['A','B'])if(!Journey.aboReaction(s,p.id,r))return next(2,`Aplique anti-${r} na amostra de ${p.name}. Observe se as hemácias se agrupam.`,[`well-${i}-${r}`]);
    const wrong=!!s.aboGuesses[p.id];return next(2,`${wrong?'Reveja as reações. ':''}Anti-A detecta A; anti-B detecta B. Ambos: AB. Nenhum: O.`,['A','B','AB','O'].map(g=>`guess-${i}-${g}`));
   }return next(2,'Os dois grupos foram identificados. Avance para o medicamento.',['forward'],'med');
  }
  if(scene==='experiment'&&tab==='platelets'){
   const p=s.lab.platelet;
   if(!p.adp&&!p.blocked)return next(3,'Envie o sinal ADP e observe as duas referências.',['adp']);
   if(!p.blocked)return next(3,'Aplique o metabólito ativo somente na referência B.',['metabolite']);
   if(!p.adp)return next(3,'Envie ADP novamente. Compare o que ocorre na referência B.',['adp']);
   return next(3,'O metabólito ativo inibe a via P2Y12. Investigue agora o DNA.',['forward'],'genes');
  }
  if(scene==='experiment'&&tab==='genes'){
   for(let i=0;i<2;i++)if(!Journey.observation(s,people[i]))return next(4,`Investigue o DNA de ${people[i].name}.`,[`read-${i}`]);
   if(!drug)return next(4,'Introduza o medicamento no modelo e compare as previsões.',['drug']);
   return next(4,'O gene influencia a ativação, mas não determina sozinho a resposta clínica.',['forward'],'summary');
  }
  if(scene==='summary')return next(5,'DNA, ambiente e contexto de saúde orientam a avaliação individual.',['forward']);
  return next(5,'Explore livremente ou retome a visita.');
 }
 function cases(s,people){
  const ready=people.length===2;
  const abo=ready&&people.every(p=>Journey.aboConfirmed(s,p.id)), cyp=ready&&!!Journey.conclusion(s,people);
  const aboStarted=ready&&people.some(p=>['A','B'].some(r=>Journey.aboReaction(s,p.id,r)));
  const cypStarted=ready&&(s.lab.platelet.adp||s.lab.platelet.blocked||people.some(p=>Journey.observation(s,p)));
  const status=(done,started)=>done?'done':started?'started':'new';
  return {abo:status(abo,aboStarted),cyp:status(cyp,cypStarted),completed:Number(abo)+Number(cyp)};
 }
 return {plan,cases,pendingPerson};
})();
if(typeof module!=='undefined'){global.Journey=require('./ux23-model.js').Journey;module.exports=VisitorGuide;}
