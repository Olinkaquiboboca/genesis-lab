const assert=require('node:assert/strict'),{Advance}=require('../lab/web/interaction.js');let checks=0;const eq=(a,b)=>{assert.equal(a,b);checks++};let g=new Advance(),a={},b={},t=0;
const f=(gesture='point',target=a,dt=100)=>g.feed({present:true,x:.5,y:.5,ratio:.7,gesture},target,t+=dt);
const arm=()=>{eq(f(),null);eq(f(),null)};const hold=(n,target=a)=>{for(let i=0;i<n;i++)eq(f('thumb',target),null)};
arm();hold(7);eq(f('thumb'),a);hold(10);arm();hold(7);eq(f('thumb'),a);
arm();hold(3);g.feed(null,a,t+=100);hold(9);arm();hold(3);hold(8,b);eq(f('thumb',b),null);
g.reset();arm();hold(3);eq(f('thumb',a,700),null);hold(8);g.reset();arm();hold(3);eq(f('thumb',null),null);hold(9);
console.log(JSON.stringify({status:'pass',checks}));
