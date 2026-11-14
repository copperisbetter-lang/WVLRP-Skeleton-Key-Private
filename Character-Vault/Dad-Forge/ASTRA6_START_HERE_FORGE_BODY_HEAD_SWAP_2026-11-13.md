# ASTRA 6 — START HERE — Dad's approved head on the real Forge3D full-color body
**Owner:** Doug | **Coordination:** [WVLRP Issue #29](https://github.com/copperisbetter-lang/Wvlrp/issues/29)
**Decision:** Forge3D full-body + original approved Dad head. This supersedes Cecil/Genesis 9 V1–V21 repair attempts.
**Work branch:** `feature/dad-forge-head-swap-20261113` (created from the branch containing both originals)
**Purpose:** Make and remotely preserve a real editable, rigged **Dad** model, not just diagrams, renders or an unrigged mask.

## 1. Exact existing source files — NO REUPLOAD, NO REGENERATION

**PRIVATE repository:** `copperisbetter-lang/WVLRP-Skeleton-Key-Private`
**Original source branch:** `feature/cecil-1-g9-clean-20261113`
**Original source folder:** `Character-Vault/Cecil-1/`

1. **REAL newly user-uploaded Forge3D full-color body candidate** (this is the active body, NOT DAZ Genesis 9):
   - Relative path: `Character-Vault/Cecil-1/b3e9348e-0b7c-47ae-8f08-0cf0ee52a9e2 (1).glb`
   - GitHub size: **4,935,308 bytes**
   - Git blob SHA1: **a0fd326372dd29a0cc0e6fb1f8cb4d0698210228**
   - [Open private source GLB](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/blob/feature/cecil-1-g9-clean-20261113/Character-Vault/Cecil-1/b3e9348e-0b7c-47ae-8f08-0cf0ee52a9e2%20(1).glb)
   - **IMPORTANT:** GitHub file identity/size confirmed, but its *actual* mesh completeness, full color, textures, native skin/skeleton, proportions and SHA256 require import inspection. Never claim them verified just from the filename.
2. **Authentic OWNER-APPROVED Dad head, natural neck and partial scanned shoulders**:
   - Relative path: `Character-Vault/Cecil-1/0fb9d652-fffc-49c9-9bd1-fec04ad856f8.glb`
   - GitHub size: **5,007,800 bytes**
   - Git blob SHA1: **35462994f5ff35c6a03b19bdf547386722b1d358**
   - Independently previously verified source SHA256: `9b65dc8954a4b9ea62f1fa4f81959749c4382ac65a80fae805511b088ece5bb3`
   - [Open private approved head](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/blob/feature/cecil-1-g9-clean-20261113/Character-Vault/Cecil-1/0fb9d652-fffc-49c9-9bd1-fec04ad856f8.glb)
   - Earlier inspection: head GLB contains full skinned Forge3D scan (16,298 vertices, 28,717 triangles, 23 Mixamo-style joints), with original head, beard, neck and partial shoulder shell. Preserve its photographic likeness.
3. **Unmodified Cecil G9 body:** retain in archived release `cecil-1-genesis9-clean-masculine-20261113` ONLY as historical fallback. **Do not use for this build.**

**Source policy:** Keep originals byte-identical on their source branch. Clone into the NEW feature branch/workspace. Compute independent SHA256 of both locally at run start and recheck originals after all work. NEVER upload private binary sources publicly.

## 2. NEW explicit technical protocol, prioritized for real progress

1. **Read both real GLBs:** exact rig hierarchy/bone names, skin weights, mesh objects, textures/color atlas, orientation, dimensions, rest poses, topological holes, scan shoulder fragments. Visually render Forge body front/side/back first and verify it is the correct one. Both may have 23 Mixamo-style joints, but do **NOT** assume bone rest matrices or name aliases are identical; check the actual data.
2. **Working copies only:** retain Forge body and limbs below upper-neck cut as authentic starting body. Duplicate and isolate head areas. Do not modify Dad's original approved cranial shape, chin, beard, hair, face UV or photographic face image. Do not project a single photo over the entire torso.
3. **Register Dad head to Forge body** with uniform head scale and rigid translation/rotation based on measured cranial proportions and centerlines, protecting the head likeness. Dad scan includes real neck and **partial shoulders**: keep anatomically viable neck/shoulder pieces and remove only torn/outlying fragments and overlapping old Forge head, never arbitrarily amputate Dad's real throat under his beard.
4. **Join BELOW the visible shirt collar / shoulder fabric:** Dad WILL ALWAYS WEAR A BUTTON-UP SHIRT; no requirement for an invisible seam on bare shoulders. The shirt must properly conceal the underlying torso/shoulder transition, with the realistic beard, chin, throat, nape and any exposed skin above the collar preserved. Do not produce a rigid fake collar of scan geometry; prevent triangles from sticking through shirt.
5. **Preserve and adapt Forge's EXISTING rig as first attempt.** Skin/bind replacement head and surviving neck/shoulder pieces to its head/neck/spine/clavicle/shoulder joints using measured rest poses, with weight normalization and seam motion checks. Do NOT recreate the entire armature just because Genesis 9 swaps failed. If actual motion tests fail, perform a narrow retarget/rebuild as a separate, tested follow-up.
6. **Make the genuine button-up shirt** with geometry that covers the full join and is skinned to chest/clavicles/shoulders/upper arms, with a believable collar and open-neck visibility. If no approved shirt asset exists, explicitly mark the shirt step pending rather than pretending a flat painted texture is a physical garment. Do not change the original head to fit a shirt.
7. **Actually QA**: Blender .blend reopens; exported .glb imports independently; head texture visible (avoid the old erroneous dark `COLOR_0` multiplying original head image); real skinned 23-joint or inspected actual rig; front/back/left/right/underchin and exposed collar renders; ±20° head turns, looking down, both arms raised/forward, seated-chair/fishing pose; realistic silhouette and no visible mesh tears, texture stretching, detached neck, floating face mask, beard on chest, fabric penetration or grotesque shoulder scaling.
8. **Deliver real editable files** (new .blend + new .glb), machine-readable mesh/rig/QA manifest, comparative true renders, and a phone-friendly actual rotatable 3D viewer **after** inspection. Save to a durable **private GitHub Release** or durable verified store linked to this branch; independent re-download SHA256 and byte-size match is REQUIRED. Unverified local paths, commit strings, screenshots or a successful script run do **not** prove model backups. Do not deploy to The Wild or change production until owner approves.

## 3. STRICT WALL-CLOCK TIME LIMITS — MANDATORY EACH WORK SESSION

**HARD 15-MINUTE SESSION/CHECKPOINT WINDOW.** Clock starts when Astra begins actual build execution, not after it has exhausted its tool allowance. The objective is to *prevent losing real work and wasting quota*, not to rush an untested finished model. Work in short, recoverable phases and repeat another 15-minute window only from a saved checkpoint as permitted.

- **0:00–2:00 PRE-FLIGHT:** Verify login/write access to **private** repo, source binary availability and Git SHAs, Blender/runtime ability, working branch and artifact upload path. Report a real blocker immediately; do not silently spend 15 minutes searching wrong sources. Start wall-clock timer, record start time in logs.
- **By 0:04 FIRST DURABLE CHECKPOINT:** Preserve a real first-stage source/working project and reproducible transform/measurement record in the private branch or private release, and independently read it back. If this cannot be done, **stop risky edits** and report exact failure rather than losing work. A README alone is not a substitute for binary progress.
- **By 0:08 ACTUAL FIT:** Aim to have original Dad head positioned over genuine Forge full body in a working Blender file, with source meshes unchanged and true front/side/back diagnostic snapshots. If no valid fit possible, save measured blocker and current real project; do not fake a finished seam or spin another uncontrolled version.
- **By 0:12 REMOTE BINARY SAVE GATE:** Upload **whatever actual working .blend and/or .glb exists** to private remote storage; verify size, SHA256 and an independent download/readback, preserving prior successful versions. Reserve final minutes for backup rather than starting new geometry experimentation. If unfinished, mark `PARTIAL — NOT APPROVED`, give the next exact step.
- **By 0:15 HARD CUT-OFF:** No new experiment, geometry edit, or lengthy render inside the same unsaved window. Complete succinct QA/checkpoint and post progress to **Issue #29** with asset URLs + hashes + job IDs + honest blockers. If checkpoint transfer is failing, report failure explicitly; **do not claim saved** and **do not quietly end without a status**.
- **Progress cadence:** concise owner updates at commencement and at least every **3–4 minutes** while actually working, especially before expensive runs. Never leave 20+ minutes of apparent “thinking” with no useful progress. No vague “still working” as a substitute for actual deliverable.
- **If 15 minutes is insufficient to finish the entire character:** save a genuinely usable partial checkpoint by the deadline, say exactly what is done and what remains, and continue from that checkpoint in a *new explicitly tracked 15-minute work segment*, never from scratch. **Do not use the 15-minute cutoff as an excuse to stop the project indefinitely.** If Work quota/session will end, prioritize safe verified save by minute 12.

## 4. Acceptance / owner communication

Dad's authentic face, chin, beard and photo textures must remain recognizable. His body must not look like a weirdly broad-shouldered 25-year-old or have a detached mask; believable 73-year-old proportions/stance and slight upper-back slouch matter, but do not make unapproved global body-sculpt changes before reviewing true Forge body. He will be dressed in a button-up shirt and later has **seated fishing** animation, not default standing fishing. Separate outfit and pose steps are allowed after an authentic fit is safely saved. Owner expects actual 3D viewer/working files, not a simulated 2D photo overlay, more speculative notes, or repeated requests for already-uploaded sources.

## 5. Superseded paths / safety

The old `ASTRA6_START_HERE_CECIL1_HEAD_FIT_2026-11-13.md`, all Cecil Genesis 9 V1–V20 neck patches, and the UNEXECUTED `feature/cecil1-neck-graft-v21-20261113/Character-Vault/Cecil-1/rebuild_neck_graft_v21.py` are **not this project's active build instructions**. Never run the V21 graft; it deletes authentic lower scanned shoulder/neck data, contrary to Doug's directive. Preserve old sources, no deletion or silent rewrite.

**Current status on this document's creation:** BOTH real input GLB **repository entries** independently listed on source branch; no Forge hybrid character/rig/shirt/viewer built or approved yet. The first Work action must inspect actual uploaded Forge body and proceed to source-preserving measured fit.
