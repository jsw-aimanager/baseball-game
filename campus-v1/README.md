# 캠퍼스 01 · 연속 보행과 훈련 시험판

[브라우저에서 열기](https://raw.githack.com/jsw-aimanager/baseball-game/9badcdd9e738437477f327769ba7052754b6e1f3/campus-v1/index.html) · [기존 설계 결정](../docs/campus-map/01-결정.md) · [통합 위험](../docs/campus-map/03-위험.md)

기존 설계 이후 구현 승인을 받아 별도 후보를 만들었다. 기존 독립판, 공통 그래픽 작업과 main은 변경하지 않는다. 가칭 한빛고등학교, 시설 치수와 배치 세부, 조작 및 훈련 반경은 초기안이다.

1. 데스크톱에서 클릭해 입장한다. 축구장 시작점에서 F를 누르고 수평 시선으로 파트너를 향해 왼쪽 버튼을 눌렀다가 놓는다. 반환구가 오면 ‘지금 Shift 포구’에 맞춰 Shift를 한 번 누른다. C는 훈련 중 낮은 자세다.
2. W로 중앙을 따라 낮은 울타리 사이를 지난다. Space로 달리고 X로 미세 이동한다. 야외 중앙 레인 발판의 금색 원에서 F로 투구한다. 마우스 또는 방향키로 시점을 조정한다. 빗나가면 화살표를 따라가 E/Q로 줍는다. 장외나 지붕에 멈춘 공은 B로 예비공을 쓴다.
3. F로 종료하거나 발판에서 2.2m 넘게 멀어지면 일어선다. 오른쪽 회색 길로 이동해 높은 그물 옆을 지나 작은 문으로 진입한다. 정면에 실내 불펜, 오른쪽에 타격 그물, 왼쪽에 대기·재활·웨이트 공간이 있다. 야구장 입구는 야외 불펜 왼쪽 철망의 열린 구간이다.
4. Esc로 일시정지하고 클릭해 돌아온다. 잠금 실패 시 오른쪽 드래그로 시점을 바꾼다. [ ]로 바꾼 감도와 포구 기록은 같은 페이지에서 유지된다.

## 구현 근거와 한계

2026-12-20 UTC 기준 main ece00acc79fe1c0051f26807b8bee16ff78a4ed8의 [H29](../bullpen-pitching/Bullpen-0.1.3.1-L9H29-3D.html)와 [Q 원본](https://github.com/jsw-aimanager/baseball-game/blob/0e56a729265e5ffed616433ae929bab1aaea7bd9/research/catch-audio-085/pickup/qa-fixed/Catchball-0.8.5-Q-audio-pause.html)을 사용했다. 브랜치 목록과 main에서 이후 정식 후보는 확인하지 못했다. 기존 감사의 H21G와 0.8.3은 대체 실행본으로 쓰지 않았다. 회귀 시 각 원본을 따로 열어 비교할 수 있다.

- extract.py가 공통 벡터, 자세, 힘과 회전 감쇠 적분을 추출한다. Q와 H29의 forces를 구분하며 H29 자동 투구의 air25는 수동 투구에 적용하지 않는다. 두 소스에 내장된 YCB 055 baseball google 16k OLB3 red seam points 512점은 동일한 배열이다. [YCB](https://www.ycbbenchmarks.com/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). 전역 시작 함수·타깃 풀이·워커는 실행하지 않는다.
- play.js는 1m 단위, Y 위, -Z 전방, +X 오른쪽이다. 고무판~홈 18.4404m, 포수 19.3m, 캐치볼 16m다. 단일 루프에서 2ms씩 진행하고 느린 프레임은 120ms까지만 따라잡는다. D, 100km/h, 1500rpm, 네 실밥, 고정 릴리스 각 보정 0.061rad는 시험 조건이다. 조준에 상대 위치를 쓰지 않는다. 파트너는 원래 발판 방향으로 돌려준다. 0.48초간 Shift 판정, 구형 포켓, 반발·구름, 제자리 인물은 임시 구현이다. 공 소유와 비행은 훈련 종료 후 유지한다.
- 월드의 벽과 그물은 같은 배치 함수에서 충돌 상자를 만든다. 공중에 레인 경계를 만들지 않는다. 충돌은 2ms 단위 이산 검사로 모서리와 모든 소품을 보증하지 않는다. 서 있는 인물·수관과 작은 장식에는 충돌이 없다. 미닫이문은 닫힌 상태, 작은 문은 열린 상태다. 더그아웃 단차, 마운드 경사, 실제 팔·미트 변형, 구종·릴리스 편집, 오디오, 타격·경기, 실사화와 저장은 미포함이다.
- world.js의 profile과 build(scene, asset)의 partner/glove 팩토리가 그래픽 교체 지점이다. 공통 계약 확정 후 미터·원점·손 방향과 재질을 확인하고 교체한다. 새 계약 적용과 프레임 목표는 검수 전이다.

## 선택한 경로

2026-12-20 UTC 공식 문서를 확인했다. 저장소의 Three.js r170을 그대로 사용해 기존 JS 비행 코드를 같은 페이지에서 실행한다. [InstancedMesh](https://threejs.org/docs/pages/InstancedMesh.html)로 같은 형상·색의 반복 건물을 묶었다. [GLTFLoader](https://threejs.org/docs/pages/GLTFLoader.html)는 공통 모델 준비 후, [LOD](https://threejs.org/docs/pages/LOD.html)와 [Godot HLOD](https://docs.godotengine.org/en/stable/tutorials/3d/visibility_ranges.html)는 실제 거리별 비용 측정 후 검토한다. [Rapier 캐릭터 이동](https://rapier.rs/docs/user_guides/javascript/character_controller/)은 경사·계단이 필요해질 때 검토한다. 현재 평면에서 축별 이동 충돌만 사용하며 공력을 새 물리 엔진으로 옮기지 않았다.

## 재현

저장소 루트에서 `python -m http.server 8000 --bind 127.0.0.1` 후 /campus-v1/index.html을 연다. ES 모듈이므로 file URL은 지원하지 않는다.

- `node campus-v1/test.mjs`로 왕복 2회, 자세 복귀, 빗나간 공과 그물, 근접 회수를 검사한다. 회수 위치는 시험에서 직접 설정한다.
- 위 지정 Q HTML을 /tmp/q.html에 받은 후 `node campus-v1/compare.mjs /tmp/q.html`로 각 원본과 비교한다. 추출 갱신은 `python campus-v1/extract.py /tmp/q.html`이다. 신뢰하는 지정 원본만 사용한다.
- Python Playwright와 Chrome을 준비해 `CHROME=/path/to/chrome python campus-v1/check.py`로 로컬 HTML을 연다. 뒤에 실행 URL을 추가하면 원격을 연다. 키를 떼는 지점은 캔버스 위치로 정하고 Shift 시점은 반환 시간에 맞춘 자동 입력이다. 손 조작 평가는 별도로 필요하다.

## 검수 기록

실행 커밋 9badcdd9e738437477f327769ba7052754b6e1f3. 첫 방문 시 raw.githack의 외부 콘텐츠 안내에서 Open the page를 누른다. HTML 및 모듈 다섯 개를 인증서 검증이 켜진 curl로 내려받아 로컬 원본과 바이트 비교했다. 여섯 파일 모두 일치했다. 클라우드 프록시 인증서를 Chrome이 신뢰하지 않아 원격 브라우저 검수에만 일회성 테스트 컨텍스트에서 인증서 오류를 허용했다. 배포 파일과 저장소 검수 스크립트는 이 설정을 사용하지 않는다.

- Node 24.24.0에서 각 원본과 추출 함수에 초기 위치 (0,1.65,0), 속도 (0 또는 3,1.7,-27.72), 회전 (157,0,0)을 입력했다. 360스텝 뒤 네 경우 모두 상태 JSON이 일치했다. 충돌과 투구 조작 전체의 동등성은 별개다.
- 로컬의 실제 월드 배치와 게임 모듈을 브라우저에서 직접 호출한 고정 입력 시험에서 작은 문 통과, 미닫이문·낮은 펜스 정지, 야구장 입구 통과, 다섯 지점 왕복을 확인했다. 빗나간 공이 그물 앞 (-3.04,0.0366,-31.61)에 멈췄고 반대편 회수 실패와 같은 쪽 회수 성공을 확인했다. 이 시험은 위치를 직접 설정했다.
- Chrome for Testing headless shell 159.0.8154.112, WebGL 2 소프트웨어 렌더링에서 잠금 후 클릭마다 발생하는 원점 이동 이벤트를 재현하고 해당 이동량을 걸렀다. 브라우저 자동 입력에서 잠금 획득, API 해제 및 클릭 재획득을 확인했다. 실제 Mac, 물리 Esc 키와 마우스 감각, 120Hz 성능, 모든 이탈 경로, Godot 및 공통 자산은 미검증이다.
- 원격 실행 링크에서 안내를 거쳐 HTML과 5개 모듈이 200으로 로드됐다. 축구장 왕복 → 잠금 해제·재획득 → 감도 8에서 9로 변경 → C 후 W로 이동 → 야외 중앙 투구 및 반환구 포구 → D·W로 작은 문 통과 → 실내 F 진입 → C 후 F 종료까지 새로고침 없이 완료했다. 종료 좌표 (8.986,1.650,-43.844), 포구 2, 투구 1, 감도 9를 확인했다. 실내 투구는 모듈 시험 범위다.
