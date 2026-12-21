"""Visible local browser drafts, confined to pages created by JARVIS."""
from concurrent.futures import TimeoutError
import re
import threading

from extensions.security.execution import Cancelled

_BROWSER = r'(?:(?:a |the |my |your )?(?:new )?(?:web )?(?:browser|(?:google )?chrome|(?:microsoft )?edge)(?: (?:browser|window|tab))?)'
_PREFIX = r'(?:(?:hey[ ,]+)?jarvis[ ,.!]+)?(?:(?:can|could|would|will) you )?(?:please )?'
_OPEN = re.compile(_PREFIX + r'(?:open(?: up)?|launch|start|bring up|pull up) ('+_BROWSER+
    r')(?:[ ,]+(?:(?:and(?: then)?|then|to)[ ,]+)?(?:please )?(type(?: in)?|write|enter|put|paste|search(?: for)?)[: ,]+(.+))?', re.I|re.S)
_WRITE = re.compile(_PREFIX + r'(?:type|write|enter|paste) (.+?) (?:in|into|on) '+_BROWSER+r'[.!?]*', re.I|re.S)
_APPEND = re.compile(_PREFIX + r'(?:(?:type|append) (?:in (?:it|there) |in the draft )?|write (?:in (?:it|there) |in the draft ))(.+)',re.I|re.S)


def parse(text, *, followup=False):
    raw=text.strip()
    match=_OPEN.fullmatch(raw) or _OPEN.fullmatch(raw.rstrip('.?!'))
    if match:
        name=match[1].casefold()
        if match[2] and match[2].lower().startswith('search'):
            return 'search',match[3].strip()
        # Preserve normal standalone installed-app launches.
        if not match[2] and 'browser' not in name:return
        channel='msedge' if 'edge' in name else 'chrome' if 'chrome' in name else 'auto'
        value=match[3] or ''
    elif match:=_WRITE.fullmatch(raw):
        channel='msedge' if re.search(r'(?i)\bedge\b',raw[-18:]) else 'auto'
        value=match[1]
    elif followup and (match:=_APPEND.fullmatch(raw)):
        channel='append'
        value=match[1]
    else:return
    value=value.strip()
    if len(value)>1 and (value[0],value[-1]) in (('"','"'),("'","'"),('“','”')):
        value=value[1:-1]
    return 'draft',(channel,value)


