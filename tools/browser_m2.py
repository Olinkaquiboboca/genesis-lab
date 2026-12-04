"""Clinical preview: DOM, actual HTTP server, native storage where permitted."""
import asyncio,json,re,sys,threading,traceback
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from lab.server import Handler,ThreadingHTTPServer,conceive
OUT=ROOT/'validation/clinical';OUT.mkdir(exist_ok=True)
async def main():
 r={'status':'fail','checks':[],'layouts':[],'errors':[],'transport':'native'};srv=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=srv.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{srv.server_port}'
 def call(path,o={}):
  try:
   with urlopen(Request(base+path,data=o.get('body','').encode() if o.get('body') else None,headers=o.get('headers',{}),method=o.get('method','GET')),timeout=8) as f:return {'status':f.status,'body':f.read().decode()}
  except HTTPError as e:return {'status':e.code,'body':e.read().decode()}
 try:
  async with async_playwright() as p:
   browser=await p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);ctx=await browser.new_context(viewport={'width':1280,'height':720});pg=await ctx.new_page();pg.set_default_timeout(6000);raw={'version':1,'parents':['P01','P04'],'seeds':[f'{i:032x}' for i in range(2)],'events':[]};people=[conceive(*raw['parents'],s) for s in raw['seeds']];assert all(x['genotype']=='AA' for x in people)
   # Valid legacy result used to exercise migration without contaminating clinical evidence.
   raw['events']=[{'type':'abo','person':people[0]['id'],'reagent':'A'}];legacy=json.dumps(raw)
   try:
    await pg.goto(base+'/clinical',timeout=2000);await pg.evaluate('(v)=>localStorage.setItem("genesis.journey.r26.v1",v)',legacy);await pg.reload()
   except Exception as exc:
    r['native_blocker']=str(exc);r['transport']='DOM + real HTTP bridge + storage double';await pg.close();pg=await ctx.new_page();pg.set_default_timeout(6000)
    async def bridge(path,o):return await asyncio.to_thread(call,path,o)
    await pg.expose_function('test_http',bridge)
    html=call('/clinical')['body'];files=re.findall(r'<script src="(/[^" ]+)"',html);scripts='\n'.join(call(f)['body'] for f in files);html=re.sub(r'<link[^>]+>|<script[^>]*>.*?</script>','',html,flags=re.S).replace('</head>','<style>'+call('/case.css')['body']+'</style></head>')
    async def load(saved=None):
     initial={'genesis.journey.r26.v1':legacy}
     if saved is not None:initial['genesis.clinical.v2']=saved
     prefix="window.fetch=async(path,o={})=>{let r=await test_http(path,{method:o.method||'GET',headers:o.headers||{},body:o.body||null});return new Response(r.body,{status:r.status})};const backing="+json.dumps(initial)+";Object.defineProperty(window,'localStorage',{value:{getItem:k=>backing[k]??null,setItem:(k,v)=>backing[k]=String(v),removeItem:k=>delete backing[k]}});"
     # New document per reload, to reset JS lexical scope.
     await pg.goto('about:blank');await pg.set_content(html.replace('</body>','<script>'+prefix+'\n'+scripts+'</script></body>'))
    await load()
   pg.on('pageerror',lambda e:r['errors'].append(str(e)))
   async def click(id):await pg.locator('[id='+json.dumps(id)+']').click()
   async def snap(name):
    for w,h in [(1280,720),(1366,768),(1920,1080),(390,844)]:
     await pg.set_viewport_size({'width':w,'height':h});await pg.wait_for_timeout(40);assert await pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(name,w,h);r['layouts'].append([name,w,h])
    await pg.set_viewport_size({'width':1280,'height':720});await pg.screenshot(path=str(OUT/(name+'.png')),full_page=True)
   await pg.wait_for_selector('#open-clinical');assert '1 registros' in await pg.locator('#clinical').inner_text();await snap('m2-centro');await click('open-clinical');await pg.wait_for_selector('#hyp-0');assert await pg.locator('[id='+json.dumps('hem-'+people[0]['id'])+']').is_disabled();await pg.locator('#hyp-0').focus();await pg.locator('#hyp-0').press('Enter');r['checks'].append('legacy history validated, hypothesis gate')
   await click('hem-'+people[0]['id']);await pg.wait_for_selector('[id='+json.dumps('dna-'+people[0]['id'])+']');assert await pg.locator('[id='+json.dumps('dna-'+people[0]['id'])+']').is_disabled();await click('hem-'+people[1]['id']);await pg.wait_for_selector('#mechanism-done');await snap('m2-mecanismo');await pg.locator('#mechanism-done').focus();await pg.locator('#mechanism-done').press('Space');await pg.wait_for_selector('[id='+json.dumps('dna-'+people[0]['id'])+']');await click('dna-'+people[0]['id']);await pg.wait_for_selector('[id='+json.dumps('dna-'+people[1]['id'])+']');await click('dna-'+people[1]['id']);await pg.wait_for_selector('#open-reference');await snap('m2-referencia');r['checks'].append('hemoglobins before demonstration before DNA; AA/AA reference required')
   await click('case-map');await pg.wait_for_selector('#resume');saved=await pg.evaluate('localStorage.getItem("genesis.clinical.v2")');assert '"result"' not in saved
   if r['transport']=='native':await pg.reload()
   else:await load(saved)
   await pg.wait_for_selector('#resume');await click('resume');await pg.wait_for_selector('#open-reference');await click('open-reference');await pg.wait_for_selector('[id="hem-ref:hbb:ss:v1"]');await click('hem-ref:hbb:ss:v1');await pg.wait_for_selector('[id="dna-ref:hbb:ss:v1"]');await click('dna-ref:hbb:ss:v1');await pg.wait_for_selector('[id='+json.dumps('care-'+people[0]['id'])+']');r['checks'].append('replayed server results after reload, reference separate')
   # Cross-person evidence must be rejected without committing a care event.
   await pg.locator('.care input[type=radio][value=aa]').check();checks=pg.locator('.care input[type=checkbox]');await checks.nth(1).check();await checks.nth(3).check();await click('care-'+people[0]['id']);await pg.wait_for_function('document.querySelector("#clinical-status").textContent.includes("Revise")');assert len(json.loads(await pg.evaluate('localStorage.getItem("genesis.clinical.v2")'))['events'])==len(json.loads(saved)['events'])+3;r['checks'].append('cross-person or mixed evidence rejected')
   await snap('m2-cuidado');assert await pg.locator('[id='+json.dumps('care-'+people[0]['id'])+']').evaluate('e=>e.getBoundingClientRect().bottom<=innerHeight'), 'care action below fold at 720p'
   for subject,choice in [(people[0]['id'],'aa'),(people[1]['id'],'aa'),('ref:hbb:ss:v1','ss')]:
    # select matching two by value, within first unfinished card
    care=pg.locator('.care').filter(has=pg.locator('[id='+json.dumps('care-'+subject)+']'));await care.locator('input[type=radio][value='+json.dumps(choice)+']').check()
    while await care.locator('input[type=checkbox]:checked').count():await care.locator('input[type=checkbox]:checked').first.uncheck()
    for m in ['hemoglobin.pattern','dna.HBB']:await care.locator('input[value='+json.dumps(subject+'|'+m)+']').check()
    await click('care-'+subject);await pg.wait_for_selector('[id='+json.dumps('care-'+subject)+']',state='detached')
   await pg.wait_for_selector('#complete-map');await snap('m2-conclusao');assert await pg.evaluate('localStorage.getItem("genesis.journey.r26.v1")')==legacy;r['checks'].append('three evidence-linked decisions, legacy unchanged; keyboard activation');finished=json.loads(await pg.evaluate('localStorage.getItem("genesis.clinical.v2")'));finished['events'].append({'id':'a'+str(len(finished['events'])+1),'type':'exam','subjectId':'fake','method':'hemoglobin.pattern'});bad=json.dumps(finished)
   if r['transport']=='native':await pg.evaluate('(v)=>localStorage.setItem("genesis.clinical.v2",v)',bad);await pg.reload()
   else:await load(bad)
   await pg.wait_for_selector('#accept-recovery');assert await pg.evaluate('localStorage.getItem("genesis.clinical.v2")')==bad;await click('accept-recovery');await pg.wait_for_selector('#resume');assert len(json.loads(await pg.evaluate('localStorage.getItem("genesis.clinical.v2")'))['events'])==len(finished['events'])-1;r['checks'].append('corrupt suffix preserved until explicit recovery');assert not r['errors'],r['errors'];r['status']='pass';await browser.close()
 except Exception as e:r['failure']=repr(e);r['trace']=traceback.format_exc();print(r['trace'])
 finally:srv.shutdown();srv.server_close();(OUT/'browser.json').write_text(json.dumps(r,indent=2,ensure_ascii=False));print(json.dumps(r,ensure_ascii=False))
 return r['status']=='pass'
if __name__=='__main__':sys.exit(0 if asyncio.run(main()) else 1)
