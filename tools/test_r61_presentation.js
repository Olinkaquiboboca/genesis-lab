'use strict';
const assert=require('node:assert/strict'),S=require('../lab/web/scale-journey.js');let checks=0;const eq=(a,b)=>{assert.deepEqual(a,b);checks++};
const themes=['organism','blood','cell','membrane','glycan','marrow','gene','care'];
for(let k=0;k<8;k++){
 eq(S.presentation(null,k).kind,'entry');eq(S.presentation(k,k).kind,'still');
 for(let j=0;j<8;j++){
  const p=S.presentation(j,k);eq(p.theme,themes[k]);eq(typeof p.label,'string');
  const zoom=Math.abs(j-k)===1&&Math.min(j,k)>=1&&Math.min(j,k)<=3;
  eq(p.direction,zoom?(j<k?'in':'out'):'none');eq(p.kind, j===k?'still':Math.abs(j-k)>1?'jump':['sample','zoom','zoom','zoom','branch','model','clinical'][Math.min(j,k)]);
 }
}
for(const a of [-1,8,NaN,0.5,undefined,'1']){assert.throws(()=>S.presentation(a,2));assert.throws(()=>S.presentation(2,a));checks+=2;}
console.log(JSON.stringify({status:'pass',checks,transitions:64,entry:8}));
