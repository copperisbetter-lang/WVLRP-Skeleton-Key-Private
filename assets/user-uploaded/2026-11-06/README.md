# The Wild — uploaded asset intake, November 6, 2026

**IMPORTANT: This repository branch currently preserves only the verified receipt, sizes, checksums, contents and provenance. The three COMPLETE original binary assets are NOT YET in GitHub. Two verified 2-MiB chunks from the first picnic table are present.**

The owner explicitly requested backing up **all three original uploads**, not just the model inventory. The source assets remain attached to the chat but need a file-capable transfer path into private GitHub. Do not mark a file `saved` or `verified` until the binary is present and its SHA-256 matches the manifest.

| Original filename | Size | SHA-256 | Backup |
|---|---:|---|---|
| `picnic_table (1).glb` | 44,025,216 B | `86f5b53cf2a534a0f5d8ffca69e9ef6cf1d7e4c1584a64cd92e5da4bb96c4bd4` | **NOT YET transferred** |
| `picnic_table.glb` | 161,163,340 B | `adec8722cefb976e13a933dea3444bf35d946e298da01cad5d28fc17f071768a` | **NOT YET transferred** |
| `sticktogether_free_fbx.zip` | 93,300,280 B | `a13619bd94ccde4ed739eb410abe324966367ddea02b98f958ef3b0a81ce80d9` | **NOT YET transferred** |

Source pack `sticktogether_free_fbx.zip` contains seven original FBX meshes and 29 PNG textures, plus README (37 archive entries). The first table has 7 embedded textures and the larger Blender-exported table has 6 high-resolution embedded textures. The tables have the same approximate topology but are separate source variants and must both be retained.

## Permanent backup requirements

Use private GitHub **LFS**, an authorized release-artifact upload, or lossless file parts (max 90 MiB per part) with a reconstruction script. Regular GitHub repository blobs are limited to 100 MB each, so the larger table cannot be committed unmodified. Do not publicly post licensed proprietary asset files.

When actual binaries are saved, update `ASSET_RECEIPT.json` with verified GitHub destination URLs, final hashes and `in_private_github: true`; include complete original source filenames and license provenance.

## Mobile game

Original files are archival sources; mobile optimized versions must be separate. None of the three has been placed into the live game.

## Partial transfer checkpoint

- `chunks/picnic_table_1.glb/part-00000.bin`: verified first 2 MiB (Git blob SHA-1 `828272808228676b5b0e29836656920fa701bd25`)
- `chunks/picnic_table_1.glb/part-00001.bin`: verified second 2 MiB (Git blob SHA-1 `0504233afe7090a7cca9b804d4d9b17bb0b71f45`)
- Only **4,194,304 / 298,488,836 bytes** have been transferred. All three complete originals remain missing. Do not use these partial parts as game assets.
- `reassemble_and_verify.py` refuses missing parts and SHA-256 mismatches.
