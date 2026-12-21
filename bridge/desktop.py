"""Open the one local UI; reuse an existing backend or start one when necessary."""
import argparse
import json
import os
import subprocess
import time
import urllib.error
import webbrowser

from bridge.control import request
from bridge.runtime import ROOT
from bridge.settings import load_settings


def launch_url(children=None):
    if not (ROOT/'frontend/dist/index.html').is_file():
        raise RuntimeError('Frontend build missing; run npm run build inside frontend')
    try:
        health = request('health')
        if health.get('framework')!='OpenJarvis': raise RuntimeError('Unexpected server on backend port')
    except (ConnectionError,urllib.error.URLError,RuntimeError):
        python = ROOT/'.venv/Scripts/python.exe'
        process = subprocess.Popen([str(python),'-m','bridge.cli','serve'],cwd=ROOT,
                                   stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                                   creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
        if children is not None:children.append(process)
        deadline = time.monotonic()+55
        while True:
            if process.poll() is not None: raise RuntimeError('Backend failed to start; run scripts/diagnostics.ps1')
            try:
                if request('health').get('framework')=='OpenJarvis': break
            except (ConnectionError,urllib.error.URLError,RuntimeError): pass
            if time.monotonic()>deadline:
                process.terminate()
                process.wait(timeout=5)
                raise RuntimeError('Backend startup timed out')
            time.sleep(.25)
    ticket = request('ui-ticket',{})['ticket']
    return f'http://127.0.0.1:{load_settings().port}/#ticket={ticket}'


def main():
    parser=argparse.ArgumentParser()
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--url',action='store_true',help='Internal native launcher handshake')
    mode.add_argument('--native',action='store_true',help='Open the Windows desktop window with a tray icon')
    args=parser.parse_args()
    children=[]
    url=launch_url(children)
    if args.url: print(json.dumps({'url':url}))
    elif args.native:
        from bridge.native import run
        run(url,children)
    else:
        webbrowser.open(url)
        print('JARVIS opened. The backend remains available until scripts/stop.ps1 is run.')


if __name__=='__main__': main()
