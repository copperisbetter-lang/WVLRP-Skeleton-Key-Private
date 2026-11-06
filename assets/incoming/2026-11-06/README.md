# The Wild — original asset intake (November 6, 2026)

These **three original files were uploaded by the owner in ChatGPT**. This private GitHub branch currently contains their **verified manifest and checksums only**, **not** the actual three binary files. Do not treat the private branch as a completed binary backup until the originals themselves are transferred and their SHA-256 hashes verified against `ASSET_INTAKE_MANIFEST.json`.

| Original name | Bytes | SHA-256 (prefix) | Game role |
| --- | ---: | --- | --- |
| `picnic_table (1).glb` | 44,025,216 | `86f5b53cf2a5...` | Picnic table |
| `picnic_table.glb` | 161,163,340 | `adec8722cefb...` | Alternate picnic table, high-resolution textures |
| `sticktogether_free_fbx.zip` | 93,300,280 | `a13619bd94cc...` | Campfire, tree log, shrubs, axe, food props, textures |

## Transfer and verification policy

- Preserve all originals exactly. Never claim an optimized copy is identical to the owner's unmodified original.
- GitHub ordinary Git file size cap is 100 MiB (a 161 MB GLB must instead use Git LFS, a release asset, or another verified storage method). GitHub's browser file upload has a smaller limit; a web form upload of these full files is **not** a reliable route.
- The connected GitHub tool writes UTF-8 source files and API content strings; it currently cannot ingest locally mounted 44–161 MB binary blobs. The temporary ChatGPT file links are not GitHub-accessible download URLs.
- When the binary upload method becomes available, store the raw files in a private repository / private release, validate the exact original SHA-256 recorded in the manifest, then change `upload_status` from `MANIFEST_ONLY_BINARY_UPLOAD_NOT_COMPLETED` to confirmed, with links.
- Neither table nor camp props have been installed in live Stacey Lake. Keep them private until asset licensing is checked and mobile optimization is assessed.

## Exact source (current session)

These source attachments have been checked in the active model container:
`/mnt/data/picnic_table (1).glb`, `/mnt/data/picnic_table.glb`, `/mnt/data/sticktogether_free_fbx.zip`.

Issue #29 tracks the inventory and future completion. The provided GitHub branch is a **checkpoint**, not a completed raw asset archive.
