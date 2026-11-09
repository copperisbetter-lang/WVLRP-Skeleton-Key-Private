# Baby Ruth (Ruth) — complete preserved character checkpoint
**Status: OWNER-PAUSED — DO NOT WORK ON THIS CHARACTER UNTIL OWNER EXPLICITLY RESUMES.**
**Date requested:** 2026-11-08 (America/New_York), after owner physically reviewed V15 and stated: "Still very awkward, bit let's pause her for now, save all her information and body everything".

## Identity, approved features, limits
- Canonical name **Baby Ruth**, **Ruth** for short. Older filename prefix `Genesis8_NewGirl` identifies the SAME character. Do not rename old assets/links.
- Original user direction: adult female character based on user's actual genuine Genesis 8 Female Starter Essentials asset. Soft/beautiful youthful-looking realistic face, nearly pale/light complexion, fuller bust with natural weight/gravity, rounded glutes, long dark *source-made* hair **later**. These are design targets, NOT claims that appearance is approved.
- **Owner-approved ONLY:** all **15 authentic DAZ static pose presets in V7** ("All poses look good"). Approved V7 shapes are immutable.
- **Owner REJECTED movement:** V8–V15 experimental walking motions are NOT approved. Owner explicitly reports **V15 STILL VERY AWKWARD**. Do not mark knee/arm/foot motion "fixed", "natural", "ready", or approved based on numeric tests alone.
- Final face/body aesthetics, hair, complete walk/run/sit/crawl/facial movement, game integration and Samsung real-world frame rate remain NOT owner-approved. The master V6 **does not yet contain finished long dark hair**; preserve the full original body, even though hair is a later task.
- No homemade clothing/placeholder garments; use sourced garments only on future instruction. Do not bake clothes into body mesh. No requested edits now.

## Permanent, VERIFIED actual binary backups in PRIVATE GitHub
Repository: `copperisbetter-lang/WVLRP-Skeleton-Key-Private`, private `main`. The full binary files listed below were verified as real GitHub CONTENTS entries (name + nonzero byte length + blob SHA), not imagined from a comment. Existing binary files were NOT rewritten or replaced by this checkpoint.

### 1) Original SOURCE ZIP — user uploaded
- [Actual 499,551,838-byte Genesis8 Female Starter Essentials ZIP, private GitHub release](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/download/Gen8/IM00042071-01_Genesis8FemaleStarterEssentials.zip).
- Release tag: [Gen8](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/tag/Gen8).
- Original ZIP **SHA256** (from the previously verified source audit): `894a39be272f7274d6095a22f08a72cdd838198f5c79053c22e58313e4c9d408`.
- This original source ZIP is crucial. Do not delete, rename, reupload without verification, or make owner upload it again.

### 2) Actual character body, face, morph, UV, textures, skeleton — V6
- **Canonical full body source directory:** [V6](./V6/). Preserve complete contents.
- **Editable Blender master:** `V6/Genesis8_NewGirl_V6_EDITABLE.blend` (4,663,991 bytes).
- **True DAZ Genesis8 native geometry/rig/skin DSF:** `V6/Genesis8_NewGirl_V6_NATIVE_DSF.dsf` (2,327,647 bytes).
- **Her custom independent shape morph:** `V6/WVLRP_NewGirl_V6_MORPH.dsf` (178,566 bytes).
- **Skinned renderable GLB:** `V6/Genesis8_NewGirl_V6_RIGGED.glb` (5,413,824 bytes).
- **Offline private model viewer:** `V6/Genesis8_NewGirl_V6_Chrome_Viewer.html` (7,910,851 bytes).
- Original DAZ skin, face, torso, legs, arms, eyes and mouth original diffuse maps all individually saved in [V6/DAZ_SOURCE_TEXTURES](./V6/DAZ_SOURCE_TEXTURES/) (six real image files): `G8FBaseFaceMapD_1001.jpg`, `G8FBaseTorsoMapD_1002.jpg`, `G8FBaseLegsMapD_1003.jpg`, `G8FBaseArmsMapD_1004.jpg`, `G8FBaseMouthMapD_1005.jpg`, `G8FBaseEyes01_1007.jpg`.
- Real face/front/3-quarter and whole-body front/profile/rear PNG previews preserved. See [BUILD_REPORT.json](./V6/BUILD_REPORT.json) and [BODY_QA.json](./V6/BODY_QA.json).
- V6 technical truth: genuine 16,556-vertex, 16,368-polygon Genesis8 topology, 170 named original bones, 170 skin joints, 36,666 Blender native weight assignments; 5,868 custom morph vertex deltas (max 1.8449 cm); original DAZ UV override correction applied to all 3,382 overrides; source diffuse maps. **Not equivalent to every DAZ ERC/JCM controller**. Neutral body global bounding box approximately X -0.631…0.631m, Y -0.146…0.127m, Z 0.007…1.800m in V6 inspection; these are mesh bounds, not separately approved anthropometric measurements or height specification.

