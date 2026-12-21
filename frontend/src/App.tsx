import { DesktopControls } from './DesktopControls'
import { Vision } from './Vision'
import { useEffect, useRef, useState } from 'react'
import { Activity, AudioLines, BrainCircuit, HardDrive, Keyboard, MemoryStick, Zap, ArrowUpRight, ArrowUp, BookOpen, Box, Check, ChevronRight, Circle, Cpu, Expand, Eye, History, Layers3, LockKeyhole, MessageSquare, Mic, Minimize2, Plus, Power, Radio, RefreshCw, Search, Settings2, ShieldCheck, Square, Terminal, Trash2, Upload, Volume2, X } from 'lucide-react'
import { connect, coreState, effectiveProfile, useApp, type Page, type ResourceSample } from './stores/app'
import { api } from './services/api'
import type { KnowledgeDocument, OperationEvent, Task } from './services/types'
import './styles.css'
import './workspace.css'
import { Globe, Monitor, Image as ImageIcon, Sparkles, Network, Database, SlidersHorizontal } from 'lucide-react'

import { VoiceDial } from './hologram/VoiceDial'
import './visor.css'
import { useVoice } from './useVoice'
import { desktop, orbTone, wantsWindow } from './desktop'
const number=(n:number|null|undefined,d=1)=>n==null?'N/A':n.toFixed(d)
const time=(epoch:number)=>new Date(epoch*1000).toLocaleTimeString([], {hour:'2-digit',minute:'2-digit',second:'2-digit'})
const active=(t:Task)=>['pending','planning','running'].includes(t.state)
const navigation:{page:Page;title:string;icon:typeof Activity}[]=[
  {page:'command',title:'Command center',icon:Layers3},{page:'history',title:'Conversation history',icon:History},
  {page:'tasks',title:'Operations',icon:Activity},{page:'models',title:'Model registry',icon:Box},
  {page:'knowledge',title:'Local knowledge',icon:BookOpen},
  {page:'vision',title:'Vision',icon:Eye},
  {page:'diagnostics',title:'System diagnostics',icon:Cpu},{page:'security',title:'Security & permissions',icon:ShieldCheck},
  {page:'settings',title:'Settings',icon:Settings2},
]
const stateLabels={offline:'Disconnected',idle:'Standing by',planning:'Planning',processing:'Thinking',executing:'Running tool',error:'Attention required'}

function Gauge({label,value,color='cyan'}:{label:string;value:number|undefined;color?:string}){
  return <div className={'gauge '+color}><svg viewBox="0 0 80 80" aria-hidden="true"><circle className="gauge-track" cx="40" cy="40" r="33"/><circle cx="40" cy="40" r="33" strokeDasharray={`${Math.min(value??0,100)*2.073} 207.3`} transform="rotate(-90 40 40)"/></svg><div><strong>{number(value,0)}<small>{value==null?'':'%'}</small></strong><span>{label}</span></div></div>
}
function Stat({label,value,unit}:{label:string;value:string;unit?:string}){return <div className="stat"><span>{label}</span><strong>{value}<small>{unit}</small></strong></div>}

function Meter({label,value,icon:Icon}:{label:string;value?:number;icon:typeof Cpu}){
  return <div className="meter">
    <div><Icon size={15}/>{label}<strong>{value==null?'N/A':number(value,0)+'%'}</strong></div>
    <div className="scale"><i style={{width:(value??0)+'%'}}/></div>
  </div>
}

function TrendTrace({values,color,label,compact=false}:{values:number[];color:string;label:string;compact?:boolean}){
  const points=values.slice(-48).map((value,index)=>`${values.length<2?0:index/(Math.min(values.length,48)-1)*100},${40-Math.max(0,Math.min(100,value))*0.36}`).join(' ')
  return <svg className={'trend-trace'+(compact?' compact':'')} viewBox="0 0 100 40" preserveAspectRatio="none" role="img" aria-label={label}>
    <path className="trend-gridline" d="M0 4H100M0 20H100M0 36H100"/>
    {values.length>1&&<polyline points={points} fill="none" stroke={color} strokeWidth="1.5" vectorEffect="non-scaling-stroke"/>}
  </svg>
}

function TrendChart({title,color,value,field,history}:{title:string;color:string;value:number|undefined;field:'cpu'|'memory';history:ResourceSample[]}){
  return <section className="resource-trend">
    <header><span>{title}</span><strong>{number(value,0)}%</strong></header>
    <TrendTrace values={history.map(sample=>sample[field])} color={color} label={`${title} utilization over the last ${history.length} samples`}/>
    <footer><span>{history.length<2?'Collecting samples':'RECENT MEASUREMENTS'}</span><span>{history.length?time(history[history.length-1].at):'WAITING'}</span></footer>
  </section>
}

function ResourceRail(){
  const r=useApp(s=>s.resources),health=useApp(s=>s.health)
  const history=useApp(s=>s.resourceHistory)
  useApp(s=>s.preferences.profile)
  return <aside className="rail resource-rail">
    <section>
      <div className="section-label"><Activity size={16}/> SYSTEM TELEMETRY</div>
      <Meter label="CPU load" icon={Cpu} value={r?.cpu.utilization_percent}/>
      <TrendTrace values={history.map(sample=>sample.cpu)} color="#55e8ff" label="Live CPU trend" compact/>
      <Meter label="Memory" icon={MemoryStick} value={r?.ram.utilization_percent}/>
      <TrendTrace values={history.map(sample=>sample.memory)} color="#f4c66b" label="Live memory trend" compact/>
      <Meter label="Storage" icon={HardDrive} value={r?.disk.total_gib?100*(1-r.disk.free_gib/r.disk.total_gib):undefined}/>
    </section>
    <section>
      <div className="section-label"><Terminal size={16}/> RUNTIME</div>
      <Stat label="Profile" value={effectiveProfile()}/>
      <Stat label="Worker" value={health?health.worker_alive?'Available':'Unavailable':'N/A'}/>
      <Stat label="Free RAM" value={number(r?.ram.available_gib)} unit=" GiB"/>
    </section>
  </aside>
}

function Notifications(){
  const [on,setOn]=useState(()=>localStorage.getItem('jarvis.alerts')!=='off')
  const alerts=useApp(s=>s.resources?.alerts),failure=useApp(s=>s.tasks[0]?.state==='failed')
  return <div className="advisories"><label><input type="checkbox" checked={on} onChange={e=>{setOn(e.target.checked);localStorage.setItem('jarvis.alerts',e.target.checked?'on':'off')}}/> Health alerts</label>
    {on&&<div role="status">{alerts?.map(a=><p key={a}>{a}</p>)}{failure&&<p>Last task failed. Check Tasks for the cause before retrying.</p>}</div>}</div>
}
function IntelligenceRail(){
  const freefall=useApp(s=>!!s.health?.freefall)
  const cloud=useApp(s=>s.preferences.freefallCloud)
  const events=useApp(s=>s.events),counts=useApp(s=>s.counts),runs=useApp(s=>s.runs)
  const selected=useApp(s=>s.selectedModel),send=useApp(s=>s.send)
  const disabled=useApp(s=>s.connection!=='online'||s.sending||s.health?.emergency_stop)
  const latest=events.find(e=>e.type==='model.completed')?.payload
  const model=events.find(e=>e.type==='model.started'||e.type==='model.completed')?.payload.model??runs[0]?.model
  return <aside className="rail intelligence-rail">
    <section>
      <div className="section-label"><BrainCircuit size={16}/> INTELLIGENCE</div>
      <button className="model-name" onClick={()=>useApp.getState().setPage('models')}>
        <Box size={19}/><span>{selected==='auto'?'Adaptive routing':selected}</span><ChevronRight size={15}/>
      </button>
      {model&&<Stat label="Last model" value={model}/>}
      <Stat label="Last response" value={number(latest?.elapsed??runs[0]?.elapsed)} unit=" s"/>
      <Stat label="Output tokens" value={number(latest?.output_tokens??runs[0]?.tokens,0)}/>
      <button className="task-brief" onClick={()=>useApp.getState().setPage('tasks')}><span>Active <b>{counts.active}</b></span><span>Pending <b>{counts.pending}</b></span><span>Approval <b>{counts.approval}</b></span></button>
    </section>
    <section>
      <Notifications/>
      <div className="section-label"><Zap size={16}/> QUICK ACTIONS</div>
      <label className="freefall-model"><input type="checkbox" checked={cloud} disabled={freefall||disabled}
        onChange={e=>useApp.getState().setPreference({freefallCloud:e.target.checked})}/>
        Freefall · {cloud?'NVIDIA 550B cloud':'Local only'}</label>
      <button className="suggestion freefall-toggle" disabled={disabled} aria-pressed={freefall}
        onClick={()=>void send(freefall?'Stop Freefall':'Activate Freefall')}>
        <i/>{freefall?'Stop Freefall':'Activate Freefall'}<ArrowUpRight size={15}/>
      </button>
      <button className="suggestion" disabled={disabled} onClick={()=>void send('Show my current CPU and RAM usage.')}><Cpu size={16}/>Check system<ArrowUpRight size={15}/></button>
      <button className="suggestion" disabled={disabled} onClick={()=>void send('List my configured and installed models.')}><Layers3 size={16}/>List models<ArrowUpRight size={15}/></button>
    </section>
  </aside>
}

