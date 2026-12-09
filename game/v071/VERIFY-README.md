# Local verification for 0.7.1

Use one local Python entry point. Repeated runs use the existing JavaScript simulator, not a Python flight solver, and require no AI/API key or cloud service.

## One-time setup

Install Python 3 and run:

```sh
python3 -m pip install playwright
python3 -m playwright install chromium
```

On Windows, `py` can replace `python3`. An existing system Chromium/Chrome is also supported; `CATCHBALL_BROWSER` optionally selects its executable. No internal browser path is required.

## Build and repeat offline

From the repository root:

```sh
python3 game/v071/build.py
python3 game/v071/verify.py --full
```

The verifier prints pass/fail, returns nonzero on failure and writes `game/v071/evidence/verification.json`. Evidence, screenshots and generated HTML indexes are ignored by Git. Save an earlier report outside that directory before rerunning; `--previous saved-verification.json` compares build identity and test status. `tests/motion_analyze.py <motion-directory> --previous <old-motion-directory>` also emits CSV and numerical deltas.

The full suite includes:

- Physics regressions using the existing JS kernel.
- Controlled initial-state cases followed by real C/Shift/E/Q inputs: direct catches, finite hand movement, equal contact radius, timing/travel failures, paired C/standing, both defenders' grounders/bounces and pickup.
- Actual menu/keyboard/mouse 8m/16m return loops, repeated G and pause/resume. The 16m Shift is range-triggered; this is scripted regression, not blind human play.
- Small fixed-seed chest-plane bias diagnostics with mean and sample SD kept separate.
- Experimental skin A/B socket invariance, joint anchors and standing sole-height inspection through the standalone HTML served on loopback HTTP.
- Matched 8ms pose comparisons against the packaged baseline rig, including pre-release grip invariance and post-release rotation metrics.
- Four throw-intent trials and offline wrist/foot summaries.

Core fixtures start one explicit ball state in an in-memory test copy and then use the original kernel. They do not attract or repeatedly reposition an in-flight ball. Renderer-only core probes use reduced resolution without shadows for input timing. Neither numerical sample rate nor software-rendered captures certify target-device FPS, physical accuracy or naturalness.

## Optional videos

Install the FFmpeg command on PATH, plus Pillow and Playwright's video component once:

```sh
python3 -m pip install pillow
python3 -m playwright install ffmpeg
python3 game/v071/verify.py --full --fixed-video --bounce-video
```

`--fixed-video` renders actual-input sequences against a fixed simulation clock: original 2ms solver steps, nominal 30fps images sampled at 32/34ms, and one documented 6ms short-charge step. JSON retains simulation timestamps. This distinguishes frame omission from motion behavior; it is not realtime/hardware 30fps or 120fps evidence. The skin comparison renders both choices at the same physical frame.

`--bounce-video` compares the three standalone versions from an identical initial bounced ball. Missed balls are not forced into hands. `--video` records wall-clock videos of the normal trials. For the broader historical comparison/viewer route, first run `python3 game/v071/tools/build_rig_review.py`, then use `--comparison-video`.

A selective rerun such as `--full --only live071.py` reuses other results only if the HTML SHA-256 is identical. Reused results are marked, and replaced failures remain in `retest_history`; this is not a fresh full run.
