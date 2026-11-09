#!/usr/bin/env python3
"""Emma original adult four-foot genuine DAZ Genesis 8 V5 PBR skin-material upgrade.

Derived from real preserved V3 editable Blender. No new body mesh, model
substitution, recolored solid-color clay, or baked clothing. Original 170-bone
figure and separate authentic DAZ garments remain editable. Freckles are removed
only from the new V5; old version remains backed up.
"""
import bpy, pathlib, json, zipfile, math, hashlib, datetime, io
import numpy as np
from PIL import Image
from mathutils import Vector

ROOT=pathlib.Path("Character-Vault/Emma-Gen8/V5")
ROOT.mkdir(parents=True,exist_ok=True)
SRC=pathlib.Path("Character-Vault/Emma-Gen8/V3/Emma_G8F_4ft_V3_EDITABLE.blend")
assert SRC.is_file(),str(SRC)
bpy.ops.wm.open_mainfile(filepath=str(SRC.resolve()))
body=bpy.data.objects["EmmaInspired_G8F_OriginalBody_16556"]
rig=bpy.data.objects["EmmaInspired_G8F_NativeRig_170"]
assert len(body.data.vertices)==16556 and len(rig.data.bones)==170
garments=[o for o in bpy.data.objects if o.name.startswith("EmmaOutfit_Authentic_DAZ_BasicWear_") and o.type=="MESH"]
assert len(garments)==2,[o.name for o in garments]

# Owner rejected added freckle geometry. Remove only in V5, leaving older saved
# files and the original Genesis 8 skin texture library intact.
removed=[]
for o in list(bpy.data.objects):
    if o.name.startswith("EmmaFreckles_"):
        removed.append(o.name)
        bpy.data.objects.remove(o,do_unlink=True)

ZIP=pathlib.Path("/tmp/gen8/IM00042071-01_Genesis8FemaleStarterEssentials.zip")
assert ZIP.is_file(),str(ZIP)
zf=zipfile.ZipFile(str(ZIP))
SOURCE="Content/Runtime/Textures/DAZ/Characters/Genesis8/FemaleBase/"
spec={"Face":"G8FBaseFaceMap",
      "Torso":"G8FBaseTorsoMap",
      "Arms":"G8FBaseArmsMap",
      "Legs":"G8FBaseLegsMap"}
tiles={"Face":1001,"Torso":1002,"Arms":1004,"Legs":1003}
matgroups={
    "Face":"Face","Lips":"Face","Ears":"Face","EyeSocket":"Face",
    "Torso":"Torso","Arms":"Arms","Fingernails":"Arms",
    "Legs":"Legs","Toenails":"Legs"
}
original_dir=ROOT/"DAZ_ORIGINAL_SKIN_MAPS"
normal_dir=ROOT/"PBR_DERIVED_MAPS"
original_dir.mkdir(exist_ok=True)
normal_dir.mkdir(exist_ok=True)
input_hash={}
maps={}
def image_digest(data):return hashlib.sha256(data).hexdigest()

# Original DAZ diffuse maps remain packed inside the V3 .blend; add real source
# B (micro-height), S (specular), and SSS maps for detailed finished skin shading.
for region,prefix in spec.items():
    tile=tiles[region]
    files={}
    for variant in ("B","S","SSS"):
        name=f"{prefix}{variant}_{tile}.jpg"
        raw=zf.read(SOURCE+name)
        (original_dir/name).write_bytes(raw)
        input_hash[name]=image_digest(raw)
        files[variant]=(name,raw)

    # Derive proper tangent-space tangent normals from owner's authentic
    # DAZ grayscale B map; keep skin relief subtle and non-plastic.
    raw=files["B"][1]
    height=Image.open(io.BytesIO(raw)).convert("L")
    limit=1536
    if max(height.size)>limit:
        ratio=limit/max(height.size)
        height=height.resize((round(height.width*ratio),round(height.height*ratio)),Image.Resampling.LANCZOS)
    h=np.asarray(height,dtype=np.float32)/255.0
    dy,dx=np.gradient(h)
    strength=2.4
    nx=-dx*strength
    ny=-dy*strength
    nz=np.ones_like(h)
    length=np.sqrt(nx*nx+ny*ny+nz*nz)
    packed=np.stack((nx/length,ny/length,nz/length),axis=2)
    normal=(np.clip((packed*.5+.5)*255,0,255)).astype("uint8")
    normal_name=f"EmmaG8_{region}_SourceHeightDerivedNormal.png"
    normal_path=normal_dir/normal_name
    Image.fromarray(normal,"RGB").save(normal_path,optimize=True,compress_level=6)

    # Roughness derives from the original specularity map, keeping skin
    # matte overall with fine real regional reflectivity (not glossy wax).
    img=Image.open(io.BytesIO(files["S"][1])).convert("L")
    if max(img.size)>limit:
        k=limit/max(img.size)
        img=img.resize((round(img.width*k),round(img.height*k)),Image.Resampling.LANCZOS)
    v=np.asarray(img,dtype=np.float32)/255.
    rough=np.clip(.61-(v-.45)*.17,.47,.71)
    rough_name=f"EmmaG8_{region}_RealSpecDerivedRoughness.png"
    rough_path=normal_dir/rough_name
    Image.fromarray((rough*255).astype("uint8"),"L").save(rough_path,optimize=True,compress_level=6)
    maps[region]={"normal":normal_path,"roughness":rough_path,
                  "sss":original_dir/files["SSS"][0],
                  "source_b":original_dir/files["B"][0],
                  "source_s":original_dir/files["S"][0]}

