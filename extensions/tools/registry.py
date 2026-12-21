"""Bounded tools with explicit capability checks and approval for desktop actions."""
import json
import os
import logging
import re
import sys
import asyncio
import inspect
import secrets
from contextlib import closing
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from functools import lru_cache
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field

from bridge.runtime import ROOT
from extensions.security.execution import GIT_WRITES, COMMAND_TOOLS
from bridge.runtime import bootstrap
from extensions.engines.model_registry import inventory
from extensions.telemetry.system import collect
from extensions.tools.desktop import WindowAction, window_action, installed_application

bootstrap()
from openjarvis.core.types import ToolResult
from openjarvis.tools._stubs import BaseTool, ToolSpec
from openjarvis.core.registry import ToolRegistry
from openjarvis.security.capabilities import canonical_tool_capabilities

logger=logging.getLogger(__name__)
UPSTREAM_SAFE_TOOLS=frozenset({'calculator','think','retrieval','llm','memory_retrieve','memory_search',
                              'system_status','git_status','git_diff','git_log','kg_query','kg_neighbors',
                              'knowledge_sql'})
UPSTREAM_INTERNAL_TOOLS=frozenset({'check_permission','queue_action','get_pending_actions',
                                   'record_decision','execute_pending_actions','knowledge_search'})
ANKIT_SOURCE_ROOT=ROOT/'references'/'JARVIS-ankitjha67'/'src'
_ANKIT_REGISTRY=None
_ANKIT_IMPORT_ERROR=None
_HUB=None
# Playwright sync objects must always run and close on their creating thread.
_BROWSER_WORKER=ThreadPoolExecutor(max_workers=1,thread_name_prefix='jarvis-browser')
_TASKS=None
CREATORS=frozenset({'ankit_agent_create','ankit_agent_handoff','ankit_bg_task_create'})
_LIVE_INFO=re.compile(r'\b(?:live|real[ -]?time|right now|currently|current|latest|today|breaking|score|scores)\b',re.I)
_SPORTS_INFO=re.compile(r'\b(?:cricket|football|soccer|tennis|basketball|baseball|hockey|rugby|formula 1|f1|sports?)\b',re.I)


def ankit_registry():
    """Load the cloned JARVIS tool registry without starting its standalone desktop app."""
    global _ANKIT_REGISTRY,_ANKIT_IMPORT_ERROR
    if _ANKIT_REGISTRY is not None:return _ANKIT_REGISTRY
    if _ANKIT_IMPORT_ERROR is not None:return {}
    try:
        os.environ.setdefault('JARVIS_DATA_DIR',str(ROOT/'data'/'ankit'))
        if str(ANKIT_SOURCE_ROOT) not in sys.path:sys.path.insert(0,str(ANKIT_SOURCE_ROOT))
        from jarvis.tools import REGISTRY as registry
        _ANKIT_REGISTRY=registry
        return _ANKIT_REGISTRY
    except Exception as exc:
        registry_module=sys.modules.get('jarvis.tools.registry')
        partial=getattr(registry_module,'REGISTRY',None)
        if partial:
            _ANKIT_REGISTRY=partial
            logger.warning('Some cloned JARVIS tool modules could not load: %s',type(exc).__name__)
            return _ANKIT_REGISTRY
        _ANKIT_IMPORT_ERROR=type(exc).__name__
        logger.warning('Cloned JARVIS tools could not load: %s',_ANKIT_IMPORT_ERROR)
        return {}


def ankit_names():
    return tuple(sorted('ankit_'+name for name in ankit_registry()))


def resolve_app(name):
    if not isinstance(name,str) or not name.strip() or len(name)>80:return None
    if not ankit_registry():return None
    from jarvis.tools.desktop import _load_apps
    return installed_application(name,_load_apps())


def open_installed_app(app):
    target=resolve_app(app)
    if target is None:raise ValueError('No unique installed application')
    from jarvis.tools.desktop import _open_app, AppQuery
    return _open_app(AppQuery(name=target['name']))


def _create_hub():
    from jarvis.gateway import Hub
    return Hub(token=secrets.token_urlsafe(32))


async def bind_hub(manager=None):
    """Bind tool services to the backend loop without launching the separate gateway UI."""
    global _HUB,_TASKS
    if not ankit_registry():return
    try:
        _HUB=await asyncio.to_thread(_create_hub)
        _HUB.loop=asyncio.get_running_loop()
        # Embedded mode skips Hub.start(), which normally wires the routine tools.
        _HUB._init_routines()
        _HUB.timers.start()
        _TASKS=manager
    except Exception as exc:
        logger.warning('Embedded Hub unavailable: %s',type(exc).__name__)


