# Genesis 8 New Girl — CURRENT WORKING BUILD

## ⏸️ OWNER PAUSE — BABY RUTH (2026-11-08 EST)

**Baby Ruth is PAUSED by owner. V15 experimental walk is visually REJECTED as still very awkward. No further Ruth editing, model/rig changes, animation testing, exports, deployment or autonomous work until the owner EXPLICITLY resumes.** V6 actual full body, morph, textures, native skeleton/DSF and original user-provided Gen8 ZIP, all V7-approved static DAZ poses, original 39 .gfa aniBlocks and every experimental version through V15 remain preserved. [FULL ORIGINAL BODY + ASSET RECOVERY CHECKPOINT](./BABY_RUTH_PAUSED_MASTER_CHECKPOINT_2026-11-08.md). The V7 poses are approved; the character appearance and moving gait are NOT. Do not infer completion from technical QA PASS.


**Current technical working version: V6 (2026-11-08). Owner appearance approval NOT recorded.**
README is only index. Actual model binaries, original source textures, renders are committed in V6.

## Character identity — named by owner (2026-11-08)

- **Official name: Baby Ruth**
- **Everyday name: Ruth**
- Refers to the real Genesis 8 Female character whose current source model is V6, whose 15 static poses were approved in V7, and whose experimental walk is V8.
- Preserve existing asset/version filenames and previous backups to avoid breaking links; use **Baby Ruth (Ruth)** in all new documentation, viewer labels and future character versions.
- Origin: playful name selected by owner after joking about the V8 "HEY YOUUU GUUUYYYYSSS!" walk. **The V8 walking motion is not approved yet.**

## Permanent artifacts
- Complete actual binary vault: [V6](./V6/)
- Authentic owner-uploaded 499,551,838-byte source ZIP: [private release Gen8](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/tag/Gen8).
- ZIP SHA256: 894a39be272f7274d6095a22f08a72cdd838198f5c79053c22e58313e4c9d408
- Editable Blender: [Genesis8_NewGirl_V6_EDITABLE.blend](./V6/Genesis8_NewGirl_V6_EDITABLE.blend)
- Native DAZ rig and topology: [Genesis8_NewGirl_V6_NATIVE_DSF.dsf](./V6/Genesis8_NewGirl_V6_NATIVE_DSF.dsf)
- Separate morph: [WVLRP_NewGirl_V6_MORPH.dsf](./V6/WVLRP_NewGirl_V6_MORPH.dsf)
- Rigged GLB: [Genesis8_NewGirl_V6_RIGGED.glb](./V6/Genesis8_NewGirl_V6_RIGGED.glb)
- Six genuine source maps: [DAZ_SOURCE_TEXTURES](./V6/DAZ_SOURCE_TEXTURES/)
- Verified build report: [BUILD_REPORT.json](./V6/BUILD_REPORT.json)

## Completed visual inspection files
- Face: [front](./V6/FACE_FRONT.png), [three-quarter](./V6/FACE_THREE_QUARTER.png)
- Full-body: [front](./V6/BODY_FRONT.png), [profile](./V6/BODY_PROFILE.png), [rear](./V6/BODY_REAR.png)
- Body measurement report: [BODY_QA.json](./V6/BODY_QA.json)

## Critical DAZ UV parser correction — V6
DSON polygon_vertex_indices triples are [polygon_index, actual geometry_vertex_index, uv_index], NOT polygon-corner indices. Earlier V1–V5 incorrectly used corner offsets, leaving hundreds of visible dark texture seams. V6 correctly applies 3,382/3,382 polygon-vertex UV overrides and has no material UV out-of-tile errors. Front and three-quarter face were manually inspected; the dark scalp, neck, and shoulder artifacts are visually eliminated. Prior versions remain archived and untouched.

