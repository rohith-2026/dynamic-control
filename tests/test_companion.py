import json
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from bridge.api import create_app
from bridge.contracts import TaskRequest
from extensions.agents.companion import plan_id
from bridge.settings import Settings
from extensions.agents.companion import command,decide,workspace_file,update_setting,run_file
from extensions.agents.manager import TaskManager,short_question
from extensions.memory.store import Store
from extensions.security.execution import Execution,Cancelled


class CompanionTests(unittest.TestCase):
    def setUp(self):
        self.folder=tempfile.TemporaryDirectory()
        self.root=Path(self.folder.name)
        self.store=Store(self.root/'local.db')
        self.manager=TaskManager(store=self.store,settings=Settings(allowlist=('window_action','launch_app','open_url','openjarvis_all','knowledge_search','ankit_all','system_resources')))
        self.controller=self.manager.desktop

    def tearDown(self):
        self.manager.close()
        self.folder.cleanup()

    def run_task(self,prompt,**fields):
        task=self.manager.submit({'prompt':prompt,'private':True,**fields})
        for _ in range(300):
            if task['id'] not in self.manager.executions:break
            time.sleep(.02)
        return self.store.task(task['id'])

    def test_short_local_questions_keep_desktop_requests_on_the_tool_path(self):
        self.assertTrue(short_question('What is the capital of Japan?'))
        for text in ('What is on my screen?', 'Explain this file', 'Open Chrome and type hello',
                     'What is the current time?', 'What is gravity then open Edge'):
            self.assertFalse(short_question(text))

    def test_freefall_voice_and_draft_commands(self):
        self.assertEqual(decide('Hey Jarvis, activate free fall.'),[('freefall','on')])
        self.assertEqual(decide('Stop Freefall!'),[('freefall','off')])
        self.assertEqual(decide('Hey Jarvis, OpenNotePad'),[('app','Notepad')])
        self.assertEqual(decide('OpenNotePad and type hello'),[('app','Notepad'),('input',('','hello'))])
        self.assertFalse(decide('Explain OpenNotePad'))
        self.assertEqual(decide('Please launch Edge and type "Test. Then open Paint"'),
                         [('draft',('msedge','Test. Then open Paint'))])
        self.assertEqual(decide('Open the browser then write Hello, world!'),
                         [('draft',('auto','Hello, world!'))])
        self.assertEqual(decide('Activate Freefall and open Chrome and type Hello'),
                         [('freefall','on'),('draft',('chrome','Hello'))])
        self.assertEqual(decide('open browser and search for train times'),[('search','train times')])
        self.assertFalse(decide('Explain how to activate Freefall'))

    def test_browser_draft_respects_permissions_and_dry_run(self):
        with patch.object(self.controller.drafts,'run',return_value='Verified.') as write:
            self.controller.configure('dry-run','full',[])
            self.assertIn('Preview only',self.run_task('open browser and type hello')['result'])
            self.controller.configure('adaptive','full',['Calculator'])
            self.assertEqual(self.run_task('open chrome and type hello')['state'],'failed')
            self.controller.configure('adaptive','full',[])
            self.store.switch('window_action',False)
            self.assertEqual(self.run_task('open chrome and type hello')['state'],'failed')
            write.assert_not_called()
            self.store.switch('window_action',True)
            self.assertEqual(self.run_task('open chrome and type hello',spoken=True)['result'],'Verified.')
            self.assertEqual(write.call_args.args[1:3],('chrome','hello'))

    def test_desktop_workflows(self):
        self.assertEqual(decide('Tap the Settings button then highlight Reload'),
                         [('invoke','Settings'),('point','Reload')])
        self.assertEqual(decide('Open YouTube in Chrome and identify Rohith profile and play Let Me Down song and adjust the volume to 27'),
                         [('volume','27'),('chrome',('youtube','Let Me Down','Rohith'))])
        self.assertEqual(decide('open note pade'),[('app','Notepad')])
        self.assertEqual(decide('Open the settings and change the wallpaper'),
                         [('settings','Windows Settings'),('wallpaper','Astra Interstellar')])
        self.assertEqual(decide('Open Google and search for Python TypeError'),
                         [('chrome',('google','Python TypeError',''))])
        self.assertEqual(decide('Open VS Code and create a simple HTML file and run it'),[('html','HTML preview')])
        with patch('extensions.tools.desktop_tasks.run') as run:
            self.controller.configure('dry-run','full',[])
            self.assertIn('Preview only',self.run_task('create a simple HTML file')['result'])
            self.controller.configure('adaptive','full',['Windows Audio'])
            self.assertEqual(self.run_task('Set volume to 27 then open Google')['state'],'failed')
            self.controller.configure('adaptive','full',[])
            self.assertEqual(self.run_task('Set volume to 177')['state'],'failed')
            self.store.switch('ankit_volume_set',False)
            self.assertEqual(self.run_task('Set volume to 27')['state'],'failed')
            self.store.switch('open_url',False)
            self.assertEqual(self.run_task('open Google in Chrome')['state'],'failed')
            run.assert_not_called()

    def test_freefall_suggestions_must_be_local_and_unique(self):
        from unittest.mock import Mock
        client=Mock()
        self.manager.client_factory=lambda **_:client
        button=dict(name='Find',kind='Button',bounds=[10,10,40,40])
        controls=[button,dict(name='Password',kind='Button',bounds=[10,10,40,40])]
        with patch('extensions.tools.desktop.desktop_context',return_value={'controls':controls}):
            def match(answer):
                client.generate.return_value=answer
                return self.controller.match_control('test',Execution(),1,'Search')
            self.assertIsNone(match('Submit'))
            self.assertIsNone(match('Password'))
            self.assertEqual(match('Find'),button)
            self.assertTrue(client.generate.call_args.args[3])
            self.assertNotIn('Password',client.generate.call_args.args[0])
            controls.append(button)
            self.assertIsNone(match('Find'))

    def test_freefall_planning_is_constrained(self):
        from extensions.engines.model_router import FREEFALL_MODEL
        from unittest.mock import Mock
        engine=Mock()
        execution=Execution()
        with patch.object(self.controller,'publish'),patch.object(self.manager,'emit'), \
                patch.object(self.manager,'request_approval',return_value=False) as ask:
            plan=lambda text,steps:self.manager.plan_desktop('test',execution,engine,text,steps)
            engine.client.generate.return_value='["open Settings", "set volume to 99"]'
            safe=decide('open settings')
            self.assertEqual(plan('open settings',safe),safe)
            self.assertIn(FREEFALL_MODEL,engine.client.generate.call_args.args)
            engine.client.generate.return_value='["run malicious.py"]'
            self.assertFalse(plan('start a document',[]))
            ask.assert_not_called()
            engine.client.generate.return_value='["open Calculator"]'
            with self.assertRaises(Cancelled):plan('bring up my adding machine',[])
            ask.assert_called_once()

    def test_full_access_plan_runs_routine_steps_only(self):
        from unittest.mock import Mock
        self.controller.configure('adaptive','full',[])
        engine=Mock()
        with patch.object(self.controller,'publish'),patch.object(self.manager,'emit'), \
                patch.object(self.manager,'request_approval',return_value=False) as ask:
            def plan(prompt,lines):
                engine.client.generate.return_value=json.dumps(lines)
                return self.manager.plan_desktop('test',Execution(),engine,prompt,[])
            steps=plan('bring up the calculator and lower volume to 27',['open Calculator','set volume to 27'])
            self.assertEqual([s[0] for s in steps],['app','volume'])
            ask.assert_not_called()
            from extensions.agents.companion import StepFailure
            with self.assertRaises(StepFailure):plan('lower volume to 27',['set volume to 100'])
            with self.assertRaises(StepFailure):plan('open my music',['open Google'])
            with self.assertRaises(StepFailure):plan('show CPU usage',['open Paint'])
            with self.assertRaises(StepFailure):plan('bring up calculator and set volume to 27',['open Calculator'])
            ask.assert_not_called()
            engine.client.generate.side_effect=['["open Calculator"]','["open Calculator","set volume to 27"]']
            self.assertEqual(len(plan('bring up calculator and set volume to 27',[])),2)

    def test_dialer_handoff_requires_explicit_number_and_confirmation(self):
        from extensions.tools.registry import ankit_registry
        self.controller.configure('adaptive','full',[])
        self.assertIn('call_start',ankit_registry())
        with patch('jarvis.host.open_uri') as handoff, \
                patch.object(self.manager,'request_approval',return_value=False) as ask:
            self.assertEqual(self.run_task('call 123')['state'],'failed')
            self.assertEqual(self.run_task('call +1 202 555 0100')['state'],'cancelled')
            handoff.assert_not_called()
            ask.return_value=True
            task=self.run_task('Dial +1 (202) 555-0100',spoken=True)
            handoff.assert_called_once_with('tel:+12025550100')
            self.assertIn('unconfirmed',task['result'])
            self.store.switch('ankit_call_start',False)
            self.assertEqual(self.run_task('Dial +1 202 555 0100')['state'],'failed')
            handoff.assert_called_once()

    def test_recent_event_cursor_preserves_live_events(self):
        for i in range(133):self.store.event(None,{'type':'desktop.progress','reason':str(i)})
        cursor=self.store.recent_event_cursor()
        self.assertEqual(len(self.store.events(cursor)),60)
        self.assertEqual(json.loads(self.store.events(cursor)[-1]['payload'])['reason'],'132')

    def test_provider_call_never_falls_back_to_dialer(self):
        from extensions.tools.registry import ankit_registry
        from unittest.mock import Mock
        self.assertIn('voice_call',ankit_registry())
        self.controller.configure('adaptive','full',[])
        command='Call Casey and say "The meeting is at ten"'
        self.assertEqual(decide(command),[('voice_call',('@Casey','The meeting is at ten'))])
        with patch('extensions.tools.desktop_tasks.contact_number',return_value='+12025550100'), \
                patch('jarvis.call_providers.choose',return_value=None) as choose, \
                patch('extensions.tools.registry.AnkitToolAdapter.execute') as send, \
                patch.object(self.manager,'request_approval',return_value=False) as approve:
            self.assertEqual(self.run_task(command)['state'],'failed')
            choose.return_value=Mock(id='twilio')
            self.assertEqual(self.run_task(command)['state'],'cancelled')
            send.assert_not_called()
            approve.return_value=True
            send.return_value=Mock(success=True,content='{"call_id":"sample"}')
            result=self.run_task(command)
            self.assertIn('unconfirmed',result['result'])
            send.assert_called_once_with(phone='+12025550100',message='The meeting is at ten',provider='twilio')
            events=[r['type'] for r in self.store.events() if r['task_id']==result['id']]
            self.assertIn('desktop.dispatched',events)
            self.assertNotIn('desktop.verified',events)

    def test_html_preview_is_new_and_requires_editor_verification(self):
        self.controller.configure('adaptive','full',[])
        prompt='Open VS Code and create a website and preview it'
        folder=self.root/'version'
        (folder/'dist').mkdir(parents=True)
        preview=folder/'dist/index.html'
        preview.write_text('<title>Test</title>')
        with patch('extensions.tools.site_builder.run',return_value=folder) as generate, \
             patch('extensions.agents.companion.editor',return_value=False) as editor, \
             patch('extensions.tools.desktop_tasks.chrome',return_value=(12,34)) as browser:
            self.assertEqual(self.run_task(prompt)['state'],'failed')
            browser.assert_not_called()
            editor.assert_called_once_with(folder)
            editor.return_value=True
            self.assertEqual(self.run_task(prompt,spoken=True)['state'],'completed')
            self.assertEqual(generate.call_args.args[2],prompt)
            self.assertEqual(browser.call_args.args[0],preview.as_uri())

    def test_project_request_never_silently_uses_missing_files(self):
        self.controller.configure('adaptive','full',[])
        with patch('extensions.tools.site_builder.run') as generate:
            result=self.run_task('Open VS Code and generate a website using my files',spoken=True)
            self.assertIn('Website source folder',result['error'])
            generate.assert_not_called()

    def test_chrome_ambiguous_profile_stops_before_volume_change(self):
        from extensions.tools import desktop_tasks
        self.controller.configure('adaptive','full',[])
        with patch.object(desktop_tasks,'chrome_profile',side_effect=desktop_tasks.Blocked('Ambiguous profile')), \
             patch.object(desktop_tasks,'run') as run:
            task=self.run_task('Use Rohith profile and play my song and adjust volume to 27')
            self.assertEqual(task['state'],'failed')
            self.assertEqual(task['error'],'Ambiguous profile')
            run.assert_not_called()

    def test_freefall_stop_and_local_routing(self):
        self.controller.configure('adaptive','full',[])
        with patch.object(self.controller.freefall,'start') as start,patch.object(self.controller.freefall,'stop') as stop:
            task=self.run_task('activate freefall',spoken=True)
            self.assertEqual(task['state'],'completed')
            start.assert_called_once()
            self.manager.emergency_stop()
            stop.assert_called_once()

    def test_resume_skips_verified_steps(self):
        self.controller.configure('adaptive','full',[])
        prompt='open VS Code then calculate 12 + 7'
        task=self.store.new_task(TaskRequest(prompt=prompt,private=True,agent='native_react').model_dump())
        key=task['id']
        self.store.checkpoint(key,plan_id(decide(prompt)),2,['Opened VS Code.'])
        self.store.recover()
        row=self.store.task_overview()[1][0]
        self.assertEqual((row['steps_done'],row['step_count'],row['state']),(1,2,'failed'))
        with patch('extensions.tools.registry.open_installed_app') as launch:
            self.manager.resume_task(key)
            with self.assertRaises(RuntimeError):self.manager.resume_task(key)
            for _ in range(300):
                if key not in self.manager.executions:break
                time.sleep(.02)
            launch.assert_not_called()
        result=self.store.task(key)
        self.assertEqual(result['state'],'completed',result['error'])
        self.assertIn('19',result['result'])
        self.assertIn('Opened VS Code.',result['result'])
        self.assertEqual(self.store.progress(key)['completed'],2)

    def test_resume_requires_fresh_target_after_restart(self):
        self.controller.configure('adaptive','full',[])
        prompt='calculate 12 + 7 then switch to VS Code then move mouse to center'
        steps=decide(prompt)
        self.assertEqual(len(steps),3)
        task=TaskRequest(prompt=prompt,private=True,agent='native_react').model_dump()
        key=self.store.new_task(task)['id']
        self.store.checkpoint(key,plan_id(steps),3,['19','Focused.'])
        self.store.recover()
        with self.assertRaises(RuntimeError):self.manager.resume_task(key)
        key=self.store.new_task(task)['id']
        self.store.checkpoint(key,plan_id(steps),3,['19'])
        self.store.recover()
        with patch('extensions.tools.desktop.window_action',return_value={'target_ref':(50,60),'verified':True}) as focus,patch.object(
                self.controller,'control',return_value='Moved.') as control:
            self.manager.resume_task(key)
            for _ in range(300):
                if key not in self.manager.executions:break
                time.sleep(.02)
            row=self.store.task(key)
            self.assertEqual(row['state'],'completed',row['error'])
            focus.assert_called_once()
            self.assertEqual(control.call_args.args[3],(50,60))

    def test_resume_blocks_uncertain_or_changed_actions(self):
        self.controller.configure('adaptive','full',[])
        prompt='open VS Code then calculate 12 + 7'
        for uncertain,changed in ((True,False),(False,True)):
            key=self.store.new_task(TaskRequest(prompt=prompt,private=True).model_dump())['id']
            self.store.checkpoint(key,'changed' if changed else plan_id(decide(prompt)),2,[],uncertain)
            self.store.recover()
            with self.assertRaises(RuntimeError):self.manager.resume_task(key)
            self.assertNotIn(key,self.manager.executions)
        key=self.store.new_task(TaskRequest(prompt=prompt,private=True).model_dump())['id']
        self.store.checkpoint(key,plan_id(decide(prompt)),2,['Opened.','19'])
        self.store.recover()
        self.assertEqual(self.store.task(key)['result'],'Opened. 19')
        with self.assertRaises(RuntimeError):self.manager.resume_task(key)

    def test_keys_never_reach_task_history(self):
        for prefix in ('sk-or-v1-','nvapi-','AIza','AQ.','set NVIDIA_API_KEY to '):
            with self.assertRaises(ValueError):self.manager.submit({'prompt':prefix+'x'*30})
        self.assertFalse(self.store.tasks())

    def test_parser_keyboard_gate(self):
        step=decide('next tab')[0]
        self.assertEqual(next(command(step[1],800,600,(200,200)))[1],'allow')
        with self.assertRaises(PermissionError):
            list(command(decide('press ctrl+shift+delete')[0][1],800,600,(5,5)))
        self.assertEqual(decide('run this file'),[('run','@active')])
        self.assertEqual(decide('Open env file'),[('editor','.env')])

    def test_web_routes_and_permissions(self):
        self.assertEqual(decide('open google.com'),[('website','https://google.com')])
        self.assertEqual(decide('open hello.py'),[('editor','hello.py')])
        for value in ('https://x@example.com','http://127.0.0.1','https://localhost','http://[::1]'):
            with self.assertRaises(ValueError):decide('open '+value)
        self.controller.configure('drive','full',[])
        with patch('webbrowser.open',return_value=True) as launch,patch.object(self.manager,'request_approval',return_value=False) as ask, \
                patch('extensions.tools.desktop.verify_destination',return_value=(5,6)) as verify:
            self.assertEqual(self.run_task('open YouTube')['state'],'completed')
            verify.assert_called_once_with('website','https://www.youtube.com')
            launch.assert_called_once_with('https://www.youtube.com',new=2)
            ask.assert_not_called()
            self.assertEqual(self.run_task('open https://example.com/path',spoken=True)['state'],'completed')
            ask.assert_not_called()
            self.controller.configure('drive','partial',[])
            self.assertEqual(self.run_task('open github.com')['state'],'cancelled')
            self.controller.configure('drive','full',[])
            self.store.switch('open_url',False)
            self.assertEqual(self.run_task('open github.com')['state'],'failed')
            self.assertEqual(launch.call_count,2)

    def test_direct_search(self):
        self.controller.configure('drive','full',[])
        with patch('extensions.tools.registry.make_tools') as make:
            tool=make.return_value.__getitem__.return_value
            tool.execute.return_value.content='sample search result'
            task=self.run_task('search the web for Python tutorials')
            self.assertIn('sample search result',task['result'])
            tool.execute.assert_called_once_with(query='Python tutorials',max_results=4)

    def test_adaptive_preview_and_open(self):
        self.controller.configure('adaptive','full',[])
        with patch('extensions.tools.registry.resolve_app',return_value={'name':'Calculator'}),patch(
                'extensions.tools.registry.open_installed_app') as launch,patch(
                'extensions.agents.companion.verify_launch',return_value='Opened Calculator.'),patch.object(
                self.manager,'request_approval',return_value=False) as ask:
            self.assertIn('Preview only',self.run_task('Preview open Calculator then open browser')['result'])
            launch.assert_not_called()
            task=self.run_task('Hey Jarvis, open Calculator',observations='Open something else')
            self.assertEqual(task['result'],'Opened Calculator.')
            launch.assert_called_once_with('Calculator')
            ask.assert_not_called()

    def test_retarget_after_launch_and_stop_if_unverified(self):
        self.controller.configure('adaptive','full',[])
        def verified(target,execution,data):
            data['target_ref']=(3,4)
            return 'Opened Notepad.'
        with patch('extensions.tools.registry.resolve_app',return_value={'name':'Notepad'}),patch(
                'extensions.tools.registry.open_installed_app') as launch,patch(
                'extensions.agents.companion.verify_launch',side_effect=verified) as verify,patch.object(
                self.controller,'control',return_value='Highlighted Search.') as control:
            row=self.run_task('open notepad, then highlight Search',window_ref='(1, 2)')
            self.assertEqual(row['state'],'completed')
            self.assertEqual(control.call_args.args[3],(3,4))
            verify.side_effect=None
            verify.return_value='Window unverified.'
            row=self.run_task('open notepad then click Search then open calculator',window_ref='(1, 2)')
            self.assertEqual(row['state'],'failed')
            self.assertIn('verify the new window',row['error'])
            self.assertEqual(control.call_count,1)
            self.assertEqual(launch.call_count,2)

    def test_offline_chain_and_focus(self):
        self.controller.configure('adaptive','full',[])
        with patch.object(self.manager,'request_approval',return_value=False) as ask,patch(
                'extensions.tools.desktop.window_action',return_value={'target_ref':(50,60),'verified':True}) as focus,patch.object(
                self.controller,'control',return_value='Moved.') as control:
            row=self.run_task('calculate 12 + 7 then check CPU usage then switch to VS Code then move mouse to center')
            self.assertEqual(row['state'],'completed')
            self.assertIn('19',row['result'])
            self.assertIn('CPU',row['result'])
            focus.assert_called_once_with('code.exe','focus')
            self.assertEqual(control.call_args.args[3],(50,60))
            ask.assert_not_called()

    def test_preflight_rejects_disabled_later_step(self):
        self.controller.configure('adaptive','full',[])
        self.store.switch('window_action',False)
        with patch('extensions.tools.registry.open_browser_url') as browser:
            row=self.run_task('open github.com then highlight Search')
            self.assertEqual(row['error'],'Skill disabled')
            browser.assert_not_called()
            row=self.run_task(' then '.join(['open github.com']*7))
            self.assertIn('six steps',row['error'])
            browser.assert_not_called()

    def test_full_access_nested_approval_checks_permission(self):
        self.controller.configure('adaptive','full',[])
        task=self.run_task('preview show available models')
        allowed="Allow execution of tool 'openjarvis_tool_run' with args {'tool_name':'ankit_model_list','arguments':{'limit':5}}?"
        self.assertTrue(self.manager.request_approval(task['id'],allowed,Execution(),timeout=0))
        self.assertTrue(self.manager.request_approval(task['id'],allowed,Execution(delegated=True),timeout=0))
        self.store.switch('ankit_model_list',False)
        for rejected in (allowed,allowed.replace('model_list','unknown_tool'),allowed.replace('arguments','other')):
            self.assertFalse(self.manager.request_approval(task['id'],rejected,Execution(),timeout=0))

    def test_full_access_git_policy(self):
        self.controller.configure('adaptive','full',[])
        task=self.run_task('preview show available models',spoken=True)
        def allowed(tool,args,delegated=False):
            prompt=f"Allow execution of tool '{tool}' with args {args}?"
            return self.manager.request_approval(task['id'],prompt,Execution(delegated=delegated),timeout=0)
        for command in ('git pull --rebase','git clone https://example.invalid/project','git status','git log'):
            self.assertTrue(allowed('shell_exec',{'command':command}))
        self.assertTrue(allowed('ankit_agent_create',{'name':'Test','goal':'List models'}))
        self.assertFalse(allowed('git_commit',{'message':'test'}))
        for command in ('git push origin main','git commit -m test','git pull && git push',
                        'git -C "My Repo" commit --amend',r'& "C:\Git\bin\git.exe" push'):
            self.assertFalse(allowed('ankit_shell_run',{'command':command}))
            self.assertFalse(allowed('openjarvis_tool_run',{'tool_name':'shell_exec',
                                   'arguments':{'command':command}},delegated=True))
        self.assertFalse(allowed('openjarvis_tool_run',{'tool_name':'git_commit','arguments':{}}))
        self.controller.configure('adaptive','partial',[])
        self.assertFalse(allowed('shell_exec',{'command':'git pull'}))
        self.controller.configure('observe','full',[])
        self.assertFalse(allowed('shell_exec',{'command':'git pull'}))

    def test_offline_retrieval_without_model_or_stale_results(self):
        self.controller.configure('adaptive','full',[])
        with patch.object(self.store,'_embed',return_value=None):
            entry=self.store.index_document('guide.txt','Calibration uses the blue setting.')
            with patch('extensions.agents.manager._create_agent') as create:
                create.return_value.run.side_effect=RuntimeError('Inference unavailable; check provider health and resource eligibility')
                task=self.run_task('what do my documents say about calibration?')
                self.assertEqual(task['state'],'completed')
                self.assertIn('guide.txt',task['result'])
                self.assertIn('blue setting',task['result'])
            self.store.delete_document(entry['id'])
            self.assertFalse(self.store.search_knowledge('calibration'))

    def test_vector_cache_only_reuses_success(self):
        with patch.object(self.store,'_embed',side_effect=[None,[b'first']]) as embed:
            self.assertIsNone(self.store._query_vector('hello'))
            self.assertEqual(self.store._query_vector('hello'),[b'first'])
            self.assertEqual(self.store._query_vector('hello'),[b'first'])
            self.assertEqual(embed.call_count,2)

    def test_selected_item_and_changed_selection(self):
        path=self.root/'sample.txt'
        path.write_text('sample')
        self.controller.configure('adaptive','full',[])
        with patch('extensions.agents.companion.window',return_value=('explorer.exe','Files',(0,0,800,600))),patch(
                'extensions.agents.companion.selected_item',return_value=(str(path),False)) as selected,patch(
                'extensions.agents.companion.editor',return_value=True) as editor:
            self.assertEqual(self.run_task('open that',window_ref='(1, 2)')['state'],'completed')
            editor.assert_called_once_with(path.resolve())
            selected.side_effect=[(str(path),False),('another.txt',False)]
            self.assertEqual(self.run_task('open it',window_ref='(1, 2)')['error'],'Selection changed')
            self.assertEqual(editor.call_count,1)
        self.assertIn('Select a file',self.run_task('run that')['error'])

    def test_real_python_output_and_failure_diagnostics(self):
        path=self.root/'sample.py'
        events=[]
        path.write_text('print("n"*90000)\nprint("private message")\nraise ValueError("private error")')
        from extensions.agents.companion import StepFailure
        with self.assertRaisesRegex(StepFailure,'ValueError at line 3') as exc:
            run_file(path,Execution(),events.append)
        self.assertIn('Python exit 1',events[-1])
        self.assertNotIn('private',str(events)+str(exc.exception))

    def test_script_approval_checks_current_contents_for_git(self):
        path=self.root/'example.py'
        path.write_text('print(42)')
        self.controller.configure('adaptive','full',[])
        with patch.object(self.manager,'request_approval',return_value=False) as ask,patch(
                'extensions.agents.companion.run_file',return_value=0) as run:
            first=self.run_task('run '+str(path))
            self.assertEqual(first['state'],'completed')
            ask.assert_not_called()
            path.write_text("import subprocess\nsubprocess.run(['git','push'])")
            self.assertEqual(self.run_task('run '+str(path),session_id=first['session_id'])['state'],'cancelled')
            ask.assert_called_once()
            run.assert_called_once()

    def test_adaptive_list_and_local_knowledge(self):
        self.controller.configure('adaptive','full',[])
        with patch.object(self.store,'_embed',return_value=None):
            self.store.index_document('guide.txt','Calibration uses the blue setting.')
            task=self.run_task('search my knowledge base for calibration')
            self.assertIn('guide.txt',task['result'])
            self.assertIn('blue setting',task['result'])
        self.assertIn('local.db',self.run_task('list files in '+str(self.root))['result'])
        self.store.switch('knowledge_search',False)
        self.assertEqual(self.run_task('search knowledge base for calibration')['state'],'failed')

    def test_adaptive_observation_and_pointer(self):
        self.controller.configure('adaptive','full',[])
        with patch('win32gui.IsWindowEnabled',return_value=True) as enabled,patch(
                'extensions.agents.companion.window',return_value=('notes.exe','Notes',(0,0,800,600))),patch(
                'extensions.tools.desktop.desktop_context',return_value={'controls':[{'name':'Search'}]}),patch(
                'win32gui.GetForegroundWindow',return_value=1),patch('win32api.SetCursorPos') as move,patch(
                'win32api.GetCursorPos',return_value=(400,300)):
            task=self.run_task('observe this window then move the pointer to center',window_ref='(1, 2)')
            self.assertIn('Search',task['result'])
            move.assert_called_once_with((400,300))
            self.assertIn('Pointer moved',task['result'])
            enabled.return_value=False
            blocked=self.run_task('move the pointer to center',window_ref='(1, 2)')
            self.assertIn('dialog',blocked['error'])
            move.assert_called_once()

    def test_full_status_approval(self):
        self.controller.configure('adaptive','full',[])
        task=self.run_task('preview list running processes')
        for name in ('ankit_process_list','ankit_verify_last_action'):
            prompt="Allow execution of tool '"+name+"' with args {}?"
            self.assertTrue(self.manager.request_approval(task['id'],prompt,Execution(),timeout=0))
            self.assertTrue(self.manager.request_approval(task['id'],prompt,Execution(delegated=True),timeout=0))

    def test_full_drive_paths(self):
        path=self.root/'sample file.py'
        path.write_text('print(1)')
        self.assertEqual(decide(f'run "{path}"'),[('run',str(path))])
        self.assertEqual(workspace_file(str(path),full=True),path.resolve())
        with self.assertRaises(PermissionError):workspace_file(str(path))
        with self.assertRaises((PermissionError,ValueError)):workspace_file(r'\\server\share\file.py',full=True)
        self.controller.configure('drive','full',[])
        with patch('extensions.agents.companion.editor',return_value=True) as edit,patch('os.startfile',create=True) as show:
            self.assertEqual(self.run_task(f'open {path} in VS Code')['state'],'completed')
            edit.assert_called_once_with(path.resolve())
            with patch('extensions.tools.desktop.verify_destination',side_effect=[(5,6),None]):
                self.assertEqual(self.run_task(f'open folder {self.root}')['state'],'completed')
                show.assert_called_once_with(str(self.root.resolve()),'explore')
                self.assertEqual(self.run_task(f'open folder {self.root}')['state'],'failed')

    def test_incremental_planner_never_dispatches_unrequested_lines(self):
        from extensions.agents.companion import StreamPlan
        planner=StreamPlan('open Calculator then next tab')
        self.assertEqual(list(planner.feed('open "Calc')),[])
        self.assertEqual(list(planner.feed('ulator"\n')),['open Calculator'])
        with self.assertRaises(ValueError):list(planner.feed('open "PowerShell"\n'))

    def test_native_tool_stream_validates_arguments_and_name(self):
        from extensions.engines.model_router import _stream_answer
        def part(name,args):
            fn={'name':name,'arguments':args}
            return ('data: '+json.dumps({'choices':[{'delta':{'tool_calls':[{'function':fn}]}}]})).encode()
        stream=[part('test_status','{'),part('','}'),b'data: [DONE]']
        answer,_=_stream_answer(stream,lambda _:None,allowed={'test_status'})
        self.assertEqual(json.loads(answer),{'action':'test_status','action_input':{}})
        with self.assertRaises(ValueError):_stream_answer(stream,lambda _:None,allowed={'different'})
        with self.assertRaises(RuntimeError):_stream_answer(stream[:-1],lambda _:None,allowed={'test_status'})

    def test_websocket_and_modes(self):
        with TestClient(create_app(self.manager,'unit'),base_url='http://127.0.0.1:8765',
                        headers={'Authorization':'Bearer unit'}) as client:
            with client.websocket_connect('ws://127.0.0.1:8765/v1/session') as ws:
                ws.send_json({'type':'decide','data':{'prompt':'next tab'}})
                self.assertEqual(ws.receive_json()['data']['lane'],'instant')
            for mode in ('observe','dry-run','guide','background'):
                policy={'access':'full','mode':mode,'apps':[]}
                self.assertEqual(client.post('/api/desktop/policy',json=policy).json(),policy)
                with patch('extensions.tools.registry.open_installed_app') as launch:
                    self.assertEqual(self.run_task('open calculator')['state'],'completed')
                    launch.assert_not_called()
            self.assertEqual(client.post('/api/desktop/pause',json={}).json(),{'paused':True})
            with self.assertRaises(RuntimeError):self.manager.submit({'prompt':'open calculator'})
            self.manager.resume()

    def test_script_sandbox_and_status(self):
        path=self.root/'example.py'
        path.write_text('print(42)')
        with patch('extensions.agents.companion.ROOT',self.root):
            self.assertEqual(workspace_file('example.py'),path.resolve())
            with self.assertRaises(ValueError):workspace_file('../outside.py')
            self.assertEqual(run_file(path,Execution()),0)
            self.controller.configure('drive','full',['code.exe'])
            self.assertEqual(self.run_task('run example.py')['state'],'failed')

    def test_private_edit_approval_and_redaction(self):
        path=self.root/'.env'
        path.write_bytes(b'DEBUG=off\r\nOTHER=unaffected\r\n')
        self.controller.configure('drive','partial',[])
        with patch('extensions.agents.companion.ROOT',self.root),patch.object(
                self.manager,'request_approval',return_value=False) as ask:
            task=self.run_task('set DEBUG to newvalue in .env')
            self.assertEqual(task['state'],'cancelled')
            self.assertEqual(ask.call_count,1)
            self.assertNotIn('newvalue',json.dumps(task)+json.dumps(self.store.events()))
            original=path.read_bytes()
            self.assertTrue(update_setting(path,'DEBUG','on',original))
            self.assertEqual(path.read_bytes(),b'DEBUG=on\r\nOTHER=unaffected\r\n')
            with self.assertRaises(RuntimeError):update_setting(path,'DEBUG','off',original)

    def test_full_respects_disabled_skills_and_takeover(self):
        self.controller.configure('drive','full',[])
        self.store.switch('window_action',False)
        with patch('extensions.agents.companion.editor') as editor:
            self.assertEqual(self.run_task('open README.md')['state'],'failed')
            editor.assert_not_called()
        self.manager.emergency_stop()
        with self.assertRaises(Cancelled):self.controller.check(Execution())
