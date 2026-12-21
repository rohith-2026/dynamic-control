"""Windows desktop shell around the existing authenticated local application."""
import subprocess
import threading

from bridge.desktop import launch_url
from bridge.control import request
from bridge.runtime import ROOT


def supervise_backend(window,children,closed):
    import psutil
    # Observe an existing Windows backend as well as a newly launched child.
    backend=children[-1] if children else psutil.Process(request('health')['pid'])
    failures=0
    while not closed.is_set():
        try:code=backend.wait(timeout=2)
        except (psutil.TimeoutExpired,subprocess.TimeoutExpired):continue
        if code in (None,0) or failures>=3:return
        failures+=1
        if closed.wait(2**failures):return
        children.clear()
        try:
            new_url=launch_url(children)
            backend=children[-1] if children else psutil.Process(request('health')['pid'])
            if not closed.is_set() and not window.evaluate_js("Boolean(document.querySelector('.locked'))"):
                window.load_url(new_url)
        except (OSError,RuntimeError):
            continue


def run(url, children):
    import ctypes
    if hasattr(ctypes.windll.user32,'SetProcessDpiAwarenessContext'):
        ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
    import webview
    from bridge.orb import DesktopOrb
    orb=DesktopOrb(url)
    webview.settings['ALLOW_FILE_URLS']=False
    window=webview.create_window('ROHITH JARVIS',url,width=1280,height=820,
        min_size=(600,500),text_select=True,background_color='#030910',js_api=orb)
    orb._window=window
    closed=threading.Event()
    tray=[]

    def install_tray():
        from System import Action
        from System.Windows.Forms import ContextMenuStrip, FormWindowState, NotifyIcon
        from System.Drawing import SystemIcons

        def setup():
            form=window.native
            icon=NotifyIcon()
            icon.Icon=form.Icon or SystemIcons.Application
            icon.Text='ROHITH JARVIS'
            menu=ContextMenuStrip()
            def restore(*_):
                form.Show()
                form.WindowState=FormWindowState.Normal
                form.Activate()
            menu.Items.Add('Open JARVIS').Click+=restore
            def exit_window(*_):form.Close()
            menu.Items.Add('Exit window').Click+=exit_window
            icon.DoubleClick+=restore
            icon.ContextMenuStrip=menu
            icon.Visible=True
            tray.append(icon)
            def cleanup(*_):
                icon.Visible=False
                icon.Dispose()
                menu.Dispose()
            form.FormClosed+=cleanup
            orb._install(window,restore)
        window.native.Invoke(Action(setup))

    def minimize():
        if tray:window.hide()

    window.events.shown+=install_tray
    window.events.minimized+=minimize
    window.events.closed+=closed.set
    webview.start(lambda:supervise_backend(window,children,closed),gui='edgechromium',
                  private_mode=False,storage_path=str(ROOT/'data'/'desktop'))