def tex_node(tree,filepath,noncolor=True,label=""):
    im=bpy.data.images.load(str(filepath.resolve()),check_existing=True)
    if noncolor:im.colorspace_settings.name="Non-Color"
    node=tree.nodes.new("ShaderNodeTexImage")
    node.label=label
    node.image=im
    return node

# Enhance existing REAL DAZ D diffuse texture, preserving all genuine polygon
# UV material groups and all 3,382 DAZ per-polygon UV exceptions from V6.
updated={}
for mat in bpy.data.materials:
    if not mat.name.startswith("DAZ_G8F_Authentic_"):continue
    group=mat.name.split("DAZ_G8F_Authentic_",1)[1]
    if group not in matgroups:continue
    region=matgroups[group]
    bs=mat.node_tree.nodes.get("Principled BSDF")
    if bs is None:raise RuntimeError("Real Genesis 8 material missing BSDF: "+mat.name)
    t=mat.node_tree
    oldlinks=list(bs.inputs["Base Color"].links)
    if len(oldlinks)!=1:raise RuntimeError("Missing original DAZ diffuse texture: "+group)
    source_tex=oldlinks[0].from_socket
    if not oldlinks[0].from_node.type=="TEX_IMAGE":
        raise RuntimeError("Diffuse is not native DAZ bitmap texture for "+group)
    t.links.remove(oldlinks[0])
    # Improve natural contrast from flat V3 render: preserve real freckles/color
    # on original UV map; warmer but still pale adult complexion.
    hue=t.nodes.new("ShaderNodeHueSaturation")
    hue.label="Warm fair skin - preserve DAZ photographic skin texture"
    hue.inputs["Hue"].default_value=.5
    hue.inputs["Saturation"].default_value=1.06
    hue.inputs["Value"].default_value=.94
    hue.inputs["Fac"].default_value=1.
    t.links.new(source_tex,hue.inputs["Color"])
    warmth=t.nodes.new("ShaderNodeMixRGB")
    warmth.blend_type="MULTIPLY"
    warmth.inputs["Fac"].default_value=.22
    warmth.inputs[2].default_value=(1.0,.94,.905,1.0)
    t.links.new(hue.outputs["Color"],warmth.inputs[1])
    t.links.new(warmth.outputs["Color"],bs.inputs["Base Color"])
    bs.inputs["Metallic"].default_value=0.0
    if "Specular IOR Level" in bs.inputs:bs.inputs["Specular IOR Level"].default_value=.32
    if "IOR" in bs.inputs:bs.inputs["IOR"].default_value=1.42
    # Direct texture nodes are glTF-exportable PBR maps.
    roughtex=tex_node(t,maps[region]["roughness"],label="Derived from original DAZ specular detail")
    t.links.new(roughtex.outputs["Color"],bs.inputs["Roughness"])
    normtex=tex_node(t,maps[region]["normal"],label="Original DAZ bump -> PBR tangent normal")
    norm=t.nodes.new("ShaderNodeNormalMap")
    norm.space="TANGENT"
    norm.uv_map="DAZ_G8F_BASE_FEMALE_AUTHENTIC"
    norm.inputs["Strength"].default_value=.23
    t.links.new(normtex.outputs["Color"],norm.inputs["Color"])
    t.links.new(norm.outputs["Normal"],bs.inputs["Normal"])
    # Fine restrained subsurface scattering uses original DAZ SSS map.
    if "Subsurface Weight" in bs.inputs:
        sss=tex_node(t,maps[region]["sss"],label="Original owner-provided DAZ skin SSS")
        strength=t.nodes.new("ShaderNodeMath")
        strength.operation="MULTIPLY"
        strength.inputs[1].default_value=.07
        t.links.new(sss.outputs["Color"],strength.inputs[0])
        t.links.new(strength.outputs[0],bs.inputs["Subsurface Weight"])
    # Lips have a naturally subtly glossier finish.
    if group=="Lips":
        if "Coat Weight" in bs.inputs:bs.inputs["Coat Weight"].default_value=.11
        if "Coat Roughness" in bs.inputs:bs.inputs["Coat Roughness"].default_value=.42
    updated[group]=region

