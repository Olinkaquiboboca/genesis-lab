'use strict';
/* RC6: a reversible view-only interaction. No case or ledger dependency. */
const ClinicalOrbit=(()=>{
 const wrap=x=>((x+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI;
 const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
 function create(){let owner=null,phase='idle',candidate=null,opens=0,closes=0,releases=0,last=null,start=0,previous=null;
  const reset=()=>{owner=null;phase='idle';candidate=null;opens=closes=releases=0;last=null;previous=null;};
  function feed(f,target,x,t){
   if(!f?.present||!Number.isFinite(f.ratio)||!Number.isFinite(x)||!Number.isFinite(t)||last!==null&&(t<=last||t-last>550)){const was=owner;reset();return {consume:!!was,end:was};}last=t;
   if(owner){if(!owner.isConnected||owner.closest?.('[hidden]')||t-start>9000){const end=owner;reset();return {consume:true,end};}if(f.ratio>=.43){if(++releases>=2){const end=owner;reset();return {consume:true,end};}return {consume:true};}releases=0;const delta=clamp(x-previous,-.12,.12);previous=x;return {consume:true,target:owner,delta};}
   if(!target||f.gesture==='thumb'){reset();return {consume:false};}
   if(candidate!==target){candidate=target;opens=closes=0;phase='idle';}
   if(f.ratio>=.43){closes=0;opens=Math.min(2,opens+1);phase=opens===2?'armed':'idle';}
   else if(phase==='armed'&&f.ratio<=.27){if(++closes>=2){owner=target;start=t;previous=x;return {consume:true,begin:owner};}}else closes=0;
   return {consume:true};
  }
  return {feed,reset,held:()=>owner};
 }
 function mount(surface,update){let pointer=null,previous=0,angle=0;const paint=()=>{surface.setAttribute('aria-valuenow',String(Math.round(angle*180/Math.PI)));update(angle);};
  const move=delta=>{if(Number.isFinite(delta)){angle=clamp(angle+delta*5,-Math.PI,Math.PI);paint();}};
  const end=()=>{const p=pointer;pointer=null;if(p!==null&&surface.hasPointerCapture?.(p))surface.releasePointerCapture(p);surface.classList.remove('rc6-grabbed');};
  surface.dataset.clinicalOrbit='';surface.tabIndex=0;surface.setAttribute('role','slider');surface.setAttribute('aria-label','Girar modelos de referência');surface.setAttribute('aria-valuemin','-180');surface.setAttribute('aria-valuemax','180');surface.setAttribute('aria-valuenow','0');surface.setAttribute('aria-describedby','rc6-orbit-hint');
  surface.addEventListener('pointerdown',e=>{if(!e.isPrimary||e.button!==0||pointer!==null||surface.classList.contains('rc6-gesture-held'))return;pointer=e.pointerId;previous=e.clientX;surface.setPointerCapture(pointer);surface.focus({preventScroll:true});surface.classList.add('rc6-grabbed');});
  surface.addEventListener('pointermove',e=>{if(e.pointerId!==pointer)return;move((e.clientX-previous)/Math.max(1,surface.clientWidth));previous=e.clientX;});
  for(const name of ['pointerup','pointercancel','lostpointercapture'])surface.addEventListener(name,e=>{if(e.pointerId===pointer)end();});
  surface.addEventListener('keydown',e=>{if(!['ArrowLeft','ArrowRight','Home','End','Escape'].includes(e.key))return;e.preventDefault();if(e.key==='Escape'){end();return;}if(e.key==='Home'||e.key==='End'){angle=e.key==='Home'?-Math.PI:Math.PI;paint();}else move((e.key==='ArrowLeft'?-1:1)*Math.PI/36/5);});
  surface.orbitMove=delta=>{if(pointer===null)move(delta*Math.min(3,innerWidth/Math.max(1,surface.clientWidth)));};surface.orbitStart=()=>{if(pointer===null)surface.classList.add('rc6-gesture-held');};surface.orbitEnd=()=>surface.classList.remove('rc6-gesture-held');
  return {reset(){angle=0;paint();},cancel(){end();surface.orbitEnd();}};
 }
 return {create,mount,wrap};
})();
if(typeof module!=='undefined')module.exports=ClinicalOrbit;
