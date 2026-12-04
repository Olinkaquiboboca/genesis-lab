'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
global.Bench3D=require('../lab/web/bench-3d.js');const S=require('../lab/web/spatial-lab.js'),N=require('../lab/web/nexo-3d.js'),B=require('../lab/web/shared-bench.js');
const raw=fs.readFileSync(path.join(__dirname,'../lab/assets/nexo/doctor.glb')),actor=N.attachInstrument(N.parse(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength))),pose=N.pose(actor,'Idle',0),sk=N.skin(actor,pose),cam=N.frame(actor);
const layout={actor:{x:42,y:160,w:260,h:268},rows:[{x:370,y:210,w:850,h:125},{x:370,y:350,w:850,h:125}],wells:Array.from({length:4},(_,i)=>({id:'w'+i,x:570+i%2*280,y:243+Math.floor(i/2)*140,w:190,h:64,positive:i===0,recent:i===0})),start:0};
const meshes={...Bench3D.meshes(S),box:B.box()},m=B.build(actor,meshes,layout),p=new Float32Array(m.vertexCount*3),n=new Float32Array(p.length);
let checks=0;function ok(x,msg){assert(x,msg);checks++;}
for(let part of m.parts){ok(part.start+part.count<=m.vertexCount);ok(part.idx.every(i=>i<part.count));}
ok(m.vertexCount<65536);ok(m.parts.slice(0,actor.parts.length).every((v,i)=>v===actor.parts[i]));ok(m.items.filter(i=>i.kind==='well').length===44);ok(m.items.filter(i=>i.kind==='counter').length===1);
B.write(m,p,n,sk.positions,sk.normals,cam,0,layout,0);const start=p.slice();B.write(m,p,n,sk.positions,sk.normals,cam,0,layout,1100);
for(let i=0;i<n.length;i+=3){ok(Number.isFinite(p[i]+p[i+1]+p[i+2]));ok(Math.abs(Math.hypot(n[i],n[i+1],n[i+2])-1)<1e-4);}
for(let item of m.items){let a=item.start*3,b=a+item.mesh.vertices.length/2,changed=p.subarray(a,b).some((v,i)=>v!==start[a+i]);ok(changed===(item.kind==='well'&&item.data.r.id==='w0'&&item.data.id<10));}
// Check actual CPU rasterization: actor + rack + wells in one z buffer.
let img;const canvas={width:640,height:360,getContext(){return {createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)}),putImageData(im){img=im.data.slice();}}}};
const r=N.cpu(canvas,m),view={centerX:0,centerY:0,centerZ:0,height:2};r.draw(p,n,view,0);const final=img.slice();B.write(m,p,n,sk.positions,sk.normals,cam,0,layout,0);r.draw(p,n,view,0);ok(img.some((v,i)=>v!==final[i]));const px=(x,y)=>Array.from(final.slice((y*640+x)*4,(y*640+x)*4+4));ok(px(10,10)[3]===0);ok(px(160,260)[3]===255);ok(px(330,140)[3]===255);const rack=B.rackRect(layout,layout.rows[0]);ok(rack.x>layout.rows[0].x);ok(rack.y>layout.rows[0].y);ok(rack.y+rack.h<layout.rows[0].y+layout.rows[0].h);ok(m.items.find(i=>i.kind==='counter').data.w<layout.rows[0].x); // Compare actor-only pixels with shared render: the foreground counter must
// occlude the actor below its edge while leaving the upper body visible.
const aRenderer=N.cpu(canvas,actor);aRenderer.draw(p.subarray(0,actor.vertexCount*3),n.subarray(0,actor.vertexCount*3),view,0);let occluded=0,visible=0;for(let y=0;y<360;y++)for(let x=20;x<170;x++){let i=(y*640+x)*4;if(!img[i+3])continue;if(y>=215&&y<309&&[0,1,2].some(j=>img[i+j]!==final[i+j]))occluded++;if(y<198&&[0,1,2].every(j=>img[i+j]===final[i+j]))visible++;}ok(occluded>100);ok(visible>100);aRenderer.dispose();r.dispose();
console.log(JSON.stringify({status:'pass',checks,triangles:m.triangles,vertices:m.vertexCount,wellObjects:44}));
