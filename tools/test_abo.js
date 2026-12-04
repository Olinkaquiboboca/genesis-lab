'use strict';
const assert=require('node:assert/strict');
const {Journey}=require('../lab/web/ux23-model.js');
const fs=require('node:fs');const people=JSON.parse(fs.readFileSync(0,'utf8'));
let checks=0,groups=new Set();const eq=(a,b)=>{assert.deepEqual(a,b);checks++};const fail=f=>{assert.throws(f);checks++};
for(let i=0;i<people.length;i+=2){const ps=people.slice(i,i+2);const original=JSON.stringify(ps);let s=Journey.blank(),events=[];function send(e){s=Journey.apply(s,e,ps);events.push(e)}
 fail(()=>Journey.apply(s,{type:'abo',person:'fake',reagent:'A'},ps));fail(()=>Journey.apply(s,{type:'abo',person:ps[0].id,reagent:'C'},ps));fail(()=>Journey.apply(s,{type:'abo',person:ps[0].id,reagent:'A',positive:true},ps));
 for(const p of ps){const a=p.panel.ABO;const expected=a.includes('A')?(a.includes('B')?'AB':'A'):(a.includes('B')?'B':'O');groups.add(expected);eq(Journey.aboGroup(s,p.id),null);fail(()=>Journey.apply(s,{type:'aboGuess',person:p.id,group:expected},ps));for(let r of ['B','A']){send({type:'abo',person:p.id,reagent:r});let ev=Journey.aboReaction(s,p.id,r);eq(ev.positive,a.includes(r));eq(ev.person,p.id);eq(s.lab.ledger.samples.find(x=>x.id===ev.sample).person,p.id);eq(Journey.apply(s,{type:'abo',person:p.id,reagent:r},ps),s);if(r==='B')eq(Journey.aboGroup(s,p.id),null);}eq(Journey.aboGroup(s,p.id),expected);send({type:'aboGuess',person:p.id,group:['A','B','AB','O'].find(x=>x!==expected)});eq(Journey.aboConfirmed(s,p.id),false);send({type:'aboGuess',person:p.id,group:expected});eq(Journey.aboConfirmed(s,p.id),true);send({type:'observe',person:p.id});eq(s.lab.ledger.samples.filter(x=>x.person===p.id&&x.kind==='blood').length,1);eq(Journey.aboGroup(s,p.id),expected);}
 eq(Journey.replay(events,ps),s);eq(JSON.stringify(ps),original);eq(s.lab.ledger.results.filter(x=>x.method==='abo').length,4);
}eq([...groups].sort(),['A','AB','B','O']);console.log(JSON.stringify({status:'pass',checks,people:people.length,groups:[...groups].sort()}));
