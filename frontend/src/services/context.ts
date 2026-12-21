type Source='camera'|'screen'
type Detection={name:string;x:number;y:number;width:number;height:number}
type Scene={objects?:string[];boxes?:Detection[];models:string[];body_detected?:boolean;gesture?:string;inference:string}
let view:{at:number;scene:Scene;changes:string[];changedAt:number;names:string[]}|undefined

export function updateScene(scene?:Scene){
  if(!scene){view=undefined;observe('camera');return}
  const names=[...(scene.objects??[])]
  if(scene.body_detected&&!names.includes('person'))names.push('person')
  let changes:string[]=[]
  if(view&&Date.now()-view.at<8000&&scene.models.includes('objects')&&view.scene.models.includes('objects')){
    const previous=view.names
    for(const name of new Set([...names,...previous])){
      const delta=names.filter(n=>n===name).length-previous.filter(n=>n===name).length
      if(delta)changes.push(name+' '+(delta>0?'appeared':'is no longer detected'))
    }
  }
  const changedAt=changes.length?Date.now():view?.changedAt??0
  if(!changes.length&&view&&Date.now()-changedAt<6000&&scene.models.includes('objects'))changes=view.changes
  view={at:Date.now(),scene,changes,changedAt,names}
}

export function cameraAnswer(question:string){
  const match=/^(how many|where (?:is|are)|can you see|do you see|is there|are there) (?:any |a |an |the |my )?([a-z ]{2,45}?)(?: (?:in|on|through) (?:the |my )?(?:camera|frame|view|scene))?$/.exec(question)
  const change=/^what (?:has )?changed(?: (?:in|on) (?:the |my )?(?:camera|view|frame|scene))?$/.test(question)
  const gesture=/^(?:what gesture (?:am i making|do you see)|what am i doing with my hand)$/.test(question)
  if(!match&&!change&&!gesture)return
  if(match&&/\b(?:tools|tasks|agents|skills|models|files|documents)\b/.test(match[2]))return
  if(!view||Date.now()-view.at>8000)return 'I need a fresh camera frame. Check the live view in Vision.'
  const {scene,names,changes}=view
  if(gesture)return scene.gesture&&scene.gesture!=='None'?'I detect '+scene.gesture.replaceAll('_',' ').toLowerCase()+'.':'I can’t identify a hand gesture in this frame.'
  if(change)return changes.length?changes.join('. ')+'.':cameraDescription()
  const label=match![2].replace(/ (?:can you see|do you see|are there)$/,'').replace(/^(?:people|persons|humans)$/,'person').replace(/^phones?$/,'cell phone')
  const name=names.find(n=>label===n||label===n+'s'||label===n+'es'||label===n.replace(/y$/,'ies'))
  if(!name){
    // Leave unrelated questions to the task router, including “how many tasks”.
    if(!/\b(camera|frame|view|scene)\b/.test(question)&&!['person','cat','dog','cell phone','chair','bottle','car','laptop','book','cup'].includes(label.replace(/s$/,'')))return
    return scene.models.includes('objects')?'I don’t detect '+label+' in the current frame.':'Object detection is unavailable for this frame.'
  }
  const count=names.filter(n=>n===name).length
  const locations=(scene.boxes??[]).filter(box=>box.name===name).map(box=>{
    const x=box.x+box.width/2,y=box.y+box.height/2
    return (y<.33?'upper ':y>.67?'lower ':'')+(x<.33?'left':x>.67?'right':'center')
  })
  const plural=name==='person'?'people':name.endsWith('s')?name+'es':name+'s'
  return 'I see '+count+' '+(count===1?name:plural)+(locations.length?' in the '+new Intl.ListFormat('en').format(locations)+' of the frame':'')+'.'
}
const observations=new Map<Source,{at:number,value:string;description?:string}>()
export function observe(source:Source,value?:unknown){
  const description=value&&typeof value==='object'&&'description' in value&&typeof value.description==='string'?value.description:undefined
  if(value)observations.set(source,{at:Date.now(),value:JSON.stringify(value).slice(0,1000),description})
  else observations.delete(source)
}
export function contextForChat(){
  const recent=Array.from(observations).filter(([,entry])=>Date.now()-entry.at<20000)
  return recent.map(([key,entry])=>key+' '+entry.value).join('\n')||undefined
}
export function cameraDescription(){
  const current=observations.get('camera')
  if(!current?.description||Date.now()-current.at>8000)return 'I don’t have a recent view. Start the camera in Vision and wait for a live update.'
  return current.description
}
