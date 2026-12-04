'use strict';
const assert=require('node:assert/strict');global.Interaction=require('../lab/web/interaction.js');const C=require('../lab/web/clinical-input.js');global.innerHeight=720;let checks=0;const check=(a,b)=>{assert.deepEqual(a,b);checks++;};
function control(attrs=[]){const set=new Set(attrs);return {disabled:false,isConnected:true,classList:{add(){},remove(){},toggle(){}},closest(){return this;},matches(){return false;},hasAttribute:n=>set.has(n),getClientRects:()=>[{}],getBoundingClientRect:()=>({top:10,bottom:40})};}
let source=control(['data-clinical-source']),dest=control(['data-clinical-drop']),other=control(['data-clinical-drop']),wrong=control(),choice=control(),next=control(['data-clinical-next']);let targets=[],hasSource=true,over=null,actions=[],time=1000,enabled=true,modal=null;
const ctrl=C.create({root:{querySelector:s=>s==='dialog[open]'?modal:hasSource?source:null,querySelectorAll:()=>targets},enabled:()=>enabled,status:()=>{},cursor:{style:{},dataset:{},classList:{remove(){},toggle(){}}},point:f=>({x:f.x*100,y:f.y*100,node:over}),activate:n=>actions.push(n),now:()=>time});
const frames=(n,ratio,node,gesture='point')=>{over=node;for(let i=0;i<n;i++)ctrl.feed({present:true,x:.5,y:.5,ratio,gesture},time+=100);};const pinch=n=>{frames(2,.6,n);frames(2,.15,n);frames(2,.6,n);};
pinch(dest);check(actions.length,0); // cannot apply without tool
frames(2,.6,source);frames(2,.15,source);check(ctrl.snapshot().held,true);frames(2,.6,dest);check(actions.pop(),dest);check(ctrl.snapshot().held,false);
pinch(source);check(ctrl.snapshot().selected,true);pinch(dest);check(actions.pop(),dest);check(ctrl.snapshot().selected,false);
frames(2,.6,source);frames(2,.15,source);ctrl.feed(null,time+=100);frames(2,.6,dest);check(actions.length,0);check(ctrl.snapshot().held,false);
frames(2,.6,source);frames(2,.15,source);frames(2,.6,wrong);check(actions.length,0);check(ctrl.snapshot().held,false);
pinch(source);check(ctrl.snapshot().selected,true);ctrl.expire(time+=600);check(ctrl.snapshot().selected,false);pinch(dest);check(actions.length,0);
pinch(source);pinch(source);check(ctrl.snapshot().selected,false);
frames(2,.6,source);frames(2,.15,source);frames(1,.6,dest);frames(1,.6,other);check(actions.length,0);check(ctrl.snapshot().held,false);
hasSource=false;pinch(choice);check(actions.pop(),choice);choice.disabled=true;pinch(choice);check(actions.length,0);choice.disabled=false;
// no thumb commits a clinical decision. Only one explicit next.
frames(2,.6,choice);frames(10,.2,choice,'thumb');check(actions.length,0);targets=[next];frames(2,.6,choice);frames(10,.2,choice,'thumb');check(actions.pop(),next);targets=[next,wrong];frames(2,.6,choice);frames(10,.2,choice,'thumb');check(actions.length,0);
frames(2,.6,choice);frames(2,.15,choice);enabled=false;frames(2,.6,choice);check(actions.length,0);check(ctrl.snapshot().armed,false);
enabled=true;ctrl.clear();targets=[next];const close=control(['data-clinical-next']);modal={querySelector:()=>null,querySelectorAll:()=>[close]};frames(2,.6,close);frames(10,.2,close,'thumb');check(actions.pop(),close);check(actions.length,0);modal=null;
console.log(JSON.stringify({status:'pass',checks}));