_PAGE="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; form-action 'none'; base-uri 'none'">
<title>Local draft · JARVIS</title>
<style>
body{color:#edf5ff;background:radial-gradient(ellipse at top,#18284d,#050915 75%);margin:10vh auto;width:min(84%,820px);font:16px 'Segoe UI',sans-serif;min-height:80vh}
header{display:flex;align-items:center;gap:14px;color:#a8cdff;letter-spacing:3px;font-size:12px}
i{width:10px;height:10px;background:white;border-radius:50%;box-shadow:0 0 5px #fff,0 0 18px 5px #648aff}
h1{font-weight:400;margin:24px 0 18px}textarea{box-sizing:border-box;width:100%;padding:24px;min-height:42vh;border-radius:18px;background:#080e1ed9;border:1px solid #466099;color:inherit;font:20px/1.6 'Segoe UI';resize:vertical;outline-color:#9acaff}
p{color:#aabbd8;font-size:14px}
</style><header><i></i>J.A.R.V.I.S. &nbsp; / &nbsp; LOCAL</header><h1>Browser draft</h1>
<textarea aria-label="Browser draft" placeholder="Type here or tell JARVIS what to write." autofocus></textarea>
<p>This draft stays in this tab. Copy anything you want to keep before closing it or stopping JARVIS.</p></html>"""


class Drafts:
    def __init__(self):
        self.driver=None
        self.browsers={}
        self.pages={}
        self.channels={}
        self.tabs={}
        self.active_tab={}
        self.addresses={}

    def run(self,session,channel,text,check,overlay):
        return self._job(self._write,session,channel,text,check,overlay)

    def _job(self,worker,session,channel,text,check,overlay):
        from extensions.tools.registry import _BROWSER_WORKER
        abort=threading.Event()
        def guard():
            if abort.is_set():raise Cancelled()
            check()
        job=_BROWSER_WORKER.submit(worker,session,channel,text,guard,overlay)
        try:
            return job.result(timeout=24)
        except TimeoutError:
            abort.set()
            job.cancel()
            raise RuntimeError('Browser did not respond') from None

    def _browser(self,channel):
        from playwright.sync_api import sync_playwright
        if self.driver is None:self.driver=sync_playwright().start()
        browser=self.browsers.get(channel)
        if browser is None or not browser.is_connected():
            browser=self.driver.chromium.launch(channel=channel,headless=False,timeout=12000,
                args=['--disable-background-networking','--disable-sync','--no-first-run'])
            self.browsers[channel]=browser
        return browser

    def _write(self,session,channel,text,check,overlay):
        check()
        if channel=='append':
            page=self.pages.get(session)
            if page is None or page.is_closed():raise RuntimeError('Draft closed')
        else:
            browser=self._browser(channel)
            check()
            page=browser.new_page(no_viewport=True,service_workers='block')
            page.set_default_timeout(2500)
            page.set_content(_PAGE)
            self.pages[session]=page
            self.channels[session]=channel
            def closed(_):
                if self.pages.get(session) is page:
                    self.pages.pop(session,None)
                    self.channels.pop(session,None)
            page.on('close',closed)
        check()
        page.bring_to_front()
        field=page.get_by_role('textbox',name='Browser draft',exact=True)
        if page.url!='about:blank' or not field.is_visible():raise RuntimeError('Draft unavailable')
        before=field.input_value()
        if text:
            # Place the visual guide in physical pixels, without taking over the mouse.
            box=field.evaluate("""el=>{
                const r=el.getBoundingClientRect(), border=(outerWidth-innerWidth)/2;
                const x=screenX+border+r.left+26, y=screenY+outerHeight-innerHeight-border+r.top+36;
                return [x,y,x,y].map(n=>Math.round(n*devicePixelRatio))
            }""")
            overlay.show('Typing in browser',box)
            check()
            # The page must still be our offline draft. Insert literal characters,
            # never shortcut sequences or Enter in a browser address bar.
            if not field.evaluate("""(el, old) => {
                if(location.href!=='about:blank'||el.value!==old||el.tagName!=='TEXTAREA')return false;
                el.focus();el.setSelectionRange(old.length,old.length);return true
            }""",before):raise RuntimeError('Draft changed')
            check()
            # Bind the write to this specific field even if the user changes focus.
            if not field.evaluate("""(el, [old,text])=>{
                if(location.href!=='about:blank'||el.value!==old||el.tagName!=='TEXTAREA')return false;
                el.setRangeText(text,old.length,old.length,'end');
                el.dispatchEvent(new Event('input',{bubbles:true}));return true
            }""",[before,text]):raise RuntimeError('Draft changed')
        check()
        if page.url!='about:blank' or field.input_value()!=before+text:
            raise RuntimeError('Typing could not be verified')
        return 'Typed and verified the text in a local browser draft.' if text else 'Opened a local browser draft.'

    def web(self,session,op,args,check,overlay):
        return self._job(self._web,session,op,args,check,overlay)

    def _web(self,session,op,args,check,overlay):
        from extensions.agents.companion import browser_target,StepFailure,SENSITIVE
        from extensions.tools.desktop import redact
        from urllib.parse import urlsplit
        check()
        if op=='visit':
            url=args[0]
            if browser_target(url)!=url:raise StepFailure('Unsupported web address.')
            page=self._browser('chrome').new_page(no_viewport=True,service_workers='block',accept_downloads=False)
            page.set_default_timeout(4000)
            page.on('dialog',lambda dialog:dialog.dismiss())
            check()
            response=page.goto(url,wait_until='domcontentloaded',timeout=9500)
            check()
            if not response or not response.ok or urlsplit(page.url).netloc!=urlsplit(url).netloc:
                raise StepFailure('The requested origin did not load successfully.')
            pages=self.tabs.setdefault(session,[])
            pages.append(page)
            self.active_tab[session]=page
            self.addresses[page]=page.url
            def closed(_):
                if page in pages:pages.remove(page)
                self.addresses.pop(page,None)
                if self.active_tab.get(session) is page:self.active_tab.pop(session,None)
            page.on('close',closed)
            return 'Loaded '+urlsplit(url).hostname+' in a managed Chrome tab.'
        pages=self.tabs.get(session,[])
        if not pages:raise StepFailure('First open a public URL in a managed Chrome tab.')
        if op=='tab':
            idx=int(args[0])-1
            if not 0<=idx<len(pages):raise StepFailure('No such managed tab in this conversation.')
            page=pages[idx]
            check()
            page.bring_to_front()
            if page.evaluate('document.visibilityState')!='visible':raise StepFailure('Tab switch unverified.')
            self.tabs[session]=pages
            self.active_tab[session]=page
            return f'Switched to managed tab {idx+1}.'
        page=self.active_tab.get(session)
        if page not in pages or page.is_closed():raise StepFailure('Select an open managed tab.')
        url=page.url
        if url!=self.addresses.get(page) or browser_target(url)!=url or SENSITIVE.search(page.title()+' '+url):
            raise StepFailure('Protected or changed page.')
        if op=='inspect':
            names=page.locator('h1,h2,button,a,select,label').evaluate_all(
                "els=>els.filter(e=>e.getClientRects().length).slice(0,16).map(e=>(e.innerText||e.ariaLabel||'').trim().slice(0,60))")
            check()
            return 'Managed tab '+str(pages.index(page)+1)+' · '+', '.join(redact(n) for n in names if n and not SENSITIVE.search(n))
        return interact(page,op,args,check,overlay,url)

    def close(self):
        if self.driver:
            for browser in self.browsers.values():
                if browser.is_connected():browser.close()
            self.driver.stop()
            self.driver=None
            self.browsers.clear()
            self.pages.clear()
            self.channels.clear()
            self.tabs.clear()
            self.active_tab.clear()
            self.addresses.clear()


def interact(page,op,args,check,overlay,url):
    from extensions.agents.companion import StepFailure,SENSITIVE
    label,value=args
    role='combobox' if op=='select' else 'textbox'
    target=page.get_by_role(role,name=label,exact=True).or_(page.get_by_label(label,exact=True))
    target.first.wait_for(state='visible',timeout=3000)
    if target.count()!=1 or not target.is_enabled() or (op=='fill' and not target.is_editable()):
        raise StepFailure('Expected one editable field.')
    element=target.element_handle()
    info=element.evaluate("""e=>[e.tagName,e.type||'',e.name,e.autocomplete||'',e.value]""")
    tag,field,name,autocomplete,old=info
    if (SENSITIVE.search(label+' '+name) or re.search(r'(?i)password|cc-|one-time|token|secret|pin\b',autocomplete+' '+name)
            or old and op=='fill' or (op=='fill' and not (tag=='TEXTAREA' or tag=='INPUT' and field in ('text','search')))
            or (op=='select' and tag!='SELECT')):
        raise StepFailure('Only empty non-sensitive text fields and standard dropdowns are supported.')
    check()
    if page.url!=url:raise StepFailure('The page changed.')
    overlay.show('Fill field' if op=='fill' else 'Select option')
    if op=='fill':element.fill(value)
    elif op=='select':element.select_option(label=value)
    else:raise StepFailure('Unsupported browser operation.')
    check()
    actual=element.input_value() if op=='fill' else element.evaluate('e=>e.selectedOptions[0]?.label')
    if page.url!=url or actual!=value:raise StepFailure('Form change unverified. No retry sent.')
    return 'Verified '+('text entry.' if op=='fill' else 'dropdown selection.')

