# 캐치볼 0.8.3 PARK · 야외 시각 후보

[실행 파일](캐치볼-0.8.3.html) · [HF1 수정 기록](HF1.md) · [렌더링 코드와 검증 도구](../../game/park083) · [원시 기록과 포구 접근 PNG](../../evidence083/park/park-raw.zip)

HTML 한 파일을 Chrome으로 연다. H로 기본 → 상세 → 숨기기 전환. 설정에서도 선택 가능하다. 설치나 CDN 없이 오프라인으로 실행했다. 13,108,706 bytes, SHA-256 46d6f28abf0224d4f56665a57eba7bab708dde3124d3759083afc6e09b42213d. game과 release 모두 같은 파일이다. main은 변경하지 않았다.

## 같은 카메라로 본 차이

[8 m와 16 m 좌우 비교 영상](../../evidence083/park/compare.webm) · 같은 속도로 재생하며 녹화별 시작 오차는 상대 투구 중반 화면을 기준으로 맞췄다.

|거리|현재 main|HF1 (동일 송구 대조)|PARK|
|---|---|---|---|
|8 m|[1×](../../evidence083/park/pre_8_full_film.webm)|[1×](../../evidence083/park/hf_8_full_film.webm)|[1×](../../evidence083/park/park_8_full_film.webm)|
|16 m|[1×](../../evidence083/park/pre_16_full_film.webm)|[1×](../../evidence083/park/hf_16_full_film.webm)|[1×](../../evidence083/park/park_16_full_film.webm)|

|8 m · 릴리스 166 ms 후|야외 후보|
|---|---|
|![기존](../../evidence083/park/pre_8_full_film-mid.png)|![야외](../../evidence083/park/park_8_full_film-mid.png)|
|16 m · 릴리스 360 ms 후|야외 후보|
|![기존](../../evidence083/park/pre_16_full_film-mid.png)|![야외](../../evidence083/park/park_16_full_film-mid.png)|

메인 54fad6a와 비교할 때 실제 82 km/h가 되도록 이전 설정 100×.82와 새 설정 82×1을 사용했다. 2400 RPM, 축·자이로 0°, 시드 15, 게인 2, 조준 오프셋 0, FOV 55°, 1280×720. 상대 힘 변경으로 main 릴리스 높이는 약 22 mm 낮다. HF1과 후보는 같은 릴리스와 공력을 사용하고, 양쪽 수신은 릴리스 후 각각 330 / 710 ms로 일치했다. 자동 입력 왕복 녹화는 25 fps이므로 개별 물리 틱 검사는 JSON 기준이다.

## 무엇을 바꿨나

- 실내 천장과 높은 벽을 야외 방호망, 완충 패드, 지지대, 경계선, 외야로 바꿨다. 물리 벽과 천장 위치는 유지했다. 카메라에 따라 이동하는 원경 파노라마는 시차가 없다.
- 잔디를 운동장 전체 512×1024 단일 맵에서 거리별 두 스케일의 실사 텍스처와 예초 방향, 근접 22,500개 인스턴스로 바꿨다. 발 뼈 아래에 접지 음영을 추가했다. 기존 불투명 WebGL 화면을 다른 캔버스가 흐리게 하는 현상은 확인하지 못했다. 렌더 픽셀 비율은 1에서 기기 배율 최대 1.5로 바꾸고 CSS 크기를 명시했다. DPR 1 실기에서 측정했고 레티나 부하는 미검증이다.
- 기존 스켈레톤에 모자·챙과 스킨 유니폼, 글러브 손목의 48개 실땀과 가죽 표면 반응을 추가했다. 시각 지오메트리만 변경했다. 원본 얼굴과 글러브의 단순한 형태, 의복과 몸의 일부 겹침은 남는다. 실사 선수 품질이나 새 모션 캡처로 평가하지 않았다.
- [기본 영상](../../evidence083/park/park_8_full_basic.webm), [상세 영상](../../evidence083/park/park_16_full_detail.webm), [실패 영상](../../evidence083/park/park_8_full_miss.webm). 실제 릴리스에서 라벨과 초기 구속·RPM을 기록한다. 현재 속도와 상세 RPM·축·효율은 80 ms 간격으로 읽는다. 포구·통과·구름·정지 시 마지막 값을 고정한다. 양쪽 릴리스 기록은 별도 열로 남긴다. HUD 노드는 재사용한다.

![상세](../../evidence083/park/park_16_full_detail.png)

## 공과 회전

실제 반경 36.6 mm 및 포켓 판정 유지. 비행 공 시각 배율은 1 + 0.12 × smoothstep(2,16,카메라 거리) × smoothstep(0.12,0.76,가까운 손 또는 포켓 거리). 거리는 m다. 손에 붙었을 때는 1배다. 픽셀 최솟값은 없다. 투영 직경은 720 × 반경 × 투영행렬[5] / 광축 깊이로 계산했다. 아래는 같은 후보 프레임에서 보정 전후 px이며 안티앨리어싱 이후의 픽셀 개수는 아니다.

