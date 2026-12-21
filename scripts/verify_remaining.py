"""Additional live probes using disposable browser profiles and synthetic data."""
import asyncio
import base64
from collections import Counter
from datetime import datetime, timezone, timedelta
import json
import os
from pathlib import Path
import tempfile
import time

from bridge.runtime import ROOT

PAGE="""<!doctype html><title>JarvisFixture</title>
<label>Color <input id="color"></label><button id="go"
onclick="document.querySelector('output').textContent=document.querySelector('input').value">Apply</button>
<output></output>"""
MEDIA_SEARCHES={'ankit_youtube_search','ankit_music_search'}


def check(condition):
    if not condition:raise AssertionError('Unexpected fixture result')


async def browsers(root,call):
    from playwright.async_api import async_playwright
    from extensions.tools.registry import _BROWSER_WORKER
    from openjarvis.tools.browser import _session
    from jarvis.tools import browser,chrome_tools

    # Use the normal public URL checks for navigation. The controls are local test data.
    await call('browser_navigate',url='https://example.com/',expect=lambda x:'Example Domain' in x)
    await asyncio.wrap_future(_BROWSER_WORKER.submit(lambda:_session.page.set_content(PAGE)))
    await call('browser_axtree',expect=lambda x:'Apply' in x)
    await call('browser_type',selector='#color',text='BLUE')
    await call('browser_click',selector='#go')
    await call('browser_extract',selector='output',expect=lambda x:'BLUE' in x)
    png=root/'test.png'
    await call('browser_screenshot',path=str(png),expect=lambda _:png.read_bytes().startswith(b'\x89PNG'))

    async def serve(reader,writer):
        try:
            await asyncio.wait_for(reader.readuntil(b'\r\n\r\n'),5)
            writer.write(b'HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nConnection: close\r\n\r\n'+PAGE.encode())
            await writer.drain()
        except (ConnectionError,asyncio.IncompleteReadError,TimeoutError):pass
        finally:writer.close()

    server=await asyncio.start_server(serve,'127.0.0.1',0)
    url=f'http://127.0.0.1:{server.sockets[0].getsockname()[1]}/'
    async with server,async_playwright() as pw:
        profile=root/'test-chrome'
        ctx=await pw.chromium.launch_persistent_context(str(profile),channel='chrome',headless=True,
            viewport={'width':420,'height':200},args=['--remote-debugging-port=0','--disable-background-networking'])
        try:
            page=ctx.pages[0]
            browser._ctx,browser._page=ctx,page
            await call('ankit_browser_open',url=url,expect=lambda x:x['title']=='JarvisFixture')
            await call('ankit_browser_tabs',expect=lambda x:any(t['url']==url for t in x['tabs']))
            snap=await call('ankit_browser_snapshot',expect=lambda x:len(x['elements'])==2)
            refs={item['tag']:item['ref'] for item in snap['elements']}
            await call('ankit_browser_type',ref=refs['input'],text='BLUE')
            await call('ankit_browser_press',key='Tab')
            await call('ankit_browser_click',ref=refs['button'])
            await call('ankit_browser_read',expect=lambda x:'BLUE' in x['text'])
            await call('ankit_browser_navigate',action='reload',expect=lambda x:x['title']=='JarvisFixture')

            # Use only the ephemeral port reported by this newly created Chrome profile.
            chrome_tools._CDP_PORT=int((profile/'DevToolsActivePort').read_text().splitlines()[0])
            await call('ankit_chrome_list_tabs',expect=lambda x:[t['url'] for t in x['tabs']]==[url])
            await call('ankit_chrome_navigate',url=url+'second',expect=lambda x:x['frame_id'])
            await page.wait_for_url(url+'second')
            await call('ankit_chrome_type',selector='#color',text='GREEN')
            await call('ankit_chrome_click',selector='#go')
            await call('ankit_chrome_get_content',expect=lambda x:'GREEN' in x['text'])
            await call('ankit_chrome_run_js',expression='document.title',expect=lambda x:x['value']=='JarvisFixture')
            await call('ankit_chrome_screenshot',expect=lambda x:base64.b64decode(x['image_base64']).startswith(b'\xff\xd8'))
            await call('ankit_chrome_click',selector='#missing',deny=True)
            await call('ankit_chrome_type',selector='#missing',text='GREEN',deny=True)
        finally:
            browser._reset()
            await ctx.close()


