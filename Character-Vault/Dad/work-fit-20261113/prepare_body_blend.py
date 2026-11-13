"""Recreate the missing work/body_original.blend from verified V7 GLB.

This stage restores a Blender scene suitable for the original saved build_fit.py.
It does not reshape, approve, or overwrite any master source file.
"""
import os
from pathlib import Path
import bpy

root = Path(os.environ.get("DAD_WORKSPACE", os.getcwd())).resolve()
source = root / "work" / "Dad_G9_Male_Stout_Age73_Body_V7.glb"
assert source.is_file(), f"Verified body source missing: {source}"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))

rigs = [o for o in bpy.data.objects if o.type == "ARMATURE"]
candidates = [o for o in bpy.data.objects if o.type == "MESH" and len(o.data.vertices) > 20000]
assert len(rigs) == 1 and len(rigs[0].data.bones) == 138, (
    "Expect one genuine 138-bone G9 rig, got", [(o.name, len(o.data.bones)) for o in rigs]
)
assert len(candidates) == 1, (
    "Original fit expects exactly one main mesh with >20k vertices",
    [(o.name, len(o.data.vertices)) for o in candidates]
)
mesh = candidates[0]
zs = [v.co.z for v in mesh.data.vertices]
assert min(zs) < 0.3 and max(zs) > 1.5, (
    "Body vertex space incompatible with original z-based fit script", min(zs), max(zs)
)
out = root / "work" / "body_original.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("RESTORED BLENDER STAGING:", out, "main mesh", mesh.name, len(mesh.data.vertices), "G9 rig", rigs[0].name)
