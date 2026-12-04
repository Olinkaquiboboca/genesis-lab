"""Render four symbolic membranes using the real Canvas/3D pipeline and verify interaction."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'validation/browser';OUT.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    page=browser.new_page(viewport={'width':900,'height':600});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    rows=[]
    for group in ['A','B','AB','O']:
        page.goto("about:blank")
        page.set_content('<div id="host" style="width:850px;height:530px;background:#142c35"><canvas style="width:850px;height:480px"></canvas><span class="mol-renderer"></span><div class="mol-fallback" hidden>Modelo esquemático</div><button data-mol-camera="right">Girar</button></div>')
        for f in ('spatial-lab.js','molecular-lab.js'):page.add_script_tag(content=(ROOT/'lab/web'/f).read_text())
        page.evaluate('(g)=>{window.session=MolecularLab.mount(document.querySelector("#host"),g)}',group)
        page.wait_for_function('session.snapshot().draws>0');before=page.evaluate('session.snapshot()');assert before['renderer'] in ['cpu','webgl']
        page.screenshot(path=str(OUT/f'membrane-{group}.png'))
        page.locator('[data-mol-camera="right"]').click();page.wait_for_function(f'session.snapshot().draws>{before["draws"]}');after=page.evaluate('session.snapshot()');assert after['cam']['yaw']>before['cam']['yaw']
        page.evaluate('document.querySelector("canvas").dispatchEvent(new Event("contextlost",{cancelable:true}))');assert page.evaluate('session.snapshot().renderer')=='2d';assert page.locator('[data-mol-camera="right"]').is_disabled()
        page.evaluate('session.dispose()');rows.append({'group':group,'renderer':before['renderer'],'orbit':True,'fallback':True})
    references=[]
    for blocked in [False,True]:
        page.goto('about:blank');page.set_content('<div id="host" style="width:850px;height:530px"><canvas style="width:850px;height:480px"></canvas><span class="mol-renderer"></span><div class="mol-fallback" hidden>Referência P2Y12</div><button data-mol-camera="right">Girar</button></div>')
        for f in ('spatial-lab.js','molecular-lab.js'):page.add_script_tag(content=(ROOT/'lab/web'/f).read_text())
        page.evaluate('(blocked)=>{window.session=MolecularLab.mount(document.querySelector("#host"),null,{scene:MolecularLab.plateletGeometry(blocked)})}',blocked)
        page.wait_for_function('session.snapshot().draws>0');before=page.evaluate('session.snapshot()');assert before['renderer'] in ['cpu','webgl']
        page.locator('[data-mol-camera="right"]').click();page.wait_for_function(f'session.snapshot().draws>{before["draws"]}');assert page.evaluate('session.snapshot().cam.yaw')>before['cam']['yaw']
        page.evaluate('document.querySelector("canvas").dispatchEvent(new Event("contextlost",{cancelable:true}))');assert page.evaluate('session.snapshot().renderer')=='2d';assert page.locator('.mol-fallback').is_visible();assert page.locator('[data-mol-camera="right"]').is_disabled()
        page.evaluate('session.dispose()');references.append({'inhibited':blocked,'renderer':before['renderer'],'orbit':True,'fallback':True})
    assert not errors,errors
    browser.close();print(json.dumps({'status':'pass','groups':rows,'platelet_references':references,'errors':errors},ensure_ascii=False))
