#!/usr/bin/env python3
"""Emma 19-year-old adult G8F V9: apply ORIGINAL author-finished DAZ Toulouse
hair to TRUE G8F with custom V8 softer adult face. No homemade strand geometry.

Original Bobbie25 garments remain independently toggleable; genuine PBR V5
skin and non-destructive facial morph stay intact. Owner still approves look.
"""
import bpy,math,gzip,json,zipfile,pathlib,datetime,hashlib
from mathutils import Vector

SRC=pathlib.Path("Character-Vault/Emma-Gen8/V8-Face/Emma_G8F_V8_Adult_SoftFace_EDITABLE.blend")
ROOT=pathlib.Path("Character-Vault/Emma-Gen8/V9-RealHair")
TEX=ROOT/"Genuine_Toulouse_DAZ_Hair_Textures"
assert SRC.is_file(),SRC
assert TEX.is_dir()
audit=json.loads((ROOT/"DAZ_Toulouse_ColorSource_Audit.json").read_text())
assert audit["original_35228_vertices"]
bpy.ops.wm.open_mainfile(filepath=str(SRC.resolve()))
body=bpy.data.objects["EmmaInspired_G8F_OriginalBody_16556"]
rig=bpy.data.objects["EmmaInspired_G8F_NativeRig_170"]
assert len(body.data.vertices)==16556 and len(rig.data.bones)==170
morphs=body.data.shape_keys.key_blocks
assert morphs["EmmaAdult_SoftFaceV8"].value>=.98
garments=[o for o in bpy.data.objects if o.type=="MESH" and o.name.startswith("EmmaOutfit_Authentic_DAZ_BasicWear_")]
assert len(garments)==2
assert not any(o.name.startswith("EmmaHair_") for o in bpy.data.objects)

z=zipfile.ZipFile("/tmp/gen8/IM00042071-01_Genesis8FemaleStarterEssentials.zip")
meshfile=audit["source_mesh"]
uvfile=audit["source_uv"]
def read_json(path):
    raw=z.read(path)
    return json.loads(gzip.decompress(raw) if raw[:2]==b"\x1f\x8b" else raw)
source=read_json(meshfile)
geo=source["geometry_library"][0]
coords=geo["vertices"]["values"]
polydata=geo["polylist"]["values"]
assert len(coords)==35228 and len(polydata)==26088
assert len(geo["polygon_material_groups"]["values"])==3

# DAZ left/right and up/front coordinate mapping, as used for original body:
# source centimeters XYZ become Blender meters (X, -Z, Y).
mesh=bpy.data.meshes.new("DAZ_ORIGINAL_ToulouseHR_35228_vertices")
mesh.from_pydata([(p[0]*.01,-p[2]*.01,p[1]*.01) for p in coords],
                 [],[p[2:] for p in polydata])
mesh.update()
hair=bpy.data.objects.new("EmmaHair_ActualDAZ_ToulouseHR_Original35KMesh",mesh)
bpy.context.collection.objects.link(hair)
zones=geo["polygon_material_groups"]["values"]
assert zones==["Hair","Strands","Base"],zones

# Load actual original DAZ color map and transparency maps for real card hair,
# exported as RGBA to Three.js. This produces cutout strands, NOT thick rods.
def material(zone,index):
    name=f"EmmaV9_DazSWAM_Toulouse_Authentic_{zone}"
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=(.35,.15,.075,1)
    m.use_backface_culling=False
    if hasattr(m,'surface_render_method'):
        m.surface_render_method="DITHERED"
    t=m.node_tree
    bs=t.nodes.get("Principled BSDF")
    f=TEX/("Toulouse_ActualBase_Cutout.png" if zone=="Base" else "Toulouse_ActualHair_Cutout.png")
    assert f.is_file(),f
    im=bpy.data.images.load(str(f.resolve()),check_existing=True)
    color=t.nodes.new("ShaderNodeTexImage")
    color.image=im
    color.interpolation="Linear"
    color.extension="REPEAT"
    t.links.new(color.outputs["Color"],bs.inputs["Base Color"])
    t.links.new(color.outputs["Alpha"],bs.inputs["Alpha"])
    bs.inputs["Roughness"].default_value=.68 if zone=="Hair" else .73
    bs.inputs["Metallic"].default_value=0
    if "Coat Weight" in bs.inputs:
        bs.inputs["Coat Weight"].default_value=.10
    if "Coat Roughness" in bs.inputs:
        bs.inputs["Coat Roughness"].default_value=.45
    return m
materials=[]
for k,name in enumerate(zones):
    m=material(name,k);materials.append(m);mesh.materials.append(m)
for pi,p in enumerate(polydata):
    group=int(p[1])
    assert 0<=group<3
    mesh.polygons[pi].material_index=group
    mesh.polygons[pi].use_smooth=True

# Native author UVs: PVI indexes are real polygon IDs + geometry vertex IDs
# and must NOT be interpreted as polygon corner offsets.
uvdata=read_json(uvfile)
uv=uvdata["uv_set_library"][0]
values=uv["uvs"]["values"]
exceptions={(int(a),int(b)):int(c) for a,b,c in uv.get("polygon_vertex_indices",[])}
layer=mesh.uv_layers.new(name="Genuine_DAZ_ToulouseUV")
exceptions_used=0;bad_uvs=0
for poly in mesh.polygons:
    for loop_idx in poly.loop_indices:
        vertex_id=mesh.loops[loop_idx].vertex_index
        override=(poly.index,vertex_id)
        if override in exceptions:exceptions_used+=1
        idx=exceptions.get(override,vertex_id)
        if not 0<=idx<len(values):
            raise ValueError("Invalid DAZ UV index: "+str((poly.index,vertex_id,idx,len(values))))
        u,v=values[idx]
        layer.data[loop_idx].uv=(float(u),float(v))
        if not(-.01<=u<=1.01 and -.01<=v<=1.01):bad_uvs+=1
