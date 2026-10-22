# Laura Harris — 3DDFA_V2 real-photo reconstruction checkpoint
Date: 2026-10-21 (America/New_York)
Project: WVLRP / The Wild — Laura 2 head
**DO NOT replace approved Laura 2, Sophie 1, SAV4, or any working body asset.**

## Confirmed run and results
- Successful single-face GitHub Actions reconstruction from the **owner's exact original supplied 3788.jpg** on private repository. Workflow: `.github/workflows/laura-private-3ddfa.yml`.
- Successful run: https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/actions/runs/39701337284
- Artifact: `laura-single-face-private-first-pass` (ID `12392169958`).
- Input source: `assets/private-laura/reference-3788-original.jpg.b64` (private repository ONLY), decoded to JPG at build time. SHA256 of decoded JPG: `b895116541d66b31efe409b3c64ba4738e94c7a56cda6fbbdfd3df3e0ed3d2fe` — verified exact match to user-uploaded 3788(4).jpg.
- One face detected/fitted; output GLB has **ONE mesh, ONE connected surface**, 38,365 vertices, 76,073 triangles; exported GLB ~1.53MB with image-derived vertex colors. OBJ and JSON QA report included in artifact.
- Successful Build 10 on public Emma sample previously had **THREE detected faces**; the fix `world-creator/scripts/patch_3ddfa_single_face.py` in public Wvlrp repo selects one bounding box BEFORE reconstruction and validates exactly one result. Do not regress.
- Trimesh `ColorVisuals` method `.to_color()` does not exist in this version; use `np.asarray(mesh.visual.vertex_colors)`.
- Original photograph 3788 must remain private, never commit it to public WVLRP repo.

## Visual findings / important honesty
- This **is not a full closed head yet**. It is a 3DDFA open frontal face mesh (not watertight), no skull back, ears/hair mesh, neck fit, facial rig, or body attachment.
- Front preview resembles original Laura reference well enough to proceed to inspection, but fine nose and lip/mouth edge artifacts remain; do not declare final likeness or 90% match.
- Use 3786/3787/3789 previously provided references to inspect profile and other angles; do not generate a second or third independent head from them.
- Existing Laura 2 body and animation systems remain unchanged.
- Phone viewer from this session is a self-contained HTML containing the privately obtained GLB and original reference, stored in ChatGPT user artifact `Laura_3D_Interactive_Viewer.html`; NOT publicly hosted. No live phone verification yet.

## 2026-10-21 later update — PERMANENT PRIVATE ASSET CONFIRMED
- Follow-up successful run https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/actions/runs/39701964483 persisted the real owner-photo reconstruction in GitHub.
- **Permanent private GLB:** `assets/private-laura/builds/laura-original-3788-first-pass.glb` (1,527,736 bytes; Git blob `2a6335d42ab323821a1715351ba5e4a1d109be8d`).
- **Permanent QA manifest:** `assets/private-laura/builds/laura-original-3788-qa.json`. GitHub file and QA checked via Contents API after runner push.
- This is a single connected open FRONT face mesh, NOT an anatomically complete head. Existing approved Laura 2 body is untouched.
- The phone HTML viewer was generated as a private conversation artifact `Laura_3D_Interactive_Viewer.html`; preview render images `Laura_Original_3D_Front_Preview.png` and `Laura_Original_3D_Profile_Preview.png`; viewer HTML has passed JavaScript syntax validation but not a live Android device test.
- More work needed: close head geometry, ear/back/scalp, preserve likeness, repair mouth/nose artifacts, attach to matching Laura 2 rig after visual approval.

## Next instructions
1. Preserve one-face 3788 GLB asset in private repo (or regenerate from known-good private workflow) and retain QA manifest.
2. Open the front/side views with owner on phone for visual approval of geometry and face alignment.
3. Correct nose and mouth artifacts without duplicating meshes. Inspect geometry for holes, avoid claiming a complete closed head until skull back, ears, and neck have been modeled and validated.
4. Use additional reference angles for alignment/ratios, **not** as separate independent heads; then attach/transfer to Laura 2 clone rig after full head validation.
5. Do not use MakeHuman as the claimed reconstruction engine; the tested reconstruction engine is 3DDFA_V2.
