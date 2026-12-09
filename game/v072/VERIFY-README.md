# 캐치볼 0.7.2 로컬 검증

Mac에서는 Python 3, Windows에서는 Python 3 또는 `py`를 사용합니다. Playwright와 Chromium은 처음에만 설치하면 됩니다. Chrome이 설치되어 있으면 `CATCHBALL_BROWSER`에 실행 파일 경로를 지정할 수 있습니다. 반복 실행에는 AI/API가 필요하지 않습니다.

```sh
python3 -m pip install playwright
python3 -m playwright install chromium
python3 game/v072/build.py
python3 game/v072/verify.py --full
```

전체 검증은 단독 HTML의 SHA-256을 작업 시작 시 기록합니다. 실행 중 해시가 바뀌면 중단합니다. `game/v072/evidence/verification-progress.json`에서 실행 중이거나 종료된 항목을 보고, 종료 후 `verification.json`에서 전체 결과를 확인합니다. `--previous <파일>`은 보존된 JSON과 비교합니다. 영상/일부 모션 검사에는 Pillow와 FFmpeg가 추가로 필요합니다. 검증 기록에는 전체 성공, 개별 실패, 실행하지 못한 항목을 구분합니다.

- `tests/input072.py`는 실제 메뉴·키·마우스로 자동 준비, Esc, 홀드·인계, W 달리기를 검사합니다. 16/28m의 고정 시선에서 관찰된 포구 결과를 기록합니다.
- `tests/screen072.py`는 8/16/28m에서 렌더 이미지의 공 픽셀 신호와 일반 키·마우스 입력을 사용합니다. 순수 입력 단계에서 엔진의 공 좌표나 예측 궤도를 읽지 않습니다. `CB_FIXED_SCREEN=1`은 시계만 고정하는 진단으로, 기기 렌더가 타이밍을 건너뛴 상황과 구분합니다. `CB_SCREEN_DISTANCES=16,28`로 범위를 지정할 수 있습니다.
- `tests/core071.py`는 물리 초기 상태가 통제된 포구/회수 검사입니다. 파일명은 기존 기반과의 호환을 위해 유지합니다. Playwright의 입력을 사용하지만 일반 플레이와 구분합니다.
- `tests/gait072.py`는 두 버전을 같은 입력 순서에서 옆·뒤 시점으로 비교합니다. 32/34ms의 고정 시뮬레이션 표본을 30fps로 인코딩하고 발 본의 세계 위치를 저장합니다. 벽시계 재생 성능을 측정하는 검사가 아닙니다.

Linux 소프트웨어 렌더링에서 볼 프레임을 놓칠 수 있습니다. 영상에는 화면 프레임·게임 시간을 구분해 기록해야 합니다. 안전·실측 공력·사람 자연스러움·목표 기기 120fps를 판정하려면 별도 장치/사람 검증이 필요합니다.
