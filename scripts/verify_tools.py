"""Exercise real local handlers against fresh fixtures. Run only as a separate process."""
import asyncio
from collections import Counter
from contextlib import closing
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import time


def cases(folder,repo):
    from docx import Document
    from pypdf import PdfWriter
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
    marker='JarvisFixture'
    with PdfWriter() as pdf:
        page=pdf.add_blank_page(width=300,height=120)
        font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),
                               NameObject('/BaseFont'):NameObject('/Helvetica')})
        page['/Resources'][NameObject('/Font')]=DictionaryObject({NameObject('/F1'):font})
        stream=DecodedStreamObject()
        stream.set_data(b'BT /F1 12 Tf 20 40 Td (JarvisFixture) Tj ET')
        page[NameObject('/Contents')]=stream
        pdf.write(folder/'sample.pdf')
    doc=Document()
    doc.add_paragraph(marker)
    doc.save(folder/'convert.docx')
    for version in (1,2):
        (folder/f'v{version}.txt').write_text(f'1.1 Update within {version} days.',encoding='utf8')
    (folder/'patch.txt').write_text('original\n',encoding='utf8')
    (folder/'health.csv').write_text('date,steps\n2026-10-01,1000\n',encoding='utf8')
    (folder/'requirements.csv').write_text('requirement_id,requirement\nR1,Check fixture\n',encoding='utf8')
    (folder/'tests.csv').write_text('test_id,requirement_id,result,evidence\nT1,R1,pass,fixture\n',encoding='utf8')
    source=folder/'sample.txt'
    source.write_text('Label: '+marker,encoding='utf8')
    with closing(sqlite3.connect(folder/'sample.db')) as db, db:
        db.execute('create table sample(label text)')
        db.execute('insert into sample values (?)',(marker,))
    upstream={
        'system_resources':{},'model_inventory':{},'process_inventory':{},'service_inventory':{},
        'calculator':{'expression':'12+7'},
        'apply_patch':{'patch':'@@ -1,1 +1,1 @@\n-original\n+JarvisFixture\n','path':str(folder/'patch.txt'),'backup':False},
        'memory_store':{'content':'Fixture data '+marker,'source':'example.txt'},
        'memory_index':{'path':str(source)},'memory_retrieve':{'query':marker},
        'memory_search':{'query':marker},'retrieval':{'query':marker},'knowledge_search':{'query':marker},
        'memory_manage':{'action':'add','entry':marker},
        'user_profile_manage':{'action':'add','entry':marker},
        'kg_add_entity':{'entity_id':'fixture','entity_type':'sample','name':marker},
        'kg_add_relation':{'source_id':'fixture','target_id':'fixture','relation_type':'reflexive'},
        'kg_query':{'entity_type':'sample'},'kg_neighbors':{'entity_id':'fixture'},
        'llm':{'prompt':'Reply with only the word BLUE.'},'digest_collect':{'sources':[]},
        'repl':{'code':'print(12+7)'},
        'knowledge_sql':{'query':'SELECT content FROM knowledge_chunks LIMIT 1'},
        'scan_chunks':{'question':'What color is JarvisFixture? Reply with the exact color only.','max_chunks':1},
        'text_to_speech':{'text':'The color of the sky is blue.','backend':'jarvis_local','output_dir':str(folder)},
        'think':{'thought':'Verify a local fixture.'},
        'db_query':{'query':'SELECT label FROM sample','db_path':str(folder/'sample.db')},
        'file_write':{'path':str(folder/'output.txt'),'content':marker},
        'file_read':{'path':str(folder/'output.txt')},
        'pdf_extract':{'file_path':str(folder/'sample.pdf'),'pages':'1'},
        'code_interpreter':{'code':'print(12+7)'},'shell_exec':{'command':'echo JarvisFixture','working_dir':str(folder)},
        'git_status':{'repo_path':str(repo)},'git_diff':{'repo_path':str(repo)},'git_log':{'repo_path':str(repo),'count':1},
    }
    empty="""action_summary agent_list avatar_state bg_task_list briefing_history case_list
        clip_list conversation_list dashboard_snapshot fitness_check fitness_summary focus_stats focus_status
        image_list inbox_counts kb_graph kb_list memory_review model_current model_list model_stats note_list
        note_today persona_get preset_list reminder_list routine_list runbook_list schedule_list scratchpad_list
        sentinel_list situation_alert_list situation_feed_list situation_feed_presets skill_list system_status
        timer_list todo_list undo_list verify_last_action voice_memo_list weather_providers workflow_list""".split()
    entries={
        'action_history':{'limit':1},'apps_search':{'name':'Notepad'},
        'avatar_mood':{'mood':'focused'},'avatar_form':{'form':'sphere'},
        'avatar_colorway':{'primary':'#3399ff'},'avatar_pose':{'pose':'idle'},'avatar_particles':{'particles':800},
        'case_save':{'title':marker},'conversation_search':{'query':marker},
        'dashboard_widget_add':{'widget_id':'fixture','title':marker},
        'dashboard_push':{'widget_id':'fixture','value':19},'dashboard_read':{'tab':'home'},
        'daily_note':{'text':marker},'dry_run':{'tool_name':'system_status','arguments':{}},
        'file_extract':{'path':str(source)},'file_index_folder':{'folder':str(folder)},
        'file_search':{'query':marker},'file_name_search':{'query':'sample'},
        'files_mkdir':{'path':str(folder/'example')},
        'files_write':{'path':str(folder/'example'/'entry.txt'),'content':marker},
        'files_read':{'path':str(folder/'example'/'entry.txt')},'files_list':{'path':str(folder)},
        'files_search':{'root':str(folder),'query':'sample'},
        'fitness_log':{'activity':'walking','value':5,'unit':'minutes'},
        'git_diff':{'path':str(repo)},'git_log':{'path':str(repo),'limit':1},'git_status':{'path':str(repo)},
        'codereview_diff':{'directory':str(repo)},'codereview_stats':{'directory':str(repo)},
        'codereview_log':{'directory':str(repo),'count':1},
        'codereview_blame':{'directory':str(repo),'file':'README.md','start_line':1,'end_line':2},
        'inbox_ingest':{'channel':'email','sender':'sample@example.invalid','subject':marker,'body':marker},
        'inbox_list':{'query':marker},
        'invoice_create':{'client_name':marker,'items':[{'description':'fixture','unit_price':1}]},
        'invoice_list':{},'kb_add':{'title':marker,'body':'Sample content for '+marker},
        'kb_read':{'title':marker},'kb_search':{'query':marker},
        'memory_remember':{'text':marker},'memory_recall':{'query':marker},
        'note_add':{'text':marker},'note_daily_append':{'text':marker},'note_search':{'query':marker},
        'persona_set':{'text':'Respond clearly.'},'persona_append':{'instruction':'Use short sentences.'},
        'plan_create':{'title':marker,'steps':['Read fixture','Check value']},
        'process_list':{'limit':2},'project_create':{'name':marker,'type':'python','path':str(folder)},
        'project_analyze':{'path':str(folder/marker)},
        'runbook_create':{'name':marker,'steps':[{'title':'Read fixture','tool_name':'todo_list'}]},
        'runbook_get':{'name':marker},'runbook_run':{'name':marker,'dry_run':False},
        'scratchpad_add':{'text':marker},'scratchpad_search':{'query':marker},
        'shell_run':{'command':'echo JarvisFixture','cwd':str(folder)},
        'todo_add':{'title':marker},'todo_update':{'item':marker,'priority':'high'},'todo_done':{'item':marker},
        'tool_inspect':{'tool_name':'todo_list'},'tool_search':{'query':'note'},
        'voice_memo_search':{'query':marker},'web_clip':{'url':'https://example.invalid','title':marker,'content':marker},
        'dashboard_widget_remove':{'widget_id':'fixture'},
        'document_intake':{'paths':[str(source)],'fields':[{'name':'Label'}]},
        'file_find':{'query':'sample','path':str(folder)},
        'files_move':{'source':str(source),'destination':str(folder/'copy.txt'),'as_copy':True},
        'health_log':{'metric':'steps','value':1234},'health_sources':{},'health_summary':{},
        'health_import':{'path':str(folder/'health.csv')},
        'fitness_reminder':{'name':marker,'enabled':False},
        'focus_start':{'duration_minutes':10,'label':marker},'focus_end':{},
        'content_search':{'pattern':marker,'path':str(folder),'file_filter':'*.txt'},
        'credential_generate':{'length':24},
        'uat_trace':{'requirements':str(folder/'requirements.csv'),'tests':str(folder/'tests.csv')},
        'health_trend':{'metric':'steps'},'map_providers':{},'calendar_feeds':{},
        'routine_create':{'name':marker,'routine_type':'health_check','schedule':'daily 08:00'},
        'schedule_create':{'description':marker,'schedule':'in 30m'},
        'reminder_set':{'message':marker,'minutes':45},'timer_set':{'duration':'1h','label':marker},
        'stopwatch':{'action':'reset'},'sentinel_create':{'name':marker,'condition':'cpu_above','threshold':99},
        'sentinel_check':{'name':marker},'sentinel_remove':{'name':marker},'situation_feed_add':{'name':marker,'feed_type':'manual'},
        'situation_alert':{'name':marker,'keywords':['FixtureAlert']},
        'workflow_record_start':{'name':marker},'workflow_record_step':{'tool_name':'system_status'},
        'workflow_record_stop':{},'workflow_replay':{'name':marker},'workflow_delete':{'name':marker},
        'runbook_delete':{'name':marker},'kb_delete':{'title':marker},
        'file_convert':{'path':str(folder/'convert.docx'),'to_format':'txt'},
        'clipboard_pin':{'text':marker},'clipboard_pinned':{},'clipboard_history':{},
        'clipboard_search':{'query':marker},
        'windows_list':{},'ambient_focus_history':{},
        'regulatory_compare':{'first':str(folder/'v1.txt'),'second':str(folder/'v2.txt')},
        'mcp_catalogue':{},'community_skills':{},'telegram_status':{},'whatsapp_status':{},
        'whatsapp_autoreply_status':{},'news_sources':{'country':'IN'},'research_status':{},
        'gods_eye_status':{},'error_explain':{'error':'Sample input error','language':'python'},
        'skill_create':{'name':'fixture','description':marker,'triggers':[marker],'instructions':'Return BLUE.'},
        'voice_memo_save':{'transcript':marker,'title':marker},
        'agent_create':{'name':marker,'goal':'Return only the word BLUE.'},
        'bg_task_create':{'name':marker,'goal':'Return only the word BLUE.'},
        'agent_handoff':{'name':marker,'goal':'Return only the word BLUE.','wait':False},
        'brightness_get':{}
    }
    for name in empty:entries.setdefault(name,{})
    return {**upstream,**{'ankit_'+k:v for k,v in entries.items()}}


