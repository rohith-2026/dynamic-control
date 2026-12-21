import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock,patch

from extensions.agents.companion import decide,StepFailure
from extensions.agents.goals import covers,unresolved
from extensions.tools.desktop import same_address
from extensions.tools.desktop_tasks import contact_number,Blocked
from extensions.tools.registry import retry_metadata
from openjarvis.core.types import ToolResult


class Goals(unittest.TestCase):
    def test_clauses(self):
        self.assertEqual(decide('Open Chrome and type Hello then search for cats'),
                         [('draft',('chrome','Hello')),('chrome',('google','cats',''))])
        self.assertEqual(decide('Open Chrome and type "Hello then search for cats"'),
                         [('draft',('chrome','Hello then search for cats'))])
        self.assertEqual(decide('open note pad and write First draft'),[('app','Notepad'),('input',('','First draft'))])
        self.assertFalse(covers('bring up calculator and set volume to 27',[('app','Calculator')]))
        self.assertFalse(covers('show CPU usage',[('app','Paint')]))
        self.assertTrue(covers('bring up my adding machine and lower volume to 27',[('app','Calculator'),('volume','27')]))

    def test_destination(self):
        self.assertTrue(same_address('https://www.example.com','www.example.com/'))
        for current in ('example.com','https://www.example.com.evil','https://www.example.com/other'):
            self.assertFalse(same_address('https://www.example.com',current))

    def test_recovery_only_credits_same_read(self):
        def result(name,value,success):
            return ToolResult(tool_name=name,content='result',success=success,metadata=retry_metadata(name,{'query':value}))
        first=result('web_search','x',False)
        self.assertFalse(unresolved([first,result('web_search','x',True)]))
        self.assertEqual(unresolved([first,result('web_search','y',True)]),[first])
        self.assertTrue(unresolved([result('file_write','x',False),result('file_write','x',True)]))

    def test_contact(self):
        self.assertEqual(decide('Call Rohith'),[('dial','@Rohith')])
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'contacts.json'
            path.write_text(json.dumps({'First Last':'+1 202 555 0100'}))
            self.assertEqual(contact_number('first last',path),'+12025550100')
            with self.assertRaises(Blocked):contact_number('First',path)
            path.write_text('{"name":"111111111","Name":"222222222"}')
            with self.assertRaises(Blocked):contact_number('name',path)

    def test_managed_chrome_real_dom(self):
        from playwright.sync_api import sync_playwright
        from extensions.tools.browser_draft import Drafts
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel='chrome',headless=True)
            try:
                html='<label>City<input></label><label>Color<select><option>Red</option><option>Blue</option></select></label><label>Secret<input type=password></label>'
                manager=Drafts()
                def setup(**kwargs):
                    page=browser.new_page(**kwargs)
                    page.route('**/*',lambda route:route.fulfill(body=html,content_type='text/html'))
                    return page
                def act(op,*args):return manager._web('test',op,args,lambda:None,Mock())
                with patch.object(manager,'_browser') as factory:
                    factory.return_value.new_page.side_effect=setup
                    for url in ('https://example.org/','https://example.org/second'):
                        act('visit',url)
                    act('tab','1')
                    self.assertIn('City',act('inspect'))
                    act('fill','City','Chicago')
                    act('select','Color','Blue')
                    page=manager.active_tab['test']
                    self.assertEqual(page.get_by_label('City').input_value(),'Chicago')
                    self.assertEqual(page.locator('select').input_value(),'Blue')
                    for label in ('City','Secret'):
                        with self.assertRaises(StepFailure):act('fill',label,'another value')
                    self.assertEqual(manager.tabs['test'][1].get_by_label('City').input_value(),'')
            finally:browser.close()
