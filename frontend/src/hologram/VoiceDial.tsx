import { lazy, memo, Suspense } from 'react'
import { effectiveProfile, useApp } from '../stores/app'

const NeuralCore=lazy(()=>import('./NeuralCore').then(m=>({default:m.NeuralCore})))

// A closed family of ripples gives the iris depth even without a WebGL context.
function ripple(layer:number){
  const phase=layer/32*Math.PI*2
  return Array.from({length:241},(_,i)=>{
    const a=i*Math.PI/120
    const r=106+13*Math.sin(3*a+phase)+9*Math.cos(5*a-phase)+5*Math.sin(9*a+phase*2)+6*Math.cos(phase)
    return (i?'L':'M')+(r*Math.cos(a)).toFixed(1)+' '+(r*Math.sin(a)).toFixed(1)
  }).join('')+'Z'
}

const Dial=memo(function Dial(){
  return <svg className="dial" viewBox="-250 -250 500 500" fill="none" stroke="currentColor" aria-hidden="true">
    <defs>
      <radialGradient id="blueOrb" cx=".39" cy=".29" r=".72">
        <stop stopColor="#7cd9ff"/><stop offset=".21" stopColor="#258cff"/>
        <stop offset=".52" stopColor="#0842dd"/><stop offset=".78" stopColor="#031460"/>
        <stop offset=".92" stopColor="#125fff"/><stop offset=".98" stopColor="#6ce4ff"/>
        <stop offset="1" stopColor="#2467ff"/>
      </radialGradient>
      <radialGradient id="plasma">
        <stop stopColor="#fff"/><stop offset=".07" stopColor="#c9ffff"/>
        <stop offset=".16" stopColor="#28eaff" stopOpacity=".94"/><stop offset=".35" stopColor="#00b9ff" stopOpacity=".36"/>
        <stop offset=".7" stopColor="#006eff" stopOpacity=".13"/><stop offset="1" stopColor="#007eff" stopOpacity="0"/>
      </radialGradient>
      <linearGradient id="flare"><stop stopColor="#00ddff" stopOpacity="0"/><stop offset=".5" stopColor="white"/><stop offset="1" stopColor="#00ddff" stopOpacity="0"/></linearGradient>
    </defs>
    <circle r="168" fill="url(#blueOrb)" stroke="#94dcff" strokeWidth="1.3"/>
    <circle r="234" opacity=".22" strokeWidth=".6"/>
    <circle r="227" strokeDasharray="1 4.94" strokeWidth="3" opacity=".55"/>
    <g className="spin slow">
      <circle r="219" strokeWidth="1" strokeDasharray="166 6 9 6 42 115" opacity=".7"/>
      <circle r="215" strokeWidth="3" strokeDasharray="52 289 17 92.3"/>
      <circle r="209" strokeWidth=".6" opacity=".4"/>
      {Array.from({length:60},(_,i)=><path key={i} transform={'rotate('+i*6+')'} d={i%5?'M0 -212v5':'M0 -218v15'} strokeWidth={i%5?.6:1.5} opacity={i%5?.5:1}/>)}
    </g>
    <g className="spin reverse" opacity=".58">
      <circle r="193" strokeWidth="10" strokeDasharray="1.2 4.87" opacity=".55"/>
      <circle r="193" strokeWidth="11" strokeDasharray="1.6 4.47" pathLength="1214" stroke="#c4ffff" opacity=".5" style={{clipPath:'polygon(-200px -160px,0 0,200px -90px,200px 160px,0 0,-200px 90px)'}}/>
      <circle r="182" strokeWidth="2.5" strokeDasharray="110 6 9 6 44 111" opacity=".88"/>
      <circle r="176" strokeWidth=".7" strokeDasharray="232 44.46" opacity=".8"/>
      <circle r="170" strokeWidth="3" stroke="#c3eeff" strokeDasharray="23 5 4 5 4 226" transform="rotate(-38)"/>
    </g>
    {[0,90,180,270].map(angle=><g key={angle} transform={'rotate('+angle+')'}>
      <path d="M-5 -244H5L0 -236Z" stroke="none" fill="#b9ffff"/>
      <path d="M-37 -202h18l6 6h26l6-6h18M0 -175v16" opacity=".65"/>
      <path d="M-8 -163L0 -156L8 -163" strokeWidth="2"/>
    </g>)}
    <path d="M-145 -44 A153 153 0 0 1 42 -147" stroke="#c4f3ff" strokeWidth="3" opacity=".7"/>
    <path d="M-131 -57 A144 144 0 0 1 -36 -139" stroke="#e4ffff" opacity=".55"/>
    <g className="spin iris">
      {Array.from({length:32},(_,i)=><path key={i} d={ripple(i)} stroke={i%4?'#00dfff':'#d2ffff'} opacity={i%4?.48:.84} strokeWidth=".85"/>)}
    </g>
    <g className="pulse">
      <circle r="97" fill="url(#plasma)" stroke="none"/>
      <circle r="61" opacity=".5" strokeDasharray="2 3"/>
      <circle r="47" strokeWidth="1.5" strokeDasharray="37 12.22" opacity=".8"/>
      <circle r="42" opacity=".6"/>
      <ellipse rx="220" ry="1.6" fill="url(#flare)" stroke="none"/>
      <circle r="11" fill="#efffff" stroke="white"/>
    </g>
  </svg>
})

const Signal=memo(function Signal(){
  return <div className="signal" aria-hidden="true">{[-1,1].map(side=><div key={side}>
    {Array.from({length:64},(_,i)=>{
      const peak=Math.exp(-(((i-20)/9)**2))+.48*Math.exp(-(((i-43)/6)**2))
      return <i key={i} style={{height:3+peak*(20+60*Math.cos(i*5.3)**2)+6*Math.sin(i)**2,animationDelay:-i*.19+'s'}}/>
    })}
  </div>)}</div>
})

export function VoiceDial({onTalk}:{onTalk:()=>void}){
  useApp(s=>s.resources?.profile)
  useApp(s=>s.preferences.profile)
  const simple=effectiveProfile()==='critical'
  return <div className="visual">
    <Signal/>
    <div className={'dial-shell'+(simple?' critical-core':'')}>
      <Dial/>
      {!simple&&<Suspense fallback={null}><NeuralCore/></Suspense>}
      <button className="orb-talk" onClick={onTalk} aria-label="Start Ultron conversation" title="Ultron · Talk until you say stop"/>
    </div>
  </div>
}
