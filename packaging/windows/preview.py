"""Create the files for an Inno Setup preview and its Windows smoke test."""
from pathlib import Path

Path('setup.iss').write_text(r'''[Setup]
AppId=RohithDynamicControlPreview021
AppName=Dynamic Control
AppVersion=0.2.0-preview.1
AppPublisher=Rohith
AppPublisherURL=https://github.com/rohith-2026/dynamic-control
DefaultDirName={localappdata}\Programs\DynamicControlPreview
DisableDirPage=yes
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
OutputDir=out
OutputBaseFilename=Dynamic-Control-Setup-x64
WizardStyle=modern
Compression=lzma2
InfoBeforeFile=before.txt
UninstallDisplayName=Dynamic Control (Windows preview)
[Files]
Source: "install.cmd"; DestDir: "{app}"; Flags: ignoreversion
Source: "launch.cmd"; DestDir: "{app}"; Flags: ignoreversion
Source: "stop.cmd"; DestDir: "{app}"; Flags: ignoreversion
Source: "before.txt"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{userprograms}\Dynamic Control\Launch JARVIS"; Filename: "{app}\launch.cmd"; WorkingDir: "{app}"
Name: "{userprograms}\Dynamic Control\Stop JARVIS"; Filename: "{app}\stop.cmd"; WorkingDir: "{app}"
Name: "{userprograms}\Dynamic Control\Repair installation"; Filename: "{app}\install.cmd"; WorkingDir: "{app}"
[Code]
procedure CurStepChanged(Step: TSetupStep);
var ExitCode: Integer;
begin
  if Step = ssPostInstall then begin
    WizardForm.StatusLabel.Caption := 'Downloading the pinned source and installing dependencies. See the terminal for progress.';
    if not Exec(ExpandConstant('{cmd}'), '/D /C install.cmd', ExpandConstant('{app}'), SW_SHOW, ewWaitUntilTerminated, ExitCode) or (ExitCode <> 0) then begin
      SuppressibleMsgBox('Setup could not finish (step ' + IntToStr(ExitCode) + '). Check the prerequisites, then use Repair installation from the Start menu.', mbError, MB_OK, IDOK);
      Abort;
    end;
  end;
end;
''',encoding='utf-8')

Path('before.txt').write_text(r'''Dynamic Control | Windows developer preview

You need 64-bit Windows, Git for Windows, Python 3.11 with the py launcher, Node.js 24 with npm, and an internet connection. Install under your normal Windows user account. Allow several GB for source, dependencies and temporary files.

This online setup downloads the public Dynamic Control source at revision 7928106, its pinned OpenJarvis dependency and the Python and npm packages. No model weights, API keys or paid model subscription are included. Review provider settings before entering private information.

After installation use Launch JARVIS in the Start menu. Close the backend with Stop JARVIS. To remove the shortcuts, uninstall Dynamic Control from Windows Settings. The workspace under %LOCALAPPDATA%\Programs\DynamicControlPreview is retained to protect your documents and configuration. Review it before removing it manually.''',encoding='utf-8')

