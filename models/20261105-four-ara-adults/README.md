# New Ara 3D Gen adult character build — November 5, 2026

## Provenance and privacy

All four characters come from the **official Ara 3D Gen engine**, `https://ara3dgen.com/app/` and `https://github.com/olatunde85/3d-gen` commit `fbf8a590a3c085bdb18a5ecd27554e5d0156bd4f`. This is exactly the engine behind the project's Gina 6 assets. The headless official CLI and `npm run setup-assets` download official MakeHuman data. Do **not** add homemade outfits, third-party clothing or handmade placeholder garments. Do **not** publish undressed technical models in a public viewer.

## Four identities and delivery states

- `Ara_Female18_CropMini_PENDING`: age 18, 5′4″ requested, matching female body, hair bob02. **OWNER-REJECTED (2026-11-05): broken pelvis/briefs mesh**, in addition to unavailable native *mini skirt* and *navel-revealing crop shirt*. Archived private experimental GLB only; not eligible for gameplay.
- `Ara_Female18_Neutral`: exact same **seed, body settings, hair, face, age and height** as the other female; site-original **unclothed neutral adult mesh**. **OWNER-RETAINED AS ONLY POTENTIAL CANDIDATE (2026-11-05)** after review; still requires mesh/pose animation visual approval. Original bob02 hair appears too short for shoulder-length target. Keep for private technical fitting only, not public nude display.
- `Ara_Male23_KhakiTee`: age 23, average build. Genuine Ara `oversized_tee` with `cargo_shorts` in khaki. **OWNER-REJECTED (2026-11-05): shorts render oversized, unacceptable visual fit.** Source-native labels/materials verified; visual fit failed. Keep archive only.
- `Ara_Male24_SwimTrunks_PENDING`: age 24, average build. **OWNER-REJECTED (2026-11-05): broken pelvis mesh**, and Ara catalog does not have men's swimming trunks. Keep a private technical male base with source-default briefs as archived failure only.

## Build and verification

The `generate_and_audit.py` script executes the actual site engine on a GitHub runner, verifies source garment IDs, calibrates both female characters to **162.56 cm** from the real generator's reported geometry height, and checks native GLB signature, one-or-more skins, at least 60 joints, at least 60 native clips, materials, SHA-256 and sizes. Output models, effective editable parameter JSON and `NATIVE_CHARACTER_QA.json` live in private `out/`. **Do not claim export success until a completed Actions run and committed GLB hashes are checked.**

## The Wild production safeguards

These are **new experimental characters**, not replacements for approved Gina, Beverly, Mason, Lily or live game worlds. Nothing gets integrated into the game before owner's visual and rig approval. The two unavailable clothing looks remain incomplete until confirmed genuine original-site assets exist.

## Owner visual QA gate — November 5

The private exports **all passed machine-readable checks** (GLB structure, 69 joints, 88 source animation clips), but **three failed visual QA**. Treat earlier `completed_wardrobe: true` in the machine audit as *native garment source verification only*, not acceptance of garment shape or mesh continuity. The clothing-free female is the sole conditional candidate, **not owner-approved production ready**.

Keep all four original GLBs, parameter records, SHA-256 audit and hair trials; do not overwrite. Any revisions must be new variants. Rejected models must never be installed into Stacey Lake or released publicly. Clothing must come from actual Ara site/source catalog; no handmade or third-party garments. See `OWNER_VISUAL_QA_20261105.json` for the review decision and downstream gates.
