import io
import json
from pathlib import Path
import tempfile
import time
import unittest
import sys
from unittest.mock import patch

from fastapi.testclient import TestClient
from PIL import Image
from starlette.websockets import WebSocketDisconnect

from bridge.api import create_app
from bridge.settings import Settings
from extensions.agents.manager import TaskManager, application_request
from extensions.agents.specialists import PROFILES
from extensions.engines import model_router
from extensions.memory.store import Store
from extensions.security.execution import Execution
from extensions.tools.desktop import redact, installed_application, requested_application
from extensions.tools.registry import make_tools


class Recorder:
    received=[]
    def __init__(self,execution,emit):
        self.last_metrics={}
    def generate(self,prompt,mode,tokens,private,selected_model=None,messages=None):
        self.received.append(messages)
        return '{"final_answer":"Observed."}'


class PerceptionTests(unittest.TestCase):
    def test_preloaded_camera_forgets_scene_between_sessions(self):
        from extensions.agents.perception import Camera
        from unittest.mock import Mock
        detector=Camera()
        model=Mock()
        detector.models['objects']=model
        detector.previous=b'frame'
        detector.history.append(40)
        detector.wrist=0.2
        detector.last=1
        detector.reset()
        self.assertIsNone(detector.previous)
        self.assertIsNone(detector.wrist)
        self.assertFalse(detector.history)
        self.assertEqual(detector.last,0)
        model.close.assert_not_called()
        detector.close()
        model.close.assert_called_once()
        self.assertFalse(detector.models)

    def test_provider_replacement_rejects_invalid_keys_without_writing(self):
        from scripts import rotate_keys
        with patch.object(rotate_keys,'credential',return_value='existing'),patch.object(
                rotate_keys,'save_openrouter') as save,patch.object(rotate_keys,'HTTPSConnection') as connection:
            self.assertFalse(rotate_keys.validate('unknown','x'*30))
            self.assertIn('unchanged',rotate_keys.replace_key('openrouter','invalid'))
            connection.assert_not_called()
            connection.return_value.getresponse.return_value.status=401
            self.assertIn('unchanged',rotate_keys.replace_key('openrouter','sk-or-v1-'+'x'*32))
            save.assert_not_called()

    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.store=Store(Path(tmp.name)/'assistant.db')
        settings=Settings(allowlist=('system_resources','window_action','launch_app'))
        self.manager=TaskManager(self.store,settings,Recorder)
        self.addCleanup(self.manager.close)
        self.app=create_app(self.manager,'test-key')
        self.client=TestClient(self.app,base_url='http://127.0.0.1:8765',headers={'authorization':'Bearer test-key'})
        self.addCleanup(self.client.close)

    def test_settings_apply_on_offer_and_execution(self):
        def offered():
            return make_tools(self.manager.settings.allowlist,Execution(),lambda e:None,self.store)
        stale=offered()[0]
        self.assertTrue(offered()[1].spec.requires_confirmation)
        self.assertEqual(self.client.post('/api/permissions/system_resources',json={'allow':False}).status_code,200)
        self.assertFalse(stale.execute().success)
        self.assertEqual(self.client.post('/api/permissions/observe_only',json={'allow':True}).status_code,200)
        self.assertFalse(offered())
        self.assertTrue(Store(self.store.path).switches()['observe_only'])
        self.assertEqual(self.client.post('/api/permissions/missing',json={'allow':True}).status_code,404)
        with self.assertRaises(ValueError):self.manager.submit({'prompt':'x','agent':'orchestrator'})

    def test_untrusted_context_is_transient(self):
        task=self.manager.submit({'prompt':'What do you see?','observations':'screen CanaryX password=unknownsecret'})
        for _ in range(200):
            if self.store.task(task['id'])['state']=='completed' and not self.manager.executions:break
            time.sleep(.02)
        self.assertEqual(self.store.task(task['id'])['state'],'completed')
        messages=json.dumps(Recorder.received[-1])
        self.assertIn('CanaryX',messages)
        self.assertNotIn('unknownsecret',messages)
        self.assertNotIn('window_action',messages)
        self.assertNotIn('CanaryX',json.dumps(self.store.tasks()+self.store.events()))
        self.assertEqual(self.store.recent_activity(task['session_id'])[-1]['content'],'completed')

    def test_every_specialist_dispatches_through_adaptive_engine(self):
        for name in PROFILES:
            with self.subTest(agent=name):
                row=self.manager.submit({'prompt':'Check availability','agent':name,'private':True})
                for _ in range(200):
                    state=self.store.task(row['id'])['state']
                    if state not in ('pending','planning','running'):break
                    time.sleep(.01)
                self.assertEqual(state,'completed')

    def test_still_scan_does_not_forward_images_or_run_ocr_commands(self):
        import base64
        picture=io.BytesIO()
        Image.new('RGB',(100,100),'white').save(picture,'JPEG')
        body={'scan':True,'image_base64':base64.b64encode(picture.getvalue()).decode()}
        with patch('extensions.agents.perception.Camera.still',return_value={'objects':['cat'],'boxes':[]}),patch(
                'extensions.engines.model_router.screen_text',return_value={'model':'OCR','answer':'Visible test text'}),patch(
                'extensions.engines.model_router.route_vision') as model:
            response=self.client.post('/api/vision/analyze',json=body)
            self.assertEqual(response.status_code,200)
            self.assertIn('cat',response.json()['answer'])
            self.assertIn('Visible test text',response.json()['answer'])
            self.assertEqual(self.client.post('/api/vision/analyze',json=dict(body,allow_cloud=True)).status_code,422)
            model.assert_not_called()
            model.side_effect=model_router.VisionUnavailable('Low RAM')
            with patch('extensions.engines.model_router.local_text_answer',return_value='A cat.') as local:
                reply=self.client.post('/api/vision/analyze',json=dict(body,scan=False,prompt='Which animal?'))
                self.assertEqual(reply.status_code,200)
                self.assertIn('Objects and text only',reply.json()['model'])
                self.assertIn('Detected cat',local.call_args.args[1])
                self.assertNotIn(body['image_base64'],local.call_args.args[1])

    def test_camera_origin_and_cookie_and_emergency(self):
        headers={'host':'127.0.0.1:8765','origin':'http://127.0.0.1:8765'}
        def denied():
            with self.assertRaises(WebSocketDisconnect):
                with self.client.websocket_connect('/api/camera',headers=headers):pass
        denied()
        session=self.app.state.ui_sessions.redeem(self.app.state.ui_sessions.issue())
        headers['cookie']='jarvis_session='+session
        headers['origin']='http://evil.invalid'
        denied()
        headers['origin']='http://127.0.0.1:8765'
        with patch('extensions.agents.perception.psutil.virtual_memory') as memory:
            memory.return_value.available=500*1024**2
            with self.client.websocket_connect('/api/camera',headers=headers) as ws:
                for color,expected in [('black',None),('white',100)]:
                    buf=io.BytesIO()
                    Image.new('RGB',(100,100),color).save(buf,'JPEG')
                    ws.send_bytes(buf.getvalue())
                    self.assertEqual(ws.receive_json()['motion_percent'],expected)
        self.manager.emergency_stop()
        denied()

    def test_live_frames_cannot_use_cloud(self):
        with patch.object(model_router,'cloud') as cloud,patch.object(model_router,'api',side_effect=OSError),patch.object(model_router,'screen_text',return_value={'model':'ocr'}):
            self.assertEqual(model_router.route_vision('question','sample',live=True,allow_cloud=True)['model'],'ocr')
            cloud.assert_not_called()

    def test_redaction(self):
        self.assertNotIn('hunter2',redact('password: hunter2'))
        self.assertNotIn('example.com',redact('a@example.com'))

    def test_installed_app_names_and_ambiguous_commands(self):
        apps=[{'name':s,'app_id':str(i)} for i,s in enumerate(
              ('Visual Studio Code','Google Chrome','Custom Editor','Other Editor','Paint','Uninstall Paint'))]
        self.assertEqual(installed_application(requested_application('Jarvis, open VS Code.'),apps),apps[0])
        self.assertEqual(installed_application('Chrome',apps),apps[1])
        self.assertEqual(installed_application('Custom Editor',apps),apps[2])
        for name in ('Editor','Paint --flag','Uninstall Paint','C:/Paint','https://example.com','Not installed'):
            self.assertIsNone(installed_application(name,apps))
        self.assertIsNone(requested_application('Explain how to open Paint'))

    def test_only_installed_app_tool_arguments_are_eligible(self):
        def request(name,params):
            return application_request(f"Allow execution of tool '{name}' with args {params}?")
        args={'name':'VS Code'}
        self.assertEqual(request('ankit_apps_open',args),('ankit_apps_open','VS Code'))
        self.assertEqual(request('openjarvis_tool_run',{'tool_name':'ankit_apps_open','arguments':args}),('ankit_apps_open','VS Code'))
        self.assertIsNone(request('ankit_apps_open',dict(args,command='other')))
        self.assertIsNone(request('shell_exec',{'command':"launch_app"}))
        self.assertIsNone(request('openjarvis_tool_run',{'tool_name':'ankit_files_open','arguments':args}))

    def test_direct_launch_has_no_popup_and_respects_observation_mode(self):
        target={'name':'Custom App','app_id':'sample'}
        with patch('extensions.agents.manager.resolve_app',return_value=target), \
                patch('extensions.agents.manager.verify_launch',side_effect=[
                    'Found Custom App open.','Window unverified.']) as verify,patch.dict(
                'extensions.tools.registry.CATALOG',{'launch_app':('Open',lambda app:{'opened':app})}):
            for restricted,expected in ((False,'completed'),(False,'failed'),(True,'completed')):
                self.store.switch('observe_only',restricted)
                row=self.manager.submit({'prompt':'Open Custom App','private':True})
                for _ in range(150):
                    state=self.store.task(row['id'])['state']
                    if state not in ('pending','planning','running'):break
                    time.sleep(.02)
                self.assertEqual(state,expected)
                events=[e['type'] for e in self.store.events() if e['task_id']==row['id']]
                self.assertNotIn('tool.approval_required',events)
                self.assertEqual('tool.completed' in events,not restricted)
                self.assertEqual('desktop.unverified' in events,expected=='failed')
            self.assertEqual(verify.call_count,2)

    @unittest.skipUnless(sys.platform=='win32','Windows OCR only')
    def test_windows_ocr_round_trip(self):
        import base64
        from PIL import ImageDraw,ImageFont
        image=Image.new('RGB',(550,150),'white')
        ImageDraw.Draw(image).text((40,30),'TEST 42',fill='black',font=ImageFont.truetype('arial.ttf',38))
        buf=io.BytesIO()
        image.save(buf,'JPEG')
        result=model_router.screen_text(base64.b64encode(buf.getvalue()).decode())
        self.assertIn('42',result['answer'])
