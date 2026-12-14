
const optionDay=document.createElement('label');
optionDay.innerHTML='투구 정보 (H)<select id="stat-mode"><option value="basic">기본</option><option value="detail">상세</option><option value="off">숨기기</option></select>';
cfg.append(optionDay);
const modeDay=optionDay.querySelector('select');
const corner=document.createElement('div');corner.id='cornerDay';
corner.innerHTML='<div><b></b><strong></strong><small>km/h</small><span></span></div><section><p></p></section>';
document.body.append(corner);corner.querySelector('section').append(pitchReadouts);
const [whoDay,kmDay,,rpmDay]=corner.firstChild.children;
const extraDay=corner.querySelector('p');
const cssDay=document.createElement('style');
cssDay.textContent=`
#cornerDay{position:fixed;width:max-content;right:2.1%;top:3%;max-width:95vw;pointer-events:none;z-index:22;background:rgba(12,24,35,.92);color:white;font:600 12px/1.35 system-ui;font-variant-numeric:tabular-nums}
#cornerDay.lowDay{right:auto;left:2.1%}#cornerDay>div{display:flex;align-items:baseline;padding:4px 10px;gap:5px;border-left:3px solid #d2ad76}
#cornerDay b{margin-right:auto;color:#e7ecf2}#cornerDay strong{font-size:22px;text-align:right;min-width:3em;line-height:1.15}#cornerDay small{color:#c6ced4}
#cornerDay span{font-size:11px}#cornerDay>div>span{border-left:1px solid #68727c;padding-left:8px;margin-left:4px}
#cornerDay section{min-width:min(316px,93vw)}#cornerDay p{margin:0;padding:6px 9px;background:#263643}
#cornerDay #pitch-readouts{background:none!important;border:0;border-radius:0}
body:not([data-catchball-view=play]) #cornerDay,#release-callout,body[data-catchball-view=play] header,body[data-catchball-view=play] footer,body.cleanDay #cornerDay,body.cleanDay #field083,body.cleanDay #editGrip,body.cleanDay #throwPowerPanel{display:none!important}
#field083{border:0;border-radius:0;background:#101f2cd9;font-size:12px;padding:6px 10px}#field083 small{display:none}
#editGrip{border:1px solid #819298!important;background:#172737!important;border-radius:2px!important}#menu #startBtn,#menu #resumeBtn{background:#f0eee6!important;color:#162638!important}#menu article>small{color:#e1d9ca!important}
`;
document.head.append(cssDay);
function setDay(){document.body.classList.toggle('cleanDay',modeDay.value==='off');corner.lastChild.hidden=modeDay.value!=='detail';try{localStorage.setItem('catch083.stats',modeDay.value)}catch{}}
try{let v=localStorage.getItem('catch083.stats');if(['basic','detail','off'].includes(v))modeDay.value=v}catch{}
modeDay.onchange=setDay;setDay();
addEventListener('keydown',e=>{if(menuState==='play'&&e.code==='KeyH'&&!e.repeat){modeDay.selectedIndex=(modeDay.selectedIndex+1)%3;setDay()}});
let liveDay=null,readAt=-1;
function startDay(data){
 liveDay={side:data.side,speed:(Math.hypot(...data.v)*3.6).toFixed(1),rpm:Math.round(Math.hypot(...data.w)*30/Math.PI),ended:false};
 readAt=-1;sampleDay(true);
}
function sampleDay(force=false){
 const r=liveDay;if(!r||r.ended||(!force&&sim<readAt))return;
 readAt=sim+80;
 r.kmh=(ball.v.length()*3.6).toFixed(1);r.current=Math.round(Math.hypot(...ball.w)*30/Math.PI);
 r.info=readSpin(arr(ball.v),ball.w,ball.params.wind);
}
function endDay(){if(liveDay&&!liveDay.ended){sampleDay(true);liveDay.ended=true}}
function statsDay(){
 corner.classList.toggle('lowDay',cameraLook>.45);corner.hidden=inspect||!liveDay;if(corner.hidden)return;
 const r=liveDay;
 function put(el,str){if(el.textContent!==str)el.textContent=str}
 put(whoDay,(r.side==='partner'?'상대':'나')+(r.ended?' · 종료':' · 현재'));
 put(kmDay,r.kmh);put(rpmDay,'초기 '+r.speed+' km/h  ·  '+r.rpm+' RPM');
 put(extraDay,(r.ended?'최종 ':'현재 ')+r.current+' RPM　축 '+r.info.axis+'　효율 '+r.info.eff);
}