function activityLabel({type,payload:p}:OperationEvent){
  const tool=p.tool?.replaceAll('_',' ')||'tool'
  switch(type){
    case 'desktop.progress':return p.reason
    case 'desktop.verified':return 'Verified · '+p.reason
    case 'desktop.unverified':return 'Could not verify · '+p.reason
    case 'desktop.dispatched':return 'Sent · '+p.reason
    case 'tool.approval_required':return 'Waiting for permission'
    case 'tool.approval_resolved':return p.decision?'Permission granted':'Permission declined'
    case 'tool.started':return 'Using '+tool
    case 'tool.completed':return 'Finished '+tool
    case 'tool.failed':return 'Failed · '+tool
    case 'model.started':return 'Thinking with '+p.model
    case 'model.failed':return 'Model unavailable · '+p.model
    case 'model.completed':return 'Response from '+p.model
    case 'task.planning':return 'Planning'
    case 'task.completed':return 'Task complete'
    case 'task.cancelled':return 'Stopped'
    case 'task.failed':return 'Task failed'
  }
}

function ActivityTrace({task,live=false}:{task:Task;live?:boolean}){
  const events=useApp(s=>s.events)
  const rows=events.filter(e=>e.task_id===task.id&&activityLabel(e)).slice(0,live?5:20).reverse()
  if(!rows.length)return null
  const list=<ol className="activity-trace">{rows.map(e=><li key={e.id}>
    <time>{time(e.created_at)}</time><span>{activityLabel(e)}</span>
  </li>)}</ol>
  return live?list:<details className="task-trace"><summary>Recent activity</summary>{list}</details>
}

type Voice=ReturnType<typeof useVoice>
function CommandCenter({voice,draft,setDraft}:{voice:Voice;draft:string;setDraft:React.Dispatch<React.SetStateAction<string>>}){
  const messages=useApp(s=>s.messages),session=useApp(s=>s.sessionId),tasks=useApp(s=>s.tasks)
  const send=useApp(s=>s.send),sending=useApp(s=>s.sending),state=useApp(coreState)
  const connected=useApp(s=>s.connection==='online'),emergency=useApp(s=>s.health?.emergency_stop)
  const end=useRef<HTMLDivElement>(null)
  const current=tasks.filter(t=>t.session_id===session),pending=current.filter(active)
  const previews=useApp(s=>s.previews),events=useApp(s=>s.events)
  const recent=events.find(e=>e.task_id===pending[0]?.id&&['model.started','tool.started','knowledge.retrieved','desktop.progress'].includes(e.type))
  const activity=recent?.type==='desktop.progress'?recent.payload.reason:recent?.payload.tool?.replaceAll('_',' ')||recent?.payload.model||(recent?'Local knowledge':'')
  const chatting=!!(messages.length||current.length||voice.reading)
  const tone=orbTone(voice.phase,state,emergency)
  const popup=useApp(s=>s.preferences.popup)
  const busy=['Listening','Transcribing','Waiting','Speaking','Analyzing'].includes(voice.phase),listening=voice.phase==='Listening'
  const status=emergency?'Emergency stop':busy&&voice.phase!=='Waiting'?voice.phase:stateLabels[state]
  useEffect(()=>{end.current?.scrollIntoView({block:'nearest'})},[messages.length,pending.length,previews,voice.reading])
  const submit=async()=>{
    const text=draft.trim()
    if(!text||!connected||emergency||sending||busy)return
    if(voice.localReply(text)){setDraft('');return}
    if(wantsWindow(text)){setDraft('');await voice.analyze(false);return}
    voice.clearReading()
    if(await send(text,await desktop()?.target_id()))setDraft(v=>v.trim()===text?'':v)
  }
  const modes=[{name:'Talk',icon:AudioLines,tip:'Send speech and read the reply aloud'},
    {name:'Dictate',icon:Keyboard,tip:'Review your words before sending'},
    {name:'Hands-free',icon:Radio,tip:'Keep listening after each spoken reply until stopped'},
    {name:'Wake word',icon:Mic,tip:'Say Hey Jarvis and your request together or wait for Listening'}] as const
  const action=listening?'Finish recording':busy?'Stop voice':voice.mode==='Dictate'?'Start dictation':voice.mode==='Talk'?'Tap to talk':voice.mode==='Wake word'?'Enable Hey Jarvis':'Start hands-free conversation'
  const freefall=useApp(s=>!!s.health?.freefall)
  return <div ref={voice.meter} className={'command-layout '+(chatting?'chatting':'')} data-freefall={freefall} data-tone={tone} data-phase={voice.phase} data-state={state}>
    <Visor/>
    <ResourceRail/>
    <section className="conversation">
      <VoiceDial onTalk={voice.startConversation}/>
      <div className="voice-state" role="status"><span/>{status}<span/></div>
      {pending.length>0&&activity&&<div className="live-route"><Activity size={13}/>{recent?.type==='model.started'?'Thinking with ':recent?.type==='tool.started'?'Using ':''}{activity}</div>}
      {chatting&&<div className="messages" aria-live="polite">
        {messages.map((m,i)=><article key={i} className={'message '+m.role}><header>{m.role==='user'?'YOU':'JARVIS'}{m.role==='assistant'&&<button className="icon-button" title="Speak locally" aria-label="Speak response aloud" disabled={busy} onClick={()=>voice.speak(m.content)}><Volume2 size={15}/></button>}</header><p>{m.content}</p></article>)}
        {pending.map(t=><article className="message pending" key={t.id}><header>YOU<span>{t.state.toUpperCase()}</span></header><p>{t.description}</p><ActivityTrace task={t} live/>{previews[t.id]&&<div className="live-reply"><header>JARVIS</header><p>{previews[t.id]}</p></div>}<button className="text-button" onClick={()=>void useApp.getState().cancel(t.id)}><Square size={10}/> Cancel task</button></article>)}
        {current.filter(t=>t.state==='failed'||t.state==='cancelled').slice(0,2).map(t=><p className="task-error" key={t.id}>{t.state}: {t.error}</p>)}
        {voice.reading&&<article className="message assistant"><header>{voice.reading.source}<button className="icon-button" aria-label={voice.reading.source.includes('camera')||voice.reading.source==='Task overview'?'Dismiss local reply':'Dismiss window analysis'} onClick={voice.clearReading}><X size={15}/></button></header><p>{voice.reading.answer}</p></article>}
        <div ref={end}/>
      </div>}
      <form className="composer" onSubmit={e=>{e.preventDefault();void submit()}}>
        <button type="button" className="icon-button new-session" onClick={()=>{voice.stop();voice.clearReading();setDraft('');useApp.getState().newSession()}} aria-label="New conversation" title="New conversation"><Plus size={20}/></button>
        <button type="button" className="icon-button" title="Choose an image or drop it here" aria-label="Analyze an image" disabled={!connected||emergency} onClick={()=>document.getElementById('vision-file')?.click()}><ImageIcon size={19}/></button>
        <textarea id="command-input" aria-label="Message JARVIS" value={draft} onChange={e=>setDraft(e.target.value)} maxLength={8000} placeholder={listening?'Listening…':'Ask JARVIS or drop an image…'} rows={1} disabled={!connected||emergency} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.nativeEvent.isComposing){e.preventDefault();void submit()}}}/>
        {draft.trim()&&!busy&&<button className="send-button" type="submit" disabled={!connected||sending||emergency} aria-label="Send message"><ArrowUp size={20}/></button>}
        {voice.phase==='Speaking'&&<button type="button" className="icon-button" title="Interrupt and talk" aria-label="Interrupt and talk" onClick={()=>void voice.listen(false)}><Mic size={19}/></button>}
        {listening&&<button type="button" className="icon-button" title="Stop voice and discard recording" aria-label="Stop voice" onClick={voice.stop}><X size={19}/></button>}
        <button type="button" className="talk-button" title={action} aria-label={action} disabled={!busy&&(!connected||sending||emergency||!!pending.length)} onClick={()=>listening?voice.finish():busy?voice.stop():void voice.listen()}>{listening?<Check size={22}/>:busy?<Square size={17}/>:<Mic size={22}/>}</button>
      </form>
      <div className="modes" role="group" aria-label="Voice mode">{modes.map(({name,icon:Icon,tip})=><button key={name} aria-pressed={voice.mode===name} title={tip} onClick={()=>{voice.stop();voice.setMode(name)}}><Icon size={16}/>{name}</button>)}
        <label className="voice-list" title="Choose a microphone"><Mic size={17}/><select aria-label="Microphone" value={voice.device} disabled={busy} onChange={e=>voice.setDevice(e.target.value)}><option value="">System microphone</option>{voice.inputs.map((d,i)=><option key={d.deviceId} value={d.deviceId}>{d.label||'Microphone '+(i+1)}</option>)}</select></label>
        <label className="voice-list" title="Choose a local voice"><Volume2 size={17}/><select aria-label="Playback voice" value={voice.voiceName} onChange={e=>voice.pickVoice(e.target.value)}><option value="">System voice</option><option value="kokoro">Kokoro · Heart (local)</option>{voice.voices.map(v=><option key={v.voiceURI} value={v.voiceURI}>{v.name}</option>)}</select></label>
      </div>
      {voice.partial&&<small className="wake-hint" aria-live="polite">{voice.partial}</small>}
      {voice.mode==='Wake word'&&<small className="wake-hint">{voice.phase==='Ready'?'Tap the mic to enable voice. Allow microphone access if prompted.':freefall?'Freefall is active. Say “Stop Freefall” to close it or “Stop listening” to mute.':listening?'Speak now. After 3.5 quiet seconds I’ll wait for “Hey Jarvis” again.':'Say “Activate Freefall” or “Hey Jarvis” followed by a command.'}</small>}
    </section>
    <IntelligenceRail/>
  </div>
}

