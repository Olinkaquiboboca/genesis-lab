'use strict';
// P2: replayable educational specimen chain. Raw results are never restored from storage.
const Specimens=(()=>{
 const GENES=['CYP2C19','OCA2','G6PD','ABO','HBB'];
 const METHODS={micro:'Microscópio',dna:'Leitura do painel',abo:'Tipagem ABO',hbb:'Hemoglobinas'};
 const TOPICS={CYP2C19:'cyp',OCA2:'oca',G6PD:'g6'};
 const blank=()=>({events:[],samples:[],results:[],mounted:null,station:null});
 const find=(s,id)=>s.samples.find(x=>x.id===id);
 const person=(people,id)=>people.find(p=>p.id===id);
 const compatible=(sample,station)=>!!sample&&((sample.kind==='dna'&&station==='dna')||(sample.kind==='blood'&&['micro','abo','hbb'].includes(station))||(sample.kind==='reference'&&station==='micro'));
 function resultFor(p,method,arg){
  if(method==='dna'){
   if(!GENES.includes(arg))throw Error('Gene fora do painel.');
   const a=arg==='G6PD'?p.G6PD:p.panel[arg];if(!Array.isArray(a)||!a.length)throw Error('Painel indisponível.');
   const topic=TOPICS[arg];const obs=topic?Consultation.observation(p,topic):null;
   const origins=p.origins?.[arg];if(!Array.isArray(origins)||origins.length!==a.length)throw Error('Origem indisponível.');
   return {gene:arg,label:obs?.label||a.join('/'),alleles:obs?.alleles||a.join('/'),origins:origins.map(x=>({origin:x.origin,allele:x.allele,parent_id:x.parent_id})),limit:topic?Consultation.topics[topic].missing:'Resultado do painel fictício; não é sequenciamento ou diagnóstico clínico.'};
  }
  if(method==='abo'){
   if(!['A','B'].includes(arg))throw Error('Reagente inválido.');const a=p.panel.ABO;if(!Array.isArray(a)||a.length!==2||a.some(x=>!['A','B','O'].includes(x)))throw Error('ABO inválido.');return {gene:'ABO',positive:a.includes(arg),label:a.includes(arg)?'Aglutinação esperada':'Sem aglutinação esperada',limit:'Modelo ABO usual com FUT1 funcional; não determina compatibilidade transfusional.'};
  }
  if(method==='hbb'){
   if(arg!=='read'||!['AA','AS','SS'].includes(p.genotype))throw Error('Hemoglobinas inválidas.');return {gene:'HBB',label:[p.genotype.includes('A')?'HbA':null,p.genotype.includes('S')?'HbS':null].filter(Boolean).join(' + '),limit:'Padrão qualitativo esperado no modelo A/S, adulto sem transfusão recente; não é exame medido.'};
  }throw Error('Método não produz evidência individual.');
 }
 function apply(s,e,people){
  if(!e||typeof e!=='object'||Array.isArray(e))throw Error('Evento inválido.');
  if(e.type==='collect'){
   if(!person(people,e.person))throw Error('Pessoa inexistente.');
   if(s.samples.some(x=>x.person===e.person&&x.kind==='blood'))throw Error('Amostra já coletada.');
   s.samples.push({id:'S'+(s.samples.length+1),kind:'blood',person:e.person,parent:null});
  }else if(e.type==='reference'){
   if(s.samples.some(x=>x.kind==='reference'))throw Error('Referência já disponível.');
   s.samples.push({id:'S'+(s.samples.length+1),kind:'reference',person:null,parent:null});
  }else if(e.type==='extract'){
   const x=find(s,e.sample);if(!x||x.kind!=='blood'||!person(people,x.person))throw Error('Use sangue virtual de uma pessoa.');
   if(s.samples.some(y=>y.parent===x.id&&y.kind==='dna'))throw Error('Derivado já disponível.');
   s.samples.push({id:'S'+(s.samples.length+1),kind:'dna',person:x.person,parent:x.id});
  }else if(e.type==='mount'){
   const x=find(s,e.sample);if(!compatible(x,e.station))throw Error('Amostra incompatível com o instrumento.');s.mounted=x.id;s.station=e.station;
  }else if(e.type==='unmount'){
   if(!s.mounted)throw Error('Não há amostra montada.');s.mounted=null;s.station=null;
  }else if(e.type==='read'){
   const x=find(s,s.mounted);if(!x||e.sample!==x.id||e.method!==s.station||!compatible(x,e.method))throw Error('Amostra não montada neste instrumento.');
   if(e.method==='micro')throw Error('Ilustração de referência não é evidência da pessoa.');
   const p=person(people,x.person);if(!p)throw Error('Pessoa inexistente.');
   if(s.results.some(r=>r.sample===x.id&&r.method===e.method&&r.arg===e.arg))throw Error('Resultado já registrado.');
   const r=resultFor(p,e.method,e.arg);s.results.push({id:'E'+(s.results.length+1),sample:x.id,person:x.person,method:e.method,arg:e.arg,type:'inferência educativa do painel',...r});
  }else throw Error('Evento desconhecido.');
 }
 const fields={collect:['type','person'],reference:['type'],extract:['type','sample'],mount:['type','sample','station'],unmount:['type'],read:['type','sample','method','arg']};
 function replay(events,people){if(!Array.isArray(events)||events.length>300)throw Error('Histórico inválido.');const s=blank();for(const e of events){const keys=fields[e?.type];if(!keys||Object.keys(e).length!==keys.length||keys.some(k=>typeof e[k]!=='string'||e[k].length>100))throw Error('Formato de evento inválido.');apply(s,e,people);s.events.push({...e})}return s}
 function dispatch(s,e,people){if(e?.type==='mount'&&Object.keys(e).length===3&&s.mounted===e.sample&&s.station===e.station)return s;return replay([...s.events,e],people)}
 function evidence(s,personId,gene){return s.results.find(r=>r.person===personId&&r.method==='dna'&&r.gene===gene)||null}
 function aboResult(s,id){const a=s.results.find(r=>r.sample===id&&r.method==='abo'&&r.arg==='A'),b=s.results.find(r=>r.sample===id&&r.method==='abo'&&r.arg==='B');return a&&b?(a.positive?(b.positive?'AB':'A'):(b.positive?'B':'O')):null}
 return {GENES,METHODS,TOPICS,blank,find,compatible,replay,dispatch,evidence,aboResult};
})();
if(typeof module!=='undefined'){global.Consultation=require('./consult-r16.js');module.exports=Specimens;}