async def close_hub():
    global _HUB,_TASKS
    from openjarvis.tools.browser import _session
    if _session._playwright is not None:
        await asyncio.wrap_future(_BROWSER_WORKER.submit(_session.close))
    if _HUB is not None:
        for row in _HUB.agents.list_tasks(status='running'):
            await _HUB.agents.cancel(row['id'])
        await _HUB.stop()
        _HUB.clipboard.close()
        _HUB.memory.close()
        _HUB.file_index.close()
        _HUB=None
        _TASKS=None
        from jarvis.tools import context
        context._hub=None


async def delegate(name,args,execution):
    """Share the parent inference policy, two-worker queue and approval path."""
    if not _HUB or not _TASKS or execution.delegated:raise PermissionError('Delegation unavailable')
    execution.check()
    manager=_TASKS
    async def run(report):
        child=manager.submit({'agent':'auto','prompt':args.goal,'private':execution.private,
                              'selected_model':execution.selected_model},delegated=True)
        try:
            await report('Accepted by JARVIS',.1)
            while True:
                row=await asyncio.to_thread(manager.store.task,child['id'])
                if row['state']=='completed':return row['result']
                if row['state'] in ('cancelled','failed'):raise RuntimeError(row['state'])
                await asyncio.sleep(.5)
        except BaseException:
            manager.cancel(child['id'])
            raise
    if name=='ankit_bg_task_create':
        engine=_HUB.bg_engine
        ident=await asyncio.to_thread(engine.create,args.name,args.type,args.goal,args.priority,args.steps)
        async def background(ident,engine,report):return await run(report)
        if not await _HUB.bg_runner.submit(ident,background):raise RuntimeError('Task rejected')
        return {'task_id':ident,'status':'queued'}
    await _HUB.agents.cleanup()
    ident=_HUB.agents.create(args.name,args.goal)
    async def runner(task,report):return await run(report)
    if not await _HUB.agents.start(ident,runner):raise RuntimeError('Agent rejected')
    # Never block both queue workers waiting for their children.
    if getattr(args,'wait',False):
        for _ in range(60):
            row=_HUB.agents.get(ident)
            if row['status']!='running':return row
            await asyncio.sleep(.25)
    return {'task_id':ident,'status':'running','note':'Check agent_status for completion'}


def service_states():
    states={'embedded Hub':'connected' if _HUB else 'unavailable',
            'delegated agent queue':'bound' if _TASKS and _HUB else 'unavailable'}
    if _HUB:
        for name in ('memory','scheduler','file_index','clipboard','skills','agents','plans','timers',
                     'bg_engine','bg_runner','undo_stack','confirm_gate','verifier','ha','telegram','mcp','wake','phone'):
            states[name]='initialized' if getattr(_HUB,name,None) is not None else 'not connected'
        if _HUB.timers._running:states['timers']='running'
        for name in ('phone','wake','clipboard','scheduler','mcp'):
            states[name]='not started by this bridge'
    return states


@lru_cache(maxsize=512)
def _needs_hub(handler):
    try: return '_hub' in inspect.getsource(handler)
    except (OSError,TypeError):return False


def ankit_tool_status(source):
    """Surface cloned tools that rely on services owned by the source application's Hub."""
    if source.name=='apps_open':return 'automatic for directly requested installed applications'
    if source.name=='voice_call':
        try:
            from jarvis.call_providers import PROVIDERS
            names=[n for n,p in PROVIDERS.items() if p.configured()]
            return 'Configured, service not verified: '+', '.join(names) if names else 'No voice provider configured'
        except Exception:return 'Voice provider configuration unavailable'
    if _needs_hub(source.handler):
        return ('Embedded Hub connected, service settings may be required'
                if _HUB is not None else 'Source Hub service required')
    return 'Tool-specific runtime dependency or credential may be required'


def upstream_names():
    import openjarvis.tools  # noqa: F401 - imports every bundled registry module
    return tuple(sorted(ToolRegistry.keys()))


def expand_allowlist(allowlist):
    names=[]
    for name in allowlist:
        if name=='openjarvis_all':names.extend(upstream_names())
        elif name=='ankit_all':names.extend(ankit_names())
        else:names.append(name)
    return tuple(dict.fromkeys(names))


