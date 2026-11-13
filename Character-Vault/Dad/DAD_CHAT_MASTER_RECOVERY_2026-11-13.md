# DAD AVATAR — MASTER CHAT RECOVERY RECORD
**Recorded:** November 13, 2026 (America/New_York)  
**Scope:** Reconstructs the substantive decisions, build iterations, source files, measurements, confirmed failures, save status, and recovery instructions from this Dad-avatar working conversation. **This is a detailed project record, not a verbatim export of the entire ChatGPT transcript.**  
**Owner status:** The owner expressly rejects V7 as an accurate body likeness; DO NOT call V7 approved. No further body changes without an owner instruction.

## A. Nonnegotiable source-of-truth references

### Dad's approved likeness/head
- The **new photorealistic head-only model** made by combining several genuine Dad photographs and passing the composite into a 3D creation service is the accepted likeness. It includes **lower neck, upper trapezius and partial shoulders/upper chest**. It is **not** the older colored Dad body GLB, not the earlier face-test models, and not the temporary bald G9 placeholder.
- Exact original user-uploaded head source: `0fb9d652-fffc-49c9-9bd1-fec04ad856f8.glb`. SHA256: `9b65dc8954a4b9ea62f1fa4f81959749c4382ac65a80fae805511b088ece5bb3`.
- Source head measured at **16,298 vertices**, **28,717 triangles**, **23 Mixamo-style joints**; original source scale is normalized to local Y 0–1, front faces local +X. Original source must never be destructively overwritten; source texture/material likeness must be preserved.
- Dad's reference photo set was provided within chat, including outdoor fishing / lake / family scenes. These photos and screenshots are included in the archive below. The **approved head model** is accepted more strongly as facial likeness than earlier attempted modifications.

### The agreed BODY reference
- Canonical user-supplied image: `9624.png`, SHA256 `3ff172306b79d21529ac65e96ad828581cc83a6488b3a5b865893f11845c9ed5`. It depicts an elderly man around 73, salt-and-pepper hair/beard, **broad shoulders, mature solid chest, moderately rounded natural belly, ordinary narrower masculine hips, leaner thighs**, black boxer-style shorts. The picture is a desired body silhouette reference, **not** a finished body mesh or a calibrated anthropometric scan.
- User confirmed this is the body shape agreed on. Previous assistant iterations confused "sturdy" with overweight or athletic. Neither is acceptable. Preserve a slightly slouched upper back as characteristic; avoid default perfectly erect posture when moving to final rig.
- Do not assume the body image's generated face replaces the user-approved stand-alone 3D Dad head.

### Project destination and Dad's mannerisms
- Final model is for **The Wild / Stacey Lake**; Dad is meant to be recognizable and welcoming rather than a generic NPC.
- Dad's characteristic fishing is **SITTING**, not standing. Two matching folding canvas camping chairs with crossed metal legs: Dad sits in one (cup holder), turns the second backward next to the water and props his rods on its backrest. Preserve natural small upper-back slouch, seated casting, hold/reel/land fish animations. Those are future tasks, not completed in this conversation.

## B. Exact model/build timeline and owner feedback

