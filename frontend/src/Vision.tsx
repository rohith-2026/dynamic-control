import {useEffect,useRef,useState} from 'react'
import {createPortal} from 'react-dom'
import {Camera,Monitor,ScanLine,ImagePlus,Volume2,ShieldCheck,X,ScanEye,Orbit,ArrowUpRight} from 'lucide-react'
import {LiveCamera} from './LiveCamera'
import {LiveScreen} from './LiveScreen'
import {useApp} from './stores/app'
import {api} from './services/api'
import type {useVoice} from './useVoice'

type Box={name:string;score:number;x:number;y:number;width:number;height:number}
type Result={answer:string;model:string;boxes?:Box[]}
type Still={src:string;name:string;width:number;height:number}
type Route='scan'|'local'|'cloud'

async function decode(file:File):Promise<Still>{
  if(!['image/jpeg','image/png','image/webp'].includes(file.type))throw Error('Choose a JPEG, PNG or WebP image.')
  if(file.size>20*1024*1024)throw Error('Choose an image smaller than 20 MB.')
  const image=await createImageBitmap(file).catch(()=>{throw Error('This image could not be opened. Try another file.')})
  try{
    const scale=Math.min(1,1280/image.width,960/image.height)
    const canvas=document.createElement('canvas')
    canvas.width=Math.max(1,Math.round(image.width*scale))
    canvas.height=Math.max(1,Math.round(image.height*scale))
    const ctx=canvas.getContext('2d')!
    ctx.fillStyle='#fff'
    ctx.fillRect(0,0,canvas.width,canvas.height)
    ctx.drawImage(image,0,0,canvas.width,canvas.height)
    for(const quality of [.88,.72,.52,.35]){
      const src=canvas.toDataURL('image/jpeg',quality)
      if(src.length<1300000)return {src,name:file.name,width:canvas.width,height:canvas.height}
    }
    throw Error('This image is too detailed. Try a smaller copy.')
  }finally{image.close()}
}

function Reticle(){
  return <svg className="reticle" viewBox="0 0 500 300" aria-hidden="true" fill="none" stroke="currentColor">
    <g transform="translate(250 150)">
      <circle r="136" strokeDasharray="1 6.12" strokeWidth="7" opacity=".6"/>
      <circle r="127" opacity=".3"/>
      <circle r="115" strokeDasharray="64 21 4 14 40 38" strokeWidth="2"/>
      <circle r="105" strokeDasharray="2 4" opacity=".55"/>
      <circle r="80" strokeDasharray="1 1.8" opacity=".35"/>
      <path d="M-224 0H-160L-141 -18H-115 M224 0H160L141 -18H115 M0 -149V-107 M0 149V107"/>
      <path d="M-187 8H-152 M187 8H152 M-91 -84L-74 -100 M91 -84L74 -100" stroke="#ffb85d" strokeWidth="3"/>
    </g>
  </svg>
}

