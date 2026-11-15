"""Stage4 non-destructive clothing fit checkpoint from verified lowered 18mm Stage3.
Original scan (all 16,298 vertices) and G9 body stay untouched. This is a
PROVISIONAL real 3D shirt shell, not a visually accepted/collision-tested garment.
"""
import bpy, bmesh, json, hashlib, math
from pathlib import Path

SRC=Path("/tmp/dad-stage4-input/Dad_G9_Stage3_Lowered_18mm_Working.blend")
SRC_SHA="fbb8c737c51309a273950ac85da6e31398057ef94e65273cba51b806548d9008"
OUT=Path("/tmp/dad-stage4-output")
OUT.mkdir(parents=True,exist_ok=True)
assert SRC.is_file() and hashlib.sha256(SRC.read_bytes()).hexdigest()==SRC_SHA
bpy.ops.wm.open_mainfile(filepath=str(SRC))
scan=next(o for o in bpy.data.objects if o.type=="MESH" and "Dad_Original_Head" in o.name)
body=next(o for o in bpy.data.objects if o.type=="MESH" and "G9_Cecil1_BODY_below" in o.name)
rig=next(o for o in bpy.data.objects if o.type=="ARMATURE")
assert len(scan.data.vertices)==16298
assert len(rig.data.bones)==138
original_scan=[tuple(v.co) for v in scan.data.vertices]
original_body=[tuple(v.co) for v in body.data.vertices]
original_scan_mat=[m.name if m else "" for m in scan.data.materials]
shirt=body.copy()
shirt.data=body.data.copy()
bpy.context.collection.objects.link(shirt)
shirt.name="Dad_Button_Up_Shirt_PROVISIONAL_FittedShell"
shirt.data.name="Dad_Physical_Cloth_UV_ShortSleeve_Working"
shirt.shape_key_clear()
# Preserve native G9 armature and vertex weights inherited from the working
# body; trim the copied body into a short-sleeved shirt pattern in local rest pose.
bm=bmesh.new()
bm.from_mesh(shirt.data)
bm.verts.ensure_lookup_table()
dlay=bm.verts.layers.deform.active
groups={g.index:g.name.lower() for g in shirt.vertex_groups}
def forearm_hand_weight(v):
    if not dlay:
        return 0.0
    d=v[dlay]
    return sum(float(w) for idx,w in d.items()
        if any(k in groups.get(idx,"") for k in
               ("forearm","lowerarm","hand","finger","thumb","wrist")))
delete=[]
for v in bm.verts:
    x,y,z=v.co
    # Chest, waist and upper arms only; remove G9 neck so Dad's own neck remains.
    remove=(z<0.955 or z>1.535 or
           (z>1.425 and abs(x)<0.155 and abs(y)<0.165) or
           forearm_hand_weight(v)>0.55)
    if remove: delete.append(v)
bmesh.ops.delete(bm,geom=delete,context="VERTS")
bm.to_mesh(shirt.data)
bm.free()
shirt.data.update()
assert len(shirt.data.vertices)>300 and len(shirt.data.polygons)>200, "Garment area unexpectedly small"
# Material is an actual physical cloth mesh, not a texture painted onto skin.
cloth=bpy.data.materials.new("Dad_Provisional_Classic_Blue_Cotton")
cloth.diffuse_color=(0.15,0.28,0.42,1.0)
cloth.use_nodes=True
bs=next(n for n in cloth.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
bs.inputs["Base Color"].default_value=(0.15,0.28,0.42,1)
bs.inputs["Roughness"].default_value=0.92
shirt.data.materials.clear()
shirt.data.materials.append(cloth)
# Offset along surface normals to create clothing outside skin/shoulder join.
# Stronger relief near top collar/shoulders avoids using scan mesh as cloth.
for v in shirt.data.vertices:
    z=float(v.co.z)
    upper=max(0.0,min(1.0,(z-1.25)/0.22))
    clearance=0.025+0.035*upper
    v.co+=v.normal.normalized()*clearance
shirt.data.update()
solid=shirt.modifiers.new("Actual_Fabric_Thickness_4mm","SOLIDIFY")
solid.thickness=0.004
solid.offset=1.0
# Keep inherited armature deformation; do not modify the 138-bone G9 rig.
assert any(m.type=="ARMATURE" for m in shirt.modifiers), "Shirt donor lost original G9 skin rig"
for m in shirt.modifiers:
    if m.type=="ARMATURE":
        assert m.object==rig, "Wrong inherited rig on shirt"
# Exact protected geometry and appearance invariants.
assert len(scan.data.vertices)==len(original_scan)
assert all(tuple(v.co)==pos for v,pos in zip(scan.data.vertices,original_scan)), "Dad scan changed"
assert all(tuple(v.co)==pos for v,pos in zip(body.data.vertices,original_body)), "G9 body changed"
assert [m.name if m else "" for m in scan.data.materials]==original_scan_mat
qa={
 "stage":"STAGE4 provisional physical shirt shell - owner visual review required",
 "source_stage3_blend_sha256":SRC_SHA,
 "dad_original_scan_vertices_unchanged":16298,
 "dad_head_beard_chin_neck_originals_unchanged":True,
 "g9_body_vertices_unchanged":len(original_body),
 "native_g9_bones":len(rig.data.bones),
 "real_fabric_mesh_vertices":len(shirt.data.vertices),
 "real_fabric_mesh_faces":len(shirt.data.polygons),
 "fabric_thickness_m":0.004,
 "fabric_color":"provisional blue cotton",
 "shirt_shape":"short sleeve body-fitted shell",
 "button_placket_and_collar_complete":False,
 "scan_lower_edge_fully_hidden":False,
 "physical_seam_stitched":False,
 "cloth_skinning_motion_validated":False,
 "clipping_visual_QA_passed":False,
 "not_approved_not_deployed":True,
}
blend=OUT/"Dad_G9_Stage4_ShirtFit_PROVISIONAL.blend"
glb=OUT/"Dad_G9_Stage4_ShirtFit_PROVISIONAL.glb"
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
bpy.ops.object.select_all(action="DESELECT")
for o in (body,scan,rig,shirt): o.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=str(glb),
                          export_format="GLB",use_selection=True,export_animations=False)
assert glb.stat().st_size>1000000
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(glb))
rs=[o for o in bpy.data.objects if o.type=="ARMATURE"]
assert len(rs)==1 and len(rs[0].data.bones)==138
meshes=[o for o in bpy.data.objects if o.type=="MESH"]
assert any("Dad_Original_Head" in o.name for o in meshes)
assert any("Dad_Button_Up_Shirt" in o.name for o in meshes)
qa["independent_GLB_reimport_pass"]=True
(OUT/"STAGE4_PROVISIONAL_SHIRT_QA.json").write_text(json.dumps(qa,indent=2))
print("DAD_G9_STAGE4_REAL_NONDESTRUCTIVE_SHIRT_SHELL_SAVED",json.dumps(qa),flush=True)
