import unittest
from unittest.mock import Mock,patch
from types import SimpleNamespace

from extensions.agents import navigation as nav
from extensions.agents.companion import decide,wait_enabled,StepFailure
from extensions.security.execution import Execution,Cancelled
from extensions.engines.model_router import FREEFALL_MODEL


def screen(*names):
    return {'app':'reader.exe','controls':[
        dict(name=n,kind='TabItem',bounds=[30,i*30,200,i*30+25]) for i,n in enumerate(names)]}


class NavigationTests(unittest.TestCase):
    def setUp(self):
        self.controller=Mock(policy={'mode':'adaptive','access':'partial'})
        self.controller.freefall=SimpleNamespace(active=True,target=(1,2))
        self.execution=Execution()
        self.controller.check.side_effect=lambda ex:ex.check()
        self.approve=self.controller.manager.request_approval
        self.approve.return_value=True
        self.client=self.controller.manager.client_factory.return_value
        self.client.generate.return_value='1'
        self.identity=('reader.exe','Sample',(0,0,400,400))
        self.enterContext(patch.object(nav,'window',return_value=self.identity))
        self.enterContext(patch.object(nav,'wait_enabled'))
        self.enterContext(patch.object(nav,'time',Mock()))
        self.read_original=nav.snapshot
        self.read=self.enterContext(patch.object(nav,'snapshot'))
        self.invoke=self.enterContext(patch.object(nav,'invoke_visible'))

    def run_goal(self,command='Find font size in this app'):
        [step]=decide(command)
        return nav.navigate(self.controller,'1',self.execution,(1,2),*step)

    def test_edit_checks_readback_and_rejects_overwrite(self):
        field=Mock()
        field.element_info.name='City'
        field.element_info.element.CurrentIsPassword=False
        pattern=field.iface_value
        pattern.CurrentIsReadOnly=False
        pattern.CurrentValue=''
        pattern.SetValue.side_effect=lambda value:setattr(pattern,'CurrentValue',value)
        with patch('pywinauto.Desktop') as desktop:
            desktop.return_value.window.return_value.wrapper_object.return_value.descendants.return_value=[field]
            args=(self.controller,'1',self.execution,(1,2),'input','City','Chennai')
            self.assertIn('Verified',nav.edit_control(*args))
            with self.assertRaisesRegex(StepFailure,'No overwrite'):
                nav.edit_control(*args)
            pattern.SetValue.assert_called_once_with('Chennai')

    def test_notepad_only_writes_to_verified_new_tab(self):
        nav.window.return_value=('notepad.exe','Untitled',(0,0,400,400))
        old,new,add,first,second=(Mock() for _ in range(5))
        for idx,(field,tab) in enumerate(((old,first),(new,second))):
            field.element_info.element.CurrentIsPassword=False
            field.iface_value.CurrentIsReadOnly=False
            tab.element_info.runtime_id=(10,idx)
            tab.iface_selection_item.CurrentIsSelected=True
        old.iface_value.CurrentValue='existing text'
        new.iface_value.CurrentValue=''
        new.iface_value.SetValue.side_effect=lambda text:setattr(new.iface_value,'CurrentValue',text)
        add.element_info.name='Add new tab'
        controls={'TabItem':[first],'Document':[old],'Button':[add]}
        def switch():
            first.iface_selection_item.CurrentIsSelected=False
            controls.update(TabItem=[first,second],Document=[new])
        with patch('pywinauto.Desktop') as desktop:
            root=desktop.return_value.window.return_value.wrapper_object.return_value
            root.descendants.side_effect=lambda control_type:controls.get(control_type,[])
            args=(self.controller,'1',self.execution,(1,2),'input','','hello')
            with self.assertRaisesRegex(StepFailure,'unverified'):
                nav.edit_control(*args)
            new.iface_value.SetValue.assert_not_called()
            add.iface_invoke.Invoke.side_effect=switch
            self.assertIn('Verified',nav.edit_control(*args))
            old.iface_value.SetValue.assert_not_called()
            new.iface_value.SetValue.assert_called_once_with('hello')

    def test_two_verified_steps_then_highlight(self):
        first=screen('Settings','Help','Delete','Password')
        second=screen('Appearance','Keyboard')
        self.read.side_effect=[first,first,first,second,second,screen('Font size')]
        answer=self.run_goal('Okay, Jarvis. Could you please take me to font size in this app?')
        self.assertIn('Highlighted font size',answer)
        self.assertEqual(self.execution.tool_calls,2)
        self.assertEqual(self.approve.call_count,2)
        self.assertEqual([c.args[-1]['name'] for c in self.invoke.call_args_list],['Settings','Appearance'])
        data=self.client.generate.call_args_list[0].args
        self.assertTrue(data[3])
        self.assertNotIn('Password',data[0])
        self.assertNotIn('Delete',data[0])

    def test_suggestions_and_exact_match_never_send_input(self):
        self.read.return_value=screen('Help','Help','Font size','Send')
        answer=self.run_goal('What can I do here?')
        self.assertIn('Font size',answer)
        self.assertNotIn('Help',answer)
        self.assertNotIn('Send',answer)
        self.assertIn('Highlighted',self.run_goal())
        self.client.generate.assert_not_called()
        self.invoke.assert_not_called()

    def test_native_snapshot_and_offline_role_mapping(self):
        controls=[SimpleNamespace(name='Display',kind='tab',bounds=[1,2,3,4])]
        with patch('bridge.rust_engine.available',return_value=True), \
                patch('bridge.rust_engine.window_controls',return_value=SimpleNamespace(controls=controls)) as rust, \
                patch.object(nav,'desktop_context') as fallback:
            rows=self.read_original((1,2),'reader.exe','Display')['controls']
            rust.assert_called_once_with(1,2)
            self.assertEqual(rows[0]['kind'],'TabItem')
            fallback.assert_not_called()

    def test_cloud_opt_in_and_approval_declined(self):
        self.execution=Execution(private=False,selected_model=FREEFALL_MODEL)
        self.read.return_value=screen('Settings','Confirm','Billing')
        self.approve.side_effect=[False,True,False]
        with self.assertRaises(Cancelled):self.run_goal()
        self.client.generate.assert_not_called()
        with self.assertRaises(Cancelled):self.run_goal()
        self.assertEqual(self.client.generate.call_args.args[4],FREEFALL_MODEL)
        self.assertNotIn('Billing',self.client.generate.call_args.args[0])
        self.invoke.assert_not_called()

    def test_full_navigation_only_one_sharing_prompt_per_route(self):
        self.controller.policy['access']='full'
        self.execution=Execution(private=False,selected_model=FREEFALL_MODEL)
        a,b=screen('Settings'),screen('Appearance')
        self.read.side_effect=[a,a,b,b,screen('Font size')]
        self.assertIn('Highlighted',self.run_goal())
        self.approve.assert_called_once()
        self.assertIn('NVIDIA',self.approve.call_args.args[1])
        self.assertEqual(self.invoke.call_count,2)

    def test_invalid_reply_changed_target_and_stale_approval(self):
        self.read.return_value=screen('Settings')
        self.client.generate.return_value='1; click Delete'
        with self.assertRaises(StepFailure):self.run_goal()
        self.client.generate.return_value='1'
        self.read.side_effect=[screen('Settings'),screen('New')]
        with self.assertRaises(StepFailure):self.run_goal()
        self.controller.freefall.target=None
        with self.assertRaises(StepFailure):self.run_goal()
        self.invoke.assert_not_called()

    def test_guide_and_cancel(self):
        self.controller.policy['mode']='guide'
        self.read.return_value=screen('Settings')
        self.assertIn('No input',self.run_goal())
        self.controller.policy['mode']='adaptive'
        self.approve.side_effect=lambda *a:self.execution.cancelled.set() or True
        with self.assertRaises(Cancelled):self.run_goal()
        self.invoke.assert_not_called()

    def test_error_explanation_local_and_excluded_from_future_prompts(self):
        from extensions.agents.manager import inference_history,LOCAL_WINDOW
        self.read.return_value={'app':'reader.exe','controls':[
            {'kind':'Text','name':'File not found: trial.txt'},
            {'kind':'Text','name':'Password error: sensitive'},
            {'kind':'Button','name':'Retry'}]}
        result=self.run_goal('Explain this error')
        self.assertIn('trial.txt',result)
        self.assertNotIn('sensitive',result)
        history=[dict(role='assistant',content=LOCAL_WINDOW+result)]
        self.assertNotIn('trial.txt',str(inference_history(history)))
        self.assertIn('trial.txt',str(history))
        self.invoke.assert_not_called()
        self.client.generate.assert_not_called()

    def test_stalled_navigation_never_repeats(self):
        self.read.return_value=screen('Settings')
        with self.assertRaisesRegex(StepFailure,'not repeated'):self.run_goal()
        self.invoke.assert_called_once()

    def test_transient_and_persistent_dialog(self):
        with patch('extensions.agents.companion.window',return_value=self.identity), \
                patch('extensions.agents.companion.time.sleep'),patch('win32gui.IsWindowEnabled') as enabled:
            enabled.side_effect=[False,True]
            wait_enabled(self.controller,self.execution,(1,2),self.identity)
            enabled.side_effect=None
            enabled.return_value=False
            with self.assertRaisesRegex(StepFailure,'dialog'):
                wait_enabled(self.controller,self.execution,(1,2),self.identity)
