# Genesis 8 New Girl — CURRENT WORKING BUILD

**Current technical working version: V6 (2026-11-08). Owner appearance approval NOT recorded.**
README is only index. Actual model binaries, original source textures, renders are committed in V6.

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

## Owner direction
New adult female age 18 with soft attractive realistic face, light almost pale skin, fuller naturally weighted bust, rounded glutes. Face and body first, long dark sourced hair later. No homemade/template clothing.

## Next step
Review face and body renders for owner proportions and face quality, keep V6 unchanged. Adjust only a new version after approval or concrete change request. Then source finished authentic long dark hair and test walking, running, sitting, crawling, facial expression and mobile gameplay separately.

Coordination: https://github.com/copperisbetter-lang/Wvlrp/issues/29
