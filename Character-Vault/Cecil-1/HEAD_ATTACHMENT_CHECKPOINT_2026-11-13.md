# Cecil 1 head attachment checkpoint — 2026-11-13
## Current result: PARTIAL, saved and independently verified before 15 minutes
Repository: copperisbetter-lang/WVLRP-Skeleton-Key-Private
Branch: feature/cecil1-headfit-checkpoint-20261113
Successful build/run: https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/actions/runs/43529917181
Latest release: https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/tag/cecil1-headfit-joined-43529917181

Actual editable model: Cecil1_Dad_HeadFit_JoinedCandidate.blend
Size 24,490,609 bytes
SHA256 4bfea3e06a4de419d23041b657659d2267cc6c29ca7ecaffc44cb736574a64e6

Actual exported model: Cecil1_Dad_HeadFit_JoinedCandidate.glb
Size 13,962,824 bytes
SHA256 b3e74141c1d3e409db0d7bf1a5836354cf1f213787ca2927affb94469608b6b5

Release upload followed by fresh download, SHA256 verification and byte-for-byte cmp PASS.
Blender editable file reopened for actual front/side rendering.
GLB reimported into clean scene: one native 138-bone G9 armature.
Original source GLBs remain untouched; both original expected SHA256 checks passed.

## What changed
- Registered approved Dad scan using a single uniform transform; scale 0.30930260484296346, z offset 1.4939906233064506. Original facial topology/likeness not resculpted.
- Removed redundant G9 head and eye/brow objects on working copy; native rig retained.
- Neck socket measured from native neck1/neck2 midpoint, z 1.528663694858551.
- Removed scan lower shoulder region on working copy, bound head to native G9 head/neck2 groups.
- Corrected imported metallic/normal shader links and connected original scan Image Texture (Image_1) to base color. No repaint or replacement head.
- Attempted lower-neck transition bridge, 479 triangles.
- Exact-coordinate assertions passed for all original Cecil vertices below socket; NO shoulder/torso/limb sculpt or aging.
- Exact-coordinate assertions passed for face/chin vertices above z=1.56 after uniform registration.

## Known failure / unfinished work — DO NOT claim finished
- seam_finished=false; 350 open neck boundary edges remain.
- Actual front/side renders show a residual lower-neck ridge/flap and texture transition.
- Angular sorting of boundaries did not produce a fully closed topological seam. Next pass should trace connected boundary edge loops, distinguish coincident UV seam vertices and multiple scan loops, and join correct loops. Do NOT blindly cap or claim watertight.
- Face/chin above z=1.56 and body below socket must remain protected.
- Head is rigidly weighted to G9 head with neck blend; expression rig and motion/deformation acceptance NOT tested.
- Owner appearance approval pending. Not game deployed. Body is intentionally clean/unaged.

## Recovery
Use gh release download cecil1-headfit-joined-43529917181 --repo copperisbetter-lang/WVLRP-Skeleton-Key-Private.
Read QA.json and SHA256SUMS.txt. Verify both binary hashes above.
Earlier pristine imported stage release: cecil1-headfit-initial-43529184423.
Earlier open-seam registration release: cecil1-headfit-bound-43529459001.
Original body release: cecil-1-genesis9-clean-masculine-20261113.
Original head remains Character-Vault/Cecil-1/0fb9d652-fffc-49c9-9bd1-fec04ad856f8.glb on original Cecil branch.

## Reproducible work and previews
Character-Vault/Cecil-1/fit_cecil1_registration_v1.py
Character-Vault/Cecil-1/render_cecil1_registration.py
Character-Vault/Cecil-1/front_preview.b64 and side_preview.b64 are actual rendered PNG bytes encoded in base64, not generated illustrations.
.github/workflows/cecil1-headfit-checkpoint.yml
Model backup runs BEFORE rendering.
GitHub Actions artifact quota is full; private RELEASE uploads work and were independently verified.
Local git/gh had no authentication; GitHub connected tools plus private Actions performed build.
STOPPED within bounded session; no further build running.
