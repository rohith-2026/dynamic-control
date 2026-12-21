import { test, expect } from '@playwright/test'
import { execFileSync } from 'node:child_process'
import path from 'node:path'

const root=path.resolve(process.cwd(),'..')
const python=path.join(root,'.venv','Scripts','python.exe')

test.afterEach(async({page})=>{
  if(!page.isClosed()&&await page.locator('.app-shell').count()){
    await page.evaluate(()=>fetch('/api/logout',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'}).then(r=>r.ok))
  }
})

test('protected launch reaches connected holographic command center and real telemetry',async({page})=>{
  const launch=JSON.parse(execFileSync(python,['-m','bridge.desktop','--url'],{cwd:root,encoding:'utf-8'}))
  await page.goto(launch.url)
  await expect(page.getByText('SYSTEM CONNECTED')).toBeVisible({timeout:20000})
  await expect(page.getByText('SYSTEM TELEMETRY')).toBeVisible()
  await expect(page.getByText('J.A.R.V.I.S.')).toBeVisible()
  await expect(page.locator('canvas, .critical-core').first()).toBeVisible()
  await page.screenshot({path:path.join(root,'data','ui-command-center.png'),fullPage:true})
  await page.getByRole('button',{name:'Model registry'}).click()
  await expect(page.getByText('One router. The right model.')).toBeVisible()
  await expect(page.locator('tbody tr').first()).toBeVisible()
  await expect(page.locator('[data-engine=openrouter]')).toBeVisible()
  await page.getByRole('button',{name:'Cloud',exact:true}).click()
  await page.getByLabel('Search models').fill('openrouter')
  await expect(page.locator('tbody tr').first()).toContainText('openrouter')
  await page.getByRole('button',{name:'Security & permissions'}).click()
  await expect(page.getByRole('group',{name:'Quick desktop controls'})).toBeVisible()
  await expect(page.locator('.modes-grid button')).toHaveCount(6)
  await expect(page.locator('.modes-grid').getByText('Adaptive',{exact:true})).toBeVisible()
  await expect(page.getByRole('heading',{name:/Internet access/})).toBeVisible()
  await expect(page.getByRole('button',{name:'Manage keys'})).toBeVisible()
  await expect(page.getByText('system resources')).toBeVisible()
  await expect(page.getByText('model inventory')).toBeVisible()
  await page.getByLabel('Filter tools').fill('web search')
  await expect(page.locator('.permissions-list strong').first()).toContainText('web search')
  for(const width of [1280,390]){
    await page.setViewportSize({width,height:820})
    for(const name of ['Settings','Vision','Local knowledge','Conversation history','Operations','System diagnostics','Security & permissions','Model registry']){
      await page.getByRole('button',{name,exact:true}).click()
      const main=page.locator('main.detail-page')
      await expect(main.locator('h1:visible')).toHaveCount(1)
      expect(await main.evaluate(m=>m.scrollWidth-m.clientWidth),name).toBe(0)
    }
  }
})

test('dropped images scan locally and invalid files stay local',async({page})=>{
  const launch=JSON.parse(execFileSync(python,['-m','bridge.desktop','--url'],{cwd:root,encoding:'utf-8'}))
  await page.goto(launch.url)
  await expect(page.getByText('SYSTEM CONNECTED')).toBeVisible({timeout:20000})
  const requests:boolean[]=[]
  await page.route('**/api/vision/analyze',route=>{
    const payload=route.request().postDataJSON()
    requests.push(payload.allow_cloud)
    expect(payload.image_base64.startsWith('/9j/')).toBeTruthy()
    return route.fulfill({json:{model:'Local fixture',answer:payload.scan?'Detected sample.':'Detail.',
      boxes:[{name:'sample',score:.93,x:.05,y:.25,width:.6,height:.6}]}})
  })
  const transfer=await page.evaluateHandle(async()=>{
    const canvas=document.createElement('canvas')
    canvas.getContext('2d')!.fillRect(20,20,60,60)
    const blob=await new Promise<Blob>(resolve=>canvas.toBlob(value=>resolve(value!)))
    const dt=new DataTransfer()
    dt.items.add(new File([blob],'example.png',{type:blob.type}))
    return dt
  })
  const input=page.locator('#command-input')
  await input.dispatchEvent('dragover',{dataTransfer:transfer})
  await expect(page.locator('.file-veil')).toBeVisible()
  await input.dispatchEvent('drop',{dataTransfer:transfer})
  await expect(page.getByText('Detected sample.')).toBeVisible()
  await expect(page.locator('.scan-box')).toHaveText('sample 93%')
  await page.getByRole('button',{name:'Analyze on device'}).click()
  await expect(page.getByText('Detail.',{exact:true})).toBeVisible()
  await page.getByRole('button',{name:'Clear image'}).click()
  await expect(page.locator('.scan-box')).toHaveCount(0)
  await page.locator('#vision-file').setInputFiles({name:'bad.png',mimeType:'image/png',buffer:Buffer.from('invalid')})
  await expect(page.getByText(/could not be opened/)).toBeVisible()
  expect(requests).toEqual([false,false])
})

test('direct browser navigation stays locked',async({page})=>{
  await page.goto('http://127.0.0.1:8765/')
  await expect(page.getByText('Secure by design.')).toBeVisible({timeout:20000})
  await expect(page.getByText('SYSTEM CONNECTED')).toHaveCount(0)
})

test('Operations shows live model, plan, verification and failure in order',async({page})=>{
  await page.route('**/api/tasks/overview',route=>route.fulfill({json:{
    tasks:[{id:'trace',session_id:'demo',state:'running',description:'Find font size',created_at:1700000000}],
    counts:{total:1,active:1,pending:0,approval:0,completed:0,failed:0,cancelled:0},approvals:[]}}))
  await page.route('**/api/events?recent=true',route=>{
    const events=[['desktop.progress',{reason:'Plan next navigation step'}],
      ['model.started',{model:'Nemotron 550B'}],['desktop.verified',{reason:'Settings opened'}],
      ['desktop.unverified',{reason:'Target changed'}]] as const
    const body=events.map(([type,payload],i)=>{
      const row={id:i+1,task_id:'trace',type,created_at:1700000000+i,payload:JSON.stringify(payload)}
      return 'id: '+row.id+'\nevent: '+type+'\ndata: '+JSON.stringify(row)+'\n\n'
    }).join('')
    return route.fulfill({contentType:'text/event-stream',body})
  })
  const launch=JSON.parse(execFileSync(python,['-m','bridge.desktop','--url'],{cwd:root,encoding:'utf-8'}))
  await page.goto(launch.url)
  await page.getByRole('button',{name:'Operations',exact:true}).click()
  await expect(page.locator('.activity-trace li span')).toHaveText([
    'Plan next navigation step','Thinking with Nemotron 550B','Verified · Settings opened','Could not verify · Target changed'])
})

test('Operations resumes only verified checkpoints',async({page})=>{
  let resumed=false
  const entries=['safe','uncertain'].map((id,i)=>({id,session_id:id,state:'failed',description:id,
    created_at:1700000000,completed_at:1700000001,steps_done:1,step_count:3,uncertain_step:i}))
  await page.route('**/api/tasks/overview',route=>route.fulfill({json:{tasks:entries,
    counts:{total:2,failed:2,active:0,pending:0,approval:0,completed:0,cancelled:0},approvals:[]}}))
  await page.route('**/api/tasks/*/resume',route=>{
    expect(route.request().url()).toMatch(/\/safe\/resume$/)
    expect(route.request().method()).toBe('POST')
    resumed=true
    entries[0].state='pending'
    return route.fulfill({json:entries[0],status:202})
  })
  const launch=JSON.parse(execFileSync(python,['-m','bridge.desktop','--url'],{cwd:root,encoding:'utf-8'}))
  await page.goto(launch.url)
  await page.getByRole('button',{name:'Operations',exact:true}).click()
  const resume=page.getByRole('button',{name:'Resume from step 2'})
  await expect(resume).toHaveCount(1)
  await expect(page.getByText('Check the last action before retrying.')).toBeVisible()
  await resume.click()
  await expect(resume).toHaveCount(0)
  expect(resumed).toBe(true)
})

test('local camera questions and continued voice after a temporary failure',async({page})=>{
  await page.addInitScript(()=>{
    const audio=new AudioContext()
    const canvas=document.createElement('canvas')
    canvas.width=320;canvas.height=240
    const graphics=canvas.getContext('2d')!
    setInterval(()=>graphics.fillRect(0,0,320,240),100)
    let audioCount=0
    Object.defineProperty(navigator.mediaDevices,'getUserMedia',{value:async(args:MediaStreamConstraints)=>{
      if(args.video)return canvas.captureStream(10)
      if(!audioCount++)throw new DOMException('busy','NotReadableError')
      await audio.resume()
      const track=audio.createMediaStreamDestination(),tone=audio.createOscillator()
      tone.connect(track)
      tone.start(audio.currentTime+.25);tone.stop(audio.currentTime+.65)
      return track.stream
    }})
    const synth=Object.assign(new EventTarget(),{
      getVoices:()=>[{name:'Local',localService:true,default:true,lang:'en',voiceURI:'mock'}],
      speak:(u:SpeechSynthesisUtterance)=>setTimeout(()=>u.onend?.call(u,new Event('end') as SpeechSynthesisEvent),60),
      cancel:()=>{}
    })
    Object.defineProperty(window,'speechSynthesis',{value:synth})
    Object.defineProperty(window,'SpeechSynthesisUtterance',{value:class {text:string;constructor(text:string){this.text=text}}})
  })
  let connections=0
  await page.routeWebSocket('**/api/camera',ws=>{
    connections++
    ws.onMessage(()=>{
      if(connections===1){ws.close({code:1011});return}
      ws.send(JSON.stringify({brightness:75,objects:['cat','cat'],boxes:[
        {name:'cat',score:.9,x:.05,y:.4,width:.25,height:.3},
        {name:'cat',score:.8,x:.71,y:.45,width:.26,height:.3}],
        interval_ms:500,models:['objects'],limits:[],inference:'Little visible change'}))
    })
  })
  const words=['how many cats','where are the cats','stop listening']
  await page.route('**/api/voice/transcribe',route=>route.fulfill({json:{text:route.request().postDataJSON().partial?'':words.shift()}}))
  const launch=JSON.parse(execFileSync(python,['-m','bridge.desktop','--url'],{cwd:root,encoding:'utf-8'}))
  await page.goto(launch.url)
  await expect(page.getByText('SYSTEM CONNECTED')).toBeVisible({timeout:15000})
  await page.getByRole('button',{name:'Vision',exact:true}).click()
  await page.getByRole('button',{name:'Use camera',exact:true}).click()
  await expect(page.locator('.object-box')).toHaveCount(2,{timeout:8000})
  expect(connections).toBe(2)
  await page.getByRole('button',{name:'Command center',exact:true}).click()
  const composer=page.locator('#command-input')
  await composer.fill('Where are the cats?');await composer.press('Enter')
  await expect(page.locator('.messages')).toContainText('2 cats in the left and right')
  await page.evaluate(()=>window.dispatchEvent(new Event('jarvis-talk')))
  await expect.poll(()=>words.length,{timeout:14000}).toBe(0)
  await expect(page.locator('.command-layout')).toHaveAttribute('data-phase','Ready')
  await page.getByRole('button',{name:'Vision',exact:true}).click()
  await page.getByRole('button',{name:'Stop camera',exact:true}).click()
  await expect(page.locator('.object-box')).toHaveCount(0)
})
