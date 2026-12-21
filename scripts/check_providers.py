"""Run synthetic, read-only checks through an isolated agent conversation."""
from pathlib import Path
import json
import tempfile
import time

from bridge.runtime import ROOT
from bridge.settings import Settings
from extensions.agents.manager import TaskManager
from extensions.engines.adaptive_ram import PROVIDERS, configured_model
from extensions.memory.store import Store
from extensions.tools.registry import upstream_names


def check(manager,provider):
    model=configured_model(provider)
    start=time.monotonic()
    task=manager.submit({'prompt':'Use the calculator tool to evaluate 12 times 13. Use calculator exactly once. Give only the number as your final answer.',
                         'agent':'math_solver','mode':'balanced','private':False,'selected_model':provider+'/'+model})
    while time.monotonic()-start<100:
        state=manager.store.task(task['id'])
        if state['state'] in ('completed','failed','cancelled'):break
        time.sleep(.2)
    else:manager.cancel(task['id'])
    events=[json.loads(row['payload']) for row in manager.store.events() if row['task_id']==task['id']]
    engines=[e['engine'] for e in events if e['type']=='model.completed']
    tools=[e['tool'] for e in events if e['type']=='tool.completed']
    return dict(requested=provider,model=model,providers=engines,tools=tools,state=state['state'],
                correct='156' in (state['result'] or ''),seconds=round(time.monotonic()-start,2),
                errors=[e.get('error') or e.get('status') for e in events if e['type'].endswith('failed')])


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        manager=TaskManager(store=Store(Path(d)/'verify.db'),settings=Settings(allowlist=('openjarvis_all',),max_turns=4))
        try:
            with manager.store.connect() as db:
                db.executemany('INSERT INTO skill_settings VALUES (?,0,?)',
                               [(name,time.time()) for name in upstream_names() if name!='calculator'])
            results=[]
            for provider in PROVIDERS:
                row=check(manager,provider)
                results.append(row)
                print(row,flush=True)
            (ROOT/'data'/'provider-checks.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
        finally:manager.close()
