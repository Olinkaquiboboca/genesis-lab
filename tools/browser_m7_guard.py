"""DOM and actual HTTP bridge for stale tab regression. Storage is a controlled double."""
import asyncio,base64,json,re,sys,threading,traceback
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.error import HTTPError
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from lab.server import Handler,ThreadingHTTPServer
out=ROOT/'validation/clinical';out.mkdir(exist_ok=True)
s=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=s.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{s.server_port}'
r={'status':'fail','transport':'real HTTP bridge, DOM, storage double; native multi-tab pending','checks':[],'errors':[]}
def req(path,o=None):
    o=o or {};d=o.get('body');q=Request(base+path,data=d.encode() if d else None,headers=o.get('headers',{}),method=o.get('method','GET'))
    try:f=urlopen(q,timeout=8)
    except HTTPError as e:f=e
    with f:return {'status':f.status,'body':base64.b64encode(f.read()).decode()}
async def main():
    async with async_playwright() as pw:
        browser=await pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);pg=await browser.new_page(viewport={'width':1280,'height':720},reduced_motion='reduce');pg.on('pageerror',lambda e:r['errors'].append(str(e)))
        async def bridge(path,o):return await asyncio.to_thread(req,path,o)
        await pg.expose_function('test_http',bridge)
        web=ROOT/'lab/web';html=(web/'clinical.html').read_text();scripts='\n'.join((web/x.lstrip('/')).read_text() for x in re.findall(r'<script src="(/[^"]+)"',html));html=re.sub(r'<link[^>]+>|<script[^>]*>.*?</script>','',html,flags=re.S).replace('</head>','<style>'+(web/'case.css').read_text()+'</style></head>');raw=json.dumps({'version':1,'parents':['P01','P04'],'seeds':[f'{i:032x}' for i in range(2)],'events':[]});prefix='''window.backing={'genesis.journey.r26.v1':LEGACY};Object.defineProperty(window,'localStorage',{value:{getItem:k=>backing[k]??null,setItem:(k,v)=>backing[k]=String(v),removeItem:k=>delete backing[k]}});window.holdExam=false;window.examStarted=false;window.fetch=async(path,o={})=>{let r=await test_http(path,{method:o.method||'GET',headers:o.headers||{},body:o.body||null});if(holdExam&&path==='/api/clinical/v1/exam'){window.examStarted=true;await new Promise(resolve=>window.releaseExam=resolve);}return new Response(Uint8Array.from(atob(r.body),c=>c.charCodeAt(0)),{status:r.status});};'''.replace('LEGACY',json.dumps(raw));await pg.set_content(html.replace('</body>','<script>'+prefix+'\n'+scripts+'</script></body>'))
        await pg.wait_for_selector('#open-quick');await pg.locator('#open-quick').click();await pg.wait_for_selector('button[id^=hem-]');await pg.evaluate('window.holdExam=true');await pg.locator('button[id^=hem-]').first.click();await pg.wait_for_function('window.examStarted');await pg.evaluate('''()=>{for(const k of Object.keys(backing))delete backing[k];}''');await pg.evaluate('window.releaseExam()');await pg.wait_for_selector('#reload-session');assert await pg.evaluate('Object.keys(backing).length===0');r['checks'].append('late exam rejected after reset without relying on storage event');await pg.screenshot(path=str(out/'m7-guard.png'))
        await pg.goto('about:blank');await pg.set_content(html.replace('</body>','<script>'+prefix+'\n'+scripts+'</script></body>'));await pg.wait_for_selector('#open-quick');await pg.evaluate('''()=>{backing['genesis.clinical.m3']='other-tab';dispatchEvent(new StorageEvent('storage',{key:'genesis.clinical.m3',newValue:'other-tab'}));}''');await pg.wait_for_selector('#reload-session');assert await pg.evaluate("backing['genesis.clinical.m3']==='other-tab'&& !backing['genesis.clinical.v2']");r['checks'].append('external clinical history preserved and stale tab suspended');assert not r['errors'];r['status']='pass';await browser.close()
try:asyncio.run(main())
except Exception as e:r['failure']=repr(e);r['trace']=traceback.format_exc()
finally:s.shutdown();s.server_close();(out/'m7-guard-browser.json').write_text(json.dumps(r,indent=2,ensure_ascii=False));print(json.dumps(r,ensure_ascii=False))
raise SystemExit(0 if r['status']=='pass' else 1)
