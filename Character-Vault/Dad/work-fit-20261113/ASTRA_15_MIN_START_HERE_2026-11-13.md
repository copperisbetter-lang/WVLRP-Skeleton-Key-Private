# START HERE — Dad approved head → Genesis 9, Astra Work 15-minute recovery handoff
**Prepared 2026-11-13 for Doug.** PRIVATE repository only. Isolated working branch: `feature/dad-g9-astra-ready-20261113`. This branch is based on `feature/dad-g9-recover-fit-inputs-20261113`. **DO NOT work on main, edit production, or redesign Dad.**

## READ THIS FIRST: stop before spending the timed session
Astra's previous ~18-minute Work session ended before the joined GLB/.blend could be uploaded. We need a *durably saved real file*, not more prose. Set a hard 15-minute working limit with a 3-minute safety margin for the UI cutoff. Every model change must be saved to local .blend/.glb **and pushed to private GitHub with remote SHA readback before the next stage**. A script saying "saved" is NOT evidence of remote output.

**Known actual blockers:** The exact approved original head GLB and body-reference photo are NOT present as binaries in this branch or the ChatGPT Library (which was full). They were verified in earlier ChatGPT conversations. Current voice chat cannot read the exact original head through Files by old ID. Find/recover them from the earlier original conversation/Work workspace **before starting a new timed modeling session**. If inaccessible, report exactly this and stop; do NOT substitute a generated lookalike.

- Original approved head: `0fb9d652-fffc-49c9-9bd1-fec04ad856f8.glb`; **5,007,800 bytes**, SHA256 `9b65dc8954a4b9ea62f1fa4f81959749c4382ac65a80fae805511b088ece5bb3`; prior ChatGPT file ID `file_00000000243c81f58412858693d22ef0`. 23 Mixamo head joints, 16,298 face-mesh vertices; original likeness and CHIN LOCKED.
- Owner-approved 73-year-old body silhouette reference: `9624.png`, **162,169 bytes**, SHA256 `3ff172306b79d21529ac65e96ad828581cc83a6488b3a5b865893f11845c9ed5`; prior ChatGPT file ID `file_00000000a7fc81f5bcb86314fc27296c`.
- Prior chat ZIP containing original + reference: `Dad_OriginalHead_And_References_2026-11-13.zip`, file ID `file_00000000aa4081f5acdd7144b05f79a1`; this is NOT currently a GitHub asset.
- Durable recovery pointer (different private branch): `feature/dad-g9-v7-reference-torso-20261113/Character-Vault/Dad/DAD_ORIGINAL_BINARY_RECOVERY_POINTERS_2026-11-13.md`.
- Prior Work text claimed it recovered both files with matching hashes, but this does not mean the binary is accessible in a new session.

## Existing source inventory: do not waste time searching
**Everything below is already in THIS private working branch, checked by GitHub readback:**

- `Character-Vault/Dad/fit-source/body.b64.part000` … `body.b64.part062` and `source.json`: source **REJECTED V7** Genesis9 body; exact SHA256 `0458827512efc02669d85daab78e7c2b0110f26d2f5b802a9714e3e6080f6f1f`.
- `Character-Vault/Dad/work-fit-20261113/build_fit.py`: Astra's ORIGINAL head placement and beginning alignment; source left unchanged.
- `.../finish_fit.py`: Astra's ORIGINAL joined neck bridge, one 138-joint G9 output, saved blend/GLB and renders; source left unchanged.
- `.../test_fit.py`: Astra's ORIGINAL basic head-turn and export/reimport checks.
- `.../fit_qa.json`, `.../motion_qa.json`: HISTORICAL recorded QA only (138 bones, 96/323 ring vertices, 419 bridge triangles, reported zero opening, ±25-degree turns), **NOT new successful QA**.
- `.../resume_dad_fit.py`: reconstructs V7 source from 63 chunks and verifies SHA; ordinary mode then calls original Blender scripts.
- `.../prepare_body_blend.py`: recreates missing initial Blender file after source GLB restoration.
- `.../DAD_INTERRUPTED_FIT_RECOVERY.md`, `.../DAD_APPROVED_HEAD_RECOVERY_CHECKPOINT_20261113.md`: source status.
- **NEW in this branch, unexecuted tools:** `.../run_dad_fast_stage.py`, `.../checkpoint_dad_outputs.py`, `.../restore_dad_checkpoint.py`. The fast runner makes temporary COPIES of original fitting scripts with **only slow raster render calls deferred**; geometry, rig, saving and export code remain the original. It cannot promise Blender success or visual correctness.

