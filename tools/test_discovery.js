'use strict';
const assert=require('node:assert/strict'),D=require('../lab/web/discovery.js');let count=0;
for(const blocked of [false,true])for(const adp of [false,true])for(const guess of [null,'same','reduced','invalid']){
 const p=Object.freeze({blocked,adp});const expected=!blocked?'none':adp?'result':guess==='same'||guess==='reduced'?'test':'predict';assert.equal(D.phase(p,guess),expected);count++;
}
for(const [value,expected] of [[null,null],['same','same'],['reduced','reduced'],['invalid',null],[false,null]]){assert.equal(D.accept(value),expected);count++;}
assert.match(D.feedback('reduced'),/coincidiu/);assert.match(D.feedback('same'),/Compare com sua previsão/);assert.match(D.feedback(null),/duas referências/);count+=3;
console.log(`${count} verificações de previsão e apresentação aprovadas.`);
