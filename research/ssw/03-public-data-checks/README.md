# SSW 실측 재현 루프: 1차
- 업데이트 결론: 보정 후보 폐기(실험용 소스만 보관). 실험실/본게임/GitHub 변경 없음.
- Knepper TU Delft 풍동 시험(https://repository.tudelft.nl/record/uuid%3A1d878b1b-09e0-4e07-b1ab-f15eb3c4b85c), Table 5.5: 30 m/s 매끈한 구, 표의 개별 영상 평균 박리각. 각 측의 0 RPM 값을 빼고 300·900·1500 RPM으로 후보 보정, 600·1200·1800 RPM은 제외 후 시험. 모델 기본식 2.156°, 후보 1.789° RMSE(n=6 top/bottom). 1개 Re, 한 장치, 각도 편차의 오차만 나타냄; 평균의 표준오차가 아니므로 통계적 개선 판정은 하지 않음.
- Looper 저자 공개 그래프(https://baseballaero.com/2020/02/17/a-zero-gyro-seam-shifted-wake-pitch-the-looper-post-49/): 상·하 배치 종점 방향을 투수 시점 기준으로 디지타이즈. 높은 실밥 0.889 mm 차이 X=122.68mm, Z=237.79mm, 낮은 0.6604 mm는 85.67/199.57mm. 오차는 표본 불확실성 추정치가 아님.
- 실험실의 임의 OLB3 자세 8개씩 동일 세트, Looper 위치·릴리스의 정확한 등록 없음. 높은 실밥에서 X 범위 기존 박리압력 모델 2.909mm → 후보 2.792mm, 위아래 38.104→38.032mm. 낮은 실밥은 X 3.382→3.266mm, 위아래 39.718→39.634mm. 매끈한 구에서 나아진 후보도 Looper와의 간극을 줄이지 못했음. 관측된 자세 범위이지 이 모델 전체 상한이 아님.
- 기존 비행 엔진 OFF 민감도: 기준 0.4396 s, 1°당 X 약 293mm(방위), 높이 약 294mm(고도), dt 0.5→0.25ms 일치. 높은 실밥 쌍의 공개 종점 차이는 발사각 0.4204°/0.8108° 차이만으로도 종점에서 수학적으로 재현됨. 실제 발사 오차를 확인했다는 뜻이 아니라, 초기조건 없이 종점만으로 공력 원인을 역추정할 수 없다는 대조 실험. 힘 환산은 비행시간 상수 가정의 크기 비교만 가능.
- 다음: 실밥-회전극 등록과 매끈구가 아닌 실밥 있는 회전구의 위상별 박리각부터 검증. Looper는 맞춤 데이터로 사용하지 않고 검증에 남김.
## 다시 실행 (Node, 네트워크 불필요)
```sh
node delft-smooth.cjs published-model/separation.js
node looper-identifiability.cjs published-model looper-plot-means.csv
```
기존/후보 파일은 분리 보관. TU Delft PDF는 첨부하지 않음.
