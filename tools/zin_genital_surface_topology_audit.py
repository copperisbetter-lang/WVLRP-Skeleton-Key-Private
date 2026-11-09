#!/usr/bin/env python3
"""Read-only audit: genital-region outer/inner geometry vs texture on original Zin glTF."""
from pathlib import Path
import struct,json,hashlib,collections,math
root=Path("Character-Vault/Zin")
p=root/"Zin_G8F_Rigged_Model.glb"
data=p.read_bytes()
assert len(data)==7428060
sha=hashlib.sha256(data).hexdigest()
assert sha=="6f7f43b937bff8eb6a3824cffd850319a4288411ba1e1beffe7d9eaf657115be"
assert data[:4]==b"glTF"
pos=12;chunks={}
while pos<len(data):
    length,typ=struct.unpack_from("<I4s",data,pos);pos+=8
    chunks[typ]=data[pos:pos+length];pos+=length
g=json.loads(chunks[b"JSON"]);binary=chunks[b"BIN\x00"]
materials=g.get("materials",[])
nodes=g.get("nodes",[])
meshes=g.get("meshes",[])
out={"model_sha256":sha,"source_untouched":True,
     "gltf_meshes":len(meshes),"gltf_skins":len(g.get("skins",[])),"materials":[],
     "nodes_with_mesh":[{"name":n.get("name",""),"mesh_index":n["mesh"],"skin":n.get("skin")}
                        for n in nodes if "mesh" in n],"primitives":[]}
for i,m in enumerate(materials):
    out["materials"].append({"id":i,"name":m.get("name",""),"alphaMode":m.get("alphaMode","OPAQUE"),
                             "baseColorTexture":m.get("pbrMetallicRoughness",{}).get("baseColorTexture",{}).get("index")})
fmt={5120:("b",1),5121:("B",1),5122:("h",2),5123:("H",2),5125:("I",4),5126:("f",4)}
def accessor(i):
    a=g["accessors"][i];bv=g["bufferViews"][a["bufferView"]]; f,by=fmt[a["componentType"]]
    dims={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}[a["type"]]
    stride=bv.get("byteStride",dims*by);off=bv.get("byteOffset",0)+a.get("byteOffset",0)
    st=struct.Struct("<"+f*dims)
    return [st.unpack_from(binary,off+j*stride) for j in range(a["count"])]
for mi,mesh in enumerate(meshes):
    for pi,prim in enumerate(mesh.get("primitives",[])):
        attr=prim.get("attributes",{})
        m=prim.get("material",-1)
        mat=materials[m].get("name","") if 0<=m<len(materials) else "unspecified"
        xyz=accessor(attr["POSITION"]) if "POSITION" in attr else []
        if xyz:
            vmin=[min(v[k] for v in xyz) for k in range(3)]
            vmax=[max(v[k] for v in xyz) for k in range(3)]
        else:vmin=vmax=None
        inds=[x[0] for x in accessor(prim["indices"])] if "indices" in prim else list(range(len(xyz)))
        # Per-primitive geometric connected components, including seams whose indices differ but
        # whose 3D coordinates coincide. Quantize to micron-ish precision in native glb model units.
        dsu={}
        def find(x):
            while dsu[x]!=x:
                dsu[x]=dsu[dsu[x]]
                x=dsu[x]
            return x
        def union(a,b):
            a,b=find(a),find(b)
            if a!=b: dsu[b]=a
        def key(idx):
            return tuple(round(t,5) for t in xyz[idx])
        for t in range(0,len(inds)-2,3):
            tri=inds[t:t+3]
            try:keys=[key(v) for v in tri]
            except IndexError:continue
            for k in keys:
                if k not in dsu:dsu[k]=k
            union(keys[0],keys[1]);union(keys[1],keys[2])
        comps=collections.Counter(find(x) for x in dsu)
        out["primitives"].append({"mesh":mi,"primitive":pi,"material":mat,"vertices":len(xyz),
          "triangles":len(inds)//3,"vertexBoundsMin":vmin,"vertexBoundsMax":vmax,
          "attributes":list(attr.keys()),"component_count":len(comps),
          "largest_component_vertex_counts":sorted(comps.values(),reverse=True)[:10]})
# Look for independent genital mesh/primitive/material name, a common geograft tell.
tags=("genital","labia","vulva","vagina","outer","inner","geograft","mons","pubic")
terms=[{"kind":"material","name":x["name"]} for x in out["materials"] if any(t in x["name"].lower() for t in tags)]
terms +=[{"kind":"mesh","name":m.get("name","")} for m in meshes if any(t in m.get("name","").lower() for t in tags)]
terms +=[{"kind":"node","name":n.get("name","")} for n in nodes if any(t in n.get("name","").lower() for t in tags)]
out["named_genital_or_outer_inner_mesh_material_node"]=terms
out["texture_count"]=len(g.get("textures",[]))
out["images"]=[{"name":x.get("name",""),"mimeType":x.get("mimeType",""),"bufferView":x.get("bufferView")} for x in g.get("images",[])]
out["interpretation"]="Counts/labels alone do not prove inner versus outer relief; surface topology and localized vertex heights require additional spatial inspection."
report=root/"ZIN_OUTER_INNER_LABIA_GEOMETRY_AUDIT.json"
report.write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps({k:v for k,v in out.items() if k not in ("primitives","images")},indent=2))
for x in out["primitives"]:
    print("PRIMITIVE",json.dumps(x))
