#!/usr/bin/env python3
"""Official Ara adult neutral body + uniformly scaled adult skeleton, no clothing."""
import hashlib
import json
import re
import struct
import subprocess
from pathlib import Path

HERE=Path(__file__).resolve().parent
SOURCE=Path("/tmp/ara3dgen")
DEST=HERE/"out"
DEST.mkdir(parents=True,exist_ok=True)
PARAM_FILE=HERE/"Ara_Adult18_3p3ft_Neutral.params.json"
NAME="Ara_Adult18_3p3ft_Neutral"
SPEC=json.loads((HERE/"MANIFEST.json").read_text())
PARAM=json.loads(PARAM_FILE.read_text())
TARGET_M=float(SPEC["owner_spec"]["height_cm"])/100
assert TARGET_M==1.00584, TARGET_M
assert PARAM["name"]==NAME
assert PARAM["age"]==0.34375 and PARAM["gender"]==0, "Must use original Ara ADULT 18 source"
assert PARAM["height"]==0, "Use min adult-native height first, then whole-body proportional fit"
assert PARAM["breastSize"]==0, "Owner requires flat bust"
assert PARAM["outfit"]=="none" and PARAM["top"]=="none" and PARAM["bottom"]=="none"
assert PARAM["underwear"] is False and PARAM["shoes"]=="none" and PARAM["jacket"]=="none"

def parse_glb(data):
    if len(data)<20 or data[:4]!=b"glTF":raise ValueError("not a GLB")
    version,total=struct.unpack_from("<II",data,4)
    assert version==2 and total==len(data)
    chunk_len,kind=struct.unpack_from("<II",data,12)
    assert kind==0x4E4F534A
    gltf=json.loads(data[20:20+chunk_len])
    return gltf,data[20+chunk_len:]

def pack_glb(document,tail):
    j=json.dumps(document,separators=(",",":"),ensure_ascii=False).encode("utf-8")
    j+=b" "*((-len(j))%4)
    total=12+8+len(j)+len(tail)
    data=struct.pack("<4sII",b"glTF",2,total)+struct.pack("<II",len(j),0x4E4F534A)+j+tail
    assert parse_glb(data)[0]["scene"]==document["scene"]
    return data

def mesh_height_m(document):
    # Root node 0 contains a native skinned mesh, with y-up POSITION min/max.
    mesh_node=next(node for node in document["nodes"] if "mesh" in node)
    mesh=document["meshes"][mesh_node["mesh"]]
    mins=[]
    maxs=[]
    for prim in mesh["primitives"]:
        if "POSITION" not in prim.get("attributes",{}):continue
        accessor=document["accessors"][prim["attributes"]["POSITION"]]
        if "min" in accessor and "max" in accessor:
            mins.append(accessor["min"][1]);maxs.append(accessor["max"][1])
    assert mins and maxs, "Cannot quantify native body's actual height"
    return max(maxs)-min(mins)

def inspect(document):
    skin=document.get("skins",[])
    animations=document.get("animations",[])
    materials=[m.get("name","") for m in document.get("materials",[])]
    assert len(skin)==1 and len(skin[0]["joints"])==69,(len(skin),skin)
    assert len(animations)==88, len(animations)
    assert "Walk" in [clip.get("name") for clip in animations]
    assert "Run" in [clip.get("name") for clip in animations]
    forbid=("brief","pant","underwear","shorts","skirt","shirt","suit","bikini","swim","dress")
    for mat in materials:
        assert not any(n in mat.lower() for n in forbid), "Unexpected clothing/underwear mesh: "+mat
    scene_roots=document["scenes"][document["scene"]]["nodes"]
    mesh_roots=[i for i in scene_roots if "mesh" in document["nodes"][i]]
    rig_roots=[i for i in scene_roots if document["nodes"][i].get("name")=="Armature"]
    assert len(mesh_roots)==len(rig_roots)==1,(scene_roots,mesh_roots,rig_roots)
    assert document["nodes"][mesh_roots[0]].get("skin")==0
    return {"skin_count":len(skin),"joint_count":len(skin[0]["joints"]),"animations":len(animations),
            "materials":materials,"scene_root_nodes":scene_roots,
            "mesh_root":mesh_roots[0],"armature_root":rig_roots[0],
            "names":[a.get("name","") for a in animations]}