## Current technical status
- Confirmed: Original DAZ Genesis 8 Female topology 16,556 vertices / 16,368 polygons, 170 bone positions/names and original native DAZ skin binding preserved; 36,666 Blender weight assignments; 5,868 custom morph deltas.
- Confirmed previously on V3 using same 170-bone setup: head, shoulders L/R, thighs L/R passed basic Blender mesh pose/deformation test. V6 full animation tests still pending.
- Not confirmed: precise DAZ ERC/JCM/controller equivalence, 2700+ animation set, actual phone FPS, final dark long hair, game integration, owner appearance approval.

## One-file offline Chrome mobile 3D viewer — VERIFIED, saved 2026-11-08
- **Direct authenticated download (PRIVATE repo, user must be signed into GitHub):** [Genesis8_NewGirl_V6_Chrome_Viewer.html](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/download/gen8-v6-private-viewer/Genesis8_NewGirl_V6_Chrome_Viewer.html)
- [Private release page](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/tag/gen8-v6-private-viewer) if direct asset download needs sign-in.
- Single 7,910,851-byte offline standalone HTML file with FULL V6 rigged GLB 5,413,824 bytes and Three.js engine embedded. No ZIP, CDN or web hosting needed after download. Open saved file using Chrome from Samsung Downloads/My Files.
- Mobile touch: one-finger orbit, two-finger pan, pinch zoom; Front, Side, Back, Face, Full body, Rotate, Reset, Fullscreen, Background.
- [Actual mobile-browser screenshot](./V6/VIEWER_MOBILE_PROOF.png), [face close-up screenshot](./V6/VIEWER_FACE_PROOF.png), [real browser QA report](./V6/VIEWER_BROWSER_QA.json), [viewer SHA manifest](./V6/VIEWER_MANIFEST.json).
- Browser test PASSED: loaded as a local file URL with NO server in Chromium at 412x915 Android-emulated dimensions; actual V6 GLB parsed, rendered; no page errors; controls active. [Action run](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/actions/runs/42538342466).
- Exact original V6 character is NOT published to public WVLRP repository. Private repo and private release require GitHub account authorization to download.
- Viewer shows static model; NO fabricated animation. Full DAZ animation verification remains pending.

## V7 original-DAZ static pose viewer (separate from preserved V6)

- **[Download the tested one-file V7 DAZ pose viewer](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/download/gen8-v7-pose-viewer/Genesis8_NewGirl_V7_DAZ_POSE_VIEWER.html)**. Private release, GitHub sign-in for first download; after download open with Android Chrome, no server, no ZIP, no CDN.
- [V7 private release page](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/tag/gen8-v7-pose-viewer). Offline HTML 8,692,903 bytes embeds actual V7 rigged GLB 5,984,492 bytes and rendering engine.
- V7 is a pose QA experiment, **not approved final model**: 16 distinct switchable states = unmodified V6 rest pose + all 15 verified authentic DAZ Genesis 8 pose presets (3 kneeling, 3 laying, leaning, 3 sitting, 3 standing, 2 walking-position). These single-key native pose presets are NOT moving walk/run/crawl clips. Original V6 untouched.
- Original Genesis 8 Starter Essentials contains 39 time-varying aniMate `.gfa` blocks plus 39 `.ds` launchers (proprietary aniMate, bake to timeline required), distinct from separately uploaded 2,764-BVH archive in a prior ChatGPT conversation. Archive BVH bytes are NOT currently established in this private repo or accessible Library; DO NOT claim 2,764 clips installed.
- [Authentic starter motion inventory](./MOTION_SOURCE_AUDIT.json), [15 extracted source pose DUFs](./DAZ_NATIVE_POSES), [V7 actual Blender/GLB](./V7-PoseQA/), [V7 pose report](./V7-PoseQA/DAZ_POSE_QA.json), [GLB timeline offset audit](./V7-PoseQA/GLB_POSE_TIMES.json).
- [Real Android-size Chromium viewer QA](./V7-PoseQA/POSE_VIEWER_BROWSER_QA.json) and [rest pose screenshot](./V7-PoseQA/POSE_VIEWER_REST_PROOF.png) / [Sitting A screenshot](./V7-PoseQA/POSE_VIEWER_SITTING_PROOF.png). GLB animation begins **1/30 sec**, not 0, and exact pose seek fixes off-by-one preset error; Sitting A now visually matches DAZ original. Full-body camera fit and face bone tracking verified.
- [Viewer build pass](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/actions/runs/42540781775). Actual HTML, screenshot proofs and SHA checks committed in **private** repository, no public WVLRP distribution.

