'use strict';
const assert=require('node:assert/strict'),B=require('../lab/web/bench-3d.js'),S=require('../lab/web/spatial-lab.js');
let checks=0;const ok=(x,msg)=>{assert(x,msg);checks++};const eq=(a,b)=>{assert.deepEqual(a,b);checks++};
const meshes=B.meshes(S);for(const [name,m] of Object.entries(meshes)){ok(m.vertices.length%6===0,name);ok(m.indices.length%3===0,name);for(const v of m.vertices)ok(Number.isFinite(v),name);for(const i of m.indices)ok(i>=0&&i<m.vertices.length/6,name);for(let i=0;i<m.vertices.length;i+=6)ok(Math.abs(Math.hypot(...m.vertices.slice(i+3,i+6))-1)<1e-5,name);}
let before=B.bloodObjects(false,0),after=B.bloodObjects(true,1);eq(before.map(x=>x.id),after.map(x=>x.id));eq(before.length,11);eq(B.bloodObjects(true,0),before);eq(B.bloodObjects(false,1),before);eq(B.bloodObjects(true,-1),before);eq(B.bloodObjects(true,2),after);
function distances(o,ids){const x=ids.map(id=>o.find(p=>p.id===id).p);return Math.hypot(...x[0].map((v,i)=>v-x[1][i]))+Math.hypot(...x[0].map((v,i)=>v-x[2][i]))+Math.hypot(...x[1].map((v,i)=>v-x[2][i]));}
for(const ids of [[1,2,3],[4,5,6],[7,8,9]])ok(distances(after,ids)<distances(before,ids));
for(let j=0;j<=100;j++){const objects=B.bloodObjects(true,j/100);for(const o of objects.slice(2)){ok(Math.hypot(o.p[0]/1.2,o.p[2])<1.04);ok(o.s===.215);ok(o.p.every(Number.isFinite));}}
for(const o of [...B.capsuleObjects(),...B.portObjects()]){ok(!!meshes[o.kind]);ok(o.p.every(Number.isFinite));}
// Render with a fake canvas implementing real ImageData semantics, verifying
// transparent background is opt-in and opaque legacy output is preserved.
function canvas(){let data;return {width:320,height:128,getContext(){return {createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4),width:w,height:h}),putImageData(im){data=new Uint8ClampedArray(im.data);}}},pixels:()=>data};}
let times=[];for(const transparent of [false,true]){let c=canvas(),r=S.software(c,meshes,{transparentBackground:transparent}),cam=S.camera({yaw:0,pitch:.66,distance:3.38,target:[0,-.04,.13]},2.5),start=performance.now();r.draw(cam,before);times.push(performance.now()-start);let pix=c.pixels();eq(pix[3],transparent?0:255);let count=0;for(let j=3;j<pix.length;j+=4)if(pix[j]===255)count++;ok(count>2500);if(transparent)ok(count<320*128);const original=pix.slice();r.draw(cam,after);ok(c.pixels().some((v,i)=>v!==original[i]));r.dispose();}
console.log(JSON.stringify({status:'pass',checks,meshes:Object.keys(meshes).length,firstDrawMs:times}));