## No-repeat prep BEFORE starting Astra Work usage
1. Open this exact branch in the PRIVATE `copperisbetter-lang/WVLRP-Skeleton-Key-Private` repo, not `copperisbetter-lang/Wvlrp` public game repo. Obtain an authenticated git checkout; check that a **small text test push and remote SHA readback** can work in this environment (on the isolated branch).
2. Locate original GLB `0fb9...glb` and `9624.png` in the prior chat/Work workspace using file IDs and earlier conversation, not from memory of filenames alone. Hash/size check. No new model creation if either is missing. Use the EXACT head, not the later dark-face or staged GLBs.
3. Check executable Blender and Python; confirm private branch files/63 parts. Do not install software or debug authentication during paid/timed model work if this preflight fails.
4. Real G9 V7 source was **owner-rejected**: too youthful, too-wide shoulders/athletic or otherwise incorrect torso proportions. Approved Dad is a sturdy, broad-shouldered **73-year-old** with a little natural upper-back slouch and age-correct waist/belly, not a gym body. Match `9624.png`, preserve real Dad's original facial features, jaw/chin and texture atlas. Original combined face tests were NOT owner approved.

## 15-minute bounded WORK plan — durable output first
**0–2 min:** verify exact head/reference, Blender, private branch and write access. If blocked stop and report; do not run a useless timed build.
**2–4 min:** restore exact V7 source only, independently confirm 63 parts SHA and stage native G9 rig (138 bones). `python3 Character-Vault/Dad/work-fit-20261113/resume_dad_fit.py --restore-only`.
**4–8 min:** fix age-73 body silhouette against the owner's real reference in an isolated copy. Save a Blender checkpoint immediately and push it. Do not call V7 itself final. If rebuilding head first for technical diagnosis, explicitly mark BODY REJECTED.
**8–12 min:** reuse original fitting scripts to attach exact approved head with correct scale/neck ring, keep original face/chin, rebind to ONE G9 138-joint rig, test for no gap/material blackening. Save actual .blend and .glb BEFORE any slow renders. Push and remote-verify the checkpoint. If time is short, stop after the last safely pushed stage.
**12–15 min:** test export/reimport and basic neck motion; quick front/side/3-quarter views if time; record file paths, hashes, commit/branch, genuine failures, and owner-review status to Issue #29. **Stop by minute 15** with usable output. Never spend minute 15 first attempting upload.

### Fast repeatable stage commands (on a private authenticated checkout)
The base V7 reconstruction and original fit reproduce a *technical first-fit*, **not corrected 73-year-old body proportions**. After the torso correction is staged, adapt the inherited original body builder to use that corrected source; never silently present V7 as approved. Commands below for first-fit recovery only:

```bash
# In repo root; HEADFILE must resolve to exact SHA-approved original GLB.
python3 Character-Vault/Dad/work-fit-20261113/run_dad_fast_stage.py --stage prepare --run dad-session-01 --head "/path/to/0fb9d652-fffc-49c9-9bd1-fec04ad856f8.glb" --blender blender
python3 Character-Vault/Dad/work-fit-20261113/run_dad_fast_stage.py --stage initial --run dad-session-01 --blender blender
python3 Character-Vault/Dad/work-fit-20261113/run_dad_fast_stage.py --stage joined --run dad-session-01 --blender blender
python3 Character-Vault/Dad/work-fit-20261113/run_dad_fast_stage.py --stage motion --run dad-session-01 --blender blender
```

Each successful stage **attempts to commit/push** its actual saved binary files as gzipped/base64 parts to `Character-Vault/Dad/astra-checkpoints/dad-session-01/<stage>/` and remote-checks the pushed SHA. If branch is wrong, git credentials are absent, SHA mismatches, Blender fails, or output is missing, stage fails and MUST be reported. This is newly prepared tooling and has NOT been execution-tested yet. Original scripts contain heavy renders; prefer fast runner, which defers render calls until after durable output.

To resume in a fresh workspace, checkout same branch with the committed checkpoint parts and restore existing stages:
```bash
python3 Character-Vault/Dad/work-fit-20261113/restore_dad_checkpoint.py --run dad-session-01 --stage prepare
python3 Character-Vault/Dad/work-fit-20261113/restore_dad_checkpoint.py --run dad-session-01 --stage initial
python3 Character-Vault/Dad/work-fit-20261113/restore_dad_checkpoint.py --run dad-session-01 --stage joined
```
Run only the stages that exist remotely. Before each new attempt use a NEW run name if rerunning different output; keep old manifests unchanged.

## Acceptance and exclusions
- Approved original head facial geometry/jaw/chin unchanged; source assets untouched. Any dark/black face means material correction, not a new face design.
- Smooth aged neck + head-body transition (no jagged neckline or obvious skin mismatch), correct natural shoulders/chest/abdomen and reference-consistent age, native G9 skeleton and head follows head/neck turn. Verify actual front, side, back, 3/4, plus seated/standing deformation eventually.
- **Deliver:** real `.blend`, real `.glb`, their GitHub checkpoint readback SHA/path, owner-usable browser viewer when possible, screenshots, QA report, and a concise comment in `copperisbetter-lang/Wvlrp#29` distinguishing completed vs missing. A conversation transcript or text saying "done" is NOT the deliverable.
- NO production changes, NO Stacey Lake deployment, NO image-only replacement instead of 3D, NO claimed owner approval. Dad's detailed fishing memories/props/animations live in Issue #29; **do not use timed head-fitting session to implement those unrelated behaviors**. They remain saved for later.

**The job is to preserve meaningful real progress within 15 minutes, not to waste another full session and leave Doug with only a status story.**
