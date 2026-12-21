"""Verified Windows operations for the existing companion step executor."""
import json
import os
from pathlib import Path
import re
import subprocess
import time
from uuid import uuid4
from urllib.parse import quote_plus

from bridge import rust_engine
from bridge.runtime import ROOT

class Blocked(RuntimeError):
    pass


def parse(text):
    text=re.sub(r'(?i)^(?:hey[ ,]+)?jarvis[ ,.!]+','',text.strip()).rstrip('.?!')
    text=re.sub(r'(?i)^(?:(?:can|could|would|will) you )?(?:please )?','',text)
    if re.fullmatch(r'(?i)(?:roll ?back|restore|undo) (?:my |the )?(?:previous |last )?project(?: version| change)?',text):
        return [('project','rollback')]
    if re.match(r'(?i)^(?:(?:open|start|launch) (?:vs ?code|visual studio code)[, ]+(?:and |then )+)?(?:create|build|make|generate|write)\b.{0,100}\breact(?:\.js)? (?:web )?(?:app|application|website)\b',text):
        return [('html','React preview')]
    repo=re.match(r'(?i)^(?:(?:open|start|launch) (?:vs ?code|visual studio code)[, ]+(?:and |then )+)?(analy[sz]e|index|inspect|debug|repair|fix|update|implement|build|test|run tests? (?:on|in))\b.{0,180}?\b(?:repository|repo|project)\b',text)
    if repo and not re.search(r'(?i)\b(?:web ?site|web ?app|landing page)\b',text):
        verb=repo[1].lower()
        if verb in ('analyze','analyse','index','inspect'):return [('project','analyze')]
        return [('project','repair' if verb in ('debug','repair','fix','update','implement') else 'test')]
    spoken=re.fullmatch(r'(?i)call (.{1,60}?) and say ["“]([^"”\r\n]{1,200})["”]',text)
    if spoken:
        who=parse('call '+spoken[1])
        if not who or who[0][0]!='dial':raise ValueError('Use a unique contact or complete number.')
        return [('voice_call',(who[0][1],spoken[2]))]
    dial=re.fullmatch(r'(?i)(?:call|dial|make a call to) (?:the number )?([+0-9 ()-]{3,32})',text)
    if dial:
        number=re.sub(r'[ ()-]','',dial[1])
        return [('dial',number)]
    contact=re.fullmatch(r"(?i)(?:call|dial|make a call to) (?:my contact )?([^\W\d_][\w .'-]{0,60})",text)
    if contact and not re.search(r'(?i)\b(?:and|then|using|via|on|with)\b',contact[1]):
        return [('dial','@'+contact[1].strip())]
    level=re.fullmatch(r'(?i)(?:(?:set|adjust|change|turn|lower|raise) )?(?:(?:my|the|system|windows|master) ){0,2}(?:volume|volue)(?: level)?(?: to| at)? (\d{1,3})\s*(?:%|percent)?',text)
    if level:return [('volume',level[1])]
    if re.fullmatch(r'(?i)(?:open|go to|show) (?:the )?(?:windows )?(?:settings?|setting page)',text):
        return [('settings','Windows Settings')]
    if re.fullmatch(r'(?i)(?:change|set|update) (?:the |my )?(?:desktop )?(?:wall ?paper|background)(?: to (?:the )?(?:astra|interstellar|galaxy|supplied)(?: (?:image|wallpaper))?)?',text):
        return [('wallpaper','Astra Interstellar')]
    if re.fullmatch(r'(?i)(?:roll ?back|undo|restore) (?:my |the )?(?:last |previous )?(?:website|site|web ?app(?:lication)?)(?: change| version)?',text):
        return [('html','Restore website')]
    if re.match(r'(?i)^(?:(?:open|launch|start) (?:vs ?code|visual studio code|vs)[, ]+(?:(?:and |then ){1,2})?)?(?:create|make|generate|genate|build|redesign|update|fix|edit|write|improve)\b.{0,100}?\b(?:web ?site|landing page|web ?page|web ?app(?:lication)?|html (?:file|page|website))\b',text):
        return [('html','HTML preview')]
    # Whisper sometimes joins "open Notepad" into one token after the wake word.
    if re.fullmatch(r'(?i)opennotepad|(?:open|start|launch) (?:the )?note ?pade?',text):
        return [('app','Notepad')]
    google=re.fullmatch(r'(?i)(?:open (?:google|chrome)(?: in chrome)?[, ]+(?:and |then )?(?:search|look up|google)(?: for)?|search (?:google|chrome)(?: for)?|search for (?:the )?error) (.{2,300})',text)
    if google:return [('chrome',('google',google[1],''))]
    if re.fullmatch(r'(?i)(?:open|visit|go to) (?:google|(?:google|youtube) in (?:google )?chrome)',text):
        return [('chrome',('youtube' if 'youtube' in text.lower() else 'google','',''))]
    # Keep the profile separate from the public search string.
    media=re.fullmatch(r"(?i)(?:(?:open|launch|go to) (?:youtube|you tube)(?: in (?:google )?chrome)?[, ]+(?:and |then )?)?(?:(?:identify|use|select|choose|with|on) (?:the |my )?([\w-]{1,32})(?:'s)? (?:chrome )?profile[, ]+(?:and |then )?)?play (.{1,150}?)(?: on youtube)?(?: in chrome)?(?:[, ]+(?:and |then )?((?:set|adjust|change|lower|raise) (?:the )?(?:volume|volue).+))?",text)
    if media:
        song=re.sub(r'(?i)^(?:the )?song ','',media[2])
        song=re.sub(r'(?i) (?:song|music video)$','',song)
        if re.search(r'(?i)\b(?:volume|volue|profile|then|open|click)\b',song):return
        steps=[('chrome',('youtube',song,media[1] or ''))]
        if media[3]:
            volume=parse(media[3])
            if not volume or volume[0][0]!='volume':return
            steps=volume+steps  # set the requested level before sound starts
        return steps


