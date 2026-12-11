# 캐치볼 모션 실험 브랜치
본게임과 공력 코드에는 적용하지 않았다. 1단계의 중립 몸체로 시작하여, 2단계 실제 키 입력 접지를 통과하기 전에는 3단계 판단을 실제 전신에 결합하지 않는다. 판단 자체는 별도 실험이다.

## 현재 상태
- [2단계 오프라인 재생](stage2/nightly-0600/REPORT.md)은 고정된 8장면·59구간의 수평 발 이동을 20mm 이내로 유지했다. 입력이나 화면 체감의 합격은 아니다.
- [2단계 실제 키보드 시험](stage2/runtime/README.md)은 출발·정지·회전에서 골반 튐과 발 밀림을 재현해 미통과했다. 서로 다른 모션을 붙이는 프레임 조합을 비교했으며, 좌우 스텝턴·출발·정지 원본과 발 고정 전환을 보강해야 한다.
- [3단계 시선·판단](stage3/README.md)은 격리 실험만 통과했다. 먼저 실제 발 디딤을 검증하며, 4~7단계(포구·송구·연결·1인칭)나 본게임에 이 실험을 바로 이식하지 않는다.
- 기존 v2/v3 및 야간 실패 근거는 당시 파일에 보존한다. 증거를 삭제하거나 새 판정을 옛 빌드에 소급하지 않는다.

## 재현
이 폴더의 `stage2`에서 `python batch.py`를 실행한다. NumPy, SciPy가 필요하다. Neutral_FW는 `stage1`에, Neutral_BW/FR/SW/TR1은 `stage2`에 각각 놓는다. 원본은 [100STYLE 공식 페이지](https://www.ianxmason.com/100style/)에서 하나씩 받을 수 있다(CC BY 4.0). `stage1/neutral_export.py`로 MPFB2 원래 비율의 neutral.json을 생성한다. 원본 `base.obj`, `rig.mixamo.json`, `weights.mixamo.json`은 [MPFB2 3dd4b20](https://github.com/makehumancommunity/mpfb2/tree/3dd4b202ab5c2f1ac47e391d89302e0258ca3803/src/mpfb/data)에서 받아 순서대로 base.obj, rig.json, weights.json으로 준비한다. neutral.json SHA256: d59acc8bde0b9ab67283f457a86f3e07a32e6c1292bc4eb91808013d98640caa. HTML을 만들 때 Three.js r170(비모듈 외부 의존성이 없는 배포 파일)과 `build2.py`를 사용. 입력 파일을 저장소에 중복 올리지 않는다.

같은 원본 데이터가 준비돼 있다면 `python stage2/runtime/prepare.py`로 실시간 후보를 다시 만든다. Three.js는 저장소의 기존 r170 모듈을 직접 읽는다.
