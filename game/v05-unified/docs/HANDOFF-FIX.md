# 캐치볼 0.5 손→공 인계 수정

기준은 이전 `캐치볼-0.5-FPS시점수정.html`과 같은 v05-unified다. 이전 HTML의 SHA256은 18eaf40f1b7cfd6c5e3de77f0c73d6f0bf96a6ab871dc07f060c23c42debfb00이며 수정 전 백업과 동일하다. 새 실행본은 `game/캐치볼-0.5-손소켓수정.html`. 원본 v041 및 실험실 파일은 변경하지 않았다.

## 원인과 수정

원본 ThrowPhysics는 절차적 투구 프록시이며 eye/shoulder 간격 자체가 새 사람 리그와 다르다. 그 손 좌표를 새 리그의 정해진 포즈로만 흉내 내면 원본 물리 초기 위치와 0.6~0.9m 어긋났다. 실제 공의 초기 위치를 리그에 맞추는 대신 리그가 원본 초기 위치에 도달하도록 바꿨다.

`view.js:matchRelease`는 incoming (x,y,-z), outgoing (-x,y,z-distance)의 동일 월드 매핑으로 `position(f,0)`을 가져온다. 실제 초기 속도의 수평 방향으로 어깨 앞쪽을 정하고, 준비→오버핸드→감속 구간을 smoothstep으로 블렌딩한다. `rig.js:pose`는 몸통 전경과 투구측 어깨 상승을 만든다. `matchThrow`는 수평 체중 이동과 상완/전완/손 CCD IK로 실제 grip을 초기 공 위치에 연결한다. 수직 루트 이동은 금지했다. 공 위치/초속/q/공력/물리 지름은 바꾸지 않았고 화면 오버레이·투명 가림으로 덮지 않았다. 포구/회수 pose에서는 어깨와 골반을 매 프레임 기준값으로 복원한다.

실제 송구 전환 시 releaseAt를 그 컨트롤러 틱의 now로 설정한다. 늦어진 Worker/RAF 뒤에 과거 releaseAt로 비행을 건너뛰는 것을 막는 시간 기준 정합이며, 같은 초기조건의 궤적을 바꾸는 수정은 아니다. 렌더가 늦으면 이미 날아간 거리만큼 다음 화면에서 손과 공이 분리되는 것은 정상이다. 로그의 `socketError`는 **초기 물리 위치 대 실제 월드 손 소켓** 오차이며, 비행 중 공을 계속 손에 붙여 놓는 오차 척도가 아니다. `renderDelayMs`도 별도 남긴다.

## 확인 결과

- 실제 UI 설정 시드12345, 양쪽 RPM1080, 상대64.8km/h, 내100km/h, FOV55. 8m는 약200ms 홀드, 16m는 약600ms 홀드. 각각 마우스+Shift 포구→held→마우스로 상대 재조준→차징→상대 포구(returns=1)→다음 receive. 실제 입력 로그/영상과 읽기 전용 프레임 관측을 저장했다. 다음 incoming을 다시 받도록 입력하지 않은 경우 miss는 정상이며 최초 왕복 성공과 구분한다.
- 최종 socket-final-8-fps와 socket-final-16-side의 양쪽 초기 손 오차 모두0.05mm 이내. 이 값은 검사한 기본 릴리스/시드에 한정한다. 16m 첫 렌더 지연은 상대 약9ms, 플레이어 약1.7ms. 극단 설정/방향 전수 인수는 미검증이다.
- 이전 FPS 실행본과 새 실행본의 8/16m × 깊이[-15,-5,0,4,5,9,30] 총14개 조건에서 prepare의 전체 xyz/params/dt/arrival/end JSON SHA256이 동일: 03af8a181adbe979e78ae0c51ed0b30efee03f419bf85673909bce632dbb9890. 이 비교는 이전 통합본과의 회귀다. 원본0.4.1과 의도적으로 다른 OLB3 상시 공력/넓은 맵/지면 어댑터를 원본과 동일이라고 주장하지 않는다. 원본 동등성 기록은 기존 docs 보존.
- 놓침→벽/지면→rest(v=0,ω=0)→WASD 실제 접근→E 손 접촉 회수→같은 ID1 재송구. 최종 socket-recover-pulsed.json에서 실제 접근거리0.273m/E/picked/resent를 확인했다. contact.js 순수충격8종 에너지 비증가와 정지검사도 통과했다.
- WASD, 마우스 상하좌우 부호(.003/.0025), 89.9° 회전 후 W가 수평 시선방향으로 이동, V→1인칭 복귀, Esc 중 입력 무시/좌표·시계 고정, 재개, Shift/Space 관측. 90° 검사 마우스 좌표는 viewport 내부에 유지했다.
- standalone HTML을 네트워크 차단 컨텍스트에 set_content로 읽고 실제 시작/Esc 클릭, 안정 정지와 페이지 예외0 확인. 이 환경의 Chromium은 file://를 ERR_BLOCKED_BY_ADMINISTRATOR로 막으므로 로컬 파일 URL 직접 실행 성공으로 보고하지 않는다.

