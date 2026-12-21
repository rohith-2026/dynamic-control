import { useEffect, useRef, useState } from 'react'
import { api, APIError } from './services/api'
import { useApp } from './stores/app'
import { analyzeWindow, desktop, wantsWindow } from './desktop'
import { cameraAnswer, cameraDescription } from './services/context'

export type VoiceMode='Talk'|'Dictate'|'Hands-free'|'Wake word'
type Phase='Ready'|'Opening mic'|'Listening'|'Transcribing'|'Waiting'|'Speaking'|'Say “Hey Jarvis”'|'Analyzing'

function encodeWav(frames:Float32Array[]){
  const samples=frames.reduce((n,f)=>n+f.length,0)
  const buffer=new ArrayBuffer(44+samples*2),view=new DataView(buffer)
  const write=(offset:number,value:string)=>{for(let i=0;i<value.length;i++)view.setUint8(offset+i,value.charCodeAt(i))}
  write(0,'RIFF');view.setUint32(4,36+samples*2,true);write(8,'WAVE');write(12,'fmt ')
  view.setUint32(16,16,true);view.setUint16(20,1,true);view.setUint16(22,1,true)
  view.setUint32(24,16000,true);view.setUint32(28,32000,true);view.setUint16(32,2,true)
  view.setUint16(34,16,true);write(36,'data');view.setUint32(40,samples*2,true)
  let offset=44
  for(const frame of frames)for(const sample of frame){
    view.setInt16(offset,Math.max(-1,Math.min(1,sample))*32767,true);offset+=2
  }
  const bytes=new Uint8Array(buffer)
  let binary=''
  for(let i=0;i<bytes.length;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192))
  return btoa(binary)
}

