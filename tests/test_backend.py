import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from bridge.api import create_app
from bridge.settings import Settings
from extensions.agents.manager import TaskManager, public_answer
from extensions.engines.openjarvis_engine import stop_worker
from extensions.memory.store import Store
from extensions.security.execution import Execution, BudgetExceeded
from extensions.security.token import local_token
from extensions.tools.registry import CATALOG, make_tools


class ScriptedClient:
    replies = []
    received = []
    def __init__(self, execution, emit):
        self.execution,self.emit = execution,emit
        self.last_metrics = {}
    def generate(self, prompt, mode, tokens, private, selected_model=None, messages=None):
        self.execution.check()
        self.received.append({'private':private,'messages':messages,'model':selected_model})
        return self.replies.pop(0)


class WaitingClient(ScriptedClient):
    entered = threading.Event()
    def generate(self, *args, **kwargs):
        self.entered.set()
        while True:
            self.execution.check()
            time.sleep(.01)


class BackendTests(unittest.TestCase):
    def test_empty_web_search_retries_with_usable_sources(self):
        from unittest.mock import Mock
        from openjarvis.core.types import ToolResult
        from extensions.tools.registry import _execute_upstream
        source=Mock()
        source.execute.return_value=ToolResult(tool_name='web_search',content='No results',success=False)
        with patch('ddgs.DDGS') as search:
            search.return_value.text.return_value=[{'title':'Scores','href':'https://example.com/scores','body':'Updated result'}]
            result=_execute_upstream(source,'web_search',{'query':'current cricket scores'},None)
            self.assertTrue(result.success)
            self.assertIn('Source: https://example.com/scores',result.content)
            self.assertEqual(search.return_value.text.call_args.kwargs['backend'],'bing')

    def test_failed_url_fetch_does_not_send_url_to_search_engine(self):
        from unittest.mock import Mock
        from openjarvis.core.types import ToolResult
        from extensions.tools.registry import _execute_upstream
        source=Mock()
        source.execute.return_value=ToolResult(tool_name='web_search',content='Fetch failed',success=False)
        with patch('ddgs.DDGS') as search:
            result=_execute_upstream(source,'web_search',{'query':'https://example.com/document'},None)
            self.assertFalse(result.success)
            search.assert_not_called()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = Store(Path(self.temp.name)/'assistant.db')
        self.manager = None
        ScriptedClient.received = []
        ScriptedClient.replies = []

    def tearDown(self):
        if self.manager: self.manager.close()
        self.temp.cleanup()

    def start(self, factory=ScriptedClient, **settings):
        self.manager = TaskManager(store=self.store,settings=Settings(**settings),client_factory=factory)
        return self.manager

    def wait(self, task):
        deadline = time.monotonic()+10
        while time.monotonic()<deadline:
            current = self.store.task(task['id'])
            if current['state'] in ('completed','failed','cancelled'): return current
            time.sleep(.01)
        self.fail('Task did not reach a terminal state')

    def test_agent_git_approval_precedes_dispatch(self):
        from types import SimpleNamespace
        from extensions.tools.registry import _instantiate_upstream
        manager=self.start(allowlist=('openjarvis_all',))
        manager.desktop.configure('adaptive','full',[])
        with patch.object(type(_instantiate_upstream('shell_exec')),'execute',
                          return_value=SimpleNamespace(success=True,content='Simulated')) as dispatch:
            for command,spoken,approval in (('git pull',True,None),('git clone ./sample',False,None),
                                             ('git push',True,False),('git commit -m test',False,True)):
                dispatch.reset_mock()
                ScriptedClient.replies=[json.dumps({'action':'shell_exec','action_input':{'command':command}}),
                                        '{"final_answer":"Done."}']
                task=manager.submit({'agent':'native_react','prompt':'Use the shell_exec tool for a command.',
                                     'private':True,'spoken':spoken})
                if approval is not None:
                    for _ in range(300):
                        with manager.lock:
                            pending=list(manager.approvals.items())
                        if pending:break
                        time.sleep(.01)
                    self.assertTrue(pending)
                    dispatch.assert_not_called()
                    ident,entry=pending[0]
                    self.assertIn(command,entry['prompt'])
                    self.assertTrue(manager.resolve_approval(task['id'],ident,approval))
                result=self.wait(task)
                if approval is False:
                    dispatch.assert_not_called()
                else:
                    self.assertEqual(result['state'],'completed',result.get('error'))
                    dispatch.assert_called_once_with(command=command)

    def test_native_openjarvis_executes_tool_and_persists_only_final(self):
        ScriptedClient.replies = ['{"action":"system_resources","action_input":{}}',
                                 '{"final_answer":"Measured the system resources."}']
        manager = self.start()
        with patch.dict(CATALOG, {'system_resources':('Measure resources', lambda:{'ram_gib':1.5})}):
            task = self.wait(manager.submit({'prompt':'Show RAM','private':True}))
        self.assertEqual(task['state'],'completed',task)
        self.assertEqual(task['result'],'Measured the system resources.')
        events = self.store.events()
        self.assertIn('tool.completed',[e['type'] for e in events])
        self.assertNotIn('Thought',json.dumps(events))
        history = self.store.history(task['session_id'],20)
        self.assertEqual(len(history),2)
        self.assertEqual(history[1]['role'],'assistant')
        self.assertEqual(ScriptedClient.received[0]['messages'][0]['role'],'system')

    def test_unknown_tool_cannot_execute(self):
        ScriptedClient.replies = ['{"action":"shell_exec","action_input":{"command":"whoami"}}',
                                 '{"final_answer":"Tool was denied."}']
        task = self.wait(self.start().submit({'prompt':'Run a shell','private':True}))
        self.assertEqual(task['state'],'failed')

    def test_baseline_and_llm_use_managed_private_worker(self):
        from extensions.engines.openjarvis_engine import AdaptiveEngine
        ScriptedClient.replies=['BLUE','GREEN']
        manager=self.start(allowlist=())
        row=self.wait(manager.submit({'agent':'baseline_local','prompt':'Reply BLUE','private':True}))
        self.assertEqual((row['state'],row['result']),('completed','BLUE'))
        execution=Execution()
        engine=AdaptiveEngine(private=True,client=ScriptedClient(execution,lambda _:None))
        tool,=make_tools(['llm'],execution,lambda _:None,self.store,engine)
        self.assertEqual(tool.execute(prompt='Reply GREEN').content,'GREEN')
        self.assertEqual([r['private'] for r in ScriptedClient.received],[True,True])

    def test_memory_and_graph_survive_separate_dispatches(self):
        from extensions.tools.registry import OpenJarvisToolRun
        def dispatch(tool_id,**arguments):
            runner=OpenJarvisToolRun(Execution(),lambda _:None,None,(tool_id,),self.store)
            return runner.execute(tool_name=tool_id,arguments=arguments)
        with patch.object(self.store,'_embed',return_value=None):
            self.assertTrue(dispatch('memory_store',content='Fixture cobalt').success)
        for name in ('retrieval','memory_retrieve','memory_search'):
            tool,=make_tools([name],Execution(),lambda _:None,self.store)
            self.assertIn('cobalt',tool.execute(query='cobalt').content)
        self.assertFalse(dispatch('memory_index',path=self.temp.name).success)
        self.assertTrue(dispatch('kg_add_entity',entity_id='one',entity_type='color',name='cobalt').success)
        self.assertIn('cobalt',dispatch('kg_query',entity_type='color').content)

    def test_runbook_respects_disabled_and_unlisted_steps(self):
        from extensions.tools.registry import AnkitToolAdapter, ankit_registry
        source=ankit_registry()['runbook_run']
        adapter=AnkitToolAdapter(source,Execution(permission=lambda name: name!='ankit_todo_list'),
                                 lambda _:None,('ankit_todo_list','ankit_shell_run'))
        for name in ('todo_list','shell_run','system_status'):
            with self.assertRaises(PermissionError):adapter._check_step(name)

    def test_overview_counts_all_tasks_and_excludes_waiting_from_active(self):
        manager=self.start()
        for state in ('running','planning','pending','failed','cancelled',*(['completed']*100)):
            task=self.store.new_task({'prompt':'test','private':True})
            self.store.state(task['id'],state)
            if state=='running':
                manager.approvals['a']={'task_id':task['id'],'prompt':'Allow?','event':threading.Event()}
        with TestClient(create_app(manager,'test-token'),base_url='http://127.0.0.1:8765') as client:
            data=client.get('/api/tasks/overview',headers={'Authorization':'Bearer test-token'}).json()
            self.assertEqual(data['counts'],dict(total=105,active=1,pending=1,approval=1,
                                                  completed=100,failed=1,cancelled=1))
            self.assertEqual(len(data['tasks']),103)
            self.assertEqual(data['approvals'][0]['approval_id'],'a')
            self.assertNotIn('request',data['tasks'][0])
            manager.approvals.clear()

    def test_usage_exposes_only_reported_key_spending(self):
        from extensions.engines import model_router
        with patch.dict('os.environ',{'ENABLE_CLOUD':'true'}),patch.object(
                model_router,'credential',return_value='test-key'),patch.object(
                model_router,'HTTPSConnection') as connection:
            response=connection.return_value.getresponse.return_value
            response.status=200
            response.read.return_value=b'{"data":{"usage":0,"usage_daily":null,"usage_monthly":0,"label":"secret"}}'
            self.assertEqual(model_router.openrouter_spending(),{'usage':0,'usage_monthly':0})
            response.status=429
            self.assertIsNone(model_router.openrouter_spending())

    def test_invalid_tool_arguments_never_reach_handler(self):
        from unittest.mock import Mock
        handler = Mock(return_value={})
        with patch.dict(CATALOG,{'system_resources':('Measure',handler)}):
            tool = make_tools(['system_resources'],Execution(),lambda e:None)[0]
            result = tool.execute(command='bad')
        self.assertFalse(result.success)
        handler.assert_not_called()

    def test_tool_budget_is_independent_of_model(self):
        execution = Execution(max_tool_calls=1)
        execution.tool()
        with self.assertRaises(BudgetExceeded): execution.tool()

    def test_turn_budget_marks_task_failed(self):
        ScriptedClient.replies = ['{"action":"system_resources","action_input":{}}']
        task = self.wait(self.start(max_turns=1).submit({'prompt':'Show RAM','private':True}))
        self.assertEqual(task['state'],'failed')
        self.assertEqual(task['error'],'Execution budget exceeded')

    def test_cancel_active_task(self):
        WaitingClient.entered.clear()
        manager = self.start(WaitingClient)
        task = manager.submit({'prompt':'wait','private':True})
        self.assertTrue(WaitingClient.entered.wait(5))
        self.assertTrue(manager.cancel(task['id']))
        self.assertEqual(self.wait(task)['state'],'cancelled')

    def test_emergency_stop_disables_new_requests(self):
        manager = self.start()
        manager.emergency_stop()
        with self.assertRaises(RuntimeError): manager.submit({'prompt':'hello'})
        manager.resume()
        ScriptedClient.replies = ['{"final_answer":"Hello"}']
        self.assertEqual(self.wait(manager.submit({'prompt':'hello'}))['state'],'completed')

    def test_private_session_cannot_be_downgraded(self):
        ScriptedClient.replies = ['Hello','Still private']
        manager = self.start()
        first = self.wait(manager.submit({'prompt':'hello','agent':'simple','private':True}))
        second = self.wait(manager.submit({'prompt':'again','agent':'simple','private':False,'session_id':first['session_id']}))
        self.assertEqual(second['state'],'completed')
        self.assertTrue(all(r['private'] for r in ScriptedClient.received))
        conversation = [m for m in ScriptedClient.received[1]['messages'] if m['role']!='system']
        self.assertEqual([m['role'] for m in conversation],['user','assistant','user'])
        self.assertEqual(conversation[0]['content'],'hello')

    def test_recovery_does_not_replay_tasks(self):
        task = self.store.new_task({'prompt':'pending','private':True})
        self.store.recover()
        self.assertEqual(self.store.task(task['id'])['state'],'failed')

    def test_api_auth_origin_host_and_validation(self):
        manager = self.start()
        app = create_app(manager,'test-token')
        headers = {'Authorization':'Bearer test-token'}
        with TestClient(app,base_url='http://127.0.0.1:8765') as client:
            self.assertEqual(client.get('/api/health').status_code,401)
            self.assertEqual(client.get('/api/health',headers=headers).status_code,200)
            self.assertEqual(client.get('/api/health',headers={**headers,'Origin':'https://evil.example'}).status_code,403)
            self.assertEqual(client.get('/api/health',headers={**headers,'Host':'evil.example'}).status_code,403)
            self.assertEqual(client.post('/api/tasks',json={'prompt':'test','shell':'whoami'},headers=headers).status_code,422)
            self.assertEqual(client.post('/api/tasks',json={'prompt':' '},headers=headers).status_code,422)
            self.assertEqual(client.post('/api/tasks',content='x'*33000,headers=headers).status_code,413)
            self.assertEqual(client.get('/openapi.json',headers=headers).status_code,200)
            ScriptedClient.replies = ['{"final_answer":"Hello"}']
            response = client.post('/api/tasks',json={'prompt':'hello'},headers=headers)
            self.assertEqual(response.status_code,202,response.text)
            task = self.wait(response.json())
            self.assertNotIn('request',client.get('/api/tasks/'+task['id'],headers=headers).json())

    def test_api_rate_limit(self):
        app = create_app(self.start(),'test-token')
        with TestClient(app,base_url='http://127.0.0.1:8765') as client:
            for _ in range(120):
                self.assertEqual(client.get('/api/health',headers={'Authorization':'Bearer test-token'}).status_code,200)
            self.assertEqual(client.get('/api/health',headers={'Authorization':'Bearer test-token'}).status_code,429)
            headers={'Authorization':'Bearer test-token'}
            self.assertEqual(client.post('/api/emergency-stop',json={}).status_code,401)
            self.assertTrue(client.post('/api/emergency-stop',json={},headers=headers).json()['execution_disabled'])
            self.assertEqual(client.post('/api/resume',json={},headers=headers).status_code,429)

    def test_ui_launch_ticket_session_and_same_origin(self):
        app = create_app(self.start(),'test-token')
        origin = 'http://127.0.0.1:8765'
        with TestClient(app,base_url=origin) as client:
            self.assertEqual(client.get('/').status_code,200)
            self.assertEqual(client.get('/api/health').status_code,401)
            self.assertEqual(client.post('/api/ui-ticket',headers={'Origin':origin}).status_code,401)
            ticket = client.post('/api/ui-ticket',headers={'Authorization':'Bearer test-token'},json={}).json()['ticket']
            self.assertEqual(client.post('/api/ui-session',json={'ticket':ticket}).status_code,403)
            response = client.post('/api/ui-session',headers={'Origin':origin},json={'ticket':ticket})
            self.assertEqual(response.status_code,200)
            self.assertIn('httponly',response.headers['set-cookie'].lower())
            self.assertEqual(client.get('/api/health').status_code,200)
            self.assertEqual(client.post('/api/ui-session',headers={'Origin':origin},json={'ticket':ticket}).status_code,401)
            self.assertEqual(client.post('/api/emergency-stop',json={},headers={'Origin':'http://localhost:8765'}).status_code,403)
            self.assertEqual(client.post('/api/logout',headers={'Origin':origin},json={}).status_code,200)
            self.assertEqual(client.get('/api/health').status_code,401)

    def test_dpapi_token_roundtrip_without_plaintext_storage(self):
        path = Path(self.temp.name)/'token.dpapi'
        first = local_token(create=True,path=path)
        self.assertEqual(first,local_token(path=path))
        self.assertNotIn(first.encode(),path.read_bytes())

    def test_managed_subprocess_can_be_cancelled(self):
        process = subprocess.Popen([sys.executable,'-c','import time; time.sleep(30)'])
        try: stop_worker(process)
        finally:
            if process.poll() is None: process.kill()
        self.assertIsNotNone(process.poll())

    def test_no_internal_reasoning_in_public_answer(self):
        self.assertEqual(public_answer('<think>private</think>Result'),'Result')
        with self.assertRaises(RuntimeError): public_answer('Thought: private')


if __name__=='__main__': unittest.main()
