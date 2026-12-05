# 돌출과 공력 가설 검사

독립 파일 캐치볼-0.3-OLB3-돌출실험.html에서 왼쪽 아래 ‘돌출·공력 가설 실험’을 연다. 0 또는 0.7874mm를 선택하면 단면 개념도의 세로 치수가 바뀐다. 별도 경험식 민감도 비교를 체크한 뒤 계산한다. 오른쪽의 OLB3 사진 기반 검사 패널은 기존 데이터다.

## 출처와 확인 범위

Brent Pomeroy, NASA Langley, Baseball Aerodynamics and Unsteady, High-Fidelity CFD, May 5 2023, slide 15 (PDF 16쪽).
https://ntrs.nasa.gov/citations/20230006483
공식 PDF를 직접 내려받아 문자와 페이지 이미지에서 stitch .031in, puff .018in, trough .011in을 확인했다. mm 환산은 각각 .7874, .4572, .2794다. 앞 slide 14는 WSU에서 측정한 미사용 rubbed MLB ball의 256만 점과 LaRC 측정을 설명한다. slide 15의 모델은 동일 stitch와 puff, 중심 질량 등 이상화 조건이다. 이 치수를 OLB3의 높이로 적용하지 않았다. 원본 페이지 이미지는 배포물에 넣지 않았다.

Kensrud 외, Relating baseball seam height to carry distance, 2015, DOI 10.1016/j.proeng.2015.07.216.
https://baseball.physics.illinois.edu/BaseballSeamHeightDistance.pdf
정해진 제품·발사 조건의 뜬공 시험에서 높이와 항력 관계를 조사한 자료이며 범용 높이-측력 보정식은 아니다.

Smith·Garrett·Dufour·Francis, How seams alter boundary layer separation points on baseballs, 2024, DOI 10.1007/s00348-023-03751-3.
https://link.springer.com/article/10.1007/s00348-023-03751-3
출판사 초록은 Reynolds 수와 실밥 배치에 따라 천이·박리가 달라지고 순간 관측도 달라짐을 보고한다. 단일 높이 배율을 SSW 물리 법칙으로 사용할 근거가 없다. PIV 자료는 https://digitalcommons.usu.edu/all_datasets/191/ 에 공개돼 있다.

## 512k 한정 판독

공식 512k의 OBJ와 자체 UV 사진을 읽어 295~303개 붉은 정점 표본과 주변 밝은 가죽을 비교했다. 최소제곱 구 중심에서의 반경을 사용하고 옆 가죽을 0.5~1, 1~2, 2~3mm의 근방으로 바꿨다. 붉은 부분과 가죽의 중앙 반경 차이는 각각 -0.112, -0.180, -0.182mm였다. 범위별 5~95백분위가 음수와 양수에 걸친다. height512-check.json에 수치를 기록했다.

이는 단면 높이의 교정된 측정이 아니다. 가죽 볼록함·공의 비구형·UV 경계·스캔/재구성 오차·샘플 선택이 섞여 있다. 특히 음의 값은 붉은 실이 실제로 파묻혔다는 결론을 지지하지 않는다. 정점별 표면 법선 높이·계측 오차·동일 실의 양쪽 기준 단면이 부족해 OLB3 돌출값을 채택하지 않았다. 16k·512k의 전체 크기가 일치해도 이 문제는 해결되지 않는다.

## 실험과 기본 게임 격리

기존 forces는 pressure * p.seam * 4로 경험적 실밥 힘을 계산한다. 실제 돌출 치수를 읽지 않는다. 실험은 이 Worker 복사본 안에서만 실밥 항에 h / .7874mm를 곱한다. 선택지는 0과 공칭값뿐이다. 시각 단면과 Worker에 전달하는 h는 같은 선택값이다. 양력·측력의 이 배율은 미보정 가설이며 보편 선형 법칙이 아니다. 항력계수와 마그누스 항은 기존 값이며 높이에 따른 항력 교정은 구현하지 않았다.

100km/h, 60RPM, axis35°, gyro0°, phase45°, two, yaw0/pitch.06rad의 동일 릴리스에서 공칭 ON과 0높이의 수신면 차이는 Δx=-3.1009cm, Δy=-1.9027cm였다. 이 숫자는 기존 경험식의 반응이며 현실 예측 오차가 아니다. 0높이와 실밥OFF의 위치는 완전히 일치했다. .001/.0005초 적분 차이는 공칭 약 2.12e-13m, 반복 결과도 일치했다. 기본 게임 3구 큐의 JSON이 계산 전후 일치했다. verify-height.py가 오프라인 Chrome Headless Shell에서 실행됐다.

단면의 폭과 sin² 곡선은 개념도이며 원본 단면 좌표가 아니다. 개별 구멍을 새로 만들지 않았다. 실제 힘 모델로 옮기려면 동일 공의 표면 단면·높이 불확도와 여러 속도·스핀·위상에서의 힘/압력/박리 시계열, 반복 시험 및 별도 검증 표본이 필요하다. 렌더링·포구·기본 공력·lab 코드는 이번 추가에서 바꾸지 않았다. 120FPS는 측정하지 않았다.
