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

## Next instructions
1. Preserve one-face 3788 GLB asset in private repo (or regenerate from known-good private workflow) and retain QA manifest.
2. Open the front/side views with owner on phone for visual approval of geometry and face alignment.
3. Correct nose and mouth artifacts without duplicating meshes. Inspect geometry for holes, avoid claiming a complete closed head until skull back, ears, and neck have been modeled and validated.
4. Use additional reference angles for alignment/ratios, **not** as separate independent heads; then attach/transfer to Laura 2 clone rig after full head validation.
5. Do not use MakeHuman as the claimed reconstruction engine; the tested reconstruction engine is 3DDFA_V2.
