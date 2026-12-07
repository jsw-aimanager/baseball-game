# 0.6 출처·변경 기록

- Three.js 0.170.0/r170, Three.js authors, MIT: https://github.com/mrdoob/three.js/tree/r170 . 원문 라이선스를 `game/v05-release/vendor/THREE-LICENSE.txt`에 보존했다. 런타임 파일은 기존 로컬 vendor를 사용하고 다운로드/버전 교체하지 않았다.
- YCB Object and Model Set, Berk Calli, Arjun Singh, Aaron Walsman, Siddhartha Srinivasa, Pieter Abbeel, Aaron Dollar (2015), `055_baseball_google_16k`, CC BY 4.0: https://ycb-benchmarks.s3.amazonaws.com/index.html , https://ycb-benchmarks.s3.amazonaws.com/data/google/055_baseball_google_16k.tgz , https://creativecommons.org/licenses/by/4.0/ . 기존 저장소가 추출한 red-atlas 24,177개 단위 방향과 같은 출처의 공력 부분표본을 그대로 사용한다. 원본 사진/로고/OBJ는 배포하지 않는다. 저자·제조사의 보증이 아니다.
- 데이터 파생 방법·좌표·오차 범위는 `game/scan-preview/README.md`를 보존한다. 0.6은 표본을 재측정/재추출하지 않았다. 변경은 이 방향을 SphereGeometry의 구 UV에 배치한 512×256 mipmap atlas와 근접 점 LOD이다. 힘 계수/실밥 돌출 측정이 아니며 MLB ROMLB 재현을 주장하지 않는다.
- 인물, 스킨 가중치, 손, 글러브, 발 IK, 오버핸드 포즈와 공간은 저장소의 기존 자체 절차 모델을 바탕으로 이 작업에서 수정/재생성했다. 외부 선수 애니메이션이나 게임 데이터를 가져오지 않았다. GLB/Blender 원본이나 외부 모캡을 새로 도입하지 않았다.
- Wilson A2000 1786 H-web/얕은 포켓은 형태 관찰 기준: https://www.wilson.com/en-us/products/spring-2026-a2000-1786-115-infield-baseball-glove-wbw102657 . 이번 환경에서는 공식 페이지가 열리지 않아 사진/영상 장면 분석 완료를 주장하지 않는다. 브랜드 로고·사진·메시를 추출하지 않았고 자체 비대칭 메시를 만들었다.
- 기존 공력은 경험적 모델이다. OLB3 방향을 쓰는 것과 실제 공의 힘을 실측했다는 것은 다르다. 지면·벽 계수와 AI의 발사각 휴리스틱은 게임값이며 실측 잔디/흙/인체 데이터로 표시하지 않는다.