| Version | Technical status | Owner/visual outcome |
| --- | --- | --- |
| Original colored Dad model, Face Comparison/Test 1/2 | Legacy GLB and HTML viewer files saved as chat artifacts; screenshots show face nose/brow problems. | Superseded when owner provided much better newly generated standalone head. Preserve for history only. |
| **New separate head-only GLB** | Source includes face, beard, hair, neck, *partial shoulders* and 23 joints. Original approved and unchanged. | **Approved facial likeness. MUST use this head.** |
| V1 G9 body | Native Genesis 9 138-joint effort; initial release green. | Old source shape was wrong/female-derived; not acceptable. |
| V2 G9 body | Attempt to rebase on neutral G9; first CI red because release tag conflict, next green. | **Severely rejected.** Half of mesh "shattered" into angular spikes, female breast/groin phototextures; user compared it to Silent Hill. |
| V2 actual root cause | Builder searched unrestricted `Morphs/` files and chose `G9 Base Bra` wardrobe/clothing stocky/portly/older/heavy deltas (~5,382 indices), mistakenly applying them to ~25k body vertices. It also reused old **feminine** Yan V8 UV/skin. | Lesson: a green job/valid GLB/138 bones is NOT visual success. Lock morph search to `Genesis 9/Base/Morphs/Daz 3D/` and use owner-supplied G9Masculine04 genuine skin maps. |
| V3 G9 male | New proper native neutral + BaseMasculine geometry, genuine male 04 skin, strict morph paths and mesh-continuity, actual browser render. | Intact but too young/slim for Dad. Useful clean male starting reference. |
| V4 G9 | Broadened belly/waist/hips/thighs, independent front and side screenshots. | User: **"This guy is fat, dad wasent fat."** Rejected. |
| V5 G9 | Reduced belly and thigh bulk; 138-joint genuine G9 rig and male skin. | User initially: "Not terrible"; later with real head photo overlay: **still too wide through hips/thighs, still fat**. Rejected as final. |
| V6 G9 | -12% outer hip/upper-thigh x-width taper, -5.5% lower-waist x-width, preserved broad shoulders, flatter abdomen; successful Chrome QA and immutable release. | User comparison to agreed body image: **overcorrected** to very youthful/athletic V-taper and virtually flat midsection. Not accepted. |
| V7 G9 | Follow-up torso expansion (additional smooth up to 26.5% localized center torso, 10% waist factor and +0.023m modest forward belly), retained V6 narrower hip/thigh mapping; CI rerun #2 green, V7 release archived. | User compared V7 side by side with reference and said it **progressively went backwards**, final time exhausted. V7 **NOT APPROVED**. Stop sculpting by guessed percentages. |

Actual exact V2 source failure was diagnosed and recorded in private `Character-Vault/Dad/DAD_V1_V2_REJECTION_GEOMETRY_REPORT.json`. The V3–V7 generation scripts/workflows, generated GLB/HTML files, browser QA, and source references are in the private GitHub repository.

## C. G9 body version references and release state

All GitHub links below are to **PRIVATE** `copperisbetter-lang/WVLRP-Skeleton-Key-Private` (account authentication may be needed).

- V1 tag `dad-g9-stout-age73-body-v1-20261112`.
- V2 tag `dad-g9-stout-age73-body-v2-neutral-20261112` — BROKEN/REJECTED.
- V3 tag `dad-g9-stout-age73-body-v3-clean-male-20261112` — proper male source/skin QA baseline.
- V4 tag `dad-g9-stout-age73-body-v4-stout-proportions-20261112` — overweight proportions.
- V5 tag `dad-g9-age73-body-v5-natural-sturdy-20261112` — too wide in owner likeness.
- V6 tag `dad-g9-age73-body-v6-reference-20261113` — too athletic/narrow waist.
- V7 tag `dad-g9-age73-body-v7-mature-torso-20261113` — succeeded in CI but still unapproved.
- V7 builder: `Character-Vault/Dad/build_dad_g9_reference_73_v7.py` on branch `feature/dad-g9-v7-reference-torso-20261113`; its workflow `.github/workflows/dad-g9-v7-reference-torso.yml`. CI run `43375544549` passed build/source, actual Chrome WebGL front/side, evidence upload and immutable release readback. The first V7 run `43375243173` failed only because the QA script checked nonexistent `window.__YAN_V7_SCENE`; the carried-forward viewer JS uses `window.__YAN_V6_SCENE`. Fixed before green run.
- V7 direct private body-only HTML download: `https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/download/dad-g9-age73-body-v7-mature-torso-20261113/Dad_G9_Male_Stout_Age73_Body_V7_ChromeViewer.html`. **Does not contain the approved Dad head.**
- The persistent saved historical issue is **`https://github.com/copperisbetter-lang/Wvlrp/issues/29`**, not the old "vault" issue or an unrelated issue. Issue #29 carries all intermediate notes and the prior chat recovery inventory.

