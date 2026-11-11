# HighQuality Female — Natural Skin V3
**Asset status:** SAVED · DETAILED CHARACTER ASSET · PRIVATE · USER-APPROVED VISUAL DETAIL
**Owner approval on 2026-11-10:** “Ok, she has beautiful detail, save her as a detailed asset.”
**Identity:** Keep this original model’s neutral asset name `HighQuality_Female_NaturalSkin_V3` until the owner supplies a character name. This is **NOT Laura, Ellah, or another previous character**. Ellah contributed the photo-skin maps only.
**Priority:** Preserve and reuse as a **high-detail character/character-source candidate** for The Wild/WVLRP. No transformations, size changes, or animation retargeting are approved by this save request.

## One-click phone viewer (confirmed actual original 3D)
[Open/download the standalone Samsung Chrome viewer](https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/download/newtestfiles-highquality-female-original-fbx-viewer-v1-20261110/HighQuality_Female_NaturalSkin_V3_Offline_Chrome_3D_Viewer.html)

## Permanent source and outputs
Private release: https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/releases/tag/newtestfiles-highquality-female-original-fbx-viewer-v1-20261110

| Asset | Exact filename | Size | SHA256 |
|---|---|---:|---|
| **Real rigged 3D model** | `HighQuality_Female_NaturalSkin_V3.glb` | 41,540,236 B | `b07b0a286bd47028381a49e531b116b0c297067610f3ff17041ebbc8b240d1b6` |
| **Complete standalone Android viewer** | `HighQuality_Female_NaturalSkin_V3_Offline_Chrome_3D_Viewer.html` | 56,336,917 B | `a8d81c3469f8dd03c36f49cb7a0dc31b208604dac4c0b8c377ff28743f2d802a` |
| **Build details & UV checks** | `HighQuality_Female_NaturalSkin_V3.json` | 2,114 B | `65d6987cdaa581491a05ad9d208db3b62bc6d27209ec0b4a5f470ac8063e8556` |
| **Viewer audit** | `HighQuality_Female_NaturalSkin_V3_ViewerQA.json` | 465 B | `c27265f596cb0eb6e951cdf95ad5493ec59bd9cf6e73d78e5768ec430efce4b2` |

All files are verified present and readable as release assets. Original source FBX (within `free.high-quality.3d.female.model.fully.rigged.zip`) is independently preserved in private release `Newtestfiles`, including `.blend`, `.fbx`, `.obj`, Maya and Unreal formats and texture folders.

## Actual mesh, skin and controls
- Imported original rigged female FBX, **101-bone skeleton** and **20 GLB mesh objects**, including separate body/face, hair and accessories.
- **40 genuine exposed facial expression morph sliders** in the standalone phone viewer (including standard smile, eyes, mouth shapes). Facial slider behavior verified in Chrome.
- Original clothing consists of separately identifiable **Bra** and **Underwear_Bottoms** mesh objects (2 removable parts). **Clothing on/off actually works**; hair on/off also available. Existing body anatomy untouched.
- Natural colored photographic skin **V3** for face, body, arms and legs. Original high-quality package’s diffuse slots were plain 128×128 RGB 224 gray-white placeholders, explaining the white V2 screenshot.
- **Compatible genuine natural color skin atlases from Ellah's distinct owner-uploaded asset** were transferred into the original HighQuality female mesh, not an AI-generated painted image. UV-corner match is **1.0 for all four skin body regions** and histogram match ~0.9994–1.0. Skin belongs to Ellah as donor, **not original HighQuality photographic skin**.
- Original head/body shape, topology, rig, clothing meshes, facial morphs and source animation data preserved. No geometry or skin smoothing hacks.
- One source FBX animation clip is effectively a **one-frame bind pose**. **No verified walking cycle, running cycle or facial animation timeline is included.** User-driven facial sliders work. Unreal sample animation assets may exist in the original package but are NOT yet retargeted to this character.
- Real 3D viewer includes front, side, back, face/full-body cameras, rotate, zoom, actual controls.
- Skin V3 has been loaded and tested in real headless Chrome/WebGL and produced actual front/side/face renders. **Owner explicitly approved appearance/detail in phone viewer**; no separate approval for walking animation, licensing or production deployment.

## Reproducibility and links
- Code branch: `feature/newtestfiles-character-viewers-20261110`.
- Skin transfer script: `Character-Vault/Newtestfiles-Viewers/apply_real_ellah_skin.py`.
- HTML viewer builder: `Character-Vault/Newtestfiles-Viewers/make_offline_viewer.py`.
- Original FBX Blender importer: `Character-Vault/Newtestfiles-Viewers/import_one.py`.
- Build/verification workflow: `.github/workflows/build-natural-skin-highquality-v3.yml`.
- Successful CI build, UV match, Chrome UI test and release asset readback: https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/actions/runs/42957629518 .
- Project log: https://github.com/copperisbetter-lang/Wvlrp/issues/29#issuecomment-6786823605 .

## Permanent preservation requirements
1. **Never overwrite or delete V3**, source ZIP, the donor Ellah ZIP, FBX, GLB or original viewer. Use a **new version** for changes.
2. Treat this as a **separate detailed character asset** in inventory, NOT Laura; leave Laura paused.
3. **Rights/license:** “free download” does not establish commercial game redistribution rights. Keep asset PRIVATE until original creator's terms are independently checked.
4. Do not claim her facial controls are facial animation recordings, or that walking is currently implemented.
5. No character/person name has been assigned by the owner; use technical ID until named.

**Saved asset ID:** `HQF-DETAIL-V3-20261110`.
