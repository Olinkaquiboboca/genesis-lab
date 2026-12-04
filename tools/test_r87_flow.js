'use strict';
const assert=require('node:assert/strict'),M=require('../lab/web/mission');
const people=[{id:'a'},{id:'b'}];
const J={observation:(s,p)=>s.read.includes(p.id),conclusion:s=>s.done};
let checks=0;function eq(actual,expected){assert.deepEqual(actual,expected);checks++}
const phase=(read,done,applied)=>M.medicinePhase({read,done},people,applied,J);
eq(phase([],false,false),{kind:'run'});
eq(phase([],false,true),{kind:'read',i:0});
eq(phase(['a'],false,true),{kind:'read',i:1});
eq(phase(['a','b'],false,true),{kind:'finalize'}); // interrupted between the final reading and the visit
// Migrating old checkpoints: application is still required if only readings were recorded.
eq(phase(['a'],false,false),{kind:'run'});eq(phase(['a','b'],false,false),{kind:'run'});
for(const applied of [true,false])eq(phase(['a','b'],true,applied),{kind:'done'});
for(const profile of ['lento','intermediário','normal','rápido','ultrarrápido']){eq(M.medicineDisplay({class:profile},false),null);assert.match(M.medicineReason(profile),/DNA indica .*CYP2C19/);checks++}
console.log(JSON.stringify({status:'pass',checks}));
