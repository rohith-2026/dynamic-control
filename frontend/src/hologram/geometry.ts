/** Adapted from aligh993/JARVIS dashboard.html, MIT, Copyright (c) 2026 Ali Ghanbari.
 * Source c52bfaec97dae31ca40828039899b4c43c7816a2. Changes: typed helpers,
 * deterministic rings and normalized dimensions; no simulated telemetry or assets.
 * License: public/licenses/golden-core-MIT.txt.
 */
import * as THREE from 'three'

export function fibonacciSphere(count:number,radius:number):THREE.Vector3[]{
  const points:THREE.Vector3[]=[]
  const goldenAngle=Math.PI*(3-Math.sqrt(5))
  for(let i=0;i<count;i++){
    const y=1-(i/(count-1))*2
    const r=Math.sqrt(1-y*y),theta=goldenAngle*i
    points.push(new THREE.Vector3(Math.cos(theta)*r*radius,y*radius,Math.sin(theta)*r*radius))
  }
  return points
}

export function greatCircle(radius:number,segments:number,index:number):THREE.Vector3[]{
  const pts:THREE.Vector3[]=[]
  for(let i=0;i<=segments;i++){const a=(i/segments)*Math.PI*2;pts.push(new THREE.Vector3(Math.cos(a)*radius,Math.sin(a)*radius,0))}
  const m=new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(index*2.39996,index*.731,index*.417))
  pts.forEach(p=>p.applyMatrix4(m))
  return pts
}
