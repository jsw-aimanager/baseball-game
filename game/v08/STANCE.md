# 0.8 낮은 준비 자세 후보

기준 0a689f7. 기존 C는 몸을 낮추면서 준비 포켓 목표를 무조건 지면 75mm로 보간했고 조준 높이도 0으로 감쇠했다. 이제 C 준비 자세에서 눈높이 기준 80mm 아래를 중립으로 두고, 보이는 위팔과 아래팔의 합에 시선 경사의 사인을 곱한 만큼 목표를 올리거나 내린다. 기존 팔 관절 IK와 손 이동 속도, 접촉 반경 75mm가 적용된다. 공의 위치·속도·거리·도착 시간을 읽지 않으며 기존 Shift, 송구, 줍기와 상대 동작은 유지한다. 80mm는 조작 시험값이다.

## 저공 시험

16m, 시드 15, 양쪽 설정 1500 RPM. Chromium에서 실제 입력을 보내고 입력 간격만 고정 스텝으로 진행했다. 릴리스 120ms 뒤 C를 누르고 조준은 아래 화살표 키 유지 시간으로 조절했다. 성공은 첫 접촉, 실패는 가장 가까운 순간의 수치다. 60km/h 설정에서 조준을 280ms 내렸을 때 원본과 수정본의 공 경로는 첫 접촉까지 공통 표본에서 같았다.

| 조건 | 관측 결과 |
|---|---|
| 원본 60, 아래 280ms | 1278ms 공 640mm, 포켓 355mm, 간격 335mm 실패 |
| 수정 60, C만 | 간격 88mm 실패 |
| 수정 60, 아래 280ms | 1250ms 공 817mm, 포켓 781mm, 간격 62mm 직접 가장자리 포구 |
| 수정 58, 아래 560ms | 1308ms 공 618mm, 포켓 677mm, 간격 72mm 직접 가장자리 포구 |
| 수정 60, 중립과 Shift | 400ms 발동은 너무 멀어 거절, 1090ms 발동은 실제 포켓 이동 후 1246ms 포구 |
| 수정 60, D 660ms 이동 후 Shift | 요구 거리 1.829m, 팔 길이 0.549m, Shift 이동 제한에서 거절 |
| 바운드 54, 아래 780ms | 1442ms 첫 바운드, 1482ms 간격 477mm 실패 |
| 땅볼 40, 아래 1020ms | 3040ms 구름 상태 표본, 3522ms 간격 816mm 실패. 공이 옆으로도 벗어남 |

공이 내려오므로 다른 시점의 높이는 다르다. 640mm는 종전 실패 순간의 수치다. 새 목표가 포켓을 앞으로 내밀어 공을 더 일찍 만난다. 땅볼 회수까지 합격시키지 않았다. 위 결과는 성공률을 나타내지 않는다.

## 반복 및 녹화

low-evidence의 first.webm과 side.webm은 별도 실제 시간 실행이다. 마우스를 90px 아래로 움직이고 상대 송구 동작 중 C를 눌렀다. 두 시점 모두 가장자리 접촉으로 잡혔다. 측면에서 무릎이 굽고 팔이 뻗는 모습이 보인다. 1인칭은 글러브가 하단에 나타나며 테두리가 공 일부를 가린다. 화면 표본이 드물어 포켓 안착과 움직임의 자연스러움은 보류한다. 다른 8/16/28m 기본 입력은 각각 한 번 왕복했으며 8m에서 R 인계, 취소, Esc 재개, 위상 편집, 릴리스 및 첫 적분을 확인했다.

Python·Playwright·Chromium 환경에서 game/v08을 작업 폴더로 사용한다. 필요시 CATCHBALL_BROWSER를 지정한다. 기존 로그는 low-evidence에 있다. 아래 첫 명령으로 빌드하고 stance_report.py로 동봉 결과를 검산한다.

```sh
python build_contact.py --output stance.html
python stance_report.py
python verify_stance.py --candidate stance.html --output controlled.json
CASES='[["lower",58,560,0],["down-limit",60,1500,0]]' python verify_stance.py --candidate stance.html --output lower.json
python verify_pointer_play.py --candidate stance.html --output trips.json
mkdir -p recording
python record_stance.py --candidate stance.html --output recording/views.json
```

기존 0a689f7 HTML에 CASES='[["aim",60,280,0]]'로 같은 조작을 적용하면 원본 비교가 된다. 오프라인 후보 SHA-256은 3c823dfb6686c0e5b695984ba6a74a52387a8dad891ef148aabd41fc2fad4e1c이다.
