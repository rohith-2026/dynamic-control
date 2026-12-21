import { useEffect, useRef, useState } from 'react'
import { Camera, Square, Volume2 } from 'lucide-react'
import type { useVoice } from './useVoice'
import { observe, updateScene } from './services/context'
import { useApp } from './stores/app'

type Frame={brightness:number;motion_percent:number|null;objects?:string[];gesture?:string;inference:string;limits:string[];models:string[];pose?:Record<string,number[]>;body_detected?:boolean;interval_ms:number
  boxes?:{name:string;score:number;x:number;y:number;width:number;height:number}[]}
const modelName:Record<string,string>={objects:'EfficientDet Lite0',gesture:'MediaPipe Gesture',pose:'Pose Landmarker Lite'}
function describe(frame:Frame){
  const labels=[...(frame.objects||[])]
  if(frame.body_detected&&!labels.includes('person'))labels.push('person')
  const people=labels.filter(x=>x==='person').length
  const objects=[...new Set(labels.filter(x=>x!=='person'))].sort()
  if(people)objects.unshift(people===1?'one person':people+' people')
  const scene=objects.length?'I can see '+new Intl.ListFormat('en').format(objects)+'.':''
  const gesture=frame.gesture&&frame.gesture!=='None'?'The hand gesture looks like '+frame.gesture.replaceAll('_',' ').toLowerCase()+'.':''
  const motion:Record<string,string>={'Collecting frames':'','Repeated scene movement':'There’s ongoing movement in the frame.',
    'Little visible change':'The scene looks still.','Scene changed':'Something in the view just changed.',
    'Right arm moving sideways':'A right arm appears to be moving sideways.'}
  const change=motion[frame.inference]??frame.inference+'.'
  return [scene,gesture,change,frame.brightness<12?'The view is very dark.':''].filter(Boolean).join(' ')||'I’m checking the camera view.'
}
export function LiveCamera({onStill,voice}:{onStill:(image:File)=>void;voice:ReturnType<typeof useVoice>}){
  const [devices,setDevices]=useState<MediaDeviceInfo[]>([]),[device,setDevice]=useState('')
  const [frame,setFrame]=useState<Frame|null>(null),[status,setStatus]=useState('')
  const live=useApp(s=>s.cameraLive),blocked=useApp(s=>s.connection!=='online'||s.health?.emergency_stop)
  const video=useRef<HTMLVideoElement>(null),gesture=useRef<HTMLInputElement>(null)
  const active=useRef(0),stream=useRef<MediaStream|null>(null),socket=useRef<WebSocket|null>(null)
  const timer=useRef<number|undefined>(undefined)
  const [announce,setAnnounce]=useState(false)
  const last=useRef({text:'',time:0}),candidate=useRef('')
  const description=frame?describe(frame):''
  const visible=useApp(s=>s.page==='vision')
  function say(){
    if(description&&voice.narrate(description))last.current={text:description,time:Date.now()}
  }
  useEffect(()=>{
    if(!visible){voice.stopNarration();return}
    if(!announce)return
    if(!frame||!live||blocked||!voice.canNarrate||frame.inference==='Collecting frames')return
    const stable=candidate.current===description
    candidate.current=description
    if((stable||!last.current.text)&&description!==last.current.text&&Date.now()-last.current.time>=8000)say()
  },[frame,announce,visible])
  const enumerate=()=>navigator.mediaDevices?.enumerateDevices().then(all=>setDevices(all.filter(d=>d.kind==='videoinput'))).catch(()=>{})
  function stop(reason=''){
    voice.stopNarration()
    setAnnounce(false)
    last.current={text:'',time:0}
    candidate.current=''
    active.current++
    clearTimeout(timer.current)
    socket.current?.close()
    stream.current?.getTracks().forEach(t=>t.stop())
    stream.current=null
    if(video.current)video.current.srcObject=null
    if(gesture.current)gesture.current.checked=false
    setStatus(reason);setFrame(null);updateScene()
    useApp.setState({cameraLive:false})
  }
  useEffect(()=>{
    void enumerate()
    const hidden=()=>{if(document.hidden)stop()}
    navigator.mediaDevices?.addEventListener('devicechange',enumerate)
    document.addEventListener('visibilitychange',hidden)
    return ()=>{navigator.mediaDevices?.removeEventListener('devicechange',enumerate);document.removeEventListener('visibilitychange',hidden);stop()}
  },[])
  useEffect(()=>{if(blocked)stop()},[blocked])
  function snapshot(){
    const player=video.current!, canvas=document.createElement('canvas')
    const scale=Math.min(1,640/player.videoWidth,480/player.videoHeight)
    canvas.width=Math.round(player.videoWidth*scale);canvas.height=Math.round(player.videoHeight*scale)
    canvas.getContext('2d')!.drawImage(player,0,0,canvas.width,canvas.height)
    return canvas
  }
  async function start(){
    const id=++active.current
    useApp.setState({cameraLive:true})
    setStatus('Opening the selected camera…')
    try{
      const capture=await navigator.mediaDevices.getUserMedia({audio:false,video:{deviceId:device?{exact:device}:undefined,width:{ideal:640},height:{ideal:480}}})
      if(active.current!==id){capture.getTracks().forEach(t=>t.stop());return}
      stream.current=capture
      capture.getVideoTracks()[0].onended=()=>{if(active.current===id)stop()}
      void enumerate()
      video.current!.srcObject=capture
      await video.current!.play()
      if(active.current!==id)return
      let attempts=0
      const connect=()=>{
        if(active.current!==id)return
        if(document.hidden||!capture.active||useApp.getState().health?.emergency_stop){stop();return}
        const ws=new WebSocket('ws://'+location.host+'/api/camera')
        socket.current=ws
        let palms=0,firstFrame=true
        const current=()=>active.current===id&&socket.current===ws
        // MediaPipe loads three local models on its first image.
        const watchdog=()=>{timer.current=window.setTimeout(()=>{if(current())ws.close()},firstFrame?90000:20000)}
        function sample(){
          if(!current()||ws.readyState!==WebSocket.OPEN)return
          clearTimeout(timer.current)
          watchdog()
          snapshot().toBlob(blob=>{if(blob&&current()&&ws.readyState===WebSocket.OPEN)ws.send(blob)},'image/jpeg',.72)
        }
        setStatus('Loading local detection…')
        watchdog()
        ws.onopen=sample
        ws.onmessage=event=>{
          if(!current())return
          clearTimeout(timer.current)
          let next:Frame
          try{next=JSON.parse(event.data);if(!Array.isArray(next.models))throw Error()}
          catch{ws.close();return}
          attempts=0;firstFrame=false
          setFrame(next);setStatus('')
          updateScene(next)
          observe('camera',{description:describe(next),objects:next.objects,gesture:next.gesture,motion:next.motion_percent,inference:next.inference,visibleJoints:Object.keys(next.pose||{}).length})
          palms=gesture.current?.checked&&next.gesture==='Open_Palm'?palms+1:0
          if(palms>=3){stop();void useApp.getState().emergency(true);return}
          timer.current=window.setTimeout(sample,Math.max(450,next.interval_ms||700))
        }
        ws.onclose=event=>{
          if(!current())return
          clearTimeout(timer.current)
          updateScene();setFrame(null)
          if(event.code===1008||document.hidden||!capture.active||attempts>=2){
            stop('Local camera service closed. Check the session and try again.');return
          }
          setStatus('Reconnecting local detection…')
          timer.current=window.setTimeout(connect,700*++attempts)
        }
      }
      connect()
    }catch(e){if(active.current===id)stop(e instanceof Error?e.message:'Camera unavailable')}
  }
  return <section className="live-screen">
    {!live&&<div className="lens-idle"><Camera size={26}/><span>Camera off</span></div>}
    <div className="model-toolbar">
      <select disabled={live} aria-label="Camera device" value={device} onChange={e=>setDevice(e.target.value)}><option value="">Default camera</option>{devices.filter(d=>d.deviceId).map((d,i)=><option key={d.deviceId} value={d.deviceId}>{d.label||'Camera '+(i+1)}</option>)}</select>
      <button className="secondary-button" disabled={!!blocked} onClick={()=>live?stop():void start()}>{live?<Square size={14}/>:<Camera size={14}/>}{live?'Stop camera':'Use camera'}</button>
      {live&&<button className="secondary-button" disabled={!frame} onClick={()=>snapshot().toBlob(blob=>{
        if(blob)onStill(new File([blob],'Camera still.jpg',{type:blob.type}))
        else setStatus('Could not capture a still. Try again.')
      },'image/jpeg',.9)}>Capture still</button>}
    </div>
    <div className="camera-view" hidden={!live} style={{maxWidth:video.current?.videoHeight?42*video.current.videoWidth/video.current.videoHeight+'vh':'100%',marginInline:'auto'}}>
      <video ref={video} playsInline muted/>
      {frame?.boxes?.map((box,i)=><div key={i} className="object-box" style={{left:box.x*100+'%',top:box.y*100+'%',width:box.width*100+'%',height:box.height*100+'%'}}>
        <span>{box.name} · {Math.round(box.score*100)}%</span>
      </div>)}
      <span className="camera-badge">● LIVE · ON DEVICE</span>
    </div>
    {status&&<p role="status">{status}</p>}
    {frame&&<div className="camera-reading">
      <div className="section-label"><Volume2 size={16}/> JARVIS · LIVE DESCRIPTION</div>
      <p>{description}</p>
      <div className="camera-actions">
        <button className="secondary-button" disabled={!voice.canNarrate&&!voice.narrating} onClick={()=>voice.narrating?voice.stopNarration():say()}>
          {voice.narrating?'Stop speaking':'Describe aloud'}
        </button>
        <label><input type="checkbox" checked={announce} onChange={e=>{setAnnounce(e.target.checked);if(!e.target.checked)voice.stopNarration();last.current={text:'',time:0}}}/> Announce scene changes</label>
      </div>
      <small>{!voice.canNarrate&&!voice.narrating?'Narration paused during conversation. Ask “What do you see?”':'Speech stays local. Automatic updates wait for a stable change.'}</small>
      <div className="camera-models">{['OpenCV',...frame.models.map(m=>modelName[m]||m)].map(m=><span key={m}>{m}</span>)}</div>
    </div>}
    {frame&&<article className="message">
      <header>LIVE · {frame.models.join(' / ')||'OpenCV'}</header>
      <p>{frame.inference} · {frame.brightness}% brightness · {frame.motion_percent??'–'}% changed</p>
      <p>{frame.objects?.join(', ')||'No labelled objects'} · {frame.gesture||'No gesture'} · {Object.keys(frame.pose||{}).length} visible pose points</p>
      {frame.limits.map(s=><p key={s}>{s}</p>)}
      {frame.models.includes('gesture')&&<label><input type="checkbox" ref={gesture}/> Emergency stop when I hold an open palm for three samples</label>}
    </article>}
  </section>
}