function Models(){
  const models=useApp(s=>s.models),selected=useApp(s=>s.selectedModel),resources=useApp(s=>s.resources)
  const privateMode=useApp(s=>s.preferences.privateMode)
  const installed=models.filter(m=>m.engine==='ollama'&&m.installed).length,catalog=models.filter(m=>m.engine==='ollama'&&m.catalog_entry).length
  const eligible=models.filter(m=>m.device!=='cloud'&&m.role!=='embedding'&&m.installed&&m.enabled&&(!m.minimum_available_gib||(resources?.ram.available_gib??0)>=m.minimum_available_gib)).length
  const [filter,setFilter]=useState('Active'),[query,setQuery]=useState(''),[limit,setLimit]=useState(40)
  const visible=models.filter(m=>(filter==='Catalogue'?m.catalog_entry:filter==='Cloud'?m.device==='cloud':filter==='Local'?m.device!=='cloud'&&!m.catalog_only:!m.catalog_only)
    &&m.id.toLowerCase().includes(query.trim().toLowerCase()))
  const providers=[['openrouter','OpenRouter',Network],['gemini','Gemini',Sparkles],['nvidia','NVIDIA',Cpu]] as const
  const select=useApp(s=>s.setModel)
  return <><PageHeading metric={eligible} label="Eligible local models" kicker="INTELLIGENCE" title="One router. The right model." detail={privateMode?'Private inference is on. Only local models can run.':'Choose a preferred provider or let JARVIS route requests by task. Local models cover outages.'}/>
    <div className="provider-grid">
      <button aria-pressed={selected==='auto'} onClick={()=>select('auto')}><SlidersHorizontal/><strong>Automatic</strong><small>{privateMode?'Local only':'Cloud first'}</small><span>{eligible} local profiles eligible</span></button>
      {providers.map(([engine,label,Icon])=>{
        const m=models.find(m=>m.engine===engine&&m.id===selected)??models.find(m=>m.engine===engine)
        const ready=m?.enabled&&m.configured
        return <button key={engine} data-engine={engine} disabled={!ready||privateMode} aria-pressed={selected===m?.id}
          onClick={()=>m&&select(m.id)}><Icon/><strong>{label}</strong>
          <small title={m?.model??''}>{m?.model??'No model'}</small>
          <span className={ready&&!privateMode?'available':''}>{privateMode?'Private mode':!m?.configured?'Not configured':!ready?'Disabled':engine==='openrouter'?'Free · Complex tasks only':'Configured'}</span>
        </button>
      })}
    </div>
    <div className="model-toolbar"><label><input type="checkbox" checked={privateMode} onChange={e=>useApp.getState().setPreference({privateMode:e.target.checked})}/>Private inference</label><label>Model <select aria-label="Inference selection" value={selected} onChange={e=>useApp.getState().setModel(e.target.value)}><option value="auto">Automatic · {privateMode?'local only':'cloud first'}</option>{Array.from(new Map(models.map(m=>[m.id,m])).values()).filter(m=>!m.catalog_only&&m.role!=='embedding').map(m=><option key={m.id} value={m.id} disabled={!m.enabled||m.installed===false||m.configured===false||(privateMode&&m.device==='cloud')}>{m.id}{privateMode&&m.device==='cloud'?' · private mode':''}</option>)}</select></label><button className="secondary-button" onClick={()=>void useApp.getState().refresh()}><RefreshCw size={14}/> Refresh</button></div>
    <div className="listing-head"><div className="segmented">{['Active','Cloud','Local','Catalogue'].map(f=><button key={f} aria-pressed={filter===f} onClick={()=>{setFilter(f);setLimit(40)}}>{f==='Active'?'Profiles':f}</button>)}</div>
      <input type="search" aria-label="Search models" placeholder="Search models" value={query} onChange={e=>{setQuery(e.target.value);setLimit(40)}}/>
    </div>
    <div className="table-scroll"><table><thead><tr><th>MODEL / ENGINE</th><th>DEVICE</th><th>AVAILABILITY</th><th>RAM FLOOR</th><th>CONTEXT</th></tr></thead><tbody>{visible.slice(0,limit).map((m,i)=>{const low=m.minimum_available_gib!=null&&resources!=null&&resources.ram.available_gib<m.minimum_available_gib;return <tr key={m.id+m.device+i}><td><strong>{m.model??'Not configured'}</strong><small>{m.engine}{m.quantization?' / '+m.quantization:''}</small></td><td>{m.device}</td><td><span className={'pill '+(low?'warning':'')}>{m.catalog_only?'Catalogue only':m.configured===false?'No credentials':m.installed===false?'Not installed':low?'Insufficient RAM':!m.enabled?'Disabled':m.configured?'Configured':m.installed?'Installed':'Not verified'}</span></td><td>{number(m.minimum_available_gib,1)}{m.minimum_available_gib!=null?' GB':''}</td><td>{m.context_capacity??'N/A'}</td></tr>})}</tbody></table></div>
    {!visible.length&&<div className="empty-page">No matching models.</div>}
    {visible.length>limit&&<button className="secondary-button" onClick={()=>setLimit(limit+40)}>Show more · {limit} of {visible.length}</button>}
    <p className="muted-note">{installed} Ollama models installed · {catalog} catalogue entries. Catalogue RAM values are estimates. Downloads are manual.</p></>
}
function PageHeading({kicker,title,detail,metric,label}:{kicker:string;title:string;detail:string;metric?:string|number;label?:string}){
  const page=useApp(s=>s.page)
  const Icon=navigation.find(item=>item.page===page)?.icon??Layers3
  return <header className="page-heading">
    <div className="page-glyph"><Icon size={26} strokeWidth={1.6}/></div>
    <div className="page-intro"><span className="eyebrow">{kicker}</span><h1>{title}</h1><p>{detail}</p></div>
    <svg className="signal-art" viewBox="0 0 380 160" preserveAspectRatio="none" aria-hidden="true">
      {Array.from({length:25},(_,i)=><path key={i} opacity={0.72-i*.022}
        d={`M-10 ${97+i*2} C80 ${130-i*5} 95 ${-60+i*10} 170 ${60+i*2} S310 ${145-i*6} 410 ${16+i*4}`}/>)}
    </svg>
    <div className="page-metric"><strong>{metric}</strong><span>{label}</span></div>
  </header>
}
function Knowledge(){
  const [documents,setDocuments]=useState<KnowledgeDocument[]>([]),[query,setQuery]=useState(''),[results,setResults]=useState<{document_id:number;title:string;content:string}[]>([]),[status,setStatus]=useState(''),[busy,setBusy]=useState(false)
  const refresh=async()=>{const result=await api<{documents:KnowledgeDocument[]}>('knowledge/documents');setDocuments(result.documents)}
  useEffect(()=>{void refresh().catch(e=>setStatus(String(e)))},[])
  const upload=async(event:React.ChangeEvent<HTMLInputElement>)=>{const files=Array.from(event.target.files??[]);setBusy(true);setStatus('');try{for(const file of files){if(file.size>1000000)throw new Error(file.name+' exceeds the 1 MB per-file limit');const suffix=file.name.toLowerCase().split('.').pop();if(!['txt','md','csv','json','html','htm','pdf','docx'].includes(suffix??''))throw new Error(file.name+' has an unsupported format');const binary=['pdf','docx'].includes(suffix??'');const content=binary?undefined:await file.text();const file_base64=binary?btoa(String.fromCharCode(...new Uint8Array(await file.arrayBuffer()))):undefined;const result=await api<{semantic_indexed?:boolean}>('knowledge/documents',{name:file.name,...(binary?{file_base64}:{content})});await refresh();setStatus(file.name+' indexed locally'+(result.semantic_indexed?' with semantic search.':' with keyword search.'))}}catch(e){setStatus(e instanceof Error?e.message:'Indexing failed')}finally{setBusy(false);event.target.value=''}}
  const search=async(event:React.FormEvent)=>{event.preventDefault();setBusy(true);try{const found=await api<{results:{document_id:number;title:string;content:string}[]}>('knowledge/search',{query});setResults(found.results);setStatus(found.results.length+' matching passage(s).')}catch(e){setStatus(e instanceof Error?e.message:'Search failed')}finally{setBusy(false)}}
  return <><PageHeading metric={documents.length} label="Indexed documents" kicker="LOCAL RETRIEVAL" title="Knowledge library" detail="Search and index on this device. When private inference is off, matching passages can go to cloud providers."/>
    <div className="split-cards"><div className="panel upload-area"><Database size={25}/><h2>Import documents</h2><p>Text, Markdown, CSV, JSON, HTML, PDF and DOCX</p><div className="model-toolbar"><label className="secondary-button"><Upload size={14}/> Index documents<input type="file" accept=".txt,.md,.csv,.json,.html,.htm,.pdf,.docx,text/plain,text/markdown,text/csv,application/json,text/html,application/pdf" multiple hidden onChange={e=>void upload(e)}/></label><span className="muted-note">1 MB per file · 20 MB indexed text</span></div></div><form className="panel library-search" onSubmit={e=>void search(e)}><Search size={25}/><h2>Find a passage</h2><label><input aria-label="Search local knowledge" value={query} onChange={e=>setQuery(e.target.value)} maxLength={500} placeholder="Search indexed documents"/></label><button className="secondary-button" disabled={busy||query.trim().length<2}><Search size={14}/> Search</button></form></div>{status&&<p className="muted-note" role="status">{status}</p>}{results.length>0&&<div className="task-list">{results.map((r,i)=><article className="task-row" key={r.document_id+'-'+i}><BookOpen size={18}/><div className="task-description"><strong>{r.title}</strong><p>{r.content}</p></div></article>)}</div>}<div className="section-label">INDEXED DOCUMENTS · {documents.length}</div>{!documents.length?<div className="empty-page">No local documents indexed yet.</div>:<div className="task-list">{documents.map(doc=><article className="task-row" key={doc.id}><BookOpen size={18}/><div className="task-description"><strong>{doc.name}</strong><small>{(doc.byte_count/1024).toFixed(1)} KB · {new Date(doc.created_at*1000).toLocaleString()}</small></div><button className="icon-button" aria-label={'Remove '+doc.name} onClick={()=>void api('knowledge/documents/'+doc.id,undefined,'DELETE').then(refresh).catch(e=>setStatus(String(e)))}><Trash2 size={16}/></button></article>)}</div>}</>
}

