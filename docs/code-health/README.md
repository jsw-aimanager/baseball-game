# 코드 건전성 점검 · 2026-12-20

## 기준과 변경 범위

감사 시작 시점의 기준 main은 `b366c3259628be3ff223c4409e77c780737a5c2c`다. 개인 클라우드의 새 checkout과 `audit/game-code-health` 브랜치에서 조사했다. main 병합과 기존 실행 HTML 재작성은 하지 않는다. 캠퍼스 구현·진행 중 불펜 H28 포구 실패 후속/실사화·PC 전용 Godot Review N은 수정 범위 밖이다.

조사 중 main에 H29 실행 HTML만 추가된 커밋 ece00acc79fe1c0051f26807b8bee16ff78a4ed8이 확인됐다. 해당 동시 변경을 덮거나 감사 결과에 합산하지 않는다.

이번 수정은 검사기의 빌드 입력 오탐과 반복 파싱을 다룬다. 게임의 조작·공기역학·그래픽 수치는 바꾸지 않았다. 전체 개발이나 사용자 플레이가 문제없다는 판정은 보류한다.

## 진입점·의존성·지원 범위

|대상|실제 진입과 의존성|이번 확인|
|---|---|---|
|캐치볼 비교 기준 Q|[0.8.5 Q 실행 HTML](https://raw.githack.com/jsw-aimanager/baseball-game/0e56a729265e5ffed616433ae929bab1aaea7bd9/research/catch-audio-085/pickup/qa-fixed/Catchball-0.8.5-Q-audio-pause.html). 동일 커밋 원본은 research/catch-audio-085/pickup/qa-fixed/Catchball-0.8.5-Q-audio-pause.html. main에는 해당 경로 없음|지정 커밋을 별도 임시 파일로 읽고 해시 확인. 메뉴·실패 상태·커널만 확인|
|현행 불펜 후보|[H28 HTML](../../bullpen-pitching/Bullpen-0.1.3.1-L9H28-3D.html). H27도 보존. HTML 안 Three·인체·데이터 모듈 내장|원격 main 존재·문법·내장 모듈 확인. 포구 수정·실투 재조사와 중복 작업 없음|
|재현 가능한 구형 빌드|game/v08/build_contact.py → base/build.py → game/캐치볼-0.7.3.html + game/v0731 자산 + base/human.js → contact-authority.js·field_recovery 등 v08 모듈 결합|별도 임시 출력 두 번 생성. 추적된 0.8.1 HTML과 바이트 일치. 0.8.5 빌드로 취급하지 않음|
|분리 배포 이력|[release/0.8.3](../../release/0.8.3/README.md), v083·v083rc2 빌더|정적 검사·해시만 확인. Q 대체 기준이 아님|
|구형 분리 소스|v05-unified·v0721·v08/base의 빌드 시 import 치환|실제 대상과 빌더 존재 확인. 직접 브라우저 모듈 실행 성공과 구분|
|과거·실험|game 버전별·lab·research 포함 전체 추적 파일|정적 검사 대상. 모든 실험을 현재 지원 제품으로 선언하지 않음|

기준 Q SHA-256은 `17241af5ef2da9c4fda0290979dec7f92c9c33b3443872059daa7a9b3f29ba98`, 13,732,435바이트다.
H28은 `1532afc086955796fdc87252d4362f9e48ab4b9c8517dbcf94e9fd9a941fa23d`, 15,591,311바이트다.
빌드 출력과 기존 0.8.1은 `75fbf6790aa1d8e43751775df1aaeb00c1bdb355d19dd10c1c823d5e760136fc`, 9,675,865바이트로 일치한다.
별도 0.8.5 공력·Shift 시험판과 Q의 전체 동등성은 이번에 검증하지 않았다.

## 실측 발견과 수정

수정 전 전 파일 검사 결과는 [baseline.json](baseline.json)에 보존했다. Python 269개, JSON 176개, JS 134개, HTML/템플릿 107개, 인라인 JS 1,132개, MD 123개를 검사했고 7건을 보고했다.

|발견|판정과 조치|수정 뒤|
|---|---|---|
|cfd.js의 CFD_FIELDS 슬롯을 완성 JS로 파싱해 문법 오류|빌더가 fields.json으로 치환하는 템플릿이다. 정확한 해당 소스에만 실제 JSON을 넣어 파싱. 잘못된 JSON·미등록 소스는 실패 유지|오탐 제거|
|v05-unified/rig.js, v0721/view.js 2곳, v08/base/human.js 2곳의 없는 상대 import|실제 빌더의 data URI 치환 입력이다. 정확한 경로 쌍과 실제 대상·빌더 존재 조건으로 분류. 누락 대상은 실패 유지|오탐 5건 제거|
|동일 JS를 반복 파싱|코드 SHA-256과 module/commonjs 구분으로 결과만 캐시. 소스마다 링크 검사는 유지. 오류도 동일하게 반환|회귀 테스트 통과, 속도 향상 수치는 미계측|
|game/v05-legacy-adapter/index.html 1528행 ../v05-release/seams.js|실제 추적 대상 없음. view.js는 OLB3Red를 참조하므로 실행 의존성 결함이다. 역사 실행 HTML 변경 금지 범위 때문에 미수정|검사 실패 1건 유지|

수정 뒤 [after.json](after.json)의 `issues`를 확인한다. 검사기를 녹색으로 만들기 위해 남은 누락을 면제하지 않았다. 기존 두 baseline import·한 자산 치환 예외도 그대로 드러난다. 생성 입력 분류는 빌드 후 동등성이나 현재 런타임 성공을 보장하지 않는다.

## 실행한 검증

환경은 Linux x86_64, Python 3.12.16, Node v24.24.0, Playwright Python 1.62.0이다. 별도 클라우드 CUA Chrome의 정확한 버전은 미계측이다.

|검증|결과와 한계|
|---|---|
|전체 파싱·로컬 경로·대소문자|실제 Linux 파일 경로를 기준으로 전체 추적 파일 검사. 역사 누락 1건 유지|
|기존 Node 테스트|pointer·decision·release-contact 3파일, Node 테스트 집계 24개 통과. 개별 접촉 스크립트 내부 12개 assertion도 통과|
|감사기 회귀 테스트|6개 통과. 수정 전 새 테스트는 미구현 helper로 실패했고, 원래 cfd 오류는 baseline에도 재현됨|
|빌드 반복|같은 명령 두 번, byte-identical. 원래 추적된 HTML도 동일. 원본 덮어쓰기 없음|
|Q 내장 물리 커널|지정 해시만 허용. 8/16m 고정 초기조건 각각 1초 500틱, 60/120/144 분할 및 재실행 결과 정확히 일치. 도달은 각각 137틱/281틱. [kernel.json](kernel.json)|
|내장 data URI 모듈|Q·H28·빌드 후보에서 9개 고유 모듈 문법 통과. 재귀 중복 제거. 모듈 실행·런타임 경로·WebGL 검증 아님. [embedded.json](embedded.json)|
|실제 Q URL|클라우드 브라우저에서 메뉴까지 열림. 시작 버튼 WebGL 2 시작 실패, 콘솔 GL_VENDOR/GL_RENDERER Disabled|
|기존 smoke_entries.py|브라우저 실행 전 실패. /usr/bin/chromium wrapper는 있으나 실제 바이너리 없음|
|브라우저 복구|Playwright Chromium 설치 시 다운로드 서버 HTTP 403. 원인을 코드 결함이나 GPU 성능으로 바꿔 보고하지 않음|

커널 분할 검사는 독립 harness이며 실제 game loop의 accumulator·렌더 보간 정확성 검증이 아니다. 기존 pointer.test 역시 순수 이벤트 처리 시험이며 운영체제 마우스 잠금을 검증하지 않는다.

## 실제 플레이 미검증 표

|요청 시나리오|상태|
|---|---|
|잠금 획득·해제·재진입, Esc·창 전환|Q WebGL 초기화 실패로 미검증|
|새 게임의 공·선수·입력 상태 초기화|실제 세션 미검증|
|8/16m 왕복 및 빗겨 던지기|커널 도달만 검사. 사용자 왕복·실패 후 흐름 미검증|
|Shift 포구/놓침, 도달 불가능한 공의 미스|실제 판정 미검증|
|C 낮은 자세에서 오른손 반환·회수|실제 입력·접촉 미검증|
|자동 조준·팔 늘림 부재|전체 런타임 동작 검증 미완. 이전 코드에 예측 보조 경로가 있다는 사실을 부재 증거로 대체하지 않음|
|물리 시간과 프레임 보간·Mac/120FPS|실기 미검증. 소프트웨어 렌더링 성능 수치도 이번에 얻지 않음|
|H28 공개 포구 실패|별도 진행 작업으로 남김. 이번에 재현하거나 고쳤다고 주장하지 않음|
|Godot Review N|원격 제출된 대상과 PC 전용 파일을 혼동하지 않음. 이번 검증 대상 아님|

## 다시 실행

저장소 루트에서 실행한다. Q는 위 지정 커밋 원본을 별도로 받아 해시를 검사하는 도구에 전달한다. 현재 main의 0.8.3을 인자로 바꾸면 해시 검사에서 실패한다.

```sh
python tools/test_repo_audit.py
node --test game/v08/pointer.test.mjs lab/motion-stages/stage3/decision.test.mjs lab/grip-spin-flight/release-contact.test.cjs
python tools/repo_audit.py --fail-on-issues --output /tmp/code-health.json
python game/v08/build_contact.py --output /tmp/contact-a.html
python game/v08/build_contact.py --output /tmp/contact-b.html
node tools/reference_kernel_health.cjs /tmp/code-health-Q-reference.html
python tools/embedded_module_health.py /tmp/code-health-Q-reference.html bullpen-pitching/Bullpen-0.1.3.1-L9H28-3D.html /tmp/contact-a.html
python tools/smoke_entries.py
```

전체 감사는 남은 역사 누락 때문에 exit 1이 정상적인 현재 결과다. smoke는 WebGL2와 정상 Chromium 바이너리 설치 환경에서 다시 실행해야 한다. 특정 `CATCHBALL_BROWSER`를 지정할 수 있다. 검수 결과를 채우려고 기존 스크립트의 실패를 무시하거나 가짜 포구를 주입하지 않는다.

[문서 지도](../README.md) · [공통 지침](../개발-공통지침.md)

## Q 검수 후속

[공식 대체 Chrome 시도와 역사 어댑터 참조 조사](FOLLOWUP-Q.md)를 추가했다. 공식 브라우저 다운로드는 성공했지만 Unix 소켓 권한 오류로 WebGL2 전 단계에서 막혔다. 실제 플레이 미검증 상태는 유지한다.
