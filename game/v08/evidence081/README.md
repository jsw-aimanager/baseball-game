# 캐치볼 0.8.1 검수 기록

[실행 HTML](https://raw.githubusercontent.com/jsw-aimanager/baseball-game/main/game/v08/catchball-0.8.1.html)을 저장해 Chrome 또는 Edge로 연다. GitHub 화면에서는 파일의 **Download raw file**을 사용한다. 검증본을 main에 선별 반영했다. 기존 게임 파일은 유지했고 정식 릴리스는 만들지 않았다.

## 범위와 증거

- 기준 커밋 [d26b4c8](https://github.com/jsw-aimanager/baseball-game/commit/d26b4c85761a12fa36686b3d155147ff9fa4e41c). 최종 검수본에서 제목과 메뉴 버전 세 곳만 수정했고 그 외 바이트 일치를 확인했다. 새 HTML의 SHA-256은 `75fbf6790aa1d8e43751775df1aaeb00c1bdb355d19dd10c1c823d5e760136fc`이다.
- [8m 실제 입력 영상](round8.mp4)과 [발밑 정지구 측면 영상](feet.mp4). 첫 영상은 0.8.1에서 게임 캔버스만 녹화했다. 팝업과 HUD는 별도 레이어라 영상에는 나오지 않는다. 30fps로 변환하며 기존 프레임을 반복했다. 둘째 영상은 표시 수정 전 동일한 수비 코드에 공을 놓고 2ms씩 계산해 게임 시간 50ms마다 그린 20fps 영상이다. 실제 기기에서의 부드러움은 미판정이다.
- E로 회수하고 아래를 볼 때 기록판이 공을 덮었다. 글러브로 보유한 채 아래를 볼 때만 기록판을 왼쪽으로 옮겼다. [수정 전](before.png)과 [수정 후](after.png)는 같은 조작을 별도로 실행한 화면이다. 시선 각도에 작은 차이가 있고 글러브 윗부분은 화면 밖으로 나갈 수 있다.

| 검사 | 결과와 제한 |
|---|---|
| [버전 반영 후 실제 HTML](publish.log) | 8m 그립 취소·Esc 복귀·두 축 드래그·적용·재송구와 16m 왕복 통과. 조준할 때 브라우저 잠금 해제. |
| [실제 입력 기록](events.json) | 28m 정면 고정은 첫 포구 실패 후 지면·벽 충돌, 시선을 직접 올린 경우 왕복 성공. 28m는 최종 정지구 양발 조건 변경 전 측정. |
| [회수와 Shift](report.log) | 시드 15/16에서 E 저속 구름, Q 정지구 회수 후 재송구. 지지 발의 같은 앵커에서 100ms 이하 간격 표본은 뒤꿈치 이동 0mm. 신발 최저점은 지면 아래 5.76~6.08mm. 회수 전후 모든 프레임의 접지는 미확인. |
| [낮은 공 대조](control.log) | 16m 시드 15, 파트너 60km/h, 좌우 기준 -13cm. C만 누르면 120.7mm 차이. 한 번의 Shift는 릴리스 +1152ms에 포켓을 121mm 이동시켜 96ms 뒤 53.2mm에서 접촉. +500/+1300ms 실패. 실제 조작에서 한 번 성공했고 지연된 세 시도는 실패. 고정 타이밍 대조는 키 사이를 제어한 별도 시험이다. Space는 점프, 스쿱 전용 키는 없다. |
| [수비 33건](field.log) | 주입 장면 24건 성공. 발밑에서는 옆으로 공간을 만들고 감속·회전한 뒤 화면 양발 지지를 확인한다. 측면 한 바운드와 높은 공은 각각 63.2/71.1mm로 기존 75mm 안에서 포켓 가장자리에 닿았다. 2.19m 이상 아홉 건은 실패했다. |
| [가상 점프](high.log) | 아홉 건 중 2건은 38cm 점프 곡선과 높이 상한을 가정한 격리 시험에서 닿았다. 2.44m 근처 나머지 4건은 경계 실패, 2.68m 이상 3건은 범위 밖. 상대 AI에 점프나 자동 포구를 추가하지 않았다. |
| [설정 이전](migrate.log) | 구버전에서 파트너 속도만 87로 바꿔 저장한 뒤 동일 브라우저 원점에 새 버전을 로드했다. 양측 기존 기본 각도 편차 180/16/13°는 0°가 되고 속도와 별도 지정한 값은 유지됐다. 새 버전에서 같은 각도를 명시하면 재로드 후 유지된다. 구버전에서 기본값과 동일한 수치를 직접 입력했는지는 판별할 수 없다. 기존 키는 보존한다. 서로 다른 file URL 사이 저장소 공유는 보장하지 않는다. |

## 프레임 분리

Linux Chromium 144.0.7559.109 headless, 570×420, DPR 1, 그림자 끔, 16m 시드 15, 정면 고정. 녹화·스크린샷 없이 첫 6초의 탭을 새로 열어 반복했다. WebGL이 보고한 장치는 ANGLE Vulkan SwiftShader Device (Subzero)였다. 이 실행기는 SwiftShader를 사용하도록 설정했다. [원자료](performance.json)와 [집계](base.log).

| 회차 | fps | 게임/실제 시간 | rAF 시작 간격 평균 ms | 게임 루프 ms | 렌더 제출 ms | 틱 함수 밖 ms |
|---|---:|---:|---:|---:|---:|---:|
| 화면 1 |9.78|1.002|102.29|21.55|3.29|77.41|
| 제출 생략 1 |55.51|1.000|18.02|4.00|0|13.99|
| 제출 생략 2 |1.52|0.305|656.04|34.18|0|621.78|
| 화면 2 |7.44|0.670|134.41|21.53|1.92|110.92|

performance.now로 측정한 메인 스레드 경과 시간이다. 운영체제의 순수 CPU 사용 시간이나 GPU 완료 시간은 측정하지 않았다. 틱 함수 밖 시간에는 브라우저 스케줄링, 합성, 대기가 섞인다. 화면 1과 2에서 루프 중 리그 갱신은 프레임당 약 15ms였고, 지연되면 한 프레임에서 여러 고정 스텝을 소화한다. 렌더 제출을 생략해도 긴 공백이 발생해 단일 게임 병목으로 확정하지 않았다. 최적화·공력·접촉 수정은 하지 않았다. 네 번 모두 첫 포구 이벤트가 발생했다.

## 재현

저장소 루트에서 Python 3, Node, Playwright와 Chromium을 준비한다. 측면 MP4 재생성에는 ffmpeg가 필요하다. 아래 명령은 PowerShell 기준이다. Windows 프레임 시험은 설치된 Edge의 일반 창으로 실행한다. 전원 연결, 같은 화면 배율과 전원 설정, 탭 전면 유지, 녹화와 개발자 도구 닫기, 하드웨어 가속 상태 기록 후 두 번 이상 반복한다. 새로 생성된 JSON의 gpu와 실제 시간을 확인한다. 자연스러움은 충분한 프레임과 1배속이 확보된 별도 영상으로만 판단한다.

```powershell
python -m pip install playwright
python -m playwright install chromium
cd game/v08
python build_contact.py --output rebuilt.html
Get-FileHash rebuilt.html
python recovery/perf/measure.py full1 skip1 skip2 full2
$env:DISTANCES='8 16 28'
python recovery/video_round.py --candidate catchball-0.8.1.html --output rounds.json
$env:DISTANCES='28'
python recovery/raised2.py --candidate catchball-0.8.1.html --output raised.json
python recovery/fps/control.py --candidate catchball-0.8.1.html --output inputs.json
python recovery/steps/record.py --candidate catchball-0.8.1.html --output recovery/fps/field.json
python recovery/fps/high.py --candidate catchball-0.8.1.html --output jumps.json
git fetch origin catchball-0.8.1
git worktree add --detach ../../../old081 d26b4c8
python ../../../old081/game/v08/build_contact.py --output old.html
python recovery/perf/migrate.py old.html
```

Windows에서 소스 개행을 LF로 보존하고 UTF-8 모드를 사용한다. 파일 해시 비교는 같은 환경의 빌드 기준이다. rounds.json의 실패 및 returns를 개별 확인한다. 테스트 프로세스가 종료됐다는 사실만으로 통과 처리하지 않는다.