function Visor(){
  return <svg className="visor" viewBox="0 0 1440 820" preserveAspectRatio="none" aria-hidden="true">
    <defs>
      <linearGradient id="visor-light"><stop stopColor="#008dcb"/><stop offset=".5" stopColor="#72faff"/><stop offset="1" stopColor="#008dcb"/></linearGradient>
      <g id="visor-side">
        <path d="M0 34L62 34 84 54H298L341 14H468 M5 99Q-3 395 25 682L78 754 303 765 354 801H501"/>
        <path d="M5 46H56L80 65H274 M16 130Q13 383 36 658L82 724H168" opacity=".45"/>
        <path d="M31 183Q19 410 54 617" strokeDasharray="1.5 7" strokeWidth="10"/>
        <path d="M36 198L35 265 M52 571L59 620 M102 55H188" strokeWidth="3"/>
        <path d="M340 53Q260 280 331 551 M353 60Q269 280 342 548" opacity=".36"/>
        <path d="M354 76Q271 280 344 533" strokeWidth="6" strokeDasharray="1 10" opacity=".54"/>
        <path d="M210 55H239 M55 626L58 644" stroke="#ffad54" strokeWidth="3"/>
      </g>
    </defs>
    <g stroke="url(#visor-light)" fill="none"><use href="#visor-side"/><use href="#visor-side" transform="translate(1440 0) scale(-1 1)"/>
      <path d="M412 0Q720 81 1028 0 M431 0Q720 68 1009 0 M367 820Q720 783 1073 820"/>
      <path d="M480 0Q720 59 960 0 M405 820Q720 795 1035 820" strokeDasharray="2 6" strokeWidth="9"/>
      <path d="M686 39L700 53H740L754 39 M720 37V64 M720 797V818" strokeWidth="2"/>
    </g>
  </svg>
}