### 3) Genuine owner-approved DAZ poses — V7
- [V7-PoseQA](./V7-PoseQA/) includes actual editable `Genesis8_NewGirl_V7_DAZ_POSE_GALLERY.blend` (4,768,721 bytes), skinned GLB `Genesis8_NewGirl_V7_DAZ_POSE_GALLERY.glb` (5,984,492 bytes), working self-contained `Genesis8_NewGirl_V7_DAZ_POSE_VIEWER.html` (8,692,903 bytes), pose QA, timelines and preview renders.
- [DAZ_NATIVE_POSES](./DAZ_NATIVE_POSES/) contains all **15 original user-owned base Pose .duf files**, independent of V7 merged GLB: 3 kneeling, 3 laying, leaning, 3 sitting, 3 standing, 2 static walking-position presets. Approved **STATIC poses only**, not proven animated walking.
- Keep approved V7 exactly as-is. It is NOT superseded by experimental V15.

### 4) Original animation data and experimental walks
- [DAZ_GFA_ORIGINALS](./DAZ_GFA_ORIGINALS/) contains **39 genuine native `.gfa` original aniBlock binaries**, original `forward_(1_cycle)-g8f.gfa` and their forensic binary audit. The original proprietary `.gfa` motions **have not been successfully decoded/converted**. Do not falsely claim they were applied.
- Earlier V8–V14 tests remain archived as versioned builds and have no movement approval. See [working history](./CURRENT_WORKING_BUILD.md). Do not overwrite them when resuming.
- **Latest experimental V15, NOW OWNER REJECTED for aesthetics:** [V15-AnatomicalIKQA](./V15-AnatomicalIKQA/).
  - `V15-AnatomicalIKQA/Genesis8_NewGirl_V15_ANATOMICAL_IK_WALK.blend` (4,930,154 bytes) — actual editable version.
  - `V15-AnatomicalIKQA/Genesis8_NewGirl_V15_ANATOMICAL_IK_WALK.glb` (5,568,760 bytes) — actual skinned 170-joint animated GLB with 510 track channels.
  - `V15-AnatomicalIKQA/CMU_02_01_GENUINE_WALK.bvh` (260,091 bytes) — genuine *third-party* CMU mocap walk, NOT proprietary DAZ native GFA, NOT the historically discussed 2,764 BVH package.
  - `V15-AnatomicalIKQA/Baby_Ruth_V15_World_Stance_Walk_Viewer.html` (8,136,181 bytes) — self-contained actual 3D Android Chrome demo with autoplay, pause, replay, speed, follow/front/side/back.
  - `V15-AnatomicalIKQA/V15_ANATOMICAL_IK_QA.json`, phone-sized Chromium browser QA, 3 source renders, full SHA manifest also committed.
  - Viewer release (private, verified): https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/tag/baby-ruth-v15-stance-contact-walk-viewer
  - Actual V15 Blender build passed CI; numeric max ankle tracking error **0.09094m** and stance drift **0.09095m**, *not acceptable proof of planted natural walking*. **Owner explicitly finds walk very awkward: REJECTED, PAUSED**.
- V15 actual source builder is `tools/baby_ruth_v15_stance_contact_retarget.py` and dedicated CI workflows `.github/workflows/baby-ruth-v15-stance-contact-qa.yml` / `baby-ruth-v15-stance-contact-walk-viewer.yml`. Preserve these for diagnosing later.

## STOP / resume protocol
1. **STOP all work on Baby Ruth.** Do not rebuild, modify geometry/shape/face, animate, repair gait, export variants, re-render, publish, or deploy Ruth unless the OWNER explicitly resumes.
2. No automatic/unapproved background work on her. If another agent reads this, honor PAUSED status in any branch; do not mistake a passing CI test or a prior request to "Do it" as new permission to continue.
3. On future **explicit resume**, read THIS checkpoint and [canonical history](./CURRENT_WORKING_BUILD.md), inspect actual saved binary source and Issue #29, then **clone a new experimental version**. Never rewrite V6 body/skin/morph/original source; never change V7 owner-approved static poses; V15 rejected but safely retained for diagnostics.
4. Additional missing or unverified: a full author-approved hair asset, final owner-approved appearance and walk, 2,764 historic BVH archive not currently proven in this vault, original DAZ GFA movement conversion, all full DAZ ERC/JCM controllers. Do not infer these were saved/implemented.
5. If current storage/quota blocks uploads, still use *verified existing GitHub binary backups*. This checkpoint is a **permanent directory map/restore instruction, not a duplicate 500MB binary archive**.

**Coordination log:** https://github.com/copperisbetter-lang/Wvlrp/issues/29 — owner explicitly requested PAUSE on 2026-11-08.
