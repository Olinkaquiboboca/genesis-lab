'use strict';
/* Local Foley-style audio, independent from narration and scientific evidence. */
const MissionAudio=(()=>{
 const clips=Object.freeze({pick:'pick',drop:'drop',scan:'scan',dose:'dose',read:'read',discover:'discover',reply:'reply',clump:'clump',retry:'retry'});
 function create(make=()=>new Audio(),speaking=()=>false,report=()=>{}){
  let enabled=false,serial=0,current=null,last='',lastAt=-Infinity,played=0;
  function stop(){serial++;if(current){current.pause();current=null;}}
  function play(name,now=performance.now()){
   if(!enabled||!Object.hasOwn(clips,name)||name===last&&now-lastAt<180)return false;
   stop();last=name;lastAt=now;const token=serial;const a=make();current=a;a.src='/sfx/'+clips[name]+'.wav';a.volume=speaking()?.18:.40;
   try{Promise.resolve(a.play()).then(()=>{if(token===serial){played++;report('ready');}}).catch(()=>{if(token===serial)report('blocked');});}catch{if(token===serial)report('blocked');}return true;
  }
  return {play,stop,toggle(value){enabled=!!value;if(!enabled)stop();else {last='';lastAt=-Infinity;}report(enabled?'ready':'off');return enabled;},stats:()=>({enabled,played,last})};
 }
 return {clips,create};
})();
if(typeof module!=='undefined')module.exports=MissionAudio;
