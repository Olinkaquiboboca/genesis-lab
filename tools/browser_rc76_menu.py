"""Real DOM and server; fallback bridge where native HTTP is restricted."""
import asyncio,base64,json,re,sys,threading,traceback
from pathlib import Path
from urllib.request import Request,urlopen
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from lab.server import Handler,ThreadingHTTPServer
OUT=ROOT/'validation/rc76';OUT.mkdir(parents=True,exist_ok=True)
CORE_ONLY='--core' in sys.argv
async def main():
 r={'status':'fail','checks':[],'layouts':[],'errors':[],'transport':'native HTTP','physical_webcam':False,'visitor_study':False};s=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=s.serve_forever,daemon=True).start();root=f'http://127.0.0.1:{s.server_port}'
 def call(path,o={}):
  req=Request(root+path,data=o['body'].encode() if o.get('body') else None,method=o.get('method','GET'),headers=o.get('headers',{}))
  with urlopen(req,timeout=5) as f:return f.status,f.read()
 try:
  async with async_playwright() as p:
   browser=await p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);ctx=await browser.new_context(viewport={'width':1366,'height':768},reduced_motion='reduce');pg=await ctx.new_page();pg.set_default_timeout(5000)
   async def bridge(path,o):
    status,b=await asyncio.to_thread(call,path,o);return {'status':status,'body':base64.b64encode(b).decode() if path=='/nexo/doctor.glb' else b.decode(),'binary':path=='/nexo/doctor.glb'}
   try:
    await pg.goto(root,timeout=2000);await pg.wait_for_selector('#birth',timeout=2000)
   except Exception as e:
    r['native_blocker']=str(e);r['transport']='DOM + actual HTTP bridge + actual image bytes + storage test double';await pg.close();pg=await ctx.new_page();pg.set_default_timeout(5000);await pg.expose_function('test_http',bridge)
    web=ROOT/'lab/web';raw=(web/'index.html').read_text();files=re.findall(r'<script src="/([^"/]+)"',raw);html=re.sub(r'<link[^>]+>|<script[^>]*>.*?</script>','',raw,flags=re.S).replace('</head>','<style>'+(web/'style.css').read_text()+'</style></head>');scripts='\n'.join((web/f).read_text() for f in files)
    visuals={n:'data:image/png;base64,'+base64.b64encode(call('/visual/'+n+'.png')[1]).decode() for n in ('parent','intermediate','active','platelet-rest','platelet-active','erythrocyte')};scripts=scripts.replace("'/visual/'+name+'.png'",'VISUAL[name]')
    fxdata={f:'/sfx/'+f+'.wav' for f in ('pick','drop','scan','dose','read','discover','reply','clump','retry')}
    fxdata={f:'data:audio/wav;base64,'+base64.b64encode(call(path)[1]).decode() for f,path in fxdata.items()}
    scripts=scripts.replace("'/sfx/'+clips[name]+'.wav'",'FXDATA[name]')
    scripts='const FXDATA='+json.dumps(fxdata)+';\n'+scripts
    for n,u in visuals.items():scripts=scripts.replace('/visual/'+n+'.png',u)
    transport="window.fetch=async(path,o={})=>{let r=await test_http(path,{method:o.method||'GET',headers:o.headers||{},body:o.body||null});return new Response(r.binary?Uint8Array.from(atob(r.body),c=>c.charCodeAt(0)):r.body,{status:r.status})};const profileData={'genesis.clinical.input':JSON.stringify({hand:false,bounds:[.12,.14,.66,.86],pinch:{rest:.73,pinched:.18,close:.3175,open:.565}})};Object.defineProperty(window,'sessionStorage',{value:{getItem:k=>profileData[k]??null,setItem:(k,v)=>profileData[k]=String(v),removeItem:k=>delete profileData[k]}});const storageData={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>storageData[k]??null,setItem:(k,v)=>{storageData[k]=String(v)},removeItem:k=>delete storageData[k]}});"
    await pg.set_content(html.replace('</body>','<script>'+transport+'const VISUAL='+json.dumps(visuals)+';\n'+scripts+'</script></body>'),wait_until='domcontentloaded')
   pg.on('pageerror',lambda e:r['errors'].append(str(e)));await pg.wait_for_selector('#birth');await pg.wait_for_selector('#mission-host .nexo-3d',state='attached');await pg.wait_for_function('nexo3dStats().started');assert await pg.evaluate('nexo3dStats().triangles===6488');r['actor_initial']=await pg.evaluate('nexo3dStats()')
   async def click(id):await pg.locator('#'+id).click()
   async def choose(name):await pg.get_by_role('button',name=name,exact=True).click()
   if r['transport']!='native HTTP':
    assert await pg.evaluate('JSON.stringify(uxInteraction().bounds)===JSON.stringify([.12,.14,.66,.86])');assert await pg.evaluate('Math.abs(uxInputStats().pinch.close-.3175)<1e-6');r['checks'].append('shared profile restored in original mission')
   before=await pg.evaluate('JSON.stringify(uxSnapshot().events)');await click('visit-menu');await pg.screenshot(path=str(OUT/'rc76-menu-original.png'));assert await pg.locator('#dialog-buttons button').count()==5
   for group,items in [('Interação',['Calibrar mão','Sensibilidade da pinça','Treinar a pinça']),('Dra. Nexo',['Configurar voz da Nexo','Ativar voz da Nexo']),('Ciência e limites',['Visita detalhada (clássica)','Exploração livre']),('Apresentador',['Diagnóstico da câmera','Nova família'])]:
    await choose(group)
    for name in items:assert await pg.get_by_role('button',name=name,exact=True).is_visible(),name
    await choose('← Opções');r['checks'].append(group)
   await choose('Interação');await choose('Calibrar mão');assert await pg.locator('#calibration').is_visible();await click('calibration-cancel');assert not await pg.locator('#calibration').is_visible()
   await click('visit-menu');await choose('Interação');await choose('Sensibilidade da pinça');assert await pg.evaluate('uxInputStats().calibrating==="open"');await choose('Cancelar');assert not await pg.locator('#dialog').is_visible()
   assert before==await pg.evaluate('JSON.stringify(uxSnapshot().events)');r['checks'].append('both calibration entry points and cancel without evidence changes')
   assert not r['errors'],r['errors'];r['status']='pass';await browser.close()
 except Exception as e:r['failure']=repr(e);r['trace']=traceback.format_exc();print(r['trace'])
 finally:s.shutdown();s.server_close();(ROOT/'validation/rc76/mission-menu.json').write_text(json.dumps(r,ensure_ascii=False,indent=2));print(json.dumps(r,ensure_ascii=False))
 return r['status']=='pass'
if __name__=='__main__':sys.exit(0 if asyncio.run(main()) else 1)