class _KnowledgeBackend:
    """Expose the existing local document index to OpenJarvis memory tools."""
    def __init__(self,store):
        self.documents=store

    def store(self,content,source=''):
        return str(self.documents.index_document(source or 'Memory',content)['id'])

    def retrieve(self,query,*,top_k=5):
        from openjarvis.tools.storage._stubs import RetrievalResult
        if not permitted('knowledge_search',self.documents.switches()):
            raise PermissionError('Knowledge search disabled')
        return [RetrievalResult(content=row['content'],source=row['title'],score=row['score'])
                for row in self.documents.search_knowledge(query,limit=top_k)]


def _execute_upstream(source,name,params,store):
    if name=='web_search':
        result=source.execute(**params)
        query=params.get('query','')
        if not isinstance(query,str) or re.search(r'https?://',query):return result
        if result.success and re.search(r'(?m)^Source: https?://',result.content):return result
        # Some free backends return empty pages or unusable redirect tokens.
        # Retry once against an independent backend with usable source URLs.
        try:
            from ddgs import DDGS
            limit=max(1,min(5,int(params.get('max_results',4))))
            rows=DDGS(timeout=6).text(query,max_results=limit,backend='bing')
            rows=[row for row in rows if str(row.get('href','')).startswith(('https://','http://'))]
            if rows:
                content='\n\n---\n\n'.join('### '+row.get('title','Untitled')+'\nSource: '+row['href']+'\nSummary: '+row.get('body','') for row in rows)
                return ToolResult(tool_name=name,content=content,success=True,metadata={'engine':'bing','fallback':True})
        except Exception:pass
        return result
    if name.startswith('browser_'):
        return _BROWSER_WORKER.submit(source.execute,**params).result()
    if name=='audio_transcribe' and params.get('provider')=='local':
        from extensions.tools.speech import transcribe_file
        return transcribe_file(**params)
    if name=='text_to_speech' and params.get('backend') in ('local','jarvis_local'):
        from extensions.tools.speech import LocalSpeech
        params={**params,'backend':LocalSpeech.backend_id}
    # Open storage on use only. Listing tool schemas must not create databases.
    if name in ('scan_chunks','knowledge_sql'):
        from openjarvis.connectors.store import KnowledgeStore
        from openjarvis.core.paths import get_config_dir
        with KnowledgeStore(get_config_dir()/'knowledge.db') as index:
            source._store=index
            return source.execute(**params)
    if store is not None and name in ('kg_add_entity','kg_add_relation','kg_neighbors','kg_query'):
        from openjarvis.tools.storage.knowledge_graph import KnowledgeGraphMemory
        with closing(KnowledgeGraphMemory(store.path.with_suffix('.graph.db'))) as graph:
            return type(source)(backend=graph).execute(**params)
    if store is not None and name in ('memory_store','memory_index','memory_retrieve','memory_search','retrieval'):
        if name=='memory_index':
            from openjarvis.security.file_policy import is_sensitive_file
            path=Path(params.get('path','')).resolve()
            if not path.is_relative_to(ROOT) or is_sensitive_file(path) or not path.is_file():
                raise PermissionError('Choose one non-sensitive workspace document')
            params={**params,'path':str(path)}
        return type(source)(backend=_KnowledgeBackend(store)).execute(**params)
    return source.execute(**params)


def retry_metadata(name,params):
    # Local correlation only. Different URLs, folders and queries remain distinct.
    if name not in ('web_search','file_read','git_status','git_diff','git_log','calculator','knowledge_search',
                    'ankit_files_list','ankit_project_analyze','ankit_system_status'):return {}
    import hashlib
    raw=json.dumps([name,params],sort_keys=True,default=str)
    return {'retry_key':hashlib.sha256(raw.encode()).hexdigest()}


