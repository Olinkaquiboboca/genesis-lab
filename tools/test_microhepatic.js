'use strict';
const assert=require('node:assert/strict'),H=require('../lab/web/hepatic-lab.js'),S=require('../lab/web/spatial-lab.js');let checks=0;function check(v){assert.ok(v);checks++;}
let summary={};for(const level of ['tissue','cell']){const scene=H.geometry({level});let verts=0,tris=0;for(const [name,m] of Object.entries(scene.meshes)){check(m.vertices.length%6===0);check(m.indices.length%3===0);const n=m.vertices.length/6;verts+=n;tris+=m.indices.length/3;check(n<65536);for(let i=0;i<m.vertices.length;i+=6){check(m.vertices.slice(i,i+6).every(Number.isFinite));check(Math.abs(Math.hypot(...m.vertices.slice(i+3,i+6))-1)<.001);}for(let i of m.indices)check(i<n);}
 const ids=new Set();for(let o of scene.objects){check(!ids.has(o.id));ids.add(o.id);check(!!scene.meshes[o.kind]||S.kinds.includes(o.kind));check(o.p.every(Number.isFinite)&&o.stretch.every(x=>x>0));check(o.color.every(x=>x>=0&&x<=1));}
 for(let [group] of H.facts[level]){let out=H.highlight(scene.objects,group);check(out.some(o=>o.group===group&&o.focus));check(out.every(o=>o.focus===(o.group===group||o.group==='context')));check(out.every((o,i)=>o.p===scene.objects[i].p));check(JSON.stringify(H.highlight(out,group))===JSON.stringify(out));}
 // Verify camera includes all object centers in the initial view, not an exhaustive pixel framing proof.
 let cam=S.camera(H.cameras[level],1.65);for(let o of scene.objects){let p=S.project(cam.vp,o.p);check(p.w>0&&Math.abs(p.x)<1&&Math.abs(p.y)<1);}
 summary[level]={meshVertices:verts,meshTriangles:tris,objects:scene.objects.length};}
assert.throws(()=>H.geometry({level:'organ'}));checks++;console.log(JSON.stringify({status:'pass',checks,summary},null,2));
