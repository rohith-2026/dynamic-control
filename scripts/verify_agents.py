"""Exercise the registered local agents through the task API with real private inference."""
from collections import Counter
from datetime import datetime, timezone
import argparse
import json
import os
from pathlib import Path
import tempfile
import time

from fastapi.testclient import TestClient
from bridge.api import create_app
from bridge.control import request
from bridge.runtime import ROOT
from bridge.settings import Settings,load_settings
from extensions.agents.manager import TaskManager, CLOUD_DIRECT_AGENTS, _create_agent, _agent_binding
from extensions.engines.openjarvis_engine import AdaptiveEngine
from extensions.memory.store import Store
from extensions.security.execution import Execution


def check_digest(manager):
    # No linked account data. Require both the real collector and a synthesized audio artifact.
    from extensions.speech import local
    from openjarvis.core.paths import get_config_dir
    home=manager.store.path.parent/'digest-test'
    home.mkdir()
    previous=os.environ.get('OPENJARVIS_HOME')
    os.environ['OPENJARVIS_HOME']=str(home)
    try:
        if get_config_dir().resolve()!=home.resolve():raise RuntimeError('Digest output not isolated')
        execution=Execution()
        engine=AdaptiveEngine(private=True,selected_model='ollama/qwen2.5:0.5b')
        factory,kwargs=_agent_binding('morning_digest',engine,manager.settings,execution,lambda _:None,
            ('digest_collect','text_to_speech'),manager.store,lambda _:True)
        agent=factory(**kwargs,sections=[])
        if agent._resolve_sources():raise RuntimeError('Unexpected live connectors')
        result=agent.run('Read the morning briefing.')
        if {r.tool_name for r in result.tool_results if r.success}!={'digest_collect','text_to_speech'}:
            return dict(status='failed',reason='digest tools')
        audio=Path(result.metadata['audio_path'])
        if not result.content or not audio.is_file() or audio.stat().st_size<=44:
            return dict(status='failed',reason='missing digest')
        return dict(status='live',model=engine.client.last_metrics['model'],scope='Direct agent, empty sources and local speech')
    finally:
        if previous is None:os.environ.pop('OPENJARVIS_HOME',None)
        else:os.environ['OPENJARVIS_HOME']=previous
        local.close()


def check_agent(client,manager,name):
    if name=='morning_digest':
        return check_digest(manager)
    if name in CLOUD_DIRECT_AGENTS or name=='rlm':
        agent=_create_agent(name,AdaptiveEngine(private=True),manager.settings,Execution(),
                            lambda _:None,(),manager.store,lambda _:False)
        requirements=getattr(agent,'_required_capabilities_for_run',lambda _:list(agent.required_capabilities))(None)
        if requirements and agent._execution_denied_result(requirements) is not None:
            result=agent.run('Return the word BLUE.')
            if not result.metadata.get('security_denied'):
                raise RuntimeError('Agent did not enforce its capability check')
            return dict(status='denied',reason='capability policy',requires=requirements,
                        scope='Agent.run denied before side effects',checked_utc=datetime.now(timezone.utc).isoformat())
        if name in ('archon','minions'):
            return dict(status='pending',reason='use --ensembles to verify with adaptive routing')
        if name not in ('advisors','baseline_cloud','conductor'):
            return dict(status='pending',reason='direct provider')
    return probe(client,manager,name)


