"""Bounded, consent-driven Windows accessibility and window management."""
from collections import deque
import json
import re
import subprocess
import sys
import time
from types import SimpleNamespace
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from bridge.runtime import ROOT, component


def requested_application(prompt):
    match=re.fullmatch(r'(?i)\s*(?:(?:hey )?jarvis[ ,]+)?(?:(?:can|could|would) you )?(?:please )?'
                       r'(?:open|launch|start|run)(?: up)?\s+(?:the )?(.{1,80}?)(?: for me)?(?:,? please)?[.?!]*\s*',prompt)
    return match.group(1).strip(' "\'') if match else None


def installed_application(name,apps):
    """Only resolve names from Windows' installed app list, never paths or arguments."""
    key=' '.join(name.casefold().split())
    if not key or re.search(r'[/\\:\r\n]|(?:^|\s)--?',name):return None
    aliases={'vs code':'visual studio code','vscode':'visual studio code','vs-code':'visual studio code',
             'v s code':'visual studio code','explorer':'file explorer','calc':'calculator',
             'chrome':'google chrome','edge':'microsoft edge','cmd':'command prompt'}
    key=aliases.get(key,key)
    if re.search(r'\b(uninstall|uninstaller|remove|reset|shutdown|restart|repair)\b',key):return None
    exact=[a for a in apps if a['name'].casefold()==key]
    if len(exact)==1:return exact[0]
    if exact or len(key)<3:return None
    # A short name must be an unambiguous suffix, e.g. Word in Microsoft Word.
    matches=[a for a in apps if a['name'].casefold().endswith(' '+key)
             and not re.search(r'(?i)\b(uninstall|uninstaller|remove|reset|shutdown|restart|repair)\b',a['name'])]
    return matches[0] if len(matches)==1 else None


def redact(text):
    text=re.sub(r'(?i)\b(authorization|bearer|api[-_ ]?key|password|secret|token|cookie)\b\s*[:= ]+[^\n]*',r'\1 [hidden]',str(text))
    return re.sub(r'\b[\w-]{32,}\b|[\w.+-]+@[\w.-]+\.\w+|(?<=\?)\S+', '[hidden]', text)


def distinct(items):
    """OmniParser overlap rule adapted to UIA bounds. Prefer the more specific region."""
    chosen={}
    for key,item in sorted(items.items(),key=lambda pair:pair[1].area):
        x,y,r,b=item.bounds
        if any(max(0,min(r,j)-max(x,i))*max(0,min(b,l)-max(y,k))>.9*old.area
               for old in chosen.values() for i,k,j,l in [old.bounds]):continue
        chosen[key]=item
    return chosen


def controls(root,query):
    budget=component('Windows-MCP/src/windows_mcp/tree/budget.py').TreeElementBudget(60)
    queue=deque([root])
    items={}
    while queue and budget.try_consume():
        item=queue.popleft()
        try:
            info=item.element_info
            if info.element.CurrentIsPassword or not info.visible:continue
            if info.control_type not in ('Edit','Document','Pane','Window') and info.name:
                box=info.rectangle
                if box.width()>0 and box.height()>0:
                    items[budget.count]=SimpleNamespace(name=redact(info.name)[:80],kind=info.control_type,
                        bounds=(box.left,box.top,box.right,box.bottom),area=box.width()*box.height())
            if budget.remaining>len(queue):
                queue.extend(item.children()[:budget.remaining-len(queue)])
        except Exception:continue
    items=distinct(items)
    matcher=component('UFO/ufo/automator/ui_control/control_filter.py').TextControlFilter
    relevant=matcher.control_filter(items,[query.lower()])
    return [dict(name=v.name,kind=v.kind,bounds=list(v.bounds)) for v in {**relevant,**items}.values()][:12]


ROLES={'tab':'TabItem','link':'Hyperlink','checkbox':'CheckBox','radio':'RadioButton',
       'menuitem':'MenuItem','combobox':'ComboBox','row':'DataItem','cell':'DataItem'}


