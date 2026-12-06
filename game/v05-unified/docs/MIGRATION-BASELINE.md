# 0.4.1 실제 계승 검증 및 미통합 항목

상태: 내부 검증 경로. 새0.5 배포 완료로 제출하지 않는다.
기준 원격 커밋 2c31db56417f6dc04eb675385ab47354aaf2e297. v041 원본/기존 실행본 수정 없음. SOURCE-HASHES.json으로 원본 파일 무변경 확인.

이 경로의 index.html은 저장소의 실제 캐치볼-0.4.1.html 전체를 실행한다. 메뉴, settings DOM, clock, Worker, game.js 상태와 입력 핸들러를 실제 재사용한다. view.js는 상태를 읽기만 하고 구·인물·공간을 같은 Three.js 깊이 버퍼에 그린다. 원본2D 캔버스는 opacity0으로 가려 비교 중이며, 해당 렌더 계산 비용은 아직 제거하지 않았다. 인물/공을 투명하게 만들어 가림을 회피한 것이 아니다. 원본 컨트롤러를 갈아끼우지 않은 비교 단계이며, 최종3D 런타임의 기능 합류 전이다.

| 기존 실제 심볼/기능 | 실제 재사용/어댑터/차이 | 검증 및 남음 |
|---|---|---|
| menuState/showMenu/startPending/startBtn, clock/pauseGame/resumeGame | 원본 DOM/이벤트/게임 시계 그대로 | 실제 시작 클릭, Esc, pause 보존 회귀 |
| readPitchSettings/pitchFields/pitchDefaults/randomizeGameRpms | 원본 내·상대 별도 설정 그대로 | 원본에는 speed/rpm/axis/gyro/phase/rx/ry/extension/drag/seam 존재. 후보4에서 빠졌던 실제 항목 확인. 새snapshot UI로 대체 계승 완료라 하지 않음 |
| distanceRange/readTargetDistance/partnerReactionMs | 원본12~30m 설정과100~800ms 반응 그대로 | 새 월드 자유 이동/8m는 아직 합류 전 의도 차이 |
| key/recordMotion/feet/cameraYaw/cameraLook | 원본2.4m/s, .003 입력·시점·한계 그대로 | 렌더좌표는 (x,y,z)→(x,y,-z), feet z도 반전. 입력 코드는 신설하지 않음 |
| inputs/poseAt/setCenterCatchAim/resolveContact/receive | 원본 자연 포구·접촉 로직 그대로 | 같은 pose/contact에서 receive 결과 동일 |
| beginAssist/CatchAssist.plan/sample | 원본 Shift 입력과 보조 게이트 그대로 | 같은 타이밍/궤적에서 plan/sample 동일, 원본 integration 검사를 어댑터에 실행 |
| scoops/Space/autoScoop/poseAt | 원격0.4.1 Space는 스쿱이며 점프가 아님 | 별도 핫픽스 소스 미확보. 새 점프/Shift 스쿱은 의도 차이이며 아직 합류 전 |
| startReturnCharge/finishReturnCharge/throwStrength/setFocusMode | 원본 pointerdown/up, 충전0.4~1(1000ms), 집중해제취소, quick transfer 그대로 | throwStrength 0/250/500/1000ms 결과 동등. 후보4의 다른 홀드식과 구별 |
| beginReturn/throwConditions/ThrowAuto.plan/ThrowPhysics/HumanPitch/solveReturnAim | 원본 릴리스 조건·시드·오차·릴리스 전 목표 보정 그대로 | quick/settled/AI caught·miss 회귀. 새 손 소켓 오버핸드와 어떤 릴리스전 보정을 유지할지 통합 필요 |
| pitchConditions/release/prepare/position/BallPhysics | 원본 코드·Worker 경로 그대로 | 같은 seed12345/거리17.19m/속력100kmh/RPM1800/위상180/바람OFF/돌출OFF의0,.1,.2,.4,.6초 위치 완전 일치(parity041.json) |
| schedule/next/lastAiRelease | 원본3구 큐·준비/후속 송구 스케줄 그대로 | 새 한 공 지속소유·놓침회수는 원본의 다음투구/자동회수 경로를 대체해야 함. 현재 완료 아님 |
| project/field/partner/hands/다층canvas | 3D 읽기 어댑터에서 표시를 교체, 원본2D는 비교용 숨김 | 실제깊이 버퍼·전신스킨자산 재사용. 후면/측면 애니메이션의 원본자세 매핑 추가 필요 |