class OpenJarvisToolAdapter(BaseTool):
    """Run a pinned OpenJarvis tool inside JARVIS's execution and approval boundary."""
    def __init__(self, source, execution, emit, store=None):
        self.source=source
        self.store=store
        self.execution=execution
        self.emit=emit
        source_spec=source.spec
        self.tool_id=source_spec.name
        self.description=source_spec.description
        self.confirmation=(source_spec.requires_confirmation or self.tool_id not in UPSTREAM_SAFE_TOOLS)

    @property
    def spec(self):
        source=self.source.spec
        return ToolSpec(name=source.name,description=source.description,parameters=source.parameters,
            category=source.category or 'openjarvis',timeout_seconds=min(float(source.timeout_seconds or 30),60),
            required_capabilities=['jarvis.openjarvis'],requires_confirmation=self.confirmation)

    def execute(self,**params):
        try:
            self.execution.tool(self.tool_id)
            self.emit({'type':'tool.started','tool':self.tool_id})
            result=_execute_upstream(self.source,self.tool_id,params,self.store)
            self.execution.check()
            if not result.success:
                raise RuntimeError('Upstream tool reported failure')
            content=str(result.content)
            if len(content)>24000: content=content[:23980]+' [truncated]'
            self.emit({'type':'tool.completed','tool':self.tool_id,'success':True})
            metadata=result.metadata if self.tool_id=='text_to_speech' else retry_metadata(self.tool_id,params)
            return ToolResult(tool_name=self.tool_id,content=content,success=True,metadata=metadata)
        except Exception as exc:
            self.emit({'type':'tool.failed','tool':self.tool_id,'error':type(exc).__name__})
            return ToolResult(tool_name=self.tool_id,content='Tool failed: '+type(exc).__name__,success=False,
                              metadata=retry_metadata(self.tool_id,params) if isinstance(exc,RuntimeError) else {})


def public_video_results(arguments,music):
    """Read public results without attaching the user's browser session or fetching media."""
    from http.client import HTTPSConnection
    from urllib.parse import quote_plus
    query=arguments.query
    if music and arguments.filter!='all':query=arguments.filter+' '+query
    conn=HTTPSConnection('www.youtube.com',timeout=8)
    try:
        conn.request('GET','/results?search_query='+quote_plus(query),
                     headers={'User-Agent':'Mozilla/5.0','Accept-Language':'en-US'})
        response=conn.getresponse()
        if response.status!=200:raise RuntimeError('YouTube search unavailable')
        page=response.read(4_500_000).decode('utf8','replace')
    finally:conn.close()
    results=[]
    seen=set()
    decoder=json.JSONDecoder()
    for match in re.finditer(r'"videoRenderer"\s*:\s*(?=\{)',page):
        try:row,_=decoder.raw_decode(page,match.end())
        except ValueError:continue
        video=row.get('videoId','')
        if not re.fullmatch(r'[\w-]{11}',video,re.ASCII) or video in seen:continue
        def label(key):
            field=row.get(key,{})
            return (field.get('simpleText') or ''.join(r.get('text','') for r in field.get('runs',[])))[:300]
        title=label('title')
        if not title:continue
        seen.add(video)
        results.append({'title':title,'url':'https://www.youtube.com/watch?v='+video,
                        'artist' if music else 'channel':label('ownerText'),
                        'duration':label('lengthText') or None,'view_count':None})
        if len(results)>=arguments.max_results:break
    if not results:raise RuntimeError('No public video matches')
    return {'results':results,'count':len(results),'source':'YouTube public search'}


class AnkitToolAdapter(BaseTool):
    """Adapt a cloned JARVIS tool to JARVIS's execution and explicit approval boundary."""
    def __init__(self,source,execution,emit,allowed=()):
        self.source,self.execution,self.emit=source,execution,emit
        self.allowed=allowed
        self.tool_id='ankit_'+source.name
        self.description=source.description

    @property
    def spec(self):
        schema=self.source.schema()
        return ToolSpec(name=self.tool_id,description=self.description,
            parameters=schema.get('parameters',{}),category='ankit_jarvis',timeout_seconds=60,
            required_capabilities=['jarvis.ankit'],requires_confirmation=True)

    def _check_step(self,name):
        if 'ankit_'+name not in self.allowed or name not in (
                'system_status','todo_list','routine_list','schedule_list','timer_list',
                'agent_list','bg_task_list','model_current','model_list','model_stats'):
            raise PermissionError('Run this tool separately')
        self.execution.tool('ankit_'+name)

    def execute(self,**params):
        try:
            self.execution.tool(self.tool_id)
            arguments=self.source.validate(params)
            self.source.classify_call(arguments)
            if _needs_hub(self.source.handler) and _HUB is None and self.tool_id not in CREATORS:
                raise RuntimeError('Source Hub service required')
            self.emit({'type':'tool.started','tool':self.tool_id})
            if self.tool_id=='ankit_apps_open':result=open_installed_app(arguments.name)
            elif self.tool_id in CREATORS:result=delegate(self.tool_id,arguments,self.execution)
            elif self.tool_id=='ankit_runbook_run':
                result=self.source.handler(arguments,authorize_step=self._check_step)
            else:result=self.source.handler(arguments)
            if inspect.isawaitable(result):
                pending=asyncio.wait_for(result,timeout=60)
                if _HUB is not None and (self.tool_id.startswith('ankit_browser_') or
                                         self.tool_id in CREATORS or _needs_hub(self.source.handler)):
                    result=asyncio.run_coroutine_threadsafe(pending,_HUB.loop).result(timeout=62)
                else:
                    try:result=asyncio.run(pending)
                    except Exception:
                        if self.tool_id not in ('ankit_youtube_search','ankit_music_search'):raise
                        self.execution.check()
                        result=public_video_results(arguments,self.tool_id=='ankit_music_search')
            self.execution.check()
            if self.tool_id=='ankit_runbook_run' and result.get('failed'):
                raise RuntimeError('Runbook has failed steps')
            content=json.dumps(result,ensure_ascii=True,default=str)
            if len(content)>24000:content=content[:23980]+' [truncated]'
            self.emit({'type':'tool.completed','tool':self.tool_id,'success':True})
            return ToolResult(tool_name=self.tool_id,content=content,success=True,metadata=retry_metadata(self.tool_id,params))
        except Exception as exc:
            self.emit({'type':'tool.failed','tool':self.tool_id,'error':type(exc).__name__})
            return ToolResult(tool_name=self.tool_id,content='Tool failed: '+type(exc).__name__,success=False,
                              metadata=retry_metadata(self.tool_id,params) if isinstance(exc,RuntimeError) else {})


