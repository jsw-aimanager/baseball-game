# AAA 벤치마크와 적용 실험

이 문서는 [캠퍼스 현행 개발지침](07-현행-개발지침과-인수기준.md)의 실행 부속 문서다. AAA 외형을 닮게 만드는 것이 목적이 아니다. **잘 만든 게임에서 관찰 가능한 결과와 개발자가 밝힌 원리를 분리하고, 캠퍼스에서 작게 실제 구현해 효과를 검증한다.** 아래 링크는 조사 출발점이다. 직접 플레이를 수행하지 않은 항목은 공식 영상/문서에서 확인했다고 적고 최종 결과가 나온 것처럼 쓰지 않는다.

## 1. 기준 작품과 옮겨올 것

| 작품·원본 자료 | 공식 자료에서 확인할 것 | 캠퍼스의 적용 실험 | 하지 않을 것 |
|---|---|---|---|
| Red Dead Redemption 2 · [Rockstar 공개 인게임 영상](https://www.rockstargames.com/videos/1ook234t), [개발 인터뷰](https://www.rockstargames.com/newswire/article/9k1248838o7545/Red-Dead-Redemption-2-VG247-Interview) | 이동하며 일어나는 맥락형 상호작용과 공간이 이어져 보이는 방식. 영상은 내부 시뮬레이션의 증명이 아니다. | 운동장→불펜→문→훈련 동료를 1배속으로 이동한다. 같은 캐릭터·장비·시점과 상대 반응이 이어지는지, 상대가 보거나 들은 행동 전후로만 반응이 달라지는지 비교한다. | 맵 크기, NPC 숫자, 소품 장식이나 모든 시스템을 모방하지 않는다. |
| The Last of Us Part II · [Naughty Dog의 GDC Motion Matching 발표](https://www.naughtydog.com/blog/naughty_dog_at_gdc_2021) | 모션 검색/전환 접근이 공식적으로 확인됨. 개발 사례 자체에 시행착오가 있으므로 그 솔루션을 전제하지 않는다. | 걷기→정지→급회전→줍기→다시 걷기, 그리고 투구판 지지에서 릴리스까지 측면과 1인칭으로 비교한다. 발 미끄러짐, 관절 꺾임, 캐릭터가 순간이동하는 프레임, 독립 그립 마커 오차를 분리한다. | 본편 모션 캡처나 코드를 가져오지 않는다. 데이터 규모와 테스트가 부족한 상태에서 전체 Motion Matching을 이식하지 않는다. |
| Forza Motorsport · [Turn 10 공식 개발자 설명](https://forza.net/news/forza-motorsport-developer-direct), [Builders Cup 소개](https://forza.net/news/forza-motorsport-builders-cup) | 트랙의 환경 변화가 보이는 장식과 주행 결과 양쪽에 연결되는 설계. 차량/타이어 수치는 야구에 해당하지 않는다. | 동일한 발사 상태로 건조 구역을 먼저 비교한다. 잔디·흙·마루/콘크리트, 그물·패드·견고한 구조물의 최초 접점, 바운드, 회전과 구름, 소리를 비교한다. 동일한 세팅에서 사람과 공이 공간 경계를 넘을 때 환경이 같이 바뀌는지 확인한다. | 임의 숫자를 실제 측정처럼 적지 않는다. 반응 없는 비 효과가 환경 시스템의 완료는 아니다. 젖음은 건조 검증 뒤 실제 영향과 함께 추가한다. |
| MLB The Show 26 · [공식 RTTS 매뉴얼](https://mlb26.manual.theshow.com/en/rtts-1.html) | 고교 오프닝과 커리어 목표가 이미 존재한다. 이 사실에서 상대 신뢰의 구현 방식이나 성능은 추론하지 않는다. | 차이는 벤치 밖 1학년이 1인칭 훈련을 실제로 하고 기회를 얻는 것. 무보상으로 한 세트를 더 할지 먼저 관찰한 뒤 어떤 행동을 누가 봐서 기회를 제안했는지 묻는다. | 선수 직무와 진로를 튜토리얼 뒤 잠그거나 전체 경기/시즌을 먼저 만들지 않는다. |
| Rainbow Six Siege · [Ubisoft의 Audio Status Report](https://www.ubisoft.com/en-us/game/rainbow-six/siege/news-updates/HyDyYTuRkWtyYQ3WDFeEL), [Daybreak 안내](https://www.ubisoft.com/en-ca/game/rainbow-six/siege/news-updates/seasons/daybreak) | 가림과 개구부가 소리 경로를 바꾼다는 공식 설명. 소리 엔진 자체를 모방할 필요는 없다. | 동일한 미트 타격 원음을 같은 거리에서 직접·열린 문을 경유·닫힌 벽 뒤로 녹음 비교한다. 야외와 실내의 잔향이 출입 경계에서 자연하게 이어지고, 미트 소리가 중복 재생되지 않는지 확인한다. | 화면 필터처럼 잔향을 일괄 덮지 않는다. 전술 게임의 틀이나 에셋은 사용하지 않는다. |

광원·재질과 카메라 비교에서 추가 게임을 채택하려면 ‘실제 공간의 비례와 재질 차이가 플레이 시점에서 읽히는 장면’을 기준으로 고른다. 트레일러의 시네마틱, 리플레이 카메라, 보정 이미지는 실시간 시점과 따로 분류한다. 공개 영상·자료에서 기능을 볼 수 있더라도 내부 엔진의 특정 구현을 미확인 상태에서 주장하지 않는다.

## 2. 라이브러리와 자료 후보

- **에셋:** 현재 Three.js 버전의 [GLTFLoader](https://threejs.org/docs/pages/GLTFLoader.html), [MeshStandardMaterial](https://threejs.org/docs/pages/MeshStandardMaterial.html), [InstancedMesh](https://threejs.org/docs/pages/InstancedMesh.html), [KTX2Loader](https://threejs.org/docs/pages/KTX2Loader.html)를 검토한다. 기존 H29 에셋과 텍스처 보존이 우선이다. 텍스처는 표면 의미와 치수에 맞고 같은 영역의 색·법선·거칠기 UV가 맞아야 한다. 근접 미트와 운동장 원경은 필요 해상도가 다르다. [Poly Haven 라이선스](https://polyhaven.com/license)를 확인하되 자연 잔디를 인조잔디라고 부르지 않는다. 압축과 인스턴싱은 실제 로딩·프레임 병목이 있을 때만 A/B하고, 모든 인스턴스 그림자를 꺼서 시각의 깊이를 잃지 않는다.
- **인체:** [Blender 공식 IK](https://docs.blender.org/manual/en/4.2/animation/constraints/tracking/ik_solver.html)와 [CMU 모캡 카탈로그·사용 조건](https://mocap.cs.cmu.edu/)을 검토한다. CMU에는 야구 투구 자료가 있지만 손가락 접점이나 해당 실측이 마운드에서 있었음을 대신 증명하진 못한다. 데이터 자체 재판매 제한을 포함한 사용 조건을 지킨다. [Driveline 데이터 라이선스](https://github.com/drivelineresearch/openbiomechanics/blob/main/LICENSE-DATA.md)는 상업적 사용을 제한한다. 권한을 확인하지 않은 가입제·비상업 자료는 배포 빌드에 넣지 않는다. [Nissen 등 마운드/평지 비교 연구](https://pubmed.ncbi.nlm.nih.gov/24427428/)는 마운드용 스트라이드와 평지 자세를 분리하는 근거이지 모든 캐릭터를 표본 평균으로 움직이게 하라는 뜻이 아니다.
- **충돌:** [Rapier JS의 마찰·반발·콜라이더](https://rapier.rs/docs/user_guides/javascript/colliders/), [연속 충돌 검출](https://rapier.rs/docs/user_guides/javascript/rigid_body_ccd/), [JoltPhysics.js 원본 프로젝트](https://github.com/jrouwe/JoltPhysics.js)를 비교한다. 기존 공력·스텝과 결합할 때 연결부, 중복 중력, 마우스/프레임 지연, 로딩, 재현성부터 확인한다. 부하 측정과 반복 실험이 없는 엔진 교체를 금한다.
- **오디오:** [Web Audio PannerNode](https://developer.mozilla.org/en-US/docs/Web/API/PannerNode) / [ConvolverNode](https://developer.mozilla.org/en-US/docs/Web/API/ConvolverNode)를 먼저 비교해 장소별 거리·방향·잔향과 가림을 하나의 테스트에 올린다. 참고 영상은 소리의 질과 공간을 관찰하는 자료다. 배포 음원은 직접 녹음·제작 또는 사용과 재배포 권리가 분명한 자료를 사용한다.
- **플레이 설계:** [워싱턴대 튜토리얼 실험](https://grail.cs.washington.edu/projects/game-abtesting/chi2012/)과 [Mobius Digital의 실제 개발기](https://www.mobiusdigitalgames.com/news/filling-out-the-toolbox)처럼 게임별 학습 조건을 구분한다. 문맥 안내를 짧게, 자유 조작은 유지하며, 안내가 없어서 시작조차 못 하는지와 시작 후 재미가 없는지를 다른 문제로 검증한다.

## 3. 반복 작업 카드

각 병렬 작업을 아래 포맷으로 제출하고 통합 담당이 실행판에 합칠 것만 승인한다.

- **재현:** 사용자가 어디서 무슨 입력을 하면 어떻게 이상한가. 버전·장면·조건을 기록.
- **원본:** 공식 문서/개발자 발표/실제 플레이에서 확인한 구간. 직접 플레이, 클립 관찰, 기술 설명, 추론을 구분.
- **가설:** 어떤 변경이 왜 문제를 줄이는가. 대안과 제외 이유 하나씩.
- **구현:** 바꾼 코드·자산·설정과 권리, 기존판과 별도인 후보, 변경을 되돌리는 방법.
- **검증:** 실패를 먼저 재현한 검수, 동일 조건 전후, 예상 외 회귀 확인. 기준 화면·1배속 플레이와 입력 유형, 실기와 미검증 구분.
- **결정:** 채택/보류/기각, 근거, 다음 후보. 다음 작업에서 이번 결함을 가정으로 지워버리지 않는다.