'use strict';
const assert=require('node:assert/strict'),M=require('../lab/web/mission.js'),N=require('../lab/web/nexo-3d.js');
let checks=0;const eq=(a,b)=>{assert.deepEqual(a,b);checks++};const ok=(a)=>{assert(a);checks++};
const classes=['lento','intermediário','normal','rápido','ultrarrápido'];const labels=['Muito reduzida','Reduzida','Habitual','Habitual ou aumentada','Aumentada'];
for(let i=0;i<classes.length;i++){const o=Object.freeze({class:classes[i],alleles:'test'});eq(M.medicineDisplay(o,false),null);eq(M.medicineDisplay(null,true),null);eq(M.medicineDisplay(o,true).label,labels[i]);ok(typeof M.medicineDisplay(o,true).tone==='string');eq(o.alleles,'test');}
assert.throws(()=>M.medicineDisplay({class:'invalid'},true));checks++;
for(const done of [true,false]){const a=M.liverArt(0,done),b=M.liverArt(1,done);eq(a.replaceAll(/-(0)(?=["\)])/g,'-1'),b);ok(a.includes(`class="r81-route-output" opacity="${done?1:0}"`));ok(a.includes('Forma ativa')&&a.includes('Forma inativa'));ok(!a.includes('%'));} // identical symbols; no inferred numbers
assert.throws(()=>M.liverArt(2,true));checks++;
const a=N.profile('point','same',{target:'well-0-A'}),b=N.profile('point','same',{target:'well-0-B'}),c=N.profile('point','same',{target:'well-1-A'});ok(b.gaze>a.gaze&&b.yaw>a.yaw);ok(c.pitch<a.pitch);eq(N.profile('curious','same').pitch,0);eq(new Set([a.key,b.key,c.key]).size,3);
console.log(JSON.stringify({status:'pass',checks,classes:classes.length}));
