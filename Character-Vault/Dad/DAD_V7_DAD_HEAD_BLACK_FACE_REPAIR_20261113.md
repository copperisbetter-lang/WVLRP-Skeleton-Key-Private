# Dad V7 combined head: black-face fix and mobile viewer correction (2026-11-13)

## Repro that owner sent
Owner opened `DAD_V7_WITH_REAL_DAD_HEAD_VIEWER.html` on Samsung Android and shared three screenshots at 10:25. Face/hair rendered completely black; 3D seams at lower neck/shoulders were jagged, orbit side view zoomed into black hair/neck. A front shot had a small nearly black face on an otherwise correctly colored body. **Owner never approved the prior merger.** This failed the actual phone visual check.

## Source status
- Actual uploaded user file `Dad_G9_Male_Stout_Age73_Body_V7_ChromeViewer.html` contains embedded real V7 G9 GLB.
- The approved original Dad head `0fb9d652-fffc-49c9-9bd1-fec04ad856f8.glb` still has its original SHA `9b65dc8954a4b9ea62f1fa4f81959749c4382ac65a80fae805511b088ece5bb3`. Do not modify/delete original.
- Previous fit-composite GLB `DAD_V7_WITH_REAL_DAD_HEAD_TEST.glb` has separate 138-joint body and 23-joint Dad head armatures, source head true color texture and scan normals.
- Previous combined GLB's Dad head material `tripo_material_*` used **metallicFactor=1.0**, a Tripo orange ORM metallic-roughness image and head normal map, causing black-looking skin with current renderer. Structural tests alone missed this.

## Actual correction delivered in chat
- Script `repair_dad_v7_material_neck.py`: head face changed to dielectric, metallic=0, roughness=.86; lower ~5cm of head scan Z-depth smoothly tapered to match Genesis 9 neck ring. The original face higher than 1.596m remains geometrically unchanged; UVs and 23-joint weights preserved. Original G9 body, head source, rig topology preserved. Viewer min orbit distance .9m and face preset distance increased to avoid extreme clipping.
- Script `finalize_dad_v7_color_qa.py`: preserved Tripo approved head diffuse skin atlas as baseColor AND moderate emissive color texture (~.55) and disabled the problematic normal-texture *binding* for this test. Original image data remains embedded and the approved source GLB untouched.
- Final generated **conversation artifacts**:
  - `/mnt/data/DAD_V7_APPROVED_HEAD_COLOR_FIXED_FIT.glb` — **16,504,600 bytes**, SHA256 `da1cc1b0c4ff7aa7aa67453b44de821a1521d7ca90077981a7051f0e7b5d142a`.
  - `/mnt/data/DAD_V7_APPROVED_HEAD_COLOR_FIXED_VIEWER.html` — **22,655,313 bytes**, SHA256 `a48ad824a81243ae5ed56c2796034cbd9f8ef49c551afd9e2147e5e6fa640afd`. One self-contained HTML, no second file chooser; camera closeup less aggressive.
  - `/mnt/data/DAD_V7_COLOR_NECK_FIX_VTK_FRONT.png` and `DAD_V7_COLOR_NECK_FIX_VTK_SIDE.png` — actual software-rendered QA screenshots of the corrected GLB. Front shows **actual photo-colored Dad face** instead of black; side shows recognizable face, black shadow on body's far side due to lighting, and still-visible neck seam.
- QA: GLB file parses and retains separate skins (138 body joints / 23 Dad head joints), approved face original color texture source; geometry true in VTK front+side software renders. Local headless Chromium GL run couldn't create a WebGL context (environment restriction), so **new viewer is NOT yet Samsung-tested**. Don't claim mobile visual success until owner screenshot.
- **Important unfinished work**: head is placed atop V7 body with low neck overlap trimmed but **neck isn't welded** and head weights haven't been transferred to shared 138-joint G9 rig. V7 body silhouette still owner-unapproved. Facial texture color is materially fixed and visible in VTK, but final visual quality requires owner review.

## Next session
Get owner screenshot of **corrected viewer**, then correct actual seam with a proper seam bridge or neck remesh, preserve color, and eventually transfer head/neck weights into G9. Keep every original source and backup intact. Do not promise final character is finished. Files above are conversation artifacts, NOT independently backed up to GitHub binary storage; source instructions in GitHub help regeneration but originals must remain accessible.
