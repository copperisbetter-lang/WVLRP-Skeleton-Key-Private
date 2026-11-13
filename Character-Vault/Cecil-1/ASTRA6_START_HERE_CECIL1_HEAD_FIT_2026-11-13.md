# 🔔 ASTRA 6 WORK — READ THIS FIRST: CECIL 1 + APPROVED DAD HEAD
**2026-11-13 — CURRENT OWNER DIRECTIVE. Supersedes prior 15-minute V7 fit handoff.**

**Task:** Attach the OWNER-APPROVED original Dad head to the NEW clean authentic Genesis 9 male body **Cecil 1**, WITHOUT altering Cecil 1's shape or prematurely attempting an age-73 body sculpt. Save the ACTUAL resulting .blend and .glb EARLY, in a durable private GitHub checkpoint, with SHA verified by readback. Doug wants to avoid burning an ~18-minute Work session that ends before files are saved.

**Do not spend the session rediscovering files. BOTH source model binaries are now VERIFIED available in PRIVATE GitHub.**

## Exact permanent input locations — all source files IMMUTABLE

**Repository:** `copperisbetter-lang/WVLRP-Skeleton-Key-Private`. **Cecil 1 working branch:** `feature/cecil-1-g9-clean-20261113` (not production/main).

1. **Original approved Dad head**: `Character-Vault/Cecil-1/0fb9d652-fffc-49c9-9bd1-fec04ad856f8.glb` on Cecil 1 working branch. **5,007,800 bytes**. SHA256 **`9b65dc8954a4b9ea62f1fa4f81959749c4382ac65a80fae805511b088ece5bb3`**. Git blob SHA1 **`35462994f5ff35c6a03b19bdf547386722b1d358`** independently matches user-uploaded bytes. This is the authentic owner-approved facial likeness, including the chin. Source scan originally has 23 Mixamo joints and partial shoulder/neck area. **Never substitute the black-face test, recolored clone or placeholder DAZ face.** Do not remake Dad's face.
2. **Cecil 1 unshaped authentic G9 masculine body**: Private release **`cecil-1-genesis9-clean-masculine-20261113`**, asset `Cecil_1_Genesis9_Clean_Male.glb`. **18,766,460 bytes**. SHA256 **`2a395e5679a0ec1614c3be9f1f3772457b61a64949921b128994203893ab8687`**. Original DAZ neutral G9 + genuine BaseMasculine 100%, 138 native G9 joints, authentic male skin 04 textures, no added age sculpt or custom torso/belly/shoulder morph. This is the approved **starting body** under the name Cecil 1, NOT a 73-year-old sculpt or an owner-approved final silhouette. Preserve untouched.
   - Verified private release URL: https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/tag/cecil-1-genesis9-clean-masculine-20261113
   - GLB direct: https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/download/cecil-1-genesis9-clean-masculine-20261113/Cecil_1_Genesis9_Clean_Male.glb
   - Optional body-only viewer in same release, `Cecil_1_Genesis9_Clean_Male_ChromeViewer.html`. Viewer is a **downloaded HTML file**, not a hosted live viewer.
3. **Prior Astra methodology ONLY** (based on **REJECTED V7**, do NOT run against Cecil 1 as-is): branch `feature/dad-g9-recover-fit-inputs-20261113`, scripts `Character-Vault/Dad/work-fit-20261113/build_fit.py`, `finish_fit.py`, `test_fit.py`, prior QA `fit_qa.json`, `motion_qa.json`. These assumed an old V7 sculpt, body socket cut heights, neck coordinates/mesh identifiers and one particular placeholder removal. They are **technical examples**, NOT a proven Cecil 1 fitting script. The old original-first-fit may be reconstructed, but is not the requested Cecil 1 result.
4. **Saved and prepared private checkpoint utilities on Cecil branch:** `Character-Vault/Cecil-1/checkpoint_cecil_outputs.py` and `restore_cecil_checkpoint.py`. They were adapted from prior saved helpers and **not execution-tested**. The checkpoint tool compresses existing output files into b64 chunks under `Character-Vault/Cecil-1/head-fit-checkpoints/<run>/<stage>/`, commits, pushes, and demands matching remote SHA; restore script reverses that. Test a small file checkpoint and remote readback **before paid Work model time**. A local .blend or text claim is NOT an independently saved model.