type Spending={usage?:number;usage_daily?:number;usage_monthly?:number}
function dollars(value?:number){
  return value===undefined?'Unavailable':value>0&&value<.01?'Under $0.01':'$'+value.toFixed(2)
}
function TaskUsage(){
  const tasks=useApp(s=>s.tasks),privateMode=useApp(s=>s.preferences.privateMode)
  const [usage,setUsage]=useState<Spending|null>(),[revision,setRevision]=useState(0)
  useEffect(()=>{
    let ignore=false
    setUsage(undefined)
    if(!privateMode)void api<{openrouter:Spending|null}>('usage')
      .then(data=>{if(!ignore)setUsage(data.openrouter)}).catch(()=>{if(!ignore)setUsage(null)})
    return ()=>{ignore=true}
  },[privateMode,revision])
  const durations=tasks.filter(t=>t.state==='completed'&&t.completed_at!==null).slice(0,20).map(t=>t.completed_at!-t.created_at)
  const latest=durations[0]
  const trend=durations.slice().reverse()
  const peak=Math.max(...trend,0.01)
  durations.sort((a,b)=>a-b)
  const n=durations.length,mid=Math.floor(n/2)
  const median=n%2?durations[mid]:(durations[mid-1]+durations[mid])/2
  return <section className="task-usage">
    <div><div className="section-label"><Activity size={15}/> TASK TIME</div>
      <p>{n?<>Last <strong>{latest.toFixed(2)} s</strong> · Median <strong>{median.toFixed(2)} s</strong></>:'No completed tasks'}</p>
      {n>1&&<div className="time-trend" aria-label="Recent task durations">{trend.map((d,i)=><i key={i} title={d.toFixed(2)+' seconds'} style={{height:Math.max(6,100*d/peak)+'%'}}/>)}</div>}
      <small>Based on {n} recent completions, including queue time.</small>
    </div>
    <div><div className="section-label">OPENROUTER KEY · USD
      {!privateMode&&<button className="icon-button" aria-label="Refresh spending" onClick={()=>setRevision(v=>v+1)}><RefreshCw size={14}/></button>}</div>
      <p>{privateMode?'Private mode · Billing lookup off':usage===undefined?'Checking usage…':<>Today <strong>{dollars(usage?.usage_daily)}</strong> · Month <strong>{dollars(usage?.usage_monthly)}</strong> · All time <strong>{dollars(usage?.usage)}</strong></>}</p>
      <small>UTC periods across all uses of this key. Gemini and NVIDIA billing unavailable.</small>
    </div>
  </section>
}

function TaskProgress({task}:{task:Task}){
  const [busy,setBusy]=useState(false),[error,setError]=useState('')
  if(!task.step_count)return <ActivityTrace task={task} live={active(task)}/>
  const done=task.steps_done??0
  const interrupted=['failed','cancelled'].includes(task.state)&&done<task.step_count
  async function resume(){
    setBusy(true)
    setError('')
    try{
      await api('tasks/'+task.id+'/resume',{})
      await useApp.getState().refreshTasks()
    }catch(e){setError(e instanceof Error?e.message:'Resume failed')}
    finally{setBusy(false)}
  }
  return <><ActivityTrace task={task} live={active(task)}/><div className="step-progress">
    <progress aria-label="Verified steps" value={done} max={task.step_count}/>
    <span>{done} of {task.step_count} steps verified</span>
    {interrupted&&(task.uncertain_step?<span>Check the last action before retrying.</span>:
      <button disabled={busy} className="secondary-button" onClick={()=>void resume()}><RefreshCw size={14}/>Resume from step {done+1}</button>)}
    {error&&<span role="alert">{error}</span>}
  </div></>
}

function Tasks(){
  const tasks=useApp(s=>s.tasks),counts=useApp(s=>s.counts),approvals=useApp(s=>s.approvals)
  const waiting=new Set(approvals.map(a=>a.task_id))
  const labels={total:'Total',active:'Active',pending:'Pending',approval:'Needs approval',completed:'Completed',failed:'Failed',cancelled:'Cancelled'}
  const [filter,setFilter]=useState<keyof typeof labels>('total')
  const group=(task:Task)=>waiting.has(task.id)?'approval':['planning','running'].includes(task.state)?'active':task.state
  const rows=tasks.filter(t=>filter==='total'||group(t)===filter)
  return <><PageHeading metric={counts.active} label="Active tasks" kicker="OPERATIONS" title="Task overview" detail="Counts cover all tasks. The list shows the latest 100 and all unfinished tasks."/>
    <TaskUsage/>
    <div className="task-counts" role="group" aria-label="Filter task list">
      {(Object.keys(labels) as (keyof typeof labels)[]).map(key=><button type="button" key={key} data-group={key} aria-pressed={filter===key} onClick={()=>setFilter(key)}>
        <span>{labels[key]}</span><strong>{counts[key]}</strong>
      </button>)}
    </div>
    {!rows.length?<div className="empty-page">No matching tasks in the current list.</div>:<div className="task-list">{rows.map(t=><article className="task-row" key={t.id}><div className={'task-status '+t.state}>{t.state==='completed'?<Check size={17}/>:active(t)?<Activity size={17}/>:<Circle size={17}/>}</div><div className="task-description"><strong>{t.description}</strong><small>{time(t.created_at)} · {t.id.slice(0,8)} · {Math.max(0,(t.completed_at??Date.now()/1000)-t.created_at).toFixed(1)} s</small>{t.error&&<p>{t.error}</p>}<TaskProgress task={t}/></div><span className="pill">{waiting.has(t.id)?'Needs approval':t.state}</span>{active(t)?<button className="secondary-button" onClick={()=>void useApp.getState().cancel(t.id)}>Cancel</button>:<button className="icon-button" aria-label="Open task conversation" onClick={()=>void useApp.getState().selectSession(t.session_id)}><ChevronRight size={18}/></button>}</article>)}</div>}</>}
