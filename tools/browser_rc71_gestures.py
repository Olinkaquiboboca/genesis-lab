import asyncio, json, re, sys, threading, traceback, base64
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from lab.server import Handler,ThreadingHTTPServer
OUT=ROOT/'validation/clinical';OUT.mkdir(exist_ok=True)
async def main():
 r={'status':'fail','checks':[],'actions':0,'errors':[],'transport':'DOM real + ponte HTTP; quadros de câmera simulados via polling'}
 srv=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=srv.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{srv.server_port}'
 def call(path,o={}):
  try:
   with urlopen(Request(base+path,data=o.get('body','').encode() if o.get('body') else None,headers=o.get('headers',{}),method=o.get('method','GET')),timeout=8) as f:
    data=f.read();binary=path.endswith(('.glb','.mp3','.wav'));return {'status':f.status,'body':base64.b64encode(data).decode() if binary else data.decode(),'binary':binary}
  except HTTPError as e:return {'status':e.code,'body':e.read().decode()}
 try:
  async with async_playwright() as p:
   browser=await p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);pg=await browser.new_page(viewport={'width':1280,'height':720});pg.set_default_timeout(8000)
   async def bridge(path,o):return await asyncio.to_thread(call,path,o)
   await pg.expose_function('http_bridge',bridge)
   raw={'version':1,'parents':['P01','P04'],'seeds':[f'{i:032x}' for i in range(2)],'events':[]}
   html=call('/clinical')['body'];files=re.findall(r'<script src="(/[^" ]+)"',html);scripts='\n'.join(call(f)['body'] for f in files);html=re.sub(r'<link[^>]+>|<script[^>]*>.*?</script>','',html,flags=re.S).replace('</head>','<style>'+call('/case.css')['body']+'</style></head>')
   prefix='''window.simFrame={present:false,seq:0,configured:true,vision:{camera:'ready',hands:'ready'}};window.seen=-1;window.fetch=async(path,o={})=>{if(path==='/api/ux-hand'){window.seen=simFrame.seq;return new Response(JSON.stringify(simFrame));}let r=await http_bridge(path,{method:o.method||'GET',headers:o.headers||{},body:o.body||null});return new Response(r.binary?Uint8Array.from(atob(r.body),c=>c.charCodeAt(0)):r.body,{status:r.status})};const backing='''+json.dumps({'genesis.journey.r26.v1':json.dumps(raw)})+''';Object.defineProperty(window,'localStorage',{value:{getItem:k=>backing[k]??null,setItem:(k,v)=>backing[k]=String(v),removeItem:k=>delete backing[k]}});Object.defineProperty(window,'sessionStorage',{value:{getItem:k=>k==='genesis.clinical.input'?'{"hand":true}':null,setItem(){},removeItem(){}}});'''
   pg.on('pageerror',lambda e:r['errors'].append(str(e)))
   await pg.set_content(html.replace('</body>','<script>'+prefix+'\n'+scripts+'</script></body>'));await pg.wait_for_selector('#open-quick')
   seq=0
   async def send(x,y,ratio,gesture='point',present=True):
    nonlocal seq;seq+=1
    f={'present':present,'seq':seq,'configured':True,'vision':{'camera':'ready','hands':'ready'},'x':x/1280,'y':y/720,'ratio':ratio,'gesture':gesture}
    await pg.evaluate('(f)=>window.simFrame=f',f);await pg.wait_for_function('(n)=>window.seen===n',arg=seq);await pg.wait_for_timeout(85)
   async def center(l):
    await l.wait_for(state='visible');b=await l.bounding_box();assert b and b['x']>=0 and b['y']>=0 and b['x']+b['width']<=1280.1 and b['y']+b['height']<=720.1,b
    return b['x']+b['width']/2,b['y']+b['height']/2
   async def pinch(l):
    x,y=await center(l)
    for ratio in [.6,.6,.15,.15,.6,.6]:await send(x,y,ratio)
    r['actions']+=1
   async def byid(i):await pinch(pg.locator('[id='+json.dumps(i)+']'))
   # Test gap assistance and exact-target precedence on the actual DOM with an isolated overlay.
   await pg.evaluate('''()=>{let d=document.createElement('section');d.id='rc71-fixture';d.style.cssText='position:fixed;top:90px;left:40px;width:440px;height:150px;z-index:40;background:#223;display:flex;gap:40px;padding:20px;align-items:center';d.innerHTML='<button id="qa" style="width:130px;height:70px">Alvo A</button><button id="qb" style="width:130px;height:70px">Alvo B</button>';document.body.append(d);window.hits=[];d.querySelectorAll('button').forEach(b=>b.onclick=()=>hits.push(b.id));}''')
   a=pg.locator('#qa');b=pg.locator('#qb');ra=await a.bounding_box();xa,ya=await center(a);xb,yb=await center(b);gap=ra['x']+ra['width']+8
   # Start close to A edge and drift 8 px beyond it; same acquired target remains highlighted.
   for ratio in [.6,.6,.15,.15]:await send(ra['x']+ra['width']-5,ya,ratio)
   await send(gap,ya,.15);await pg.screenshot(path=str(OUT/'rc71-assist.png'));await send(gap,ya,.6);await send(gap,ya,.6);assert await pg.evaluate('hits')==['qa'];r['checks'].append('pinça aceita pequena saída do alvo adquirido')
   for ratio in [.6,.6,.15,.15]:await send(xa,ya,ratio)
   await send(xb,yb,.15);await send(xb,yb,.6);await send(xb,yb,.6);assert await pg.evaluate('hits')==['qa'];r['checks'].append('alvo concorrente cancela captura sem clique')
   for ratio in [.6,.6,.15,.15]:await send(xa,ya,ratio)
   await send(xa,ya,.15,present=False);await send(xa,ya,.6);await send(xa,ya,.6);assert await pg.evaluate('hits')==['qa'];await pinch(a);assert await pg.evaluate('hits')==['qa','qa'];r['checks'].append('perda de mão cancela e reaquisição funciona')
   await pg.evaluate('document.querySelector("#rc71-fixture").remove()');await send(0,0,.6,present=False)
   await byid('clinical-options');assert await pg.locator('#clinical-options-panel').is_visible();await byid('clinical-options-close');assert await pg.locator('#clinical-options-panel').is_hidden();r['checks'].append('opções abre e fecha por gestos')
   await byid('open-anemia.differential-quick')
   subjects=['ref:anemia:iris:v1','ref:anemia:teo:v1'];methods=['anemia.context','anemia.differential_record']
   for i in subjects:await byid('extra-exam-'+i);await pg.wait_for_selector('[id='+json.dumps('extra-exam-'+i)+']',state='detached')
   await byid('mechanism-compare');await pg.wait_for_function('document.querySelector(".rc3-bench-canvas")?.dataset.mode==="compare"');await pg.screenshot(path=str(OUT/'rc71-gesture-mechanism.png'))
   x,y=await center(pg.locator('#extra-demo'))
   for ratio in [.6,.6]:await send(x,y,ratio)
   for _ in range(10):await send(x,y,.2,'thumb')
   r['actions']+=1;await pg.wait_for_selector('[id='+json.dumps('extra-exam-'+subjects[0])+']')
   for i in subjects:await byid('extra-exam-'+i);await pg.wait_for_selector('[id='+json.dumps('extra-exam-'+i)+']',state='detached')
   for i,choice in zip(subjects,['iron','hbb']):
    await pinch(pg.locator('input[type=radio][value='+json.dumps(choice)+']').locator('..'))
    for m in methods:await pinch(pg.locator('input[value='+json.dumps(i+'|'+m)+']').locator('..'))
    assert await pg.locator('.rc2-slots').get_attribute('data-count')=='2';await pg.screenshot(path=str(OUT/('rc71-gesture-care-'+choice+'.png')))
    await byid('extra-care')
    if choice=='iron':await pg.wait_for_function('document.querySelector(".person-tabs .current")?.textContent.includes("Teo")')
    else:await pg.wait_for_selector('#extra-done')
   await pg.wait_for_selector('#extra-done');await pg.screenshot(path=str(OUT/'rc71-gesture-done.png'));r['checks'].append('caso anemia concluído com pinças e joinha via polling simulado; sem cliques de mouse')
   await byid('extra-done');await pg.wait_for_selector('#open-quick');r['checks'].append('retorno ao centro via gesto')
   r['input_stats']=await pg.evaluate('clinicalInputStats()');assert not r['errors'],r['errors'];r['status']='pass';await browser.close()
 except Exception as e:r['failure']=repr(e);r['trace']=traceback.format_exc();print(r['trace'])
 finally:srv.shutdown();srv.server_close();(OUT/'browser-rc71-gestures.json').write_text(json.dumps(r,indent=2,ensure_ascii=False));print(json.dumps(r,ensure_ascii=False))
 return r['status']=='pass'
if __name__=='__main__':sys.exit(0 if asyncio.run(main()) else 1)
