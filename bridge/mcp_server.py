"""Per-user stdio MCP adapter. Only the local backend holds execution state."""
import json
import re
from typing import Literal
from mcp.server.mcpserver import MCPServer
from bridge.control import request
from bridge.settings import load_settings
from extensions.security.token import local_token

server=MCPServer('JARVIS')


def brain(kind,**data):
    from websockets.sync.client import connect
    with connect('ws://127.0.0.1:'+str(load_settings().port)+'/v1/session',
                 additional_headers={'Authorization':'Bearer '+local_token()},proxy=None,
                 open_timeout=5,close_timeout=1) as ws:
        ws.send(json.dumps({'type':kind,'id':'mcp','data':data}))
        return json.loads(ws.recv(timeout=10))['data']


def identifier(value):
    if not re.fullmatch('[a-f0-9]{32}',value):raise ValueError('Invalid task ID')
    return value


@server.tool()
def jarvis_observe(query:str='') -> dict:
    """Read a bounded local accessibility summary of the active window."""
    from extensions.tools.desktop import desktop_context
    if request('health')['emergency_stop']:return {'stopped':True}
    return desktop_context(query[:120])


@server.tool()
def jarvis_run_task(prompt:str,private:bool=True) -> dict:
    """Queue an explicit user request in JARVIS. Local inference by default."""
    return brain('task',prompt=prompt,private=private)


@server.tool()
def jarvis_task_status(task_id:str) -> dict:
    """Return status for one command."""
    return request('tasks/'+identifier(task_id))


@server.tool()
def jarvis_act(command:str) -> dict:
    """Run an explicit instant command through the current permission policy."""
    import win32gui,win32process
    hwnd=win32gui.GetForegroundWindow()
    ref=str((hwnd,win32process.GetWindowThreadProcessId(hwnd)[1])) if hwnd else None
    if jarvis_decide(command).get('lane')!='instant':return {'error':'Unsupported instant command'}
    return brain('task',prompt=command,private=True,window_ref=ref)


@server.tool()
def jarvis_decide(prompt:str,private:bool=True) -> dict:
    """Preview the local command classification without acting."""
    return brain('decide',prompt=prompt,private=private)


@server.tool()
def jarvis_point(label:str) -> dict:
    """Highlight one exact accessibility label in the active window."""
    if not re.fullmatch(r'[\w .-]{1,80}',label) or re.search(r'\bthen\b',label,re.I):
        raise ValueError('Use one label')
    return jarvis_act('highlight '+label)


@server.tool()
def jarvis_stop(task_id:str='') -> dict:
    """Cancel one task, or emergency-stop JARVIS if no ID was provided."""
    return request('tasks/'+identifier(task_id)+'/cancel',{}) if task_id else request('emergency-stop',{})


@server.tool()
def jarvis_set_mode(mode:Literal['adaptive','observe','dry-run','guide','background','drive']) -> dict:
    """Select a desktop mode without changing access level or application restrictions."""
    state=request('desktop')
    return request('desktop/policy',dict(mode=mode,access=state['access'],apps=state['apps']))


@server.tool()
def jarvis_system_status() -> dict:
    """Read service health, resources and desktop mode."""
    return {'health':request('health'),'desktop':brain('status'),'resources':request('resources')}


@server.tool()
def jarvis_camera_context() -> dict:
    """Read detections from a camera the user already enabled. Never starts capture."""
    return brain('camera')


if __name__=='__main__':
    server.run(transport='stdio')
