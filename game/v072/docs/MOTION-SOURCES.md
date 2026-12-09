# Asset provenance and motion scope

## Human mesh

The experimental partner skin is derived from Quaternius Universal Base Characters (CC0), via the independently published mirror:

- https://github.com/programasweights/avatar
- Commit `a488723e3a93d73d5c562d88f8a85353c37bc721`
- `public/assets/character.glb`, SHA-256 `d6f3b64cab629f6ddca9ba063811aeffd3663a8a4e49ade47cd9505dc2bbd70f`
- Mirror ASSETS.md identifies `Superhero_Male_FullBody.gltf`, preserved geometry/weights/rest pose and a changed matte material.

Original CC0 text and the mirror MIT notice are included in assets. The mesh has 69 nodes and 65 deformation joints. It is mirrored in Z for the game's facing convention, recolored and driven by independent visual bones following the existing physical rig. Clavicle/neck offsets use original bind-space anatomy; visual calf length and toe mapping align the standing sole. Existing authored hands, gloves and actual grip/pocket sockets remain authoritative. No human body is added to the player's first-person view.

The original rig remains the default. Settings can enable the experimental skin. Near-view proportions and throw frames improve, but deep-C hip/leg deformation is not accepted. Painted clothing, superhero proportions and extreme-pose deformation remain limitations.

## Walk source

Quaternius and Gonzalo Furnier, Universal Animation Library Standard, CC0-1.0:

- https://github.com/RamonLinares/atlas-09/tree/main/assets/animations/quaternius
- Commit `1b8fb9d54160215c071c5a29a49b1c36dc01f0df`
- `UAL1_selected.glb`, SHA-256 `9585fe028b07a520c5ed9e2f5bf2edca3c77e51d0dae4cb99fcbe916ab8ada3e`

The mirror preserves source skeleton/channels and records free Standard-tier provenance. Original license/provenance accompany the source. Only Walk_Loop markers are adapted into swing ankle clearance, toe roll and damped pelvis motion; planted-foot IK remains. This is partial adaptation, not a full baseball mocap retarget. Side-step timing/lift, lateral weight shift and deceleration step lead are authored here; no dedicated external side-step/stop clip is claimed.

## Glove and throwing references

The glove geometry is original code, with wrist opening, thumb/finger silhouette, lacing and open H-web. No Wilson logo, product pixels or model is reused. The official Spring 2026 A2000 1786 description identifies an 11.5-inch infield glove with shallow pocket and H-web:

https://www.wilson.com/en-us/products/spring-2026-a2000-1786-115-infield-baseball-glove-wbw102657

This is not a measured replica or a multi-angle pixel reconstruction. Contact still uses the unchanged pocket-center proxy, not exact leather-surface collision. Residual finger/thumb intersection remains despite the cupped-palm and finger-wrap improvement.

Flat-ground deceleration and grounder research were references only; no figures or motion data were copied:

- https://pmc.ncbi.nlm.nih.gov/articles/PMC11258827/
- https://www.jstage.jst.go.jp/article/jjpehss/61/1/61_15035/_article/-char/en

Post-release upper-arm/forearm frames use parallel transport and finite world angular speed after phase .54. The actual .52 grip release remains before this change. A low-delivery trunk-fold reduction was reverted after a pre-release rotation regression. Remaining posture/naturalness limits are documented in README.md. The existing ball, seam and Three.js notices are preserved elsewhere in the repository.

## 0.7.2 constrained clip retarget

Walk_Loop, Jog_Fwd_Loop and Sprint_Loop markers now drive knee bend plane, swing foot/toe and pelvis under authoritative foot constraints. This is not full source joint-rotation retarget or licensed baseball motion. See development document 13 and the fixed-simulation comparison.
