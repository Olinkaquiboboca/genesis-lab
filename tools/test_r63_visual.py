"""R63: audit scale diagrams, blood views, liver and inherited ABO labels.
The diagrams are qualitative, not a clinical or anatomical validation.
"""
import asyncio
import json
import subprocess
from pathlib import Path
from xml.etree import ElementTree as ET
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = r'''const fs=require('fs'),vm=require('vm');
const c=vm.createContext({});
for(const f of ['abo-surface','scale-visual','living-lab'])vm.runInContext(fs.readFileSync('lab/web/'+f+'.js','utf8'),c);
console.log(vm.runInContext(`JSON.stringify([...['A','B','O'].flatMap(father=>['A','B','O'].map(mother=>{const enzymes=[...new Set([father,mother].filter(a=>a!=='O'))];const group=[...enzymes].sort().join('')||'O';const m={father,mother,enzymes,group,determinants:group==='O'?['H']:[...enzymes].sort(),step:6};return {id:father+mother,group,svg:ScaleVisual.svg(m)};})),{id:'marrow',svg:ScaleVisual.svg({step:5})},{id:'liver',svg:LivingLab.liverSvg()},...['A','B','AB','O'].flatMap(group=>[0,1,2,3,4,7].map(step=>({id:'scale-'+step+'-'+group,svg:ScaleVisual.svg({step,group,determinants:group==='O'?['H']:group.split(''),reactions:['A','B'].map(reagent=>({reagent,positive:group.includes(reagent)}))})}))),...LivingLab.kinds.map(kind=>({id:'flow-'+kind,svg:LivingLab.svg(kind)}))])`,c));'''

def diagrams():
    return json.loads(subprocess.check_output(['node','-e',SCRIPT],cwd=ROOT,text=True))

async def run():
    data=diagrams();checks=[]
    async with async_playwright() as p:
        browser=await p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
        page=await browser.new_page()
        for item in data:
            tree=ET.fromstring(item['svg']);labels=[x.text for x in tree.iter() if x.tag.endswith('}text') or x.tag=='text']
            assert tree.tag.endswith('svg') and len(labels)>0
            if item.get('group')=='O':
                assert 'Sem atividade ABO' in labels and 'Precursor H permanece' in labels and 'Determinante H' in labels
            elif item.get('group'):
                assert 'Grupo '+item['group'] in labels and 'Modificação do precursor H' in labels
            for w,h in [(1280,720),(1366,768),(1920,1080)]:
                await page.set_viewport_size({'width':w,'height':h})
                await page.set_content('<body style="font-family:system-ui;background:#26343d"><div style="width:55vw">'+item['svg']+'</div></body>')
                r=await page.evaluate('''()=>{const s=document.querySelector('svg'),v=s.viewBox.baseVal,b=[...s.querySelectorAll('text')].map(e=>{const r=e.getBBox();return {label:e.textContent,x:r.x,y:r.y,w:r.width,h:r.height}});return {v:[v.x,v.y,v.width,v.height],labels:b}}''')
                x,y,dw,dh=r['v']
                for i,a in enumerate(r['labels']):
                    assert a['x']>=x-1 and a['y']>=y-1 and a['x']+a['w']<=x+dw+1 and a['y']+a['h']<=y+dh+1,(item['id'],a)
                    for b in r['labels'][:i]:
                        ix=min(a['x']+a['w'],b['x']+b['w'])-max(a['x'],b['x']);iy=min(a['y']+a['h'],b['y']+b['h'])-max(a['y'],b['y'])
                        assert ix<=1 or iy<=1,(item['id'],a,b)
                checks.append({'diagram':item['id'],'viewport':[w,h],'labels':len(r['labels'])})
        await browser.close()
    return {'status':'pass','diagrams':len(data),'cases':len(checks),'checks':checks}

if __name__=='__main__':
    r=asyncio.run(run());print(json.dumps(r,ensure_ascii=False,indent=2))
