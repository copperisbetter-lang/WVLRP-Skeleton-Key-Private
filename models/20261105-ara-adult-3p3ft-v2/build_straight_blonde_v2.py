#!/usr/bin/env python3
"""Official Ara adult V2 with narrower hips and longer genuinely BLONDE hair.
Does not alter the earlier GLB, the original body/skin topology or its animation clips.
Only the native Ara long01 hair texture is color-corrected; hair geometry is original.
"""
import hashlib, io, json, math, struct, subprocess
from pathlib import Path
import numpy as np
from PIL import Image

HERE=Path(__file__).resolve().parent
SOURCE=Path("/tmp/ara3dgen")
PARAM=HERE/"Ara_Adult18_3p3ft_StraightBlonde_V2.params.json"
OUT=HERE/"out"
OUT.mkdir(parents=True,exist_ok=True)
P=json.loads(PARAM.read_text())
NAME=P["name"]
TARGET=3.3*.3048
assert NAME=="Ara_Adult18_3p3ft_StraightBlonde_V2"
assert P["age"]==0.34375 and P["gender"]==0 and P["breastSize"]==0
assert P["underwear"] is False
assert P["outfit"]==P["top"]==P["bottom"]==P["jacket"]==P["shoes"]=="none"
assert P["hair"]=="long01"
assert P["modifiers"]["hip/hip-scale-horiz"]<0
assert P["modifiers"]["armslegs/upperleg-scale-horiz"]<0

catalog=json.loads((SOURCE/"public/assets/catalog.json").read_text())
actual_sliders={s["id"] for group in catalog["sliders"] for s in group["sliders"]}
for key in ("hip/hip-scale-horiz","armslegs/upperleg-scale-horiz"):
    assert key in actual_sliders,"Requested body correction modifier is absent: "+key
print("GENUINE ARA HIP+THIGH MODIFIERS FOUND",flush=True)

def decode(b):
    assert b[:4]==b"glTF" and struct.unpack_from("<II",b,4)[0]==2
    assert struct.unpack_from("<I",b,8)[0]==len(b)
    jl,kind=struct.unpack_from("<II",b,12)
    assert kind==0x4E4F534A
    d=json.loads(b[20:20+jl])
    pos=20+jl
    bl,kind=struct.unpack_from("<II",b,pos)
    assert kind==0x004E4942
    binary=b[pos+8:pos+8+bl]
    return d,bytearray(binary)
def encode(d,binary):
    j=json.dumps(d,separators=(",",":"),ensure_ascii=False).encode()
    j+=b" "*((-len(j))%4)
    binary=bytes(binary);binary+=b"\0"*((-len(binary))%4)
    d["buffers"][0]["byteLength"]=len(binary)
    j=json.dumps(d,separators=(",",":"),ensure_ascii=False).encode()
    j+=b" "*((-len(j))%4)
    total=12+8+len(j)+8+len(binary)
    return struct.pack("<4sII",b"glTF",2,total)+struct.pack("<II",len(j),0x4E4F534A)+j+struct.pack("<II",len(binary),0x004E4942)+binary

def body_access(d,binary):
    mesh_node=next(n for n in d["nodes"] if "mesh" in n)
    prim=next(p for p in d["meshes"][mesh_node["mesh"]]["primitives"]
        if d["materials"][p["material"]].get("name")=="Skin")
    acc=d["accessors"][prim["attributes"]["POSITION"]]
    view=d["bufferViews"][acc["bufferView"]]
    offset=view.get("byteOffset",0)+acc.get("byteOffset",0)
    pos=np.frombuffer(binary,dtype="<f4",count=acc["count"]*3,offset=offset).reshape((-1,3))
    return pos,acc

def profile(d,binary):
    pos,acc=body_access(d,binary)
    y0=float(pos[:,1].min());h=float(pos[:,1].max()-y0)
    out={}
    for frac in (.50,.54,.58,.62,.65,.68,.72,.75):
        # Avoid hands/arms in hip/waist sections by selecting the central torso.
        selection=pos[(abs(pos[:,1]-(y0+h*frac))<h*.012)&(abs(pos[:,2])<.17)&(abs(pos[:,0])<.19)]
        if len(selection)>=12:
            out[str(frac)]=round(float(np.quantile(abs(selection[:,0]),.97))*2,6)
    return h,out

