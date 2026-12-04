'use strict';
/* R86: shared doctor, counter and scene-specific scientific objects. The DOM is
   still the authoritative interaction layer; projection never commits evidence. */
const SharedBench=(()=>{
 const H=2,unit=H/720;
 const screen=(x,y,z=0)=>[(x-640)*unit,(360-y)*unit,z];
 function box(){let vertices=[],indices=[];for(const [n,u,v] of [[[0,0,1],[1,0,0],[0,1,0]],[[0,0,-1],[-1,0,0],[0,1,0]],[[1,0,0],[0,0,-1],[0,1,0]],[[-1,0,0],[0,0,1],[0,1,0]],[[0,1,0],[1,0,0],[0,0,-1]],[[0,-1,0],[1,0,0],[0,0,1]]]){let k=vertices.length/6;for(const [a,b] of [[-1,-1],[1,-1],[1,1],[-1,1]])vertices.push(...n.map((x,i)=>x+a*u[i]+b*v[i]),...n);indices.push(k,k+1,k+2,k,k+2,k+3);}return {vertices:new Float32Array(vertices),indices:new Uint16Array(indices)};}
 const toLinear=c=>c.map(v=>Math.pow(v,2.2));
 // Enlarged symbolic antibody bridges, derived exclusively from a committed
 // positive well. Not molecular scale, kinetics, or a count of antibodies.
 function bridges(cells,t){const links=[];for(const [a,b] of [[1,2],[4,5],[7,8]]){const u=cells.find(o=>o.id===a).p,v=cells.find(o=>o.id===b).p;const dx=v[0]-u[0],dz=v[2]-u[2],d=Math.hypot(dx,dz)||1,ex=dx/d,ez=dz/d;const mid=[(u[0]+v[0])/2,.32,(u[2]+v[2])/2],tipA=[mid[0]-ex*.14,.32,mid[2]-ez*.14],tipB=[mid[0]+ex*.14,.32,mid[2]+ez*.14],fork=[mid[0]-ez*.095,.32,mid[2]+ex*.095],stem=[fork[0]-ez*.11,.32,fork[2]+ex*.11];for(const [from,to] of [[tipA,fork],[tipB,fork],[fork,stem]]){let x=to[0]-from[0],z=to[2]-from[2];links.push({p:from.map((v,i)=>(v+to[i])/2),stretch:[Math.hypot(x,z)/2,.024,.024],s:Math.max(0,Math.min(1,(t-.45)/.4)),rx:0,ry:-Math.atan2(z,x)});}}return links;}
 function build(actor,meshes,layout){let count=actor.vertexCount,parts=actor.parts.slice(),items=[];
  const append=(mesh,color,kind,data)=>{let c=mesh.vertices.length/6;parts.push({start:count,count:c,idx:mesh.indices,color:toLinear(color)});items.push({mesh,start:count,kind,data});count+=c;};
  // Each sample rack is a physical shallow tray, behind its two wells.
  // Shared counter in front of the doctor's lower body. Raised sample racks
  // sit over its back edge. Depth, not a sprite mask, occludes her legs.
  append(meshes.box,[.15,.28,.30],'counter',{x:38,y:411,w:306,h:218});
  append(meshes.box,[.20,.35,.36],'cabinet',{x:52,y:431,w:278,h:168});
  append(meshes.box,[.38,.54,.52],'kick',{x:38,y:619,w:306,h:8});
  append(meshes.box,[.49,.65,.62],'countertop',{x:38,y:397,w:306,h:26});
  append(meshes.box,[.24,.40,.42],'frontedge',{x:38,y:421,w:306,h:9});
  for(const r of layout.rows){append(meshes.box,[.23,.37,.39],'rack',r);append(meshes.box,[.13,.25,.28],'lip',r);}
  for(const r of layout.wells){for(const o of Bench3D.bloodObjects(false))append(meshes[o.kind],o.color,'well',{r,id:o.id});if(layout.mechanisms&&r.positive)for(let id=0;id<9;id++)append(meshes.box,[.60,.94,.82],'bridge',{r,id});}
  const liverObjects=(layout.objects||[]).some(r=>r.kind==='liver')?LiverLab.geometry().objects:[];
  for(const r of layout.objects||[]){let objs=r.kind==='liver'?liverObjects:r.kind==='capsule'?Bench3D.capsuleObjects():Bench3D.portObjects();for(const o of objs)append(meshes[o.kind],o.color,'object',{r,o});}
  return {vertexCount:count,triangles:parts.reduce((n,p)=>n+p.idx.length/3,0),parts,items,actorCount:actor.vertexCount};
 }
 // Supports sit only under the well fields, never under names or controls.
 function rackRect(layout,row){const i=layout.rows.indexOf(row),w=layout.wells.slice(i*2,i*2+2);if(w.length!==2)return row;const x=Math.min(...w.map(v=>v.x))-8,right=Math.max(...w.map(v=>v.x+v.w))+8,y=Math.min(...w.map(v=>v.y))+Math.min(...w.map(v=>v.h))*.84;return {x,y,w:right-x,h:Math.min(...w.map(v=>v.h))*.16};}
 // Small bounded camera-like emphasis applied to the actual well geometry.
 function wellFocus(recent,elapsed){const t=Math.max(0,Math.min(1,elapsed/1050));const pulse=recent&&t>0&&t<1?Math.sin(Math.PI*t):0;return {scale:1+.12*pulse,tilt:.62+.06*pulse};}
 function write(model,p,n,actorP,actorN,view,yaw,layout,time){let c=Math.cos(yaw),s=Math.sin(yaw),a=layout.actor,scale=a.h*unit/view.height*1.10,center=screen(a.x+a.w/2,a.y+a.h/2,-.16);
  for(let j=0;j<actorP.length;j+=3){let x=actorP[j]-view.centerX,y=actorP[j+1]-view.centerY,z=actorP[j+2]-view.centerZ;p[j]=center[0]+(c*x+s*z)*scale;p[j+1]=center[1]+y*scale;p[j+2]=center[2]+(-s*x+c*z)*scale;n[j]=c*actorN[j]+s*actorN[j+2];n[j+1]=actorN[j+1];n[j+2]=-s*actorN[j]+c*actorN[j+2];}
  const state=new Map(layout.wells.map(r=>[r.id,Bench3D.bloodObjects(r.positive,r.recent?Math.max(0,Math.min(1,(time-layout.start-120)/680)):1)]));
  const links=new Map(layout.mechanisms?layout.wells.filter(r=>r.positive).map(r=>[r.id,bridges(state.get(r.id),r.recent?Math.max(0,Math.min(1,(time-layout.start-120)/680)):1)]):[]);
  for(const item of model.items){const {mesh,start,kind,data}=item;let center,sc,stretch,rx=0,ry=0,shift=[0,0,0],tilt=0,base=0;
   if(kind==='well'||kind==='bridge'){let {r,id}=data,o=kind==='bridge'?links.get(r.id)[id]:state.get(r.id).find(x=>x.id===id);center=screen(r.x+r.w/2,r.y+r.h/2,.24);sc=Math.min(r.w/3.6,r.h/2.05)*unit;stretch=o.stretch;shift=o.p;rx=o.rx;ry=o.ry;const focus=wellFocus(r.recent,time-layout.start);tilt=focus.tilt;sc*=focus.scale;base=sc;sc*=o.s;}
   else if(kind==='object'){const {r,o}=data;center=screen(r.x+r.w/2,r.y+r.h/2,.23);sc=Math.min(r.w/(r.kind==='liver'?4.25:2.25),r.h/(r.kind==='liver'?2.6:1.65))*unit;stretch=o.stretch||[1,1,1];shift=o.p;rx=o.rx||0;ry=o.ry||0;tilt=r.kind==='port'?.65:r.kind==='capsule'?.38:.12;base=sc;sc*=o.s*(r.hidden?0:1);}
   else {const r=kind==='rack'||kind==='lip'?rackRect(layout,data):data,desk=['counter','countertop','frontedge','cabinet','kick'].includes(kind);center=screen(r.x+r.w/2,r.y+r.h/2+(kind==='lip'?r.h*.42:0),desk?(kind==='cabinet'||kind==='kick'?.045:-.015):kind==='lip'?.11:.045);sc=unit;stretch=[r.w*.49,kind==='lip'?3:r.h*.49,desk?12:kind==='lip'?5:16];tilt=desk?(kind==='countertop'?.18:0):kind==='lip'?0:.10;}
   let cy=Math.cos(ry),sy=Math.sin(ry),cx=Math.cos(rx),sx=Math.sin(rx),ct=Math.cos(tilt),st=Math.sin(tilt),v=mesh.vertices;
   function rot(x,y,z){let a=cy*x+sy*z,b=-sy*x+cy*z;return [a,cx*y-sx*b,sx*y+cx*b];}
   for(let j=0;j<v.length;j+=6){let k=start*3+j/2,[x,y,z]=rot(v[j]*stretch[0]*sc,v[j+1]*stretch[1]*sc,v[j+2]*stretch[2]*sc);if(kind==='well'||kind==='bridge'||kind==='object'){x+=shift[0]*base;y+=shift[1]*base;z+=shift[2]*base;}p[k]=center[0]+x;p[k+1]=center[1]+ct*y-st*z;p[k+2]=center[2]+st*y+ct*z;let [nx,ny,nz]=rot(v[j+3]/stretch[0],v[j+4]/stretch[1],v[j+5]/stretch[2]),len=Math.hypot(nx,ny,nz)||1;n[k]=nx/len;n[k+1]=(ct*ny-st*nz)/len;n[k+2]=(st*ny+ct*nz)/len;}
  }
 }
 function mount(host,actor,renderers,onLoss=()=>{}){const stage=host.closest('#stage');if(!stage)return null;let canvas,renderer,scene,layout,model,p,n,failedScene=null,frames=0,ms=0,meshCache=null;
  function clear(){renderer?.dispose();renderer=null;canvas?.remove();canvas=null;stage.classList.remove('r84-shared');delete stage.dataset.sharedBench;delete stage.dataset.sharedScene;scene=null;}
  function rect(e){let a=e.getBoundingClientRect(),b=stage.getBoundingClientRect(),sx=1280/b.width,sy=720/b.height;return {x:(a.x-b.x)*sx,y:(a.y-b.y)*sy,w:a.width*sx,h:a.height*sy};}
  const anchors=()=>[...stage.querySelectorAll('.mission-factories .r81-liver image,.r82-drug-source .r82-capsule.r83-object,.r82-drug-port .r82-port-icon.r83-object')].map(e=>({e,kind:e.closest('.r81-liver')?'liver':e.classList.contains('r82-capsule')?'capsule':'port',...rect(e)}));
  function create(root,now,reduced){clear();failedScene=null;scene=root;const wells=[...root.querySelectorAll('.mission-well')];if(wells.length!==0&&wells.length!==4)throw Error('Bancada incompleta');layout={mechanisms:true,actor:rect(host.querySelector('.nexo-3d')),rows:[...root.querySelectorAll('.mission-sample')].map(rect),wells:wells.map(b=>({...rect(b.querySelector('.abo-field')),id:b.id,positive:b.dataset.reaction==='positive',recent:!reduced&&b.classList.contains('mission-new-reaction')})),objects:anchors(),start:now};if(!meshCache)meshCache={...Bench3D.meshes(SpatialLab),...LiverLab.geometry().meshes,box:box()};model=build(actor,meshCache,layout);p=new Float32Array(model.vertexCount*3);n=new Float32Array(p.length);
   const make=()=>{let c=document.createElement('canvas');c.className='r84-shared-canvas';c.width=1152;c.height=648;c.setAttribute('aria-hidden','true');return c;};canvas=make();try{renderer=renderers.webgl(canvas,model);}catch{canvas=make();renderer=renderers.cpu(canvas,model);}canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();failedScene=scene;clear();onLoss();});stage.insertBefore(canvas,stage.querySelector('#world'));}
  return {draw(actorP,actorN,view,yaw,now,reduced){const tray=stage.querySelector('#world > .scene');if(!tray||!stage.classList.contains('mission-mode')){clear();return false;}if(tray===failedScene)return false;try{let begin=performance.now();if(scene!==tray||!renderer)create(tray,now,reduced);for(const [i,row] of [...tray.querySelectorAll('.mission-sample')].entries())Object.assign(layout.rows[i],rect(row));for(const [i,b] of [...tray.querySelectorAll('.mission-well')].entries())Object.assign(layout.wells[i],rect(b.querySelector('.abo-field')));Object.assign(layout.actor,rect(host.querySelector('.nexo-3d')));for(const o of layout.objects){Object.assign(o,rect(o.e));o.hidden=o.kind==='capsule'&&!!o.e.closest('.is-held,.step-selected');}if(reduced)layout.wells.forEach(r=>r.recent=false);write(model,p,n,actorP,actorN,view,yaw,layout,now);renderer.draw(p,n,{centerX:0,centerY:0,centerZ:0,height:H},0);stage.classList.add('r84-shared');stage.dataset.sharedBench=renderer.type;stage.dataset.sharedScene=layout.wells.length?'blood':layout.objects.length?'medicine':'reception';frames++;ms=performance.now()-begin;return true;}catch{failedScene=tray;clear();return false;}},hide:clear,stats:()=>({active:!!renderer,frames,drawMs:ms,triangles:model?.triangles||0,objects:layout?.objects?.length||0,scene:stage.dataset.sharedScene||'none',renderer:renderer?.type||'none'})};
 }
 return {box,screen,rackRect,build,write,mount,bridges,wellFocus};
})();
if(typeof module!=='undefined')module.exports=SharedBench;
