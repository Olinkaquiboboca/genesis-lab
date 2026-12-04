'use strict';
const assert=require('node:assert/strict');global.Interaction=require('../lab/web/interaction.js');const C=require('../lab/web/clinical-input.js');let n=0;const eq=(a,b)=>{assert.deepEqual(a,b);n++};
const c=new Interaction.Calibration(),p=new Interaction.PinchProfile(),w=C.createCalibration(c,p);let t=0;
const f=(x,y,r=.7)=>({present:true,x,y,ratio:r,gesture:'point'});
function hold(frame,count=10,exit=null){let r=null;for(let i=0;i<count;i++){const v=w.feed(frame,t+=100,exit);if(v)r=v;}return r;}
eq(w.begin('area',t),true);eq(hold(f(.1,.15)),'second');eq(hold(f(.25,.25)),'retry');eq(hold(f(.8,.85)),'done');eq(c.bounds,[.1,.15,.8,.85]);eq(w.mode,null);
w.begin('area',t);hold(f(.2,.2));w.end();eq(c.bounds,[.1,.15,.8,.85]);
w.begin('pinch',t);eq(hold(f(.4,.4,.72)),'closed');eq(hold(f(.4,.4,.18)),'done');eq(p.profile.rest,.72);eq(p.profile.pinched,.18);eq(w.mode,null);
const profile={...p.profile};w.begin('pinch',t);eq(w.feed(null,t+=31000),'timeout');eq(p.profile,profile);
w.begin('area',t);eq(hold(f(.5,.5),18,'cancel'),'cancel');eq(c.bounds,[.1,.15,.8,.85]);
w.begin('area',t);eq(hold(f(.5,.5),18,'default'),'default');eq(c.bounds,null);eq(p.profile,profile);
w.begin('pinch',t);w.end(true);eq(p.profile,null);eq(w.mode,null);
w.begin('area',t);hold(f(.1,.1),4);hold(null,3);eq(hold(f(.1,.1),4),null);eq(c.step,1);w.end();
console.log(JSON.stringify({status:'pass',checks:n}));
