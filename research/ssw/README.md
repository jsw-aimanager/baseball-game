# SSW: 실밥이 바꾸는 후류 연구

| 단계 | 자료 | 상태 |
|---|---|---|
| 01 | [Looper 기준과 초기 모델](01-looper-benchmark/) | 공개 도표에서 평균 종점을 읽고 초기 모델의 한계를 확인 |
| 02 | [박리·압력 실험실](02-separation-model/ssw-lab.html) · [모델 설명](02-separation-model/SSW-02-박리압력-모델.md) · [재현](02-separation-model/재현.md) | 기존 방식과 박리·압력 후보를 같은 발사조건에서 비교; 본게임 미반영 |
| 03 | [공개 실측 대조와 탈락 후보](03-public-data-checks/) | TU Delft의 제외한 회전수에서 박리각 오차 2.16° → 1.79°지만, Looper 비교에서는 개선되지 않아 채택하지 않음 |
| 04 | [뒤쪽 실밥 직접 박리 진단](04-flow-gate/) | 앞쪽 실밥이 천이를 유발해도 뒷실밥의 직접 박리가 차단되는 문제를 분리 검증 |

02의 [전체 기준 계산](02-separation-model/model/ssw-engine-test.json)은 OLB3 대용 형상 96자세 × 실밥 높이 2개, 총 192비행이다. 0.889 mm에서 기존 → 박리 모델의 가로 범위는 3.20 → 5.30 mm. Looper 원본의 상·하 배치 차이 약 123 mm와 직접 대응하는 자세는 아니며, 재현 합격이나 모델 전체의 상한으로 볼 수 없다.

[Looper 저자 자료](https://baseballaero.com/2020/02/17/a-zero-gyro-seam-shifted-wake-pitch-the-looper-post-49/) · [박리 연구](https://doi.org/10.1007/s00348-023-03751-3) · [Garrett–Smith 공개 PIV](https://doi.org/10.26078/KAZW-5W98) · [TU Delft 공개 풍동 연구](https://repository.tudelft.nl/record/uuid%3A1d878b1b-09e0-4e07-b1ab-f15eb3c4b85c). 타인 논문 PDF·도판, 확인하지 못한 원시 데이터, 임시 다운로드는 올리지 않았다. 남긴 표는 공개 도표/표에서 옮긴 수치이며 자체 계산값과 분리했다.
