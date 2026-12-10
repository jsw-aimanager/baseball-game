"""Build 0.7.3 from the tracked 0.7.2.1 release and versioned changes."""
from pathlib import Path

here = Path(__file__).resolve().parent
game = here.parent
source = (game / "캐치볼-0.7.2.1.html").read_text(encoding="utf-8")


def replace_once(old, new):
    global source
    if source.count(old) != 1:
        raise ValueError(f"Expected one baseline integration point: {old[:85]}")
    source = source.replace(old, new, 1)


forces = "  function forces(groundVelocity,q,p){"
replace_once(forces, (here / "lift.js").read_text(encoding="utf-8") + forces)
replace_once(
    "    const omega=spin(p), transverse=cross(omega,v), omegaLength=length(omega);\n"
    "    const efficiency=speed*omegaLength>0?length(transverse)/(speed*omegaLength):0;\n"
    "    const liftCoefficient=Math.min(.35,1.1*R*omegaLength/Math.max(speed,1e-9))*efficiency;",
    "    const transverse=cross(spin(p),v);\n"
    "    const liftCoefficient=meanLiftCoefficient(speed,transverse);",
)
replace_once("if(p.seamOn&&heightFactor!==0){", "if(p.seamOn&&p.aeroModel!=='B'&&heightFactor!==0){")
replace_once(
    "function settings(who){const s=readPitchSettings(who);",
    "const aeroPanel=document.createElement('details');\n"
    "aeroPanel.innerHTML='<summary>개발용 공력 비교</summary><label>공력 모델 "
    "<select id=\"aero-model\"><option value=\"A\">A · 기본</option>"
    "<option value=\"B\">B · 평균력 대조 실험</option></select></label>"
    "<p>B는 공통 평균 양력의 비교용입니다. 새 훈련에 적용합니다.</p>';\n"
    "cfg.append(aeroPanel);\n"
    "const aeroModelSelect=aeroPanel.querySelector('#aero-model');\n"
    "function settings(who){const s=readPitchSettings(who);",
)
replace_once("p.ground=false;p.seamOn=true;p.seam=Math.max(.001,p.seam);const widths",
             "p.ground=false;p.seamOn=true;p.aeroModel=aeroModelSelect.value;p.seam=Math.max(.001,p.seam);const widths")
replace_once("const estimate={...settings('partner'),speed:settings('partner').speed*power};", "const estimate=p;")
replace_once(
    "menuState=which;menu.hidden=which==='play';",
    "menuState=which;menu.hidden=which==='play';document.body.dataset.catchballView=which;\n"
    " if(which!=='play')requestAnimationFrame(()=>{if(menuState!==which)return;"
    "const primary={home:'startBtn',pause:'resumeBtn',settings:'distanceRange',guide:'guideBack'}[which];"
    "document.getElementById(primary)?.focus({preventScroll:true});});",
)
# The panel is created after the baseline controller's first menu initialization.
replace_once("pitchSettingControls.forEach(field=>field.disabled=running);",
             "const aeroControl=document.getElementById('aero-model');if(aeroControl)aeroControl.disabled=running;\n"
             " pitchSettingControls.forEach(field=>field.disabled=running);")
replace_once("if(side==='player')tries++;else aiReturning=true}",
             "if(side==='player')tries++;else{total++;aiReturning=true}updateScore()}")
replace_once("if(side==='player')hits++;log(kind,", "if(side==='player')hits++;updateScore();log(kind,")
replace_once("returns++;aiReturning=true}return}}", "returns++;aiReturning=true;updateScore()}return}}")
replace_once(
    '<span id="score">포구　0 / 0</span>',
    '<div id="scorebug"><span id="score">포구　0 / 0</span>'
    + (here / "release-hud.html").read_text(encoding="utf-8") + '</div>',
)
release_log = "const trace=[];function log(type,data={}){trace.push("
replace_once(
    release_log,
    (here / "release-hud.js").read_text(encoding="utf-8")
    + "const trace=[];function log(type,data={}){"
    + "if(type==='start')clearReleaseReadouts();else if(type==='release')showReleaseReadout(data);trace.push(",
)
replace_once('<button id="resumeBtn">재개</button>', '<button id="resumeBtn">훈련 계속</button>')
replace_once('<button id="exitBtn">세션 종료 후 시작 화면</button>', '<button id="exitBtn">훈련 종료</button>')
# Replace only the set dressing. Physics, rig geometry, and gameplay camera stay in the baseline runtime.
art_start = source.index("function block(size,at,color)")
art_end = source.index("const player=makeRig", art_start)
source = source[:art_start] + (here / "field-art.js").read_text(encoding="utf-8") + source[art_end:]
replace_once("const player=makeRig(0x315d82),partner=makeRig(0xa95138);",
             "const player=makeRig(0x2f5477),partner=makeRig(0xa34242);")
replace_once("arms.visible=!inspect;cross.hidden=",
             "if(menuState==='home'){camera.position.set(4.2,2.15,1.0);camera.lookAt(.8,1.15,-14)}"
             "arms.visible=!inspect;cross.hidden=")
replace_once("const help='WASD 이동 · W 두 번 달리기 · C 낮추기 · Shift 손 뻗기 · E/Q 회수 · 클릭 홀드 송구 · Esc 안내';",
             "const help='Esc · 메뉴와 조작 안내';")
replace_once('<article><small>FIELD CLUB / CATCHBALL</small>', '<article><small>CATCHBALL / 0.7.3</small>')
source = source.replace("캐치볼 0.7.2.1 · 개발 중 시작", "훈련 시작")
source = source.replace("캐치볼 0.7.2.1 · 개발 중", "캐치볼 0.7.3")
assert source.count("</html>") == 1
source = source.replace("</html>", "<style>\n" + (here / "design.css").read_text(encoding="utf-8") + "</style>\n</html>")
(game / "캐치볼-0.7.3.html").write_text(source, encoding="utf-8")