Path('install.cmd').write_text(r'''@echo off
setlocal
set "SOURCE_REV="
set "CORE_REV="
cd /d "%~dp0" || exit /b 1
where git.exe >nul || exit /b 2
where node.exe >nul || exit /b 3
where npm.cmd >nul || exit /b 4
set "PY=py -3.11"
py -3.11 --version 2>nul || set "PY=python"
%PY% -c "import sys; assert sys.version_info[:2]==(3,11)" || exit /b 5
if not exist "workspace" (
 git clone -c core.longpaths=true -c core.autocrlf=false --no-checkout https://github.com/rohith-2026/dynamic-control.git workspace || exit /b 6
 git -C workspace checkout --detach 7928106fa850a974b14cd0bf1ca24408f4a40e03 || exit /b 7
)
cd workspace || exit /b 8
for /f "delims=" %%I in ('git rev-parse HEAD') do set "SOURCE_REV=%%I"
if /i not "%SOURCE_REV%"=="7928106fa850a974b14cd0bf1ca24408f4a40e03" exit /b 9
git diff --cached --quiet HEAD -- || exit /b 10
git diff --stat HEAD --
if not exist ".venv" %PY% -m venv .venv
if not exist ".venv\Scripts\python.exe" exit /b 11
".venv\Scripts\python.exe" -c "import sys;sys.exit(int(sys.version_info[:2]!=(3,11)))" || exit /b 12
if not exist core\openjarvis (
  git clone -c core.longpaths=true --no-checkout https://github.com/open-jarvis/OpenJarvis.git core/openjarvis || exit /b 14
  git -C core/openjarvis checkout --detach 69f66a83fa9dd2b2bc5f6f417fe0ed50fa9a82c0 || exit /b 15
)
for /f "delims=" %%I in ('git -C core/openjarvis rev-parse HEAD') do set "CORE_REV=%%I"
if /i not "%CORE_REV%"=="69f66a83fa9dd2b2bc5f6f417fe0ed50fa9a82c0" exit /b 16
git -C core/openjarvis diff --cached --quiet HEAD -- || exit /b 17
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements-backend.txt || exit /b 18
".venv\Scripts\python.exe" -m bridge.cli diagnostics || exit /b 19
call npm.cmd --prefix frontend ci --no-audit --no-fund || exit /b 20
call npm.cmd --prefix frontend run build || exit /b 21
if not exist frontend\dist\index.html exit /b 13
exit /b 0
''',encoding='utf-8')

Path('launch.cmd').write_text(r'''@echo off
cd /d "%~dp0workspace" || exit /b 1
".venv\Scripts\python.exe" -m bridge.desktop || pause
''',encoding='utf-8')

Path('stop.cmd').write_text(r'''@echo off
cd /d "%~dp0workspace" || exit /b 1
".venv\Scripts\python.exe" -m bridge.control stop || pause
''',encoding='utf-8')

