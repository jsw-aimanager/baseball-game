from pathlib import Path
import base64,hashlib,json
here=Path(__file__).resolve().parent
vendor=here/'vendor'
source=(vendor/'grip-base.html').read_text(encoding='utf-8')
samples=(vendor/'olb3-force.html.part').read_text(encoding='utf-8')
core='<script>'+(here/'separation.js').read_text(encoding='utf-8')+'</script>'+ (vendor/'physics.html.part').read_text(encoding='utf-8')
print('core SHA-256:',hashlib.sha256(core.encode()).hexdigest())
surface=(vendor/'ball-surface.js').read_text(encoding='utf-8')
for marker,name in [('RELIEF_URI','olb3-relief.png'),('HIDE_URI','hide.png')]:
 assert marker in (here/'flight.js').read_text(encoding='utf-8')
source=source.replace('야구공 그립 실험실','야구공 그립 · 스핀 · 비행 실험실').replace('CATCHBALL / MOTION RESEARCH 01','CATCHBALL LAB / BALL FLIGHT').replace('같은 공을 손 안에서 미세하게 돌리고, 어떤 실밥이 손가락 아래로 오는지 확인해.','실밥 위치를 정하고, 회전축을 고른 다음, 같은 초기조건에서 공이 어떻게 날아가는지 비교해.')
source=source.replace('공만 회전. 비행 회전축·RPM은 이 화면에서 계산하지 않음.','드래그 모드를 바꿔 공만 돌릴 수 있어. 이 자세가 첫 비행 프레임으로 이어져.')
source=source.replace('드래그: 관찰 방향 · 휠: 확대','공 위 드래그: 실밥 돌리기 · 빈 곳 드래그: 시점 돌리기 · 휠: 확대')
source=source.replace('<select class="wide" id="preset">','<div class="grip-preset-buttons" role="group" aria-label="기준 그립"><button type="button" id="gripFour" aria-pressed="true"><strong>포심 그립</strong></button><button type="button" id="gripTwo" aria-pressed="false"><strong>투심 그립</strong></button></div><output id="gripPresetLabel" aria-live="polite">포심 그립</output><select hidden id="preset">')
source=source.replace('<h2>02 · 공의 방향</h2><div id="axes"></div><p class="tiny">드래그 모드를 바꿔 공만 돌릴 수 있어. 이 자세가 첫 비행 프레임으로 이어져.</p>','<h2>02 · 공의 방향</h2><p class="tiny">공을 직접 드래그하면 실밥만 돌아가고 손은 유지돼. 그립 버튼을 다시 누르면 원래 자세로 돌아와.</p><details id="gripFineAngles"><summary>XYZ 각도 미세 조정</summary><div id="axes"></div><button type="button" id="gripLoose">편한 그립 후보</button></details>')
source=source.replace('외관과 접촉을 비교하기 위한 초안. 포심·투심은 이 실험실의 저장 이름이며, 실측으로 검증된 자세는 아님.','누르면 손가락과 실밥이 함께 저장된 그립으로 바뀌어.')
source=source.replace('이 버전은 정적 그립 비교로, 인계·송구·비행은 계산하지 않는다.','손에서 공으로 힘이 전달되는 과정은 계산하지 않는다. 아래에서 직접 입력한 초기조건으로 비행을 계산한다.')
source=source.replace('<div class="layout">','<p class="lab-shortcut"><a href="#flight">↓ 초기조건과 비행으로 이동</a></p><div class="layout">',1)
source=source.replace('<button id="view3"', '<button id="dragBall" aria-pressed="false">공 돌리기</button><button id="view3"',1)
source=source.replace('</style>',(here/'flight.css').read_text(encoding='utf-8')+'</style>',1)
source=source.replace('</main><script', (here/'flight.html').read_text(encoding='utf-8')+(here/'cfd.html').read_text(encoding='utf-8')+'</main>'+samples+core+'<script>'+(here/'release-contact.js').read_text(encoding='utf-8')+'</script><script',1)
pos=source.rindex('window.gripLab={read:data};')
logic=(here/'flight.js').read_text(encoding='utf-8').replace('/*__BALL_SURFACE__*/',surface).replace('/*__FIELD_VIEW__*/',(here/'field-view.js').read_text(encoding='utf-8'))
logic=logic.replace('/*__AERO_AUDIT__*/',(here/'aero-audit.js').read_text(encoding='utf-8'))
logic=logic.replace('/*__RELEASE_UI__*/',(here/'release-ui.js').read_text(encoding='utf-8'))
logic=logic.replace('/*__CFD__*/',(here/'cfd.js').read_text(encoding='utf-8').replace('/*__CFD_FIELDS__*/',(here/'fields.json').read_text(encoding='utf-8')))
fit=json.loads((here/'contact-fit-test.json').read_text(encoding='utf-8'))
factory={k:dict(controls=v['controls'],contactFitBends=v['detail'],ballCenterHandM=v['after']['center']) for k,v in fit.items() if v['ok']}
logic+='\n'+(here/'contact-fit.js').read_text(encoding='utf-8')+'\nconst fittedPresets='+json.dumps(factory,separators=(',',':'))+';\nfunction applyFactory(name){const d=fittedPresets[name];Object.assign(active,d.controls);contactFit.center.restore(d)}'

source=source.replace('window.gripLab={read:data};','window.gripLab={read:data,contactFit};')
for marker,name in [('RELIEF_URI','olb3-relief.png'),('HIDE_URI','hide.png')]:
 logic=logic.replace(marker,'data:image/png;base64,'+base64.b64encode((vendor/name).read_bytes()).decode())
