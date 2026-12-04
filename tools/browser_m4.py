import asyncio,json,re,sys,threading,traceback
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
   with urlopen(Request(base+path,data=o.get('body','').encode() if o.get('body') else None,headers=o.get('headers',{}),method=o.get('method','GET')),timeout=8) as f:return {'status':f.status,'body':f.read().decode()}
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
    prefix="window.fetch=async(path,o={})=>{let r=await test_http(path,{method:o.method||'GET',headers:o.headers||{},body:o.body||null});return new Response(r.body,{status:r.status})};const backing="+json.dumps(initial)+";Object.defineProperty(window,'localStorage',{value:{getItem:k=>backing[k]??null,setItem:(k,v)=>backing[k]=String(v),removeItem:k=>delete backing[k]}});"
    await pg.goto('about:blank');await pg.set_content(html.replace('</body>','<script>'+prefix+'\n'+scripts+'</script></body>'))
   pg.on('pageerror',lambda e:r['errors'].append(str(e)))
   await load()
   async def click(id):await pg.locator('[id='+json.dumps(id)+']').click()
   async def snap(name,button=None):
    for w,h in [(1280,720),(1366,768),(1920,1080),(390,844)]:
     await pg.set_viewport_size({'width':w,'height':h});await pg.wait_for_timeout(40);assert await pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(name,w,h);r['layouts'].append([name,w,h])
    await pg.set_viewport_size({'width':1280,'height':720});await pg.screenshot(path=str(OUT/(name+'.png')),full_page=True)
    if button:assert await pg.locator('#'+button).evaluate('e=>e.getBoundingClientRect().bottom<=innerHeight'),name+' below fold'
   await pg.wait_for_selector('#open-quick');await snap('m4-centro')
   for case,subjects,choices,methods in [('dm2.prevention',['ref:dm2:lia:v1','ref:dm2:caio:v1'],['screen','confirm'],['prevention.context','glucose.record']),('g6pd.safety',[p['id'] for p in people]+['ref:g6:variable:v1'],[{'N':'normal','D':'deficient','DN':'variable','DD':'deficient','NN':'normal'}[''.join(sorted(p['G6PD']))] for p in people]+['masked'],['collection.context','dna.G6PD']),('cyp.therapy',['ref:cyp:ana:v1','ref:cyp:leo:v1','ref:cyp:ivo:v1'],['usual','review','none'],['therapy.context','dna.CYP2C19']),('abo.transfusion',[p['id'] for p in people],[''.join(sorted(set(p['panel']['ABO'])-{'O'})) or 'O' for p in people],['abo.antiA','abo.antiB'])]:
    await click('open-'+case+'-quick');await pg.wait_for_selector('[id='+json.dumps('extra-exam-'+subjects[0])+']')
    for id in subjects:await click('extra-exam-'+id);await pg.wait_for_selector('[id='+json.dumps('extra-exam-'+id)+']',state='detached')
    await pg.wait_for_selector('#extra-demo');
    if case=='dm2.prevention':
     assert await pg.locator('#extra-demo').is_disabled();await snap('m4-dm2-antes');await click('dm2-observe-habitual');await pg.wait_for_function('document.querySelector("#dm2-observe-habitual").disabled');assert await pg.locator('#extra-demo').is_disabled();await click('dm2-observe-reduced');await pg.wait_for_function('!document.querySelector("#extra-demo").disabled');r['checks'].append('both qualitative scenarios required');await pg.wait_for_timeout(1700)
    await snap('m4-'+case.split('.')[0]+'-mecanismo','extra-demo');await click('extra-demo')
    for id in subjects:await click('extra-exam-'+id);await pg.wait_for_selector('[id='+json.dumps('extra-exam-'+id)+']',state='detached')
    await pg.wait_for_selector('#extra-care');await snap('m4-'+case.split('.')[0]+'-cuidado','extra-care')
    # wrong interpretation with correct evidence must also fail
    if case=='dm2.prevention':
     await pg.locator('input[type=radio][value=destiny]').check()
     for m in methods:await pg.locator('input[value='+json.dumps(subjects[0]+'|'+m)+']').check()
     await click('extra-care');await pg.wait_for_function('document.querySelector("#clinical-status").textContent.includes("Revise")')
     for m in methods:await pg.locator('input[value='+json.dumps(subjects[0]+'|'+m)+']').uncheck()
     r['checks'].append('family history cannot establish diagnosis')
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
    await snap('m4-'+case.split('.')[0]+'-conclusao');await click('extra-done');r['checks'].append(case+' completed, rejected wrong person')
   saved=await pg.evaluate('localStorage.getItem("genesis.clinical.m3")');assert '"result"' not in saved;await load(saved);await pg.wait_for_selector('[id="resume-g6pd.safety"]');assert await pg.locator('button[id^=resume-]').count()==4;r['checks'].append('four independent sessions replayed; legacy intact')
   await click('open-quick');await pg.wait_for_selector('[id='+json.dumps('hem-'+people[0]['id'])+']');forbidden=False
   for p in people:await click('hem-'+p['id']);await pg.wait_for_selector('[id='+json.dumps('hem-'+p['id'])+']',state='detached')
   await pg.wait_for_selector('#mechanism-done');await pg.wait_for_selector('.hbb-model canvas');await snap('m4-hbb-celula','mechanism-done');assert await pg.locator('svg.mechanism').is_hidden();await pg.get_by_role('button',name='Escala molecular').click();await snap('m4-hbb-molecular','mechanism-done');assert await pg.locator('.hbb-model canvas').get_attribute('aria-label')=='Hemoglobina dispersa à esquerda, fibras de HbS à direita';r['checks'].append('3D cell and protein scenes selectable')
   assert not r['errors'],r['errors'];r['status']='pass';await browser.close()
 except Exception as e:r['failure']=repr(e);r['trace']=traceback.format_exc();print(r['trace'])
 finally:srv.shutdown();srv.server_close();(OUT/'browser-m4.json').write_text(json.dumps(r,indent=2,ensure_ascii=False));print(json.dumps(r,ensure_ascii=False))
 return r['status']=='pass'
if __name__=='__main__':sys.exit(0 if asyncio.run(main()) else 1)