function Conversations(){
  const tasks=useApp(s=>s.tasks),[query,setQuery]=useState('')
  const matches=tasks.filter(t=>t.description.toLowerCase().includes(query.trim().toLowerCase()))
  const sessions=Array.from(new Map([...matches].reverse().map(t=>[t.session_id,t])).values())
    .sort((a,b)=>b.created_at-a.created_at)
  const day=(task:Task)=>new Date(task.created_at*1000).toLocaleDateString([],{month:'long',day:'numeric',year:'numeric'})
  return <><PageHeading metric={sessions.length} label="Conversations" kicker="HISTORY" title="Conversations" detail="Reopen a local session to continue where you left off."/>
    <div className="listing-head"><span>{sessions.length} conversations</span><input type="search" placeholder="Search recent tasks" aria-label="Search conversations" value={query} onChange={e=>setQuery(e.target.value)}/></div>
    <div className="history-list">{sessions.length?sessions.map((t,i)=><div key={t.session_id}>
      {(!i||day(sessions[i-1])!==day(t))&&<h2>{day(t)}</h2>}
      <button onClick={()=>void useApp.getState().selectSession(t.session_id)}><MessageSquare size={19}/><span><strong>{t.description}</strong>
        <small>{time(t.created_at)} · {t.state}</small></span><ArrowUpRight size={18}/></button></div>):<p className="empty-page">{query?'No matching conversations.':'Your conversations will appear here.'}</p>}</div></>
}
function Diagnostics(){const r=useApp(s=>s.resources),history=useApp(s=>s.resourceHistory);return <><PageHeading metric={r?number(r.ram.available_gib)+' GB':'—'} label="Available memory" kicker="SYSTEM OBSERVATORY" title="System diagnostics" detail={r?'Last measured '+new Date(r.sampled_at*1000).toLocaleString():'Waiting for the backend.'}/><ModelReadiness/><div className="resource-trends"><TrendChart title="CPU utilization" color="#55e8ff" value={r?.cpu.utilization_percent} field="cpu" history={history}/><TrendChart title="Memory utilization" color="#f4c66b" value={r?.ram.utilization_percent} field="memory" history={history}/></div><div className="diagnostic-grid"><section><h2><Cpu/>Processor</h2><p>{r?.cpu.name??'N/A'}</p><Gauge label="CPU LOAD" value={r?.cpu.utilization_percent}/><Stat label="Physical / logical cores" value={r?`${r.cpu.physical_cores} / ${r.cpu.logical_cores}`:'N/A'}/><Stat label="Frequency" value={number(r?.cpu.frequency_mhz,0)} unit=" MHz"/><Stat label="Temperature" value={number(r?.cpu.temperature_c)} unit=" °C"/></section><section><h2><MemoryStick/>Memory</h2><p>Available system capacity</p><Gauge label="MEMORY" color="gold" value={r?.ram.utilization_percent}/><Stat label="Total / available" value={r?`${number(r.ram.total_gib)} / ${number(r.ram.available_gib)}`:'N/A'} unit=" GB"/><Stat label="JARVIS process tree" value={number(r?.ram.jarvis_tree_mib)} unit=" MB"/><Stat label="Resource profile" value={r?.profile??'N/A'}/></section><section><h2><HardDrive/>Device</h2><p>Storage, power and hardware sensors</p><Gauge label="DISK USED" value={r?.disk.total_gib?100*(1-r.disk.free_gib/r.disk.total_gib):undefined}/><Stat label="Disk free / total" value={r?`${number(r.disk.free_gib,0)} / ${number(r.disk.total_gib,0)}`:'N/A'} unit=" GB"/><Stat label="Battery" value={number(r?.battery?.percent,0)} unit={r?.battery?.charging?'% · charging':'%'}/><Stat label="System uptime" value={r?number(r.uptime_seconds/3600,1):'N/A'} unit=" hours"/><Stat label="GPU utilization" value={number(r?.gpu.utilization_percent)} unit="%"/><Stat label="GPU temperature" value={number(r?.gpu.temperature_c)} unit=" °C"/></section>
<section><h2><Activity/>System activity</h2><p>{r?.gpu.name} · {r?.network?.link_up?"Network link up":"No network link detected"}</p><Stat label="GPU dedicated in use" value={number(r?.gpu.dedicated_memory_gib)} unit=" GiB"/><Stat label="Ollama memory" value={number(r?.ollama_rss_mib)} unit=" MiB"/><Stat label="Processes" value={number(r?.process_count,0)}/><Stat label="Receive / send" value={number(r?.network?.received_kib_s)+' / '+number(r?.network?.sent_kib_s)} unit=" KiB/s"/><Stat label="Disk health" value={r?.windows?.storage?.join(', ')||'Checking'}/><Stat label="Hardware classes" value={number(r?.windows?.hardware?.length,0)}/></section></div></>}
function PrivacyBadge(){
  const camera=useApp(s=>s.cameraLive),screen=useApp(s=>s.screenLive),share=useApp(s=>s.shareContext)
  if(!camera&&!screen&&!share)return null
  return <button className="pill privacy-live" onClick={()=>useApp.getState().setPage('vision')}>{[camera&&'CAM',screen&&'SCREEN',share&&'CONTEXT'].filter(Boolean).join(' · ')}</button>
}
function Switch({name,enabled}:{name:string;enabled:boolean}){
  const [saving,setSaving]=useState(false)
  async function toggle(){
    setSaving(true)
    try{await api('permissions/'+encodeURIComponent(name),{allow:!enabled});await useApp.getState().refresh()}
    catch(e){useApp.setState({error:e instanceof Error?e.message:'Update failed'})}
    finally{setSaving(false)}
  }
  return <label><input type="checkbox" aria-label={name} disabled={saving} checked={enabled} onChange={()=>void toggle()}/>{name==='observe_only'?' Observation only · restrict agent tools to local measurements and knowledge':enabled?' Enabled':' Disabled'}</label>
}
function ModelReadiness(){
  const [state,setState]=useState<{speech:string;vision:string}>()
  useEffect(()=>{
    const abort=new AbortController()
    const update=()=>api<{preload?:typeof state}>('desktop',undefined,'GET',abort.signal)
      .then(r=>setState(r.preload)).catch(()=>{if(!abort.signal.aborted)setState(undefined)})
    void update()
    const timer=setInterval(update,5000)
    return ()=>{abort.abort();clearInterval(timer)}
  },[])
  return <section className="panel readiness">
    <h2><Zap/>Local models</h2>
    <span><AudioLines size={17}/>Speech <b>{state?.speech??'—'}</b></span>
    <span><Eye size={17}/>Vision <b>{state?.vision??'—'}</b></span>
  </section>
}

function CredentialAccess(){
  const [error,setError]=useState('')
  async function launch(){
    try{
      if(await desktop()?.rotate_keys?.()){setError('');return}
    }catch{ /* A closed desktop bridge cannot launch the protected window. */ }
    setError('Open Security in the JARVIS desktop app to manage keys.')
  }
  return <section className="panel credentials">
    <div><h2><LockKeyhole/>Provider keys</h2><p>Verify and replace OpenRouter, Gemini and NVIDIA keys in a separate Windows dialog.</p>
      {error&&<p role="alert">{error}</p>}</div>
    <button className="secondary-button" onClick={()=>void launch()}>Manage keys <ArrowUpRight size={16}/></button>
  </section>
}

function Security(){
  const tools=useApp(s=>s.tools),stopped=useApp(s=>s.health?.emergency_stop),network=useApp(s=>s.resources?.network?.link_up)
  const [search,setSearch]=useState(''),[group,setGroup]=useState('All'),[limit,setLimit]=useState(30)
  const permission=(tool:typeof tools[number])=>tool.category==='internal'?'Internal only':tool.available===false?'Blocked':
    tool.approval_policy==='auto'?'Automatic':tool.approval_policy==='ask'?'Approval required':
    tool.approval_policy==='git'?'Ask on commit or push':tool.category==='app_launch'?'Direct launch':
    ['open_url','web_search','window_action'].includes(tool.name)?'Desktop policy':
    ['approval_required','external_action'].includes(tool.category)?'Approval required':'Read only'
  const category=(tool:typeof tools[number])=>tool.approval_policy?permission(tool):tool.category
  const visible=tools.filter(t=>(group==='All'||(group==='Enabled'?t.enabled:group==='Disabled'?!t.enabled:category(t)===group))
    &&[t.name.replaceAll('_',' '),t.name,t.description,t.source].join(' ').toLowerCase().includes(search.trim().toLowerCase()))
  return <><PageHeading metric={tools.filter(t=>t.enabled).length} label="Enabled tools" kicker="SECURITY" title="Access & permissions" detail="Control what JARVIS can open, run and change on this PC."/>
    <DesktopControls/>
    <CredentialAccess/>
    <section className="panel network-controls">
      <h2><Globe/>Internet access <span className={'pill '+(network?'':'warning')}>{network==null?'Checking':network?'Network link up':'No link'}</span></h2>
      {['web_search','open_url'].map(name=>{
        const tool=tools.find(t=>t.name===name)
        return tool&&<div key={name}><span>{name==='web_search'?'Web search':'Open websites'}</span><Switch name={name} enabled={!!tool.enabled}/></div>
      })}
    </section>
    <div className="listing-head"><h2><ShieldCheck/>Tool permissions <small>{visible.length} of {tools.length}</small></h2>
      <select aria-label="Tool category" value={group} onChange={e=>{setGroup(e.target.value);setLimit(30)}}>
        {['All','Enabled','Disabled',...new Set(tools.map(category))].map(f=><option key={f} value={f}>{f.replaceAll('_',' ')}</option>)}
      </select>
      <input type="search" aria-label="Filter tools" value={search} placeholder="Find a tool or source" onChange={e=>{setSearch(e.target.value);setLimit(30)}}/>
    </div>
    <div className="task-list permissions-list">{visible.slice(0,limit).map(tool=><article className="task-row" key={tool.name}>
      <div className="task-description"><strong>{tool.name.replaceAll('_',' ')}</strong><p>{tool.description}</p>
        {tool.source&&<small>{tool.source}{tool.integration_status?' · '+tool.integration_status:''}</small>}</div>
      <span className="pill">{permission(tool)}</span>
      {tool.category!=='internal'&&<Switch name={tool.name} enabled={tool.enabled!==false}/>}
    </article>)}</div>
    {!visible.length&&<p>No tools match these filters.</p>}
    {visible.length>limit&&<button className="secondary-button" onClick={()=>setLimit(limit+30)}>Show more tools</button>}
    <div className="safety-copy"><h2>Stop desktop activity</h2><p>Double-tap Esc or stop all tasks here. Resume when you’re ready.</p><button className={'secondary-button '+(!stopped?'danger':'')} onClick={()=>void useApp.getState().emergency(!stopped)}>{stopped?<Power size={16}/>:<Square size={14}/>} {stopped?'Resume task execution':'Emergency stop all tasks'}</button></div></>
}

