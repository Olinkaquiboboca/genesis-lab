'use strict';
const assert=require('node:assert/strict');const I=require('../lab/web/interaction.js');global.Interaction=I;const C=require('../lab/web/clinical-input.js');let checks=0;const eq=(a,b)=>{assert.deepEqual(a,b);checks++};
const profile={hand:true,bounds:[.08,.1,.91,.88],pinch:{rest:.72,pinched:.2,close:.33,open:.564}};
const c=new I.Calibration(),p=new I.PinchProfile();I.restoreProfile(profile,c,p);eq(c.bounds,profile.bounds);eq(p.profile,profile.pinch);profile.bounds[0]=.9;profile.pinch.open=.01;eq(c.bounds,[.08,.1,.91,.88]);eq(p.thresholds(),{close:.33,open:.564});
I.restoreProfile(profile,c,p);eq(c.bounds,[.08,.1,.91,.88]);eq(p.thresholds(),{close:.33,open:.564});const fresh=new I.PinchProfile();I.restoreProfile({pinch:{close:.2,open:.7,rest:.1,pinched:.6}},new I.Calibration(),fresh);eq(fresh.profile,null);
const f=(x,r,gesture='point')=>({present:true,x,y:.5,ratio:r,gesture});let t=1000;const target={id:'a'},other={id:'b'};
function trial(g,move,second=target){for(const r of [.6,.6,.15,.15])g.feed(f(.5,r),target,t+=90);eq(g.down,true);g.feed(f(move,.15),second,t+=90);g.feed(f(move,.6),second,t+=90);return g.feed(f(move,.6),second,t+=90);}
eq(trial(new I.Gate(),.57),null);eq(trial(new I.Gate({drift:.085}),.57),target);eq(trial(new I.Gate({drift:.085}),.60),null);eq(trial(new I.Gate({drift:.085}),.51,other),null);
// A captured pinch owns the action despite one misclassified thumb frame.
global.innerHeight=720;const attrs=new Set();const el={id:'choice',isConnected:true,disabled:false,closest(){return this;},matches(){return false;},hasAttribute:n=>attrs.has(n),classList:{add(){},remove(){},toggle(){}}};let hits=[];const ctrl=C.create({root:{querySelector:()=>null,querySelectorAll:()=>[]},enabled:()=>true,status:()=>{},cursor:{style:{},dataset:{},classList:{remove(){},toggle(){}}},point:()=>({x:300,y:300,node:el}),activate:n=>hits.push(n.id)});
for(const r of [.6,.6,.15,.15])ctrl.feed(f(.5,r),t+=90);ctrl.feed(f(.5,.15,'thumb'),t+=90);for(const r of [.6,.6])ctrl.feed(f(.5,r),t+=90);eq(hits,['choice']);
for(const r of [.6,.6,.15,.15])ctrl.feed(f(.5,r),t+=90);ctrl.feed(null,t+=90);for(const r of [.6,.6])ctrl.feed(f(.5,r),t+=90);eq(hits,['choice']);eq(ctrl.snapshot().counts.trackingCancels,1);
console.log(JSON.stringify({status:'pass',checks}));
