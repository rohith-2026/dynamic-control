import { contextForChat } from '../services/context'
import { create } from 'zustand'
import { api, APIError } from '../services/api'
import type { CoreState, Health, Message, Model, ModelRun, OperationEvent, Profile, Resources, Task, Tool } from '../services/types'

export type Page = 'command'|'history'|'models'|'tasks'|'knowledge'|'vision'|'diagnostics'|'security'|'settings'
type Preferences = {profile:'auto'|Profile; reducedMotion:boolean; privateMode:boolean; compact:boolean; freefallCloud:boolean
  popup:'orb'|'full'|'off';confirmCapture:boolean;cloudFallback:boolean;websiteFolder:string}
const defaults:Preferences={profile:'auto',reducedMotion:matchMedia('(prefers-reduced-motion: reduce)').matches,privateMode:true,compact:false,
  popup:'orb',confirmCapture:false,cloudFallback:false,freefallCloud:true,websiteFolder:''}
function preferences():Preferences {
  try { const p=JSON.parse(localStorage.getItem('jarvis.preferences')||'{}'); return {...defaults,
    profile:['auto','critical','low','balanced','high'].includes(p.profile)?p.profile:'auto',
    popup:['orb','full','off'].includes(p.popup)?p.popup:'orb',
    websiteFolder:typeof p.websiteFolder==='string'?p.websiteFolder:'',
    confirmCapture:p.confirmCapture===true,cloudFallback:p.cloudFallback===true,freefallCloud:p.freefallCloud!==false,
    reducedMotion:typeof p.reducedMotion==='boolean'?p.reducedMotion:defaults.reducedMotion,
    privateMode:p.localDefaultVersion!==1||p.privateMode!==false,compact:p.compact===true} } catch { return defaults }
}
type TaskOverview={
  tasks:Task[]
  counts:Record<'total'|'active'|'pending'|'approval'|'completed'|'failed'|'cancelled',number>
  approvals:{approval_id:string;task_id:string;prompt:string}[]
}
export type ResourceSample={at:number;cpu:number;memory:number}
function rememberResource(history:ResourceSample[],resources:Resources){
  if(history.at(-1)?.at===resources.sampled_at)return history
  return [...history,{at:resources.sampled_at,cpu:resources.cpu.utilization_percent,memory:resources.ram.utilization_percent}].slice(-48)
}
type State = TaskOverview & {
  shareContext:boolean; cameraLive:boolean; screenLive:boolean
  previews:Record<string,string>
  resourceHistory:ResourceSample[]
  page:Page; connection:'connecting'|'online'|'offline'|'locked'; health:Health|null; resources:Resources|null
  models:Model[]; runs:ModelRun[]; tools:Tool[]; agents:string[]; specialists:string[]; cloudAgents:string[]; events:OperationEvent[]; messages:Message[]
  sessionId:string|null; selectedModel:string; selectedAgent:string; sending:boolean; error:string|null; preferences:Preferences
  setPage:(page:Page)=>void; setPreference:(p:Partial<Preferences>)=>void; setModel:(model:string)=>void; setAgent:(agent:string)=>void
  refresh:()=>Promise<void>; refreshTasks:()=>Promise<void>; refreshResources:()=>Promise<void>
  send:(prompt:string,target?:string,spoken?:boolean)=>Promise<Task|undefined>; selectSession:(session:string)=>Promise<void>; newSession:()=>void
  cancel:(id:string)=>Promise<void>; emergency:(stop:boolean)=>Promise<void>; receive:(event:OperationEvent)=>void
}
export const useApp=create<State>((set,get)=>({
  shareContext:false,cameraLive:false,screenLive:false,
  counts:{total:0,active:0,pending:0,approval:0,completed:0,failed:0,cancelled:0},approvals:[],
  previews:{},resourceHistory:[],
  page:'command',connection:'connecting',health:null,resources:null,models:[],runs:[],tasks:[],tools:[],agents:[],specialists:[],cloudAgents:[],events:[],messages:[],
  sessionId:null,selectedModel:preferences().privateMode?'auto':localStorage.getItem('jarvis.provider')||'auto',selectedAgent:localStorage.getItem('jarvis.agent')||'auto',sending:false,error:null,preferences:preferences(),
  setPage:page=>set({page}),setModel:selectedModel=>{
    localStorage.setItem('jarvis.provider',get().models.some(m=>m.id===selectedModel&&m.device==='cloud')?selectedModel:'auto')
    set({selectedModel})
  },setAgent:selectedAgent=>{localStorage.setItem('jarvis.agent',selectedAgent);set({selectedAgent})},
  setPreference:p=>{const value={...get().preferences,...p};localStorage.setItem('jarvis.preferences',JSON.stringify({...value,localDefaultVersion:1}));if(value.privateMode&&get().models.some(m=>m.id===get().selectedModel&&m.device==='cloud'))get().setModel('auto');if(value.privateMode&&get().cloudAgents.includes(get().selectedAgent)){localStorage.setItem('jarvis.agent','native_react');set({preferences:value,selectedAgent:'native_react'})}else set({preferences:value})},
  refresh:async()=>{
    try {
      const [health,resources,models,overview,tools,agentList]=await Promise.all([api<Health>('health'),api<Resources>('resources'),api<{models:Model[];recent_runs:ModelRun[]}>('models'),api<TaskOverview>('tasks/overview'),api<Tool[]>('tools'),api<{agents:string[];direct_provider_agents:string[];agent_sources:Record<string,string[]>}>('agents')])
      const selectedAgent=agentList.agents.includes(get().selectedAgent)&&!(get().preferences.privateMode&&agentList.direct_provider_agents.includes(get().selectedAgent))?get().selectedAgent:'auto'
      if(get().selectedModel!=='auto'&&!models.models.some(m=>m.id===get().selectedModel&&m.enabled&&m.configured!==false&&m.installed!==false))get().setModel('auto')
      set(state=>({health,resources,resourceHistory:rememberResource(state.resourceHistory,resources),models:models.models,runs:models.recent_runs,...overview,tools,agents:agentList.agents,specialists:agentList.agent_sources['JARVIS specialist profiles']??[],cloudAgents:agentList.direct_provider_agents,selectedAgent,connection:'online',error:null}))
      const session=get().sessionId
      if(session) await get().refreshTasks()
    } catch(e) { set({connection:e instanceof APIError&&e.status===401?'locked':'offline',error:e instanceof Error?e.message:'Connection failed'}) }
  },
  refreshTasks:async()=>{
    try {
      set(await api<TaskOverview>('tasks/overview'))
      const session=get().sessionId
      if(session){const messages=await api<Message[]>('sessions/'+session+'/messages');if(get().sessionId===session)set({messages})}
    } catch(e) {set({error:e instanceof Error?e.message:'Task refresh failed'})}
  },
  refreshResources:async()=>{try{const [resources,health]=await Promise.all([api<Resources>('resources'),api<Health>('health')]);set(state=>({resources,health,resourceHistory:rememberResource(state.resourceHistory,resources),connection:'online'}))}catch(e){set({connection:e instanceof APIError&&e.status===401?'locked':'offline'})}},
  send:async(prompt,target,spoken=false)=>{
    if(!prompt.trim()||get().sending)return
    set({sending:true,error:null})
    try {
      const activate=/^(?:(?:(?:hey|hi|okay|ok)[, ]+)?jarvis[,.! ]+)?(?:(?:can|could|would|will) you )?(?:please )?(?:activate|enable|start|turn on) free[ -]?fall\b/i.test(prompt.trim())
      const freefall=activate||get().health?.freefall
      const observations=get().shareContext?contextForChat():undefined
      const online=freefall&&get().preferences.freefallCloud&&!observations
      const task=await api<Task>('tasks',{prompt,spoken,window_ref:target||undefined,observations,
        project_dir:/\b(project|repository|repo|react app|web ?site|web ?page|web ?app(lication)?|landing page|html (file|page))\b/i.test(prompt)?get().preferences.websiteFolder.trim()||undefined:undefined,
        session_id:activate?null:get().sessionId,private:freefall?!online:get().preferences.privateMode,
        selected_model:online?'nvidia/nvidia/nemotron-3-ultra-550b-a55b':freefall||get().selectedModel==='auto'?null:get().selectedModel,agent:get().selectedAgent})
      set(state=>({sessionId:task.session_id,tasks:[task,...state.tasks.filter(t=>t.id!==task.id)],page:'command'}))
      return task
    }catch(e){set({error:e instanceof Error?e.message:'Unable to submit task'})}finally{set({sending:false})}
  },
  selectSession:async sessionId=>{set({sessionId,page:'command'});const messages=await api<Message[]>('sessions/'+sessionId+'/messages');if(get().sessionId===sessionId)set({messages})},
  newSession:()=>set({sessionId:null,messages:[],page:'command',error:null}),
  cancel:async id=>{try{await api('tasks/'+id+'/cancel',{});await get().refreshTasks()}catch(e){set({error:String(e)})}},
  emergency:async stop=>{try{await api(stop?'emergency-stop':'resume',{});await get().refresh()}catch(e){set({error:String(e)})}},
  receive:event=>set(state=>({events:[event,...state.events.filter(e=>e.id!==event.id)].slice(0,60)})),
}))

