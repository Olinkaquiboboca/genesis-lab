import asyncio,json,re,sys,threading,traceback,base64
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from lab.server import Handler,ThreadingHTTPServer,conceive
OUT=ROOT/'validation/rc76';OUT.mkdir(parents=True,exist_ok=True)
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
    prefix="Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[],cancel(){},speak(){throw Error('unexpected speech')}}});window.fetch=async(path,o={})=>{if(path==='/api/ux-hand')return new Response(JSON.stringify({...window.testHand}));let r=await test_http(path,{method:o.method||'GET',headers:o.headers||{},body:o.body||null});return new Response(r.binary?Uint8Array.from(atob(r.body),c=>c.charCodeAt(0)):r.body,{status:r.status})};window.testHand={present:false,seq:0};const session={};Object.defineProperty(window,'sessionStorage',{value:{getItem:k=>session[k]??null,setItem:(k,v)=>session[k]=String(v),removeItem:k=>delete session[k]}});const backing="+json.dumps(initial)+";Object.defineProperty(window,'localStorage',{value:{getItem:k=>backing[k]??null,setItem:(k,v)=>backing[k]=String(v),removeItem:k=>delete backing[k]}});"
    await pg.goto('about:blank');await pg.set_content(html.replace('</body>','<script>'+prefix+'\n'+scripts+'</script></body>'))
   pg.on('pageerror',lambda e:r['errors'].append(str(e)))
   await load()
   async def click(id):await pg.locator('[id='+json.dumps(id)+']').click()
   await pg.wait_for_selector('[id="open-anemia.differential-family"]')
   await pg.screenshot(path=str(OUT/'centro.png'))
   positions=await pg.locator('.m3-map button.primary').evaluate_all('(ns)=>ns.map(n=>({id:n.id,bottom:n.getBoundingClientRect().bottom,top:n.getBoundingClientRect().top}))');assert len(positions)==6 and all(0<=v['top'] and v['bottom']<=720 for v in positions),positions;r['checks'].append('six primary map actions within 720p')
   baseline=await pg.evaluate('localStorage.getItem("genesis.clinical.m3")')
   await click('clinical-options');await click('clinical-cal-area');await pg.wait_for_selector('#clinical-calibration');assert await pg.locator('#clinical').evaluate('e=>e.inert')
   await pg.screenshot(path=str(OUT/'calibracao.png'))
   async def frames(x,y,ratio,count=12):
    for i in range(count):
     await pg.evaluate('([x,y,ratio])=>window.testHand={present:true,seq:window.testHand.seq+1,x,y,ratio,gesture:"point"}',[x,y,ratio]);await pg.wait_for_timeout(105)
   await frames(.12,.14,.72);await pg.wait_for_function('document.querySelector("#clinical-cal-text").textContent.includes("inferior")');await frames(.66,.86,.72);await pg.wait_for_selector('#clinical-calibration',state='hidden');profile=json.loads(await pg.evaluate('sessionStorage.getItem("genesis.clinical.input")'));assert profile['bounds']==[.12,.14,.66,.86],profile;r['checks'].append('area calibration through real polling and session persistence')
   await click('clinical-cal-pinch');await frames(.3,.35,.73);await pg.wait_for_function('document.querySelector("#clinical-cal-text").textContent.includes("Feche")');await frames(.3,.35,.18);await pg.wait_for_selector('#clinical-calibration',state='hidden');profile=json.loads(await pg.evaluate('sessionStorage.getItem("genesis.clinical.input")'));assert profile['pinch']['rest']==.73 and profile['pinch']['pinched']==.18;r['checks'].append('pinch calibration through real polling')
   await click('clinical-cal-area');await click('clinical-cal-cancel');assert json.loads(await pg.evaluate('sessionStorage.getItem("genesis.clinical.input")'))==profile
   await click('clinical-cal-pinch');await pg.keyboard.press('Escape');assert await pg.locator('#clinical-options-panel').is_hidden();assert await pg.locator('#clinical-calibration').is_hidden();assert not await pg.locator('#clinical').evaluate('e=>e.inert');assert json.loads(await pg.evaluate('sessionStorage.getItem("genesis.clinical.input")'))==profile;r['checks'].append('cancel and Escape preserve previous profile')
   await click('clinical-options');await pg.locator('#clinical-options-panel summary:text-is("Apresentador")').click();await click('clinical-recover');await pg.screenshot(path=str(OUT/'apresentador.png'));await click('clinical-manual');assert await pg.locator('#clinical-options-panel').is_hidden();assert not json.loads(await pg.evaluate('sessionStorage.getItem("genesis.clinical.input")'))['hand'];r['checks'].append('manual fallback and recover')
   await click('clinical-options');await pg.mouse.click(300,250);assert await pg.locator('#clinical-options-panel').is_hidden();assert await pg.locator('[id="open-anemia.differential-family"]').is_visible();assert baseline==await pg.evaluate('localStorage.getItem("genesis.clinical.m3")');r['checks'].append('backdrop prevents click-through; no evidence writes')
   await click('clinical-options');await pg.locator('#clinical-options-panel summary:text-is("Interação")').click();await click('clinical-cal-area');await click('clinical-cal-default');assert json.loads(await pg.evaluate('sessionStorage.getItem("genesis.clinical.input")'))['bounds'] is None;await click('clinical-options-close');r['checks'].append('restore defaults for selected calibration only')
   for width,height in [(1280,720),(1366,768),(1920,1080),(390,844)]:
    await pg.set_viewport_size({'width':width,'height':height});await click('clinical-options');assert await pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert await pg.locator('#clinical-options-close').is_visible();await click('clinical-options-close');r['layouts'].append([width,height])
   assert not r['errors'],r['errors'];r['status']='pass';await browser.close()
 except Exception as e:r['error']=str(e);traceback.print_exc()
 finally:srv.shutdown();(OUT/'browser.json').write_text(json.dumps(r,ensure_ascii=False,indent=2));print(json.dumps(r,ensure_ascii=False));sys.exit(0 if r['status']=='pass' else 1)
if __name__=='__main__':asyncio.run(main())