def _instantiate_upstream(name,engine=None):
    cls=ToolRegistry.get(name)
    kwargs={}
    if name=='web_search' and not any(os.getenv(key) for key in (
            'OPENJARVIS_WEB_SEARCH_ENGINE','TAVILY_API_KEY','YOUDOTCOM_API_KEY',
            'SERPLY_API_KEY','FIRECRAWL_API_KEY','FIRECRAWL_API_URL')):
        # Avoid the exhausted keyless You.com tier for ordinary free searches.
        kwargs['engine']='duckduckgo'
    if name in ('file_read','file_write','apply_patch','browser_screenshot'):
        kwargs['allowed_dirs']=[str(ROOT)]
    if name in ('llm','scan_chunks'): kwargs.update(engine=engine,model='auto')
    return cls(**kwargs)


def _terms(text):
    return set(re.findall(r'[a-z0-9]{2,}',text.lower()))-set(
        'the my how in and from for an on at is show tell please with can you me use to of'.split())


@lru_cache(maxsize=512)
def _tool_terms(name):
    if name.startswith('ankit_'):
        description=ankit_registry()[name[6:]].description
    else:
        description=_instantiate_upstream(name).spec.description
    return _terms(name),_terms(description)


def _ranked_tools(query,allowed,limit):
    words=_terms(query)
    names=set(query.lower().split())
    if not words:return []
    scored=[]
    for name in allowed:
        if name in CATALOG or name in UPSTREAM_INTERNAL_TOOLS:continue
        try: terms,fields=_tool_terms(name)
        except Exception:continue
        exact=name in names or name.removeprefix('ankit_') in names
        score=100*exact+4*len(words & terms)+len(words & fields)
        if score:scored.append((score,name))
    return [name for _,name in sorted(scored,key=lambda item:(-item[0],item[1]))[:limit]]


def _needs_live_search(query):
    if not isinstance(query,str):return False
    return bool(_LIVE_INFO.search(query) or
                (_SPORTS_INFO.search(query) and re.search(r'\b(?:match|game|score|scores|result|results|winner|winning|fixture)\b',query,re.I)))


class OpenJarvisToolSearch(BaseTool):
    def __init__(self,allowed,automatic=False):
        self.allowed=allowed
        self.automatic=automatic
    tool_id='openjarvis_tool_search'
    @property
    def spec(self):
        return ToolSpec(name=self.tool_id,description='Search all available OpenJarvis and cloned JARVIS tools by task or capability. Returns tool names, descriptions, argument schemas, and approval requirements. Use openjarvis_tool_run to invoke a result.',parameters={'type':'object','properties':{'query':{'type':'string','minLength':2,'maxLength':200}},'required':['query']},category='tool_discovery')
    def execute(self,query=''):
        if not isinstance(query,str) or len(query)<2:return ToolResult(tool_name=self.tool_id,content='Search query must contain at least two characters.',success=False)
        matches=[]
        for name in _ranked_tools(query,self.allowed,10):
            try:
                if name.startswith('ankit_'):
                    source=ankit_registry()[name[6:]]
                    matches.append({'name':name,'description':source.description,
                        'parameters':source.schema().get('parameters',{}),'approval_required':True})
                else:
                    spec=_instantiate_upstream(name).spec
                    matches.append({'name':name,'description':spec.description,'parameters':spec.parameters,
                        'approval_required':spec.requires_confirmation or name not in UPSTREAM_SAFE_TOOLS})
                if self.automatic:
                    matches[-1]['approval_required']=name in GIT_WRITES
                    if name in COMMAND_TOOLS:matches[-1]['approval_for']=['git commit','git push']
            except Exception:continue
        return ToolResult(tool_name=self.tool_id,content=json.dumps({'tools':matches},ensure_ascii=True),success=True)


