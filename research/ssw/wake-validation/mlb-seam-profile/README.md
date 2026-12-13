# MLB 공인구의 이음부와 봉합실 측정 자료

[MLB 의뢰 위원회 2019 예비 보고서](https://baseball.physics.illinois.edu/HRReport2019.pdf) 그림 3·4를 [코드](read.py)로 판독했다. [CSV](bars.csv)는 막대 윗면 픽셀에서 환산한 근삿값이다. 연도별 제조 허용치나 현재 공의 규격으로 쓰지 않는다.

- 그림 3의 이음부 높이는 2013~2015 올스타전 전후 구분을 기준으로 첫 기간 약 0.89 mm, 다음 기간 0.84 mm, 2018년 0.78 mm, 2019년 0.77 mm다. 2019년 표본은 240개다.
- 그림 4의 저항이 낮은 공과 높은 공 각 12개의 이음부 높이는 약 0.74·0.88 mm, 봉합실 두께는 약 0.82·0.85 mm다. 보고서는 이음부 높이에서만 두 집단의 유의한 차이를 확인했다. 봉합실 두께에서 외부 노출 높이를 알 수 없으며 두 값을 빼서 가죽 높이를 정할 수 없다.
- 그림 2의 공별 항력계수와 이음부 높이 사이 결정계수는 약 0.35다. 양력이나 토크에 대한 분담률로 전용하지 않는다.
- 긴 변 1280 px로 렌더링한 뒤 y=250에서 자른다. 오른쪽 축의 범위가 서로 다르다. 한 픽셀은 각각 약 0.00090 mm, 0.00134 mm다. 수치의 자릿수는 검산용이며 표본 오차나 실측 정밀도를 나타내지 않는다.

## 108쌍 모델의 입력 제약

[Rawlings ROMLB](https://www.rawlings.com/product/ROMLB.html)는 flat seam으로 표기한다. [Smith 등](https://doi.org/10.1007/s00348-023-03751-3)의 박리점 판정에 쓰인 폭 약 10°는 반경 36.6 mm에서 호 길이 약 6.39 mm다. 이 값은 외부 이음부 전체의 대략적인 범위다. 바늘구멍 사이 거리나 중앙 홈 폭으로 동일시하지 않는다.

[2019년 MLB 공 72개 측정](https://baseballaero.com/2019/09/15/seam-height-ball-to-ball-year-to-year-variation-post-32/)은 평균 0.0314인치, 양 끝 0.025·0.039인치다. 지름 차이와 [인접 가죽 대비 최대 반경 차이 32회 평균](https://www.mdpi.com/2504-3900/49/1/162)은 기준이 다르다. [Kensrud 등](https://www.researchgate.net/publication/282553224_Relating_Baseball_Seam_Height_to_Carry_Distance)은 같은 공에도 다섯 가지 측정법을 비교했다. [ASTM F3460-21](https://store.astm.org/f3460-21.html)은 측정 방법 표준이다.

모델은 우선 전체 돌출 높이만 비교하고 개별 실의 노출량, 가죽 융기, 홈 깊이와 폭은 미확인으로 둔다. 같은 공에서 실이 지나는 단면과 실 사이 단면을 동일한 가죽 기준면으로 정합해야 한다. Looper는 보정하지 않았다.

## 재현

Python 3, Pillow와 Poppler가 필요하다. 원문 그림은 포함하지 않는다.

```sh
curl -fsSL https://baseball.physics.illinois.edu/HRReport2019.pdf | python3 read.py > check.csv
diff -u bars.csv check.csv
```