function ApprovalQueue(){
  const pending=useApp(s=>s.approvals)
  if(!pending.length)return null
  const decide=async(event:typeof pending[number],allow:boolean)=>{try{await api(`tasks/${event.task_id}/approvals/${event.approval_id}`,{allow});await useApp.getState().refreshTasks()}catch(e){useApp.setState({error:e instanceof Error?e.message:'Approval failed'})}}
  return <div className="approval-queue" role="alert"><strong>JARVIS is waiting for your approval</strong>{pending.map(event=><article key={event.approval_id}><p>{event.prompt}</p><button className="secondary-button" onClick={()=>void decide(event,false)}>Deny</button><button className="secondary-button" onClick={()=>void decide(event,true)}>Approve</button></article>)}</div>
}
function MemoryPanel(){
  type Entry={id:number;content:string;private:number}
  const [entries,setEntries]=useState<Entry[]>([])
  const report=(e:unknown)=>useApp.setState({error:e instanceof Error?e.message:'Memory unavailable'})
  useEffect(()=>{void api<Entry[]>('preferences').then(setEntries).catch(report)},[])
  async function forget(id:number){
    try{await api('preferences/'+id,undefined,'DELETE');setEntries(items=>items.filter(row=>row.id!==id))}
    catch(e){report(e)}
  }
  return <section className="memory-panel">
    <h2>Saved preferences and decisions</h2>
    <p>Short statements such as “I prefer concise answers” and “We decided to use Python” are remembered after a successful response. Private entries stay local. Other entries can accompany cloud requests.</p>
    {!entries.length&&<p>No saved preferences yet.</p>}
    {entries.map(row=><article key={row.id}><span>{row.content}<small>{row.private?'Local only':'Available to cloud models'}</small></span><button className="secondary-button" onClick={()=>void forget(row.id)}>Forget</button></article>)}
  </section>
}

function DesktopSettings(){
  const p=useApp(s=>s.preferences),save=useApp(s=>s.setPreference)
  return <>
    <label className="website-folder"><span><strong>Website or project source folder</strong>
      <small>Try “Analyze my project” or “Fix my project and run tests”. Builds use separate copies. Freefall asks before sending excerpts to NVIDIA.</small></span>
      <input type="text" aria-label="Website source folder" placeholder="C:\Projects\MySite" maxLength={512}
        value={p.websiteFolder} onChange={e=>save({websiteFolder:e.target.value})}/></label>
    <label><span><strong>Desktop companion</strong><small>Show the orb across Windows apps or open JARVIS once for each new window.</small></span>
      <select aria-label="Desktop companion" value={p.popup} onChange={e=>save({popup:e.target.value as typeof p.popup})}>
        <option value="orb">Floating orb</option><option value="full">Open JARVIS</option><option value="off">Off</option>
      </select></label>
    <label><span><strong>Confirm window capture</strong><small>Ask before taking one snapshot when you say “analyze this”.</small></span>
      <input type="checkbox" checked={p.confirmCapture} onChange={e=>save({confirmCapture:e.target.checked})}/></label>
    <label><span><strong>Offer NVIDIA vision</strong><small>Ask before sending a snapshot if local vision falls back to text. Disabled in private mode.</small></span>
      <input type="checkbox" disabled={p.privateMode} checked={p.cloudFallback&&!p.privateMode} onChange={e=>save({cloudFallback:e.target.checked})}/></label>
  </>
}

function Settings(){const p=useApp(s=>s.preferences);return <><PageHeading metric={p.profile} label="Resource profile" kicker="PERSONAL PREFERENCES" title="Settings" detail="Presentation settings are saved on this device. Hardware limits always take priority."/><div className="split-cards settings-panels"><div className="settings-list"><h2><Monitor/>Desktop & capture</h2><DesktopSettings/></div><div className="settings-list"><h2><SlidersHorizontal/>Display & inference</h2><label><span><strong>Rendering profile</strong><small>Automatic adapts to available RAM. Critical mode simplifies the core.</small></span><select value={p.profile} onChange={e=>useApp.getState().setPreference({profile:e.target.value as typeof p.profile})}>{['auto','critical','low','balanced','high'].map(v=><option key={v} value={v}>{v}</option>)}</select></label><label><span><strong>Reduced motion</strong><small>Pause orbital movement and continuous rotation.</small></span><input type="checkbox" checked={p.reducedMotion} onChange={e=>useApp.getState().setPreference({reducedMotion:e.target.checked})}/></label><label><span><strong>Private inference</strong><small>New requests use eligible local models only. Existing private sessions cannot switch to cloud.</small></span><input type="checkbox" checked={p.privateMode} onChange={e=>useApp.getState().setPreference({privateMode:e.target.checked})}/></label><label><span><strong>Compact workspace</strong><small>Keep the conversation in focus and collapse the diagnostic panels.</small></span><input type="checkbox" checked={p.compact} onChange={e=>useApp.getState().setPreference({compact:e.target.checked})}/></label></div></div><MemoryPanel/><div className="safety-copy"><h2>Attribution & integration</h2><p>Powered by OpenJarvis. Golden-sphere geometry adapted from Ali Ghanbari’s JARVIS under the MIT license.</p><a href="/licenses/golden-core-MIT.txt" target="_blank" rel="noreferrer">Golden core license ↗</a><a href="/licenses/OpenJarvis-Apache-2.0.txt" target="_blank" rel="noreferrer">OpenJarvis license ↗</a></div><button className="secondary-button" onClick={()=>void api('logout',{}).then(()=>useApp.setState({connection:'locked'}))}><LockKeyhole size={14}/> Lock this session</button></>}

