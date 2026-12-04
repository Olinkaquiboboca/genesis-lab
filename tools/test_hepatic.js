'use strict';
const assert=require('node:assert/strict'),H=require('../lab/web/hepatic-lab.js'),D=require('../lab/web/doctor-guide.js'),V=require('../lab/web/nexo-voice.js');let checks=0;function check(v){assert.ok(v);checks++;}
check(H.normalize().level==='organ');check(H.normalize({level:'invalid',focus:'x'}).focus===null);check(H.normalize({level:'cell',focus:'bile'}).focus==='er');
for(const level of H.levels){let v=H.move(H.normalize(),level);check(v.level===level);check(H.normalize(v).focus===v.focus);if(level==='organ'){assert.throws(()=>H.svg(v));checks++;continue;}
 for(const [id,label,copy] of H.facts[level]){let next=H.select(v,id);check(next.focus===id);check(v.focus===H.normalize({level}).focus);check(H.fact(next)[1]===label);check(copy.length>40);let svg=H.svg(next);check(svg.includes('viewBox="0 0 610 340"'));check(svg.includes(`data-structure="${id}" opacity="1"`));check((svg.match(/data-structure=/g)||[]).length===3);check(!svg.includes('undefined'));}
 let phrase=D.message({guided:false,context:true,scene:'pharma',pharmaStep:0,hepaticLevel:level});check(!!V.clips[phrase]);
}
assert.throws(()=>H.select({level:'tissue'},'er'));checks++;assert.throws(()=>H.move({},'unknown'));checks++;
check(!!V.clips[D.message({guided:false,context:true,scene:'pharma',pharmaStep:0,hepaticLevel:'organ'})]);console.log('PASS',checks,'checks');
