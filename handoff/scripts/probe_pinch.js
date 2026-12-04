// Synthetic gate diagnostic, not physical acceptance.
const I=require('../../lab/web/interaction.js');
const a={id:'a'},b={id:'b'};const cases={ideal:[.6,.6,.15,.15,.6,.6],short:[.6,.6,.15,.6,.6],partial:[.6,.6,.31,.31,.6,.6],oscillation:[.6,.6,.26,.29,.26,.29,.6,.6],dropout:[.6,.6,.15,.15,null,.6,.6],target_cross:[.6,.6,.15,.15,{ratio:.15,target:b},.6,.6]};
let result={mode:'synthetic Gate only, not full DOM or physical test',cases:{}};
for(const [name,seq] of Object.entries(cases)){const g=new I.Gate();let t=0,hits=[];for(const sample of seq){t+=67;let target=typeof sample==='object'&&sample!==null?sample.target:a;let r=typeof sample==='object'&&sample!==null?sample.ratio:sample;let f=r===null?null:{present:true,x:.5,y:.5,ratio:r,gesture:'point'};const hit=g.feed(f,target,t);if(hit)hits.push(hit.id)}result.cases[name]={commits:hits,final_status:g.status}}
console.log(JSON.stringify(result,null,2));
