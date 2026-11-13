#!/usr/bin/env python3
"""Create a NON-DESTRUCTIVE head-only G9 registration preview from APPROVED Dad scan.

Original approved source is never written. Do not substitute this staged preview
for the untouched approved source in build_fit.py. The source is not a G9 rig.
"""
import hashlib,struct,json,sys,pathlib
SHA="9b65dc8954a4b9ea62f1fa4f81959749c4382ac65a80fae805511b088ece5bb3"
def digest(b):return hashlib.sha256(b).hexdigest()
def main(src,dst):
    source=pathlib.Path(src).read_bytes()
    assert digest(source)==SHA,"HEAD HASH MISMATCH; not original approved Dad head"
    assert source[:4]==b"glTF" and struct.unpack_from("<I",source,8)[0]==len(source)
    chunks=[];p=12
    while p<len(source):
        size,typ=struct.unpack_from("<I4s",source,p);p+=8
        chunks.append((typ,source[p:p+size]));p+=size
    gltf=json.loads(chunks[0][1])
    assert len(gltf["skins"])==1 and len(gltf["skins"][0]["joints"])==23
    assert len(gltf["meshes"])==1 and len(gltf["meshes"][0]["primitives"])==1
    root=gltf["scenes"][gltf.get("scene",0)]["nodes"][0]
    node=gltf["nodes"][root]
    assert node.get("name")=="document-stage"
    # Original +X-forward scan to G9 glTF +Z-forward; position in metres.
    node["matrix"]=[0,0,.37,0, 0,.37,0,0, -.37,0,0,0, 0,1.472,-.030,1]
    node["name"]="DAD_G9_HEAD_POSITION_ONLY__NOT_JOINED"
    gltf["asset"]["generator"]="Dad G9 approved-head non-destructive staging script"
    material=gltf["materials"][0]
    material["pbrMetallicRoughness"]["metallicFactor"]=0.0
    material["pbrMetallicRoughness"]["roughnessFactor"]=.82
    material.pop("normalTexture",None) # image bytes still retained
    material["name"]="Dad_Original_Photo_Atlas_Color_Stage"
    j=json.dumps(gltf,ensure_ascii=False,separators=(",",":")).encode("utf-8")
    j+=b" "*((-len(j))%4)
    data=[struct.pack("<I4s",len(j),b"JSON")+j]
    for typ,chunk in chunks[1:]:data.append(struct.pack("<I4s",len(chunk),typ)+chunk)
    result=struct.pack("<4sII",b"glTF",2,12+sum(map(len,data)))+b"".join(data)
    pathlib.Path(dst).write_bytes(result)
    assert result.count(chunks[1][1])>=1 # original BIN preserved byte-for-byte
    print("Approved original SHA256:",SHA,"Staged head-only SHA256:",digest(result))
    print("NOT G9 welded/body fitted. V7 body age and shoulder silhouette rejected.")
if __name__=="__main__":
    if len(sys.argv)!=3:sys.exit("usage: stage_original_head_g9_preview.py APPROVED_HEAD.glb OUTPUT.glb")
    main(*sys.argv[1:])
