const fs = require('node:fs');
const vm = require('node:vm');
const [base, lab, out] = process.argv.slice(2);
let game = fs.readFileSync(base, 'utf8');
const source = fs.readFileSync(lab,'utf8').match(/<script>([\s\S]*?)<\/script>/)[1];
const box = {};
vm.runInNewContext(source.slice(source.indexOf('const SR='),source.indexOf('let ctx=null'))+';this.renderClip=make;',box);
const bank = {};
for(const kind of ['step','arm','pop','edge','normal','wind','spin','ground']){
 const d=box.renderClip(kind==='ground'?'step':kind,{speed:120,rpm:2800,angle:0,retreat:0,arm:25,step:82,surface:kind==='ground'?'dirt':'grass'});
 const start=Math.round(d.notes[0].start*d.SR);
 const end=['ground','step'].includes(kind)?start+14400:d.n;
 const pcm=Buffer.alloc((end-start)*2);
 for(let i=start;i<end;i++)pcm.writeInt16LE(Math.round(32767*(d.L[i]+d.R[i])*.5),2*(i-start));
 bank[kind]=pcm.toString('base64');
}
function replace(a,b){if(game.split(a).length!==2)throw Error(a.slice(0,90));game=game.replace(a,()=>b)}

const controls='<details><summary>음향 설정</summary><label>전체 음량 <input type="range" id="foleyVolume" min="0" max="100" value="60"></label><label><input id="foleyMute" type="checkbox">무음</label>'+Object.entries({step:'발 접지',ground:'공 바운드',arm:'팔 스윙',catch:'포구',wind:'접근음',spin:'고회전 연출'}).map(([k,label])=>'<label><input id="foley-'+k+'" type="checkbox" '+(k==='spin'?'':'checked')+'>'+label+'</label>').join('')+'</details>';
replace('<div id="home">','<div id="home">'+controls);
const runtime=`
let audio=null, outputBus=null;
const clips={}, voices=new Set(), samples=${JSON.stringify(bank)};
const foleyControl=id=>document.getElementById(id);
function syncVolume(){if(outputBus)outputBus.gain.value=foleyControl('foleyMute').checked?0:(Number(foleyControl('foleyVolume').value)/100)**1.42}
function setupFoley(){
 for(const s of voices)s.stop(); voices.clear();
 if(!audio){
 audio=new AudioContext();outputBus=audio.createGain();
 const ceiling=audio.createWaveShaper(),curve=new Float32Array(2049);
 for(let i=0;i<curve.length;i++)curve[i]=.5*Math.tanh(2*(2*i/(curve.length-1)-1));
 ceiling.curve=curve;outputBus.connect(ceiling).connect(audio.destination);
 for(const [kind,encoded] of Object.entries(samples)){
 const raw=atob(encoded),clip=audio.createBuffer(1,raw.length/2,48000),dst=clip.getChannelData(0);
 for(let i=0;i<dst.length;i++){const word=raw.charCodeAt(2*i)|(raw.charCodeAt(2*i+1)<<8);dst[i]=(word<<16>>16)/32768}clips[kind]=clip;
 }
 foleyControl('foleyMute').oninput=syncVolume;foleyControl('foleyVolume').oninput=syncVolume;
 }
 syncVolume();audio.resume().catch(()=>{});
}
function playFoley(kind,level,rate=1){
 if(!audio||audio.state!=='running'||outputBus.gain.value===0||!(level>0)||voices.size>=24)return;
 const layer=['edge','pop','normal'].includes(kind)?'catch':kind;
 if(!foleyControl('foley-'+layer).checked)return;
 const s=audio.createBufferSource(),g=audio.createGain();s.buffer=clips[kind];s.playbackRate.value=rate;g.gain.value=Math.min(1,level);
 s.connect(g).connect(outputBus);voices.add(s);s.onended=()=>{voices.delete(s);s.disconnect();g.disconnect()};s.start();
}
`;
replace(game.match(/let audio=null;function impact[^\n]+/)[0],runtime);
replace('audio??=new AudioContext();audio.resume()','setupFoley()');
replace("impact(speed,kind==='edge');","if(contact?.hit&&hand==='glove'){const radial=Math.sqrt(Math.max(0,contact.distance**2-contact.depth**2)),E=.0725*contact.speed**2;playFoley(contact.edge?'edge':radial<.034?'pop':'normal',Math.pow(E/(E+31),.55))}");
replace('startDay(data)}trace.push','startDay(data);playFoley("arm",data.side==="player"?.9:.35)}trace.push');
replace(' return groundGait;',' for(const side of ["L","R"]){const foot=st.feet[side];if(foot){const down=foot.p.y<=.051;if(foot.audioDown===false&&down)playFoley("step",(r===player?1:.4)*Math.min(1,velocity.length()/3+.15));foot.audioDown=down}}\n return groundGait;');
replace('function step(h){sim+=','let heardRelease=-1;\nfunction step(h){if(ticks%16===0&&ball.phase==="flight"&&ball.lastThrower==="partner"&&ball.releaseTick!==heardRelease){const d=ball.p.distanceTo(eye6()),v=ball.v.length();if(v>1&&d<v*.45&&ball.v.dot(eye6().sub(ball.p))>0){heardRelease=ball.releaseTick;playFoley("wind",Math.min(1,v/38),2);const rpm=Math.hypot(...ball.w)*60/(2*Math.PI);if(rpm>800)playFoley("spin",Math.min(1,rpm/2800),2)}}sim+=');
replace('function start(){neckTick','function start(){heardRelease=-1;neckTick');
replace("for(const ev of state.events)log(ev.type,{impactTime:ev.at,axis:ev.axis});","for(const ev of state.events){log(ev.type,{impactTime:ev.at,axis:ev.axis});if(ev.type==='ground'&&ev.incoming[1]<-.8)playFoley('ground',Math.min(.8,-ev.incoming[1]/12),1.7)}");
fs.writeFileSync(out,game);
