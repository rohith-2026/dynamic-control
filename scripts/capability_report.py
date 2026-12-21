"""Run as python -m scripts.capability_report against an authenticated, running JARVIS."""
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import json
import sqlite3
import subprocess
import time

from bridge.control import request
from bridge.runtime import ROOT

REPOS=["microsoft/UFO","microsoft/OmniParser","CursorTouch/Windows-MCP","OpenInterpreter/open-interpreter","opencv/opencv","google-ai-edge/mediapipe","ultralytics/ultralytics","ra1nty/DXcam","asweigart/pyautogui","giampaolo/psutil","SYSTRAN/faster-whisper","hexgrad/kokoro","dscripka/openWakeWord","mem0ai/mem0"]


def state(row):
    if row['category']=='internal':return 'Reserved'
    if not row['available']:return 'Blocked by settings'
    if row['category']=='app_launch':return 'Automatic for explicit app requests'
    if row['category'] in ('external_action','approval_required'):return 'Requires approval'
    return 'Offered within policy'


def main():
    start=time.perf_counter()
    health=request('health')
    latency=round(1000*(time.perf_counter()-start),1)
    agents=request('agents')
    tools=request('tools')
    services=request('services')
    models=request('models')['models']
    providers=ROOT/'data/provider-checks.json'
    provider_checks=json.loads(providers.read_text(encoding='utf-8')) if providers.is_file() else []
    for row in provider_checks:
        if row['correct'] and row['tools']==['calculator'] and set(row['providers'])=={row['requested']}:
            for model in models:
                if model['engine']==row['requested'] and model['model']==row['model']:
                    model['provider_health']='calculator probe passed'
    resources=request('resources')
    documents=len(request('knowledge/documents')['documents'])
    checkouts={}
    for repo in REPOS:
        folder='opencv-source' if repo=='opencv/opencv' else repo.split('/')[1]
        checkouts[repo]=subprocess.check_output(['git','-C',str(ROOT/'references'/folder),'rev-parse','HEAD'],text=True).strip()
    with sqlite3.connect((ROOT/'data/assistant.db').as_uri()+'?mode=ro',uri=True) as db:
        counts=Counter((json.loads(p).get('tool'),event) for event,p in db.execute(
            "SELECT type,payload FROM events WHERE type IN ('tool.completed','tool.failed')"))
        activity=Counter((json.loads(p).get('agent'),event) for event,p in db.execute(
            "SELECT type,payload FROM events WHERE type='task.pending'"))
    def tool_status(row):
        return {'name':row['name'],'source':row['source'],'status':state(row),'binding':row.get('integration_status','Registry'),
                'completed':counts[row['name'],'tool.completed'],'failed':counts[row['name'],'tool.failed']}
    def agent_status(name):
        return {'name':name,'type':'Router' if name=='auto' else 'Specialist' if name in agents['agent_sources']['JARVIS specialist profiles'] else 'Framework',
                'status':'Requires external runtime or provider' if name in agents['direct_provider_agents'] else 'Registered',
                'submissions':activity[name,'task.pending']}
    components=services.pop('components')
    components.update({'backend':health['status'],'queue workers':services['workers'],'camera':services['camera'],
                       'active jobs':services['tasks'],'emergency stop':services['emergency_stop']})
    for folder in ['tiny.en','base.en','small.en','kokoro','wake','perception']:
        components['local assets / '+folder]='present' if any((ROOT/'models'/folder).glob('*')) else 'missing'
    report={'checked_utc':datetime.now(timezone.utc).isoformat(),'health':health,'health_ms':latency,
        'services':[{'name':k,'status':v} for k,v in components.items()],'provider_checks':provider_checks,
        'knowledge_documents':documents,'agents':list(map(agent_status,agents['agents'])),'tools':list(map(tool_status,tools)),
        'models':[{k:m.get(k) for k in ('id','device','installed','enabled','configured','minimum_available_gib','provider_health','modalities')}
                  for m in models if m.get('installed') or m.get('configured')],
        'resources':{k:v for k,v in resources.items() if k not in ('largest_processes','alerts')},
        'repositories':checkouts,'permissions':request('permissions')}
    path=ROOT/'docs'/'JARVIS_LIVE_INVENTORY'
    path.with_suffix('.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    lines=['# JARVIS live registry','',report['checked_utc'],'',
           f"Health **{health['status']}** · {health['workers']} workers · {latency} ms loopback health request · {documents} knowledge documents",
           '',f"{len(agents['agents'])-1} agent entries plus Auto · {len(tools)} registered tools · {sum(t['available'] for t in tools)} eligible under current settings.",
           '', 'Counts reflect the retained local event log. A registration or Hub connection alone does not verify a working provider, permission, credential or device. Specialist profiles share the native ReAct executor. Auto dispatches to other entries.',
           '', 'See [verification and remaining limitations](JARVIS_MULTIMODAL.md) and [machine-readable measurements](JARVIS_LIVE_INVENTORY.json).']
    for group in ('services','provider_checks','agents','models','tools'):
        rows=report[group]
        if not rows:continue
        lines.extend(['','## '+group.replace('_',' ').title(),'','| '+' | '.join(k.replace('_',' ') for k in rows[0])+' |','|'+'---|'*len(rows[0])])
        for row in rows:
            cells=[', '.join(map(str,x)) or '—' if isinstance(x,list) else '—' if x is None else str(x) for x in row.values()]
            lines.append('| '+' | '.join(x.replace('|','/') for x in cells)+' |')
    lines.extend(['','## Source checkouts',''])
    for repo,commit in checkouts.items():lines.append(f'- [{repo}](https://github.com/{repo}/tree/{commit}) at '+commit[:10])
    path.with_suffix('.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(lines[4],lines[6],Counter(state(t) for t in tools),resources['ram'],resources['gpu'],resources['cpu']['utilization_percent'])


if __name__=='__main__':main()