|거리|릴리스|+34 ms|중반|접촉 직전|
|---|---:|---:|---:|---:|
|8 m|6.67 → 6.67|7.43 → 7.67|13.14 → 13.22|155.20 → 155.20|
|16 m|3.25 → 3.25|3.42 → 3.82|6.53 → 6.82|186.54 → 186.54|

기존 화면은 물리 q를 직접 사용했다. 별도 회전축 보간이나 선형 화면 블러는 없었다. 현재 자세를 유지하면서 w를 공의 로컬 좌표로 회전한다. 표면의 현재 법선을 +ωΔt만큼 돌려 과거 해당 지점을 지나간 실밥을 찾는다. 현재 57% 이상에 뒤쪽 0.21~1.05 ms 다섯 표본을 비대칭 혼합한다. 35 rad/s 이하는 현재 표면만 쓴다. 공 윤곽과 중심을 옮기지 않는다.

[실제 송구 0·450·반대 2400·자이로 영상 ZIP](../../evidence083/park/spin-live.zip) · [60 fps 확대 검증](../../evidence083/park/spin60.webm) · [120 fps 확대 검증](../../evidence083/park/spin120.webm)

![회전 비교](../../evidence083/park/spin120.jpg)

확대 검증은 실행 파일의 구체와 셰이더에 실제 advance 함수를 적용한 오프라인 렌더다. 2400 RPM은 프레임당 ±240° / ±120°로 적분했다. 60 fps의 +240°는 표본으로 보면 −120°와 같아 역회전처럼 보일 수 있다. 120 fps에서도 실밥 대칭과 원거리 해상도 때문에 방향 판독을 보장하지 않는다. 원거리에서는 보정 폭도 작다.

## Windows 검증

RX 6700 XT D3D11 Chrome headless, 16 m 자동 입력, 기본 A, DPR 1, 영상 기록 없이 각 설정 두 번씩 교차했다. 첫 250 ms 시뮬 구간을 제외한 rAF p95 / p99 / 최대 ms다. 게임 속도는 1×다.

|그림자|main 두 회|PARK 두 회|
|---|---|---|
|켜기|7.0 / 7.2–7.3 / 7.3–7.4|7.0 / 7.1 / 7.1–7.3|
|끄기|7.0 / 7.1–7.2 / 7.2–7.4|7.0 / 7.1 / 7.1–13.9|

기본 그림자 켜기를 유지했다. 16 m 비행 벽시계는 PARK 707.8–708.7 ms, 리턴 923.3–930.6 ms. 그림자 OFF 한 번의 시작 직후 잔여 물리 시간이 386.8 ms까지 늘었다. 600 ms 이후 최고 잔여는 1.9 ms였다. 시작 부하, macOS, 활성 모니터, 실제 사람의 공 추적 성공률과 120 fps는 미인증이다.

## 출처와 재현

- [Poly Haven 라이선스](https://polyhaven.com/license) CC0. [Green Point Park](https://polyhaven.com/a/green_point_park)의 tonemapped JPG 5,782,949 bytes (MD5 7bfd07a2757c77242f7127dc8ca5dc1e)를 확인하고 Chrome에서 4096×2048 JPEG 1,661,844 bytes로 변환해 내장했다. 태양 방향과 그림자를 참고했다. HDR 방사 측정치 기반 조명은 아니다. [Grass Ground](https://polyhaven.com/a/grass_ground)의 1k diffuse 876,584 bytes (MD5 299047258586c762735b7284d3c662c3)를 내장했다. 그 외 신규 메시는 코드 생성이다.
- [MLB 앱 공식 기사](https://www.mlb.com/news/mlb-app-redesign-new-technology-2023)의 [상세 오버레이 프레임](https://img.mlbstatic.com/mlb-images/image/upload/mlb/w3crdwb9lcqyloz8sups.jpg), [PlayStation 공식 글](https://blog.playstation.com/2026/02/03/mlb-the-show-26-gameplay-revealed/)에서 연결한 [영상](https://www.youtube.com/watch?v=V1Gfv157EtE)의 [1](https://i.ytimg.com/vi/V1Gfv157EtE/1.jpg) · [2](https://i.ytimg.com/vi/V1Gfv157EtE/2.jpg) · [3](https://i.ytimg.com/vi/V1Gfv157EtE/3.jpg) 정지 프레임을 열어 정보 분리와 인물 대비를 참고했다. 영상 전체를 재생하지 않았다. 재배포 허가를 확인하지 못한 레퍼런스 이미지는 링크만 기록하고 게임에 넣지 않았다.
- 테스트 루트에 main의 release는 shipped083, HF1의 release와 game은 hot, 이 후보의 release와 game은 vis 아래에 놓는다. 설치된 Chrome과 Python Playwright를 사용했다. vbench.py pre_16_full_film park_16_full_film은 녹화, park_16_off_0은 성능 측정이다. spin.py는 Playwright Windows ffmpeg를 사용한다. 재빌드는 artHF에 위 두 자산을 green_point_park.sky와 grass_ground.jpg로 준비하고 park.js, detail.js, live.js와 buildV.py를 루트에 복사해 실행한다. 실험 모델 수정 기록은 HF1.md에 있다.
