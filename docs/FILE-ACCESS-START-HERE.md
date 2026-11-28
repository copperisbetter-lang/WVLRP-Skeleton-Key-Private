# File access — start here (2026-11-27 ET)
Purpose: stop repeated rediscovery and inaccessible saves. No new storage service, no Railway, no phone downloads, no changes to production or original assets. This is an index on a private documentation branch, not a binary transfer fix.

## Proven standard-chat recovery
1. List the exact ChatGPT Library folder with files.list (surface library, library_path below). Resolve current file_id from the returned item. For unknown location use Library search or paginated listing; never treat a search hit as the file itself.
2. Call files.materialize with items:[{file_ref:{file_id: actual ID}}] (raw file default). Use returned container path, not an assumed path.
3. Verify byte length and SHA-256 in the container; parse GLB header/JSON, ZIP CRC, image decode, or native editor reopen as appropriate. The sandbox path is temporary: persist the Library path and ID, not sandbox path.
4. Each worker must test the route in its own session. Save only after independent readback. Do not delete originals or duplicate large assets unnecessarily.

## Real files recovered and checked
| Library path | File ID | Bytes | SHA-256 | Validation |
|---|---|---:|---|---|
| /Project Backups/Alex-Fishing-V22/Alex_Fishing_Only_V22.glb | file_00000000cf4481f5890a28216792831d | 16230392 | e1b24456a3ac97adde4821a8808145b1d0a9673be88232f4563089bc26a35e69 | GLB v2, declared size, JSON, 14 animations |
| /Project Backups/Cecil1-2026-11-23/Cecil1_Resume_Core_2026-11-23.zip | file_0000000069d481f5b1342549c39ae3fe | 71271122 | 902872319229a9afd655eb85ba136176a1b3fc9bb4f81169089b60d25bfe83f3 | 11 entries, CRC pass |
| /WVLRP-Beach-Women-G9-Private-Working-Copies.zip | file_0000000023d081f9a5267e216c6041b8 | 11772935 | 0404f2092f625fc9f42e09e6b8f6091d368e392c942a6da7fc8c33973434f402 | 16 entries, CRC pass; not original G9 archive |
| /WVLRP-Daytime-Beach-Cast-for-Gate.zip | file_000000009a5481f9b599bd22f8ca0e9b | 6812888 | f82fe97b551c48f35120be00ec2d93391a896caecb992144a6c5be3344d540ff | 7 entries, CRC pass |
| /Appalachian Cliffside Forest Panorama.png | file_00000000fcb081f58e429fcb3121d440 | 2380421 | 209cf7caa9b5c6efbe562751b334d859b6f54b86b1d5485157d9d2c8dbbf289e | PNG 1774x887, image verify pass |
| /The Wild/Face Morphs/Blonde Head 01/Stage 02/state_Blonde_Head_01_FirstFaceFit.blend | file_00000000510881f5951a661cdc272f6f | 6338125 | 1710b10aa48dfd9308af904d50d238849b643b6868c976de37db21ddcc793f89 | Zstd first frame decompresses to BLENDER header; full native reopen not tested |

## GitHub-only assets
Private Dazgen9 release: asset IDs 729774158, 730234066, 730242786 for Starter Essentials parts 01-03. Metadata verified, bytes not retrieved in this chat. GitHub text connector cannot retrieve these binaries; regular private GLB fetch_file base64 returned empty, fetch_blob returned decode error. Do not repeat either failed route. Existing private runner transfer workflow uses same-repo gh release download; current private runs 46101624131 and 45937585510 both failed before job steps; first job log unavailable, cause not yet verified. Do not create more workflows until actual runner blocker identified. Use existing approved binary-capable worker session if available. Do not expose licensed assets or credentials publicly.
## Handoff
Issue 29 remains the coordination entry point. Record a new checkpoint with actual validated bytes and durable path. No new model/viewer edits or release claims from this audit. No deletion.


