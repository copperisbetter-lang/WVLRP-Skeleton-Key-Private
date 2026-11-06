# New Ara 3D Gen adult character build — November 5, 2026

## Provenance and privacy

All four characters come from the **official Ara 3D Gen engine**, `https://ara3dgen.com/app/` and `https://github.com/olatunde85/3d-gen` commit `fbf8a590a3c085bdb18a5ecd27554e5d0156bd4f`. This is exactly the engine behind the project's Gina 6 assets. The headless official CLI and `npm run setup-assets` download official MakeHuman data. Do **not** add homemade outfits, third-party clothing or handmade placeholder garments. Do **not** publish undressed technical models in a public viewer.

## Four identities and delivery states

- `Ara_Female18_CropMini_PENDING`: age 18, 5′4″ intended, shoulder-length blonde bob source style `bob02`, small bust, gentle hips, lightly rounded glutes. **Blocked**: site does not currently offer an actual *mini skirt* and *navel-revealing crop shirt*. Retain model as a private, underwear-only fitting base until genuine site garments are verified. No claim that it is dressed.
- `Ara_Female18_Neutral`: exact same **seed, body settings, hair, face, age and height** as the other female; site-original **unclothed neutral adult mesh** for private technical fitting only. Anatomically neutral (upstream has no genital geometry); no public nude display.
- `Ara_Male23_KhakiTee`: age 23, average build. Original Ara `oversized_tee` with `cargo_shorts` in official khaki color/pattern. This is the single exact wardrobe combination supported by the source site; do not relabel a different shirt or shorts.
- `Ara_Male24_SwimTrunks_PENDING`: age 24, average build. **Blocked**: Ara catalog does not currently have men's swimming trunks. Keep a private technical male base with source-default briefs; do not call cargo shorts or briefs swimming trunks.

## Build and verification

The `generate_and_audit.py` script executes the actual site engine on a GitHub runner, verifies source garment IDs, calibrates both female characters to **162.56 cm** from the real generator's reported geometry height, and checks native GLB signature, one-or-more skins, at least 60 joints, at least 60 native clips, materials, SHA-256 and sizes. Output models, effective editable parameter JSON and `NATIVE_CHARACTER_QA.json` live in private `out/`. **Do not claim export success until a completed Actions run and committed GLB hashes are checked.**

## The Wild production safeguards

These are **new experimental characters**, not replacements for approved Gina, Beverly, Mason, Lily or live game worlds. Nothing gets integrated into the game before owner's visual and rig approval. The two unavailable clothing looks remain incomplete until confirmed genuine original-site assets exist.