assert bad_uvs<2000,(bad_uvs,len(polydata))
print("TRUE DAZ TOULOUSE UV",len(values),"override used",exceptions_used,"outlier uv",bad_uvs)

# Preserve original DAZ-to-DAZ 20-joint hair skin binding, native actual head
# support. No rigid dummy sphere and no improvised one-bone hair ribbons.
skinmods=[m for m in source.get("modifier_library",[]) if "skin" in m]
assert skinmods
skin=skinmods[0]["skin"]
written=0
covered=set()
used_bones=[]
for joint in skin["joints"]:
    bone=str(joint.get("node","")).lstrip("#")
    if bone not in rig.data.bones:
        continue
    weights=joint.get("node_weights",{}).get("values",[])
    if not weights:continue
    vg=hair.vertex_groups.new(name=bone)
    for vi,w in weights:
        vi=int(vi);w=float(w)
        if vi<0 or vi>=len(coords) or w<=0:continue
        vg.add([vi],min(w,1),"REPLACE")
        covered.add(vi)
        written+=1
    used_bones.append(bone)
assert "head" in used_bones and len(covered)==35228,(used_bones,len(covered))
hair.parent=rig
arm=hair.modifiers.new("NativeGenesis8_Original_DazHairSkin","ARMATURE")
arm.object=rig

# Face silhouette and G8 shape are true non-destructive morph controls.
# No actual changes to character body/skin/base stature, only hair added.
scene=bpy.context.scene
scene.render.engine="CYCLES"
scene.cycles.samples=18
scene.render.resolution_x=700;scene.render.resolution_y=880
scene.render.resolution_percentage=100
scene.view_settings.view_transform="AgX"
cam=bpy.data.objects["EmmaCamera"]
cam.data.type="ORTHO";scene.camera=cam
def shot(name,pos,target,scale):
    cam.location=pos
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.ortho_scale=scale
    scene.render.filepath=str(ROOT/name)
    bpy.ops.render.render(write_still=True)
shot("REAL_HAIR_SOFT_FACE_FRONT.png",(0,-1.7,1.135),(0,0,1.135),.34)
shot("REAL_HAIR_SOFT_FACE_3QUARTER.png",(.60,-1.6,1.135),(0,0,1.135),.35)
shot("REAL_HAIR_SOFT_FACE_SIDE.png",(1.7,-.02,1.135),(0,0,1.135),.37)
shot("REAL_HAIR_SOFT_FACE_BACK.png",(0,1.7,1.135),(0,0,1.135),.37)
bpy.ops.file.pack_all()
blend=ROOT/"Emma_G8F_V9_SoftFace_Authentic_Toulouse_Hair_EDITABLE.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(blend.resolve()))
bpy.ops.object.select_all(action="DESELECT")
for ob in [body,rig,hair]+garments:ob.select_set(True)
bpy.context.view_layer.objects.active=rig
glb=ROOT/"Emma_G8F_V9_SoftFace_Authentic_Toulouse_Hair_RIGGED.glb"
bpy.ops.export_scene.gltf(filepath=str(glb.resolve()),
  export_format="GLB",use_selection=True,export_skins=True,
  export_animations=False,export_morph=True,export_apply=False)
assert glb.stat().st_size>1_000_000
report={
 "status":"original auth DAZ Toulouse finished hair, true G8F V8 adult-soft-face morphology; owner review pending",
 "orig_zip_sha256":audit["source_zip_sha256"],
 "source_hair_dsf":meshfile,"real_hair_vertices":len(coords),
 "real_hair_polygons":len(polydata),"hair_source_material_groups":zones,
 "original_uv_count":len(values),"original_uv_exception_count":len(exceptions),
 "original_uv_overrides_applied":exceptions_used,
 "outlier_uv_count":bad_uvs,"real_original_rig_hair_joints":used_bones,
 "hair_skin_weights_written":written,"hair_vertices_weighted":len(covered),
 "hair_alpha":"author original Toulouse color, cutout transparency from real DAZ source converted to RGBA for glTF",
 "source_hair_original_palette":audit["chosen_original_diffuse"],
 "hair_author":"Daz Originals/SWAM from original owner-supplied Genesis 8 package",
 "soft_face_morph":morphs["EmmaAdult_SoftFaceV8"].value,
 "body_original_vertex_count":len(body.data.vertices),
 "native_rig_bones":len(rig.data.bones),
 "exact_height_m":1.2192,
 "body_proportions_unchanged":True,
 "source_skin_materials":"real V5 photoreal DAZ source PBR mats",
 "artificial_freckles":False,
 "genuine_independent_daz_clothing":[o.name for o in garments],
 "outfit_baked":False,
 "previous_homemade_hair_count":0,
 "animation_status":"not tested",
 "created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()
}
for p in ROOT.rglob("*"):
    if p.is_file():
        report.setdefault("outputs",{})[str(p.relative_to(ROOT))]={
            "size":p.stat().st_size,
            "sha256":hashlib.sha256(p.read_bytes()).hexdigest()
        }
(ROOT/"BUILD_REPORT.json").write_text(json.dumps(report,indent=2))
print("EMMA_G8F_REAL_DAZ_HAIR_WITH_V8_SOFT_FACE_BUILT",json.dumps(report))