def contact_number(label,book=None):
    """Resolve only exact names. Never infer or send a phone number to a model."""
    path=book or ROOT/'data/contacts.json'
    try:
        if path.is_symlink() or path.stat().st_size>131072:raise ValueError()
        records=json.loads(path.read_text(encoding='utf-8-sig'),object_pairs_hook=list)
        matches=[value for name,value in records if name.strip().casefold()==label.strip().casefold()]
    except (OSError,ValueError,TypeError,AttributeError):
        raise Blocked('Add the contact name and number to data/contacts.json or dial a complete number.') from None
    if len(matches)!=1 or not isinstance(matches[0],str):raise Blocked('No unique local contact matched.')
    number=re.sub(r'[ ()-]','',matches[0])
    if not re.fullmatch(r'\+?[0-9]{7,15}',number):raise Blocked('Invalid contact phone number.')
    return number


def chrome_profile(name):
    state=Path(os.environ['LOCALAPPDATA'])/'Google/Chrome/User Data/Local State'
    profiles=json.loads(state.read_text(encoding='utf-8'))['profile']['info_cache']
    matches=[key for key,row in profiles.items() if re.fullmatch(r'Default|Profile \d+',key)
             and re.match(re.escape(name)+r'\b',row.get('name',''),re.I)]
    if len(matches)!=1:raise Blocked('No unique Chrome profile matched that display name.')
    return matches[0]


def windows(exe):
    import psutil,win32gui,win32process
    result={}
    def visit(hwnd,_):
        if not win32gui.IsWindowVisible(hwnd):return
        try:
            pid=win32process.GetWindowThreadProcessId(hwnd)[1]
            if psutil.Process(pid).name().lower()==exe:
                result[(hwnd,pid)]=win32gui.GetWindowText(hwnd)
        except (psutil.Error,win32gui.error):pass
    win32gui.EnumWindows(visit,None)
    return result


def wait_for(probe,check,reason,seconds=12):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        check()
        value=probe()
        if value:return value
        time.sleep(.25)
    raise Blocked(reason)


def chrome_binary():
    paths=[Path(os.environ.get(k,''))/'Google/Chrome/Application/chrome.exe'
           for k in ('PROGRAMFILES','PROGRAMFILES(X86)','LOCALAPPDATA') if os.environ.get(k)]
    binary=next((p for p in paths if p.is_file()),None)
    if not binary:raise Blocked('Google Chrome is unavailable.')
    return binary


