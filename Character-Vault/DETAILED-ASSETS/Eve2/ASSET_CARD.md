# Eve 2 — The Wild character vault

**Official owner-given name:** Eve 2 (also written `Eve2`)
**Former working label:** Korean Female / `KoreanFemale_Original`
**Owner's decision:** November 11, 2026 — “She is good in every way outside of animatiins. We can work on those.. eve2 is her name”

## Owner-approved current state

The user approved keeping **her current real model, face, appearance, skin and viewer**. Animation and joint deformation are **unfinished** and are her primary outstanding development task. She is NOT the same character as Eve, whose earlier working name was Game Ready. Eve 2 is not Jenny, and should not be conflated with another NPC.

**Source:** owner-uploaded `female.korean.zip` from private GitHub Release `Newtestfiles`; its actual FBX is inside `Fbx.rar` (`Female.Fbx`). Preserve source and prior versions without overwriting.

**Latest existing real 3D:** https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/download/newtestfiles-highquality-female-original-fbx-viewer-v1-20261110/KoreanFemale_Six_Skin_Joint_Test_V3.glb
- Asset filename `KoreanFemale_Six_Skin_Joint_Test_V3.glb`, **96,044,716 bytes**
- SHA256 `048ab020f776f9379d33e7b7e335d454d8cc6efc0b2d016e9e2c2f54f094f78a`

**Latest one-file offline Android viewer:** https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/download/newtestfiles-highquality-female-original-fbx-viewer-v1-20261110/KoreanFemale_Six_Skin_Joint_Test_V3_Offline_Chrome_3D_Viewer.html
- Existing filename `KoreanFemale_Six_Skin_Joint_Test_V3_Offline_Chrome_3D_Viewer.html`, **129,473,104 bytes**
- SHA256 `3c7952e2684dc5820501a846c744fb92973714c124a055b5c8752d17d8da783e`

Retained: authentic 101-bone rig, morph targets (40 in viewer), hair, top/pants/sneakers independent toggles and six independently selectable photographic skin textures. Existing V2 and original FBX/GLB are preserved separately. Do not rename underlying assets in a way that breaks download links.

## Outstanding animation / joint problem — high priority

The owner photographed a **catastrophically stretched, elongated arm/leg body** while testing elbow/knee rotations on Samsung in the V3 3D viewer (Nov. 11, 2026). **Do not represent this as fixed or production-ready.** The original FBX's four embedded clips contain single-frame/static poses only, not walk/run/idle cycles; V3's joint test was **not real usable animation**.

A subsequent diagnostic confirmed the distortion: neutral original rig left elbow world point around [0.435,1.502,-0.065] and left hand world point [0.608,0.044,1.213] (distance ~1.95 world units), **far beyond a normal forearm's proportion**. A Blender/FBX-to-glTF rest-pose transform / skinned joint hierarchy mismatch is suspected; verify bind matrices, inverse bind matrices, bone hierarchy, bone parents/scales and mesh transforms, including source CC bone names. The model's overall size is about 1.85 units, so the hand is incorrectly positioned even at neutral. The V3 viewer should be considered suitable for inspection of skin and appearance, NOT reliable limb pose mechanics. Diagnostic Actions run: https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/actions/runs/42971755015. Correct the **true geometry/skin rig problem** and demonstrate visible physically plausible elbows/knees before adding locomotion retargeting. Do not merely replace pose labels or call wrist/foot movement a successful test.

**Next animation tasks**: repair/restitch rig and bind pose; validate bending of actual 3D body at 30°, 60°, 90° against natural shape in front/side/back; ensure no mesh spikes or floating limbs; then import correctly retargeted idle, walk, run animations with real working controls. Keep originals and approved look untouched, use a separately versioned build.

All source-derived files private until creator licensing confirmed. Owner will decide any quest role later.

**Permanent project log:** https://github.com/copperisbetter-lang/Wvlrp/issues/29
