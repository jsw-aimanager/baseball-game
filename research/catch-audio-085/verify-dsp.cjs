const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync('Catchball-Audio-Lab.html','utf8'), def={master:'32',speed:'105',rpm:'2200',angle:'12',retreat:'1',step:'58',arm:'14',surface:'grass',ending:'pop'},canvas={width:960,height:220,getContext:()=>new Proxy({},{get:()=>()=>{}})};
const elems={}, get=id=>elems[id]||=(id==='wave'?canvas:{value:def[id]||'',checked:id==='wind',addEventListener(){}});
const box={window:{},document:{getElementById:get,querySelectorAll:()=>[]}};
new Function('window','document',html.split('<script>')[1].split('</script>')[0])(box.window,box.document);
const A=box.window.catchAudioLab,s=A.data(), db=x=>x?20*Math.log10(x):null,types=['rally','compare','step','arm','wind','spin','normal','pop','edge','miss'];
const same=(a,b)=>a.L.every((v,i)=>v===b.L[i]&&a.R[i]===b.R[i]);
const peak=(d,a,b)=>{let P=0;for(let i=Math.round(a*d.SR);i<Math.round(b*d.SR);i++)P=Math.max(P,Math.abs(d.L[i]),Math.abs(d.R[i]));return db(P)};
const metrics={};for(const k of types){const z=A.make(k,s), m=A.measure(z);assert(Number.isFinite(m.peak)&&m.peak>0);metrics[k]={peak:db(m.peak),rms:db(m.rms)}}
const timings={};for(const k of ['normal','pop','edge']){const d=A.make(k,s), o=Math.round(d.notes[0].start*d.SR);let total=0,early=0,high=0;for(let i=0;i<4320;i++){let e=d.L[o+i]**2;total+=e;if(i<192)early+=e;high+=(d.L[o+i]-d.L[o+i-1])**2}timings[k]={early4msEnergyFraction:early/total,highFrequencyProxy:high/total}}
const velocities=[20,40,70,105,130,170].map(speed=>{const a={...s,speed};return{speed,E:A.energy(a).E,peak:db(A.measure(A.make('pop',a)).peak)}});
const m=A.make('compare',{...s,matched:true}),matches=m.notes.map(x=>peak(m,x.start,x.start+.30));
const w=A.make('wind',s), wp=w.notes[0].start, early=peak(w,wp+.06,wp+.12), near=peak(w,.95,1.02);
let max=-Infinity;
for(let i=0;i<96;i++){let s2={...s,speed:20+(i*47)%151,rpm:(i*157)%3601,angle:(i*17)%76,retreat:(i%10)/2,arm:2+(i*7)%27,step:1+(i*29)%100,wind:true,spin:true,ending:['pop','normal','edge','miss'][i%4]};let a=A.measure(A.make('rally',s2)); assert(Number.isFinite(a.peak)&&Number.isFinite(a.rms));max=Math.max(max,db(a.peak)||-Infinity)}
assert(max< -6);assert(Math.max(...matches)-Math.min(...matches)<.0001);
assert(velocities.every((v,i)=>!i||v.peak>velocities[i-1].peak));
assert(timings.pop.early4msEnergyFraction>timings.edge.early4msEnergyFraction);
assert(A.measure(A.make('spin',{...s,rpm:0})).peak===0);
assert(A.make('rally',{...s,ending:'miss'}).notes.every(x=>x.E===undefined));
assert(same(A.make('pop',s),A.make('pop',{...s,rpm:0})));
assert(same(A.make('rally',s),A.make('rally',s)));
assert(near>early);
assert(A.measure(A.make('pop',{...s,speed:20,angle:75,retreat:5})).peak===0);
fs.writeFileSync('Catchball-Catch-AB.wav',Buffer.from(A.wav(m,Math.pow(.55,1.42))));
const data={runtime:process.version,noAudioContextOnLoad:A.info().state==='not created',metrics,timings,velocities,matchedPeaks:matches,windEarlyPeak:early,windNearPeak:near,mixSweep:{cases:96,maxPeak:max},checks:['finite/active all layers','levels monotone vs speed under fixed conditions','zero spin silence','miss has no glove impact','catch gain independent of RPM','deterministic','equal peak A/B/C','tapered near fly-by stronger than early segment','zero relative normal impact is silent']};
fs.writeFileSync('verification-dsp.json',JSON.stringify(data,null,2));console.log(JSON.stringify(data,null,2));