## Owner visual approval recorded — V7 DAZ static poses (2026-11-08)

- The owner tested the V7 viewer on phone and reported **"All poses look good"**.
- **Approved:** All 15 authentic DAZ static pose presets as seen in the V7 viewer. Preserve these shapes and files, including both the original V6 basis and V7 pose QA files. [Record in Issue #29](https://github.com/copperisbetter-lang/Wvlrp/issues/29#issuecomment-6729512424).
- **Not implied by this approval:** Final character face/body, hair, continuous movement, root translation, DAZ JCM/ERC, or mobile-game performance.
- **Next:** real native G8F moving animation, beginning with walking. Inspect original aniMate `.gfa` format and conversion paths; do not substitute repeated static poses or claim the 2,764-BVH archive is available without verified bytes.

## V8 REAL WALK / MOVING MOCAP TEST — separate from original V6 and approved V7

- **[Download verified private phone V8 moving-walk viewer (one 8.1 MB HTML, no ZIP)](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/download/gen8-v8-real-walk-viewer/Genesis8_NewGirl_V8_REAL_WALK_Chrome_Viewer.html)**; [private release page](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/tag/gen8-v8-real-walk-viewer). Open in Chrome on Samsung after initial private GitHub authentication.
- V8 uses an **actual independent CMU walking BVH** `CMU 02_01.bvh` — this is **NOT** the original owner's DAZ `.gfa` aniBlock and **NOT** the separately earlier-uploaded 2,764 BVHs. Original 39 source `.gfa` files are backed up [here](./DAZ_GFA_ORIGINALS/), including original `forward_(1_cycle)-g8f.gfa` (not yet converted).
- Real source CMU walking capture 344 frames at 120 fps, retargeted to 87 real samples at 30 fps, 23 native body bones mapped, original V6 170-bone skeleton, 170 glTF joints and 510 animation channels. Actual root translation ~3.4m. No fabricated/static-pose loop.
- [All REAL V8 binary files and previews](./V8-RealWalkQA/): `.blend`, `.glb`, original CMU BVH, 3 inspection frames, [technical provenance](./V8-RealWalkQA/V8_REAL_WALK_QA.json), [mobile Chromium autoplay QA](./V8-RealWalkQA/V8_WALK_CHROME_QA.json), [actual mobile viewer screenshot](./V8-RealWalkQA/V8_WALK_MOBILE_AUTOPLAY_PROOF.png).
- **Mobile test passed** in Chromium Android-size 412×915 offline via `file://`: 510 real keyframe tracks, 0.3616m native hip movement during test, autoplay/replay/pause/speed/camera-follow all verified; no browser errors. [Successful Actions build](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/actions/runs/42543161341).
- **WARNING — WALK NOT OWNER APPROVED**: visible feet crossover, hand/arm stiffness and missing foot locking may need correction. Full DAZ JCM/ERC and game FPS unverified. Do not modify approved V7 pose baseline. Next is owner phone visual feedback for moving V8 test, then target full gait/foot contact correction.

## Baby Ruth V11 — improved walking experiment (not owner-approved)

- **[V11 phone viewer — one private offline HTML](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/download/baby-ruth-v11-foot-corrected-walk-viewer/Baby_Ruth_V11_Foot_Corrected_Walk_Viewer.html)** (8,136,420 bytes). [Private release page](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/tag/baby-ruth-v11-foot-corrected-walk-viewer).
- **All V11 real files:** [V11-FootCorrectionQA](./V11-FootCorrectionQA/) — actual Blender `.blend`, skinned 170-bone animated `.glb`, original source CMU walking BVH, start/mid/end renders, QA JSON, and self-contained HTML viewer. V6 real model, V7 owner-approved 15 static poses, and V8–V10 test versions remain preserved untouched.
- **Fix 1 (V9):** CMU BVH frame zero is a calibration/reference pose rather than a walk frame. Use frame 1 onward; calculate captured quaternion deltas relative first true motion frame.
- **Fix 2 (V10):** the DAZ-authored owner-approved Walking A static pose raised one hand overhead. Retarget source movement against **owner-approved Walking B (V7 frame 301)** instead. Both hands start roughly 0.49–0.50 m below shoulders; no permanent peace-sign salute.
- **Fix 3 (V11):** cap excessive sideways toe displacement using real thigh-bone aiming, preserving original walking source frame sequence and root translation. 66 outlying lateral leg positions corrected, max remaining sideways toe offset 0.3331 m relative to hip. 15 frames got small (max 0.0424 m) upward floor-penetration correction. Knee bend and foot locking still require owner review.
- **V11 browser verification PASS:** [real Chromium Android-size QA](./V11-FootCorrectionQA/BABY_RUTH_V11_BROWSER_QA.json), [actual moving V11 screenshot](./V11-FootCorrectionQA/BABY_RUTH_V11_AUTOPLAY_PROOF.png); 510 real animated GLB channels, 0.4535 m root movement during playback test, pause/replay/speed/follow tested, zero page errors. [GitHub Actions build](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/actions/runs/42546046463) SUCCESS.
- **Not approved yet:** V11 locomotion can still swing a bent rear foot unusually; exact two-foot IK, planted-foot locking, collision, realistic gravity and actual phone-game FPS are NOT validated. User visually approved only the 15 V7 static poses; do not confuse these statuses. Third-party CMU walk is NOT a decoded original DAZ `ani+` GFA.

## Baby Ruth V12 natural-arm walking QA — 2026-11-08, user NOT YET APPROVED

- **[V12 corrected-arms walking viewer (8.13 MB one-file private offline HTML)](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/download/baby-ruth-v12-natural-arms-walk-viewer/Baby_Ruth_V12_Natural_Arms_Walk_Viewer.html)**; [private release page](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/tag/baby-ruth-v12-natural-arms-walk-viewer). No ZIP, open downloaded HTML in Chrome on Android.
- The owner visually rejected V11 arm motion: shoulders/hands still awkward and arm swing artificial (do not label V11 approved or arms solved).
- Root correction: V11 previously applied CMU source world-space rotations to native DAZ shoulder/forearm axes, producing incorrect arm orientation. **V12** uses owner-approved V7 DAZ Standing B arm reference plus captured source shoulder sagittal pitch, aims the original Genesis8 upper arms/forearms along relaxed natural downward anatomical directions. Original 87 real capture time samples and translation are retained, without invented cyclic animation.
- **Quantitative arm QA:** 100% of 87 frames have BOTH hands below shoulder by over 22 cm and BOTH elbows below shoulders by over 10 cm; maximum lateral wrist offset from shoulder 4.73 cm; source swing amplitude is capped to ±16.6° to avoid shoulder dislocation. These are anatomical orientation and captured timing checks—not proof of perfected arm swing.
- **[Real V12 model, source CMU BVH, editable Blender, GLB, three rendered proof images, technical JSON and offline HTML](./V12-ArmCorrectionQA/)**. 170 native joints and 510 GLB timed animation channels, real rigged model and original Genesis 8 textures preserved. All V6/V7/V8/V9/V10/V11 untouched; V7's 15 DAZ pose presets remain owner-approved.
- **[Verified mobile Chrome V12 screenshot](./V12-ArmCorrectionQA/BABY_RUTH_V12_AUTOPLAY_PROOF.png)** and [Browser QA JSON](./V12-ArmCorrectionQA/BABY_RUTH_V12_BROWSER_QA.json). Actual offline Chromium Android-size playback passed, true animated hip translated 0.5601 m during autoplay test, pause/replay/speed/follow controls work, zero browser errors; camera distance increased to keep face and feet in shot. [Successful viewer build](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/actions/runs/42547529245).
- **Remaining work:** arms may look stiff despite correct downward alignment; true rhythmic arm pendulum and elbow flex, reliable foot planting/leg cross, mobile-game FPS and user visual approval remain open. Do not claim game-ready. V12 use is experimental until owner reviews.

## Baby Ruth V14 — actual knee and elbow IK walking test (2026-11-08, OWNER APPROVAL PENDING)

- **[Direct private V14 one-file offline Android Chrome viewer](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/download/baby-ruth-v14-anatomical-ik-walk-viewer/Baby_Ruth_V14_Anatomical_Arm_Knee_IK_Viewer.html)** (8,125,190 bytes) and [private release page](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/tag/baby-ruth-v14-anatomical-ik-walk-viewer). Open HTML in Chrome from Samsung Downloads after signing into GitHub for the initial private download. No ZIP or live CDN/asset fetch needed once saved.
- The user's actual V12 viewer screenshots showed **bowed knees and frozen arms**. The V12 arm limit merely clamped CMU shoulder pitch and V11 isolated thigh alignment did not correctly solve full limb chains. The user explicitly rejected this gait and asked us to search online.
- **Authoritative researched fix:** Rokoko retargeting guide (source and target bones must match and use matching rest pose) https://support.rokoko.com/hc/en-us/articles/4410463481489-Retarget-an-animation-in-Blender ; Blender inverse kinematics guide (two-bone chains with correct elbow/knee pole target) https://docs.blender.org/manual/en/3.4/animation/constraints/tracking/ik_solver.html ; Blender BVH axis conversion guide https://docs.blender.org/manual/en/latest/files/import_export/bvh.html .
- **V13 separate experimental version** corrected actual knee direction using analytical two-bone IK with forward pole. It achieved maximum lateral knee error 0.0519m and genuine moving wrist paths. However renders showed 'chicken wing' elbows from outward arm-pole targets, so V13 was **rejected as a viewer release** and remains only a saved engineering reference.
- **V14 corrected elbow poles BACKWARD instead of OUTWARD**, preserved CMU wrist motion/left-right swing phase, held arms at ~95.8% extended length and limited wrists to 0.14m sideways from shoulders. Kept V13 knee-forward 2-bone IK. Uses real CMU 02_01 BVH (344 original frames @120 fps, 87 sampled frames @30fps, 170 native G8F bones), not artificially looped source DAZ static poses. Owner's 39 genuine proprietary DAZ `.gfa` files are still stored intact; no claim they are decoded.
- **Actual V14 quantitative QA PASS:** maximum knee lateral deviation 0.0519m; knee/ankle endpoint world residual 0, wrist endpoint residual 0.00001m; left wrist forward/back range 0.4284m, right 0.2022m; 100% elbows below shoulder, maximum elbow side offset 0.090m, maximum wrist side offset 0.140m. Actual editable Blender `.blend`, skinned 5.56MB GLB, real BVH source, three independently inspected renders and QA JSON all committed in [V14-AnatomicalIKQA](./V14-AnatomicalIKQA/).
- **Real mobile Chromium PASS:** [Browser QA](./V14-AnatomicalIKQA/BABY_RUTH_V14_BROWSER_QA.json), [Samsung-sized screenshot proof](./V14-AnatomicalIKQA/BABY_RUTH_V14_AUTOPLAY_PROOF.png), [manifest with exact GLB and HTML SHA](./V14-AnatomicalIKQA/VIEWER_MANIFEST.json). Browser loaded as offline `file://` at 412×915 with 510 actual timed glTF tracks; hip moved 0.1921m during a frame-rate-limited browser test, pause/replay/speed/follow controls worked, zero JavaScript errors. [Successful GitHub workflow](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/actions/runs/42550335706).
- **Still UNAPPROVED:** V14 gait requires owner playback, persistent stance-foot ground locking, natural hand rotation/twist and exact game-FPS validation. Do not call it finished or game-ready. Older V6, V7 owner-approved static poses, and all prior V8–V13 versions remain untouched.

## Owner direction
New adult female age 18 with soft attractive realistic face, light almost pale skin, fuller naturally weighted bust, rounded glutes. Face and body first, long dark sourced hair later. No homemade/template clothing.

## Next step
Review face and body renders for owner proportions and face quality, keep V6 unchanged. Adjust only a new version after approval or concrete change request. Then source finished authentic long dark hair and test walking, running, sitting, crawling, facial expression and mobile gameplay separately.

Coordination: https://github.com/copperisbetter-lang/Wvlrp/issues/29


## Baby Ruth V15 independent world-space stance experiment — 2026-11-08/09

- **Saved editable + rigged source:** [V15-AnatomicalIKQA](./V15-AnatomicalIKQA/) includes actual `Genesis8_NewGirl_V15_ANATOMICAL_IK_WALK.blend`, `Genesis8_NewGirl_V15_ANATOMICAL_IK_WALK.glb`, original genuine CMU walk BVH, original Genesis 8 170-bone mesh and textures, three full-body renders, 87-frame numeric IK/contact report `V15_ANATOMICAL_IK_QA.json` and phone QA proof. No changes to V6–V14 or owner-approved V7 native 15 static poses.
- **Real V15 build success:** [GitHub Actions 42552827559](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/actions/runs/42552827559). Uses one V7 Standing B reference pose (frame 241) for legs and arms, rescales original CMU `02_01.bvh` 344 frames @120 FPS to 87 true sample frames @30 FPS with original translation, native 170-bone skin and 510 glTF animated channels. Adds source-pelvis-aligned world-space ankle paths, per-side contact detection/stance hold, native ankle/toe/hand rotation and variable elbow flex. Proprietary DAZ `.gfa` still NOT decoded.
- **Quantitative not aesthetic QA:** first V15 investigation detected unreachable foot target of 0.32457m and failed; corrected source-pelvis alignment rebuilt to max 0.09094m target error / 0.09095m stance ankle deviation. Source stance contact 53 left / 43 right frames; max sideways knee offset 0.0259m; left arm reach 0.7803–0.9771, right 0.7086–0.9771. These are STILL not perfect planted-foot physics or proof of realistic gait. Independent three front-pose renders visually reviewed and still show some awkward arms/hands and posture. **Owner walk appearance NOT APPROVED.**
- **Working Samsung Chrome offline viewer:** [Direct private one-file V15 viewer (8,136,181 bytes)](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/download/baby-ruth-v15-stance-contact-walk-viewer/Baby_Ruth_V15_World_Stance_Walk_Viewer.html); [release page](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/tag/baby-ruth-v15-stance-contact-walk-viewer). Autoplays actual animated GLB, full-body/front/side/back, pause/replay/speed/follow/orbit controls, no CDN/ZIP/network once downloaded. Real file:// 412×915 Chromium QA PASS in [Actions 42553084212](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/actions/runs/42553084212): 510 channels, 0.4816m hip movement, zero browser errors, controls verified. **Samsung user's own phone visual approval and walking appearance still pending.**
- **Next if owner rejects:** use real source/target matching rest-pose retarget via Rokoko/native BVH with original Genesis8 twist-axis compensation, stance hip/leg co-solve, smooth heel roll, and detailed gait phase front/side/rear review. Do not silently overwrite this experimental V15, previous walking tests or approved V7 poses.