export function coreState(state:Pick<State,'connection'|'tasks'|'events'|'health'>):CoreState {
  if(state.connection!=='online')return 'offline'
  if(state.health?.emergency_stop)return 'error'
  const active=state.tasks.find(t=>['pending','planning','running'].includes(t.state))
  if(!active)return state.tasks[0]?.state==='failed'?'error':'idle'
  const event=state.events.find(e=>e.task_id===active.id)
  if(event?.type==='tool.started')return 'executing'
  if(active.state==='planning'||active.state==='pending')return 'planning'
  return 'processing'
}
export function effectiveProfile():Profile {
  const s=useApp.getState(), order:Profile[]=['critical','low','balanced','high']
  const measured=s.resources?.profile??'low'
  return s.preferences.profile==='auto'?measured:order[Math.min(order.indexOf(measured),order.indexOf(s.preferences.profile))]
}

export function connect():()=>void {
  let stopped=false, source:EventSource|null=null, timer:ReturnType<typeof setTimeout>|undefined, taskTimer:ReturnType<typeof setTimeout>|undefined
  const refreshTasks=()=>{if(taskTimer)clearTimeout(taskTimer);taskTimer=setTimeout(()=>void useApp.getState().refreshTasks(),150)}
  const poll=async()=>{
    if(stopped)return
    await useApp.getState().refreshResources()
    if(useApp.getState().connection==='locked'){source?.close();return}
    timer=setTimeout(poll,document.hidden?30000:effectiveProfile()==='critical'?15000:8000)
  }
  const start=async()=>{
    const ticket=new URLSearchParams(location.hash.slice(1)).get('ticket')
    if(ticket){history.replaceState(null,'',location.pathname);try{await api('ui-session',{ticket})}catch(e){useApp.setState({connection:'locked',error:String(e)});return}}
    await useApp.getState().refresh()
    if(stopped||useApp.getState().connection==='locked')return
    source=new EventSource('/api/events?recent=true')
    let opened=false
    source.addEventListener('connected',()=>{
      if(opened)void useApp.getState().refresh()
      opened=true
    })
    source.addEventListener('answer.preview',e=>useApp.setState({previews:JSON.parse((e as MessageEvent).data)}))
    source.addEventListener('desktop.state',e=>{
      const control=JSON.parse((e as MessageEvent).data) as Pick<Health,'freefall'|'emergency_stop'>
      useApp.setState(({health})=>({health:health?{...health,...control}:null}))
    })
    const types=['desktop.progress','desktop.verified','desktop.unverified','context.observed','memory.saved','knowledge.retrieved','knowledge.failed','task.pending','task.planning','task.running','task.completed','task.failed','task.cancelled','task.cancellation_requested','model.started','model.completed','model.failed','tool.started','tool.completed','tool.failed','tool.approval_required','tool.approval_resolved']
    for(const type of [...types,'desktop.dispatched'])source.addEventListener(type,e=>{
      const row=JSON.parse((e as MessageEvent).data);useApp.getState().receive({...row,payload:JSON.parse(row.payload)})
      if(type.startsWith('task.')||type.startsWith('tool.approval_'))refreshTasks()
    })
    source.onerror=()=>{if(!stopped)useApp.setState({connection:'offline'})}
    timer=setTimeout(poll,8000)
  }
  void start()
  return()=>{stopped=true;source?.close();clearTimeout(timer);clearTimeout(taskTimer)}
}
