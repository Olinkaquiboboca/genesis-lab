import asyncio,json,re,sys,threading,traceback,base64
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from lab.server import Handler,ThreadingHTTPServer,conceive
OUT=ROOT/'validation/rc74';OUT.mkdir(parents=True,exist_ok=True)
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
    prefix="Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[],cancel(){},speak(){throw Error('unexpected speech')}}});window.fetch=async(path,o={})=>{if(path==='/api/ux-hand')return new Response(JSON.stringify({present:true,seq:1,x:.01,y:.01,ratio:.6,gesture:'point'}));let r=await test_http(path,{method:o.method||'GET',headers:o.headers||{},body:o.body||null});return new Response(r.binary?Uint8Array.from(atob(r.body),c=>c.charCodeAt(0)):r.body,{status:r.status})};const backing="+json.dumps(initial)+";Object.defineProperty(window,'localStorage',{value:{getItem:k=>backing[k]??null,setItem:(k,v)=>backing[k]=String(v),removeItem:k=>delete backing[k]}});"
    await pg.goto('about:blank');await pg.set_content(html.replace('</body>','<script>'+prefix+'\n'+scripts+'</script></body>'))
   pg.on('pageerror',lambda e:r['errors'].append(str(e)))
   await load()
   async def click(id):await pg.locator('[id='+json.dumps(id)+']').click()
   await pg.wait_for_selector('[id="open-anemia.differential-family"]')
   await pg.evaluate("""()=>{window.voiceTrace=[];}""")
   await click('clinical-options');await pg.locator('#clinical-options-panel summary:text-is("Dra. Nexo")').click();await pg.wait_for_selector('.rc74-voice-panel');assert await pg.locator('.rc74-voice-panel p').is_visible();await pg.screenshot(path=str(OUT/'rc74-opcoes.png'),full_page=False)
   await pg.get_by_role('button',name='Fonte: Automática',exact=True).click();assert await pg.get_by_role('button',name='Fonte: Dispositivo',exact=True).is_visible();await pg.get_by_role('button',name='Volume 80%',exact=True).click();assert await pg.get_by_role('button',name='Volume 100%',exact=True).is_visible();prefs=json.loads(await pg.evaluate('localStorage.getItem("genesis.nexo.preferences.v1")'));assert prefs['mode']=='local' and prefs['volume']==1
   await pg.get_by_role('button',name='Ouvir a orientação',exact=True).click();assert await pg.locator('.m5-actor').get_attribute('data-voice')=='unavailable';assert await pg.locator('.nexo p').is_visible();r['checks'].append('no local voice: captions, explicit fallback, preferences')
   await click('clinical-options-close');await click('open-anemia.differential-family');await pg.wait_for_selector('#rc73-start');assert 'mesma' in await pg.locator('.nexo p').inner_text();await pg.screenshot(path=str(OUT/'rc74-nexo.png'),full_page=False)
   await click('clinical-options');assert await pg.get_by_role('button',name='Fonte: Dispositivo',exact=True).is_visible();assert await pg.get_by_role('button',name='Volume 100%',exact=True).is_visible();r['checks'].append('preferences survive scene transitions')
   assert not r['errors'],r['errors'];r['status']='pass';await browser.close()
 except Exception as e:r['error']=str(e);traceback.print_exc()
 finally:srv.shutdown();(OUT/'browser.json').write_text(json.dumps(r,ensure_ascii=False,indent=2));print(json.dumps(r,ensure_ascii=False));sys.exit(0 if r['status']=='pass' else 1)
if __name__=='__main__':asyncio.run(main())
