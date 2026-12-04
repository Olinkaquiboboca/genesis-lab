'use strict';
// Clinical adapter: never writes evidence. Only activates existing semantic controls.
const ClinicalInput=(()=>{
 function targetAt(node){const t=node?.closest('button,input[type=radio],input[type=checkbox],label,summary,#legacy,a[href]');if(!t)return null;const n=t.matches('label')?t.querySelector('input'):t;return n&&!n.disabled&&n.isConnected?n:null;}
 // Visual labels can be much larger than their checkbox or radio.
 function visual(n){return n?.matches?.('input[type=radio],input[type=checkbox]')?n.closest('label')||n:n;}
 function resolveDOM(node,x,y,scope,sticky){
  const allowed=n=>!!(n&&n.isConnected&&!n.disabled&&!n.closest('[hidden],[inert],details:not([open]) > :not(summary)')&&scope.contains(n));
  const visible=n=>{if(!allowed(n))return false;const v=visual(n),r=v.getBoundingClientRect();if(!r.width||!r.height||r.left<0||r.right>innerWidth+1||r.top<0||r.bottom>innerHeight+1)return false;const hit=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return !!hit&&(v===hit||v.contains(hit));};
  const exact=node?.closest('button,input[type=radio],input[type=checkbox],label,summary,#legacy,a[href]');
  if(exact){const n=targetAt(node);return n&&visible(n)?n:null;}
  // A competing control or a manipulation surface always owns the pointer.
  if(!node||!scope.contains(node)||node.closest('[data-clinical-orbit]'))return null;
  const near=(n,pad)=>allowed(n)&&!n.hasAttribute('data-clinical-source')&&!n.hasAttribute('data-clinical-drop')&&Interaction.nearRect(x,y,visual(n).getBoundingClientRect(),pad)&&visible(n);
  if(sticky&&near(sticky,28))return sticky;
  const candidates=[...new Set([...scope.querySelectorAll('button,input[type=radio],input[type=checkbox],summary,#legacy,a[href]')].filter(n=>near(n,12)))];
  return candidates.length===1?candidates[0]:null;
 }
 function create({root,enabled,status,cursor,point,activate,resolve=null,now=()=>performance.now()}){
  const orbit=typeof ClinicalOrbit!=='undefined'?ClinicalOrbit.create():null;const gate=new Interaction.Gate({drift:.085}),advance=new Interaction.Advance(),transfer=new Interaction.Transfer();let last=0,selected=null,selectedAt=0,hover=null,releaseTarget=null,focus=null;const stats=new Interaction.InputStats();
  const clear=()=>{orbit?.held()?.orbitEnd?.();orbit?.reset();gate.reset();advance.reset();transfer.reset();selected?.classList.remove('m5-selected');selected=null;selectedAt=0;releaseTarget=null;hover?.classList.remove('m5-hover');hover=null;focus=null;cursor.hidden=true;delete cursor.dataset.ready;delete cursor.dataset.advance;cursor.classList.remove('held');delete cursor.dataset.instrument;};
  function feed(f,t=now()){
   if(!enabled()||!Interaction.valid(f)){if(enabled()&&(gate.down||orbit?.held()||transfer.phase==='held'))stats.fail(gate.down?'click':'drag',true);clear();status('Abra a mão · mouse e teclado disponíveis');return;}
   last=t;const {x,y,node}=point(f);cursor.hidden=false;cursor.style.left=x+'px';cursor.style.top=y+'px';
   const modal=root.querySelector('dialog[open]'),options=typeof document!=='undefined'?document.querySelector('#clinical-options-panel:not([hidden])'):null,scope=modal||options||root;
   const target=resolve?resolve(node,x,y,modal||options||document.body,gate.anchor||focus):targetAt(node);focus=target;
   const painted=visual(target);if(hover!==painted){hover?.classList.remove('m5-hover');hover=painted;hover?.classList.add('m5-hover');}cursor.dataset.ready=target?'yes':'no';
   const source=scope.querySelector('[data-clinical-source]'),dest=target?.hasAttribute('data-clinical-drop')?target:null;
   // A captured rotation is exclusive: moving across a button cannot activate it.
   if(orbit&&!source&&!selected){const surface=!modal&&!options&&!target?node?.closest('[data-clinical-orbit]'):null;const result=orbit.feed(f,surface,x/Math.max(1,innerWidth),t);if(result.end)result.end.orbitEnd?.();if(result.begin)result.begin.orbitStart?.();if(result.target)result.target.orbitMove?.(result.delta);if(result.consume){gate.reset();advance.reset();cursor.classList.toggle('held',!!orbit.held());status(orbit.held()?'Gire com a mão · abra para soltar':'Pinça e arraste para girar');return;}}
   if(selected&&(!selected.isConnected||selected!==source||source.disabled||t-selectedAt>20000)){clear();return;}
   if(source&&!selected){const was=transfer.phase;if(was==='held'&&f.ratio>=.43){const candidate=dest||(target===source?source:null);if(releaseTarget&&candidate!==releaseTarget){clear();status('Transporte cancelado · destino mudou');return;}releaseTarget=candidate;}else releaseTarget=null;const result=transfer.feed(Interaction.intent(f,was==='held'),target===source?source:null,!!dest||target===source,t);cursor.classList.toggle('held',transfer.phase==='held');if(transfer.phase==='held')cursor.dataset.instrument='pipette';else delete cursor.dataset.instrument;if(result){if(dest){stats.success('drags');clear();activate(dest);return;}if(target===source){clear();selected=source;selectedAt=t;source.classList.add('m5-selected');status('Pipeta selecionada · confirme a amostra');return;}}if(was==='held'||transfer.phase==='held'){gate.reset();advance.reset();status(transfer.phase==='held'?'Pipeta na mão · solte sobre uma amostra':'Transporte cancelado · abra a mão');return;}}
   const nexts=[...scope.querySelectorAll('[data-clinical-next]:not(:disabled)')].filter(n=>{const r=n.getBoundingClientRect();if(!n.getClientRects().length||r.bottom>innerHeight||r.top<0)return false;if(!resolve)return true;const x=r.left+r.width/2,y=r.top+r.height/2;return resolve(document.elementFromPoint(x,y),x,y,scope,null)===n;});
   f=Interaction.intent(f,gate.down);if(f.gesture==='thumb'){gate.reset();const n=advance.feed(f,nexts.length===1?nexts[0]:null,t);if(n){stats.success('thumbs');clear();activate(n);}else{cursor.dataset.advance=String(Math.round(advance.progress*100));status(nexts.length===1?'Joinha · '+Math.round(advance.progress*100)+'% para avançar':'Use a pinça para escolher');}return;}
   advance.feed(f,nexts.length===1?nexts[0]:null,t);delete cursor.dataset.advance;
   const wasDown=gate.down;const click=gate.feed(f,target,t);if(wasDown&&!gate.down&&!click)stats.fail('click');cursor.classList.toggle('held',gate.down);status(selected?'Pipeta selecionada · confirme a amostra':gate.status);
   if(click){if(click===source){if(selected===source){clear();return;}selected=source;selectedAt=t;source.classList.add('m5-selected');transfer.reset();status('Pipeta selecionada · confirme a amostra');return;}if(click.hasAttribute('data-clinical-drop')&&!selected){status('Escolha a pipeta antes da amostra');return;}if(selected){if(click===selected){clear();return;}if(!click.hasAttribute('data-clinical-drop')){clear();return;}}stats.success('clicks');clear();activate(click);}
  }
  return {feed,clear,selectSource(n){if(selected===n){clear();return;}clear();selected=n;selectedAt=now();n.classList.add('m5-selected');status('Pipeta selecionada · confirme a amostra');},expire(t=now()){if(last&&t-last>550){if(gate.down||orbit?.held()||transfer.phase==='held')stats.fail(gate.down?'click':'drag',true);clear();last=0;status('Mão não detectada · abra a mão para retomar');}},snapshot:()=>({counts:stats.snapshot(),focus:focus?.id||null,held:transfer.phase==='held',selected:!!selected,armed:gate.armed,orbit:!!orbit?.held()})};
 }
 // Calibration uses raw frames, never the scientific action dispatcher.
 function createCalibration(calibration,pinch){let mode=null,started=0;const dwell=new Interaction.Dwell();return {
  get mode(){return mode;},get progress(){return dwell.progress;},
  begin(kind,t){if(!['area','pinch'].includes(kind))return false;this.end();mode=kind;started=t;if(kind==='area')calibration.begin();else pinch.begin(t);return true;},
  end(reset=false){if(mode==='area'){if(reset)calibration.clear();else calibration.cancel();}if(mode==='pinch'){if(reset)pinch.clear();else pinch.cancel();}mode=null;dwell.reset();},
  feed(f,t,exit=null){if(!mode)return null;if(t-started>30000){this.end();return 'timeout';}if(Interaction.valid(f)&&dwell.feed(exit,t)){const result=exit==='default'?'default':'cancel';this.end(result==='default');return result;}if(!exit)dwell.reset();if(exit)return null;const result=mode==='area'?calibration.feed(pinch.map(f),t):pinch.feed(f,t);if(result==='done'||result==='timeout')this.end();return result;}
 };}
 function mount(root){
  const $=id=>document.getElementById(id),toggle=$('clinical-hand'),cursor=$('clinical-cursor'),message=$('clinical-hand-status'),live=$('clinical-live-input'),panel=$('clinical-options-panel'),wizard=$('clinical-calibration');
  let on=false,seq=null,polling=false,stopped=false,generation=0,explicit=false,lastFrame=0;
  const calibration=new Interaction.Calibration(),pinch=new Interaction.PinchProfile(),setup=createCalibration(calibration,pinch);
  try{const raw=JSON.parse(sessionStorage.getItem('genesis.clinical.input'));if(raw){explicit=true;on=raw.hand===true;Interaction.restoreProfile(raw,calibration,pinch);}}catch{}
  function persist(){try{sessionStorage.setItem('genesis.clinical.input',JSON.stringify({hand:on,bounds:calibration.bounds,pinch:pinch.profile}));}catch{}}
  const status=t=>{if(message.textContent!==t)message.textContent=t;if(live){const next=on?t:'Centro clínico';if(live.textContent!==next)live.textContent=next;live.classList.toggle('rc7-input-active',on);}};
  const point=f=>{const x=Math.min(innerWidth-1,Math.max(0,f.x*innerWidth)),y=Math.min(innerHeight-1,Math.max(0,f.y*innerHeight));return{x,y,node:document.elementFromPoint(x,y)};};
  const ctrl=create({root,enabled:()=>on&&!document.hidden&&!setup.mode,status,cursor,resolve:resolveDOM,point,activate:n=>{if(n.isConnected&&!n.disabled)n.click();}});
  function invalidate(){generation++;seq=null;lastFrame=0;ctrl.clear();}
  function enable(value){explicit=true;on=value;invalidate();toggle.setAttribute('aria-pressed',String(on));persist();status(on?'Aguardando câmera…':'Gestos desligados · mouse e teclado ativos');if(on)poll();}
  function finish(text,reset=false){setup.end(reset);invalidate();wizard.hidden=true;panel.classList.remove('rc76-calibrating');persist();status(text);if(!panel.hidden)$('clinical-cal-area').focus({preventScroll:true});}
  function start(kind){if(!on)enable(true);invalidate();setup.begin(kind,performance.now());wizard.hidden=false;panel.classList.add('rc76-calibrating');panel.scrollTop=0;$('clinical-cal-title').textContent=kind==='area'?'Calibrar área da mão':'Ajustar a pinça';$('clinical-cal-pose').textContent='✋';$('clinical-cal-text').textContent=kind==='area'?'Mantenha a mão aberta no canto superior esquerdo confortável por um instante.':'Mantenha a mão aberta e parada, numa posição confortável.';$('clinical-cal-progress').value=0;$('clinical-cal-cancel').focus({preventScroll:true});}
  function calibrationFrame(f,t){let exit=null;if(Interaction.valid(f)){const mapped=calibration.map(f),p=point(mapped);cursor.hidden=false;cursor.style.left=p.x+'px';cursor.style.top=p.y+'px';if(p.node?.closest('#clinical-cal-cancel'))exit='cancel';else if(p.node?.closest('#clinical-cal-default'))exit='default';}else cursor.hidden=true;
   const result=setup.feed(f,t,exit);$('clinical-cal-progress').value=exit?setup.progress:setup.mode==='pinch'?pinch.progress(t):calibration.hold?Math.min(1,(t-calibration.hold.t)/700):0;
   if(result==='second'||result==='retry')$('clinical-cal-text').textContent=result==='retry'?'Escolha um ponto mais distante, abaixo e à direita.':'Agora mantenha a mão aberta no canto inferior direito confortável.';
   if(result==='closed'){$('clinical-cal-pose').textContent='🤏';$('clinical-cal-text').textContent='Feche a pinça confortavelmente e mantenha-a parada.';}
   if(['done','timeout','cancel','default'].includes(result))finish({done:'Ajuste salvo · abra a mão para retomar',timeout:'Ajuste não concluído · configuração anterior mantida',cancel:'Ajuste cancelado',default:'Configuração padrão restaurada'}[result]);
  }
  async function poll(){if(!on||stopped||polling||document.hidden)return;polling=true;const epoch=generation;try{const r=await fetch('/api/ux-hand',{signal:AbortSignal.timeout(900)});if(!r.ok)throw Error();const f=await r.json();if(!on||stopped||document.hidden||epoch!==generation)return;if(f.vision&&(f.vision.camera!=='ready'||f.vision.hands!=='ready')){ctrl.clear();if(setup.mode)calibrationFrame(null,performance.now());status('Câmera ou mãos indisponíveis · use mouse');return;}if(f.seq!==seq){if(seq!==null&&f.seq<seq){ctrl.clear();if(setup.mode)calibrationFrame(null,performance.now());}seq=f.seq;lastFrame=performance.now();if(setup.mode)calibrationFrame(f,lastFrame);else ctrl.feed(pinch.map(calibration.map(f)));}else if(!f.present&&!setup.mode)ctrl.feed(null);}catch{if(epoch===generation&&on){ctrl.clear();if(setup.mode)calibrationFrame(null,performance.now());status('Câmera indisponível · mouse e teclado ativos');}}finally{polling=false;}}
  $('clinical-scroll-up').onclick=()=>window.scrollBy(0,-Math.round(innerHeight*.65));$('clinical-scroll-down').onclick=()=>window.scrollBy(0,Math.round(innerHeight*.65));root.addEventListener('click',e=>{const n=e.target.closest('[data-clinical-source]');if(n)ctrl.selectSource(n);});toggle.setAttribute('aria-pressed',String(on));if(on)status('Aguardando câmera…');toggle.onclick=()=>enable(!on);
  $('clinical-cal-area').onclick=()=>start('area');$('clinical-cal-pinch').onclick=()=>start('pinch');$('clinical-cal-cancel').onclick=()=>finish('Ajuste cancelado');$('clinical-cal-default').onclick=()=>finish('Configuração padrão restaurada',true);$('clinical-recover').onclick=()=>enable(true);$('clinical-manual').onclick=()=>{enable(false);ClinicalShell.setOptions(false);};
  document.addEventListener('pointerdown',()=>ctrl.clear(),true);document.addEventListener('keydown',()=>ctrl.clear(),true);
  window.addEventListener('clinical-options-change',()=>{if(setup.mode)finish('Ajuste cancelado');else invalidate();});
  if(!explicit)fetch('/api/clinical/v1/diagnostics',{signal:AbortSignal.timeout(1500)}).then(r=>r.ok?r.json():null).then(d=>{if(!explicit&&d?.configured)enable(true);}).catch(()=>{});
  const timer=setInterval(()=>{const t=performance.now();if(setup.mode){if(!lastFrame||t-lastFrame>550)calibrationFrame(null,t);}else ctrl.expire(t);poll();},60);document.addEventListener('visibilitychange',()=>{if(setup.mode)finish('Ajuste cancelado');else invalidate();});addEventListener('pagehide',()=>{stopped=true;clearInterval(timer);setup.end();ctrl.clear();});window.clinicalInputStats=()=>({...ctrl.snapshot(),calibration:setup.mode,bounds:calibration.bounds,pinch:pinch.profile});window.clinicalGestureFeed=f=>{if(setup.mode)calibrationFrame(f,performance.now());else ctrl.feed(f);};return ctrl;
 }
 return {targetAt,resolveDOM,create,mount,createCalibration};
})();
if(typeof module!=='undefined')module.exports=ClinicalInput;
