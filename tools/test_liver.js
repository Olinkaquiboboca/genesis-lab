'use strict';
const assert=require('assert/strict'),Liver=require('../lab/web/liver-lab');let checks=0;
const test=(x,msg)=>{assert.ok(x,msg);checks++};const model=Liver.geometry();
for(const [kind,m] of Object.entries(model.meshes)){
 const v=m.vertices,ix=m.indices,n=v.length/6,edges=new Map();let vol=0;
 test(v.length%6===0&&ix.length%3===0&&n<65536,kind);
 for(let i=0;i<n;i++){let j=i*6;test([...v.slice(j,j+6)].every(Number.isFinite),kind+' finite');test(Math.abs(Math.hypot(v[j+3],v[j+4],v[j+5])-1)<1e-5,kind+' normal');}
 for(let i=0;i<ix.length;i+=3){let ids=[ix[i],ix[i+1],ix[i+2]];test(ids.every(j=>j<n)&&new Set(ids).size===3,kind+' index');let [a,b,c]=ids.map(j=>Array.from(v.slice(j*6,j*6+3))),u=b.map((x,j)=>x-a[j]),w=c.map((x,j)=>x-a[j]),cross=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];test(Math.hypot(...cross)>1e-9,kind+' triangle area');vol+=a.reduce((s,x,j)=>s+x*cross[j],0)/6;for(let j=0;j<3;j++){let x=ids[j],y=ids[(j+1)%3],key=[Math.min(x,y),Math.max(x,y)].join(':');let e=edges.get(key)||[0,0];e[0]++;e[1]+=x<y?1:-1;edges.set(key,e);}}
 test(vol>0,kind+' positive volume');for(let [k,e] of edges)test(e[0]===2&&e[1]===0,kind+' manifold edge '+k);
 console.log(kind,n,'vertices',ix.length/3,'triangles','signed volume',vol.toFixed(3));
}
test(model.objects.length===2&&model.objects.every(o=>model.meshes[o.kind]),'object mesh');test(Liver.anterior.pitch>Liver.inferior.pitch,'views');console.log('PASS',checks,'checks');
