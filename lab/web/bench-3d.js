'use strict';
/* R83 — small, depth-tested 3D views for the public bench. All states are visual
   projections of already committed evidence; no clinical or kinetic model. */
const Bench3D=(()=>{
 const clamp=t=>Math.max(0,Math.min(1,t));
 // Surface of revolution, around the Y axis. Profile entries [radius,y].
 function lathe(profile,segments=32){const vertices=[],indices=[];for(let k=0;k<profile.length;k++){const [r,y]=profile[k],a=profile[Math.max(0,k-1)],b=profile[Math.min(profile.length-1,k+1)],dr=b[0]-a[0],dy=b[1]-a[1],len=Math.hypot(dr,dy)||1;for(let j=0;j<=segments;j++){const t=j/segments*2*Math.PI,c=Math.cos(t),s=Math.sin(t);vertices.push(r*c,y,r*s,dy*c/len,-dr/len,dy*s/len);}}for(let i=0;i<profile.length-1;i++)for(let j=0;j<segments;j++){const a=i*(segments+1)+j,b=a+segments+1;indices.push(a,b,a+1,a+1,b,b+1);}return {vertices:new Float32Array(vertices),indices:new Uint16Array(indices)};}
 // Profiles run from bottom centre to top centre. Positive reaction rearranges
 // the same nine cell objects, never changes their number or invents a rate.
 const spread=[[-.66,-.55],[0,-.72],[.66,-.55],[-.83,0],[0,0],[.83,0],[-.66,.55],[0,.72],[.66,.55]],cluster=[[-.66,-.36],[-.39,-.42],[-.54,-.12],[.40,-.44],[.67,-.39],[.55,-.15],[-.17,.52],[.10,.48],[.00,.72]];
 const object=(kind,id,p,color,s=1,stretch=[1,1,1],rx=0,ry=0)=>({kind,id,p,color,s,stretch,rx,ry,focus:true});
 function bloodObjects(positive,t=1){let f=positive?clamp(t):0;f=f*f*(3-2*f);return [object('well',20,[0,-.15,0],[.57,.75,.73],1,[1.20,1,1]),object('fluid',21,[0,-.008,0],[.88,.62,.51],1,[1.20,1,1]),...spread.map(([x,z],i)=>object('rbc',i+1,[1.20*(x+(cluster[i][0]-x)*f),.14+(i%3)*.018,z+(cluster[i][1]-z)*f],[.70,.09,.12],.215,[1,.73,1],(i%3-1)*.13,i*.91))];}
 function sideways(m){const v=m.vertices;for(let i=0;i<v.length;i+=3){const x=v[i],y=v[i+1];v[i]=y;v[i+1]=-x;}return m;}
 function meshes(S){return {well:lathe([[0,-.24],[1.08,-.24],[1.29,-.16],[1.39,-.03],[1.39,.14],[1.34,.20],[1.25,.20],[1.16,.10],[1.08,-.045],[0,-.045]]),fluid:lathe([[0,-.03],[1.13,-.03],[1.13,.04],[1.08,.05],[0,.05]]),rbc:S.mesh('rbc',10,18),capA:sideways(lathe([[0,-1.0],[.12,-.98],[.23,-.92],[.31,-.83],[.35,-.70],[.35,-.015],[0,-.015]],24)),capB:sideways(lathe([[0,.015],[.35,.015],[.35,.70],[.31,.83],[.23,.92],[.12,.98],[0,1]],24)),seam:sideways(lathe([[0,-.015],[.352,-.015],[.352,.015],[0,.015]],24)),port:lathe([[0,-.26],[.76,-.26],[.92,-.18],[.92,.16],[.84,.23],[.58,.23],[.50,.12],[.50,-.09],[0,-.09]],32),portbase:lathe([[0,-.22],[1.02,-.22],[1.06,-.12],[1.06,.01],[0,.01]],32)};}
 function capsuleObjects(){// axis Y rotated to a slightly diagonal presentation
  return [object('capA',1,[0,0,0],[.97,.86,.57],1,[1,1,1],.22,.12),object('capB',2,[0,0,0],[.72,.38,.13],1,[1,1,1],.22,.12),object('seam',3,[0,0,0],[.48,.33,.19],1,[1,1,1],.22,.12)];}
 function portObjects(){return [object('portbase',1,[0,-.19,0],[.24,.48,.46]),object('port',2,[0,0,0],[.57,.79,.72])];}
 let shared=null,cache=new Map(),frames=new Map();
 function resources(){if(!shared){const canvas=document.createElement('canvas');canvas.width=320;canvas.height=128;const ms={...meshes(SpatialLab),...LiverLab.geometry().meshes};shared={canvas,ms,renderer:SpatialLab.software(canvas,ms,{transparentBackground:true})};}return shared;}
 function draw(kind,positive=false,t=1){let {canvas,renderer}=resources();let objs,cam;
  if(kind==='blood'){objs=bloodObjects(positive,t);cam={yaw:0,pitch:.66,distance:3.38,target:[0,-.04,.13]};}
  else if(kind==='capsule'){objs=capsuleObjects();cam={yaw:.10,pitch:.38,distance:2.65,target:[0,0,0]};}
  else if(kind==='port'){objs=portObjects();cam={yaw:.10,pitch:.67,distance:2.75,target:[0,0,0]};}
  else if(kind==='liver'){objs=LiverLab.geometry().objects;cam={yaw:-.10,pitch:.13,distance:5.3,target:[-.05,.06,0]};}
  else throw Error('Objeto desconhecido');
  renderer.draw(SpatialLab.camera(cam,canvas.width/canvas.height),objs);return canvas;
 }
 function picture(kind,positive=false){const key=kind+':'+positive;if(!cache.has(key)){const c=draw(kind,positive),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let x0=c.width,y0=c.height,x1=-1,y1=-1;for(let y=0;y<c.height;y++)for(let x=0;x<c.width;x++)if(d[(y*c.width+x)*4+3]){x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y);}if(x1<x0)throw Error('Objeto invisível');const crop=document.createElement('canvas');crop.width=x1-x0+7;crop.height=y1-y0+7;crop.getContext('2d').drawImage(c,x0,y0,x1-x0+1,y1-y0+1,3,3,x1-x0+1,y1-y0+1);cache.set(key,crop.toDataURL());}return cache.get(key);}
 function liver(host){if(!host)return false;try{let image=document.createElementNS('http://www.w3.org/2000/svg','image');image.setAttribute('href',picture('liver'));image.setAttribute('x','67');image.setAttribute('y','23');image.setAttribute('width','129');image.setAttribute('height','96');image.setAttribute('preserveAspectRatio','xMidYMid meet');host.replaceChildren(image);host.dataset.bench3d='liver';return true;}catch{return false;}}
 function instrument(host,kind){if(!host)return false;try{const url=picture(kind);host.style.setProperty('--r83-object',`url("${url}")`);host.classList.add('r83-object');return true;}catch{return false;}}
 // Animation lives only on the new well. Static wells use shared snapshots; an
 // interrupted scene cancels itself, and reduced motion shows the final state.
 function mountWell(field,{positive=false,recent=false,reduced=false}={}){if(!field)return false;let cv,ctx;try{cv=document.createElement('canvas');cv.width=320;cv.height=128;cv.className='r83-well-canvas';cv.setAttribute('aria-hidden','true');ctx=cv.getContext('2d');if(!ctx)throw Error('2D indisponível');const initial=positive&&(!recent||reduced);if(!frames.has(initial)){const c=draw('blood',initial,1);frames.set(initial,c.getContext('2d').getImageData(0,0,c.width,c.height));}ctx.putImageData(frames.get(initial),0,0);field.append(cv);field.classList.add('r83-volume');field.dataset.bench3d='ready';if(recent&&!reduced&&positive){const start=performance.now();let last=-Infinity;function tick(now){if(!field.isConnected)return;try{const media=matchMedia('(prefers-reduced-motion: reduce)');let t=media.matches?1:clamp((now-start-150)/680);if(now-last>=70||t===1){ctx.clearRect(0,0,cv.width,cv.height);ctx.drawImage(draw('blood',true,t),0,0);last=now;}if(t<1)requestAnimationFrame(tick);else field.dataset.bench3d='settled';}catch{cv.remove();field.classList.remove('r83-volume');field.dataset.bench3d='fallback';}}requestAnimationFrame(tick);}return true;}catch{cv?.remove();field.classList.remove('r83-volume');field.dataset.bench3d='fallback';return false;}}
 return {lathe,meshes,bloodObjects,capsuleObjects,portObjects,mountWell,instrument,liver};
})();
if(typeof module!=='undefined')module.exports=Bench3D;
