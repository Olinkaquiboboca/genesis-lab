"""Focused live-render regression: motion, tracking, marker and frame-cost telemetry."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    pg=browser.new_page(viewport={'width':1100,'height':550}); errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
    ids=['status','kind','detail','pause','quality','wall','membrane','perf','marker','rbc','wbc','platelet']
    pg.set_content('<div id="host" style="position:relative"><canvas style="width:1050px;height:400px"></canvas><div class="spatial-fallback" hidden></div>'+''.join(f'<button id="spatial-{i}">{i}</button>' for i in ids)+'</div>')
    pg.add_script_tag(content=(ROOT/'lab/web/spatial-lab.js').read_text());pg.evaluate("window.session=SpatialLab.mount(document.querySelector('#host'),{reduced:true,fallback:()=>'<svg/>'})")
    pg.wait_for_function('session.snapshot().draws>0'); s=pg.evaluate('session.snapshot()');assert s['renderer'] in ['cpu','webgl'];
    target=pg.evaluate('''()=>{let s=session.snapshot(),b=document.querySelector('canvas').getBoundingClientRect(),vp=SpatialLab.camera(s.cam,b.width/b.height).vp,objs=SpatialLab.microObjects(s.clock,s.kind,SpatialLab.particles(),s.tracked);return s.targets.find(t=>t.id>0&&Math.abs(t.x)<.8&&Math.abs(t.y)<.8&&SpatialLab.pick(vp,objs,t.x,t.y,b.width/b.height)?.id===t.id)}''');assert target
    b=pg.locator('canvas').bounding_box();pg.mouse.click(b['x']+(target['x']+1)/2*b['width'],b['y']+(1-target['y'])/2*b['height']);pg.wait_for_function(f'session.snapshot().tracked==={target["id"]}&&!document.querySelector("#spatial-marker").hidden');
    before=pg.evaluate('session.snapshot()');pg.locator('#spatial-pause').click();pg.wait_for_function(f'session.snapshot().clock>{before["clock"]+.4}',timeout=15000);after=pg.evaluate('session.snapshot()');assert after['tracked']==before['tracked'];assert after['cam']['target']!=before['cam']['target'];assert after['draws']>before['draws'];assert after['renderMs']>0;assert not errors,errors
    pg.locator('#spatial-pause').click();pg.wait_for_timeout(100);frozen=pg.evaluate('session.snapshot().clock');pg.wait_for_timeout(200);assert pg.evaluate('session.snapshot().clock')==frozen
    pg.evaluate('session.dispose()');browser.close()
    result={'status':'pass','renderer':after['renderer'],'tracked_id':after['tracked'],'clock_advanced':after['clock']-before['clock'],'target_moved':True,'draws_advanced':after['draws']-before['draws'],'mean_js_draw_ms':round(after['renderMs'],2),'pause_freezes_clock':True,'errors':errors}
    print(json.dumps(result,ensure_ascii=False))
