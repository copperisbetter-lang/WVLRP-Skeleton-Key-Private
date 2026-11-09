#!/usr/bin/env python3
"""Jennie adult G8F V1: independent character, preserving original source/rig/hair."""
import bpy, json, zipfile, pathlib, hashlib, io, math, datetime
from mathutils import Vector
from PIL import Image
ROOT=pathlib.Path("Character-Vault/Jennie-Gen8/V1")
ROOT.mkdir(parents=True,exist_ok=True)
ZP=pathlib.Path("/tmp/gen8/IM00042071-01_Genesis8FemaleStarterEssentials.zip")
EXPECTED="894a39be272f7274d6095a22f08a72cdd838198f5c79053c22e58313e4c9d408"
assert ZP.is_file() and hashlib.sha256(ZP.read_bytes()).hexdigest()==EXPECTED
Z=zipfile.ZipFile(ZP)
assert Z.testzip() is None
SRC=pathlib.Path("Character-Vault/Emma-Gen8/V9-RealHair/Emma_G8F_V9_SoftFace_Authentic_Toulouse_Hair_EDITABLE.blend")
assert SRC.is_file(),SRC
bpy.ops.wm.open_mainfile(filepath=str(SRC.resolve()))
body=bpy.data.objects["EmmaInspired_G8F_OriginalBody_16556"]
rig=bpy.data.objects["EmmaInspired_G8F_NativeRig_170"]
hair=next(o for o in bpy.data.objects if o.name.startswith("EmmaHair_ActualDAZ_ToulouseHR"))
outfits=[o for o in bpy.data.objects if o.type=="MESH" and o.name.startswith("EmmaOutfit_Authentic_DAZ_BasicWear_")]
assert len(body.data.vertices)==16556 and len(rig.data.bones)==170
assert len(hair.data.vertices)==35228 and len(outfits)==2
body.name="Jennie_Genesis8_Authentic_Adult_Body_16556"
rig.name="Jennie_Genesis8_Original_170_Bone_Rig"
hair.name="JennieHair_Actual_DAZ_Toulouse_35228"
for i,o in enumerate(outfits):o.name="JennieOutfit_Authentic_DAZ_BasicWear_"+str(i+1)
soft=body.data.shape_keys.key_blocks.get("EmmaAdult_SoftFaceV8")
assert soft is not None
soft.name="JennieAdult_SoftFaceBase"
soft.value=1.0
# Separate, truly editable Jennie-specific morph applied on native Genesis8 mesh.
shape=body.shape_key_add(name="JennieV1_NarrowStraightHip_SoftFace",from_mix=False)
def g(x,m,s):return math.exp(-.5*((x-m)/s)**2)
hips=faces=0
for i,v in enumerate(body.data.vertices):
    x,y,z=v.co;dx=dy=dz=0.
    if .84<z<1.23 and abs(x)<.29 and abs(y)<.28:
        u=g(z,1.035,.13)*g(abs(x),.165,.19)
        dx-=x*.20*u
        if abs(dx)>.0001:hips+=1
    if 1.58<z<1.745 and abs(x)<.11 and y<-.025:
        ax=abs(x)
        cheek=g(ax,.054,.025)*g(z,1.66,.03)*g(y,-.082,.045)
        jaw=g(ax,.066,.027)*g(z,1.616,.027)*g(y,-.065,.048)
        nose=g(ax,.017,.016)*g(z,1.676,.025)*g(y,-.100,.04)
        dx+=(1 if x>0 else -1)*(.0015*cheek-.0023*jaw)
        dy-=.0015*cheek
        dy+=.0012*nose
        if max(cheek,jaw,nose)>.05:faces+=1
    shape.data[i].co=v.co+Vector((dx,dy,dz))
shape.value=1
assert hips>100 and faces>100,(hips,faces)
# Pick the closest *genuine author-made* Toulouse color to sandy blonde.
PREFIX="Content/Runtime/Textures/SWAM_Art/ToulouseHR/"
target=(175,152,115)
best=None
for k in range(1,17):
    name=f"SW_Toulouse_{k:02d}.jpg"
    im=Image.open(io.BytesIO(Z.read(PREFIX+name))).convert("RGB").resize((80,80))
    px=[p for p in im.getdata() if max(p)>47 and max(p)-min(p)>6]
    if not px:px=list(im.getdata())
    avg=[sum(p[j] for p in px)/len(px) for j in range(3)]
    score=sum((avg[j]-target[j])**2 for j in range(3))
    if best is None or score<best[0]:best=(score,name,avg)