function ActivityBar(){
  const last=useApp(s=>s.events[0]),agents=useApp(s=>s.agents),cloudAgents=useApp(s=>s.cloudAgents)
  const specialists=useApp(s=>s.specialists)
  const privateMode=useApp(s=>s.preferences.privateMode),agent=useApp(s=>s.selectedAgent)
  const routing=useApp(s=>s.health?.freefall?(s.preferences.freefallCloud&&!s.shareContext?'Freefall · NVIDIA 550B preferred':'Freefall · Local only'):null)
  const disabled=useApp(s=>s.connection!=='online'||s.sending)
  const stopped=useApp(s=>s.health?.emergency_stop)
  return <footer className="activity-bar">
    <div><LockKeyhole size={13}/>{routing??(privateMode?'Private · Local only':'Cloud first')}
      <select aria-label="Reasoning agent" value={agent} disabled={disabled} onChange={e=>useApp.getState().setAgent(e.target.value)}>
        <option value="auto">Auto agent</option>
        <optgroup label="OpenJarvis agents">{agents.filter(a=>a!=='auto'&&!specialists.includes(a)).map(a=><option key={a} value={a} disabled={privateMode&&cloudAgents.includes(a)}>{a.replaceAll('_',' ')}{cloudAgents.includes(a)?' · cloud mode':''}</option>)}</optgroup>
        <optgroup label="Specialist profiles">{specialists.map(a=><option key={a} value={a}>{a.replaceAll('_',' ')}</option>)}</optgroup>
      </select>
    </div>
    <span><Radio size={14}/>{last?last.type.replaceAll('.',' / ').replaceAll('_',' ')+' · '+time(last.created_at):'Awaiting task events'}</span>
    <button className="stop-nav" onClick={()=>void useApp.getState().emergency(!stopped)}>{stopped?<Power size={15}/>:<Square size={13}/>}{stopped?'Resume tasks':'Emergency stop'}</button>
  </footer>
}

function Mark(){
  return <svg className="brand-mark" viewBox="0 0 44 44" fill="none" stroke="currentColor" aria-hidden="true">
    <circle cx="22" cy="22" r="20" strokeDasharray="36 5.89" strokeWidth="2" transform="rotate(-22 22 22)"/>
    <circle cx="22" cy="22" r="15.5" strokeWidth="3" strokeDasharray="2 2.06"/>
    <path d="M11 16H33L22 34Z" strokeWidth="2" strokeLinejoin="round"/>
    <path d="M16 19H28L22 28Z" fill="currentColor"/>
  </svg>
}

function Locked(){const error=useApp(s=>s.error);return <main className="locked"><Mark/><span className="eyebrow">PERSONAL INTELLIGENCE</span><h1>Your workspace.<br/>Secure by design.</h1><p>Open JARVIS with the local launcher to establish a protected session.</p><code>.\scripts\open.ps1</code>{error&&<small>{error}</small>}<button className="secondary-button" onClick={()=>location.reload()}><RefreshCw size={14}/> Reconnect</button></main>}

export function App(){
  const page=useApp(s=>s.page),connection=useApp(s=>s.connection),error=useApp(s=>s.error),compact=useApp(s=>s.preferences.compact),reduced=useApp(s=>s.preferences.reducedMotion)
  const [clock,setClock]=useState(new Date()),[fullscreen,setFullscreen]=useState(false)
  const [draft,setDraft]=useState('')
  const voice=useVoice(text=>setDraft(v=>v?v+' '+text:text))
  const tone=orbTone(voice.phase,useApp(coreState),useApp(s=>s.health?.emergency_stop))
  useEffect(()=>connect(),[])
  const popup=useApp(s=>s.preferences.popup)
  useEffect(()=>{
    const open=()=>{
      useApp.getState().setPage('command')
      requestAnimationFrame(()=>document.getElementById('command-input')?.focus())
    }
    window.addEventListener('jarvis-open',open)
    return ()=>window.removeEventListener('jarvis-open',open)
  },[])
  useEffect(()=>{
    const talk=()=>{useApp.getState().setPage('command');voice.startConversation()}
    window.addEventListener('jarvis-talk',talk)
    return ()=>window.removeEventListener('jarvis-talk',talk)
  },[voice.startConversation])
  useEffect(()=>{
    const sync=()=>{void desktop()?.orb_state(connection==='locked'?'off':popup,tone)}
    sync()
    window.addEventListener('pywebviewready',sync)
    return ()=>window.removeEventListener('pywebviewready',sync)
  },[connection,popup,tone])
  useEffect(()=>{const id=setInterval(()=>setClock(new Date()),1000);return()=>clearInterval(id)},[])
  useEffect(()=>{const listener=()=>setFullscreen(Boolean(document.fullscreenElement));document.addEventListener('fullscreenchange',listener);return()=>document.removeEventListener('fullscreenchange',listener)},[])
  useEffect(()=>{document.querySelector('.main-content')?.scrollTo(0,0)},[page])
  if(connection==='locked')return <Locked/>
  const screen=page==='command'?<CommandCenter voice={voice} draft={draft} setDraft={setDraft}/>:page==='models'?<Models/>:page==='tasks'?<Tasks/>:page==='knowledge'?<Knowledge/>:page==='vision'?null:page==='history'?<Conversations/>:page==='diagnostics'?<Diagnostics/>:page==='security'?<Security/>:<Settings/>
  return <div className={'app-shell '+(compact?'compact ':'')+(reduced?'reduced-motion':'')}>
    <header className="topbar">
      <a className="brand" href="#" onClick={e=>{e.preventDefault();useApp.getState().setPage('command')}}>
        <Mark/><div>J.A.R.V.I.S.<small><span className={'live-dot '+connection}/>{connection==='online'?'SYSTEM CONNECTED':connection.toUpperCase()}</small></div>
      </a>
      <nav className="navigation" aria-label="Main navigation">{navigation.map(({page:p,title,icon:Icon})=>
        <button key={p} aria-current={page===p?'page':undefined} onClick={()=>useApp.getState().setPage(p)} aria-label={title} title={title}><Icon size={19}/><span>{p==='command'?'Command':p==='history'?'History':p==='models'?'Models':p==='security'?'Security':p==='knowledge'?'Knowledge':title}</span></button>)}
      </nav>
      <div className="topbar-right">
        <PrivacyBadge/>
        <div className="clock">{clock.toLocaleTimeString([],{hour:'2-digit',minute:'2-digit',second:'2-digit',hour12:false})}<small>{clock.toLocaleDateString([],{day:'2-digit',month:'short',year:'numeric'}).toUpperCase()}</small></div>
        <button className="icon-button" aria-label="Toggle compact workspace" title="Compact workspace" aria-pressed={compact} onClick={()=>useApp.getState().setPreference({compact:!compact})}><Minimize2 size={18}/></button>
        <button className="icon-button" aria-label="Toggle full screen" title="Full screen" onClick={()=>void(fullscreen?document.exitFullscreen():document.documentElement.requestFullscreen()).catch(()=>useApp.setState({error:'Fullscreen is unavailable in this window'}))}><Expand size={18}/></button>
      </div>
    </header>
    {page!=='command'&&voice.phase!=='Ready'&&<div className="voice-strip">
      <button onClick={()=>useApp.getState().setPage('command')}><AudioLines size={16}/>{voice.phase} · {voice.narrating?'Camera narration':voice.mode}</button>
      <button onClick={voice.stop}><Square size={12}/> Stop voice</button>
    </div>}
    <ApprovalQueue/>
    <main data-view={page} className={'main-content '+(page==='command'?'':'detail-page')}>
      {error&&<div className="error-banner" role="alert"><span>{error}</span><button className="icon-button" aria-label="Dismiss error" onClick={()=>useApp.setState({error:null})}><X size={15}/></button></div>}
      {connection==='offline'&&<div className="offline-banner">Backend disconnected. Measurements may be stale. <button onClick={()=>void useApp.getState().refresh()}>Reconnect</button></div>}
      <div hidden={page!=='vision'}><Vision voice={voice}/></div>
      {screen}
    </main>
    <ActivityBar/>
  </div>
}
