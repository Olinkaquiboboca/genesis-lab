import asyncio, json, re, sys, threading, traceback, base64
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from lab.server import Handler,ThreadingHTTPServer,conceive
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
   tiles=await pg.locator('.rc7-tile-art').evaluate_all('(xs)=>xs.map(x=>x.src)');assert len(tiles)==6 and len(set(tiles))==6;r['distinct_thumbnails']=6
   await pg.screenshot(path=str(OUT/'rc77-centro.png'))
   from lab import clinical as c
   people=[conceive(*raw['parents'],s) for s in raw['seeds']]
   for case in ['anemia.differential','dm2.prevention','cyp.therapy']:
    before=r['actions'];prefix_id='rc73' if case=='anemia.differential' else 'rc75'
    await byid('open-'+case+'-family');await pg.wait_for_selector('#'+prefix_id+'-start');await byid(prefix_id+'-start');await pg.wait_for_selector('#extra-demo')
    if case=='anemia.differential':
     await byid('rc73-iron');await byid('rc73-hbs');assert await pg.locator('canvas[data-condition="reference"]').count()==2
    elif case=='dm2.prevention':
     assert await pg.locator('#extra-demo').is_disabled();initial=await pg.locator('.rc75-story canvas').evaluate_all('(xs)=>xs.map(x=>x.toDataURL())');await byid('rc75-signal');assert await pg.locator('#extra-demo').is_enabled();await pg.wait_for_function('Array.from(document.querySelectorAll(".rc75-story canvas")).every(x=>x.dataset.progress==="1.000")');final=await pg.locator('.rc75-story canvas').evaluate_all('(xs)=>xs.map(x=>x.toDataURL())');assert all(a!=b for a,b in zip(initial,final));r['animation_final']=True
     await pg.emulate_media(reduced_motion='reduce');await byid('rc75-signal');assert await pg.locator('canvas[data-progress="1.000"]').count()==2;r['reduced_motion']=True;await pg.emulate_media(reduced_motion='no-preference')
    else:
     await byid('rc75-detail');assert await pg.locator('canvas[data-detail]').count()==2;await byid('rc75-detail')
    await pg.screenshot(path=str(OUT/('rc77-'+case+'-investigar.png')))
    x,y=await center(pg.locator('#extra-demo'))
    for ratio in [.6,.6]:await send(x,y,ratio)
    for _ in range(10):await send(x,y,.2,'thumb')
    r['actions']+=1;await pg.wait_for_selector('#'+prefix_id+'-care')
    methods=c.extra.DEFS[case]['methods'];choices=[]
    for person in people:
     sub=dict(kind='family',parents=raw['parents'],seed=person['seed'],id=person['id']);a,b=[c.exam(dict(caseId=case,subject=sub,method=m,arg='read',requestId='a1',ruleVersion=c.RULE),conceive)['result'] for m in methods]
     if case=='anemia.differential':choice=('both' if b['iron']=='low_ferritin' else 'hbb') if b['hbb_panel']=='SS' else ('iron' if b['iron']=='low_ferritin' else 'unclear')
     elif case=='dm2.prevention':choice={'not_available':'screen','single_abnormal':'confirm','within_reference':'follow'}[b['status']]
     else:choice='none' if a['context']=='no_indication' else ('usual' if b['phenotype'] in ['normal','rápido','ultrarrápido'] else 'review')
     choices.append(choice)
    for person,choice in zip(people,choices):
     await pinch(pg.locator('input[name='+json.dumps(prefix_id+'-'+person['id'])+'][value='+json.dumps(choice)+']').locator('..'))
    assert await pg.locator('#'+prefix_id+'-care').is_enabled();await pg.screenshot(path=str(OUT/('rc77-'+case+'-decidir.png')));await byid(prefix_id+'-care');await pg.wait_for_selector('#extra-done');await pg.screenshot(path=str(OUT/('rc77-'+case+'-descobrir.png')))
    saved=json.loads(await pg.evaluate('localStorage.getItem("genesis.clinical.m3")'));assert len(saved['sessions'][case+':family']['events'])==(9 if case=='dm2.prevention' else 7)
    await byid('extra-done');await pg.wait_for_selector('#open-quick');r['checks'].append({'case':case,'gesture_actions':r['actions']-before,'events':len(saved['sessions'][case+':family']['events'])})
   r['input_stats']=await pg.evaluate('clinicalInputStats()');assert not r['errors'],r['errors'];r['status']='pass';await browser.close()
 except Exception as e:r['failure']=repr(e);r['trace']=traceback.format_exc();print(r['trace'])
 finally:srv.shutdown();srv.server_close();(OUT/'browser-rc77-gestures.json').write_text(json.dumps(r,indent=2,ensure_ascii=False));print(json.dumps(r,ensure_ascii=False))
 return r['status']=='pass'
if __name__=='__main__':sys.exit(0 if asyncio.run(main()) else 1)
