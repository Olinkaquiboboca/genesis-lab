const assert=require('node:assert/strict');const I=require('../lab/web/interaction.js');let checks=0;
const eq=(a,b)=>{assert.deepEqual(a,b);checks++;};
let g=new I.Gate(),a={},b={},t=0;const feed=(r,target=a,x=.5,y=.5,dt=90)=>g.feed({present:true,x,y,ratio:r},target,t+=dt);
function sequence(rs,target=a){return rs.map(r=>feed(r,target));}
function reset(){g.reset();t=0;}
eq(sequence([.7,.7,.1,.1,.7,.7]),[null,null,null,null,null,a]);eq(g.down,false);
reset();eq(sequence([.1,.1,.7,.7]),[null,null,null,null]);
reset();sequence([.7,.7,.1,.1]);g.feed(null,a,t+=90);eq(sequence([.1,.1,.7,.7]),[null,null,null,null]);
reset();sequence([.7,.7,.1,.1]);eq(feed(.7,b),null);eq(feed(.7,a),null);
reset();sequence([.7,.7,.1,.1]);eq(feed(.1,a,.6),null);eq(sequence([.7,.7]),[null,null]);
reset();sequence([.7,.7,.1,.1]);eq(feed(.7,a,.5,.5,600),null);eq(feed(.7),null);
reset();sequence([.7,.7,.1,.1]);for(let j=0;j<21;j++)eq(feed(.1),null);eq(feed(.7),null);eq(feed(.7),null);
reset();sequence([.7,.7,.1]);eq(feed(.1,b),null);eq(sequence([.7,.7]),[null,null]);
reset();sequence([.7,.7,.1,.1,.7,.1,.7]);eq(g.down,true);eq(feed(.7),a);
let cal=new I.Calibration();cal.begin();let sample=(x,y,time,ratio=.7)=>cal.feed({present:true,x,y,ratio},time);
for(let time of [0,200,400,600])eq(sample(.2,.2,time),null);eq(sample(.2,.2,800),'second');
for(let time of [1000,1200,1400,1600])eq(sample(.4,.4,time),null);eq(sample(.4,.4,1800),'retry');
for(let time of [2000,2200,2400,2600])eq(sample(.8,.8,time),null);eq(sample(.8,.8,2800),'done');eq(cal.bounds,[.2,.2,.8,.8]);eq(cal.map({present:true,x:.2,y:.8,ratio:.7}).x,0);eq(cal.map({present:true,x:.2,y:.8,ratio:.7}).y,1);
cal.begin();sample(.1,.1,3000);cal.feed(null,3200);eq(sample(.1,.1,3900),null);eq(cal.step,1);cal.cancel();eq(cal.bounds,[.2,.2,.8,.8]);cal.clear();eq(cal.bounds,null);
let idle=new I.Idle(0);eq(idle.state(999999,false),'active');eq(idle.state(269999,true),'active');eq(idle.state(270000,true),'warning');eq(idle.state(300000,true),'expired');idle.touch(280000);eq(idle.state(300000,true),'active');
eq(I.zoom(.1,.101),0);eq(I.zoom(.1,.2),.12);eq(I.zoom(.2,.1),-.12);eq(I.zoom(undefined,.1),0);eq(I.zoom(0,.1),0);
global.Interaction=I;const S=require('../lab/web/spatial-lab.js');let orbit=new S.HandOrbit();const f=(ratio,palm,x=.5)=>({present:true,x,y:.5,ratio,palm});orbit.feed(f(.7,.12),true);orbit.feed(f(.7,.12),true);orbit.feed(f(.1,.12),true);eq(orbit.feed(f(.1,.12),true),{start:true});let motion=orbit.feed(f(.1,.15,.52),true);eq(motion.dz,.12);eq(orbit.feed(f(.1,.15,.9),true),{end:true});eq(orbit.active,false);eq(orbit.feed(f(.1,.15),true),null);
console.log(JSON.stringify({status:'pass',checks}));
