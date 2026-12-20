<a id="캐치볼-081--검수-스냅샷"></a>
<a id="저장소-안내"></a>

# 야구 게임 개발과 검수

캐치볼·불펜 실행 후보와 캠퍼스 설계를 각각 관리한다. 현재 공통 개발 기준은 [공통 지침](docs/개발-공통지침.md), 전체 문서는 [문서 지도](docs/README.md)에서 찾는다.

|주제|시작점|상태|
|---|---|---|
|캐치볼|[0.8.5 기준·실행 안내](docs/catchball-development/README.md)|0.8.5 시험판별 출처와 검수 범위 구분|
|불펜|[실행 후보·설계 지도](bullpen-pitching/README.md)|실행 HTML 존재. 변경별 사용자 검수 필요|
|캠퍼스|[계획 문서](docs/campus-map/README.md)|연속 공간 설계 단계, 캠퍼스 코드 미구현|
|실험|[실험실](lab/README.md) · [연구](research/README.md)|본게임과 별도 기록|
|Godot 이전|[2026-12-16 기획](docs/12월%2016일자%20고도%20이전%20프로젝트.md)|일자별 계획, Review N은 이번 정리에서 미검증|

실행 HTML을 열고 시작·입력·Esc/재개를 확인한 결과와 단순 링크 접근 성공을 구분한다. 0.8.5 기준을 이전 판의 성공 기록으로 대체하지 않는다.

## 이전 루트의 0.8.1 검수 스냅샷

아래는 0.8.1 당시 안내다. 최신 버전이나 현재 기본 조작을 뜻하지 않는다.

[실행 HTML](game/v08/catchball-0.8.1.html) · [검수 결과와 재현 절차](game/v08/evidence081/README.md) · [8m 왕복 영상](game/v08/evidence081/round8.mp4) · [측면 회수 영상](game/v08/evidence081/feet.mp4) · [수정 전](game/v08/evidence081/before.png) / [수정 후](game/v08/evidence081/after.png)

HTML을 다운로드해 Chrome 또는 Edge로 연다. 마우스로 조준하고 왼쪽 버튼을 놓아 던진다. C는 낮은 자세, Shift는 짧은 손 뻗기, E/Q는 글러브/맨손 회수, R은 보유 중 그립 수정이다.

양측 평균 구속과 편차, 서 있는 가슴을 기준으로 하는 파트너 조준, 사용자 수동 조준, 회수와 측면 수비, 기록판 위치를 조정했다. 28m 정면 고정 포구, 일부 높은 공, 연속 동작의 자연스러움은 미해결이다.

[빌드와 소스](game/v08/) · [이전 게임](game/README.md)

## 이전 스냅샷의 저장소 안내

| 폴더 | 내용 |
|---|---|
| [game](game/) | 게임 실행 파일, 버전별 소스와 검증 |
| [lab](lab/) | 게임과 별도로 실행하는 실험실 |
| [research](research/) | SSW 실측 비교, 실험 후보, 재현 스크립트, 이전 검증 보관본 |
| [docs](docs/) | 개발 지침과 초안 |

[SSW 연구부터 보기](research/ssw/) · [별도 박리·압력 실험실 HTML](research/ssw/02-separation-model/ssw-lab.html)
