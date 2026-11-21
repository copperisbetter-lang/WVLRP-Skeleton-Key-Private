#!/usr/bin/env python3
"""Private Gina5 genuine-source working-copy garment transplant, GLB 2.0.
Does not edit either source; all modified binary is stored only in private experiment.
The fitted clothing is PROVISIONAL until actual animation/visual/phone QA.
"""
import copy
import hashlib
import io
import json
import math
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from inspect_bikini_compatibility import load, BASE_SHA, DONOR_SHA, skeleton_names

COLOR_VARIANTS=[
    ("Original gold", None),
    ("American flag", "flag"),
    ("Solid white",(1.,1.,1.,1.)),
    ("Solid red",(.92,.035,.05,1.)),
    ("Solid blue",(.035,.14,.88,1.)),
    ("Solid pink",(1.,.29,.57,1.))
]
DTYPES={5120:"i1",5121:"u1",5122:"<i2",5123:"<u2",5125:"<u4",5126:"<f4"}
WIDTHS={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}

def unpack_accessor(g, idx):
    """Decode ordinary and glTF 2.0 sparse accessors without changing original bytes."""
    d=g["doc"];binary=g["binary"];a=d["accessors"][idx]
    dtype=np.dtype(DTYPES[a["componentType"]]);width=WIDTHS[a["type"]]
    def from_view(view_idx,offset,count,dt,nwidth):
        bv=d["bufferViews"][view_idx]
        start=bv.get("byteOffset",0)+offset
        stride=bv.get("byteStride",dt.itemsize*nwidth)
        return np.ndarray((count,nwidth),dtype=dt,buffer=binary,offset=start,
                          strides=(stride,dt.itemsize)).copy()
    if "bufferView" in a:
        out=from_view(a["bufferView"],a.get("byteOffset",0),a["count"],dtype,width)
    else:
        out=np.zeros((a["count"],width),dtype=dtype)
    if "sparse" in a:
        s=a["sparse"];idat=s["indices"];vdat=s["values"]
        index_dtype=np.dtype(DTYPES[idat["componentType"]])
        ids=from_view(idat["bufferView"],idat.get("byteOffset",0),s["count"],index_dtype,1).reshape(-1)
        vals=from_view(vdat["bufferView"],vdat.get("byteOffset",0),s["count"],dtype,width)
        if ids.size and (ids.max()>=a["count"] or ids.min()<0):raise RuntimeError("Invalid sparse morph accessor indices")
        out[ids.astype(np.int64)]=vals
    return out

def make_flag_png():
    img=Image.new("RGB",(512,512),"white");d=ImageDraw.Draw(img)
    for i in range(13):
        color=(187,20,43) if i%2==0 else (255,255,255)
        y0=int(round(i*512/13));y1=int(round((i+1)*512/13))
        d.rectangle((0,y0,512,y1),fill=color)
    d.rectangle((0,0,245,int(7*512/13)),fill=(10,49,97))
    def star(cx,cy,r):
        pts=[]
        for q in range(10):
            angle=-math.pi/2+q*math.pi/5
            length=r if q%2==0 else r*.4
            pts.append((cx+length*math.cos(angle),cy+length*math.sin(angle)))
        d.polygon(pts,fill=(255,255,255))
    for row in range(9):
        count=6 if row%2==0 else 5
        for col in range(count):
            cx=22+col*40+(0 if count==6 else 20)
            cy=18+row*25
            star(cx,cy,7)
    out=io.BytesIO();img.save(out,format="PNG");return out.getvalue()