## D. Verified head/neck/shoulder fit measurements (TEST FIT ONLY)

- G9 V5 body neck socket width around world Y=1.56 m: about **0.132 m**. Original G9 V5 reference mesh vertical extent approximately 1.804m.
- Original approved head source at local Y=.24: lateral span ~.4152 normalized; at local Y=.02 (partial shoulder shell): ~.705 normalized.
- Initial provisional non-destructive scale **.325 m per source unit**, neck width ~.13494 m, crown at about world Y=1.807 m.
- Provisional rigid transform: local head front +X rotated **-90° around Y** to face G9's forward +Z. Translation **(0, 1.482, -0.030) meters**. This is **only a first-fit guess**, not an approved finished attachment.
- Aligned test GLB `Dad_ApprovedHead_G9V5_Aligned_FitStage1.glb` SHA256 `b41e774fee49ff82fecd4f4a92e71a3f26e74d8c82266267898f3c0725a079a3` preserves the original 23-joint head mesh but isn't transferred/welded to 138-joint G9 body.
- Fit code `align_dad_head_to_g9v5.py`, diagnostic reports `Dad_MasterHead_Mesh_Measurements.json` and `Dad_ApprovedHead_G9V5_Fit_Stage1_Report.json`. Previous first-fit instructions `Character-Vault/Dad/ApprovedDadHead_V5_Attachment_FitStage1_README.md` committed on V5 feature branch.
- Neck/shoulder integration MUST account for **overlapping partial shoulder shell**, not attach as a spherical head only. Preserve Dad face, his natural neck width and trap profile. Align scale, world height, lateral orientation and normal axes. Select seam boundary below neck near upper traps, remove duplicate V5 geometry and shoulder overlaps, transfer skin weights to G9 skeleton, check neck flex and both arms/shoulder deformations, texture transition, and 3-view QA. Original source never overwritten.
- NO verified completed head-to-body weld, no final neck skinning, no approved composite and no game animation created in this chat. Never imply otherwise.

## E. Viewer/delivery lessons and actual status

- User requires a **one-click mobile viewer link**, not a list of private GitHub release assets and **not** a ZIP by default. User is on a Samsung Android device using an HTML viewer from Downloads.
- Body-only HTML viewer generally worked in Samsung Chrome, but the copied old Yan V8 footer strings (e.g. feminine / Charm hair references) caused confusion. Remove old irrelevant metadata in any future real Dad viewer.
- The "head-fit" HTML contained Dad's approved 3D head but **required choosing a separately downloaded V5 GLB or self-contained body HTML** from the phone; user displayed an empty "waiting for V5 body" panel. A fallback preview was added, but Android threw `Failed to execute 'texImage2D' on 'WebGL2RenderingContext': Overload resolution failed`. Therefore WebGL cannot be assumed healthy on phone.
- A separate one-tap **2D photo-overlay comparison** was created: `DAD_V5_HEAD_SIZE_ONE_TAP.html`, with Dad's actual head picture over screenshot of V5 body, size/position controls, no GLB file picker and no WebGL. Owner posted a resulting body/head comparison, identifying V5's wide hips/thighs. **This is NOT a 3D merged character.**
- Fix mobile native 3D input/texture quality separately; pre-embed both real GLBs/optimize textures, validate Samsung, no fake QA tests passed off as actual on-device acceptance.
- GitHub's `actions/upload-artifact` test transfer was blocked by artifact storage quota (distinct from saved GitHub Releases). ChatGPT Library upload also failed (see below). Do NOT claim private GLB/HTML bytes were attached to a sandbox link unless path exists and was verified.