async def services(root,call):
    from extensions.tools.registry import _HUB as hub
    from jarvis import health
    from jarvis.tools import calendar_tools,screenshot_tools
    marker='JarvisFixture'
    check(not hub.telegram and not hub.clipboard.recent(1))
    hub.clipboard._store(marker)
    await call('ankit_clipboard_get',id=hub.clipboard.recent(1)[0]['id'],expect=lambda x:x['text']==marker)
    await call('ankit_digest_preview',expect=lambda x:marker in x['digest'])
    await call('ankit_digest_now',expect=lambda x:x['delivered_to']==['hud'] and marker in x['digest'])
    await call('ankit_desk_show',card='todo',expect=lambda x:x['shown']=='todo')
    await call('ankit_whatsapp_autoreply_set',enabled=False,expect=lambda x:not x['auto_reply']['enabled'])
    await call('ankit_whatsapp_autoreply_rule',keyword=marker,response='Test',expect=lambda x:x['total_rules']==1)
    await call('ankit_preset_apply',preset='private',expect=lambda x:x['applied']=='private')
    await call('ankit_incident_process_detail',pid=os.getpid(),expect=lambda x:x['processes'][0]['pid']==os.getpid())
    await call('ankit_incident_service_status',name='EventLog',expect=lambda x:x['state']!='UNKNOWN')
    await call('ankit_privacy_listening_ports',expect=lambda x:isinstance(x.get('listeners'),list))
    await call('ankit_privacy_startup_audit',expect=lambda x:isinstance(x.get('startup_programs'),list))
    await call('ankit_privacy_net_audit',expect=lambda x:isinstance(x.get('connections'),list))
    await call('ankit_security_processes',filter='python',expect=lambda x:isinstance(x.get('processes'),list))
    await call('ankit_security_network',expect=lambda x:isinstance(x.get('connections'),list))
    await call('ankit_privacy_dns_lookup',hostname='example.com',expect=lambda x:bool(x.get('addresses')),
               scope='Public DNS lookup; audit result remains in memory')
    await call('ankit_flight_search',origin='LHR',destination='CDG',
               date=(datetime.now()+timedelta(days=10)).date().isoformat(),expect=lambda x:'LHR' in x['google_flights'])
    if not any(c.configured() for c in health.CONNECTORS):
        await call('ankit_health_sync',expect=lambda x:x['synced']==[],scope='No wearable accounts')
    if not calendar_tools.status()['feeds']:
        await call('ankit_calendar_events',expect=lambda x:x['connected']==0,scope='No calendar feeds')
    # A stale index record exercises removal without removing a file.
    screenshot_tools._save_index([{'id':'fixture','path':str(root/'absent.png')}])
    await call('ankit_clip_tag',clip_id='fixture',tags=['test'],expect=lambda x:x['tags']==['test'])
    await call('ankit_clip_delete',clip_id='fixture',expect=lambda x:x['deleted']=='fixture',scope='Index record only')
    for name in ('ankit_youtube_search','ankit_music_search','web_search'):
        await call(name,query='Mozart piano sonata',max_results=1,scope='Public search only',
                   expect=lambda x:x['count']>0 if isinstance(x,dict) else 'mozart' in x.lower())


async def verify(root):
    from bridge.api import create_app  # bootstrap runtime
    from bridge.control import request
    from extensions.tools import registry
    from extensions.memory.store import Store
    from extensions.security.execution import Execution
    from jsonschema import Draft202012Validator
    live={row['name']:row for row in request('tools')}
    path=ROOT/'data/tool-live.json'
    report=json.loads(path.read_text(encoding='utf8'))
    rows=report['tools']
    check(set(rows)==set(live))
    store=Store(root/'fixtures.db')
    registry.ankit_registry()
    from jarvis import config
    check(config.DATA_DIR.resolve()==root/'ankit')
    await registry.bind_hub()
    check(registry._HUB is not None)

    async def call(name,/,*,expect=None,deny=False,scope='Isolated fixture',**args):
        start=time.monotonic()
        try:
            check(live[name]['available'])
            Draft202012Validator(live[name]['parameters']).validate(args)
            # This fixture explicitly requests a public web search with synthetic text.
            tool,=registry.make_tools([name],Execution(private=name!='web_search'),lambda _:None,store)
            result=await asyncio.to_thread(tool.execute,**args)
            if deny:
                check(not result.success)
                return
            if not result.success:raise RuntimeError(result.content[:70])
            value=json.loads(result.content) if name.startswith('ankit_') else result.content
            if expect and not expect(value):
                if name in MEDIA_SEARCHES:
                    rows[name]=dict(status='unavailable',reason='Provider returned no usable results',scope=scope,
                                    checked_utc=datetime.now(timezone.utc).isoformat())
                    return value
                check(False)
            rows[name]=dict(status='live',scope=scope,ms=round((time.monotonic()-start)*1000),
                            checked_utc=datetime.now(timezone.utc).isoformat())
            return value
        except Exception as exc:
            no_results='no results' in str(exc).lower() or 'ToolError' in str(exc)
            if name in MEDIA_SEARCHES and no_results:
                rows[name]=dict(status='unavailable',reason='Provider returned no usable results',scope=scope,
                                checked_utc=datetime.now(timezone.utc).isoformat())
            else:
                rows[name]=dict(status='failed',reason=type(exc).__name__)
            print(name,type(exc).__name__,str(exc)[:75],flush=True)
            if name.startswith(('ankit_browser_','ankit_chrome_','browser_')):raise

    try:
        await browsers(root,call)
        await services(root,call)
    finally:
        await registry.close_hub()
        from jarvis import health
        from jarvis.tools import inbox_tools,situation_tools
        for module in (health,inbox_tools,situation_tools):
            if module._conn is not None:
                module._conn.close()
                module._conn=None
        counts=Counter(r['status'] for r in rows.values())
        report['counts']=dict(counts)
        path.write_text(json.dumps(report,indent=2),encoding='utf8')
        print(counts)
    if counts['failed']:raise SystemExit(1)


if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=ROOT/'data') as tmp:
        root=Path(tmp).resolve()
        os.environ['JARVIS_DATA_DIR']=str(root/'ankit')
        asyncio.run(verify(root))