def merge(base,donor,scale):
    b=copy.deepcopy(base["doc"]);d=donor["doc"]
    if skeleton_names(base)!=skeleton_names(donor): raise RuntimeError("Joint names/order differ")
    if len(b.get("skins",[]))!=1 or len(b.get("animations",[]))!=77:raise RuntimeError("Unexpected original skeleton or animations")
    original_primitive_count=len(b["meshes"][0]["primitives"])
    mesh=b["meshes"][0];donor_mesh=d["meshes"][0]
    if original_primitive_count!=8:raise RuntimeError("Unexpected original primitive count")
    donor_materials=d.get("materials",[])
    selected=[(i,p) for i,p in enumerate(donor_mesh["primitives"])
              if "bikini" in donor_materials[p["material"]].get("name","").lower()]
    if len(selected)!=6:raise RuntimeError("Expected six authentic donor garment pieces, got "+str(len(selected)))
    n_morphs=len(mesh["primitives"][0].get("targets",[]))
    if n_morphs!=34:raise RuntimeError("Unexpected original morph count")
    for _,p in selected:
        if len(p.get("targets",[]))!=n_morphs:
            raise RuntimeError("Garment morph targets are inconsistent")
    bnames=mesh.get("extras",{}).get("targetNames")
    dnames=donor_mesh.get("extras",{}).get("targetNames")
    if bnames and dnames and bnames!=dnames:
        raise RuntimeError("Morph ordering mismatched; safe transplant prevented")
    original_binary=bytearray(base["binary"])
    while len(original_binary)%4: original_binary.append(0)

    def append_bytes(data, target=None):
        while len(original_binary)%4:original_binary.append(0)
        start=len(original_binary);original_binary.extend(data)
        entry={"buffer":0,"byteOffset":start,"byteLength":len(data)}
        if target is not None:entry["target"]=target
        b.setdefault("bufferViews",[]).append(entry)
        return len(b["bufferViews"])-1

    def append_array(rows, proto, scale_positions=False, target=34962):
        arr=np.ascontiguousarray(rows)
        if scale_positions:
            if proto["componentType"]!=5126 or proto["type"]!="VEC3": raise RuntimeError("Expected float VEC3 for scaling")
            arr=np.ascontiguousarray(arr.astype(np.float32)*scale)
        bv=append_bytes(arr.tobytes(order="C"),target)
        a={"bufferView":bv,"componentType":proto["componentType"],
           "count":int(len(arr)),"type":proto["type"]}
        if proto.get("normalized"):a["normalized"]=True
        if "min" in proto or "max" in proto or scale_positions:
            a["min"]=[float(x) for x in arr.min(axis=0)]
            a["max"]=[float(x) for x in arr.max(axis=0)]
        b.setdefault("accessors",[]).append(a)
        return len(b["accessors"])-1

    all_indices=[unpack_accessor(donor,p["indices"]).reshape(-1).astype(np.int64) for _,p in selected]
    used=np.unique(np.concatenate(all_indices))
    donor_vcount=d["accessors"][selected[0][1]["attributes"]["POSITION"]]["count"]
    if int(used.max())>=donor_vcount:raise RuntimeError("Donor clothing index outside POSITION bounds")
    remap=np.full(donor_vcount,-1,dtype=np.int64);remap[used]=np.arange(len(used))
    if len(used)>65535:raise RuntimeError("Unexpectedly large garment; use uint32 indices")
    first=selected[0][1]
    for _,p in selected[1:]:
        if p["attributes"]!=first["attributes"] or p["targets"]!=first["targets"]:
            raise RuntimeError("Garment primitives have nonshared attributes; abort instead of mixing")
    garment_attributes={}
    for name,idx in first["attributes"].items():
        a=d["accessors"][idx];raw=unpack_accessor(donor,idx)[used]
        garment_attributes[name]=append_array(raw,a,scale_positions=(name=="POSITION"))
    garment_targets=[]
    for target in first["targets"]:
        t={}
        for name,idx in target.items():
            a=d["accessors"][idx]
            t[name]=append_array(unpack_accessor(donor,idx)[used],a,scale_positions=(name=="POSITION"))
        garment_targets.append(t)

    image_map={};sampler_map={};texture_map={}
    def copy_image(i):
        if i in image_map:return image_map[i]
        im=copy.deepcopy(d["images"][i])
        if "bufferView" in im:
            view=d["bufferViews"][im["bufferView"]]
            start=view.get("byteOffset",0)
            im["bufferView"]=append_bytes(donor["binary"][start:start+view["byteLength"]])
        elif "uri" in im and not im["uri"].startswith("data:"):
            raise RuntimeError("External donor image URI; private export halted")
        b.setdefault("images",[]).append(im)
        result=len(b["images"])-1;image_map[i]=result;return result
    def copy_sampler(i):
        if i in sampler_map:return sampler_map[i]
        b.setdefault("samplers",[]).append(copy.deepcopy(d["samplers"][i]))
        result=len(b["samplers"])-1;sampler_map[i]=result;return result
    def copy_texture(i):
        if i in texture_map:return texture_map[i]
        t=copy.deepcopy(d["textures"][i])
        if "source" in t:t["source"]=copy_image(t["source"])
        if "sampler" in t:t["sampler"]=copy_sampler(t["sampler"])
        b.setdefault("textures",[]).append(t)
        result=len(b["textures"])-1;texture_map[i]=result;return result
    def fix_texture_indices(item):
        if isinstance(item,dict):
            for key,value in list(item.items()):
                if key.endswith("Texture") and isinstance(value,dict) and isinstance(value.get("index"),int):
                    value["index"]=copy_texture(value["index"])
                else:fix_texture_indices(value)
        elif isinstance(item,list):
            for value in item:fix_texture_indices(value)

    # One original gold per source garment material; other five via KHR_materials_variants.
    material_by_variant={}
    for _,p in selected:
        old_material_idx=p["material"]
        if old_material_idx in material_by_variant:continue
        gold=copy.deepcopy(donor_materials[old_material_idx])
        fix_texture_indices(gold)
        indices=[]
        for variant_number,(vname,color) in enumerate(COLOR_VARIANTS):
            m=copy.deepcopy(gold)
            m["name"]="Gina5-EXPERIMENT-"+vname+"-"+donor_materials[old_material_idx].get("name","piece")+"-"+str(old_material_idx)
            pbr=m.setdefault("pbrMetallicRoughness",{})
            if color=="flag":
                # Flag texture is created after garment material copies.
                pbr.pop("baseColorTexture",None)
                pbr["baseColorFactor"]=[1.,1.,1.,1.]
                pbr["metallicFactor"]=0.0;pbr["roughnessFactor"]=0.75
                m["extras"]={"gina5FlagTexturePending":True}
            elif color is not None:
                pbr.pop("baseColorTexture",None)
                pbr["baseColorFactor"]=list(color)
                pbr["metallicFactor"]=0.0;pbr["roughnessFactor"]=0.7
            b.setdefault("materials",[]).append(m)
            indices.append(len(b["materials"])-1)
        material_by_variant[old_material_idx]=indices

    png=make_flag_png();bv=append_bytes(png)
    b.setdefault("images",[]).append({"bufferView":bv,"mimeType":"image/png","name":"Gina5 American flag fabric pattern"})
    imageidx=len(b["images"])-1
    b.setdefault("samplers",[]).append({"wrapS":10497,"wrapT":10497,"magFilter":9729,"minFilter":9987})
    sampleridx=len(b["samplers"])-1
    b.setdefault("textures",[]).append({"source":imageidx,"sampler":sampleridx,"name":"Gina5 flag bikini fabric"})
    flagtex=len(b["textures"])-1
    for mat in b["materials"]:
        if mat.get("extras",{}).pop("gina5FlagTexturePending",False):
            mat["pbrMetallicRoughness"]["baseColorTexture"]={"index":flagtex,"texCoord":0}
            if not mat["extras"]:mat.pop("extras",None)

    b.setdefault("extensions",{})["KHR_materials_variants"]={
        "variants":[{"name":name} for name,_ in COLOR_VARIANTS]
    }
    exts=b.setdefault("extensionsUsed",[])
    if "KHR_materials_variants" not in exts:exts.append("KHR_materials_variants")

    # The Blender 4.3 glTF importer inspects every mesh primitive once
    # KHR_materials_variants is enabled. Give unchanged body primitives
    # identity mappings for all variants (identical original materials).
    # This edits only the EXPERIMENTAL JSON clone, never original geometry.
    for bodyprim in mesh["primitives"][:original_primitive_count]:
        if "material" not in bodyprim:continue
        bodyprim.setdefault("extensions",{})["KHR_materials_variants"]={
            "mappings":[{"material":bodyprim["material"],
                         "variants":list(range(len(COLOR_VARIANTS)))}]
        }

    for (_,p),ids in zip(selected,all_indices):
        pp=copy.deepcopy(p)
        pp["attributes"]=garment_attributes
        pp["targets"]=garment_targets
        pp["indices"]=append_array(remap[ids].astype(np.uint16).reshape(-1,1),
                                   {"componentType":5123,"type":"SCALAR"},target=34963)
        pp["material"]=material_by_variant[p["material"]][0]
        pp["extensions"]={**pp.get("extensions",{}),
             "KHR_materials_variants":{"mappings":[
                {"material":material_by_variant[p["material"]][n],"variants":[n]} for n in range(1,len(COLOR_VARIANTS))
             ]}}
        pp["extras"]={"working_copy":True,"source":"Genuine Gina6 fitted gold bikini",
             "scale_applied":float(scale),"approval":"UNVERIFIED FIT CANDIDATE"}
        mesh["primitives"].append(pp)
    if len(mesh["primitives"])!=original_primitive_count+len(selected):
        raise RuntimeError("Wrong primitive count after private merge")
    b["buffers"][0]["byteLength"]=len(original_binary)
    b.setdefault("extras",{})["gina5ClothingExperiment"]={
        "source_sha256":BASE_SHA,"gold_donor_sha256":DONOR_SHA,
        "variant_names":[x[0] for x in COLOR_VARIANTS],"garment_vertex_count":int(len(used)),
        "donor_scale":float(scale),"approval":"PROVISIONAL. No deformation or visual QA yet.",
        "protected":"original model, skin and 77 original animation clips retained unchanged"
    }
    rawjson=json.dumps(b,separators=(",",":"),ensure_ascii=False).encode("utf-8")
    while len(rawjson)%4:rawjson+=b" "
    while len(original_binary)%4:original_binary.append(0)
    total=12+8+len(rawjson)+8+len(original_binary)
    glb=(struct.pack("<4sII",b"glTF",2,total)+
         struct.pack("<I4s",len(rawjson),b"JSON")+rawjson+
         struct.pack("<I4s",len(original_binary),b"BIN\x00")+bytes(original_binary))
    report={
        "status":"PROVISIONAL candidate built on private branch; not animation/visual/phone approved",
        "source_sha256":BASE_SHA,"gold_donor_sha256":DONOR_SHA,
        "output_bytes":len(glb),"output_sha256":hashlib.sha256(glb).hexdigest(),
        "geometry_primitive_count":len(mesh["primitives"]),
        "new_genuine_garment_primitives":len(selected),"retained_body_primitives":original_primitive_count,
        "garment_vertices_compacted":int(len(used)),
        "original_animations_retained":len(b["animations"]),
        "original_skin_joints_retained":len(b["skins"][0]["joints"]),
        "body_node_count":len(b["nodes"]),
        "material_variants":[v[0] for v in COLOR_VARIANTS],
        "material_variant_extension":"KHR_materials_variants",
        "gold_materials_copied_from_source":True,
        "original_gina5_body_mesh_primitive_sections_not_removed":True,
        "limitations":["Clothing donor is Gina6, not an original Gina5 approved gold garment",
          "Uniform scale reduces source-donor surface error, but clipping and normals not yet verified visually",
          "No pelvic reference assets were included, edited, uploaded or exposed",
          "Source skeleton/animation data unchanged in glTF JSON; Blender posing/export validation pending"]
    }
    return glb,report

