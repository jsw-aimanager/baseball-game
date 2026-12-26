// Run node slip-audit.mjs in research/support3d08/slip. Reads archived data only.
import {readFileSync} from 'node:fs'
const read=n=>JSON.parse(readFileSync(new URL('../../support3d07/'+n+'.json',import.meta.url),'utf8'))
const evidence={
 source:'https://doi.org/10.1038/s41598-025-93632-y Fig 6, Methods, limitations. Six pitchers targeting 130 km/h, four-seam. No individual trial data used.',
 paper:'2000 fps, 36 frames. Euler alignment of P1 with outline center P0, fourth order zero-lag 180 Hz Butterworth on transformed coordinates. Ball angular velocity = average of derivatives of two diagonal angles across P2-P5. Index angular velocity = derivative of polar angle of fixed fingertip mark relative to P1 in corrected XY. Signed integral 37 mm * integral(omega_fc - omega_ball) dt in rad/s and seconds from -8 ms to visual departure from index and middle. Thumb departure approximate. No axial slip, no middle measurement.',
 baseline:'d64a9ea8c44c43e1f6f84bf87f77281157689ecc. dynamics/index.html nearest, events, run. D02 R=36.6 mm. Integral of norm of 3D tangential relative material velocity at changing nearest contact while loaded including compliant stick. First empty sample confirmed by >=2 ms and clearance tests. 3D08 fibre.py static normal indentation has no such trajectory.',
 limits:'capacity.json has no fixed skin mark, P0-P5, camera, visual release or tangential velocity trace. r is a ball moment arm. effort.json contains coarse aggregate paths only. No marker substitution. No pitch replay. Positive undeformed gap with load is model shell dependence, not measured deformation. Impulse fractions cannot be used to apportion slip. All intervals clipped to final 8 ms and half open. Coarse full windows from effort.json establish recontact across window boundary. Fine prior history unavailable.'
}
function audit(data,e){
 return {evidence,coarseMiddleContact_ms:e.result.fingers.Middle.windows_s.map(pair=>pair.map(t=>+(1000*(t-e.result.release_s)).toFixed(6))),archiveSpeed_kmh:3.6*e.diagnostic.speed,thumbEndRelative_ms:1000*(e.result.fingers.Thumb.windows_s.at(-1)[1]-e.result.release_s),conditions:data.map(a=>{
 const {dt,trace,traceColumns}=a,w=a.windows[0],n=w.steps
 if(Math.abs(dt*n-.008)>1e-12||traceColumns.join()!=='s,finger,gap_m,N,r_m,Ft_N,tau_Nm')throw Error('schema')
 const ms=i=>+(1000*dt*(i-n)).toFixed(6)
 const fingers=['Index','Middle'].map(id=>{
 const rows=Array(n).fill(null)
 for(const c of trace.filter(c=>c[1]===id)){
 const i=Math.round((c[0]-w.start)/dt)
 if(i<0||i>=n||rows[i]||Math.abs(w.start+i*dt-c[0])>1e-10||c[3]<=0)throw Error('sample')
 rows[i]=c
 }
 function spans(pred){
 const groups=[]
 rows.forEach((c,i)=>{if(c&&pred(c)){if(groups.at(-1)?.[1]===i)groups.at(-1)[1]++;else groups.push([i,i+1])}})
 return groups.map(g=>g.map(ms))
 }
 const load=spans(()=>true),surface=spans(c=>c[2]<=0)
 const impulse=pred=>rows.reduce((s,c)=>s+(c&&pred(c)?c[3]*dt:0),0)
 const total=impulse(()=>true),shell=impulse(c=>c[2]>0)
 const saved=dt===e.result.dt?e.result.fingers[id].last8ms:null
 if(saved&&Math.abs(saved.normalImpulse_Ns-total)>1e-10)throw Error('archive mismatch')
 return {id,load_ms:load,nonpositiveGapLoaded_ms:surface,positiveGapLoaded_ms:spans(c=>c[2]>0),offThenOnAfterFirstLoadedSample:Math.max(0,load.length-1),normalImpulse_Ns:total,positiveGapShare:shell/total,archivedPath_mm:saved?.relativePath_mm??null,markerSlip_mm:null,difference_mm:null}
 })
 return {dt_ms:dt*1000,reference_s:w.end,traceColumns,fingers}
 })}
}
console.log(JSON.stringify(audit(read('capacity'),read('effort')),null,2))
