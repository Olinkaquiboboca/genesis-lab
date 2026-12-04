'use strict';
/* Shared-scene geometry and CPU rasterization. No clinical simulation. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
global.Bench3D=require('../lab/web/bench-3d.js');global.LiverLab=require('../lab/web/liver-lab.js');
const S=require('../lab/web/spatial-lab.js'),N=require('../lab/web/nexo-3d.js'),B=require('../lab/web/shared-bench.js');
const raw=fs.readFileSync(path.join(__dirname,'../lab/assets/nexo/doctor.glb')),actor=N.attachInstrument(N.parse(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength))),sk=N.skin(actor,N.pose(actor,'Idle',0)),view=N.frame(actor);
const meshes={...Bench3D.meshes(S),...LiverLab.geometry().meshes,box:B.box()};let checks=0;const ok=(v,msg)=>{assert(v,msg);checks++};
const base={actor:{x:42,y:160,w:260,h:268},rows:[],wells:[],start:0};
const liver=[{kind:'liver',x:493,y:241,w:120,h:90},{kind:'liver',x:907,y:241,w:120,h:90}],capsule={kind:'capsule',x:425,y:485,w:76,h:42},port={kind:'port',x:873,y:485,w:76,h:42};
const scenes=[['reception',[]],['medicine-read',liver],['medicine-ready',[...liver,capsule,port]]];let result=[];
for(const [name,objects] of scenes){const layout={...base,objects:objects.map(o=>({...o}))},m=B.build(actor,meshes,layout),p=new Float32Array(m.vertexCount*3),n=new Float32Array(p.length);B.write(m,p,n,sk.positions,sk.normals,view,0,layout,0);ok(m.items.filter(i=>i.kind==='object').length===objects.reduce((sum,o)=>sum+(o.kind==='capsule'?3:2),0));ok(m.parts.every(o=>o.start+o.count<=m.vertexCount&&o.idx.every(i=>i<o.count)));for(let i=0;i<p.length;i+=3){ok(Number.isFinite(p[i]+p[i+1]+p[i+2]));ok(Math.abs(Math.hypot(n[i],n[i+1],n[i+2])-1)<1e-4);}
 let frame;const c={width:640,height:360,getContext(){return {createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)}),putImageData(im){frame=im.data.slice();}}}},r=N.cpu(c,m),cam={centerX:0,centerY:0,centerZ:0,height:2};let durations=[];
 for(let j=0;j<12;j++){let t=performance.now();B.write(m,p,n,sk.positions,sk.normals,view,0,layout,j*83);r.draw(p,n,cam,0);durations.push(performance.now()-t);}
 for(const o of layout.objects){let count=0;for(let y=Math.floor(o.y/2);y<Math.ceil((o.y+o.h)/2);y++)for(let x=Math.floor(o.x/2);x<Math.ceil((o.x+o.w)/2);x++)if(frame[(y*640+x)*4+3])count++;ok(count>50,o.kind+' visible');}
 if(name==='medicine-ready'){const before=frame.slice();layout.objects.find(o=>o.kind==='capsule').hidden=true;B.write(m,p,n,sk.positions,sk.normals,view,0,layout,1000);r.draw(p,n,cam,0);let changes=0;for(let i=0;i<frame.length;i+=4){if(frame[i+3]!==before[i+3]){const x=(i/4)%640,y=Math.floor(i/4/640);ok(x>=capsule.x/2-4&&x<=(capsule.x+capsule.w)/2+4&&y>=capsule.y/2-4&&y<=(capsule.y+capsule.h)/2+4,'only capsule changes');changes++;}}ok(changes>50);layout.objects.find(o=>o.kind==='capsule').hidden=false;B.write(m,p,n,sk.positions,sk.normals,view,0,layout,1000);r.draw(p,n,cam,0);ok(frame.every((x,i)=>x===before[i]),'capsule restored');}
 durations.sort((a,b)=>a-b);result.push({name,triangles:m.triangles,vertices:m.vertexCount,frames:durations.length,medianMs:+durations[6].toFixed(2),maxMs:+durations.at(-1).toFixed(2)});r.dispose();}
console.log(JSON.stringify({status:'pass',checks,scenes:result,note:'640x360 CPU, synthetic canvas and static pose, not hardware FPS'}));
