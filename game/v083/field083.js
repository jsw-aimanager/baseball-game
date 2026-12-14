let last083=null,lastView083='',lastText083='';
const fieldCSS=document.createElement('style');
fieldCSS.textContent=`
#menu article{background:linear-gradient(138deg,#102f39fa,#091b28fa)!important;border:1px solid #82c5bf55!important;border-top:4px solid #69e0be!important;border-radius:12px!important;box-shadow:0 18px 70px #05121877}
#menu article>small{color:#77ead0!important;letter-spacing:.15em}
#menu #startBtn,#menu #resumeBtn{background:#86edcc!important;color:#082932!important;font-weight:850}
#menu button{border-radius:5px!important}
#menu button:focus-visible{outline:2px solid #ffd486;outline-offset:2px}
#menu #home p{font:14px/1.75 system-ui;color:#d8ecea;margin:0 0 20px}
#scorebug,#pitch-readouts{border-radius:6px;background:#071e2ded!important}
#field083{position:fixed;left:3%;bottom:5%;z-index:10;background:#081d2eef;border-left:4px solid #80edd0;color:white;padding:10px 16px;pointer-events:none;border-radius:0 6px 6px 0;font:600 clamp(12px,1.3vw,16px)/1.4 system-ui;max-width:85vw}
#field083 small{color:#89efcd;font:800 11px system-ui;letter-spacing:.1em;display:block;margin-bottom:3px}
@media(max-width:650px){#field083{bottom:2%;padding:6px 9px;max-width:58vw}#field083 small{display:none}}
`;
document.head.append(fieldCSS);
document.querySelector('#home').insertAdjacentHTML('afterbegin','<p>상대를 보고 서면 공이 옵니다.<br>글러브로 받은 뒤 왼쪽 버튼을 누르고 놓아 던지세요.</p>');
const hud=document.createElement('div');hud.id='field083';hud.hidden=true;
hud.innerHTML='<small></small><span></span>';document.body.append(hud);
const fullBtn=document.createElement('button');fullBtn.textContent='전체 화면 전환';
fullBtn.onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{fullBtn.textContent='브라우저에서 F11을 눌러 주세요'}};
document.querySelector('#pausePanel').append(fullBtn);
const report=document.createElement('p'),compare=document.createElement('button');
compare.textContent='직전 송구의 실밥 효과 비교';
compare.onclick=()=>{
 if(!last083){report.textContent='송구 후 일시정지에서 확인하세요.';return}
 const {v,q,w,params,side}=last083;
 const sample=seamOn=>{
  const p={...params,angularVelocity:w,seamOn,sswMode:seamOn?params.sswMode:'legacy'};
  const r=BallPhysics.forces(v,q,p);
  return [r.drag,r.magnus,r.seam].map(f=>Math.hypot(...f).toFixed(3)).join(' / ');
 };
 report.textContent=(side==='player'?'내':'상대')+' 릴리스 순간 · 항력 / 마그누스 / 실밥 (N)　'+params.aeroModel+'　'+sample(true)+'　실밥 OFF　'+sample(false)+'　모델 계산값';
};
aeroPanel.append(compare,report);
function hud083(){
 const hide=menuState!=='play'||inspect;
 if(hud.hidden!==hide)hud.hidden=hide;
 if(hide)return;
 const mine=ball.owner==='player',act=actors.player.action;
 const loose=!ball.owner&&(ball.phase==='rest'||ball.phase==='rolling'||(ball.lastThrower==='partner'&&ball.p.z>player.root.position.z+.5));
 const text=mine?(act?(act.kind==='extract'?'맨손으로 인계 중':'송구 준비'):charge?'버튼을 놓으면 송구':(ball.attachment==='bare'?'맨손 보유':'글러브 보유')+'　·　좌클릭을 누르고 놓기'):
 ball.owner==='partner'?(actors.partner.action?'상대 송구 준비':'상대를 보고 멈추세요'):
 loose?(pick?'회수 시도 중':'공에 다가가 E 글러브 / Q 맨손'):
 ball.lastThrower==='partner'?'받기　·　가까워지면 Shift':'송구 중';
 const tag='FIELD CLUB　/　'+(last083?(last083.params.preset==='two'?'2심':'4심')+'　·　'+last083.params.aeroModel:'CATCHBALL');
 if(lastText083!==text+tag){hud.firstChild.textContent=tag;hud.lastChild.textContent=text;lastText083=text+tag}
}
