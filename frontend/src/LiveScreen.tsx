import { observe } from './services/context'
import { useEffect, useRef, useState } from 'react'
import { Monitor, Square } from 'lucide-react'
import { api, APIError } from './services/api'
import { useApp } from './stores/app'

type Display={id:number;width_pt:number;height_pt:number;scale:number;origin:[number,number]}
type ScreenResult={answer:string;model:string;desktop?:{displays?:string[];app?:string;title?:string;unresponsive?:boolean;controls?:{kind:string;name:string}[]}}
export function LiveScreen({prompt,disabled}:{prompt:string;disabled:boolean}){
  const [sharing,setSharing]=useState(false),[status,setStatus]=useState('Loading displays…')
  const [desktop,setDesktop]=useState(false),[displays,setDisplays]=useState<Display[]>([])
  const [display,setDisplay]=useState(1),[preview,setPreview]=useState('')
  const [result,setResult]=useState<ScreenResult|null>(null)
  const socket=useRef<WebSocket|null>(null),session=useRef(0),previewUrl=useRef('')
  const question=useRef(prompt),desktopContext=useRef(desktop)
  question.current=prompt
  desktopContext.current=desktop
  const blocked=useApp(s=>s.connection!=='online'||s.health?.emergency_stop)

  function releasePreview(){
    if(previewUrl.current)URL.revokeObjectURL(previewUrl.current)
    previewUrl.current='';setPreview('')
  }
  function stop(){
    observe('screen')
    useApp.setState({screenLive:false})
    session.current++
    const active=socket.current;socket.current=null
    if(active&&active.readyState<WebSocket.CLOSING)active.close()
    setSharing(false);setResult(null);releasePreview()
    setStatus('Screen sharing stopped.')
  }
  useEffect(()=>{
    if(blocked)return
    let alive=true
    void api<{displays:Display[]}>('vision/displays').then(data=>{
      if(!alive)return
      setDisplays(data.displays)
      setDisplay(data.displays.some(row=>row.id===display)?display:(data.displays[0]?.id??1))
      setStatus(data.displays.length?'Select a display, then share it.':'No displays found.')
    }).catch(error=>{
      if(alive)setStatus(error instanceof APIError?error.message:'FreeFall display capture is unavailable.')
    })
    return ()=>{alive=false}
  },[blocked])
  useEffect(()=>()=>stop(),[])
  useEffect(()=>{if(blocked||disabled)stop()},[blocked,disabled])
  useEffect(()=>{
    const active=socket.current
    if(sharing&&active?.readyState===WebSocket.OPEN)
      active.send(JSON.stringify({type:'prompt',prompt:prompt.trim(),desktop}))
  },[prompt,desktop,sharing])

  function start(){
    if(blocked||disabled||!displays.length)return
    const id=++session.current
    setSharing(true);setResult(null);setStatus('Connecting to FreeFall capture…')
    releasePreview()
    const address=`${location.protocol==='https:'?'wss':'ws'}://${location.host}/api/vision/screen`
    const active=new WebSocket(address)
    socket.current=active
    active.onopen=()=>{
      if(id!==session.current){active.close();return}
      useApp.setState({screenLive:true})
      setStatus('Sharing selected display with local JARVIS vision…')
      active.send(JSON.stringify({type:'start',display,prompt:question.current.trim()||'Describe what is visible on my screen.',desktop:desktopContext.current}))
    }
    active.onmessage=event=>{
      if(id!==session.current)return
      if(event.data instanceof Blob){
        const next=URL.createObjectURL(event.data)
        if(previewUrl.current)URL.revokeObjectURL(previewUrl.current)
        previewUrl.current=next;setPreview(next)
        setStatus(`Live · Display ${display} · FreeFall Windows Graphics Capture`)
        return
      }
      try{
        const message=JSON.parse(String(event.data))
        if(message.type==='analysis'){
          const next=message.result as ScreenResult
          setResult(next);setStatus(`Live · ${next.model}`)
          observe('screen',{app:next.desktop?.app,title:next.desktop?.title,text:next.answer.slice(0,650),controls:next.desktop?.controls?.slice(0,3)})
        }else if(message.type==='status')setStatus(message.detail||`Live · ${message.state}`)
        else if(message.type==='error')setStatus(message.detail||'FreeFall screen capture stopped.')
      }catch{setStatus('Received an invalid screen update.')}
    }
    active.onerror=()=>{if(id===session.current)setStatus('Screen connection failed. Check that JARVIS is online.')}
    active.onclose=()=>{
      if(id!==session.current)return
      socket.current=null
      useApp.setState({screenLive:false})
      setSharing(false)
      observe('screen');releasePreview();setResult(null)
      setStatus(previous=>previous.startsWith('Live')?'Screen sharing stopped.':previous)
    }
  }

  const selected=displays.find(row=>row.id===display)
  return <section className="live-screen">
    <label>Display<select value={display} disabled={sharing||!displays.length} onChange={event=>setDisplay(Number(event.target.value))}>
      {displays.map(row=><option key={row.id} value={row.id}>Display {row.id}{row.id===1?' · Primary':''} · {row.width_pt} × {row.height_pt}</option>)}
    </select></label>
    <button className="secondary-button" disabled={!!blocked||disabled||(!sharing&&!displays.length)} onClick={()=>sharing?stop():start()}>
      {sharing?<Square size={15}/>:<Monitor size={15} />}{sharing?'Stop screen sharing':'Share selected display'}
    </button>
    <label><input type="checkbox" checked={desktop} disabled={sharing} onChange={event=>setDesktop(event.target.checked)}/> Include the current Windows foreground app and accessibility labels</label>
    <p>FreeFall captures the chosen monitor across apps. Frames stay local; only changed frames are analyzed by JARVIS’s local vision route.</p>
    {selected&&<small>Capture scope: {selected.width_pt} × {selected.height_pt} at {selected.origin[0]}, {selected.origin[1]}</small>}
    {preview&&<img src={preview} alt="Live desktop preview" style={{width:'100%',maxHeight:'42vh',objectFit:'contain',background:'#030910'}}/>}
    {status&&<p role="status">{status}</p>}
    {result?.desktop&&<article className="message"><header>{result.desktop.app||'Active app unavailable'}</header><p>{result.desktop.title} {result.desktop.unresponsive&&' · Window not responding'}</p><p>{result.desktop.displays?.join(' · ')}</p><p>{result.desktop.controls?.map(control=>control.name).join(' · ')}</p></article>}
    {result&&/\b(error|exception|traceback|failed|fatal)\b/i.test(result.answer)&&<p role="status">Possible error visible. Review the text before acting.</p>}
    {result&&<article className="message"><header>{result.model}</header><p>{result.answer}</p></article>}
  </section>
}
