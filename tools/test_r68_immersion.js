'use strict';
const assert=require('node:assert/strict');
const H=require('../lab/web/hepatic-lab.js');
let checks=0;const check=(x,msg)=>{assert.ok(x,msg);checks++;};
const cell=H.geometry({level:'cell'}),tissue=H.geometry({level:'tissue'});
const {shell,rim,organic}=cell.meshes;
const pos=(m,i)=>Array.from(m.vertices.slice(i*6,i*6+3));
// Each boundary sample lies on the closed rim centerline, to within mesh sampling tolerance.
let maxGap=0;
for(let i=0;i<=56;i++){
 const a=pos(shell,22*57+i);const p=[2.26*a[0],1.53*a[1],1.18*a[2]-.05];
 let nearest=Infinity;
 for(let j=0;j<=72;j++){
  const q=pos(rim,j*9),r=pos(rim,j*9+4),center=q.map((x,k)=>(x+r[k])/2);
  nearest=Math.min(nearest,Math.hypot(...p.map((x,k)=>x-center[k])));
 }
 maxGap=Math.max(maxGap,nearest);check(nearest<.11,'Rim must follow shell');
}
// Rear cut never covers the front, seam is not an opaque cap.
for(let i=0;i<shell.vertices.length/6;i++)check(pos(shell,i)[2]<=1e-6,'front cut');
let radii=Array.from({length:organic.vertices.length/6},(_,i)=>Math.hypot(...pos(organic,i)));
check(Math.max(...radii)-Math.min(...radii)>.05,'irregular surface');check(Math.min(...radii)>.92&&Math.max(...radii)<1.08,'bounded surface');
const stats={};for(const [level,scene] of Object.entries({cell,tissue})){
 const repeat=H.geometry({level});check(JSON.stringify(scene)===JSON.stringify(repeat),'deterministic');
 const tris=scene.objects.reduce((n,o)=>n+(scene.meshes[o.kind]?.indices.length/3||0),0);
 // External RBC mesh excluded; all hepatic meshes are included per instance.
 check(tris<46000,'triangle budget');check(scene.objects.length<=52,'instance budget');
 stats[level]={hepaticTriangles:tris,objects:scene.objects.length};
}
console.log(JSON.stringify({status:'pass',checks,maxGap,stats,scope:'cut boundary, deterministic geometry, bounded deformation, per-instance hepatic triangle budget excluding RBC mesh'},null,2));
