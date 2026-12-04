"""Independent DOM/canvas test for the morph, motion preference and 2D fallback."""
import asyncio,json,sys
from pathlib import Path
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1]
async def main():
    checks=[];errors=[]
    async with async_playwright() as p:
        browser=await p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
        page=await browser.new_page(viewport={'width':1000,'height':600})
        page.on('pageerror',lambda e:errors.append(str(e)))
        modules='\n'.join((ROOT/'lab/web'/f).read_text() for f in ('spatial-lab.js','clinical-models.js','hbb-model.js'))
        async def init(reduced,fail=False):
            await page.emulate_media(reduced_motion=reduced)
            await page.set_content('<main><svg id="fallback" viewBox="0 0 100 50"><circle cx="30" cy="25" r="10"/></svg></main>')
            await page.add_script_tag(content=modules)
            if fail:await page.evaluate('HTMLCanvasElement.prototype.getContext=()=>null')
            await page.evaluate('HbbModel.enhance(document.querySelector("#fallback"))')
        await init('no-preference')
        await page.get_by_role('button',name='Mais oxigenação').click()
        await page.wait_for_function('Number(document.querySelector(".hbb-model canvas").dataset.shapeFrame)>0 && Number(document.querySelector(".hbb-model canvas").dataset.shapeFrame)<8')
        checks.append('intermediate mesh rendered')
        await page.wait_for_function('document.querySelector(".hbb-model canvas").dataset.shapeFrame==="0"')
        checks.append('oxygenated endpoint')
        await page.get_by_role('button',name='Escala celular').click()
        await page.wait_for_function('document.querySelector(".hbb-model canvas").dataset.shapeFrame==="8"')
        checks.append('reverse transition')
        await page.emulate_media(reduced_motion='reduce')
        assert await page.evaluate('''()=>{[...document.querySelectorAll('.hbb-model button')].find(b=>b.textContent==='Mais oxigenação').click();return document.querySelector('.hbb-model canvas').dataset.shapeFrame==='0'}''')
        checks.append('reduced motion snaps immediately')
        # Force canvas unavailable on a fresh document; the original SVG remains visible.
        await page.goto('about:blank');await init('reduce',True)
        assert await page.locator('#fallback').is_visible() and await page.locator('.hbb-model').count()==0
        checks.append('canvas failure preserves SVG')
        assert not errors,errors
        await browser.close()
    result={'status':'pass','checks':checks,'errors':errors,'scope':'standalone DOM + CPU canvas; no camera or scientific API'}
    (ROOT/'validation/clinical/motion-rc3.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
if __name__=='__main__':asyncio.run(main())