async def verify(root,models_only=False,adaptive=False):
    from bridge.api import create_app  # Boot the pinned runtime before importing upstream tools.
    from bridge.control import request
    from bridge.runtime import ROOT
    from extensions.tools import registry
    from extensions.agents.manager import TaskManager
    from bridge.settings import Settings, load_settings
    from extensions.engines.openjarvis_engine import AdaptiveEngine
    from extensions.memory.store import Store
    from extensions.security.execution import Execution
    from jsonschema import Draft202012Validator
    import psutil

    live={item['name']:item for item in request('tools')}
    report={'started_utc':datetime.now(timezone.utc).isoformat(),
            'scope':'Real handlers with a temporary store and synthetic data. Public GET checks only for network probes. No personal account actions.',
            'tools':{k:{'status':'not exercised'} for k in live}}
    if adaptive and load_settings().default_private:
        raise RuntimeError('Adaptive retest disabled by private mode')
    if models_only or adaptive:
        report=json.loads((ROOT/'data/tool-live.json').read_text(encoding='utf8'))
        if set(report['tools'])!=set(live):raise RuntimeError('Registry changed, run full verification')
    if adaptive:
        report['scope']='Isolated handlers, synthetic fixtures, public GET probes and three adaptive inference checks. No personal account actions.'
        report['adaptive_retest_utc']=datetime.now(timezone.utc).isoformat()
        report.setdefault('before_adaptive',{key:report['tools'][key] for key in ('llm','scan_chunks','ankit_agent_handoff')})
    elif models_only:
        report['model_retest_utc']=datetime.now(timezone.utc).isoformat()
        report['prior_model_checks']={k:v for k,v in report['tools'].items() if k in
            ('llm','scan_chunks','text_to_speech','audio_transcribe','ankit_agent_handoff')}
        report['tools']['audio_transcribe']={'status':'not exercised'}
    work=root/'fixtures'
    work.mkdir()
    plan=cases(work,ROOT/'core/openjarvis')
    store=Store(root/'test.db')
    engine=AdaptiveEngine(mode='fast' if adaptive else 'auto',private=not adaptive,
                          selected_model=None if adaptive else 'ollama/qwen2.5:0.5b')
    if not registry.ankit_registry():raise RuntimeError('Missing registry')
    from jarvis import config
    if config.DATA_DIR.resolve()!=root/'ankit':raise RuntimeError('Test storage is not isolated')
    from openjarvis.core.paths import get_config_dir
    os.environ['OPENJARVIS_HOME']=str(root/'openjarvis')
    if get_config_dir().resolve()!=root/'openjarvis':raise RuntimeError('Check OpenJarvis isolation')
    from openjarvis.connectors.store import KnowledgeStore
    with KnowledgeStore(get_config_dir()/'knowledge.db') as index:
        index.store('JarvisFixture color is BLUE.',source='test',title='Fixture')
    manager=TaskManager(store=store,settings=Settings(allowlist=(),max_output_tokens=64))
    await registry.bind_hub(manager)
    if not registry._HUB:raise RuntimeError('Isolated hub failed to start')
    try:
        audit_id=registry._HUB.store.add_audit(run_id='sample',tool='todo_list',args={},tier=0,
                                              decision='allow',decided_by='test',status='ok')
        plan['ankit_action_detail']={'audit_id':audit_id}
        plan.update(http_request={'url':'https://example.com/','timeout':8},
                    ankit_weather_get={'location':'London'},ankit_air_quality={'location':'London'})
        for name,row in live.items():
            if row['category']=='internal':
                result=registry.OpenJarvisToolRun(Execution(),lambda _:None,engine,(name,)).execute(tool_name=name,arguments={})
                report['tools'][name]={'status':'denied' if not result.success else 'failed'}
        queue=list(plan.items())
        if adaptive:
            queue=[(key,plan[key]) for key in ('llm','scan_chunks','ankit_agent_handoff')
                   if report['tools'][key].get('scope')!='Adaptive retest, synthetic text']
        elif models_only:
            queue=[(key,plan[key]) for key in ('llm','scan_chunks','ankit_agent_handoff','text_to_speech')]
        while queue:
            name,args=queue.pop(0)
            if not live.get(name,{}).get('available'):continue
            events=[]
            start=time.monotonic()
            try:
                if not adaptive and name in ('llm','scan_chunks','ankit_agent_handoff'):
                    # Avoid overlapping a local model load with fixture cleanup or indexing.
                    for _ in range(20):
                        if psutil.virtual_memory().available>=2.1*1024**3 and psutil.cpu_percent(.2)<78:break
                        await asyncio.sleep(1)
                if name in registry.CREATORS:
                    # Wait for cancelled fixture workers to release the inference lock.
                    for _ in range(100):
                        if not manager.executions:break
                        await asyncio.sleep(.1)
                Draft202012Validator(live[name]['parameters']).validate(args)
                enabled=[name,'ankit_todo_list'] if name=='ankit_runbook_run' else [name]
                tool=registry.make_tools(enabled,Execution(private=not adaptive,selected_model=engine.selected_model),events.append,store,engine)[0]
                if name in ('user_profile_manage','memory_manage'):
                    target=tool.source._user_path if name=='user_profile_manage' else tool.source._memory_path
                    if not target.resolve().is_relative_to(root):raise RuntimeError('unsafe test location')
                result=await asyncio.to_thread(tool.execute,**args)
                if not result.success:
                    code=events[-1].get('error','tool failure') if events else 'no event'
                    raise RuntimeError(code)
                try:value=json.loads(result.content)
                except ValueError:value=result.content
                if isinstance(value,dict) and ((value.get('error') and name!='ankit_error_explain') or value.get('success') is False or value.get('ok') is False):
                    raise RuntimeError('handler returned failure')
                if name in ('db_query','file_read','pdf_extract','ankit_files_read','ankit_kb_read','ankit_note_search',
                            'ankit_inbox_list','ankit_scratchpad_search','ankit_file_extract','ankit_shell_run','shell_exec',
                            'ankit_routine_list','ankit_document_intake','ankit_schedule_list','ankit_reminder_list','ankit_timer_list'):
                    if 'JarvisFixture' not in result.content:raise RuntimeError('missing fixture')
                if name in ('code_interpreter','calculator','repl') and '19' not in result.content:raise RuntimeError('wrong arithmetic')
                if name in ('knowledge_sql','scan_chunks') and 'blue' not in result.content.lower():raise RuntimeError('missing color')
                if name in ('ankit_agent_create','ankit_bg_task_create'):
                    prefix=name.removesuffix('create')
                    queue[:0]=[(prefix+'cancel',dict(task_id=value['task_id'])),(prefix+'status',dict(task_id=value['task_id']))]
                if name in ('ankit_agent_status','ankit_bg_task_status') and value['status']!='cancelled':
                    raise RuntimeError('cancellation did not persist')
                if name=='ankit_agent_handoff':
                    for _ in range(120):
                        row=registry._HUB.agents.get(value['task_id'])
                        if row['status']!='running':break
                        await asyncio.sleep(.5)
                    if row['status']!='done' or 'blue' not in str(row['result']).lower():
                        with store.connect() as db:
                            state,error=db.execute('SELECT state,error FROM tasks ORDER BY rowid DESC LIMIT 1').fetchone()
                        if (error or '').startswith('Inference unavailable'):raise RuntimeError('local inference unavailable')
                        raise RuntimeError('delegated task '+state)
                if name=='llm' and 'blue' not in result.content.lower():raise RuntimeError('unexpected response')
                if name=='text_to_speech':
                    queue.insert(0,('audio_transcribe',dict(provider='local',file_path=result.content)))
                if name=='audio_transcribe':
                    from extensions.speech import local
                    local.close()
                    if 'blue' not in result.content.lower():raise RuntimeError('missing spoken color')
                if name=='http_request' and 'example domain' not in result.content.lower():raise RuntimeError('unexpected public response')
                if name=='ankit_brightness_get' and not isinstance(value.get('brightness'),int):raise RuntimeError('brightness reading unavailable')
                if name in ('memory_retrieve','memory_search','retrieval','knowledge_search','kg_query','kg_neighbors','ankit_clipboard_pinned'):
                    if 'JarvisFixture' not in result.content:raise RuntimeError('missing fixture')
                if name=='apply_patch' and (work/'patch.txt').read_text().strip()!='JarvisFixture':raise RuntimeError('patch failed')
                if name=='ankit_file_convert' and (work/'convert.txt').read_text().strip()!='JarvisFixture':raise RuntimeError('conversion failed')
                if name=='ankit_runbook_run' and value.get('succeeded')!=1:raise RuntimeError('runbook step failed')
                if name=='ankit_note_add':queue.append(('ankit_note_delete',dict(note_id=value['saved']['id'])))
                if name=='ankit_memory_remember':queue.append(('ankit_memory_forget',dict(id=value['id'])))
                if name=='ankit_scratchpad_add':
                    queue.extend([('ankit_scratchpad_delete',dict(note_id=value['id'])),('ankit_scratchpad_clear',{})])
                if name=='ankit_todo_done':
                    queue.append(('ankit_todo_delete',dict(item=value['updated']['id'])))
                if name=='ankit_credential_generate' and len(value['password'])!=24:raise RuntimeError('wrong length')
                if name=='ankit_voice_memo_save':
                    queue.extend([('ankit_voice_memo_get',dict(memo_id=value['id'])),('ankit_voice_memo_delete',dict(memo_id=value['id']))])
                if name in ('ankit_voice_memo_get','ankit_situation_briefing','ankit_content_search') and 'JarvisFixture' not in result.content:
                    raise RuntimeError('missing fixture')
                if name=='ankit_invoice_create':
                    number=value['invoice']['invoice_number']
                    queue.extend([('ankit_invoice_get',dict(invoice_number=number)),
                                  ('ankit_invoice_update_status',dict(invoice_number=number,status='paid'))])
                if name=='ankit_case_save':
                    case=value.get('case',value)
                    if case.get('id'):queue.append(('ankit_case_get',dict(case_id=case['id'])))
                if name=='ankit_inbox_ingest':
                    msg=value.get('message',value)
                    if msg.get('id'):
                        queue.extend([('ankit_inbox_read',dict(msg_id=msg['id'])),('ankit_inbox_mark',dict(msg_id=msg['id'],action='read'))])
                if name=='ankit_plan_create':
                    queue.append(('ankit_plan_action',dict(plan_id=value['plan']['id'],action='approve')))
                if name=='ankit_situation_feed_add':
                    queue.extend([('ankit_situation_ingest',dict(feed_id=value['added'],items=[dict(title='JarvisFixture')])),
                                  ('ankit_situation_refresh',{}),('ankit_situation_briefing',{}),
                                  ('ankit_situation_feed_remove',dict(feed_id=value['added']))])
                cancellations={'ankit_routine_create':('ankit_routine_delete','task_id'),
                               'ankit_schedule_create':('ankit_schedule_cancel','task_id'),
                               'ankit_reminder_set':('ankit_reminder_cancel','id'),
                               'ankit_timer_set':('ankit_timer_cancel','timer_id')}
                if name in cancellations:
                    cancel,key=cancellations[name]
                    queue.append((cancel,{key:value[key]}))
                report['tools'][name]={'status':'live','ms':round((time.monotonic()-start)*1000)}
                if adaptive:
                    metrics=engine.client.last_metrics
                    if name=='ankit_agent_handoff':
                        metrics=next(json.loads(e['payload']) for e in store.events() if e['type']=='model.completed')
                    report['tools'][name].update(scope='Adaptive retest, synthetic text',model=metrics['model'],engine=metrics['engine'])
                if name in ('ankit_whatsapp_status','ankit_telegram_status'):
                    report['tools'][name]['scope']='Status query only, no messages sent'
            except Exception as exc:
                reason=str(exc) if type(exc) is RuntimeError and len(str(exc))<45 else type(exc).__name__
                print(name,reason,flush=True)
                report['tools'][name]={'status':'failed','reason':reason}
    finally:
        await registry.close_hub()
        manager.close()
        from extensions.speech import local
        local.close()
        from jarvis import health
        from jarvis.tools import inbox_tools, situation_tools
        for module in (health,inbox_tools,situation_tools):
            if module._conn is not None:
                module._conn.close()
                module._conn=None
    counts=Counter(v['status'] for v in report['tools'].values())
    report['counts']=dict(counts)
    (ROOT/'data/tool-live.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print(counts)
    return int(bool(counts['failed']))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--models-only',action='store_true',help='Retest inference and speech in an existing registry report')
    group.add_argument('--adaptive',action='store_true',help='Retest three synthetic prompts with configured cloud routing')
    args=parser.parse_args()
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[1]/'data') as tmp:
        root=Path(tmp).resolve()
        os.environ['JARVIS_DATA_DIR']=str(root/'ankit')
        os.environ['GIT_OPTIONAL_LOCKS']='0'
        raise SystemExit(asyncio.run(verify(root,args.models_only,args.adaptive)))
