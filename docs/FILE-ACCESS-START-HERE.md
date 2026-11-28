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
