#!/usr/bin/env python3
"""Make a separate NONDESTRUCTIVE fitted-garment working GLB, preserve base model.
This is private test repair, not proof of visually acceptable fit.
"""
import hashlib
import json
import math
import struct
import sys
from pathlib import Path
import numpy as np
import trimesh
from inspect_bikini_compatibility import load
from build_private_clothing_candidate import unpack_accessor

def get_ids(g,index):
    return unpack_accessor(g,index).reshape(-1).astype(np.int64)

def clearance(body,points):
    closest,distance,faceidx=trimesh.proximity.closest_point(body,points)
    normal=body.face_normals[faceidx]
    signed=np.einsum("ij,ij->i",points-closest,normal)
    return signed,normal

def summary(v):
    return {"count":len(v),"median_m":float(np.median(v)),"min_m":float(np.min(v)),
       "p05_m":float(np.quantile(v,.05)),"mean_m":float(np.mean(v)),
       "below_minus_1mm":int(np.sum(v<-.001)),"below_minus_3mm":int(np.sum(v<-.003))}

def run(model,manifest):
    if manifest["output_sha256"]!=hashlib.sha256(model.read_bytes()).hexdigest():
        raise RuntimeError("Baseline model hash changed; refusing repair")
    source=load(model,manifest["output_sha256"])
    d=source["doc"];prims=d["meshes"][0]["primitives"]
    if len(prims)!=14 or len(d["skins"][0]["joints"])!=69 or len(d["animations"])!=77:
        raise RuntimeError("Original structural baseline mismatch")
    hostprim=prims[0];garmentprim=prims[8]
    for p in prims[8:]:
        if p["attributes"]["POSITION"]!=garmentprim["attributes"]["POSITION"]:
            raise RuntimeError("Garment surface not shared; cannot safely correct")
    body_positions=unpack_accessor(source,hostprim["attributes"]["POSITION"]).astype(np.float64)
    faceids=get_ids(source,hostprim["indices"]).reshape(-1,3)
    body=trimesh.Trimesh(vertices=body_positions,faces=faceids,process=False)
    garment_positions=unpack_accessor(source,garmentprim["attributes"]["POSITION"]).astype(np.float64)
    facepairs=np.concatenate([get_ids(source,p["indices"]).reshape(-1,3) for p in prims[8:]])
    n=len(garment_positions)
    if n!=manifest["garment_vertices_compacted"]:raise RuntimeError("Garment vertex count mismatch")
    before,normal=clearance(body,garment_positions)
    goal=.0035
    correction=normal*np.clip(goal-before,0,.021)[:,None]
    # Two modest adjacency smooth passes to avoid sharp displacement spikes.
    edges=np.concatenate([facepairs[:,[0,1]],facepairs[:,[1,2]],facepairs[:,[2,0]]])
    for _ in range(2):
        accum=np.zeros_like(correction)
        counts=np.zeros(n,dtype=float)
        np.add.at(accum,edges[:,0],correction[edges[:,1]])
        np.add.at(accum,edges[:,1],correction[edges[:,0]])
        np.add.at(counts,edges[:,0],1.0);np.add.at(counts,edges[:,1],1.0)
        avg=accum/np.maximum(1,counts)[:,None]
        correction=.78*correction+.22*avg
    interim=garment_positions+correction
    signed2,normal2=clearance(body,interim)
    # Enforce a small positive clearance in rest pose, without exceeding safety cap.
    extra=np.clip(goal-signed2,0,.021)[:,None]*normal2
    correction+=extra
    magnitude=np.linalg.norm(correction,axis=1)
    limit=.026
    over=magnitude>limit
    if np.any(over):correction[over]*=(limit/magnitude[over])[:,None]
    repaired=garment_positions+correction
    after,_=clearance(body,repaired)
    pre=summary(before);post=summary(after)
    if post["below_minus_1mm"]>=pre["below_minus_1mm"]:
        raise RuntimeError("Corrective model FAILED improvement gate; no candidate exported")
    b=bytearray(source["binary"])
    ai=garmentprim["attributes"]["POSITION"]
    accessor=d["accessors"][ai];view=d["bufferViews"][accessor["bufferView"]]
    if accessor["componentType"]!=5126 or accessor["type"]!="VEC3":
        raise RuntimeError("Expected float32 VEC3 positions")
    start=view.get("byteOffset",0)+accessor.get("byteOffset",0)
    stride=view.get("byteStride",12)
    for i,v in enumerate(repaired):
        struct.pack_into("<fff",b,start+i*stride,*map(float,v))
    accessor["min"]=[float(x) for x in repaired.min(axis=0)]
    accessor["max"]=[float(x) for x in repaired.max(axis=0)]
    d.setdefault("extras",{})["gina5GarmentCorrectionV3"]={
        "source_candidate_sha256":manifest["output_sha256"],
        "corrected_garment_vertices":int(np.sum(magnitude>1e-8)),
        "max_vertex_displacement_m":float(np.max(magnitude)),
        "status":"PROVISIONAL fit improvement, Blender tests still required"}
    rawjson=json.dumps(d,separators=(",",":"),ensure_ascii=False).encode()
    while len(rawjson)%4:rawjson+=b" "
    while len(b)%4:b.append(0)
    total=12+8+len(rawjson)+8+len(b)
    glb=(struct.pack("<4sII",b"glTF",2,total)+
         struct.pack("<I4s",len(rawjson),b"JSON")+rawjson+
         struct.pack("<I4s",len(b),b"BIN\x00")+bytes(b))
    qa={
      "status":"v3 garment working candidate; MUST be Blender-pose-verified before selection",
      "input_sha256":manifest["output_sha256"],"output_sha256":hashlib.sha256(glb).hexdigest(),
      "output_bytes":len(glb),"source_gina5_bytes_untouched":True,
      "original_animations":len(d["animations"]),"original_skin_joint_count":len(d["skins"][0]["joints"]),
      "material_variants":d["extensions"]["KHR_materials_variants"]["variants"],
      "corrected_vertices":int(np.sum(magnitude>1e-8)),
      "maximum_correction_m":float(np.max(magnitude)),
      "before_nearest_surface_signed_clearance":pre,
      "after_nearest_surface_signed_clearance":post,
      "limitations":["This repairs nearest-triangle rest pose proximity only",
                     "Motion deformation, silhouette, strap fit and visual aesthetics unverified",
                     "No private anatomical source was incorporated or modified",
                     "If Blender QA worsens, reject v3 and retain verified v2 baseline"]
    }
    return glb,qa

if __name__=="__main__":
    if len(sys.argv)!=5:raise SystemExit("Usage original_candidate.glb candidate_qa.json output_v3.glb output_v3_qa.json")
    model=Path(sys.argv[1]);manifest=json.loads(Path(sys.argv[2]).read_text())
    glb,qa=run(model,manifest)
    out=Path(sys.argv[3]);out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(glb)
    reopened=load(out,qa["output_sha256"])
    if len(reopened["doc"]["meshes"][0]["primitives"])!=14:raise RuntimeError("v3 structural re-open mismatch")
    target=Path(sys.argv[4]);target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(qa,indent=2)+"\n")
    print("V3 candidate saved with SHA:",qa["output_sha256"])
    print("Nearest surface correction before:",qa["before_nearest_surface_signed_clearance"])
    print("Nearest surface correction after:",qa["after_nearest_surface_signed_clearance"])
