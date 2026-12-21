import { useEffect, useRef, useState } from 'react'
import * as THREE from 'three'
import { fibonacciSphere, greatCircle } from './geometry'
import { coreState, effectiveProfile, useApp } from '../stores/app'

export function NeuralCore(){
  const host=useRef<HTMLDivElement>(null),[failed,setFailed]=useState(false)
  useEffect(()=>{
    const element=host.current;if(!element)return
    let renderer:THREE.WebGLRenderer
    try{renderer=new THREE.WebGLRenderer({alpha:true,antialias:false,powerPreference:'low-power'})}catch{setFailed(true);return}
    renderer.setClearColor(0,0);element.appendChild(renderer.domElement)
    const scene=new THREE.Scene(), camera=new THREE.PerspectiveCamera(43,1,.1,100)
    camera.position.z=5.2
    const core=new THREE.Group();scene.add(core)
    const materials:THREE.Material[]=[],geometries:THREE.BufferGeometry[]=[]
    const addLine=(points:THREE.Vector3[],color:number,opacity:number)=>{
      const geo=new THREE.BufferGeometry().setFromPoints(points),mat=new THREE.LineBasicMaterial({color,transparent:true,opacity,depthWrite:false})
      geometries.push(geo);materials.push(mat);const line=new THREE.Line(geo,mat);core.add(line);return line
    }
    const wires=Array.from({length:30},(_,i)=>addLine(greatCircle(.95+(i%5)*.025,96,i),0x28cfff,i%4===0?.36:.12))
    const orbits=[1.35,1.52,1.7].map((r,i)=>{const ring=addLine(greatCircle(r,150,i+30),i===1?0x4bc0d1:0x45f8ff,.3);return ring})
    const nodes=fibonacciSphere(100,1.03),links:number[]=[]
    nodes.forEach((p,i)=>nodes.slice(i+1).forEach(q=>{if(p.distanceTo(q)<.42)links.push(p.x,p.y,p.z,q.x,q.y,q.z)}))
    const networkGeo=new THREE.BufferGeometry();networkGeo.setAttribute('position',new THREE.Float32BufferAttribute(links,3))
    const networkMat=new THREE.LineBasicMaterial({color:0x67eaff,transparent:true,opacity:.2})
    core.add(new THREE.LineSegments(networkGeo,networkMat));geometries.push(networkGeo);materials.push(networkMat)
    const nodeGeo=new THREE.BufferGeometry().setFromPoints(nodes)
    const nodeMat=new THREE.PointsMaterial({color:0xb6ffff,size:.025,transparent:true,opacity:.9,depthWrite:false})
    core.add(new THREE.Points(nodeGeo,nodeMat));geometries.push(nodeGeo);materials.push(nodeMat)
    const particles=fibonacciSphere(460,1).map((p,i)=>p.multiplyScalar(.18+(i%37)/37*.75))
    const particleGeo=new THREE.BufferGeometry().setFromPoints(particles)
    const particleMat=new THREE.PointsMaterial({color:0x64ffff,size:.012,transparent:true,opacity:.45,depthWrite:false})
    const cloud=new THREE.Points(particleGeo,particleMat);core.add(cloud);geometries.push(particleGeo);materials.push(particleMat)
    const sphereGeo=new THREE.SphereGeometry(.54,32,24)
    const sphereMat=new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{color:{value:new THREE.Color('#25ddff')}},
      vertexShader:'varying vec3 vN; varying vec3 vV; void main(){vec4 p=modelViewMatrix*vec4(position,1.);vN=normalize(normalMatrix*normal);vV=normalize(-p.xyz);gl_Position=projectionMatrix*p;}',
      fragmentShader:'uniform vec3 color; varying vec3 vN; varying vec3 vV; void main(){float edge=pow(1.-abs(dot(vN,vV)),2.8);gl_FragColor=vec4(color,edge*.18);}'})
    core.add(new THREE.Mesh(sphereGeo,sphereMat));geometries.push(sphereGeo);materials.push(sphereMat)
    const resize=()=>{const w=element.clientWidth,h=element.clientHeight;renderer.setSize(w,h);camera.aspect=w/Math.max(1,h);camera.updateProjectionMatrix()}
    const observer=new ResizeObserver(resize);observer.observe(element);resize()
    let dragging=false,lastX=0,lastY=0,targetX=.22,targetY=0,frame=0,last=0,stopped=false
    const down=(e:PointerEvent)=>{dragging=true;lastX=e.clientX;lastY=e.clientY;element.setPointerCapture(e.pointerId)}
    const move=(e:PointerEvent)=>{if(!dragging)return;targetY+=(e.clientX-lastX)*.006;targetX=Math.max(-1,Math.min(1,targetX+(e.clientY-lastY)*.006));lastX=e.clientX;lastY=e.clientY}
    const up=()=>{dragging=false}
    const key=(e:KeyboardEvent)=>{if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)){e.preventDefault();targetY+=e.key==='ArrowLeft'?-.15:e.key==='ArrowRight'?.15:0;targetX+=e.key==='ArrowUp'?-.15:e.key==='ArrowDown'?.15:0}}
    element.addEventListener('pointerdown',down);element.addEventListener('pointermove',move);element.addEventListener('pointerup',up);element.addEventListener('pointercancel',up);element.addEventListener('keydown',key)
    const animate=(now:number)=>{
      if(stopped)return
      frame=requestAnimationFrame(animate)
      if(document.hidden)return
      const s=useApp.getState(),profile=effectiveProfile(),state=coreState(s)
      const fps=profile==='critical'?5:profile==='low'?15:profile==='balanced'?30:60
      if(now-last<1000/fps)return
      const dt=Math.min((now-last)/1000,.1);last=now
      const ratio=profile==='high'?Math.min(devicePixelRatio,1.5):1
      if(renderer.getPixelRatio()!==ratio)renderer.setPixelRatio(ratio)
      const live=['planning','processing','executing'].includes(state)
      if(!s.preferences.reducedMotion&&!dragging&&profile!=='critical')targetY+=dt*(live?.22:.025)
      core.rotation.x+=(targetX-core.rotation.x)*.16;core.rotation.y+=(targetY-core.rotation.y)*.16
      wires.forEach((wire,i)=>wire.visible=profile!=='critical'&&i<(profile==='low'?14:30))
      cloud.visible=profile!=='critical';particleGeo.setDrawRange(0,profile==='low'?120:460)
      const tint=state==='offline'?0x4c8691:state==='error'?0xca8054:0xb6ffff
      nodeMat.color.setHex(tint);networkMat.opacity=live?.34:.16
      if(!s.preferences.reducedMotion&&profile!=='critical')orbits.forEach((r,i)=>r.rotation.z+=dt*(i%2?-1:1)*(state==='executing'?.22:.035))
      renderer.render(scene,camera)
    }
    frame=requestAnimationFrame(animate)
    return()=>{stopped=true;cancelAnimationFrame(frame);observer.disconnect();element.removeEventListener('pointerdown',down);element.removeEventListener('pointermove',move);element.removeEventListener('pointerup',up);element.removeEventListener('pointercancel',up);element.removeEventListener('keydown',key);geometries.forEach(g=>g.dispose());materials.forEach(m=>m.dispose());renderer.dispose();renderer.domElement.remove()}
  },[])
  return <div ref={host} className="neural-core" tabIndex={0} role="img" aria-label="Interactive cyan neural core. Drag or use arrow keys to rotate.">{failed&&<span className="sr-only">3D rendering unavailable</span>}</div>
}
