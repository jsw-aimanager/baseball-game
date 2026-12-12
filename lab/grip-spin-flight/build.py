from pathlib import Path
import base64,hashlib
here=Path(__file__).resolve().parent
vendor=here/'vendor'
source=(vendor/'grip-base.html').read_text()
samples=(vendor/'olb3-force.html.part').read_text()
core=(vendor/'physics.html.part').read_text()
print('core SHA-256:',hashlib.sha256(core.encode()).hexdigest())
surface=(vendor/'ball-surface.js').read_text()
for marker,name in [('RELIEF_URI','olb3-relief.png'),('HIDE_URI','hide.png')]:
 assert marker in (here/'flight.js').read_text()
source=source.replace('야구공 그립 실험실','야구공 그립 · 스핀 · 비행 실험실').replace('CATCHBALL / MOTION RESEARCH 01','CATCHBALL LAB / BALL FLIGHT').replace('같은 공을 손 안에서 미세하게 돌리고, 어떤 실밥이 손가락 아래로 오는지 확인해.','실밥 위치를 정하고, 회전축을 고른 다음, 같은 초기조건에서 공이 어떻게 날아가는지 비교해.')
source=source.replace('공만 회전. 비행 회전축·RPM은 이 화면에서 계산하지 않음.','드래그 모드를 바꿔 공만 돌릴 수 있어. 이 자세가 첫 비행 프레임으로 이어져.')
source=source.replace('드래그: 관찰 방향 · 휠: 확대','드래그 모드 선택 · 휠: 확대')
source=source.replace('이 버전은 정적 그립 비교로, 인계·송구·비행은 계산하지 않는다.','손에서 공으로 힘이 전달되는 과정은 계산하지 않는다. 아래에서 직접 입력한 초기조건으로 비행을 계산한다.')
source=source.replace('<div class="layout">','<p class="lab-shortcut"><a href="#flight">↓ 초기조건과 비행으로 이동</a></p><div class="layout">',1)
source=source.replace('<button id="view3"', '<button id="dragBall" aria-pressed="false">공 돌리기</button><button id="view3"',1)
source=source.replace('</style>',(here/'flight.css').read_text()+'</style>',1)
source=source.replace('</main><script', (here/'flight.html').read_text()+'</main>'+samples+core+'<script',1)
pos=source.rindex('window.gripLab={read:data};')
logic=(here/'flight.js').read_text().replace('/*__BALL_SURFACE__*/',surface)
for marker,name in [('RELIEF_URI','olb3-relief.png'),('HIDE_URI','hide.png')]:
 logic=logic.replace(marker,'data:image/png;base64,'+base64.b64encode((vendor/name).read_bytes()).decode())
source=source[:pos]+logic+'\n'+source[pos:]
source=source.replace('Number.isInteger(d.controls?.[k])','Number.isFinite(d.controls?.[k])')
source=source.replace("if(!drag)return;az-=", """if(!drag)return;if($('dragBall').getAttribute('aria-pressed')==='true'){
 const dx=e.clientX-drag[0],dy=e.clientY-drag[1];drag=[e.clientX,e.clientY];
 const cq=camera.quaternion,pos=baseball.quaternion.clone();
 const up=V(0,1,0).applyQuaternion(cq),right=V(1,0,0).applyQuaternion(cq);
 pos.premultiply(new Quaternion().setFromAxisAngle(up,dx*.009)).premultiply(new Quaternion().setFromAxisAngle(right,dy*.009));
 writeGripQuaternion(pos);return
 }az-=""",1)
source=source.replace('function refresh(){inspect();paint()}','function refresh(){inspect();paint();updateSpinPreview()}')
source=source.replace('function paint(){\n skin.visible','function paint(){\n updateGripAxis();skin.visible')
source=source.replace('sync();resize();\n})();','sync();resize();initializeFlight();\n})();')
assert source.count('writeGripQuaternion(pos)')==1 and 'initializeFlight();' in source
(here/'야구공-그립-스핀-비행-실험실.html').write_text(source)
