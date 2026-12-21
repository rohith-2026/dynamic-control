import json
import subprocess
from unittest.mock import patch

import pytest

from bridge import rust_engine


def test_active_window_ipc_is_typed_and_bounded():
    row={'hwnd':1234,'pid':99,'process':'code.exe','process_path':r'C:\Program Files\Code.exe',
         'title':'Workspace','unresponsive':False}
    completed=subprocess.CompletedProcess([],0,json.dumps({'ok':True,'data':row})+'\n','')
    with patch('bridge.rust_engine.subprocess.run',return_value=completed) as run:
        result=rust_engine.active_window()
    assert result.hwnd==1234 and result.pid==99 and result.process=='code.exe'
    request=json.loads(run.call_args.kwargs['input'])
    assert request=={'op':'active_window','hwnd':None,'pid':None,'action':None}
    assert run.call_args.kwargs['timeout']==3


def test_window_action_rejects_unlisted_actions_before_ipc():
    with patch('bridge.rust_engine.subprocess.run') as run,pytest.raises(ValueError):
        rust_engine.window_action(1234,99,'type')
    run.assert_not_called()


def test_window_action_requires_a_verified_typed_reply():
    completed=subprocess.CompletedProcess([],0,json.dumps({'ok':True,'data':{
        'hwnd':1234,'pid':99,'action':'focus','verified':True}})+'\n','')
    with patch('bridge.rust_engine.subprocess.run',return_value=completed):
        result=rust_engine.window_action(1234,99,'focus')
    assert result.verified and result.action=='focus'


def test_window_action_fails_closed_when_native_verification_fails():
    completed=subprocess.CompletedProcess([],0,json.dumps({'ok':False,'error':'window target changed'})+'\n','')
    with patch('bridge.rust_engine.subprocess.run',return_value=completed),pytest.raises(RuntimeError,match='window target changed'):
        rust_engine.window_action(1234,99,'close')


def test_window_controls_ipc_is_typed_and_redacts_unapproved_fields():
    completed=subprocess.CompletedProcess([],0,json.dumps({'ok':True,'data':{
        'controls':[{'name':'Search','kind':'edit','bounds':[10,20,210,50]}],
        'truncated':False}})+'\n','')
    with patch('bridge.rust_engine.subprocess.run',return_value=completed) as run:
        result=rust_engine.window_controls(1234,99)
    assert result.controls[0].name=='Search'
    request=json.loads(run.call_args.kwargs['input'])
    assert request=={'op':'window_controls','hwnd':1234,'pid':99,'action':None}
    assert run.call_args.kwargs['timeout']==3


def test_window_controls_fails_closed_on_unexpected_payload_fields():
    completed=subprocess.CompletedProcess([],0,json.dumps({'ok':True,'data':{
        'controls':[{'name':'Password','kind':'edit','bounds':[0,0,1,1],'value':'secret'}],
        'truncated':False}})+'\n','')
    with patch('bridge.rust_engine.subprocess.run',return_value=completed),pytest.raises(RuntimeError):
        rust_engine.window_controls(1234,99)
