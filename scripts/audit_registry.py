"""Exercise registered adapters and queued agents with isolated side effects."""
from collections import Counter
from datetime import datetime, timezone
import inspect
import json
import re
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from jsonschema import Draft202012Validator
from fastapi.testclient import TestClient

from bridge.api import create_app  # Initialize the same pinned OpenJarvis runtime as the app.
from bridge.control import request
from bridge.runtime import ROOT
from bridge.settings import load_settings, Settings
from extensions.agents.manager import (AgentRegistry, PROFILES, _agent_binding, available_agents,
    TaskManager, CLOUD_DIRECT_AGENTS, _create_agent)
from extensions.engines.openjarvis_engine import AdaptiveEngine
from extensions.memory.store import Store
from extensions.security.execution import Execution
from extensions.tools.registry import CATALOG, expand_allowlist, make_tools, UPSTREAM_INTERNAL_TOOLS, _instantiate_upstream
from extensions.tools.registry import OpenJarvisToolRun, AnkitToolAdapter, OpenJarvisToolAdapter, ReadOnlyTool


def example(schema,root):
    if '$ref' in schema:
        node=root
        for part in schema['$ref'].split('/')[1:]:node=node[part]
        return example(node,root)
    if 'const' in schema:return schema['const']
    if 'enum' in schema:return schema['enum'][0]
    for key in ('anyOf','oneOf','allOf'):
        if key in schema:return example(next(s for s in schema[key] if s.get('type')!='null'),root)
    kind=schema.get('type')
    if kind=='object' or 'properties' in schema:
        return {k:example(schema['properties'][k],root) for k in schema.get('required',[])}
    if kind=='array':return [example(schema.get('items',{}),root)]*max(1,schema.get('minItems',1))
    if kind=='boolean':return False
    if kind in ('number','integer'):
        return min(schema.get('maximum',10**9),max(1,schema.get('minimum',1),schema.get('exclusiveMinimum',0)+1))
    pattern=schema.get('pattern','')
    for value in ('sample','https://example.invalid','ab@example.invalid','test.exe','123','e1','b1',
                  '+12025550100','1'*16,'2026-12-16','x'*max(1,schema.get('minLength',1)),
                  pattern.strip('^$()').split('|')[0]):
        if Draft202012Validator(schema).is_valid(value):return value
    raise ValueError('no sample')


def simulate(tool,schema):
    cases={'browser_click':{'selector':'#example'},'ankit_ui_hotkey':{'keys':'ctrl+s'},
           'ankit_email_send':{'to':['test@example.invalid'],'subject':'Test','body':'Test'},
           'ankit_settings_open':{'page':'display'}}
    args=cases.get(tool.tool_id) or example(schema,schema)
    Draft202012Validator(schema).validate(args)
    action=Mock(return_value={'status':'ok'})
    if isinstance(tool,AnkitToolAdapter):
        tool.source=SimpleNamespace(validate=tool.source.validate,classify_call=tool.source.classify_call,handler=action)
    elif isinstance(tool,OpenJarvisToolAdapter):
        action.return_value=SimpleNamespace(success=True,content='ok',metadata={})
        tool.source=SimpleNamespace(execute=action)
    elif isinstance(tool,ReadOnlyTool):tool.handler=action
    else:raise ValueError('unknown adapter')
    with patch('extensions.tools.registry.open_installed_app',action),patch('extensions.tools.registry.delegate',action),patch('extensions.tools.registry._execute_upstream',action):
        result=tool.execute(**args)
    if not result.success or action.call_count!=1:raise ValueError('simulated dispatch failed')


class OfflineClient:
    def __init__(self,execution,emit):self.last_metrics={}
    def generate(self,*args,**kwargs):return '{"final_answer":"Audit complete."}'


def queued(manager,client,name,target):
    calls=[]
    local=target in ('native_react','simple','react')
    def create(actual,*args,**kwargs):
        if actual!=target:raise ValueError('wrong agent')
        if local:
            agent=_create_agent(actual,*args,**kwargs)
            run=agent.run
        else:
            run=lambda *a,**kw:SimpleNamespace(content='Audit complete.',turns=1,metadata={},tool_results=[])
        def record(*args,**kwargs):
            calls.append(actual)
            return run(*args,**kwargs)
        return SimpleNamespace(run=record)
    with patch('extensions.agents.manager._create_agent',create):
        response=client.post('/api/tasks',json=dict(agent=name,private=name not in CLOUD_DIRECT_AGENTS,prompt='Describe a blue triangle.'))
        if response.status_code!=202:raise ValueError('agent submission failed')
        row=response.json()
        deadline=time.monotonic()+10
        while row['id'] in manager.executions and time.monotonic()<deadline:time.sleep(.01)
        task=client.get('/api/tasks/'+row['id']).json()
        if calls!=[target] or task['state']!='completed' or 'Audit complete.' not in task['result']:
            raise ValueError('agent queue failed')
    return 'API + queue + real agent, simulated inference' if local else 'API + queue + simulated runtime'


