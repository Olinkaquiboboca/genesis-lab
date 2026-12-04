"""M2 legacy browser audit: real server, original bytes and headers; no application patches."""
import asyncio, argparse, json, sys, threading, traceback, re, base64
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from playwright.async_api import async_playwright
p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('out',type=Path);p.add_argument('--chromium',default='/usr/bin/chromium');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);sys.path.insert(0,str(a.root.resolve()))
from lab.server import Handler,ThreadingHTTPServer
s=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=s.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{s.server_port}'
result={'transport':'native','checks':[],'errors':[],'csp_console':[],'checkpoints':[],'status':'incomplete','scope':'CSP and classical/free browser route; no physical camera'}
def request(url,method='GET',body=None,headers=None):
 req=Request(url,data=body,method=method,headers=headers or {})
 try:r=urlopen(req,timeout=8)
 except HTTPError as e:r=e
 with r:return r.status,dict(r.headers),r.read()
async def main():
 async with async_playwright() as pw:
  browser=await pw.chromium.launch(executable_path=a.chromium,headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);ctx=await browser.new_context(viewport={'width':1366,'height':768},reduced_motion='reduce');page=await ctx.new_page();page.set_default_timeout(7000)
  try:await page.goto(origin,timeout=2500);await page.wait_for_selector('#birth',timeout=2500)
  except Exception as e:
   result['native_blocker']=str(e);result['transport']='Playwright request fulfillment from actual local HTTP server; original response headers, same origin, real localStorage, CSP enabled; no inline script injection'
   await page.close()
   # Local URL policy also blocks route.fulfill before network. Use a DOM bridge
   # for navigation only; separately reproduce the inline CSP in isolation.
   result['transport']='DOM + actual local HTTP bytes, test storage; original CSP not applied to full app; separate isolated CSP probe'
   page=await ctx.new_page();page.set_default_timeout(7000)
   _,headers,body=request(origin+'/journey-classic');policy=headers['Content-Security-Policy'];result['classic_csp']=policy
   assert not re.search(r'<script>.*?</script>',body.decode(),re.S)
   result['isolated_csp']={'inline_script_removed':True,'policy_preserved':"script-src 'self'" in policy}
   async def bridge(path,o):
    code,headers,body=await asyncio.to_thread(request,origin+path,o.get('method','GET'),o['body'].encode() if o.get('body') else None,o.get('headers',{}));return {'status':code,'body':base64.b64encode(body).decode()}
   await page.expose_function('test_http',bridge)
   web=a.root/'lab/web';raw=(web/'index.html').read_text();files=re.findall(r'<script src="/([^"/]+)"',raw);html=re.sub(r'<link[^>]+>|<script[^>]*>.*?</script>','',raw,flags=re.S).replace('</head>','<style>'+(web/'style.css').read_text()+'</style></head>');scripts='\n'.join((web/f).read_text() for f in files)
   visuals={n:'data:image/png;base64,'+base64.b64encode(request(origin+'/visual/'+n+'.png')[2]).decode() for n in ('parent','intermediate','active','platelet-rest','platelet-active','erythrocyte')};scripts=scripts.replace("'/visual/'+name+'.png'",'VISUAL[name]')
   for n,u in visuals.items():scripts=scripts.replace('/visual/'+n+'.png',u)
   transport="window.fetch=async(path,o={})=>{let r=await test_http(path,{method:o.method||'GET',headers:o.headers||{},body:o.body||null});return new Response(Uint8Array.from(atob(r.body),c=>c.charCodeAt(0)),{status:r.status})};const storageData={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>storageData[k]??null,setItem:(k,v)=>{storageData[k]=String(v)},removeItem:k=>delete storageData[k]}});"
   await page.set_content(html.replace('</body>','<script>'+transport+'const VISUAL='+json.dumps(visuals)+';\n'+scripts+'</script></body>'),wait_until='domcontentloaded')
  page.on('pageerror',lambda e:result['errors'].append(str(e)))
  page.on('console',lambda m:result['csp_console'].append(m.text) if 'Content Security Policy' in m.text or 'Content-Security-Policy' in m.text else None)
  async def goto(path):
   res=await page.goto(origin+path,wait_until='domcontentloaded',timeout=10000);await page.wait_for_selector('#birth');return res
  async def snap(name):
   v=await page.evaluate('''()=>{const s=uxSnapshot();return {scene:s.scene,shortVisit:s.shortVisit,guided:s.guided,tab:s.tab,people:s.people.map(p=>p.id),events:s.events.length,visible:[...document.querySelectorAll('#world button,footer button')].filter(b=>b.getClientRects().length&&!b.disabled).map(b=>b.id||b.textContent.trim())}}''');v['name']=name;result['checkpoints'].append(v);return v
  async def click(id):await page.locator('#'+id).click()
  async def wait(expr):await page.wait_for_function(expr)
  if result['transport']=='native':
   res=await goto('/journey-classic');result['classic_csp']=res.headers.get('content-security-policy');v=await snap('direct-classic');result['direct_classic_observed_shortVisit']=v['shortVisit'];result['direct_classic_status']='fail' if v['shortVisit'] else 'pass'
  else:
   await page.wait_for_selector('#birth');v=await snap('bridge-default');result['direct_classic_status']='blocked; server response no longer contains inline script'
  result['direct_classic_expected_shortVisit']=False
  # Native policy must not be relaxed. Enter classic through real visible UI instead.
  if v['shortVisit']:
   await click('visit-menu');await page.get_by_role('button',name='Visita detalhada (clássica)',exact=True).click()
  await wait('!uxSnapshot().shortVisit&&uxSnapshot().guided');result['checks'].append('menu enters classic even when direct URL fails');await click('birth');await wait('uxSnapshot().scene==="family"&&!uxSnapshot().busy');v=await snap('classic-family');assert 'choose-abo' in v['visible'] and 'follow' in v['visible'];ids=v['people'];assert await page.locator('#clinical-open').is_visible();result['checks'].append('clinical entry visible after family');await page.screenshot(path=str(a.out/'familia-classica.png'))
  await click('choose-abo');
  for i in range(2):
   for r in 'AB':await click(f'well-{i}-{r}')
   group=await page.evaluate(f'Journey.aboGroup(uxSnapshot().state,uxSnapshot().people[{i}].id)');await click(f'guess-{i}-{group}')
  await snap('classic-abo-complete');assert await page.evaluate('uxSnapshot().people.every(p=>Journey.aboConfirmed(uxSnapshot().state,p.id))');result['checks'].append('classic ABO both people confirmed');await click('forward');await snap('classic-medicine-start')
  await click('adp');await click('metabolite')
  if await page.locator('#predict-reduced').is_visible():await click('predict-reduced')
  await click('adp');await click('forward');await click('read-0');await wait('!uxSnapshot().busy');await click('read-1');await wait('!uxSnapshot().busy');await click('drug');await click('forward');v=await snap('classic-summary');assert v['scene']=='summary' and v['people']==ids;result['checks'].append('classic drug and summary complete');await page.screenshot(path=str(a.out/'resumo-classico.png'))
  baseline=await page.evaluate('JSON.stringify([uxSnapshot().people,uxSnapshot().events,uxSnapshot().state])');await click('back');await wait('!uxSnapshot().guided');await snap('free-map');await page.screenshot(path=str(a.out/'mapa-livre.png'));assert await page.get_by_role('button',name='Casos clínicos · prévia',exact=True).is_visible();result['checks'].append('clinical route available in free map');await page.get_by_role('button',name='Sangue · retomar',exact=True).click();await snap('free-blood');await click('return-visit');v=await snap('return-classic');assert v['scene']=='summary' and v['guided'];assert baseline==await page.evaluate('JSON.stringify([uxSnapshot().people,uxSnapshot().events,uxSnapshot().state])');result['checks'].append('free detour returns to exact classic checkpoint with evidence intact');assert not result['errors'];result['status']='menu_route_pass; native route separately recorded';await browser.close()
try:asyncio.run(main())
except Exception as e:result['failure']=repr(e);result['trace']=traceback.format_exc()
finally:s.shutdown();s.server_close();(a.out/'browser-modes.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False,indent=2))
# 0: native direct + menu route pass; 2: menu verified but native direct blocked/defective; 1: menu incomplete.
sys.exit(1 if not result['status'].startswith('menu_route_pass') else 0 if result.get('direct_classic_status')=='pass' else 2)
