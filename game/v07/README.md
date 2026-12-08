# Catchball 0.7

Open `game/캐치볼-0.7.html` in a desktop Chromium browser with WebGL 2. It is a standalone HTML with no runtime CDN. Existing 0.6 is preserved.

WASD: move; mouse: view/aim; G: authorize one partner throw; hold C: crouch; tap Shift: final hand assistance; Space: jump; E/Q: glove/bare-hand recovery; hold/release left mouse: throw strength; hold right mouse and click/release left: full-power intent; V: side inspection; Esc: pause/settings. Developer Shift margin and post-key window are separate settings, with reset. A held/repeated/second Shift cannot retrigger an attempt.

Build from repository root:

```sh
python3 game/v07/build.py
```

The build writes the standalone HTML and an identical local `game/v07/index.html`. Generated logs, video, screenshots and local index are excluded from Git. Verification setup and commands: [VERIFY-README.md](VERIFY-README.md).

0.7 adds an authored pelvis/waist/chest rig, joint and finger volumes, explicit grip, strength-dependent stride/body rotation/glove recovery/follow-through, a compact crouched throw, and grass grain/mowing stripes on the existing floor. Ball ownership follows the actual glove/hand socket, with a single release event. Standing throws lock aim at lead-foot plant; short/crouched throws lock on button release. The existing ball flight kernel and contact coefficients are retained.

Chorded mouse input is handled through pointermove button transitions: browsers do not emit a second pointerdown while the other mouse button is held. Leg IK computes reachable pelvis height before arm solving. Recovery interpolates the real glove target rather than blending independent wrist/forearm local rotations after IK. It does not move an invisible collision socket separately from the mesh.

This is a development rig with visible limits, not final realistic art or calibrated motion capture. Close-up finger penetration, glove closure, deep-crouch knee appearance, extreme moving throws and joint transitions require human review. Automated browser sampling is not target-device 120fps, input-latency, human reaction-skill or real-ball aerodynamic validation. Test reports list actual executed, failed and unverified checks.

Three.js r170 is MIT; retain `game/v05-release/vendor/THREE-LICENSE.txt`. The existing OLB3 red-atlas direction data derives from YCB 055 / Calli et al. under CC BY 4.0; see `game/scan-preview/README.md`. Human and grass generation are authored code without imported character assets. The scan is not an MLB ball or a measured seam-height model.
