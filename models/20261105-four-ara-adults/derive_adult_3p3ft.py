#!/usr/bin/env python3
"""Create an adult technical 3.3-foot Ara derivation without replacing source.
Original asset remains exactly unchanged, including 69-joint skin and 88 clips.
The parent transform scales the full adult rig and body uniformly. No clothing.
"""
from pathlib import Path
import hashlib
import json
import struct

ROOT = Path(__file__).resolve().parent
src = ROOT / "out/Ara_Female18_Neutral.glb"
dest = ROOT / "out/Ara_Female18_Neutral_3p3ft_UNCLOTHED_DERIVED.glb"
report = ROOT / "out/Ara_Female18_Neutral_3p3ft_DERIVED_QA.json"
target_height = 3.3 * .3048
old_digest = "f5594a65c8cffceffd0e9c0d29b6768023e484a39a83cbc9c1ab76d093a88fa3"

data = src.read_bytes()
assert hashlib.sha256(data).hexdigest() == old_digest, "Base source changed. Do not use an unapproved replacement"
magic, version, total = struct.unpack_from("<4sII", data, 0)
assert magic == b"glTF" and version == 2 and total == len(data)
length, chunk_type = struct.unpack_from("<II", data, 12)
assert chunk_type == 0x4E4F534A
g = json.loads(data[20:20+length])
assert len(g["skins"]) == 1 and len(g["skins"][0]["joints"]) == 69
assert len(g["animations"]) == 88
assert all("brief" not in mat.get("name", "").lower() and "shirt" not in mat.get("name", "").lower()
           and "short" not in mat.get("name", "").lower() for mat in g["materials"]), "This must be the no-clothes version"
assert len(g["scenes"]) == 1 and len(g["scenes"][0]["nodes"]) == 2
pos = g["meshes"][0]["primitives"][0]["attributes"]["POSITION"]
accessor = g["accessors"][pos]
original_height = accessor["max"][1] - accessor["min"][1]
assert 1.60 < original_height < 1.65, "Original female height unexpectedly changed"
ratio = target_height / original_height

original_roots = list(g["scenes"][0]["nodes"])
new_root = len(g["nodes"])
g["nodes"].append({
    "name":"WVLRP_Adult_18_3point3ft_Unclothed_Root",
    "children":original_roots,
    "scale":[ratio,ratio,ratio]
})
g["scenes"][0]["nodes"] = [new_root]
g.setdefault("extras", {})["WVLRP_derivation"]={
    "source_model":src.name,
    "source_sha256":old_digest,
    "adult_age_years":18,
    "height_ft_decimal":3.3,
    "height_m":target_height,
    "native_source_height_m":original_height,
    "uniform_scene_scale":ratio,
    "asset_source":"Ara 3D Gen original native character (same engine as Gina)",
    "pose_rig":"unchanged 69 original joints",
    "clips":"all 88 original animation clips unmodified",
    "clothing":"none; genuine site-native garments to be fitted later",
    "status":"private technical candidate, not production approved"
}
new_json = json.dumps(g, ensure_ascii=False, separators=(",",":")).encode("utf-8")
new_json += b" " * (-len(new_json) % 4)
rest = data[20+length:]
payload = (struct.pack("<4sII",b"glTF",2,20+len(new_json)+len(rest))+
           struct.pack("<II",len(new_json),0x4E4F534A)+new_json+rest)
dest.write_bytes(payload)

# Independently reopen final file and validate root/geometry versus source.
actual = dest.read_bytes()
assert struct.unpack_from("<I",actual,8)[0] == len(actual)
json_len,typ = struct.unpack_from("<II",actual,12)
assert typ == 0x4E4F534A
check = json.loads(actual[20:20+json_len])
assert check["scenes"][0]["nodes"] == [len(check["nodes"])-1]
assert check["nodes"][-1]["children"] == original_roots
assert len(check["animations"]) == 88 and len(check["skins"][0]["joints"]) == 69
assert abs((original_height*ratio)-target_height) < 1e-9
report_data = {
    "source_path":str(src.relative_to(ROOT)),
    "source_sha256":old_digest,
    "derived_path":str(dest.relative_to(ROOT)),
    "derived_sha256":hashlib.sha256(actual).hexdigest(),
    "original_height_m":original_height,
    "new_height_m":target_height,
    "new_height_ft":3.3,
    "uniform_scene_scale":ratio,
    "mesh_bytes":len(actual),
    "age_years":18,
    "joint_count":69,
    "animation_count":88,
    "original_animation_list_preserved":[a["name"] for a in check["animations"]],
    "original_material_names_preserved":[m["name"] for m in check["materials"]],
    "clothes":"none",
    "no_public_nude_viewer":True,
    "visual_approval":"pending"
}
report.write_text(json.dumps(report_data,indent=2)+"\n")
print("WVLRP_ADULT_3p3FT_PRIVATE_GLB_PASS",json.dumps({
 "height_cm":100*target_height,"scale":ratio,"joints":69,"clips":88,
 "sha256":report_data["derived_sha256"],"bytes":len(actual)}),flush=True)