def main():
    if len(sys.argv)!=6:
        raise SystemExit("Usage: base.glb donor.glb geometry_distance.json candidate.glb qa.json")
    base=load(sys.argv[1],BASE_SHA)
    donor=load(sys.argv[2],DONOR_SHA)
    geometry=json.loads(Path(sys.argv[3]).read_text())
    scale=geometry["donor_to_gina5_uniform_scale_by_height"]
    err=geometry["scaled_donor_body_to_gina5_body_closest_distances"]["p95_m"]
    if not (.87<scale<.91 and err<.015):
        raise RuntimeError("Geometry compatibility insufficient; no candidate exported")
    glb,report=merge(base,donor,scale)
    p=Path(sys.argv[4]);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes(glb)
    reopened=load(p,report["output_sha256"])
    if len(reopened["doc"]["meshes"][0]["primitives"])!=14 or len(reopened["doc"]["animations"])!=77:
        raise RuntimeError("Candidate re-open structural check FAILED")
    q=Path(sys.argv[5]);q.parent.mkdir(parents=True,exist_ok=True)
    q.write_text(json.dumps(report,indent=2)+"\n")
    print("PRIVATE REAL candidate built and reopened:",p,report["output_bytes"],report["output_sha256"])
    print("Garment material variants:",report["material_variants"])
if __name__=="__main__":main()
