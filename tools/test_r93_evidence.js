'use strict';
const assert=require('node:assert/strict'),M=require('../lab/web/mission');
let n=0;const eq=(a,b)=>{assert.deepEqual(a,b);n++};
const people=[{id:'one'},{id:'two'}],J={aboReaction:(s,id,r)=>s[id]?.[r]};
for(const i of [0,1])for(const letter of ['A','B'])for(const positive of [true,false]){
 const s={[people[i].id]:{[letter]:{positive}}},before=JSON.stringify(s),a=M.microscopy(s,people,i,letter,J);
 eq(a.positive,positive);eq(a.letter,letter);eq(a.explanation.includes('não encontrou'),!positive);eq(M.microscopy(s,people,1-i,letter,J),null);eq(M.microscopy(s,people,i,letter==='A'?'B':'A',J),null);eq(JSON.stringify(s),before);
}
for(const i of [-1,2,1.5,NaN])eq(M.microscopy({},people,i,'A',J),null);
eq(M.microscopy({},people,0,'C',J),null);eq(M.microscopy({one:{A:{positive:1}}},people,0,'A',J),null);console.log('R93: '+n+' asserções aprovadas');
