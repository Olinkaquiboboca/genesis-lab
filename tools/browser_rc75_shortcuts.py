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
   await pg.wait_for_selector('[id="open-anemia.differential-family"]')
   async def snap(name,button=None):
    for w,h in [(1280,720),(1366,768),(1920,1080),(390,844)]:
     await pg.set_viewport_size({'width':w,'height':h});await pg.wait_for_timeout(50);assert await pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(name,w,h)
     if button and w>=1000:
      bounds=await pg.locator('[id='+json.dumps(button)+']').bounding_box();assert bounds['y']>=0 and bounds['y']+bounds['height']<=h+1,(name,w,h,bounds)
     r['layouts'].append([name,w,h])
    await pg.set_viewport_size({'width':1280,'height':720});await pg.screenshot(path=str(OUT/(name+'.png')),full_page=True)
   for case,subjects,choices,methods in [('g6pd.safety',[p['id'] for p in people]+['ref:g6:variable:v1'],[{'N':'normal','D':'deficient','DN':'variable','DD':'deficient','NN':'normal'}[''.join(sorted(p['G6PD']))] for p in people]+['masked'],['collection.context','dna.G6PD']),('abo.transfusion',[p['id'] for p in people],[''.join(sorted(set(p['panel']['ABO'])-{'O'})) or 'O' for p in people],['abo.antiA','abo.antiB'])]:
    await click('open-'+case+'-quick')
    for sid in subjects:await click('extra-exam-'+sid);await pg.wait_for_selector('[id='+json.dumps('extra-exam-'+sid)+']',state='detached')
    await click('mechanism-compare');await click('extra-demo')
    for sid in subjects:await click('extra-exam-'+sid);await pg.wait_for_selector('[id='+json.dumps('extra-exam-'+sid)+']',state='detached')
    for i,(sid,choice) in enumerate(zip(subjects,choices)):
     await pg.wait_for_selector('#extra-care');await pg.locator('input[type=radio][value='+json.dumps(choice)+']').check();before=await pg.evaluate('localStorage.getItem("genesis.clinical.m3")');await pg.locator('.rc75-own-evidence').click();assert await pg.locator('input[type=checkbox]:checked').count()==2
     for m in methods:assert await pg.locator('input[value='+json.dumps(sid+'|'+m)+']').is_checked()
     assert await pg.evaluate('localStorage.getItem("genesis.clinical.m3")')==before;await snap('rc75-'+case+'-care-'+str(i),'extra-care');await click('extra-care');await pg.wait_for_function('(n)=>JSON.parse(localStorage.getItem("genesis.clinical.m3")).sessions['+json.dumps(case)+'].events.filter(e=>e.type==="care").length===n',arg=i+1)
    await pg.wait_for_selector('#extra-done');await click('extra-done');r['checks'].append(case+' correct evidence shortcut, all decisions and return')
   await click('open-quick')
   for p in people:await click('hem-'+p['id']);await pg.wait_for_selector('[id='+json.dumps('hem-'+p['id'])+']',state='detached')
   await click('mechanism-done')
   for p in people:await click('dna-'+p['id']);await pg.wait_for_selector('[id='+json.dumps('dna-'+p['id'])+']',state='detached')
   await click('open-reference');await click('hem-ref:hbb:ss:v1');await click('dna-ref:hbb:ss:v1')
   for sid,choice in [(people[0]['id'],'aa'),(people[1]['id'],'aa'),('ref:hbb:ss:v1','ss')]:
    await pg.wait_for_selector('[id='+json.dumps('care-'+sid)+']');await pg.locator('input[type=radio][value='+json.dumps(choice)+']').check();await pg.locator('.rc75-own-evidence').click();assert await pg.locator('input[type=checkbox]:checked').count()==2
    for m in ['hemoglobin.pattern','dna.HBB']:assert await pg.locator('input[value='+json.dumps(sid+'|'+m)+']').is_checked()
    await snap('rc75-hbb-care-'+sid.replace(':','_'),'care-'+sid);await click('care-'+sid);await pg.wait_for_selector('[id='+json.dumps('care-'+sid)+']',state='detached')
   await pg.wait_for_selector('#complete-map');r['checks'].append('HBB complete including independent reference')
   assert not r['errors'],r['errors'];r['status']='pass';await browser.close()
 except Exception as e:r['error']=str(e);traceback.print_exc()
 finally:srv.shutdown();(OUT/'rc75-shortcuts.json').write_text(json.dumps(r,ensure_ascii=False,indent=2));print(json.dumps(r,ensure_ascii=False));sys.exit(0 if r['status']=='pass' else 1)
if __name__=='__main__':asyncio.run(main())
