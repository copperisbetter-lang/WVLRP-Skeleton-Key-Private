# Adult female 3.3 ft — source-only clothing fitting policy

**Owner target**: One adult (18 years), 3.3 decimal feet (100.584 cm), **no clothes in the current private working character**. Do not confuse the original 162-cm archived build with the new derived candidate.

## Which character
- Original clean Ara source: `out/Ara_Female18_Neutral.glb`, SHA-256 `f5594a65c8cffceffd0e9c0d29b6768023e484a39a83cbc9c1ab76d093a88fa3`; **never overwrite**.
- Current short adult candidate: `out/Ara_Female18_Neutral_3p3ft_UNCLOTHED_DERIVED.glb`. The exact ratio `0.6189180748044902` is a single parent-node transform applied to the full **original adult** mesh and 69-joint rig, retaining all 88 animation clips. This is not a child mesh or child rig. Saved height target: 3.3 ft / 1.00584 m. Check `out/Ara_Female18_Neutral_3p3ft_DERIVED_QA.json` for final hash and audit.
- Status: **technical candidate only**; full pose/skin visual QA still pending. Nothing enters public game or nude viewer.

## Clothing rules (from owner and Issue #29)
1. Keep this current working clone **completely unclothed**. Clothing is a separate later task.
2. Acquire authentic fitted clothing from the **same Ara 3D Gen original website/engine**, not homemade, template, synthesized proxy, or a different marketplace.
3. Fit garments **specifically to this short adult body's original shape**, using identical base body/seed and parent scale; if the original source garment hides/removes any underlying body geometry or creates pelvis gaps, reject that garment and restore the untouched candidate. Do not "fix" a hole by drawing generic replacement clothing.
4. Since the current site wardrobe has no verified mini skirt + navel-revealing cropped top, **do not label them completed**. Keep the outfit request in `CHARACTER_MANIFEST.json` as a wardrobe blocker.
5. Preserve any genuine outfit candidates, their source IDs, original files, fitting transformations, material/skin tests and independent pose tests in new private versions. Never alter or delete the clean baseline.
6. Do not publish or display a nude version in an unrestricted/public character creator. Preview as covered diagnostic or inspect privately with authorized tools; new public game requires an appropriate fitted outfit.

## Height method
The Ara source body POSITION accessor reported original Y bounds spanning 1.6251585483551025m. The derived GLB uses a uniform scene parent scale of `1.00584 / 1.6251585483551025`. Both mesh and armature are children of the same scale node, preserving animation and skin bindings. Blender 5.2.3 was used to load the generated GLB, confirm 88 actions and an armature. Full visual proportions and deformations still need owner's approval.
