# Cecil 1 — full-body facial animation V5 review checkpoint (2026-11-22 ET)

## Status: GENUINE WORKING CANDIDATE — owner review pending

Recovered and SHA-verified private **full-body** Cecil 1 (original photographed head/neck/shoulder cap, Genesis 9 body, fishing outfit and props), not a fake face or alternate stand-in.

- Persistent private Library source /Cecil1-Facial-Recovery.zip SHA256 archive can restore Cecil1-Fishing-Facial.glb from /Cecil1-Custom-Clothes-Candidate.glb using embedded restore.py.
- Source rebuilt and verified: `Cecil1-Fishing-Facial.glb`, **30,858,400 bytes**, SHA256 **ce4f3b233448a13acd8570535eade55664ed02d6148688a2970da8acaeeaa789**.
- NEW review GLB in generating ChatGPT conversation: `Cecil1_FullBody_FaceAnimations_V5_REVIEW.glb`, **31,035,452 bytes**, SHA256 **943d7c7b6d0f7c69435e39a5c8806e865b7d5625adfb15cb541cb950ee028b51**.
- NEW phone HTML viewer in generating conversation: `Cecil1_Dad_FullBody_Facial_Animations_V5_PHONE_Viewer.html`, **29,556,944 bytes**, SHA256 **e94fdfa5161d7165d295465d732e89626c193694b386e1264f7fa6e1595bf87d**. Self-contained Three.js/gzip embedded exact derivative GLB. It has face/full-body cameras, selectable clips, pause/play/speed/loop/scrub, and all 24 manual morph sliders.
- Actual local derivative builders: `/mnt/data/dad_facial/build_fullbody_v5.py` and `/mnt/data/dad_facial/build_viewer_v5.py`; QA manifests `Cecil1_FullBody_Facial_V5_QA.json`, `Cecil1_FullBody_Facial_V5_Viewer_QA.json`. Those container paths are **not** a guaranteed durable backup. Restore source from Library if session lost; derivative outputs available as current conversation attachments.

**Changes:** Nine new non-destructive 30fps glTF facial morph-track clips:
1. Dad 01 · Natural idle (8.0 s)
2. Dad 02 · Friendly greeting (5.1 s)
3. Dad 03 · Telling a story (10.0 s)
4. Dad 04 · Listening (7.0 s)
5. Dad 05 · Warm chuckle (4.9 s)
6. Dad 06 · Skeptical huh (4.5 s)
7. Dad 07 · Watching the float (8.2 s)
8. Dad 08 · Concerned reaction (5.1 s)
9. Dad 09 · Reference smile (4.2 s)

Source head/eye/teeth morphs, skin materials, original texture and binary mesh data, 138-joint original G9 body skeleton, and **all 44 original animation definitions** retained. Total new GLB animations **53**. Face animations drive existing 24 facial morphs on original head node 138 with no new large head/neck rotations. Eye blinks left/right are independent; upper teeth remain static during jaw opening; lower jaw/teeth animate with jaw morph. Morphs restrained to avoid compounded broad smile/jaw distortion.

**QA:** GLB imported independently in trimesh (60 geometry sections / 218 scene graph nodes). All 9 clips have native glTF keyed `weights` channels; native tracks include all 24 weights. Geometry sample tests at 31 points per clip found zero inverted nondegenerate facial triangles; entire source BIN is byte-identical prefix of output BIN, preserving original mesh and texture data. JavaScript syntax PASS. Browser **mock-render** parsed exact genuine full GLB and confirmed nine clip labels, playback state, scrub, and 24 sliders, with no JS errors. Real WebGL Chromium visual test not possible in local sandbox (`THREE.WebGLRenderer: Error creating WebGL context`); **Android visual QA and likeness approval not yet done**. Facial speech motion is illustrative and NOT audio-synchronized. Facial clips not yet blended with fishing action tracks or deployed to the live game.

**Persistence limitation:** Library backup upload failed `library_storage_limit_exceeded`, even for small scripts; no original files deleted. New GLB/HTML are conversation artifacts only as of this checkpoint; do NOT claim archived in Library or GitHub. This private branch contains CHECKPOINT TEXT ONLY.

**Recovery handoff:** Open Issue #29. Recreate the original source with /Cecil1-Facial-Recovery.zip and source /Cecil1-Custom-Clothes-Candidate.glb (verify SHA), obtain current conversation V5 derivative attachments for the exact saved outputs. Do not overwrite approved original or production website; solicit owner device feedback before integration.