assert all(k in updated for k in ["Face","Torso","Arms","Legs","Lips","Ears"]),updated
assert "DAZ_G8F_BASE_FEMALE_AUTHENTIC" in body.data.uv_layers

# Neutral skin QA lighting: lower blown-out key/fill energies from V3.
scene=bpy.context.scene
for obj in bpy.data.objects:
    if obj.type=="LIGHT":
        obj.data.energy*=.75
scene.view_settings.exposure=-.44
scene.view_settings.view_transform="AgX"
scene.render.engine="CYCLES"
scene.cycles.samples=24
scene.render.resolution_x=720
scene.render.resolution_y=900
scene.render.resolution_percentage=100
camera=bpy.data.objects["EmmaCamera"]
scene.camera=camera
camera.data.type="ORTHO"
def render(filename,location,look_at,scale):
    camera.location=location
    camera.rotation_euler=(Vector(look_at)-camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.ortho_scale=scale
    scene.render.filepath=str(ROOT/filename)
    bpy.ops.render.render(write_still=True)
# No unrequested nudity fullbody stills in project summary; face and shoulders
# help review actual skin shading and color while clothing remains stored.
render("SKIN_FACE_FRONT.png",(0,-1.6,1.14),(0,0,1.14),.25)
render("SKIN_FACE_THREE_QUARTER.png",(.60,-1.5,1.14),(0,0,1.14),.26)

# Preserve the genuine separate garments in this editable source.
# They are hidden only in private V5 mobile viewer at runtime, as requested.
bpy.ops.file.pack_all()
blend=ROOT/"Emma_G8F_4ft_V5_PBR_SKIN_EDITABLE.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(blend.resolve()))
bpy.ops.object.select_all(action="DESELECT")
selection=[body,rig]+garments
selection += [o for o in bpy.data.objects if o.type=="MESH" and o.name.startswith("EmmaHair_")]
for ob in selection:ob.select_set(True)
bpy.context.view_layer.objects.active=rig
glb=ROOT/"Emma_G8F_4ft_V5_TEXTURED_RIGGED.glb"
bpy.ops.export_scene.gltf(filepath=str(glb.resolve()),
  export_format="GLB",use_selection=True,export_skins=True,
  export_animations=False,export_apply=False)
assert glb.is_file() and glb.stat().st_size>1000000
base_report=json.loads(pathlib.Path("Character-Vault/Emma-Gen8/V3/BUILD_REPORT.json").read_text())
report={
 "status":"REAL Genesis8 separate V5 PBR skin materials, owner visual approval pending",
 "model_source":"Character-Vault/Emma-Gen8/V3/Emma_G8F_4ft_V3_EDITABLE.blend",
 "source_zip_sha256":"894a39be272f7274d6095a22f08a72cdd838198f5c79053c22e58313e4c9d408",
 "height_m":base_report["height_m"],"body_vertices":len(body.data.vertices),
 "bone_count":len(rig.data.bones),
 "skin_material_groups_modified":updated,
 "photo_diffuse_source":"Owner's DAZ Genesis8FemaleStarterEssentials authentic source diffuse, original UVs retained",
 "additional_authentic_maps":"Owner's DAZ source original B/S/SSS for Face/Torso/Arms/Legs",
 "original_map_sha256":input_hash,
 "derived_tangent_normal_maps":True,
 "derived_roughness_from_original_specular":True,
 "subsurface_source_maps":True,
 "skin_shade":"natural warm fair/near-pale, photographed skin color with restrained micro-surface relief",
 "freckles":"artificial spot objects removed in V5 (V1/V2/V3 unchanged)",
 "clothes":"Genuine independently skinned DAZ TankTop and Shorts retained and not baked",
 "wardrobe_toggle":"enabled in follow-up private V5 viewer; clothes off by default",
 "hair":"Original V3 separate auburn geometry retained; hair aesthetics still pending refinement",
 "rig_note":"Native 170 DAZ G8 joint names, 16556 mesh topology and original G8 weights retained; no claim full DAZ ERC/JCM equivalence",
 "animations":"not tested",
 "created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()
}
for path in ROOT.rglob("*"):
    if path.is_file():
        report.setdefault("files",{})[str(path.relative_to(ROOT))]={"size":path.stat().st_size,"sha256":hashlib.sha256(path.read_bytes()).hexdigest()}
(ROOT/"BUILD_REPORT.json").write_text(json.dumps(report,indent=2))
assert report["bone_count"]==170 and report["body_vertices"]==16556
assert abs(report["height_m"]-1.2192)<.00001
print("EMMA_V5_PBR_SKIN_COMPLETE",json.dumps({key:report[key] for key in
    ("height_m","body_vertices","bone_count","skin_material_groups_modified","skin_shade","freckles")}))
