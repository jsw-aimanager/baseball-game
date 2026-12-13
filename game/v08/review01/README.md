# 검토 1 재현

[검토 기록](REVIEW.md)과 별도로 원본 숫자를 남긴다. 명령은 game/v08/review01에서 실행한다. Python 3, Playwright, Chromium 및 녹화용 ffmpeg를 사용한다. 필요하면 CATCHBALL_BROWSER를 지정한다. 이전 독립 HTML은 로컬 23a565c에서 만든 파일이다. 공개 저장소에서는 현재 소스로 새 후보를 빌드한다.

```sh
python ../build_contact.py --output ../trial.html
bash matrix.sh ../trial.html trial
python backside.py --candidate ../trial.html --output rear-trial.json
python pre_video.py --candidate ../trial.html --output video-trial.json
python ../verify_pointer_play.py --candidate ../trial.html --output play-trial.json
python ../verify_phase.py --candidate ../trial.html --output phase-trial.json
python ../verify_stance.py --candidate ../trial.html --output stance-trial.json
```

backside.py는 물리적으로 잘못된 뒤쪽 포구가 남아 있으면 종료 코드 1을 반환한다. 이를 성공 조건으로 반전하지 않는다. assess.py는 두 후보의 비교용이며 전체 원시 JSON이 있는 별도 재현 묶음에서 실행한다. base와 next는 각각 수정 전후다.

- flight 표의 높이와 거리 및 법선 방향 깊이는 mm다. 포구 시점 또는 실패 시 최근접점에 기록했다. fromDepth는 같은 포켓 좌표계에서 2ms 전 공 중심을 투영한 값이다. 빈 칸은 표본이 없다.
- pickup 표에서 C 열 2는 200ms에 A로 취소했다. 실시간 로그의 최근접 거리는 저장된 표본 기준이다. 고정 스텝 원시 로그와 해상도가 다르다. live_roll.py, roll_route.py, bash repeat.sh ../trial.html trial, bash timing.sh ../trial.html trial은 실제 상대 투구부터 실행한다.
- ground_probe.py, ground_view.py, views_probe.py, continuity.py, support_probe.py, torso.py는 시험용 초기 공을 배치한다. path 표는 지지와 스윙을 포함한 발목 변위이며 지지 미끄러짐은 support_probe.py의 별도 결과를 참조한다. 지지 기록은 왼발, 오른발 순서로 스윙 진입 횟수, 뒤꿈치 최대 단일 수평 변화·구간 변위·최저 밑면·최고 밑면의 mm 값이다. 높이 최댓값 계산의 초기값은 0이므로 항상 음수인 밑면의 상한은 0으로 표시한다.
- 48개 조합은 verify_stance.py의 CASES 환경변수에 속도 [58,60,62,56,54,50]마다 아래 0~1120ms를 160ms 간격으로 넣었다. 실행 예시는 기존 verify_stance.py의 기본 입력 배열을 참조한다.

재현 묶음에는 초기 시도와 혼동하지 않도록 최종 후보의 검증 JSON을 exact/ 아래에 뒀다. 이 폴더의 파일을 비교할 때는 review01에서 python assess.py와 python summarize.py next를 실행한다. 새 실행으로 같은 경로에 쓰려면 별도의 사본에서 mkdir -p exact 후 기본 출력 이름을 exact/ 아래에 지정한다.

90픽셀 영상은 AIM_PIXELS=90 python pre_video.py --candidate ../trial.html --output aimed-trial.json 으로 재현한다. 기본값은 172다. 앞에 C를 누른 뒤 수동 마우스 오프셋을 주며 관찰용 카메라는 V로 전환한다.
