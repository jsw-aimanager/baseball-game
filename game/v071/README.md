# Catchball 0.7.1 development build

The partner can use a CC0 Quaternius human visual skin driven by the existing physical rig. The original rig remains the default because deep-C hip/leg deformation is not accepted. Settings → 상대 인체 표시 selects the experimental CC0 skin or the original rig for A/B inspection. It changes rendering only. Player first-person arms/hands, both gloves, physical bones, pocket/grip sockets, contact radius and ball physics remain authoritative. The human mesh is not added to the player's first-person body. The original authored hands are retained on the partner too.

Build: `python3 game/v071/build.py`. Open `game/캐치볼-0.7.1.html`. Normal controls remain G ready once, WASD move, C low stance, Shift one reachable-hand assist, E/Q pickup, left mouse charge, right+left full intent, V inspection, Esc pause. Developer Shift settings move the real hand; they do not enlarge the contact radius.

Check: `python3 game/v071/verify.py --full`. Optional reproducible video bundle: `python3 game/v071/verify.py --full --fixed-video --bounce-video`. These are fixed simulation-time renders and a separately marked actual-input wall-clock comparison, not device FPS tests. See VERIFY-README.md for one-time dependencies and offline repetition.

Post-release upper-arm/forearm frames use parallel transport and finite world angular speed after phase .54; release at .52 keeps the baseline socket pose. A low-delivery trunk-fold reduction was rolled back after a pre-release rotation regression; palm cup and finger wrap are visual-only changes around the unchanged grip. Licensed Walk_Loop foot/pelvis markers remain blended with planted-foot IK. Authored side-step lift/timing, lateral weight shift and shorter deceleration step lead supplement it; no dedicated external side-step/stop clip is claimed.

Remaining limits: superhero-based proportions and painted clothing, authored rather than fully retargeted hands, approximate glove pocket-center contact rather than leather-surface collision, no human naturalness or target-device 120fps certification. Original 0.6/0.7 remain unchanged.
