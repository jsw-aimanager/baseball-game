const sources={
 catch:['0e56a729265e5ffed616433ae929bab1aaea7bd9/research/catch-audio-085/pickup/qa-fixed/Catchball-0.8.5-Q-audio-pause.html','17241af5ef2da9c4fda0290979dec7f92c9c33b3443872059daa7a9b3f29ba98'],
 pitch:['ece00acc79fe1c0051f26807b8bee16ff78a4ed8/bullpen-pitching/Bullpen-0.1.3.1-L9H29-3D.html','cb3db6f85d41ca01c851a9aeef76fbe2a0d6eb8b5527bb10a00b4945008917ab']
}
// One verified source buffer only. Never prepare a rig or GPU on approach.
let slot
export function approach(kind){
 if(slot?.kind===kind)return
 slot?.controller.abort();slot=null
 if(!kind)return
 const controller=new AbortController(),job=slot={kind,controller}
 job.ready=(async()=>{
  const [path,digest]=sources[kind]
  const res=await fetch('https://raw.githubusercontent.com/jsw-aimanager/baseball-game/'+path,{signal:controller.signal})
  if(!res.ok)throw Error('훈련 파일 HTTP '+res.status)
  const bytes=await res.arrayBuffer()
  if(bytes.byteLength>16*1024*1024)throw Error('훈련 파일 크기 초과')
  const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),n=>n.toString(16).padStart(2,'0')).join('')
  if(hash!==digest)throw Error('훈련 원본 검증 실패')
  return bytes
 })()
 // Parse only one nearby source. No scene, worker or audio instance until F.
 job.ready.then(async bytes=>{
   if(slot!==job)return
   const {prepare}=await import('./runtime.js')
   if(slot===job)await prepare(kind,bytes)
 }).catch(()=>{})
 job.ready.catch(()=>{if(slot===job)slot=null})
}
export async function take(kind,signal){
 approach(kind)
 const job=slot,stop=()=>{if(job===slot)approach(null)}
 signal.addEventListener('abort',stop,{once:true})
 try{return await job.ready}finally{signal.removeEventListener('abort',stop)}
}