def foreground(query):
    import win32gui, win32process, psutil, ctypes
    targeted=isinstance(query,dict)
    native=None
    if targeted:
        hwnd=query['hwnd']
        query=query['query']
    else:
        try:
            from bridge.rust_engine import active_window,available
            if available():native=active_window()
        except (OSError,RuntimeError,ValueError):
            native=None
        hwnd=native.hwnd if native else win32gui.GetForegroundWindow()
    if not hwnd:return {}
    if native:
        pid,name,title=native.pid,native.process,native.title
        unresponsive=native.unresponsive
    else:
        pid=win32process.GetWindowThreadProcessId(hwnd)[1]
        name=psutil.Process(pid).name()
        title=win32gui.GetWindowText(hwnd)
        unresponsive=bool(ctypes.windll.user32.IsHungAppWindow(hwnd))
    from extensions.agents.companion import SENSITIVE
    if SENSITIVE.search(name+' '+title):
        return {'app':name,'protected':True}
    result={'app':name,'title':redact(title)[:140],'unresponsive':unresponsive}
    try:
        if not targeted:
            import dxcam
            result['displays']=dxcam.output_info().strip().splitlines()[:8]
    except Exception:result['displays']=[]
    if (not result['unresponsive'] and sys.platform=='win32'
            and not (targeted and query=='@selected_editor_path' and name.casefold()=='code.exe')):
        try:
            from bridge.rust_engine import available,window_controls
            if available():
                native_controls=window_controls(hwnd,pid).controls
                if not native_controls:raise ValueError('No native controls')
                items={i:SimpleNamespace(name=redact(row.name)[:80],kind=ROLES.get(row.kind,row.kind.capitalize()),
                    bounds=tuple(row.bounds),area=max(1,(row.bounds[2]-row.bounds[0])*(row.bounds[3]-row.bounds[1])))
                    for i,row in enumerate(native_controls)}
                items=distinct(items)
                matcher=component('UFO/ufo/automator/ui_control/control_filter.py').TextControlFilter
                relevant=matcher.control_filter(items,[query.lower()])
                result['controls']=[dict(name=v.name,kind=v.kind,bounds=list(v.bounds))
                    for v in {**relevant,**items}.values()][:12]
                return result
        except (OSError,RuntimeError,ValueError):
            pass
    if not result['unresponsive']:
        try:
            from pywinauto import Desktop
            root=Desktop(backend='uia').window(handle=hwnd).wrapper_object()
            if targeted and query=='@selected_editor_path' and name.casefold()=='code.exe':
                paths=set()
                for tab in root.descendants(control_type='TabItem'):
                    try:
                        if not tab.is_visible() or not tab.iface_selection_item.CurrentIsSelected:continue
                        hint=tab.element_info.element.CurrentHelpText.strip()
                        if re.fullmatch(r'[a-zA-Z]:[\\/][^<>:"|?*\r\n]+',hint):paths.add(hint)
                    except Exception:continue
                if len(paths)==1:result['editor_path']=paths.pop()
            else:result['controls']=controls(root,query)
        except Exception:result['controls_unavailable']=True
    return result