def inspect(d):
    names=[m.get("name","") for m in d["materials"]]
    assert len(d.get("skins",[]))==1 and len(d["skins"][0]["joints"])==69
    assert len(d.get("animations",[]))==88
    assert all(n not in " ".join(names).lower()
        for n in ("briefs","bikini","shirt","skirt","shorts","underwear","pants"))
    scene_roots=d["scenes"][d.get("scene",0)]["nodes"]
    mesh_roots=[i for i in scene_roots if "mesh" in d["nodes"][i]]
    arm_roots=[i for i in scene_roots if d["nodes"][i].get("name")=="Armature"]
    assert len(mesh_roots)==len(arm_roots)==1
    return names,mesh_roots[0],arm_roots[0]

command=["npm","run","export","--","--params",str(PARAM),"--detail","medium",
    "--formats","glb","--out",str(OUT)]
r=subprocess.run(command,cwd=SOURCE,capture_output=True,text=True,timeout=900)
print(r.stdout[-12000:],r.stderr[-1500:],flush=True)
if r.returncode:raise RuntimeError("Official Ara source export failed")

rawfile=OUT/(NAME+".glb")
raw=rawfile.read_bytes()
d,binary=decode(raw)
names,mesh_root,armature_root=inspect(d)
native_height,new_profile=profile(d,binary)
ratio=TARGET/native_height
assert .75<ratio<1.1,("Unexpected adult scaling",ratio)
for idx in (mesh_root,armature_root):
    node=d["nodes"][idx]
    src=node.get("scale",[1,1,1])
    assert len(src)==3
    node["scale"]=[float(v)*ratio for v in src]
assert d["nodes"][mesh_root]["scale"]==d["nodes"][armature_root]["scale"]
# The original site dark long01 bitmap cannot become blonde with its multiply-only
# hairTint. Recolor only the already fitted Ara long01 hair PNG, preserving the
# full original alpha and strand luminance. No other mesh or image changes.
hair_mat_index=next(i for i,m in enumerate(d["materials"]) if m.get("name")=="Hair")
hair_mat=d["materials"][hair_mat_index]
tex_index=hair_mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]
img_index=d["textures"][tex_index]["source"]
img=d["images"][img_index]
assert img["name"].lower().startswith("hair_long01"),img
v=d["bufferViews"][img["bufferView"]]
old_bytes=bytes(binary[v["byteOffset"]:v["byteOffset"]+v["byteLength"]])
image=Image.open(io.BytesIO(old_bytes)).convert("RGBA")
pix=np.array(image,dtype=np.uint8)
rgb=pix[:,:,:3].astype(np.float32)
alpha=pix[:,:,3:4]
luma=(.2126*rgb[:,:,0]+.7152*rgb[:,:,1]+.0722*rgb[:,:,2])/255
tone=np.clip((luma+.09)/.40,0,1)**.65
# Blonde palette, from a warm shadow to sunlit golden highlights.
lo=np.array([147.,113.,65.],dtype=np.float32)
hi=np.array([255.,231.,176.],dtype=np.float32)
blonde=np.clip(lo[None,None,:]+tone[:,:,None]*(hi-lo)[None,None,:],0,255).astype(np.uint8)
new_img=np.concatenate((blonde,alpha),axis=2)
with io.BytesIO() as buf:
    Image.fromarray(new_img,"RGBA").save(buf,format="PNG",optimize=True)
    color_png=buf.getvalue()
