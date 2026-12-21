"""Non-activating Windows companion. Only an explicit request reads window pixels."""
import base64
import io
import os
import threading
import time

from bridge.control import request


COLORS = {'idle':'#2374ff', 'wake':'#27baff', 'listening':'#00dfff',
          'thinking':'#ffa833', 'analysis':'#aa61ff', 'working':'#31e67e',
          'speaking':'#18e7bd', 'error':'#ff4162', 'offline':'#8395ab'}


def eligible(hwnd):
    import win32gui, win32process
    if not hwnd or not win32gui.IsWindowVisible(hwnd) or win32gui.IsIconic(hwnd):
        return None
    if win32gui.GetClassName(hwnd) in {'Progman','WorkerW','Shell_TrayWnd','Shell_SecondaryTrayWnd',
                                      '#32768','MultitaskingViewFrame','Windows.UI.Core.CoreWindow'}:
        return None
    pid=win32process.GetWindowThreadProcessId(hwnd)[1]
    if pid and pid!=os.getpid():
        return hwnd,pid


def grab_target(target):
    from PIL import ImageGrab
    if not target or eligible(target[0])!=target:
        raise ValueError('Window unavailable')
    from bridge.rust_engine import available,binary_path
    if available():
        import subprocess
        result=subprocess.run([str(binary_path()),'--window',str(target[0]),str(target[1])],
            capture_output=True,timeout=5,creationflags=subprocess.CREATE_NO_WINDOW)
        if eligible(target[0])!=target:raise ValueError('Window changed')
        if result.returncode==0 and 128<=len(result.stdout)<=970000 and result.stdout.startswith(b'\xff\xd8\xff'):
            return base64.b64encode(result.stdout).decode('ascii')
    with ImageGrab.grab(window=target[0]) as image:
        if eligible(target[0])!=target or image.convert('L').getextrema()[1]<5:
            raise ValueError('Window unavailable')
        image.thumbnail((1440,1080))
        for quality in (85,65,45):
            buf=io.BytesIO()
            image.save(buf,'JPEG',quality=quality)
            if buf.tell()<970000:
                return base64.b64encode(buf.getvalue()).decode('ascii')
        raise ValueError('Image too large')


