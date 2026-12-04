'use strict';
const assert=require('assert/strict'),G=require('../lab/web/clinical-guard');let checks=0;const ok=(x)=>{assert.ok(x);checks++;};
const initial={version:1,parents:['P01','P04'],seeds:['0'.repeat(32),'1'.repeat(32)],events:[]};
function fake(){const d=new Map([[G.LEGACY,JSON.stringify(initial)]]);return {getItem:k=>d.get(k)??null,setItem:(k,v)=>d.set(k,v),removeItem:k=>d.delete(k)};}
let s=fake(),g=G.create(s);ok(!g.valid());g.capture();ok(g.valid());ok(g.read(G.HBB)===null);ok(g.write(G.HBB,'one'));ok(g.valid());s.setItem(G.LEGACY,JSON.stringify({...initial,events:[{}]}));ok(g.valid());
let second=G.create(s);second.capture();ok(second.write(G.EXTRA,'two'));ok(!g.valid());ok(!g.write(G.HBB,'old'));ok(s.getItem(G.HBB)==='one');
g=G.create(s);g.capture();s.removeItem(G.LEGACY);s.removeItem(G.HBB);s.removeItem(G.EXTRA);ok(!g.valid());ok(!g.write(G.EXTRA,'late'));ok(s.getItem(G.EXTRA)===null);
s=fake();g=G.create(s);g.capture();s.setItem(G.LEGACY,JSON.stringify({...initial,seeds:['2'.repeat(32),'3'.repeat(32)]}));ok(!g.valid());ok(!g.write(G.HBB,'wrong'));
s=fake();g=G.create(s);g.capture();s.setItem(G.HBB,'external');ok(!g.write(G.EXTRA,'wrong'));ok(s.getItem(G.HBB)==='external');
s=fake();g=G.create(s);g.capture();s.setItem=()=>{throw Error('quota')};ok(!g.write(G.HBB,'x'));ok(g.read(G.HBB)===null);
ok(g.relevant(null));ok(g.relevant(G.LEGACY));ok(!g.relevant('theme'));ok(G.identity('{}')===null);ok(G.identity(JSON.stringify({...initial,seeds:['0'.repeat(32),'0'.repeat(32)]}))===null);console.log(JSON.stringify({checks,status:'pass'}));
