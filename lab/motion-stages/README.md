# 캐치볼 모션 실험 브랜치
본게임과 공력 코드에는 적용하지 않았다. 1단계의 중립 몸체로 시작하여, 2단계 접지에서 기존 2cm 기준을 충족하기 전에는 3단계 캐릭터 상태 판단으로 넘어가지 않는다.

## 현재 재현 상태
- 8장면, 독립 거리 재산출 59구간 및 40mm 주입 회귀 59건. 후보 v2의 최대 이동: 걷기 35.73mm, 뒷걸음 33.15mm, 복합 전환 29.72mm. 이 장면은 모두 실패이다.
- 같은 입력으로 v3에서 발 회전까지 풀어 보았지만 걷기 최대 오차가 41.97mm로 커졌다.
- 추가 소견: 걷기 610프레임에서 뒤꿈치와 앞축 두 고정 목표 사이의 수평 거리와 원래 발 두 점의 수평 거리 차이가 약 41.66mm였다. **기존 두 점의 수평 간격을 그대로 두는 보정에서는 두 목표 중 적어도 하나가 20.83mm 이상 어긋난다.** 2cm 조건을 스무딩 조절만으로 통과시킬 수 없는 사례다. 실제로 그 두 점이 동시에 고정돼야 한다는 뜻은 아니다. 출처는 `diagnose_overlap.py`의 계산과 `overlap.txt`.
- 다음 반복: 뒤꿈치 고정 → 지지점 인계 → 앞축 고정을 명시적으로 표현. 기존 59구간은 서로 다른 조건의 비교 대상으로 그대로 보존하고, 실제로 둘 다 접지하는 구간과 롤 구간을 구분한다. 전환 프레임에서 발이 튀거나 지면을 통과하면 실패로 기록한다. 발의 일부가 지지하는 구간을 분리하는 근거: [Kovar, Gleicher, Schreiner, Footskate Cleanup for Motion Capture Editing (2002)](https://research.cs.wisc.edu/graphics/Papers/Gleicher/Mocap/cleanup.pdf).

## 재현
이 폴더의 `stage2`에서 `python batch.py`를 실행한다. NumPy, SciPy가 필요하다. Neutral_FW는 `stage1`에, Neutral_BW/FR/SW/TR1은 `stage2`에 각각 놓는다. 원본은 [100STYLE 공식 페이지](https://www.ianxmason.com/100style/)에서 하나씩 받을 수 있다(CC BY 4.0). `stage1/neutral_export.py`로 MPFB2 원래 비율의 neutral.json을 생성한다. 원본 `base.obj`, `rig.mixamo.json`, `weights.mixamo.json`은 [MPFB2 3dd4b20](https://github.com/makehumancommunity/mpfb2/tree/3dd4b202ab5c2f1ac47e391d89302e0258ca3803/src/mpfb/data)에서 받아 순서대로 base.obj, rig.json, weights.json으로 준비한다. neutral.json SHA256: d59acc8bde0b9ab67283f457a86f3e07a32e6c1292bc4eb91808013d98640caa. HTML을 만들 때 Three.js r170(비모듈 외부 의존성이 없는 배포 파일)과 `build2.py`를 사용. 입력 파일을 저장소에 중복 올리지 않는다.