class DesktopOrb:
    def __init__(self,url):
        self._origin=url.split('#')[0]
        self._window=None
        self._target=None
        self._mode='off'
        self._tone='idle'
        self._open=False

    def _local(self):
        return self._window and (self._window.get_current_url() or '').split('#')[0]==self._origin

    def orb_state(self,mode,tone):
        if self._local() and mode in ('orb','full','off') and tone in COLORS:
            self._mode,self._tone=mode,tone

    def reveal(self):
        if self._local():
            self._open=True

    def rotate_keys(self):
        if not self._local():return False
        import subprocess, win32gui, win32con
        from bridge.runtime import ROOT
        hwnd=win32gui.FindWindow(None,'JARVIS | Credential settings')
        if hwnd:
            win32gui.ShowWindow(hwnd,win32con.SW_RESTORE)
            win32gui.SetForegroundWindow(hwnd)
        else:
            subprocess.Popen([str(ROOT/'.venv/Scripts/pythonw.exe'),'-B','-m','scripts.rotate_keys'],
                             cwd=ROOT,creationflags=subprocess.CREATE_NO_WINDOW)
        return True

    def target_id(self):
        return str(self._target) if self._local() and self._target else ''

    def capture_window(self,confirm,expected):
        if not self._local() or self._tone=='offline':
            return {'error':'JARVIS is unavailable.'}
        target=self._target
        try:
            import psutil
            if not target or expected!=str(target) or eligible(target[0])!=target:
                return {'error':'Switch to the window you want to analyze and try again.'}
            name=psutil.Process(target[1]).name()
            from extensions.agents.companion import SENSITIVE,window
            if SENSITIVE.search(name+' '+window(target)[1]):
                return {'error':'Protected window. Switch to a non-sensitive window first.'}
            if confirm:
                from System.Windows.Forms import MessageBox, MessageBoxButtons, DialogResult
                if MessageBox.Show('Analyze one snapshot of '+name+' locally?', 'JARVIS',
                                   MessageBoxButtons.YesNo)!=DialogResult.Yes:
                    return {'cancelled':True}
            if request('health')['emergency_stop'] or not self._local() or self._target!=target:
                return {'error':'Window changed or analysis stopped. Please try again.'}
            return {'app':name,'image':grab_target(target)}
        except Exception:
            return {'error':'Cannot read this window. Keep it visible and try again.'}

    def _install(self,window,restore):
        import win32api, win32con, win32gui, win32process
        from System.Drawing import Color, Pen, Region, Size, SolidBrush
        from System.Drawing.Drawing2D import GraphicsPath, PathGradientBrush, SmoothingMode
        from System.Windows.Forms import Form, FormBorderStyle, FormStartPosition, Timer, Cursors, ToolTip, ContextMenuStrip
        import ctypes
        self._window=window
        orb=Form()
        orb.Text='JARVIS Orb'
        orb.FormBorderStyle=getattr(FormBorderStyle,'None')
        orb.StartPosition=FormStartPosition.Manual
        orb.ShowInTaskbar=False
        orb.ClientSize=Size(64,64)
        orb.Cursor=Cursors.Hand
        path=GraphicsPath()
        path.AddEllipse(0,0,64,64)
        orb.Region=Region(path)
        handle=orb.Handle.ToInt64()
        tip=ToolTip()
        menu=ContextMenuStrip()
        def send(path):
            try:request(path,{})
            except OSError:pass
        def issue(path):
            threading.Thread(target=send,args=(path,),daemon=True).start()
        def pause(*_):issue('desktop/pause')
        def resume(*_):issue('resume')
        def stop_all(*_):issue('emergency-stop')
        menu.Items.Add('Take over · pause tasks').Click+=pause
        menu.Items.Add('Resume').Click+=resume
        menu.Items.Add('Emergency stop').Click+=stop_all
        orb.ContextMenuStrip=menu
        guide=Form()
        guide.Text='JARVIS Guide'
        guide.FormBorderStyle=getattr(FormBorderStyle,'None')
        guide.ShowInTaskbar=False
        guide.StartPosition=FormStartPosition.Manual
        guide.BackColor=Color.Magenta
        guide.TransparencyKey=Color.Magenta
        gh=guide.Handle.ToInt64()
        win32gui.SetWindowLong(gh,-20,win32gui.GetWindowLong(gh,-20)|0x80000|0x20|0x08000000)
        status={}
        ended=threading.Event()
        def watch():
            import json
            from websockets.sync.client import connect
            from bridge.settings import load_settings
            from extensions.security.token import local_token
            while not ended.is_set():
                try:
                    with connect('ws://127.0.0.1:'+str(load_settings().port)+'/v1/session',
                            additional_headers={'Authorization':'Bearer '+local_token()},proxy=None,
                            open_timeout=3,close_timeout=1) as ws:
                        while not ended.wait(.35):
                            ws.send('{"type":"status"}')
                            status['live']=json.loads(ws.recv(timeout=3))['data']
                except Exception:
                    status.clear()
                    ended.wait(2)
        threading.Thread(target=watch,daemon=True).start()
        from System.Drawing import Brushes,SystemFonts
        def draw_guide(_,event):
            g=event.Graphics
            pen=Pen(Color.DeepSkyBlue,3.0)
            try:
                g.DrawRectangle(pen,3,36,guide.Width-7,guide.Height-40)
                g.FillRectangle(Brushes.MidnightBlue,0,0,guide.Width,31)
                g.DrawString('↓ '+status.get('label',''),SystemFonts.MessageBoxFont,Brushes.White,5.0,6.0)
            finally:pen.Dispose()
        guide.Paint+=draw_guide
        panel=Form()
        panel.Text='JARVIS Progress'
        panel.FormBorderStyle=getattr(FormBorderStyle,'None')
        panel.ShowInTaskbar=False
        panel.StartPosition=FormStartPosition.Manual
        panel.Cursor=Cursors.Hand
        panel.BackColor=Color.FromArgb(6,22,42)
        panel.ClientSize=Size(252,62)
        ph=panel.Handle.ToInt64()
        def draw_progress(_,event):
            g=event.Graphics
            g.DrawString(status.get('step','')[:34],SystemFonts.MessageBoxFont,Brushes.White,9.0,7.0)
            g.DrawString('Take over',SystemFonts.MessageBoxFont,Brushes.DeepSkyBlue,9.0,34.0)
            g.DrawString('Stop all',SystemFonts.MessageBoxFont,Brushes.LightSalmon,146.0,34.0)
        def handle_progress(_,event):
            if event.Y<29:activate()
            elif event.X<126:pause()
            else:stop_all()
        panel.Paint+=draw_progress
        panel.MouseClick+=handle_progress
        esc_down=False
        last_escape=0
        previous=None
        shown=None
        seen=set()
        def paint(sender,event):
            g=event.Graphics
            g.SmoothingMode=SmoothingMode.AntiAlias
            g.Clear(Color.FromArgb(4,14,38))
            c=Color.FromArgb(255,*bytes.fromhex(COLORS[self._tone][1:]))
            glow=PathGradientBrush(path)
            ring=Pen(c,2.0)
            core=SolidBrush(Color.White)
            try:
                glow.CenterColor=Color.White
                glow.SurroundColors=[c]
                g.FillEllipse(glow,9,9,46,46)
                g.DrawEllipse(ring,4,4,55,55)
                g.DrawArc(ring,1,1,61,61,210,93)
                g.DrawArc(ring,1,1,61,61,27,58)
                if self._tone in ('wake','listening'):
                    g.FillEllipse(core,27,19,10,17)
                    ring.Color=Color.White
                    g.DrawArc(ring,23,23,18,17,0,180)
                    g.DrawLine(ring,32,40,32,45)
                else:
                    g.FillEllipse(core,25,25,14,14)
            finally:
                glow.Dispose()
                ring.Dispose()
                core.Dispose()
        orb.Paint+=paint
        def activate(talk=False):
            self._open=False
            restore()
            event='jarvis-talk' if talk else 'jarvis-open'
            threading.Thread(target=window.run_js,args=(f"window.dispatchEvent(new Event('{event}'))",),
                             daemon=True).start()
        def click(*_):activate(True)
        orb.Click+=click
        def tick(*_):
            nonlocal previous,shown,esc_down,last_escape
            key=bool(ctypes.windll.user32.GetAsyncKeyState(27)&0x8000)
            if key and not esc_down:
                now=time.monotonic()
                if now-last_escape<.65:
                    stop_all()
                    last_escape=0
                else:last_escape=now
            esc_down=key
            if self._open:
                activate()
                return
            hwnd=win32gui.GetForegroundWindow()
            try:
                own=hwnd and win32process.GetWindowThreadProcessId(hwnd)[1]==os.getpid()
                target=eligible(hwnd)
                live=status.get('live',{})
                progress=live.get('progress',{})
                if target and self._mode!='off' and live.get('active') and not live.get('emergency') and not live.get('paused'):
                    work=win32api.GetMonitorInfo(win32api.MonitorFromWindow(hwnd,win32con.MONITOR_DEFAULTTONEAREST))['Work']
                    step='Approval needed' if live.get('waiting') else progress.get('step') or 'Working · '+str(live['active'])+' active'
                    if step!=status.get('step'):
                        status['step']=step
                        panel.Invalidate()
                    if not win32gui.IsWindowVisible(ph) or win32gui.GetWindowRect(ph)[0]!=work[2]-346:
                        win32gui.SetWindowPos(ph,win32con.HWND_TOPMOST,work[2]-346,work[3]-83,252,62,
                                              win32con.SWP_NOACTIVATE|win32con.SWP_SHOWWINDOW)
                elif hwnd!=ph and win32gui.IsWindowVisible(ph):win32gui.ShowWindow(ph,0)
                box=progress.get('box')
                if box and list(target or ())==progress.get('target') and not live.get('emergency') and not live.get('paused'):
                    x,y,r,b=box
                    if status.get('label')!=progress['step']:
                        status['label']=progress['step']
                        guide.Invalidate()
                    win32gui.SetWindowPos(gh,win32con.HWND_TOPMOST,x-4,y-37,r-x+8,b-y+42,
                                          win32con.SWP_NOACTIVATE|win32con.SWP_SHOWWINDOW)
                elif win32gui.IsWindowVisible(gh):win32gui.ShowWindow(gh,0)
                if not own and hwnd:
                    self._target=target
                if target and self._mode=='full' and target not in seen:
                    seen.add(target)
                    activate()
                    return
                if self._mode!='full':
                    seen.clear()
                mic_active=not own and hwnd and self._tone in ('wake','listening')
                if (not target and not mic_active) or self._mode=='off':
                    if shown:
                        win32gui.ShowWindow(handle,win32con.SW_HIDE)
                        shown=None
                    return
                monitor=win32api.MonitorFromWindow(hwnd,win32con.MONITOR_DEFAULTTONEAREST)
                _,_,right,bottom=win32api.GetMonitorInfo(monitor)['Work']
                if shown!=(hwnd,right,bottom) or not win32gui.IsWindowVisible(handle):
                    win32gui.SetWindowPos(handle,win32con.HWND_TOPMOST,right-84,bottom-84,64,64,
                                          win32con.SWP_NOACTIVATE|win32con.SWP_SHOWWINDOW)
                    shown=(hwnd,right,bottom)
                info=progress.get('step') or ('Paused' if live.get('paused') else live.get('mode',''))
                if previous!=(self._tone,info):
                    previous=(self._tone,info)
                    tip.SetToolTip(orb,'JARVIS · '+self._tone+' · '+info+'\nRight-click to take over or stop')
                    orb.Invalidate()
            except (OSError,win32gui.error):
                self._target=None
        timer=Timer()
        timer.Interval=50
        timer.Tick+=tick
        timer.Start()
        def cleanup(*_):
            ended.set()
            panel.Dispose()
            guide.Dispose()
            menu.Dispose()
            timer.Stop()
            timer.Dispose()
            tip.Dispose()
            orb.Dispose()
            path.Dispose()
        window.native.FormClosed+=cleanup
