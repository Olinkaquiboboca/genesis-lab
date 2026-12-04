'use strict';
const assert=require('node:assert/strict'), I=require('../lab/web/interaction.js');let checks=0;const eq=(a,b)=>{assert.deepEqual(a,b);checks++};const ok=(a)=>{assert.ok(a);checks++};
const f=r=>({present:true,x:.5,y:.5,ratio:r,gesture:'point'});
for(const [opened,closed] of [[.8,.38],[.45,.13],[.34,.12],[1.2,.52]]){
 const p=new I.PinchProfile();let t=0;p.begin(t);let out;
 for(let i=0;i<12;i++)out=p.feed(f(opened+(i%2?.01:-.01)),t+=80);eq(p.step,'closed');
 for(let i=0;i<12;i++)out=p.feed(f(closed+(i%2?.01:-.01)),t+=80);eq(p.step,null);ok(p.profile);ok(p.map(f(opened)).ratio>=.43);ok(p.map(f(closed)).ratio<=.27);ok(p.thresholds().close<p.thresholds().open);
 const g=new I.Gate();let target={};for(let i=0;i<3;i++)eq(g.feed(p.map(f(opened)),target,t+=40),null);for(let i=0;i<2;i++)eq(g.feed(p.map(f(closed)),target,t+=40),null);eq(g.down,true);eq(g.feed(p.map(f(opened)),target,t+=40),null);eq(g.feed(p.map(f(opened)),target,t+=40),target);
 const transfer=new I.Transfer();for(const r of [opened,opened,closed,closed])transfer.feed(p.map(f(r)),target,false,t+=40);eq(transfer.phase,'held');eq(transfer.feed(p.map(f(opened)),null,true,t+=40),null);eq(transfer.feed(p.map(f(opened)),null,true,t+=40),target);
 const previous=p.thresholds();p.begin(t);eq(p.feed(null,t+=31000),'timeout');eq(p.thresholds(),previous);p.clear();eq(p.thresholds(),{close:.27,open:.43});
}
const p=new I.PinchProfile();p.begin(0);for(let t=100;t<=1200;t+=100)p.feed({...f(.9),gesture:'thumb'},t);eq(p.step,'open');for(let t=1300;t<=2500;t+=100)p.feed(f(t%200===0?.9:.4),t);eq(p.step,'open');for(let t=2600;t<=3400;t+=100)p.feed(f(.6),t);eq(p.step,'closed');for(let t=3500;t<=4500;t+=100)p.feed(f(.5),t);eq(p.step,'closed');p.feed(null,4600);eq(p.samples.length,0);p.cancel();eq(p.profile,null);eq(p.map(f(.5)).ratio,.5);
const stats=new I.InputStats();stats.fail('click');stats.fail('drag',true);eq(stats.streak,2);eq(stats.snapshot(),{clicks:0,drags:0,thumbs:0,clickCancels:1,dragCancels:1,trackingCancels:1});eq(I.acquisitionPadding(0),12);eq(I.acquisitionPadding(10),16);eq(I.acquisitionPadding(10,true),34);stats.success('drags');eq(stats.streak,0);eq(stats.snapshot().drags,1);stats.reset();eq(stats.snapshot().drags,0);
console.log(JSON.stringify({status:'pass',checks}));
