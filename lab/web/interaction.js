/* R41 — Input state, independent of DOM and scientific evidence. */
const Interaction=(()=>{
 const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
 const valid=f=>!!f?.present&&[f.x,f.y,f.ratio].every(Number.isFinite)&&f.x>=0&&f.x<=1&&f.y>=0&&f.y<=1&&f.ratio>=0;
 class Gate{
  constructor({drift=.055}={}){this.drift=drift;this.reset();}
  reset(){this.armed=false;this.down=false;this.anchor=null;this.hover=null;this.opens=0;this.closes=0;this.releases=0;this.start=null;this.at=null;this.status='Abra a mão';}
  feed(f,target,t=performance.now()){
   if(!valid(f)||!Number.isFinite(t)){this.reset();return null;}
   if(this.at!==null&&(t<this.at||t-this.at>550)){this.reset();}this.at=t;
   if(this.down&&(target!==this.anchor||Math.hypot(f.x-this.start[0],f.y-this.start[1])>this.drift||t-this.start[2]>1800)){this.reset();this.status='Pinça cancelada · abra a mão';return null;}
   if(f.ratio>=.43){this.closes=0;if(this.down){this.status='Solte para confirmar';if(++this.releases<2)return null;let a=this.anchor;this.reset();this.status='Confirmado';return a;}this.opens=Math.min(2,this.opens+1);this.armed=this.opens>=2;this.hover=target;this.status=this.armed?(target?'Faça a pinça':'Aponte para uma ação'):'Abra a mão';return null;}
   this.opens=0;this.releases=0;
   if(this.down){this.status='Solte sem sair do alvo';return null;}
   if(!this.armed||!target||target!==this.hover){this.reset();return null;}
   if(f.ratio<=.27){if(++this.closes>=2){this.down=true;this.anchor=target;this.start=[f.x,f.y,t];this.status='Solte sem sair do alvo';}}else this.closes=0;
   return null;
  }
 }
 // A held thumbs-up confirms only a unique, explicitly offered next action.
 class Advance{
  constructor(){this.reset();}
  reset(){this.armed=false;this.neutral=0;this.start=null;this.at=null;this.target=null;this.count=0;this.progress=0;}
  feed(f,target,t){
   if(!valid(f)||!target||!Number.isFinite(t)){this.reset();return null;}
   if(this.at!==null&&(t<=this.at||t-this.at>550))this.reset();this.at=t;
   if(this.target!==target){this.reset();this.target=target;this.at=t;}
   if(f.gesture!=='thumb'){this.start=null;this.count=0;this.progress=0;if(f.ratio>=.43){this.neutral++;this.armed=this.neutral>=2;}else{this.neutral=0;this.armed=false;}return null;}
   this.neutral=0;if(!this.armed)return null;
   if(this.start===null)this.start=t;this.count++;this.progress=Math.min(1,(t-this.start)/650,this.count/5);
   if(this.progress>=1){this.reset();return target;}return null;
  }
 }
 // Grab/release is deliberately separate from click and orbit. No evidence
 // changes until two fresh open frames over the exact matching sample.
 class Transfer{
  constructor(){this.reset();}
  reset(){this.phase='idle';this.source=null;this.opens=0;this.closes=0;this.releases=0;this.at=null;this.started=0;}
  feed(f,source,over,t){
   if(!valid(f)||!Number.isFinite(t)||f.gesture==='thumb'){this.reset();return null;}
   if(this.at!==null&&(t<=this.at||t-this.at>550)){this.reset();}
   this.at=t;
   if(this.phase==='held'){
    if(t-this.started>9000){this.reset();return null;}
    if(f.ratio>=.43){
     if(!over){this.reset();return null;}
     if(++this.releases>=2){const id=this.source;this.reset();return id;}
    }else this.releases=0;
    return null;
   }
   if(f.ratio>=.43){this.closes=0;if(!source){this.reset();return null;}if(this.source!==source){this.source=source;this.opens=0;}this.opens=Math.min(2,this.opens+1);this.phase=this.opens>=2?'armed':'idle';return null;}
   if(this.phase!=='armed'||!source||source!==this.source){this.reset();return null;}
   if(f.ratio<=.27){if(++this.closes>=2){this.phase='held';this.started=t;this.releases=0;}}else this.closes=0;
   return null;
  }
 }
 class Calibration{
  constructor(){this.bounds=null;this.cancel();}
  begin(){this.step=1;this.first=null;this.hold=null;}
  cancel(){this.step=0;this.first=null;this.hold=null;}
  clear(){this.bounds=null;this.cancel();}
  feed(f,t){if(!this.step)return null;if(!valid(f)||f.ratio<.43){this.hold=null;return null;}
   if(!this.hold||t-this.hold.last>500||Math.hypot(f.x-this.hold.x,f.y-this.hold.y)>.04){this.hold={x:f.x,y:f.y,t,last:t,n:1};return null;}
   this.hold.last=t;this.hold.n++;if(t-this.hold.t<700||this.hold.n<4)return null;
   const p=[f.x,f.y];this.hold=null;
   if(this.step===1){this.first=p;this.step=2;return 'second';}
   let [x,y]=this.first;if(p[0]-x<.35||p[1]-y<.35){return 'retry';}
   this.bounds=[x,y,p[0],p[1]];this.cancel();return 'done';
  }
  map(f){if(!valid(f)||!this.bounds)return f;let [x,y,X,Y]=this.bounds;return {...f,x:clamp((f.x-x)/(X-x),0,1),y:clamp((f.y-y)/(Y-y),0,1)};}
 }
 class Idle{
  constructor(t=0,limit=300000,warning=30000){this.limit=limit;this.warning=warning;this.touch(t);}
  touch(t){this.last=t;}
  state(t,eligible){if(!eligible)return 'active';let age=t-this.last;return age>=this.limit?'expired':age>=this.limit-this.warning?'warning':'active';}
 }
 // Relative palm size is only a proxy for distance, not a 3D hand position.
 function zoom(previous,current){if(![previous,current].every(x=>Number.isFinite(x)&&x>0))return 0;let delta=Math.log(current/previous);return Math.abs(delta)<.035?0:clamp(delta,-.12,.12);}
 // Distance in logical screen pixels. Halo only helps the same already
 // acquired target, never a different interactive element.
 function nearRect(x,y,r,pad=24){return [x,y,r?.left,r?.right,r?.top,r?.bottom,pad].every(Number.isFinite)&&pad>=0&&Math.hypot(Math.max(r.left-x,0,x-r.right),Math.max(r.top-y,0,y-r.bottom))<=pad;}
 // Once the exact destination has been entered, bridge a tiny empty gap.
 // Never cross into another control/sample. Leaving the halo clears the latch.
 class DropAssist{
  constructor(){this.reset();}
  reset(){this.target=null;}
  feed(target,exact,near,blocked){if(!target||blocked){this.reset();return false;}if(exact){this.target=target;return true;}if(near&&this.target===target)return true;this.reset();return false;}
 }
 // During a captured manipulation the raw pinch ratio owns the interaction.
 // A transient thumbs-up classification must not steal the gesture.
 function intent(f,captured){return f?.gesture==='thumb'&&captured?{...f,gesture:'point'}:f;}
 // A dwell is used only on explicit exit/reset buttons during calibration.
 // It is not available on any scientific control.
 class Dwell{
  constructor(){this.reset();}
  reset(){this.target=null;this.start=null;this.last=null;this.progress=0;}
  feed(target,t){if(!target||!Number.isFinite(t)){this.reset();return null;}if(target!==this.target||this.last===null||t<=this.last||t-this.last>450){this.target=target;this.start=t;this.last=t;this.progress=0;return null;}this.last=t;this.progress=clamp((t-this.start)/1500,0,1);if(this.progress===1){this.reset();return target;}return null;}
 }
 // R54: two distinct confirmed pinches, not a continuous drag. The
 // destination is bound to the original instrument. No implicit commit.
 class TwoStep{
  constructor(){this.reset();}
  reset(){this.source=null;this.target=null;this.started=null;this.missing=null;}
  select(source,target,t){if(!source||!target||source===target||!Number.isFinite(t))return false;this.source=source;this.target=target;this.started=t;this.missing=null;return true;}
  tick(t,present=true){if(!this.source)return false;if(!Number.isFinite(t)||t<this.started||t-this.started>=20000){this.reset();return false;}if(!present&&this.missing===null)this.missing=t;if(this.missing!==null&&t-this.missing>=1800){this.reset();return false;}if(present)this.missing=null;return true;}
  confirm(target,t){if(!this.tick(t)||!target)return 'none';const result=target===this.target?'apply':target===this.source?'cancel':'wrong';this.reset();return result;}
 }
 // R53: calibrate raw pinch ratios once, then map all gesture consumers to
 // the canonical hysteresis thresholds. Never learn from ordinary actions.
 class PinchProfile{
  constructor(){this.profile=null;this.cancel();}
  begin(t){this.step='open';this.started=t;this.samples=[];this.open=null;this.last=null;}
  cancel(){this.step=null;this.samples=[];this.open=null;this.last=null;}
  clear(){this.profile=null;this.cancel();}
  feed(f,t){
   if(!this.step)return null;
   if(!Number.isFinite(t)||t-this.started>30000){this.cancel();return 'timeout';}
   if(!valid(f)||f.gesture==='thumb'||f.ratio>2){this.samples=[];this.last=null;return null;}
   if(this.last!==null&&(t<=this.last||t-this.last>450))this.samples=[];
   this.last=t;
   if(this.step==='open'&&f.ratio<.28||this.step==='closed'&&(f.ratio>this.open*.78||this.open-f.ratio<.12)){this.samples=[];return null;}
   this.samples.push({r:f.ratio,t});
   const a=this.samples.map(x=>x.r),range=Math.max(...a)-Math.min(...a);
   if(range>.075){this.samples=[{r:f.ratio,t}];return null;}
   if(this.samples.length<5||t-this.samples[0].t<800)return null;
   a.sort((a,b)=>a-b);const mid=a[Math.floor(a.length/2)];this.samples=[];
   if(this.step==='open'){this.open=mid;this.step='closed';return 'closed';}
   const gap=this.open-mid,close=mid+gap*.25,open=mid+gap*.70;
   this.profile={close,open,rest:this.open,pinched:mid};this.cancel();return 'done';
  }
  map(f){if(!valid(f)||!this.profile)return f;const {close,open}=this.profile;return {...f,ratio:Math.max(0,.27+(f.ratio-close)*.16/(open-close))};}
  thresholds(){return this.profile?{close:this.profile.close,open:this.profile.open}:{close:.27,open:.43};}
  progress(t){return this.samples.length?clamp((t-this.samples[0].t)/800,0,1):0;}
 }
 // Counts only deliberate captured interactions. No positions, identities,
 // images or network writes. Consecutive misses offer help, never auto-commit.
 class InputStats{
  constructor(){this.reset();}
  reset(){this.counts={clicks:0,drags:0,thumbs:0,clickCancels:0,dragCancels:0,trackingCancels:0};this.streak=0;}
  success(kind){if(!['clicks','drags','thumbs'].includes(kind))return;this.counts[kind]++;this.streak=0;}
  fail(kind,lost=false){if(!['click','drag'].includes(kind))return;this.counts[kind+'Cancels']++;if(lost)this.counts.trackingCancels++;this.streak++;}
  snapshot(){return {...this.counts};}
 }
 // Only assistance radius changes; a competing exact target always wins.
 function acquisitionPadding(streak,acquired=false){return (acquired?26:12)+Math.min(2,Math.max(0,Number.isFinite(streak)?streak:0))*(acquired?4:2);}
 // Reuse exactly the same validated profile in both pages; no live learning.
 function restoreProfile(raw,calibration,pinch){if(!raw||typeof raw!=='object')return;const v=raw.bounds;if(Array.isArray(v)&&v.length===4&&v.every(x=>Number.isFinite(x)&&x>=0&&x<=1)&&v[2]-v[0]>=.35&&v[3]-v[1]>=.35)calibration.bounds=[...v];const q=raw.pinch;if(q&&[q.close,q.open,q.rest,q.pinched].every(Number.isFinite)&&q.close>=0&&q.open<=2&&q.open-q.close>=.04&&q.pinched>=0&&q.pinched<=q.close&&q.rest>=q.open&&q.rest<=2)pinch.profile={...q};}
 return {restoreProfile,Gate,Advance,Transfer,TwoStep,Dwell,Calibration,Idle,DropAssist,PinchProfile,InputStats,acquisitionPadding,intent,valid,zoom,nearRect};
})();
if(typeof module!=='undefined')module.exports=Interaction;