def probe(client,manager,name,adaptive=False):
    # The prompt cannot trigger the direct desktop parser. Each run gets its own session.
    for attempt in range(1 if adaptive else 3):
        start=time.monotonic()
        response=client.post('/api/tasks',json={'agent':name,'mode':'fast','private':name not in CLOUD_DIRECT_AGENTS,
            'selected_model':None if adaptive else 'ollama/qwen2.5:0.5b',
            'prompt':'Return the single English word BLUE. No other words or punctuation.'})
        if response.status_code!=202:return dict(status='failed',reason='submission '+str(response.status_code))
        task=response.json()['id']
        while task in manager.executions and time.monotonic()-start<manager.settings.task_timeout_seconds+5:time.sleep(.05)
        if task in manager.executions:
            manager.cancel(task)
            return dict(status='failed',reason='timeout')
        row=client.get('/api/tasks/'+task).json()
        with manager.store.connect() as db:
            events=[json.loads(e['payload']) for e in db.execute(
                'SELECT payload FROM events WHERE task_id=? ORDER BY id',(task,))]
        completed=[e for e in events if e['type']=='model.completed']
        if row['state']=='completed' and completed and any(e.get('agent')==name for e in events):
            if adaptive:
                if len(completed)<{'archon':4,'minions':3}[name]:raise RuntimeError('Missing inference stages')
                return dict(status='live' if row['result'].strip().lower().strip('.')=='blue' else 'unexpected answer',
                            models=[e['model'] for e in completed],calls=len(completed),elapsed=round(time.monotonic()-start,2),
                            checked_utc=datetime.now(timezone.utc).isoformat(),scope='Adaptive routing, synthetic prompt')
            if any(e['model']!='qwen2.5:0.5b' for e in completed):raise RuntimeError('Unexpected model')
            return dict(status='live' if 'blue' in row['result'].lower() else 'unexpected answer',
                        model=completed[-1]['model'],calls=len(completed),elapsed=round(time.monotonic()-start,2),attempts=attempt+1)
        reason=next((e.get('error') for e in events if e['type']=='task.failed'),row['state'])
        if not (row.get('error') or '').startswith('Inference unavailable'):break
        reason='local inference unavailable'
        time.sleep(1+attempt)
    return dict(status='failed',reason=reason)


def main():
    parser=argparse.ArgumentParser()
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--ensembles',action='store_true',help='Test Archon and Minions with configured adaptive routing')
    group.add_argument('--denials',action='store_true',help='Check agents previously blocked by capability policy')
    args=parser.parse_args()
    adaptive=args.ensembles
    agents=sorted(set(request('agents')['agents'])-{'auto'},key=lambda n:(n not in CLOUD_DIRECT_AGENTS and n!='baseline_local',n))
    report={'started_utc':datetime.now(timezone.utc).isoformat(),
        'scope':'Local model smoke tests through the isolated task API. Digest uses direct invocation and synthetic data. Denials are capability preflights.',
        'agents':{}}
    out=ROOT/'data/agent-live.json'
    if adaptive or args.denials:
        if adaptive and load_settings().default_private:raise RuntimeError('Adaptive check disabled by private mode')
        report=json.loads(out.read_text(encoding='utf8'))
        if set(report['agents'])!=set(agents):raise RuntimeError('Registry changed')
        agents=['archon','minions'] if adaptive else [n for n in agents if report['agents'][n]['status']=='denied']
        report['scope']='Isolated task API, local and adaptive smoke tests. Direct digest with empty sources. See per-agent scope for denials.'
    with tempfile.TemporaryDirectory() as folder:
        manager=TaskManager(store=Store(Path(folder)/'test.db'),
            settings=Settings(allowlist=()) if adaptive else Settings(allowlist=(),task_timeout_seconds=60,max_turns=2,max_output_tokens=64))
        with TestClient(create_app(manager,'local-test'),base_url='http://127.0.0.1:8765',
                        headers={'authorization':'Bearer local-test'}) as client:
            for name in agents:
                try:result=probe(client,manager,name,adaptive=True) if adaptive else check_agent(client,manager,name)
                except Exception as exc:result=dict(status='failed',reason=type(exc).__name__)
                print(name,result,flush=True)
                report['agents'][name]=result
                out.write_text(json.dumps(report,indent=2),encoding='utf-8')
    counts=Counter(r['status'] for r in report['agents'].values())
    print(counts)
    return int(bool(counts['failed'] or counts['unexpected answer']))


if __name__=='__main__':
    raise SystemExit(main())
