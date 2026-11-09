# HARD STOP POLICY — PRESERVE OWNER ORIGINALS BEFORE ALL CHARACTER WORK
Effective 2026-11-09. Owner directive for ALL DAZ, Genesis 8/Genesis 3 and other character/animation uploads. Applies to every future project session and every "Gator" working on WVLRP / The Wild. Read this before touching a newly uploaded character.

## Non-negotiable source-preservation gate

**No viewer, inspection of character geometry, extraction for a model, animation attempt, conversion, editing, retargeting, rendering, or other character build starts until the COMPLETE UNMODIFIED ORIGINAL OWNER-UPLOADED ARCHIVE is stored in the PRIVATE GitHub vault and independently restored and hash-verified.** The only permitted prior actions are locating the uploaded file, reading its byte length and SHA-256 to verify backup integrity, and making the exact original backup.

1. **FIRST action: BACK UP SOURCE.** Treat the original ZIP (or original uploaded file(s)) as irreplaceable master. Copy raw original bytes unchanged into durable PRIVATE GitHub-owned storage. Prefer a private GitHub Release asset for large originals (the ZIP may exceed GitHub's normal 100 MB repository-file limit). Use a controlled transfer workflow or an appropriately verified chunked archive when necessary. Never substitute GitHub Markdown, conversation artifacts, Library copies, sample images, converted GLB, edited ZIP, or a demo viewer for the ORIGINAL.
2. **READ BACK AND VERIFY.** Retrieve the private GitHub-saved original into an independent environment. Match exact byte length and SHA-256 with the uploaded original. If ZIP, verify directory/integrity/CRC after restore. Record original filename, exact bytes, SHA-256, stored GitHub path/release asset URL, GitHub commit/workflow ID, recovery test, and date in the character's private Character-Vault record.
3. **FAIL CLOSED.** If transfer, release upload, source access, quota, or independent download/checksum fails, mark `BLOCKED — SOURCE NOT SAVED`. Tell owner immediately and STOP before any model/viewer/animation work. Do not claim saved or ask the owner to trust a text record. Do not silently advance because the source still appears in a conversation.
4. **WORK FROM COPIES ONLY AFTER BACKUP.** Preserve the unaltered original indefinitely. Place all derived assets (editable DAZ presets, authentic morphs, textures, rig/skeleton, work files, GLB/FBX, original supplied animation clips, new animation versions, working offline phone viewer, QA/manifest/scripts) in versioned private vault locations; verify remote readback before declaring each deliverable saved. Keep previous versions intact.
5. **OWNER CONTROLS DELETION.** A character may be rejected or become unnecessary, but only the owner may authorize removal of any original/archive or version. Never auto-clean, overwrite, replace, or delete to save space. Do not destroy a paused character.
6. **ANIMATIONS ARE A SEPARATE PROBLEM.** Keep the exact native DAZ / Genesis 8 base, original rig, skin and morphs safe. First inventory actual native animation files and compatibility; identify skeleton/retarget issues rather than inventing motions or replacing the master. Work on a cloned experimental version, clearly label unapproved walks/poses, and require owner visual acceptance on the real device for claims of a good animation. Animation failures must not threaten the original archive.

## Mandatory checkpoint/report — immediately after every character intake

- Character canonical name; exact original filename(s)
- ORIGINAL RAW SOURCE SAVED to PRIVATE GitHub? **YES / NO**
- Remote private URL/release and version/commit
- Original bytes + SHA-256
- Independently RE-DOWNLOADED and matched exact bytes/hash? **YES / NO**
- Restored archive ZIP/CRC test? **PASS / FAIL / NOT APPLICABLE**
- All source dependencies included or separately preserved? **YES / NO** (identify dependency)
- Work authorized to begin? **YES only if previous source gate passes; otherwise BLOCKED**
- Derived assets and animation approvals: each separate, never confused with source backup

**Do not use the word SAVED for a character when only the converted geometry or a Markdown record is stored. Say explicitly which originals and outputs are actually retrievable.**

## Historic outstanding gaps at adoption

- **Zan (DY Gu original 106,054,561-byte ZIP)**: authentic V1 rigged GLB and V1 HTML viewer exist in private GitHub, BUT original ZIP and V2 eye-fixed HTML viewer had NOT been verified uploaded. Source archive gate remains **FAILED**; documentation/model is NOT a full recovery.
- **Zin (DY Jia original 114,700,007-byte ZIP)**: earlier Issue #29 record reported a metadata file only, with original/GLB/viewer not all preserved. A later GitHub private release named `zin-original-dyjia-source` has been observed with asset `Zin_Original_DY_Jia_For_G8F.zip` and matching digest, but additional restore verification/derived asset backup status must be determined independently. Do not assume completion.
- **Baby Ruth**: owner's PAUSE remains in force. No character/animation changes without explicit resumption.

## Scope / enforcement honesty

This is an owner-directed written working rule and GitHub coordination record. It does not magically ensure that another ChatGPT conversation reads it or that a file transfer succeeds; each session must consult it and demonstrate remote source-recovery evidence before beginning. If access to a user upload is missing, disclose the blocker immediately; never improvise a substitute or make the user reupload without first verifying possible recoverability.

**Prime directive: SAVE COMPLETE ORIGINAL FIRST. VERIFY RETRIEVAL. ONLY THEN WORK.**