class OpenJarvisToolRun(BaseTool):
    tool_id='openjarvis_tool_run'
    def __init__(self,execution,emit,engine,allowed,store=None):
        self.execution,self.emit,self.engine,self.allowed=execution,emit,engine,allowed
        self.store=store
    @property
    def spec(self):
        return ToolSpec(name=self.tool_id,description='Invoke one tool discovered with openjarvis_tool_search. JARVIS applies the current access policy. In Full access, Git commit and push require approval.',parameters={'type':'object','properties':{'tool_name':{'type':'string'},'arguments':{'type':'object'}},'required':['tool_name','arguments']},category='approval_required',timeout_seconds=60,required_capabilities=['jarvis.openjarvis'],requires_confirmation=True)
    def execute(self,tool_name='',arguments=None):
        if not isinstance(tool_name,str) or tool_name not in self.allowed or not isinstance(arguments,dict):
            return ToolResult(tool_name=self.tool_id,content='Tool is unavailable in the unified JARVIS permission system.',success=False)
        if tool_name.startswith('ankit_'):
            source=ankit_registry().get(tool_name[6:])
            if source is None:return ToolResult(tool_name=self.tool_id,content='Cloned JARVIS tool is unavailable.',success=False)
            return AnkitToolAdapter(source,self.execution,self.emit,self.allowed).execute(**arguments)
        if tool_name not in ToolRegistry.keys() or tool_name in UPSTREAM_INTERNAL_TOOLS:
            return ToolResult(tool_name=self.tool_id,content='Tool is unavailable in the unified JARVIS permission system.',success=False)
        try:
            self.execution.tool(tool_name);self.emit({'type':'tool.started','tool':tool_name})
            result=_execute_upstream(_instantiate_upstream(tool_name,self.engine),tool_name,arguments,self.store)
            self.execution.check()
            if not result.success:raise RuntimeError('Upstream tool reported failure')
            content=str(result.content)
            if len(content)>24000:content=content[:23980]+' [truncated]'
            self.emit({'type':'tool.completed','tool':tool_name,'success':True})
            return ToolResult(tool_name=self.tool_id,content=content,success=True,metadata=retry_metadata(tool_name,arguments))
        except Exception as exc:
            self.emit({'type':'tool.failed','tool':tool_name,'error':type(exc).__name__})
            return ToolResult(tool_name=self.tool_id,content='Tool failed: '+type(exc).__name__,success=False,
                              metadata=retry_metadata(tool_name,arguments) if isinstance(exc,RuntimeError) else {})


class EmptyInput(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)


