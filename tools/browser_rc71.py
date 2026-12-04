import asyncio,json,re,sys,threading,traceback,base64
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from lab.server import Handler,ThreadingHTTPServer,conceive
OUT=ROOT/'validation/clinical';OUT.mkdir(exist_ok=True)
async def main():
 r={'status':'fail','checks':[],'layouts':[],'errors':[],'transport':'DOM + real HTTP bridge + storage double'};srv=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=srv.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{srv.server_port}'
 def call(path,o={}):
  try:
   with urlopen(Request(base+path,data=o.get('body','').encode() if o.get('body') else None,headers=o.get('headers',{}),method=o.get('method','GET')),timeout=8) as f:
    data=f.read();binary=path.endswith(('.glb','.mp3','.wav'));return {'status':f.status,'body':base64.b64encode(data).decode() if binary else data.decode(),'binary':binary}
  except HTTPError as e:return {'status':e.code,'body':e.read().decode()}
 try:
  async with async_playwright() as p:
   browser=await p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);pg=await browser.new_page(viewport={'width':1280,'height':720});pg.set_default_timeout(8000)
   raw={'version':1,'parents':['P01','P04'],'seeds':[f'{i:032x}' for i in range(2)],'events':[]};people=[conceive(*raw['parents'],s) for s in raw['seeds']];legacy=json.dumps(raw)
   async def bridge(path,o):return await asyncio.to_thread(call,path,o)
   await pg.expose_function('test_http',bridge)
   html=call('/clinical')['body'];files=re.findall(r'<script src="(/[^" ]+)"',html);scripts='\n'.join(call(f)['body'] for f in files);html=re.sub(r'<link[^>]+>|<script[^>]*>.*?</script>','',html,flags=re.S).replace('</head>','<style>'+call('/case.css')['body']+'</style></head>')
   async def load(saved=None):
    initial={'genesis.journey.r26.v1':legacy}
    if saved:initial['genesis.clinical.m3']=saved
    prefix="window.fetch=async(path,o={})=>{if(path==='/api/ux-hand')return new Response(JSON.stringify({present:true,seq:1,x:.01,y:.01,ratio:.6,gesture:'point'}));let r=await test_http(path,{method:o.method||'GET',headers:o.headers||{},body:o.body||null});return new Response(r.binary?Uint8Array.from(atob(r.body),c=>c.charCodeAt(0)):r.body,{status:r.status})};const backing="+json.dumps(initial)+";Object.defineProperty(window,'localStorage',{value:{getItem:k=>backing[k]??null,setItem:(k,v)=>backing[k]=String(v),removeItem:k=>delete backing[k]}});"
    await pg.goto('about:blank');await pg.set_content(html.replace('</body>','<script>'+prefix+'\n'+scripts+'</script></body>'))
   pg.on('pageerror',lambda e:r['errors'].append(str(e)))
   await load()
   async def click(id):await pg.locator('[id='+json.dumps(id)+']').click()
   async def frames(id,ratios,gesture='point'):
    l=pg.locator('[id='+json.dumps(id)+']');await l.scroll_into_view_if_needed();box=await l.bounding_box();v=pg.viewport_size
    x=(box['x']+box['width']/2)/v['width'];y=(box['y']+box['height']/2)/v['height']
    assert 0<x<1 and 0<y<1,(id,box,v)
    for ratio in ratios:
     await pg.evaluate('(f)=>clinicalGestureFeed(f)',{'present':True,'ratio':ratio,'x':x,'y':y,'gesture':gesture});await pg.wait_for_timeout(65)
   async def pinch(id):await frames(id,[.6,.6,.15,.15,.6,.6])
   async def start_gestures():await click('clinical-options');await click('clinical-hand');await click('clinical-options-close');await pg.wait_for_timeout(150);assert await pg.locator('#clinical-live-input').evaluate('e=>e.classList.contains("rc7-input-active")')
   async def stop_gestures():await click('clinical-options');await click('clinical-hand');await click('clinical-options-close');assert await pg.locator('#clinical-live-input').text_content()=='Centro clínico'
   async def snap(name,button=None):
    for w,h in [(1280,720),(1366,768),(1920,1080),(390,844)]:
     await pg.set_viewport_size({'width':w,'height':h});await pg.wait_for_timeout(40);assert await pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(name,w,h);r['layouts'].append([name,w,h])
    await pg.set_viewport_size({'width':1280,'height':720});await pg.screenshot(path=str(OUT/(name+'.png')),full_page=True)
    if button:
     r.setdefault('advance_visible',{})[name]=await pg.locator('#'+button).evaluate('e=>e.getBoundingClientRect().bottom<=innerHeight');assert r['advance_visible'][name],name+' below fold'
   await pg.wait_for_selector('#open-quick');await pg.wait_for_function('document.querySelector(".m5-actor").dataset.nexoRenderer!=="loading"');assert await pg.locator('.m5-actor canvas').count()==1;await snap('rc71-centro');r['checks'].append('real GLB rendered');await pg.get_by_role('button',name='Por que investigar?').click();assert 'perguntas melhores' in await pg.locator('.m5-dialogue p').inner_text();await pg.get_by_role('button',name='Voltar à orientação').click();await click('clinical-options');await pg.locator('#clinical-options-panel summary').filter(has_text='Dra. Nexo').click();await pg.get_by_role('button',name='Pausar ou retomar animação da Nexo').click();assert await pg.get_by_role('button',name='Pausar ou retomar animação da Nexo').get_attribute('aria-pressed')=='true';await pg.get_by_role('button',name='Pausar ou retomar animação da Nexo').click();await click('clinical-options-close');r['checks'].append('optional dialogue and pause')
   assert await pg.locator('.rc7-family img').count()==2
   assert await pg.evaluate('Array.from(document.querySelectorAll(".rc7-family img")).every(i=>i.complete&&i.naturalWidth>0)')
   assert await pg.locator('.rc7-tile').count()==6
   assert await pg.locator('.rc7-tile-art').count()==6
   await click('clinical-options');assert await pg.locator('#clinical').evaluate('e=>e.inert');await pg.locator('#clinical-options-panel summary').filter(has_text='Apresentador').click();await click('clinical-diagnostics');await pg.wait_for_function('document.querySelector("#clinical-diagnostics-result").textContent.includes("Câmera:")');await pg.screenshot(path=str(OUT/'rc71-opcoes.png'));await pg.keyboard.press('Escape');assert not await pg.locator('#clinical').evaluate('e=>e.inert');r['checks'].append('family portraits, six tiles, menu diagnostic and Escape preserve scene')
   decoded=await pg.evaluate('''async()=>{let ctx=new AudioContext(),n=0;for(const path of ['/nexo/111.mp3','/nexo/134.mp3','/sfx/drop.wav']){let buf=await(await fetch(path)).arrayBuffer();let a=await ctx.decodeAudioData(buf);if(a.duration>0)n++;}await ctx.close();return n;}''');assert decoded==3;r['checks'].append('two new MP3 and one WAV decoded in browser')
   for case,subjects,choices,methods in [('anemia.differential',['ref:anemia:iris:v1','ref:anemia:teo:v1'],['iron','hbb'],['anemia.context','anemia.differential_record']),('dm2.prevention',['ref:dm2:lia:v1','ref:dm2:caio:v1','ref:dm2:nina:v1'],['screen','confirm','follow'],['prevention.context','glucose.record']),('g6pd.safety',[p['id'] for p in people]+['ref:g6:variable:v1'],[{'N':'normal','D':'deficient','DN':'variable','DD':'deficient','NN':'normal'}[''.join(sorted(p['G6PD']))] for p in people]+['masked'],['collection.context','dna.G6PD']),('cyp.therapy',['ref:cyp:ana:v1','ref:cyp:leo:v1','ref:cyp:ivo:v1'],['usual','review','none'],['therapy.context','dna.CYP2C19']),('cyp.therapy:profiles',['ref:cyp:ana:v1','ref:cyp:leo:v1','ref:cyp:ivo:v1','ref:cyp:bia:v1','ref:cyp:rui:v1','ref:cyp:luz:v1'],['usual','review','none','review','usual','usual'],['therapy.context','dna.CYP2C19']),('abo.transfusion',[p['id'] for p in people],[''.join(sorted(set(p['panel']['ABO'])-{'O'})) or 'O' for p in people],['abo.antiA','abo.antiB'])]:
    if case=='abo.transfusion':
     await start_gestures();await pinch('open-'+case+'-quick');await stop_gestures();r['checks'].append('pinch opens ABO station')
    else:await click('open-cyp-profiles' if case=='cyp.therapy:profiles' else 'open-'+case+'-quick')
    await pg.wait_for_selector('[id='+json.dumps('extra-exam-'+subjects[0])+']')
    for i,id in enumerate(subjects):
     target='extra-exam-'+id
     if case=='abo.transfusion':
      await start_gestures()
      if i==0:
       # Opening fingers over a sample without first picking up the pipette never commits.
       await pinch(target);assert await pg.locator('[id='+json.dumps(target)+']').count()==1
       await frames('clinical-pipette',[.6,.6,.15,.15]);assert await pg.evaluate('clinicalInputStats().held');await pg.evaluate('clinicalGestureFeed(null)');assert not await pg.evaluate('clinicalInputStats().held');await frames(target,[.6,.6]);assert await pg.locator('[id='+json.dumps(target)+']').count()==1
       await frames('clinical-pipette',[.6,.6,.15,.15]);await frames(target,[.6,.6]);r['checks'].append('ABO drag after cancellation, no premature commit')
      else:
       await pinch('clinical-pipette');assert await pg.evaluate('clinicalInputStats().selected');await pinch(target);r['checks'].append('ABO two distinct pinches')
      await stop_gestures()
     else:await click(target)
     await pg.wait_for_selector('[id='+json.dumps(target)+']',state='detached')
    await pg.wait_for_selector('#extra-demo');initial_view=await pg.locator('.rc5-lab').get_attribute('data-view');assert initial_view==('diagram' if case.split(':')[0] in ('dm2.prevention','cyp.therapy') else 'bench');before_view=await pg.evaluate('localStorage.getItem("genesis.clinical.m3")');
    if initial_view=='diagram':await click('rc5-view-toggle')
    await pg.wait_for_selector('.rc3-bench-canvas',state='visible');assert await pg.locator('.rc5-lab').get_attribute('data-view')=='bench';await click('rc5-view-toggle');assert await pg.locator('#rc5-bench').is_hidden();assert await pg.locator('#rc5-view-toggle').get_attribute('aria-expanded')=='false';await pg.wait_for_timeout(100);frame=await pg.evaluate('ClinicalStage.stats().frames');await pg.wait_for_timeout(250);assert frame==await pg.evaluate('ClinicalStage.stats().frames');assert before_view==await pg.evaluate('localStorage.getItem("genesis.clinical.m3")');await click('rc5-view-toggle');await pg.wait_for_selector('.rc3-bench-canvas',state='visible');r['checks'].append(case+' focus switch preserves records');assert await pg.locator('.m5-actor').get_attribute('data-bench-case')==case.split(':')[0];r['checks'].append(case+' shared 3D bench visible');
    if case!='abo.transfusion':
     surface=pg.locator('.rc6-orbit-surface');await surface.wait_for();before=await pg.evaluate('localStorage.getItem("genesis.clinical.m3")');box=await surface.bounding_box();x=box['x']+box['width']*.6;y=box['y']+box['height']*.5;await pg.mouse.move(x,y);await pg.mouse.down();await pg.mouse.move(x+box['width']*.15,y,steps=6);await pg.mouse.up();await pg.wait_for_function('Math.abs(Number(document.querySelector(".rc3-bench-canvas")?.dataset.orbit))>.2');assert not await surface.evaluate('e=>e.classList.contains("rc6-grabbed")');await pg.get_by_role('button',name='Restaurar ângulo da exploração').click();await pg.wait_for_function('Number(document.querySelector(".rc3-bench-canvas")?.dataset.orbit)===0');await surface.focus();await surface.press('ArrowRight');assert int(await surface.get_attribute('aria-valuenow'))==5;assert before==await pg.evaluate('localStorage.getItem("genesis.clinical.m3")');r['checks'].append(case+' direct mouse and keyboard rotation, reset, no clinical writes')
     if case=='anemia.differential':
      await start_gestures();v=pg.viewport_size
      async def orbit_frames(ratios,xx,yy,gesture='point'):
       for ratio in ratios:
        await pg.evaluate('(f)=>clinicalGestureFeed(f)',{'present':True,'ratio':ratio,'x':xx/v['width'],'y':yy/v['height'],'gesture':gesture});await pg.wait_for_timeout(65)
      await orbit_frames([.6,.6,.15,.15],x,y);assert await pg.evaluate('clinicalInputStats().orbit');await orbit_frames([.15,.15],x+box['width']*.15,y);await pg.wait_for_function('Math.abs(Number(document.querySelector(".rc3-bench-canvas")?.dataset.orbit))>.2');nextbox=await pg.locator('#extra-demo').bounding_box();await orbit_frames([.15,.15],nextbox['x']+20,nextbox['y']+15,'thumb');await orbit_frames([.6,.6],nextbox['x']+20,nextbox['y']+15);assert not await pg.evaluate('clinicalInputStats().orbit');assert await pg.locator('#extra-demo').count()==1;await orbit_frames([.6,.6,.15,.15],x,y);assert await pg.evaluate('clinicalInputStats().orbit');await pg.evaluate('clinicalGestureFeed(null)');assert not await pg.evaluate('clinicalInputStats().orbit');assert not await surface.evaluate('e=>e.classList.contains("rc6-gesture-held")');await stop_gestures();assert before==await pg.evaluate('localStorage.getItem("genesis.clinical.m3")');r['checks'].append('gesture orbit exclusive over next control; release and tracking loss safe')
    if case=='dm2.prevention':
     assert await pg.locator('#extra-demo').is_disabled();before=await pg.evaluate('localStorage.getItem("genesis.clinical.m3")');img=pg.locator('.rc3-pancreas').first;old=await img.get_attribute('href');await click('dm2-pancreas-rotate');await pg.wait_for_function('Number(document.querySelector(".rc3-bench-canvas")?.dataset.angle)>.8');assert old!=await img.get_attribute('href');assert before==await pg.evaluate('localStorage.getItem("genesis.clinical.m3")');r['checks'].append('pancreas geometry rotates, no clinical events');await snap('rc71-dm2-antes');await click('dm2-observe-habitual');await pg.wait_for_function('document.querySelector("#dm2-observe-habitual").disabled');assert await pg.locator('#extra-demo').is_disabled();await click('dm2-observe-reduced');await pg.wait_for_function('!document.querySelector("#extra-demo").disabled');r['checks'].append('both qualitative scenarios required');before=await pg.evaluate('localStorage.getItem("genesis.clinical.m3")');await click('dm2-replay-habitual');assert await pg.locator('.dm2-model').first.locator('.dm2-glucose-moving').count()==4;assert before==await pg.evaluate('localStorage.getItem("genesis.clinical.m3")');r['checks'].append('DM2 replay is visual only');await pg.wait_for_timeout(1700)
    if case.startswith('cyp.therapy'):
     before=await pg.evaluate('localStorage.getItem("genesis.clinical.m3")');await click('cyp-receptor');await pg.wait_for_function('document.querySelector(".rc3-bench-canvas")?.dataset.mode==="receptor"');img=pg.locator('.rc3-receptor-image');assert await img.count()==1;old=await img.get_attribute('href');await click('cyp-rotate-receptor');await pg.wait_for_function('Number(document.querySelector(".rc3-bench-canvas")?.dataset.angle)>.8');assert old!=await img.get_attribute('href');assert before==await pg.evaluate('localStorage.getItem("genesis.clinical.m3")');await snap('rc71-cyp-receptor'+('-perfis' if ':' in case else ''),'extra-demo');await click('cyp-receptor');r['checks'].append(case+' molecular reference rotation is visual only')
    if case!='dm2.prevention':
     await click('mechanism-compare');
     if case in ('g6pd.safety','abo.transfusion'):await pg.wait_for_function('Number(document.querySelector(".rc3-bench-canvas")?.dataset.amount)===1')
     if case=='anemia.differential':await pg.wait_for_function('document.querySelector(".rc3-bench-canvas")?.dataset.mode==="compare"')
     assert await pg.locator('#mechanism-compare').get_attribute('aria-pressed')=='true';r['checks'].append(case+' qualitative comparison')
    await snap('rc71-'+('cyp-perfis' if case=='cyp.therapy:profiles' else case.split('.')[0])+'-mecanismo','extra-demo');await click('extra-demo')
    for id in subjects:await click('extra-exam-'+id);await pg.wait_for_selector('[id='+json.dumps('extra-exam-'+id)+']',state='detached')
    await pg.wait_for_selector('#extra-care');assert await pg.locator('.rc2-slots').get_attribute('data-count')=='0';await snap('rc71-'+('cyp-perfis' if case=='cyp.therapy:profiles' else case.split('.')[0])+'-cuidado','extra-care')
    # Real mouse drag and keyboard removal update the shared draft, not clinical history.
    if case=='anemia.differential':
     assert await pg.locator('.rc7-small-evidence .rc1-evidence-nav').is_hidden();assert await pg.locator('.rc7-small-evidence .evidence-grid').evaluate('e=>e.scrollHeight<=e.clientHeight+1');r['checks'].append('four evidence targets without inner scrolling')
     before=await pg.evaluate('localStorage.getItem("genesis.clinical.m3")');box=pg.locator('input[value='+json.dumps(subjects[0]+'|'+methods[0])+']');await box.locator('..').drag_to(pg.locator('.rc2-slots'));assert await box.is_checked();assert await pg.locator('.rc2-slots').get_attribute('data-count')=='1';await box.focus();await box.press('Space');assert not await box.is_checked();assert await pg.locator('.rc2-slots').get_attribute('data-count')=='0';assert before==await pg.evaluate('localStorage.getItem("genesis.clinical.m3")');await start_gestures();await pinch('rc2-evidence-0');await stop_gestures();assert await box.is_checked();assert await pg.locator('.rc2-slots').get_attribute('data-count')=='1';await box.uncheck();r['checks'].append('mouse drag, synthetic pinch, keyboard removal are draft only')
    # wrong interpretation with correct evidence must also fail
    if case in ('dm2.prevention','anemia.differential'):
     await pg.locator('input[type=radio][value='+('destiny' if case=='dm2.prevention' else 'same')+']').check()
     for m in methods:await pg.locator('input[value='+json.dumps(subjects[0]+'|'+m)+']').check()
     await click('extra-care');await pg.wait_for_function('document.querySelector("#clinical-status").textContent.includes("Revise")')
     for m in methods:await pg.locator('input[value='+json.dumps(subjects[0]+'|'+m)+']').uncheck()
     r['checks'].append(case+' invalid generic conclusion rejected')
    # wrong subject: must fail, then correct without losing selection context
    await pg.locator('input[type=radio][value='+json.dumps(choices[0])+']').check()
    for m in methods:await pg.locator('input[value='+json.dumps(subjects[1]+'|'+m)+']').check()
    await click('extra-care');await pg.wait_for_function('document.querySelector("#clinical-status").textContent.includes("Revise")')
    for i,(id,choice) in enumerate(zip(subjects,choices)):
     await pg.locator('input[type=radio][value='+json.dumps(choice)+']').check()
     while await pg.locator('input[type=checkbox]:checked').count():await pg.locator('input[type=checkbox]:checked').first.uncheck()
     for m in methods:await pg.locator('input[value='+json.dumps(id+'|'+m)+']').check()
     await click('extra-care')
     if i+1<len(subjects):await pg.wait_for_function('document.querySelector("#clinical-status").textContent==="" && !document.querySelector("input[type=radio]:checked")')
     else:await pg.wait_for_selector('#extra-done')
    await snap('rc71-'+('cyp-perfis' if case=='cyp.therapy:profiles' else case.split('.')[0])+'-conclusao');
    if case=='abo.transfusion':
     before=await pg.evaluate('localStorage.getItem("genesis.clinical.m3")');await pg.locator('.rc2-lens').first.click();await pg.wait_for_selector('dialog[open] canvas');await pg.get_by_role('button',name='Aproximar').click();assert await pg.locator('dialog canvas').get_attribute('data-zoom')=='true';await pg.get_by_role('button',name='Girar',exact=True).click();await snap('rc71-abo-visor');await pg.get_by_role('button',name='Fechar visor').click();await pg.wait_for_selector('dialog',state='detached');assert await pg.locator('#clinical-cursor').count()==1;assert before==await pg.evaluate('localStorage.getItem("genesis.clinical.m3")');r['checks'].append('ABO optics uses committed evidence, no new events')
    await click('extra-done');r['checks'].append(case+' completed, rejected wrong person')
   saved=await pg.evaluate('localStorage.getItem("genesis.clinical.m3")');assert '"result"' not in saved;await load(saved);await pg.wait_for_selector('[id="resume-g6pd.safety"]');assert await pg.locator('button[id^=resume-]').count()==5;assert 'Retomar' in await pg.locator('#open-cyp-profiles').inner_text();r['checks'].append('six independent sessions replayed; legacy intact')
   await click('open-quick');await pg.wait_for_selector('[id='+json.dumps('hem-'+people[0]['id'])+']');forbidden=False
   for p in people:await click('hem-'+p['id']);await pg.wait_for_selector('[id='+json.dumps('hem-'+p['id'])+']',state='detached')
   await pg.wait_for_selector('#mechanism-done');await pg.wait_for_selector('.hbb-model canvas',state='attached');await pg.wait_for_selector('.rc3-bench-canvas',state='visible');r['checks'].append('HBB shared bench');await snap('rc71-hbb-celula','mechanism-done');assert await pg.locator('svg.mechanism').is_hidden();await click('hbb-rotate');assert float(await pg.locator('.hbb-model canvas').get_attribute('data-angle'))>0;r['checks'].append('HBB models rotate without changing history');await pg.get_by_role('button',name='Escala molecular').click();await pg.wait_for_function('document.querySelector(".rc3-bench-canvas")?.dataset.mode==="protein"');await snap('rc71-hbb-molecular','mechanism-done');await click('rc5-view-toggle');assert await pg.locator('.hbb-model canvas').is_visible();assert await pg.locator('#rc5-bench').is_hidden();await snap('rc71-hbb-detalhe','mechanism-done');await click('rc5-view-toggle');assert await pg.locator('.hbb-model canvas').is_hidden();r['checks'].append('HBB exclusive views');assert await pg.locator('.hbb-model canvas').get_attribute('aria-label')=='Hemoglobina dispersa à esquerda, fibras de HbS à direita';r['checks'].append('3D cell and protein scenes selectable');await pg.get_by_role('button',name='Escala celular').click();before=await pg.evaluate('localStorage.getItem("genesis.clinical.v2")');await pg.get_by_role('button',name='Mais oxigenação').click();await pg.wait_for_function('document.querySelector(".hbb-model canvas").dataset.shapeFrame==="0"');await pg.wait_for_function('Number(document.querySelector(".rc3-bench-canvas")?.dataset.amount)===0');assert before==await pg.evaluate('localStorage.getItem("genesis.clinical.v2")');await snap('rc71-hbb-oxygen','mechanism-done');await pg.get_by_role('button',name='Escala celular').click();await pg.wait_for_function('document.querySelector(".hbb-model canvas").dataset.shapeFrame==="8"');await pg.get_by_role('button',name='Mais oxigenação').click();assert 'mais oxigenada' in await pg.locator('.hbb-model canvas').get_attribute('aria-label');await pg.get_by_role('button',name='Comparar HbF').click();await pg.wait_for_function('document.querySelector(".rc3-bench-canvas")?.dataset.mode==="hbf"');assert 'HbF' in await pg.locator('.hbb-model canvas').get_attribute('aria-label');await snap('rc71-hbb-hbf','mechanism-done');r['checks'].append('oxygen and HbF reference selectable');before=await pg.evaluate('localStorage.getItem("genesis.clinical.v2")');await pg.locator('.rc3-bench-canvas').dispatch_event('webglcontextlost');await pg.wait_for_function('document.querySelector(".rc5-lab").dataset.view==="diagram"');assert await pg.locator('#rc5-view-toggle').is_disabled();assert await pg.locator('.hbb-model canvas').is_visible();assert before==await pg.evaluate('localStorage.getItem("genesis.clinical.v2")');await snap('rc71-hbb-fallback','mechanism-done');r['checks'].append('simulated context loss recovers diagram without changing clinical history');await start_gestures();await frames('mechanism-done',[.6,.6]);await frames('mechanism-done',[.2]*13,'thumb');await stop_gestures();await pg.wait_for_selector('[id='+json.dumps('dna-'+people[0]['id'])+']');r['checks'].append('unique explicit thumb advance')
   for p in people:await click('dna-'+p['id']);await pg.wait_for_selector('[id='+json.dumps('dna-'+p['id'])+']',state='detached')
   await click('open-reference');await click('hem-ref:hbb:ss:v1');await click('dna-ref:hbb:ss:v1');await pg.wait_for_selector('[id='+json.dumps('care-'+people[0]['id'])+']')
   for subject,choice in [(people[0]['id'],'aa'),(people[1]['id'],'aa'),('ref:hbb:ss:v1','ss')]:
    await pg.locator('input[type=radio][value='+json.dumps(choice)+']').check()
    for method in ['hemoglobin.pattern','dna.HBB']:await pg.locator('input[value='+json.dumps(subject+'|'+method)+']').check()
    await click('care-'+subject);await pg.wait_for_selector('[id='+json.dumps('care-'+subject)+']',state='detached')
   await pg.wait_for_selector('#complete-map');await snap('rc71-hbb-conclusao');r['checks'].append('HBB completed with independent reference')
   assert not r['errors'],r['errors'];r['status']='pass';await browser.close()
 except Exception as e:r['failure']=repr(e);r['trace']=traceback.format_exc();print(r['trace'])
 finally:srv.shutdown();srv.server_close();(OUT/'browser-rc71.json').write_text(json.dumps(r,indent=2,ensure_ascii=False));print(json.dumps(r,ensure_ascii=False))
 return r['status']=='pass'
if __name__=='__main__':sys.exit(0 if asyncio.run(main()) else 1)
