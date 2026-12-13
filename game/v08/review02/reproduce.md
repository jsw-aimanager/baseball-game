# 검토 2 실험 절차

Python Playwright, Chromium을 쓰며 CATCHBALL_BROWSER로 경로를 지정한다. game/v08/review02에서 실행한다. 아래 명령의 before는 첫 검토 공개 커밋 d08e152에서 빌드한 독립 HTML용이다. after 파일은 두 번째 빌드로 만든다. 소스의 진단 훅은 데이터만 읽으며 브라우저 입력 사이의 시간을 제어한다.

```sh
python ../build_contact.py --output ../test.html
python moving.py --candidate ../test.html --output moving-before.json
python transition.py --candidate ../test.html --output transition-before.json
python varied.py --candidate ../test.html --output varied-before.json
python live_depth.py --candidate ../test.html --output live-before.json
DISTANCES='28 28 28 28 28 28' python live_depth.py --candidate ../test.html --output repeat-before.json
python inspect_plane.py --candidate ../test.html --output visible.json
python slices.py --candidate ../test.html --output slices-before.json
python approach.py --candidate ../test.html --output approach-before.json
python opponents.py --candidate ../test.html --output opponents-before.json
python summarize_entry.py before
python depths.py before
```

approach.py와 opponents.py는 이전 버전의 잘못된 포구가 있으면 종료 코드 1을 반환한다. 재현 시험은 출력 이름이 겹치지 않는 사본을 사용한다. moving, transition, varied는 중단된 결과가 있으면 그 다음 입력부터 이어 간다. 입력표의 gap과 깊이 및 이동량 단위는 mm이고 dot은 m/s다. controlled 표의 speed는 법선 방향 속도, vx는 횡방향 속력이다. moving·transition·varied의 speed는 상대 구속 설정이다. live_depth는 실제 시각 기반이며, 이벤트 시각이 달라질 수 있다. 격리 시험은 소유권 경계 확인용이며 정상 게임에서의 빈도를 추정하지 않는다.

두 번째 후보에서는 아래처럼 실행한다. 이 폴더의 측정 JSON이 포함된 재현 묶음으로 결과를 비교할 수 있다. 재실행 시 새 출력 폴더 사본을 쓰고 이전에 만든 after JSON을 덮어쓰지 않는다.

```sh
python ../build_contact.py --output ../entry.html
python opponents.py --candidate ../entry.html --output opponents-after.json
python slices.py --candidate ../entry.html --output slices-after.json
python approach.py --candidate ../entry.html --output approach-after.json
bash replay.sh ../entry.html after
python ../verify_phase.py --candidate ../entry.html --output phase-after.json
python ../verify_pointer_play.py --candidate ../entry.html --output play-after.json
python summarize_entry.py after
python depths.py after
python lifetime.py --candidate ../entry.html --output lifetime.json
python criteria.py
```

criteria.py는 저장된 양측 사례, 160+108개 원시 조건과 7+9개 게임 입력, 8/16/28m 왕복을 비교한다. 28m는 실제 마우스 이벤트 간격이 달라지면 첫 후보와 같이 실패할 수 있다. 정밀 비교의 전제는 같은 입력 시각과 같은 시드다.

기존 criteria.py에서 범위 밖 34번이 실패하므로 별도로 python audit_segments.py를 실행한다. 추가 분석이 성공하더라도 원래 실패 상태는 남는다. 시간표·좌표와 초기 시도의 차이는 RESULTS.md를 참조한다.