source=source[:pos]+logic+'\n'+source[pos:]
source=source.replace('손에서 공으로 힘이 전달되는 과정은 계산하지 않는다. 아래에서 직접 입력한 초기조건으로 비행을 계산한다.','기본 모드는 직접 입력한 초기조건을 사용한다. 손가락 힘 실험은 접촉 위치와 입력한 힘으로 릴리스 변화를 비교하며, 실제 송구의 손·공 접촉을 푼 것은 아니다.')
source=source.replace('<div id="fingers"></div>','<label><input id="guardFinger" type="checkbox" checked> 손가락이 공을 뚫지 않게 제한</label><div id="fingers"></div><p id="fingerGuardStatus" class="tiny" aria-live="polite"></p><button id="fitContact">손가락 접촉 맞춤</button><div id="meshGap" aria-live="polite"></div><p id="meshResult" role="status"></p><details id="fitAdvanced"><summary>검지·중지 관절 미세 조정</summary></details>')
source=source.replace("(dirs[kind]??0)*RAD*(kind==='Thumb'?[0,.12,.24,.23][seg]:[0,.47,1,.73][seg])","RAD*((dirs[kind]??0)*(kind==='Thumb'?[0,.12,.24,.23][seg]:[0,.47,1,.73][seg])+contactFit.bend(kind,seg))")
source=source.replace(" $('contacts').textContent=contacts.map"," contactFit.update();\n $('contacts').textContent=contacts.map")
source=source.replace("contacts:contacts.map","contactFitBends:contactFit.detail(),contacts:contacts.map")
source=source.replace("preset=d.preset;for(const k", "contactFit.center.restore(d);preset=d.preset;for(const k")
# Exact historical comparisons remain possible; make an imported interference explicit.
source=source.replace('function say(s){',"function sayRestored(s){const n=contactFit.read().totalPenetrating;$('fingerGuardStatus').textContent=n?'불러온 자세가 공을 관통해. 자세는 바꾸지 않았어.':' ';say(n?s+' · 공 관통 있음 (저장값 유지)':s)}\nfunction say(s){")
source=source.replace("say(k+' 불러옴')","sayRestored(k+' 불러옴')").replace("say('JSON에서 그립 복원')","sayRestored('JSON에서 그립 복원')")
assert source.count('sayRestored(')==3

source=source.replace("preset=e.target.value;Object.assign(active,presets[preset]);", "preset=e.target.value;applyFactory(preset);")
source=source.replace("$('reset').onclick=()=>{Object.assign(active,presets[preset]);", "$('reset').onclick=()=>{applyFactory(preset);")
source=source.replace("applyFactory(preset);sync();say(", "applyFactory(preset);sync();$('fingerGuardStatus').textContent=' ';say(")

source=source.replace('step="1"><output','step="any"><output')
source=source.replace("active[key]=Number(e.target.value);$(key+'Val').value=active[key]+'°';refresh()", "const want=Number(e.target.value);if(['index','middle','thumb'].includes(key)){const r=contactFit.limitFinger(key,want,$('guardFinger').checked);e.target.value=active[key];$('fingerGuardStatus').textContent=r.limited?'공 표면에서 굽힘을 멈췄어.':' ';}else active[key]=want;$(key+'Val').value=Number(active[key].toFixed(3))+'°';refresh()")
assert 'contactFit.limitFinger(key,want' in source

source=source.replace('Number.isInteger(d.controls?.[k])','Number.isFinite(d.controls?.[k])')
source=source.replace("if(!drag)return;az-=", """if(!drag)return;if($('dragBall').getAttribute('aria-pressed')==='true'){
 const dx=e.clientX-drag[0],dy=e.clientY-drag[1];drag=[e.clientX,e.clientY];
 const cq=camera.quaternion,pos=baseball.quaternion.clone();
 const up=V(0,1,0).applyQuaternion(cq),right=V(1,0,0).applyQuaternion(cq);
 pos.premultiply(new Quaternion().setFromAxisAngle(up,dx*.009)).premultiply(new Quaternion().setFromAxisAngle(right,dy*.009));
 writeGripQuaternion(pos);return
 }az-=""",1)
source=source.replace("drag=[e.clientX,e.clientY]};canvas.onpointermove", "drag=[e.clientX,e.clientY,overGripBall(e)||$('dragBall').getAttribute('aria-pressed')==='true']};canvas.onpointermove")
source=source.replace("if($('dragBall').getAttribute('aria-pressed')==='true'){", "if(drag[2]){")
source=source.replace("drag=[e.clientX,e.clientY];\n const cq", "drag=[e.clientX,e.clientY,drag[2]];\n const cq").replace("drag=[e.clientX,e.clientY];paint()};canvas.onpointerup", "drag=[e.clientX,e.clientY,drag[2]];paint()};canvas.onpointerup")
source=source.replace("function refresh(){inspect();paint()}","function refresh(){inspect();paint();updateGripPresetLabel();updateSpinPreview()}")
source=source.replace("window.gripLab={read:data,contactFit};","window.gripLab={read:data,contactFit,ballScreenPosition};")
source=source.replace('function paint(){\n skin.visible','function paint(){\n updateGripAxis();skin.visible')
source=source.replace('sync();resize();\n})();','applyFactory(preset);wireGripPresets();sync();resize();initializeFlight();\n})();')
assert source.count('writeGripQuaternion(pos)')==1 and 'wireGripPresets();sync()' in source and 'gripFineAngles' in source and 'overGripBall(e)' in source
(here/'야구공-그립-스핀-비행-실험실.html').write_text(source,encoding='utf-8')