def readiness(kind,arg):
    from importlib.util import find_spec
    if kind in ('web','chrome','html') or kind=='draft' and arg[0]=='chrome':chrome_binary()
    if kind in ('volume','wallpaper','freefall') and not rust_engine.available():
        raise Blocked('Build the Windows Freefall helper before running this task.')
    if kind in ('web','draft','html') and find_spec('playwright') is None:
        raise Blocked('Playwright is unavailable.')
    if kind in ('input','select','invoke','navigate') and find_spec('pywinauto') is None:
        raise Blocked('Windows UI Automation adapter unavailable.')
    if kind in ('click','scroll','press') and find_spec('pyautogui') is None:
        raise Blocked('Pointer and shortcut adapter unavailable.')


def chrome(url,marker,profile,check):
    binary=chrome_binary()
    argv=[str(binary),'--new-window']
    if profile:argv.append('--profile-directory='+chrome_profile(profile))
    existing=windows('chrome.exe')
    check()
    subprocess.Popen([*argv,url],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    def opened():
        found=[ref for ref,title in windows('chrome.exe').items() if ref not in existing
               and marker.casefold() in title.casefold()]
        if len(found)==1:return found[0]
    return wait_for(opened,check,'Chrome opened but the requested page could not be verified.',18)


def youtube(ref,query,check,overlay):
    from pywinauto import Desktop
    import win32process
    root=Desktop(backend='uia').window(handle=ref[0]).wrapper_object()
    def controls(kind):
        check()
        if win32process.GetWindowThreadProcessId(ref[0])[1]!=ref[1]:
            raise Blocked('Chrome window changed.')
        return root.descendants(control_type=kind)
    def norm(s):return ' '.join(re.findall(r'\w+',s.casefold()))
    def links():
        return [c for c in controls('Hyperlink') if norm(query) in norm(c.element_info.name)
                and c.is_visible() and c.rectangle().width()>20]
    results=wait_for(links,check,'No matching playable YouTube result was visible. Check sign-in or consent in Chrome.',15)
    link=results[0]
    box=link.rectangle()
    overlay.show('Play result',[box.left,box.top,box.right,box.bottom])
    check()
    link.invoke()
    def playing():
        title=windows('chrome.exe').get(ref,'')
        if norm(query) not in norm(title) or 'youtube' not in title.lower():return
        buttons=controls('Button')
        if any(re.match(r'(?i)^pause(?:\s|\(|$)',c.element_info.name) for c in buttons):
            return title.split(' - YouTube')[0][:120]
        play=[c for c in buttons if c.element_info.name.lower()=='play (k)']
        if len(play)==1 and not attempted:
            attempted.append(True)
            check()
            play[0].invoke()
    attempted=[]
    title=wait_for(playing,check,'Opened a result but YouTube playback was not confirmed.',20)
    return 'Playing '+title+'.'


def run(kind,arg,check,overlay,data,editor):
    check()
    if kind=='volume':
        if int(arg)>100:raise Blocked('Volume must be between 0 and 100.')
        level=rust_engine.volume(int(arg))
        if level.after!=int(arg):raise Blocked('Windows reported a different volume.')
        return f'Windows volume is {level.after}%.'+(' Output is muted.' if level.muted else '')
    if kind=='settings':
        os.startfile('ms-settings:')
        data['target_ref']=wait_for(lambda:next((r for r,t in windows('systemsettings.exe').items() if t),None),
                                    check,'Could not verify Windows Settings.')
        return 'Opened Windows Settings.'
    if kind=='wallpaper':
        image=ROOT/'frontend/src/Astra-Interstellar-Universe-4K.png'
        previous=rust_engine.wallpaper().after
        if previous and Path(previous)!=image:
            with (ROOT/'data'/f'wallpaper-before-{uuid4().hex}.txt').open('x',encoding='utf-8') as f:
                f.write(previous)
        check()
        changed=rust_engine.wallpaper(image)
        if Path(changed.after)!=image:raise Blocked('Windows did not confirm the requested wallpaper.')
        return 'Applied and verified the Astra Interstellar wallpaper.'
    site,query,profile=arg
    url='https://www.'+site+'.com/'
    if query:url+=('results?search_query=' if site=='youtube' else 'search?q=')+quote_plus(query)
    ref=chrome(url,query if query else site,profile,check)
    data['target_ref']=ref
    if site=='youtube' and query:
        return (f'Using the {profile} Chrome profile. ' if profile else '')+youtube(ref,query,check,overlay)
    return 'Opened '+site.title()+' in Chrome.' if not query else 'Verified Google search results for '+query+'.'
