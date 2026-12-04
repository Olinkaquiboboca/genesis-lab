'use strict';
const M7=(()=>{
 const plates=Array.from({length:12},(_,i)=>'P'+String(i+1).padStart(2,'0'));
 const stations={hbb:'Hemoglobinas',anemia:'Diferencial de anemia',dm2:'Diabetes tipo 2',g6pd:'G6PD',cyp:'CYP2C19',abo:'ABO'};
 const tasks={native:'Navegação nativa e CSP',offline:'Inicialização normal após setup, sem rede',screen:'TV 720p/1080p e legibilidade',audio:'Narrações, efeitos e pausa',fallback:'Contingência mouse/teclado',duplicate:'Placa duplicada rejeitada',loss:'Perda da mão cancela ação',resume:'Retomada e troca de família',correct:'Nenhuma evidência atribuída à pessoa errada',soak:'Ensaio de 60 min com visão e 3D ativos (observado)'};
 const gestures={point:'Apontamento',pinch:'Pinça',thumb:'Joinha',drag:'Arraste ABO',two:'Duas pinças',scroll:'Rolagem'};
 const state=()=>({schema:1,checks:{},reviews:{},cases:{},plates:{},resets:{},gestures:[],pilots:[],incidents:[],soak:null});
 const enumOf=(v,values)=>values.includes(v),int=(v,min,max)=>Number.isInteger(v)&&v>=min&&v<=max;
 const exact=(o,keys)=>o&&typeof o==='object'&&!Array.isArray(o)&&Object.keys(o).length===keys.length&&keys.every(k=>Object.hasOwn(o,k));
 function valid(s){if(!exact(s,Object.keys(state()))||s.schema!==1)return false;const obj=(v,keys)=>v&&typeof v==='object'&&!Array.isArray(v)&&Object.keys(v).every(k=>keys.includes(k)&&enumOf(v[k],['pass','fail']));
  if(!obj(s.checks,Object.keys(tasks))||!obj(s.reviews,Object.keys(stations))||!obj(s.cases,Object.keys(stations))||!obj(s.plates,plates.flatMap(p=>[1,2,3].map(i=>p+'-'+i)))||!obj(s.resets,Array.from({length:10},(_,i)=>String(i+1))))return false;
  if(!Array.isArray(s.gestures)||s.gestures.length>10000||!s.gestures.every(x=>exact(x,['kind','attempts','success'])&&Object.hasOwn(gestures,x.kind)&&int(x.attempts,1,10)&&typeof x.success==='boolean'))return false;
  if(!Array.isArray(s.pilots)||s.pilots.length>1000||!s.pilots.every(x=>exact(x,['station','mode','seconds','complete','help','understanding','fun'])&&Object.hasOwn(stations,x.station)&&enumOf(x.mode,['quick','clinical','free'])&&int(x.seconds,1,36000)&&typeof x.complete==='boolean'&&typeof x.help==='boolean'&&enumOf(x.understanding,['yes','partial','no','missing'])&&enumOf(x.fun,['yes','partial','no','missing'])))return false;
  if(!Array.isArray(s.incidents)||s.incidents.length>1000||!s.incidents.every(x=>exact(x,['severity','area','closed'])&&enumOf(x.severity,['P0','P1','P2'])&&enumOf(x.area,['camera','input','screen','science','audio','storage','server','other'])&&typeof x.closed==='boolean'))return false;
  return s.soak===null||!!(exact(s.soak,['duration','samples','candidate'])&&typeof s.soak.candidate==='boolean'&&Number.isFinite(s.soak.duration)&&s.soak.duration>=0&&int(s.soak.samples,1,1000000));}
 function soakSummary(r){if(r?.schema!==1||!Number.isFinite(r.elapsed_seconds)||r.elapsed_seconds<0||!int(r.samples,1,1000000)||!int(r.healthy_samples,0,r.samples)||!int(r.camera_ready_samples,0,r.samples)||!int(r.distinct_ready_sequences,0,r.samples)||!Number.isFinite(r.requested_seconds)||!Number.isFinite(r.interval_seconds)||r.interval_seconds<=0)throw Error('Relatório de ensaio incompatível.');return {duration:r.elapsed_seconds,samples:r.samples,candidate:r.soak_candidate===true&&r.interrupted===false&&r.expected_camera===true&&r.full_requested_duration===true&&r.http_all_ok===true&&r.camera_status_all_ready===true&&r.requested_seconds>=3600&&r.elapsed_seconds>=r.requested_seconds&&r.interval_seconds<=10&&r.healthy_samples===r.samples&&r.camera_ready_samples===r.samples&&r.distinct_ready_sequences>1};}
 const metric=(pass,total,min=total)=>({pass,total,min,ok:total>=min&&pass===total&&total>0});
 function evaluate(s){if(!valid(s))throw Error('Registro incompatível.');const counts=(o,n)=>metric(Object.values(o).filter(v=>v==='pass').length,Object.keys(o).length,n);
  const plate=counts(s.plates,36),reset=counts(s.resets,10),hardware=counts(s.checks,Object.keys(tasks).length),review=counts(s.reviews,6),cases=counts(s.cases,6);
  const gr=s.gestures.length,gpass=s.gestures.filter(g=>g.success&&g.attempts<=2).length,coverage=Object.keys(gestures).every(k=>s.gestures.filter(g=>g.kind===k).length>=5);
  const quick=s.pilots.filter(p=>p.mode==='quick'),qp=quick.filter(p=>p.complete&&!p.help&&p.seconds<=300).length,under=s.pilots.filter(p=>p.understanding==='yes').length,fun=s.pilots.filter(p=>p.fun==='yes').length,n=s.pilots.length;
  const pillars={diagnosis:s.pilots.filter(p=>['hbb','anemia'].includes(p.station)).length,prevention:s.pilots.filter(p=>p.station==='dm2').length,treatment:s.pilots.filter(p=>['g6pd','cyp'].includes(p.station)).length};
  const cohort=Object.values(pillars).every(v=>v>=4),open=s.incidents.filter(i=>!i.closed&&i.severity!=='P2').length;
  const gesture={pass:gpass,total:gr,ok:coverage&&gr>0&&gpass/gr>=.9},time={pass:qp,total:quick.length,ok:quick.length>=12&&qp/quick.length>=.8},learning={pass:under,total:n,ok:cohort&&n>=12&&under/n>=.8};
  const soak=!!s.soak?.candidate;const tech=plate.ok&&reset.ok&&hardware.ok&&cases.ok&&gesture.ok&&soak&&open===0;return {plate,reset,hardware,review,cases,gesture,time,learning,fun:{pass:fun,total:n},pillars,cohort,open,soak,tech,readyForHumanDecision:tech&&review.ok&&time.ok&&learning.ok};}
 return {plates,stations,tasks,gestures,state,valid,soakSummary,evaluate};
})();
if(typeof module!=='undefined')module.exports=M7;
