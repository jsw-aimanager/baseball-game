# 회전구 근벽 원자료 선별과 고정 Re에서 양력 부호 반전

새로 확인한 [Kim 등 2014, 그림 2–4](https://doi.org/10.1017/jfm.2014.428)의 풍동 결과로 기존 모형을 검증했다. 계수 변경, 실밥 효과 추가, 투심 및 Looper 보정은 없다.

## 독립 힘 부호 검사

지름 150 mm ABS 회전구, α=ωd/(2U), ω는 rad/s다. 자유류에 맞서는 면이 adv, 따라가는 면이 ret다. 양력은 adv→ret를 양으로 정의했다. 그림 2의 힘은 센서 계측이고 그림 4의 후류는 별도의 중심면 DPIV다. 논문에서 명시한 부호만 사용했다. 영상 속도에서 힘을 역산하지 않았다. [저널](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/abs/inverse-magnus-effect-on-a-rotating-sphere-when-and-why/0E9FEF2880AA45C8B12587374C6F10EE)과 [본문 확인 경로](https://www.scribd.com/document/379418036/Kim-2014).

|Re|α|실측 양력 부호|후류 편향|기존 압력식 CL|
|---|---:|---|---|---:|
|100000|0.34|양|아래|+0.2885|
|100000|0.53|음|위|+0.4763|
|100000|0.80|양|아래|+0.7377|

따라서 이 세 조건의 부호열은 고정 부호 가설이나 회전율에 대한 단조 함수로 설명되지 않는다. 두 번의 부호 변화가 어디서 일어나는지는 이 세 점으로 결정할 수 없다. [기존 무실밥 극한](../smooth-pressure/)에서 각 방위의 국소 회전율을 α cosφ로 두고 기존 압력식을 구면 법선에 투영했다. 계산한 CL은 모형 압력의 3D 적분이며 마찰력은 제외했다. 원래 야구공 CFD의 α=0.20 압력 형상을 더 높은 회전율로 외삽한 스트레스 테스트다. 회전구의 실제 계수 크기를 예측했다고 해석하지 않는다.

특히 α=0.53에서 기존 박리선을 고정하고 방향 항 전체에 배율 g를 곱하면 CL≈0.0006355+0.4756676g다. g≥0 전 범위에서 음의 부호는 불가능하다. 96×720과 192×1440 격자에서 총 CL 차이는 0.00001 미만이다. 무회전 영점과 회전 반전에 따른 부호 대칭도 검사했다.

## 근벽에서 구별되는 상태

같은 논문 그림 3은 Re 140000, 중심면의 순간 속도 벡터 및 방위 속도 변동을 제시한다. 보고된 DPIV 공간 분해능은 0.0086d다. α=0.21에서 진행면이 먼저 박리하고, 0.28에서는 최초 박리 뒤 재부착하며, 0.60에서는 기포 없이 난류 경계층이 형성된다. 따라서 **높은 회전율에서 난류이면 항상 박리 기포를 거친다**는 가정도 이 사례와 맞지 않는다. 0.21에서 모델의 ret−adv 유효각은 −7.04°로 관측 순서와 반대인데도 압력 양력은 양수다. 맞는 힘 부호가 맞는 박리 과정을 보장하지 않는다. 나머지 두 경우의 힘 부호는 이 표에서 채점하지 않았다. 이 세 조건에는 동기화된 Cp 배열이 없고 100000의 세 조건과 합치지 않았다.

## 원자료 확인 기록

- [Milner·Scobie 원문](https://doi.org/10.1017/jfm.2025.10617), [Bath 논문 페이지](https://researchportal.bath.ac.uk/en/publications/ordinary-and-inverse-magnus-effects-on-rotating-spheres-laminar-s/), [Crossref](https://api.crossref.org/works/10.1017/jfm.2025.10617)를 대조했다. 논문별 Data availability 문구, 관련 파일 DOI 또는 보충 데이터 링크가 확인되지 않았다. 출판사 보충자료 안내 메뉴는 제외했다. [Bath 저장소](https://researchdata.bath.ac.uk/cgi/search/simple?q=Milner)에서 Milner 0건, rotating sphere 0건, Scobie 2건은 터빈 관련 [BATH-01619](https://doi.org/10.15125/BATH-01619)와 [BATH-00116](https://doi.org/10.15125/BATH-00116), Magnus 5건은 다른 분야였다. DataCite의 해당 논문 관련 식별자 검색은 0건이다. 이 범위에서 공개 짝자료를 확인하지 못했다. 전체 미공개를 증명하지는 않는다.
- [Semtex 공개 DNS](https://github.com/bensmith95/Semtex-Rotating-Sphere/tree/5921b05f2e7dcb2cd3a1c2db0e3a702d086712d4)의 실제 [MATLAB v7.3 파일](https://raw.githubusercontent.com/bensmith95/Semtex-Rotating-Sphere/5921b05f2e7dcb2cd3a1c2db0e3a702d086712d4/data/DNS_Re=10000_t=15.mat)을 열었다. 8,177,467바이트, HDF5 배열 X,Y,U,V,W,P가 각각 10×38720이며 원소 중복을 포함한다. X는 축방향 −6…6, Y는 반경 0…6이고 구면 반경은 1이다. 파일명 Re=10000, t=15다. 저장소의 별도 sphere 설정은 Re=100000이므로 혼동하지 않는다.
- 벽 표본 880개에서 V=Y이고 U=W=0이다. 따라서 저장 배열 V가 회전 성분이며 설정 파일의 변수 순서를 무조건 적용할 수 없다. 최소 벽 외부 거리는 반경의 약 0.000786이다. P와 속도는 공존하지만 정지 유체 안에서 회전을 시작한 축대칭 구다. 외부 균일 자유류 기준 Cp와 횡회전 조건이 없어 검증군에서 제외했다. DNS의 P를 야구공 Cp로 환산하지 않았다.

## 재현

연구 브랜치의 이 폴더에서 Python 3과 NumPy를 쓴다. audit_dns.py는 Debian libhdf5_serial_hl.so.310을 사용하고 파일 해시를 검사한다. 외부 파일은 저장소에 포함하지 않았다.

```sh
python3 force_sign.py > force_sign.csv
curl -fsSL 'https://raw.githubusercontent.com/bensmith95/Semtex-Rotating-Sphere/5921b05f2e7dcb2cd3a1c2db0e3a702d086712d4/data/DNS_Re=10000_t=15.mat' | python3 audit_dns.py
```

**중지 권고** — 동일한 검색과 계수 변경은 보류한다. 횡회전구의 동일 Re·α·위상·표면 좌표에 대응하는 부호 있는 전단 또는 벽 상대속도와 압력 배열이 확보되면 재개한다. Kim의 중심면 DPIV는 재부착 유무의 독립 대조로만 사용한다.