# Append a distinct native-hair recolor image; leave other BIN views stable.
binary.extend(b"\0"*((-len(binary))%4))
new_offset=len(binary)
binary.extend(color_png)
new_view=len(d["bufferViews"])
d["bufferViews"].append({"buffer":0,"byteOffset":new_offset,"byteLength":len(color_png)})
img["bufferView"]=new_view
img["mimeType"]="image/png"
img["name"]="hair_long01_blonde_v2.png"
hair_mat["pbrMetallicRoughness"]["baseColorFactor"]=[1,1,1,1]
d.setdefault("extras",{})["WVLRP_V2"]={
    "source":"Ara 3D Gen, exact original Gina source",
    "age_years":18,"height_m":TARGET,
    "new_adult_seed":P["seed"],
    "hips_modifier":P["modifiers"]["hip/hip-scale-horiz"],
    "thigh_modifier":P["modifiers"]["armslegs/upperleg-scale-horiz"],
    "hair":"Original Ara long01, original alpha/strands recolored golden blonde; no new geometry",
    "wardrobe":"no clothes or underwear",
    "approval":"technical draft; owner visual approval needed"
}
finalfile=OUT/(NAME+"_Height_3p3ft.glb")
final_bytes=encode(d,binary)
finalfile.write_bytes(final_bytes)
checked,bb=decode(finalfile.read_bytes())
final_mats,mi,ai=inspect(checked)
fheight,_=profile(checked,bb)
actual=fheight*checked["nodes"][mi]["scale"][1]
assert abs(actual-TARGET)<1e-5,(actual,TARGET)
assert checked["nodes"][mi]["scale"]==checked["nodes"][ai]["scale"]
assert checked["materials"][hair_mat_index]["pbrMetallicRoughness"]["baseColorFactor"]==[1,1,1,1]
assert checked["images"][img_index]["name"]=="hair_long01_blonde_v2.png"
blonde_foreground=new_img[pix[:,:,3]>200,:3]
med=np.median(blonde_foreground,axis=0).tolist()
assert med[0]>205 and med[1]>175 and med[0]>med[1]>med[2],med
# Compare measured torso/hip widths with archived V1 for reviewer context.
v1=HERE.parent/"20261105-ara-adult-3p3ft/out/Ara_Adult18_3p3ft_Neutral.glb"
v1doc,v1bin=decode(v1.read_bytes())
v1native,v1profile=profile(v1doc,v1bin)
qa={
  "status":"BUILT / machine-checked; OWNER visual fit and deformation review pending",
  "source":"Original pinned Ara 3D Gen", "age_years":18,
  "target_height_m":TARGET,"native_height_m":native_height,
  "final_height_m":actual,"uniform_mesh_and_armature_scale":ratio,
  "clips":len(checked["animations"]),"joints":len(checked["skins"][0]["joints"]),
  "materials":final_mats, "clothes":"none", "underwear":False,
  "hair":{"source_geometry":"Ara long01","color":"blonde by texture-only recolor of original site hair",
    "foreground_median_rgb":med,"texture_sha256":hashlib.sha256(color_png).hexdigest()},
  "parameters":{"weight":P["weight"],"hip_horiz":P["modifiers"]["hip/hip-scale-horiz"],
    "upperleg_horiz":P["modifiers"]["armslegs/upperleg-scale-horiz"]},
  "cross_sections_native_m":{"v1":v1profile,"v2":new_profile,
    "explanation":"Central torso width estimates at normalized body heights, excluding far-out arm vertices; approximate."},
  "assets":{
    rawfile.name:{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()},
    finalfile.name:{"bytes":len(final_bytes),"sha256":hashlib.sha256(final_bytes).hexdigest()}
  },
  "preservation":"V1 unmodified; native 69 joints/88 animation clips retained; only mesh+armature root scale and hair texture changed post-Ara export."
}
(OUT/(NAME+"_QA.json")).write_text(json.dumps(qa,indent=2)+"\n")
print("WVLRP_ARA_V2_NARROW_HIPS_LONG_BLONDE_PASS",json.dumps({
 "height_m":actual,"hips":qa["parameters"]["hip_horiz"],"thighs":qa["parameters"]["upperleg_horiz"],
 "hair_median":med,"clips":qa["clips"],"joints":qa["joints"],
 "v1_profile":v1profile,"v2_profile":new_profile,
 "sha256":qa["assets"][finalfile.name]["sha256"]
}),flush=True)
