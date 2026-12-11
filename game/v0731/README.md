# 캐치볼 0.7.3.1 접지와 그립

0.7.3 공개 커밋 `97256fc6f2bfc519b70ceb66e09ffd5b4bc6085b`의 게임 위에 만들어진 MPFB2 새 인체 후보를 수정한 독립 실행판이다. 동작 비교 기준은 새 인체 후보 SHA-256 `c00b853fab7f336c89a0e85a89d86369a0af5349247c8fe4ddd685d65d5c1f86`이다.

- 보행의 스윙 시작에서 월드 좌표 착지점을 정한다. 지지발의 목표 위치와 방향을 고정하고 다음 발을 디딜 때만 바꾼다. 이동 속도로 보폭과 스윙 시간을 맞추고, 지지발에 다리가 닿도록 골반 높이를 먼저 해결한다.
- 릴리스 뒤에는 마지막 렌더 손의 위치·속도에서 시작해 팔을 감속한다. 공을 쥔 동안에는 손 위치를 기존 소켓에 맞추고, 팔꿈치에서 손목까지의 축 주위 회전을 전완에 분산해 공 위치를 바꾸지 않는다.
- 오른손 엄지와 네 손가락의 말림과 공을 받치는 방향을 수정했다. 시험에서 실제 스키닝한 손 삼각형과 공 중심의 최근접점을 계측한다. `depth`는 표면 교차가 달라진 거리이고 `penetrating`은 공 반경보다 1 mm 이상 안쪽인 삼각형 수다. 판정 반경 변경은 없다.

## 3D 의존성

| 기능 | 실제 권한 | 새 모델이 하는 일 |
|---|---|---|
| 공 쥠 및 송구 | 원본 `updateRig()`의 `wp(r.grip)` 및 기존 릴리스 초기조건 | 원본 소켓 또는 실제로 쥔 공 좌표를 목표로 MPFB 손과 팔을 풂 |
| 포구, 회수, 홀드 | 원본 `step()`의 `r.pocket` / `r.grip` 및 `catchBall()` | 원본 포켓을 재현하는 글러브를 렌더함. 송구 중 빈 글러브는 수신 판정과 분리된 시각 배치 사용 |
| 상대 조준 | 원본 `prepareThrow()`의 숨은 `releaseProbe`와 기존 가슴 기준점 | 새 흉곽 및 손은 시각 참조점이며 AI 조준 입력으로 쓰이지 않음 |
| 1인칭 카메라와 이동 | 원본 `feet(sim)`, `eye6()`, 마우스 yaw/pitch | 스킨의 새 머리·발이 카메라나 게임 루트를 구동하지 않음 |

현행 공 비행과 접촉은 3차원 월드 벡터에서 수행된다. 남은 의존성은 현재 화면에 보이는 스킨과 물리 권한이 서로 다른 리그에 있다는 점이다. 이번 후보는 그 경계를 유지했다. 다음 통합은 새 리그를 고정 물리 스텝에서 먼저 갱신한 후 공을 든 손의 홀드→인계→릴리스 한 갈래를 새 소켓에서 읽고, 기존 상대 조준 보정과 8/16/28m 회귀를 같은 시드로 비교하는 것이다. 포켓과 카메라 권한은 따로 교체하고 검증할 수 있다.

## 재현과 라이선스

MPFB2 코어 메시·웨이트는 리비전 `3dd4b202ab5c2f1ac47e391d89302e0258ca3803`의 CC0 자산이다. 저장소에 공개 0.7.3 실행본과 변환된 CC0 메시·웨이트를 포함했다. 원본으로 메시를 다시 변환하려면 고정 리비전의 src/mpfb/data/3dobjs/base.obj, src/mpfb/data/rigs/standard/rig.mixamo.json, src/mpfb/data/rigs/standard/weights.mixamo.json을 각각 base.obj, rig.json, weights.json 이름으로 mpfb-source에 둔다. 이전 인체 후보 HTML은 비교 검증 시 별도로 사용한다. 자세한 수치와 미검증 범위는 [검증 결과](./VERIFICATION.md)에 있다. [MPFB2 자산 라이선스 원본](https://github.com/makehumancommunity/mpfb2/blob/3dd4b202ab5c2f1ac47e391d89302e0258ca3803/LICENSE.ASSETS.md)

저장소 루트에서 실행한다. 첫 줄의 에셋 변환은 원본으로부터 다시 생성할 때만 필요하다.

```sh
python3 game/v0731/export_asset.py mpfb-source game/v0731/mpfb-player.json
python3 game/v0731/build.py
python3 game/v0731/check_build.py --optimized game/캐치볼-0.7.3.1-감사후보.html
python3 -m http.server 7343 --bind 127.0.0.1 --directory game
```

감사 브랜치에서 빌드는 `캐치볼-0.7.3.1-감사후보.html`을 별도로 만든다. 공개 파일은 덮지 않는다. 파일·검증 경계는 [실행판 표](../../README.md)를 본다.

다른 터미널에서 Python Playwright, Chromium, Pillow, FFmpeg를 사용한다.

```sh
python3 game/v0731/verify.py http://127.0.0.1:7343 evidence/live
python3 game/v0731/poses.py http://127.0.0.1:7343 evidence/poses
python3 game/v0731/walk.py http://127.0.0.1:7343 evidence/walk --before /path/to/previous-mpfb.html
python3 game/v0731/compare.py http://127.0.0.1:7343 evidence/throw --before /path/to/previous-mpfb.html
```

`verify.py`는 실제 브라우저 키·마우스와 벽시계를 사용한다. `walk.py`는 실제 W/A를 누르고 고정 스텝을 진행하며 이전·수정 후보의 게임 루트 경로를 비교한다. `compare.py`는 동일 시드·강도의 통제 송구로 두 스킨을 같은 시점에서 계측한다. 촬영용 렌더링 비용은 게임 프레임타임이나 120 Hz 실측과 무관하다.