Path('capture.py').write_text(r'''import sys, os, time, subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from bridge.desktop import launch_url
from bridge.control import request
from playwright.sync_api import sync_playwright
import imageio_ffmpeg

def record():
    url=launch_url()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',headless=True)
        sz={'width':1536,'height':864}
        ctx=browser.new_context(viewport=sz,record_video_dir='clips',record_video_size=sz)
        p=ctx.new_page()
        p.set_default_timeout(22000)
        try:
            p.goto(url,wait_until='domcontentloaded')
            p.locator('.live-dot.online').first.wait_for(timeout=55000)
            assert request('health')['framework']=='OpenJarvis'
            assert request('resources')['ram']['available_gib']>0
            print('Protected session connected and telemetry verified',flush=True)
            p.evaluate("""() => {
              const el=document.createElement('div');el.id='demo-caption';
              el.style.cssText='position:fixed;left:50%;bottom:18px;transform:translateX(-50%);white-space:nowrap;background:#0a121bf7;color:white;z-index:2147483645;pointer-events:none;padding:15px 25px;border:1px solid #47606b;border-radius:14px;font:500 23px Segoe UI,sans-serif;box-shadow:0 5px 25px #0008';
              document.body.append(el);
              let dot=document.createElement('i');
              dot.style.cssText='position:fixed;pointer-events:none;width:20px;height:20px;border-radius:50%;background:#fbcf73;box-shadow:0 0 0 8px #fbcf7355;z-index:2147483646;transform:translate(-50%,-50%);left:75%;top:52%';
              document.body.append(dot);document.addEventListener('mousemove',e=>{dot.style.left=e.clientX+'px';dot.style.top=e.clientY+'px'});
            }""")
            start=time.monotonic()
            def at(second,label=None):
                p.wait_for_timeout(max(0,(start+second-time.monotonic())*1000))
                if label: p.locator('#demo-caption').evaluate('(e,t)=>e.textContent=t',label)
            def point(el):
                el.scroll_into_view_if_needed()
                rect=el.bounding_box()
                p.mouse.move(rect['x']+rect['width']/2,rect['y']+rect['height']/2,steps=14)
                p.wait_for_timeout(250)
                el.click()
            def nav(name):
                point(p.get_by_role('navigation',name='Main navigation').get_by_role('button',name=name,exact=True))
            at(0,'Dynamic Control   /   A live Windows session')
            at(4,'The command center reads CPU and memory use from this PC.')
            p.screenshot(path='out/command.jpg',type='jpeg',quality=91,style='#demo-caption,body>i{visibility:hidden!important}')
            at(8,'Find a meeting detail in a local note.')
            nav('Local knowledge')
            at(12,'First, import a sample project brief.')
            p.locator('main[data-view=knowledge] label:has(input[type=file])').filter(has_text='Index documents').hover()
            p.locator('main[data-view=knowledge] .upload-area input[type=file]').set_input_files({'name':'project-brief.txt','mimeType':'text/plain','buffer':b'The Aurora design review is Thursday at 10 AM in Studio B. Bring the new prototype.'})
            p.locator('.muted-note[role=status]').filter(has_text='indexed locally').first.wait_for()
            at(17,'The note is indexed. Search for the project name.')
            q=p.get_by_label('Search local knowledge')
            point(q)
            q.press_sequentially('Aurora',delay=270)
            at(22)
            point(p.get_by_role('button',name='Search',exact=True))
            result=p.locator('article.task-row p').filter(has_text='Thursday at 10 AM').first
            result.wait_for()
            result.scroll_into_view_if_needed()
            assert 'Studio B' in result.inner_text()
            print('Sample passage retrieved and verified',flush=True)
            at(24,'Found it. Thursday at 10 AM in Studio B.')
            p.screenshot(path='out/search.jpg',type='jpeg',quality=90,style='#demo-caption,body>i{visibility:hidden!important}')
            at(30,'See which models are configured for this workspace.')
            nav('Model registry')
            at(36,'Check the system before running a larger model.')
            nav('System diagnostics')
            at(42,'Review permissions before enabling desktop actions.')
            nav('Security & permissions')
            at(47,'Inspect the tool list and its access rules.')
            p.get_by_label('Tool category').scroll_into_view_if_needed()
            at(52,'This walkthrough used local search without an AI provider key.')
            nav('Command center')
            at(57,'Try the preview   /   github.com/rohith-2026/dynamic-control')
            at(61)
            duration=time.monotonic()-start
            if duration>72: raise RuntimeError('Capture too slow')
            print('Captured session',round(duration,1),flush=True)
            video=p.video
        finally:
            ctx.close()
            browser.close()
        clip=str(video.path())
    ff=imageio_ffmpeg.get_ffmpeg_exe()
    raw_duration=imageio_ffmpeg.count_frames_and_secs(clip)[1]
    if raw_duration<57: raise RuntimeError('Incomplete recording')
    subprocess.run([ff,'-loglevel','error','-y','-ss',str(max(0,raw_duration-duration)),'-i',clip,'-vf','fps=24,tpad=stop_mode=clone:stop_duration=4','-t','60','-an','-pix_fmt','yuv420p','-c:v','libx264','-crf','17','-preset','fast','-movflags','+faststart','out/Dynamic-Control-60s.mp4'],check=True)
    count,seconds=imageio_ffmpeg.count_frames_and_secs('out/Dynamic-Control-60s.mp4')
    assert count==1440 and abs(seconds-60)<0.1,(count,seconds)
    print('Video verified',count,'frames',seconds,'seconds')
try:
    record()
finally:
    try: request('shutdown',{})
    except Exception: pass
''',encoding='utf-8')