## 검증 범위

parity041.py는 원본 실행본과 어댑터에서 원본함수의 동일시드/설정/접촉/보조/차징을 대조한다. 원본 자체 함수를 직접 테스트하며 새로 비슷하게 만든 공식을 비교한 것이 아니다. 렌더러를 떼어도 결과가 같다. 입력 통합 검사는 원본 verify-integration.py를 URL만 어댑터로 바꿔 같은 KeyboardEvent/실제 resolveContact·송구 경로를 실행한다. fixture 검사와 일반 사용자 플레이는 별개다. 원본 기반 자유플레이 전체가 새 요구조건까지 통과했다는 뜻은 아니다.

## 보존한 선행 모듈 (game/v05-release)

- OLB3 atlas24,177점 시각경로, 동일 원본의 기존512 reservoir 힘표본. 두 방향항상ON, 사인선 제거. 새돌출계수 없음. 기존합성힘표본과 변경 차이를 따로 검증해야 하며 기존0.4.1과 동일물리로 주장하지 않음.
- 접촉점 v+ω×r, 법선/접선 충격, 선·각속도 동시 변경, 벽/바닥, 슬립→구름→정지.8가지충격 에너지비증가/최종v=ω=0 단위검사. 계수는 게임가정이며 잔디·흙실측 아님.
- 분리settings snapshot UI와 seed reset검사. 이것은 원본settings/input 계승을 대체한 것으로 보지 않고 필요한 확장만 원본에 붙일 예정.
- 모인 가죽실루엣/H-web/포켓/커프/래이싱 자체메시, 송구시글러브팔접기, 보행주기-월드속도 연동/가속시도. Wilson 공식지정 URL은 도구접근실패, 관련1786 사진검색은 관찰참고만. 로고/사진/텍스처추출 없음.

선행모듈 브라우저에서 실제시작/마우스송구/포구는 실행됐지만 이 결과를 원본 계승판의 최종인수로 옮겨 쓰지 않는다. settings5/contact5 로그는 선행모듈 증거다. 새접촉/설정/스캔/자산과 실제 원본상태기의 통합·회수 및 모든인수는 남아 있다. 0.5 완료본으로 보내지 않는다.

## 추가 실행 결과

원본 verify-integration.py URL 변경판 통과: Shift 실제 crossing→transfer/pocket, 정지 상태 보존, quick/settled 스냅샷, 실제 상대 caught=true/false. 첫 검사 실패는 offline=True 상태로 HTTP에 이동한 검사 설정 실수였고, offline=False로 고쳐 재실행했다.

flight5.json: .7초350틱 동일 조건에서 기존 표본을 선택한 변경 후 aero.js와 lab/physics.js의 모든 위치가 엄밀히 일치했다. OLB3 표본 변경 시 30RPM four 약9.82mm/two25.47mm, 1800RPM four4.25mm/two7.23mm의3차원 차이가 났다. 이는 알려진5.2/송구0.2의34mm 예시 자체를 재현한 것이 아니다. 비교 조건과 표본 변경의 영향을 혼동하지 않는다.

실제 브라우저 세션도 시작 클릭→마우스 이동→A→Shift/Space→Esc로 실행했다(legacy-adapter-live.json/캡처). 해당 조준은 놓쳤으므로 정상 왕복 성공 근거가 아니다. 캡처에서 새 리그의 글러브 방향/카메라 근접 비율이 원본pose의 단순 좌표 매핑만으로는 부적절함을 확인해 법선을 월드축에 맞추는 수정을 했다. 수정 후 연속 화면·송구 가림·자산 비율 검증은 추가로 필요하다. 따라서 이 경로를 사용자용 완성0.5 HTML로 포장하지 않는다.
