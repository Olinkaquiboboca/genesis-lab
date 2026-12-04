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
   browser=await p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);pg=await browser.new_page(viewport={'width':1280,'height':720},has_touch=True,reduced_motion='reduce');pg.set_default_timeout(8000)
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
   async def start_gestures():await click('clinical-hand');await pg.wait_for_timeout(150)
   async def stop_gestures():await click('clinical-hand')
   await pg.wait_for_selector('#open-quick');await click('open-quick')
   for person in people:
    target='hem-'+person['id'];await click(target);await pg.wait_for_selector('[id='+json.dumps(target)+']',state='detached')
   await pg.wait_for_selector('.rc3-bench-canvas',state='visible');surface=pg.locator('.rc6-orbit-surface');await surface.wait_for();before=await pg.evaluate('localStorage.getItem("genesis.clinical.v2")');assert before is not None
   box=await surface.bounding_box();x=box['x']+box['width']*.6;y=box['y']+box['height']*.45
   async def orbit_value():return float(await pg.locator('.rc3-bench-canvas').get_attribute('data-orbit'))
   await pg.screenshot(path=str(OUT/'rc6-orbit-before.png'),full_page=True)
   await pg.mouse.move(x,y);await pg.mouse.down();await pg.mouse.move(x+box['width']*.25,y,steps=12);await pg.mouse.up();await pg.wait_for_function('Number(document.querySelector(".rc3-bench-canvas").dataset.orbit)>1');r['checks'].append('HBB free rotation under reduced motion');await pg.screenshot(path=str(OUT/'rc6-orbit-after.png'),full_page=True)
   await pg.get_by_role('button',name='Restaurar ângulo da exploração').click();await pg.wait_for_function('Number(document.querySelector(".rc3-bench-canvas").dataset.orbit)===0');r['checks'].append('reset exact')
   cdp=await pg.context.new_cdp_session(pg)
   await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
   for j in range(1,9):await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+box['width']*.025*j,'y':y}]})
   await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});await pg.wait_for_function('Number(document.querySelector(".rc3-bench-canvas").dataset.orbit)>.4');assert not await surface.evaluate('e=>e.classList.contains("rc6-grabbed")');r['checks'].append('CDP touch events move and release')
   angle=await orbit_value();await click('rc5-view-toggle');await click('rc5-view-toggle');await pg.wait_for_function('Number(document.querySelector(".rc3-bench-canvas").dataset.orbit)>.4');assert await orbit_value()==angle;r['checks'].append('angle survives diagram toggle')
   await surface.focus();await surface.press('End');await surface.press('ArrowRight');assert int(await surface.get_attribute('aria-valuenow'))==180;await surface.press('Home');await surface.press('ArrowLeft');assert int(await surface.get_attribute('aria-valuenow'))==-180;r['checks'].append('keyboard limits')
   await pg.get_by_role('button',name='Restaurar ângulo da exploração').click();await pg.wait_for_function('Number(document.querySelector(".rc3-bench-canvas").dataset.orbit)===0');assert before==await pg.evaluate('localStorage.getItem("genesis.clinical.v2")');r['checks'].append('clinical history unchanged')
   await pg.get_by_role('button',name='Escala molecular').click();await pg.wait_for_function('document.querySelector(".rc3-bench-canvas").dataset.mode==="protein"');await surface.focus();await surface.press('ArrowRight');await pg.wait_for_function('Number(document.querySelector(".rc3-bench-canvas").dataset.orbit)>0');r['checks'].append('new mesh shares direct manipulation');assert before==await pg.evaluate('localStorage.getItem("genesis.clinical.v2")');assert not r['errors'];r['status']='pass';await browser.close()
 except Exception as e:r['failure']=repr(e);r['trace']=traceback.format_exc();print(r['trace'])
 finally:srv.shutdown();srv.server_close();(OUT/'browser-rc6-orbit.json').write_text(json.dumps(r,indent=2,ensure_ascii=False));print(json.dumps(r,ensure_ascii=False))
 return r['status']=='pass'
if __name__=='__main__':sys.exit(0 if asyncio.run(main()) else 1)
