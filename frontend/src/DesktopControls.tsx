import {useEffect,useState} from 'react'
import {Eye,MousePointer2,ShieldCheck,Play,Layers,Route,LockKeyhole,Hand,Check,Workflow} from 'lucide-react'
import {api} from './services/api'
import {useApp} from './stores/app'

const modes=[
  ['adaptive','Adaptive','All five modes by request',Workflow],
  ['observe','Observe','Read local context',Eye],['dry-run','Dry-run','Preview actions',Route],
  ['guide','Guide','Highlight controls',MousePointer2],['background','Background','Keep focus',Layers],
  ['drive','Drive','Control the desktop',Play]
] as const
const levels=[
  ['approval','Approval','Confirm each desktop action.',LockKeyhole],
  ['partial','Partial access','Open named apps directly.',ShieldCheck],
  ['full','Full access','Ask before Git commit or push.',Check]
] as const
type Policy={mode:string;access:string;apps:string[];active:number;paused:boolean;emergency:boolean}
export function DesktopControls(){
  const tools=useApp(s=>s.tools),agents=useApp(s=>s.agents)
  const [policy,setPolicy]=useState<Policy>(),[apps,setApps]=useState(''),[saving,setSaving]=useState(false)
  const refresh=async()=>{
    const state=await api<Policy>('desktop')
    setPolicy(state)
    setApps(state.apps.join(', '))
  }
  useEffect(()=>{void refresh().catch(()=>useApp.setState({error:'Desktop controls unavailable'}))},[tools])
  const change=async(p:Partial<Policy>,resume=false)=>{
    if(!policy)return
    setSaving(true)
    try{
      const {mode,access,apps}={...policy,...p}
      await api('desktop/policy',{mode,access,apps})
      if(resume&&policy.paused&&!policy.emergency)await api('resume',{})
      await refresh()
      await useApp.getState().refresh()
    }catch(e){useApp.setState({error:e instanceof Error?e.message:'Policy update failed'})}
    finally{setSaving(false)}
  }
  const skills=tools.filter(t=>t.category!=='internal')
  return <section className="desktop-controls">
    <div className="control-summary">
      <div><b>{agents.filter(a=>a!=='auto').length}</b> Agents</div><div><b>{tools.length}</b> Tools</div>
      <div><b>{skills.filter(t=>t.enabled).length} / {skills.length}</b> Skills enabled</div>
      <div className="segmented quick-mode" role="group" aria-label="Quick desktop controls">
      {(['adaptive','drive','background'] as const).map(mode=><button key={mode} disabled={!policy||saving||policy.emergency}
        aria-pressed={policy?.mode===mode&&!policy.paused&&!policy.emergency} onClick={()=>void change({mode},true)}>
        {mode[0].toUpperCase()+mode.slice(1)}</button>)}
      <button disabled={!policy||saving||policy.emergency} aria-pressed={!!policy?.paused} onClick={async()=>{
        try{await api(policy?.paused?'resume':'desktop/pause',{});await refresh();await useApp.getState().refresh()}
        catch{useApp.setState({error:'Could not change desktop state'})}
      }}><Hand size={14}/>{policy?.paused?'Resume':'Pause'}</button></div>
    </div>
    {policy?.paused&&<p role="status">Paused. Resume or choose a quick mode to accept tasks.</p>}
    <div className="section-label">ACCESS CONTROL</div>
    <div className="policy-grid">{levels.map(([key,title,detail,Icon])=>
      <button key={key} aria-pressed={policy?.access===key} disabled={!policy||saving} onClick={()=>void change({access:key})}>
        <Icon size={19}/><strong>{title}</strong><small>{detail}</small>
      </button>)}</div>
    <div className="section-label">DESKTOP MODE</div>
    {policy?.mode==='adaptive'&&<p>Adaptive reads the target, previews the steps and uses background controls when possible. Say “preview open Calculator” to check a command, “highlight Search” for guidance or “open that” for a selected file.</p>}
    <div className="policy-grid modes-grid">{modes.map(([key,title,detail,Icon])=>
      <button key={key} aria-pressed={policy?.mode===key} disabled={!policy||saving} onClick={()=>void change({mode:key})}>
        <Icon size={18}/><strong>{title}</strong><small>{detail}</small>
      </button>)}</div>
    <label className="scope-entry">App allowlist
      <input aria-label="App allowlist" placeholder="All installed apps, or enter Visual Studio Code, code.exe" value={apps} onChange={e=>setApps(e.target.value)}/>
      <button className="secondary-button" disabled={saving||!policy} onClick={()=>void change({apps:apps.split(',').map(a=>a.trim()).filter(Boolean)})}>Apply</button>
    </label>
    <p>In Adaptive and Drive modes, Full access runs enabled tools and agents automatically for voice and typed requests, including Git pull and clone. Git commit and push ask first. Windows may still ask for administrator access.</p>
  </section>
}