export function Vision({voice}:{voice:ReturnType<typeof useVoice>}){
  const [photo,setPhoto]=useState<Still>(),[result,setResult]=useState<Result>(),[boxes,setBoxes]=useState<Box[]>([])
  const [prompt,setPrompt]=useState('Describe this image in detail.'),[error,setError]=useState('')
  const [drag,setDrag]=useState(false),[phase,setPhase]=useState(''),[elapsed,setElapsed]=useState(0)
  const share=useApp(s=>s.shareContext),privateMode=useApp(s=>s.preferences.privateMode)
  const camera=useApp(s=>s.cameraLive),screen=useApp(s=>s.screenLive)
  const blocked=useApp(s=>s.connection!=='online'||!!s.health?.emergency_stop)
  const input=useRef<HTMLInputElement>(null),current=useRef<AbortController|null>(null)
  const busy=!!phase
  const clear=()=>{
    current.current?.abort()
    current.current=null
    setPhoto(undefined);setBoxes([]);setResult(undefined);setPhase('');setError('');setElapsed(0)
  }
  useEffect(()=>{useApp.setState({shareContext:false})},[privateMode])
  useEffect(()=>{if(blocked){clear();useApp.setState({shareContext:false})}},[blocked])
  useEffect(()=>()=>current.current?.abort(),[])
  useEffect(()=>{
    if(!phase)return
    const start=performance.now()
    const timer=setInterval(()=>setElapsed((performance.now()-start)/1000),100)
    return ()=>clearInterval(timer)
  },[phase])
  async function analyze(image:Still,route:Route,job=new AbortController()){
    if(blocked||job.signal.aborted)return
    current.current=job
    setPhase(route==='scan'?'Scanning objects and text':route==='local'?'Analyzing on device':'Requesting NVIDIA analysis')
    setError('');setElapsed(0)
    const start=performance.now()
    try{
      const reply=await api<Result>('vision/analyze',{scan:route==='scan',allow_cloud:route==='cloud',
        prompt:route==='scan'?'Scan this image.':prompt.trim(),image_base64:image.src.split(',')[1]},
        'POST',job.signal)
      if(job.signal.aborted)return
      setResult(reply)
      if(reply.boxes)setBoxes(reply.boxes)
    }catch(e){
      if(!job.signal.aborted)setError(e instanceof Error?e.message:'Image analysis failed.')
    }finally{
      if(current.current===job){
        setElapsed((performance.now()-start)/1000);setPhase('');current.current=null
      }
    }
  }
  async function select(files:File[]){
    useApp.getState().setPage('vision')
    document.querySelector('.main-content')?.scrollTo(0,0)
    if(blocked)return
    if(current.current){setError('A scan is running. Wait for it to finish before adding another image.');return}
    if(files.length!==1){setError('Drop one image at a time.');return}
    const job=new AbortController()
    current.current=job;setPhase('Preparing image');setError('')
    try{
      const next=await decode(files[0])
      if(job.signal.aborted)return
      setPhoto(next);setBoxes([]);setResult(undefined)
      await analyze(next,'scan',job)
    }catch(e){
      if(job.signal.aborted)return
      setError(e instanceof Error?e.message:'Image unavailable.')
      current.current=null;setPhase('')
    }
  }
  useEffect(()=>{
    const accepts=(event:DragEvent)=>event.dataTransfer?.types.includes('Files')
    const over=(e:DragEvent)=>{
      if(!accepts(e))return
      e.preventDefault()
      const page=useApp.getState().page
      if(blocked||!['command','vision'].includes(page))return
      if(e.dataTransfer)e.dataTransfer.dropEffect='copy'
      setDrag(true)
    }
    const leave=(e:DragEvent)=>{if(!e.relatedTarget)setDrag(false)}
    const drop=(e:DragEvent)=>{
      setDrag(false)
      if(!accepts(e))return
      e.preventDefault()
      if(!blocked&&['command','vision'].includes(useApp.getState().page))void select(Array.from(e.dataTransfer!.files))
    }
    window.addEventListener('dragover',over)
    window.addEventListener('dragleave',leave)
    window.addEventListener('drop',drop)
    return ()=>{
      window.removeEventListener('dragover',over)
      window.removeEventListener('dragleave',leave)
      window.removeEventListener('drop',drop)
    }
  },[blocked])
  const ready=!!photo&&!busy&&!blocked&&!!prompt.trim()
  return <section className="optics">
    {drag&&createPortal(<div className="file-veil"><ScanLine size={46}/>Drop image for a local scan</div>,document.body)}
    <input ref={input} id="vision-file" hidden type="file" accept="image/jpeg,image/png,image/webp"
      onChange={e=>{const files=Array.from(e.target.files||[]);e.target.value='';if(files.length)void select(files)}}/>
    <header className="optics-heading">
      <div><span className="eyebrow"><ScanEye size={16}/>JARVIS / VISION</span><h1>Visual analysis</h1></div>
      <div className="optics-feeds"><span data-live={camera}><Camera/>{camera?'Live':'Off'}</span>
        <span data-live={screen}><Monitor/>{screen?'Sharing':'Off'}</span></div>
    </header>
    <div className="optics-deck">
      <section className="optic-display">
        <header><span><ScanLine size={16}/>{photo?'Image preview':'Image input'}</span>
          {photo&&<button className="icon-button" aria-label="Clear image" onClick={clear}><X size={17}/></button>}
        </header>
        <button className="viewfinder" aria-label={photo?'Replace image':'Choose image'} disabled={busy||blocked} onClick={()=>input.current?.click()}>
          {photo?<span className="still-frame" style={{aspectRatio:photo.width+'/'+photo.height,maxWidth:'min(100%, '+(photo.width/photo.height*350)+'px)'}}>
            <img src={photo.src} alt="Selected image preview"/>
            {boxes.map((box,i)=><span key={i} className="scan-box" style={{left:box.x*100+'%',top:box.y*100+'%',width:box.width*100+'%',height:box.height*100+'%'}}>
              <b>{box.name} {Math.round(box.score*100)}%</b></span>)}
          </span>:<><Reticle/><span className="drop-copy"><ImagePlus size={30}/><strong>Drop an image</strong><span>or choose a file</span></span></>}
          {busy&&<span className="scan-beam"/>}
        </button>
        <footer><span>{photo?photo.name:'JPEG / PNG / WEBP'}</span><span>{photo?photo.width+' × '+photo.height:'20 MB MAX'}</span></footer>
      </section>
      <section className="optic-report" aria-label="Image analysis">
        <header><span><Orbit size={17}/>Analysis</span><small>{busy||result?elapsed.toFixed(1)+' s':'On device'}</small></header>
        <div className="scan-reading" aria-live="polite">
          {busy?<div role="status"><ScanLine size={17}/>{phase}…</div>:result?<><div className="scan-source">{result.model}
            <button className="icon-button" aria-label="Speak image analysis" disabled={voice.phase!=='Ready'} onClick={()=>voice.speak(result.answer)}><Volume2 size={16}/></button></div>
            <p>{result.answer}</p></>:<p>Drop an image for an automatic local scan. JARVIS will mark objects and extract visible text.</p>}
          {error&&<p role="alert">{error}</p>}
        </div>
        <label>Ask about the image<textarea value={prompt} onChange={e=>setPrompt(e.target.value)} rows={2} maxLength={1000} disabled={busy}/></label>
        <div className="scan-actions">
          <button className="secondary-button" disabled={!ready} onClick={()=>photo&&void analyze(photo,'local')}><ScanEye size={16}/>Analyze on device</button>
          {!privateMode&&<button className="secondary-button" disabled={!ready} onClick={()=>photo&&void analyze(photo,'cloud')}>Send to NVIDIA <ArrowUpRight size={15}/></button>}
        </div>
        <small><ShieldCheck size={15}/>{privateMode?'Private inference is on.':'Only Send to NVIDIA shares this image and question.'}</small>
      </section>
    </div>
    <div className="vision-layout">
      <div className="camera-slot"><h2><Camera/>Live camera</h2><LiveCamera voice={voice} onStill={file=>void select([file])}/></div>
      <div className="screen-slot"><h2><Monitor/>Screen sharing</h2><LiveScreen prompt={prompt} disabled={busy}/></div>
    </div>
    <label className="context-choice"><input type="checkbox" checked={share} onChange={e=>useApp.setState({shareContext:e.target.checked})}/>
      Include recent camera and screen summaries in chat and voice. {privateMode?'Private inference is on.':'Summaries may go to cloud models.'} Direct commands in Full access and Adaptive mode ignore summaries.</label>
  </section>
}
