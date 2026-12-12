# 0.8 포인터 잠금 전환

기준 7bce685를 보존한 로컬 실험이다. GRIP.md와 RANGE.md는 이전 버전 기록이다. 제품에서는 build_contact.py가 pointer.js를 삽입해 마우스 이동량만 처리한다. 렌더, 글러브, 포구, 송구, 공력은 건드리지 않았다.

## 원인과 변경

570×420 Chromium에서 시작 및 재개 버튼의 좌표 (232.5, 201.4)에서 잠금을 요청했다. 별도 마우스 입력 전에도 브라우저가 (−232, −201)을 movementX/Y로 전달했다. 원점 이동은 pointerlockchange 전후 모두 관찰됐고 그 순간 clientX/Y는 원점 또는 잠금 전 위치였다. 기존 게임은 이를 그대로 더해 yaw −0.696, pitch 입력 −0.5025 rad가 누적됐다. 해제 후 첫 좌표 (285, 210)도 이동량 (285, 210)으로 들어와 실제 이동 (53, 9)보다 컸다.

잠금 요청 전 좌표를 기억하고 전환 중 첫 유효 변위가 정확히 원점 이동과 맞을 때만 무시한다. 이 패턴을 관측한 뒤 해제 시 처음 들어온 이동량이 원점 기준일 때만 이전 좌표를 뺀다. 일반 상대 이동, 잠금 실패 및 후속 이벤트는 원래 감도로 통과한다. 시선을 중앙으로 보내거나 공을 참조하지 않는다.

## 결과와 한계

- 네트워크를 끈 Chromium에서 file URL로 열어 시작 1회, Esc 재개 6회, 중간 잠금 해제와 마우스 입력을 반복했다. 전환만으로 바뀐 시선은 원본 7/7, 수정 0/7이다. 최종 yaw와 pitch 입력은 0.567과 0.0225로 사용자가 움직인 값이 유지됐다.
- 8m에서 R 인계 후 투심 선택·취소, 해제 뒤 (+10,+50) 입력, Esc 재개, R 재진입과 포심 두 축 드래그·적용을 거쳤다. 재개·적용 전후 시선 (0.03, 0.125)은 같았고 해제 후 (−10,−41) 입력으로 (0, 0.0225)가 됐다. 실제 릴리스와 첫 비행 스텝 및 상대 포구가 이어졌다. 최초 시험은 송구 클릭이 그립 버튼에 맞아 재진입했다. play.json에 보존했으며 grip-retest.json은 버튼 밖으로 이동해 재시험한 결과다.
- 시드 15, 양쪽 설정 1500 RPM, 8/16/28m 각각 한 번씩 실제 왕복을 확인했다. 16/28m는 잠금 유지 상태에서 첫 포구 뒤 잠금을 풀고 시험에서만 각각 (+3,−33), (+3,−78) 픽셀로 겨냥해 850ms 충전했다. 자동 조준 기능은 없다. 성공률은 측정하지 않았다.
- 저공은 별도 16m 시험이다. 상대 설정을 60km/h로 낮추고 실제 게임의 2ms 적분을 키 입력 사이에서 진행했다. 릴리스 120ms 뒤 C만 누르면 공 높이 약 64cm에서 포켓이 약 36cm로 더 낮아 332mm 차이로 놓쳤다. 1090ms에 Shift도 누르면 1274ms에 54mm 차이로 포구했다. 지면 바운드, 자연 반응 속도나 다른 저공 조건은 검증하지 않았다.
- 헤드리스 브라우저에서 잠금 중 Playwright 절대 이동 명령은 반대 부호의 두 이벤트로 돌아오기도 했다. 이 입력은 실제 상대 마우스 조작의 증거로 쓰지 않았다. 상대 변위 보존은 별도 단위 검사로 확인했다. 실물 마우스, 다른 OS와 고해상도 배율은 미검증이다. 원점과 다른 좌표로 이동시키는 브라우저에는 같은 보정이 적용된다는 보장이 없다.

## 재현

Python, Playwright, Chromium과 Node를 준비하고 game/v08에서 실행한다. 필요하면 CATCHBALL_BROWSER로 실행 파일을 지정한다. 기존 pointer-evidence에는 원시 로그와 요약이 있다. 아래 명령은 새 파일에 기록한다. pointer_report.py는 동봉 로그를 검산한다.

```sh
python build_contact.py --output pointer.html
node pointer.test.mjs
python verify_pointer.py --candidate pointer.html --output transitions.json
python verify_pointer_play.py --candidate pointer.html --output games.json
SPEED=60 python verify_low.py --candidate pointer.html --output crouch.json
SPEED=60 LOW_SHIFT=1 python verify_low.py --candidate pointer.html --output shift.json
python pointer_report.py
```

HTML SHA-256은 5a9efa9b61a9f9eb451874b6583284e35eb423bda734a5052e192919e0211d2f이다.
