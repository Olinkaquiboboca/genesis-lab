'use strict';
const assert=require('node:assert/strict'),D=require('../lab/web/mission-dialogue'),S=require('../lab/web/mission-audio'),M=require('../lab/web/mission');
(async()=>{
 let checks=0;const eq=(a,b)=>{assert.deepEqual(a,b);checks++;};
 for(const [scene,phase,result,key] of [['welcome',null,false,'welcome'],['family',null,false,'family'],['abo','test',false,'blood'],['abo','done',true,'bloodResult'],['experiment','run',false,'medicine'],['experiment','read',false,'dna'],['experiment','done',true,'medicineResult'],['summary',null,false,'decision'],['summary',null,true,null],['scales',null,false,null]])eq(D.topic(scene,phase,result),key);
 for(const [q,a] of Object.values(D.topics)){assert.ok(q.endsWith('?')&&a.length<160);checks++;}
 const made=[],status=[];let speak=false,fail=false;const fx=S.create(()=>{const a={pause(){this.paused=true},play(){return fail?Promise.reject(Error('blocked')):Promise.resolve()}};made.push(a);return a;},()=>speak,s=>status.push(s));
 eq(fx.play('pick',0),false);eq(fx.toggle(true),true);eq(fx.play('pick',0),true);await Promise.resolve();eq(made[0].src,'/sfx/pick.wav');eq(made[0].volume,.40);eq(fx.play('pick',50),false);speak=true;eq(fx.play('drop',60),true);await Promise.resolve();eq(made[0].paused,true);eq(made[1].volume,.18);eq(fx.stats().played,2);eq(fx.play('unknown'),false);fail=true;fx.play('scan',100);await new Promise(r=>setImmediate(r));eq(status.at(-1),'blocked');eq(fx.toggle(false),false);eq(made.at(-1).paused,true);eq(fx.play('discover',200),false);
 assert.match(M.reagentArt('A'),/marca A/);assert.match(M.reagentArt('B'),/marca B/);assert.throws(()=>M.reagentArt('<svg>'));checks+=3;
 console.log(JSON.stringify({status:'pass',checks}));
})().catch(e=>{console.error(e);process.exit(1)});
