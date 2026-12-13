# 캐치볼 0.8.2 · 공력 비교

[게임 다운로드용 HTML](game/v082/catchball-0.8.2.html) · [야구공 비행 실험실 2.2](lab/Baseball-Aero-Lab-2.2.html) · [패치 노트와 빌드](game/v082/) · [검증 수치](game/v082/results.json)

HTML을 내려받아 Chrome 또는 Edge에서 연다. 게임은 기존 A와 고정 RPM으로 시작한다. 설정의 공력 비교에서 연구용 박리·압력, 후류 회복, 하류 실밥과 감쇠를 선택할 수 있다. 연구실은 기존 2.1의 박리·압력과 감쇠로 시작한다. CFD 자료는 적용 범위와 실패를 확인하는 데 사용했다.

## 캐치볼 0.8.1 · 검수 스냅샷

[실행 HTML](game/v08/catchball-0.8.1.html) · [검수 결과와 재현 절차](game/v08/evidence081/README.md) · [8m 왕복 영상](game/v08/evidence081/round8.mp4) · [측면 회수 영상](game/v08/evidence081/feet.mp4) · [수정 전](game/v08/evidence081/before.png) / [수정 후](game/v08/evidence081/after.png)

HTML을 다운로드해 Chrome 또는 Edge로 연다. 마우스로 조준하고 왼쪽 버튼을 놓아 던진다. C는 낮은 자세, Shift는 짧은 손 뻗기, E/Q는 글러브/맨손 회수, R은 보유 중 그립 수정이다.

양측 평균 구속과 편차, 서 있는 가슴을 기준으로 하는 파트너 조준, 사용자 수동 조준, 회수와 측면 수비, 기록판 위치를 조정했다. 28m 정면 고정 포구, 일부 높은 공, 연속 동작의 자연스러움은 미해결이다.

[빌드와 소스](game/v08/) · [이전 게임](game/README.md)

## 저장소 안내

| 폴더 | 내용 |
|---|---|
| [game](game/) | 게임 실행 파일, 버전별 소스와 검증 |
| [lab](lab/) | 게임과 별도로 실행하는 실험실 |
| [research](research/) | SSW 실측 비교, 실험 후보, 재현 스크립트, 이전 검증 보관본 |
| [docs](docs/) | 개발 지침과 초안 |

[SSW 연구부터 보기](research/ssw/) · [별도 박리·압력 실험실 HTML](research/ssw/02-separation-model/ssw-lab.html)
