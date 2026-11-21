# Gina 5 autonomous experiment — verified isolated checkpoint (2026-11-21)

**Production status: NOT APPROVED and NOT merged.**
**Working-copy branch:** \`experiment/gina5-clothing-private-20261121\` in private \`copperisbetter-lang/WVLRP-Skeleton-Key-Private\`.
**Central report:** [Public WVLRP Issue #29](https://github.com/copperisbetter-lang/Wvlrp/issues/29) (metadata only, no private model bytes).
**Sources and private licensed references were NOT modified.**

## 1. Genuine source and preservation

- Original source remains \`copperisbetter-lang/Wvlrp\`, branch \`feature/gina5-natural-blonde-v3-20261102\`, path \`prototypes/gina5-20261102/Gina_5_NATURAL_BLONDE_V3.glb\`, **21,314,700 B**, SHA-256 \`1f30b81b2e59484251ba71ecef6c0987ca4ea9172534340c6c156dddead976a4\`.
- Source contains 8 mesh primitives in one skinned mesh, 69 bones, 77 clips, 34 morphs and original skin, hair, eyes, mouth/teeth material sections.
- Source **has no distinct bikini mesh or bikini material**. Do not claim it contains a factory gold swimsuit.
- Actual separate fitted gold bikini donor was verified from \`copperisbetter-lang/Wvlrp\`, branch \`feature/gina6-removable-bikini-layer-20261102\`, path \`prototypes/gina6-20261102/Gina_6_FITTED_GOLD_BIKINI.glb\`, **18,084,504 B**, SHA-256 \`7c3738d2ccd7cab26a610e53a02a3e0b727039214ecc21ffc80ad4ca5fe53505\`. **It is a Gina 6 donor, not owner-approved Gina 5 clothing.**
- Source and donor joint names match, index-for-index (69 joints). Donor scaled by **0.8875393940647877**, chosen via verified body-height measurement and closest-surface comparisons.
- Independent public original audit is retained on branch \`experiment/gina5-nondestructive-audit-20261121\` at \`experiments/gina5-autonomous/qa/source_inspection.json\`; run \`44944285359\`.

## 2. Actual working copies

- **V2 protected baseline candidate:** \`working/Gina5_GoldDonor_Fit_CANDIDATE.glb\`, **24,765,268 bytes**, SHA-256 \`1bb5ec323bd4dcc336da51f3a8a64976d771824a8812b27eab6f7f49acfa96c1\`.
- **Current numerically improved V3 working candidate:** \`working/Gina5_GoldDonor_Fit_CANDIDATE_V3.glb\`, **24,765,540 bytes**, SHA-256 \`93483c868d2bb551c26f1bdeecb38eb8d95d6eb271e9c4b8d2ac4cd25cb511e8\`. Independent reopen and verified in actual Blender 4.3.2.
- Both preserve original Gina5 body primitive sections, armature, clip data; add six genuine (Gina6-derived) garment primitive sections, 6,532 compacted garment vertices, 34 deform morphs and original donor skin weights. GLB \`KHR_materials_variants\` provides Original gold, American flag, white, red, blue, pink. White/red/blue/pink are material color alternates; flag pattern is a generated texture.
- V3 locally moves just the separate garment vertex positions by maximum **22.24 mm** (not Gin5 body or rig) using nearest-body-normal signed clearance + smoothing. No new anatomy or private Round data added.

## 3. Verified Blender QA

- Genuine Blender **4.3.2** imported both the V2 and V3 actual saved GLBs.
- V3 import: 69 armature bones, 73,653 primary mesh vertices, 135,120 faces, 34 shape keys, gold outfit 6 material sections / 10,944 polygons. 500 sampled original skinning weights: no normalization failures.
- Evaluated actual armature/mesh at two frames in each of 8 real clips: Idle, Walk, Run, Crouch idle, Sit down, Sit idle, Lie down, Full turn. Finite coordinates with expected deformations.
- Full 6,532-garment-vertex nearest-body-surface signed-distance test (rest pose) went from 630 vertices below −1 mm and minimum −18.73 mm in V2 to **0** below −1 mm and minimum +1.79 mm for V3 (heuristic).
- Independent Blender motion numerical comparison: in each of 16 samples, V2 had **35/467** sampled bikini vertices with signed distance below −1 mm; V3 had **0/467**. Lowest V3 sample +2.66 mm. Report: \`qa/clothing_v3_comparison.json\`, original values at \`qa/clothing_clearance.json\`, new data \`qa/clothing_clearance_v3.json\`.
- Blender QA run: \`44946296998\`, success. **This is NOT a definitive visual collision-proof test**; requires manual mesh and animation visual inspection and physical device test.

## 4. Viewer

- Private source \`viewer_private_candidate.html\` is coded for actual **V3** saved GLB \`working/Gina5_GoldDonor_Fit_CANDIDATE_V3.glb\`. Provides free orbit touch control, zoom, front/back/left/right, 77 animation selector, play/pause and six bikini material choices.
- Earlier private headless mobile-size Chromium QA passed on V2, run \`44945766771\`: actual modified GLB loaded, six garment sections, 77 clips, all six material variants changed, camera/buttons responded, no page errors. \`qa/viewer_mobile_qa.json\`. **New V3 viewer regression is independently run via \`.github/workflows/gina5-private-viewer-test.yml\`.**
- **No phone-tested authenticated, one-tap HTTP viewer has been published**. GitHub private blob HTML is a source file, not a hosted active viewer. Do not mislabel it as tested on a Samsung/Android phone.
- **Latest V3 private viewer run 44946772299 SUCCESS** on mobile-sized headless Chromium: loaded actual V3 GLB, 6/6 bikini variants, 77 clips, interactions, and successfully saved full-body standing private screenshots. Viewer default camera revised to show whole body above touch controls. These results do NOT substitute for a real Android device test.
- Review images (all PRIVATE): `reviews/Gina5_V3_gold_front.png`, `reviews/Gina5_V3_flag_back.png`, `reviews/Gina5_V3_pink_side.png` (actual real V3 viewer captures).

## 5. Unfinished requirements and reasons

- Actual Gina5 Round01 R4 private anatomical source was authenticated from user conversation (\`Gina_5_Round01_Curved_Fit_TEST_V4.html\`, 1,380,964 B, SHA-256 \`2dae698512953e8fd3b7004b47735e9ca038ecd8eccba51be41097c4fd4a4960\`). Actual Round03 R5 recovered similarly (\`Round_03_R5_Rounded_Lower_Tips_Interactive_Viewer(1).html\`, 8,153,380 B, SHA-256 \`7bb686512011fd152418c952fc63054e6a5039a917bf3290547059c00a398a1f\`). These licensed files are **not in the GitHub runner workspace** and were **not exported**. No claim of installed anatomy, welded seams or geometry/animation approval for this attachment.
- No sexualized genital movement controls were created.
- No confirmed full-body garment collision-free result across all 77 clips or user-requested custom poses. The 8-pose Blender probe is a numerical approximation.
- No verified private authenticated phone link; no claim of real Android test or external deployment.
- No production merge.

## 6. Checkpoint pointers

- \`qa/bikini_compatibility.json\`: actual matching joint order and donor clothing primitive metadata
- \`qa/geometry_distance.json\`: source/cloth body-nearest distance and 0.887539 scale
- \`qa/clothing_candidate.json\`: v2 binary SHA and source preservation
- \`qa/clothing_fix_v3.json\`: V3 binary SHA + correction proof
- \`qa/blender_v3.json\`: real imported skeleton, morph, material, and pose status
- \`qa/clothing_v3_comparison.json\`: 16-frame signed-clearance comparison
- \`qa/viewer_mobile_qa.json\`: latest private mobile-sized browser source-load test (inspect run date/version)

Everything above was committed to separate experimental branches only. No original binary/model was overwritten or deleted.
