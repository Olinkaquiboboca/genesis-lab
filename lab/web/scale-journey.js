'use strict';
// Read-only route through biological representations. No specimen writes or extra inference.
const ScaleJourney=(()=>{
 const stops=[['Pessoa','Organismo'],['Sangue','Amostra virtual'],['Hemácia','Célula madura'],['Membrana','Superfície celular'],['Açúcares','Determinantes ABO'],['Medula','Precursor nucleado'],['Gene ABO','DNA e enzimas'],['Cuidado','Evidência clínica']];
 // Presentation only: a change of viewpoint is not always magnification.
 const atmospheres=['organism','blood','cell','membrane','glycan','marrow','gene','care'];
 const links=[['Coletar a amostra','Voltar à pessoa','sample'],['Isolar uma hemácia','Voltar ao campo sanguíneo','zoom'],['Aproximar a superfície','Voltar à hemácia','zoom'],['Observar os açúcares','Voltar à membrana','zoom'],['Mudar para a célula precursora','Voltar aos açúcares da hemácia','branch'],['Investigar a herança no precursor','Voltar à célula precursora','model'],['Interpretar as evidências','Voltar à explicação genética','clinical']];
 function presentation(previous,current){
  if(!Number.isInteger(current)||!stops[current])throw Error('Escala inválida.');
  if(previous!==null&&(!Number.isInteger(previous)||!stops[previous]))throw Error('Origem inválida.');
  const base={theme:atmospheres[current],kind:'still',label:'Ponto de vista atual',direction:'none'};
  if(previous===null)return {...base,kind:'entry',label:'Início da exploração'};
  if(previous===current)return base;
  if(Math.abs(current-previous)!==1)return {...base,kind:'jump',label:'Mudar de ponto de vista'};
  const forward=current>previous,[next,back,kind]=links[Math.min(current,previous)];
  return {...base,kind,label:forward?next:back,direction:kind==='zoom'?(forward?'in':'out'):'none'};
 }
 function open(state,people,i=0){if(!Number.isInteger(i)||!people[i]||people.length!==2||!people.every(p=>Journey.aboConfirmed(state,p.id)))throw Error('Conclua as duas tipagens.');return {person:i,step:0};}
 function move(route,event){if(!route||!Number.isInteger(route.step)||route.step<0||route.step>=stops.length||![0,1].includes(route.person))throw Error('Rota inválida.');if(event.type==='person'&&[0,1].includes(event.value))return {...route,person:event.value};if(event.type==='step'&&Number.isInteger(event.value)&&event.value>=0&&event.value<stops.length)return {...route,step:event.value};throw Error('Destino inválido.');}
 function model(state,people,route){open(state,people,route.person);move(route,{type:'step',value:route.step});const p=people[route.person],group=Journey.aboGroup(state,p.id),pair=p.origins.ABO;const father=pair.find(o=>o.origin==='paterna').allele,mother=pair.find(o=>o.origin==='materna').allele;if(ABOInheritance.group([father,mother])!==group)throw Error('Inconsistência ABO.');return {name:p.name,group,father,mother,determinants:ABOSurface.inspect(ABOSurface.blank(group)).antigens,enzymes:[...new Set([father,mother].filter(x=>x!=='O'))],reactions:['A','B'].map(r=>({reagent:r,positive:Journey.aboReaction(state,p.id,r).positive})),step:route.step};}
 function copy(m){const label=m.determinants.join(' e '),enz=m.enzymes.join(' e ');return [
 ['Uma pessoa, uma combinação','Os irmãos pertencem à mesma família, mas cada concepção combina cópias genéticas de forma independente. Vamos seguir a amostra de '+m.name+'.','Seguir a amostra','O personagem é ilustrativo; a aparência não foi prevista pelo painel.'],
 ['O que existe no sangue?','O sangue reúne plasma, hemácias, leucócitos e plaquetas. Na tipagem direta, o alvo são as hemácias.','Selecionar uma hemácia','Campo ilustrativo: abundâncias, tamanhos relativos e movimento não são quantitativos.'],
 ['Uma célula sem núcleo','A hemácia madura humana é bicôncava, transporta oxigênio e não tem núcleo. Os antígenos ABO ficam na sua superfície.','Ampliar a superfície','Diâmetro típico de uma hemácia: cerca de 7–8 µm. A imagem não é uma micrografia.'],
 ['Na face externa da membrana','Os determinantes ABO são estruturas de carboidratos associadas a moléculas da superfície. O grupo '+m.group+' apresenta '+label+' neste modelo.','Ampliar os açúcares','Corte esquemático; não representa a densidade de antígenos nem a composição completa da membrana.'],
 ['A diferença está no açúcar terminal',m.group==='O'?'No grupo O usual, o precursor H não recebe a adição A ou B.':m.group==='AB'?'No grupo AB usual, encontram-se os determinantes A e B.':'No grupo '+m.group+', a enzima correspondente modifica o precursor H.','Ir à origem na medula','Fragmentos terminais SNFG: círculo amarelo = Gal; quadrado amarelo = GalNAc; triângulo vermelho = Fuc; quadrado azul = GlcNAc.'],
 ['Mudamos de célula, não de zoom','Antes de amadurecer, uma célula precursora eritroide na medula óssea possui núcleo. O núcleo é expulso, formando um reticulócito que amadurece em hemácia. Investigamos a origem genética na célula precursora.','Explorar o DNA do precursor','Esquema de maturação, não um corte anatômico ou uma escala temporal real.'],
 ['Do gene à superfície',`Uma cópia ${m.father} veio do pai e uma ${m.mother} da mãe. ${enz?'A atividade enzimática '+enz+' modifica H.':'As cópias O usuais não fornecem atividade ABO funcional; H permanece.'} Assim a herança ajuda a explicar o grupo ${m.group}.`,'Voltar ao resultado clínico','Modelo ABO usual, sem variantes raras ou deficiência de FUT1. Alelos são rótulos, não sequências de DNA.'],
 ['Da evidência ao cuidado',`A tipagem virtual de ${m.name} identificou o grupo ${m.group}. A interpretação depende das duas reações observadas. Na prática, outros exames e protocolos são necessários para uma transfusão segura.`,'Retornar à tipagem','Não é teste clínico, diagnóstico, indicação de transfusão ou avaliação de compatibilidade.']][m.step];}
 return {stops,open,move,model,copy,presentation};
})();
if(typeof module!=='undefined')module.exports=ScaleJourney;