def desktop_context(query):
    # Tree providers can block in COM. Keep the deadline outside the COM process.
    proc=subprocess.run([sys.executable,'-B','-m','extensions.tools.desktop'],input=json.dumps(query),
        cwd=ROOT,text=True,capture_output=True,timeout=5,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    return json.loads(proc.stdout.splitlines()[-1])


class WindowAction(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)
    app: str=Field(pattern=r'^[\w .-]{1,90}\.exe$')
    action: Literal['focus','minimize','restore','close','center_pointer','next_tab','previous_tab']


def window_action(app,action):
    import win32gui, win32process, win32con, psutil
    matches=[]
    def inspect(hwnd,_):
        if not win32gui.IsWindowVisible(hwnd) or not win32gui.GetWindowText(hwnd):return
        try:
            pid=win32process.GetWindowThreadProcessId(hwnd)[1]
            if psutil.Process(pid).name().casefold()==app.casefold():matches.append((hwnd,pid))
        except psutil.Error:pass
    win32gui.EnumWindows(inspect,None)
    if len(matches)!=1:raise ValueError('Need exactly one matching window')
    hwnd,pid=matches[0]
    if win32process.GetWindowThreadProcessId(hwnd)[1]!=pid:raise RuntimeError('Window changed')
    if action in ('focus','minimize','restore','close'):
        try:
            from bridge.rust_engine import available,window_action as rust_window_action
            if available():
                result=rust_window_action(hwnd,pid,action).model_dump()
                result['target_ref']=(hwnd,pid)
                return result
        except RuntimeError:
            raise
    if action=='close':win32gui.PostMessage(hwnd,win32con.WM_CLOSE,0,0)
    elif action=='minimize':win32gui.ShowWindow(hwnd,win32con.SW_MINIMIZE)
    else:
        if win32gui.IsIconic(hwnd):win32gui.ShowWindow(hwnd,win32con.SW_RESTORE)
        if action!='restore':win32gui.SetForegroundWindow(hwnd)
        if action=='center_pointer':
            import pyautogui
            x,y,r,b=win32gui.GetWindowRect(hwnd)
            target=((x+r)//2,(y+b)//2)
            if not pyautogui.onScreen(*target) or win32gui.GetForegroundWindow()!=hwnd:raise ValueError('Target unavailable')
            pyautogui.moveTo(*target,duration=.2)
        if action.endswith('_tab'):
            if app.lower() not in ('chrome.exe','msedge.exe','firefox.exe'):raise ValueError('Browser required')
            from pywinauto.keyboard import send_keys
            before=win32gui.GetWindowText(hwnd)
            if win32gui.GetForegroundWindow()!=hwnd:raise RuntimeError('Browser lost focus')
            send_keys('^{TAB}' if action=='next_tab' else '^+{TAB}')
    for _ in range(15):
        if action=='close':ok=not win32gui.IsWindow(hwnd)
        elif action=='center_pointer':ok=tuple(pyautogui.position())==target
        elif action=='focus':ok=win32gui.GetForegroundWindow()==hwnd
        elif action.endswith('_tab'):ok=win32gui.GetForegroundWindow()==hwnd and before!=win32gui.GetWindowText(hwnd)
        else:ok=bool(win32gui.IsIconic(hwnd))==(action=='minimize')
        if ok:return {'app':app,'action':action,'verified':True,'target_ref':(hwnd,pid)}
        time.sleep(.1)
    raise RuntimeError('Window outcome not verified')


def same_address(expected,current):
    from urllib.parse import urlsplit
    def parts(url):
        p=urlsplit(url if '://' in url else 'https://'+url)
        if p.username is not None or p.password is not None:return None
        return p.scheme,p.hostname,p.port,p.path or '/',p.query,p.fragment
    try:return bool(current) and parts(expected) is not None and parts(expected)==parts(current.strip())
    except ValueError:return False


def destination(kind,target):
    """Read back the foreground destination inside the existing time-limited COM worker."""
    import psutil,win32gui,win32process
    from pathlib import Path
    if kind=='folder':
        import win32com.client
        shell=win32com.client.Dispatch('Shell.Application')
    else:
        from pywinauto import Desktop
        desktop=Desktop(backend='uia')
    for _ in range(10):
        hwnd=win32gui.GetForegroundWindow()
        try:
            pid=win32process.GetWindowThreadProcessId(hwnd)[1]
            app=psutil.Process(pid).name().lower()
            if kind=='folder' and app=='explorer.exe':
                ok=any(w.HWND==hwnd and Path(w.Document.Folder.Self.Path)==Path(target) for w in shell.Windows())
            elif kind=='website' and app in ('chrome.exe','msedge.exe','firefox.exe'):
                root=desktop.window(handle=hwnd).wrapper_object()
                ok=any(e.is_visible() and not e.element_info.element.CurrentIsPassword
                       and (e.element_info.automation_id in ('urlbar-input','addressEditBox')
                            or e.element_info.name.casefold() in ('address and search bar','search or enter web address','address bar'))
                       and same_address(target,e.iface_value.CurrentValue)
                       for e in root.descendants(control_type='Edit'))
            else:ok=False
            if ok and win32gui.GetForegroundWindow()==hwnd:return {'ref':[hwnd,pid]}
        except Exception:pass
        time.sleep(.18)
    return {}


def verify_destination(kind,target):
    try:
        outcome=desktop_context({'destination':kind,'target':str(target)})
        if outcome.get('ref'):return tuple(outcome['ref'])
    except (ValueError,IndexError,OSError,subprocess.SubprocessError):pass
    return None


if __name__=='__main__':
    query=json.load(sys.stdin)
    print(json.dumps(destination(query['destination'],query['target'])
                     if isinstance(query,dict) and 'destination' in query else foreground(query)))