selected=best[1]
TEX=ROOT/"Original_DAZ_Toulouse_Hair_Color";TEX.mkdir(exist_ok=True)
color=Image.open(io.BytesIO(Z.read(PREFIX+selected))).convert("RGB")
maps={}
for zone,mask in [("Hair","SW_Toulouse_TR1.jpg"),("Base","SW_ToulouseT_Base_TR.jpg")]:
    alpha=Image.open(io.BytesIO(Z.read(PREFIX+mask))).convert("L")
    if alpha.size!=color.size:alpha=alpha.resize(color.size)
    rgba=color.copy().convert("RGBA");rgba.putalpha(alpha)
    path=TEX/("Jennie_SandyBlonde_"+zone+".png")
    rgba.save(path,optimize=True)
    maps[zone]=path
for m in hair.data.materials:
    if not m or not m.use_nodes:continue
    p=maps["Base" if "Base" in m.name else "Hair"]
    image=bpy.data.images.load(str(p.resolve()),check_existing=True)
    for node in m.node_tree.nodes:
        if node.type=="TEX_IMAGE":node.image=image
# Blue-tint only iris material, retaining authentic source texture details.
irises=[]
for m in body.data.materials:
    if not m or "irises" not in m.name.lower():continue
    m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get("Principled BSDF")
    if not bs:continue
    dst=bs.inputs["Base Color"];src=next((l.from_socket for l in nt.links if l.to_socket==dst),None)
    mix=nt.nodes.new("ShaderNodeMixRGB");mix.blend_type="MIX"
    mix.inputs[0].default_value=.68
    mix.inputs[2].default_value=(.46,.72,.95,1)
    if src:nt.links.new(src,mix.inputs[1])
    else:mix.inputs[1].default_value=(.30,.43,.60,1)
    nt.links.new(mix.outputs[0],dst);irises.append(m.name)
assert irises,"Missing actual iris material"
# Scale native skeleton and all parented geometry together to 3ft 10in.
basez=[v.co.z for v in body.data.vertices]
raw_height=max(basez)-min(basez)
target_height=1.1684
scale=target_height/raw_height
rig.scale=(scale,)*3
rig.location.z=-scale*min(basez)
assert abs(raw_height*scale-target_height)<1e-6
for o in outfits:o.hide_render=False
# Real full-body preview and face preview; retain editable project and GLB.
scene=bpy.context.scene
scene.render.engine="CYCLES"
scene.cycles.device="CPU"
scene.cycles.samples=8
scene.render.resolution_x=580;scene.render.resolution_y=750
scene.render.resolution_percentage=100
cam=bpy.data.objects.get("EmmaCamera")
assert cam is not None
scene.camera=cam
cam.data.type="ORTHO"
def shot(filename,location,target,zoom):
    cam.location=location
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.ortho_scale=zoom
    scene.render.filepath=str(ROOT/filename)
    bpy.ops.render.render(write_still=True)
shot("JENNIE_V1_FACE.png",(0,-1.9,1.075),(0,0,1.065),.42)
shot("JENNIE_V1_FULL_BODY.png",(0,-2.2,.58),(0,0,.58),1.39)
bpy.ops.file.pack_all()
blend=ROOT/"Jennie_Genesis8_V1_EDITABLE.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(blend.resolve()))
bpy.ops.object.select_all(action="DESELECT")
for o in [body,rig,hair]+outfits:o.select_set(True)
bpy.context.view_layer.objects.active=rig
model=ROOT/"Jennie_Genesis8_V1_RIGGED.glb"
bpy.ops.export_scene.gltf(filepath=str(model.resolve()),export_format="GLB",use_selection=True,export_skins=True,export_animations=False,export_morph=True,export_apply=False)
assert model.stat().st_size>1000000
report={
 "character":"Jennie", "game":"The Wild","version":"V1","age":"adult (19+)",
 "height_ft_in":"3ft 10in","height_m":target_height,
 "build":"original G8F 16556-vertex native body; independent copy; original 170-bone native skeleton",
 "source_repo_release":"Gen8","source_zip_sha256":EXPECTED,"source_zip_crc":"PASS",
 "native_body_vertices":len(body.data.vertices),"native_skeleton_bones":len(rig.data.bones),
 "genuine_toulouse_hair_vertices":len(hair.data.vertices),"hair_source_diffuse":selected,
 "hair_target":"sandy blonde using closest source-authored palette","eye_color":"light blue iris tint",
 "independent_daz_outfit_meshes":[o.name for o in outfits],
 "unique_editable_morph":shape.name,"hip_vertices_affected":hips,"face_vertices_affected":faces,
 "prior_Emma_original_and_Ruth_untouched":True,"animations":"not tested","user_aesthetic_approval":False,
 "built_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()
}
for f in sorted(ROOT.rglob("*")):
    if f.is_file():
        data=f.read_bytes()
        report.setdefault("outputs",{})[str(f.relative_to(ROOT))]={"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}
(ROOT/"BUILD_REPORT.json").write_text(json.dumps(report,indent=2))
print("JENNIE_V1_BUILD_OK",json.dumps(report))