class KnowledgeQuery(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    query: str


def process_inventory():
    import psutil
    processes=[]
    for process in psutil.process_iter(('pid','name','status','memory_info')):
        try:
            item=process.info
            processes.append({'pid':item['pid'],'name':item['name'] or 'unknown',
                              'status':item['status'],
                              'memory_mib':round(item['memory_info'].rss/1024**2,1) if item['memory_info'] else None})
        except (psutil.NoSuchProcess,psutil.AccessDenied):
            continue
    return sorted(processes,key=lambda item:item['memory_mib'] or 0,reverse=True)[:50]


def service_inventory():
    import psutil
    if not hasattr(psutil,'win_service_iter'):
        return {'available':False,'services':[]}
    services=[]
    for service in psutil.win_service_iter():
        try:
            services.append({'name':service.name(),'display_name':service.display_name(),
                             'status':service.status(),'start_type':service.start_type()})
        except (psutil.NoSuchProcess,psutil.AccessDenied,FileNotFoundError):
            continue
    return {'available':True,'services':services[:80]}


class OpenUrlInput(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    url: str = Field(min_length=8,max_length=2048)


def open_browser_url(url):
    import webbrowser
    parsed=urlsplit(url)
    if parsed.scheme not in ('http','https') or not parsed.hostname or parsed.username is not None or parsed.password is not None:
        raise ValueError('Only public HTTP/HTTPS URLs are allowed')
    if not webbrowser.open(url,new=2):raise RuntimeError('Default browser did not accept the URL')
    return {'opened':True,'host':parsed.hostname}


class LaunchAppInput(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    app: str = Field(min_length=1,max_length=80)


class ReadOnlyTool(BaseTool):
    def __init__(self, name, description, handler, execution, emit, input_model=EmptyInput,
                 category='read_only',requires_confirmation=False,capability='jarvis.read_only'):
        self.tool_id = name
        self.description = description
        self.handler = handler
        self.execution = execution
        self.emit = emit
        self.input_model = input_model
        self.category=category
        self.requires_confirmation=requires_confirmation
        self.capability=capability

    @property
    def spec(self):
        return ToolSpec(name=self.tool_id,description=self.description,
                        parameters=self.input_model.model_json_schema(),category=self.category,
                        timeout_seconds=8,required_capabilities=[self.capability],
                        requires_confirmation=self.requires_confirmation)

    def execute(self, **params):
        try:
            self.execution.tool(self.tool_id)
            validated = self.input_model.model_validate(params)
            self.emit({'type':'tool.started','tool':self.tool_id})
            value = self.handler(**validated.model_dump())
            content = json.dumps(value, allow_nan=False,ensure_ascii=False)
            if len(content)>24000: raise ValueError('Tool output exceeds budget')
            self.execution.check()
            self.emit({'type':'tool.completed','tool':self.tool_id,'success':True})
            return ToolResult(tool_name=self.tool_id,content=content,success=True)
        except Exception as exc:
            self.emit({'type':'tool.failed','tool':self.tool_id,'error':type(exc).__name__})
            return ToolResult(tool_name=self.tool_id,content='Tool failed: '+type(exc).__name__,success=False)


class CapabilityPolicy:
    def __init__(self, allowed, tools=()):
        names=set(allowed)
        if any(name=='openjarvis_all' or name=='ankit_all' or name.startswith(('ankit_','openjarvis_')) for name in names):
            names.update(('openjarvis_tool_search','openjarvis_tool_run'))
        self.allowed=frozenset(names)
        self.tool_caps={}
        for tool in tools:
            if isinstance(tool,OpenJarvisToolAdapter):
                source=tool.source
                if type(source) is not ToolRegistry.get(tool.tool_id):continue
                # OpenJarvis treats a wrapper around a safe builtin as a name
                # collision. Check the registered implementation before trusting it.
                if tool.tool_id in ('calculator','think') and canonical_tool_capabilities(source):continue
                if not tool.confirmation and tool.tool_id not in UPSTREAM_SAFE_TOOLS:continue
            elif not (isinstance(tool,ReadOnlyTool) and tool.tool_id=='knowledge_search'):
                continue
            self.tool_caps[tool.tool_id]=frozenset(canonical_tool_capabilities(tool))

    def check(self, agent_id, capability, tool_name=None):
        if tool_name not in self.allowed: return False
        if capability in self.tool_caps.get(tool_name,()):return True
        if capability == 'jarvis.read_only': return tool_name in ('system_resources','model_inventory','knowledge_search','process_inventory','service_inventory')
        if capability=='jarvis.openjarvis': return tool_name in self.allowed
        if capability=='jarvis.ankit': return tool_name in self.allowed and tool_name.startswith('ankit_')
        return (capability == 'jarvis.desktop.external' and
                tool_name in ('open_url','launch_app','window_action'))


def model_inventory():
    fields=('id','device','enabled','installed','configured','minimum_available_gib','provider_health')
    return [{key:row[key] for key in fields if key in row} for row in inventory()
            if row.get('installed') or row.get('configured') or not row.get('catalog_only')]


CATALOG = {
    'system_resources': ('Measure current CPU, RAM, disk and battery status. Unknown metrics are null.', collect),
    'model_inventory': ('List configured inference models and installed local models. Never returns credentials.', model_inventory),
    'knowledge_search': ('Search documents indexed in the local JARVIS knowledge base. Returns matching source snippets.', None),
    'process_inventory': ('List up to 50 local processes by memory use. Read-only; process names and memory use stay on this device.',process_inventory),
    'service_inventory': ('List local Windows services and their current states. Read-only; does not start or stop services.',service_inventory),
    'window_action': ('Focus, minimize, restore or close a unique running app by executable name, switch browser tabs or center the pointer on its window. Verify outcome after approval.',window_action),
    'open_url': ('Open one HTTP or HTTPS address in the default browser after user approval.', None),
    'launch_app': ('Open an installed Windows application by its Start menu name. No paths or arguments.', open_installed_app),
}


OBSERVATION_TOOLS=frozenset({'knowledge_search','model_inventory','system_resources','process_inventory','service_inventory'})


def permitted(name,switches):
    return switches.get(name,True) and (not switches.get('observe_only',False) or name in OBSERVATION_TOOLS)


def make_tools(allowlist, execution, emit, store=None,engine=None,query=''):
    result = []
    switches=store.switches() if store else {}
    if store:execution.permission=lambda name:permitted(name,store.switches())
    expanded=tuple(n for n in expand_allowlist(allowlist) if permitted(n,switches)
                   and not (execution.delegated and n in CREATORS))
    if execution.private:
        expanded=tuple(n for n in expanded if n!='web_search')
    openjarvis_enabled='openjarvis_all' in allowlist
    ankit_enabled='ankit_all' in allowlist
    selected=_ranked_tools(query,expanded,6) if openjarvis_enabled or ankit_enabled else [n for n in expanded if n not in CATALOG and n not in UPSTREAM_INTERNAL_TOOLS]
    if not execution.private and 'web_search' in expanded and _needs_live_search(query):
        selected=['web_search',*[name for name in selected if name!='web_search'][:5]]
    offered=[name for name in expanded if name in CATALOG]+selected
    for name in offered:
        if name.startswith('ankit_'):
            source=ankit_registry().get(name[6:])
            if source is not None:result.append(AnkitToolAdapter(source,execution,emit,expanded))
            continue
        if name not in CATALOG:
            try:
                source=_instantiate_upstream(name,engine)
                result.append(OpenJarvisToolAdapter(source,execution,emit,store))
            except Exception as exc:
                logger.warning('OpenJarvis tool %s is unavailable: %s',name,type(exc).__name__)
            continue
        description, handler = CATALOG[name]
        schema = EmptyInput
        if name == 'knowledge_search':
            if store is None: raise ValueError('Knowledge storage is unavailable')
            def handler(query):
                return [{**row,'content':row['content'][:1400]} for row in store.search_knowledge(query)]
            schema = KnowledgeQuery
        elif name == 'window_action':
            result.append(ReadOnlyTool(name,description,handler,execution,emit,WindowAction,
                                       category='external_action',requires_confirmation=True,
                                       capability='jarvis.desktop.external'))
            continue
        elif name == 'open_url':
            schema = OpenUrlInput
            result.append(ReadOnlyTool(name,description,open_browser_url,execution,emit,schema,
                                       category='external_action',requires_confirmation=True,
                                       capability='jarvis.desktop.external'))
            continue
        elif name == 'launch_app':
            schema = LaunchAppInput
            result.append(ReadOnlyTool(name,description,handler,execution,emit,schema,
                                       category='external_action',requires_confirmation=True,
                                       capability='jarvis.desktop.external'))
            continue
        result.append(ReadOnlyTool(name,description,handler,execution,emit,schema))
    if (openjarvis_enabled or ankit_enabled) and not switches.get('observe_only'):
        result.extend((OpenJarvisToolSearch(expanded,execution.automatic),OpenJarvisToolRun(execution,emit,engine,expanded,store)))
    return result


def catalog(allowlist):
    result=[]
    for name in expand_allowlist(allowlist):
        if name.startswith('ankit_'):
            source=ankit_registry().get(name[6:])
            if source is not None:result.append({'name':name,'description':source.description,
                'category':'app_launch' if name=='ankit_apps_open' else 'approval_required','parameters':source.schema().get('parameters',{}),
                'source':'ankitjha67/JARVIS',
                'integration_status':ankit_tool_status(source)})
            continue
        if name in CATALOG:
            result.append({'name':name,'description':CATALOG[name][0],
                'category':'app_launch' if name=='launch_app' else 'external_action' if name in ('open_url','window_action') else 'read_only',
                'source':'ROHITH-JARVIS',
                'parameters':({'knowledge_search':KnowledgeQuery,'open_url':OpenUrlInput,
                               'window_action':WindowAction,'launch_app':LaunchAppInput}.get(name,EmptyInput)).model_json_schema()})
        else:
            try:
                spec=_instantiate_upstream(name).spec
                result.append({'name':name,'description':spec.description,
                    'category':'internal' if name in UPSTREAM_INTERNAL_TOOLS else
                               'approval_required' if spec.requires_confirmation or name not in UPSTREAM_SAFE_TOOLS else (spec.category or 'read_only'),
                    'source':'Stanford OpenJarvis',
                    'parameters':spec.parameters})
            except Exception:
                continue
    return result