def audit():
    settings=load_settings()
    store=Store()
    live=request('tools')
    agents=set(request('agents')['agents'])-{'auto'}
    rows={row['name']:row for row in live}
    report={'checked_utc':datetime.now(timezone.utc).isoformat(),'tools':{},'agents':{},
            'scope':'Schema and permission checks, isolated dispatch, queued agent runs and selected read-only calls. No live external actions.'}
    failures=[]
    engine=AdaptiveEngine(private=True)
    samples={'system_resources':{},'model_inventory':{},'service_inventory':{},'process_inventory':{},
             'knowledge_search':{'query':'Adaptive'},'calculator':{'expression':'12+7'}}
    if len(live)!=len(rows):failures.append('duplicate registry name')
    for name in sorted(set(expand_allowlist(settings.allowlist))|set(rows)):
        try:
            item=rows[name]
            Draft202012Validator.check_schema(item['parameters'])
            if name in UPSTREAM_INTERNAL_TOOLS and name not in CATALOG:
                if item['category']!='internal' or not callable(_instantiate_upstream(name).execute):
                    raise ValueError('invalid internal interface')
                if OpenJarvisToolRun(Execution(),lambda _:None,engine,(name,)).execute(tool_name=name,arguments={}).success:
                    raise ValueError('internal tool exposed')
                status='internal access denied'
            else:
                execution=Execution()
                tools=make_tools([name],execution,lambda _:None,store,engine)
                if not tools and not item.get('enabled'):
                    report['tools'][name]='disabled'
                    continue
                tool,=tools
                if tool.spec.name!=name or not callable(tool.execute):
                    raise ValueError('interface mismatch')
                if name.startswith('ankit_') and not callable(tool.source.handler):
                    raise ValueError('missing handler')
                seen=[]
                execution.permission=lambda invoked:seen.append(invoked) or False
                if tool.execute().success or seen!=[name]:
                    raise ValueError('permission denial failed')
                simulate(make_tools([name],Execution(),lambda _:None,store,engine)[0],item['parameters'])
                status='simulated dispatch + denial'
                if name in samples:
                    allowed=make_tools([name],Execution(),lambda _:None,store,engine)[0]
                    result=allowed.execute(**samples[name])
                    if not result.success or not result.content:raise ValueError('read-only call failed')
                    status='read-only execution + denial'
            report['tools'][name]=status
        except Exception as exc:
            print(name,'tool check failed',type(exc).__name__,str(exc)[:100] if type(exc) is ValueError else '')
            failures.append(name)
            report['tools'][name]='failed: '+type(exc).__name__
    with tempfile.TemporaryDirectory() as folder:
        manager=TaskManager(store=Store(Path(folder)/'audit.db'),settings=Settings(allowlist=()),client_factory=OfflineClient)
        try:
            with TestClient(create_app(manager,'isolated-audit'),base_url='http://127.0.0.1:8765',
                            headers={'authorization':'Bearer isolated-audit'}) as client:
                audit_agents(manager,client,agents,report,failures,engine,settings,store)
        finally:manager.close()
    report['failures']=failures
    output=ROOT/'data/registry-audit.json'
    output.write_text(json.dumps(report,indent=2),encoding='utf8')
    for section in ('tools','agents'):
        print(section,len(report[section]),dict(Counter(report[section].values())))
    print('Failures:',failures[:12])
    return int(bool(failures))


def audit_agents(manager,client,agents,report,failures,engine,settings,store):
    for name in sorted(agents | (set(available_agents())-{'auto'})):
        try:
            if name not in agents:raise ValueError('missing live agent')
            profile=PROFILES.get(name)
            if profile:
                re.compile(profile.triggers)
                if not profile.focus or profile.mode not in ('fast','balanced','smart','coding'):raise ValueError('profile')
            target='native_react' if profile else name
            factory=AgentRegistry.get(target)
            if not callable(factory.run):raise ValueError('missing run')
            # Bind the exact manager arguments against the real signature. External
            # runtimes may start processes or contact providers inside constructors.
            _,kwargs=_agent_binding(target,engine,settings,Execution(),lambda _:None,(),store,lambda _:False)
            inspect.signature(factory).bind(**kwargs)
            inspect.signature(factory.run).bind(None,'Describe a blue triangle.',context=None)
            report['agents'][name]=queued(manager,client,name,target)
        except Exception as exc:
            failures.append(name)
            report['agents'][name]='failed: '+type(exc).__name__


if __name__=='__main__':
    raise SystemExit(audit())
