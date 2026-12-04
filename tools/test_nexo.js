'use strict';
const assert=require('node:assert/strict'),V=require('../lab/web/nexo-voice.js'),D=require('../lab/web/doctor-guide.js');
let checks=0;function eq(a,b){assert.deepEqual(a,b);checks++}
// Verify every guide context resolves to a prerecorded phrase; evidence is mocked only to exercise presentation.
global.VisitorGuide={pendingPerson:(s,p,i)=>s.pending};global.Journey={aboGroup:(s,id)=>s.groups[id],aboReaction:(s,id,r)=>s.reactions?.[r]||null,observation:(s,p)=>s.obs};
const people=[{id:'a'},{id:'b'}],base={guided:true,people,state:{pending:0,lab:{platelet:{}}},aboPerson:0};
function check(c){const msg=D.message(c);assert(msg&&V.clips[msg],msg);checks++;return msg;}
for(const scene of ['welcome','family','summary'])check({...base,scene});check({...base,scene:'welcome',scan:true});
for(const reactions of [{},{A:{positive:true}},{A:{positive:false}},{A:{positive:true},B:{positive:false}}])check({...base,scene:'abo',state:{...base.state,reactions}});
for(const a of ['A','B','AB','O'])for(const b of ['A','B','AB','O'])check({...base,scene:'abo',state:{pending:-1,groups:{a,b}}});
for(const platelet of [{},{adp:true},{blocked:true},{blocked:true,adp:true}])for(const prediction of [false,true])check({...base,scene:'experiment',tab:'platelets',prediction,state:{lab:{platelet}}});
for(const obs of [false,true])for(const drug of [false,true])check({...base,scene:'experiment',tab:'genes',drug,state:{obs}});
for(let i=0;i<8;i++)check({...base,guided:false,context:true,scene:'scales',scaleStep:i});for(let i=0;i<4;i++)check({...base,guided:false,context:true,scene:'pharma',pharmaStep:i});
eq(D.message({...base,busy:true,scene:'family'}),'');eq(D.message({...base,guided:false,scene:'family'}),'');
(async()=>{const reports=[],played=[],events={};let resolve;const audio={src:'',currentTime:0,pause(){played.push('pause')},play(){played.push(this.src);return new Promise(r=>resolve=r)},addEventListener(k,f){events[k]=f}};const v=V.create(audio,s=>reports.push(s));v.configure({mode:'legacy'});const welcome=D.message({...base,scene:'welcome'});v.say(welcome);eq(played.filter(x=>x.startsWith('/')).length,0);v.toggle(true);eq(audio.src,'/nexo/'+V.clips[welcome]);resolve();await Promise.resolve();eq(v.playing,true);const count=played.length;v.say(welcome);eq(played.length,count);v.say(welcome,true);eq(played.length,count+2);v.toggle(false);resolve();await Promise.resolve();eq(v.playing,false);eq(reports.at(-1),'idle');v.toggle(true);resolve();await Promise.resolve();events.ended();eq(v.playing,false);eq(reports.at(-1),'idle');audio.play=()=>Promise.reject(Error('blocked'));v.say(welcome,true);await Promise.resolve();await Promise.resolve();eq(reports.at(-1),'blocked');console.log(JSON.stringify({status:'pass',checks}));})().catch(e=>{console.error(e);process.exitCode=1});
