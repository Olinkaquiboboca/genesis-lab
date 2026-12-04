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
   await click('open-anemia.differential-family');await pg.wait_for_selector('#rc73-start')
   await snap('rc73-conhecer','rc73-start')
   assert await pg.locator('.rc73-person img').count()==2
   await click('rc73-start');await pg.wait_for_selector('#extra-demo')
   await snap('rc73-investigar','extra-demo')
   for name in ['iron','hbs']:
    cv=pg.locator('.rc73-experiment canvas').nth(['iron','hbs'].index(name));assert await cv.get_attribute('data-condition')=='altered';await click('rc73-'+name);assert await cv.get_attribute('data-condition')=='reference';await click('rc73-'+name)
   await snap('rc73-mecanismos','extra-demo');await click('extra-demo');await pg.wait_for_selector('#rc73-care')
   from lab import clinical as c
   methods=c.extra.DEFS['anemia.differential']['methods'];choices=[]
   for person in people:
    sub=dict(kind='family',parents=raw['parents'],seed=person['seed'],id=person['id']);a,b=[c.exam(dict(caseId='anemia.differential',subject=sub,method=m,arg='read',requestId='a1',ruleVersion=c.RULE),conceive)['result'] for m in methods]
    choice=('both' if b['iron']=='low_ferritin' else 'hbb') if b['hbb_panel']=='SS' else ('iron' if b['iron']=='low_ferritin' else 'unclear');choices.append(choice)
   async def choose(person,choice):await pg.locator('input[name='+json.dumps('rc73-'+person['id'])+'][value='+json.dumps(choice)+']').check()
   await choose(people[0],choices[0]);await choose(people[1],next(k for k in ['iron','hbb','both','unclear'] if k!=choices[1]));before=await pg.evaluate('localStorage.getItem("genesis.clinical.m3")');await click('rc73-care');await pg.wait_for_function('document.querySelector("#clinical-status").textContent.includes("Revise")');assert await pg.evaluate('localStorage.getItem("genesis.clinical.m3")')==before;r['checks'].append('wrong second decision rolls back whole batch')
   await choose(people[1],choices[1]);await snap('rc73-decidir','rc73-care');await click('rc73-care');await pg.wait_for_selector('#extra-done');await snap('rc73-descobrir','extra-done');saved=await pg.evaluate('localStorage.getItem("genesis.clinical.m3")');d=json.loads(saved);assert len(d['sessions']['anemia.differential:family']['events'])==7
   await load(saved);await pg.wait_for_selector('#extra-done');assert await pg.locator('.rc73-person img').count()==2;assert json.loads(await pg.evaluate('localStorage.getItem("genesis.clinical.m3")'))==d;await click('extra-done');await pg.wait_for_selector('[id="open-anemia.differential-family"]');r['checks'].append('family anemia complete, four moments, same seven events, portraits and restore')
   assert await pg.locator('.rc73-story').count()==0
   assert not r['errors'],r['errors'];r['status']='pass';await browser.close()
 except Exception as e:r['error']=str(e);traceback.print_exc()
 finally:srv.shutdown();(OUT/'rc73-browser.json').write_text(json.dumps(r,ensure_ascii=False,indent=2));print(json.dumps(r,ensure_ascii=False));sys.exit(0 if r['status']=='pass' else 1)
if __name__=='__main__':asyncio.run(main())
