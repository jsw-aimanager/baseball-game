# Local verification — 0.7 development build

Python 3.10+ and Playwright are required. No AI, API key or service is used. The repeat run uses local HTML and an offline browser context. Run commands from the source package root.

One-time setup (requires package downloads):

```sh
python -m pip install playwright
python -m playwright install chromium
```

On Linux, browser system libraries may also require Playwright's documented OS dependency installation. Mac/Windows use the same Python commands (`python3` or `py` can replace `python`). The runner uses an installed Chromium/Chrome if found, otherwise Playwright's installed Chromium. Set `CATCHBALL_BROWSER` to an existing browser executable to choose it explicitly. No internal browser path is required.

Offline repeat:

```sh
python game/v07/verify.py
python game/v07/verify.py --full
python game/v07/verify.py --compare game/v07/evidence/runs/PREVIOUS.json
```

Quick checks physics source identity, fixed-seed 8m/16m keyboard/mouse cycles, G wait/duplicate/rearm, C eye lowering, Shift repeated/both-key guard and setting reset, pause/resume, stable hold and hand-socket release/ownership. Full adds missed-ball recovery/rethrow, injected worker failures and glove motion sampling. No Python aerodynamic solver is added.

Optional video: first run `python -m playwright install ffmpeg`, then `python game/v07/verify.py --full --video`. Both quick and full modes run without FFmpeg when `--video` is omitted. Screenshots and per-test JSON are retained in `evidence`. A Playwright/OS failure returns nonzero, as do failed assertions and failed gameplay checks. A playable app with a regression is still a failed verification.

`evidence/verification.json`, `verification.txt`, `metrics.csv` and timestamped `runs/*.json` record tested items, skipped coverage, build SHA-256, seed, browser/OS/renderer and measured metrics. `--compare` records prior/current metrics; it does not claim equivalent rendering hardware or calibrated performance.

Scripted inputs use the real menu and key/mouse handlers with a read-only trajectory observer; they do not reproduce human timing skill. Browser automation unlocks pointer lock after observing its real lock event, then uses the game's existing fallback input. Natural motion, finger grip quality, ball/grass readability and target-hardware 120fps require separate human/measured checks. A C posture test alone does not verify successful low-ball catching. Missing coverage is listed explicitly in each report.

## Detailed input and joint inspection

`python3 game/v07/verify.py --full --focus` runs the additional four-mode motion, paired C and Shift-setting trials through the same entry point. These can take several minutes on software rendering. Any failed paired outcome returns nonzero.

`python3 game/v07/tests/focus.py --suite motion` records weak/strong/full/low-short input trials with fixed seed 15. `--suite low` compares standing/C after the same crouched preparation. `--suite shift` compares margin/window settings. `--out PATH` preserves a separate run; `CATCHBALL_RECORD=1` enables optional recording after FFmpeg's one-time installation. `python3 game/v07/tests/focus_analyze.py PATH` summarizes actual release velocities, local/world joint rotations and foot target error/slip.

Motion trials inject a read-only callback into a temporary in-memory copy of the HTML and use a separate inspection renderer/camera. They do not assign ball position/velocity, ownership or input state. Low/Shift trials reduce only test rendering to 320×240 and disable test shadows to keep software-renderer input sampling responsive. Both original and instrumented HTML hashes are recorded. This is not a claim about normal rendering performance. Matched release states, outcome differences and sampling limits are reported explicitly; an inconclusive input trial must not be called a pass.
