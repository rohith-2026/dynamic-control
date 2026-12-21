import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock,patch
from uuid import uuid4

from extensions.agents.companion import decide
from extensions.security.execution import Execution,Cancelled
from extensions.tools import projects as repo


class Projects(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.source=self.root/'sample'
        self.source.mkdir()
        self.session=uuid4().hex
        self.base=self.root/'data/projects'/self.session
        self.enterContext(patch.object(repo,'ROOT',self.root))
        self.controller=Mock()
        self.controller.policy={'access':'full','mode':'adaptive'}
        self.manager=self.controller.manager
        self.manager.settings.allowlist=('file_read','file_write','ankit_project_analyze','shell_exec')
        self.manager.store.switches.return_value={}
        self.manager.store.task.return_value={'session_id':self.session,'request':json.dumps({
            'prompt':'Fix my Python project and run tests','project_dir':str(self.source)})}
        self.manager.request_approval.return_value=True
        self.model=self.manager.client_factory.return_value
        self.original='def add(x,y):\n    return x-y\n'
        (self.source/'calc.py').write_bytes(self.original.encode())
        (self.source/'test_math.py').write_text('from calc import add\n\ndef test_sum():\n    assert add(2,3)==5\n')
        (self.source/'.env').write_text('PRIVATE_DATA=never send')
        (self.source/'secret.py').write_text('credentials')
        self.execution=Execution()

    def test_disallowed_shell_stops_before_approval(self):
        self.manager.settings.allowlist=self.manager.settings.allowlist[:-1]
        with patch.object(repo,'command') as command,self.assertRaises(PermissionError):
            repo.run(self.controller,'1',self.execution,'test')
        command.assert_not_called()
        self.manager.request_approval.assert_not_called()

    def test_parse_and_inventory(self):
        self.assertEqual(decide('Open VS Code and fix the errors in my React project then run npm test'),
                         [('project','repair')])
        self.assertEqual(decide('Open VS Code and create a React app and run it'),[('html','React preview')])
        files,count=repo.inventory(self.source,self.execution.check)
        self.assertEqual(count,2)
        self.assertEqual(repo.imports(files),{'test_math.py':['calc']})
        self.assertEqual(repo.plan_checks(files,'test')[0][0],'pytest')
        self.assertIn('python',repo.run(self.controller,'1',self.execution,'analyze'))

    def test_protected_paths_and_tests(self):
        for name in ('../other.py','C:/Users/other.py','.env','secret.py','test_calc.py','tests/check.py','package.json'):
            with self.subTest(name=name),self.assertRaises(repo.Repairable):
                repo.apply_edits({},json.dumps({'edits':[dict(path=name,before='',after='pass')]}))

    def test_decline_does_not_execute(self):
        self.manager.request_approval.return_value=False
        with patch.object(repo,'command') as command,self.assertRaises(Cancelled):
            repo.run(self.controller,'1',self.execution,'repair')
        command.assert_not_called()
        self.model.generate.assert_not_called()

    def test_multifile_fix_verified_in_new_copy(self):
        edits=[dict(path='calc.py',before='return x-y',after='from helper import plus\n    return plus(x,y)'),
               dict(path='helper.py',before='',after='def plus(x,y): return x+y\n')]
        self.model.generate.side_effect=['invalid',json.dumps({'edits':edits}),'PASS']
        result=repo.run(self.controller,'1',self.execution,'repair')
        self.assertIn('Verified pytest',result)
        self.assertEqual(self.model.generate.call_count,3)
        self.assertNotIn('never send',str(self.model.generate.call_args_list))
        self.assertEqual((self.source/'calc.py').read_text(),self.original)
        v=json.loads((self.base/'versions.json').read_text())
        self.assertTrue((self.base/v[-1]/'helper.py').is_file())
        repo.run(self.controller,'1',Execution(),'rollback')
        self.assertEqual(json.loads((self.base/'versions.json').read_text()),v[:-1])
