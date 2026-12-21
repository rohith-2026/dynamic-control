"""Explicit live smoke check against a running backend; uses configured providers."""
import json
from pathlib import Path
import sys
import time
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from bridge.control import request
from bridge.settings import load_settings
from extensions.security.token import local_token
from extensions.memory.store import Store


def wait(task):
    deadline = time.monotonic()+200
    while time.monotonic()<deadline:
        task = request('tasks/'+task['id'])
        if task['state'] in ('completed','failed','cancelled'): return task
        time.sleep(.5)
    raise TimeoutError('Backend smoke check exceeded its deadline')


def main():
    report = {'health':request('health'),'resources':request('resources'),'checks':{}}
    task = wait(request('tasks',{'prompt':'Introduce yourself in one sentence.','agent':'simple'}))
    report['introduction'] = task
    report['checks']['identity'] = task['state']=='completed' and 'JARVIS' in (task['result'] or '').upper()
    task = wait(request('tasks',{'prompt':'Use system_resources to show my current CPU and RAM usage, then use model_inventory to list my configured cloud model names. Give a concise answer.',
                                'mode':'smart','agent':'native_react'}))
    report['agent_tools'] = task
    events = [row for row in Store().events() if row['task_id']==task['id']]
    completed_tools = {json.loads(row['payload']).get('tool') for row in events if row['type']=='tool.completed'}
    report['agent_events'] = events
    report['checks']['native_tools'] = task['state']=='completed' and {'system_resources','model_inventory'} <= completed_tools
    report['models'] = request('models')
    port = load_settings().port
    try:
        urllib.request.urlopen(f'http://127.0.0.1:{port}/api/health',timeout=5)
        report['checks']['unauthenticated_denied'] = False
    except urllib.error.HTTPError as exc:
        report['checks']['unauthenticated_denied'] = exc.code==401
    req = urllib.request.Request(f'http://127.0.0.1:{port}/api/events',
                                 headers={'Authorization':'Bearer '+local_token()})
    with urllib.request.urlopen(req,timeout=5) as response:
        report['checks']['sse_connected'] = response.readline().decode().strip()=='event: connected'
    (ROOT/'data/backend-smoke.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({'checks':report['checks'],'introduction':report['introduction']['result'],
                      'agent_result':report['agent_tools']['result']},indent=2))
    return 0 if all(report['checks'].values()) else 1


if __name__=='__main__': raise SystemExit(main())
