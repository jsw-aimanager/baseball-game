from pathlib import Path
import base64,hashlib,json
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
source=source.replace('</main><script', (here/'flight.html').read_text()+'</main>'+samples+core+'<script>'+(here/'release-contact.js').read_text()+'</script><script',1)
pos=source.rindex('window.gripLab={read:data};')
logic=(here/'flight.js').read_text().replace('/*__BALL_SURFACE__*/',surface).replace('/*__FIELD_VIEW__*/',(here/'field-view.js').read_text())
logic=logic.replace('/*__AERO_AUDIT__*/',(here/'aero-audit.js').read_text())
logic=logic.replace('/*__RELEASE_UI__*/',(here/'release-ui.js').read_text())
fit=json.loads((here/'contact-fit-test.json').read_text())
factory={k:dict(controls=v['controls'],contactFitBends=v['detail'],ballCenterHandM=v['after']['center']) for k,v in fit.items() if v['ok']}
logic+='\n'+(here/'contact-fit.js').read_text()+'\nconst fittedPresets='+json.dumps(factory,separators=(',',':'))+';\nfunction applyFactory(name){const d=fittedPresets[name];Object.assign(active,d.controls);contactFit.center.restore(d)}'

source=source.replace('window.gripLab={read:data};','window.gripLab={read:data,contactFit};')
for marker,name in [('RELIEF_URI','olb3-relief.png'),('HIDE_URI','hide.png')]:
 logic=logic.replace(marker,'data:image/png;base64,'+base64.b64encode((vendor/name).read_bytes()).decode())
source=source[:pos]+logic+'\n'+source[pos:]
source=source.replace('손에서 공으로 힘이 전달되는 과정은 계산하지 않는다. 아래에서 직접 입력한 초기조건으로 비행을 계산한다.','기본 모드는 직접 입력한 초기조건을 사용한다. 손가락 힘 실험은 접촉 위치와 입력한 힘으로 릴리스 변화를 비교하며, 실제 송구의 손·공 접촉을 푼 것은 아니다.')
source=source.replace('<div id="fingers"></div>','<div id="fingers"></div><button id="fitContact">손가락 접촉 맞춤</button><div id="meshGap" aria-live="polite"></div><p id="meshResult" role="status"></p><details id="fitAdvanced"><summary>검지·중지 관절 미세 조정</summary></details>')
source=source.replace("(dirs[kind]??0)*RAD*(kind==='Thumb'?[0,.12,.24,.23][seg]:[0,.47,1,.73][seg])","RAD*((dirs[kind]??0)*(kind==='Thumb'?[0,.12,.24,.23][seg]:[0,.47,1,.73][seg])+contactFit.bend(kind,seg))")
source=source.replace(" $('contacts').textContent=contacts.map"," contactFit.update();\n $('contacts').textContent=contacts.map")
source=source.replace("contacts:contacts.map","contactFitBends:contactFit.detail(),contacts:contacts.map")
source=source.replace("preset=d.preset;for(const k", "contactFit.center.restore(d);preset=d.preset;for(const k")
source=source.replace("preset=e.target.value;Object.assign(active,presets[preset]);", "preset=e.target.value;applyFactory(preset);")
source=source.replace("$('reset').onclick=()=>{Object.assign(active,presets[preset]);", "$('reset').onclick=()=>{applyFactory(preset);")
source=source.replace('step="1"><output','step="any"><output')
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
source=source.replace('sync();resize();\n})();','applyFactory(preset);sync();resize();initializeFlight();\n})();')
assert source.count('writeGripQuaternion(pos)')==1 and 'initializeFlight();' in source
(here/'야구공-그립-스핀-비행-실험실.html').write_text(source)
