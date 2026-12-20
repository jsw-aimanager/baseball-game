# Q 실제 실행 검수 후속

2026-12-20 UTC. 기존 draft PR #2의 후속이며 main·불펜 H29·캠퍼스 코드는 수정하지 않았다.

## 복구 시도와 차단 단계

기존 wrapper와 실패한 Playwright CDN 다운로드를 반복하지 않았다. 개인 클라우드의 설치 경로를 확인했으나 사용 가능한 Chrome/Chromium 실행 바이너리가 없었다. 환경 목록에는 실행 가능한 다른 클라우드가 없었으며 사용자 데스크톱은 사용하지 않았다.

공식 [Chrome for Testing 배포 정보](https://googlechromelabs.github.io/chrome-for-testing/last-known-good-versions-with-downloads.json)에서 Stable 159.0.8154.112, linux64 배포본을 확인했다. [Google 공식 배포 ZIP](https://storage.googleapis.com/chrome-for-testing-public/159.0.8154.112/linux64/chrome-linux64.zip)을 별도 임시 폴더에 내려받았다. 다운로드는 209,036,698바이트였으며 Chrome --version도 159.0.8154.112로 응답했다.

ZIP 해제 후 보조 실행 파일의 실행 권한이 없어 crashpad가 실패한 문제는 임시 설치 폴더에서 복구했다. 그 다음 실행에서는 Chrome의 process_singleton_posix.cc에서 다음 환경 오류로 종료했다.

```text
socket() failed: Operation not permitted (1)
ptrace: Operation not permitted (1)
```

기존 wrapper 누락이나 CDN 403과 다른 장애이며 브라우저 실행 단계에서 발생한다. 이 환경 제한을 우회하려는 변경은 하지 않았다. [구조화된 결과](q-browser.json)의 blockedStage는 browser-launch-before-WebGL2다.

## 실제로 확인한 범위

|단계|이번 결과|
|---|---|
|공식 대체 배포본 다운로드·버전 확인|성공|
|Chrome 프로세스 실행|Unix socket 권한 오류로 실패|
|최소 WebGL2 context·GL_VENDOR/GL_RENDERER|이번 대체 브라우저에서는 도달하지 못함|
|동일 바이트 로컬 Q 제공|도구에 입력 해시 검사와 로컬 HTTP 제공 구현. 실제 브라우저 비교는 미실행|
|Q 공개 URL과 로컬 응답의 바이트 비교|브라우저 실행 전 실패하여 미검증|
|실제 시작·pointer lock·8/16m 포구/놓침·반환·Esc/재진입|미실행|

이전 클라우드 CUA 관찰의 GL_VENDOR/GL_RENDERER Disabled 기록은 기존 보고서에 남긴다. 이번 공식 대체 Chrome에서 얻은 값으로 바꿔 쓰지 않는다.

[분리된 검수 도구](../../tools/q_browser_health.py)는 최소 WebGL2 확인을 먼저 하고 성공한 경우에만 공개·로컬 Q의 동일 바이트를 확인한 뒤 각 8/16m의 설정·시작·키·마우스 입력을 수행한다. 게임 상태를 강제로 설정하거나 포구를 주입하지 않는다. 결과가 없으면 실패/미검증으로 남긴다. 이번에는 launch 차단 JSON만 얻었으므로 이후 경로의 도구 자체도 실제 실행 검증 전이다.

```sh
python tools/q_browser_health.py --browser /path/to/chrome --reference /tmp/code-health-Q-reference.html --output /tmp/q-browser-followup.json
```

참조 파일은 0e56a729265e5ffed616433ae929bab1aaea7bd9의 Q 원본이며 SHA-256은 17241af5ef2da9c4fda0290979dec7f92c9c33b3443872059daa7a9b3f29ba98이다. 임의 0.8.3이나 편집본은 도구에서 거부한다. 후속 진행 조건은 브라우저 프로세스와 필요한 IPC가 허용되고 WebGL2를 제공하는 승인된 개인 클라우드 테스트 환경이다. 실제 기기 120FPS나 Mac 성능 근거는 없다.

## 역사 0.5 어댑터의 현행 참조

원격 main ece00acc79fe1c0051f26807b8bee16ff78a4ed8을 읽기 전용 fetch한 뒤 추적 소스와 문서를 검색했다.

- tools/smoke_entries.py 19행은 여전히 v05-legacy-adapter를 기본 smoke 대상에 포함한다. 따라서 현재 검증 도구에는 직접 영향이 있다.
- 구형 어댑터 내부의 adapter-live.py·legacy-integration.py·parity041.py가 같은 실행 경로를 참조한다.
- 문서 목록과 과거 감사 증거에는 해당 경로가 남아 있다.
- main의 bullpen-pitching HTML 전체, game/v08 HTML, release HTML에서 v05-legacy-adapter 또는 v05-release/seams.js 문자열 참조는 발견되지 않았다. 이 정적 문자열 검색은 모든 동적 참조의 부재를 보증하지 않는다.
- 구형 index.html 1528행의 seams.js 누락은 여전히 실제 결함이며 해당 view.js가 OLB3Red를 읽는다.

권고는 원본 역사 실행본과 그 당시 실패를 보존하고, 기본 현행 검수와 역사 호환 검수를 명시적으로 나누는 것이다. 예를 들어 smoke 도구에서 역사 대상은 선택 옵션으로 실행하되 결과를 skipped 이유와 함께 드러내고, 전체 정적 검사에는 누락을 그대로 남긴다. 이는 지원 범위 변경 제안이며 이번에 검사 대상을 조용히 제외하지 않았다.

구형 어댑터를 실제 지원하기로 정한다면 별도 호환 후보에서 당시 seams 데이터의 출처·해시를 고정하고 누락 의존성을 연결한 뒤 기존 물리·공 소켓·입력 결과를 비교해야 한다. 현재 Q 또는 H29의 자산을 추정해서 붙이거나 원본 HTML을 덮어쓰는 방식은 권하지 않는다. 이번 후속은 구형 어댑터를 수정하거나 지원 중단으로 확정하지 않았다.

[처음 점검 보고서](README.md)