## 실패와 제한

테스트 중 16m 포구 miss도 있었다. 최근 시선 이동을 요구하는 원본 Shift 규칙에서 테스트의0.1px 이동이 CDP 정수 좌표로 반올림돼 실제 gaze 이동이 없었던 점과 SwiftShader의 프레임 지연을 구분했다. 테스트 입력을1px로 고쳐 재시험했고 성공했으나, 실패 로그도 보존했다. 8m 약600ms 홀드의 강한 공은 원본320ms 상대 반응 범위 밖으로 지나가 실패했다. 200ms로 힘을 낮추니 같은 규칙에서 성공했다. 자동 유도나 포구 성공 강제는 추가하지 않았다.

회수 연속 키홀드 자동화는 별도 무작위 시드에서 목표를1.55m 지나쳐 E가 닿지 않은 실패도 있었다(socket-recover-overshoot.json). 짧은 실제 키 누름으로 접근하는 입력 시험과 고정 시드로 다시 검사해 성공했다. 회수 판정을 강제하거나 공을 플레이어에게 옮기지 않았다.

포인터 잠금 중 Linux headless CDP page.mouse.move가 역방향 합성 이벤트를 보내는 현상 때문에 입력 E2E에서만 requestPointerLock을 no-op으로 두었다. 출시 HTML에는 이 테스트 변경이 없다. production 시작은 기존 잠금 요청 경로를 유지한다. 실제 네이티브 상대 마우스 잠금은 현재 환경에서 검증하지 못했다. 공유 데스크톱의 Chromium launch는 창을 만들지 않았고, 별도 headful 시도는 X server authorization/Missing X server로 종료했다. 이를 앱 마우스 결함으로 단정하지 않는다.

영상은 Chromium/SwiftShader의 실제 키보드·마우스 자동화 화면이다. 사람 수동 플레이나 Windows 실기 검증이 아니다. 저속 캡처의 중복 프레임을 보간하지 않았다. 첫 수정에서 몸 전체를 너무 크게 옮기는 문제가 보여 전경/어깨 관절을 추가하고 수직 루트 이동을 제거한 뒤 재시험했다. 최종에도 수평 스텝의 발 미끄러짐, 어깨 스킨 연결/잘린 듯한 실루엣, 빠른 감속과 복귀는 남아 있다. 완성된 외형·모션 0.5라고 주장하지 않는다. 1인칭 가림은 관측한 두 거리/세기에 한정하며 모든 시선/키 조합은 미검증. Windows/Mac 실기 및120FPS 미검증.

## 실행/재생성

저장소 루트에서 `python game/v05-unified/build.py`. 단일 HTML은 Three/OLB3/Worker를 포함한다. HTTP 실행은 `python -m http.server 3002` 후 `/game/v05-unified/`. V는 검사 시점, Esc 설정·재개, 좌클릭 홀드 차징, WASD, 마우스, Shift 보조, Space 점프, E 회수. 이전 HTML/Library는 덮지 않는다.
