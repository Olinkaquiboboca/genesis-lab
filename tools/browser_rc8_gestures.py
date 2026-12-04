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
   async def byid(i):
    print('action',i,flush=True);await pinch(pg.locator('[id='+json.dumps(i)+']'))
   raw_buttons=await pg.locator('.m3-map button.primary').count();assert raw_buttons==6
   assert await pg.locator('.m3-map button.rc8-secondary:visible').count()==0
   await byid('rc8-more-modes');assert await pg.locator('.m3-map button.rc8-secondary:visible').count()>=4
   await pg.screenshot(path=str(OUT/'rc8-modos.png'))
   await byid('open-cyp-profiles');await pg.wait_for_selector('#extra-map');await byid('extra-map');await pg.wait_for_selector('#rc8-more-modes');assert await pg.locator('.m3-map button.rc8-secondary:visible').count()>=4
   r['optional_route']=True
   await byid('rc8-more-modes');assert await pg.locator('.m3-map button.rc8-secondary:visible').count()==0
   r['map_toggle']=True;await pg.screenshot(path=str(OUT/'rc8-centro.png'))
   people=[conceive(*raw['parents'],s) for s in raw['seeds']]
   for case,subjects,choices,methods in [('g6pd.safety',[p['id'] for p in people]+['ref:g6:variable:v1'],[{'N':'normal','D':'deficient','DN':'variable','DD':'deficient','NN':'normal'}[''.join(sorted(p['G6PD']))] for p in people]+['masked'],['collection.context','dna.G6PD']),('abo.transfusion',[p['id'] for p in people],[''.join(sorted(set(p['panel']['ABO'])-{'O'})) or 'O' for p in people],['abo.antiA','abo.antiB'])]:
    before=r['actions'];await byid('open-'+case+'-quick')
    for sid in subjects:
     id='extra-exam-'+sid
     if case=='abo.transfusion' and not r.get('abo_drag'):
      target=pg.locator('[id='+json.dumps(id)+']');x,y=await center(pg.locator('#clinical-pipette'));tx,ty=await center(target)
      for ratio in [.6,.6,.15,.15]:await send(x,y,ratio)
      assert await pg.evaluate('clinicalInputStats().held');await send(x,y,.6,present=False);assert not await pg.evaluate('clinicalInputStats().held');assert await target.count()==1
      for ratio in [.6,.6,.15,.15]:await send(x,y,ratio)
      assert await pg.evaluate('clinicalInputStats().held')
      for ratio in [.15,.6,.6]:await send(tx,ty,ratio)
      r['actions']+=1;await target.wait_for(state='detached');r['abo_drag']=True;r['abo_loss_cancel']=True
     else:
      if case=='abo.transfusion':
       await byid('clinical-pipette');assert await pg.evaluate('clinicalInputStats().selected')
      await byid(id);await pg.locator('[id='+json.dumps(id)+']').wait_for(state='detached')
    await byid('mechanism-compare');await byid('extra-demo')
    for sid in subjects:
     id='extra-exam-'+sid
     if case=='abo.transfusion':
      await byid('clinical-pipette');assert await pg.evaluate('clinicalInputStats().selected')
     await byid(id);await pg.locator('[id='+json.dumps(id)+']').wait_for(state='detached')
    for i,(sid,choice) in enumerate(zip(subjects,choices)):
     await pg.wait_for_selector('#extra-care');await pinch(pg.locator('input[type=radio][value='+json.dumps(choice)+']').locator('..'));await pinch(pg.locator('.rc75-own-evidence'));assert await pg.locator('input[type=checkbox]:checked').count()==2
     for m in methods:assert await pg.locator('input[value='+json.dumps(sid+'|'+m)+']').is_checked()
     await byid('extra-care');await pg.wait_for_function('(n)=>JSON.parse(localStorage.getItem("genesis.clinical.m3")).sessions['+json.dumps(case)+'].events.filter(e=>e.type==="care").length===n',arg=i+1)
    await pg.wait_for_selector('#extra-done');await pg.screenshot(path=str(OUT/('rc8-'+case+'-done.png')));await byid('extra-done');await pg.wait_for_selector('#open-quick');r['checks'].append({'case':case,'gesture_actions':r['actions']-before})
   before=r['actions'];await byid('open-quick')
   for p in people:
    id='hem-'+p['id'];await byid(id);await pg.locator('[id='+json.dumps(id)+']').wait_for(state='detached')
   await byid('mechanism-done')
   for p in people:
    id='dna-'+p['id'];await byid(id);await pg.locator('[id='+json.dumps(id)+']').wait_for(state='detached')
   await byid('open-reference');await byid('hem-ref:hbb:ss:v1');await byid('dna-ref:hbb:ss:v1')
   for sid,choice in [(people[0]['id'],'aa'),(people[1]['id'],'aa'),('ref:hbb:ss:v1','ss')]:
    id='care-'+sid;await pg.locator('[id='+json.dumps(id)+']').wait_for();await pinch(pg.locator('input[type=radio][value='+json.dumps(choice)+']').locator('..'));await pinch(pg.locator('.rc75-own-evidence'));assert await pg.locator('input[type=checkbox]:checked').count()==2
    for m in ['hemoglobin.pattern','dna.HBB']:assert await pg.locator('input[value='+json.dumps(sid+'|'+m)+']').is_checked()
    await byid(id);await pg.locator('[id='+json.dumps(id)+']').wait_for(state='detached')
   await pg.wait_for_selector('#complete-map');await pg.screenshot(path=str(OUT/'rc8-hbb-done.png'));await byid('complete-map');await pg.wait_for_selector('#resume');r['checks'].append({'case':'hbb','gesture_actions':r['actions']-before})
   r['input_stats']=await pg.evaluate('clinicalInputStats()');assert not r['errors'],r['errors'];r['status']='pass';await browser.close()
 except Exception as e:r['failure']=repr(e);r['trace']=traceback.format_exc();print(r['trace'])
 finally:srv.shutdown();srv.server_close();(OUT/'browser-rc8-gestures.json').write_text(json.dumps(r,indent=2,ensure_ascii=False));print(json.dumps(r,ensure_ascii=False))
 return r['status']=='pass'
if __name__=='__main__':sys.exit(0 if asyncio.run(main()) else 1)
