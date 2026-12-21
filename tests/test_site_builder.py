import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock,patch
from uuid import uuid4

from extensions.security.execution import Cancelled,Execution
from extensions.tools import site_builder as site


GOOD={'title':'Cedar Trail','html':'<main><h1>Cedar Trail</h1></main>',
      'css':'body {color: navy}','js':'document.title="Cedar Trail"'}


class WebsiteTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.source=self.root/'source'
        self.source.mkdir()
        (self.source/'brief.md').write_text('Cedar Trail')
        self.base=self.root/'versions'
        self.events=[]
        self.client=Mock()
        self.execution=Execution()

    def generate(self,**kwargs):
        return site.run(self.base,uuid4().hex,'Build a website',self.client,self.execution,
                        self.events.append,**kwargs)

    def test_source_filter_and_cloud_denial(self):
        for name in ('.env','secrets.txt','config.js','private.md','app.js'):
            (self.source/name).write_text('api_key = "example"')
        (self.source/'node_modules').mkdir()
        (self.source/'node_modules/tmp.txt').write_text('Ignore')
        self.assertEqual(site.collect(self.source),({'brief.md':'Cedar Trail'},{}))
        self.execution.private=False
        with self.assertRaises(Cancelled):self.generate(source=self.source,approve=lambda names:False)
        self.client.generate.assert_not_called()

    def test_repair_rollback_and_cancellation(self):
        def fake_build(folder,obj,*args):
            (folder/'dist').mkdir()
            (folder/'dist/index.html').write_text(obj['title'])
            for file in site.FILES:(folder/file).write_text('version')
        self.client.generate.side_effect=['invalid',json.dumps(GOOD),json.dumps(GOOD)]
        with patch.object(site,'compiler'),patch.object(site,'build',side_effect=fake_build):
            first=self.generate(source=self.source)
            self.assertIn('diagnostic',self.client.generate.call_args.kwargs['messages'][1]['content'])
            self.assertTrue(self.client.generate.call_args.args[3])
            second=self.generate()
            self.assertNotEqual(first,second)
            self.assertEqual(self.generate(rollback=True),first)
            self.assertTrue(second.exists())
            self.client.generate.side_effect=['invalid']*3
            with self.assertRaises(site.SiteError):self.generate()
            history=self.base/'versions.json'
            self.assertEqual(json.loads(history.read_text()),[first.name])
            self.execution.cancelled.set()
            with self.assertRaises(Cancelled):self.generate()
            self.assertEqual(json.loads(history.read_text()),[first.name])

    def test_no_model_chosen_paths_or_external_scripts(self):
        for html in ('<script src="/app.js"></script>','<body onload="bad()">','<iframe></iframe>'):
            with self.assertRaises(site.Repairable):site.parse(json.dumps(dict(GOOD,html=html)))
        with self.assertRaises(site.SiteError):site.parse(json.dumps(dict(GOOD,js='const token = 34;')))

    def test_followup_only_after_a_verified_site_in_this_session(self):
        from extensions.agents.manager import website_followup
        root=self.root/'data/websites/abc'
        root.mkdir(parents=True)
        history=[dict(role='assistant',content=f'Built and checked at 390 and 1366 pixels. Source: {root}/test')]
        with patch('bridge.runtime.ROOT',self.root):
            self.assertFalse(website_followup(history,'Make it darker','abc'))
            (root/'versions.json').write_text('[]')
            self.assertTrue(website_followup(history,'Add a map to it','abc'))
            self.assertFalse(website_followup(history,'Add a map to it','other'))
            self.assertFalse(website_followup(history,'Open Chrome','abc'))
            self.assertFalse(website_followup([],'Make it darker','abc'))

    def test_reject_missing_or_executable_checks(self):
        from extensions.agents.companion import decide
        self.assertEqual(decide('Open VS Code and build a calculator web app'),[('html','HTML preview')])
        for checks in ([],[['evaluate','alert(1)']],[['click','#x'],['expect','answer','2']],
                       [['click','go'],['expect','answer','']]):
            with self.assertRaises(site.Repairable):site.parse(json.dumps(dict(GOOD,checks=checks)),True)

    @unittest.skipUnless((site.BUILD/'node_modules/@esbuild/win32-x64/esbuild.exe').exists(),
                         'Requires installed Windows site compiler')
    def test_real_browser_rejects_dead_button_before_version_promotion(self):
        app=dict(GOOD,html='<h1>Add</h1><input id="x"><button id="go">Add</button><p id="result">2</p>',
                 checks=[['fill','x','2'],['click','go'],['expect','result','2']])
        fixed=dict(app,js="document.querySelector('#go').onclick=()=>document.querySelector('#result').innerText='Added '+document.querySelector('#x').value")
        self.client.generate.side_effect=[json.dumps(app),json.dumps(fixed)]
        folder=site.run(self.base,uuid4().hex,'Build a web app',self.client,self.execution,self.events.append)
        self.assertIn('Expected changed output',self.client.generate.call_args.kwargs['messages'][1]['content'])
        self.assertEqual(json.loads((self.base/'versions.json').read_text()),[folder.name])

    @unittest.skipUnless((site.BUILD/'node_modules/@esbuild/win32-x64/esbuild.exe').exists(),
                         'Requires installed Windows site compiler')
    def test_real_compiler_and_headless_chrome_repair(self):
        from PIL import Image
        # Real syntax error, real browser exception, then a valid build. No provider call.
        self.client.generate.side_effect=[json.dumps(dict(GOOD,js='const = ;')),
            json.dumps(dict(GOOD,js='throw new Error("test")')),json.dumps(GOOD)]
        version=self.generate(source=self.source)
        self.assertEqual(self.client.generate.call_count,3)
        self.assertIn('Compile failed',self.client.generate.call_args_list[1].kwargs['messages'][1]['content'])
        self.assertIn('Browser check failed',self.client.generate.call_args_list[2].kwargs['messages'][1]['content'])
        for w in [390,1366]:
            with Image.open(version/f'check-{w}.png') as image:self.assertEqual(image.width,w)
        self.assertEqual((self.source/'brief.md').read_text(),'Cedar Trail')
