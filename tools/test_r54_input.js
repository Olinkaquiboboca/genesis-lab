'use strict';
const assert=require('node:assert/strict'),{TwoStep}=require('../lab/web/interaction.js');let n=0;const eq=(a,b)=>{assert.deepEqual(a,b);n++};const s={},t={},wrong={};const c=new TwoStep();
eq(c.confirm(t,0),'none');eq(c.select(s,s,0),false);eq(c.select(null,t,0),false);
for(const [target,expected] of [[s,'cancel'],[wrong,'wrong'],[t,'apply']]){eq(c.select(s,t,10),true);eq(c.confirm(target,20),expected);eq(c.source,null);eq(c.confirm(t,30),'none');}
eq(c.select(s,t,100),true);eq(c.tick(300,false),true);eq(c.tick(1600,true),true);eq(c.confirm(t,1700),'apply');
eq(c.select(s,t,0),true);eq(c.tick(100,false),true);eq(c.tick(1900,true),false);eq(c.confirm(t,2000),'none');eq(c.select(s,t,0),true);eq(c.tick(20000),false);eq(c.confirm(t,20001),'none');eq(c.select(s,t,100),true);eq(c.tick(99),false);eq(c.select(s,t,0),true);c.reset();eq(c.confirm(t,100),'none');console.log(JSON.stringify({status:'pass',checks:n}));
const {Dwell}=require('../lab/web/interaction.js');const d=new Dwell();let out=null;for(let t=0;t<=1500;t+=100)out=d.feed(s,t);eq(out,s);eq(d.feed(s,1600),null);eq(d.feed(wrong,1800),null);eq(d.progress,0);eq(d.feed(wrong,2400),null);eq(d.progress,0);eq(d.feed(null,2500),null);console.log(JSON.stringify({status:'pass',totalChecks:n}));
