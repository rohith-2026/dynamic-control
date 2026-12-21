import base64
import io
import unittest
from unittest.mock import Mock, patch

from PIL import Image
from bridge.orb import DesktopOrb, grab_target
from extensions.speech.local import wake_command


class DesktopOrbTests(unittest.TestCase):
    def test_wake_fallback_requires_prefix_and_only_wakes(self):
        import wave
        from extensions.speech.local import infer
        detector=Mock()
        detector.predict.return_value={'hey_jarvis':.1}
        buf=io.BytesIO()
        with wave.open(buf,'wb') as out:
            out.setparams((1,2,16000,0,'NONE','NONE'))
            out.writeframes(b'\xff\x00\x01\xff'*8000)
        sample=base64.b64encode(buf.getvalue()).decode()
        with patch('extensions.speech.local.infer') as command:
            command.return_value={'engine':'test','text':'I said hey Jarvis.'}
            self.assertEqual(infer({'wake':detector},'wake',sample),'')
            command.return_value={'engine':'test','text':'Hey, Jarvis. Open the app.'}
            result=infer({'wake':detector},'wake',sample)
            self.assertEqual(result['text'],'hey jarvis')
            self.assertEqual(result['command'],'Open the app.')

    def test_visible_error_skips_model_loading(self):
        from extensions.engines.model_router import route_vision, summarize_window_text
        with patch('extensions.engines.model_router.screen_text',return_value={
                'model':'Windows OCR','answer':'Error 404: missing file'}),patch(
                'extensions.engines.model_router.api') as api:
            result=route_vision('Analyze this','sample',live=True,window_still=True)
            self.assertIn('Check the file path',summarize_window_text(result['answer']))
            api.assert_not_called()

    def test_wake_phrase_with_and_without_command(self):
        self.assertEqual(wake_command('Hey, Jarvis. Analyze this.'),'Analyze this.')
        self.assertEqual(wake_command('Hey Jarvis!'),'')
        self.assertEqual(wake_command('I told Jarvis to open an app'),'')
        self.assertEqual(wake_command('analyze this'),'')

    def test_window_summary_is_local_and_bounded(self):
        from extensions.engines.model_router import summarize_window_text
        with patch('psutil.virtual_memory',return_value=Mock(available=3*1024**3)),patch(
                'psutil.cpu_percent',return_value=0),patch('extensions.engines.model_router.api') as api:
            api.side_effect=[{'models':[]},{'models':[{'name':'qwen2.5:0.5b'}]},
                             {'message':{'content':'A file is missing.'}}]
            self.assertEqual(summarize_window_text('Missing file '*200),'A file is missing.')
            path,body=api.call_args.args
            self.assertEqual(path,'/api/chat')
            self.assertNotIn('tools',body)
            self.assertEqual(len(body['messages'][1]['content']),1000)
            api.side_effect=TimeoutError()
            self.assertEqual(summarize_window_text('Missing file '*4),'')

    def test_one_shot_bound_to_window_and_process(self):
        with patch('bridge.orb.eligible',return_value=(42,7)),patch('PIL.ImageGrab.grab') as grab:
            with self.assertRaises(ValueError):
                grab_target((42,99))
            grab.assert_not_called()
            grab.return_value=Image.new('RGB',(2000,1400),'white')
            data=base64.b64decode(grab_target((42,7)),validate=True)
            grab.assert_called_once_with(window=42)
            self.assertLess(len(data),1000000)
            with Image.open(io.BytesIO(data)) as image:
                self.assertEqual(image.format,'JPEG')
                self.assertLessEqual(image.width,1440)

    def test_denied_capture(self):
        orb=DesktopOrb('http://127.0.0.1:8765/#ticket=test')
        orb._window=Mock()
        orb._target=(42,7)
        with patch('bridge.orb.grab_target') as grab:
            orb._window.get_current_url.return_value='https://example.com/'
            self.assertIn('error',orb.capture_window(False,'(42, 7)'))
            orb._window.get_current_url.return_value='http://127.0.0.1:8765/'
            self.assertIn('error',orb.capture_window(False,'(42, 8)'))
            with patch('bridge.orb.eligible',return_value=orb._target),patch('psutil.Process'),patch(
                    'bridge.orb.request',return_value={'emergency_stop':True}):
                self.assertIn('error',orb.capture_window(False,orb.target_id()))
            grab.assert_not_called()
