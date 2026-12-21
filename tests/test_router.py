import json
import os
import sqlite3
import unittest
from unittest.mock import patch

from extensions.engines import adaptive_ram, model_router as router
from extensions.engines import model_registry


class RouterTests(unittest.TestCase):
    def db(self):
        db = sqlite3.connect(':memory:')
        db.execute('CREATE TABLE inference_runs(mode,engine,model,device,resources,elapsed,tokens,tokens_per_second,status)')
        db.execute('CREATE TABLE provider_health(provider PRIMARY KEY,retry_after)')
        return db

    def test_private_never_includes_cloud(self):
        with patch.dict(os.environ, {'ENABLE_CLOUD': 'true'}):
            self.assertTrue(all(row[2] != 'cloud' for row in adaptive_ram.candidates('smart', True)))

    def test_kimi_coding_budget_and_private_boundary(self):
        with patch.dict(os.environ,{'ENABLE_CLOUD':'true','NVIDIA_MODEL':'default'}),patch.object(
                router,'api',return_value={'models':[]}),patch.object(router,'verified_nvidia',return_value=[]):
            cloud=[r[0]+'/'+r[1] for r in router._ordered_candidates('coding',False,router.KIMI_MODEL) if r[2]=='cloud']
            self.assertEqual(cloud,[router.KIMI_MODEL])
            self.assertFalse(any(r[2]=='cloud' for r in router._ordered_candidates('coding',True,router.KIMI_MODEL)))
        for model in (router.KIMI_MODEL,router.FREEFALL_MODEL):
            for mode,private,tokens in [('coding',False,10001),('coding',True,10000),('fast',False,10000)]:
                with self.assertRaisesRegex(ValueError,'Invalid token budget'):
                    router.route('check',mode,tokens,private,selected_model=model)

    def test_kimi_coding_request_reaches_nvidia_with_10k_budget(self):
        from extensions.engines.openjarvis_engine import AdaptiveEngine
        from openjarvis.core.types import Message,Role
        with patch.object(router,'database',self.db),patch.dict(os.environ,{'ENABLE_CLOUD':'true','NVIDIA_MODEL':'default'}),\
                patch.object(router,'network_available',return_value=True),patch.object(router,'credential',return_value='test'),\
                patch.object(router,'HTTPSConnection') as connection,patch.object(router,'verified_nvidia',return_value=[]):
            response=connection.return_value.getresponse.return_value
            response.status=200
            response.read.return_value=b'{"choices":[{"message":{"content":"ok"}}]}'
            engine=AdaptiveEngine(mode='coding',private=False,selected_model=router.KIMI_MODEL)
            with patch.object(engine.client,'generate',side_effect=lambda p,m,t,v,s,**kw:router.route(
                    p,m,t,v,selected_model=s,**kw)):
                answer=engine.generate([Message(role=Role.USER,content='check')],max_tokens=12000)
            self.assertEqual(answer['content'],'ok')
            payload=json.loads(connection.return_value.request.call_args.args[2])
            self.assertEqual((payload['model'],payload['max_tokens']),(router.KIMI_MODEL.split('/',1)[1],10000))

    def test_openrouter_free_only(self):
        with patch.dict(os.environ,{'OPENROUTER_MODEL':'openai/gpt-4o','ENABLE_CLOUD':'true'}):
            self.assertEqual(adaptive_ram.configured_model('openrouter'),'openrouter/free')
            self.assertEqual([r[0] for r in adaptive_ram.candidates('coding',False)[:3]],['nvidia','gemini','openrouter'])

    def test_freefall_cloud_does_not_fall_through_to_other_clouds(self):
        model=router.FREEFALL_MODEL.split('/',1)[1]
        with patch.dict(os.environ,{'ENABLE_CLOUD':'true','NVIDIA_MODEL':model,'GEMINI_MODEL':'other'}),\
                patch.object(router,'api',return_value={'models':[{'name':'qwen2.5:0.5b'}]}):
            rows=list(router._ordered_candidates('fast',False,router.FREEFALL_MODEL))
            self.assertEqual([r[1] for r in rows if r[2]=='cloud'],[model])
            self.assertTrue(any(r[0]=='ollama' for r in rows))
            self.assertFalse(any(r[2]=='cloud' for r in router._ordered_candidates('fast',True,router.FREEFALL_MODEL)))

    def test_openrouter_reserved_for_complex_requests_even_when_selected(self):
        env={'ENABLE_CLOUD':'true','GEMINI_MODEL':'a','NVIDIA_MODEL':'b','OPENROUTER_MODEL':'openrouter/free'}
        with patch.dict(os.environ,env),patch.object(router,'verified_nvidia',return_value=[]),patch.object(router,'api',return_value={'models':[]}):
            for mode in ('fast','balanced','coding','smart'):
                selected='openrouter/openrouter/free'
                cloud=[r[0] for r in router._ordered_candidates(mode,False,selected) if r[2]=='cloud']
                if mode in ('fast','balanced'):
                    self.assertEqual(cloud,['gemini','nvidia'])
                else:
                    self.assertEqual(cloud,['openrouter','nvidia','gemini'])

    def test_openrouter_zero_price_and_destination(self):
        with patch.object(router,'credential',return_value='test'),patch.object(router,'HTTPSConnection') as connection:
            for config in ({'OPENROUTER_ALLOW_PAID':'true'},{'OPENROUTER_FREE_ONLY':'false'},{'OPENROUTER_BASE_URL':'https://example.org/api/v1'}):
                with patch.dict(os.environ,config),self.assertRaises(ValueError):
                    router.cloud('openrouter','test',32)
            with self.assertRaises(ValueError):router.cloud('openrouter','test',32,model='openrouter/auto')
            connection.assert_not_called()
            reply=connection.return_value.getresponse.return_value
            reply.status=200
            reply.read.return_value=b'{"choices":[{"message":{"content":"ok"}}]}'
            router.cloud('openrouter','test',32,model='openrouter/free')
            connection.assert_called_once_with('openrouter.ai',timeout=4)
            method,path,payload,_=connection.return_value.request.call_args.args
            self.assertEqual((method,path),('POST','/api/v1/chat/completions'))
            self.assertEqual(json.loads(payload)['provider']['max_price'],{'prompt':0,'completion':0,'request':0,'image':0})

    def test_offline_skips_cloud(self):
        rows=[('openrouter','openrouter/free','cloud',0),('ollama','local','CPU',1)]
        with patch.object(router,'database',self.db),patch.object(router,'_ordered_candidates',return_value=rows),patch.object(router,'network_available',return_value=False),patch.object(router,'credential',return_value='test'),patch.object(router,'api',return_value={'models':[]}),patch.object(router,'snapshot',return_value={'ram_gib':2,'cpu_percent':5}),patch.object(router,'cloud') as remote,patch.object(router,'local_run',return_value=('offline',3)):
            self.assertEqual(router.route('hi'),'offline')
            remote.assert_not_called()

    def test_all_providers_fail_then_local(self):
        rows=[(p,'test','cloud',0) for p in adaptive_ram.PROVIDERS]+[('ollama','large','CPU',5),('ollama','small','CPU',1)]
        failures=[router.urllib.error.HTTPError('',code,'',None,None) for code in (429,401,402)]
        with patch.object(router,'database',self.db),patch.object(router,'_ordered_candidates',return_value=rows),patch.object(router,'network_available',return_value=True),patch.object(router,'credential',return_value='test'),patch.object(router,'api',return_value={'models':[]}),patch.object(router,'snapshot',return_value={'ram_gib':2,'cpu_percent':5}),patch.object(router,'cloud',side_effect=failures) as remote,patch.object(router,'local_run',return_value=('small model',3)) as local:
            self.assertEqual(router.route('hi'),'small model')
            self.assertEqual(remote.call_count,3)
            self.assertEqual(local.call_args.args[1],'small')

    def test_function_call_boundary(self):
        from extensions.engines.openjarvis_engine import _tool_envelope
        allowed={'calculator'}
        reply=_tool_envelope('{"action":"calculator","action_input":{"expression":"5+7"}}',allowed)
        self.assertEqual(reply['tool_calls'][0]['name'],'calculator')
        for raw in ('{"action":"shell","action_input":{}}','{"action":"calculator","action":"calculator","action_input":{}}','{"action":"calculator","action_input":[]}'):
            with self.assertRaises(ValueError):_tool_envelope(raw,allowed)

    def test_speech_model_admission(self):
        from extensions.speech.local import speech_size
        installed={'tiny.en','base.en','small.en'}
        self.assertEqual([speech_size(r,installed) for r in (.7,1.5,4)],['tiny.en','base.en','small.en'])
        with self.assertRaises(RuntimeError):speech_size(.1,installed)

    def test_weak_wake_hit_preserves_spoken_command(self):
        import base64, io, wave
        import numpy as np
        from unittest.mock import Mock
        from extensions.speech import local
        audio=io.BytesIO()
        with wave.open(audio,'wb') as output:
            output.setparams((1,2,16000,0,'NONE','NONE'))
            output.writeframes(np.full(24000,1000,dtype='<i2').tobytes())
        detector=Mock()
        detector.predict.return_value={'hey_jarvis':.1}
        infer=local.infer
        with patch.object(local,'infer',return_value={'text':'Hey Jarvis, open Calculator','engine':'test'}):
            result=infer({'wake':detector},'wake',base64.b64encode(audio.getvalue()).decode())
        self.assertEqual(result['command'],'open Calculator')

    def test_classification(self):
        for prompt, expected in [('hello', 'fast'), ('debug python', 'coding'), ('design AWS', 'smart'), ('what time', 'balanced')]:
            self.assertEqual(router.classify(prompt), expected)

    def test_validation_before_execution(self):
        with self.assertRaises(ValueError): router.route('hi', tokens=513)
        with self.assertRaises(ValueError): router.route('')

    def test_cloud_failover_identity_and_events(self):
        events = []
        with patch.object(router, 'database', self.db), patch.object(router, 'candidates', return_value=[('gemini','a','cloud',0),('nvidia','b','cloud',0)]), patch.dict(os.environ, {'GEMINI_API_KEY':'test','NVIDIA_API_KEY':'test'}), patch.object(router, 'cloud', side_effect=[TimeoutError(), ('Hello', 2)]) as generate:
            self.assertEqual(router.route('hi', on_event=events.append), 'Hello')
            self.assertIn('You are JARVIS', generate.call_args.args[1])
        self.assertEqual([e['type'] for e in events], ['model.started','model.failed','model.started','model.completed'])

    def test_transient_local_pressure_rechecked_before_single_call(self):
        readings=[dict(ram_gib=1,cpu_percent=95),dict(ram_gib=3,cpu_percent=90),dict(ram_gib=3,cpu_percent=20)]
        with patch.object(router,'database',self.db), patch.object(router,'_ordered_candidates',return_value=[('ollama','small','CPU',1.9)]), patch.object(router,'snapshot',side_effect=readings), patch.object(router.time,'sleep'), patch.object(router,'api',return_value={'models':[]}), patch.object(router,'local_run',return_value=('BLUE',1)) as run:
            self.assertEqual(router.route('hi',private=True),'BLUE')
            run.assert_called_once()

    def test_ram_guard_prevents_loading(self):
        with patch.object(router, 'database', self.db), patch.object(router, 'candidates', return_value=[('ollama','large','CPU',5)]), patch.object(router, 'snapshot', return_value={'ram_gib':1,'cpu_percent':1,'gpu_percent':None}), patch.object(router, 'local_run') as run:
            with self.assertRaises(RuntimeError): router.route('hi', private=True)
            run.assert_not_called()

    def test_manual_selection_cannot_bypass_candidates(self):
        with patch.object(router, 'database', self.db), patch.object(router, 'candidates', return_value=[]):
            with self.assertRaises(RuntimeError): router.route('hi', selected_model='unknown/model')

    def test_options_respect_output_cap(self):
        self.assertEqual(adaptive_ram.options('jarvis-nano:latest', 512)['num_predict'],64)

    def test_busy_cpu_prevents_loading(self):
        with patch.object(router, 'database', self.db), patch.object(router, 'candidates', return_value=[('ollama','small','CPU',1)]), patch.object(router, 'snapshot', return_value={'ram_gib':8,'cpu_percent':90,'gpu_percent':None}), patch.object(router, 'local_run') as run:
            with self.assertRaises(RuntimeError): router.route('hi', private=True)
            run.assert_not_called()

    def test_unknown_gpu_utilization_prevents_loading(self):
        with patch.object(router, 'database', self.db), patch.object(router, 'candidates', return_value=[('openvino','small','GPU',1)]), patch.object(router, 'snapshot', return_value={'ram_gib':8,'cpu_percent':1,'gpu_percent':None}), patch.object(router, 'local_run') as run:
            with self.assertRaises(RuntimeError): router.route('hi', private=True)
            run.assert_not_called()

    def test_cooldown_prevents_provider_call(self):
        db = self.db()
        db.execute('INSERT INTO provider_health VALUES (?,?)', ('gemini', router.time.time()+3600))
        with patch.object(router, 'database', return_value=db), patch.object(router, 'candidates', return_value=[('gemini','a','cloud',0)]), patch.dict(os.environ, {'GEMINI_API_KEY':'test'}), patch.object(router, 'cloud') as generate:
            with self.assertRaises(RuntimeError): router.route('hi')
            generate.assert_not_called()

    def test_inventory_exposes_no_credentials_or_fabricated_metrics(self):
        with patch.object(model_registry, 'api', return_value={'models':[]}), patch.dict(os.environ, {'GEMINI_API_KEY':'super-secret','GEMINI_MODEL':'test-model'}):
            rows = model_registry.inventory()
        self.assertNotIn('super-secret', str(rows))
        gemini = next(r for r in rows if r['engine']=='gemini')
        self.assertTrue(gemini['configured'])
        self.assertIsNone(gemini['quota'])
        self.assertEqual(gemini['provider_health'], 'not probed')

    def test_agent_conversation_preserves_roles(self):
        messages = [{'role':'system','content':'Use tools'},{'role':'user','content':'hello'}]
        with patch.object(router, 'database', self.db), patch.object(router, 'candidates', return_value=[('gemini','a','cloud',0)]), patch.dict(os.environ, {'GEMINI_API_KEY':'test'}), patch.object(router, 'cloud', return_value=('Hello',2)) as generate:
            router.route('hello',messages=messages)
        forwarded = generate.call_args.args[3]
        self.assertEqual([m['role'] for m in forwarded],['system','user'])
        self.assertIn('You are JARVIS',forwarded[0]['content'])
        self.assertIn('Use tools',forwarded[0]['content'])


if __name__ == '__main__': unittest.main()
