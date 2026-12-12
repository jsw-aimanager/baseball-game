# 캐치볼 0.8.1 · 검수 스냅샷

[실행 HTML](catchball-0.8.1.html) · [검수 결과와 재현 절차](evidence081/README.md) · [8m 왕복 영상](evidence081/round8.mp4) · [측면 회수 영상](evidence081/feet.mp4) · [수정 전](evidence081/before.png) / [수정 후](evidence081/after.png)

HTML을 다운로드해 Chrome 또는 Edge로 연다. 마우스로 조준하고 왼쪽 버튼을 놓아 던진다. C는 낮은 자세, Shift는 짧은 손 뻗기, E/Q는 글러브/맨손 회수, R은 보유 중 그립 수정이다.

양측 평균 구속과 편차, 서 있는 가슴을 기준으로 하는 파트너 조준, 사용자 수동 조준, 회수와 측면 수비, 기록판 위치를 조정했다. 28m 정면 고정 포구, 일부 높은 공, 연속 동작의 자연스러움은 미해결이다.

[검증 원본 f01ba6e](https://github.com/jsw-aimanager/baseball-game/commit/f01ba6e46e892869c0e9b43384482b7f947cd49b)에서 0.8.1에 필요한 파일만 가져왔다. 기존 0.7.3.1 파일은 보존했다. 재빌드는 여기서 `python build_contact.py --output rebuilt.html`로 실행한다. 원본이 의존한 빌더와 리그 및 뷰포트 코드는 [base](base)에 분리했다. 공통 자산은 [이전 버전의 자산과 라이선스](../v0731/LICENSE.MPFB-ASSETS.md)를 참고한다.
