'use strict';
const assert=require('node:assert/strict'),H=require('../lab/web/hepatic-lab.js');let checks=0;const check=x=>{assert.ok(x);checks++;};
for(const level of ['tissue','cell']){
 const scene=H.geometry({level}),base=JSON.stringify(scene.objects);
 for(let step=0;step<3;step++){
  for(let k=0;k<=100;k++){
   const f=H.sample(level,step,k/100),objects=H.animateObjects(scene.objects,f);
   check(f.p.every(Number.isFinite)&&f.xy.every(Number.isFinite));check(f.xy[0]>=0&&f.xy[0]<=610&&f.xy[1]>=0&&f.xy[1]<=340);
   check(objects.length===scene.objects.length+(f.type===2?2:1));check(new Set(objects.map(x=>x.id)).size===objects.length);
   check(objects.every(o=>o.p.every(Number.isFinite)&&o.stretch.every(x=>x>0)));check(JSON.stringify(scene.objects)===base);
   check(H.overlay(f).includes('r67-token')&&H.overlay(f).includes(f.css));
   if(level==='tissue'){check(f.type===0);check(step===0?Math.abs(f.p[1])<.1:f.p[1]>=0&&f.p[1]<=.85);check(objects.filter(o=>o.kind==='rbc').every(o=>Math.abs(o.p[0])<=2.35&&Math.abs(o.p[1])<.06));}
   if(level==='cell')check(f.type===Math.max(0,step-(k<68?1:0)));
  }
  if(step<2){check(H.sample(level,step,1).p.every((v,i)=>Math.abs(v-H.sample(level,step+1,0).p[i])<1e-9));check(H.sample(level,step,1).xy.every((v,i)=>Math.abs(v-H.sample(level,step+1,0).xy[i])<1e-9));}
 }
 check(H.animateObjects(scene.objects,null)===scene.objects);check(H.overlay(null)==='');check(H.quiz[level].choices.length===2&&H.quiz[level].correct>=0&&H.quiz[level].correct<2);
}
for(const args of [['organ',0,0],['cell',3,0],['cell',.5,0],['cell',0,NaN]]){assert.throws(()=>H.sample(...args));checks++;}
check(H.sample('cell',0,-1).t===0);check(H.sample('cell',0,2).t===1);
console.log(JSON.stringify({status:'pass',checks,scope:'finite samples, geometry immutability, unique markers, path continuity, symbolic states, bounds and invalid input'},null,2));
