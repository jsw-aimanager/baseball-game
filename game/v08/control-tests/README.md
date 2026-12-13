# 0.8 실험판 · 양쪽 제구와 서 있는 가슴 조준

기준 c6799b4. 12월 12일 한국 시각 11:01:20부터 E/Q 회수의 후속 검토를 시작했으나 11:02 지시에 따라 제구를 먼저 구현했다. 이번 검증은 30분 검토 완료 횟수에 포함하지 않는다. 11:08 편집 위상 대조, 11:09~11:10 실제 입력 왕복, 11:10~11:12 자세와 양측 독립성, 11:11~11:13 이동·잠금과 양쪽 포켓 회귀 순서였다.

## 선택 기준

- 야구 관점에서 수신자가 몸을 낮추는 것과 투수가 목표를 바꾸는 것을 분리했다. 서 있는 가슴의 기준 높이 1.33 리그 단위에 신체 배율을 적용한다. 기본 1.2768m이고 발밑 지면과 수평 위치는 수신자의 루트를 따른다. 기존 상대의 준비 시 1회 계산과 플레이어 수동 조준을 유지한다.
- 개발 관점에서 공 좌표에 난수를 직접 더하면 보이는 손에서 떨어진다는 문제가 있다. 대신 동작 진행률 20~49%에 손 목표에 몸 기준 XYZ 오차를 점진 적용한다. 기존 팔 관절 풀이와 보이는 손 소켓이 실제 위치를 정한다. 기록의 handCm은 요청한 오차다. 실제 좌표는 release.p에 m로 기록한다.
- 디자인 관점에서 여러 단위에 일괄 비율을 적용하면 기준 0인 각도와 위치에 오차를 줄 수 없다. 설정의 ‘제구 설정 · 나와 파트너’에서 각자 게인과 단위별 ±폭을 지정한다. [설정 화면](partner.png). 종합 게인 0~2에서 폭에 2−게인을 곱한다. 기본 1, 2에서 지정 변수의 오차 0이다. 바람·항력·실밥 계수 변동은 별개다.
- 사용자 관점에서 편집한 실밥까지 다시 무작위화하는 방식을 기각했다. 내 제구에서 명시적으로 선택해야만 편집한 위상에 오차가 적용된다. 이 경우 해당 송구의 월드 회전축을 기준으로 회전하고 무회전일 때는 월드 X축을 쓴다. 그립 자체는 저장하지 않는다. 숫자·프리셋·옵션은 브라우저 로컬 저장소를 사용한다. 차단되면 현재 창에서만 적용된다.

## 범위와 한계

속도 5km/h, 165RPM, 회전축 16°, 자이로 13°, 실밥 180°, 발사 좌우·상하와 XYZ 0이 기본 폭이다. 기준 RPM은 재현을 위해 둘 다 1500으로 초기화한다. 모두 개발용 잠정값이며 실측 분포나 손가락 역학을 재현했다는 뜻은 아니다. 기존 교대 순서의 난수 표본을 홀수 상대·짝수 사용자로 분리했다. 상한과 원형 각도 경계에서는 오차가 잘리거나 감긴다. 구속·RPM·관절 한계에서 표본 평균이 기준에 정확히 일치한다는 보장은 없다. 조준 목표 자체는 편차와 독립이다.

prepare와 release의 params.control에 nominal과 sampled를 구분했다. yaw와 elevation은 원래 조준에 대한 각도 오차다. 편집 시 phase는 null이며 grip-apply.local과 grip-release.hand의 곱이 기준이다. 이전 호환 필드 rx, ry, extension, yaw, pitch는 실제 좌표·속도 분석에 사용하지 않는다. release.p, v, w, q가 실제 비행 입력이다. 플레이어 거리 보정, 궤적 미리보기, 비행 중 유도, 새 공력식은 추가하지 않았다.

## 재현

game/v08에서 Python과 Playwright Chromium을 사용한다. 필요하면 CATCHBALL_BROWSER에 실행 파일 경로를 지정한다. 데이터 보존을 위해 아래 명령은 새 작업 복사본에서 실행한다.

```sh
python build_contact.py --output control.html
python verify_phase.py --candidate control.html --output control-tests/phase.json
python control-tests/check.py --candidate control.html --output control-tests/results.json
python control-tests/aim.py --candidate control.html --output control-tests/aim.json
python control-tests/partner.py --candidate control.html --output control-tests/partner.json
python verify_pointer_play.py --candidate control.html --output live.json
python verify_stance.py --candidate control.html --output stance.json
python review02/opponents.py --candidate control.html --output control-tests/rear.json
python control-tests/regress.py live.json stance.json
```

HTML SHA-256은 80c4ab378de2af676f9b1a70ffca94cbb420ed6e4445dc235aba7d51acf3cf00 이다.

- [목표 9건](aim.json)에서 시드 15, 8·16·28m 서기와 C 선행·후행의 목표와 릴리스 p/v/w/q가 거리별로 같았다. 이 시험은 같은 입력의 포구 성공을 요구하지 않는다.
- [이동 대조](partner.json)에서 인계 전 이동하면 준비가 취소돼 첫 시험이 시간 초과했다. 두 번째는 준비 시점과 인계 시작 시점 사이 0.000000116m의 잔여 이동 때문에 시간대가 다른 좌표의 정확 일치가 실패했다. 최종 시험은 준비 시점의 실제 루트와 그 시점의 목표 XZ를 직접 대조했다. D로 이동한 목표 X는 0.71999762m였고 인계가 시작된 뒤 A로 −0.68052m까지 이동해도 정지 대조와 릴리스 p/v/w/q가 일치했다.
- [독립성·상한](results.json)에서 시드 반복, 반대편 설정과 추가 표본의 독립, 게인 0·1·1.5·2, 지면·배율 변화, 새로고침 저장을 확인했다. 극단값 2048건의 최대 180km/h, 각속도 환산·단위 quaternion·방향 길이 통과. 좌우·상하 평균 오차는 +0.112°, −0.125°였다. XYZ 시험에서 사용자 13.43mm, 상대 12.29mm 움직였고 릴리스 손 좌표 오차는 양쪽 모두 0이었다.
- [편집 대조](phase.json)에서 두 축 마우스 편집 후 재조준해도 첫 적분까지 일치했다. 명시적으로 오차를 켠 별도 시드 15 시험은 −141.273°이고 p/v/w 동일. 이 경우 첫 스텝을 원래 무오차 기준과 비교한 수치는 의도적으로 0이 아니다.
- [실입력과 저공](regression.json)에서 8m 취소·재개·편집 및 8·16·28m 왕복 각 1회 성공. 실시간 타이밍에 따른 성공률은 미검증이다. 16m C 조준과 적시 Shift 성공, 무조준·이른 Shift·거리 밖은 실패했다. 바운드와 땅볼은 각각 실패했다. [양쪽 포켓](rear.json) 10건은 앞쪽만 허용했다.
- [이전 34번 경계 실패](../review02/RESULTS.md)와 [E/Q 0.04m/s 공 회수 공백](../review03/BOUNDARY.md)은 그대로 남겼다. 이전 268건 전체를 다시 실행하지 않았다. 실시간 발 미끄러짐·골반 튐·전신 충돌·1인칭 자연스러움은 미완료다. 오프라인 59구간과 3단계 격리 검증 22건은 실시간 합격에 산입하지 않는다.
