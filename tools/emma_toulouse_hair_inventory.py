#!/usr/bin/env python3
"""Inventory original DAZ Toulouse Hair in owner's genuine Genesis 8 Starter
Essentials zip. Read-only: do NOT use placeholder/fabricated hair geometry."""
import zipfile,json,gzip,pathlib,hashlib
Z=pathlib.Path("/tmp/gen8/IM00042071-01_Genesis8FemaleStarterEssentials.zip")
root=pathlib.Path("Character-Vault/Emma-Gen8/Toulouse-Audit");root.mkdir(parents=True,exist_ok=True)
zf=zipfile.ZipFile(Z)
hair=[n for n in zf.namelist() if "toulouse" in n.lower()]
hair_tex=[n for n in zf.namelist() if ("hair" in n.lower() or "toulouse" in n.lower()) and n.lower().endswith((".png",".jpg",".jpeg",".tif"))]
mesh_path="Content/data/DAZ 3D/Genesis 8 Female Starter Essentials/Toulouse Hair/ToulouseHR.dsf"
raw=zf.read(mesh_path)
data=json.loads(gzip.decompress(raw) if raw[:2]==b"\x1f\x8b" else raw)
geo=data["geometry_library"][0]
pts=geo["vertices"]["values"];faces=geo["polylist"]["values"]
mins=[round(min(p[j] for p in pts),4) for j in range(3)]
maxs=[round(max(p[j] for p in pts),4) for j in range(3)]
mats=geo.get("polygon_material_groups",{})
groups=geo.get("polygon_groups",{})
skinmods=[x for x in data.get("modifier_library",[]) if x.get("skin")]
skins=skinmods[0]["skin"] if skinmods else {}
report={
 "source_zip_sha256":"894a39be272f7274d6095a22f08a72cdd838198f5c79053c22e58313e4c9d408",
 "hair_source_path":mesh_path,
 "hair_source_sha256":hashlib.sha256(raw).hexdigest(),
 "asset_info":data.get("asset_info"),"hair_related_files":hair,
 "texture_related_files":hair_tex,
 "geometry":{"vertex_count":len(pts),"poly_count":len(faces),"min_xyz_raw_cm":mins,"max_xyz_raw_cm":maxs,
   "poly_example":faces[:3],"material_groups":mats.get("values",mats),
   "polygon_groups":groups.get("values",groups),
   "default_uv_set":geo.get("default_uv_set")},
 "modifiers":[{"id":x.get("id"),"keys":list(x),"has_skin":bool(x.get("skin"))} for x in data.get("modifier_library",[])[:15]],
 "skin":{"keys":list(skins),"joints":len(skins.get("joints",[])),"samples":[{
   "id":j.get("id"),"node":j.get("node"),
   "weights_count":len(j.get("node_weights",{}).get("values",[]))
 } for j in skins.get("joints",[])[:30]]},
 "uv_files":[n for n in hair if "uv" in n.lower() and n.lower().endswith(".dsf")],
 "hair_duf":[n for n in hair if n.lower().endswith(".duf")],
 "hair_images":[n for n in hair if n.lower().endswith((".png",".jpg"))]
}
(root/"SOURCE_ASSET_INVENTORY.json").write_text(json.dumps(report,indent=2,ensure_ascii=False))
print("TOULOUSE REAL HAIR FOUND",json.dumps({k:report[k] for k in ("geometry","skin","texture_related_files","uv_files")})[:16000])
