#!/usr/bin/env python3
"""Private, real-binary clothing compatibility audit. Never edits source models."""
import hashlib, json, math, struct, sys
from pathlib import Path

BASE_SHA="1f30b81b2e59484251ba71ecef6c0987ca4ea9172534340c6c156dddead976a4"
DONOR_SHA="7c3738d2ccd7cab26a610e53a02a3e0b727039214ecc21ffc80ad4ca5fe53505"

def load(path, expected):
    data=Path(path).read_bytes()
    digest=hashlib.sha256(data).hexdigest()
    if digest!=expected: raise RuntimeError("SHA256 mismatch for "+str(path)+": "+digest)
    if data[:4]!=b"glTF" or int.from_bytes(data[4:8],"little")!=2 or int.from_bytes(data[8:12],"little")!=len(data):
        raise RuntimeError("Invalid GLB header")
    off=12; doc=None; binary=b""
    while off<len(data):
        length,kind=struct.unpack_from("<I4s",data,off);off+=8
        chunk=data[off:off+length];off+=length
        if kind==b"JSON":doc=json.loads(chunk)
        if kind==b"BIN\x00":binary=chunk
    if doc is None or not binary: raise RuntimeError("Missing GLB chunks")
    return dict(doc=doc,binary=binary,sha256=digest,size=len(data))

def skeleton_names(a):
    d=a["doc"]; sk=d["skins"][0]
    return [d["nodes"][index].get("name","") for index in sk["joints"]]

def accessor_values(g, aidx, limit=512, truncate_to=None):
    d,b=g["doc"],g["binary"];a=d["accessors"][aidx]
    if a.get("componentType")!=5126 or a.get("type")!="VEC3":
        return []
    view=d["bufferViews"][a["bufferView"]]
    off=view.get("byteOffset",0)+a.get("byteOffset",0)
    stride=view.get("byteStride",12)
    count=min(a["count"],truncate_to) if truncate_to is not None else a["count"]
    picks=sorted(set(round(i*(count-1)/max(1,limit-1)) for i in range(min(limit,count))))
    result=[]
    for index in picks:
        pos=off+index*stride
        if pos+12>len(b): raise RuntimeError("Accessor beyond buffer")
        result.append((index,struct.unpack_from("<fff",b,pos)))
    return result

def inspect(base,donor):
    b,d=base["doc"],donor["doc"]
    nameA=skeleton_names(base);nameB=skeleton_names(donor)
    source_prim=b["meshes"][0]["primitives"][0]
    donor_prim=d["meshes"][0]["primitives"][0]
    source_count=b["accessors"][source_prim["attributes"]["POSITION"]]["count"]
    donor_count=d["accessors"][donor_prim["attributes"]["POSITION"]]["count"]
    common=min(source_count,donor_count)
    srcp=accessor_values(base,source_prim["attributes"]["POSITION"],truncate_to=common)
    donp=accessor_values(donor,donor_prim["attributes"]["POSITION"],truncate_to=common)
    match_positions = len(srcp)==len(donp) and all(a[0]==c[0] for a,c in zip(srcp,donp))
    errors=[math.dist(a[1],c[1]) for a,c in zip(srcp,donp)] if match_positions else []
    garments=[]
    for idx,p in enumerate(d["meshes"][0]["primitives"]):
        material=d.get("materials",[])[p["material"]].get("name","") if "material" in p else ""
        if "bikini" in material.lower():
            garments.append({"primitive_index":idx,"material_name":material,"vertex_count":d["accessors"][p["attributes"]["POSITION"]]["count"],"index_count":d["accessors"][p["indices"]]["count"],"morph_count":len(p.get("targets",[]))})
    source_nodes=[(i,n.get("name"),n.get("mesh"),n.get("skin")) for i,n in enumerate(b["nodes"]) if n.get("mesh") is not None]
    donor_nodes=[(i,n.get("name"),n.get("mesh"),n.get("skin")) for i,n in enumerate(d["nodes"]) if n.get("mesh") is not None]
    return {
      "scope":"Inspect genuine Gina5 and Gina6 source binaries from their existing public GitHub branches inside a private Actions worker. No mesh edits, no viewer deployment, no original changes.",
      "gina5_sha256":base["sha256"],"gina5_bytes":base["size"],
      "gina6_gold_donor_sha256":donor["sha256"],"gina6_gold_donor_bytes":donor["size"],
      "gina5_mesh_primitive_count":len(b["meshes"][0]["primitives"]),
      "gina6_mesh_primitive_count":len(d["meshes"][0]["primitives"]),
      "same_number_of_skeleton_joints":len(nameA)==len(nameB),
      "joint_count_gina5":len(nameA),"joint_count_donor":len(nameB),
      "identical_joint_names_in_index_order":nameA==nameB,
      "joint_name_mismatches":[{"at":i,"gina5":x,"donor":y} for i,(x,y) in enumerate(zip(nameA,nameB)) if x!=y][:20],
      "gina5_mesh_nodes":source_nodes,"donor_mesh_nodes":donor_nodes,
      "gina5_morph_target_count":len(source_prim.get("targets",[])),
      "donor_morph_target_count":len(donor_prim.get("targets",[])),
      "same_vertex_count_for_base_geometry":b["accessors"][source_prim["attributes"]["POSITION"]]["count"]==d["accessors"][donor_prim["attributes"]["POSITION"]]["count"],
      "same_sample_indices_for_positions":match_positions,
      "sampled_body_vertex_distance_m":{"count":len(errors),"mean":sum(errors)/len(errors) if errors else None,"max":max(errors) if errors else None},
      "genuine_gold_donor_clothing_primitives":garments,
      "donor_hair_material":next((m.get("name") for m in d.get("materials",[]) if "hair" in m.get("name","").lower()),None),
      "limits":["Matching joint order does not guarantee clothing fits morphologically different body or all 77 animations","This is source compatibility, not visual pose, clipping, skeleton weight, mobile or Blender QA","Gina 5 original does not include the gold garment; source is Gina 6, so it must be labeled donor/provisional"]
    }

def main():
    if len(sys.argv)!=4: raise RuntimeError("Usage source_gina5.glb genuine_gold_donor.glb output.json")
    base=load(sys.argv[1],BASE_SHA);donor=load(sys.argv[2],DONOR_SHA)
    report=inspect(base,donor)
    p=Path(sys.argv[3]);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(report,indent=2)+"\n")
    print("Genuine source and donor hashes verified")
    print("Skeleton compatible by name/index?",report["identical_joint_names_in_index_order"])
    print("Position differences",report["sampled_body_vertex_distance_m"])
    print("Gold bikini primitive names",report["genuine_gold_donor_clothing_primitives"])
if __name__=="__main__":main()