## F. Save inventory — what survived, what did not

**Verified saved to GitHub:**
- Body versioned branches, builders/workflows, V1–V7 private releases, CI test output summaries, V3–V7 real screenshots as appropriate; long issue #29 history.
- Private GitHub status document: `Character-Vault/Dad/DAD_2026-11-13_SAVE_INVENTORY_AND_BACKUP_STATUS.md`, commit `26d9bf740f1609843fd4892a81f89bfd2fb227ec`.
- **This master document** in private GitHub plus Issue #29 pointer.

**Present in ChatGPT conversation-backed files, NOT confirmed committed as binaries to GitHub:**
- Approved exact head source `0fb9d652-fffc-49c9-9bd1-fec04ad856f8.glb` and associated genuine photo references; aligned head GLB, interactive fitting viewers/JS, older colored GLBs and many screenshots.
- Local full SHA256 per-file manifest: `Dad_Avatar_Backup_Manifest_2026-11-13.json`. This is a verified conversation artifact, not a private GitHub binary archive.
- Three conversation-created ZIP archives were checked for ZIP CRC and exist at their exact paths, but they are **NOT uploaded to persistent GitHub/Library**:
  1. `Dad_OriginalHead_And_References_2026-11-13.zip` — **23,242,775 bytes**, SHA256 `0977359a7b262f8bf7b78d4ee79f28c02e059350632bf37f3629554059220430` (39 archive entries).
  2. `Dad_FitViewers_And_Source_2026-11-13.zip` — **38,328,246 bytes**, SHA256 `bb9c14d127c1019ab068e282a24eb5e1301e789b6d77785bae8c123b9f2a7859` (18 entries).
  3. `Dad_PreviousColoredModels_2026-11-13.zip` — **14,099,295 bytes**, SHA256 `e479d3f790c43adce240638385bf4e6c47f1f2f0721ac8c6cae8eea259793cbf` (4 entries).
- The previous attempt to upload the original head, body reference and ZIP files into ChatGPT Library was **rejected as `library_storage_limit_exceeded`**. A folder may have been created, but NO archive uploads succeeded. Do not claim full backup coverage.
- Recommend user download ZIP files from same conversation and save to owner-controlled durable storage. The remote archive gap must be closed before we can guarantee full disaster recovery.

## G. Exact final project acceptance state and recommended resume workflow

1. **Stop all edits** until user explicitly chooses to resume. The last user statement after V7: **"Well officially out of time, and you've progressively went backwards...again."**
2. Begin next session from **approved original Dad head** and **agreed body reference 9624.png**. Do not confuse them with rejected source versions or older colored model.
3. Before any new mesh edit, create a transparent dimensional **reference silhouette measurement**: normalized shoulder-to-waist, shoulder-to-hip, chest-to-waist, thigh/pelvis width, apparent upper torso height, belly side profile. Be candid: the image is not a measured scan. Get owner to approve silhouette target against his own memory.
4. Modify one regional body width at a time against that specification, preserve genuine 138-joint native Genesis 9, male skin and UVs, reject wardrobe morphs; render actual front/side/three-quarter comparisons. A passing build is NOT owner acceptance.
5. When a BODY candidate is approved, import and align his genuine exact head including partial shoulders; plan seam and weight transfer using measurements above. Use a one-tap real viewer tested on phone; do not present a composite photo as a completed 3D rig.
6. After fit acceptance, handle natural elderly posture and chair/seated fishing animations, then world integration.
7. Never erase earlier branches/releases, head source, zip archives or Issue #29 history. Work through fresh branches, carry forward exact hashes and source references.
8. Report truthfully what has been saved versus still missing. No more silent false 'finished' or 'ready' claims.

**BOTTOM LINE:** All important process/decision information has now been consolidated in private GitHub. **Not every original source or local viewer binary has a verified permanent remote backup.** The approved original head remains a critical pending off-chat backup.