cmd=["npm","run","export","--","--params",str(PARAM_FILE),"--detail","medium",
     "--formats","glb","--out",str(DEST)]
res=subprocess.run(cmd,cwd=SOURCE,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                   timeout=900,check=False)
print(res.stdout[-14000:],flush=True)
if res.returncode:raise RuntimeError(f"Official Ara export returned {res.returncode}")
raw_path=DEST/(NAME+".glb")
assert raw_path.exists(),raw_path
raw=raw_path.read_bytes()
doc,tail=parse_glb(raw)
info=inspect(doc)
native_h=mesh_height_m(doc)
assert native_h>0
# This is an original 18-year-old adult geometry. If Ara minimum is slightly
# taller than 3.3ft, scale BOTH glTF scene roots in exactly the same way.
scale=TARGET_M/native_h
assert 0.85<=scale<=1.10, (
 "Official native adult min height is too far from the requested 3.3ft; "
 "do not use a child body or apply extreme scaling; actual "+str(native_h))
for idx in info["scene_root_nodes"]:
    n=doc["nodes"][idx]
    existing=n.get("scale",[1.0,1.0,1.0])
    assert len(existing)==3
    n["scale"]=[float(x)*scale for x in existing]
after=mesh_height_m(doc)*doc["nodes"][info["mesh_root"]]["scale"][1]
assert abs(after-TARGET_M)<1e-6,(after,TARGET_M)
assert doc["nodes"][info["mesh_root"]]["scale"]==doc["nodes"][info["armature_root"]]["scale"], "Mesh/rig scale mismatch"
repacked=pack_glb(doc,tail)
final_path=DEST/(NAME+"_Height_3p3ft.glb")
final_path.write_bytes(repacked)
verified,_=parse_glb(final_path.read_bytes())
assert inspect(verified)["joint_count"]==69
assert inspect(verified)["animations"]==88
assert abs(mesh_height_m(verified)*verified["nodes"][info["mesh_root"]]["scale"][1]-TARGET_M)<1e-6
qa={
 "status":"SOURCE-NATIVE ADULT UNGARMENTED BODY EXPORTED; OWNER VISUAL/RIG APPROVAL PENDING",
 "source":"Official Ara 3D Gen same project used for Gina",
 "source_commit":SPEC["source_sha"],
 "age_years":18,"adult_age_slider":PARAM["age"],"gender_slider":0,
 "clothes":"none","underwear":False,
 "native_min_height_m":native_h,
 "target_height_m":TARGET_M,
 "target_height_ft":3.3,
 "actual_final_height_m":after,
 "uniform_scene_scale":scale,
 "scale_method":"Uniform scale on BOTH independent original glTF scene root nodes: skinned mesh and armature. Bone rest transforms/keyframes and skin weights preserved.",
 "original_height_slider":0,"flat_chest_slider":PARAM["breastSize"],
 "shape_notes":"Light natural hip roundness; small glute contour subject to owner visual review. No dedicated verified buttock morph used.",
 "files":{
   raw_path.name:{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()},
   final_path.name:{"bytes":len(repacked),"sha256":hashlib.sha256(repacked).hexdigest()}
 },
 "rig":info
}
(DEST/(NAME+"_QA.json")).write_text(json.dumps(qa,indent=2)+"\n")
print("WVLRP_ARA_18_ADULT_3_POINT_3_FT_NATIVE_GLTF_QA_PASS")
print(json.dumps({k:qa[k] for k in ["age_years","native_min_height_m","target_height_m","actual_final_height_m","uniform_scene_scale"]}))