## Preflight — before the ~18-minute Work session starts
- Get authenticated private Git checkout on **Cecil 1 branch**, and confirm a small write/push + remote SHA check works. **No source file changes**.
- Confirm Blender executable and ability to export/reimport actual GLBs, and enough time/storage. Check `gh` release access. If unavailable, stop before burning Work modeling time.
- Download Cecil 1 release asset, verify SHA256 and size. Verify head from repo's Cecil-1 folder, SHA256 and size. Both files are now in GitHub; DO NOT ask Doug to re-upload or search old chats.
- Set a distinct new output folder (e.g. `work/cecil1-head-20261113/`), never overwrite pristine Cecil 1 or approved original Dad head. Preserve original face/texture and chin. Use a SECOND copy for edits.
- The 73-year-old visual appearance is the **future end goal**; Doug explicitly says **don't shape this new body yet**. Attachment/registration only; do not repeat rejected V7 anatomy sculpting.
- Actual source head has its own 23-joint rig, while G9 has 138 native joints. Need alignment and G9 weight transfer; compare actual coordinate spaces and scale BEFORE using any old assumed numerical transform. Original face/chin geometry must stay unchanged.

### Suggested fast terminal preflight (inside PRIVATE repo checkout)
```bash
git switch feature/cecil-1-g9-clean-20261113
mkdir -p work/cecil1-head-20261113
gh release download cecil-1-genesis9-clean-masculine-20261113 --repo copperisbetter-lang/WVLRP-Skeleton-Key-Private --pattern Cecil_1_Genesis9_Clean_Male.glb --dir work/cecil1-head-20261113
sha256sum Character-Vault/Cecil-1/0fb9d652-fffc-49c9-9bd1-fec04ad856f8.glb work/cecil1-head-20261113/Cecil_1_Genesis9_Clean_Male.glb
# Expected respectively:
# 9b65dc8954a4b9ea62f1fa4f81959749c4382ac65a80fae805511b088ece5bb3
# 2a395e5679a0ec1614c3be9f1f3772457b61a64949921b128994203893ab8687
blender --version
```
Do NOT start long rendering or original V7 resume script as a workaround. If clone/gh/Blender not available, report honest blocker and do not pretend the model was built.

## HARD 15-minute Work plan — SAVE-FIRST
- **0–2 min:** SHA-verification of BOTH actual source GLBs and tools. No online research or character browsing.
- **2–5 min:** Import copies into Blender, confirm meshes/transform scale/rig, preserve exact Dad face/chin/texture and untouched Cecil 1 proportions, save initial **real `.blend`**. Push a checkpoint of the actual source-staged Blender state (not merely a script), then verify remote.
- **5–10 min:** Fit existing approved Dad head and neck to Cecil 1 correctly. Remove only redundant placeholder G9 head region and extraneous scan shoulders as necessary; avoid clipping, visible neck gap or black/metallic face. Retarget/transfer skinning to native 138-joint G9 armature; no detached 23-joint final rig. If topology not done by minute 10, save staged real partial and remote-checkpoint instead of rushing.
- **10–12 min:** SAVE ACTUAL `.blend` + `.glb` and push/verify remote BEFORE long rendering. Do not leave serialization to minute 17–18.
- **12–15 min:** If saved, quick GLB reimport, rig/boundary/face/neck QA, then compact front/side/3/4 preview or standalone owner-accessible viewer if feasible. Post actual output release/path/hash and tests to Issue #29. STOP by 15 minutes, preserve last passing checkpoint. Do not trade away persistent model for a prettier render.

### Checkpoint helper (adapt stage names if needed)
```bash
python3 Character-Vault/Cecil-1/checkpoint_cecil_outputs.py --run cecil1-headfit-01 --stage initial --file work/cecil1-head-20261113/cecil1_head_initial.blend --publish
python3 Character-Vault/Cecil-1/checkpoint_cecil_outputs.py --run cecil1-headfit-01 --stage joined --file work/cecil1-head-20261113/Cecil_1_Dad_HeadFit.blend --file work/cecil1-head-20261113/Cecil_1_Dad_HeadFit.glb --publish
```
Only run a line AFTER actual named files exist; use the names of the real output, not invented output success. GitHub backup helper may fail if credentials or file size not viable; if so use private GitHub release upload with checksum readback, or make a smaller truthful checkpoint. **Do not claim a successful backup without verifying remote bytes/hash**. Avoid two simultaneous sessions editing the same Cecil branch. Add comments to Issue #29 with unique path/commit/hash.

## Definition of DONE
A real saved `.glb` containing original approved Dad head joined to the unshaped Cecil 1 masculine body and its authentic G9 rig; saved editable `.blend`; independent private GitHub retrievable backup confirmed; reimport geometry/rig quality and face/neck tests; readable phone-friendly preview or actual renders so Doug can approve. The finish state is **pending**, not pre-completed. Text-only "we did it", screenshots alone or scripts are NOT deliverables.

**Owner has never approved changing his Dad's face or chin or custom sculpting Cecil 1 yet. Keep both exact sources safe.** No live Stacey Lake deployment and no unrelated fishing props/animations in this limited session.

Previous V7 timed handoff is HISTORICAL only. This document is now the sole correct head-fit starting instruction.
