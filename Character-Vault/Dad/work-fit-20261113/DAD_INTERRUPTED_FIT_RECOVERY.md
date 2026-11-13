# Dad 2026-11-13 interrupted first-fit recovery (isolated continuation)

This branch preserves the ORIGINAL saved `build_fit.py`, `finish_fit.py`, `test_fit.py`, `fit_qa.json` and `motion_qa.json` unchanged. The first joined reference-fit was calculated in a Work session but its `.blend` and combined GLB failed to persist. Existing QA is a RECORD of that earlier run, not proof of the new run or owner acceptance.

## Exact inputs and blocker
* Recoverable from this branch: 63 base64 chunks in `Character-Vault/Dad/fit-source/`, original rejected V7 body GLB SHA256 `0458827512efc02669d85daab78e7c2b0110f26d2f5b802a9714e3e6080f6f1f`.
* **NOT saved in this GitHub branch:** original approved Dad head `0fb9d652-fffc-49c9-9bd1-fec04ad856f8.glb` SHA256 `9b65dc8954a4b9ea62f1fa4f81959749c4382ac65a80fae805511b088ece5bb3`. Recover from the prior ChatGPT conversation attachments using the identifiers documented in Issue #29. It was explicitly not verified backed up to GitHub.
* **NOT saved in branch:** `work/body_original.blend`, `work/fit_initial.blend`, `work/Dad_G9_Joined_Fit.blend`, or `work/Dad_G9_Joined_Fit.glb`.

## Repeatable procedure
Run from any clone of this PRIVATE repository:

```bash
python3 Character-Vault/Dad/work-fit-20261113/resume_dad_fit.py --restore-only
# Recover exact approved head GLB from earlier chat, do not re-create it.
python3 Character-Vault/Dad/work-fit-20261113/resume_dad_fit.py \
  --head /path/to/0fb9d652-fffc-49c9-9bd1-fec04ad856f8.glb \
  --blender blender
```

First command reassembles and checks all 63 source chunks without requiring Blender. Second validates the head SHA, uses Blender to reconstruct missing `work/body_original.blend` from the body GLB, and invokes the THREE SURVIVING actual fit scripts in original order. Each run can be repeated without corrupting original head or body inputs. Outputs go into ignored/untracked `work/` until explicitly verified/saved.

**Scope limitation:** This reproduces the earlier *first-fit candidate* only. The V7 body is rejected (young/wrong torso and shoulder proportions); this script does not magically solve likeness, age-73 proportions, neck material continuity or facial QA. The first-fit logged one 138-joint G9 rig, 96/323 neck-ring vertices and 419 connecting triangles; no final owner approval. Do not claim a new model was built until the scripts actually run and new output readback is verified. Do not modify the approved original head.
