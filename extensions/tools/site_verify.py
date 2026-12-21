"""Disposable Chrome process for checking generated pages. No browser profile reuse."""
import json
from pathlib import Path
import sys
import time


def exercise(frame,checks):
    def read(key):
        element=frame.locator('#'+key)
        if not element.is_visible():return None
        return element.evaluate("el => el.matches('input,textarea') ? el.value : el.innerText",timeout=800)

    before={}
    for step in checks:
        action,key=step[:2]
        target=frame.locator('#'+key)
        if action=='fill':
            target.fill(step[2],timeout=1200)
        elif action=='click':
            before={s[1]:read(s[1]) for s in checks if s[0]=='expect'}
            target.click(timeout=1200)
        else:
            if not before:
                if step[2] not in (read(key) or ''):return 'Unexpected initial value in '+key
                continue
            end=time.monotonic()+1.5
            while True:
                value=read(key)
                if value and value!=before[key] and step[2] in value:break
                if time.monotonic()>=end:return 'Expected changed output in '+key+' containing '+step[2]
                frame.page.wait_for_timeout(80)


def verify(folder):
    from playwright.sync_api import sync_playwright, Error
    from PIL import Image
    issues=[]
    sizes=[]
    path=folder/'checks.json'
    checks=json.loads(path.read_text(encoding='utf8')) if path.exists() else []
    url=(folder/'dist/index.html').as_uri()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',headless=True,
            args=['--disable-background-networking','--disable-sync'])
        try:
            context=browser.new_context(offline=True,service_workers='block',accept_downloads=False)
            context.route('**/*',lambda r:r.continue_() if r.request.url==url else r.abort())
            for width,height in ((1366,850),(390,844)):
                page=context.new_page()
                page.set_viewport_size({'width':width,'height':height})
                page.set_default_timeout(5000)
                page.on('pageerror',lambda e:issues.append('JavaScript: '+str(e)[:200]))
                page.on('dialog',lambda d:(issues.append('Unexpected dialog'),d.dismiss()))
                page.goto(url,wait_until='load')
                page.wait_for_timeout(250)
                frame=page.frame(name='site')
                if not frame:raise ValueError('Preview frame missing')
                state=frame.evaluate("""() => ({
                  width: innerWidth,
                  text: document.body.innerText.trim().length,
                  overflow: document.documentElement.scrollWidth-innerWidth,
                  missing: Array.from(document.images).filter(i=>!i.naturalWidth).length,
                  heading: !!document.querySelector('h1'),
                  links: Array.from(document.querySelectorAll('a[href^="#"]'))
                    .filter(a=>a.hash && !document.getElementById(a.hash.slice(1))).length
                })""")
                if state['width']!=width:raise ValueError('Incorrect viewport')
                if not state['text'] or not state['heading']:issues.append('Missing visible text or h1')
                if state['overflow']>2:issues.append(f'{width}px layout overflows by {state["overflow"]}px')
                if state['missing']:issues.append('An image did not load')
                if state['links']:issues.append('Broken section links')
                if checks:
                    try:
                        issue=exercise(frame,checks)
                        if issue:issues.append(f'{width}px interaction: '+issue)
                        if frame.evaluate('document.documentElement.scrollWidth-innerWidth')>2:
                            issues.append(f'{width}px layout overflows after interaction')
                    except Error as exc:
                        issues.append(f'{width}px interaction failed: '+str(exc)[:180])
                file=folder/f'check-{width}.png'
                page.screenshot(path=str(file),animations='disabled')
                with Image.open(file) as image:
                    if image.size!=(width,height):raise ValueError('Incorrect screenshot dimensions')
                    if all(lo==hi for lo,hi in image.convert('RGB').getextrema()):
                        issues.append('Blank screenshot')
                sizes.append(width)
                page.close()
        finally:browser.close()
    return {'sizes':sizes,'issues':issues[:5]}


if __name__=='__main__':
    print(json.dumps(verify(Path.cwd())))