export function useVoice(onDictation:(text:string)=>void){
  const [mode,setModeState]=useState<VoiceMode>('Wake word'),[phase,setPhase]=useState<Phase>('Ready')
  const [partial,setPartial]=useState(''),[device,setDevice]=useState('')
  const [inputs,setInputs]=useState<MediaDeviceInfo[]>([])
  const enumerate=()=>navigator.mediaDevices?.enumerateDevices().then(list=>setInputs(list.filter(d=>d.kind==='audioinput'&&d.deviceId))).catch(()=>{})
  useEffect(()=>{
    void enumerate()
    navigator.mediaDevices?.addEventListener('devicechange',enumerate)
    return ()=>navigator.mediaDevices?.removeEventListener('devicechange',enumerate)
  },[])
  const [voices,setVoices]=useState<SpeechSynthesisVoice[]>([])
  const [voiceName,setVoiceName]=useState(()=>localStorage.getItem('jarvis.voice')||'')
  const [waiting,setWaiting]=useState<string|null>(null)
  const [reading,setReading]=useState<{answer:string;source:string}|null>(null)
  const sessionId=useApp(s=>s.sessionId)
  useEffect(()=>setReading(null),[sessionId])
  const task=useApp(s=>s.tasks.find(t=>t.id===waiting))
  const unavailable=useApp(s=>s.connection!=='online'||s.health?.emergency_stop)
  const generation=useRef(0),release=useRef<(()=>void)|null>(null)
  const narration=useRef(-1),quietWake=useRef(false)
  const autoWakeArmed=useRef(false)
  const greeting=useRef(false)
  const [startTalk,setStartTalk]=useState(0)
  const resumeWake=useRef<(()=>void)|null>(null)
  const finish=useRef<(()=>void)|null>(null),meter=useRef<HTMLDivElement>(null)
  const stop=()=>{
    generation.current++
    quietWake.current=false
    resumeWake.current=null
    release.current?.()
    release.current=null
    finish.current=null
    setPartial('')
    setWaiting(null)
    setPhase('Ready')
  }
  const fail=(message:string)=>{stop();useApp.setState({error:message})}
  const continuous=mode==='Hands-free'||mode==='Wake word'
  function recover(message:string,wake:boolean,attempt:number){
    const state=useApp.getState()
    if(!continuous||attempt>=2||state.health?.emergency_stop||state.connection!=='online')return fail(message)
    stop()
    const id=generation.current
    setPhase('Opening mic')
    setPartial('Reconnecting microphone…')
    const timer=setTimeout(()=>{
      if(id===generation.current&&state.sessionId===useApp.getState().sessionId)void listen(wake,attempt+1)
      else if(id===generation.current)stop()
    },500*(attempt+1))
    release.current=()=>clearTimeout(timer)
  }
  useEffect(()=>{
    const hidden=()=>{
      if(document.hidden&&mode!=='Wake word'&&mode!=='Hands-free')stop()
    }
    document.addEventListener('visibilitychange',hidden)
    return ()=>{document.removeEventListener('visibilitychange',hidden);stop()}
  },[mode])
  useEffect(()=>{if(unavailable){
    if(phase!=='Ready'&&continuous)autoWakeArmed.current=false
    stop()
  }},[unavailable])

  const localReply=(text:string,spoken=false)=>{
    const question=text.toLowerCase().replace(/^(?:hey[,\s]+)?jarvis[,\s.!]+/,'').replace(/[.!?]+$/,'').trim()
    let answer='',source=''
    const camera=useApp.getState().cameraLive?cameraAnswer(question):undefined
    if(camera){answer=camera;source='Live camera · On device'}
    else if(/^(?:what(?:'s| is|’s) (?:going on|happening|visible|in view)(?: (?:in|on) (?:the |my )?camera)?|what (?:can |do )?you see(?: (?:in|on|through) (?:the |my )?camera)?|describe (?:the |my )?(?:camera|scene|camera view)|show (?:the |my )?camera view)$/.test(question)&&
        (useApp.getState().cameraLive||question.includes('camera'))){
      answer=cameraDescription()
      source='Live camera · On device'
    }else if(/^how many (?:tools|agents|skills)(?:(?:,? and |, )(?:tools|agents|skills))*(?: are there| are available| do (?:i|you|we) have)?$/.test(question)){
      const {agents,tools}=useApp.getState()
      source='Local registry'
      answer=agents.filter(a=>a!=='auto').length+' agents, '+tools.length+' tools and '+tools.filter(t=>t.category!=='internal'&&t.enabled).length+' enabled skills.'
    }else if(/^(?:(?:show|give)(?: me)? (?:my |the )?task (?:status|overview|counts)|how many (?:active |pending |completed |failed )?tasks(?: (?:are there|are active|are pending|need approval|do i have))?|task status)$/.test(question)){
      const c=useApp.getState().counts
      source='Task overview'
      answer=c.total+' tasks in total. '+c.active+' active, '+c.pending+' pending, '+c.approval+' waiting for approval, '+c.completed+' completed, '+c.failed+' failed and '+c.cancelled+' cancelled.'
    }else return false
    setReading({answer,source})
    if(spoken)speak(answer,mode==='Wake word'||mode==='Hands-free',true)
    return true
  }

  const analyze=async(spoken:boolean,target?:string)=>{
    stop()
    const id=generation.current
    const active=()=>id===generation.current&&sessionId===useApp.getState().sessionId
    setReading(null)
    setPhase('Analyzing')
    useApp.setState({error:null})
    try{
      const expected=target??await desktop()?.target_id()
      if(!active())return
      const result=await analyzeWindow(expected??'',active)
      if(!active())return
      if(result)setReading(result)
      if(spoken&&result)speak(result.answer.slice(0,450),mode==='Wake word'||mode==='Hands-free',true)
      else if(spoken&&(mode==='Wake word'||mode==='Hands-free'))void listen(false)
      else stop()
    }catch(e){if(active()){
      if(spoken&&continuous)speak('I couldn’t read that window. Select it and try again.',true,true)
      else fail(e instanceof Error?e.message:'Window analysis unavailable')
    }}
  }

  const listen=async(wake=mode==='Wake word',attempt=0)=>{
    stop()
    const id=generation.current
    const session=useApp.getState().sessionId
    useApp.setState({error:null})
    setPhase('Opening mic')
    try{
      const stream=await navigator.mediaDevices.getUserMedia({audio:{deviceId:device?{exact:device}:undefined,echoCancellation:true,noiseSuppression:true,autoGainControl:true,channelCount:1}})
      void enumerate()
      const closeMic=()=>stream.getTracks().forEach(track=>track.stop())
      if(id!==generation.current){closeMic();return}
      stream.getAudioTracks()[0].onended=()=>{
        if(id===generation.current)recover('Microphone disconnected. Check the selected input.',wake,attempt)
      }
      release.current=closeMic
      const context=new AudioContext({sampleRate:16000})
      release.current=()=>{closeMic();void context.close()}
      await context.resume()
      if(id!==generation.current)return
      const source=context.createMediaStreamSource(stream),processor=context.createScriptProcessor(2048,1,1)
      const frames:Float32Array[]=[]
      let drafting=false,recording=true
      let lastSound=0,noise=.001,firstSound=0,quietFrames=0
      setPhase(wake?'Say “Hey Jarvis”':'Listening')
      quietWake.current=wake
      await new Promise<void>(resolve=>{
        finish.current=resolve
        const timeout=setTimeout(resolve,13000)
        const followUp=mode==='Wake word'&&!wake?setTimeout(()=>{if(!firstSound)resolve()},3500):undefined
        release.current=()=>{
          clearTimeout(timeout)
          clearTimeout(followUp)
          processor.disconnect()
          source.disconnect()
          closeMic()
          void context.close()
          meter.current?.style.removeProperty('--volume')
          resolve()
        }
        processor.onaudioprocess=e=>{
          if(id!==generation.current)return
          const data=new Float32Array(e.inputBuffer.getChannelData(0))
          frames.push(data)
          const rms=Math.sqrt(data.reduce((v,x)=>v+x*x,0)/data.length)
          meter.current?.style.setProperty('--volume',String(Math.min(1,Math.sqrt(rms*7))))
          if(!firstSound&&frames.length===24&&noise<.0004)setPartial('Very low input. Check your microphone or move closer.')
          const threshold=Math.max(.00065,noise*2.5)
          quietFrames=rms>threshold?quietFrames+1:0
          if(rms>Math.max(.004,threshold)||quietFrames>=2){
            if(!firstSound)setPartial('')
            quietWake.current=false
            lastSound=frames.length
            if(!firstSound)firstSound=lastSound
          }
          else if(!quietFrames)noise=.9*noise+.1*rms
          if(!wake&&firstSound&&!drafting&&frames.length%20===0){
            drafting=true
            void api<{text:string}>('voice/transcribe',{partial:true,wav_base64:encodeWav(frames.slice(Math.max(0,firstSound-4)))})
              .then(r=>{if(id===generation.current&&recording)setPartial(r.text)})
              .catch(()=>{}).finally(()=>{drafting=false})
          }
          if((lastSound&&frames.length-lastSound>=(wake?4:6))||frames.length>=110)resolve()
        }
        source.connect(processor)
        processor.connect(context.destination)
      })
      recording=false
      if(id!==generation.current)return
      setPartial('')
      release.current?.()
      finish.current=null
      release.current=null
      if(!frames.length)throw new Error('No microphone audio received.')
      if(!lastSound&&(mode==='Wake word'||mode==='Hands-free')){void listen();return}
      if(!wake)setPhase('Transcribing')
      const audio=frames.slice(Math.max(0,firstSound-4))
      const target=await desktop()?.target_id()
      if(id!==generation.current)return
      const result=await api<{text:string;command?:string}>('voice/transcribe',{wav_base64:encodeWav(audio),wake_only:wake},'POST',AbortSignal.timeout(45000))
      if(id!==generation.current)return
      if(session!==useApp.getState().sessionId)return stop()
      if(wake&&result.text.trim().toLowerCase()!=='hey jarvis'){void listen(true);return}
      if(wake&&!/^(?:zoom|scroll|press|click|next tab|previous tab|highlight|point |move |position |place |observe |inspect |(?:open|run|execute|edit) (?:this|that|it|selected|the selected)\b)/i.test(result.command||''))void desktop()?.reveal()
      if(wake&&!result.command?.trim()){void listen(false);return}
      const text=wake?result.command!:result.text
      if(!text.trim()){
        if(mode==='Hands-free'||mode==='Wake word'){void listen();return}
        throw new Error('No speech recognized. Try speaking closer to the microphone.')
      }
      if(mode==='Dictate'){onDictation(text);stop();return}
      if(/^(?:(?:hey[,\s]+)?(?:jarvis|ultron)[,\s.!]+)?(?:stop(?: listening| talking)?|end (?:the )?conversation|goodbye)[.!?]*$/i.test(text.trim()))return stop()
      if(localReply(text,true))return
      setReading(null)
      if(wantsWindow(text)){await analyze(true,target);return}
      setPhase('Waiting')
      const submitted=await useApp.getState().send(text,target,true)
      if(id!==generation.current)return
      if(!submitted){
        onDictation(text)
        if(continuous&&useApp.getState().connection==='online'&&!useApp.getState().health?.emergency_stop)
          speak('I couldn’t start that task. I left your request in the input box.',true,true)
        else stop()
        return
      }
      setWaiting(submitted.id)
    }catch(e){
      if(id!==generation.current)return
      const message=e instanceof Error?e.message:'Microphone unavailable'
      if(e instanceof DOMException&&e.name==='NotAllowedError')return fail('Microphone access is blocked. Allow it and tap the mic to retry.')
      if((e instanceof DOMException&&['SecurityError','OverconstrainedError'].includes(e.name))||
         (e instanceof APIError&&e.status<500))fail(message)
      else recover(message,wake,attempt)
    }
  }
  const setMode=(value:VoiceMode)=>{
    if(value==='Wake word'&&mode!=='Wake word')autoWakeArmed.current=false
    setModeState(value)
  }
  useEffect(()=>{
    if(unavailable||phase!=='Ready'||waiting||!['Wake word','Hands-free'].includes(mode)||autoWakeArmed.current)return
    autoWakeArmed.current=true
    void listen(mode==='Wake word')
  },[mode,unavailable,phase,waiting])
  function speak(text:string,repeat=false,system=false,returnToWake=false){
    stop()
    if(voiceName==='kokoro'&&!system){
      const current=generation.current
      let player:AudioBufferSourceNode|undefined
      const audio=new AudioContext()
      release.current=()=>{player?.stop();void audio.close()}
      setPhase('Speaking')
      const render=async(part:string)=>{
        const row=await api<{wav_base64:string}>('voice/speak',{text:part})
        return audio.decodeAudioData(Uint8Array.from(atob(row.wav_base64),c=>c.charCodeAt(0)).buffer)
      }
      async function play(){
        await audio.resume()
        const chunks=text.match(/[\s\S]{1,260}(?:[.!?]\s+|\s|$)|[\s\S]{1,260}/g)||[]
        if(!chunks[0])return stop()
        let next=render(chunks[0])
        for(let i=0;i<chunks.length;i++){
          const buffer=await next
          if(current!==generation.current)return
          if(i+1<chunks.length){next=render(chunks[i+1]);void next.catch(()=>{})}
          player=audio.createBufferSource();player.buffer=buffer;player.connect(audio.destination)
          await new Promise<void>(resolve=>{player!.onended=()=>resolve();player!.start()})
          if(current!==generation.current)return
        }
        if(returnToWake)void listen(true)
        else if(repeat)void listen(false)
        else stop()
      }
      void play().catch(()=>{if(current===generation.current){
        const camera=narration.current===current,resume=resumeWake.current
        speak(text,repeat,true,returnToWake)
        if(camera){narration.current=generation.current;resumeWake.current=resume}
      }})
      return
    }
    if(!('speechSynthesis' in window))return fail('Speech playback is unavailable in this browser.')
    const id=generation.current
    const utterance=new SpeechSynthesisUtterance(text)
    const voices=speechSynthesis.getVoices()
    const local=voices.filter(v=>v.localService)
    if(!local.length)return fail('No local playback voice available. Check Windows speech settings.')
    utterance.voice=local.find(v=>v.voiceURI===voiceName)??local.find(v=>v.default)??local.find(v=>v.lang.startsWith('en'))??local[0]
    utterance.lang=utterance.voice.lang
    const warm=/^(hello|good |great|done|glad|nice)/i.test(text)
    utterance.rate=warm?1.03:1.01
    utterance.pitch=warm?1.05:.97
    const watchdog=window.setTimeout(()=>{
      if(id!==generation.current)return
      if(repeat||returnToWake)void listen(returnToWake)
      else stop()
    },Math.max(10000,text.length*135+5000))
    utterance.onend=()=>{
      clearTimeout(watchdog)
      if(id!==generation.current)return
      release.current=null
      if(returnToWake)void listen(true)
      else if(repeat)void listen(false)
      else stop()
    }
    utterance.onerror=()=>{
      clearTimeout(watchdog)
      if(id!==generation.current)return
      if(repeat||returnToWake)void listen(returnToWake)
      else fail('Speech playback failed. Check your device voice settings.')
    }
    release.current=()=>{clearTimeout(watchdog);speechSynthesis.cancel()}
    setPhase('Speaking')
    speechSynthesis.speak(utterance)
  }
  useEffect(()=>{
    const synth=window.speechSynthesis
    if(!synth)return
    const update=()=>setVoices(synth.getVoices().filter(v=>v.localService))
    update()
    synth.addEventListener('voiceschanged',update)
    return ()=>synth.removeEventListener('voiceschanged',update)
  },[])
  useEffect(()=>{
    if(!waiting||unavailable)return
    if(task&&task.session_id!==sessionId){stop();return}
    // Recover missed task completion events after the desktop goes to sleep.
    const timer=setInterval(()=>void useApp.getState().refreshTasks(),4000)
    return ()=>clearInterval(timer)
  },[waiting,unavailable,sessionId,task?.session_id])
  useEffect(()=>{
    if(unavailable||!waiting||!task||task.session_id!==sessionId||task.id!==waiting||!['completed','cancelled','failed'].includes(task.state))return
    if(task.state==='completed'&&task.result){
      const natural=task.result.replace(/\x60{3}[\s\S]*?\x60{3}/g,'The code is on screen.').replace(/https?:\/\/\S+/g,'the link on screen').replace(/[*#\x60]/g,'').trim()
      const reply=natural.length>480?natural.slice(0,400).replace(/\s+\S*$/,'')+'. The rest is on screen.':natural
      speak(reply||'The answer is on screen.',mode==='Hands-free'||mode==='Wake word')
    }
    else if(continuous&&task.state==='failed')speak('I couldn’t finish that. Check the task details, or tell me what to try next.',true,true)
    else if(mode==='Hands-free')void listen(false)
    else if(mode==='Wake word')void listen(true)
    else stop()
  },[waiting,task,unavailable])
  useEffect(()=>{
    if(!greeting.current||mode!=='Hands-free'||!startTalk)return
    greeting.current=false
    if(!unavailable)speak('Hello, sir. I’m listening.',true)
  },[startTalk,mode])
  function startConversation(){
    if(unavailable||waiting)return
    stop()
    greeting.current=true
    setMode('Hands-free')
    setStartTalk(n=>n+1)
  }
  const pickVoice=(value:string)=>{setVoiceName(value);localStorage.setItem('jarvis.voice',value)}
  return {mode,setMode,partial,inputs,device,setDevice,phase,meter,listen,speak,stop,voices,voiceName,pickVoice,finish:()=>finish.current?.(),
    analyze,localReply,reading,startConversation,clearReading:()=>setReading(null),
    canNarrate:phase==='Ready'||phase==='Say “Hey Jarvis”',
    narrate:(text:string)=>{
      const wake=phase==='Say “Hey Jarvis”'&&quietWake.current
      if(unavailable||(!wake&&(phase!=='Ready'||release.current)))return false
      speak(text,false,false,wake)
      if(wake)resumeWake.current=()=>void listen(true)
      narration.current=generation.current
      return true
    },
    stopNarration:()=>{
      if(narration.current!==generation.current)return
      const resume=resumeWake.current
      stop()
      const state=useApp.getState()
      if(!document.hidden&&state.connection==='online'&&!state.health?.emergency_stop)resume?.()
    },
    narrating:phase==='Speaking'&&narration.current===generation.current}
}
