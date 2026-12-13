# 캐치볼 0.7.2.1

[실행 HTML](../캐치볼-0.7.2.1.html)을 내려받아 Chromium 계열 브라우저에서 연다. 공개 0.7.2의 [조작법](../v072/README.md)을 사용한다.

- 걷기와 달리기의 접지·보폭·감속을 분리했다. 옆걸음은 바깥발을 먼저 디디고 반대발을 따라 모은다.
- 공을 든 맨손의 대기 위치를 몸 가까이 내렸다. 1인칭에서 소매 단면과 글러브 포켓 안으로 보이던 손 표면을 정리했다. 상대 장갑 테두리 대비를 높였다.
- 글러브·맨손 회수의 고관절과 몸통 굽힘, 송구의 체중 이동과 팔로스루를 조정했다. 공력 커널, 실밥 데이터와 접촉 반경은 0.7.2와 동일하다.

## 빌드와 검사

저장소 루트에서 다음 명령을 실행한다.

```sh
python3 game/v0721/build.py
python3 game/v0721/evaluate.py quick --baseline "game/캐치볼-0.7.2.html" --candidate "game/캐치볼-0.7.2.1.html" --out results-local/quick
```

공개 실행본 SHA-256은 `35584f7370061462a0709c4d3e01b5649d9b8016546b5ad626645ae1e83515c3`이다. 릴리스 폴더는 0.7.2의 공용 런타임 모듈과 0.7.1에 포함된 CC0 시험 인체를 읽는다.

Linux Chromium/Playwright에서 같은 해시의 공개 HTML과 0.7.2 기준 HTML을 열어 `quick`을 실행했다. 두 버전에서 8m 벽시계 포구·인계·재송구와 일반 조작·Esc·W 두 탭 검사가 통과했다. 고정시간 연쇄 동작 검사에는 저공 회수 전이의 왼손목 경고 3건이 남았다. 16m·28m의 전체 `full` 검사, Windows/macOS 실기, 실기 120fps는 이번 공개본에서 확인하지 않았다.

[검증 모드와 Windows 명령](OFFLINE-EVALUATOR.md), [모션 출처](../v072/docs/MOTION-SOURCES.md), [Quaternius UAL 라이선스](../v071/assets/QUATERNIUS-UAL1-LICENSE.txt), [시험 인체 라이선스](../v071/assets/QUATERNIUS-LICENSE.txt).

기존 비교 결과: [0.7.2.1 아카이브](../../research/archive/catchball-0.7.2.1-quick/).
