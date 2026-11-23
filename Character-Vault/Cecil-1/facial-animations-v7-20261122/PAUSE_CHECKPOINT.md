# Cecil 1 / Dad — V7 PAUSE AND RESUME CHECKPOINT
**Date:** 2026-11-22 ET  
**State:** Stopped at V7 at owner's request: "Ok save our progress here."  
**Approval:** V7 is a WORKING-COPY candidate; Samsung/owner visual acceptance has not been recorded.

## Source and version
- Genuine 30,858,400-byte original full-body `Cecil1-Fishing-Facial.glb` was recovered earlier from the user's private ChatGPT Library sources. Its verified SHA256 is `ce4f3b233448a13acd8570535eade55664ed02d6148688a2970da8acaeeaa789`. Preserve original exactly. 
- V6 input to V7: `Cecil1_FullBody_VideoHeadMotion_V6_WORKING.glb`, SHA256 `4ea12480f25a6053d82b7d60c712ec3b5efcf5226db144c984108c7771aeb6a7`.
- **Authoritative current working model:** `/mnt/data/cecil_work/Cecil1_FullBody_SkullJaw_Eyes_V7_WORKING.glb`, **31,467,840 bytes**, SHA256 `9ca00d3dd86120a63a74bd357605d794d614ad7e14da42534b088b37a1d29416`.
- **Matched compact mobile viewer:** `/mnt/data/cecil_work/Cecil1_Dad_Speech_Jaw_Eyes_V7_Phone_Viewer.html`, **30,117,335 bytes**, SHA256 `d7a93d29adf612a586de7e1c21f0d62fa1231809bc28531c9bd46575aa707ea6`.
- QA `Cecil1_V7_JawEyes_QA.json`, SHA256 `d20c32e832e5ed261f31fd69e48a57822e3cd05151d88975cfb1cfc127f8c095`; `Cecil1_V7_Viewer_QA.json`, SHA256 `48e57385d9e39e983cfe3bf8280c93c329ad3ebf4b954b75e97b822a98164243`.
- Scripts: `build_cecil_v7_lower_face_eyes.py`, SHA256 `c9e102c3cb3d10d031418310c0832f64a31e057b46f0db1b0f3e36a8a20b9a15`; `build_cecil_v7_viewer.py`, SHA256 `6244e31e70161f84a8c7a523cf8266a46142232c1012376e31f806b89d8a2674`; `verify_cecil_v7_geometry.py`, SHA256 `6f6f5ac90f4740575eeb55a1c18b56b68e2bf0ffd53b9e0af955164327421e5f`.
- Actual QA frame `Cecil1_V7_Head_Eyes_Skinned_QA.png`, SHA256 `c8071547eb7b029e846d72c869b94442aa144dd188c57e6fae3f0e70b883b56a`.

## What V7 changed (working copy only)
1. Owner reported V6 still showed some lower-face stretch when Dad turned and eyes stayed wide open.
2. Rebalanced **3,311** affected head-mesh vertex skin weights in a localized lower-face band so the mouth/jaw region follows the head more rather than lagging on the neck; no replacement face topology.
3. Removed redundant `DAZ_G9_lowerjaw`, `DAZ_G9_lowerfacerig` and `Cecil_Jaw_Hinge` extra *rotation animation channels* from the two speech-excerpt clips while preserving genuine neck/head bone rotations.
4. Repaired **8 eyelid morph primitive targets** (Blink L/R and Squint L/R on four eyelid shell primitives) to avoid earlier triangle inversions. Added measured-aperture eyelid narrowing plus approximate blink events.
5. Preserved natural-tooth shading and the previous lip-pronunciation changes. The source 44 animations remain unchanged, total **46 animations** including two recorded-speech candidates (~20 seconds combined).
6. Original V6 GLB binary prefix retained byte-for-byte in V7; no live game deployment or production approval.

## QA and unresolved items
- Actual V7 GLB independently parsed; **604** keyframe positions in two excerpts checked across all **13 head primitives**, **zero newly inverted nondegenerate face triangles**.
- CPU-skinned QA preview rendered but this is **not** proof of satisfactory Samsung real-time playback.
- Verify on phone: (a) chin/lower face at large turns, (b) eyelid closure and natural blinking, (c) neck/shoulder seam, (d) pronunciation and tooth exposure. Viewer includes head movement ON/OFF and eyelids ON/OFF.
- Blink timestamps are estimates based on coarse visual sampling, not exact motion capture; word-internal phoneme times also estimates.
- Do NOT extend animations or change originals until owner returns.

## Storage truth / recoverability
- Large V7 GLB and HTML exist as **generated conversation attachments in the chat where work was completed** and are confirmed in that runtime. This private GitHub checkpoint is **TEXT/METADATA ONLY**, NOT a binary copy. Do not claim GitHub contains the V7 model or HTML.
- Tried creating `/Project Backups/Cecil1-Facial-V7-2026-11-22/` in ChatGPT Library: folder created, but both Markdown and JSON checkpoint uploads failed with `library_storage_limit_exceeded`; large binary backup not attempted after quota failure. Do not delete arbitrary Library files to free storage without user approval.
- Preserve the original attachments and conversation links. Verify SHA256 if materializing from this chat. If the exact binary cannot be recovered from conversation files, state it explicitly rather than substituting a reconstructed asset.
- Parent issue: https://github.com/copperisbetter-lang/Wvlrp/issues/29
- V7 detailed work: https://github.com/copperisbetter-lang/Wvlrp/issues/29#issuecomment-7088827421