## Repository-wide inventory checkpoint (2026-11-27)
All branch pointers and release entries returned by paginated GitHub enumeration are recorded; no pagination cap reached. Main trees returned without truncation.
- [Public repository baseline](file-access-inventory/Wvlrp-baseline.json): 1,794 files / 110 directory entries on main, 257 branch tips, 4 releases / 17 release assets.
- [Private repository baseline](file-access-inventory/WVLRP-Skeleton-Key-Private-baseline.json): 723 files / 99 directory entries on main, 115 branch tips, 136 releases / 703 release assets.
- [Tag references](file-access-inventory/tag-refs.json): 4 public, 135 private.
- [Private branch trees 0–7](file-access-inventory/WVLRP-Skeleton-Key-Private-branch-trees-000-007.json) and [8–19](file-access-inventory/WVLRP-Skeleton-Key-Private-branch-trees-008-019-1.json): 20 complete historical/working branch trees represented as deltas against the pinned private main baseline. Both lake candidate and character-studio branch are included. Remaining branch contents can be enumerated by their pinned commit SHA with GitHub GET /repos/{owner}/{repo}/git/trees/{sha}?recursive=1; a truncated response requires subtree traversal. Remaining branch contents, every historical commit, Actions artifacts, and actual bytes of every mapped file are NOT exhaustively audited. Each inventory JSON was independently read back and compared to the written content.

## Corrected direct GitHub retrieval finding
Earlier empty binary response was not a blanket inability to retrieve binary. Use fetch_file(repository_full_name, path, ref=exact commit SHA, encoding="base64"). Decode returned content, compare byte count to tree entry and SHA-1 of the Git blob header plus bytes to original blob SHA. This verifies content rather than metadata. Never interpret empty content on a nonempty blob as success. Actual tests against private main 327279c03f8a152eb65c316efa974dc5c7af2145:
- Character-Vault/Emma-Gen8/V9-RealHair/TOULOUSE_ORIGINAL_16_COLORS_CONTACT_SHEET.jpg: 83,959 bytes, 0ed593c6f0b57b7881fd29436769273b9f77b068, exact computed Git hash match.
- Character-Vault/Genesis8-NewGirl/V1/Genesis8_NewGirl_V1_EDITABLE.blend: 834,025 bytes, 98f87d8175386029714f48ee2657ebab86275102, exact computed Git hash match.
- Character-Vault/Genesis8-NewGirl/V2/Genesis8_NewGirl_V2_RIGGED.glb: 1,022,448 bytes, 115848544f1e257a41671513647188edccbbf1a4, exact computed Git hash match, glTF v2 header.
- assets/private-laura/builds/laura-original-3788-first-pass.glb: expected 1,527,736 bytes, returned zero, FAIL. Likely size-related; exact threshold untested. Direct retrieval proof is in connector execution, not a confirmed transfer into a Blender workspace.
- Public and private text/chunked storage paths are indexed; recovery of an entire chunked payload must separately verify manifest, order, individual Git hashes, and reconstructed final digest.

## Required resilient access standard (not yet universally achieved)
Every active production asset must have an immutable source locator (repo/ref/path/blob SHA or release asset ID), original byte count/hash, a verified byte retrieval procedure, and a second independently tested recovery route where practicable (e.g. authorized existing Library backup). For text and small binaries, direct pinned fetch and byte/hash check. For larger or release-only files, prefer verified existing Library copy; alternatively use an existing authorized binary-capable GitHub worker/runner (git checkout or gh release download), validate actual bytes, then verify an authorized persistent backup. Do not publish private content, duplicate blindly, store credentials in Git, delete originals, or claim zero-failure access. Files without demonstrated byte recovery stay UNVERIFIED, even when their location is mapped. GitHub Actions recent private jobs failed before execution; old artifact availability and full cross-session recovery are not confirmed. No new workflow was deployed. No production code, models, main branch, or viewers changed. All three workers must check this index and record retrieval tests before beginning asset changes.

## Freeze recovery checkpoint — 2026-11-27 23:17 ET
Fresh standard-chat session independently reopened this guide and the recursive tree of this private documentation branch (tree 62ecf0ab7656260a849186a00fe48d56138e91c6, not truncated). Nine private shards cover indices 0–114 and sixteen public shards cover indices 0–256 under `docs/file-access-inventory/`. Both final shards (private 104–114, public 249–256) were fetched and parsed in this session. This supersedes the earlier partial branch inventory count above. The inventory maps locations, not proof of binary recoverability. No new full binary retrieval, runner fix, worker-to-worker test or original asset modification was performed. Next priority: authorized large-file/release retrieval route, verified byte count and digest on the Genesis 9 source archives, then independent worker tests. Do not restart inventory, use Railway, or delete files. Keep Issue 29 as coordination entry point.
