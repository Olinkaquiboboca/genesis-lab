'use strict';
const assert=require('node:assert/strict');
const fs=require('fs'),path=require('path');
const D=require('../lab/web/doctor-guide.js'),M=require('../lab/web/molecular-lab.js'),V=require('../lab/web/nexo-voice.js');
let checks=0;function eq(a,b){assert.deepEqual(a,b);checks++;}
const context={scene:'scales',scaleStep:3,context:true,guided:false,molecular:true};
function validate(t,key){const c={...context,trial:t,trialResult:M.result(t)},before=JSON.stringify(t),p=D.phenomenon(c);eq(p.key,key);eq(D.message(c),p.copy);eq(JSON.stringify(t),before);eq(!!V.clips[p.copy],true);eq(fs.existsSync(path.join(__dirname,'../lab/assets/nexo',V.clips[p.copy])),true);return p;}
for(const group of ['A','B','AB','O']){
 validate(M.start(group),'reagent');
 for(const reagent of ['A','B']){
  const t=M.transition(M.start(group),{type:'reagent',value:reagent});validate(t,'prediction');
  for(const prediction of [true,false]){
   const predicted=M.transition(t,{type:'predict',value:prediction});validate(predicted,'apply');
   const applied=M.transition(predicted,{type:'apply'});const result=M.result(applied);validate(applied,result.positive?'bound':'unbound');
  }
 }
}
for(const pharmaBlocked of [false,true]){const c={scene:'pharma',pharmaStep:3,context:true,guided:false,pharmaSpatial:true,pharmaBlocked},p=D.phenomenon(c);eq(p.key,pharmaBlocked?'inhibited':'available');eq(D.message(c),p.copy);eq(!!V.clips[p.copy],true);eq(D.message({...c,context:false}),'');}
eq(D.phenomenon({scene:'scales'}),null);
console.log(JSON.stringify({status:'pass',checks}));
