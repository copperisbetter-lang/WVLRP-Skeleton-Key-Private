#!/usr/bin/env python3
"""Jennie V2: non-destructive length/forehead-clear morph on actual DAZ Toulouse hair.
Preserves V1 and original authored vertices/faces/UVs/materials/weight groups.
Owner must visually approve the hairstyle; no aesthetic approval is implied.
"""
import bpy, pathlib, json, hashlib, datetime, math
from mathutils import Vector
ROOT=pathlib.Path("Character-Vault/Jennie-Gen8/V2-LongHair")
ROOT.mkdir(parents=True,exist_ok=True)
SRC=pathlib.Path("Character-Vault/Jennie-Gen8/V1/Jennie_Genesis8_V1_EDITABLE.blend")
assert SRC.is_file(), SRC
bpy.ops.wm.open_mainfile(filepath=str(SRC.resolve()))
body=bpy.data.objects["Jennie_Genesis8_Authentic_Adult_Body_16556"]
rig=bpy.data.objects["Jennie_Genesis8_Original_170_Bone_Rig"]
hair=bpy.data.objects["JennieHair_Actual_DAZ_Toulouse_35228"]
assert len(body.data.vertices)==16556 and len(rig.data.bones)==170
assert len(hair.data.vertices)==35228 and len(hair.data.polygons)==26088
# The real original body and head morph are not altered. Hair is its own native DAZ skinned mesh.
assert hair.parent==rig
orig=[v.co.copy() for v in hair.data.vertices]
low=min(v.z for v in orig); high=max(v.z for v in orig)
bottom=min(v.co.z for v in body.data.vertices)
top=max(v.co.z for v in body.data.vertices)
height=top-bottom
assert height>1.4 and high>low and low>bottom
# Small of back: roughly 54% of the body height above bare feet. This is a
# target modeling position for owner review, NOT an anthropometric measurement.
target=bottom+height*.54
assert target<low-.10, ("Hair already reaches intended lower-back target", low,target)
extension=low-target
if not hair.data.shape_keys:
    hair.shape_key_add(name="Basis",from_mix=False)
sk=hair.shape_key_add(name="JennieV2_LongToulouse_LowerBack_ClearForehead",from_mix=False)
moved=0; swept=0
for i,v in enumerate(orig):
    x,y,z=map(float,v)
    # Pull down current original color/UV-preserved hair cards along their length.
    # Tip reaches lower back, crown/root stays pinned to native Genesis8 head.
    t=max(0.,min(1.,(high-z)/(high-low)))
    down=extension*(t**1.18)
    # Keep hair off the eyes/forehead: sweep center-front strands toward temples
    # rather than creating artificial bangs. For Blender G8, negative Y is front.
    forehead_floor=top-.31
    forehead_ceil=top-.065
    front=max(0.,min(1.,(-y-.016)/.115))
    mid=max(0.,1.-abs(x)/.15)
    vertical=max(0.,min(1.,(z-forehead_floor)/.045))*max(0.,min(1.,(forehead_ceil-z)/.06))
    clear=front*mid*vertical
    sx=(1. if x>=0 else -1.)*.105*clear
    sy=.055*clear
    # Stop long hair from draping across the center-front of the face.
    # Retain original side/back volume and actual source cutout alpha.
    if y<-.025 and abs(x)<.14:
        down*=1.-.62*max(0.,1.-abs(x)/.14)*max(0.,min(1.,(-y-.025)/.13))
    sk.data[i].co=v+Vector((sx,sy,-down))
    if down>.004:moved+=1
    if clear>.03:swept+=1
sk.value=1.
assert moved>4000 and swept>10, (moved,swept)
hair.name="JennieV2Hair_RealDAZ_Toulouse_LowerBack_35228"
# Save a named hair morph on the original DAZ mesh: V1 mesh can be reenabled by
# resetting shape key value, and V1 saved source remains untouched.
scene=bpy.context.scene
scene.render.engine="CYCLES"
scene.cycles.device="CPU"
scene.cycles.samples=8
scene.render.resolution_x=580
scene.render.resolution_y=750
scene.render.resolution_percentage=100
cam=bpy.data.objects.get("EmmaCamera")
assert cam is not None
scene.camera=cam
cam.data.type="ORTHO"
def shot(name,location,target_pt,zoom):
    cam.location=location
    cam.rotation_euler=(Vector(target_pt)-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.ortho_scale=zoom
    scene.render.filepath=str(ROOT/name)
    bpy.ops.render.render(write_still=True)
shot("JENNIE_V2_FRONT.png",(0,-2.1,.58),(0,0,.58),1.36)
shot("JENNIE_V2_BACK.png",(0,2.1,.58),(0,0,.58),1.36)
bpy.ops.file.pack_all()
blend=ROOT/"Jennie_Genesis8_V2_LongHair_EDITABLE.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(blend.resolve()))
bpy.ops.object.select_all(action="DESELECT")
outfits=[o for o in bpy.data.objects if o.type=="MESH" and o.name.startswith("JennieOutfit_Authentic_DAZ_BasicWear_")]
assert len(outfits)==2
for o in [body,rig,hair]+outfits:o.select_set(True)
bpy.context.view_layer.objects.active=rig
model=ROOT/"Jennie_Genesis8_V2_LongHair_RIGGED.glb"
bpy.ops.export_scene.gltf(filepath=str(model.resolve()),export_format="GLB",
  use_selection=True,export_skins=True,export_animations=False,
  export_morph=True,export_apply=False)
assert model.stat().st_size>1000000
report={
 "character":"Jennie","version":"V2 long Toulouse hair", "height_ft_in":"3ft 10in",
 "height_m":1.1684,"native_body_vertices":16556,"native_skeleton_bones":170,
 "genuine_toulouse_hair_vertices":35228,"source_version":"V1",
 "source_v1_blend":str(SRC),"source_mesh_vertices_and_faces_preserved":True,
 "source_daz_uvs_materials_original_skin_weights_preserved":True,
 "source_v1_not_modified":True,
 "hair_morph":sk.name,"hair_morph_value":sk.value,
 "target_hair_length":"small of back, no bangs, forehead clear",
 "original_hair_low_z":low,"target_lower_back_z":target,"hair_root_high_z":high,
 "raw_body_height_m":height,"original_hair_extension_model_units":extension,
 "hair_vertices_extended":moved,"front_hair_vertices_swept":swept,
 "aesthetic_approval":False,"physical_samsung_tested":False,
 "built_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "outputs":{}
}
for f in sorted(ROOT.rglob("*")):
    if f.is_file():
        b=f.read_bytes();report["outputs"][str(f.relative_to(ROOT))]={"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
(ROOT/"BUILD_REPORT.json").write_text(json.dumps(report,indent=2))
print("JENNIE_V2_LONG_TOUlOUSE_BUILD_OK",json.dumps(report))
